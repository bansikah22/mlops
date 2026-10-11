#!/usr/bin/env sh
set -eu

IMAGE_NAME="employee-attrition-pipeline:smoke"
CONTAINER_NAME="employee-attrition-pipeline-smoke"
PORT="18000"

cleanup() {
    docker rm --force "$CONTAINER_NAME" >/dev/null 2>&1 || true
}

trap cleanup EXIT

docker build --tag "$IMAGE_NAME" .
docker run --detach --name "$CONTAINER_NAME" --publish "$PORT:8000" "$IMAGE_NAME" >/dev/null

curl --fail --silent --show-error --retry 20 --retry-all-errors --retry-delay 1 \
    "http://127.0.0.1:$PORT/health"
curl --fail --silent --show-error \
    --request POST "http://127.0.0.1:$PORT/predict" \
    --header "content-type: application/json" \
    --data '{"age":25,"monthly_income":3200,"years_at_company":1,"overtime":"Yes","job_level":1}'