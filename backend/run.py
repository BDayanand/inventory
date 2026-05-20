#!/usr/bin/env python
"""
Development server starter for the Django backend.
For production, use: gunicorn config.wsgi
"""
import os
import sys
import django
from django.core.management import execute_from_command_line
from django.conf import settings

if __name__ == "__main__":
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    
    # Setup Django
    django.setup()
    
    # Run migrations if needed
    from django.core.management import call_command
    try:
        call_command('migrate', verbosity=0)
    except Exception as e:
        print(f"Migration error (continuing anyway): {e}")
    
    # Get configuration
    debug_mode = os.getenv('DEBUG', 'True') == 'True'
    port = int(os.getenv('PORT', 5001))
    host = '0.0.0.0'
    
    print(f"Starting Medical College Inventory API")
    print(f"Debug: {debug_mode}")
    print(f"Listening on {host}:{port}")
    
    if debug_mode:
        # Use Django development server
        execute_from_command_line(['manage.py', 'runserver', f'{host}:{port}'])
    else:
        # For production, use gunicorn
        print("\nFor production, run: gunicorn config.wsgi")
        print("Using development server for now...")
        execute_from_command_line(['manage.py', 'runserver', f'{host}:{port}'])
