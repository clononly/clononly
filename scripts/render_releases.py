#!/usr/bin/env python3
"""Render releases.json into crawlable homepage HTML and JSON-LD."""

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
RELEASES = ROOT / "data" / "releases.json"
OVERRIDES = ROOT / "data" / "overrides.json"
GALLERY = ROOT / "data" / "gallery.json"
SITEMAP = ROOT / "sitemap.xml"
MUSIC = ROOT / "music"
SITE = "https://clononly.com"
SITE_TITLE = "Clon - Clon Only"
SITE_DESCRIPTION = (
    "Clon (Clon Only) is a Tanzanian singer-songwriter blending Afrobeats, Bongo Flava and R&B. "
    "Stream the latest music, watch videos and book Clon. "
    "Clon Only - msanii wa Afrobeats na Bongo Flava kutoka Tanzania. "
    "Clon Only, the Tanzanian Afrobeats and Bongo Flava artist."
)
ARTIST_NAMES = ["Clon Only", "Clon"]
WEBSITE_NAMES = ["Clon", "Clon Only"]
WEBSITE_ALTERNATE_NAMES = ["Clon Only", "CLON"]
BASE_KEYWORDS = [
    "Clon",
    "Clon Only",
    "ClonOnly",
    "Clon music",
    "Clon Tanzania",
    "Clon Bongo Flava",
    "Clon Afrobeats",
    "Ng'honoli Zengo Kacheli",
    "The Genie Star",
]
ARTIST_ALTERNATE_NAMES = [
    "Clon",
    "Clon Only",
    "ClonOnly",
    "CLON",
    "Ng'honoli Zengo Kacheli",
    "The Genie Star",
]
ARTIST_SAME_AS = [
    "https://open.spotify.com/artist/0dAoBT13AT860vuvz4Bzip",
    "https://music.apple.com/tz/artist/clon/1726079036",
    "https://youtube.com/@clononly",
    "https://www.instagram.com/clononly/",
    "https://www.tiktok.com/@clononly",
    "https://x.com/mrclononly",
]

SPOTIFY_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 0C5.4 0 0 5.4 0 12s5.4 12 12 12 12-5.4 12-12S18.66 0 12 0zm5.521 17.34c-.24.359-.66.48-1.021.24-2.82-1.74-6.36-2.101-10.561-1.141-.418.122-.779-.179-.899-.539-.12-.421.18-.78.54-.9 4.56-1.021 8.52-.6 11.64 1.32.42.18.479.659.301 1.02zm1.44-3.3c-.301.42-.841.6-1.262.3-3.239-1.98-8.159-2.58-11.939-1.38-.479.12-1.02-.12-1.14-.6-.12-.48.12-1.021.6-1.141C9.6 9.9 15 10.561 18.72 12.84c.361.181.54.78.241 1.2zm.12-3.36C15.24 8.4 8.82 8.16 5.16 9.301c-.6.179-1.2-.181-1.38-.721-.18-.601.18-1.2.72-1.381 4.26-1.26 11.28-1.02 15.721 1.621.539.3.719 1.02.419 1.56-.299.421-1.02.599-1.559.3z"/></svg>'
APPLE_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.71 19.5C17.88 20.74 17 21.95 15.66 21.97C14.32 22 13.89 21.18 12.37 21.18C10.84 21.18 10.37 21.95 9.1 22C7.78 22.05 6.8 20.68 5.96 19.47C4.25 17 2.94 12.45 4.7 9.39C5.57 7.87 7.13 6.91 8.82 6.88C10.1 6.86 11.32 7.75 12.11 7.75C12.89 7.75 14.37 6.68 15.92 6.84C16.57 6.87 18.39 7.1 19.56 8.82C19.47 8.88 17.39 10.1 17.41 12.63C17.44 15.65 20.06 16.66 20.09 16.67C20.06 16.74 19.67 18.11 18.71 19.5ZM13 3.5C13.73 2.67 14.94 2.04 15.94 2C16.07 3.17 15.6 4.35 14.9 5.19C14.21 6.04 13.07 6.7 11.95 6.61C11.8 5.46 12.36 4.26 13 3.5Z"/></svg>'
PLAY_ICON = '<svg class="icon-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg>'
PAUSE_ICON = '<svg class="icon-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 5h3.2v14H7zm6.8 0H17v14h-3.2z"/></svg>'


def load():
    releases = json.loads(RELEASES.read_text())["releases"]
    overrides = json.loads(OVERRIDES.read_text()) if OVERRIDES.exists() else {}
    return releases, overrides


def slug_for(release, overrides):
    if release.get("slug"):
        return release["slug"]
    title, _meta = display(release, overrides)
    text = title.lower().replace("'", "")
    slug = "".join(ch if ch.isalnum() else "-" for ch in text)
    slug = "-".join(part for part in slug.split("-") if part)
    return slug or "release"


def page_url(release, overrides):
    return f"{SITE}/music/{slug_for(release, overrides)}/"


def unique_keywords(parts):
    seen = set()
    ordered = []
    for part in parts:
        if part and part not in seen:
            seen.add(part)
            ordered.append(part)
    return ", ".join(ordered)


def home_keywords(releases, overrides):
    titles = [display(release, overrides)[0] for release in releases]
    return unique_keywords(BASE_KEYWORDS + titles)


def release_keywords(title):
    return unique_keywords([
        title,
        f"{title} Clon",
        f"{title} Clon Only",
        f"Clon {title} audio",
        f"Clon {title} lyrics",
        "Clon",
        "Clon Only",
        "The Genie Star",
        "Ng'honoli Zengo Kacheli",
    ])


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
      <h2 id="album-title"><a href="/music/{html.escape(slug_for(release, overrides))}/">{html.escape(title)}</a></h2>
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
          <h3><a href="/music/{html.escape(slug_for(release, overrides))}/">{html.escape(title)}</a></h3>
          <p class="meta">{html.escape(meta)}</p>
          <div class="pair">
            {links(release, title)}
          </div>
        </article>'''


def render_jsonld(releases, overrides):
    keywords = home_keywords(releases, overrides)
    graph = [
        {
            "@type": "MusicGroup",
            "@id": "https://clononly.com/#artist",
            "name": list(ARTIST_NAMES),
            "alternateName": list(ARTIST_ALTERNATE_NAMES),
            "url": "https://clononly.com/",
            "logo": "https://clononly.com/images/logo-512.png",
            "image": "https://clononly.com/images/og.jpg",
            "description": SITE_DESCRIPTION,
            "keywords": keywords,
            "genre": ["Afrobeats", "Bongo Flava", "R&B"],
            "foundingLocation": {"@type": "Place", "name": "Tanzania"},
            "email": "business@clononly.com",
            "sameAs": list(ARTIST_SAME_AS),
            "member": {"@id": "https://clononly.com/#person"},
            "founder": {"@id": "https://clononly.com/#person"},
        },
        {
            "@type": "Person",
            "@id": "https://clononly.com/#person",
            "name": "Ng'honoli Zengo Kacheli",
            "alternateName": list(ARTIST_ALTERNATE_NAMES),
            "jobTitle": "Singer-songwriter",
            "description": "Clon - Musician from Tanzania",
            "nationality": "Tanzania",
            "url": "https://clononly.com/",
            "keywords": keywords,
            "sameAs": list(ARTIST_SAME_AS),
        },
        {
            "@type": "Organization",
            "@id": "https://clononly.com/#organization",
            "name": "Clon Only",
            "alternateName": list(ARTIST_ALTERNATE_NAMES),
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
            "name": list(WEBSITE_NAMES),
            "alternateName": list(WEBSITE_ALTERNATE_NAMES),
            "url": "https://clononly.com/",
            "description": SITE_DESCRIPTION,
            "keywords": keywords,
            "inLanguage": ["en", "sw"],
            "publisher": {"@id": "https://clononly.com/#organization"},
        },
    ]
    for release in releases:
        title, _meta = display(release, overrides)
        node = {
            "@type": release.get("schemaType") or "MusicRecording",
            "name": title,
            "url": page_url(release, overrides),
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
    if GALLERY.exists():
        for photo in json.loads(GALLERY.read_text())["photos"]:
            largest = photo["widths"][-1]
            url = f"https://clononly.com/images/gallery/{photo['slug']}-{largest}.jpg"
            graph.append({
                "@type": "ImageObject",
                "@id": f"https://clononly.com/#photo-{photo['id']}",
                "contentUrl": url,
                "url": url,
                "name": photo["caption"],
                "description": photo["alt"],
                "width": photo["width"],
                "height": photo["height"],
                "about": {"@id": "https://clononly.com/#artist"},
            })
        graph[0]["subjectOf"] = [
            {"@id": f"https://clononly.com/#photo-{photo['id']}"}
            for photo in json.loads(GALLERY.read_text())["photos"]
        ]
    payload = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)
    indented = "\n".join("  " + line if line else line for line in payload.splitlines())
    return f'  <script type="application/ld+json">\n{indented}\n  </script>'


def replace_between(text, start, end, replacement):
    a = text.index(start)
    b = text.index(end, a)
    return text[: a + len(start)] + "\n" + replacement + "\n" + text[b:]


def assign_slugs(releases, overrides):
    used = set()
    changed = False
    for release in releases:
        slug = slug_for(release, overrides)
        base = slug
        n = 2
        while slug in used:
            slug = f"{base}-{n}"
            n += 1
        used.add(slug)
        if release.get("slug") != slug:
            release["slug"] = slug
            changed = True
    if changed:
        payload = json.loads(RELEASES.read_text())
        payload["releases"] = releases
        RELEASES.write_text(json.dumps(payload, indent=2) + "\n")


def release_jsonld(release, overrides):
    title, meta = display(release, overrides)
    url = page_url(release, overrides)
    node = {
        "@type": release.get("schemaType") or "MusicRecording",
        "@id": url + "#release",
        "name": title,
        "url": url,
        "image": SITE + "/" + release["cover"],
        "datePublished": release.get("year"),
        "description": f"{title} by Clon Only. {meta}. {SITE_DESCRIPTION}",
        "keywords": release_keywords(title),
        "inLanguage": ["en", "sw"],
        "byArtist": {
            "@type": "MusicGroup",
            "@id": SITE + "/#artist",
            "name": list(ARTIST_NAMES),
            "alternateName": list(ARTIST_ALTERNATE_NAMES),
            "url": SITE + "/",
            "keywords": release_keywords(title),
            "sameAs": list(ARTIST_SAME_AS),
        },
        "sameAs": [release["spotifyUrl"], release["appleUrl"]],
    }
    if release.get("trackCount") and release.get("schemaType") == "MusicAlbum":
        node["numTracks"] = release["trackCount"]
    if release.get("releaseType") == "EP":
        node["albumReleaseType"] = "https://schema.org/EPRelease"
    person = {
        "@type": "Person",
        "@id": SITE + "/#person",
        "name": "Ng'honoli Zengo Kacheli",
        "alternateName": list(ARTIST_ALTERNATE_NAMES),
        "jobTitle": "Singer-songwriter",
        "description": "Clon - Musician from Tanzania",
        "nationality": "Tanzania",
        "url": SITE + "/",
        "keywords": release_keywords(title),
        "sameAs": list(ARTIST_SAME_AS),
    }
    crumbs = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Clon Only", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": title, "item": url},
        ],
    }
    payload = json.dumps({"@context": "https://schema.org", "@graph": [node, person, crumbs]}, indent=2, ensure_ascii=False)
    return f'<script type="application/ld+json">\n{payload}\n</script>'


def render_release_page(release, overrides):
    title, meta = display(release, overrides)
    slug = slug_for(release, overrides)
    url = page_url(release, overrides)
    cover = "/" + release["cover"]
    safe_title = html.escape(title)
    page_title = html.escape(f"{title} - Clon | Clon Only")
    description = html.escape(f"{title} by Clon Only. {meta}. {SITE_DESCRIPTION}")
    keywords = html.escape(release_keywords(title), quote=True)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{page_title}</title>
  <meta name="description" content="{description}">
  <meta name="keywords" content="{keywords}">
  <meta name="theme-color" content="#070707">
  <meta name="author" content="Ng'honoli Zengo Kacheli">
  <link rel="canonical" href="{url}">
  <link rel="alternate" hreflang="en" href="{url}">
  <link rel="alternate" hreflang="sw" href="{url}">
  <meta property="og:type" content="music.song">
  <meta property="og:site_name" content="{SITE_TITLE}">
  <meta property="og:title" content="{page_title}">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/{html.escape(release["cover"], quote=True)}">
  <meta property="og:locale" content="en_GB">
  <meta property="og:locale:alternate" content="sw_TZ">
  <meta name="twitter:site" content="@mrclononly">
  <meta name="twitter:creator" content="@mrclononly">
  <meta name="twitter:title" content="{page_title}">
  <meta name="twitter:description" content="{description}">
  <link rel="icon" href="/favicon.ico" sizes="48x48">
  <link rel="preload" href="/fonts/playfair-display.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/fonts/outfit.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{html.escape(cover, quote=True)}" as="image" type="image/webp">
  {release_jsonld(release, overrides)}
  <style>
    @font-face {{
      font-family: "Playfair Display";
      src: url("/fonts/playfair-display.woff2") format("woff2");
      font-weight: 400;
      font-style: normal;
      font-display: swap;
    }}
    @font-face {{
      font-family: "Outfit";
      src: url("/fonts/outfit.woff2") format("woff2");
      font-weight: 300;
      font-style: normal;
      font-display: swap;
    }}
    :root {{ --bg: #070707; --ivory: #f2f0ea; --muted: rgba(242, 240, 234, 0.58); }}
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ background: var(--bg); color-scheme: dark; }}
    body {{
      min-height: 100svh;
      background: var(--bg);
      color: var(--ivory);
      font-family: "Outfit", "Avenir Next", "Segoe UI", sans-serif;
      font-weight: 300;
      line-height: 1.5;
    }}
    img {{ display: block; max-width: 100%; height: auto; }}
    a {{ color: inherit; }}
    .wrap {{ width: min(1120px, calc(100% - 2.7rem)); margin: 0 auto; }}
    header {{ padding: 1.6rem 0 0; }}
    .wordmark {{
      font-family: "Playfair Display", "Times New Roman", serif;
      font-size: 1.4rem;
      text-decoration: none;
      letter-spacing: 0.04em;
    }}
    .crumb {{ margin-top: 1.4rem; color: var(--muted); font-size: 0.78rem; letter-spacing: 0.14em; text-transform: uppercase; }}
    .crumb a {{ text-decoration: none; }}
    main {{ padding: 2.4rem 0 4rem; text-align: center; }}
    .cover {{ width: min(78vw, 420px); margin: 0 auto 1.6rem; aspect-ratio: 1; object-fit: cover; background: #111; }}
    h1 {{
      font-family: "Playfair Display", "Times New Roman", serif;
      font-weight: 400;
      font-size: clamp(2.2rem, 7vw, 3.4rem);
      line-height: 1.05;
    }}
    .meta {{ margin-top: 0.55rem; color: var(--muted); }}
    .pair {{ display: inline-flex; gap: 0.85rem; margin-top: 1.15rem; }}
    .pair a, .preview {{
      display: inline-flex; align-items: center; justify-content: center;
      width: 44px; height: 44px; color: var(--ivory); opacity: 0.78; text-decoration: none;
    }}
    .preview {{ position: relative; padding: 0; border: 0; background: none; cursor: pointer; }}
    .preview .icon-pause {{ display: none; }}
    .preview.is-playing .icon-play {{ display: none; }}
    .preview.is-playing .icon-pause {{ display: block; }}
    .preview svg {{ width: 18px; height: 18px; }}
    .preview-progress {{
      position: absolute; left: 11px; right: 11px; bottom: 7px; height: 1px;
      background: rgba(242, 240, 234, 0.22); opacity: 0;
    }}
    .preview.is-playing .preview-progress, .preview.is-paused .preview-progress {{ opacity: 1; }}
    .preview-progress span {{ display: block; height: 100%; width: 0; background: var(--ivory); }}
    .pair svg {{ width: 20px; height: 20px; }}
  </style>
</head>
<body>
  <header class="wrap">
    <a class="wordmark" href="/">Clon Only</a>
    <p class="crumb"><a href="/">Clon Only</a> / {safe_title}</p>
  </header>
  <main class="wrap">
    <img class="cover" src="{html.escape(cover, quote=True)}" width="900" height="900" alt="{safe_title} cover">
    <h1>{safe_title}</h1>
    <p class="meta">{html.escape(meta)}</p>
    <div class="pair">
      {links(release, title)}
    </div>
  </main>
  <script>
    (function () {{
      var previewAudio = new Audio();
      var previewButton = null;
      function setPreviewState(button, playing, paused) {{
        if (!button) return;
        button.classList.toggle("is-playing", playing);
        button.classList.toggle("is-paused", paused);
        button.setAttribute("aria-pressed", playing ? "true" : "false");
        var label = button.getAttribute("data-title") || "preview";
        button.setAttribute("aria-label", (playing ? "Pause " : "Play ") + label + " preview");
      }}
      function stopPreview() {{
        previewAudio.pause();
        if (previewButton) {{
          var bar = previewButton.querySelector(".preview-progress span");
          if (bar) bar.style.width = "0%";
          setPreviewState(previewButton, false, false);
        }}
        previewButton = null;
      }}
      document.querySelectorAll(".preview").forEach(function (button) {{
        var label = button.getAttribute("aria-label") || "";
        button.setAttribute("data-title", label.replace(/^Play /, "").replace(/ preview$/, ""));
        button.addEventListener("click", function () {{
          var src = button.getAttribute("data-preview");
          if (!src) return;
          if (previewButton === button && !previewAudio.paused) {{
            previewAudio.pause();
            setPreviewState(button, false, true);
            return;
          }}
          if (previewButton === button && previewAudio.paused && previewAudio.currentTime > 0) {{
            previewAudio.play();
            setPreviewState(button, true, false);
            return;
          }}
          stopPreview();
          previewButton = button;
          previewAudio.src = src;
          previewAudio.play();
          setPreviewState(button, true, false);
        }});
      }});
      previewAudio.addEventListener("timeupdate", function () {{
        if (!previewButton || !previewAudio.duration) return;
        var bar = previewButton.querySelector(".preview-progress span");
        if (bar) bar.style.width = ((previewAudio.currentTime / previewAudio.duration) * 100).toFixed(2) + "%";
      }});
      previewAudio.addEventListener("ended", stopPreview);
    }})();
  </script>
</body>
</html>
'''


def write_release_pages(releases, overrides):
    MUSIC.mkdir(exist_ok=True)
    keep = set()
    for release in releases:
        slug = slug_for(release, overrides)
        keep.add(slug)
        folder = MUSIC / slug
        folder.mkdir(exist_ok=True)
        (folder / "index.html").write_text(render_release_page(release, overrides))
    for folder in MUSIC.iterdir():
        if folder.is_dir() and folder.name not in keep:
            for child in folder.iterdir():
                child.unlink()
            folder.rmdir()


def write_sitemap(releases, overrides):
    from datetime import date
    today = date.today().isoformat()
    previous = SITEMAP.read_text() if SITEMAP.exists() else ""
    previous_locs = set()
    previous_mod = None
    if previous:
        import re
        previous_locs = set(re.findall(r"<loc>([^<]+)</loc>", previous))
        found = re.search(r"<lastmod>([^<]+)</lastmod>", previous)
        previous_mod = found.group(1) if found else None
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
        "  <url>",
        f"    <loc>{SITE}/</loc>",
        f"    <lastmod>{today}</lastmod>",
        "    <changefreq>weekly</changefreq>",
        "    <priority>1.0</priority>",
    ]
    if GALLERY.exists():
        for photo in json.loads(GALLERY.read_text())["photos"]:
            largest = photo["widths"][-1]
            loc = f"{SITE}/images/gallery/{photo['slug']}-{largest}.jpg"
            title = html.escape(photo["alt"])
            lines += [
                "    <image:image>",
                f"      <image:loc>{loc}</image:loc>",
                f"      <image:title>{title}</image:title>",
                "    </image:image>",
            ]
    lines.append("  </url>")
    for release in releases:
        title, _meta = display(release, overrides)
        lines += [
            "  <url>",
            f"    <loc>{page_url(release, overrides)}</loc>",
            f"    <lastmod>{today}</lastmod>",
            "    <changefreq>monthly</changefreq>",
            "    <priority>0.7</priority>",
            "    <image:image>",
            f"      <image:loc>{SITE}/{release['cover']}</image:loc>",
            f"      <image:title>{html.escape(title)} cover</image:title>",
            "    </image:image>",
            "  </url>",
        ]
    lines += ["</urlset>", ""]
    text = "\n".join(lines)
    next_locs = set(re.findall(r"<loc>([^<]+)</loc>", text))
    if previous_mod and next_locs == previous_locs:
        text = text.replace(f"<lastmod>{today}</lastmod>", f"<lastmod>{previous_mod}</lastmod>")
    SITEMAP.write_text(text)


def render():
    releases, overrides = load()
    assign_slugs(releases, overrides)
    featured = next(r for r in releases if r.get("featured"))
    singles = [r for r in releases if not r.get("featured")]
    page = INDEX.read_text()
    page = re.sub(
        r'<meta name="keywords" content="[^"]*">',
        f'<meta name="keywords" content="{html.escape(home_keywords(releases, overrides), quote=True)}">',
        page,
        count=1,
    )
    page = replace_between(page, "<!-- releases:jsonld -->", "<!-- /releases:jsonld -->", render_jsonld(releases, overrides))
    page = replace_between(page, "<!-- releases:album -->", "<!-- /releases:album -->", render_album(featured, overrides))
    singles_html = "\n".join(render_single(r, overrides) for r in singles)
    page = replace_between(page, "<!-- releases:singles -->", "<!-- /releases:singles -->", singles_html)
    INDEX.write_text(page)
    write_release_pages(releases, overrides)
    write_sitemap(releases, overrides)
    return len(releases)


if __name__ == "__main__":
    print(f"rendered {render()} releases")
