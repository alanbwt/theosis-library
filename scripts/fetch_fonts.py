#!/usr/bin/env python3
"""fetch_fonts.py: serve the site's web fonts from the site itself.

local_css(name, google_css_url) downloads a Google Fonts stylesheet (as a current browser sees it, so the
files are woff2 with their unicode-range subsets), copies every font file it names into site/assets/fonts/
and writes site/css/<name>.css pointing at the copies. The same files, so the page looks the same; the
difference is one connection instead of three, and no render-blocking request to another origin.

Idempotent and offline once fetched: the stylesheet records the URL it came from on its first line and is
only fetched again when that URL changes. Run directly to refresh the fixed sheets:

    python3 scripts/fetch_fonts.py
"""
import hashlib
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
FONT_DIR = SITE / "assets" / "fonts"
CSS_DIR = SITE / "css"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

# the four families every vault page uses (was the FONTS link in build_atlas.py)
MAIN_URL = ("https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500"
            "&family=EB+Garamond:ital,wght@0,400;0,500;1,400&family=IM+Fell+English:ital@1&family=IM+Fell+English+SC&display=swap")


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read()


def _slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def local_css(name, url):
    """Write site/css/<name>.css for a Google Fonts css2 URL; return the list of (family, style, weight, subset, href)."""
    out = CSS_DIR / f"{name}.css"
    stamp = f"/* source: {url} */"
    if out.exists():
        text = out.read_text(encoding="utf-8")
        if text.startswith(stamp) and all((SITE / h.lstrip("/")).exists() for h in re.findall(r"url\((/assets/fonts/[^)]+)\)", text)):
            return _faces(text)
    css = _get(url).decode("utf-8")
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    done = {}
    parts = [stamp]
    for m in re.finditer(r"(?:/\*\s*([\w-]+)\s*\*/\s*)?(@font-face\s*\{[^}]*\})", css):
        sub, b = m.group(1), m.group(2)
        src = re.search(r"url\((https://fonts\.gstatic\.com/[^)]+)\)", b).group(1)
        fam = re.search(r"font-family:\s*'([^']+)'", b).group(1)
        style = re.search(r"font-style:\s*(\w+)", b).group(1)
        if src not in done:
            data = _get(src)
            if data[:4] != b"wOF2":
                raise SystemExit(f"fetch_fonts: {src} is not woff2")
            tag = sub or "kit-" + hashlib.sha1(data).hexdigest()[:8]
            fn = f"{_slug(fam)}-{style}-{tag}.woff2"
            if (FONT_DIR / fn).exists() and (FONT_DIR / fn).read_bytes() != data:   # same subset, another weight file
                fn = f"{_slug(fam)}-{style}-{tag}-{hashlib.sha1(data).hexdigest()[:6]}.woff2"
            (FONT_DIR / fn).write_bytes(data)
            done[src] = f"/assets/fonts/{fn}"
        parts.append((f"/* {sub} */\n" if sub else "") + b.replace(src, done[src]))
    text = "\n".join(parts) + "\n"
    out.write_text(text, encoding="utf-8")
    print(f"fonts: {out.relative_to(ROOT)} ({len(done)} files)")
    return _faces(text)


def _faces(text):
    faces = []
    for b in text.split("@font-face")[1:]:
        fam = re.search(r"font-family:\s*'([^']+)'", b).group(1)
        style = re.search(r"font-style:\s*(\w+)", b).group(1)
        weight = re.search(r"font-weight:\s*([\d ]+)", b).group(1).strip()
        href = re.search(r"url\((/assets/fonts/[^)]+)\)", b).group(1)
        faces.append((fam, style, weight, href))
    return faces


def preload(href):
    return f'<link rel="preload" as="font" type="font/woff2" href="{href}" crossorigin>'


def glyph_url():
    """The hero and column fonts: the same request js/glyph-engine.js used to make, built from its own letter lists."""
    js = (SITE / "js" / "glyph-engine.js").read_text(encoding="utf-8")
    chars = "".join(re.findall(r"chars:\s*'([^']+)'", js))
    light = "".join(re.findall(r"'([^']+)'", re.search(r"var LIGHT = \[([^\]]+)\]", js).group(1)))
    return ("https://fonts.googleapis.com/css2?family=Gentium+Plus:wght@700&family=Noto+Sans+Cuneiform&family=Noto+Serif+Hebrew:wght@700"
            "&display=block&text=" + urllib.parse.quote(chars + light, safe=""))


def main():
    local_css("fonts", MAIN_URL)
    local_css("fonts-glyph", glyph_url())


if __name__ == "__main__":
    sys.exit(main())
