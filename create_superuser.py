#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Gaurishankar_Jyotishkendra.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

username = os.environ.get('DJANGO_SUPERUSER_USERNAME', 'avinash')
password = os.environ.get('DJANGO_SUPERUSER_PASSWORD', 'avinash')

print(f"Attempting to create superuser: {username}")

try:
    if not User.objects.filter(username=username).exists():
        User.objects.create_superuser(username=username, password=password)
        print(f'Superuser "{username}" created successfully')
    else:
        print(f'Superuser "{username}" already exists')
        # Update password if user exists
        user = User.objects.get(username=username)
        user.set_password(password)
        user.save()
        print(f'Password updated for user "{username}"')
except Exception as e:
    print(f'Error creating superuser: {e}')
    import traceback
    traceback.print_exc()
    # Try to create without email
    try:
        User.objects.create_superuser(username=username, password=password, email='')
        print(f'Superuser "{username}" created successfully (without email)')
    except Exception as e2:
        print(f'Error creating superuser without email: {e2}')
        import traceback
        traceback.print_exc()
