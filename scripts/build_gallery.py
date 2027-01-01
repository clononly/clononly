#!/usr/bin/env python3
"""Build responsive gallery derivatives from the source photographs."""

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("/home/ubuntu/.cursor/projects/workspace/uploads")
OUT = ROOT / "images" / "gallery"
GALLERY = ROOT / "data" / "gallery.json"
WIDTHS = (640, 1080, 1600)


def source_path(name):
    matches = list(SOURCE.glob(name.replace(".jpg", "_*.jpg")))
    if len(matches) != 1:
        raise SystemExit(f"expected one source for {name}, found {matches}")
    return matches[0]


def widths_for(width):
    chosen = [w for w in WIDTHS if w < width]
    chosen.append(width)
    return chosen


def save_variant(image, path, width, fmt, **kwargs):
    height = round(image.height * (width / image.width))
    resized = image if width == image.width else image.resize((width, height), Image.Resampling.LANCZOS)
    resized.save(path, format=fmt, **kwargs)
    return width, height


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = json.loads(GALLERY.read_text())
    for photo in data["photos"]:
        src = source_path(photo["source"])
        with Image.open(src) as raw:
            image = raw.convert("RGB")
            sizes = []
            for width in widths_for(image.width):
                stem = OUT / f"{photo['slug']}-{width}"
                save_variant(image, stem.with_suffix(".jpg"), width, "JPEG", quality=88, optimize=True, progressive=True)
                save_variant(image, stem.with_suffix(".webp"), width, "WEBP", quality=80, method=6)
                save_variant(image, stem.with_suffix(".avif"), width, "AVIF", quality=62)
                sizes.append(width)
            photo["width"] = image.width
            photo["height"] = image.height
            photo["widths"] = sizes
            print(photo["slug"], image.size, sizes)
    GALLERY.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    stamp_metadata()


def stamp_metadata():
    import subprocess
    files = [str(path) for path in sorted(OUT.glob("*.jpg")) + sorted(OUT.glob("*.webp"))]
    subprocess.check_call([
        "exiftool", "-overwrite_original", "-charset", "utf8",
        "-EXIF:Artist=Clon Only (Ng'honoli Zengo Kacheli)",
        "-EXIF:Copyright=© Clon Only",
        "-EXIF:ImageDescription=Clon Only - Singer-songwriter, musician from Tanzania",
        "-XMP-dc:Creator=Clon Only (Ng'honoli Zengo Kacheli)",
        "-XMP-dc:Rights=© Clon Only",
        "-XMP-dc:Description=Clon Only - Singer-songwriter, musician from Tanzania",
        *files,
    ])


if __name__ == "__main__":
    main()
