#!/bin/sh
set -e
alembic upgrade head
if [ "$1" = "celery" ]; then
  shift
  exec celery "$@"
fi
exec "$@"
