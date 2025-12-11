from dataclasses import dataclass
from typing import List, Optional, Dict
import requests
from bs4 import BeautifulSoup
import time
import random
import json
from urllib.parse import quote
from requests.adapters import HTTPAdapter
from urllib3.util import Retry
import logging
from datetime import datetime
import os
from concurrent.futures import ThreadPoolExecutor


@dataclass
class CompanyData:
    name: str
    website: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[str] = None
    headquarters: Optional[str] = None
    founded: Optional[str] = None
    linkedin_url: Optional[str] = None


@dataclass
class ContactInfo:
    recruiter_name: Optional[str] = None
    recruiter_title: Optional[str] = None
    recruiter_linkedin: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


@dataclass
class JobDetail:
    salary_range: Optional[str] = None
    employment_type: Optional[str] = None
    experience_level: Optional[str] = None
    skills_required: List[str] = None
    work_mode: Optional[str] = None  # remote/hybrid/onsite
    benefits: List[str] = None
    application_url: Optional[str] = None
    job_description: Optional[str] = None
    qualifications: List[str] = None


@dataclass
class EnhancedJobData:
    job_id: str
    title: str
    location: str
    posted_date: str
    company: CompanyData
    job_detail: JobDetail
    contact_info: ContactInfo
    scraped_at: str


class ScraperConfig:
    BASE_URL = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
    COMPANY_URL = "https://www.linkedin.com/company/"
    JOBS_PER_PAGE = 25
    MIN_DELAY = 2
    MAX_DELAY = 5
    RATE_LIMIT_DELAY = 30
    MAX_RETRIES = 3
    
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "DNT": "1",
        "Cache-Control": "no-cache",
    }


class LinkedInEnhancedScraper:
    def __init__(self, log_level=logging.INFO):
        self.session = self._setup_session()
        self._setup_logging(log_level)
        self.setup_output_directory()

    def _setup_session(self) -> requests.Session:
        session = requests.Session()
        retries = Retry(
            total=ScraperConfig.MAX_RETRIES,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504]
        )
        session.mount("https://", HTTPAdapter(max_retries=retries))
        return session

    def _setup_logging(self, log_level):
        self.logger = logging.getLogger('LinkedInScraper')
        self.logger.setLevel(log_level)
        
        # Create logs directory if it doesn't exist
        if not os.path.exists('logs'):
            os.makedirs('logs')
        
        # File handler with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        fh = logging.FileHandler(f'logs/scraper_{timestamp}.log')
        fh.setLevel(log_level)
        
        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(log_level)
        
        # Formatter
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)
        
        self.logger.addHandler(fh)
        self.logger.addHandler(ch)

    def setup_output_directory(self):
        self.output_dir = "scraped_data"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            self.logger.info(f"Created output directory: {self.output_dir}")

    def _extract_company_data(self, company_url: str) -> CompanyData:
        try:
            response = self.session.get(company_url, headers=ScraperConfig.HEADERS)
            if response.status_code != 200:
                self.logger.warning(f"Failed to fetch company data: Status code {response.status_code}")
                return None

            soup = BeautifulSoup(response.text, 'html.parser')
            
            company_data = CompanyData(
                name=soup.find('h1', class_='top-card-layout__title').text.strip(),
                industry=self._safe_extract(soup, 'div', {'class': 'company-industries'}),
                company_size=self._safe_extract(soup, 'dd', {'class': 'company-size'}),
                headquarters=self._safe_extract(soup, 'dd', {'class': 'company-headquarters'}),
                website=self._safe_extract(soup, 'a', {'class': 'website-link'}, attr='href'),
                linkedin_url=company_url
            )
            
            self.logger.debug(f"Successfully extracted company data for {company_data.name}")
            return company_data
            
        except Exception as e:
            self.logger.error(f"Error extracting company data: {str(e)}")
            return None

    def _extract_job_details(self, job_url: str) -> JobDetail:
        try:
            response = self.session.get(job_url, headers=ScraperConfig.HEADERS)
            if response.status_code != 200:
                self.logger.warning(f"Failed to fetch job details: Status code {response.status_code}")
                return None

            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract job details
            description = soup.find('div', class_='description__text')
            description_text = description.text.strip() if description else None
            
            # Extract salary if available
            salary = self._safe_extract(soup, 'span', {'class': 'salary'})
            
            # Extract employment type
            emp_type = self._safe_extract(soup, 'span', {'class': 'employment-type'})
            
            # Extract skills
            skills_section = soup.find('ul', class_='job-requirements')
            skills = []
            if skills_section:
                skills = [skill.text.strip() for skill in skills_section.find_all('li')]
            
            job_detail = JobDetail(
                salary_range=salary,
                employment_type=emp_type,
                skills_required=skills,
                job_description=description_text,
                work_mode=self._determine_work_mode(description_text) if description_text else None
            )
            
            self.logger.debug(f"Successfully extracted job details from {job_url}")
            return job_detail
            
        except Exception as e:
            self.logger.error(f"Error extracting job details: {str(e)}")
            return None

    def _determine_work_mode(self, description: str) -> str:
        description = description.lower()
        if any(word in description for word in ['remote', 'work from home', 'wfh']):
            return 'remote'
        elif any(word in description for word in ['hybrid', 'flexible']):
            return 'hybrid'
        elif any(word in description for word in ['onsite', 'in office', 'in-office']):
            return 'onsite'
        return 'not specified'

    def _safe_extract(self, soup: BeautifulSoup, tag: str, attrs: Dict, attr: str = None) -> str:
        element = soup.find(tag, attrs)
        if element:
            return element[attr] if attr else element.text.strip()
        return None

    def _extract_contact_info(self, job_url: str) -> ContactInfo:
        try:
            response = self.session.get(job_url, headers=ScraperConfig.HEADERS)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Try to find recruiter information
            recruiter_section = soup.find('div', class_='poster')
            recruiter_name = recruiter_section.find('span', class_='name').text.strip() if recruiter_section else None
            recruiter_title = recruiter_section.find('span', class_='title').text.strip() if recruiter_section else None
            
            # Try to find contact information
            contact_info = ContactInfo(
                recruiter_name=recruiter_name,
                recruiter_title=recruiter_title,
                recruiter_linkedin=None,  # LinkedIn usually doesn't expose direct recruiter profiles
                email=self._find_email(soup),
                phone=self._find_phone(soup)
            )
            
            self.logger.debug(f"Successfully extracted contact information")
            return contact_info
            
        except Exception as e:
            self.logger.error(f"Error extracting contact information: {str(e)}")
            return ContactInfo()

    def _find_email(self, soup: BeautifulSoup) -> Optional[str]:
        # Implementation to find email in job description
        # This is a basic implementation and might need to be enhanced based on specific patterns
        description = soup.find('div', class_='description__text')
        if description:
            text = description.text.lower()
            # Basic email pattern matching
            import re
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, text)
            return emails[0] if emails else None
        return None

    def _find_phone(self, soup: BeautifulSoup) -> Optional[str]:
        # Implementation to find phone number in job description
        description = soup.find('div', class_='description__text')
        if description:
            text = description.text
            # Basic phone pattern matching
            import re
            phone_pattern = r'\b\+?[\d\s-]{10,}\b'
            phones = re.findall(phone_pattern, text)
            return phones[0] if phones else None
        return None

    def scrape_job_listing(self, keywords: str, location: str, max_jobs: int = 100, time_filter: str = None) -> List[EnhancedJobData]:
        self.logger.info(f"Starting job scraping for keywords: {keywords}, location: {location}")
        all_jobs = []
        start = 0

        while len(all_jobs) < max_jobs:
            try:
                url = self._build_search_url(keywords, location, start, time_filter)
                self.logger.debug(f"Fetching jobs from URL: {url}")
                
                jobs_page = self._fetch_job_page(url)
                job_cards = self._extract_job_cards(jobs_page)

                if not job_cards:
                    self.logger.info("No more job cards found")
                    break

                with ThreadPoolExecutor(max_workers=5) as executor:
                    jobs = list(executor.map(self._process_job_card, job_cards))
                
                jobs = [job for job in jobs if job is not None]
                all_jobs.extend(jobs)
                
                self.logger.info(f"Scraped {len(all_jobs)} jobs so far...")
                
                if len(jobs) < ScraperConfig.JOBS_PER_PAGE:
                    break
                
                start += ScraperConfig.JOBS_PER_PAGE
                time.sleep(random.uniform(ScraperConfig.MIN_DELAY, ScraperConfig.MAX_DELAY))
                
            except Exception as e:
                self.logger.error(f"Error during job scraping: {str(e)}")
                break

        return all_jobs[:max_jobs]

    def _build_search_url(self, keywords: str, location: str, start: int = 0, time_filter: str = None) -> str:
        params = {
            "keywords": keywords,
            "location": location,
            "start": start,
            "f_TPR": "r3600" if time_filter == "past_hour" else None,
        }
        params = {k: v for k, v in params.items() if v is not None}
        return f"{ScraperConfig.BASE_URL}?{'&'.join(f'{k}={quote(str(v))}' for k, v in params.items())}"

    def _fetch_job_page(self, url: str) -> BeautifulSoup:
        try:
            response = self.session.get(url, headers=ScraperConfig.HEADERS)
            if response.status_code != 200:
                raise RuntimeError(f"Failed to fetch data: Status code {response.status_code}")
            return BeautifulSoup(response.text, "html.parser")
        except requests.RequestException as e:
            self.logger.error(f"Request failed: {str(e)}")
            raise

    def _extract_job_cards(self, soup: BeautifulSoup) -> List[BeautifulSoup]:
        return soup.find_all("div", class_="base-card")

    def _process_job_card(self, job_card: BeautifulSoup) -> Optional[EnhancedJobData]:
        try:
            # Extract basic job information
            job_link = job_card.find("a", class_="base-card__full-link")["href"]
            job_id = job_link.split('/')[-1].split('?')[0]
            
            title = job_card.find("h3", class_="base-search-card__title").text.strip()
            company_name = job_card.find("h4", class_="base-search-card__subtitle").text.strip()
            location = job_card.find("span", class_="job-search-card__location").text.strip()
            posted_date = job_card.find("time", class_="job-search-card__listdate")
            posted_date = posted_date.text.strip() if posted_date else "N/A"

            # Get detailed information
            company_link = job_card.find("a", class_="hidden-nested-link")
            company_url = company_link["href"] if company_link else None
            
            company_data = self._extract_company_data(company_url) if company_url else CompanyData(name=company_name)
            job_detail = self._extract_job_details(job_link)
            contact_info = self._extract_contact_info(job_link)

            enhanced_job = EnhancedJobData(
                job_id=job_id,
                title=title,
                location=location,
                posted_date=posted_date,
                company=company_data,
                job_detail=job_detail,
                contact_info=contact_info,
                scraped_at=datetime.now().isoformat()
            )

            self.logger.debug(f"Successfully processed job: {title} at {company_name}")
            return enhanced_job

        except Exception as e:
            self.logger.error(f"Failed to process job card: {str(e)}")
            return None

    def save_results(self, jobs: List[EnhancedJobData], filename: str = None) -> None:
        if not jobs:
            self.logger.warning("No jobs to save")
            return

        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{self.output_dir}/linkedin_jobs_{timestamp}.json"

        try:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump([{
                    "job_id": job.job_id,
                    "title": job.title,
                    "location": job.location,
                    "posted_date": job.posted_date,
                    "scraped_at": job.scraped_at,
                    "company": vars(job.company),
                    "job_detail": vars(job.job_detail),
                    "contact_info": vars(job.contact_info)
                } for job in jobs], f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Successfully saved {len(jobs)} jobs to {filename}")
        except Exception as e:
            self.logger.error(f"Error saving results: {str(e)}")


def main():
    # Configure scraping parameters
    params = {
        "keywords": "Software Engineer",
        "location": "London",
        "max_jobs": 50,
        "time_filter": "past_hour"
    }

    # Initialize scraper with debug logging
    scraper = LinkedInEnhancedScraper(log_level=logging.DEBUG)
    
    try:
        # Start scraping
        jobs = scraper.scrape_job_listing(**params)
        
        # Save results
        scraper.save_results(jobs)
        
    except Exception as e:
        scraper.logger.error(f"Scraping failed: {str(e)}")


if __name__ == "__main__":
    main()