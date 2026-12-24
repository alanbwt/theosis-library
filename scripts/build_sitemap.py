#!/usr/bin/env python3
"""Generate sitemap.xml for search engines."""

import json
from datetime import date
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
SITE_DIR = PROJECT_ROOT / "site"

BASE_URL = "https://theosislibrary.com"


def build():
    texts = json.load(open(DATA_DIR / "texts.json"))
    today = str(date.today())

    urls = [
        (f"{BASE_URL}/", today, "1.0"),
        (f"{BASE_URL}/library/", today, "0.9"),
        (f"{BASE_URL}/atlas/", today, "0.9"),
        (f"{BASE_URL}/timeline/", today, "0.9"),
        (f"{BASE_URL}/paths/", today, "0.8"),
        (f"{BASE_URL}/quotes/", today, "0.7"),
        (f"{BASE_URL}/sources/", today, "0.7"),
        (f"{BASE_URL}/coverage/", today, "0.7"),
        (f"{BASE_URL}/about", today, "0.5"),
    ]
    for f in sorted((SITE_DIR / "paths").glob("*.html")):
        if f.stem != "index":
            urls.append((f"{BASE_URL}/paths/{f.stem}", today, "0.6"))
    for f in sorted((SITE_DIR / "compare").glob("*.html")):
        urls.append((f"{BASE_URL}/compare/{f.stem}" if f.stem != "index" else f"{BASE_URL}/compare/", today, "0.6"))
    for f in sorted((SITE_DIR / "collections").glob("*.html")):
        urls.append((f"{BASE_URL}/collections/{f.stem}", today, "0.85"))

    for t in texts["texts"]:
        if t["status"] == "published":
            urls.append((
                f"{BASE_URL}/library/{t['slug']}",
                t.get("date_published", today),
                "0.8",
            ))

    xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for url, lastmod, priority in urls:
        xml += f"  <url>\n"
        xml += f"    <loc>{url}</loc>\n"
        xml += f"    <lastmod>{lastmod}</lastmod>\n"
        xml += f"    <priority>{priority}</priority>\n"
        xml += f"  </url>\n"
    xml += "</urlset>\n"

    out = SITE_DIR / "sitemap.xml"
    out.write_text(xml, encoding="utf-8")
    print(f"sitemap.xml: {len(urls)} URLs")


if __name__ == "__main__":
    build()
