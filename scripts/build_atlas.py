#!/usr/bin/env python3
"""
build_atlas.py — the Atlas and the Timeline, and the data they share.

Reads  data/atlas.json (curated place, region, dates, material per collection) and the catalog.
Writes site/data/atlas.json            client data for site/js/atlas.js and site/js/timeline.js
       site/assets/covers/<key>.jpg     400x500 cover of each collection's document (and <key>-s.jpg, 200x250)
       site/assets/atlas/map.svg        the map as a stand-alone image (collection-page locators)
       site/atlas/index.html, site/timeline/index.html

Other builders import vault_page(), atlas_markup(), timeline_markup() and load() from here.
"""
import hashlib
import html
import json
import sys
from pathlib import Path

from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import atlas_geo  # noqa: E402
import fetch_fonts  # noqa: E402
import site_chrome  # noqa: E402
from catalog_meta import first_scan, lang_of, mid, section_count, span_label  # noqa: E402
from collections_lib import ROOT, all_collections, load_all  # noqa: E402

SITE = ROOT / "site"
SCANS = SITE / "assets" / "scans"
COVERS = SITE / "assets" / "covers"
ATLAS_DATA = ROOT / "data" / "atlas.json"
LOCK = ROOT / "data" / "covers.lock.json"
e = html.escape

EXACT_COPY = {"leningrad", "bhagavad-gita", "vendidad", "didache", "sanchuniathon", "plato-dialogues", "rosetta-stone",
              "code-of-hammurabi", "mesha-stele", "pyramid-texts-unas"}
EXACT_COMPOSED = {"rosetta-stone"}

# The four families are served from the site itself (scripts/fetch_fonts.py): no render-blocking request to another
# origin. The two faces every first screen uses (headlines, the wordmark and labels) are preloaded.
_FACES = fetch_fonts.local_css("fonts", fetch_fonts.MAIN_URL)
_PRELOAD = [h for f, st, w, h in _FACES if h.endswith(("cormorant-garamond-normal-latin.woff2", "im-fell-english-sc-normal-latin.woff2"))]
FONTS = "".join(fetch_fonts.preload(h) for h in dict.fromkeys(_PRELOAD)) + '<link rel="stylesheet" href="/css/fonts.css">'


# ---------------------------------------------------------------- page shell

def vault_page(title, desc, canonical, body, active=None, scripts="", og_image="", extra_head=""):
    if "verify.js" not in scripts:    # one tap on any document opens its photograph, original and English (Matt 12/6)
        scripts = '\n  <script src="/js/verify.js" defer></script>' + scripts
    if "columns.js" not in scripts:   # the Corinthian columns stand on every vault page (Matt 12/6)
        scripts += '\n  <script src="/js/glyph-engine.js" defer></script>\n  <script src="/js/columns.js" defer></script>'
    og = f'\n  <meta property="og:image" content="https://theosislibrary.com{og_image}">\n  <meta name="twitter:image" content="https://theosislibrary.com{og_image}">' if og_image else ""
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
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://theosislibrary.com{canonical}">
  <meta property="og:site_name" content="Theosis Library">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(desc)}">{og}
  <meta name="theme-color" content="#0b0907">
  {FONTS}
  <link rel="stylesheet" href="/css/style.css">
  <link rel="stylesheet" href="/css/vault.css">{extra_head}
<meta name="generator" content="Noble Growth (https://noblegrowth.co)">
<link rel="author" href="https://noblegrowth.co/">
<link rel="author" type="text/plain" href="/humans.txt">
</head>
<body class="vault">

  {site_chrome.header(active)}

  <main id="main">
{body}
  </main>

  {site_chrome.footer()}
{scripts}
</body>
</html>
"""


# ---------------------------------------------------------------- covers

def webp_covers():
    """Beside every cover JPEG, WebP copies at 400, 200 and 100 px wide (<key>.webp, <key>-s.webp, <key>-t.webp)
    for cover_img()'s srcset. Written once; written again only when the JPEG is newer."""
    n = 0
    for big in sorted(COVERS.glob("*.jpg")):
        if big.stem.endswith("-s"):
            continue
        targets = [(COVERS / f"{big.stem}.webp", None), (COVERS / f"{big.stem}-s.webp", (200, 250)), (COVERS / f"{big.stem}-t.webp", (100, 125))]
        if all(t.exists() and t.stat().st_mtime >= big.stat().st_mtime for t, _ in targets):
            continue
        with Image.open(big) as im:
            im = im.convert("RGB")
            for out, size in targets:
                (im if size is None else im.resize(size, Image.LANCZOS)).save(out, "WEBP", quality=72, method=6)   # q72 is visually level with the q80 JPEG, about 30% lighter
        n += 1
    return n


def cover_img(src, sizes, alt="", attrs=""):
    """An <img> for a collection cover. The JPEG stays as src (any browser); srcset offers WebP at three widths and
    `sizes` says how wide the slot is, so a phone fetches a few KB for a thumbnail instead of the 200 px JPEG."""
    if not src.startswith("/assets/covers/") or not src.endswith(".jpg"):
        return f'<img src="{src}" alt="{e(alt)}"{attrs}>'
    base = src[:-6] if src.endswith("-s.jpg") else src[:-4]
    return (f'<img src="{src}" srcset="{base}-t.webp 100w, {base}-s.webp 200w, {base}.webp 400w" sizes="{sizes}" '
            f'alt="{e(alt)}"{attrs}>')


def cover_alt(label):
    return f"{label}: photograph of the document"


def _lock():
    try:
        return json.loads(LOCK.read_text())
    except Exception:
        return {}


def make_cover(src_rel, name, fit="cover", focus=(0.5, 0.5), lock=None):
    """Write covers/<name>.jpg (400x500) and covers/<name>-s.jpg (200x250); return their site paths."""
    src = SCANS / src_rel
    big, small = COVERS / f"{name}.jpg", COVERS / f"{name}-s.jpg"
    sig = hashlib.sha1(json.dumps([src_rel, fit, list(focus), 3]).encode()).hexdigest()[:12]
    if lock is not None and lock.get(name) == sig and big.exists() and small.exists():
        return f"/assets/covers/{big.name}", f"/assets/covers/{small.name}"
    if not src.exists():
        return "", ""
    COVERS.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        for out, (W, H) in ((big, (400, 500)), (small, (200, 250))):
            if fit == "contain":
                w, h = im.size
                px = [im.getpixel((x, y)) for x, y in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3))]
                bg = tuple(sorted(p[i] for p in px)[1] for i in range(3))
                canvas = Image.new("RGB", (W, H), bg)
                t = im.copy()
                t.thumbnail((int(W * 0.94), int(H * 0.94)), Image.LANCZOS)
                canvas.paste(t, ((W - t.width) // 2, (H - t.height) // 2))
                res = canvas
            else:
                res = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=focus)
            res.save(out, "JPEG", quality=80, optimize=True, progressive=True)
    if lock is not None:
        lock[name] = sig
    return f"/assets/covers/{big.name}", f"/assets/covers/{small.name}"


# ---------------------------------------------------------------- data

def load():
    """Everything the atlas, timeline and home page need, as one dict."""
    cfg = json.loads(ATLAS_DATA.read_text(encoding="utf-8"))
    texts = json.loads((ROOT / "data" / "texts.json").read_text(encoding="utf-8"))["texts"]
    reading_p = SITE / "data" / "reading-order.json"
    reading = json.loads(reading_p.read_text(encoding="utf-8")) if reading_p.exists() else {}
    reg = load_all()
    colls = all_collections(texts)
    for c in colls:
        if c["key"] not in reg:
            c["rows"].sort(key=lambda r: (reading.get(r["id"], {}).get("position", 10 ** 6), r["id"]))
    regions = {r["key"]: r for r in cfg["regions"]}
    lock = _lock()
    out = []
    for c in colls:
        a = cfg["collections"].get(c["key"])
        if not a:
            raise SystemExit(f"data/atlas.json has no entry for collection {c['key']}")
        place = cfg["places"][a["place"]]
        x, y = atlas_geo.project(place["lat"], place["lon"])
        cover_src = a.get("cover") or first_scan(c["rows"][0])
        cv, cvs = make_cover(cover_src, c["key"], a.get("fit", "cover"), tuple(a.get("focus", (0.5, 0.5))), lock)
        n_sec = sum(section_count(r["id"]) for r in c["rows"])
        dates = c.get("dates") or (c["rows"][0].get("date_approx", "") if c["rows"] else "")
        out.append({
            "key": c["key"], "label": c["label"], "group": c["group"], "region": a["region"], "place": a["place"],
            "place_name": place["name"], "x": round(x, 1), "y": round(y, 1), "note": a["note"], "dates": dates,
            "composed": a["composed"], "copy": a["copy"], "medium": a["medium"], "lang": lang_of(c),
            "entries": len(c["rows"]), "sections": n_sec, "cover": cv, "cover_s": cvs,
            "url": f"/collections/{c['key']}", "first": f"/library/{c['rows'][0]['slug']}" if c["rows"] else "",
            "desc": c.get("description", ""), "composed_label": span_label(*a["composed"], exact=c["key"] in EXACT_COMPOSED),
            "copy_label": span_label(*a["copy"], exact=c["key"] in EXACT_COPY),
            "both_label": (span_label(*a["composed"], exact=c["key"] in EXACT_COMPOSED) if a["composed"] == a["copy"] else
                           f'written {span_label(*a["composed"], exact=c["key"] in EXACT_COMPOSED)}, copy {span_label(*a["copy"], exact=c["key"] in EXACT_COPY)}'),
            "critical_edition": c.get("critical_edition", ""), "translator_name": c.get("translator_name", ""),
            "author_name": c.get("author_name", ""), "rows": c["rows"],
        })
    sites = []
    by_id = {r["id"]: (k, r) for k in cfg.get("sites", {}) for c in out if c["key"] == k for r in c["rows"]}
    for k, lst in cfg.get("sites", {}).items():
        for tid, name, lat, lon in lst:
            if tid not in by_id:
                raise SystemExit(f"atlas site {tid} is not a published entry")
            _, row = by_id[tid]
            x, y = atlas_geo.project(lat, lon)
            cv, cvs = make_cover(first_scan(row), tid.replace("verified-", ""), "cover", (0.5, 0.5), lock)
            sites.append({"coll": k, "id": tid, "name": name, "title": row["title"], "x": round(x, 1), "y": round(y, 1),
                          "url": f"/library/{row['slug']}", "cover_s": cvs})
    LOCK.write_text(json.dumps(lock, indent=1, sort_keys=True))
    webp_covers()
    for r in cfg["regions"]:
        x, y = atlas_geo.project(r["lat"], r["lon"])
        r["x"], r["y"] = round(x, 1), round(y, 1)
        cs = [c for c in out if c["region"] == r["key"]]
        r["n_coll"], r["n_entries"], r["n_sections"] = len(cs), sum(c["entries"] for c in cs), sum(c["sections"] for c in cs)
    for m in cfg["mythic"]:
        x, y = atlas_geo.project(m["lat"], m["lon"])
        m["x"], m["y"] = round(x, 1), round(y, 1)
    places = {}
    for c in out:
        p = places.setdefault(c["place"], {"id": c["place"], "name": c["place_name"], "x": c["x"], "y": c["y"], "region": c["region"], "colls": []})
        p["colls"].append(c["key"])
    media = []
    for m in cfg["media"]:
        cs = [c for c in out if c["medium"] == m["key"]]
        media.append({**m, "n_coll": len(cs), "n_entries": sum(c["entries"] for c in cs)})
    return {"cfg": cfg, "colls": out, "regions": cfg["regions"], "region_map": regions, "places": places, "sites": sites,
            "media": media, "mythic": cfg["mythic"], "eras": cfg["eras"], "events": cfg["events"]}


def client_json(d):
    return {
        "w": atlas_geo.WIDTH, "h": atlas_geo.HEIGHT,
        "regions": [{k: r[k] for k in ("key", "label", "short", "sub", "desc", "color", "x", "y", "n_coll", "n_entries", "n_sections")} for r in d["regions"]],
        "places": list(d["places"].values()),
        "colls": [{"k": c["key"], "t": c["label"], "r": c["region"], "p": c["place"], "pn": c["place_name"], "x": c["x"], "y": c["y"],
                   "note": c["note"], "d": c["dates"], "c": c["composed"], "m": c["copy"], "cl": c["composed_label"], "ml": c["copy_label"], "bl": c["both_label"],
                   "md": c["medium"], "lg": c["lang"], "n": c["entries"], "s": c["sections"], "cv": c["cover_s"], "u": c["url"]}
                  for c in d["colls"]],
        "sites": d["sites"],
        "mythic": [{k: m[k] for k in ("key", "label", "desc", "links", "x", "y")} for m in d["mythic"]],
        "media": [{k: m[k] for k in ("key", "label")} for m in d["media"]],
        "eras": d["eras"], "events": d["events"],
        "seas": [[t, round(atlas_geo.project(la, lo)[0], 1), round(atlas_geo.project(la, lo)[1], 1), round(rot + atlas_geo.local_rot(lo), 1)]
                 for t, la, lo, rot in atlas_geo.SEAS],
    }


# ---------------------------------------------------------------- markup shared with the home page

_SVG_CACHE = {}


def map_svg(svg_id="atlas-map"):
    if svg_id not in _SVG_CACHE:
        _SVG_CACHE[svg_id] = atlas_geo.map_svg(svg_id)
    return _SVG_CACHE[svg_id]


def region_bar_html(d):
    """The row of lands under the map (first paint, no-JS and the legend)."""
    items = []
    for r in d["regions"]:
        cs = sorted([c for c in d["colls"] if c["region"] == r["key"]], key=lambda c: -c["sections"])[:3]
        th = "".join(cover_img(c["cover_s"], "30px", "", ' loading="lazy" width="30" height="38"') for c in cs)
        items.append(f'<button class="atb" type="button" data-region="{r["key"]}" style="--c:{r["color"]}">'
                     f'<span class="atb-th">{th}</span><span class="atb-n"><i></i>{e(r["label"])}</span>'
                     f'<span class="atb-c">{r["n_coll"]} {"collection" if r["n_coll"] == 1 else "collections"} · {r["n_entries"]:,} {"text" if r["n_entries"] == 1 else "texts"}</span></button>')
    return '<div class="atlas-bar" role="group" aria-label="Regions">' + "".join(items) + "</div>"


def atlas_markup(d, mode="home"):
    reset = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8a5 5 0 1 0 1.6-3.7M3 2.5v2.8h2.8" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>'
    zoom_hint = "Scroll or pinch to zoom" if mode == "page" else "Ctrl or &#8984; and scroll, or pinch, to zoom"
    return f'''<div class="atlas{' atlas--page' if mode == 'page' else ''}" data-atlas data-mode="{mode}">
      <div class="atlas-frame"><div class="atlas-stage">
        <div class="atlas-world">{map_svg()}<div class="atlas-pins"></div></div>
        <div class="atlas-lamp"></div>
        <div class="atlas-cart"><b>The Ancient World</b><span>Each pin marks where a text was written or found, or the land it records</span></div>
        <div class="atlas-legend">Drag to move. {zoom_hint}.</div>
        <div class="atlas-ctrl"><button type="button" data-z="in" aria-label="Zoom in">+</button><button type="button" data-z="out" aria-label="Zoom out">&minus;</button><button type="button" data-z="reset" aria-label="Show the whole map">{reset}</button></div>
        <div class="atlas-hint">Hold Ctrl or &#8984; and scroll to zoom the map</div>
        <div class="atlas-tip" aria-hidden="true"></div>
      </div>
      <aside class="atlas-panel" aria-label="Documents for the selected place" hidden><button class="atp-close" type="button" aria-label="Close">&times;</button><div class="atlas-panel-in"></div></aside></div>
      {region_bar_html(d)}
    </div>'''


def timeline_markup(d, mode="home"):
    return f'''<div class="tline mode-written" data-timeline data-mode="{mode}">
      <div class="tline-bar">
        <div class="tline-bar-l">
          <div class="seg" role="group" aria-label="Place each document by"><button type="button" data-tm="written" aria-pressed="true">When written</button><button type="button" data-tm="copy" aria-pressed="false">When this copy was made</button></div>
          <p class="tline-note" data-note-written="Each document sits at the date its text was composed. Click any one to verify it: the photograph, the original and the English." data-note-copy="Each document sits at the date this copy was made. The dashed line runs back to when the text was written. Click any one to verify it.">Each document sits at the date its text was composed. Click any one to verify it: the photograph, the original and the English.</p>
        </div>
        <div class="tline-zoom"><button type="button" data-tz="out" aria-label="Zoom out">&minus;</button><button type="button" data-tz="in" aria-label="Zoom in">+</button></div>
      </div>
      <div class="tline-eras" role="group" aria-label="Jump to an age"></div>
      <div class="tline-ov" aria-hidden="true"></div>
      <div class="tline-main"><div class="tline-labels"></div><div class="tline-scroll" role="region" tabindex="0" aria-label="Timeline of every collection, scroll sideways"><div class="tline-canvas"></div></div></div>
      <div class="tl-tip" aria-hidden="true"></div>
    </div>'''


# ---------------------------------------------------------------- pages

def gazetteer_html(d):
    blocks = []
    for r in d["regions"]:
        cs = [c for c in d["colls"] if c["region"] == r["key"]]
        by_place = {}
        for c in sorted(cs, key=lambda c: mid(c["composed"])):
            by_place.setdefault(c["place_name"], []).append(c)
        parts = []
        for pname, lst in sorted(by_place.items(), key=lambda kv: mid(kv[1][0]["composed"])):
            lis = "".join(f'<li><a href="{c["url"]}">{e(c["label"])}</a> <span>{e(c["both_label"])}</span></li>' for c in lst)
            pid = lst[0]["place"]
            parts.append(f'<p class="v-gaz-p" id="place-{pid}">{e(pname)}</p><ul>{lis}</ul>')
        blocks.append(f'<div class="v-gaz-r" id="{r["key"]}" style="--c:{r["color"]}"><h3><i></i>{e(r["label"])}</h3><p>{e(r["sub"])} · {r["n_coll"]} {"collection" if r["n_coll"] == 1 else "collections"}, {r["n_entries"]:,} texts</p>{"".join(parts)}</div>')
    return '<div class="v-gaz">' + "".join(blocks) + "</div>"


def chronicle_html(d):
    out = []
    regions = d["region_map"]
    for era in d["eras"]:
        cs = [c for c in d["colls"] if era["from"] <= mid(c["composed"]) < era["to"]]
        if not cs:
            continue
        cs.sort(key=lambda c: (mid(c["composed"]), c["label"]))
        items = "".join(
            f'''<a class="v-chron-item" href="{c['url']}" style="--c:{regions[c['region']]['color']}">{cover_img(c['cover_s'], "50px", cover_alt(c['label']), ' loading="lazy" width="50" height="62"')}
            <span><span class="v-chron-t">{e(c['label'])}</span><span class="v-chron-m">{e(c['composed_label'])} · {e(c['place_name'])} · {e(c['lang'])}</span>
            <span class="v-chron-m">This copy: {e(c['copy_label'])}</span></span></a>''' for c in cs)
        span = f"{abs(era['from'])} {'BCE' if era['from'] < 0 else 'AD'} to {abs(era['to'])} {'BCE' if era['to'] <= 0 else 'AD'}"
        out.append(f'<section class="v-chron-era"><h3>{e(era["label"])}<small>{span} · {len(cs)} collections</small></h3><div class="v-chron-list">{items}</div></section>')
    return '<div class="v-chron">' + "".join(out) + "</div>"


def write_map_file():
    """The map as a stand-alone SVG image with its own styles (for small locator maps)."""
    css = (SITE / "css" / "vault.css").read_text(encoding="utf-8")
    import re
    rules = "\n".join(m.group(0) for m in re.finditer(r"\.am-[^{]+\{[^}]*\}", css))
    rules = rules.replace("var(--v-ital)", "Georgia, serif").replace("var(--v-text)", "Georgia, serif").replace("var(--v-caps)", "Georgia, serif")
    rules = rules.replace("url(#atlas-map-land)", "url(#atlas-file-land)")
    svg = atlas_geo.map_svg("atlas-file")
    svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1).replace("<defs>", f"<style>{rules}</style><defs>", 1)
    out = SITE / "assets" / "atlas" / "map.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8")


def build():
    d = load()
    (SITE / "data").mkdir(exist_ok=True)
    (SITE / "data" / "atlas.json").write_text(json.dumps(client_json(d), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    write_map_file()
    n_c, n_e = len(d["colls"]), sum(c["entries"] for c in d["colls"])
    scripts = '\n  <script src="/js/atlas.js" defer></script>'
    atlas_body = f'''
    <div class="v-wrap"><div class="v-pagehead">
      <div class="v-eyebrow"><span class="v-num">I</span>The Atlas</div>
      <h1 class="v-h1">Where the words <em>were written</em></h1>
      <p class="v-lede">{n_c} collections and {n_e:,} texts from {len(d["regions"])} lands of the ancient world. Choose a land or a pin to see its documents: tablets from the cities of Sumer, papyri from the sands of Egypt, scrolls from the caves of Qumran, edicts on the rocks of India and silk from a tomb in China.</p>
    </div></div>
    {atlas_markup(d, "page")}
    <div class="v-wrap"><section class="v-section">
      <div class="v-eyebrow">Gazetteer</div>
      <h2 class="v-h2">Every land and place</h2>
      <p class="v-lede" style="margin-bottom:2.4rem">The same holdings as the map, land by land and place by place, oldest first.</p>
      {gazetteer_html(d)}
    </section></div>'''
    page = vault_page("Atlas of Ancient Texts | Theosis Library",
                      f"An interactive map of {n_c} collections of ancient primary sources, from Sumer and Egypt to India, China, Greece and Rome, each with photographs of the original documents.",
                      "/atlas/", atlas_body, active="atlas", scripts=scripts, og_image="/assets/og-home.jpg")
    (SITE / "atlas").mkdir(exist_ok=True)
    (SITE / "atlas" / "index.html").write_text(page, encoding="utf-8")

    tl_body = f'''
    <div class="v-wrap"><div class="v-pagehead">
      <div class="v-eyebrow"><span class="v-num">II</span>The Timeline</div>
      <h1 class="v-h1">Forty-five centuries, <em>oldest first</em></h1>
      <p class="v-lede">Every collection in the library on one line of time, from the first account tablets of Uruk to the Codex Regius. Switch between when each text was written and when the copy you read was made: the gap between the two is the story of how ancient words survived.</p>
    </div></div>
    <div class="v-wrap">{timeline_markup(d, "page")}</div>
    <div class="v-wrap"><section class="v-section">
      <div class="v-eyebrow">Chronicle</div>
      <h2 class="v-h2">Age by age</h2>
      <p class="v-lede" style="margin-bottom:1.4rem">The same collections in order of composition, with the date of the copy shown in the library.</p>
      {chronicle_html(d)}
    </section></div>'''
    page = vault_page("Timeline of Ancient Texts | Theosis Library",
                      f"Every collection of ancient primary sources in the Theosis Library on one timeline, 3200 BCE to 1270 AD, by date of composition and by date of the surviving copy.",
                      "/timeline/", tl_body, active="timeline", scripts='\n  <script src="/js/verify.js" defer></script>\n  <script src="/js/timeline.js" defer></script>',
                      og_image="/assets/og-home.jpg")
    (SITE / "timeline").mkdir(exist_ok=True)
    (SITE / "timeline" / "index.html").write_text(page, encoding="utf-8")
    # 404: shown by Cloudflare Pages for any path that does not exist
    picks = [c for c in d["colls"] if c["key"] in ("enki-and-ninhursag", "daodejing", "1qisaa", "p52", "rosetta-stone", "edda")]
    strip = "".join(f'<a href="{c["url"]}">{cover_img(c["cover_s"], "100px", c["label"], ' width="100" height="125" loading="lazy"')}</a>' for c in picks)
    nf_body = f'''
    <div class="v-wrap v-wrap--narrow" style="text-align:center;padding:6rem 1rem 7rem">
      <div class="v-eyebrow v-eyebrow--c">Page not found</div>
      <h1 class="v-h1">This page is <em>not in the archive</em></h1>
      <p class="v-lede" style="margin:1.2rem auto 0">The address may be mistyped, or the page may have moved. Every text in the library can be reached from the atlas, the timeline or the shelves.</p>
      <p class="coll-actions" style="justify-content:center;margin-top:2rem"><a class="v-btn v-btn--gold" href="/">Home</a><a class="v-btn" href="/atlas/">Atlas</a><a class="v-btn" href="/timeline/">Timeline</a><a class="v-btn" href="/library/">Library</a></p>
      <div class="nf-strip">{strip}</div>
    </div>'''
    nf = vault_page("Page not found | Theosis Library", "This page is not in the Theosis Library.", "/404", nf_body)
    nf = nf.replace('<link rel="canonical" href="https://theosislibrary.com/404">', '<meta name="robots" content="noindex">')
    (SITE / "404.html").write_text(nf, encoding="utf-8")
    print(f"atlas: {n_c} collections, {len(d['places'])} places, {len(d['sites'])} sites; covers in {COVERS.relative_to(ROOT)}")
    return d


if __name__ == "__main__":
    build()
