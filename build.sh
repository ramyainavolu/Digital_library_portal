#!/usr/bin/env bash
# exit on error
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --no-input
python manage.py migrate

# Create superuser and seed sample data (safe to run every deploy - skips if data exists)
python manage.py seed_library
