# -*- coding: utf-8 -*-
import re
import json
import time
import random
import logging
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ScraperConfig:
    SEARCH = "https://www.linkedin.com/jobs/search"
    SEE_MORE = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
    }
    MIN_DELAY = 1
    MAX_DELAY = 2

class LinkedInScraperService:
    def __init__(self, data_dir="data", logs_dir="logs"):
        self.data_dir = Path(data_dir)
        self.logs_dir = Path(logs_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
        
        # Setup file logging
        log_file = self.logs_dir / f"scraper_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    def extract_geo_id(self, html: str):
        """Extract geographic ID from HTML"""
        for pat in [
            r'"geoId"\s*:\s*"?(?P<id>\d+)"?',
            r'"selectedGeoId"\s*:\s*"?(?P<id>\d+)"?',
            r'data-geo-id="(?P<id>\d+)"',
        ]:
            m = re.search(pat, html)
            if m:
                return m.group("id")
        return None

    def extract_salary_info(self, text):
        """Extract salary information from text using common patterns."""
        try:
            patterns = [
                r'\$[\d,]+ - \$[\d,]+(?:/year|/month|/hr| per year| per month| per hour)?',
                r'\$[\d,]+K - \$[\d,]+K(?:/year)?',
                r'\$[\d,]+ per (?:year|month|hour)',
                r'[\d,]+ - [\d,]+K? USD',
            ]
            for pattern in patterns:
                matches = re.findall(pattern, text)
                if matches:
                    return matches[0]
            return None
        except Exception as e:
            logger.error(f"Error extracting salary: {str(e)}")
            return None

    def extract_contact_info(self, text):
        """Extract contact information from text."""
        try:
            contact_info = {
                "email": None,
                "phone": None,
                "contact_person": None
            }
            
            # Email patterns
            email_patterns = [
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
                r'(?:email|e-mail|contact)(?:\s+(?:us|at|address))?\s*[:\-]?\s*([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,})',
                r'(?:apply|send|submit)(?:\s+(?:to|at))?\s*[:\-]?\s*([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,})'
            ]
            for pattern in email_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    email = matches[0] if isinstance(matches[0], str) else matches[0][0]
                    contact_info["email"] = email.strip()
                    break
                
            # Phone patterns
            phone_patterns = [
                r'\+\d{1,3}[-.\s]?\d{1,3}[-.\s]?\d{3,4}[-.\s]?\d{4}',
                r'\(\d{3}\)\s*\d{3}[-.\s]?\d{4}',
                r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}',
                r'(?:phone|tel|telephone|call)(?:\s+(?:us|at|number))?\s*[:\-]?\s*(\+?\d[\d\s\-()]+)',
                r'\b\d{3}[\s\-]?\d{3}[\s\-]?\d{4}\b'
            ]
            for pattern in phone_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    phone = matches[0] if isinstance(matches[0], str) else matches[0][0]
                    phone = re.sub(r'\s+', ' ', phone).strip()
                    contact_info["phone"] = phone
                    break
                    
            # Contact person patterns
            contact_patterns = [
                r'(?:contact|reach out to|connect with|apply through)\s+(?:person|name|recruiter|hiring manager|representative)[:\s]+([A-Za-z\s\'-]+(?:\s+[A-Z][a-z]+)*)',
                r'(?:recruiter|hiring manager|coordinator|point of contact)[:\s]+([A-Za-z\s\'-]+(?:\s+[A-Z][a-z]+)*)',
                r'(?:please contact|direct inquiries to|send.*?to)\s+([A-Za-z\s\'-]+(?:\s+[A-Z][a-z]+)*)',
                r'(?:your contact|team contact|primary contact)[:\s]+([A-Za-z\s\'-]+(?:\s+[A-Z][a-z]+)*)'
            ]
            for pattern in contact_patterns:
                matches = re.findall(pattern, text.lower())
                if matches:
                    contact_info["contact_person"] = matches[0].strip().title()
                    break
                    
            return contact_info
        except Exception as e:
            logger.error(f"Error extracting contact info: {str(e)}")
            return {"email": None, "phone": None, "contact_person": None}

    def fetch_job_details(self, ctx, job_url):
        """Fetch detailed job information"""
        try:
            logger.debug(f"Fetching detailed job info from: {job_url}")
            
            time.sleep(random.uniform(2, 4))
            
            response = ctx.request.get(job_url, headers=ScraperConfig.HEADERS)
            
            if response.status == 429:
                logger.warning("Rate limited. Waiting 30 seconds before retry...")
                time.sleep(30)
                response = ctx.request.get(job_url, headers=ScraperConfig.HEADERS)
                
            if response.status != 200:
                logger.warning(f"Failed to fetch job details. Status: {response.status}")
                return None
                
            soup = BeautifulSoup(response.text(), "html.parser")
            
            # Extract job description
            description_elem = soup.select_one("div.description__text")
            description = description_elem.text.strip() if description_elem else "N/A"
            
            # Extract additional job details
            details = {
                "seniority": "N/A",
                "employment_type": "N/A",
                "industry": "N/A",
                "job_functions": []
            }
            
            criteria_list = soup.select("li.description__job-criteria-item")
            for item in criteria_list:
                header = item.select_one("h3")
                value = item.select_one("span")
                if header and value:
                    key = header.text.strip().lower()
                    val = value.text.strip()
                    if "seniority" in key:
                        details["seniority"] = val
                    elif "employment type" in key:
                        details["employment_type"] = val
                    elif "industry" in key:
                        details["industry"] = val
                    elif "job function" in key:
                        details["job_functions"] = [f.strip() for f in val.split(",")]
            
            # Extract salary and contact information
            salary_info = self.extract_salary_info(description)
            contact_info = self.extract_contact_info(description)
            
            return {
                "description": description,
                "salary": salary_info,
                "contact_info": contact_info,
                **details
            }
            
        except Exception as e:
            logger.error(f"Error fetching job details: {str(e)}")
            return None

    def fetch_company_details(self, ctx, company_url):
        """Fetch company information"""
        try:
            if not company_url:
                return None
                
            logger.debug(f"Fetching company info from: {company_url}")
            
            time.sleep(random.uniform(2, 4))
            
            response = ctx.request.get(company_url, headers=ScraperConfig.HEADERS)
            
            if response.status == 429:
                logger.warning("Rate limited. Waiting 30 seconds before retry...")
                time.sleep(30)
                response = ctx.request.get(company_url, headers=ScraperConfig.HEADERS)
                
            if response.status == 200:
                soup = BeautifulSoup(response.text(), "html.parser")
                about_link = soup.select_one("a[href*='/about/']")
                if about_link:
                    about_url = about_link['href']
                    time.sleep(random.uniform(2, 4))
                    response = ctx.request.get(about_url, headers=ScraperConfig.HEADERS)
                    
                    if response.status == 429:
                        logger.warning("Rate limited on about page. Waiting 30 seconds...")
                        time.sleep(30)
                        response = ctx.request.get(about_url, headers=ScraperConfig.HEADERS)
            
            if response.status != 200:
                logger.warning(f"Failed to fetch company details. Status: {response.status}")
                return None
                
            soup = BeautifulSoup(response.text(), "html.parser")
            
            # Extract company information
            company_info = {
                "company_size": "N/A",
                "headquarters": "N/A",
                "founded": "N/A",
                "industry": "N/A",
                "website": "N/A",
                "company_type": "N/A"
            }
            
            # Get company overview items
            overview_items = soup.select("dl.overflow-hidden")
            for item in overview_items:
                label = item.select_one("dt")
                value = item.select_one("dd")
                if label and value:
                    key = label.text.strip().lower()
                    val = value.text.strip()
                    if "company size" in key:
                        company_info["company_size"] = val
                    elif "headquarters" in key:
                        company_info["headquarters"] = val
                    elif "founded" in key:
                        company_info["founded"] = val
                    elif "industry" in key:
                        company_info["industry"] = val
                    elif "website" in key:
                        company_info["website"] = val
                    elif "type" in key:
                        company_info["company_type"] = val
            
            return company_info
            
        except Exception as e:
            logger.error(f"Error fetching company details: {str(e)}")
            return None

    def extract_job_data(self, card, ctx):
        """Extract job data from a job card"""
        try:
            logger.debug(f"Processing job card HTML: {card.prettify()}")
            
            # Extract job title
            title_elem = card.select_one("h3.base-search-card__title")
            title = title_elem.text.strip() if title_elem else "N/A"

            # Extract company name and link
            company_elem = card.select_one("h4.base-search-card__subtitle")
            company = company_elem.text.strip() if company_elem else "N/A"
            company_link = card.select_one("h4.base-search-card__subtitle a")
            company_url = company_link['href'].split('?')[0] if company_link else None

            # Extract location
            location_elem = card.select_one("span.job-search-card__location")
            location = location_elem.text.strip() if location_elem else "N/A"

            # Extract job link
            link_elem = card.select_one("a.base-card__full-link")
            job_link = link_elem['href'].split('?')[0] if link_elem else "N/A"

            # Extract and process posted date
            date_elem = (
                card.select_one("time.job-search-card__listdate--new") or
                card.select_one("span.job-search-card__listdate--new") or
                card.select_one("time.job-posted-timestamp--new") or
                card.select_one("span.posted-time-ago__text--new") or
                card.select_one("time.job-search-card__listdate") or
                card.select_one("span.job-search-card__listdate") or
                card.select_one("time.job-posted-timestamp") or
                card.select_one("span.posted-time-ago__text") or
                card.select_one("[data-tracking-control-name='public_jobs_job-result-card_posted-time']")
            )
            
            if date_elem:
                datetime_val = date_elem.get('datetime', '')
                relative_time = date_elem.text.strip().lower()
                logger.debug(f"Found date element. datetime: {datetime_val}, relative_time: {relative_time}")
                
                try:
                    current_date = datetime.now()
                    
                    if datetime_val and datetime_val != '':
                        posted_date = datetime_val
                        friendly_date = relative_time
                    else:
                        # Parse the relative time text
                        if 'minute' in relative_time or 'min' in relative_time:
                            minutes = int(''.join(filter(str.isdigit, relative_time)))
                            posted_date = (current_date - timedelta(minutes=minutes)).isoformat()
                            friendly_date = f"{minutes} minute{'s' if minutes > 1 else ''} ago"
                        elif 'hour' in relative_time:
                            hours = int(''.join(filter(str.isdigit, relative_time)))
                            posted_date = (current_date - timedelta(hours=hours)).isoformat()
                            friendly_date = f"{hours} hour{'s' if hours > 1 else ''} ago"
                        elif 'day' in relative_time:
                            days = int(''.join(filter(str.isdigit, relative_time)))
                            posted_date = (current_date - timedelta(days=days)).isoformat()
                            friendly_date = f"{days} day{'s' if days > 1 else ''} ago"
                        elif 'week' in relative_time:
                            weeks = int(''.join(filter(str.isdigit, relative_time)))
                            posted_date = (current_date - timedelta(weeks=weeks)).isoformat()
                            friendly_date = f"{weeks} week{'s' if weeks > 1 else ''} ago"
                        elif 'month' in relative_time:
                            months = int(''.join(filter(str.isdigit, relative_time)))
                            posted_date = (current_date - timedelta(days=months*30)).isoformat()
                            friendly_date = f"{months} month{'s' if months > 1 else ''} ago"
                        elif 'just now' in relative_time or 'moments ago' in relative_time:
                            posted_date = current_date.isoformat()
                            friendly_date = relative_time
                        else:
                            logger.warning(f"Unknown relative time format: {relative_time}")
                            posted_date = "N/A"
                            friendly_date = relative_time
                            
                    logger.debug(f"Processed date - datetime: {posted_date}, friendly: {friendly_date}")
                    
                except Exception as e:
                    logger.error(f"Error processing date: {str(e)}")
                    posted_date = "N/A"
                    friendly_date = relative_time
                
            else:
                posted_date = "N/A"
                friendly_date = "N/A"

            # Fetch detailed job information
            job_details = self.fetch_job_details(ctx, job_link) if job_link != "N/A" else None
            
            # Fetch company information
            company_info = self.fetch_company_details(ctx, company_url) if company_url else None

            return {
                "title": title,
                "company": {
                    "name": company,
                    "url": company_url,
                    **(company_info or {})
                },
                "location": location,
                "job_link": job_link,
                "posted_date": {
                    "datetime": posted_date,
                    "friendly": friendly_date
                },
                "job_details": job_details or {},
                "scraped_at": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error extracting job data: {str(e)}")
            return None

    def save_to_json(self, jobs_data, filename=None):
        """Save job data to JSON file"""
        try:
            if filename is None:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"linkedin_jobs_{timestamp}.json"
            
            file_path = self.data_dir / filename
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(jobs_data, f, indent=2, ensure_ascii=False)
            logger.info(f"Successfully saved {len(jobs_data)} jobs to {file_path}")
            return str(file_path)
        except Exception as e:
            logger.error(f"Error saving to JSON: {str(e)}")
            return None

    def scrape_jobs(self, keywords="AI/ML Engineer", location="Islamabad, Pakistan", tpr=3600, storage=None):
        """Main scraping function"""
        try:
            logger.info(f"Starting LinkedIn job search for: {keywords} in {location}")
            
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=True,
                    args=["--disable-blink-features=AutomationControlled", "--no-sandbox"]
                )
                ctx_kwargs = {}
                if storage:
                    ctx_kwargs["storage_state"] = storage
                ctx = browser.new_context(**ctx_kwargs)

                # First request to get geoId
                search_url = f"{ScraperConfig.SEARCH}?keywords={quote(keywords)}&location={quote(location)}&f_TPR=r{tpr}"
                logger.info(f"Fetching search page: {search_url}")
                r = ctx.request.get(search_url)
                logger.info(f"Search page status: {r.status}")

                if r.status != 200:
                    logger.error(f"Failed to fetch search page. Status: {r.status}")
                    return {"success": False, "error": f"Search page returned status {r.status}"}

                html = r.text()
                # Save debug HTML
                debug_file = self.data_dir / "debug_search.html"
                debug_file.write_text(html, encoding="utf-8")
                
                gid = self.extract_geo_id(html)
                logger.info(f"Extracted geoId: {gid}")

                # Build seeMore URL
                params = [
                    ("keywords", keywords),
                    ("location", location),
                    ("start", "0"),
                    ("f_TPR", f"r{tpr}"),
                ]
                if gid:
                    params.append(("geoId", gid))
                
                q = "&".join(f"{k}={quote(v)}" for k, v in params)
                sm_url = f"{ScraperConfig.SEE_MORE}?{q}"
                logger.info(f"Fetching job listings: {sm_url}")

                rr = ctx.request.get(
                    sm_url,
                    headers={
                        **ScraperConfig.HEADERS,
                        "Referer": search_url,
                    }
                )

                if rr.status != 200:
                    logger.error(f"Failed to fetch job listings. Status: {rr.status}")
                    return {"success": False, "error": f"Job listings returned status {rr.status}"}

                txt = rr.text()
                # Save debug HTML
                debug_file = self.data_dir / "debug_see_more.html"
                debug_file.write_text(txt, encoding="utf-8")
                
                logger.info(f"Job listings response length: {len(txt)}")

                # Parse job cards
                soup = BeautifulSoup(txt, "html.parser")
                cards = soup.select("div.base-card")
                logger.info(f"Found {len(cards)} job cards")

                # Extract job data with progress tracking
                jobs_data = []
                total_cards = len(cards)
                logger.info(f"Processing {total_cards} job listings...")
                
                for idx, card in enumerate(cards, 1):
                    logger.info(f"Processing job {idx}/{total_cards}")
                    job_data = self.extract_job_data(card, ctx)
                    if job_data:
                        jobs_data.append(job_data)
                        logger.debug(f"Successfully extracted data for: {job_data['title']} at {job_data['company']['name']}")
                    
                    # Add delay between requests
                    if idx < total_cards:
                        time.sleep(random.uniform(1, 2))

                # Save results
                file_path = None
                if jobs_data:
                    file_path = self.save_to_json(jobs_data)
                else:
                    logger.warning("No job data was extracted")

                browser.close()

                return {
                    "success": True,
                    "jobs_count": len(jobs_data),
                    "jobs_data": jobs_data,
                    "file_path": file_path,
                    "search_params": {
                        "keywords": keywords,
                        "location": location,
                        "tpr": tpr
                    }
                }

        except Exception as e:
            logger.error(f"An error occurred: {str(e)}")
            return {"success": False, "error": str(e)}