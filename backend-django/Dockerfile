FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Системные зависимости (для сборки колёс при необходимости).
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . .

ENV DJANGO_DB_PATH=/data/db.sqlite3 \
    DJANGO_DEBUG=1 \
    DJANGO_ALLOWED_HOSTS=* \
    PORT=8000

EXPOSE 8000

# /data монтируется через volume, БД будет общая с FastAPI.
CMD ["sh", "-c", "mkdir -p /data && python manage.py migrate --noinput && python manage.py runserver 0.0.0.0:${PORT}"]
