FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MODEL_PATH=/app/artifacts/latest/model.joblib

WORKDIR /app

RUN addgroup --system app && adduser --system --ingroup app app

COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir .

USER app

EXPOSE 8000
CMD ["uvicorn", "diabetes_risk.api:app", "--host", "0.0.0.0", "--port", "8000"]