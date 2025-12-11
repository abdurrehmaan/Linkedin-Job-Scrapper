import logging
import os
from datetime import datetime
from pathlib import Path

def setup_logging(log_dir="logs", log_level=logging.INFO):
    """Setup application logging"""
    log_dir_path = Path(log_dir)
    log_dir_path.mkdir(exist_ok=True)
    
    # Create log file with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    log_file = log_dir_path / f"flask_api_{timestamp}.log"
    
    # Configure logging
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)

def validate_scrape_params(data):
    """Validate scraping parameters"""
    errors = []
    
    if not data:
        errors.append("Request body is required")
        return errors
    
    # Required fields
    if not data.get('keywords'):
        errors.append("'keywords' field is required")
    
    if not data.get('location'):
        errors.append("'location' field is required")
    
    # Optional field validation
    tpr = data.get('tpr')
    if tpr is not None:
        if not isinstance(tpr, int) or tpr <= 0:
            errors.append("'tpr' must be a positive integer")
    
    return errors

def format_job_response(jobs_data, total_count=None, **kwargs):
    """Format job data response"""
    response = {
        'jobs': jobs_data,
        'count': len(jobs_data)
    }
    
    if total_count is not None:
        response['total_count'] = total_count
    
    # Add any additional metadata
    response.update(kwargs)
    
    return response

def get_file_info(file_path):
    """Get file information"""
    path = Path(file_path)
    if not path.exists():
        return None
    
    stat = path.stat()
    return {
        'name': path.name,
        'size': stat.st_size,
        'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
        'created': datetime.fromtimestamp(stat.st_ctime).isoformat()
    }