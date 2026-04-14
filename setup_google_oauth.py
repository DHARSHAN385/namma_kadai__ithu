#!/usr/bin/env python
"""
Google OAuth Setup Script for E-commerce Django Backend

This script helps you set up Google OAuth for social login.

Steps to get Google OAuth credentials:
1. Go to https://console.cloud.google.com/
2. Create a new project or select existing one
3. Enable Google+ API
4. Go to Credentials > Create Credentials > OAuth 2.0 Client IDs
5. Set application type to "Web application"
6. Add authorized redirect URIs:
   - http://localhost:8000/accounts/google/login/callback/
   - http://127.0.0.1:8000/accounts/google/login/callback/
7. Copy Client ID and Client Secret

Then run this script with your credentials.
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce_backend.settings')
django.setup()

from allauth.socialaccount.models import SocialApp
from django.contrib.sites.models import Site

def setup_google_oauth(client_id, client_secret):
    try:
        # Get or create site
        site, created = Site.objects.get_or_create(
            id=1,
            defaults={'domain': 'localhost:5173', 'name': 'E-commerce Frontend'}
        )

        # Update site if needed
        if site.domain != 'localhost:5173':
            site.domain = 'localhost:5173'
            site.name = 'E-commerce Frontend'
            site.save()

        # Get or create Google social app
        google_app, created = SocialApp.objects.get_or_create(
            provider='google',
            defaults={
                'name': 'Google',
                'client_id': client_id,
                'secret': client_secret,
            }
        )

        if not created:
            google_app.client_id = client_id
            google_app.secret = client_secret
            google_app.save()

        # Ensure site is associated
        if not google_app.sites.filter(id=site.id).exists():
            google_app.sites.add(site)

        print("✅ Google OAuth setup completed successfully!")
        print(f"Site: {site.domain}")
        print(f"Social App: {google_app.name} ({google_app.provider})")

    except Exception as e:
        print(f"❌ Error setting up Google OAuth: {e}")
        return False

    return True

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        print("\nUsage: python setup_google_oauth.py <client_id> <client_secret>")
        sys.exit(1)

    client_id = sys.argv[1]
    client_secret = sys.argv[2]

    success = setup_google_oauth(client_id, client_secret)
    sys.exit(0 if success else 1)