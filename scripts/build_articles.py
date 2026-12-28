#!/usr/bin/env python3
"""Static Articles & Site Builder for davidprush.com.

Reads drop-in Markdown files from content/articles/, validates YAML frontmatter,
renders static HTML pages, search-index.json, RSS feed.xml, and sitemap.xml, and
assembles a deployable static site into --out (default: _site), preserving CNAME
byte-for-byte.
"""

from __future__ import annotations

import argparse
import datetime as dt
import email.utils
import hashlib
import html
import json
import math
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_by_name
from pygments.util import ClassNotFound

SITE_URL = "https://davidprush.com"
EXPECTED_CNAME_BYTES = 14
EXPECTED_CNAME_SHA256 = "c2b0ff7b39cc04faba4fe0ed0032fa6a139d08c673cf05bf363917f9802991eb"
PER_PAGE = 12

ROOT_STATIC_FILES = [
    "index.html",
    ".nojekyll",
    "robots.txt",
    "favicon.ico",
    "favicon.svg",
    "favicon-16x16.png",
    "favicon-32x32.png",
    "apple-touch-icon.png",
    "android-chrome-192x192.png",
    "android-chrome-512x512.png",
    "maskable-icon-512x512.png",
    "og-card-1200x630.png",
    "site.webmanifest",
]

ROOT_STATIC_DIRS = [
    "assets",
    "data",
    "docs",
    "scintora",
]

ALLOWED_FRONTMATTER_KEYS = {
    "title",
    "date",
    "summary",
    "tags",
    "series",
    "cover",
    "featured",
    "draft",
    "updated",
}

CALLOUT_KINDS = {"NOTE", "TIP", "WARNING", "IMPORTANT", "CAUTION"}


class ValidationError(Exception):
    """Raised when an article's frontmatter or structure is invalid."""


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-")
    return slug


def parse_date(value: Any, field: str, filename: str) -> dt.date:
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str):
        try:
            return dt.date.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValidationError(
                f"{filename}: invalid '{field}' date {value!r} (expected YYYY-MM-DD)"
            ) from exc
    raise ValidationError(f"{filename}: '{field}' must be a YYYY-MM-DD date")


def format_date(d: dt.date) -> str:
    return f"{d.strftime('%b')} {d.day}, {d.year}"


def split_frontmatter(raw: str, filename: str) -> tuple[dict[str, Any], str]:
    text = raw.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise ValidationError(f"{filename}: missing opening YAML frontmatter '---'")
    match = re.match(r"^---\n(.*?)\n---(?:\n|$)", text, flags=re.DOTALL)
    if not match:
        raise ValidationError(f"{filename}: missing closing YAML frontmatter '---'")
    fm_raw = match.group(1)
    body = text[match.end() :]
    try:
        data = yaml.safe_load(fm_raw)
    except yaml.YAMLError as exc:
        raise ValidationError(f"{filename}: invalid YAML frontmatter: {exc}") from exc
    if not isinstance(data, dict):
        raise ValidationError(f"{filename}: frontmatter must be a YAML mapping")
    return data, body


def validate_frontmatter(
    data: dict[str, Any], filename: str, slug: str, content_dir: Path
) -> dict[str, Any]:
    unknown = set(data.keys()) - ALLOWED_FRONTMATTER_KEYS
    if unknown:
        raise ValidationError(
            f"{filename}: unsupported frontmatter key(s): {', '.join(sorted(unknown))}"
        )

    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ValidationError(f"{filename}: required 'title' must be a non-empty string")

    if "date" not in data or data["date"] is None:
        raise ValidationError(f"{filename}: missing required 'date' (YYYY-MM-DD)")
    pub_date = parse_date(data["date"], "date", filename)

    summary = data.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        raise ValidationError(f"{filename}: required 'summary' must be a non-empty string")

    tags_raw = data.get("tags")
    if not isinstance(tags_raw, list) or not tags_raw:
        raise ValidationError(f"{filename}: required 'tags' must be a non-empty list")
    tags: list[dict[str, str]] = []
    seen_tags: set[str] = set()
    for t in tags_raw:
        if not isinstance(t, str) or not t.strip():
            raise ValidationError(f"{filename}: every entry in 'tags' must be a non-empty string")
        tslug = slugify(t)
        if not tslug:
            raise ValidationError(f"{filename}: tag {t!r} cannot be converted to a URL slug")
        if tslug not in seen_tags:
            seen_tags.add(tslug)
            tags.append({"label": t.strip(), "slug": tslug})

    series = data.get("series")
    if series is not None:
        if not isinstance(series, str) or not series.strip():
            raise ValidationError(f"{filename}: optional 'series' must be a non-empty string")
        series = series.strip()

    featured = data.get("featured", False)
    if not isinstance(featured, bool):
        raise ValidationError(f"{filename}: optional 'featured' must be a boolean")

    draft = data.get("draft", False)
    if not isinstance(draft, bool):
        raise ValidationError(f"{filename}: optional 'draft' must be a boolean")

    updated_date = None
    if data.get("updated") is not None:
        updated_date = parse_date(data["updated"], "updated", filename)

    cover_url = None
    cover_raw = data.get("cover")
    if cover_raw is not None:
        if not isinstance(cover_raw, str) or not cover_raw.strip():
            raise ValidationError(f"{filename}: optional 'cover' must be a non-empty string")
        cover_val = cover_raw.strip()
        if cover_val.startswith(("http://", "https://", "/")):
            cover_url = cover_val
        else:
            asset_path = content_dir / "assets" / slug / cover_val
            if not asset_path.is_file():
                raise ValidationError(
                    f"{filename}: cover image {cover_val!r} not found at content/articles/assets/{slug}/{cover_val}"
                )
            cover_url = f"/articles/assets/{slug}/{cover_val}"

    return {
        "title": title.strip(),
        "date": pub_date,
        "date_iso": pub_date.isoformat(),
        "date_display": format_date(pub_date),
        "year": str(pub_date.year),
        "updated": updated_date,
        "updated_iso": updated_date.isoformat() if updated_date else None,
        "updated_display": format_date(updated_date) if updated_date else None,
        "summary": summary.strip(),
        "tags": tags,
        "series": series,
        "cover": cover_url,
        "featured": featured,
        "draft": draft,
    }


def extract_slug(path: Path) -> str:
    stem = path.stem
    slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", stem)
    if not slug or not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", slug):
        raise ValidationError(
            f"{path.name}: derived slug {slug!r} must be lowercase kebab-case (a-z, 0-9, hyphens)"
        )
    return slug


def highlight_code_blocks(md_text: str) -> tuple[str, dict[str, str]]:
    """Extract fenced code blocks, highlight via Pygments, and replace with placeholders."""
    placeholders: dict[str, str] = {}
    counter = 0
    formatter = HtmlFormatter(nowrap=True)

    fence_re = re.compile(
        r"^```([^\n]*)\n(.*?)^```[ \t]*$",
        flags=re.MULTILINE | re.DOTALL,
    )

    def repl(match: re.Match[str]) -> str:
        nonlocal counter
        info = match.group(1).strip()
        code = match.group(2)

        lang = ""
        title = ""
        if info:
            title_m = re.search(r'title="([^"]+)"', info)
            if title_m:
                title = title_m.group(1).strip()
                info_no_title = (info[: title_m.start()] + info[title_m.end() :]).strip()
                lang = info_no_title.split()[0] if info_no_title else ""
            elif ":" in info.split()[0]:
                parts = info.split()[0].split(":", 1)
                lang, title = parts[0].strip(), parts[1].strip()
            else:
                lang = info.split()[0].strip()

        try:
            lexer = get_lexer_by_name(lang) if lang else TextLexer()
        except ClassNotFound:
            lexer = TextLexer()

        highlighted = highlight(code, lexer, formatter).rstrip("\n")
        label_parts = [p for p in [lang or "text", title] if p]
        header_label = " · ".join(label_parts)

        block_html = (
            '<div class="code-block">'
            '<div class="code-head">'
            f'<span class="code-lang">{html.escape(header_label)}</span>'
            '<button class="code-copy" type="button" data-copy-code>Copy</button>'
            "</div>"
            f'<pre class="highlight"><code>{highlighted}</code></pre>'
            "</div>"
        )
        key = f"CODEBLOCKPLACEHOLDER{counter}END"
        counter += 1
        placeholders[key] = block_html
        return f"\n\n{key}\n\n"

    processed = fence_re.sub(repl, md_text)
    return processed, placeholders


def convert_callouts(md_text: str) -> tuple[str, dict[str, str]]:
    """Convert GitHub-style > [!NOTE] callouts into styled <aside> placeholders."""
    lines = md_text.split("\n")
    out: list[str] = []
    placeholders: dict[str, str] = {}
    counter = 0
    i = 0

    while i < len(lines):
        m = re.match(r"^>\s*\[!([A-Za-z]+)\]\s*$", lines[i])
        if m and m.group(1).upper() in CALLOUT_KINDS:
            kind = m.group(1).upper()
            body_lines: list[str] = []
            i += 1
            while i < len(lines) and lines[i].startswith(">"):
                body_lines.append(re.sub(r"^>\s?", "", lines[i]))
                i += 1
            inner_md = "\n".join(body_lines).strip()
            inner_html = markdown.markdown(inner_md, extensions=["smarty", "tables"])
            aside_html = (
                f'<aside class="callout callout-{kind.lower()}">'
                f'<div class="callout-title">{html.escape(kind)}</div>'
                f'<div class="callout-body">{inner_html}</div>'
                "</aside>"
            )
            key = f"CALLOUTPLACEHOLDER{counter}END"
            counter += 1
            placeholders[key] = aside_html
            out.append("")
            out.append(key)
            out.append("")
        else:
            out.append(lines[i])
            i += 1

    return "\n".join(out), placeholders


def resolve_images_and_figures(rendered_html: str, slug: str) -> str:
    """Resolve relative image URLs and wrap standalone captioned images in <figure>."""

    def fix_src(match: re.Match[str]) -> str:
        prefix, src, suffix = match.group(1), match.group(2), match.group(3)
        if not src.startswith(("http://", "https://", "/", "data:")):
            src = f"/articles/assets/{slug}/{src}"
        return f"{prefix}{src}{suffix}"

    rendered_html = re.sub(r'(<img\b[^>]*\bsrc=")([^"]+)(")', fix_src, rendered_html)

    def wrap_figure(match: re.Match[str]) -> str:
        img_tag = match.group(1)
        if "loading=" not in img_tag:
            img_tag = img_tag.replace("<img ", '<img loading="lazy" decoding="async" ', 1)
        alt_m = re.search(r'alt="([^"]*)"', img_tag)
        caption = alt_m.group(1).strip() if alt_m else ""
        if caption:
            return (
                '<figure class="article-figure">'
                f"{img_tag}"
                f"<figcaption>{caption}</figcaption>"
                "</figure>"
            )
        return f'<figure class="article-figure">{img_tag}</figure>'

    rendered_html = re.sub(r"<p>\s*(<img\b[^>]+>)\s*</p>", wrap_figure, rendered_html)
    return rendered_html


def flatten_toc(tokens: list[dict[str, Any]]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for tok in tokens:
        level = tok.get("level", 2)
        if level in (2, 3):
            items.append({"level": level, "id": tok["id"], "text": tok["name"]})
        if tok.get("children"):
            items.extend(flatten_toc(tok["children"]))
    return items


def strip_html(text: str) -> str:
    no_tags = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html.unescape(no_tags)).strip()


def render_article_body(body_md: str, slug: str) -> tuple[str, list[dict[str, Any]], int, str]:
    step1, code_map = highlight_code_blocks(body_md)
    step2, callout_map = convert_callouts(step1)

    md = markdown.Markdown(
        extensions=["tables", "toc", "smarty", "attr_list", "footnotes"],
        extension_configs={"toc": {"permalink": False, "toc_depth": "2-3"}},
    )
    rendered = md.convert(step2)

    for key, val in callout_map.items():
        rendered = rendered.replace(f"<p>{key}</p>", val).replace(key, val)
    for key, val in code_map.items():
        rendered = rendered.replace(f"<p>{key}</p>", val).replace(key, val)

    rendered = resolve_images_and_figures(rendered, slug)
    toc = flatten_toc(getattr(md, "toc_tokens", []))

    plain = strip_html(rendered)
    words = len(re.findall(r"\b\w+\b", plain))
    excerpt = plain[:320]
    return rendered, toc, words, excerpt


def load_articles(content_dir: Path, include_drafts: bool) -> list[dict[str, Any]]:
    if not content_dir.exists():
        return []

    md_files = sorted(
        p for p in content_dir.glob("*.md") if p.is_file() and not p.name.startswith("_")
    )
    articles: list[dict[str, Any]] = []
    seen_slugs: dict[str, str] = {}

    for path in md_files:
        raw = path.read_text(encoding="utf-8")
        slug = extract_slug(path)
        if slug in seen_slugs:
            raise ValidationError(
                f"{path.name}: duplicate slug {slug!r} (already used by {seen_slugs[slug]})"
            )
        seen_slugs[slug] = path.name

        fm_raw, body = split_frontmatter(raw, path.name)
        meta = validate_frontmatter(fm_raw, path.name, slug, content_dir)

        if meta["draft"] and not include_drafts:
            continue

        body_html, toc, word_count, excerpt = render_article_body(body, slug)
        reading_time = max(1, round(word_count / 220))
        url = f"/articles/{slug}/"

        articles.append(
            {
                **meta,
                "slug": slug,
                "url": url,
                "canonical_url": f"{SITE_URL}{url}",
                "html": body_html,
                "toc": toc,
                "word_count": word_count,
                "word_count_fmt": f"{word_count:,}",
                "reading_time": reading_time,
                "excerpt": excerpt,
                "source_file": path.name,
            }
        )

    articles.sort(key=lambda a: (a["date"], a["slug"]), reverse=True)
    return articles


def compute_related(article: dict[str, Any], all_articles: list[dict[str, Any]]) -> list[dict[str, Any]]:
    my_tags = {t["slug"] for t in article["tags"]}
    scored: list[tuple[int, dt.date, dict[str, Any], str]] = []
    for other in all_articles:
        if other["slug"] == article["slug"]:
            continue
        shared = [t["slug"] for t in other["tags"] if t["slug"] in my_tags]
        if shared:
            scored.append((len(shared), other["date"], other, shared[0]))
    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    results = []
    for _, _, other, first_tag in scored[:3]:
        results.append(
            {
                "title": other["title"],
                "url": other["url"],
                "date_display": other["date_display"],
                "reading_time": other["reading_time"],
                "shared_tag": first_tag,
            }
        )
    return results


def copy_static_root(repo_root: Path, out_dir: Path) -> None:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for rel in ROOT_STATIC_FILES:
        src = repo_root / rel
        if src.is_file():
            shutil.copy2(src, out_dir / rel)

    for rel_dir in ROOT_STATIC_DIRS:
        src_dir = repo_root / rel_dir
        if src_dir.is_dir():
            shutil.copytree(src_dir, out_dir / rel_dir)

    # Copy CNAME byte-for-byte and verify lock
    cname_src = repo_root / "CNAME"
    if not cname_src.is_file():
        raise RuntimeError("CNAME file missing from repository root")
    cname_bytes = cname_src.read_bytes()
    cname_sha = hashlib.sha256(cname_bytes).hexdigest()
    if len(cname_bytes) != EXPECTED_CNAME_BYTES or cname_sha != EXPECTED_CNAME_SHA256:
        raise RuntimeError(
            f"CNAME integrity check failed: {len(cname_bytes)} bytes, sha256={cname_sha}"
        )
    (out_dir / "CNAME").write_bytes(cname_bytes)


def copy_article_assets(content_dir: Path, out_dir: Path) -> None:
    src_assets = content_dir / "assets"
    if not src_assets.is_dir():
        return
    dst_assets = out_dir / "articles" / "assets"
    for item in src_assets.rglob("*"):
        if item.name == ".gitkeep" or item.name.startswith("."):
            continue
        rel = item.relative_to(src_assets)
        target = dst_assets / rel
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)


def write_rss_feed(articles: list[dict[str, Any]], out_path: Path) -> None:
    ET.register_namespace("atom", "http://www.w3.org/2005/Atom")
    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = "David P. Rush — Articles"
    ET.SubElement(channel, "link").text = f"{SITE_URL}/articles/"
    ET.SubElement(channel, "description").text = (
        "Notes on native Apple Silicon software, local-first systems, and design."
    )
    ET.SubElement(channel, "language").text = "en-us"
    atom_link = ET.SubElement(channel, "{http://www.w3.org/2005/Atom}link")
    atom_link.set("href", f"{SITE_URL}/articles/feed.xml")
    atom_link.set("rel", "self")
    atom_link.set("type", "application/rss+xml")

    if articles:
        latest = dt.datetime.combine(articles[0]["date"], dt.time(12, 0), tzinfo=dt.timezone.utc)
        ET.SubElement(channel, "lastBuildDate").text = email.utils.format_datetime(latest)

    for art in articles[:50]:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = art["title"]
        ET.SubElement(item, "link").text = art["canonical_url"]
        guid = ET.SubElement(item, "guid", {"isPermaLink": "true"})
        guid.text = art["canonical_url"]
        pub_dt = dt.datetime.combine(art["date"], dt.time(12, 0), tzinfo=dt.timezone.utc)
        ET.SubElement(item, "pubDate").text = email.utils.format_datetime(pub_dt)
        ET.SubElement(item, "description").text = art["summary"]
        for t in art["tags"]:
            ET.SubElement(item, "category").text = t["label"]

    tree = ET.ElementTree(rss)
    ET.indent(tree, space="  ")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tree.write(out_path, encoding="utf-8", xml_declaration=True)


def write_sitemap(urls: list[tuple[str, str | None]], out_path: Path) -> None:
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    urlset = ET.Element(f"{{{ns}}}urlset")
    for loc, lastmod in urls:
        url_el = ET.SubElement(urlset, f"{{{ns}}}url")
        ET.SubElement(url_el, f"{{{ns}}}loc").text = loc
        if lastmod:
            ET.SubElement(url_el, f"{{{ns}}}lastmod").text = lastmod
    tree = ET.ElementTree(urlset)
    ET.indent(tree, space="  ")
    tree.write(out_path, encoding="utf-8", xml_declaration=True)


def write_html(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def build_site(repo_root: Path, content_dir: Path, templates_dir: Path, out_dir: Path, include_drafts: bool) -> dict[str, int]:
    articles = load_articles(content_dir, include_drafts=include_drafts)
    copy_static_root(repo_root, out_dir)
    copy_article_assets(content_dir, out_dir)

    env = Environment(
        loader=FileSystemLoader(str(templates_dir)),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )

    tag_map: dict[str, dict[str, Any]] = {}
    year_map: dict[str, list[dict[str, Any]]] = {}
    for art in articles:
        year_map.setdefault(art["year"], []).append(art)
        for t in art["tags"]:
            entry = tag_map.setdefault(t["slug"], {"slug": t["slug"], "label": t["label"], "articles": []})
            entry["articles"].append(art)

    all_tags = sorted(
        [{"slug": v["slug"], "label": v["label"], "count": len(v["articles"])} for v in tag_map.values()],
        key=lambda t: (-t["count"], t["slug"]),
    )
    all_years = sorted(
        [{"year": y, "count": len(items)} for y, items in year_map.items()],
        key=lambda y: y["year"],
        reverse=True,
    )

    sitemap_urls: list[tuple[str, str | None]] = [
        (f"{SITE_URL}/", None),
        (f"{SITE_URL}/articles/", articles[0]["date_iso"] if articles else None),
        (f"{SITE_URL}/articles/archive/", articles[0]["date_iso"] if articles else None),
    ]

    # 0. Dedicated /scintora/ showcase page
    scintora_tpl = env.get_template("scintora.html")
    scintora_canonical = f"{SITE_URL}/scintora/"
    write_html(
        out_dir / "scintora" / "index.html",
        scintora_tpl.render(
            page_title="Scintora 1.2.0 — A terminal that glides | David P. Rush",
            page_description="Native Apple Silicon terminal built in Swift and Metal with pixel-smooth scrolling at your display's refresh rate (up to 120Hz on ProMotion Macs), discreet command blocks with right-click copy, persistent sessions, and review-first local AI.",
            canonical_url=scintora_canonical,
            og_title="Scintora 1.2.0 — A terminal that glides",
            og_description="Pixel-smooth Metal scrolling at your display's refresh rate (up to 120Hz on ProMotion Macs), discreet command blocks with right-click copy, persistent sessions across restarts, and native Swift + Metal with local AI.",
            og_type="website",
            og_image=f"{SITE_URL}/scintora/media/scintora-1.2.0-demo-poster.png",
            og_image_width=2480,
            og_image_height=1600,
            og_image_alt="Scintora 1.2.0 native macOS terminal showing smooth scrolling, discreet command blocks, and right-click copy menu",
            active_nav="scintora",
        ),
    )
    sitemap_urls.append((scintora_canonical, "2026-12-28"))

    # 1. Paginated Articles Index (/articles/ and /articles/page/<n>/)
    index_tpl = env.get_template("articles-index.html")
    total_articles = len(articles)
    total_pages = max(1, math.ceil(total_articles / PER_PAGE))

    featured_candidates = [a for a in articles if a["featured"]]
    featured_hero = featured_candidates[0] if featured_candidates else None
    ordered_for_index = (
        [featured_hero] + [a for a in articles if a["slug"] != featured_hero["slug"]]
        if featured_hero
        else list(articles)
    )

    page_links_base = [
        {"num": p, "url": "/articles/" if p == 1 else f"/articles/page/{p}/"}
        for p in range(1, total_pages + 1)
    ]

    for page_num in range(1, total_pages + 1):
        start = (page_num - 1) * PER_PAGE
        slice_items = ordered_for_index[start : start + PER_PAGE]
        if page_num == 1 and featured_hero and slice_items and slice_items[0]["slug"] == featured_hero["slug"]:
            page_featured = slice_items[0]
            page_grid = slice_items[1:]
        else:
            page_featured = None
            page_grid = slice_items

        canonical = f"{SITE_URL}/articles/" if page_num == 1 else f"{SITE_URL}/articles/page/{page_num}/"
        if page_num > 1:
            sitemap_urls.append((canonical, None))

        prev_url = None
        if page_num == 2:
            prev_url = "/articles/"
        elif page_num > 2:
            prev_url = f"/articles/page/{page_num - 1}/"
        next_url = f"/articles/page/{page_num + 1}/" if page_num < total_pages else None

        page_links = [{**pl, "current": pl["num"] == page_num} for pl in page_links_base]
        title_suffix = "" if page_num == 1 else f" (Page {page_num})"
        rendered_index = index_tpl.render(
            page_title=f"Articles{title_suffix} — David P. Rush",
            page_description="Notes on native Apple Silicon software, local-first systems, and design by David P. Rush.",
            canonical_url=canonical,
            total_articles=total_articles,
            per_page=PER_PAGE,
            range_start=start + 1 if total_articles else 0,
            range_end=min(start + len(slice_items), total_articles),
            featured_article=page_featured,
            grid_articles=page_grid,
            top_tags=all_tags[:6],
            extra_tag_count=max(0, len(all_tags) - 6),
            years=all_years,
            prev_url=prev_url,
            next_url=next_url,
            page_links=page_links,
        )
        out_index = (
            out_dir / "articles" / "index.html"
            if page_num == 1
            else out_dir / "articles" / "page" / str(page_num) / "index.html"
        )
        write_html(out_index, rendered_index)

    # 2. Individual Article Reader Pages (/articles/<slug>/)
    article_tpl = env.get_template("article.html")
    for idx, art in enumerate(articles):
        prev_art = articles[idx + 1] if idx + 1 < len(articles) else None
        next_art = articles[idx - 1] if idx > 0 else None
        related = compute_related(art, articles)
        og_image = (
            art["cover"]
            if art["cover"] and art["cover"].startswith(("http://", "https://"))
            else (f"{SITE_URL}{art['cover']}" if art["cover"] else f"{SITE_URL}/og-card-1200x630.png")
        )
        rendered_art = article_tpl.render(
            page_title=f"{art['title']} — David P. Rush",
            page_description=art["summary"],
            canonical_url=art["canonical_url"],
            og_title=art["title"],
            og_description=art["summary"],
            og_type="article",
            og_image=og_image,
            article=art,
            prev_article=prev_art,
            next_article=next_art,
            related_articles=related,
        )
        write_html(out_dir / "articles" / art["slug"] / "index.html", rendered_art)
        sitemap_urls.append((art["canonical_url"], art["updated_iso"] or art["date_iso"]))

    # 3. Archive & Year Pages (/articles/archive/ and /articles/year/<yyyy>/)
    archive_tpl = env.get_template("archive.html")
    year_groups = [{"year": y["year"], "articles": year_map[y["year"]]} for y in all_years]
    write_html(
        out_dir / "articles" / "archive" / "index.html",
        archive_tpl.render(
            page_title="Articles Archive — David P. Rush",
            page_description="Every article on davidprush.com grouped by year and tag.",
            canonical_url=f"{SITE_URL}/articles/archive/",
            eyebrow="Archive",
            heading_label="Archive by Year",
            subtitle=f"{total_articles} published article{'' if total_articles == 1 else 's'} grouped by year."
            if total_articles
            else "Articles grouped by year will appear here as they are published.",
            active_year=None,
            all_years=all_years,
            year_groups=year_groups,
            all_tags=all_tags,
        ),
    )

    for y in all_years:
        yr = y["year"]
        canonical = f"{SITE_URL}/articles/year/{yr}/"
        write_html(
            out_dir / "articles" / "year" / yr / "index.html",
            archive_tpl.render(
                page_title=f"{yr} Articles — David P. Rush",
                page_description=f"Articles published in {yr} by David P. Rush.",
                canonical_url=canonical,
                eyebrow="Year Archive",
                heading_label=f"{yr} Articles",
                subtitle=f"{y['count']} article{'' if y['count'] == 1 else 's'} published in {yr}.",
                active_year=yr,
                all_years=all_years,
                year_groups=[{"year": yr, "articles": year_map[yr]}],
                all_tags=all_tags,
            ),
        )
        sitemap_urls.append((canonical, None))

    # 4. Tag Pages (/articles/tags/<tag>/)
    tag_tpl = env.get_template("tag.html")
    for t in all_tags:
        t_entry = tag_map[t["slug"]]
        canonical = f"{SITE_URL}/articles/tags/{t['slug']}/"
        write_html(
            out_dir / "articles" / "tags" / t["slug"] / "index.html",
            tag_tpl.render(
                page_title=f"#{t['slug']} Articles — David P. Rush",
                page_description=f"Articles tagged {t['label']} on davidprush.com.",
                canonical_url=canonical,
                tag=t,
                articles=t_entry["articles"],
                all_tags=all_tags,
            ),
        )
        sitemap_urls.append((canonical, None))

    # 5. Search Index JSON (/articles/search-index.json)
    search_index = [
        {
            "slug": a["slug"],
            "url": a["url"],
            "title": a["title"],
            "date": a["date_iso"],
            "date_display": a["date_display"],
            "year": a["year"],
            "summary": a["summary"],
            "tags": [t["slug"] for t in a["tags"]],
            "series": a["series"],
            "reading_time": a["reading_time"],
            "word_count": a["word_count_fmt"],
            "cover": a["cover"],
            "excerpt": a["excerpt"],
        }
        for a in articles
    ]
    search_path = out_dir / "articles" / "search-index.json"
    search_path.parent.mkdir(parents=True, exist_ok=True)
    search_path.write_text(json.dumps(search_index, indent=2) + "\n", encoding="utf-8")

    # 6. RSS Feed (/articles/feed.xml)
    write_rss_feed(articles, out_dir / "articles" / "feed.xml")

    # 7. Sitemap (/sitemap.xml)
    write_sitemap(sitemap_urls, out_dir / "sitemap.xml")

    return {
        "articles": total_articles,
        "pages": total_pages,
        "tags": len(all_tags),
        "years": len(all_years),
        "sitemap_urls": len(sitemap_urls),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build static Articles & site into --out.")
    parser.add_argument("--out", default="_site", help="Output directory (default: _site)")
    parser.add_argument("--root", default=".", help="Repository root directory (default: .)")
    parser.add_argument("--content", default="content/articles", help="Articles Markdown directory")
    parser.add_argument("--templates", default="templates", help="Jinja2 templates directory")
    parser.add_argument("--drafts", action="store_true", help="Include draft: true articles")
    args = parser.parse_args(argv)

    repo_root = Path(args.root).resolve()
    content_dir = (repo_root / args.content).resolve()
    templates_dir = (repo_root / args.templates).resolve()
    out_dir = (repo_root / args.out).resolve()

    try:
        stats = build_site(repo_root, content_dir, templates_dir, out_dir, include_drafts=args.drafts)
    except ValidationError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"BUILD FAILED: {exc}", file=sys.stderr)
        return 1

    print(
        f"Built {out_dir}: {stats['articles']} article(s), {stats['pages']} index page(s), "
        f"{stats['tags']} tag page(s), {stats['years']} year page(s), {stats['sitemap_urls']} sitemap URL(s). "
        f"CNAME verified (14 bytes)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
