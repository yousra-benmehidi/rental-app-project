#!/bin/sh
# Container start-up: create or update the tables, then run the given command.
set -e

python manage.py migrate --noinput

# Hand over to the command (gunicorn) so it becomes PID 1 and gets stop signals.
exec "$@"
