#!/usr/bin/env python3
"""
Quick test of the /api/jobs endpoint
"""
import requests
import json
import time
import threading
import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def start_server():
    """Start the Flask server in a separate thread"""
    try:
        from app import create_app
        app = create_app()
        app.run(host='127.0.0.1', port=5001, debug=False, use_reloader=False)
    except Exception as e:
        print(f"❌ Server error: {e}")

def test_api():
    """Test the API endpoints"""
    base_url = "http://localhost:5001"
    
    # Wait for server to start
    print("⏱️  Waiting for server to start...")
    time.sleep(3)
    
    # Test health endpoint
    print("\n🔍 Testing /api/health...")
    try:
        response = requests.get(f"{base_url}/api/health", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   ✅ Health check: {response.json()}")
        else:
            print(f"   ❌ Health check failed: {response.text}")
    except Exception as e:
        print(f"   ❌ Health check error: {e}")
        return
    
    # Test GET /api/jobs
    print("\n🔍 Testing GET /api/jobs...")
    try:
        response = requests.get(f"{base_url}/api/jobs", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   ✅ GET jobs: {response.json()}")
    except Exception as e:
        print(f"   ❌ GET jobs error: {e}")
    
    # Test POST /api/jobs with a simple request
    print("\n🔍 Testing POST /api/jobs...")
    payload = {
        "keywords": "Python",
        "location": "Pakistan",
        "time_period": 86400  # 24 hours to get more results
    }
    
    try:
        print(f"   📤 Sending: {json.dumps(payload)}")
        response = requests.post(
            f"{base_url}/api/jobs",
            json=payload,
            timeout=120  # 2 minutes timeout
        )
        print(f"   📥 Status: {response.status_code}")
        
        if response.status_code in [200, 202]:
            result = response.json()
            print(f"   ✅ Success: {result.get('success')}")
            print(f"   📊 Jobs found: {result.get('jobs_count', 0)}")
            print(f"   💬 Message: {result.get('message', '')}")
            
            if result.get('jobs_count', 0) > 0:
                print(f"   📋 First job title: {result['jobs'][0].get('title', 'N/A')}")
        else:
            print(f"   ❌ POST jobs failed: {response.text}")
            
    except requests.exceptions.Timeout:
        print(f"   ⏰ Request timed out (this is normal for scraping)")
    except Exception as e:
        print(f"   ❌ POST jobs error: {e}")

if __name__ == "__main__":
    print("🚀 Starting Flask Server Test")
    print("=" * 40)
    
    # Start server in background thread
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    
    # Test the API
    test_api()
    
    print("\n✅ Test completed!")
    print("💡 If the tests failed, check:")
    print("   1. Server logs for errors")
    print("   2. li_diag.py is working properly") 
    print("   3. All dependencies are installed")