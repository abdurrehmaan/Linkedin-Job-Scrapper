# -*- coding: utf-8 -*-
import re, sys
from pathlib import Path
from urllib.parse import quote
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

SEARCH = "https://www.linkedin.com/jobs/search"
SEE_MORE = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"

def extract_geo_id(html: str):
    for pat in [
        r'"geoId"\s*:\s*"?(?P<id>\d+)"?',
        r'"selectedGeoId"\s*:\s*"?(?P<id>\d+)"?',
        r'data-geo-id="(?P<id>\d+)"',
    ]:
        m = re.search(pat, html)
        if m:
            return m.group("id")
    return None

def main(keywords="AI/ML Engineer", location="Islamabad, Pakistan", tpr=3600, storage=None):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled","--no-sandbox"])
        ctx_kwargs = {}
        if storage:
            ctx_kwargs["storage_state"] = storage
        ctx = browser.new_context(**ctx_kwargs)

        search_url = f"{SEARCH}?keywords={quote(keywords)}&location={quote(location)}&f_TPR=r{tpr}"
        print("[diag] GET search:", search_url)
        r = ctx.request.get(search_url)
        print("[diag] search status:", r.status)

        html = r.text()
        Path("diag_search.html").write_text(html, encoding="utf-8")
        gid = extract_geo_id(html)
        print("[diag] geoId:", gid)

        # Build seeMore URL (geoId optional)
        params = [
            ("keywords", keywords),
            ("location", location),
            ("start", "0"),
            ("f_TPR", f"r{tpr}"),
        ]
        if gid:
            params.append(("geoId", gid))
        q = "&".join(f"{k}={quote(v)}" for k, v in params)
        sm_url = f"{SEE_MORE}?{q}"
        print("[diag] GET seeMore:", sm_url)

        rr = ctx.request.get(sm_url, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Referer": search_url,
        })
        txt = rr.text()
        Path("diag_see_more.html").write_text(txt, encoding="utf-8")
        print("[diag] seeMore status:", rr.status, "len:", len(txt))

        soup = BeautifulSoup(txt, "html.parser")
        cards = soup.select("div.base-card")
        print("[diag] cards:", len(cards))

        browser.close()

if __name__ == "__main__":
    # usage examples:
    #   py li_diag.py
    #   py li_diag.py "AI/ML Engineer" "Islamabad, Pakistan"
    #   py li_diag.py "AI/ML Engineer" "Islamabad, Pakistan" 3600 storage_state.json
    kw = sys.argv[1] if len(sys.argv) > 1 else "AI/ML Engineer"
    loc = sys.argv[2] if len(sys.argv) > 2 else "Islamabad, Pakistan"
    tpr = int(sys.argv[3]) if len(sys.argv) > 3 else 3600
    storage = sys.argv[4] if len(sys.argv) > 4 else None
    main(kw, loc, tpr, storage)
