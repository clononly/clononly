#!/usr/bin/env python3
"""Publish GitHub Pages when a release commit would not start a branch build."""

import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASES = ROOT / "data" / "releases.json"
SITE = "https://clononly.com"
API = "https://api.github.com/repos/clononly/clononly/pages/builds"


def slugs():
    releases = json.loads(RELEASES.read_text())["releases"]
    found = []
    for release in releases:
        slug = release.get("slug")
        if slug:
            found.append(slug)
    return found


def page_live(slug):
    url = f"{SITE}/music/{slug}/"
    request = urllib.request.Request(url, headers={"User-Agent": "ClonOnlySite/1.0", "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8", "replace")
            return response.status == 200 and "Page not found" not in body
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return False
        raise


def missing_slugs():
    return [slug for slug in slugs() if not page_live(slug)]


def api(method, url):
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN is required to request a Pages build")
    request = urllib.request.Request(
        url,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "ClonOnlySite/1.0",
        },
    )
    with urllib.request.urlopen(request, timeout=40) as response:
        payload = response.read().decode("utf-8", "replace")
        return response.status, json.loads(payload) if payload else {}


def request_build():
    status, payload = api("POST", API)
    print(f"pages build requested: {status} {payload.get('status')}")
    if status != 201:
        raise SystemExit(f"Pages build request failed with {status}")


def wait_for_build():
    for _ in range(30):
        _status, payload = api("GET", API + "/latest")
        state = payload.get("status")
        print(f"pages build {state} for {payload.get('commit', '')[:7]}")
        if state == "built":
            return payload
        if state == "errored":
            raise SystemExit(f"Pages build failed: {payload.get('error')}")
        time.sleep(10)
    raise SystemExit("Pages build did not finish in time")


def main():
    missing = missing_slugs()
    force = os.environ.get("PUBLISH_PAGES", "").lower() in {"1", "true", "yes"}
    if missing:
        print("live site missing", ", ".join(missing))
    elif not force:
        print("live site already has every release page")
        return
    else:
        print("publishing current main")

    request_build()
    wait_for_build()

    for _ in range(12):
        missing = missing_slugs()
        if not missing:
            print("live site has every release page")
            return
        print("waiting for live pages", ", ".join(missing))
        time.sleep(10)
    raise SystemExit("live site is still missing " + ", ".join(missing))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--check":
        missing = missing_slugs()
        if missing:
            print("missing", ", ".join(missing))
            raise SystemExit(1)
        print("all release pages are live")
    else:
        main()
