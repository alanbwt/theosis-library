#!/usr/bin/env python3
"""
build_library.py — the library as shelves of collections.

Writes:
  site/library/index.html          shelves (oldest civilisations first), each collection a card
  site/collections/<key>.html      one page per collection, entries in reading order
  site/assets/thumbs/<hash>.jpg    small thumbnails for collection and entry cards

Run after integrate_collections.py and build_reading_order.py.
"""
import hashlib
import html
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from collections_lib import ROOT, SHELF_NOTES, SHELVES, all_collections, load_all  # noqa: E402

SITE = ROOT / "site"
SCANS = SITE / "assets" / "scans"
THUMBS = SITE / "assets" / "thumbs"
PUB = ROOT / "translations" / "published"
READING = SITE / "data" / "reading-order.json"
CARD_THUMB_LIMIT = 80  # collections with more entries get a compact list instead of thumbnail cards

e = html.escape


def thumb(scan_rel, width=420):
    """Make (once) a small JPEG thumbnail of a scan; return its site path or ''."""
    if not scan_rel:
        return ""
    src = SCANS / scan_rel
    if not src.exists():
        return ""
    h = hashlib.sha1(f"{scan_rel}:{width}".encode()).hexdigest()[:16]
    out = THUMBS / f"{h}.jpg"
    if not out.exists():
        THUMBS.mkdir(parents=True, exist_ok=True)
        try:
            with Image.open(src) as im:
                im = im.convert("RGB")
                im.thumbnail((width, int(width * 1.5)))
                im.save(out, quality=80, optimize=True)
        except Exception:
            return ""
    return f"/assets/thumbs/{out.name}"


def thumb_webp(jpg_path):
    """A WebP twin of a thumbnail made by thumb() (same pixels, about a third lighter); returns its site path, or ''
    if it cannot be made. Only pages that ask get one: the site has a file-count ceiling (Cloudflare Pages, 20,000)."""
    if not jpg_path:
        return ""
    src = SITE / jpg_path.lstrip("/")
    out = src.with_suffix(".webp")
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        try:
            with Image.open(src) as im:
                im.convert("RGB").save(out, "WEBP", quality=74, method=6)
        except Exception:
            return ""
    return jpg_path[:-4] + ".webp"


def head(title, desc, canonical):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <link rel="canonical" href="https://theosislibrary.com{canonical}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="https://theosislibrary.com{canonical}">
  <meta property="og:site_name" content="Theosis Library">
  <link rel="stylesheet" href="/css/style.css">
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
"""


FOOT = """
  <footer class="site-footer">
    <div class="container" style="text-align:center;">
      <img src="/assets/hyperborean-press-logo.webp" alt="Hyperborean Press" style="width:60px;height:auto;opacity:0.4;margin-bottom:0.5rem;">
      <p>&copy; Hyperborean Press 2026</p>
      <p class="ng-credit">Built by <a href="https://noblegrowth.co" rel="author">Noble Growth</a></p>
    </div>
  </footer>
"""


def fmt_year(y):
    if y is None:
        return ""
    return f"{-y} BCE" if y < 0 else f"{y} AD"


def section_count(tid):
    p = PUB / f"{tid}.json"
    if not p.exists():
        return 0
    try:
        return len(json.loads(p.read_text(encoding="utf-8")).get("translation", []))
    except Exception:
        return 0


def first_scan(row):
    pages = (row.get("scans") or {}).get("pages") or []
    return pages[0]["file"] if pages else ""


def era_of(year, eras):
    for er in eras:
        if er["from"] <= year < er["to"]:
            return er["label"]
    return eras[-1]["label"]


LIB_SCRIPT = """
  <script type="module" src="/js/search.js"></script>
  <script>
  (function () {
    var cards = [].slice.call(document.querySelectorAll('.shelf-v .vcard'));
    var shelves = [].slice.call(document.querySelectorAll('.shelf-v'));
    var chips = [].slice.call(document.querySelectorAll('.chip[data-f]'));
    var status = document.getElementById('lib-status');
    var input = document.getElementById('search-input');
    var sel = { region: [], medium: [], lang: [], era: [] };
    var params = new URLSearchParams(location.search);
    Object.keys(sel).forEach(function (k) { var v = params.get(k); if (v) sel[k] = v.split(','); });
    function apply(push) {
      var q = (input.value || '').trim().toLowerCase();
      var terms = q ? q.split(/\\s+/) : [];
      var n = 0, facet = Object.keys(sel).some(function (k) { return sel[k].length; });
      cards.forEach(function (c) {
        var ok = Object.keys(sel).every(function (k) { return !sel[k].length || sel[k].indexOf(c.getAttribute('data-' + k)) !== -1; });
        if (ok && terms.length && facet) { var s = c.getAttribute('data-search'); ok = terms.every(function (t) { return s.indexOf(t) !== -1; }); }
        c.hidden = !ok; if (ok) n++;
      });
      shelves.forEach(function (s) { s.hidden = !s.querySelector('.vcard:not([hidden])'); });
      chips.forEach(function (b) { b.setAttribute('aria-pressed', sel[b.dataset.f].indexOf(b.dataset.v) !== -1 ? 'true' : 'false'); });
      status.innerHTML = facet ? ('Showing ' + n + ' of ' + cards.length + ' collections <button type="button" id="lib-clear">Clear filters</button>') : '';
      if (push) {
        var p = new URLSearchParams();
        Object.keys(sel).forEach(function (k) { if (sel[k].length) p.set(k, sel[k].join(',')); });
        if (input.value.trim()) p.set('q', input.value.trim());
        history.replaceState(null, '', location.pathname + (p.toString() ? '?' + p.toString() : '') + location.hash);
      }
    }
    document.addEventListener('click', function (ev) {
      var b = ev.target.closest('.chip[data-f]');
      if (b) {
        var list = sel[b.dataset.f], i = list.indexOf(b.dataset.v);
        if (i === -1) list.push(b.dataset.v); else list.splice(i, 1);
        apply(true); return;
      }
      if (ev.target.id === 'lib-clear') { Object.keys(sel).forEach(function (k) { sel[k] = []; }); apply(true); }
    });
    var t; input.addEventListener('input', function () { clearTimeout(t); t = setTimeout(function () { apply(true); }, 250); });
    var q = params.get('q');
    if (q) { input.value = q; setTimeout(function () { input.dispatchEvent(new Event('input')); }, 0); }
    apply(false);
  })();
  </script>"""


def build():
    import build_atlas
    from catalog_meta import mid
    d = build_atlas.load()
    eras = d["eras"]
    R = d["region_map"]
    media = {m["key"]: m for m in d["media"]}
    colls = d["colls"]
    total_entries = sum(c["entries"] for c in colls)
    total_sections = sum(c["sections"] for c in colls)

    # ---------------- collection pages ----------------
    out_dir = SITE / "collections"
    out_dir.mkdir(parents=True, exist_ok=True)
    W, H = build_atlas.atlas_geo.WIDTH, build_atlas.atlas_geo.HEIGHT
    LZ = 2.4  # locator zoom
    for c in colls:
        rows = c["rows"]
        r = R[c["region"]]
        if len(rows) <= CARD_THUMB_LIMIT:
            items = []
            for row in rows:
                t = thumb(first_scan(row))
                img = f'<div class="vcard-img"><img src="{t}" alt="{e(row["title"])}: photograph of the document" loading="lazy"></div>' if t else ""
                n = section_count(row["id"])
                items.append(f'<a href="/library/{row["slug"]}" class="vcard" style="--c:{r["color"]}">{img}'
                             f'<div class="vcard-b"><div class="vcard-t">{e(row["title"])}</div>'
                             f'<div class="vcard-m">{e(row.get("date_approx", ""))}</div>'
                             f'<div class="vcard-n">{n} {"passage" if n == 1 else "passages"}</div></div></a>')
            body = '<div class="vgrid">\n' + "\n".join(items) + "\n</div>"
        else:
            body = '<ol class="coll-list-v">\n' + "\n".join(f'<li><a href="/library/{row["slug"]}">{e(row["title"])}</a></li>' for row in rows) + "\n</ol>"
        src_bits = []
        for label, k in (("Origin", "author_name"), ("Original text", "critical_edition"), ("English", "translator_name")):
            if c.get(k):
                src_bits.append(f"<li><strong>{label}</strong>{e(c[k])}</li>")
        bx = W * LZ / 2 - c["x"] * LZ
        by = H * LZ / 2 - c["y"] * LZ
        shelf_anchor = c["group"].lower().replace(" & ", "-").replace(" ", "-")
        n_rows = len(rows)
        start_btn = (f'<a class="v-btn v-btn--gold" href="/library/{rows[0]["slug"]}">Start reading <span class="arr">&rarr;</span></a>' if rows else "")
        holdings = (f"{n_rows:,} {'text' if n_rows == 1 else 'texts'} · {c['sections']:,} {'passage' if c['sections'] == 1 else 'passages'}, "
                    "each with its photograph, original text and English")
        src_html = ('<ul class="coll-src">' + "".join(src_bits) + "</ul>") if src_bits else ""
        locator = (f'<div class="coll-locator" style="background-image:url(/assets/atlas/map.svg);background-size:{W * LZ:.0f}px {H * LZ:.0f}px;'
                   f'background-position:calc(50% + {bx:.0f}px) calc(50% + {by:.0f}px);--c:{r["color"]}">'
                   f'<i style="left:50%;top:50%"></i><span>{e(c["place_name"])}</span>'
                   f'<a href="/atlas/#place-{c["place"]}" aria-label="Open {e(c["place_name"])} on the atlas"></a></div>')
        page_body = (
            '\n    <div class="v-wrap">\n      <div class="coll-hero">\n        <div>\n'
            f'          <nav class="v-crumb" aria-label="Breadcrumb"><a href="/library/">Library</a><span>›</span><a href="/library/#{e(shelf_anchor)}">{e(c["group"])}</a></nav>\n'
            f'          <div class="v-eyebrow" style="color:{r["color"]}">{e(r["label"])} · {e(c["place_name"])}</div>\n'
            f'          <h1 class="v-h1">{e(c["label"])}</h1>\n'
            f'          <p class="v-lede" style="margin-top:1rem">{e(c["desc"])}</p>\n'
            '          <dl class="coll-facts">\n'
            f'            <dt>Written</dt><dd>{e(c["dates"])}</dd>\n'
            f'            <dt>Place</dt><dd>{e(c["place_name"])}: {e(c["note"])}</dd>\n'
            f'            <dt>Material</dt><dd>{e(media[c["medium"]]["label"])}</dd>\n'
            f'            <dt>Language</dt><dd>{e(c["lang"])}</dd>\n'
            f'            <dt>Holdings</dt><dd>{holdings}</dd>\n'
            '          </dl>\n'
            f'          {src_html}\n'
            f'          <p class="coll-actions">{start_btn}<a class="v-btn" href="/atlas/#place-{c["place"]}">On the map</a><a class="v-btn" href="/timeline/">On the timeline</a></p>\n'
            '        </div>\n        <aside>\n'
            f'          <div class="coll-cover">{build_atlas.cover_img(c["cover"], "(max-width: 900px) 92vw, 360px", build_atlas.cover_alt(c["label"]), ' width="400" height="500"')}</div>\n'
            f'          {locator}\n'
            '        </aside>\n      </div>\n'
            '      <section style="padding-bottom:4rem">\n'
            f'        <div class="shelf-v-h"><h2>{"Texts in this collection" if n_rows > 1 else "The text"}</h2><p>In reading order</p></div>\n'
            f'        {body}\n'
            '      </section>\n    </div>')
        page = build_atlas.vault_page(f"{c['label']} | Theosis Library", c.get("desc") or c["label"], f"/collections/{c['key']}",
                                      page_body, active="library", og_image=c["cover"])
        (out_dir / f"{c['key']}.html").write_text(page, encoding="utf-8")

    # ---------------- library index ----------------
    present_eras = [er["label"] for er in eras if any(era_of(mid(c["composed"]), eras) == er["label"] for c in colls)]
    langs = sorted({c["lang"] for c in colls})

    def chips(kind, items):
        return "".join(f'<button type="button" class="chip" data-f="{kind}" data-v="{e(v)}" aria-pressed="false"{st}>{dot}{e(label)}<span>{n}</span></button>'
                       for v, label, n, dot, st in items)
    region_items = [(r["key"], r["label"], r["n_coll"], "<i></i>", f' style="--c:{r["color"]}"') for r in d["regions"]]
    medium_items = [(m["key"], m["label"], m["n_coll"], "", "") for m in d["media"] if m["n_coll"]]
    lang_items = [(L, L, sum(1 for c in colls if c["lang"] == L), "", "") for L in langs]
    era_items = [(er, er, sum(1 for c in colls if era_of(mid(c["composed"]), eras) == er), "", "") for er in present_eras]

    shelves_html = []
    n_cards = 0
    for shelf in SHELVES + sorted({c["group"] for c in colls} - set(SHELVES)):
        cs = sorted([c for c in colls if c["group"] == shelf], key=lambda c: (mid(c["composed"]), c["label"]))
        if not cs:
            continue
        cards = []
        for c in cs:
            r = R[c["region"]]
            era = era_of(mid(c["composed"]), eras)
            search = " ".join([c["label"], c.get("desc", ""), c["place_name"], r["label"], c["lang"], media[c["medium"]]["label"], shelf]).lower()
            n_e, n_s = c["entries"], c["sections"]
            lazy = ' loading="lazy"' if n_cards >= 4 else ""   # the first row is on the first screen
            n_cards += 1
            cards.append(
                f'<a href="{c["url"]}" class="vcard" style="--c:{r["color"]}" data-region="{c["region"]}" data-medium="{c["medium"]}" '
                f'data-lang="{e(c["lang"])}" data-era="{e(era)}" data-search="{e(search)}">'
                f'<div class="vcard-img">{build_atlas.cover_img(c["cover"], "(max-width: 760px) 46vw, 260px", build_atlas.cover_alt(c["label"]), lazy + ' width="400" height="500"')}<span class="vcard-tag">{e(media[c["medium"]]["label"])}</span></div>'
                f'<div class="vcard-b"><div class="vcard-t">{e(c["label"])}</div>'
                f'<div class="vcard-m">{e(("W" + c["both_label"][1:]) if c["both_label"].startswith("written") else c["both_label"])}<br>{e(c["place_name"])} · {e(c["lang"])}</div>'
                f'<div class="vcard-d">{e(c.get("desc", ""))}</div>'
                f'<div class="vcard-n">{n_e:,} {"text" if n_e == 1 else "texts"} · {n_s:,} {"passage" if n_s == 1 else "passages"}</div></div></a>')
        anchor = shelf.lower().replace(" & ", "-").replace(" ", "-")
        shelves_html.append(
            f'\n      <section class="shelf-v" id="{anchor}">\n'
            f'        <div class="shelf-v-h"><h2>{e(shelf)}</h2><p>{e(SHELF_NOTES.get(shelf, ""))}</p></div>\n'
            '        <div class="vgrid">\n' + "\n".join(cards) + '\n        </div>\n      </section>')
    jump = "".join(f'<a href="#{s.lower().replace(" & ", "-").replace(" ", "-")}">{e(s)}</a>'
                   for s in SHELVES if any(c["group"] == s for c in colls))
    body = (
        '\n    <div class="v-wrap">\n      <div class="v-pagehead" style="padding-bottom:1rem">\n'
        '        <div class="v-eyebrow"><span class="v-num">III</span>The Library</div>\n'
        '        <h1 class="v-h1">Every collection, <em>shelf by shelf</em></h1>\n'
        f'        <p class="v-lede">{len(colls)} collections and {total_entries:,} texts, oldest civilisations first. Every one of the {total_sections:,} passages shows the original document, the original language and an English translation.</p>\n'
        '        <nav class="v-tabs" aria-label="Ways to explore"><a href="/library/" aria-current="page">Shelves</a><a href="/atlas/">Atlas</a><a href="/timeline/">Timeline</a>'
        '<a href="/compare/">Compare manuscripts</a><a href="/paths/">Reading paths</a><a href="/quotes/">Passages</a></nav>\n'
        '      </div>\n      <div class="lib-tools">\n'
        '        <div class="lib-search search-container" id="search"><input type="search" class="search-input" id="search-input" '
        'placeholder="Search every passage, in English or the original: words, names, books, chapters" aria-label="Search every passage">'
        '<div class="search-results-info" id="search-results-info"></div></div>\n'
        '        <div id="search-results"></div>\n'
        '        <div class="lib-facets">\n'
        f'          <div class="lib-facet"><span class="lib-facet-k">Land</span>{chips("region", region_items)}</div>\n'
        f'          <div class="lib-facet"><span class="lib-facet-k">Material</span>{chips("medium", medium_items)}</div>\n'
        f'          <div class="lib-facet"><span class="lib-facet-k">Language</span>{chips("lang", lang_items)}</div>\n'
        f'          <div class="lib-facet"><span class="lib-facet-k">Age</span>{chips("era", era_items)}</div>\n'
        '        </div>\n        <div class="lib-status" id="lib-status" aria-live="polite"></div>\n      </div>\n'
        f'      <p class="lib-jump">{jump}</p>\n'
        + "".join(shelves_html) + '\n      <div style="height:4rem"></div>\n    </div>')
    page = build_atlas.vault_page("Library | Theosis Library",
                                  f"Every collection in the Theosis Library: {len(colls)} collections and {total_entries:,} ancient texts, by land, material, language and age. "
                                  "Each passage pairs a photograph of the original document with the original-language text and an English translation.",
                                  "/library/", body, active="library", scripts=LIB_SCRIPT, og_image="/assets/og-home.jpg")
    (SITE / "library" / "index.html").write_text(page, encoding="utf-8")
    print(f"library: {len(colls)} collections, {total_entries} entries; {len(list(out_dir.glob('*.html')))} collection pages")
    return colls


if __name__ == "__main__":
    build()
