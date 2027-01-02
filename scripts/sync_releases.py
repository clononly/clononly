#!/usr/bin/env python3
"""Append new Apple Music releases. Never removes or rewrites existing entries."""

import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from datetime import date
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RELEASES = ROOT / "data" / "releases.json"
SITEMAP = ROOT / "sitemap.xml"
COVERS = ROOT / "images" / "covers"
ARTIST_ID = "1726079036"
SPOTIFY_ARTIST = "https://open.spotify.com/artist/0dAoBT13AT860vuvz4Bzip"
UA = "ClonOnlySite/1.0 (+https://clononly.com/)"


def fetch(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=40) as response:
        data = response.read()
    return data if binary else data.decode("utf-8", "replace")


def fetch_json(url):
    return json.loads(fetch(url))


def itunes_collections():
    found = {}
    for country in ("tz", "us"):
        for entity in ("album", "song"):
            url = (
                "https://itunes.apple.com/lookup?"
                + urllib.parse.urlencode(
                    {"id": ARTIST_ID, "entity": entity, "country": country, "limit": 200}
                )
            )
            for item in fetch_json(url).get("results", []):
                cid = str(item.get("collectionId") or "")
                if not cid or item.get("wrapperType") == "artist":
                    continue
                if item.get("wrapperType") == "collection" and item.get("collectionName"):
                    current = found.get(cid)
                    # Prefer the Tanzania store record when both countries return the release.
                    if current is None or country == "tz" or not current.get("artworkUrl100"):
                        tracks = (current or {}).get("_tracks", [])
                        found[cid] = item
                        if tracks:
                            found[cid]["_tracks"] = tracks
                elif item.get("wrapperType") == "track" and item.get("previewUrl"):
                    slot = found.setdefault(cid, {"collectionId": item["collectionId"]})
                    slot.setdefault("_tracks", []).append(item)
    return found


def lead_preview(collection):
    tracks = [t for t in collection.get("_tracks", []) if t.get("previewUrl")]
    if not tracks:
        cid = collection.get("collectionId")
        if not cid:
            return None, None
        data = fetch_json(
            "https://itunes.apple.com/lookup?"
            + urllib.parse.urlencode({"id": cid, "entity": "song", "country": "tz", "limit": 200})
        )
        tracks = [t for t in data.get("results", []) if t.get("wrapperType") == "track" and t.get("previewUrl")]
    if not tracks:
        return None, None
    tracks.sort(key=lambda t: t.get("trackNumber") or 99)
    lead = tracks[0]
    return lead.get("previewUrl"), lead.get("trackName")


def normalize(title):
    text = unicodedata.normalize("NFKD", title or "")
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower()
    text = re.sub(r"\s*-\s*(single|ep)\s*$", "", text)
    text = re.sub(r"\(feat\.[^)]*\)", "", text)
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def spotify_catalog():
    html = fetch(SPOTIFY_ARTIST)
    catalog = []
    for match in re.finditer(r'href="/album/([A-Za-z0-9]{22})"', html):
        chunk = html[match.end() : match.end() + 700]
        texts = re.findall(r">([^<>]{1,80})<", chunk)
        title = next((t.strip() for t in texts if t.strip() and "•" not in t and t.strip() not in {"Albums", "Single"}), "")
        if title:
            catalog.append((normalize(title), match.group(1)))
    return catalog


def youtube_url_for(title):
    query = urllib.parse.urlencode({"search_query": f"Clon {title}"})
    try:
        page = fetch(f"https://www.youtube.com/results?{query}")
    except Exception as exc:
        print(f"youtube lookup failed for {title}: {exc}")
        return None
    match = re.search(r"watch\?v=([A-Za-z0-9_-]{11})", page)
    if not match:
        return None
    return f"https://www.youtube.com/watch?v={match.group(1)}"


def spotify_url_for(title, catalog):
    key = normalize(title)
    for name, album_id in catalog:
        if name == key or name.startswith(key) or key.startswith(name):
            return f"https://open.spotify.com/album/{album_id}"
    return SPOTIFY_ARTIST


def slugify(title):
    text = normalize(title).replace(" ", "-")
    return text or "release"


def save_cover(artwork_url, slug):
    url = re.sub(r"/\d+x\d+bb\.", "/900x900bb.", artwork_url)
    raw = fetch(url, binary=True)
    image = Image.open(BytesIO(raw)).convert("RGB")
    image = image.resize((900, 900), Image.Resampling.LANCZOS)
    path = COVERS / f"{slug}.webp"
    n = 2
    while path.exists():
        path = COVERS / f"{slug}-{n}.webp"
        n += 1
    image.save(path, "WEBP", quality=82, method=6)
    return f"images/covers/{path.name}"


def clean_title(name):
    title = re.sub(r"\s*-\s*(Single|EP)\s*$", "", name or "").strip()
    title = re.sub(r"\s*\(feat\.[^)]*\)\s*", " ", title).strip()
    return re.sub(r"\s+", " ", title)


def year_of(collection):
    stamp = collection.get("releaseDate") or ""
    return stamp[:4]


def bump_service_worker():
    path = ROOT / "sw.js"
    text = path.read_text()
    stamp = date.today().isoformat()
    version = f"clon-shell-{stamp}-releases"
    if f'const VERSION = "{version}";' in text:
        version = f"{version}-{int(time.time())}"
    updated = re.sub(r'const VERSION = "[^"]+";', f'const VERSION = "{version}";', text, count=1)
    if updated == text:
        raise SystemExit("service worker cache version was not updated")
    path.write_text(updated)
    print("service worker", version)


def update_sitemap():
    text = SITEMAP.read_text()
    today = date.today().isoformat()
    updated = re.sub(r"<lastmod>[^<]*</lastmod>", f"<lastmod>{today}</lastmod>", text, count=1)
    if updated != text:
        SITEMAP.write_text(updated)


def sync():
    payload = json.loads(RELEASES.read_text())
    releases = payload["releases"]
    known = {str(item["collectionId"]) for item in releases}
    remote = itunes_collections()
    new_ids = [cid for cid in remote if cid not in known and remote[cid].get("collectionName")]
    # Newest first, without reordering the releases already on the site.
    new_ids.sort(key=lambda cid: remote[cid].get("releaseDate") or "", reverse=True)

    catalog = []
    if new_ids:
        try:
            catalog = spotify_catalog()
        except Exception as exc:
            print(f"spotify lookup failed, using artist URL: {exc}")

    added = []
    for cid in new_ids:
        collection = remote[cid]
        apple_title = collection.get("collectionName") or ""
        title = clean_title(apple_title)
        preview_url, preview_track = lead_preview(collection)
        slug = slugify(title)
        cover = save_cover(collection["artworkUrl100"], slug)
        apple_url = collection.get("collectionViewUrl") or f"https://music.apple.com/album/{cid}"
        apple_url = apple_url.split("?")[0]
        kind = "MusicAlbum" if (collection.get("trackCount") or 1) > 3 or apple_title.endswith(" - EP") else "MusicRecording"
        entry = {
            "collectionId": cid,
            "title": title,
            "year": year_of(collection),
            "cover": cover,
            "appleUrl": apple_url,
            "spotifyUrl": spotify_url_for(apple_title, catalog) if catalog else spotify_url_for(title, catalog),
            "schemaType": kind,
        }
        youtube_url = youtube_url_for(title)
        if youtube_url:
            entry["youtubeUrl"] = youtube_url
        if collection.get("trackCount"):
            entry["trackCount"] = collection["trackCount"]
        if apple_title.endswith(" - EP"):
            entry["releaseType"] = "EP"
            entry["schemaType"] = "MusicAlbum"
        if preview_url:
            entry["previewUrl"] = preview_url
            entry["previewTrack"] = preview_track
        added.append(entry)

    if not added:
        print("no new releases")
        return 0

    # Keep the featured album first, then insert new releases ahead of the existing grid.
    featured = [item for item in releases if item.get("featured")]
    rest = [item for item in releases if not item.get("featured")]
    payload["releases"] = featured + added + rest
    RELEASES.write_text(json.dumps(payload, indent=2) + "\n")
    update_sitemap()
    bump_service_worker()
    print("added", ", ".join(item["title"] for item in added))
    return len(added)


if __name__ == "__main__":
    sync()
    from render_releases import render

    render()
