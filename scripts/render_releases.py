#!/usr/bin/env python3
"""Render releases.json into crawlable homepage HTML and JSON-LD."""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
RELEASES = ROOT / "data" / "releases.json"
OVERRIDES = ROOT / "data" / "overrides.json"

SPOTIFY_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 0C5.4 0 0 5.4 0 12s5.4 12 12 12 12-5.4 12-12S18.66 0 12 0zm5.521 17.34c-.24.359-.66.48-1.021.24-2.82-1.74-6.36-2.101-10.561-1.141-.418.122-.779-.179-.899-.539-.12-.421.18-.78.54-.9 4.56-1.021 8.52-.6 11.64 1.32.42.18.479.659.301 1.02zm1.44-3.3c-.301.42-.841.6-1.262.3-3.239-1.98-8.159-2.58-11.939-1.38-.479.12-1.02-.12-1.14-.6-.12-.48.12-1.021.6-1.141C9.6 9.9 15 10.561 18.72 12.84c.361.181.54.78.241 1.2zm.12-3.36C15.24 8.4 8.82 8.16 5.16 9.301c-.6.179-1.2-.181-1.38-.721-.18-.601.18-1.2.72-1.381 4.26-1.26 11.28-1.02 15.721 1.621.539.3.719 1.02.419 1.56-.299.421-1.02.599-1.559.3z"/></svg>'
APPLE_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.71 19.5C17.88 20.74 17 21.95 15.66 21.97C14.32 22 13.89 21.18 12.37 21.18C10.84 21.18 10.37 21.95 9.1 22C7.78 22.05 6.8 20.68 5.96 19.47C4.25 17 2.94 12.45 4.7 9.39C5.57 7.87 7.13 6.91 8.82 6.88C10.1 6.86 11.32 7.75 12.11 7.75C12.89 7.75 14.37 6.68 15.92 6.84C16.57 6.87 18.39 7.1 19.56 8.82C19.47 8.88 17.39 10.1 17.41 12.63C17.44 15.65 20.06 16.66 20.09 16.67C20.06 16.74 19.67 18.11 18.71 19.5ZM13 3.5C13.73 2.67 14.94 2.04 15.94 2C16.07 3.17 15.6 4.35 14.9 5.19C14.21 6.04 13.07 6.7 11.95 6.61C11.8 5.46 12.36 4.26 13 3.5Z"/></svg>'
PLAY_ICON = '<svg class="icon-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg>'
PAUSE_ICON = '<svg class="icon-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 5h3.2v14H7zm6.8 0H17v14h-3.2z"/></svg>'


def load():
    releases = json.loads(RELEASES.read_text())["releases"]
    overrides = json.loads(OVERRIDES.read_text()) if OVERRIDES.exists() else {}
    return releases, overrides


def display(release, overrides):
    extra = overrides.get(str(release["collectionId"]), {})
    title = extra.get("title") or release["title"]
    meta = extra.get("meta")
    if not meta:
        if release.get("releaseType") == "EP":
            meta = f"EP · {release['year']}"
        elif release.get("featured"):
            songs = release.get("trackCount")
            meta = f"{release['year']} · {songs} songs" if songs else release["year"]
        else:
            meta = release.get("year") or ""
    return title, meta


def preview_button(title, preview_url):
    if not preview_url:
        return ""
    label = html.escape(f"Play {title} preview")
    return (
        f'<button class="preview" type="button" data-preview="{html.escape(preview_url, quote=True)}" '
        f'aria-label="{label}" aria-pressed="false">{PLAY_ICON}{PAUSE_ICON}'
        f'<span class="preview-progress" aria-hidden="true"><span></span></span></button>'
    )


def links(release, title):
    safe = html.escape(title)
    spotify = html.escape(release["spotifyUrl"], quote=True)
    apple = html.escape(release["appleUrl"], quote=True)
    return (
        f'<a href="{spotify}" target="_blank" rel="noopener noreferrer" aria-label="{safe} on Spotify">{SPOTIFY_ICON}</a>'
        f'<a href="{apple}" target="_blank" rel="noopener noreferrer" aria-label="{safe} on Apple Music">{APPLE_ICON}</a>'
        f'{preview_button(title, release.get("previewUrl"))}'
    )


def render_album(release, overrides):
    title, meta = display(release, overrides)
    cover = html.escape(release["cover"], quote=True)
    return f'''    <section class="album wrap" id="album" aria-labelledby="album-title">
      <p class="kicker">The album</p>
      <img class="album-cover" src="{cover}" width="900" height="900" alt="{html.escape(title)} album cover" loading="lazy">
      <h2 id="album-title">{html.escape(title)}</h2>
      <p class="meta">{html.escape(meta)}</p>
      <div class="pair">
        {links(release, title)}
      </div>
    </section>'''


def render_single(release, overrides):
    title, meta = display(release, overrides)
    cover = html.escape(release["cover"], quote=True)
    alt = f"{title} EP cover" if release.get("releaseType") == "EP" else f"{title} cover"
    return f'''        <article class="release">
          <img src="{cover}" width="900" height="900" alt="{html.escape(alt)}" loading="lazy">
          <h3>{html.escape(title)}</h3>
          <p class="meta">{html.escape(meta)}</p>
          <div class="pair">
            {links(release, title)}
          </div>
        </article>'''


def render_jsonld(releases, overrides):
    graph = [
        {
            "@type": "MusicGroup",
            "@id": "https://clononly.com/#artist",
            "name": "Clon Only",
            "alternateName": ["CLON", "Clon"],
            "url": "https://clononly.com/",
            "logo": "https://clononly.com/images/logo-512.png",
            "image": "https://clononly.com/images/og.jpg",
            "genre": ["Afrobeats", "Bongo Flava", "R&B"],
            "foundingLocation": {"@type": "Place", "name": "Tanzania"},
            "email": "business@clononly.com",
            "sameAs": [
                "https://open.spotify.com/artist/0dAoBT13AT860vuvz4Bzip",
                "https://music.apple.com/tz/artist/clon/1726079036",
                "https://youtube.com/@clononly",
            ],
        },
        {
            "@type": "Organization",
            "@id": "https://clononly.com/#organization",
            "name": "Clon Only",
            "alternateName": "CLON",
            "url": "https://clononly.com/",
            "email": "business@clononly.com",
            "logo": {
                "@type": "ImageObject",
                "url": "https://clononly.com/images/logo-512.png",
                "width": 512,
                "height": 512,
            },
            "image": "https://clononly.com/images/logo-512.png",
        },
        {
            "@type": "WebSite",
            "@id": "https://clononly.com/#website",
            "name": "Clon Only",
            "alternateName": "CLON",
            "url": "https://clononly.com/",
            "publisher": {"@id": "https://clononly.com/#organization"},
        },
    ]
    for release in releases:
        title, _meta = display(release, overrides)
        node = {
            "@type": release.get("schemaType") or "MusicRecording",
            "name": title,
            "url": release["spotifyUrl"],
            "image": "https://clononly.com/" + release["cover"],
            "datePublished": release.get("year"),
            "byArtist": {"@id": "https://clononly.com/#artist"},
            "sameAs": [release["spotifyUrl"], release["appleUrl"]],
        }
        if title != release["title"]:
            node["alternateName"] = release["title"]
        if release.get("trackCount") and release.get("schemaType") == "MusicAlbum":
            node["numTracks"] = release["trackCount"]
        if release.get("releaseType") == "EP":
            node["albumReleaseType"] = "https://schema.org/EPRelease"
        graph.append(node)
    payload = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)
    indented = "\n".join("  " + line if line else line for line in payload.splitlines())
    return f'  <script type="application/ld+json">\n{indented}\n  </script>'


def replace_between(text, start, end, replacement):
    a = text.index(start)
    b = text.index(end, a)
    return text[: a + len(start)] + "\n" + replacement + "\n" + text[b:]


def render():
    releases, overrides = load()
    featured = next(r for r in releases if r.get("featured"))
    singles = [r for r in releases if not r.get("featured")]
    page = INDEX.read_text()
    page = replace_between(page, "<!-- releases:jsonld -->", "<!-- /releases:jsonld -->", render_jsonld(releases, overrides))
    page = replace_between(page, "<!-- releases:album -->", "<!-- /releases:album -->", render_album(featured, overrides))
    singles_html = "\n".join(render_single(r, overrides) for r in singles)
    page = replace_between(page, "<!-- releases:singles -->", "<!-- /releases:singles -->", singles_html)
    INDEX.write_text(page)
    return len(releases)


if __name__ == "__main__":
    print(f"rendered {render()} releases")
