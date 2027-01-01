# Clon Only

Static artist site for [clononly.com](https://clononly.com), served by GitHub Pages. No build step.

Search files: `robots.txt`, `sitemap.xml`, `site.webmanifest`, and the JSON-LD block in `index.html`. The booking address is `business@clononly.com`.

## Hero video

The homepage hero uses a looping muted background:

- `media/hero-bw.webm`
- `media/hero-bw.mp4`
- `media/hero-poster.jpg` / `media/hero-poster.webp`

To replace the film, overwrite those three files and keep the same names. The page already points at them. If the video cannot play, or the visitor prefers reduced motion, the poster stays visible.

## Releases

The homepage release list is generated from `data/releases.json`. Custom titles and credit lines live in `data/overrides.json`. The album stored as Compilation is displayed as `00:00am`.

A daily GitHub Actions workflow checks the public iTunes catalog, appends any new release, and regenerates the static HTML, JSON-LD, and sitemap. Existing releases are never removed.

## Local preview

```bash
python3 -m http.server 8080
```
