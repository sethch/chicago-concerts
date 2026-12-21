import requests
from bs4 import BeautifulSoup
from datetime import datetime

from venues import songkick

# rivieratheatre.com now redirects to Jam Productions' site, which rejects requests that
# don't look like a real browser, and also rejects GitHub Actions' servers (HTTP 406).
# Try it first (fuller listing); fall back to Songkick (partial listing) if blocked.
URL = "https://www.jamusa.com/venues/riviera-theatre"
SONGKICK_VENUE = "1284-riviera-theatre"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def _parse_date(text):
    try:
        return datetime.strptime(text.strip(), "%B %d %Y").strftime("%Y-%m-%d")
    except ValueError:
        return ""


def get_artists() -> list[dict]:
    try:
        artists = _from_jam()
        if artists:
            return artists
        print("Riviera: no events found on jamusa.com, falling back to Songkick")
    except requests.RequestException as e:
        print(f"Riviera: jamusa.com unavailable ({e}), falling back to Songkick")
    return songkick.get_artists(SONGKICK_VENUE)


def _from_jam() -> list[dict]:
    page = requests.get(URL, headers=HEADERS, timeout=30)
    page.raise_for_status()
    soup = BeautifulSoup(page.text, "html.parser")
    artists = []
    seen = set()
    for item in soup.find_all("div", class_="eventItem"):
        title = item.find("h3", class_="title")
        if title and title.a:
            name = title.a.text.strip()
            show_url = title.a.get("href", "")
            date_el = item.find("div", class_="date")
            show_date = _parse_date(date_el.get("aria-label", "")) if date_el else ""
            if name and name not in seen:
                artists.append({"name": name, "show_url": show_url, "date": show_date})
                seen.add(name)
    return artists
