FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MODEL_PATH=/app/artifacts/model.joblib

WORKDIR /app

RUN addgroup --system app && adduser --system --ingroup app app

COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir . && python -m hello_world_mlops.train

USER app

EXPOSE 8000
CMD ["flask", "--app", "hello_world_mlops.api:app", "run", "--host", "0.0.0.0", "--port", "8000"]