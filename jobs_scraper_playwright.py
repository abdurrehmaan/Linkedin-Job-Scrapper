# -*- coding: utf-8 -*-
"""
LinkedIn jobs (last hour) — Playwright + BeautifulSoup
Verbose diagnostics:
- prints each major step
- saves HTML to debug_jobs.html
- shows counts by selector and after recency filter
- writes linkedin_jobs.json
"""

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from dataclasses import dataclass, asdict
from typing import List
import json, re, time, sys

# ---------------- utils ----------------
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
    # If your UI is localized, add translations here.
    return False

def extract_jobs(soup: BeautifulSoup, max_age_minutes: int, max_jobs: int) -> List[JobData]:
    selector_sets = [
        ("li.jobs-search-results__list-item",),
        ("div.job-card-container",),
        ("div.base-card",),
    ]
    all_cards = []
    for sels in selector_sets:
        found = []
        for sel in sels:
            found += soup.select(sel)
        print(f"[parse] selector {sels} -> {len(found)} nodes")
        if found and not all_cards:
            all_cards = found

    results: List[JobData] = []
    kept = 0
    for i, card in enumerate(all_cards):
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

    print(f"[parse] kept after recency filter (≤ {max_age_minutes} min): {kept}")
    return results

# --------------- main scraper ---------------
def scrape_jobs_playwright(
    keywords: str,
    location: str,
    max_age_minutes: int = 60,
    max_jobs: int = 100,
    tpr_seconds: int = 3600,  # last hour
) -> List[JobData]:
    url = (
        "https://www.linkedin.com/jobs/search"
        f"?keywords={keywords}"
        f"&location={location}"
        f"&f_TPR=r{tpr_seconds}"
        "&origin=JOB_SEARCH_PAGE_SEARCH_BUTTON"
    )
    print(f"[run] target URL: {url}")

    with sync_playwright() as p:
        print("[pw] launching Chromium (headed)")
        browser = p.chromium.launch(headless=False)
        ctx = browser.new_context()

        # 1) Login tab (let any redirects happen here)
        login_page = ctx.new_page()
        print("[pw] opening login page…")
        login_page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")
        print("[pw] if asked, log in in the browser window. Waiting up to 120s for /feed or /jobs…")
        try:
            # proceed once you're at feed or jobs (or already logged in)
            login_page.wait_for_url(re.compile(r".*linkedin\.com/(feed|jobs).*"), timeout=120000)
            print("[pw] login finished / already logged in.")
        except Exception:
            print("[pw] did not see /feed|/jobs, continuing anyway (you might already be logged in).")

        # 2) Separate page for jobs (prevents the feed redirect race)
        page = ctx.new_page()
        print("[pw] navigating to jobs search…")
        page.goto(url, wait_until="domcontentloaded")

        # Try to accept cookie banners quietly
        for sel in [
            'button:has-text("Accept")',
            'button:has-text("I accept")',
            'button[aria-label="Accept cookies"]',
        ]:
            try:
                page.locator(sel).first.click(timeout=1500)
                print("[pw] accepted cookies")
                break
            except Exception:
                pass

        # Wait for results container(s) (non-fatal if not found)
        candidates = [
            "ul.jobs-search__results-list",
            "div.jobs-search-two-pane__results",
            "div.scaffold-layout__list-container",
            "main div.jobs-search-results-list",
        ]
        saw_any = False
        for sel in candidates:
            try:
                page.wait_for_selector(sel, timeout=10000)
                print(f"[pw] saw results container: {sel}")
                saw_any = True
                break
            except Exception:
                continue
        if not saw_any:
            print("[pw] did not see a known results container (continuing).")

        # Scroll to load more results
        print("[pw] scrolling to load more…")
        for i in range(6):
            page.mouse.wheel(0, 20000)
            page.wait_for_timeout(1200)

        html = page.content()
        browser.close()

    # Save raw HTML for inspection
    with open("debug_jobs.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("[io] wrote debug_jobs.html")

    soup = BeautifulSoup(html, "html.parser")
    jobs = extract_jobs(soup, max_age_minutes=max_age_minutes, max_jobs=max_jobs)

    with open("linkedin_jobs.json", "w", encoding="utf-8") as f:
        json.dump([asdict(j) for j in jobs], f, indent=2, ensure_ascii=False)
    print(f"[io] wrote linkedin_jobs.json (count={len(jobs)})")

    return jobs

# --------------- CLI ---------------
if __name__ == "__main__":
    # QUICK TEST: widen window once to confirm parsing works
    # After verifying, set tpr_seconds=3600 and max_age_minutes=60.
    jobs = scrape_jobs_playwright(
        keywords="AI/ML Engineer",
        location="Islamabad, Pakistan",
        max_age_minutes=60,     # try 720 once if you want to sanity-check
        max_jobs=100,
        tpr_seconds=3600,       # try 43200 (12h) once to sanity-check pipeline
    )
    print(f"[done] {len(jobs)} jobs")
