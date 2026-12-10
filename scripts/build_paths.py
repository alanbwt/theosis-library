#!/usr/bin/env python3
"""
build_paths.py — reading paths from data/paths.json.

Each path is a short guided sequence of library sections. Every step links to a real
entry and section anchor; the build fails if an entry or section does not exist.

data/paths.json:
{"paths": [{"slug": "flood", "card_label": "8 steps · Mesopotamia to Genesis",
            "title": "...", "description": "...",
            "steps": [{"id": "verified-...", "section": "XI 1-20", "meta": "c. 1200 BCE · Akkadian",
                       "heading": "...", "note": "..."}]}]}

Writes site/paths/<slug>.html (each step with a thumbnail of its document) and site/paths/index.html.
"""
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_atlas  # noqa: E402
import build_library  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "translations" / "published"
SITE = ROOT / "site"
e = html.escape


def anchor(section):
    return "s" + str(section).replace(".", "-").replace(" ", "-")


def step_scan(pub, section):
    """Scan page of the section a step points to (or of the entry's first section)."""
    secs = pub.get("translation", [])
    for s in secs:
        if section is not None and str(s["section"]) == str(section) and s.get("scan_pages"):
            return s["scan_pages"][0]
    for s in secs:
        if s.get("scan_pages"):
            return s["scan_pages"][0]
    return ""


def page(p, steps_html, n_steps):
    body = (
        '\n    <div class="v-wrap v-wrap--narrow">\n      <div class="v-pagehead">\n'
        '        <nav class="v-crumb" aria-label="Breadcrumb"><a href="/paths/">Reading paths</a></nav>\n'
        f'        <div class="v-eyebrow">{e(p["card_label"])}</div>\n'
        f'        <h1 class="v-h1">{e(p["title"])}</h1>\n'
        f'        <p class="v-lede">{e(p["description"])}</p>\n'
        '      </div>\n'
        f'      <ol class="v-steps">\n{steps_html}\n      </ol>\n'
        '      <p class="coll-actions" style="justify-content:center;margin:1rem 0 5rem">'
        '<a class="v-btn" href="/paths/">More reading paths</a><a class="v-btn" href="/atlas/">The atlas</a><a class="v-btn" href="/library/">The library</a></p>\n'
        '    </div>')
    return build_atlas.vault_page(f"{p['title']} | Theosis Library", p["description"], f"/paths/{p['slug']}", body,
                                  active="paths", og_image="")


def main():
    cfg = json.loads((ROOT / "data" / "paths.json").read_text(encoding="utf-8"))
    errors, cards = [], []
    for p in cfg["paths"]:
        steps, strip = [], []
        for i, st in enumerate(p["steps"], 1):
            pf = PUB / f"{st['id']}.json"
            if not pf.exists():
                errors.append(f"{p['slug']} step {i}: no entry {st['id']}")
                continue
            pub = json.loads(pf.read_text(encoding="utf-8"))
            secs = {str(s["section"]) for s in pub["translation"]}
            href = f"/library/{st['id']}"
            if st.get("section") is not None:
                if str(st["section"]) not in secs:
                    errors.append(f"{p['slug']} step {i}: {st['id']} has no section {st['section']!r}")
                href += "#" + anchor(st["section"])
            t = build_library.thumb(step_scan(pub, st.get("section")), width=300)
            img = f'<img src="{t}" alt="{e(st["heading"])}: photograph of the document" loading="lazy" width="120" height="150">' if t else ""
            steps.append(
                f'        <li class="v-step"><span class="v-step-n">{i}</span>'
                f'<a class="v-step-img" href="{href}" tabindex="-1" aria-hidden="true">{img}</a>'
                f'<div class="v-step-b"><div class="v-step-m">{e(st["meta"])}</div>'
                f'<h2 class="v-step-t"><a href="{href}">{e(st["heading"])}</a></h2>'
                f'<p class="v-step-d">{e(st["note"])}</p></div></li>')
            if t:
                strip.append(f'<img src="{t}" alt="" loading="lazy" width="60" height="76">')
        (SITE / "paths" / f"{p['slug']}.html").write_text(page(p, "\n".join(steps), len(steps)), encoding="utf-8")
        cards.append(
            f'<a href="/paths/{p["slug"]}" class="v-thread v-reveal is-in"><span class="v-thread-b">'
            f'<span class="v-path-k">{e(p["card_label"])}</span><span class="v-thread-t">{e(p["title"])}</span>'
            f'<span class="v-path-d">{e(p["description"])}</span></span>'
            f'<span class="v-thread-strip" aria-hidden="true">{"".join(strip)}</span></a>')
    n_cmp = len(list((SITE / "compare").glob("*-*.html")))
    body = (
        '\n    <div class="v-wrap">\n      <div class="v-pagehead">\n'
        '        <div class="v-eyebrow"><span class="v-num">IV</span>Reading Paths</div>\n'
        '        <h1 class="v-h1">Start with <em>a question</em></h1>\n'
        '        <p class="v-lede">Each path is a short guided sequence through the library that answers one question. Every step opens a real section of an '
        'ancient document: the photograph, the original language and the English, so you can check each claim as you read.</p>\n'
        '      </div>\n'
        '      <div class="v-threads">\n' + "\n".join(cards) + '\n      </div>\n'
        f'      <p class="v-small" style="margin:2.4rem 0 5rem">Comparing one passage across manuscripts? <a href="/compare/">Compare {n_cmp} Bible chapters verse by verse</a>, oldest manuscript first.</p>\n'
        '    </div>')
    page_idx = build_atlas.vault_page("Reading Paths | Theosis Library",
                                      "Guided sequences through the Theosis Library: Atlantis, Hyperborea, the Flood, creation, the earliest civilizations and more, "
                                      "each step a real passage shown on its original document.", "/paths/", body, active="paths")
    (SITE / "paths" / "index.html").write_text(page_idx, encoding="utf-8")
    for x in errors:
        print("FAIL", x)
    print(f"paths: {len(cfg['paths'])} built, {len(errors)} errors")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
