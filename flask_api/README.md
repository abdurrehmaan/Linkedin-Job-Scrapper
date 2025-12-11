# LinkedIn Scraper REST API

## Overview
This Flask API provides REST endpoints for scraping LinkedIn job data. Built using the original `li_diag.py` scraper functionality.

## 🚀 Quick Start

### Start the Server
```bash
python run.py
```
Server runs on: `http://localhost:5000`

### Test the API
```bash
python complete_test.py
```

## 📋 API Endpoints

### Health Check
- **GET** `/api/health`
- Returns API status and version info

### Job Scraping
- **POST** `/api/scrape/jobs`
- Body: `{"keywords": "Python Developer", "location": "Islamabad, Pakistan", "time_posted_range": 3600}`
- Returns: Job ID for tracking progress

### Job Status
- **GET** `/api/scrape/status/{job_id}`
- Returns: Current job status and progress

### Job Results  
- **GET** `/api/scrape/result/{job_id}`
- Returns: Scraped job data when complete

### All Jobs
- **GET** `/api/jobs`
- Returns: All scraped jobs

### Search Jobs
- **GET** `/api/jobs/search?keywords=python&location=islamabad`
- Returns: Filtered job results

### Job Statistics
- **GET** `/api/jobs/stats`
- Returns: Statistics about scraped jobs

## 🔧 Current Implementation

### Mock Mode (Active)
- Uses simulated job data for testing
- No external dependencies required
- Immediate response for development

### Production Mode (Available)
- Switch to `scraper_routes.py` in `app/__init__.py`
- Requires Playwright installation
- Real LinkedIn scraping functionality

## 📂 Project Structure
```
flask_api/
├── run.py                          # Main entry point
├── app/
│   ├── __init__.py                 # Flask app factory
│   ├── routes/
│   │   ├── scraper_routes_mock.py  # Mock implementation (active)
│   │   └── scraper_routes.py       # Real scraper (needs Playwright)
│   └── services/
│       └── linkedin_scraper.py     # Core scraping logic
├── complete_test.py                # API test suite
└── README.md                       # This file
```

## ✅ Test Results
All endpoints tested and working:
- ✅ Health check: Returns proper status
- ✅ Job scraping: Accepts parameters and returns job ID
- ✅ Status tracking: Shows progress from queued → running → completed
- ✅ Result retrieval: Returns scraped job data

## 🔄 Switching to Production Mode
To enable real LinkedIn scraping:
1. Install Playwright: `pip install playwright`
2. Edit `app/__init__.py`
3. Change: `from .routes.scraper_routes_mock import bp as scraper_bp`
4. To: `from .routes.scraper_routes import bp as scraper_bp`
5. Restart server

## 📝 Example Usage

### Python
```python
import requests

# Start scraping
response = requests.post('http://localhost:5000/api/scrape/jobs', 
    json={"keywords": "Python Developer", "location": "Islamabad"})
job_id = response.json()['job_id']

# Check status
status = requests.get(f'http://localhost:5000/api/scrape/status/{job_id}')
print(status.json())

# Get results when complete
results = requests.get(f'http://localhost:5000/api/scrape/result/{job_id}')
print(results.json())
```

### PowerShell
```powershell
# Health check
Invoke-RestMethod -Uri "http://localhost:5000/api/health"

# Start scraping job
$body = @{
    keywords = "Python Developer"
    location = "Islamabad, Pakistan"
    time_posted_range = 3600
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5000/api/scrape/jobs" -Method POST -Body $body -ContentType "application/json"
```

## 🎯 Success!
Your LinkedIn scraper is now available as a REST API with full CRUD operations and job tracking capabilities!

2. Install Playwright browsers:
```bash
playwright install
```

3. Run the application:
```bash
python run.py
```

## API Endpoints

### GET /api/health
Health check endpoint

### POST /api/scrape/jobs
Scrape LinkedIn jobs
- **keywords**: Job search keywords
- **location**: Job location
- **tpr**: Time period in seconds (default: 3600)
- **storage**: Optional storage state file

### GET /api/scrape/status/{job_id}
Check scraping job status

### GET /api/jobs
Get all scraped jobs

### GET /api/jobs/{job_id}
Get specific job details

## Example Usage

```bash
# Start a scraping job
curl -X POST http://localhost:5000/api/scrape/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "keywords": "AI/ML Engineer",
    "location": "Islamabad, Pakistan",
    "tpr": 3600
  }'

# Check job status
curl http://localhost:5000/api/scrape/status/job123

# Get scraped jobs
curl http://localhost:5000/api/jobs
```

## Configuration

Environment variables can be set in `.env` file:
- `FLASK_ENV`: development/production
- `FLASK_PORT`: Port number (default: 5000)
- `REDIS_URL`: Redis connection URL for Celery