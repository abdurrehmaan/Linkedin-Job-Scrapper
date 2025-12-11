from flask import Blueprint, jsonify, request
import json
import os
from pathlib import Path
from datetime import datetime

jobs_bp = Blueprint('jobs', __name__, url_prefix='/api/jobs')

def get_data_directory():
    """Get the data directory path"""
    return Path("data")

def load_jobs_from_file(file_path):
    """Load jobs from a JSON file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading file {file_path}: {str(e)}")
        return []

def get_all_job_files():
    """Get all job JSON files from data directory"""
    data_dir = get_data_directory()
    if not data_dir.exists():
        return []
    
    job_files = []
    for file_path in data_dir.glob("linkedin_jobs_*.json"):
        try:
            # Extract timestamp from filename
            filename = file_path.stem
            timestamp_str = filename.replace("linkedin_jobs_", "")
            timestamp = datetime.strptime(timestamp_str, "%Y%m%d_%H%M%S")
            
            job_files.append({
                'file_path': str(file_path),
                'filename': file_path.name,
                'timestamp': timestamp.isoformat(),
                'created_at': timestamp_str
            })
        except Exception as e:
            print(f"Error processing file {file_path}: {str(e)}")
            continue
    
    # Sort by timestamp (newest first)
    job_files.sort(key=lambda x: x['timestamp'], reverse=True)
    return job_files

@jobs_bp.route('', methods=['GET'])
def get_all_jobs():
    """Get all scraped jobs"""
    try:
        # Query parameters
        limit = request.args.get('limit', type=int)
        offset = request.args.get('offset', 0, type=int)
        file_filter = request.args.get('file')  # Specific file to load
        
        all_jobs = []
        files_loaded = []
        
        if file_filter:
            # Load from specific file
            data_dir = get_data_directory()
            file_path = data_dir / file_filter
            if file_path.exists():
                jobs = load_jobs_from_file(file_path)
                all_jobs.extend(jobs)
                files_loaded.append(file_filter)
        else:
            # Load from all files
            job_files = get_all_job_files()
            for file_info in job_files:
                jobs = load_jobs_from_file(file_info['file_path'])
                all_jobs.extend(jobs)
                files_loaded.append(file_info['filename'])
        
        # Apply pagination
        total_jobs = len(all_jobs)
        if limit:
            end_index = offset + limit
            paginated_jobs = all_jobs[offset:end_index]
        else:
            paginated_jobs = all_jobs[offset:]
        
        return jsonify({
            'jobs': paginated_jobs,
            'total_count': total_jobs,
            'returned_count': len(paginated_jobs),
            'offset': offset,
            'limit': limit,
            'files_loaded': files_loaded
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@jobs_bp.route('/files', methods=['GET'])
def get_job_files():
    """Get list of all job data files"""
    try:
        job_files = get_all_job_files()
        
        # Add file statistics
        for file_info in job_files:
            try:
                jobs = load_jobs_from_file(file_info['file_path'])
                file_info['job_count'] = len(jobs)
                file_info['file_size'] = os.path.getsize(file_info['file_path'])
            except Exception as e:
                file_info['job_count'] = 0
                file_info['file_size'] = 0
                file_info['error'] = str(e)
        
        return jsonify({
            'files': job_files,
            'total_files': len(job_files)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@jobs_bp.route('/search', methods=['GET'])
def search_jobs():
    """Search jobs by various criteria"""
    try:
        # Search parameters
        keywords = request.args.get('keywords', '').lower()
        location = request.args.get('location', '').lower()
        company = request.args.get('company', '').lower()
        title = request.args.get('title', '').lower()
        
        # Load all jobs
        all_jobs = []
        job_files = get_all_job_files()
        for file_info in job_files:
            jobs = load_jobs_from_file(file_info['file_path'])
            all_jobs.extend(jobs)
        
        # Filter jobs
        filtered_jobs = []
        for job in all_jobs:
            match = True
            
            if keywords:
                job_text = (
                    job.get('title', '').lower() +
                    job.get('company', {}).get('name', '').lower() +
                    job.get('location', '').lower() +
                    job.get('job_details', {}).get('description', '').lower()
                )
                if keywords not in job_text:
                    match = False
            
            if location and location not in job.get('location', '').lower():
                match = False
            
            if company and company not in job.get('company', {}).get('name', '').lower():
                match = False
            
            if title and title not in job.get('title', '').lower():
                match = False
            
            if match:
                filtered_jobs.append(job)
        
        return jsonify({
            'jobs': filtered_jobs,
            'total_count': len(filtered_jobs),
            'search_criteria': {
                'keywords': keywords,
                'location': location,
                'company': company,
                'title': title
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@jobs_bp.route('/stats', methods=['GET'])
def get_job_stats():
    """Get statistics about scraped jobs"""
    try:
        # Load all jobs
        all_jobs = []
        job_files = get_all_job_files()
        for file_info in job_files:
            jobs = load_jobs_from_file(file_info['file_path'])
            all_jobs.extend(jobs)
        
        if not all_jobs:
            return jsonify({
                'total_jobs': 0,
                'message': 'No jobs found'
            }), 200
        
        # Calculate statistics
        stats = {
            'total_jobs': len(all_jobs),
            'total_files': len(job_files),
            'companies': {},
            'locations': {},
            'job_titles': {},
            'date_range': {
                'earliest': None,
                'latest': None
            }
        }
        
        # Aggregate data
        for job in all_jobs:
            # Company stats
            company_name = job.get('company', {}).get('name', 'Unknown')
            stats['companies'][company_name] = stats['companies'].get(company_name, 0) + 1
            
            # Location stats
            location = job.get('location', 'Unknown')
            stats['locations'][location] = stats['locations'].get(location, 0) + 1
            
            # Job title stats
            title = job.get('title', 'Unknown')
            stats['job_titles'][title] = stats['job_titles'].get(title, 0) + 1
            
            # Date range
            scraped_at = job.get('scraped_at')
            if scraped_at:
                if not stats['date_range']['earliest'] or scraped_at < stats['date_range']['earliest']:
                    stats['date_range']['earliest'] = scraped_at
                if not stats['date_range']['latest'] or scraped_at > stats['date_range']['latest']:
                    stats['date_range']['latest'] = scraped_at
        
        # Convert to sorted lists (top 10)
        stats['top_companies'] = sorted(stats['companies'].items(), key=lambda x: x[1], reverse=True)[:10]
        stats['top_locations'] = sorted(stats['locations'].items(), key=lambda x: x[1], reverse=True)[:10]
        stats['top_job_titles'] = sorted(stats['job_titles'].items(), key=lambda x: x[1], reverse=True)[:10]
        
        # Remove the dict versions to reduce response size
        del stats['companies']
        del stats['locations']
        del stats['job_titles']
        
        return jsonify(stats), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@jobs_bp.route('/<int:job_index>', methods=['GET'])
def get_job_by_index(job_index):
    """Get a specific job by its index across all files"""
    try:
        # Load all jobs
        all_jobs = []
        job_files = get_all_job_files()
        for file_info in job_files:
            jobs = load_jobs_from_file(file_info['file_path'])
            all_jobs.extend(jobs)
        
        if job_index < 0 or job_index >= len(all_jobs):
            return jsonify({'error': 'Job index out of range'}), 404
        
        job = all_jobs[job_index]
        return jsonify({
            'job': job,
            'index': job_index,
            'total_jobs': len(all_jobs)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500