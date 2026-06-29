#!/bin/sh
# Container startup: apply migrations, seed demo data if the DB is empty,
# then run whatever CMD was given (gunicorn by default).
set -e

echo "→ Applying database migrations..."
python manage.py migrate --noinput

USERS=$(python manage.py shell -c "from django.contrib.auth.models import User; print(User.objects.count())" 2>/dev/null | tail -1)
if [ "$USERS" = "0" ] || [ -z "$USERS" ]; then
  echo "→ Empty database — loading demo data (admin / sample restaurants)..."
  python manage.py seed || true
else
  echo "→ Database already has data ($USERS users) — skipping seed."
fi

echo "→ Starting: $*"
exec "$@"
