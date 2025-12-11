"""
Demo: LinkedIn Jobs API Time Filtering
Shows how time_period parameter works
"""

import requests
import json

def demo_time_filtering():
    """Demonstrate the time filtering feature"""
    
    print("🕐 LinkedIn Jobs API - Time Filtering Demo")
    print("=" * 50)
    
    base_url = "http://localhost:5001"
    
    # Different time periods to demonstrate
    time_examples = [
        {
            "seconds": 3600,
            "description": "Last 1 hour",
            "note": "Most recent jobs only"
        },
        {
            "seconds": 7200, 
            "description": "Last 2 hours",
            "note": "Slightly more jobs"
        },
        {
            "seconds": 86400,
            "description": "Last 24 hours (1 day)",
            "note": "Many more jobs"
        }
    ]
    
    print("\n📋 Time Period Examples:")
    for example in time_examples:
        print(f"   • {example['seconds']} seconds = {example['description']}")
        print(f"     {example['note']}")
    
    print(f"\n🔍 Testing with MERN Stack jobs in Pakistan...")
    
    # Test the API call format
    test_payload = {
        "keywords": "MERN Stack",
        "location": "Pakistan",
        "time_period": 3600  # Last 1 hour
    }
    
    print(f"\n📤 API Request Format:")
    print(f"   POST {base_url}/api/jobs")
    print(f"   Content-Type: application/json")
    print(f"   Body: {json.dumps(test_payload, indent=8)}")
    
    print(f"\n📥 Expected Response Format:")
    expected_response = {
        "success": True,
        "jobs_count": "number",
        "jobs": ["array of job objects"],
        "time_filter": {
            "seconds": 3600,
            "readable": "1 hour",
            "description": "Jobs posted in the last 1 hour"
        },
        "search_params": {
            "keywords": "MERN Stack",
            "location": "Pakistan", 
            "time_period_seconds": 3600,
            "time_period_readable": "1 hour"
        },
        "message": "Found X recent jobs for 'MERN Stack' in 'Pakistan' posted in the last 1 hour"
    }
    
    print(json.dumps(expected_response, indent=4))
    
    print(f"\n🎯 Key Points:")
    print(f"   • time_period: 3600 = exactly 1 hour")
    print(f"   • API converts seconds to readable format")
    print(f"   • LinkedIn filters jobs by posting time")
    print(f"   • Response shows both seconds and readable time")
    print(f"   • Shorter time periods = more recent jobs only")

def test_actual_api():
    """Test the actual API to show it works"""
    
    print(f"\n\n🧪 Live API Test")
    print("=" * 30)
    
    base_url = "http://localhost:5001"
    
    # Test health first
    try:
        print("1. Testing health endpoint...")
        health = requests.get(f"{base_url}/api/health", timeout=5)
        print(f"   ✅ Health: {health.json()}")
    except Exception as e:
        print(f"   ❌ Health check failed: {e}")
        return
    
    # Test the jobs endpoint with 1 hour filter
    print(f"\n2. Testing jobs with 1 hour filter...")
    
    payload = {
        "keywords": "Python Developer",
        "location": "Pakistan", 
        "time_period": 3600
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/jobs",
            json=payload,
            timeout=60
        )
        
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Success!")
            print(f"   📊 Jobs found: {result['jobs_count']}")
            
            if 'time_filter' in result:
                tf = result['time_filter']
                print(f"   🕐 Time filter: {tf['readable']} ({tf['seconds']} seconds)")
                print(f"   📝 Description: {tf['description']}")
            
            print(f"   💬 Message: {result.get('message', '')}")
            
        else:
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Test failed: {e}")

if __name__ == "__main__":
    demo_time_filtering()
    test_actual_api()
    
    print(f"\n\n✅ Summary:")
    print(f"   The API now properly handles time filtering:")
    print(f"   • 3600 seconds = Last 1 hour ← This is what you wanted!")
    print(f"   • Shows both seconds and human-readable format")
    print(f"   • Filters LinkedIn jobs by posting time")
    print(f"   • Clear messaging about time periods")