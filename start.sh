#!/bin/bash

echo "Starting Django application..."
echo "Environment check:"
echo "RENDER=${RENDER}"
echo "DEBUG=${DEBUG}"
echo "ALLOWED_HOSTS=${ALLOWED_HOSTS}"
echo "DATABASE_URL=${DATABASE_URL}"

# Run migrations
echo "Running migrations..."
python manage.py migrate --noinput || echo "Migration failed, continuing..."

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput --clear || echo "Collectstatic failed, continuing..."

# Create superuser
echo "Creating superuser..."
python create_superuser.py || echo "Superuser creation failed, continuing..."

# Start gunicorn
echo "Starting gunicorn on port ${PORT:-10000}..."
exec gunicorn Gaurishankar_Jyotishkendra.wsgi:application \
    --bind 0.0.0.0:${PORT:-10000} \
    --workers 2 \
    --threads 4 \
    --timeout 120 \
    --log-level info \
    --access-logfile -
