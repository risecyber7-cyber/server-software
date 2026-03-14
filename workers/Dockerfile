FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/app ./app
COPY scanner_engine ./scanner_engine
COPY workers ./workers
COPY ai_engine ./ai_engine

ENV PYTHONPATH=/app

CMD ["celery", "-A", "workers.celery_app:celery_app", "worker", "--loglevel=info", "-Q", "celery"]
