# GROK_CONTEXT — davidprush.com

Public-safe orientation notes for AI coding agents working on `davidprush/davidprush.gitbhub.io`.

## Purpose

Static personal portfolio and drop-in Markdown Articles site for David P. Rush, published at `https://davidprush.com` via GitHub Pages (`.github/workflows/pages.yml`).

## Hard Invariants

1. **Preserve `CNAME` untouched:** Exact contents `davidprush.com` (14 bytes, no trailing newline, SHA-256 `c2b0ff7b39cc04faba4fe0ed0032fa6a139d08c673cf05bf363917f9802991eb`). Both `scripts/build_articles.py` and `.github/workflows/pages.yml` fail the build if `CNAME` changes.
2. **Do not rename or replace the repository** without an explicit custom-domain migration plan.
3. **Pure static, zero trackers:** Keep the site in semantic HTML, CSS, `data/projects.json`, and minimal progressive JS. Never add analytics, tracking pixels, or external font CDNs.
4. **Automatic System Light/Dark:** Drive both themes from `prefers-color-scheme` and pair Dark/Light screenshots using `<picture><source media="(prefers-color-scheme: dark)">`.
5. **No JS required:** Keep `index.html` pre-rendered in sync with `data/projects.json`, and ensure all `/articles/` pages, pagination, tags, year archives, and collapsible `<details>` TOC work with JavaScript disabled.
6. **Drop-in Markdown articles:** Place articles in `content/articles/YYYY-MM-DD-slug.md` and per-article images in `content/articles/assets/<slug>/`. Files starting with `_` (such as `_template.md`) are ignored. `draft: true` articles are excluded unless `--drafts` is passed. Never commit generated `_site/` output.
7. **Privacy & security:** Never commit personal email addresses, local home paths, private hostnames, real IPs, pairing codes, or secrets. Strip all EXIF/text metadata from every image. Use GitHub noreply author/committer identity on commits.
8. **Approval gate:** Run full secret, privacy, EXIF, and local HTTP checks before proposing a push. Never push without explicit owner approval.

## Key Files

- `index.html` — Pre-rendered portfolio markup (includes `Articles` nav link and `Articles RSS` footer link).
- `assets/styles.css` — Light/Dark HUDdy-inspired blurred-glass styles and responsive rules.
- `assets/articles.css` — Articles index, reader, TOC, callouts, Pygments Light/Dark code block, archive, and empty-state styles.
- `assets/articles.js` — Progressive client-side search (`/articles/search-index.json`), reading progress, active TOC, and 1-click code Copy.
- `assets/app.js` — Optional progressive badge sync from `data/projects.json`.
- `content/articles/_template.md` — Ignored starter template documenting supported YAML frontmatter and Markdown features.
- `scripts/build_articles.py` — Validates YAML frontmatter and builds the full deployable static site into `_site/`.
- `scripts/requirements.txt` — Pinned `Jinja2`, `Markdown`, `Pygments`, and `PyYAML` dependencies.
- `templates/` — Jinja2 templates (`base.html`, `articles-index.html`, `article.html`, `archive.html`, `tag.html`).
- `.github/workflows/pages.yml` — GitHub Actions workflow that builds `_site/`, asserts `CNAME` byte-exactness, and deploys via `actions/deploy-pages`.
- `data/projects.json` — Structured metadata for featured public repositories.
- `assets/screenshots/` — EXIF-stripped Dark and Light screenshots for project cards.
- `docs/screenshots/` — Curated Light/Dark Retina previews referenced by `README.md`.

## Local Preview & Verification

```sh
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt
.venv/bin/python scripts/build_articles.py --out _site --drafts
python3 -m http.server 4173 --bind 127.0.0.1 --directory _site
```

Verify:
- `wc -c _site/CNAME` equals `14` and matches SHA-256 `c2b0ff7b39cc04faba4fe0ed0032fa6a139d08c673cf05bf363917f9802991eb`.
- Valid JSON in `_site/data/projects.json` and `_site/articles/search-index.json`.
- Valid XML in `_site/articles/feed.xml` and `_site/sitemap.xml`.
- HTTP 200 for `/`, `/articles/`, `/articles/archive/`, `/articles/feed.xml`, `/articles/search-index.json`, `/sitemap.xml`, and all stylesheets/assets.
- Zero console errors and zero horizontal overflow at `1440px` and `390px` in both Light and Dark modes.
