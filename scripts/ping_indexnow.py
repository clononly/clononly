#!/usr/bin/env python3
"""Notify IndexNow of the URLs currently listed in sitemap.xml."""

import json
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEY = "bac7948f9fff4bf96fe21c796aa40288"
HOST = "clononly.com"
SITEMAP = ROOT / "sitemap.xml"


def sitemap_urls():
    tree = ET.parse(SITEMAP)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    return [node.text for node in tree.findall("sm:url/sm:loc", ns) if node.text]


def main():
    urls = sitemap_urls()
    payload = json.dumps({
        "host": HOST,
        "key": KEY,
        "keyLocation": f"https://{HOST}/{KEY}.txt",
        "urlList": urls,
    }).encode()
    request = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=payload,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=40) as response:
        print(f"indexnow {response.status} for {len(urls)} urls")


if __name__ == "__main__":
    main()
