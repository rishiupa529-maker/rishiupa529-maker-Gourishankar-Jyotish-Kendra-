#!/bin/bash

echo "Starting Django application..."
echo "Environment check:"
echo "RENDER=${RENDER}"
echo "DEBUG=${DEBUG}"
echo "ALLOWED_HOSTS=${ALLOWED_HOSTS}"
echo "DJANGO_SETTINGS_MODULE=${DJANGO_SETTINGS_MODULE}"
echo "DATABASE_URL is set: $(if [ -n "$DATABASE_URL" ]; then echo "YES"; else echo "NO"; fi)"

# Check if DATABASE_URL is set
if [ -z "$DATABASE_URL" ]; then
    echo "WARNING: DATABASE_URL is not set. Using SQLite for development."
    echo "This will cause issues with admin panel and multi-user features."
else
    echo "DATABASE_URL is set. Using PostgreSQL database."
    # Wait for database to be ready (especially important for Render)
    echo "Waiting for database to be ready..."
    ATTEMPTS=0
    MAX_ATTEMPTS=30

    while [ $ATTEMPTS -lt $MAX_ATTEMPTS ]; do
        echo "Attempting to connect to database... (Attempt $((ATTEMPTS + 1))/$MAX_ATTEMPTS)"
        python manage.py dbshell --command="SELECT 1" > /dev/null 2>&1
        DB_READY=$?
        if [ $DB_READY -eq 0 ]; then
            echo "Database is ready!"
            break
        fi
        echo "Database not ready yet, waiting 5 seconds..."
        sleep 5
        ATTEMPTS=$((ATTEMPTS + 1))
    done

    if [ $DB_READY -ne 0 ]; then
        echo "ERROR: Database is not ready after $MAX_ATTEMPTS attempts."
        echo "Please check if the PostgreSQL database service is running."
        exit 1
    fi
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
