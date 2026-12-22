# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.50: the link /nowplaying link (Alt+comma) sends for a song or video.

A browser's address is only used when it is the page of a song or video on one of a
few sites, and only its part that names the song is kept: never a list you made, where
you are in it, or who shared it with you. Any other address is never sent.

Spotify, Deezer, Tidal, Apple Music and Amazon Music go on playing one song while the
page shows another, so their addresses in a browser are not used. For those, and for
players that give no address, the link is a YouTube search for the song. It is made
here, from the title and artist: nothing is looked up."""

from __future__ import annotations

import re
from urllib.parse import parse_qs, quote_plus, urlsplit

SEARCH = "https://www.youtube.com/results?search_query="
SEARCH_LONGEST = 160  # characters of the search, as they are in the address
VIDEO = re.compile(r"[A-Za-z0-9_-]{11}")
YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com"}
# First part of a Twitch address that is not somebody's channel.
TWITCH_PAGES = {
    "bits", "directory", "downloads", "drops", "friends", "inventory", "jobs", "login", "messages",
    "moderator", "p", "popout", "prime", "search", "settings", "signup", "store", "subscriptions",
    "team", "turbo", "u", "user", "videos", "wallet",
}  # fmt: skip


def words_of(text: str) -> set[str]:
    return {word for word in re.findall(r"[a-z0-9]+", text.lower()) if len(word) > 2}


def song_link(address: str, title: str = "") -> tuple[str, str]:
    """The site and the clean link of a song's page, or ("", "") if it is not one.

    Browsers leave https:// out of the address they show, so it may be missing."""
    address = address.strip()
    if found := re.fullmatch(r"spotify:(track|episode):([A-Za-z0-9]{22})", address):
        return "Spotify", f"https://open.spotify.com/{found[1]}/{found[2]}"
    if not address or re.search(r"[\s\x00-\x1f\x7f\\]", address):
        return "", ""
    if "://" not in address:
        address = "https://" + address
    try:
        parts = urlsplit(address)
        query = parse_qs(parts.query)
    except ValueError:
        return "", ""
    if parts.scheme not in ("http", "https"):
        return "", ""
    host, path = parts.netloc.lower(), [part for part in parts.path.split("/") if part]
    if host in YOUTUBE_HOSTS or host == "music.youtube.com":
        video = ""
        if path == ["watch"]:
            video = query.get("v", [""])[0]
        elif len(path) == 2 and path[0] in ("shorts", "live"):
            video = path[1]
        if VIDEO.fullmatch(video):
            if host == "music.youtube.com":
                return "YouTube Music", f"https://music.youtube.com/watch?v={video}"
            return "YouTube", f"https://www.youtube.com/watch?v={video}"
    elif host in ("soundcloud.com", "www.soundcloud.com", "m.soundcloud.com"):
        # It too plays on while other pages show, so the address must be named like the song.
        if (
            len(path) == 2
            and all(re.fullmatch(r"[\w-]+", part, re.ASCII) for part in path)
            and words_of(path[1].replace("_", "-")) & words_of(title)
        ):
            return "SoundCloud", f"https://soundcloud.com/{path[0]}/{path[1]}"
    elif re.fullmatch(r"[a-z0-9-]+\.bandcamp\.com", host):
        if len(path) == 2 and path[0] in ("track", "album") and re.fullmatch(r"[\w-]+", path[1], re.ASCII):
            return "Bandcamp", f"https://{host}/{path[0]}/{path[1]}"
    elif host in ("twitch.tv", "www.twitch.tv", "m.twitch.tv"):
        if len(path) == 2 and path[0] == "videos" and re.fullmatch(r"[0-9]+", path[1]):
            return "Twitch", f"https://www.twitch.tv/videos/{path[1]}"
        name = path[0] if len(path) == 1 else ""
        if re.fullmatch(r"\w{3,25}", name, re.ASCII) and name.lower() not in TWITCH_PAGES:
            return "Twitch", f"https://www.twitch.tv/{name}"
    elif host in ("vimeo.com", "www.vimeo.com") and len(path) == 1 and re.fullmatch(r"[0-9]+", path[0]):
        return "Vimeo", f"https://vimeo.com/{path[0]}"
    return "", ""


def search_link(title: str, artist: str = "") -> str:
    """A YouTube search for a song, kept short by leaving words off the end."""
    words = f"{title} {artist}".split()
    # A title with no spaces, as in Japanese, can be too long as one word.
    while len(quote_plus(" ".join(words))) > SEARCH_LONGEST:
        if len(words) > 1:
            words.pop()
        else:
            words = [words[0][:-1]]
    return SEARCH + quote_plus(" ".join(words))


def with_link(said: str, title: str, artist: str, link: str, room: int) -> str:
    """What is sent: said, then the link, all in one message, so the link is never cut in
    two. room is how many bytes fit; said is what is made shorter if it must be."""
    end = f": {link}" if link else f". YouTube search: {search_link(title, artist)}"
    left = room - len(end.encode())
    if len(said.encode()) > left:
        said = said.encode()[: max(left - 3, 0)].decode("utf-8", "ignore").rstrip() + "..."
    return said + end
