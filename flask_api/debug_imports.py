#!/usr/bin/env python3
"""
Debug script to test imports and routes
"""

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.getcwd())

print("Testing imports...")

try:
    from app.routes.health_routes import health_bp
    print("✓ Health routes imported successfully")
except Exception as e:
    print(f"✗ Health routes import failed: {e}")

try:
    from app.routes.jobs_routes import jobs_bp
    print("✓ Jobs routes imported successfully")
except Exception as e:
    print(f"✗ Jobs routes import failed: {e}")

try:
    from app.routes.scraper_routes import scraper_bp
    print("✓ Scraper routes imported successfully")
except Exception as e:
    print(f"✗ Scraper routes import failed: {e}")

try:
    from app.services.scraper_service import LinkedInScraperService
    print("✓ Scraper service imported successfully")
except Exception as e:
    print(f"✗ Scraper service import failed: {e}")

print("\nTesting Flask app creation...")
try:
    from app import create_app
    app = create_app()
    print("✓ Flask app created successfully")
    
    print("\nRegistered routes:")
    for rule in app.url_map.iter_rules():
        print(f"  {rule.methods} {rule.rule}")
        
except Exception as e:
    print(f"✗ Flask app creation failed: {e}")
    import traceback
    traceback.print_exc()