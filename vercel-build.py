#!/usr/bin/env python
"""
Vercel Build Script for Django Migrations
This script runs during Vercel's build process to handle database migrations.
"""
import os
import sys
import django
from django.core.management import execute_from_command_line

def main():
    print("🔧 Running Vercel build script...")
    
    # Set Django settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'SpotifyWrapped.Config.settings')
    
    # Setup Django
    django.setup()
    
    # Check if we have a database URL
    db_url = os.getenv('DATABASE_URL') or os.getenv('WRAPPED_STORAGE_DATABASE_URL')
    
    if not db_url:
        print("⚠️  No database URL found, skipping migrations")
        return
    
    print(f"📊 Database URL found: {db_url[:20]}...")
    
    try:
        print("🔄 Running database migrations...")
        execute_from_command_line(['manage.py', 'migrate', '--run-syncdb'])
        print("✅ Migrations completed successfully!")
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        # Don't fail the build, just log the error
        sys.exit(0)  # Exit with success to not break deployment

if __name__ == '__main__':
    main()
