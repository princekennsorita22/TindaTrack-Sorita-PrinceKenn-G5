#!/usr/bin/env bash
# Render build command: install packages, collect static files, update the database,
# and make sure the demo accounts and sample products exist.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input
python manage.py seed_demo
