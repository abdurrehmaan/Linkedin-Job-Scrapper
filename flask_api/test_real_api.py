"""
Test the LinkedIn Jobs API with real li_diag.py scraper
"""

import requests
import json
import time

def test_jobs_api():
    """Test the /api/jobs endpoint"""
    
    base_url = "http://localhost:5001"
    
    print("🔍 Testing LinkedIn Jobs Scraper API")
    print("=" * 50)
    
    # Test health endpoint
    try:
        print("\n1. Testing Health Endpoint...")
        response = requests.get(f"{base_url}/api/health", timeout=10)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   ❌ Health check failed: {e}")
        return
    
    # Test GET /api/jobs (info endpoint)
    try:
        print("\n2. Getting API Information...")
        response = requests.get(f"{base_url}/api/jobs", timeout=10)
        print(f"   Status: {response.status_code}")
        info = response.json()
        print(f"   Description: {info['description']}")
    except Exception as e:
        print(f"   ❌ Info request failed: {e}")
    
    # Test POST /api/jobs (actual scraping)
    print("\n3. Testing Job Scraping...")
    print("   🚀 This will scrape real LinkedIn jobs using li_diag.py")
    print("   ⏱️  This may take 2-5 minutes...")
    
    job_data = {
        "keywords": "MERN Stack",
        "location": "Pakistan",
        "time_period": 3600
    }
    
    try:
        print(f"\n   📤 Request: {json.dumps(job_data, indent=6)}")
        
        start_time = time.time()
        response = requests.post(
            f"{base_url}/api/jobs",
            json=job_data,
            timeout=600  # 10 minutes timeout
        )
        end_time = time.time()
        
        print(f"\n   📥 Response Status: {response.status_code}")
        print(f"   ⏱️  Time taken: {end_time - start_time:.2f} seconds")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n   ✅ SUCCESS!")
            print(f"   📊 Jobs found: {result['jobs_count']}")
            print(f"   💾 File saved: {result.get('file_saved', 'N/A')}")
            print(f"   🕐 Scraped at: {result['scraped_at']}")
            
            # Display sample jobs
            if result['jobs_count'] > 0:
                print(f"\n   📋 Sample Jobs (showing first 3 of {result['jobs_count']}):")
                for i, job in enumerate(result['jobs'][:3], 1):
                    print(f"      {i}. {job.get('title', 'N/A')}")
                    print(f"         Company: {job.get('company', {}).get('name', 'N/A')}")
                    print(f"         Location: {job.get('location', 'N/A')}")
                    print(f"         Posted: {job.get('posted_date', {}).get('friendly', 'N/A')}")
                    print(f"         Link: {job.get('job_link', 'N/A')[:60]}...")
                    print()
            
            return result
        else:
            error_data = response.json()
            print(f"   ❌ ERROR: {error_data.get('error', 'Unknown error')}")
            
    except requests.exceptions.Timeout:
        print("   ⏰ Request timed out - scraping takes time, this is normal")
    except Exception as e:
        print(f"   ❌ Request failed: {e}")

def test_different_searches():
    """Test multiple search combinations"""
    
    searches = [
        {
            "keywords": "Python Developer",
            "location": "Islamabad, Pakistan",
            "time_period": 7200
        },
        {
            "keywords": "React Developer", 
            "location": "Lahore, Pakistan",
            "time_period": 3600
        }
    ]
    
    base_url = "http://localhost:5001"
    
    for i, search in enumerate(searches, 1):
        print(f"\n🔍 Test Search {i}: {search['keywords']} in {search['location']}")
        
        try:
            response = requests.post(
                f"{base_url}/api/jobs",
                json=search,
                timeout=600
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Found {result['jobs_count']} jobs")
            else:
                print(f"   ❌ Error: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Failed: {e}")
        
        # Wait between requests to be respectful
        if i < len(searches):
            print("   ⏸️  Waiting 30 seconds before next search...")
            time.sleep(30)

if __name__ == "__main__":
    print("🚀 LinkedIn Jobs API Tester")
    print("📝 This will test the real scraping functionality")
    print("\nMake sure the Flask server is running:")
    print("   cd flask_api")
    print("   python run.py")
    print("\n" + "=" * 60)
    
    # Main test
    test_jobs_api()
    
    # Uncomment to test multiple searches
    # print("\n" + "=" * 60)
    # test_different_searches()