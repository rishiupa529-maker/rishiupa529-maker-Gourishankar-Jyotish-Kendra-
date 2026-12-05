#!/bin/bash
set -e

echo "Starting Django application..."
echo "Environment check:"
echo "RENDER=${RENDER}"
echo "DEBUG=${DEBUG}"
echo "ALLOWED_HOSTS=${ALLOWED_HOSTS}"

# Ensure directories exist
if [ "$RENDER" = "true" ]; then
    echo "Setting up Render directories..."
    # /app/data is already mounted by Render, only create subdirectories
    mkdir -p /app/data/sessions
    echo "Directories created successfully"
fi

# Run migrations
echo "Running migrations..."
python manage.py migrate --noinput

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Create superuser
echo "Creating superuser..."
python create_superuser.py

# Start gunicorn
echo "Starting gunicorn on port ${PORT:-10000}..."
exec gunicorn Gaurishankar_Jyotishkendra.wsgi:application \
    --bind 0.0.0.0:${PORT:-10000} \
    --workers 2 \
    --threads 4 \
    --timeout 120 \
    --log-level info \
    --access-logfile -
