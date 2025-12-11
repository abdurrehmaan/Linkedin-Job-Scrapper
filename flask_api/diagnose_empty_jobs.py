"""
Diagnostic script to understand why jobs array is empty
"""

import requests
import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_different_time_periods():
    """Test with different time periods to see when jobs appear"""
    
    base_url = "http://localhost:5001"
    
    print("🔍 Diagnosing Empty Jobs Array")
    print("=" * 50)
    
    # Test progressively longer time periods
    time_tests = [
        {"seconds": 3600, "name": "1 hour"},
        {"seconds": 7200, "name": "2 hours"}, 
        {"seconds": 21600, "name": "6 hours"},
        {"seconds": 86400, "name": "24 hours"},
        {"seconds": 604800, "name": "7 days"}
    ]
    
    keywords = "Python Developer"
    location = "Pakistan"
    
    print(f"🎯 Searching for: '{keywords}' in '{location}'")
    print()
    
    for test in time_tests:
        payload = {
            "keywords": keywords,
            "location": location,
            "time_period": test["seconds"]
        }
        
        print(f"⏱️  Testing {test['name']} ({test['seconds']} seconds)...")
        
        try:
            response = requests.post(
                f"{base_url}/api/jobs",
                json=payload,
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                jobs_count = result.get('jobs_count', 0)
                
                if jobs_count > 0:
                    print(f"   ✅ Found {jobs_count} jobs!")
                    print(f"   📄 Message: {result.get('message', '')}")
                    
                    # Show first job as example
                    if result.get('jobs'):
                        job = result['jobs'][0]
                        print(f"   📋 Sample job: {job.get('title', 'N/A')} at {job.get('company', {}).get('name', 'N/A')}")
                        print(f"   📅 Posted: {job.get('posted_date', {}).get('friendly', 'N/A')}")
                    
                    break  # Found jobs, stop testing
                else:
                    print(f"   ❌ No jobs found")
                    print(f"   📄 Message: {result.get('message', '')}")
            else:
                print(f"   ❌ Error {response.status_code}: {response.text[:100]}")
                
        except Exception as e:
            print(f"   ❌ Request failed: {e}")
        
        print()
    
    print("📊 Analysis:")
    print("   • Short time periods (1-2 hours) = Very few recent jobs")
    print("   • Longer time periods (24+ hours) = More jobs available")
    print("   • LinkedIn has limited new job postings per hour")
    print("   • 'MERN Stack' is a specific keyword - fewer jobs")
    print("   • 'Python Developer' is broader - more jobs")

def test_different_keywords():
    """Test with different keywords to see which get more results"""
    
    base_url = "http://localhost:5001"
    
    print("\n\n🔤 Testing Different Keywords")
    print("=" * 40)
    
    keywords_tests = [
        "MERN Stack",
        "Python Developer", 
        "Software Engineer",
        "Developer",
        "Frontend Developer"
    ]
    
    # Use 24 hours to get reasonable results
    time_period = 86400  # 24 hours
    location = "Pakistan"
    
    for keyword in keywords_tests:
        payload = {
            "keywords": keyword,
            "location": location,
            "time_period": time_period
        }
        
        print(f"🔍 Testing keyword: '{keyword}'...")
        
        try:
            response = requests.post(
                f"{base_url}/api/jobs",
                json=payload,
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                jobs_count = result.get('jobs_count', 0)
                print(f"   📊 Jobs found: {jobs_count}")
                
                if jobs_count > 0:
                    print(f"   ✅ Success! This keyword works")
                    # Show first job
                    if result.get('jobs'):
                        job = result['jobs'][0]
                        print(f"   📋 Sample: {job.get('title', 'N/A')}")
                else:
                    print(f"   ❌ No jobs found")
                    
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        print()

def check_linkedin_directly():
    """Check what LinkedIn shows directly"""
    
    print("\n\n🌐 What to check on LinkedIn directly:")
    print("=" * 45)
    
    urls = [
        "https://www.linkedin.com/jobs/search?keywords=MERN%20Stack&location=Pakistan&f_TPR=r3600",
        "https://www.linkedin.com/jobs/search?keywords=Python%20Developer&location=Pakistan&f_TPR=r86400"
    ]
    
    print("Visit these URLs to see what LinkedIn shows:")
    for i, url in enumerate(urls, 1):
        print(f"{i}. {url}")
    
    print("\nCheck if:")
    print("   • LinkedIn shows any jobs for these searches")
    print("   • Jobs are actually posted in the time period")
    print("   • Location 'Pakistan' returns results")
    print("   • Different keywords work better")

if __name__ == "__main__":
    try:
        test_different_time_periods()
        test_different_keywords()
        check_linkedin_directly()
        
        print("\n\n🎯 Why Jobs Array is Empty:")
        print("   1. Time filter too strict (1 hour = very recent only)")
        print("   2. 'MERN Stack' is specific keyword (fewer jobs)")
        print("   3. LinkedIn may not have new jobs every hour")
        print("   4. Location filter may be too specific")
        print("\n💡 Solutions:")
        print("   • Use longer time periods (24+ hours)")
        print("   • Try broader keywords ('Developer', 'Software Engineer')")
        print("   • Test without location filter first")
        print("   • Check LinkedIn website directly")
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Tests interrupted")
    except Exception as e:
        print(f"\n\n❌ Test failed: {e}")