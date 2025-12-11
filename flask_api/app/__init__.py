"""
Flask Application Factory - Updated for single jobs endpoint
"""

from flask import Flask
from flask_cors import CORS
import logging

def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Configure CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": "*",
            "methods": ["GET", "POST", "PUT", "DELETE"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Register the optimized jobs blueprint
    from .routes.jobs_optimized import jobs_bp
    app.register_blueprint(jobs_bp, url_prefix='/api')
    
    # Health check endpoint
    @app.route('/api/health')
    def health():
        return {"status": "healthy", "service": "LinkedIn Scraper API"}, 200
    
    # Root endpoint
    @app.route('/')
    def root():
        return {
            "message": "LinkedIn Scraper API",
            "version": "1.0",
            "endpoints": {
                "health": "GET /api/health",
                "scrape_jobs": "POST /api/jobs"
            },
            "usage": {
                "endpoint": "POST /api/jobs",
                "payload": {
                    "keywords": "MERN Stack",
                    "location": "Pakistan",
                    "time_period": 3600
                }
            }
        }, 200
    
    return app
    
    return app