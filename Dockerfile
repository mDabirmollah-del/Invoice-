FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    VIDEO_ORCHESTRATOR_STORAGE_DIR=/app/output

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .
COPY scripts ./scripts
COPY workflows ./workflows
EXPOSE 8000
CMD ["uvicorn", "video_orchestrator.api:app", "--host", "0.0.0.0", "--port", "8000"]
