# Contributing

Thank you for your interest in improving `davidprush.com`.

## Scope

This repository hosts the personal portfolio site at [https://davidprush.com](https://davidprush.com). Bug reports, accessibility improvements, broken-link fixes, and typo corrections are welcome via GitHub Issues or Pull Requests.

## Guidelines

1. **Preserve `CNAME` untouched.** `CNAME` must remain byte-exact (`davidprush.com`, 14 bytes, no trailing newline).
2. **Keep the site pure static.** Avoid introducing build toolchains, third-party trackers, analytics scripts, or external CDNs.
3. **Maintain Light and Dark parity.** Test visual changes in both `prefers-color-scheme: light` and `prefers-color-scheme: dark` across desktop (`1440px`) and mobile (`390px`) viewports.
4. **Keep `index.html` and `data/projects.json` in sync.** The page should remain complete and accurate with JavaScript disabled.
5. **Strip image metadata.** Remove all EXIF and text metadata chunks from any PNG or JPEG before committing.
6. **Respect privacy.** Do not include personal email addresses, private local paths, private hostnames, or secrets in code, docs, screenshots, or commit metadata.

## Local Verification

```sh
python3 -m http.server 4173 --bind 127.0.0.1
```

Confirm HTTP 200 across `/`, all assets in `assets/`, `data/projects.json`, `favicon.svg`, `robots.txt`, and `sitemap.xml`, with zero console errors and zero horizontal overflow on desktop and mobile.
