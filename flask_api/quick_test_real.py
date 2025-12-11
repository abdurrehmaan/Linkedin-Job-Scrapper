"""
Quick test for the real LinkedIn Jobs API
"""

import requests
import json

def test_mern_jobs():
    """Test MERN Stack jobs in Pakistan"""
    url = "http://localhost:5001/api/jobs"

    payload = {
        "keywords": "MERN Stack",
        "location": "Pakistan", 
        "time_period": 3600
    }

    print("🔍 Testing LinkedIn Jobs API with li_diag.py...")
    print(f"📤 Sending: {json.dumps(payload, indent=2)}")
    print("⏱️  This may take 2-5 minutes to scrape real data...")

    try:
        response = requests.post(url, json=payload, timeout=600)
        
        print(f"\n📥 Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success! Found {result['jobs_count']} jobs")
            print(f"💾 Saved to: {result.get('file_saved')}")
            
            if result['jobs']:
                print("\n📋 First job:")
                job = result['jobs'][0]
                print(f"   Title: {job.get('title')}")
                print(f"   Company: {job.get('company', {}).get('name')}")
                print(f"   Location: {job.get('location')}")
                print(f"   Posted: {job.get('posted_date', {}).get('friendly')}")
                print(f"   Link: {job.get('job_link')}")
        else:
            print(f"❌ Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Request failed: {e}")

if __name__ == "__main__":
    test_mern_jobs()