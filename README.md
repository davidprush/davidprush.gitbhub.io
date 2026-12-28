# davidprush.com

> **Personal portfolio and technical articles of David P. Rush — showcasing eleven native macOS Apple Silicon apps in Swift, SwiftUI, Metal, and MLX, developer themes, local-first systems, and drop-in Markdown writing.**

![Site](https://img.shields.io/badge/site-davidprush.com-0c7f78)
![Hosting](https://img.shields.io/badge/GitHub%20Pages-GitHub%20Actions-12202b)
![Appearance](https://img.shields.io/badge/appearance-System%20Light%20%7C%20Dark-5ee0d0)
![License](https://img.shields.io/github/license/davidprush/davidprush.gitbhub.io)

![davidprush.com hero in System Dark appearance: frosted-glass navigation, positioning, Heliora and Gambora showcase, and the Apple Silicon suite](docs/screenshots/hero-dark.png)

## At a Glance

| Field | Value |
| --- | --- |
| Live URL | [https://davidprush.com](https://davidprush.com) (custom domain via byte-locked `CNAME`) |
| Hosting | GitHub Pages via `.github/workflows/pages.yml` (`actions/upload-pages-artifact` + `actions/deploy-pages`) |
| Stack | Semantic HTML5, HUDdy-inspired frosted-glass CSS, `data/projects.json`, Python static Articles builder |
| Appearance | Automatic System Light & Dark via `prefers-color-scheme` and paired `<picture>` screenshots |
| Articles | Drop-in Markdown in `content/articles/` → static `/articles/`, pagination, tags, year archive, search JSON, RSS, sitemap |
| License | MIT (see [LICENSE](LICENSE)) |

## Why davidprush.com

`davidprush.com` is a fast, zero-tracker static portfolio and technical writing site that puts real software and engineering notes front and center. Every featured project links directly to its public GitHub repository, displays verified release tags, and uses real Light and Dark product screenshots rather than synthetic mockups.

- **Zero framework overhead.** Plain HTML and CSS paired with a small pinned Python builder for static articles.
- **Works with JavaScript off.** Every portfolio card, article page, tag archive, year archive, pagination link, and collapsible `<details>` table of contents works natively without JS; progressive JS adds instant search and 1-click code copy.
- **Drop-in Markdown publishing.** Add a `.md` file to `content/articles/` and push to `main` — GitHub Actions validates frontmatter, builds `_site/`, asserts the 14-byte `CNAME` lock, and deploys.
- **Privacy first.** Zero analytics, zero third-party trackers, zero external font CDNs, and EXIF-stripped local assets.

## Features

- **Hero Showcase:** Introduces the native Apple Silicon, local-first focus alongside paired Heliora and Gambora visuals.
- **11-App Apple Silicon Suite:** Highlights Hubvessa, Nuzeva, and Heliora as visual leads, followed by HiveDeck, OpsDeck, Scintora, Gambora, Portora, Cargora, Nestora, and Keynora with prereleases labeled clearly.
- **Developer Aesthetics:** Features HUDdy Themes (Ghostty, VS Code, Obsidian, btop) and KDE Plasma Breeze for VS Code with real Dark and Light editor captures.
- **Systems Foundations:** Links to NuzeHub, sshush, Ops Centre, SwarmHUD, and Dirlume.
- **Drop-In Articles Section (`/articles/`):** Liquid-glass Light/Dark index and reader with sticky collapsible TOC + reading progress, Pygments syntax-highlighted code blocks with 1-click Copy, styled callouts, captioned Retina images, static pagination (12 per page), tag and year archives, client-side search (`search-index.json`), RSS 2.0 feed (`feed.xml`), and automatic `sitemap.xml`.
- **Responsive Layout:** Adapts cleanly across desktop (`1440px`), tablet, and mobile (`390px`) viewports with zero horizontal overflow.

## Screenshots

| Hero (Light) | Full Desktop (Dark) |
| --- | --- |
| ![davidprush.com hero in System Light](docs/screenshots/hero-light.png) | ![Full desktop portfolio in System Dark](docs/screenshots/full-desktop-dark.png) |
| **Full Desktop (Light)** | **Mobile (Dark & Light)** |
| ![Full desktop portfolio in System Light](docs/screenshots/full-desktop-light.png) | ![Mobile portfolio in System Dark](docs/screenshots/mobile-dark.png) ![Mobile portfolio in System Light](docs/screenshots/mobile-light.png) |

## Requirements & Local Preview

- Any modern web browser (Safari, Brave, Firefox, Chrome).
- Python 3.12+ with pinned dependencies from `scripts/requirements.txt` to build the static Articles section into `_site/`.

## Quick Start & Usage

Clone the repository, install the pinned builder dependencies, build `_site/`, and preview locally:

```sh
git clone https://github.com/davidprush/davidprush.gitbhub.io.git
cd davidprush.gitbhub.io
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt
.venv/bin/python scripts/build_articles.py --out _site --drafts
python3 -m http.server 4173 --bind 127.0.0.1 --directory _site
```

Expected output:

```text
Built .../_site: 0 article(s), 1 index page(s), 0 tag page(s), 0 year page(s), 3 sitemap URL(s). CNAME verified (14 bytes).
Serving HTTP on 127.0.0.1 port 4173 (http://127.0.0.1:4173/) ...
```

Open `http://127.0.0.1:4173/` and `http://127.0.0.1:4173/articles/` in your browser and toggle your OS appearance between Light and Dark to verify automatic theme switching.

### Publishing a New Article

1. Copy `content/articles/_template.md` to `content/articles/YYYY-MM-DD-your-slug.md`.
2. Fill in the YAML frontmatter (`title`, `date`, `summary`, `tags`, plus optional `series`, `cover`, `featured`, `updated`, `draft`).
3. Place any article images in `content/articles/assets/<slug>/` and reference them by filename.
4. Preview locally with `--drafts`, then set `draft: false` (or remove `draft`) and push to `main`. GitHub Actions builds `_site/` and deploys to `davidprush.com`.

## Architecture & Repository Layout

```text
.
├── CNAME                           Custom domain lock (davidprush.com, 14 bytes, untouched)
├── .nojekyll                       Disables Jekyll processing on GitHub Pages
├── .github/workflows/pages.yml     Static build, CNAME byte-check, and Pages deploy workflow
├── index.html                      Pre-rendered semantic portfolio page
├── content/
│   └── articles/                   Drop-in Markdown articles (_template.md + assets/<slug>/)
├── scripts/
│   ├── build_articles.py           Frontmatter validator and static site/Articles builder
│   └── requirements.txt            Pinned Jinja2, Markdown, Pygments, and PyYAML versions
├── templates/                      Jinja2 templates (base, index, reader, archive, tag)
├── data/
│   └── projects.json               Structured catalog of featured repos and release tags
├── assets/
│   ├── styles.css                  System Light/Dark frosted-glass stylesheet
│   ├── articles.css                Articles index, reader, TOC, callouts, and Pygments styles
│   ├── articles.js                 Progressive search, reading progress, and code copy
│   ├── app.js                      Optional progressive version sync from projects.json
│   ├── brand/                      Vector brand mark
│   └── screenshots/                Curated, EXIF-stripped Dark & Light app screenshots
├── docs/
│   └── screenshots/                Curated Light/Dark Retina previews for this README
├── README.md                       This file
├── CONTRIBUTING.md                 Contribution guidelines
├── GROK_CONTEXT.md                 Public-safe orientation notes for AI coding agents
└── LICENSE                         MIT License
```

## Configuration

- **Custom domain:** Controlled exclusively by `CNAME` (`davidprush.com`, 14 bytes, no trailing newline). Both `scripts/build_articles.py` and `.github/workflows/pages.yml` verify the exact byte count and SHA-256 on every build.
- **GitHub Pages source:** Set repository Pages source to **GitHub Actions** once so `.github/workflows/pages.yml` deploys `_site/` automatically on pushes to `main`.
- **Updating projects:** Update release tags or descriptions in `data/projects.json` and keep the matching pre-rendered markup in `index.html` in sync so the page stays accurate even with JavaScript disabled.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on proposing fixes or improvements.

## Roadmap & Acknowledgments

- Keep featured release tags and screenshots aligned with new public releases across the Apple Silicon suite.
- Publish engineering notes, Apple Silicon architecture write-ups, and build logs via `content/articles/`.
- Maintain strict privacy hygiene: zero trackers, zero personal emails, and EXIF-stripped assets on every update.

## License

MIT License — see [LICENSE](LICENSE) for full terms.
