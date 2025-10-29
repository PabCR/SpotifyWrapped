#!/usr/bin/env python
"""
Migration script for Vercel deployment.
This script runs Django migrations during the build process.
"""
import os
import sys
import django
from django.core.management import execute_from_command_line

# Add the project directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'SpotifyWrapped.Config.settings')

# Setup Django
django.setup()

if __name__ == '__main__':
    print("Running Django migrations...")
    try:
        execute_from_command_line(['manage.py', 'migrate'])
        print("Migrations completed successfully!")
    except Exception as e:
        print(f"Migration failed: {e}")
        sys.exit(1)
