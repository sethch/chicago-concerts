import json
from datetime import date

import requests
from bs4 import BeautifulSoup

# subt.net and AXS (Subterranean's ticket seller) both block automated requests (HTTP 403),
# so read the schema.org event data on Songkick's venue pages instead. Songkick doesn't list
# every Subterranean show, so this playlist may be missing some.
URLS = [
    "https://www.songkick.com/venues/262-subterranean",
    "https://www.songkick.com/venues/2994203-downstairs-at-subterranean",
]
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}


def _events(url):
    page = requests.get(url, headers=HEADERS, timeout=30)
    page.raise_for_status()
    soup = BeautifulSoup(page.text, "html.parser")
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(tag.string or "")
        except ValueError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if isinstance(item, dict) and item.get("@type") in ("MusicEvent", "Event"):
                yield item


def get_artists() -> list[dict]:
    today = date.today().isoformat()
    shows = []
    for url in URLS:
        try:
            shows.extend(_events(url))
        except requests.RequestException as e:
            print(f"Subterranean: could not read {url}: {e}")

    artists = []
    seen = set()
    for event in sorted(shows, key=lambda e: e.get("startDate", "")):
        show_date = (event.get("startDate") or "")[:10]
        if show_date and show_date < today:
            continue
        performers = event.get("performer") or []
        if isinstance(performers, dict):
            performers = [performers]
        # Headliner is listed first; fall back to the event name ("Artist @ Subterranean")
        name = performers[0].get("name", "") if performers else event.get("name", "").split(" @ ")[0]
        name = name.strip()
        if name and name not in seen:
            artists.append({"name": name, "show_url": event.get("url", ""), "date": show_date})
            seen.add(name)
    return artists
