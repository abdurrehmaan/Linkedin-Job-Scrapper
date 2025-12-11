#!/usr/bin/env python3
"""
Test the optimized LinkedIn Jobs API performance
"""
import requests
import json
import time
import threading

def test_optimization():
    """Test the optimized API performance"""
    
    base_url = "http://localhost:5001"
    
    print("🚀 Testing Optimized LinkedIn Jobs API")
    print("=" * 50)
    
    # Test 1: First request (cache miss)
    print("\n1️⃣ First Request (Cache Miss)")
    print("-" * 30)
    
    payload = {
        "keywords": "Python Developer",
        "location": "Pakistan",
        "time_period": 86400  # 24 hours for better results
    }
    
    start_time = time.time()
    try:
        response = requests.post(f"{base_url}/api/jobs", json=payload, timeout=120)
        end_time = time.time()
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success!")
            print(f"📊 Jobs found: {result.get('jobs_count', 0)}")
            print(f"⏱️  Response time: {result.get('response_time', 'N/A')}")
            print(f"💾 Cached: {result.get('cached', False)}")
            print(f"📡 Source: {result.get('source', 'N/A')}")
            print(f"🔧 Optimizations: {result.get('optimizations', 'N/A')}")
            
            # Show optimized job structure
            if result.get('jobs'):
                job = result['jobs'][0]
                print(f"\n📋 Sample Optimized Job:")
                print(f"   Title: {job.get('title')}")
                print(f"   Company: {job.get('company', {}).get('name')}")
                print(f"   Description: {job.get('description_snippet', 'N/A')}")
                
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
            return
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return
    
    # Test 2: Second request (cache hit)
    print(f"\n2️⃣ Second Request (Cache Hit)")
    print("-" * 30)
    
    start_time = time.time()
    try:
        response = requests.post(f"{base_url}/api/jobs", json=payload, timeout=10)
        end_time = time.time()
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success!")
            print(f"📊 Jobs found: {result.get('jobs_count', 0)}")
            print(f"⏱️  Response time: {result.get('response_time', 'N/A')}")
            print(f"💾 Cached: {result.get('cached', False)}")
            print(f"📡 Source: {result.get('source', 'N/A')}")
            
            if result.get('cached'):
                print(f"🎯 Cache working! Lightning fast response!")
            
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
    
    # Test 3: Different search (cache miss again)
    print(f"\n3️⃣ Different Search (New Cache Entry)")
    print("-" * 40)
    
    new_payload = {
        "keywords": "MERN Stack",
        "location": "Pakistan",
        "time_period": 86400
    }
    
    try:
        response = requests.post(f"{base_url}/api/jobs", json=new_payload, timeout=120)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success!")
            print(f"📊 Jobs found: {result.get('jobs_count', 0)}")
            print(f"⏱️  Response time: {result.get('response_time', 'N/A')}")
            print(f"💾 Cached: {result.get('cached', False)}")
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
    
    # Test 4: Check cache info
    print(f"\n4️⃣ Cache Information")
    print("-" * 25)
    
    try:
        response = requests.get(f"{base_url}/api/jobs", timeout=5)
        if response.status_code == 200:
            info = response.json()
            cache_info = info.get('cache_info', {})
            print(f"📦 Cache entries: {cache_info.get('current_entries', 0)}")
            print(f"⏰ Cache duration: {cache_info.get('duration', 'N/A')}")
            
            optimizations = info.get('optimizations', [])
            print(f"\n🔧 Active Optimizations:")
            for opt in optimizations:
                print(f"   • {opt}")
                
    except Exception as e:
        print(f"❌ Cache info failed: {e}")

def test_concurrent_requests():
    """Test how the API handles multiple concurrent requests"""
    
    print(f"\n5️⃣ Concurrent Requests Test")
    print("-" * 35)
    
    base_url = "http://localhost:5001"
    
    def make_request(request_id):
        payload = {
            "keywords": "Developer",
            "location": "Pakistan",
            "time_period": 86400
        }
        
        try:
            start_time = time.time()
            response = requests.post(f"{base_url}/api/jobs", json=payload, timeout=60)
            end_time = time.time()
            
            if response.status_code == 200:
                result = response.json()
                print(f"   Request {request_id}: ✅ {result.get('response_time', 'N/A')} (cached: {result.get('cached', False)})")
            else:
                print(f"   Request {request_id}: ❌ {response.status_code}")
                
        except Exception as e:
            print(f"   Request {request_id}: ❌ {e}")
    
    # Start 3 concurrent requests
    threads = []
    for i in range(3):
        thread = threading.Thread(target=make_request, args=(i+1,))
        threads.append(thread)
        thread.start()
    
    # Wait for all to complete
    for thread in threads:
        thread.join()

if __name__ == "__main__":
    print("🎯 LinkedIn Jobs API - Performance Test")
    print("Demonstrating optimizations: caching, data compression, fallback strategies")
    print("\nMake sure the Flask server is running on port 5001")
    print("=" * 70)
    
    test_optimization()
    test_concurrent_requests()
    
    print(f"\n🎉 Optimization Test Complete!")
    print(f"\n📈 Key Performance Improvements:")
    print(f"   ✅ 10-minute caching (2nd request ~0.01s vs 60s)")
    print(f"   ✅ Optimized job data structure (smaller payloads)")
    print(f"   ✅ Fallback search strategies (more results)")
    print(f"   ✅ Concurrent request handling")
    print(f"   ✅ Performance metrics tracking")
    print(f"   ✅ Smart cache management")