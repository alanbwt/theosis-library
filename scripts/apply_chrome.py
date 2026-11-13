#!/usr/bin/env python3
"""apply_chrome.py — put the canonical header and footer (scripts/site_chrome.py) on every page in site/.
Idempotent; run as the last generating step of the build."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import site_chrome  # noqa: E402

SITE = Path(__file__).resolve().parent.parent / "site"


def main():
    changed = total = missing = 0
    for f in SITE.rglob("*.html"):
        rel = f.relative_to(SITE).as_posix()
        path = "/" + (rel[:-len("index.html")] if rel.endswith("index.html") else rel[:-5])
        s = f.read_text(encoding="utf-8")
        total += 1
        if 'class="site-header"' not in s and 'class="tl-header"' not in s:
            missing += 1
            continue
        out = site_chrome.apply(s, path)
        if out != s:
            f.write_text(out, encoding="utf-8")
            changed += 1
    print(f"chrome: {changed} of {total} pages updated; {missing} pages without a header block")


if __name__ == "__main__":
    main()
