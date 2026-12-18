"""Download FOMC post-meeting statements from federalreserve.gov.

Usage:
    python fetch_statements.py

Reads the FOMC meeting-calendar page, finds every policy-statement link
(URLs of the form /newsevents/pressreleases/monetaryYYYYMMDDa.htm),
downloads each statement, extracts its text, and saves everything to
data/statements.json. Prints how many statements were loaded.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.federalreserve.gov"
CALENDAR_URL = BASE_URL + "/monetarypolicy/fomccalendars.htm"
STATEMENT_LINK = re.compile(r"/newsevents/pressreleases/monetary(\d{8})a\.htm")
HEADERS = {"User-Agent": "SI507-student-project (educational use)"}
OUTPUT = Path(__file__).parent / "data" / "statements.json"

# Lines from these markers onward are page boilerplate, not statement text.
STOP_MARKERS = ("For media inquiries", "Implementation Note", "Last Update")

# Header lines that come before the statement itself.
HEADER_PATTERNS = (
    re.compile(r"^[A-Z][a-z]+ \d{1,2}, \d{4}$"),              # "October 28, 2026"
    re.compile(r"^For (immediate )?release", re.IGNORECASE),     # "For release at 2:00 p.m. EDT"
    re.compile(r"approved the following statement", re.IGNORECASE),
)


@dataclass
class Statement:
    """One FOMC post-meeting statement.

    Invariants:
        - release_date is the date in the statement's URL.
        - text is non-empty and contains no page boilerplate
          (no "For media inquiries" or "Last Update" lines).
    """

    release_date: date
    url: str
    text: str

    @property
    def words(self) -> list[str]:
        """The statement split into words, in order."""
        return self.text.split()

    def to_dict(self) -> dict:
        d = asdict(self)
        d["release_date"] = self.release_date.isoformat()
        return d


def find_statement_urls(calendar_html: str) -> list[tuple[date, str]]:
    """Return (date, absolute URL) for every statement link, oldest first, no duplicates."""
    found = {}
    for match in STATEMENT_LINK.finditer(calendar_html):
        yyyymmdd = match.group(1)
        d = date(int(yyyymmdd[:4]), int(yyyymmdd[4:6]), int(yyyymmdd[6:]))
        found[d] = BASE_URL + match.group(0)
    return sorted(found.items())


def extract_statement_text(page_html: str) -> str:
    """Pull the statement paragraphs out of a press-release page."""
    soup = BeautifulSoup(page_html, "html.parser")
    container = soup.find(id="article") or soup
    paragraphs = []
    for p in container.find_all("p"):
        line = " ".join(p.get_text(" ", strip=True).split())
        if not line:
            continue
        if line.startswith(STOP_MARKERS):
            break
        if any(pat.search(line) for pat in HEADER_PATTERNS):
            continue
        paragraphs.append(line)
    return "\n\n".join(paragraphs)


def fetch_all(delay_seconds: float = 1.0) -> list[Statement]:
    """Download every statement linked from the calendar page."""
    calendar_html = requests.get(CALENDAR_URL, headers=HEADERS, timeout=30).text
    statements = []
    for release_date, url in find_statement_urls(calendar_html):
        page = requests.get(url, headers=HEADERS, timeout=30)
        page.encoding = "utf-8"  # the site is UTF-8; without this, dashes come out as "â"
        if page.status_code != 200:
            print(f"  skipped {url} (HTTP {page.status_code})")
            continue
        text = extract_statement_text(page.text)
        if "target range for the federal funds rate" not in text.lower():
            print(f"  skipped {url} (not a post-meeting statement)")
            continue
        if text:
            statements.append(Statement(release_date, url, text))
        time.sleep(delay_seconds)  
    return statements


def main() -> None:
    statements = fetch_all()
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps([s.to_dict() for s in statements], indent=2))

    if not statements:
        print("Loaded 0 statements.")
        return
    word_counts = [len(s.words) for s in statements]
    print(f"Loaded {len(statements)} FOMC statements "
          f"({statements[0].release_date} to {statements[-1].release_date})")
    print(f"Words per statement: min {min(word_counts)}, "
          f"max {max(word_counts)}, avg {sum(word_counts) / len(word_counts):.0f}")
    print(f"Saved to {OUTPUT}")
    print("\nFirst 300 characters of the latest statement:")
    print(statements[-1].text[:300])


if __name__ == "__main__":
    main()
