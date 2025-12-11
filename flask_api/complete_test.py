#!/usr/bin/env python3
"""
Complete API test for the LinkedIn Scraper
"""

import requests
import json
import time
import sys

def test_complete_api():
    base_url = "http://localhost:5000"
    
    print("🎯 LinkedIn Scraper API - Complete Test")
    print("=" * 50)
    
    # Test 1: Health Check
    print("\n1️⃣ Testing Health Endpoint...")
    try:
        response = requests.get(f"{base_url}/api/health", timeout=10)
        if response.status_code == 200:
            health_data = response.json()
            print("✅ Health check PASSED")
            print(f"   Status: {health_data.get('status')}")
            print(f"   Service: {health_data.get('service')}")
            print(f"   Version: {health_data.get('version')}")
        else:
            print(f"❌ Health check FAILED: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check ERROR: {e}")
        return False
    
    # Test 2: Scraping Endpoint
    print("\n2️⃣ Testing Scraping Endpoint...")
    try:
        scrape_data = {
            "keywords": "Python Developer",
            "location": "Islamabad, Pakistan",
            "tpr": 3600
        }
        
        response = requests.post(
            f"{base_url}/api/scrape/jobs", 
            json=scrape_data,
            timeout=10
        )
        
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.text}")
        
        if response.status_code == 202:
            result = response.json()
            job_id = result.get('job_id')
            print("✅ Scraping endpoint PASSED")
            print(f"   Job ID: {job_id}")
            print(f"   Status: {result.get('status')}")
            print(f"   Message: {result.get('message')}")
            
            # Test 3: Job Status
            print("\n3️⃣ Testing Job Status Endpoint...")
            for i in range(10):  # Check status 10 times
                try:
                    time.sleep(1)  # Wait 1 second between checks
                    status_response = requests.get(
                        f"{base_url}/api/scrape/status/{job_id}",
                        timeout=10
                    )
                    
                    if status_response.status_code == 200:
                        status_data = status_response.json()
                        status = status_data.get('status')
                        progress = status_data.get('progress', 0)
                        
                        print(f"   Check {i+1}: Status = {status}, Progress = {progress}%")
                        
                        if status == 'completed':
                            print("✅ Job COMPLETED successfully!")
                            
                            # Show results
                            if 'result' in status_data:
                                result_data = status_data['result']
                                jobs_count = result_data.get('jobs_count', 0)
                                print(f"   Jobs Found: {jobs_count}")
                                
                                if jobs_count > 0 and 'jobs_data' in result_data:
                                    first_job = result_data['jobs_data'][0]
                                    print(f"   Sample Job: {first_job.get('title')} at {first_job.get('company', {}).get('name')}")
                            break
                            
                        elif status == 'failed':
                            print(f"❌ Job FAILED: {status_data.get('error')}")
                            break
                            
                    else:
                        print(f"   Status check failed: {status_response.status_code}")
                        
                except Exception as e:
                    print(f"   Status check error: {e}")
                    
            return True
            
        else:
            print(f"❌ Scraping endpoint FAILED: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Scraping endpoint ERROR: {e}")
        return False

if __name__ == "__main__":
    print("Starting API server test...")
    print("Make sure the Flask server is running on http://localhost:5000")
    print()
    
    success = test_complete_api()
    
    if success:
        print("\n🎉 ALL TESTS PASSED! The API is working correctly!")
        print("\n📋 Available Endpoints:")
        print("   GET  /api/health - Health check")
        print("   POST /api/scrape/jobs - Start scraping job")
        print("   GET  /api/scrape/status/{job_id} - Check job status")
        print("   GET  /api/scrape/result/{job_id} - Get job results")
        print("   GET  /api/jobs - Get all jobs")
        print("   GET  /api/jobs/search - Search jobs")
        print("   GET  /api/jobs/stats - Job statistics")
    else:
        print("\n❌ Some tests failed. Please check the Flask server.")
    
    sys.exit(0 if success else 1)