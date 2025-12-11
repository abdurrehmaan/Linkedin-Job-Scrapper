import requests
import json

def test_endpoints():
    base_url = "http://localhost:5001"
    
    print("🔍 Testing Flask API Endpoints")
    print("=" * 40)
    
    # Test health endpoint
    try:
        print("1. Testing /api/health...")
        response = requests.get(f"{base_url}/api/health", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   Response: {response.json()}")
        else:
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
    
    # Test jobs endpoint GET
    try:
        print("\n2. Testing GET /api/jobs...")
        response = requests.get(f"{base_url}/api/jobs", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   Response: {response.json()}")
        else:
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
    
    # Test jobs endpoint POST
    try:
        print("\n3. Testing POST /api/jobs...")
        payload = {
            "keywords": "Python Developer",
            "location": "Pakistan",
            "time_period": 3600
        }
        response = requests.post(
            f"{base_url}/api/jobs", 
            json=payload, 
            timeout=10
        )
        print(f"   Status: {response.status_code}")
        if response.status_code in [200, 202]:
            result = response.json()
            print(f"   Success: {result.get('success', 'N/A')}")
            print(f"   Jobs Count: {result.get('jobs_count', 'N/A')}")
            print(f"   Message: {result.get('message', 'N/A')}")
        else:
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"   ❌ Failed: {e}")

if __name__ == "__main__":
    test_endpoints()