#!/usr/bin/env python3
"""Import the Great Learning (大學) in Zhu Xi's arrangement, page by page on a bare-text print of the Four Books
dated 1612, with the received Chinese text and James Legge's English.

Witness   National Diet Library, Tokyo, call no. 838-5 (pid 2538647): 國子監校正四書正文, woodblock print,
          colophon 萬曆壬子歲石馬陳弼廷繡梓 (1612). The Great Learning is the first book of the volume:
          frame 4 (left-hand page) to frame 12 (right-hand page). Public domain (PDM in the IIIF manifest).
Chinese   zh.wikisource 四書章句集註/大學章句: the main text between Zhu Xi's commentary blocks.
English   James Legge, The Chinese Classics vol. 1 (2nd ed., Oxford 1893), e-text at nothingistic.org, corrected
          against the 1893 print where the e-text departs from it (EN_FIX).

Mapping   data/sources/great-learning/column-heads.tsv holds what every column of every page opens with, read on
          the photographs: main text, titles (T:), the indented columns of Zhu Xi's remarks (N:), blank columns
          (B:) and repeated columns (D:). The importer sets the text out in the print's grid of eighteen cells
          and stops unless every text column opens as recorded. A section is the paragraphs that begin on one
          photograph; it lists the next photograph too when its last paragraph runs over.

This file also holds the page-by-page engine that scripts/import_doctrine_of_the_mean.py reuses.

Usage
  python3 scripts/import_great_learning.py                      # build; download any image not yet present
  python3 scripts/import_great_learning.py --no-download        # build only
  python3 scripts/import_great_learning.py --detect-crops DIR   # re-measure page boxes from 1800 px openings in DIR
"""
import html
import io
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_mencius as M        # shared helpers: text cleaning, page-box measuring

ROOT, PUB, CJK = M.ROOT, M.PUB, M.CJK
COLS, CELLS = M.COLS, M.CELLS
PID, NDL_ITEM, NDL_MANIFEST, UA = M.PID, M.NDL_ITEM, M.NDL_MANIFEST, M.UA
LONG_SIDE, QUALITY = M.LONG_SIDE, M.QUALITY
VERIFIED = "2026-12-24"
esc, cj = M.esc, M.cj

KEY = "great-learning"
SRC = ROOT / "data" / "sources" / KEY


# ---------------------------------------------------------------------------------------------------------
# Engine: sources
# ---------------------------------------------------------------------------------------------------------
def zh_units(path, picks, fixes=()):
    """-> list of units, each a list of punctuated paragraphs (Zhu Xi's 節), from a 章句 page of Wikisource."""
    s = Path(path).read_text(encoding="utf-8")
    for old, new in fixes:
        if s.count(old) != 1:
            sys.exit(f"ZH_FIX: {old!r} occurs {s.count(old)} times in {Path(path).name}")
        s = s.replace(old, new)
    body = s[s.index("}}\n") + 3:]
    paras = [p for p in re.split(r"\n\s*\n", body) if p.strip()]
    units = []
    for i in picks:
        segs = [M.clean_zh(x) for x in M.split_annotate(paras[i])]
        units.append([x for x in segs if CJK.search(x)])
    return units


def legge_units(src, prefix, nums, fixes, drops=(), first_heading=None):
    """-> list of units (in order), each a list of paragraph strings, from the nothingistic.org pages.
    A unit opens at each <h3>: `first_heading` (the classic text) or `Chapter N`."""
    units, want = [], 1
    used = [0] * len(fixes)
    for n in nums:
        s = (src / "legge-nothingistic" / f"{prefix}{n:02d}.html").read_text(encoding="latin-1")
        c = s[s.index('<div id="content">'):s.index('<div id="navigation">')]
        for m in re.finditer(r"<h3[^>]*>(.*?)</h3>|<h4>.*?</h4>|<p[^>]*>(.*?)</p>", c, re.S):
            if m.group(1) is not None:
                h = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip()
                if first_heading and h == first_heading and not units:
                    units.append([])
                    continue
                mm = re.match(r"Chapter\s+([IVXL]+|\d+)\.?(\s*\(cont\.\))?$", h)
                if not mm:
                    sys.exit(f"{prefix}{n:02d}: heading {h!r} not understood")
                no = int(mm.group(1)) if mm.group(1).isdigit() else M.roman(mm.group(1))
                if mm.group(2):                                  # the chapter goes on from the page before
                    if no != want - 1:
                        sys.exit(f"{prefix}{n:02d}: chapter {no} continued where {want - 1} was open")
                    continue
                if no != want:
                    sys.exit(f"{prefix}{n:02d}: chapter {no} where {want} was expected")
                want += 1
                units.append([])
                continue
            if m.group(2) is None:
                continue
            t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", m.group(2)))).strip()
            for d in drops:
                t = t.replace(d, "").strip()
            if not t:
                continue
            for i, (pat, new, _n) in enumerate(fixes):
                t, k = re.subn(pat, new, t)
                used[i] += k
            pars = units[-1]
            mm = re.match(r"(\d+)\.?\s+(?=\S)(.*)$", t, re.S)
            if mm and int(mm.group(1)) == len(pars) + 1:
                pars.append(mm.group(2))
            elif not pars:
                pars.append(t)
            else:
                pars[-1] += "<br>" + t
    for (pat, _new, n), k in zip(fixes, used):
        if k != n:
            sys.exit(f"EN_FIX: {pat!r} applied {k} times, expected {n}")
    return units


def read_rows(path):
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#") or line.startswith("frame\t"):
            continue
        f = line.split("\t")
        rows.append({"page": (int(f[0]), f[1]), "col": int(f[2]), "head": f[3], "print": f[4] if len(f) > 4 else ""})
    return rows


# ---------------------------------------------------------------------------------------------------------
# Engine: the text in the print's grid, checked against the column openings read on the photographs
# ---------------------------------------------------------------------------------------------------------
def lay_out(cfg, units):
    """-> columns in reading order: dict(page, col, kind, cells | text, print); kind = text, T, N, B or D."""
    sim = []
    for ui, pars in enumerate(units):
        cells = [("○", ui, 0)]
        for k, p in enumerate(pars, 1):
            if k > 1:
                cells.append(("節", ui, k))
            cells.extend((ch, ui, k) for ch in CJK.findall(p))
        for u, run in cfg.get("left_out", ()):          # a run of characters the block-cutter left out
            if u == ui:
                s = "".join(c[0] for c in cells)
                if s.count(run) != 1:
                    sys.exit(f"left_out: {run!r} occurs {s.count(run)} times in unit {ui}")
                i = s.index(run)
                del cells[i:i + len(run)]
        for i in range(0, len(cells), CELLS):
            sim.append({"cells": cells[i:i + CELLS], "opens_unit": i == 0})
    cols, k = [], 0
    for r in read_rows(cfg["src"] / "column-heads.tsv"):
        h = r["head"]
        if h[:2] in ("T:", "N:", "B:", "D:"):
            cols.append({"page": r["page"], "col": r["col"], "kind": h[0], "text": h[2:], "print": r["print"]})
            continue
        if k >= len(sim):
            sys.exit(f"frame {r['page'][0]} {r['page'][1]} column {r['col']}: recorded after the text has ended")
        c = sim[k]
        k += 1
        head = "".join(x[0] for x in c["cells"][:5])
        if head != h:
            sys.exit(f"frame {r['page'][0]} {r['page'][1]} column {r['col']}: text gives {head!r}, "
                     f"the photograph was read as {h!r}")
        if cols and cols[-1]["kind"] == "N" and not c["opens_unit"]:
            sys.exit(f"frame {r['page'][0]} {r['page'][1]} column {r['col']}: a remark column stands inside a chapter")
        cols.append({"page": r["page"], "col": r["col"], "kind": "text", "cells": c["cells"], "print": r["print"]})
    if k != len(sim):
        sys.exit(f"{len(sim) - k} text columns have no record in column-heads.tsv")
    seen = {}
    for c in cols:
        seen.setdefault(c["page"], []).append(c["col"])
    for pg, cs in seen.items():
        if cs != list(range(cs[0], cs[0] + len(cs))) or cs[-1] != COLS:
            sys.exit(f"frame {pg[0]} {pg[1]}: columns recorded as {cs}")
    return cols


def side_word(side):
    return "right-hand" if side == "R" else "left-hand"


def shows(c):
    """What a column opens with, as read on the photograph."""
    if c["kind"] == "text":
        return c["print"] or "".join(x[0] for x in c["cells"][:5])
    return c["text"]


# ---------------------------------------------------------------------------------------------------------
# Engine: page images
# ---------------------------------------------------------------------------------------------------------
def fetch_image(dest, frame, box, download=True):
    from PIL import Image
    if dest.exists() and dest.stat().st_size > 10_000:
        return
    if not download:
        sys.exit(f"page image absent: {dest}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    size = f",{LONG_SIDE + 200}" if h >= w else f"{LONG_SIDE + 200},"
    url = f"https://dl.ndl.go.jp/api/iiif/{PID}/R{frame:07d}/{x1},{y1},{w},{h}/{size}/0/default.jpg"
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            data = urllib.request.urlopen(req, timeout=180).read()
            break
        except Exception as e:                          # the library asks clients to slow down now and then
            wait = 20 * (attempt + 1)
            print(f"  frame {frame}: {e}; waiting {wait}s", flush=True)
            time.sleep(wait)
    else:
        sys.exit(f"could not fetch {url}")
    im = Image.open(io.BytesIO(data)).convert("RGB")
    if max(im.size) > LONG_SIDE:
        r = LONG_SIDE / max(im.size)
        im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    im.save(dest, "JPEG", quality=QUALITY, optimize=True)
    print(f"  saved {dest.name} {im.size}", flush=True)
    time.sleep(1.5)


def page_unit(key, crops, page):
    """One photograph = one page, cut from its opening at the fold."""
    f, s = page
    return {"id": f"c{f}{s.lower()}", "pages": [page], "frame": f, "box": crops[f"{f}{s}"]["box"],
            "file": f"{key}/ndl{PID}-{f:03d}{s.lower()}.jpg",
            "label": f"frame {f}, {side_word(s)} page", "caption": f"NDL 838-5, frame {f}, {side_word(s)} page"}


def opening_unit(key, crops, frame):
    """One photograph = a two-page opening (right-hand page read first)."""
    r, l = crops[f"{frame}R"]["box"], crops[f"{frame}L"]["box"]
    return {"id": f"c{frame}", "pages": [(frame, "R"), (frame, "L")], "frame": frame,
            "box": [l[0], min(l[1], r[1]), r[2], max(l[3], r[3])],
            "file": f"{key}/ndl{PID}-{frame:03d}.jpg",
            "label": f"frame {frame} (two-page opening)", "caption": f"NDL 838-5, frame {frame}, both pages"}


# ---------------------------------------------------------------------------------------------------------
# Engine: sections
# ---------------------------------------------------------------------------------------------------------
def build(cfg):
    zh, en = cfg["zh"], cfg["en"]
    if len(zh) != len(en):
        sys.exit(f"{len(zh)} units in the Chinese, {len(en)} in Legge")
    cols = lay_out(cfg, zh)
    pars = []
    for ui, (zp, ep) in enumerate(zip(zh, en)):
        if len(zp) != len(ep):
            sys.exit(f"unit {ui}: {len(zp)} Chinese paragraphs, {len(ep)} in Legge")
        for k, (z, e) in enumerate(zip(zp, ep), 1):
            pars.append({"u": ui, "k": k, "n": len(zp), "zh": z, "en": e})
    for p in pars:
        first = last = None
        for c in cols:
            if c["kind"] != "text":
                continue
            for idx, (chv, ui, k) in enumerate(c["cells"]):
                if ui == p["u"] and k == p["k"] and CJK.fullmatch(chv):
                    if first is None:
                        first = (c["page"], c["col"], idx)
                    last = c["page"]
        if first is None:
            sys.exit(f"paragraph {cfg['lab'](p)}: not found in the layout")
        p["first"], p["last"] = first, last

    marks = M.lost_marks(cols, cfg.get("lost", ()), pars, lambda p: (p["u"], (p["k"],)))

    page_cols = {}
    for c in cols:
        page_cols.setdefault(c["page"], []).append(c)
    units, unit_of = [], {}
    for pg in page_cols:                                # reading order
        u = cfg["unit_for"](pg)
        if u["id"] not in [x["id"] for x in units]:
            units.append(u)
        unit_of[pg] = u["id"]
    order = {u["id"]: i for i, u in enumerate(units)}
    lab, ref = cfg["lab"], cfg["ref"]

    def where(u, c):
        return f"column {c['col']}" if len(u["pages"]) == 1 else f"column {c['col']} of the {side_word(c['page'][1])} page"

    sections, used = [], []
    for u in units:
        mine = [p for p in pars if unit_of[p["first"][0]] == u["id"]]
        if not mine:
            continue
        end = max(order[unit_of[p["last"]]] for p in mine)
        span = units[order[u["id"]]:end + 1]
        for x in span:
            if x not in used:
                used.append(x)
        mypages = [pg for pg in u["pages"] if pg in page_cols]
        note = [f"NDL 838-5 (print of 1612), {u['label']}: {cfg['layout_note']}"]
        bits = []
        for pg in mypages:
            pc = page_cols[pg]
            b = f"column {pc[0]['col']} opens ‹{shows(pc[0])}› and column {pc[-1]['col']} opens ‹{shows(pc[-1])}›"
            bits.append(b if len(u["pages"]) == 1 else f"on the {side_word(pg[1])} page {b}")
        note.append("Checked on the image: " + "; ".join(bits) + ".")
        remarks = False
        for pg in mypages:
            pc = page_cols[pg]
            for c in pc:
                if c["kind"] == "T":
                    note.append(f"{where(u, c).capitalize()} carries the title {c['text']}.")
                if c["kind"] == "D":
                    note.append(f"{where(u, c).capitalize()} repeats the column before it (‹{c['text']}›): the same column "
                                "was cut at the end of one leaf and again at the start of the next.")
            i = 0
            while i < len(pc):
                if pc[i]["kind"] != "N":
                    i += 1
                    continue
                j = i
                while j + 1 < len(pc) and pc[j + 1]["kind"] == "N":
                    j += 1
                side = "" if len(u["pages"]) == 1 else f" of the {side_word(pg[1])} page"
                if i == j:
                    note.append(f"Column {pc[i]['col']}{side} is set lower and carries a remark by Zhu Xi (it opens ‹{pc[i]['text']}›).")
                else:
                    note.append(f"Columns {pc[i]['col']} to {pc[j]['col']}{side} are set lower and carry a remark by Zhu Xi "
                                f"(the first opens ‹{pc[i]['text']}›).")
                remarks = True
                i = j + 1
        if remarks:
            note.append(cfg["remark_note"])
        f = mine[0]["first"]
        fcol = next(c for c in page_cols[f[0]] if c["col"] == f[1])
        if f[2] == 1 and fcol["cells"][0][0] == "○":
            note.append(f"Paragraph {lab(mine[0])} begins at the ring ○ that opens {where(u, fcol)}.")
        elif f[2] == 0:
            note.append(f"Paragraph {lab(mine[0])} begins at the top of {where(u, fcol)}.")
        else:
            mark = fcol["cells"][f[2] - 1][0]
            how = "after the 節 mark" if mark == "節" else ("after the ring ○" if mark == "○" else "part-way down")
            note.append(f"Paragraph {lab(mine[0])} begins {how} in {where(u, fcol)}, which opens ‹{shows(fcol)}›.")
        before = [p for p in pars if order[unit_of[p["first"][0]]] < order[u["id"]] <= order[unit_of[p["last"]]]]
        if before:
            b = before[-1]
            note.append(f"The photograph opens with the end of paragraph {lab(b)}, which is given under "
                        f"{units[order[unit_of[b['first'][0]]]]['label']}.")
        if len(span) > 1:
            lastp = [p for p in mine if unit_of[p["last"]] != u["id"]][-1]
            note.append(f"Paragraph {lab(lastp)} runs on to " + " and ".join(x["label"] for x in span[1:]) + ".")
        va = []
        for pg in mypages:
            for c in page_cols[pg]:
                if c["kind"] == "text" and c["print"]:
                    head = "".join(x[0] for x in c["cells"][:5])
                    va += [f"‹{a}› for ‹{b}› ({where(u, c)})" for a, b in zip(c["print"], head) if a != b and a != "〓"]
        if va:
            note.append("At column openings the print writes " + ", ".join(va) + ".")
        for key, text in cfg.get("observed", {}).items():
            if key == u["id"] or (isinstance(key, tuple) and any((p["u"], p["k"]) == key for p in mine)):
                note.append(text)
        refs = [ref(p) for p in mine]
        sections.append({
            "section": u["id"],
            "original_ref": f"{cfg['ref_name']} {refs[0] if len(refs) == 1 else refs[0] + ' to ' + refs[-1]}; NDL 838-5 {u['label']}",
            "original_text": "".join(f"<p><sup>{lab(p)}</sup>{esc(M.bracketed(p['zh'], marks.get(id(p), ())))}</p>" for p in mine),
            "text": "".join(f"<p><sup>{lab(p)}</sup>{cfg['en_html'](p['en'])}</p>" for p in mine),
            "scan_pages": [x["file"] for x in span],
            "scan_note": " ".join(note),
        })
    for key in cfg.get("observed", {}):
        if isinstance(key, tuple) and not any((p["u"], p["k"]) == key for p in pars):
            sys.exit(f"observed {key}: no such paragraph")
        if isinstance(key, str) and key not in order:
            sys.exit(f"observed {key}: no such photograph")
    return {"sections": sections, "pars": pars, "units": used, "cols": cols}


def en_html(t):
    return "<br>".join(esc(x) for x in t.split("<br>"))


def write_out(cfg, b, entry, collection, download=True):
    if len(b["units"]) > cfg["budget"]:
        sys.exit(f"{len(b['units'])} images, over the budget of {cfg['budget']}")
    for u in b["units"]:
        fetch_image(ROOT / "site" / "assets" / "scans" / u["file"], u["frame"], u["box"], download)
    PUB.mkdir(parents=True, exist_ok=True)
    for old in PUB.glob(f"verified-{cfg['key']}-*.json"):
        if old.name != f"{entry['id']}.json":
            old.unlink()
    (PUB / f"{entry['id']}.json").write_text(json.dumps(entry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ROOT / "data" / "collections" / f"{cfg['key']}.json").write_text(
        json.dumps(collection, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    zc = sum(len(cj(p["zh"])) for p in b["pars"])
    ec = sum(len(re.sub(r"<[^>]+>", "", p["en"])) for p in b["pars"])
    odd = [cfg["lab"](p) for p in b["pars"]
           if len(cj(p["zh"])) >= 12 and not 2.0 <= len(re.sub(r"<[^>]+>", "", p["en"])) / len(cj(p["zh"])) <= 11]
    print(f"{cfg['key']}: units {len(cfg['zh'])}, paragraphs {len(b['pars'])}, sections {len(b['sections'])}, "
          f"images {len(b['units'])}, zh chars {zc}, en chars {ec}, length outliers {odd}")


def crops_for(cfg, args):
    path = cfg["src"] / "page-crops.json"
    frames = sorted({r["page"][0] for r in read_rows(cfg["src"] / "column-heads.tsv")})
    if "--detect-crops" in args:
        M.detect_crops(args[args.index("--detect-crops") + 1], frames, path)
        print(f"page boxes measured for {len(frames)} openings -> {path}")
    (cfg["src"] / "iiif-canvases.tsv").write_text("".join(
        f"{n}\t{n}\thttps://dl.ndl.go.jp/api/iiif/{PID}/R{n:07d}\n" for n in frames))
    return json.loads(path.read_text())


VERIFICATION_SCAN = {
    "scan_source": f"National Diet Library Digital Collections, 國子監校正四書正文 6卷, {NDL_ITEM} (DOI 10.11501/{PID}); "
                   f"IIIF manifest {NDL_MANIFEST}",
    "scan_manuscript": "National Diet Library, Tokyo, call no. 838-5: 國子監校正四書正文 6卷 (cover title 官板文魁四書正文 國子監校正), "
                       "bare text of the Four Books with Zhu Xi's chapter remarks; woodblock print, colophon "
                       "萬曆壬子歲石馬陳弼廷繡梓 (1612); nine columns of eighteen characters to the page",
    "scan_mapping_urls": [NDL_ITEM, NDL_MANIFEST],
    "original_text_license": "Ancient text public domain; Wikisource transcription CC BY-SA 4.0",
    "translation_license": "Public domain (published 1861 and 1893)",
    "translator": "James Legge (1861/1893)",
    "verified_date": VERIFIED,
}

# ---------------------------------------------------------------------------------------------------------
# The Great Learning
# ---------------------------------------------------------------------------------------------------------
# Where the e-text departs from Legge's 1893 print (checked in the scan of the print,
# https://archive.org/details/chineseclassics01legg): (regular expression, print reading, times).
EN_FIX = [
    (r"\bendeavors\b", "endeavours", 1),                                   # comm. 2.4
    (r"people become final\b", "people become filial", 1),                 # comm. 10.1
    (r"with violence, and people followed", "with violence, and the people followed", 1),   # comm. 9.4
    (r"will give the territory", "will give him the territory", 1),        # comm. 10.6
    (r"\bbefall\b", "befal", 1),                                           # comm. 10.23
]

LAYOUT_NOTE = ("nine columns; the main text has eighteen characters to the column, a ring ○ before each chapter and a "
               "small 節 between paragraphs; Zhu Xi's remarks stand in columns set lower; sound glosses in the upper margin.")
REMARK_NOTE = ("Zhu Xi's remarks belong to his edition, not to the old text; they are left out of the Chinese and the "
               "English given here.")

# What was seen on a photograph (key = section id) or in a paragraph (key = (unit, paragraph)).
OBSERVED = {
    "c4l": "The lower outer corner of the leaf is torn away and patched with blank paper: the last three characters of "
           "column 8 (安安而) and the last four of column 9 (有終始知) are lost with it; the 能 above them in column 8 and "
           "the 節 mark at the foot of column 7 are damaged. " + M.LOST_NOTE,
    "c5r": "The lower outer corner of the leaf is torn away: the last two characters of column 1 (下者) and the last "
           "character of column 2 (者) are lost with it; the 家 above it in column 2 and the last character of column 3 "
           "(者) are damaged. " + M.LOST_NOTE,
    "c6l": "The lower outer corner of the leaf is torn away and patched with blank paper: the last six characters of "
           "column 7 (無訟乎無情者) and the last character of column 8 (本) are lost with it, as is most of Zhu Xi's remark "
           "in column 9. " + M.LOST_NOTE,
    "c7r": "The lower outer corner of the leaf is torn away; it takes the ends of two columns of Zhu Xi's remark, not "
           "the main text.",
    "c7l": "The lower outer corner of the leaf is torn away: the last two characters of column 9 (潤屋) are lost with "
           "it, and the 富 above them is damaged. " + M.LOST_NOTE,
    "c11l": "The lower outer corner of the leaf is torn away and patched with blank paper: the last character of "
            "column 6 (人), the last two of column 7 (雖有) and the last character of column 8 (義) are lost with it; "
            "the 小 above the tear in column 6 and the 以 above it in column 8 are damaged. " + M.LOST_NOTE,
}
# The characters named there as lost, bracketed in the Chinese: (page, column, characters).
LOST = [
    ((4, "L"), 8, "安安而"), ((4, "L"), 9, "有終始知"),
    ((5, "R"), 1, "下者"), ((5, "R"), 2, "者"),
    ((6, "L"), 7, "無訟乎無情者"), ((6, "L"), 8, "本"),
    ((7, "L"), 9, "潤屋"),
    ((11, "L"), 6, "人"), ((11, "L"), 7, "雖有"), ((11, "L"), 8, "義"),
]


def lab(p):
    if p["u"] == 0:
        return f"Text {p['k']}"
    return f"{p['u']}" if p["n"] == 1 else f"{p['u']}.{p['k']}"


def ref(p):
    return lab(p) if p["u"] == 0 else f"Commentary {lab(p)}"


def config(args):
    cfg = {"key": KEY, "src": SRC, "budget": 20, "ref_name": "Great Learning", "lab": lab, "ref": ref,
           "layout_note": LAYOUT_NOTE, "remark_note": REMARK_NOTE, "observed": OBSERVED, "en_html": en_html, "lost": LOST}
    cfg["zh"] = zh_units(SRC / "wikisource-zh" / "daxue-zhangju.wiki", range(2, 23, 2))
    cfg["en"] = legge_units(SRC, "learning", range(1, 5), EN_FIX, first_heading="The Text of Confucius")
    crops = crops_for(cfg, args)
    cfg["unit_for"] = lambda pg: page_unit(KEY, crops, pg)
    return cfg


SOURCE_LINE = ("National Diet Library 838-5 (國子監校正四書正文, bare-text print of the Four Books, 1612) + Wikisource "
               "received text (四書章句集註) + James Legge's English (1893)")


def entry_json(cfg, b):
    eid = f"verified-{KEY}-01"
    npar, nchar = len(b["pars"]), sum(len(cj(p["zh"])) for p in b["pars"])
    first, last = b["units"][0], b["units"][-1]
    intro = (
        "<p>The <em>Great Learning</em> (大學) in the arrangement of Zhu Xi (1130-1200): the short classic text "
        "(經, seven paragraphs), which Zhu Xi held to be the words of Confucius handed down by Zengzi, and the ten "
        f"chapters of commentary (傳) that explain it. {npar} paragraphs, {nchar:,} characters. Legge heads the two parts "
        "“The Text of Confucius” and “Commentary of the philosopher Tsang”.</p>"
        "<p>It is shown on a woodblock print of the bare text (正文) of the Four Books, 國子監校正四書正文 (cover title "
        "官板文魁四書正文), National Diet Library, Tokyo, call no. 838-5, of which it is the first book. The colophon at "
        "the end of the volume reads 萬曆壬子歲石馬陳弼廷繡梓, the renzi year of Wanli, 1612. Each page has nine columns "
        "of eighteen large characters. A ring ○ opens each chapter and a small 節 marks each paragraph; these are Zhu "
        "Xi's paragraphs, which Legge numbers. Zhu Xi's own remarks (his opening note, the note after each chapter, and "
        "his supplement to the fifth chapter of commentary) are printed in columns set lower than the main text.</p>"
        f"<p>The text runs from {first['label']} to {last['label']}. Every column opening on every page was read on "
        "the photograph and matched to the text, so each passage sits beside the page it begins on.</p>")
    notes = [
        "English: James Legge, The Chinese Classics vol. 1 (2nd ed., Oxford 1893), from the e-text at nothingistic.org, "
        "which keeps Legge's paragraph numbers. “Text 1” to “Text 7” are the paragraphs of the classic text; the other "
        "numbers are chapter and paragraph of the commentary. Legge's chapter headings and footnotes are not included.",
        "The e-text was compared with the scan of the 1893 print; five places where it departs from the print are "
        "corrected (list in scripts/import_great_learning.py). It uses double quotation marks where the print has single ones.",
        "Zhu Xi's remarks, which the print carries between the chapters, are not given in Chinese or in English: Legge "
        "translates them in his volume, but the e-text used here does not have them.",
        "Chinese: the main text of the punctuated 四書章句集註 on zh.wikisource (大學章句), which has the forms of Zhu Xi's "
        "edition (脩, 后, 衆) as the print does. Legge translated this text.",
    ]
    return {
        "id": eid, "slug": eid, "title": "The Great Learning 大學 (Ming print of 1612)",
        "language": "Classical Chinese (received text) / English",
        "source": SOURCE_LINE,
        "description": "The Great Learning in Zhu Xi's arrangement, page by page on a bare-text print of the Four Books dated "
                       "1612 in the National Diet Library, Tokyo, with the received Chinese text and James Legge's English.",
        "introduction": intro,
        "translator_notes": notes,
        "translation": b["sections"],
        "verification": dict(VERIFICATION_SCAN, **{
            "scan_license": "Public domain: the National Diet Library marks the item PDM (copyright term expired, free to reuse); "
                            "each page is cut from its two-page opening",
            "scan_mapping": "The opening characters of every column on every page were read on the images "
                            f"(data/sources/{KEY}/column-heads.tsv), with the columns of Zhu Xi's remarks marked. The importer sets "
                            "the received text out in the print's grid and requires every text column to open as recorded; a "
                            "section is the paragraphs that begin on one page and lists the next page when the last one runs over.",
            "scan_local_paths": [u["file"] for u in b["units"]],
            "original_text_source": "Wikisource (zh) 四書章句集註/大學章句, main text between the commentary blocks "
                                    f"(revision in data/sources/{KEY}/wikisource-zh/revisions.json), "
                                    "https://zh.wikisource.org/wiki/四書章句集註/大學章句",
            "translation_source": "James Legge, The Great Learning, in The Chinese Classics vol. 1 (1861; 2nd ed. Oxford: Clarendon "
                                  "Press, 1893), e-text http://nothingistic.org/library/confucius/learning/ ; print checked at "
                                  "https://archive.org/details/chineseclassics01legg",
        }),
    }


def collection_json(cfg, b, e):
    return {
        "collection": {
            "key": KEY, "prefix": f"verified-{KEY}-",
            "label": "The Great Learning (Ming bare-text print, 1612)",
            "group": "China", "date_sort": -400,
            "author_name": "Attributed to Confucius and Zengzi (print of 1612, National Diet Library)",
            "source_url": NDL_ITEM,
            "critical_edition": "Received text in Zhu Xi's arrangement (Wikisource 四書章句集註), in his paragraphs, which Legge numbers",
            "translator_name": "James Legge (1861/1893)",
            "original_lang_label": "Classical Chinese · received text",
            "original_lang_code": "lzh", "edition_label": "",
            "search_terms": "great learning daxue ta hsio 大學 four books sishu zengzi zhu xi confucius legge ming print",
            "description": e["description"],
        },
        "texts": [{
            "id": e["id"], "slug": e["slug"], "order": 1, "title": e["title"], "author_id": "zengzi",
            "language": "Classical Chinese", "era": "Axial Age", "tradition": "confucian", "category": "philosophy",
            "date_approx": "c. 5th-3rd century BCE (composition); print dated 1612 CE (Ming, Wanli 40)", "century": -4,
            "source": SOURCE_LINE, "description": e["description"],
            "themes": ["great-learning", "daxue", "confucian", "four-books", "print", "chinese", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": u["file"], "caption": u["caption"]} for u in b["units"]]},
        }],
        "authors": [{
            "id": "zengzi", "name": "Zengzi (attributed)", "dates": "c. 505-435 BCE", "century": -5, "era": "Axial Age",
            "tradition": "confucian", "language": "Classical Chinese",
            "bio": "Zeng Shen, a disciple of Confucius, to whose school Zhu Xi assigned the Great Learning.",
        }],
    }


def main():
    args = sys.argv[1:]
    cfg = config(args)
    b = build(cfg)
    e = entry_json(cfg, b)
    write_out(cfg, b, e, collection_json(cfg, b, e), download="--no-download" not in args)


if __name__ == "__main__":
    main()
