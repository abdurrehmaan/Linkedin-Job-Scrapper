#!/usr/bin/env python3
"""
Simple HTTP test using urllib
"""

import urllib.request
import urllib.parse
import json
import time

def test_api():
    try:
        print("Waiting 2 seconds for server to start...")
        time.sleep(2)
        
        # Test health endpoint
        print("Testing health endpoint...")
        response = urllib.request.urlopen("http://localhost:5000/api/health", timeout=10)
        data = json.loads(response.read().decode())
        print(f"✅ Health check successful: {data}")
        
        # Test scraping endpoint
        print("\nTesting scraping endpoint...")
        post_data = {
            "keywords": "Python Developer",
            "location": "Islamabad, Pakistan", 
            "tpr": 3600
        }
        
        data = json.dumps(post_data).encode('utf-8')
        req = urllib.request.Request(
            "http://localhost:5000/api/scrape/jobs",
            data=data,
            headers={'Content-Type': 'application/json'}
        )
        
        response = urllib.request.urlopen(req, timeout=10)
        result = json.loads(response.read().decode())
        print(f"✅ Scraping endpoint successful: {result}")
        
        # Test job status if we got a job_id
        if 'job_id' in result:
            job_id = result['job_id']
            print(f"\nTesting job status for {job_id}...")
            
            for i in range(5):
                time.sleep(2)
                try:
                    status_response = urllib.request.urlopen(f"http://localhost:5000/api/scrape/status/{job_id}", timeout=10)
                    status_data = json.loads(status_response.read().decode())
                    print(f"   Status: {status_data.get('status')} - Progress: {status_data.get('progress', 0)}%")
                    
                    if status_data.get('status') in ['completed', 'failed']:
                        break
                except Exception as e:
                    print(f"   Status check error: {e}")
                    break
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_api()