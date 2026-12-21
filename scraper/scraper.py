import json
import os
from datetime import datetime, timezone
from pathlib import Path

from spotify import update_playlist
# soldier_field, wrigley_field, northerly_island and united_center are paused (modules kept for later)
from venues import schubas, empty_bottle, thalia_hall, riviera, subterranean, salt_shed, metro, bottom_lounge, aragon, old_town_school

VENUES = [
    ("Schubas / Lincoln Hall",              schubas.get_artists,        "SPOTIFY_SCHUBAS_PLAYLIST_ID",        "https://www.lh-st.com/shows/"),
    ("Empty Bottle",                        empty_bottle.get_artists,   "SPOTIFY_EMPTY_BOTTLE_PLAYLIST_ID",   "https://www.emptybottle.com"),
    ("Thalia Hall",                         thalia_hall.get_artists,    "SPOTIFY_THALIA_HALL_PLAYLIST_ID",    "https://www.thaliahallchicago.com"),
    ("Riviera",                             riviera.get_artists,        "SPOTIFY_RIVIERA_PLAYLIST_ID",        "https://www.jamusa.com/venues/riviera-theatre"),
    ("Subterranean",                        subterranean.get_artists,   "SPOTIFY_SUBTERRANEAN_PLAYLIST_ID",   "https://www.subt.net"),
    ("Salt Shed",                           salt_shed.get_artists,      "SPOTIFY_SALT_SHED_PLAYLIST_ID",      "https://www.saltshedchicago.com/home#shows"),
    ("Metro",                               metro.get_artists,          "SPOTIFY_METRO_PLAYLIST_ID",          "https://metrochicago.com/events/"),
    ("Bottom Lounge",                       bottom_lounge.get_artists,  "SPOTIFY_BOTTOM_LOUNGE_PLAYLIST_ID",  "https://bottomlounge.com/events/"),
    ("Aragon Ballroom",                     aragon.get_artists,         "SPOTIFY_ARAGON_PLAYLIST_ID",         "https://www.aragonballroomchicago.com/shows"),
    ("Old Town School of Folk Music",       old_town_school.get_artists, "SPOTIFY_OLD_TOWN_SCHOOL_PLAYLIST_ID", "https://www.oldtownschool.org/concerts/"),
]

MANIFEST_PATH = Path(__file__).parent.parent / "docs" / "data.json"


def main():
    all_artists = []

    for name, get_artists, playlist_env, venue_url in VENUES:
        playlist_id = os.environ.get(playlist_env)
        if not playlist_id:
            print(f"Skipping {name}: {playlist_env} not set")
            continue
        print(f"\n=== {name} ===")
        try:
            artists = get_artists()
            artist_names = [a["name"] for a in artists]
            print(f"Found {len(artists)} artists: {artist_names}")
            if not artists:
                # Almost always a blocked or changed venue site, not a venue with no shows.
                # Leave the existing playlist alone rather than emptying it.
                print(f"WARNING: no artists found for {name}; leaving its playlist unchanged.")
                continue
            metadata = update_playlist(artist_names, playlist_id)
            print(f"Playlist updated.")
            meta_by_name = {m["name"]: m for m in metadata}
            for artist in artists:
                m = meta_by_name.get(artist["name"], {})
                all_artists.append({
                    "name": artist["name"],
                    "venue": artist.get("venue", name),
                    "venue_url": venue_url,
                    "show_url": artist.get("show_url", ""),
                    "date": artist.get("date", ""),
                    "spotify_url": m.get("spotify_url", ""),
                    "genres": m.get("genres", []),
                    "popularity": m.get("popularity", 0),
                })
        except Exception as e:
            print(f"Error processing {name}: {e}")

    manifest = {
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "artists": all_artists,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2))
    print(f"\nWrote {len(all_artists)} artists to {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
