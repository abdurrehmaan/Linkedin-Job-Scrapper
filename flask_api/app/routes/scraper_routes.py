from flask import Blueprint, request, jsonify
import uuid
import threading
import time
from app.services.scraper_service import LinkedInScraperService

scraper_bp = Blueprint('scraper', __name__, url_prefix='/api/scrape')

# In-memory storage for job status (in production, use Redis or database)
job_status = {}
job_results = {}

def run_scraping_job(job_id, keywords, location, tpr, storage):
    """Background job function"""
    try:
        # Update status to running
        job_status[job_id] = {
            'status': 'running',
            'started_at': time.time(),
            'progress': 0
        }
        
        # Initialize scraper service
        scraper = LinkedInScraperService()
        
        # Update progress
        job_status[job_id]['progress'] = 10
        
        # Run scraping
        result = scraper.scrape_jobs(keywords, location, tpr, storage)
        
        # Update final status
        if result.get('success'):
            job_status[job_id] = {
                'status': 'completed',
                'completed_at': time.time(),
                'progress': 100
            }
            job_results[job_id] = result
        else:
            job_status[job_id] = {
                'status': 'failed',
                'failed_at': time.time(),
                'error': result.get('error', 'Unknown error'),
                'progress': 0
            }
            job_results[job_id] = result
            
    except Exception as e:
        job_status[job_id] = {
            'status': 'failed',
            'failed_at': time.time(),
            'error': str(e),
            'progress': 0
        }
        job_results[job_id] = {'success': False, 'error': str(e)}

@scraper_bp.route('/jobs', methods=['POST'])
def scrape_jobs():
    """Start a job scraping task"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        
        keywords = data.get('keywords')
        location = data.get('location')
        
        if not keywords or not location:
            return jsonify({
                'error': 'keywords and location are required fields'
            }), 400
        
        # Optional parameters
        tpr = data.get('tpr', 3600)  # Default to 1 hour
        storage = data.get('storage')  # Optional storage state
        
        # Generate unique job ID
        job_id = str(uuid.uuid4())
        
        # Initialize job status
        job_status[job_id] = {
            'status': 'queued',
            'created_at': time.time(),
            'progress': 0
        }
        
        # Start background job
        thread = threading.Thread(
            target=run_scraping_job,
            args=(job_id, keywords, location, tpr, storage)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'job_id': job_id,
            'status': 'queued',
            'message': 'Scraping job started',
            'parameters': {
                'keywords': keywords,
                'location': location,
                'tpr': tpr
            }
        }), 202
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@scraper_bp.route('/status/<job_id>', methods=['GET'])
def get_job_status(job_id):
    """Get the status of a scraping job"""
    try:
        if job_id not in job_status:
            return jsonify({'error': 'Job not found'}), 404
        
        status_info = job_status[job_id].copy()
        
        # Add result if job is completed
        if status_info['status'] == 'completed' and job_id in job_results:
            status_info['result'] = job_results[job_id]
        elif status_info['status'] == 'failed' and job_id in job_results:
            status_info['result'] = job_results[job_id]
        
        return jsonify(status_info), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@scraper_bp.route('/result/<job_id>', methods=['GET'])
def get_job_result(job_id):
    """Get the result of a completed scraping job"""
    try:
        if job_id not in job_status:
            return jsonify({'error': 'Job not found'}), 404
        
        if job_status[job_id]['status'] != 'completed':
            return jsonify({
                'error': 'Job not completed yet',
                'status': job_status[job_id]['status']
            }), 400
        
        if job_id not in job_results:
            return jsonify({'error': 'Job result not available'}), 404
        
        return jsonify(job_results[job_id]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@scraper_bp.route('/jobs/sync', methods=['POST'])
def scrape_jobs_sync():
    """Synchronous job scraping for immediate results (use with caution)"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        
        keywords = data.get('keywords')
        location = data.get('location')
        
        if not keywords or not location:
            return jsonify({
                'error': 'keywords and location are required fields'
            }), 400
        
        # Optional parameters
        tpr = data.get('tpr', 3600)
        storage = data.get('storage')
        
        # Initialize scraper service
        scraper = LinkedInScraperService()
        
        # Run scraping synchronously
        result = scraper.scrape_jobs(keywords, location, tpr, storage)
        
        if result.get('success'):
            return jsonify(result), 200
        else:
            return jsonify(result), 500
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500