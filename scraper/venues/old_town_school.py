import re
from datetime import datetime
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

URL = "https://www.oldtownschool.org/concerts/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}
# e.g. "Wednesday · January 06 2027 · 7:30 PM CST · Maurer Hall"
DATE_RE = re.compile(r"([A-Z][a-z]+ \d{1,2} \d{4})")


def _parse_date(text):
    m = DATE_RE.search(text or "")
    if not m:
        return ""
    try:
        return datetime.strptime(m.group(1), "%B %d %Y").strftime("%Y-%m-%d")
    except ValueError:
        return ""


def get_artists() -> list[dict]:
    page = requests.get(URL, headers=HEADERS, timeout=30)
    page.raise_for_status()
    soup = BeautifulSoup(page.text, "html.parser")
    artists = []
    seen = set()
    for listing in soup.find_all("div", class_="concertListing"):
        title = listing.find("h3")
        if not (title and title.a):
            continue
        name = title.a.get_text(" ", strip=True)
        show_url = urljoin(URL, title.a.get("href", ""))
        date_p = next((p for p in listing.find_all("p") if DATE_RE.search(p.get_text())), None)
        show_date = _parse_date(date_p.get_text(" ", strip=True)) if date_p else ""
        if name and name not in seen:
            artists.append({"name": name, "show_url": show_url, "date": show_date})
            seen.add(name)
    return artists
