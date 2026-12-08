#!/bin/bash

echo "Starting Django application..."
echo "Environment check:"
echo "RENDER=${RENDER}"
echo "DEBUG=${DEBUG}"
echo "ALLOWED_HOSTS=${ALLOWED_HOSTS}"
echo "DATABASE_URL=${DATABASE_URL}"

# Check if DATABASE_URL is set
if [ -z "$DATABASE_URL" ]; then
    echo "WARNING: DATABASE_URL is not set. Using SQLite for development."
else
    echo "DATABASE_URL is set. Using PostgreSQL database."
fi

# Run migrations (this is critical - must succeed)
echo "Running migrations..."
python manage.py migrate --noinput
if [ $? -ne 0 ]; then
    echo "ERROR: Migration failed. Cannot start application."
    exit 1
fi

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
