#!/usr/bin/env python3
"""
Simple test script for the scraping API
"""

import requests
import json
import time

def test_scraping_api():
    base_url = "http://localhost:5000"
    
    print("🔍 Testing LinkedIn Scraper API...")
    
    # Test health endpoint
    print("\n1. Testing health endpoint...")
    try:
        response = requests.get(f"{base_url}/api/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return
    
    # Test scraping endpoint (async)
    print("\n2. Testing async scraping endpoint...")
    try:
        data = {
            "keywords": "Python Developer",
            "location": "Islamabad, Pakistan",
            "tpr": 3600
        }
        
        response = requests.post(f"{base_url}/api/scrape/jobs", json=data)
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.json()}")
        
        if response.status_code == 202:
            job_data = response.json()
            job_id = job_data.get('job_id')
            print(f"✅ Scraping job started with ID: {job_id}")
            
            # Monitor job status
            print("\n3. Monitoring job status...")
            for i in range(5):  # Check 5 times
                status_response = requests.get(f"{base_url}/api/scrape/status/{job_id}")
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    print(f"   Status: {status_data.get('status')} - Progress: {status_data.get('progress', 0)}%")
                    
                    if status_data.get('status') in ['completed', 'failed']:
                        break
                    
                time.sleep(3)
        else:
            print(f"❌ Scraping request failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Scraping test error: {e}")
    
    # Test jobs endpoint
    print("\n4. Testing jobs endpoint...")
    try:
        response = requests.get(f"{base_url}/api/jobs")
        if response.status_code == 200:
            jobs_data = response.json()
            print(f"✅ Jobs endpoint working")
            print(f"   Total jobs: {jobs_data.get('total_count', 0)}")
        else:
            print(f"❌ Jobs endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Jobs endpoint error: {e}")

if __name__ == "__main__":
    test_scraping_api()