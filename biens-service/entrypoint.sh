#!/bin/sh
# Container start-up: migrate, optionally seed, then run the given command.
set -e

python manage.py migrate --noinput

if [ "$SEED_DATA" = "true" ]; then
    python manage.py seed_biens
fi

# Hand over to the CMD (gunicorn) so it becomes PID 1 and gets stop signals.
exec "$@"
