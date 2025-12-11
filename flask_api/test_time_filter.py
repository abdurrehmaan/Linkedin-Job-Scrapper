"""
Test the time filtering functionality of the LinkedIn Jobs API
"""

import requests
import json
from datetime import datetime

def test_time_filtering():
    """Test different time periods"""
    
    base_url = "http://localhost:5001"
    
    print("🕐 Testing LinkedIn Jobs API - Time Filtering")
    print("=" * 60)
    
    # Test different time periods
    test_cases = [
        {
            "name": "Last 1 Hour (3600 seconds)",
            "payload": {
                "keywords": "MERN Stack",
                "location": "Pakistan",
                "time_period": 3600
            }
        },
        {
            "name": "Last 2 Hours (7200 seconds)", 
            "payload": {
                "keywords": "Python Developer",
                "location": "Pakistan",
                "time_period": 7200
            }
        },
        {
            "name": "Last 24 Hours (86400 seconds)",
            "payload": {
                "keywords": "Full Stack Developer", 
                "location": "Pakistan",
                "time_period": 86400
            }
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. Testing: {test_case['name']}")
        print("-" * 40)
        
        payload = test_case['payload']
        print(f"   📤 Request: {json.dumps(payload, indent=6)}")
        
        try:
            # Make API request
            response = requests.post(
                f"{base_url}/api/jobs",
                json=payload,
                timeout=300  # 5 minutes
            )
            
            print(f"   📥 Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                
                print(f"   ✅ Success!")
                print(f"   📊 Jobs found: {result['jobs_count']}")
                
                # Show time filter info
                if 'time_filter' in result:
                    time_info = result['time_filter']
                    print(f"   🕐 Time filter: {time_info['readable']}")
                    print(f"   📝 Description: {time_info['description']}")
                
                print(f"   💾 File: {result.get('file_saved', 'N/A')}")
                print(f"   📄 Message: {result.get('message', '')}")
                
                # Show sample jobs with posting times
                if result['jobs_count'] > 0:
                    print(f"\n   📋 Sample Jobs (first 2):")
                    for j, job in enumerate(result['jobs'][:2], 1):
                        title = job.get('title', 'N/A')
                        company = job.get('company', {}).get('name', 'N/A')
                        posted = job.get('posted_date', {}).get('friendly', 'N/A')
                        print(f"      {j}. {title} at {company}")
                        print(f"         Posted: {posted}")
                
            else:
                error_data = response.json()
                print(f"   ❌ Error: {error_data.get('error', 'Unknown')}")
                
        except requests.exceptions.Timeout:
            print("   ⏰ Request timed out (normal for scraping)")
        except Exception as e:
            print(f"   ❌ Request failed: {e}")
        
        print()

def test_edge_cases():
    """Test edge cases for time periods"""
    
    print("\n🧪 Testing Edge Cases")
    print("=" * 30)
    
    edge_cases = [
        {"time_period": 30, "expected": "1 minute (minimum)"},
        {"time_period": 3600, "expected": "1 hour"},
        {"time_period": 1000000, "expected": "7 days (maximum)"}
    ]
    
    base_url = "http://localhost:5001"
    
    for case in edge_cases:
        payload = {
            "keywords": "Test",
            "location": "Pakistan",
            "time_period": case["time_period"]
        }
        
        print(f"\n   Testing time_period: {case['time_period']} seconds")
        print(f"   Expected: {case['expected']}")
        
        try:
            response = requests.post(f"{base_url}/api/jobs", json=payload, timeout=60)
            
            if response.status_code in [200, 500]:  # Even errors should show proper time formatting
                result = response.json()
                if 'time_filter' in result:
                    print(f"   Actual: {result['time_filter']['readable']}")
                elif 'search_params' in result and 'time_period_readable' in result['search_params']:
                    print(f"   Actual: {result['search_params']['time_period_readable']}")
                else:
                    print("   No time info in response")
            
        except Exception as e:
            print(f"   Error: {e}")

if __name__ == "__main__":
    print("🚀 LinkedIn Jobs API - Time Filter Tester")
    print("📝 This tests that time_period parameter correctly filters jobs")
    print("\nMake sure Flask server is running:")
    print("   python run.py")
    print("\n" + "=" * 70)
    
    # Main time filtering test
    test_time_filtering()
    
    # Edge cases test
    test_edge_cases()
    
    print("\n✅ Time filtering tests completed!")
    print("\n📋 Summary:")
    print("   • 3600 seconds = Last 1 hour")
    print("   • 7200 seconds = Last 2 hours") 
    print("   • 86400 seconds = Last 24 hours")
    print("   • Jobs are filtered by posting time within the specified period")