"""
Diagnostic tool to understand why /api/jobs is not working
"""
import sys
import os
from pathlib import Path

# Test if we can import the Flask app
print("🔍 Diagnosing Flask API Issues")
print("=" * 40)

print("\n1. Testing basic imports...")
try:
    from flask import Flask
    print("   ✅ Flask import: OK")
except Exception as e:
    print(f"   ❌ Flask import failed: {e}")

try:
    sys.path.insert(0, '.')
    from app import create_app
    print("   ✅ App import: OK")
except Exception as e:
    print(f"   ❌ App import failed: {e}")

print("\n2. Testing app creation...")
try:
    app = create_app()
    print("   ✅ App creation: OK")
    
    # Test routes
    routes = []
    for rule in app.url_map.iter_rules():
        routes.append(f"{rule.methods} {rule.rule}")
    
    print("   📋 Available routes:")
    for route in routes:
        print(f"      {route}")
        
except Exception as e:
    print(f"   ❌ App creation failed: {e}")

print("\n3. Testing li_diag import...")
try:
    # Add parent directory to path like the jobs.py does
    current_dir = Path(__file__).parent.parent.parent.parent
    sys.path.insert(0, str(current_dir))
    import li_diag
    print("   ✅ li_diag import: OK")
    print(f"   📁 li_diag location: {li_diag.__file__}")
except Exception as e:
    print(f"   ❌ li_diag import failed: {e}")
    print(f"   📁 Looking for li_diag in: {current_dir}")

print("\n4. Testing a simple Flask server...")
try:
    from flask import Flask, jsonify
    test_app = Flask(__name__)
    
    @test_app.route('/test')
    def test():
        return jsonify({"message": "Test endpoint working"})
    
    print("   ✅ Simple Flask app: OK")
    print("   💡 Try running: python -c \"from diagnose import test_app; test_app.run(port=5003)\"")
    
except Exception as e:
    print(f"   ❌ Simple Flask app failed: {e}")

if __name__ == "__main__":
    print("\n💡 Recommendations:")
    print("   1. Make sure you're in the flask_api directory")
    print("   2. Check if li_diag.py exists in the parent directory")
    print("   3. Verify all Python dependencies are installed")
    print("   4. Try starting the server with debug=True")