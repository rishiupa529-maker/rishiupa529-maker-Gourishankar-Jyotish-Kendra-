#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Gaurishankar_Jyotishkendra.settings')
django.setup()

# Ensure database directory exists
if os.getenv('RENDER'):
    db_dir = os.getenv('RENDER_DISK_MOUNT_PATH', '/app/data')
    os.makedirs(db_dir, exist_ok=True)
    print(f'Database directory ensured: {db_dir}')

    # Also ensure sessions directory exists
    sessions_dir = os.path.join(db_dir, 'sessions')
    os.makedirs(sessions_dir, exist_ok=True)
    print(f'Sessions directory ensured: {sessions_dir}')

from django.contrib.auth import get_user_model

User = get_user_model()

username = os.environ.get('DJANGO_SUPERUSER_USERNAME', 'avinash')
password = os.environ.get('DJANGO_SUPERUSER_PASSWORD', 'avinash')

try:
    if not User.objects.filter(username=username).exists():
        User.objects.create_superuser(username=username, password=password)
        print(f'Superuser "{username}" created successfully')
    else:
        print(f'Superuser "{username}" already exists')
except Exception as e:
    print(f'Error creating superuser: {e}')
    import traceback
    traceback.print_exc()
