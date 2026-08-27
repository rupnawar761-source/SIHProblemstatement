"""
SIH 2026 Problem Statement Scraper (server-rendered HTML version)
===================================================================

Confirmed via DevTools: sih.gov.in/sih2026PS renders the full problem
statement table server-side (Laravel backend). The table title cells look
like this:

    <td ... data-toggle="modal" data-target="#ViewProblemStatement26001">
        AI-Based early warning and landslide Risk Monitoring System in NER
    </td>

And there's a matching hidden modal elsewhere in the page:

    <div id="ViewProblemStatement26001" class="modal">
        ... full description, organization, category, etc ...
    </div>

So we do NOT need Selenium/browser automation — a single `requests.get()`
+ BeautifulSoup pass gets everything already in the page source.

INSTALL:
    pip install requests beautifulsoup4 --break-system-packages

USAGE:
    python scrape_sih.py
"""

import json
import re
import requests
from bs4 import BeautifulSoup

PAGE_URL = "https://sih.gov.in/sih2026PS"

AI_ML_KEYWORDS = [
    "artificial intelligence",
    "machine learning",
    " ai ",
    "ai-based",
    "ai based",
    "ai-powered",
    "ai/ml",
    "deep learning",
    "neural network",
    "computer vision",
    "natural language processing",
    " nlp ",
    "predictive analytics",
    "generative ai",
    "chatbot",
    "recommendation system",
    "image recognition",
    "speech recognition",
    " llm ",
]

OUTPUT_ALL = "sih_2026_all_problem_statements.json"
OUTPUT_AIML = "sih_2026_aiml_problem_statements.json"


def is_ai_ml(text: str) -> bool:
    t = f" {text.lower()} "
    return any(kw in t for kw in AI_ML_KEYWORDS)


def fetch_page():
    """
    Fetch the page with a real-browser-like session.
    A plain script-style request often gets blocked by WAF/bot detection,
    so we set headers that mimic an actual browser request, and use a
    Session so cookies (laravel_session, XSRF-TOKEN) are handled properly.
    """
    session = requests.Session()
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://sih.gov.in/",
    }
    resp = session.get(PAGE_URL, headers=headers, timeout=30)
    resp.raise_for_status()
    return resp.text


def parse_problem_statements(html: str):
    soup = BeautifulSoup(html, "html.parser")
    results = []

    # Every title cell looks like:
    # <td data-toggle="modal" data-target="#ViewProblemStatement26001">Title text</td>
    title_cells = soup.find_all(attrs={"data-toggle": "modal", "data-target": True})

    for cell in title_cells:
        target = cell.get("data-target", "")
        if not target.startswith("#ViewProblemStatement"):
            continue

        ps_id = target.replace("#ViewProblemStatement", "").strip()
        title = cell.get_text(strip=True)

        # Try to pull sibling <td> cells in the same <tr> for extra context
        # (e.g. organization, category, domain bucket) — column order can
        # vary, so we just grab all cell text in that row as a fallback.
        row = cell.find_parent("tr")
        row_cells = [td.get_text(strip=True) for td in row.find_all("td")] if row else []

        # Try to find the matching modal for full description
        modal = soup.find(id=f"ViewProblemStatement{ps_id}")
        description = modal.get_text(" ", strip=True) if modal else ""

        results.append(
            {
                "ps_id": ps_id,
                "title": title,
                "row_cells": row_cells,
                "description": description,
            }
        )

    return results


def main():
    print(f"[*] Fetching {PAGE_URL} ...")
    html = fetch_page()
    print(f"[+] Got {len(html):,} characters of HTML.")

    all_ps = parse_problem_statements(html)
    print(f"[+] Parsed {len(all_ps)} problem statements.")

    if not all_ps:
        print(
            "[-] No problem statements found. Possible causes:\n"
            "    - The page might require JS to inject data-target attributes\n"
            "      dynamically (unlikely given what you found, but possible for\n"
            "      some rows).\n"
            "    - Request may have been blocked (check html length above — if\n"
            "      it's small, e.g. <5000 chars, you probably got a challenge/\n"
            "      block page instead of the real page).\n"
            "    - Save the html to a file and inspect it: \n"
            "        with open('debug.html','w',encoding='utf-8') as f: f.write(html)\n"
        )
        with open("debug.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("[*] Saved raw response to debug.html for inspection.")
        return

    with open(OUTPUT_ALL, "w", encoding="utf-8") as f:
        json.dump(all_ps, f, indent=2, ensure_ascii=False)
    print(f"[+] Saved all {len(all_ps)} problem statements -> {OUTPUT_ALL}")

    aiml = [p for p in all_ps if is_ai_ml(p["title"] + " " + p["description"])]
    with open(OUTPUT_AIML, "w", encoding="utf-8") as f:
        json.dump(aiml, f, indent=2, ensure_ascii=False)
    print(f"[+] Filtered {len(aiml)} AI/ML-related problem statements -> {OUTPUT_AIML}")

    print("\n--- AI/ML Problem Statement Titles ---")
    for p in aiml:
        print(f"  [{p['ps_id']}] {p['title']}")


if __name__ == "__main__":
    main()