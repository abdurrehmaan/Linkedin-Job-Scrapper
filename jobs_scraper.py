from dataclasses import dataclass
from typing import List, Optional
import requests
from bs4 import BeautifulSoup
import time
import random
import json
import re
from urllib.parse import quote
from requests.adapters import HTTPAdapter
from urllib3.util import Retry
from datetime import datetime, timedelta, timezone
from pathlib import Path


@dataclass
class JobData:
    title: str
    company: str
    location: str
    job_link: str
    posted_date: str


class ScraperConfig:
    # CHANGED: keep both endpoints and try guest first, then full search fallback
    SEE_MORE_URL = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
    SEARCH_URL   = "https://www.linkedin.com/jobs/search"
    JOBS_PER_PAGE = 25
    MIN_DELAY = 2
    MAX_DELAY = 5
    RATE_LIMIT_DELAY = 30

    # CHANGED: more realistic headers + referer
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "same-origin",
        "Sec-Fetch-User": "?1",
        "Referer": "https://www.linkedin.com/jobs/",
        "DNT": "1",
        "Cache-Control": "no-cache",
    }


class LinkedInJobsScraper:
    def __init__(self):
        self.session = self._setup_session()

    def _setup_session(self) -> requests.Session:
        session = requests.Session()
        retries = Retry(total=5, backoff_factor=0.7, status_forcelist=[429, 500, 502, 503, 504])
        session.mount("https://", HTTPAdapter(max_retries=retries))
        return session

    # ---------- URL BUILDERS ----------
    def _build_see_more_url(self, keywords: str, location: str, start: int = 0, tpr_seconds: Optional[int] = None) -> str:
        params = {"keywords": keywords, "location": location, "start": start}
        if tpr_seconds:
            params["f_TPR"] = f"r{int(tpr_seconds)}"
        return f"{ScraperConfig.SEE_MORE_URL}?{'&'.join(f'{k}={quote(str(v))}' for k, v in params.items())}"

    def _build_search_url(self, keywords: str, location: str, start: int = 0, tpr_seconds: Optional[int] = None) -> str:
        # the main jobs/search page uses position/pageNum for paging (best-effort)
        params = {
            "keywords": keywords,
            "location": location,
            "position": 1 + start,
            "pageNum": start // ScraperConfig.JOBS_PER_PAGE,
        }
        if tpr_seconds:
            params["f_TPR"] = f"r{int(tpr_seconds)}"
        return f"{ScraperConfig.SEARCH_URL}?{'&'.join(f'{k}={quote(str(v))}' for k, v in params.items())}"
    # ----------------------------------

    def _clean_job_url(self, url: str) -> str:
        return url.split("?")[0] if "?" in url else url

    # ---------- FETCH WITH BOT DETECTION ----------
    def _fetch(self, url: str) -> BeautifulSoup:
        r = self.session.get(url, headers=ScraperConfig.HEADERS)
        if r.status_code in (429, 999):
            time.sleep(ScraperConfig.RATE_LIMIT_DELAY)
            r = self.session.get(url, headers=ScraperConfig.HEADERS)

        # Save response for debugging if it looks suspicious
        suspicious = (
            r.status_code != 200 or
            ("captcha" in r.text.lower()) or
            ("unusual activity" in r.text.lower()) or
            ("verify you are a human" in r.text.lower()) or
            (len(r.text) < 500)  # very short = usually empty shell
        )
        if suspicious:
            Path("debug_linkedin.html").write_text(r.text, encoding="utf-8")
            print(f"[debug] Saved suspicious response to debug_linkedin.html (status={r.status_code}, len={len(r.text)})")

        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}")

        return BeautifulSoup(r.text, "html.parser")
    # ----------------------------------------------

    def _extract_job_data(self, card: BeautifulSoup) -> Optional[JobData]:
        try:
            # BROAD SELECTORS (LinkedIn renames classes often)
            title_el   = card.select_one("h3.base-search-card__title, h3.job-card-list__title, a.job-card-container__link")
            company_el = card.select_one("h4.base-search-card__subtitle, a.job-card-container__company-name, span.job-card-container__primary-description")
            location_el= card.select_one("span.job-search-card__location, .job-card-container__metadata-item")
            link_el    = card.select_one("a.base-card__full-link, a.job-card-list__title, a.job-card-container__link")
            time_el    = card.find("time")  # any time tag

            if not (title_el and company_el and location_el and link_el):
                return None

            posted_text = time_el.get_text(strip=True) if time_el else "N/A"
            return JobData(
                title=title_el.get_text(strip=True),
                company=company_el.get_text(strip=True),
                location=location_el.get_text(strip=True),
                job_link=self._clean_job_url(link_el["href"]),
                posted_date=posted_text,
            )
        except Exception:
            return None

    # ---------- RECENCY CHECK ----------
    def _within_minutes(self, card: BeautifulSoup, minutes: int) -> bool:
        t = card.find("time")
        if not t:
            return False

        # ISO attribute when available
        iso = t.get("datetime") or t.get("data-test-recruiting-time")
        if iso:
            try:
                dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
                return (datetime.now(timezone.utc) - dt) <= timedelta(minutes=minutes)
            except Exception:
                pass

        txt = t.get_text(strip=True).lower()
        if "just now" in txt:
            return True
        m = re.search(r"(\d+)\s*(minute|min|mins)\s+ago", txt)
        if m and int(m.group(1)) <= minutes:
            return True
        m = re.search(r"(\d+)\s*(hour|hr|hrs|h)\s+ago", txt)
        if m:
            return (int(m.group(1)) == 1) and (minutes >= 60)
        return False
    # ----------------------------------

    def _parse_cards(self, soup: BeautifulSoup) -> List[BeautifulSoup]:
        # Try multiple containers across variants
        cards = soup.select("div.base-card")
        if not cards:
            cards = soup.select("li div.base-card")
        if not cards:
            cards = soup.select("li.jobs-search-results__list-item")
        if not cards:
            cards = soup.select("div.job-card-container")
        return cards

    def scrape_jobs(self, keywords: str, location: str, max_jobs: int = 100, max_age_minutes: int = 60, tpr_seconds: int = 3600) -> List[JobData]:
        all_jobs: List[JobData] = []
        start = 0

        while len(all_jobs) < max_jobs:
            # 1) Try the guest seeMore endpoint
            url1 = self._build_see_more_url(keywords, location, start, tpr_seconds)
            soup = self._fetch(url1)
            cards = self._parse_cards(soup)

            # 2) Fallback: main jobs/search page (SSR) if nothing found
            if not cards:
                url2 = self._build_search_url(keywords, location, start, tpr_seconds)
                soup = self._fetch(url2)
                cards = self._parse_cards(soup)

            if not cards:
                break  # no results / blocked

            for c in cards:
                if not self._within_minutes(c, max_age_minutes):
                    continue
                data = self._extract_job_data(c)
                if data:
                    all_jobs.append(data)
                    if len(all_jobs) >= max_jobs:
                        break

            print(f"Collected {len(all_jobs)} jobs ≤ {max_age_minutes} min...")
            start += ScraperConfig.JOBS_PER_PAGE
            time.sleep(random.uniform(ScraperConfig.MIN_DELAY, ScraperConfig.MAX_DELAY))

        return all_jobs

    def save_results(self, jobs: List[JobData], filename: str = "linkedin_jobs.json") -> None:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump([vars(j) for j in jobs], f, indent=2, ensure_ascii=False)
        print(f"Saved {len(jobs)} jobs to {filename}")


def main():
    params = {
        "keywords": "AI/ML Engineer",
        "location": "Islamabad, Pakistan",
        "max_jobs": 100,
        "max_age_minutes": 60,
        "tpr_seconds": 3600,  # last hour
    }
    scraper = LinkedInJobsScraper()
    jobs = scraper.scrape_jobs(**params)
    scraper.save_results(jobs)


if __name__ == "__main__":
    main()
