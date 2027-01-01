# Clon Only

Static artist site for [clononly.com](https://clononly.com), served by GitHub Pages. No build step.

Search files: `robots.txt`, `sitemap.xml`, `site.webmanifest`, and the JSON-LD block in `index.html`. The booking address is `business@clononly.com`.

## Hero video

The homepage hero uses a looping muted background:

- `media/hero-bw.webm`
- `media/hero-bw.mp4`
- `media/hero-poster.jpg` / `media/hero-poster.webp`

To replace the film, overwrite those three files and keep the same names. The page already points at them. If the video cannot play, or the visitor prefers reduced motion, the poster stays visible.

## Upcoming album

`I'm Not Normal` has no cover or release date yet. The block is `#upcoming` in `index.html`.

- To add a cover later, put the file at `images/covers/im-not-normal.webp` and change the upcoming image `src` from `images/clon.webp` to that file.
- To add a date, edit the `.upcoming-date` text.

## Local preview

```bash
python3 -m http.server 8080
```
