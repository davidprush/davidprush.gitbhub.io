# GROK_CONTEXT

Public-safe orientation notes for AI coding agents working on `davidprush.com`.

## Repository Purpose

- Hosts the static GitHub Pages portfolio for David P. Rush at `https://davidprush.com`.
- Served directly from `main` `/` with `.nojekyll` (legacy GitHub Pages, no Jekyll build step).

## Hard Invariants

1. **`CNAME` lock:** `CNAME` must stay byte-exact: `davidprush.com` (14 bytes, no trailing newline). Verify `wc -c CNAME` and `sha256sum CNAME` before and after any change.
2. **Do not rename or replace the repository** without an explicit custom-domain migration plan.
3. **Pure static, zero trackers:** Keep the site in semantic HTML, CSS, `data/projects.json`, and minimal progressive JS. Never add analytics, tracking pixels, or external font CDNs.
4. **Automatic System Light/Dark:** Drive both themes from `prefers-color-scheme` and pair Dark/Light screenshots using `<picture><source media="(prefers-color-scheme: dark)">`.
5. **No JS required:** Keep `index.html` pre-rendered in sync with `data/projects.json`.
6. **Privacy & security:** Never commit personal email addresses, local home paths, private hostnames, real IPs, pairing codes, or secrets. Strip all EXIF/text metadata from every image. Use GitHub noreply author/committer identity on commits.
7. **Approval gate:** Run full secret, privacy, EXIF, and local HTTP checks before proposing a push. Never push without explicit owner approval.

## Key Files

- `index.html` — Pre-rendered portfolio markup.
- `assets/styles.css` — Light/Dark HUDdy-inspired blurred-glass styles and responsive rules.
- `assets/app.js` — Optional progressive badge sync from `data/projects.json`.
- `data/projects.json` — Structured metadata for featured public repositories.
- `assets/screenshots/` — EXIF-stripped Dark and Light screenshots for project cards.
- `docs/screenshots/` — Curated Light/Dark Retina previews referenced by `README.md`.

## Local Preview & Verification

```sh
python3 -m http.server 4173 --bind 127.0.0.1
```

Verify:
- `wc -c CNAME` equals `14`.
- Valid JSON in `data/projects.json`.
- HTTP 200 for `/`, `assets/styles.css`, `assets/app.js`, `data/projects.json`, `favicon.svg`, `robots.txt`, `sitemap.xml`, and every screenshot in `assets/screenshots/`.
- Zero console errors and zero horizontal overflow at `1440px` and `390px` in both Light and Dark modes.
