# -*- coding: utf-8 -*-
"""
Headless LinkedIn Jobs Scraper (last hour) with logging + JSON/CSV output.

Usage (defaults shown):
  python jobs_scraper_headless.py --keywords "AI/ML Engineer" --location "Islamabad, Pakistan" --minutes 60 --max 100

Optional: use a saved login session to reduce blocks
  python jobs_scraper_headless.py --storage storage_state.json

Create storage_state.json once (manual login) with:
  playwright codegen https://www.linkedin.com/login
  # log in, then in the codegen window File -> Save storage... -> storage_state.json
"""

import argparse, csv, json, logging, os, random, re, sys, time
from dataclasses import dataclass, asdict
from typing import List
from pathlib import Path
from urllib.parse import quote

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from logging.handlers import RotatingFileHandler

# ---------------- Logging ----------------
LOG_DIR = Path("logs"); LOG_DIR.mkdir(exist_ok=True)
logger = logging.getLogger("li_jobs")
logger.setLevel(logging.INFO)
handler = RotatingFileHandler(LOG_DIR / "linkedin_jobs.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8")
formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", "%Y-%m-%d %H:%M:%S")
handler.setFormatter(formatter)
logger.addHandler(handler)

console = logging.StreamHandler(sys.stdout)
console.setFormatter(formatter)
logger.addHandler(console)

# --------------- Utils -------------------
@dataclass
class JobData:
    title: str
    company: str
    location: str
    job_link: str
    posted_date: str

def within_minutes(text: str, minutes: int) -> bool:
    t = (text or "").strip().lower()
    if not t:
        return False
    if "just now" in t:
        return True
    m = re.search(r"(\d+)\s*(minute|min|mins|m)\s+ago", t)
    if m and int(m.group(1)) <= minutes:
        return True
    m = re.search(r"(\d+)\s*(hour|hr|hrs|h)\s+ago", t)
    if m:
        return (int(m.group(1)) == 1) and (minutes >= 60)
    # Add localized phrases here if your UI isn't English
    return False

def extract_jobs(soup: BeautifulSoup, max_age_minutes: int, max_jobs: int) -> List[JobData]:
    selector_candidates = [
        "li.jobs-search-results__list-item",
        "div.job-card-container",
        "div.base-card",
    ]
    cards = []
    for sel in selector_candidates:
        found = soup.select(sel)
        logger.info(f"selector '{sel}' -> {len(found)} nodes")
        if found and not cards:
            cards = found  # pick first selector that yields nodes

    results: List[JobData] = []
    kept = 0
    for i, card in enumerate(cards):
        title = (card.select_one("h3.base-search-card__title")
                 or card.select_one("a.job-card-list__title")
                 or card.select_one("a.job-card-container__link"))
        company = (card.select_one("h4.base-search-card__subtitle")
                   or card.select_one("a.job-card-container__company-name")
                   or card.select_one("span.job-card-container__primary-description"))
        location_el = (card.select_one("span.job-search-card__location")
                       or card.select_one(".job-card-container__metadata-item"))
        link_el = (card.select_one("a.base-card__full-link")
                   or card.select_one("a.job-card-list__title")
                   or card.select_one("a.job-card-container__link"))
        time_el = card.find("time")

        if not (title and company and location_el and link_el and time_el):
            continue

        ttxt = time_el.get_text(strip=True)
        if not within_minutes(ttxt, max_age_minutes):
            continue

        kept += 1
        results.append(
            JobData(
                title=title.get_text(strip=True),
                company=company.get_text(strip=True),
                location=location_el.get_text(strip=True),
                job_link=(link_el.get("href") or "").split("?")[0],
                posted_date=ttxt,
            )
        )
        if len(results) >= max_jobs:
            break

    logger.info(f"kept after recency filter (≤ {max_age_minutes} min): {kept}")
    return results

# --------------- Scraper -----------------
def scrape_headless(keywords: str, location: str, minutes: int, max_jobs: int, tpr_seconds: int, storage_state: str | None) -> List[JobData]:
    url = (
        "https://www.linkedin.com/jobs/search"
        f"?keywords={quote(keywords)}"
        f"&location={quote(location)}"
        f"&f_TPR=r{tpr_seconds}"
        "&origin=JOB_SEARCH_PAGE_SEARCH_BUTTON"
    )
    logger.info(f"target URL: {url}")
    html = None

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled"])
        context_kwargs = {}
        if storage_state and Path(storage_state).exists():
            context_kwargs["storage_state"] = storage_state
            logger.info(f"using storage_state: {storage_state}")
        ctx = browser.new_context(**context_kwargs)

        page = ctx.new_page()
        page.set_default_navigation_timeout(45_000)

        # Navigate to jobs page (headless)
        logger.info("navigating to jobs page (headless)…")
        page.goto(url, wait_until="domcontentloaded")

        # Try to accept cookie banner quietly (if rendered in headless)
        for sel in [
            'button:has-text("Accept")',
            'button:has-text("I accept")',
            'button[aria-label="Accept cookies"]',
        ]:
            try:
                page.locator(sel).first.click(timeout=1500)
                logger.info("accepted cookies")
                break
            except Exception:
                pass

        # Wait for a results container (best-effort)
        containers = [
            "ul.jobs-search__results-list",
            "div.jobs-search-two-pane__results",
            "div.scaffold-layout__list-container",
            "main div.jobs-search-results-list",
        ]
        saw_any = False
        for sel in containers:
            try:
                page.wait_for_selector(sel, timeout=12_000)
                logger.info(f"saw results container: {sel}")
                saw_any = True
                break
            except Exception:
                continue
        if not saw_any:
            logger.warning("no known results container detected (continuing anyway)")

        # Scroll to load more results (headless scroll)
        logger.info("scrolling to load more…")
        for i in range(6):
            page.mouse.wheel(0, 20000)
            page.wait_for_timeout(1200 + int(random.random() * 400))

        html = page.content()
        browser.close()

    # Save raw HTML for inspection
    Path("debug_jobs.html").write_text(html or "", encoding="utf-8")
    logger.info("wrote debug_jobs.html")

    soup = BeautifulSoup(html or "", "html.parser")
    jobs = extract_jobs(soup, max_age_minutes=minutes, max_jobs=max_jobs)

    # Outputs
    with open("linkedin_jobs.json", "w", encoding="utf-8") as f:
        json.dump([asdict(j) for j in jobs], f, indent=2, ensure_ascii=False)
    logger.info(f"wrote linkedin_jobs.json (count={len(jobs)})")

    # CSV too
    with open("linkedin_jobs.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["title", "company", "location", "job_link", "posted_date"])
        w.writeheader()
        for j in jobs:
            w.writerow(asdict(j))
    logger.info(f"wrote linkedin_jobs.csv (count={len(jobs)})")

    return jobs

# --------------- CLI ---------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keywords", default="AI/ML Engineer")
    ap.add_argument("--location", default="Islamabad, Pakistan")
    ap.add_argument("--minutes", type=int, default=60, help="max age in minutes")
    ap.add_argument("--max", dest="max_jobs", type=int, default=100)
    ap.add_argument("--tpr", dest="tpr_seconds", type=int, default=3600, help="server-side time posted range (seconds)")
    ap.add_argument("--storage", dest="storage_state", default=None, help="path to Playwright storage_state.json (optional)")
    args = ap.parse_args()

    logger.info(f"run args: {args}")
    scrape_headless(
        keywords=args.keywords,
        location=args.location,
        minutes=args.minutes,
        max_jobs=args.max_jobs,
        tpr_seconds=args.tpr_seconds,
        storage_state=args.storage_state,
    )
    logger.info("done.")

if __name__ == "__main__":
    main()
