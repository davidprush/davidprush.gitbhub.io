---
title: Your Article Title Here
date: 2026-12-28
summary: One or two crisp sentences describing what this article covers and why it matters.
tags: [swift, macos, local-first]
# series: Build Log          # optional: groups related posts
# cover: cover.png           # optional: place image in content/articles/assets/<slug>/cover.png
# featured: false            # optional: set true to pin as the hero card on /articles/
# updated: 2026-12-29        # optional: last-updated date (YYYY-MM-DD)
draft: true                  # set to false (or remove) when ready to publish
---

## Overview

Drop a Markdown file named `YYYY-MM-DD-your-slug.md` into `content/articles/` and push to `main`.
Files starting with `_` (like this `_template.md`) are ignored by the builder, and `draft: true` posts are skipped unless you preview locally with `--drafts`.

> [!NOTE]
> Callouts support `NOTE`, `TIP`, `WARNING`, `IMPORTANT`, and `CAUTION`.

## Code Example

```swift title="Example.swift"
struct LocalTask: Sendable {
    let title: String
    let staysLocal: Bool
}
```

## Images

Place article images under `content/articles/assets/<slug>/` and reference them with standard Markdown:

```markdown
![Caption shown below the Retina image](cover.png)
```
