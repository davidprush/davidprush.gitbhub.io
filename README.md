# davidprush.com

> **Personal portfolio of David P. Rush — showcasing eleven native macOS Apple Silicon apps in Swift, SwiftUI, Metal, and MLX, developer themes, and local-first systems.**

![Site](https://img.shields.io/badge/site-davidprush.com-0c7f78)
![Hosting](https://img.shields.io/badge/GitHub%20Pages-Static%20HTML%2FCSS-12202b)
![Appearance](https://img.shields.io/badge/appearance-System%20Light%20%7C%20Dark-5ee0d0)
![License](https://img.shields.io/github/license/davidprush/davidprush.gitbhub.io)

![davidprush.com hero in System Dark appearance: frosted-glass navigation, positioning, Heliora and Gambora showcase, and the Apple Silicon suite](docs/screenshots/hero-dark.png)

## At a Glance

| Field | Value |
| --- | --- |
| Live URL | [https://davidprush.com](https://davidprush.com) (custom domain via `CNAME`) |
| Hosting | GitHub Pages from `main` `/` with `.nojekyll` (pure static, no build step) |
| Stack | Semantic HTML5, modern CSS with `backdrop-filter` glass, `data/projects.json`, minimal progressive `assets/app.js` |
| Appearance | Automatic System Light & Dark via `prefers-color-scheme` and paired `<picture>` screenshots |
| Project Data | `data/projects.json` (11 native Apple Silicon apps, 2 developer theme suites, 5 local-first foundations) |
| License | MIT (see [LICENSE](LICENSE)) |

## Why davidprush.com

`davidprush.com` is a fast, zero-tracker static portfolio that puts real software front and center. Every featured project links directly to its public GitHub repository, displays verified release tags, and uses real Light and Dark product screenshots rather than synthetic mockups.

- **Zero framework overhead.** Plain HTML and CSS served straight from GitHub Pages with `.nojekyll`.
- **Works with JavaScript off.** All cards, links, and version badges are pre-rendered in `index.html`; `assets/app.js` only performs optional progressive badge sync from `data/projects.json`.
- **True Light and Dark parity.** System appearance switches both the HUDdy-inspired frosted-glass palette and every app screenshot via `<picture>` media queries.
- **Privacy first.** Zero analytics, zero third-party trackers, zero external font CDNs, and EXIF-stripped local assets.

## Features

- **Hero Showcase:** Introduces the native Apple Silicon, local-first focus alongside paired Heliora and Gambora visuals.
- **11-App Apple Silicon Suite:** Highlights Hubvessa, Nuzeva, and Heliora as visual leads, followed by HiveDeck, OpsDeck, Scintora, Gambora, Portora, Cargora, Nestora, and Keynora with prereleases labeled clearly.
- **Developer Aesthetics:** Features HUDdy Themes (Ghostty, VS Code, Obsidian, btop) and KDE Plasma Breeze for VS Code with real Dark and Light editor captures.
- **Systems Foundations:** Links to NuzeHub, sshush, Ops Centre, SwarmHUD, and Dirlume.
- **Responsive Layout:** Adapts cleanly across desktop (`1440px`), tablet, and mobile (`390px`) viewports with zero horizontal overflow.

## Screenshots

| Hero (Light) | Full Desktop (Dark) |
| --- | --- |
| ![davidprush.com hero in System Light](docs/screenshots/hero-light.png) | ![Full desktop portfolio in System Dark](docs/screenshots/full-desktop-dark.png) |
| **Full Desktop (Light)** | **Mobile (Dark & Light)** |
| ![Full desktop portfolio in System Light](docs/screenshots/full-desktop-light.png) | ![Mobile portfolio in System Dark](docs/screenshots/mobile-dark.png) ![Mobile portfolio in System Light](docs/screenshots/mobile-light.png) |

## Requirements & Local Preview

- Any modern web browser (Safari, Brave, Firefox, Chrome).
- Python 3 (built into macOS and Linux) or any static HTTP server for local preview.
- No Node build step, no Ruby/Jekyll install, and no external dependencies required.

## Quick Start & Usage

Clone the repository and serve the static site locally:

```sh
git clone https://github.com/davidprush/davidprush.gitbhub.io.git
cd davidprush.gitbhub.io
python3 -m http.server 4173 --bind 127.0.0.1
```

Expected output:

```text
Serving HTTP on 127.0.0.1 port 4173 (http://127.0.0.1:4173/) ...
```

Open `http://127.0.0.1:4173/` in your browser and toggle your OS appearance between Light and Dark to verify automatic theme and screenshot switching.

## Architecture & Repository Layout

```text
.
├── CNAME                   Custom domain lock (davidprush.com, 14 bytes, untouched)
├── .nojekyll               Serves static HTML/CSS directly on GitHub Pages
├── index.html              Pre-rendered semantic portfolio page
├── favicon.svg             Vector site mark
├── robots.txt              Crawler rules pointing to sitemap.xml
├── sitemap.xml             Canonical URL entry for https://davidprush.com/
├── data/
│   └── projects.json       Structured catalog of featured repos and release tags
├── assets/
│   ├── styles.css          System Light/Dark frosted-glass stylesheet
│   ├── app.js              Optional progressive version sync from projects.json
│   └── screenshots/        Curated, EXIF-stripped Dark & Light app screenshots
├── docs/
│   └── screenshots/        Curated Light/Dark Retina previews for this README
├── README.md               This file
├── CONTRIBUTING.md         Contribution guidelines
├── GROK_CONTEXT.md         Public-safe orientation notes for AI coding agents
└── LICENSE                 MIT License
```

## Configuration

- **Custom domain:** Controlled exclusively by `CNAME` (`davidprush.com`, 14 bytes, no trailing newline). Never modify or delete `CNAME`.
- **Updating projects:** Update release tags or descriptions in `data/projects.json` and keep the matching pre-rendered markup in `index.html` in sync so the page stays accurate even with JavaScript disabled.
- **Screenshots:** Place new EXIF-stripped Light and Dark PNGs in `assets/screenshots/` and update `docs/screenshots/` when the site layout changes.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on proposing fixes or improvements.

## Roadmap & Acknowledgments

- Keep featured release tags and screenshots aligned with new public releases across the Apple Silicon suite.
- Maintain strict privacy hygiene: zero trackers, zero personal emails, and EXIF-stripped assets on every update.

## License

MIT License — see [LICENSE](LICENSE) for full terms.
