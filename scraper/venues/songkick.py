"""Shared helper: read upcoming shows from Songkick venue pages.

Used for venues whose own sites block automated requests. Songkick embeds schema.org
MusicEvent data on each venue page. It doesn't list every show, so treat results as partial.
"""
import json
from datetime import date

import requests
from bs4 import BeautifulSoup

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


def get_artists(*venue_slugs: str) -> list[dict]:
    """venue_slugs like "262-subterranean" (from songkick.com/venues/<slug>)."""
    today = date.today().isoformat()
    shows = []
    for slug in venue_slugs:
        url = f"https://www.songkick.com/venues/{slug}"
        try:
            shows.extend(_events(url))
        except requests.RequestException as e:
            print(f"Songkick: could not read {url}: {e}")

    artists = []
    seen = set()
    for event in sorted(shows, key=lambda e: e.get("startDate", "")):
        show_date = (event.get("startDate") or "")[:10]
        if show_date and show_date < today:
            continue
        performers = event.get("performer") or []
        if isinstance(performers, dict):
            performers = [performers]
        # Headliner is listed first; fall back to the event name ("Artist @ Venue")
        name = performers[0].get("name", "") if performers else event.get("name", "").split(" @ ")[0]
        name = name.strip()
        if name and name not in seen:
            artists.append({"name": name, "show_url": event.get("url", ""), "date": show_date})
            seen.add(name)
    return artists
