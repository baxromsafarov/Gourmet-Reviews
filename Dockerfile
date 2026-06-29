# syntax=docker/dockerfile:1
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_DB_PATH=/app/data/db.sqlite3

WORKDIR /app

# Install Python dependencies first (better layer caching).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the project (db.sqlite3 + media with photos are baked in so the demo
# works out of the box; named volumes below persist any later changes).
COPY . .

# Move the demo DB to the persistent-data location and gather static files.
RUN mkdir -p /app/data \
 && if [ -f db.sqlite3 ]; then cp db.sqlite3 /app/data/db.sqlite3; fi \
 && DJANGO_DEBUG=0 python manage.py collectstatic --noinput \
 && chmod +x docker/entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["/app/docker/entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", \
     "--bind", "0.0.0.0:8000", "--workers", "3", "--access-logfile", "-"]
