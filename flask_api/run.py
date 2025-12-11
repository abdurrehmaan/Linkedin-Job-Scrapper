#!/usr/bin/env python3
"""
Flask LinkedIn Scraper API
Main application entry point
"""

import os
import sys

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from app import create_app
    
    # Create Flask application
    app = create_app()

    if __name__ == '__main__':
        # Get configuration from environment
        host = os.getenv('FLASK_HOST', '127.0.0.1')
        port = int(os.getenv('FLASK_PORT', 5001))
        debug = False  # Disable debug mode to avoid reloader issues
        
        print(f"Starting LinkedIn Scraper API on {host}:{port}")
        print(f"Debug mode: {debug}")
        print(f"Visit: http://localhost:{port}/api/health")
        
        # Run the application
        app.run(
            host=host,
            port=port,
            debug=debug,
            threaded=True,
            use_reloader=False
        )
except Exception as e:
    print(f"Error starting Flask app: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)