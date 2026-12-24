#!/usr/bin/env python3
"""build_quotes.py — Rebuild `/quotes/` as a curated "Key Passages" landing page.

Previous incarnation was a heavy filter UI over 20 hand-picked verses, framed as
"quotes from every civilization" — which misrepresented the actual library
(~6 manuscripts, 3 traditions). This rebuild drops the filter chrome and
organizes the same 20 passages by position on the theosis question, so the page
matches what the library actually delivers: a compact evidence compass.

Each passage links to the full library entry (with manuscript scan).
"""

import json
import re
from html import escape, unescape
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA = PROJECT_ROOT / "data" / "quotes.json"
OUT = PROJECT_ROOT / "site" / "quotes" / "index.html"

POSITION_SECTIONS = [
    (
        "foundational",
        "Foundational",
        "The texts every subsequent argument refers to.",
    ),
    (
        "for",
        "For theosis",
        "Passages read as affirming some form of human participation in the divine nature.",
    ),
    (
        "against",
        "Against theosis",
        "Passages read as ruling out any real human participation in the divine nature.",
    ),
    (
        "ambiguous",
        "Ambiguous",
        "Passages that can be read either way. Included so the reader can decide.",
    ),
]


def canonical_library_href(link: str | None) -> str:
    if not link:
        return ""
    # Previous build used `.html` suffixes; strip so it lands on the clean URL.
    return link.replace(".html", "") if link.startswith("/library/") else link


PUB = PROJECT_ROOT / "translations" / "published"
SCANS = PROJECT_ROOT / "site" / "assets" / "scans"
SUP = re.compile(r"<sup>\s*([0-9]+(?::[0-9]+)?)\s*</sup>")
LANG_CODE = {"greek": "grc", "old norse": "non", "hebrew": "hbo", "latin": "la", "akkadian": "akk", "sanskrit": "sa"}


def _plain(h: str) -> str:
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", h or ""))).strip()


def _verse(h: str, v: str):
    parts = SUP.split(h or "")
    for i in range(1, len(parts), 2):
        if parts[i].split(":")[-1] == v:
            return _plain(parts[i + 1])
    return None


def from_library(q: dict):
    """The passage as the library itself holds it: the photograph of the page, the manuscript's own words
    for the verse and the library's English for it. None when any of the three is missing: then the card is
    not shown (the owner's rule: nothing without photograph + original + English)."""
    link = q.get("link") or ""
    if not link.startswith("/library/"):
        return None
    slug = link.split("/")[-1].replace(".html", "")
    f = PUB / f"{slug}.json"
    m = re.search(r"(\d+)(?::(\d+))?\D*$", (q.get("source") or "").split("(")[0])
    if not f.exists() or not m:
        return None
    v = m.group(2) or m.group(1)
    d = json.loads(f.read_text(encoding="utf-8"))
    for s in d.get("translation", []):
        o, en = _verse(s.get("original_text", ""), v), _verse(s.get("text", ""), v)
        scans = s.get("scan_pages") or []
        if o and en and scans and (SCANS / scans[0]).exists() and not o.startswith("["):
            anchor = "#s" + str(s.get("section")).replace(".", "-").replace(" ", "-")
            return {"original": o, "english": en, "scan": scans[0], "href": f"/library/{slug}{anchor}",
                    "translator": (d.get("verification", {}) or {}).get("translator") or ""}
    return None


def render_quote(q: dict) -> str:
    lib = from_library(q)
    if not lib:
        print(f"  SKIPPED (not all three parts in the library): {q.get('source')}")
        return ""
    original = lib["original"]
    english = lib["english"]
    source = q.get("source") or ""
    author = q.get("author") or ""
    date = q.get("date") or ""
    manuscript = q.get("manuscript") or ""
    significance = q.get("significance") or ""
    href = lib["href"]
    photo_block = (
        f'<button type="button" class="passage-photo" onclick="openScan(\'/assets/scans/{escape(lib["scan"])}\')" '
        f'aria-label="Enlarge the photograph of the page that carries {escape(source)}">'
        f'<img src="/assets/scans/{escape(lib["scan"])}" alt="Photograph of the {escape(manuscript or "manuscript")} page that carries {escape(source)}" loading="lazy" decoding="async">'
        f'<span>Photograph · tap to enlarge</span></button>'
    )

    original_block = (
        f'<div class="passage-label">{escape(q.get("language") or "Original")} · as written on the page</div>'
        f'<blockquote class="passage-original" lang="{LANG_CODE.get((q.get("language") or "").lower(), "grc")}">{escape(original)}</blockquote>'
    )
    english_block = (
        f'<div class="passage-label">English{" · " + escape(lib["translator"]) if lib["translator"] else ""}</div>'
        f'<blockquote class="passage-english">{escape(english)}</blockquote>'
    )
    significance_block = (
        f'<p class="passage-note">{escape(significance)}</p>' if significance else ""
    )
    link_block = (
        f'<a class="passage-link" href="{escape(href)}">Read the whole passage beside its photograph →</a>'
        if href else ""
    )
    meta_parts = []
    if source:
        meta_parts.append(f'<span class="passage-source">{escape(source)}</span>')
    if manuscript:
        meta_parts.append(f'<span class="passage-manuscript">{escape(manuscript)}</span>')
    if date:
        meta_parts.append(f'<span class="passage-date">{escape(date)}</span>')
    meta_block = (
        f'<div class="passage-meta">{" · ".join(meta_parts)}</div>' if meta_parts else ""
    )

    return f"""        <article class="passage-card passage-card--three" data-position="{escape(q.get("position",""))}">
          {photo_block}
          {original_block}
          {english_block}
          {meta_block}
          {significance_block}
          {link_block}
        </article>"""


def build():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    quotes = data.get("quotes", [])

    section_html = []
    for key, title, blurb in POSITION_SECTIONS:
        items = [q for q in quotes if q.get("position") == key]
        if not items:
            continue
        cards = "\n".join(c for c in (render_quote(q) for q in items) if c)
        if not cards:
            continue
        section_html.append(
            f"""      <section class="passages-section">
        <header class="passages-section-header">
          <h2>{escape(title)}</h2>
          <p class="passages-section-blurb">{escape(blurb)}</p>
        </header>
        <div class="passages-grid">
{cards}
        </div>
      </section>"""
        )
    sections_html = "\n\n".join(section_html)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Key Passages | Theosis Library</title>
  <meta name="description" content="A compass through the verified library: the passages most often cited for, against, or ambiguous on the question of human participation in the divine nature. Each links to the full manuscript page.">
  <link rel="canonical" href="https://theosislibrary.com/quotes/">
  <meta property="og:title" content="Key Passages | Theosis Library">
  <meta property="og:description" content="The passages most often cited on the theosis question, arranged by position, each linked to the full verified chapter with manuscript scan.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://theosislibrary.com/quotes/">
  <meta property="og:image" content="https://theosislibrary.com/assets/scans/sinaiticus-folios/john-1-Q80_1r_B521.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Key Passages | Theosis Library">
  <meta name="twitter:description" content="The passages most often cited on the theosis question, linked to the full manuscript page.">
  <meta name="twitter:image" content="https://theosislibrary.com/assets/scans/sinaiticus-folios/john-1-Q80_1r_B521.jpg">
  <link rel="stylesheet" href="../css/style.css">
<meta name="generator" content="Noble Growth (https://noblegrowth.co)">
<link rel="author" href="https://noblegrowth.co/">
<link rel="author" type="text/plain" href="/humans.txt">
</head>
<body>

  <header class="site-header">
    <div class="container--wide">
      <div class="site-title"><a href="/">Theosis Library</a></div>
      <nav class="site-nav">
        <a href="/">Home</a>
        <a href="/library/">Library</a>
        <a href="/paths/">Paths</a>
        <a href="/quotes/">Passages</a>
        <a href="/sources/">Sources</a>
        <a href="/about">About</a>
      </nav>
    </div>
  </header>

  <main>
    <div class="container--wide">

      <div class="passages-header">
        <h1>Key Passages</h1>
        <p class="passages-subtitle">A compass through the verified library. These are the passages most often invoked in the debate over whether human beings can participate in the divine nature. Arranged by the position each tends to anchor. Each is shown three ways: the photograph of the page that carries it, the words as the scribe wrote them, and the English.</p>
      </div>

{sections_html}

      <div class="passages-footer">
        <p>Want a guided tour? Read a <a href="/paths/">reading path</a>. Want to judge for yourself? Browse the <a href="/library/">full library</a> of {len(quotes)} curated passages drawn from {len(set(q.get("manuscript","") for q in quotes if q.get("manuscript")))} manuscripts.</p>
      </div>

    </div>
  </main>

  <footer class="site-footer">
    <div class="container" style="text-align:center;">
      <img src="/assets/hyperborean-press-logo.webp" alt="Hyperborean Press" style="width:60px;height:auto;opacity:0.4;margin-bottom:0.5rem;">
      <p>&copy; Hyperborean Press 2026</p>
      <p class="ng-credit">Built by <a href="https://noblegrowth.co" rel="author">Noble Growth</a></p>
    </div>
  </footer>
  <script src="/js/scan-viewer.js"></script>

</body>
</html>
"""
    OUT.write_text(html, encoding="utf-8")
    print(f"Key Passages page rebuilt: {OUT}  ({len(quotes)} passages)")


if __name__ == "__main__":
    build()
