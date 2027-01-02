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
SAMEAS = ROOT / "data" / "sameas.json"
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
    "Clon singer-songwriter",
    "Tanzanian singer-songwriter",
    "Clon Only Tanzania",
]
SITE_LANGUAGES = [
    "en", "sw", "fr", "es", "pt", "ar", "de", "it", "zh", "ja", "hi", "yo", "zu", "am", "ko", "ru",
]
OG_LOCALE_ALTERNATES = [
    "sw_TZ", "fr_FR", "es_ES", "pt_PT", "ar_AR", "de_DE", "it_IT",
    "zh_CN", "ja_JP", "hi_IN", "yo_NG", "zu_ZA", "am_ET", "ko_KR", "ru_RU",
]
LANGUAGE_DESCRIPTIONS = [
    ("en", "Clon (Clon Only) is a Tanzanian singer-songwriter blending Afrobeats, Bongo Flava and R&B."),
    ("sw", "Clon (Clon Only) ni mwimbaji na mtunzi wa nyimbo kutoka Tanzania anayechanganya Afrobeats, Bongo Flava na R&B."),
    ("fr", "Clon (Clon Only) est un auteur-compositeur-interprète tanzanien qui mêle afrobeats, bongo flava et R&B."),
    ("es", "Clon (Clon Only) es un cantautor tanzano que combina afrobeats, bongo flava y R&B."),
    ("pt", "Clon (Clon Only) é um cantor e compositor tanzaniano que mistura afrobeats, bongo flava e R&B."),
    ("ar", "كلون (Clon Only) مغن وكاتب أغان تنزاني يمزج الأفروبيتس والبونغو فلافا والآر أند بي."),
    ("de", "Clon (Clon Only) ist ein tansanischer Singer-Songwriter, der Afrobeats, Bongo Flava und R&B verbindet."),
    ("it", "Clon (Clon Only) è un cantautore tanzaniano che unisce afrobeats, bongo flava e R&B."),
    ("zh", "Clon（Clon Only）是一位坦桑尼亚唱作人，融合 Afrobeats、Bongo Flava 与 R&B。"),
    ("ja", "Clon（Clon Only）は、Afrobeats、Bongo Flava、R&Bを融合するタンザニアのシンガーソングライターです。"),
    ("hi", "Clon (Clon Only) तंजानिया के गायक-गीतकार हैं, जो Afrobeats, Bongo Flava और R&B को मिलाते हैं।"),
    ("yo", "Clon (Clon Only) jẹ akorin ati akọrin-orin lati Tanzania ti o dapọ Afrobeats, Bongo Flava ati R&B."),
    ("zu", "Clon (Clon Only) ungumculi waseTanzania ohlanganisa i-Afrobeats, i-Bongo Flava ne-R&B."),
    ("am", "ክሎን (Clon Only) አፍሮቢትስ፣ ቦንጎ ፍላቫ እና R&Bን የሚያዋህድ የታንዛኒያ ዘፋኝና ደራሲ ነው።"),
    ("ko", "Clon(Clon Only)은 아프로비츠, 봉고 플라바, R&B를 결합한 탄자니아 싱어송라이터입니다."),
    ("ru", "Clon (Clon Only) — танзанийский автор-исполнитель, сочетающий афробитс, бонго-флава и R&B."),
]
DISAMBIGUATING = "Tanzanian singer-songwriter known as Clon."
CSP = (
    "default-src 'self'; base-uri 'self'; object-src 'none'; frame-src 'none'; "
    "form-action 'self'; script-src 'self' https://gmail.us5.list-manage.com; "
    "style-src 'self'; img-src 'self' data:; font-src 'self'; "
    "media-src 'self' https://audio-ssl.itunes.apple.com; connect-src 'self'; "
    "worker-src 'self'; manifest-src 'self'"
)
RELEASE_CSP = (
    "default-src 'self'; base-uri 'self'; object-src 'none'; frame-src 'none'; "
    "form-action 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
    "font-src 'self'; media-src 'self' https://audio-ssl.itunes.apple.com; "
    "connect-src 'self'; worker-src 'self'; manifest-src 'self'"
)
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
    "https://isni.org/isni/0000000529930110",
    "https://musicbrainz.org/artist/6aba313f-7b0b-4a46-be1f-1b61681aa399",
]
ISNI_IDENTIFIER = {
    "@type": "PropertyValue",
    "propertyID": "ISNI",
    "value": "0000 0005 2993 0110",
    "url": "https://isni.org/isni/0000000529930110",
}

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


def unique_list(parts):
    seen = set()
    ordered = []
    for part in parts:
        if part and part not in seen:
            seen.add(part)
            ordered.append(part)
    return ordered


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
        "Clon singer-songwriter",
        "Tanzanian singer-songwriter",
    ])


def language_descriptions():
    return [{"@value": text, "@language": lang} for lang, text in LANGUAGE_DESCRIPTIONS]


def identity_descriptions():
    return [SITE_DESCRIPTION] + language_descriptions()


def locale_alternate_tags():
    return "\n".join(
        f'  <meta property="og:locale:alternate" content="{locale}">'
        for locale in OG_LOCALE_ALTERNATES
    )


def load_sameas():
    if SAMEAS.exists():
        return json.loads(SAMEAS.read_text())
    return {"artist_sameAs": [], "release_sameAs": {}}


def artist_same_as():
    return unique_list(list(ARTIST_SAME_AS) + list(load_sameas().get("artist_sameAs") or []))


def release_same_as(release, overrides):
    slug = slug_for(release, overrides)
    urls = [release.get("spotifyUrl"), release.get("appleUrl"), release.get("youtubeUrl")]
    urls.extend(release.get("sameAs") or [])
    urls.extend((load_sameas().get("release_sameAs") or {}).get(slug) or [])
    return unique_list([url for url in urls if url])


def logo_object():
    return {
        "@type": "ImageObject",
        "url": "https://clononly.com/images/logo-512.png",
        "width": 512,
        "height": 512,
    }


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
            "description": identity_descriptions(),
            "disambiguatingDescription": DISAMBIGUATING,
            "keywords": keywords,
            "genre": ["Afrobeats", "Bongo Flava", "R&B"],
            "foundingLocation": {"@type": "Place", "name": "Tanzania"},
            "email": "business@clononly.com",
            "identifier": dict(ISNI_IDENTIFIER),
            "sameAs": artist_same_as(),
            "member": {"@id": "https://clononly.com/#person"},
            "founder": {"@id": "https://clononly.com/#person"},
        },
        {
            "@type": "Person",
            "@id": "https://clononly.com/#person",
            "name": "Ng'honoli Zengo Kacheli",
            "alternateName": list(ARTIST_ALTERNATE_NAMES),
            "jobTitle": "Singer-songwriter",
            "description": ["Clon - Musician from Tanzania"] + language_descriptions(),
            "disambiguatingDescription": DISAMBIGUATING,
            "nationality": "Tanzania",
            "url": "https://clononly.com/",
            "image": "https://clononly.com/images/logo-512.png",
            "logo": logo_object(),
            "keywords": keywords,
            "identifier": dict(ISNI_IDENTIFIER),
            "sameAs": artist_same_as(),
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
            "name": SITE_TITLE,
            "alternateName": unique_list(WEBSITE_NAMES + WEBSITE_ALTERNATE_NAMES + ARTIST_ALTERNATE_NAMES),
            "url": "https://clononly.com/",
            "description": identity_descriptions(),
            "keywords": keywords,
            "inLanguage": list(SITE_LANGUAGES),
            "publisher": {"@id": "https://clononly.com/#organization"},
            "image": "https://clononly.com/images/logo-512.png",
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
            "byArtist": {"@id": "https://clononly.com/#artist", "name": "Clon"},
            "sameAs": release_same_as(release, overrides),
        }
        if title != release["title"]:
            node["alternateName"] = release["title"]
        elif slug_for(release, overrides) == "00-00am":
            node["alternateName"] = "Compilation"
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
            "disambiguatingDescription": DISAMBIGUATING,
            "keywords": release_keywords(title),
            "identifier": dict(ISNI_IDENTIFIER),
            "sameAs": artist_same_as(),
        },
        "sameAs": release_same_as(release, overrides),
    }
    if title != release["title"]:
        node["alternateName"] = release["title"]
    elif slug_for(release, overrides) == "00-00am":
        node["alternateName"] = "Compilation"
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
        "description": ["Clon - Musician from Tanzania"] + language_descriptions(),
        "disambiguatingDescription": DISAMBIGUATING,
        "nationality": "Tanzania",
        "url": SITE + "/",
        "image": SITE + "/images/logo-512.png",
        "logo": logo_object(),
        "keywords": release_keywords(title),
        "identifier": dict(ISNI_IDENTIFIER),
        "sameAs": artist_same_as(),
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
  <meta http-equiv="Content-Security-Policy" content="{RELEASE_CSP}">
  <meta name="referrer" content="strict-origin-when-cross-origin">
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
{locale_alternate_tags()}
  <meta name="twitter:site" content="@mrclononly">
  <meta name="twitter:creator" content="@mrclononly">
  <meta name="twitter:title" content="{page_title}">
  <meta name="twitter:description" content="{description}">
  <link rel="icon" href="/favicon.ico" sizes="48x48">
  <link rel="preload" href="/fonts/playfair-display.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/fonts/outfit.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{html.escape(cover, quote=True)}" as="image" type="image/webp">
  <link rel="stylesheet" href="/css/release.css">
  <script src="/js/protect.js"></script>
  {release_jsonld(release, overrides)}
</head>
<body>
  <header class="wrap">
    <a class="wordmark" href="/">Clon</a>
    <p class="crumb"><a href="/">Clon</a> / {safe_title}</p>
  </header>
  <main class="wrap">
    <img class="cover" src="{html.escape(cover, quote=True)}" width="900" height="900" alt="{safe_title} cover">
    <h1>{safe_title}</h1>
    <p class="meta">{html.escape(meta)}</p>
    <div class="pair">
      {links(release, title)}
    </div>
  </main>
  <script src="/js/release.js"></script>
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
