import os
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Set Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Gaurishankar_Jyotishkendra.settings')

# Import Django and initialize
import django
django.setup()

# Run migrations on startup (when a database is configured via DATABASE_URL or MySQL DB_* vars)
if os.getenv('DATABASE_URL') or os.getenv('DB_ENGINE'):
    from django.core.management import call_command
    try:
        call_command('migrate', '--noinput', verbosity=0)
    except Exception as e:
        # Log the error but don't fail the startup
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Migration failed: {e}")

# Import WSGI application
from Gaurishankar_Jyotishkendra.wsgi import application

# Vercel requires this export
app = application
