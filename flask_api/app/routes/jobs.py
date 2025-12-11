"""
Jobs Route - Optimized LinkedIn job scraping with caching and performance improvements
"""

from flask import Blueprint, request, jsonify
import logging
import os
import sys
import json
import time
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from functools import lru_cache
import threading

# Add parent directory to path to import li_diag
current_dir = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(current_dir))

logger = logging.getLogger(__name__)
jobs_bp = Blueprint('jobs', __name__)

# In-memory cache for recent searches
cache = {}
cache_lock = threading.Lock()
CACHE_DURATION = 600  # 10 minutes

def get_time_readable(seconds):
    """Convert seconds to human readable format"""
    if seconds < 60:
        return f"{seconds} seconds"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes} minute{'s' if minutes != 1 else ''}"
    elif seconds < 86400:
        hours = seconds // 3600
        return f"{hours} hour{'s' if hours != 1 else ''}"
    else:
        days = seconds // 86400
        return f"{days} day{'s' if days != 1 else ''}"

def get_cache_key(keywords, location, time_period):
    """Generate cache key for search parameters"""
    search_string = f"{keywords.lower()}:{location.lower()}:{time_period}"
    return hashlib.md5(search_string.encode()).hexdigest()

def get_cached_result(cache_key):
    """Get cached result if available and not expired"""
    with cache_lock:
        if cache_key in cache:
            cached_data = cache[cache_key]
            age = datetime.now().timestamp() - cached_data['timestamp']
            if age < CACHE_DURATION:
                logger.info(f"Cache hit for key: {cache_key[:8]}... (age: {age:.1f}s)")
                return cached_data['result']
            else:
                # Remove expired cache
                del cache[cache_key]
                logger.info(f"Cache expired for key: {cache_key[:8]}...")
    return None

def set_cached_result(cache_key, result):
    """Cache the result"""
    with cache_lock:
        cache[cache_key] = {
            'result': result,
            'timestamp': datetime.now().timestamp()
        }
        logger.info(f"Cached result for key: {cache_key[:8]}...")

def clean_old_cache():
    """Clean expired cache entries"""
    with cache_lock:
        current_time = datetime.now().timestamp()
        expired_keys = [
            key for key, data in cache.items()
            if current_time - data['timestamp'] > CACHE_DURATION
        ]
        for key in expired_keys:
            del cache[key]
        if expired_keys:
            logger.info(f"Cleaned {len(expired_keys)} expired cache entries")

@lru_cache(maxsize=1)
def import_li_diag():
    """Import li_diag module with caching"""
    try:
        import li_diag
        return li_diag
    except ImportError as e:
        logger.error(f"Failed to import li_diag: {e}")
        return None

@jobs_bp.route('/jobs', methods=['POST'])
def scrape_linkedin_jobs():
    """
    Optimized LinkedIn job scraping endpoint with caching and performance improvements
    
    POST /api/jobs
    {
        "keywords": "MERN Stack",
        "location": "Pakistan", 
        "time_period": 3600
    }
    """
    start_time = time.time()
    
    try:
        # Clean old cache entries periodically
        clean_old_cache()
        
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                "success": False,
                "error": "No JSON data provided",
                "usage": {
                    "keywords": "required - job search keywords",
                    "location": "required - location to search", 
                    "time_period": "optional - time in seconds (default: 3600)"
                }
            }), 400
        
        # Extract and validate parameters
        keywords = data.get('keywords', '').strip()
        location = data.get('location', '').strip()
        time_period = data.get('time_period', 3600)
        
        if not keywords:
            return jsonify({
                "success": False,
                "error": "Keywords parameter is required",
                "example": "MERN Stack, Python Developer, etc."
            }), 400
            
        if not location:
            return jsonify({
                "success": False,
                "error": "Location parameter is required",
                "example": "Pakistan, Islamabad, Lahore, etc."
            }), 400
        
        # Validate time_period
        try:
            time_period = int(time_period)
            time_period = max(60, min(time_period, 604800))  # Clamp between 1 minute and 1 week
        except (ValueError, TypeError):
            time_period = 3600
        
        time_readable = get_time_readable(time_period)
        
        # Check cache first
        cache_key = get_cache_key(keywords, location, time_period)
        cached_result = get_cached_result(cache_key)
        
        if cached_result:
            cached_result['source'] = 'cache'
            cached_result['response_time'] = f"{(time.time() - start_time):.2f}s"
            cached_result['cached'] = True
            return jsonify(cached_result), 200
        
        logger.info(f"Starting LinkedIn scraping - Keywords: '{keywords}', Location: '{location}', Time: {time_period}s ({time_readable})")
        
        # Import li_diag (cached)
        li_diag = import_li_diag()
        if not li_diag:
            return jsonify({
                "success": False,
                "error": "LinkedIn scraper module not available",
                "details": "li_diag.py could not be imported"
            }), 500
        
        # Perform scraping with optimizations
        result = perform_optimized_scraping(li_diag, keywords, location, time_period, time_readable)
        
        # Add performance metrics
        result['response_time'] = f"{(time.time() - start_time):.2f}s"
        result['cached'] = False
        result['source'] = 'live_scraping'
        
        # Cache the result for future requests
        set_cached_result(cache_key, result)
        
        return jsonify(result), 200
                
    except Exception as e:
        logger.error(f"Error in jobs endpoint: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Internal server error: {str(e)}",
            "jobs_count": 0,
            "jobs": [],
            "response_time": f"{(time.time() - start_time):.2f}s"
        }), 500

def perform_optimized_scraping(li_diag, keywords, location, time_period, time_readable):
    """Perform optimized scraping with fallback strategies"""
    original_dir = os.getcwd()
    scraped_jobs = []
    
    try:
        # Change to scraper directory
        os.chdir(current_dir)
        
        # Strategy 1: Try exact search first
        logger.info("Strategy 1: Exact search...")
        li_diag.main(keywords=keywords, location=location, tpr=time_period)
        
        json_files = list(Path(".").glob("linkedin_jobs_*.json"))
        
        # Strategy 2: If no results and time_period is short, try longer period
        if not json_files and time_period < 86400:
            logger.info("Strategy 2: Trying 24 hours...")
            li_diag.main(keywords=keywords, location=location, tpr=86400)
            json_files = list(Path(".").glob("linkedin_jobs_*.json"))
        
        # Strategy 3: If still no results, try broader keywords
        if not json_files and not any(word in keywords.lower() for word in ['developer', 'engineer', 'programmer']):
            broader_keywords = f"{keywords} Developer"
            logger.info(f"Strategy 3: Trying broader keywords: '{broader_keywords}'...")
            li_diag.main(keywords=broader_keywords, location=location, tpr=86400)
            json_files = list(Path(".").glob("linkedin_jobs_*.json"))
        
        # Process results
        if json_files:
            latest_file = max(json_files, key=lambda p: p.stat().st_mtime)
            
            with open(latest_file, 'r', encoding='utf-8') as f:
                scraped_jobs = json.load(f)
            
            # Clean up the file
            latest_file.unlink()
            
            # Optimize job data (remove unnecessary fields for faster response)
            optimized_jobs = optimize_job_data(scraped_jobs)
            
            result = {
                "success": True,
                "jobs_count": len(optimized_jobs),
                "jobs": optimized_jobs,
                "time_filter": {
                    "seconds": time_period,
                    "readable": time_readable,
                    "description": f"Jobs posted in the last {time_readable}"
                },
                "search_params": {
                    "keywords": keywords,
                    "location": location,
                    "time_period_seconds": time_period,
                    "time_period_readable": time_readable
                },
                "scraped_at": datetime.now().isoformat(),
                "message": f"Found {len(optimized_jobs)} recent jobs for '{keywords}' in '{location}' posted in the last {time_readable}"
            }
        else:
            result = {
                "success": True,
                "jobs_count": 0,
                "jobs": [],
                "message": f"No jobs found for '{keywords}' in '{location}' posted in the last {time_readable}",
                "time_filter": {
                    "seconds": time_period,
                    "readable": time_readable,
                    "description": f"Jobs posted in the last {time_readable}"
                },
                "search_params": {
                    "keywords": keywords,
                    "location": location,
                    "time_period_seconds": time_period,
                    "time_period_readable": time_readable
                },
                "scraped_at": datetime.now().isoformat(),
                "suggestion": "Try broader keywords or longer time period"
            }
        
        return result
        
    finally:
        os.chdir(original_dir)

def optimize_job_data(jobs):
    """Optimize job data by removing unnecessary fields and compressing data"""
    optimized = []
    
    for job in jobs:
        # Keep only essential fields for faster response
        optimized_job = {
            'id': job.get('job_id', ''),
            'title': job.get('title', ''),
            'company': {
                'name': job.get('company', {}).get('name', ''),
                'url': job.get('company', {}).get('url', '')
            },
            'location': job.get('location', ''),
            'posted_date': job.get('posted_date', {}),
            'job_link': job.get('job_link', ''),
            'description_snippet': job.get('description', '')[:200] + '...' if job.get('description', '') else '',
            'employment_type': job.get('job_details', {}).get('employment_type', ''),
            'experience_level': job.get('job_details', {}).get('experience_level', '')
        }
        
        # Only include salary if available
        salary = job.get('job_details', {}).get('salary')
        if salary:
            optimized_job['salary'] = salary
            
        optimized.append(optimized_job)
    
    return optimized
                    return jsonify({
                        "success": True,
                        "jobs_count": 0,
                        "jobs": [],
                        "message": f"No jobs found for '{keywords}' in '{location}' posted in the last {time_readable}. Tried broader search with no results.",
                        "time_filter": {
                            "seconds": time_period,
                            "readable": time_readable,
                            "description": f"Jobs posted in the last {time_readable}"
                        },
                        "search_params": {
                            "keywords": keywords,
                            "location": location,
                            "time_period_seconds": time_period,
                            "time_period_readable": time_readable
                        },
                        "scraped_at": datetime.now().isoformat(),
                        "retry_attempts": ["24 hours", "broader keywords"]
                    }), 200
            
            # Get the most recent file
            latest_file = max(json_files, key=lambda p: p.stat().st_mtime)
            
            logger.info(f"Reading scraped data from: {latest_file}")
            
            # Read the scraped data
            with open(latest_file, 'r', encoding='utf-8') as f:
                scraped_jobs = json.load(f)
            
            # Move the file to results directory with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            new_filename = f"jobs_{keywords.replace(' ', '_')}_{location.replace(' ', '_')}_{timestamp}.json"
            new_path = results_dir / new_filename
            
            # Copy the file to results directory
            with open(new_path, 'w', encoding='utf-8') as f:
                json.dump(scraped_jobs, f, indent=2, ensure_ascii=False)
            
            # Remove the original file
            latest_file.unlink()
            
            logger.info(f"Successfully scraped {len(scraped_jobs)} jobs, saved to {new_path}")
            
            # Determine if we used fallback searches
            search_used = keywords
            time_used = time_period
            fallback_used = False
            
            # Check if we had to use broader search
            if len(scraped_jobs) > 0:
                if time_period < 86400 and "24 hours" in str(new_path):
                    time_used = 86400
                    fallback_used = True
                if keywords.lower() not in ["developer", "engineer"] and "Developer" in str(new_path):
                    search_used = "Developer"
                    fallback_used = True
            
            response_message = f"Found {len(scraped_jobs)} recent jobs for '{keywords}' in '{location}'"
            if fallback_used:
                response_message += f" (used fallback search: '{search_used}', {get_time_readable(time_used)})"
            else:
                response_message += f" posted in the last {time_readable}"
            
            return jsonify({
                "success": True,
                "jobs_count": len(scraped_jobs),
                "jobs": scraped_jobs,
                "time_filter": {
                    "seconds": time_period,
                    "readable": time_readable,
                    "description": f"Jobs posted in the last {time_readable}",
                    "actual_time_used": time_used if fallback_used else time_period
                },
                "search_params": {
                    "keywords": keywords,
                    "location": location,
                    "time_period_seconds": time_period,
                    "time_period_readable": time_readable,
                    "actual_keywords_used": search_used if fallback_used else keywords,
                    "fallback_used": fallback_used
                },
                "scraped_at": datetime.now().isoformat(),
                "file_saved": str(new_path),
                "message": response_message
            }), 200
                
        except Exception as scrape_error:
            logger.error(f"Error during scraping: {str(scrape_error)}")
            return jsonify({
                "success": False,
                "error": f"Scraping failed: {str(scrape_error)}",
                "jobs_count": 0,
                "jobs": [],
                "search_params": {
                    "keywords": keywords,
                    "location": location,
                    "time_period": time_period
                }
            }), 500
            
        finally:
            # Restore original working directory
            os.chdir(original_dir)
                
    except Exception as e:
        logger.error(f"Error in jobs endpoint: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Internal server error: {str(e)}",
            "jobs_count": 0,
            "jobs": []
        }), 500

@jobs_bp.route('/jobs', methods=['GET'])
def jobs_info():
    """Get information about the jobs endpoint"""
    return jsonify({
        "endpoint": "POST /api/jobs",
        "description": "Scrape LinkedIn jobs using real li_diag.py scraper",
        "parameters": {
            "keywords": {
                "type": "string",
                "required": True,
                "description": "Job search keywords",
                "examples": ["MERN Stack", "Python Developer", "Full Stack Developer"]
            },
            "location": {
                "type": "string", 
                "required": True,
                "description": "Location to search jobs",
                "examples": ["Pakistan", "Islamabad, Pakistan", "Lahore, Pakistan"]
            },
            "time_period": {
                "type": "integer",
                "required": False,
                "default": 3600,
                "description": "Time period in seconds for recent jobs (3600 = last 1 hour)",
                "examples": [
                    {"value": 3600, "description": "Last 1 hour"},
                    {"value": 7200, "description": "Last 2 hours"}, 
                    {"value": 86400, "description": "Last 24 hours"},
                    {"value": 604800, "description": "Last 7 days"}
                ]
            }
        },
        "example_request": {
            "keywords": "MERN Stack",
            "location": "Pakistan",
            "time_period": 3600
        },
        "response_format": {
            "success": "boolean",
            "jobs_count": "integer", 
            "jobs": "array of job objects",
            "search_params": "object with search parameters",
            "scraped_at": "ISO timestamp",
            "file_saved": "path to saved JSON file"
        }
    }), 200