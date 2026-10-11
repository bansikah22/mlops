#!/bin/sh
set -eu

IMAGE_TAG="${IMAGE_TAG:-employee-attrition-pipeline:local}"
NAMESPACE="employee-attrition"
SERVICE="employee-attrition-api"
PORT="${PORT:-18001}"
CONTEXT="$(kubectl config current-context)"

case "$CONTEXT" in
  kind-*)
    KIND_CLUSTER_NAME="${KIND_CLUSTER_NAME:-${CONTEXT#kind-}}"
    ;;
  *)
    echo "Current Kubernetes context must be a kind cluster, found: $CONTEXT" >&2
    exit 1
    ;;
esac

PORT_FORWARD_PID=""
cleanup() {
  if [ -n "$PORT_FORWARD_PID" ]; then
    kill "$PORT_FORWARD_PID" 2>/dev/null || true
    wait "$PORT_FORWARD_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

docker build --tag "$IMAGE_TAG" .
kind load docker-image --name "$KIND_CLUSTER_NAME" "$IMAGE_TAG"
kubectl apply -k k8s
kubectl rollout status deployment/employee-attrition-api --namespace "$NAMESPACE" --timeout=120s
kubectl get endpointslice --namespace "$NAMESPACE" -l kubernetes.io/service-name="$SERVICE"

kubectl port-forward --namespace "$NAMESPACE" "service/$SERVICE" "$PORT:80" >/dev/null 2>&1 &
PORT_FORWARD_PID=$!

curl --fail --silent --show-error --retry 20 --retry-all-errors --retry-connrefused --retry-delay 1 \
  "http://127.0.0.1:$PORT/health"
curl --fail --silent --show-error \
  --request POST "http://127.0.0.1:$PORT/predict" \
  --header 'content-type: application/json' \
  --data '{"age":25,"monthly_income":3200,"years_at_company":1,"overtime":"Yes","job_level":1}'