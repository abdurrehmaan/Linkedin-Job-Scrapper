#!/usr/bin/env python3
"""
Test client for LinkedIn Scraper API
Demonstrates how to use the API endpoints
"""

import requests
import json
import time
import sys

class ScraperAPIClient:
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def health_check(self):
        """Check if the API is healthy"""
        try:
            response = self.session.get(f"{self.base_url}/api/health")
            return response.json() if response.status_code == 200 else None
        except Exception as e:
            print(f"Health check failed: {e}")
            return None
    
    def start_scraping_job(self, keywords, location, tpr=3600):
        """Start an asynchronous scraping job"""
        try:
            data = {
                "keywords": keywords,
                "location": location,
                "tpr": tpr
            }
            response = self.session.post(
                f"{self.base_url}/api/scrape/jobs",
                json=data
            )
            return response.json() if response.status_code == 202 else None
        except Exception as e:
            print(f"Failed to start scraping job: {e}")
            return None
    
    def get_job_status(self, job_id):
        """Get the status of a scraping job"""
        try:
            response = self.session.get(f"{self.base_url}/api/scrape/status/{job_id}")
            return response.json() if response.status_code == 200 else None
        except Exception as e:
            print(f"Failed to get job status: {e}")
            return None
    
    def wait_for_job_completion(self, job_id, max_wait=300):
        """Wait for a job to complete"""
        start_time = time.time()
        while time.time() - start_time < max_wait:
            status = self.get_job_status(job_id)
            if not status:
                return None
            
            print(f"Job status: {status.get('status')} - Progress: {status.get('progress', 0)}%")
            
            if status.get('status') == 'completed':
                return status
            elif status.get('status') == 'failed':
                print(f"Job failed: {status.get('error')}")
                return status
            
            time.sleep(5)  # Wait 5 seconds before checking again
        
        print("Job timed out")
        return None
    
    def scrape_jobs_sync(self, keywords, location, tpr=3600):
        """Run synchronous scraping (blocking)"""
        try:
            data = {
                "keywords": keywords,
                "location": location,
                "tpr": tpr
            }
            response = self.session.post(
                f"{self.base_url}/api/scrape/jobs/sync",
                json=data
            )
            return response.json()
        except Exception as e:
            print(f"Synchronous scraping failed: {e}")
            return None
    
    def get_all_jobs(self, limit=None, offset=0):
        """Get all scraped jobs"""
        try:
            params = {"offset": offset}
            if limit:
                params["limit"] = limit
            
            response = self.session.get(f"{self.base_url}/api/jobs", params=params)
            return response.json() if response.status_code == 200 else None
        except Exception as e:
            print(f"Failed to get jobs: {e}")
            return None
    
    def search_jobs(self, **search_params):
        """Search jobs by criteria"""
        try:
            response = self.session.get(f"{self.base_url}/api/jobs/search", params=search_params)
            return response.json() if response.status_code == 200 else None
        except Exception as e:
            print(f"Failed to search jobs: {e}")
            return None
    
    def get_job_stats(self):
        """Get job statistics"""
        try:
            response = self.session.get(f"{self.base_url}/api/jobs/stats")
            return response.json() if response.status_code == 200 else None
        except Exception as e:
            print(f"Failed to get job stats: {e}")
            return None

def main():
    """Main test function"""
    client = ScraperAPIClient()
    
    # Health check
    print("1. Checking API health...")
    health = client.health_check()
    if health:
        print(f"✓ API is healthy: {health}")
    else:
        print("✗ API is not responding")
        return
    
    # Get command line arguments or use defaults
    keywords = sys.argv[1] if len(sys.argv) > 1 else "AI/ML Engineer"
    location = sys.argv[2] if len(sys.argv) > 2 else "Islamabad, Pakistan"
    
    print(f"\n2. Starting scraping job...")
    print(f"   Keywords: {keywords}")
    print(f"   Location: {location}")
    
    # Start scraping job
    job_response = client.start_scraping_job(keywords, location)
    if not job_response:
        print("✗ Failed to start scraping job")
        return
    
    job_id = job_response.get('job_id')
    print(f"✓ Job started with ID: {job_id}")
    
    # Wait for completion
    print(f"\n3. Waiting for job completion...")
    final_status = client.wait_for_job_completion(job_id)
    
    if final_status and final_status.get('status') == 'completed':
        print("✓ Job completed successfully!")
        
        # Get results
        result = final_status.get('result', {})
        jobs_count = result.get('jobs_count', 0)
        print(f"   Jobs found: {jobs_count}")
        
        # Show some job data
        if jobs_count > 0:
            print(f"\n4. Sample job data:")
            jobs_data = result.get('jobs_data', [])
            for i, job in enumerate(jobs_data[:3]):  # Show first 3 jobs
                print(f"   Job {i+1}: {job.get('title')} at {job.get('company', {}).get('name')}")
    else:
        print("✗ Job did not complete successfully")
        return
    
    # Get all jobs
    print(f"\n5. Getting all jobs from database...")
    all_jobs = client.get_all_jobs(limit=10)
    if all_jobs:
        print(f"✓ Total jobs in database: {all_jobs.get('total_count', 0)}")
        print(f"   Returned: {all_jobs.get('returned_count', 0)}")
    
    # Get statistics
    print(f"\n6. Getting job statistics...")
    stats = client.get_job_stats()
    if stats:
        print(f"✓ Total jobs: {stats.get('total_jobs', 0)}")
        print(f"   Top companies: {[c[0] for c in stats.get('top_companies', [])[:3]]}")
        print(f"   Top locations: {[l[0] for l in stats.get('top_locations', [])[:3]]}")

if __name__ == "__main__":
    main()