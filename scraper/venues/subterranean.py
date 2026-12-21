from venues import songkick

# subt.net and AXS (Subterranean's ticket seller) both block automated requests (HTTP 403),
# so use Songkick's listings for the main room and downstairs. This may miss some shows.
SONGKICK_VENUES = ("262-subterranean", "2994203-downstairs-at-subterranean")


def get_artists() -> list[dict]:
    return songkick.get_artists(*SONGKICK_VENUES)
