#!/usr/bin/env python3
"""
import_upanishads.py — Principal Upanishads on one Sanskrit manuscript (Penn Ms. Coll. 390 Item 869).

Entries (14): Isa (1), Katha (6, one per valli), Prasna (6, one per question), Mandukya (1).
Every section is one folio side (or the two sides a verse straddles) of the manuscript.

Chain of evidence:
  1. SCAN     University of Pennsylvania, Kislak Center, Ms. Coll. 390 Item 869, "Six early upanisads",
              16 paper leaves, 13 x 27 cm, 11-13 lines per side, 18th or 19th century (catalogue genre terms),
              undated. OPenn master TIFFs (Public Domain Mark):
              https://openn.library.upenn.edu/Data/0002/html/mscoll390_item869.html
              Each OPenn photograph shows an opening (verso above, following recto below); the importer
              crops each leaf into its own JPEG (penn869-fNNv.jpg / fNNr.jpg).
  2. MAPPING  Read by eye on every page used (Nov. 2026). The manuscript does not number verses; each
              verse was located by its words, and chapter ends by the scribe's colophons and section
              numbers. Line-by-line readings: data/sources/upanishads/mapping_notes_869.txt (also written
              to data/sources/upanishads/mapping_log.json). The catalogue's folio ranges for Katha, Prasna,
              Mundaka and Mandukya are off; the marginal titles (kaTha, prazno, muNDaka) and the scribe's
              colophons confirm the ranges used here.
  3. SANSKRIT GRETIL (CC BY-NC-SA 4.0): Isa, Kanva recension (Sansknet input, checked against
              Limaye & Vadekar 1958); Katha (Vienna student team, after Olivelle 1998); Prasna (Sansknet
              input, mula text of the file with Samkara's commentary); Mandukya (input by Jeff Samuels).
  4. ENGLISH  F. Max Müller, The Upanishads, SBE vol. 1 (1879: Vajasaneyi-samhita-upanishad = Isa) and
              vol. 15 (1884: Katha, Prasna), English Wikisource proofread transcription (public domain).
              Mandukya: R. E. Hume, The Thirteen Principal Upanishads (1921), transcribed from the
              archive.org page images (public domain in the US).

Kena (fol. 2v-3v) and Mundaka (fol. 12v-15v) of the same manuscript: no openly licensed, reliable Sanskrit e-text
exists (GRETIL points to TITUS, which forbids republication; the Sanskrit Wikisource texts carry many misprints; the
DCS CoNLL-U files give only a sandhi-resolved analysis), so their Sanskrit was typed from the page images of the
Nirnaya Sagar edition of 1925 (public domain in the US; archive.org copy
kqhp-ishadi-ashtottara-shata-upanishad-edited-by-vasude, leaves n11-n12 and n23-n27) into
data/sources/upanishads/ns1925/{kena,mundaka}.txt (Devanagari, as printed) and is transliterated here letter by
letter (deva2iast). Every word was compared with the archive.org OCR of the same print; disagreements were read again
on the page images. English: Müller SBE 1 (Kena) and SBE 15 (Mundaka) from Wikisource, compared word by word with the
archive.org OCR of the printed books; three slips in the Mundaka were corrected on the page images (WS_FIXES).

Taittiriya (added Nov. 2026): Penn Ms. Coll. 390 Item 868 (10 leaves, OPenn master TIFFs 3447_00NN.tif; fol. 1r and
10v are single photographs). Every anuvaka was found on the page images by its words and by the scribe's anuvaka
numbers and summary lines; readings in TAITTIRIYA_MAP and data/sources/upanishads/mapping_notes_868.txt. Sanskrit:
GRETIL Taittiriya with Samkarabhasya (mula paragraphs only). English: Müller, SBE 15 (1884) pp. 45-69, transcribed
from the page images of archive.org p2upanishads00mluoft (leaves n102-n126) into
data/sources/upanishads/english/muller1884_taittiriya.txt and compared word by word with the OCR of that copy.

Brihadaranyaka (added Dec. 2026): Penn Ms. Coll. 390 Items 994-999, one manuscript of the Kanva recension in six
parts (one per adhyaya), written at Varanasi in samvat 1846 (1789 CE). Six entries, one per adhyaya; a section holds
the kandikas that end on one manuscript page. For every page the first and last words were read on the image
(data/sources/upanishads/brihad_readings.json); the importer finds them in the edition text with an edit-distance
search over the letters and checks that every page begins where the page before it ended (results in
mapping_brihad.json). Sanskrit: GRETIL, Kanva recension with the commentary ascribed to Samkara, mula only; the half
of 4.4.22 missing in the e-text is typed from the Nirnaya Sagar print of 1925. English: Müller, SBE 15 (1884)
pp. 73-227, sacred-texts.com transcription read from Wayback Machine copies (sacred-texts.com refuses automated
requests), compared word by word with the OCR of two scanned copies; 6.4 and 6.2.13, which Müller left partly in
Sanskrit, are R. E. Hume's (1921), transcribed from the page images. An entry that has not changed keeps its verified_date, so
re-running the importer reproduces the existing entries byte for byte.

Usage:
    python3 scripts/import_upanishads.py                 # build (downloads TIFFs only for missing scans)
    python3 scripts/import_upanishads.py --tif-dir DIR   # use already downloaded OPenn TIFFs (6128_00NN.tif)
    python3 scripts/import_upanishads.py --force         # re-make scans
"""

import argparse
import html as htmlmod
import json
import re
import tempfile
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY = "upanishads"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (non-commercial research)"

OPENN_ITEM = "https://openn.library.upenn.edu/Data/0002/html/mscoll390_item869.html"
OPENN_MASTER = "https://openn.library.upenn.edu/Data/0002/mscoll390_item869/data/master/6128_{:04d}.tif"
MS_NAME = "Penn Ms. Coll. 390 Item 869"
MS_DESC = ("University of Pennsylvania, Kislak Center for Special Collections, Ms. Coll. 390 Item 869 "
           "('Six early upanisads'), 16 paper leaves, 13 x 27 cm, 11-13 lines per side, Devanagari, "
           "18th or 19th century, undated; contains Isa, Kena, Katha, Prasna, Mundaka and Mandukya")
SCAN_LICENSE = ("Public Domain Mark 1.0: 'These images and the content of Ms. Coll. 390 Item 869 are free of "
                "known copyright restrictions and in the public domain' (University of Pennsylvania, OPenn)")
GRETIL = "https://gretil.sub.uni-goettingen.de/gretil/corpustei/"
WS = "https://en.wikisource.org/wiki/"

# --------------------------------------------------------------------------------------------
# Scans: spread index -> (top leaf = verso, bottom leaf = following recto)
# --------------------------------------------------------------------------------------------
ITEMS = {
    "869": {"name": "Penn Ms. Coll. 390 Item 869", "tif": "6128_{:04d}.tif", "single": {16}, "narrow": {2, 4, 6},
            "url": "https://openn.library.upenn.edu/Data/0002/html/mscoll390_item869.html",
            "master": "https://openn.library.upenn.edu/Data/0002/mscoll390_item869/data/master/6128_{:04d}.tif",
            "notes": "data/sources/upanishads/mapping_notes_869.txt"},
    "1213": {"name": "Penn Ms. Coll. 390 Item 1213", "tif": "5439_{:04d}.tif", "single": {7}, "narrow": set(),
             "url": "https://openn.library.upenn.edu/Data/0002/html/mscoll390_item1213.html",
             "master": "https://openn.library.upenn.edu/Data/0002/mscoll390_item1213/data/master/5439_{:04d}.tif",
             "notes": "data/sources/upanishads/mapping_notes_1213.txt"},
}
ITEMS["945"] = {"name": "Penn Ms. Coll. 390 Item 945", "tif": "6239_{:04d}.tif", "single": {0, 74}, "narrow": set(),
                "url": "https://openn.library.upenn.edu/Data/0002/html/mscoll390_item945.html",
                "master": "https://openn.library.upenn.edu/Data/0002/mscoll390_item945/data/master/6239_{:04d}.tif",
                "notes": "data/sources/upanishads/mapping_945.json", "width": 2000}
ITEMS["1216"] = {"name": "Penn Ms. Coll. 390 Item 1216", "tif": "5409_{:04d}.tif", "single": {0, 7}, "narrow": {1, 4, 6},
                 "band": (0.45, 0.55),
                 "url": "https://openn.library.upenn.edu/Data/0002/html/mscoll390_item1216.html",
                 "master": "https://openn.library.upenn.edu/Data/0002/mscoll390_item1216/data/master/5409_{:04d}.tif",
                 "notes": "data/sources/upanishads/mapping_notes_1216.txt", "width": 2000}
ITEMS["1203"] = {"name": "Penn Ms. Coll. 390 Item 1203", "tif": "5429_{:04d}.tif", "single": {0, 9}, "narrow": set(),
                 "url": "https://openn.library.upenn.edu/Data/0002/html/mscoll390_item1203.html",
                 "master": "https://openn.library.upenn.edu/Data/0002/mscoll390_item1203/data/master/5429_{:04d}.tif",
                 "notes": "data/sources/upanishads/mapping_notes_1203.txt", "width": 2400}
ITEMS["868"] = {"name": "Penn Ms. Coll. 390 Item 868", "tif": "3447_{:04d}.tif", "single": {0, 10}, "narrow": set(),
                "url": "https://openn.library.upenn.edu/Data/0002/html/mscoll390_item868.html",
                "master": "https://openn.library.upenn.edu/Data/0002/mscoll390_item868/data/master/3447_{:04d}.tif",
                "notes": "data/sources/upanishads/mapping_notes_868.txt", "width": 2400}
# Brihadaranyaka (added Dec. 2026): one manuscript of 46 leaves kept as six items, one per adhyaya.
# Item 994 has an unnumbered title leaf in front, so its photographs are one ahead of the folio numbers ("shift").
BRIHAD_ITEMS = {  # adhyaya -> (item, TIFF prefix, last photograph, leaves, first page, last page)
    1: ("994", "3415", 10, 9, "f01v", "f09v"),
    2: ("995", "3416", 7, 7, "f01v", "f07v"),
    3: ("996", "3465", 9, 9, "f01v", "f09v"),
    4: ("997", "3464", 10, 10, "f01v", "f10v"),
    5: ("998", "3463", 3, 3, "f01r", "f03v"),
    6: ("999", "3462", 8, 8, "f01r", "f08r"),
}
for _adh, (_it, _pf, _last, _lv, _a, _b) in BRIHAD_ITEMS.items():
    ITEMS[_it] = {"name": f"Penn Ms. Coll. 390 Item {_it}", "tif": _pf + "_{:04d}.tif",
                  "single": {0, _last}, "narrow": set(), "shift": 1 if _it == "994" else 0,
                  "url": f"https://openn.library.upenn.edu/Data/0002/html/mscoll390_item{_it}.html",
                  "master": f"https://openn.library.upenn.edu/Data/0002/mscoll390_item{_it}/data/master/{_pf}" + "_{:04d}.tif",
                  "notes": "data/sources/upanishads/mapping_brihad.json", "width": 2000, "quality": 82, "fold": True}


def brihad_pages(adh):
    """Folio sides of one adhyaya in order, e.g. f01v, f02r, ... (the text pages of its Penn item)."""
    _, _, _, leaves, first, last = BRIHAD_ITEMS[adh]
    seq = [f"f{n:02d}{s}" for n in range(1, leaves + 1) for s in "rv"]
    return seq[seq.index(first):seq.index(last) + 1]


NEEDED_868 = ["f01r", "f01v", "f02r", "f02v", "f03r", "f03v", "f04r", "f04v", "f05r", "f05v", "f06r", "f06v", "f07r",
              "f07v", "f08r", "f08v", "f09r", "f09v", "f10r", "f10v"]
MS_DESC_868 = ("University of Pennsylvania, Kislak Center for Special Collections, Ms. Coll. 390 Item 868 "
               "(Taittiriyopanisad), 10 paper leaves, 13 x 28 cm, 10-12 lines per side, Devanagari with red accent "
               "marks and double red margin lines, foliated 1-10; undated (catalogued 18th/19th c.)")
NEEDED_1203 = ["f01v", "f02r", "f02v", "f03r", "f03v", "f04r", "f04v", "f05r", "f05v", "f06r", "f06v", "f07r", "f07v",
               "f08r", "f08v", "f09r"]
MS_DESC_1203 = ("University of Pennsylvania, Kislak Center for Special Collections, Ms. Coll. 390 Item 1203 "
                "(Svetasvataropanisad), 9 paper leaves, 11 x 25 cm, 9-10 lines per side, Devanagari, with verse numbers "
                "and marginal corrections; colophon on fol. 9r; undated (catalogued 18th/19th c.)")
NEEDED_1216 = ["f01v", "f02r", "f02v", "f03r", "f03v", "f04r", "f04v", "f05r", "f05v", "f06r", "f06v", "f07r"]
MS_DESC_1216 = ("University of Pennsylvania, Kislak Center for Special Collections, Ms. Coll. 390 Item 1216 "
                "(Aitareyopanisad, followed by the opening of a Narayanopanisad), 7 paper leaves, 10 x 24 cm, 7 lines per "
                "side, Devanagari with red accent marks, undated (catalogued 18th/19th c.)")
MS_DESC_945 = ("University of Pennsylvania, Kislak Center for Special Collections, Ms. Coll. 390 Item 945 "
               "(Chandogyopanisad, prapathakas 1-8), 74 paper leaves, 11 x 17 cm, 10-11 lines per side, Devanagari, "
               "blue machine-made paper with watermarks, undated (catalogued 18th/19th c.)")


def needed_945():
    m = json.loads((SRC / "mapping_945.json").read_text(encoding="utf-8"))
    return sorted({pg["page"] for pages in m.values() for pg in pages})


NEEDED_1213 = ["f01v", "f02r", "f02v", "f03r", "f03v", "f04r", "f04v", "f05r", "f05v", "f06r", "f06v", "f07r", "f07v"]
MS_DESC_1213 = ("University of Pennsylvania, Kislak Center for Special Collections, Ms. Coll. 390 Item 1213 "
                "(Chandogyopanisad, sixth prapathaka), 7 paper leaves, 11 x 24 cm, 9-10 lines per side, Devanagari, "
                "with red accent marks; dated saka 1758 (1836 CE) in the colophon on fol. 7v")
NEEDED = ["f01v", "f02r", "f02v", "f03r", "f03v", "f04r", "f04v", "f05r", "f05v", "f06r", "f06v", "f07r", "f07v",
          "f08r", "f08v", "f09r", "f09v", "f10r", "f10v", "f11r", "f11v", "f12r", "f12v", "f13r", "f13v", "f14r",
          "f14v", "f15r", "f15v", "f16r", "f16v"]
# spreads where the two leaves touch: search the cut in a narrow band
NARROW = {2, 4, 6}


def folio_source(fol):
    n, side = int(fol[1:3]), fol[3]
    if side == "v":
        return n, 0          # spread n, top
    return n - 1, 1          # spread n-1, bottom


def fetch(url, binary=True):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=600) as r:
        data = r.read()
    return data if binary else data.decode("utf-8")


def split_spread(tif_path, n_leaves, narrow, width=2400, band=(0.47, 0.53), fold=False):
    """Return leaf images (top first) cropped from an OPenn spread photograph.
    fold=True (Items 994-999): every second opening is one folded sheet, so the two leaves touch and there is no dark
    gap. The cut is the row in the middle of the photograph that is dark from edge to edge (the gap or the shadow of
    the fold): the row whose 80th-percentile brightness is lowest, which lines of writing do not lower."""
    import numpy as np
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(tif_path).convert("RGB")
    W, H = im.size
    f = 8
    a = np.asarray(im.resize((W // f, H // f))).astype(float).mean(axis=2)
    br = a > 110
    rows = br.mean(axis=1)
    h = len(rows)
    if n_leaves == 2 and fold:
        lum = np.percentile(a[:, br.mean(axis=0) > 0.6], 80, axis=1)   # per row, over the columns of the paper
        lum = np.convolve(lum, np.ones(3) / 3, mode="same")
        lo, hi = int(h * 0.42), int(h * 0.58)
        cut = lo + int(np.argmin(lum[lo:hi]))
        halves = [(0, cut), (cut, h)]
    elif n_leaves == 2:
        lo, hi = (int(h * band[0]), int(h * band[1])) if narrow else (int(h * 0.35), int(h * 0.65))
        cut = lo + int(np.argmin(rows[lo:hi]))
        halves = [(0, cut), (cut, h)]
    else:
        halves = [(0, h)]
    out = []
    for r0, r1 in halves:
        ys = np.where(br[r0:r1].mean(axis=1) > 0.30)[0]
        y0, y1 = r0 + ys.min(), r0 + ys.max()
        xs = np.where(br[y0:y1].mean(axis=0) > 0.30)[0]
        x0, x1 = xs.min(), xs.max()
        pad = 10
        box = (max(0, (x0 - pad) * f), max(0, (y0 - pad) * f), min(W, (x1 + pad) * f), min(H, (y1 + pad) * f))
        leaf = im.crop(box)
        lw, lh = leaf.size
        if lw > width:
            leaf = leaf.resize((width, round(lh * width / lw)), Image.LANCZOS)
        out.append(leaf)
    return out


def make_scans(tif_dirs, force):
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    jobs = [("869", NEEDED), ("1213", NEEDED_1213), ("945", needed_945()), ("1216", NEEDED_1216),
            ("1203", NEEDED_1203), ("868", NEEDED_868)]
    jobs += [(BRIHAD_ITEMS[adh][0], brihad_pages(adh)) for adh in sorted(BRIHAD_ITEMS)]
    for item, needed in jobs:
        cfg = ITEMS[item]
        spreads = {}
        for fol in needed:
            sp, pos = folio_source(fol)
            spreads.setdefault(sp + cfg.get("shift", 0), []).append((pos, fol))
        for sp, items in sorted(spreads.items()):
            if not force and all((SCAN_DIR / f"penn{item}-{fol}.jpg").exists() for _, fol in items):
                continue
            local = None
            for d in tif_dirs or []:
                if (Path(d) / cfg["tif"].format(sp)).exists():
                    local = Path(d) / cfg["tif"].format(sp)
            tmp = None
            if local is None:
                tmp = tempfile.TemporaryDirectory()
                local = Path(tmp.name) / cfg["tif"].format(sp)
                print(f"  downloading {cfg['master'].format(sp)}")
                local.write_bytes(fetch(cfg["master"].format(sp)))
            leaves = split_spread(local, 1 if sp in cfg["single"] else 2, sp in cfg["narrow"], cfg.get("width", 2400),
                                  cfg.get("band", (0.47, 0.53)), cfg.get("fold", False))
            for pos, fol in items:
                out = SCAN_DIR / f"penn{item}-{fol}.jpg"
                leaf = leaves[min(pos, len(leaves) - 1)]   # a single-leaf photograph (e.g. Item 868 fol. 1r)
                leaf.save(out, quality=cfg.get("quality", 85))
                print(f"  {out.relative_to(ROOT)} {leaf.size}")
            if tmp:
                tmp.cleanup()


def scan(fol, item="869"):
    return f"{KEY}/penn{item}-{fol}.jpg"


def viewer(fol):
    return OPENN_ITEM


# --------------------------------------------------------------------------------------------
# Sanskrit (GRETIL TEI)
# --------------------------------------------------------------------------------------------
def gretil(name):
    p = SRC / "gretil" / f"{name}.xml"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(fetch(GRETIL + f"{name}.xml"))
    return p.read_text(encoding="utf-8")


def clean(t):
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"[ \t]+", " ", htmlmod.unescape(t)).strip()


def lines_html(lines):
    return "<br>".join(x.strip() for x in lines if x.strip())


def load_isa():
    s = gretil("sa_IzopaniSad-or-IzAvAsyopaniSadkANva-recension-comm")
    out = {}
    for m in re.finditer(r'<hi rend="bold">(.*?)</hi>', s, re.S):
        body = m.group(1)
        r = re.search(r"\|\|\s*IsUp_(\d+)\s*\|\|", body)
        if not r:
            continue
        txt = body[:r.start()] + "||"
        out[int(r.group(1))] = lines_html(clean(txt).split("\n"))
    assert sorted(out) == list(range(1, 19)), sorted(out)
    return out


def load_katha():
    s = gretil("sa_kathopaniSad")
    s = s[s.find("<body"):]
    out, buf = {}, []
    # verse lines are <l> elements; a refrain ('etad vai tat // KaU_4.3 //') can stand in its own <l> after the <lg>
    for x in re.findall(r"<l>(.*?)</l>", s, re.S):
        ln = clean(x)
        r = re.search(r"//\s*KaU_(\d+)\.(\d+)\s*//", ln)
        if r:
            buf.append(re.sub(r"\s*//\s*KaU_\d+\.\d+\s*//", " //", ln))
            out[(int(r.group(1)), int(r.group(2)))] = lines_html(buf)
            buf = []
        else:
            buf.append(ln)
    counts = {v: max(k[1] for k in out if k[0] == v) for v in range(1, 7)}
    assert counts == {1: 29, 2: 25, 3: 17, 4: 15, 5: 15, 6: 18}, counts
    assert len(out) == 119
    return out


def load_prasna():
    s = gretil("sa_praznopaniSad-comm")
    s = s[s.find("<body"):]
    out = {}
    for m in re.finditer(r"START PrUp (\d+)\.(\d+)", s):
        q, v = int(m.group(1)), int(m.group(2))
        rest = s[m.end():]
        r = re.search(r"(\|\||//)\s*PrUp_%d\.%d\s*(\|\||//)" % (q, v), rest)
        assert r, (q, v)
        seg = rest[:r.end() + 40]   # include the closing tag(s) after the reference
        # keep only the mula (bold) part; the commentary sometimes puts a sentence before it
        bold = re.findall(r'<(hi|lg|l) rend="bold">(.*?)</\1>', seg, re.S)
        assert bold, (q, v)
        seg = "\n".join(b for _, b in bold)
        seg = re.sub(r"(\|\||//)\s*PrUp_\d+\.\d+\s*(\|\||//)", "", seg)
        seg = re.sub(r"</?(p|hi|lg|l)[^>]*>", "\n", seg)
        ls = [clean(x) for x in seg.split("\n")]
        ls = [x for x in ls if x]
        ls[-1] = ls[-1] + " " + r.group(1)
        out[(q, v)] = lines_html(ls)
    # GRETIL's 2.9 (in both the TEI and the legacy mula file) gives Samkara's paraphrase of the verse
    # ('rudro 'si saṃharañ jagat | sthitau ca pari samantād rakṣitā pālayitā ...') instead of the verse itself.
    # It is not shown; the section marks the gap.
    assert "pālayitā" in out[(2, 9)]
    out[(2, 9)] = '<span class="lacuna">[…]</span>'

    counts = {q: max(k[1] for k in out if k[0] == q) for q in range(1, 7)}
    assert counts == {1: 16, 2: 13, 3: 12, 4: 11, 5: 7, 6: 8}, counts
    assert len(out) == 67, len(out)
    return out


def load_chandogya(pr):
    """Chandogya Upanisad prapathaka pr: the mula (bold) text of GRETIL's file with Samkara's commentary.
    Paragraphs close at a reference 'ChUp_pr,k.v' or, where GRETIL entered a paragraph in another style, at '//v//'
    (its khanda is then taken from the preceding reference and khanda colophons). Khanda and chapter colophons
    ('iti cchāndogyopaniṣadi ... khaṇḍaḥ') are skipped."""
    s = gretil("sa_chAndogyopaniSad-comm")
    a = s.find(f"START ChUp {pr},1.1")
    b = s.find(f"START ChUp {pr + 1},1.1") if pr < 8 else len(s)
    s = s[a:b]
    out, buf, cur_k, after_colophon, alt = {}, [], 1, False, set()
    for tag, body in re.findall(r'<(hi|lg|l) rend="bold">(.*?)</\1>', s, re.S):
        txt = re.sub(r"</?(p|hi|lg|l)[^>]*>", "\n", body)
        ls = [clean(x) for x in txt.split("\n")]
        ls = [x for x in ls if x]
        if not ls:
            continue
        joined = " ".join(ls)
        if joined.strip(" |/") in ("oṃ", "hariḥ oṃ", "oṃ hariḥ"):
            continue                     # invocation syllable between chapters
        if re.match(r"(iti|atha) ", ls[0]) and re.search(r"khaṇḍaḥ|prapāṭhakaḥ|dhyāyaḥ", joined) \
                and (len(joined) < 80 or "vivaraṇe" in joined):
            after_colophon = True        # khanda / chapter colophons (and the commentary's chapter colophon)
            continue
        r = re.search(r"(\|\||//)\s*ChUp_%d,(\d+)\.(\d+)\s*(\|\||//)" % pr, joined)
        r2 = re.search(r"//\s*(\d+)\s*//\s*$", joined)
        if r:
            k, v = int(r.group(2)), int(r.group(3))
            ls[-1] = re.sub(r"\s*(\|\||//)\s*ChUp_\d+,\d+\.\d+\s*(\|\||//)", " " + r.group(1), ls[-1])
        elif r2:
            k, v = (cur_k + 1 if after_colophon else cur_k), int(r2.group(1))
            ls[-1] = re.sub(r"//\s*\d+\s*//\s*$", "//", ls[-1])
        else:
            buf.extend(ls)
            continue
        buf.extend(ls)
        if (k, v) in out:
            # GRETIL sometimes enters a paragraph twice (an unreferenced '//v//' copy next to the referenced one):
            # the referenced copy is kept
            assert (k, v) in alt or r is None, (pr, k, v)
            if r is None:
                buf, cur_k, after_colophon = [], k, False
                continue
        out[(k, v)] = lines_html(buf)
        if r is None:
            alt.add((k, v))
        else:
            alt.discard((k, v))
        buf, cur_k, after_colophon = [], k, False
    assert not buf, (pr, buf)
    # legacy-encoding artifacts in the GRETIL file, normalized (listed in the entry notes)
    for (p2, k, v), (a, b2) in CHU_GRETIL_FIXES.items():
        if p2 == pr:
            assert out[(k, v)].count(a) == 1, (p2, k, v, a)
            out[(k, v)] = out[(k, v)].replace(a, b2)
    return out


CHU_GRETIL_FIXES = {
    (2, 8, 1): ("saptavidh.am", "saptavidham"),
    (2, 12, 2): ("brahmavarcasy: annādo", "brahmavarcasy annādo"),
    (2, 14, 2): ("tejasvy: annādo", "tejasvy annādo"),
}


def load_chandogya6():
    out = load_chandogya(6)
    counts = {k: max(x[1] for x in out if x[0] == k) for k in range(1, 17)}
    assert counts == {1: 7, 2: 4, 3: 4, 4: 7, 5: 4, 6: 5, 7: 6, 8: 7, 9: 4, 10: 3, 11: 3, 12: 3, 13: 3, 14: 3,
                      15: 3, 16: 3}, counts
    assert len(out) == 69, len(out)
    # legacy-encoding artifact in GRETIL 6.13.2: 'an;gāsyāntād' (n; = ṅ); shown as aṅgāsyāntād
    assert out[(13, 2)].count("an;gā") == 1
    out[(13, 2)] = out[(13, 2)].replace("an;gā", "aṅgā")
    return out


def load_aitareya():
    """Aitareya Upanisad (Samkara's division 1.1.1-3.4): the mula (bold) text of GRETIL's file with his commentary."""
    s = gretil("sa_aitareyopaniSad-comm")
    s = s[s.find("<body"):]
    out = {}
    for tag, body in re.findall(r'<(hi|lg|l) rend="bold">(.*?)</\1>', s, re.S):
        txt = re.sub(r"</?(p|hi|lg|l)[^>]*>", "\n", body)
        ls = [clean(x) for x in txt.split("\n") if clean(x)]
        joined = " ".join(ls)
        r = re.search(r"(\|\||//)\s*AitUp_(\d+(?:,\d+)?\.\d+)\s*(\|\||//)", joined)
        if not r:
            continue
        ls[-1] = re.sub(r"\s*(\|\||//)\s*AitUp_[\d,.]+\s*(\|\||//)", " " + r.group(1), ls[-1])
        out[r.group(2).replace(",", ".")] = lines_html(ls)
    assert len(out) == 33, len(out)
    return out


def load_mandukya():
    s = gretil("sa_mANDUkyopaniSad-alt")
    b = s[s.find("<body"):]
    # mark verse lines, keep TEI <l> lines as line breaks
    b = re.sub(r"</l>\s*<l>", "\n", b)
    t = re.sub(r"<[^>]+>", "\n", b)
    parts = re.split(r"(Māṇḍūkya Upaniṣad|Māṇḍūkya Kārikā|Verse \d+)", t)
    mode, cur, out = None, None, {}
    for p in parts:
        if p in ("Māṇḍūkya Upaniṣad", "Māṇḍūkya Kārikā"):
            mode = p
            continue
        m = re.match(r"Verse (\d+)$", p)
        if m:
            cur = int(m.group(1))
            continue
        if mode == "Māṇḍūkya Upaniṣad" and cur and p.strip():
            ls = [clean(x) for x in p.split("\n") if clean(x)]
            out.setdefault(cur, []).extend(ls)
    out = {k: lines_html(v) for k, v in out.items()}
    assert sorted(out) == list(range(1, 13)), sorted(out)
    return out


# --------------------------------------------------------------------------------------------
# English: Müller (English Wikisource, proofread pages) and Hume 1921 (transcribed)
# --------------------------------------------------------------------------------------------
WS_PAGES = {
    "isa": "Sacred Books of the East/Volume 1/Vâgasaneyi-samhitâ-upanishad",
    "katha": "Sacred Books of the East/Volume 15/Katha-upanishad",
    "prasna": "Sacred Books of the East/Volume 15/Prasña-upanishad",
    "chandogya6": "Sacred Books of the East/Volume 1/Khândogya-upanishad/Sixth Prapâthaka",
    "chandogya1": "Sacred Books of the East/Volume 1/Khândogya-upanishad/First Prapâthaka",
    "chandogya2": "Sacred Books of the East/Volume 1/Khândogya-upanishad/Second Prapâthaka",
    "chandogya3": "Sacred Books of the East/Volume 1/Khândogya-upanishad/Third Prapâthaka",
    "chandogya4": "Sacred Books of the East/Volume 1/Khândogya-upanishad/Fourth Prapâthaka",
    "chandogya5": "Sacred Books of the East/Volume 1/Khândogya-upanishad/Fifth Prapâthaka",
    "chandogya7": "Sacred Books of the East/Volume 1/Khândogya-upanishad/Seventh Prapâthaka",
    "chandogya8": "Sacred Books of the East/Volume 1/Khândogya-upanishad/Eighth Prapâthaka",
    "kena": "Sacred Books of the East/Volume 1/Talavakâra-upanishad",
    "mundaka": "Sacred Books of the East/Volume 15/Mundaka-upanishad",
}
ORD = {"FIRST": 1, "SECOND": 2, "THIRD": 3, "FOURTH": 4, "FIFTH": 5, "SIXTH": 6, "SEVENTH": 7, "EIGHTH": 8,
       "NINTH": 9, "TENTH": 10, "ELEVENTH": 11, "TWELFTH": 12, "THIRTEENTH": 13, "FOURTEENTH": 14,
       "FIFTEENTH": 15, "SIXTEENTH": 16, "SEVENTEENTH": 17, "EIGHTEENTH": 18, "NINETEENTH": 19, "TWENTIETH": 20,
       "TWENTY-FIRST": 21, "TWENTY-SECOND": 22, "TWENTY-THIRD": 23, "TWENTY-FOURTH": 24, "TWENTY-FIFTH": 25,
       "TWENTY-SIXTH": 26}


def ws_html(key):
    p = SRC / "english" / f"ws_{key}.json"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        url = ("https://en.wikisource.org/w/api.php?action=parse&prop=text&format=json&formatversion=2&page="
               + urllib.parse.quote(WS_PAGES[key]))
        p.write_bytes(fetch(url))
    return json.loads(p.read_text(encoding="utf-8"))["parse"]["text"]


WS_LABELS = {}


def ws_units(key):
    """Return list of (heading_stack, number, html) for numbered paragraphs on a Wikisource page."""
    h = ws_html(key)
    h = re.sub(r"<style.*?</style>", "", h, flags=re.S)
    h = re.sub(r'<sup[^>]*class="reference".*?</sup>', "", h, flags=re.S)
    h = re.sub(r'<ol class="references">.*?</ol>', "", h, flags=re.S)
    h = re.sub(r"<i>(.*?)</i>", r"[[EM]]\1[[/EM]]", h, flags=re.S)
    h = re.sub(r"<br\s*/?>|</p>|<p[^>]*>|</div>|<div[^>]*>", "\n", h)
    t = htmlmod.unescape(re.sub(r"<[^>]+>", "", h)).replace("​", "")
    lines = [re.sub(r"[ \t]+", " ", x).strip() for x in t.split("\n")]
    units, heads, cur = [], [], None
    for ln in lines:
        if not ln:
            continue
        plain = ln.replace("[[EM]]", "").replace("[[/EM]]", "")
        if plain == "Footnotes":
            break
        if plain.startswith("↑"):
            continue
        m = re.match(r"^(\d+)(?:,\s*\d+)*\.\s+(.*)$", ln)
        hm = re.match(r"^(" + "|".join(ORD) + r")\s+(\S+)", plain, re.I)
        if m:
            cur = [list(heads), int(m.group(1)), m.group(2)]
            WS_LABELS[(key, len(units))] = re.match(r"^([\d,\s]+)\.", ln).group(1).replace(" ", "")
            units.append(cur)
        elif hm and len(plain) < 40:
            heads.append((hm.group(1).upper(), hm.group(2).rstrip(".").upper()))
            cur = None
        elif cur is not None and not plain.isupper():
            cur[2] = cur[2] + " " + ln     # verse continued across a printed page
    out = []
    for hs, n, txt in units:
        txt = re.sub(r"\s+", " ", txt).strip()
        txt = txt.replace("[[EM]]", "<em>").replace("[[/EM]]", "</em>")
        out.append((hs, n, txt))
    return out


# Wikisource transcription slips, corrected to the printed pages (checked on the page images of the
# djvu scan behind the transcription: SBE 15 djvu pp. 64, 71, 73, 83).
WS_FIXES = {
    ("katha", (1, 13)): [("fire-sacrificef which", "fire-sacrifice which")],
    ("katha", (2, 23)): [("the Self can be can gained", "the Self can be gained")],
    ("katha", (3, 13)): [("the Self whichs is the Great", "the Self which is the Great")],
    ("katha", (6, 15)): [("Whean all the ties", "When all the ties")],
    # SBE 1 p. 100 (archive.org OCR of the printed page agrees: 'a second')
    ("chandogya6", (11, 2)): [("if it leaves at second", "if it leaves a second")],
    # SBE 15 pp. 27, 31, 37 (archive.org p2upanishads00mluoft leaves 84, 88, 94, checked on the page images)
    ("mundaka", (1, 1, 1)): [("knowlede of Brahman", "knowledge of Brahman")],
    ("mundaka", (1, 2, 4)): [("Vi<em>s</em>varûtpî", "Vi<em>s</em>varûpî")],
    ("mundaka", (2, 2, 9)): [("the light of light,", "the light of lights,")],
}


def apply_fixes(work, d):
    for (w, k), pairs in WS_FIXES.items():
        if w != work:
            continue
        for a, b in pairs:
            assert d[k].count(a) == 1, (w, k, a)
            d[k] = d[k].replace(a, b)
    return d


def eng_isa():
    u = ws_units("isa")
    out = {n: t for _, n, t in u if 1 <= n <= 18}
    assert sorted(out) == list(range(1, 19))
    # Müller's essay on the Upanishad follows verse 18 on the page; keep the verse only
    end = "(Rv. I, 189, 1.)"
    assert end in out[18]
    out[18] = out[18][:out[18].index(end) + len(end)]
    return out


def eng_katha():
    # Paired by order within each valli: the Wikisource transcription misnumbers I.3.15-17 as 18-20 (the
    # printed page, SBE 15 p. 14, has 15-17). The extra 19th paragraph of valli VI is the closing invocation
    # 'May He protect us both!' (saha nāv avatu), which the manuscript writes as the opening of the Prasna.
    seq = {}
    for hs, n, t in ws_units("katha"):
        vallis = [h for h in hs if h[1].startswith("VALL")]
        if not vallis:
            continue
        seq.setdefault(ORD[vallis[-1][0]], []).append(t)
    assert seq[6][18].startswith("May He protect us both"), seq[6][18][:40]
    seq[6] = seq[6][:18]
    out = {(v, i + 1): t for v, ts in seq.items() for i, t in enumerate(ts)}
    counts = {v: max(k[1] for k in out if k[0] == v) for v in range(1, 7)}
    assert counts == {1: 29, 2: 25, 3: 17, 4: 15, 5: 15, 6: 18}, counts
    assert len(out) == 119, len(out)
    return apply_fixes("katha", out)


def eng_prasna():
    out = {}
    for hs, n, t in ws_units("prasna"):
        qs = [h for h in hs if h[1].startswith("QUESTION") or h[1].startswith("PRAS")]
        if not qs:
            continue
        out[(ORD[qs[-1][0]], n)] = t
    counts = {q: max(k[1] for k in out if k[0] == q) for q in range(1, 7)}
    assert counts == {1: 16, 2: 13, 3: 12, 4: 11, 5: 7, 6: 8}, counts
    assert len(out) == 67, len(out)
    return out


def eng_chandogya6():
    """Müller's numbering: khandas 15 and 16 have two paragraphs each (his 2 = the edition's 2 and 3)."""
    out = {}
    for hs, n, t in ws_units("chandogya6"):
        ks = [h for h in hs if h[1].startswith("KHANDA")]
        if ks:
            out[(ORD[ks[-1][0]], n)] = t
    counts = {k: max(x[1] for x in out if x[0] == k) for k in range(1, 17)}
    assert counts == {1: 7, 2: 4, 3: 4, 4: 7, 5: 4, 6: 5, 7: 6, 8: 7, 9: 4, 10: 3, 11: 3, 12: 3, 13: 3, 14: 3,
                      15: 2, 16: 2}, counts
    return apply_fixes("chandogya6", out)


# Wikisource transcription slips in SBE 1, corrected to the printed page. 1.9.2 checked on the page image (SBE 1
# p. 17); the others against the archive.org OCR of the same 1879 printing (copy upanishads01mluoft), which reads the
# printed words. The heading 'Elventh Khanda.' is merged into 2.10.6 by the transcription and is removed.
CHU_EN_FIXES = {
    (1, 9, "2"): [("the udîttha (Om", "the udgîtha (Om")],
    (2, 10, "6"): [(" Elventh Kha<em>nd</em>a.", "")],
    (3, 16, "2"): [("that I, the sacrifices may not perish", "that I, the sacrificer, may not perish")],
    (4, 6, "1"): [("drove the cows (toward the house", "drove the cows (towards the house")],
    (7, 25, "1"): [("it is indeed alt this", "it is indeed all this")],
}


def eng_chandogya_labeled(pr):
    """{khanda: [(label, text), ...]} with Müller's printed paragraph labels (e.g. '1', '1,2')."""
    out, kh, last_head, prev_n = {}, 0, None, 0
    for idx, (hs, n, t) in enumerate(ws_units(f"chandogya{pr}")):
        ks = [h for h in hs if h[1].startswith("KHANDA")]
        if not ks:
            continue
        head = ORD[ks[-1][0]]
        if head != last_head:
            kh, last_head = head, head
        elif n <= prev_n:
            kh += 1
        prev_n = n
        label = WS_LABELS[(f"chandogya{pr}", idx)]
        for a, b in CHU_EN_FIXES.get((pr, kh, label), []):
            assert t.count(a) == 1, (pr, kh, label, a)
            t = t.replace(a, b)
        out.setdefault(kh, []).append((label, t))
    return out


def eng_chandogya_raw(pr):
    """Müller's paragraphs keyed (khanda, n). A khanda heading missing from the transcription is detected by the
    paragraph number starting again at 1 (the khanda number is then advanced by one)."""
    out, kh, last_head, prev_n = {}, 0, None, 0
    for hs, n, t in ws_units(f"chandogya{pr}"):
        ks = [h for h in hs if h[1].startswith("KHANDA")]
        if not ks:
            continue
        head = ORD[ks[-1][0]]
        if head != last_head:
            kh, last_head = head, head
        elif n <= prev_n:
            kh += 1
        prev_n = n
        assert (kh, n) not in out, (pr, kh, n)
        out[(kh, n)] = t
    return out


def eng_mandukya():
    d = json.loads((SRC / "english" / "hume1921_mandukya.json").read_text(encoding="utf-8"))
    return {int(k): v for k, v in d["verses"].items()}


def eng_kena():
    """Müller, SBE 1 (1879), 'Talavakâra-upanishad': four khandas of 9, 5, 12 and 9 paragraphs."""
    out = {}
    for hs, n, t in ws_units("kena"):
        ks = [h for h in hs if h[1].startswith("KHANDA")]
        out[(ORD[ks[-1][0]], n)] = t
    counts = {k: max(x[1] for x in out if x[0] == k) for k in range(1, 5)}
    assert counts == {1: 9, 2: 5, 3: 12, 4: 9}, counts
    assert len(out) == 35
    return out


def eng_mundaka():
    """Müller, SBE 15 (1884), 'Mundaka-upanishad': mundaka, khanda, verse."""
    out, m = {}, 0
    for hs, n, t in ws_units("mundaka"):
        ms = [h for h in hs if h[1].startswith("MU")]
        ks = [h for h in hs if h[1].startswith("KHANDA")]
        if ms:
            m = ORD[ms[-1][0]]
        out[(m, ORD[ks[-1][0]], n)] = t
    counts = {(a, b): max(x[2] for x in out if x[:2] == (a, b)) for a in (1, 2, 3) for b in (1, 2)}
    assert counts == {(1, 1): 9, (1, 2): 13, (2, 1): 10, (2, 2): 11, (3, 1): 10, (3, 2): 11}, counts
    return apply_fixes("mundaka", out)


# --------------------------------------------------------------------------------------------
# Sanskrit for the Kena and Mundaka: Nirnaya Sagar 1925 print, typed from the page images (Devanagari),
# transliterated here letter by letter into IAST.
# --------------------------------------------------------------------------------------------
NS1925 = ("Isadyastottarasatopanisadah (108 Upanishads), ed. Vasudev Laxman Sharma Panshikar (Bombay: Nirnaya Sagar "
          "Press, 1925), typed from the page images of archive.org copy "
          "https://archive.org/details/kqhp-ishadi-ashtottara-shata-upanishad-edited-by-vasude")
NS1925_LIC = ("public domain in the US (published 1925); archive.org copy marked CC0 1.0; transcription made for this "
              "collection")
_DV_CONS = dict(zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलळवशषसह",
                    ["k", "kh", "g", "gh", "ṅ", "c", "ch", "j", "jh", "ñ", "ṭ", "ṭh", "ḍ", "ḍh", "ṇ", "t", "th", "d",
                     "dh", "n", "p", "ph", "b", "bh", "m", "y", "r", "l", "ḷ", "v", "ś", "ṣ", "s", "h"]))
_DV_VOW = dict(zip("अआइईउऊऋॠऌएऐओऔ", ["a", "ā", "i", "ī", "u", "ū", "ṛ", "ṝ", "ḷ", "e", "ai", "o", "au"]))
_DV_SIGN = dict(zip("ािीुूृॄॢेैोौ", ["ā", "i", "ī", "u", "ū", "ṛ", "ṝ", "ḷ", "e", "ai", "o", "au"]))
_DV_OTHER = {"ं": "ṃ", "ः": "ḥ", "ँ": "m̐", "ꣳ": "ṃ", "ऽ": "'", "ॐ": "oṃ", "।": "|", "॥": "||"}


def deva2iast(t):
    out, i = [], 0
    while i < len(t):
        c = t[i]
        if c in _DV_CONS:
            out.append(_DV_CONS[c])
            nxt = t[i + 1] if i + 1 < len(t) else ""
            if nxt == "्":
                i += 2
                continue
            if nxt in _DV_SIGN:
                out.append(_DV_SIGN[nxt])
                i += 2
                continue
            out.append("a")
        elif c in _DV_VOW:
            out.append(_DV_VOW[c])
        elif c in _DV_OTHER:
            out.append(_DV_OTHER[c])
        elif "०" <= c <= "९":
            out.append(str(ord(c) - ord("०")))
        elif c in "\u200c\u200d":
            pass
        else:
            assert not ("\u0900" <= c <= "\u097f"), (c, t)
            out.append(c)
        i += 1
    return "".join(out)


def load_svetasvatara():
    """GRETIL Svetasvataropanisad (input by S. H., proofread by John Manetta): verses SvetUp_a.v, one <lg> each."""
    s = gretil("sa_zvetAzvataropaniSad")
    s = s[s.find("<body"):]
    out = {}
    for m in re.finditer(r'<lg xml:id="SvetUp_(\d+)\.(\d+)">(.*?)</lg>', s, re.S):
        ls = [clean(x) for x in re.findall(r"<l>(.*?)</l>", m.group(3), re.S)]
        out[(int(m.group(1)), int(m.group(2)))] = lines_html(ls)
    counts = {a: max(k[1] for k in out if k[0] == a) for a in range(1, 7)}
    assert counts == {1: 16, 2: 17, 3: 21, 4: 22, 5: 14, 6: 23}, counts
    return out


def eng_svetasvatara():
    """Müller, SBE 15 (1884), transcribed from the page images (english/muller1884_svetasvatara.txt)."""
    out = {}
    for ln in (SRC / "english" / "muller1884_svetasvatara.txt").read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        ref, txt = ln.split("\t")
        a, v = ref.split(".")
        out[(int(a), int(v))] = txt
    assert len(out) == 113
    return out


def load_taittiriya():
    """Taittiriya Upanisad: the mula paragraphs (<p xml:id="TaittU_v.a.p">) of GRETIL's file with Samkara's commentary
    (data entry Ivan Andrijanic, after Ten Principal Upanisads with Samkarabhasya, Motilal Banarsidass 1964). The
    edition's anuvaka colophons in 1.1-1.2 and the stray reference numbers in 2.5.1 and 3.3.1 are left out."""
    s = gretil("sa_taittirIyopaniSad-zaMkarabhASya")
    s = s[s.find("<body"):]
    out = {}
    for ref, body in re.findall(r'<p xml:id="TaittU_(\d+\.\d+\.\d+)">(.*?)</p>', s, re.S):
        t = clean(re.sub(r"<[^>]+>", "", body))
        t = re.sub(r"\s*iti (?:śikṣādhyāye prathamo|dvitīyo) 'nuvā\w+ //\s*$", "", t)
        t = re.sub(r"\s*TaittU_[\d,.]+\s*//\s*$", "", t)
        t = re.sub(r"\s*\d+\s*//\s*$", "", t)
        v, a, p = (int(x) for x in ref.split("."))
        out.setdefault((v, a), []).append((p, t.strip()))
    assert len(out) == 31 and sum(len(x) for x in out.values()) == 51, (len(out), sum(len(x) for x in out.values()))
    return out


def eng_taittiriya():
    """Müller, SBE 15 (1884), pp. 45-69, transcribed from the page images (english/muller1884_taittiriya.txt):
    {(valli, anuvaka): [printed paragraphs]}."""
    out, cur = {}, None
    for ln in (SRC / "english" / "muller1884_taittiriya.txt").read_text(encoding="utf-8").splitlines():
        if ln.startswith("# ") or not ln.strip():
            continue
        if ln.startswith("## "):
            key = ln[3:].strip()
            cur = None if key == "invocation" else tuple(int(x) for x in key.split("."))
            if cur:
                out[cur] = []
            continue
        if cur:
            out[cur].append(ln.strip())
    assert len(out) == 31, len(out)
    return out


def load_ns1925(name):
    out = {}
    for ln in (SRC / "ns1925" / f"{name}.txt").read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        ref, txt = ln.split("\t")
        parts = [p.strip() for p in re.split(r"(?<=[।॥])\s+", txt) if p.strip()]
        out[ref] = "<br>".join(deva2iast(p) for p in parts)
    return out


# --------------------------------------------------------------------------------------------
# Brihadaranyaka (Kanva recension) on Items 994-999: Sanskrit and English
# --------------------------------------------------------------------------------------------
# kandikas per brahmana in the Kanva recension (Limaye and Vadekar 1958 = GRETIL = Müller's numbering)
BRIHAD_COUNTS = {1: [2, 7, 28, 17, 23, 3], 2: [20, 4, 6, 14, 19, 3], 3: [10, 13, 2, 2, 1, 1, 23, 12, 28],
                 4: [7, 4, 38, 25, 15, 3], 5: [1, 3, 1, 1, 4, 1, 1, 1, 1, 1, 1, 1, 4, 8, 1], 6: [14, 16, 13, 28, 4]}
# bold blocks of the GRETIL file that repeat words of the mula as lemmata of the commentary
BRIHAD_GRETIL_DUP = {"yajamānaṃ devāḥ, darvīṃ pitaro 'nvāyattāḥ // 9 //",
                     "jāta eva na jāyate ko nv enaṃ janayet punaḥ |",
                     "vijñānam ānandaṃ brahma rātir dātuḥ parāyaṇam ||"}


def load_brihadaranyaka():
    """Brihadaranyaka Upanisad, Kanva recension: the mula (bold) text of GRETIL's file with the commentary ascribed to
    Samkara, {(adhyaya, brahmana, kandika): [lines]}. A kandika closes at its reference 'BrhUp_a,b.k'; the verses of
    3.9.28 carry 'BrhUp_3,9.28:1' to ':8' and are kept together as 3.9.28. Brahmana and adhyaya colophons and three
    bold blocks that only repeat words of the mula inside the commentary are skipped."""
    s = gretil("sa_bRhadAraNyakopaniSadkANva-recension-comm")
    out, buf, skipped = {}, [], []
    for tag, body in re.findall(r'<(hi|lg|l) rend="bold">(.*?)</\1>', s, re.S):
        txt = re.sub(r"</?(p|hi|lg|l)[^>]*>", "\n", body)
        ls = [clean(x) for x in txt.split("\n")]
        ls = [x for x in ls if x]
        if not ls:
            continue
        joined = " ".join(ls)
        r = re.search(r"(\|\||\||//)\s*BrhUp_(\d+),(\d+)\.(\d+)(?::(\d+))?\s*(\|\||//)", joined)
        if not r:
            if joined in BRIHAD_GRETIL_DUP or (re.match(r"(// )?(oṃ )?(iti|atha) ", joined) and len(joined) < 110
                                               and re.search(r"br[āa]hmaṇ|dhyāy", joined)):
                skipped.append(joined)
                continue
            buf.extend(ls)               # first part of a kandika entered as several blocks (5.13.4)
            continue
        key = (int(r.group(2)), int(r.group(3)), int(r.group(4)))
        close = "||" if r.group(1) == "|" else r.group(1)
        ls[-1] = re.sub(r"\s*(\|\||\||//)\s*BrhUp_\d+,\d+\.\d+(:\d+)?\s*(\|\||//)", " " + close, ls[-1])
        buf.extend(ls)
        if r.group(5):                   # a verse of 3.9.28
            out.setdefault(key, []).extend(buf)
        else:
            assert key not in out, key
            out[key] = buf
        buf = []
    assert not buf, buf
    assert len(skipped) == 43, len(skipped)
    for adh, counts in BRIHAD_COUNTS.items():
        for br, n in enumerate(counts, start=1):
            have = sorted(k for a, b, k in out if (a, b) == (adh, br))
            assert have == list(range(1, n + 1)), (adh, br, have)
    assert len(out) == sum(sum(c) for c in BRIHAD_COUNTS.values()) == 435, len(out)
    return out


# editorial marks of the GRETIL file inside the mula, removed (listed in the entry notes)
BRIHAD_GRETIL_FIXES = {
    (2, 1, 19): ("kumāro add. vā", "kumāro vā"),
    (3, 8, 8): (" (VAR for agātram: amātram)", ""),
    (3, 9, 26): ("lokā add. aṣṭau", "lokā aṣṭau"),
    (4, 3, 7): ("atikrāmati add. mṛtyo", "atikrāmati mṛtyo"),
}


# The GRETIL e-text breaks off in the middle of 4.4.22 (after 'pravrajanti'); the manuscript (Item 997 fol. 8r) and
# Müller's English have the whole paragraph. The missing half is typed from the Nirnaya Sagar print of 1925 (p. 107)
# into ns1925/brihad_4_4_22.txt and joined on here.
BRIHAD_SUPPLEMENT = {(4, 4, 22): ("pravrajanti ||", "brihad_4_4_22", "4.4.22b")}


def brihad_sanskrit():
    """{(adhyaya, brahmana, kandika): html} with the four editorial marks removed and 4.4.22 completed."""
    out = {}
    for key, lines in load_brihadaranyaka().items():
        t = lines_html(lines)
        if key in BRIHAD_GRETIL_FIXES:
            a, b = BRIHAD_GRETIL_FIXES[key]
            assert t.count(a) == 1, (key, a)
            t = t.replace(a, b)
        if key in BRIHAD_SUPPLEMENT:
            tail, name, ref = BRIHAD_SUPPLEMENT[key]
            assert t.endswith(tail), (key, t[-40:])
            t = t[:-len(" ||")] + "<br>" + load_ns1925(name)[ref]
        out[key] = t
    return out


# English: F. Max Müller, SBE 15 (1884), pp. 73-227, in the transcription published by sacred-texts.com (J. B. Hare),
# one file per brahmana (sbe15053.htm - sbe15099.htm). sacred-texts.com refuses automated requests, so the files were
# taken from the Internet Archive's Wayback Machine copies of 2015-2016 (cached in english/sbe15_wayback/, with the
# snapshot addresses in fetch_log.tsv). Every word was compared with the archive.org OCR of two copies of the printed
# book; the slips found are corrected below, each checked on the printed page.
ST_WAYBACK = "http://web.archive.org/web/2015id_/http://www.sacred-texts.com/hin/sbe15/"
ST_SOURCE_FIXES = {
    # paragraph numbers lost or misread in the transcription (printed: '8. 'And as', '3. 'Yâgñavalkya,' he said',
    # '1. This is indeed')
    61: [("<p>8., And as the sounds", "<p>8. 'And as the sounds")],
    64: [("<p>1. 'Y&acirc;<I>g</I><I>&ntilde;</I>avalkya, he said,", "<p>3. 'Y&acirc;<I>g</I><I>&ntilde;</I>avalkya,' he said,")],
    89: [("<p>This is indeed the highest penance, if a man, laid up", "<p>1. This is indeed the highest penance, if a man, laid up")],
    # words
    54: [("And if ever anyone tries", "And if ever any one tries")],
    56: [("imperishable one, I then, verily", "imperishable one,' then, verily")],
    72: [("whose mind is light.--the principle", "whose mind is light,--the principle")],
    75: [("hastens back again as be came", "hastens back again as he came")],
    79: [("(the visible Brahman) is full}", "(the visible Brahman) is full.")],
}
BRIHAD_VAMSA = ((2, 6), (4, 6), (6, 5))       # lineages: the teachers are numbered inside Müller's paragraphs


def st_html(n):
    p = SRC / "english" / "sbe15_wayback" / f"sbe15{n:03d}.htm"
    if not p.exists():
        import time
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(fetch(ST_WAYBACK + f"sbe15{n:03d}.htm"))
        time.sleep(1.5)
    return p.read_text(encoding="latin-1")


def st_blocks(n):
    """Printed paragraphs of one sacred-texts chapter file, in order: [(kind, label, html, continues)].
    kind 'H' = heading, 'P' = paragraph; label = the number the paragraph opens with, if any; continues = the
    transcription marks the paragraph as running on from the previous printed page."""
    t = st_html(n)
    for a, b in ST_SOURCE_FIXES.get(n, []):
        assert t.count(a) == 1, (n, a, t.count(a))
        t = t.replace(a, b)
    mark = "at sacred-texts.com</FONT></P>"
    t = t[t.index(mark) + len(mark):]
    t = re.sub(r'<HR>\s*<CENTER>\s*<A HREF="[^"]*">Next:.*', "", t, flags=re.S)        # navigation at the foot
    cut = t.find('<H3 ALIGN="CENTER">Footnotes</H3>')          # footnotes: from their heading to the end of the file,
    if cut >= 0:                                               # or (6.1 only) to the page on which the text resumes
        nxt = t.index('<p><a name="page_203">', cut) if n == 94 else len(t)
        t = t[:cut] + t[nxt:]
    t = re.sub(r'<P><A NAME="fn_\d+">.*?</[Pp]>', "", t, flags=re.S)      # footnotes without a heading (6.1, end)
    t = re.sub(r'(&nbsp;|\s)*<A NAME="fr_\d+"></A><A HREF="[^"]*#fn_\d+"><FONT SIZE="1">\d+</FONT></A>', "", t)
    t = re.sub(r'<a name="page_\w+"><font[^>]*>p\. \w+</font></A>', "\n", t)
    t = re.sub(r'<span class="contnote">.*?</span>', "[[CONT]]", t, flags=re.S)
    t = re.sub(r"<I>(.*?)</I>", r"[[EM]]\1[[/EM]]", t, flags=re.S | re.I)
    t = re.sub(r"<h([1-4])[^>]*>(.*?)</h\1>", lambda m: "\n[[H]]" + re.sub(r"\s+", " ", m.group(2)) + "\n", t,
               flags=re.S | re.I)
    t = re.sub(r"<br\s*/?>", "[[BR]]", t, flags=re.I)
    t = re.sub(r"</p>|<p[^>]*>|<hr[^>]*>", "\n", t, flags=re.I)
    t = htmlmod.unescape(re.sub(r"<[^>]+>", "", t)).replace("\xa0", " ")
    out = []
    for ln in t.split("\n"):
        ln = re.sub(r"\s+", " ", ln).strip()
        if not ln:
            continue
        if ln.startswith("[[H]]"):
            out.append(("H", None, ln[5:].replace("[[EM]]", "").replace("[[/EM]]", "").strip(), False))
            continue
        cont = ln.startswith("[[CONT]]")
        ln = ln.replace("[[CONT]]", "").strip()
        m = re.match(r"^(\d[\d ]*)\.(?:\s+|(?=[A-Z]))(.*)$", ln)     # '2 1.' is 21; '1.The' after a footnote mark
        lab = m.group(1).replace(" ", "") if m else None
        txt = m.group(2) if m else ln
        txt = re.sub(r"\s*\[\[BR\]\]\s*", "<br>", txt).replace("[[EM]]", "<em>").replace("[[/EM]]", "</em>")
        txt = txt.replace("--", "—")
        out.append(("P", lab, txt, cont))
    return out


def eng_brihadaranyaka():
    """Müller's Brihadaranyaka: {(adhyaya, brahmana): [(label, html), ...]} with his printed paragraph numbers.
    A numbered printed paragraph opens a new unit when its number is the next one expected; other numbers (the slokas
    inside 3.9.28, the teachers in the three lineages) stay in the text. Printed paragraphs without a number are joined
    to the unit before them, with a line break, or with a space where the sentence runs on over a page break.
    Returns also the unnumbered lines that stand before a first paragraph (the invocation before 3.1.1)."""
    out, loose, adh, br = {}, [], 0, 0
    for n in range(53, 100):
        if n == 98:
            continue                     # a later text of Hume's 6.4 added by the transcriber: not used (see eng_hume_brihad)
        cur = None
        for kind, lab, txt, cont in st_blocks(n):
            if kind == "H":
                hm = re.match(r"^(" + "|".join(ORD) + r")\s+(ADHY|BR)", txt, re.I)
                if hm and hm.group(2).upper() == "ADHY":
                    adh, br = ORD[hm.group(1).upper()], 0
                elif hm:
                    br, cur = ORD[hm.group(1).upper()], None
                continue
            paras = out.setdefault((adh, br), [])
            new = lab is not None and int(lab) == len(paras) + 1
            if new and (adh, br) in BRIHAD_VAMSA:
                new = bool(re.match(r"(Now follows|from |The same as far)", txt))
            if new:
                cur = [lab, txt]
                paras.append(cur)
            elif cur is None:
                loose.append(((adh, br), txt))
            else:
                piece = (lab + ". " if lab else "") + txt
                cur[1] += (" " if cont or piece[:1].islower() else "<br>") + piece
    return {k: [(l, t) for l, t in v] for k, v in out.items()}, loose

def eng_hume_brihad():
    """R. E. Hume's English (1921) for the paragraphs of adhyaya 6 that Müller did not translate in full:
    {(brahmana, kandika): html} for 6.4.1-28 (Müller left nine of them in Sanskrit) and 6.2.13 (he left one sentence
    in Sanskrit, in a footnote). Transcribed from the page images of the 1921 print (see 'method' in the file)."""
    d = json.loads((SRC / "english" / "hume1921_brihad.json").read_text(encoding="utf-8"))
    out = {tuple(int(x) for x in k.split(".")[1:]): v for k, v in d["paragraphs"].items()}
    assert sorted(out) == [(2, 13)] + [(4, k) for k in range(1, 29)], sorted(out)[:3]
    return out


# ---- finding the words read on a page in the edition text ----
_SKEL = {}
for _a, _b in (("aā", "a"), ("iī", "i"), ("uū", "u"), ("ṛṝr", "r"), ("ḷl", "l"), ("e", "e"), ("o", "o"), ("k", "k"),
               ("g", "g"), ("c", "c"), ("j", "j"), ("tṭ", "t"), ("dḍ", "d"), ("p", "p"), ("bv", "v"), ("y", "y"),
               ("h", "h"), ("ṅñṇnmṃ", "n"), ("śṣs", "s")):
    for _c in _a:
        _SKEL[_c] = _b


def brihad_skel(t):
    """Letters of a Sanskrit string reduced for matching, with the position of each kept letter. The manuscript and the
    edition differ in sandhi spelling, class nasals and anusvara, sibilants, b/v and doubled consonants, and a reading
    may miss a vowel length; none of that matters for finding a place, so those differences are folded together."""
    out, pos = [], []
    for i, ch in enumerate(re.sub(r"<[^>]+>", lambda m: " " * len(m.group(0)), t).lower()):
        c = _SKEL.get(ch)
        if c and (not out or out[-1] != c):
            out.append(c)
            pos.append(i)
    return "".join(out), pos


def brihad_index(sa, adh):
    """The edition text of one adhyaya as one skeleton string; owner[i] = index (in order) of the kandika a letter
    belongs to. Returns (keys in order, skeleton, owner, first letter of each kandika)."""
    keys = sorted(k for k in sa if k[0] == adh)
    skel, owner, starts = [], [], []
    for n, k in enumerate(keys):
        s, _ = brihad_skel(sa[k])
        starts.append(len(owner))
        skel.append(s)
        owner.extend([n] * len(s))
    return keys, "".join(skel), owner, starts


def _sellers(q, t):
    """Edit distance of q against every place in t where q could end (start free): array of length len(t)+1."""
    import numpy as np
    tq = np.frombuffer(t.encode("ascii"), dtype=np.uint8)
    ar = np.arange(len(t) + 1)
    prev = np.zeros(len(t) + 1, dtype=np.int64)
    for i, ch in enumerate(q, 1):
        cur = np.empty(len(t) + 1, dtype=np.int64)
        cur[0] = i
        cur[1:] = np.minimum(prev[:-1] + (tq != ord(ch)), prev[1:] + 1)
        prev = np.minimum.accumulate(cur - ar) + ar
    return prev


def brihad_locate(words, skel, near, side):
    """Find words read on a page in the skeleton text of the adhyaya. side 'end': the place where the words end;
    side 'start': the place where they begin. Returns (place, distance, letters, rivals). The place is the one with
    the smallest edit distance; 'rivals' counts other places that match as well (within two letters), and when
    there are any the one nearest to 'near' is taken, so a reading must be long enough to have no rival where that
    matters (the importer checks this for every page end)."""
    import numpy as np
    q, _ = brihad_skel(words)
    assert len(q) >= 12, words
    d = _sellers(q, skel) if side == "end" else _sellers(q[::-1], skel[::-1])
    best = int(d.min())
    assert best <= max(3, len(q) * 0.2), ("not found", words[:40], best, len(q))
    ok = np.where(d <= best + 2)[0]
    groups = []                      # runs of neighbouring places count as one
    for j in ok:
        if groups and j - groups[-1][-1] <= len(q) // 2:
            groups[-1].append(int(j))
        else:
            groups.append([int(j)])
    places = [min(g, key=lambda j: (d[j], j)) for g in groups]
    if side == "start":
        places = [len(skel) - j for j in places]
    place = min(places, key=lambda j: abs(j - near))
    return place, best, len(q), len(places) - 1


# --------------------------------------------------------------------------------------------
# Mapping (all readings checked on the images; see mapping_notes_869.txt)
# --------------------------------------------------------------------------------------------
# (chapter, first verse, last verse, pages, note)
ISA_MAP = [
    (None, 1, 9, ["f01v"],
     "fol. 1v (11 lines): after 'śrīgaṇeśāya namaḥ' and the invocation 'oṃ pūrṇam adaḥ ... oṃ śāntiḥ 3' (lines 1-2), "
     "verse 1 begins in line 2 ‹oṃ īśāvāsyam idaṃ sarvaṃ›; verse 9 ends in line 11 ‹ya u vidyāyāṃ ratāḥ›. "
     "The manuscript does not number the verses; each was found by reading its words on the image."),
    (None, 10, 18, ["f01v", "f02r"],
     "Verse 10 begins at the end of fol. 1v line 11 ‹anyad evāhu-› and goes on at fol. 2r line 1 ‹-r vidyayā›; "
     "verses 11-18 fill fol. 2r lines 1-10 (verse 18 ends ‹bhūyiṣṭhāṃ te nama uktiṃ vidhema›), followed in line 10 by "
     "a colophon beginning ‹iti yajurvedasaṃhitāyāṃ› and ending ‹'dhyāyaḥ›. The order of verses 9-14 on the page is "
     "the Kāṇva order printed here. Checked on the image."),
]

KATHA_MAP = {
    1: [(1, 2, ["f03v"], "fol. 3v line 11: after the Kena colophon and the invocation 'oṃ saha nāv avatu ... śāntiḥ 3', "
                         "verse 1 begins ‹uśan ha vai vājaśravasaḥ›; verse 2 ‹taṃ ha kumāraṃ santaṃ› in line 12. The manuscript "
                         "omits the closing words of verse 2, 'so 'manyata'."),
        (3, 13, ["f03v", "f04r"], "Verse 3 begins at the end of fol. 3v line 12 ‹pītodakā jagdhatṛṇā› and ends at fol. 4r line 1 "
                                  "‹nirindriyāḥ ... tā dadat›; verses 4-13 follow on fol. 4r to line 12 ‹etad dvitīyena vṛṇe vareṇa›."),
        (14, 24, ["f04r", "f04v"], "Verse 14 begins at the end of fol. 4r line 12 ‹pra te bravīmi› and ends at fol. 4v line 1 "
                                   "‹nihitaṃ guhāyām›; verses 15-24 follow on fol. 4v to line 13 ‹kāmabhājaṃ karomi›."),
        (25, 29, ["f04v", "f05r"], "Verse 25 begins at the end of fol. 4v line 13 ‹ye ye kāmā durlabhā› and ends at fol. 5r line 2 "
                                   "‹maraṇaṃ mānuprākṣīḥ›; verses 26-29 follow, and the red colophon ‹iti prathamādhyāye prathamavallī› "
                                   "stands in fol. 5r lines 6-7."),
        ],
    2: [(1, 5, ["f05r"], "fol. 5r line 7: after the colophon of the first vallī, verse 1 begins ‹anyac chreyo 'nyad utaiva preyaḥ›; "
                         "verse 5 ends in line 12 ‹andhenaiva nīyamānā yathāndhāḥ›."),
        (6, 16, ["f05r", "f05v"], "Verse 6 begins at the end of fol. 5r line 12 ‹na sāṃparāyaḥ› and ends at fol. 5v line 1 ‹-dyate me›; "
                                  "verses 7-16 follow on fol. 5v to line 12 ‹yo yad icchati tasya tat›."),
        (17, 25, ["f05v", "f06r"], "Verse 17 begins at the end of fol. 5v line 12 ‹etad ālambanam› and ends at fol. 6r line 1 "
                                   "‹brahmaloke mahīyate›; verses 18-25 follow, and the red colophon ‹iti prathamādhyāye dvitīyavallī› "
                                   "stands in fol. 6r lines 8-9."),
        ],
    3: [(1, 4, ["f06r"], "fol. 6r line 9: verse 1 begins ‹ṛtaṃ pibantau›; verse 4 ends in line 12 ‹bhoktety āhur manīṣiṇaḥ›."),
        (5, 17, ["f06r", "f06v"], "Verse 5 begins at the end of fol. 6r line 12 ‹yas tv avijñānavān bhavaty ayuktena› and ends at fol. 6v "
                                  "line 1 ‹sāratheḥ›; verses 6-17 follow on fol. 6v to line 12 ‹tad ānantyāya kalpata iti›, then the "
                                  "colophon ‹iti prathamādhyāye tṛtīyavallī›."),
        ],
    4: [(1, 12, ["f06v", "f07r"], "Verse 1 begins at the end of fol. 6v line 12 ‹parāñci› and ends at fol. 7r line 2 ‹amṛtatvam icchan›; "
                                  "verses 2-12 follow on fol. 7r to line 12 ‹etad vai tat›."),
        (13, 15, ["f07r", "f07v"], "Verse 13 begins at the end of fol. 7r line 12 ‹aṅguṣṭhamātraḥ puruṣo jyotir ivādhūmakaḥ› and ends at "
                                   "fol. 7v line 1 ‹sa evādya sa u śvaḥ etad vai tat›; verses 14-15 follow, and the colophon "
                                   "‹iti dvitīyādhyāye prathamavallī› stands in fol. 7v lines 2-3."),
        ],
    5: [(1, 10, ["f07v"], "fol. 7v line 3: verse 1 begins ‹puram ekādaśadvāram›; verse 10 ends in line 13 ‹pratirūpo bahiś ca›. "
                          "In verse 6 the word 'gautama' is added in the right margin."),
        (11, 15, ["f07v", "f08r"], "Verse 11 begins at the end of fol. 7v line 13 ‹sūryo yathā sarvalokasya cakṣuḥ› and ends at fol. 8r "
                                   "line 1 ‹bāhyadoṣaiḥ›; verses 12-15 follow, and the red colophon ‹dvitīyavallī› stands in fol. 8r line 6."),
        ],
    6: [(1, 8, ["f08r"], "fol. 8r line 6: verse 1 begins ‹ūrdhvamūlo 'vākśākhaḥ›; verse 8 ends in line 13 ‹amṛtatvaṃ ca gacchati›."),
        (9, 18, ["f08r", "f08v"], "Verse 9 begins at the end of fol. 8r line 13 ‹na saṃdṛśe tiṣṭhati rūpam› and ends at fol. 8v line 1 "
                                  "‹na cakṣuṣā paśyati›; verses 10-18 follow to line 10 ‹yo vid adhyātmam eva›, then a red colophon "
                                  "closing the Katha (‹iti dvitīya[...] samāptaḥ paramānanda›)."),
        ],
}

PRASNA_MAP = {
    1: [(1, 8, ["f08v", "f09r"], "Question 1, paragraph 1 begins at fol. 8v line 12 ‹oṃ sukeśā ca bhāradvājaḥ› (after the invocation "
                                 "'oṃ saha nāv avatu ... śāntiḥ' in line 11) and ends at fol. 9r line 1 ‹pippalādam upasannāḥ›; "
                                 "paragraphs 2-8 follow on fol. 9r to line 10 ‹udayaty eṣa sūryaḥ›."),
        (9, 16, ["f09r", "f09v"], "Paragraph 9 begins at fol. 9r line 10 ‹saṃvatsaro vai prajāpatiḥ› and ends at fol. 9v line 1 "
                                  "‹eṣa ha vai rayir yaḥ pitṛyāṇaḥ›; paragraphs 10-16 follow to line 9 ‹na māyā ceti›, marked ‹||1||›."),
        ],
    2: [(1, 2, ["f09v"], "fol. 9v lines 9-12: paragraph 1 begins ‹atha hainaṃ bhārgavo vaidarbhiḥ›; paragraph 2 ends in line 12 "
                         "‹vidhārayāmaḥ›."),
        (3, 13, ["f09v", "f10r"], "Paragraph 3 begins at fol. 9v line 12 ‹tān variṣṭhaḥ prāṇa uvāca› and ends at fol. 10r line 1 "
                                  "‹te 'śraddadhānā babhūvuḥ›; paragraphs 4-13 follow to line 12 ‹vidhehi na iti›. Verse 9 stands on fol. 10r "
                                  "lines 7-8 ‹indras tvaṃ prāṇa tejasā rudro 'si parirakṣitā› ... ‹jyotiṣāṃ patiḥ›; its Sanskrit is not "
                                  "shown here because the GRETIL e-text gives the commentary's paraphrase in place of the verse. The scribe then adds a "
                                  "short sentence ending ‹prāṇāyanam arhati› that is not in the edition, the number ‹||2||› and a red "
                                  "colophon ending ‹praśnopaniṣadi prathamo 'dhyāyaḥ› (lines 12-13)."),
        ],
    3: [(1, 12, ["f10r", "f10v"], "Paragraph 1 begins at fol. 10r line 13 ‹atha hainaṃ kausalyaś cāśvalāyanaḥ› and ends at fol. 10v "
                                  "line 2 ‹katham adhyātmam iti›; paragraphs 2-12 follow on fol. 10v to line 13 "
                                  "‹vijñāyāmṛtam aśnuta iti›, marked ‹||3||›."),
        ],
    4: [(1, 7, ["f10v", "f11r"], "Paragraph 1 begins at the end of fol. 10v line 13 ‹atha ha› and goes on at fol. 11r line 1 "
                                 "‹hainaṃ sauryāyaṇī gārgyaḥ›, ending in line 2; paragraphs 2-7 follow on fol. 11r to line 12 "
                                 "‹para ātmani saṃpratiṣṭhate›."),
        (8, 11, ["f11r", "f11v"], "Paragraph 8 begins at the end of fol. 11r line 12 ‹pṛthivī ca› and ends at fol. 11v line 5 "
                                  "‹prāṇaś ca vidhārayitavyaṃ ca›; paragraphs 9-11 follow to line 8 ‹sarvam evāviveśeti›, marked ‹||4||›, "
                                  "and the colophon ‹dvitīyo 'dhyāyaḥ›."),
        ],
    5: [(1, 3, ["f11v"], "fol. 11v line 8: paragraph 1 begins ‹atha hainaṃ śaibyaḥ satyakāmaḥ›; paragraph 3 ends in line 12 "
                         "‹mahimānam anubhavati›."),
        (4, 7, ["f11v", "f12r"], "Paragraph 4 begins at the end of fol. 11v line 12 ‹atha yadi dvimātreṇa› and ends at fol. 12r line 1 "
                                 "‹punar āvartate›; paragraphs 5-7 follow to line 6 ‹abhayaṃ paraṃ ceti›, marked ‹||5||›."),
        ],
    6: [(1, 4, ["f12r"], "fol. 12r line 6: paragraph 1 begins ‹atha hainaṃ sukeśā bhāradvājaḥ›; paragraph 4 ends in line 13 "
                         "‹lokeṣu ca nāma ca›."),
        (5, 8, ["f12r", "f12v"], "Paragraph 5 begins at fol. 12r line 13 ‹sa yathemā nadyaḥ syandamānāḥ› and ends at fol. 12v line 3 "
                                 "‹tad eṣa ślokaḥ›; paragraphs 6-8 follow to line 6 ‹namaḥ paramaṛṣibhyaḥ›, then the colophon "
                                 "‹iti śrī pippalādātharvaṇaśākhāyāṃ praśnopaniṣat samāptā ||6||› (lines 6-7)."),
        ],
}

AITAREYA_MAP = [  # (first verse, last verse, pages, note) -- item 1216
    ("1.1.1", "1.1.3", ["f01v"], "fol. 1v (7 lines): after 'śrīgaṇeśāya namaḥ' 1.1.1 begins in line 1 ‹oṃ ātmā vā idam eka "
                                 "evāgra āsīt›; 1.1.3 ends in line 5 ‹samuddhṛtyāmūrchayat›."),
    ("1.1.4", "1.2.2", ["f01v", "f02r"], "1.1.4 begins at fol. 1v line 5 ‹tam abhyatapat› and ends at fol. 2r line 4 ‹retasa "
                                         "āpaḥ ||1||›; 1.2.1 follows to line 7 ‹annam adāmeti›; 1.2.2 begins in line 7 "
                                         "‹tābhyo gām ānayat› and is completed in two lines added in the lower margin "
                                         "‹... na vai no 'yam alam iti›."),
    ("1.2.3", "1.2.4", ["f02v"], "fol. 2v line 1 ‹[tā]bhyaḥ puruṣam ānayat› (1.2.3) to line 6 ‹śiśnaṃ prāviśan› (end of 1.2.4)."),
    ("1.2.5", "1.3.3", ["f02v", "f03r"], "1.2.5 begins at fol. 2v line 6 ‹tam aśanāpipāse› and ends at fol. 3r line 2 "
                                         "‹bhavataḥ ||2||›; 1.3.1-1.3.3 follow to line 6 ‹haivānnam atrapsyat›."),
    ("1.3.4", "1.3.9", ["f03r", "f03v"], "1.3.4 begins at fol. 3r line 6 ‹tat prāṇenājighṛkṣat› and ends at fol. 3v line 1 "
                                         "‹atrapsyat›; 1.3.5-1.3.9 follow to line 7."),
    ("1.3.10", "1.3.11", ["f03v", "f04r"], "1.3.10 begins at the end of fol. 3v line 7 ‹tad apāne-› and ends at fol. 4r "
                                           "line 1 ‹yad vāyuḥ›; 1.3.11 follows to line 5 ‹atha ko 'ham iti›."),
    ("1.3.12", "1.3.14", ["f04r", "f04v"], "1.3.12 begins at fol. 4r line 5 ‹sa etam eva sīmānaṃ› and ends at fol. 4v "
                                           "line 1 ‹iti›; 1.3.13-1.3.14 follow to line 4 ‹parokṣapriyā iva hi devāḥ ||3||›. "
                                           "Some words in fol. 4v line 1 are covered in yellow (a scribal correction)."),
    ("2.1", "2.1", ["f04v"], "fol. 4v line 4: ‹apakrāmantu garbhiṇyaḥ› (Müller: 'Let the women who are with child move "
                             "away!'; not in the GRETIL text), then 2.1 ‹puruṣe ha vā ayam ādito garbho bhavati› to line 7 "
                             "‹tad asya prathamaṃ janma›."),
    ("2.2", "2.4", ["f04v", "f05r"], "2.2 begins at fol. 4v line 7 ‹tat striyā ātmabhūyaṃ gacchati› and ends at fol. 5r "
                                     "line 1 ‹bhāvayati›; 2.3-2.4 follow to line 6 ‹tad asya tṛtīyaṃ janma›."),
    ("2.5", "3.1", ["f05r", "f05v"], "2.5 begins at fol. 5r line 6 ‹tad uktam ṛṣiṇā› and ends at fol. 5v line 2 ‹vāmadeva "
                                     "evam uvāca›; 2.6 follows to line 4 ‹samabhavat samabhavat ||4||›; then ‹yathāsthānaṃ "
                                     "garbhiṇyaḥ› (Müller: 'Let the women go back to their place.'; not in the GRETIL text) "
                                     "and 3.1 ‹ko 'yam ātmeti› to line 6 ‹vijānāti›."),
    ("3.2", "3.2", ["f05v", "f06r"], "3.2 begins at fol. 5v line 6 ‹yad etad dhṛdayaṃ› and ends at fol. 6r line 2 "
                                     "‹nāmadheyāni bhavanti›."),
    ("3.3", "3.4", ["f06r", "f06v", "f07r"], "3.3 begins at fol. 6r line 2 ‹eṣa brahmaiṣa indra› and runs to line 7 ‹prajñā "
                                             "pratiṣṭhā›; fol. 6v lines 1-6 hold the opening of a Narayanopanisad copied by "
                                             "mistake and covered in yellow; 3.3 ends at fol. 6v line 6 ‹prajñānaṃ brahma›; "
                                             "3.4 runs from line 6 ‹sa etena prajñenātmanā› to fol. 7r line 1 ‹samabhavat "
                                             "samabhavat ||5||›, followed by the closing prayer and the colophon."),
]

CHANDOGYA6_MAP = [  # (khanda, first, last, pages, note) -- item 1213
    (1, 1, 4, ["f01v"], "fol. 1v (9 lines): after 'śrīgaṇeśāya namaḥ' and the invocation 'oṃ āpyāyantu mamāṅgāni ...' (lines 1-4), "
                        "paragraph 1 begins in line 4 ‹hariḥ oṃ śvetaketur hāruṇeya āsa›; paragraph 4 ends in line 9 ‹mṛttikety eva satyaṃ›."),
    (1, 5, 7, ["f01v", "f02r"], "Paragraph 5 begins at the end of fol. 1v line 9 ‹yathā somyaikena lohamaṇinā› and ends at fol. 2r line 1 "
                                "‹loham ity eva satyaṃ›; paragraphs 6-7 follow to line 4 ‹tathā somyeti hovāca›, marked ‹||1||›."),
    (2, 1, 3, ["f02r"], "fol. 2r lines 4-9: paragraph 1 begins ‹sad eva somyedam agra āsīt›; paragraph 3 ends ‹tad adhy āpo jāyante›. "
                        "Some words in line 7 are covered in yellow (a scribal deletion)."),
    (2, 4, 4, ["f02r", "f02v"], "Paragraph 4 begins at the end of fol. 2r line 9 ‹tā āpa aikṣanta› and ends at fol. 2v line 1 "
                                "‹annādyaṃ jāyate›, marked ‹||2||›."),
    (3, 1, 4, ["f02v"], "fol. 2v lines 1-6: paragraph 1 begins ‹teṣāṃ khalv eṣāṃ bhūtānāṃ›; paragraph 4 ends ‹tan me vijānīhīti›, "
                        "marked ‹||3||›."),
    (4, 1, 2, ["f02v"], "fol. 2v lines 6-9: paragraph 1 begins ‹yad agne rohitaṃ rūpaṃ›; paragraph 2 ends ‹trīṇi rūpāṇīty eva satyaṃ›."),
    (4, 3, 7, ["f02v", "f03r"], "Paragraph 3 begins at fol. 2v line 9 ‹yac candramaso rohitaṃ rūpaṃ› and ends at fol. 3r line 1 "
                                "‹trīṇi rūpāṇīty eva satyaṃ›; paragraphs 4-7 follow to line 8 ‹tan me vijānīhīti›, marked ‹||4||›."),
    (5, 1, 1, ["f03r"], "fol. 3r lines 8-9: ‹annam aśitaṃ tredhā vidhīyate› ... ‹yo 'ṇiṣṭhas tan manaḥ›."),
    (5, 2, 4, ["f03r", "f03v"], "Paragraph 2 begins at the end of fol. 3r line 9 ‹āpaḥ pītās tredhā vidhīyante› and ends at fol. 3v line 1 "
                                "‹sa prāṇaḥ›; paragraphs 3-4 follow to line 4 ‹tathā somyeti hovāca›, marked ‹||5||›."),
    (6, 1, 5, ["f03v"], "fol. 3v lines 4-8: paragraph 1 begins ‹dadhnaḥ somya mathyamānasya›; paragraph 5 ends ‹tathā somyeti hovāca›, "
                        "marked ‹||6||›."),
    (7, 1, 1, ["f03v"], "fol. 3v lines 8-10: ‹ṣoḍaśakalaḥ somya puruṣaḥ› ... ‹na pibato vicchetsyata iti›."),
    (7, 2, 6, ["f03v", "f04r"], "Paragraph 2 begins at the end of fol. 3v line 10 ‹sa ha pañcadaśāhāni nāśa› and ends at fol. 4r line 1 "
                                "‹na vai mā pratibhānti bho iti› (the words 'sa hovāca' are added in the top margin of fol. 4r); "
                                "paragraphs 3-6 follow to line 7 ‹vijajñāv iti vijajñāv iti›, marked ‹||7||›."),
    (8, 1, 5, ["f04r", "f04v"], "Paragraph 1 begins at fol. 4r line 8 ‹uddālako hāruṇiḥ śvetaketuṃ putram uvāca› and ends at fol. 4v "
                                "line 1 ‹apīto bhavati›; paragraphs 2-5 follow to line 10 ‹nedam amūlaṃ bhaviṣyatīti›."),
    (8, 6, 7, ["f04v", "f05r"], "Paragraph 6 begins at the end of fol. 4v line 10 ‹tasya kva mūlaṃ syād anyatrādbhyaḥ› and ends at fol. 5r "
                                "line 3 ‹parasyāṃ devatāyāṃ› (words left out in fol. 5r line 1 are supplied in the top margin); "
                                "paragraph 7 follows to line 4, marked ‹||8||›."),
    (9, 1, 3, ["f05r"], "fol. 5r lines 4-8: paragraph 1 begins ‹yathā somya madhu madhukṛtaḥ›; paragraph 3 ends "
                        "‹yad yad bhavanti tad ābhavanti›."),
    (9, 4, 4, ["f05r", "f05v"], "Paragraph 4 begins at fol. 5r line 8 ‹sa ya eṣo 'ṇimaitadātmyam› and ends at fol. 5v line 1 "
                                "‹tathā somyeti hovāca›, marked ‹||9||›."),
    (10, 1, 3, ["f05v"], "fol. 5v lines 1-6: paragraph 1 begins ‹imāḥ somya nadyaḥ›; paragraph 3 ends ‹tathā somyeti hovāca›, "
                         "marked ‹||10||›."),
    (11, 1, 2, ["f05v"], "fol. 5v lines 6-9: paragraph 1 begins ‹asya somya mahato vṛkṣasya›; paragraph 2 ends ‹sarvaḥ śuṣyati›. "
                         "Müller ends his paragraph 2 with 'In exactly the same manner, my son, know this. Thus he spoke', which "
                         "renders the opening words of Sanskrit paragraph 3 (‹evam eva khalu somya viddhīti hovāca›, line 9)."),
    (11, 3, 3, ["f05v", "f06r"], "Paragraph 3 begins at the end of fol. 5v line 9 ‹evam eva khalu somya viddhīti› and ends at fol. 6r "
                                 "line 3 ‹tathā somyeti hovāca›, marked ‹||11||›."),
    (12, 1, 3, ["f06r"], "fol. 6r lines 3-8: paragraph 1 begins ‹nyagrodhaphalam ata āhareti›; paragraph 3 ends ‹tathā somyeti hovāca›, "
                         "marked ‹||12||›."),
    (13, 1, 3, ["f06r", "f06v"], "Paragraph 1 begins at fol. 6r line 8 ‹lavaṇam etad udake 'vadhāya› and ends at fol. 6v line 1 "
                                 "‹na viveda›; paragraphs 2-3 follow to line 6 ‹tathā somyeti hovāca›, marked ‹||13||›."),
    (14, 1, 1, ["f06v"], "fol. 6v lines 6-8: ‹yathā somya puruṣaṃ gandhārebhyaḥ› ... ‹abhinaddhākṣo visṛṣṭaḥ›."),
    (14, 2, 3, ["f06v", "f07r"], "Paragraph 2 begins at fol. 6v line 8 ‹tasya yathābhinahanaṃ› (the word 'pramucya' is added below the "
                                 "text) and ends at fol. 7r line 1 ‹saṃpatsya iti›; paragraph 3 follows to line 2, marked ‹||14||›."),
    (15, 1, 3, ["f07r"], "fol. 7r lines 3-7: paragraph 1 begins ‹puruṣaṃ somyotopatāpinaṃ›; paragraph 3 ends ‹tathā somyeti hovāca›, "
                         "marked ‹||15||›. Müller numbers this khanda in two paragraphs; his 2 covers Sanskrit 2 and 3."),
    (16, 1, 1, ["f07r"], "fol. 7r lines 7-9: ‹puruṣaṃ somyota hastagṛhītam ānayanti› ... ‹atha hanyate›."),
    (16, 2, 3, ["f07r", "f07v"], "Paragraph 2 begins at the end of fol. 7r line 9 ‹atha yadi tasyākartā bhavati› and ends at fol. 7v "
                                 "line 2 ‹atha mucyate›; paragraph 3 follows to line 3 ‹vijajñāv iti vijajñāv iti›, marked ‹||16||›, "
                                 "then the colophon ‹iti chāndogye ṣaṣṭhaḥ prapāṭhakaḥ› and a dated colophon (śaka 1758). "
                                 "Müller's paragraph 2 covers Sanskrit 2 and 3."),
]

MANDUKYA_MAP = [
    (None, 1, 8, ["f16r"], "fol. 16r (11 lines): after the invocations 'oṃ bhadraṃ karṇebhiḥ ...' and 'svasti na indro ...' "
                           "(abbreviated) and 'oṃ śāntiḥ', paragraph 1 begins in line 1 ‹om ity etad akṣaram›; paragraph 8 ends in "
                           "line 11 ‹akāra ukāro makāra iti›."),
    (None, 9, 12, ["f16r", "f16v"], "Paragraph 9 begins at fol. 16r line 11 ‹jāgaritasthāno vaiśvānaro 'kāraḥ› and ends at fol. 16v "
                                    "line 1 ‹ādiś ca bhavati ya evaṃ veda›; paragraphs 10-12 follow to line 5 "
                                    "‹ātmanātmānaṃ ya evaṃ veda›, then the colophon ‹iti māṇḍūkyopaniṣat samāptā paramānanda›."),
]


# Kena (Item 869 fol. 2v-3v) and Mundaka (fol. 12v-15v), read on the images (Nov. 2026); see mapping_notes_869.txt.
# (first verse, last verse, pages, note); verse keys as in data/sources/upanishads/ns1925/*.txt
KENA_MAP = [
    ("1.1", "1.9", ["f02v"],
     "fol. 2v (12 lines): line 1 ends the invocation 'oṃ āpyāyantu ...' begun on fol. 2r line 11 (‹... te mayi santu›, "
     "‹oṃ śāntiḥ 3›); 1.1 begins in the same line ‹keneṣitaṃ patati preṣitaṃ ma-›; 1.9 ends in line 9 ‹yena prāṇaḥ "
     "praṇīyate tad eva [brahma] ne[daṃ]›. From 1.6 on the scribe shortens the refrain to ‹tad eva bra. ne.›. In 1.9 the "
     "manuscript reads praṇīyate (line 9), as do most editions; the printed text shown has prāṇīyate."),
    ("2.1", "2.3", ["f02v"],
     "fol. 2v line 9: 2.1 begins ‹yadi manyase suvedeti›; 2.3 ends in line 12 ‹vijñātam avijānatām›. In 2.1 the "
     "manuscript reads daharam where the printed text has dabhram."),
    ("2.4", "2.5", ["f02v", "f03r"],
     "2.4 begins at the end of fol. 2v line 12 ‹pratibodhaviditaṃ› and ends at fol. 3r line 1 ‹vidyayā vindate 'mṛtam›; "
     "2.5 follows in lines 1-2 and ends ‹amṛtā bhavanti›, marked ‹||1||›."),
    ("3.1", "3.10", ["f03r"],
     "fol. 3r line 2: 3.1 begins ‹brahma ha devebhyo vijigye›; 3.10 ends in line 12 ‹yad etad yakṣam iti›. In 3.5 the "
     "manuscript reads tasmiṃs tvayi (line 6), as in 3.9; the printed text shown has yasmiṃstvayi."),
    ("3.11", "3.12", ["f03r", "f03v"],
     "3.11 begins at fol. 3r line 12 ‹athendram abruvan maghavann› and ends at fol. 3v line 1 ‹-rodadhe›; 3.12 follows "
     "to line 2 ‹kim etad yakṣam iti›, after which the scribe writes ‹brahmeti hovāca ||3||›, closing the khanda with the "
     "first words of 4.1."),
    ("4.1", "4.9", ["f03v"],
     "fol. 3v line 2: 4.1 goes on ‹brahmaṇo vā etad vijaye mahīyadhvam›; 4.9 ends in line 10 ‹pratitiṣṭhati "
     "pratitiṣṭhati›, followed by the colophon ‹iti kenopaniṣat samāptaḥ paramānanda ||4||›. The manuscript reads "
     "‹uktā ta upaniṣad› in 4.7 (line 8) and ‹pāpmānam anante› in 4.9 (lines 10-11), where the printed text shown has "
     "'uktā ya' and 'pāpmānamante'."),
]

MUNDAKA_MAP = {
    1: [("1.1.1", "1.1.4", ["f12v"],
         "fol. 12v (12 lines) line 7: after the colophon of the Prasna and the invocation ‹saha nāv avatu ... oṃ śāntiḥ›, "
         "1.1.1 begins ‹oṃ brahmā devānāṃ prathamaḥ saṃbabhūva›; 1.1.4 ends in line 11 ‹parā caivāparā ca›."),
        ("1.1.5", "1.1.9", ["f12v", "f13r"],
         "1.1.5 begins at the end of fol. 12v line 11 ‹tatrāparā› and ends at fol. 13r line 1 ‹tad akṣaram adhigamyate›; "
         "the scribe adds itihāsa, purāṇa, nyāya, mīmāṃsā and dharmaśāstra to the list of lower sciences. 1.1.6-1.1.9 "
         "follow to line 5 ‹nāma rūpam annaṃ ca jāyate›; line 6 has ‹tad etat satyaṃ ||1||›, the words with which the "
         "printed text opens 1.2.1."),
        ("1.2.1", "1.2.6", ["f13r"],
         "fol. 13r line 6: 1.2.1 goes on ‹mantreṣu karmāṇi kavayo›; 1.2.6 ends in line 13 ‹sukṛto brahmalokaḥ›. In line 9 "
         "a few words of 1.2.3 are struck through by the scribe."),
        ("1.2.7", "1.2.13", ["f13r", "f13v"],
         "1.2.7 begins at fol. 13r line 13 ‹plavā hy ete adṛḍhā yajñarūpā› and ends at fol. 13v line 1 ‹punar evāpi "
         "yanti›; 1.2.8-1.2.13 follow to line 9 ‹tattvato brahmavidyāṃ›, then ‹tad etat satyaṃ ||2||›."),
        ],
    2: [("2.1.1", "2.1.3", ["f13v"],
         "fol. 13v line 9: 2.1.1 begins ‹yathā sudīptāt pāvakād› (after ‹tad etat satyaṃ ||2||›); 2.1.3 ends in line 12 "
         "‹viśvasya dhāriṇī›."),
        ("2.1.4", "2.1.10", ["f13v", "f14r"],
         "2.1.4 begins at the end of fol. 13v line 12 ‹agnir mūrdhā cakṣu-› and ends at fol. 14r line 2 "
         "‹sarvabhūtāntarātmā›; 2.1.5-2.1.10 follow to line 9 ‹vikiratīha somya ||3||›. In 2.1.9 (line 8) the manuscript reads "
         "‹rasāś ca›, as does the printed text shown."),
        ("2.2.1", "2.2.2", ["f14r"],
         "fol. 14r line 9: 2.2.1 begins ‹āviḥ saṃnihitaṃ guhācaraṃ›; 2.2.2 ends in line 12 ‹tad veddhavyaṃ somya viddhi›."),
        ("2.2.3", "2.2.11", ["f14r", "f14v"],
         "2.2.3 begins at fol. 14r line 12 ‹dhanur gṛhītvaupaniṣadaṃ mahāstraṃ› and ends at fol. 14v line 1 ‹somya "
         "viddhi›; 2.2.4 ‹praṇavo dhanuḥ› follows in lines 1-2. In lines 2-4 the scribe adds two verses that are not in "
         "the printed text (‹lakṣyaṃ sarvagataṃ caiva śarīre sarvatomukhaḥ ...› and ‹ṛg dhanur yajur bāṇena ...›); "
         "2.2.5 ‹yasmin dyauḥ› begins in line 4, and 2.2.11 ends in line 13 ‹viśvam idaṃ variṣṭhaṃ›, followed by the "
         "colophon ‹iti dvitīyamuṇḍakaṃ›."),
        ],
    3: [("3.1.1", "3.1.10", ["f14v", "f15r"],
         "3.1.1 begins at the end of fol. 14v line 13 ‹dvā suparṇā sayujā sakhāyā samānaṃ vṛ-› and ends at fol. 15r "
         "line 1 ‹anyo abhicākaśīti›; 3.1.2-3.1.10 follow to line 12 ‹arcayed bhūtikāmaḥ ||5||›."),
        ("3.2.1", "3.2.11", ["f15r", "f15v"],
         "3.2.1 begins at fol. 15r line 12 ‹sa vedaitat paramaṃ brahma dhāma› and ends at fol. 15v line 1 ‹ativartanti "
         "dhīrāḥ›; 3.2.2-3.2.11 follow to line 12 ‹namaḥ paramaṛṣibhyaḥ›, then the colophon ‹iti tṛtīyamuṇḍake samāptā "
         "muṇḍakopaniṣat paramānanda›."),
        ],
}


# Svetasvatara on Item 1203 (adhyaya, first verse, last verse, pages, note); readings in mapping_notes_1203.txt
SVETASVATARA_MAP = [
    (1, 1, 6, ["f01v"], "fol. 1v (9 lines): line 1 ‹śrīgaṇeśāya namaḥ || brahmavādino vadanti kiṃkāraṇaṃ brahma›; 1.6 ends at "
                        "the end of line 8 ‹tenāmṛtatvam eti›, numbered ‹6› at the start of line 9."),
    (1, 7, 13, ["f01v", "f02r"], "1.7 begins at fol. 1v line 9 ‹udgītam etat paramaṃ tu brahma› and ends at fol. 2r line 1 "
                                 "‹tatparā yonimuktāḥ 7›; 1.8-1.13 follow to line 9 ‹praṇavena dehe 13›. A word omitted in 1.7 "
                                 "is added in the upper margin of fol. 2r."),
    (1, 14, 16, ["f02r", "f02v"], "1.14 begins at fol. 2r line 9 ‹svadeham araṇiṃ kṛtvā› and ends at fol. 2v line 1 ‹devaṃ "
                                  "paśyen nigūḍhavat 14›; 1.15-1.16 follow to line 3 ‹brahmopaniṣat paraṃ ||16||›, then the "
                                  "colophon ‹iti prathamo 'dhyāyaḥ›."),
    (2, 1, 6, ["f02v"], "fol. 2v line 3: 2.1 begins ‹yuñjānaḥ prathamaṃ manas tattvāya›; 2.6 ends in line 9 ‹tatra saṃjāyate "
                        "manaḥ›. From here the scribe's verse numbers run behind those of the edition."),
    (2, 7, 12, ["f02v", "f03r"], "2.7 begins at the end of fol. 2v line 9 ‹savi-› and goes on at fol. 3r line 1 ‹-trā prasavena "
                                 "juṣeta brahma pūrvyaṃ›, ending ‹akṣipat ||5||›; 2.8-2.12 follow to line 8 ‹yogāgnimayaṃ "
                                 "śarīraṃ›."),
    (2, 13, 17, ["f03r", "f03v"], "2.13 begins at fol. 3r line 8 ‹laghutvam ārogyam alolupatvaṃ› and ends at fol. 3v line 1 "
                                  "‹yogapravṛttiṃ prathamāṃ vadanti›; 2.14-2.17 follow to line 6 ‹tasmai devāya namo namaḥ›. "
                                  "The colophon of the second adhyaya is written in the lower margin of fol. 3v."),
    (3, 1, 2, ["f03v"], "fol. 3v line 6: 3.1 begins ‹ya eko jālavān īśata īśanībhiḥ›; 3.2 ends in line 9 ‹viśvā bhuvanāni gopāḥ "
                        "||2||›."),
    (3, 3, 10, ["f03v", "f04r"], "3.3 begins at fol. 3v line 9 ‹viśvataś cakṣur uta viśvatomukho› and ends at fol. 4r line 1 "
                                 "‹janayan deva ekaḥ 3›; 3.4-3.10 follow to line 9 ‹duḥkham evāpiyanti 10›."),
    (3, 11, 20, ["f04r", "f04v"], "3.11 begins at the end of fol. 4r line 9 ‹sarvānana-› and ends at fol. 4v line 1 ‹sarvagataḥ "
                                  "śivaḥ 11›; 3.12-3.20 follow to line 9 ‹prasādān mahimānam īśaṃ 20›. The scribe gives 3.14 and "
                                  "3.15 only by their first and last words (line 4 ‹sahasraśīrṣā ... gulaṃ›, ‹puruṣa evedaṃ ... "
                                  "hati›)."),
    (3, 21, 21, ["f04v", "f05r"], "3.21 begins at the end of fol. 4v line 9 ‹vedā-› and ends at fol. 5r line 2 ‹pravadanti nityaṃ "
                                  "21›, followed by ‹iti tṛtīyaḥ›."),
    (4, 1, 8, ["f05r"], "fol. 5r line 2: 4.1 begins ‹ya eko 'varṇo bahudhā śaktiyogād›; 4.8 ends in line 9. The scribe abbreviates "
                        "4.6 (‹dvā suparṇā sa... śīti›, line 8) and 4.8 (‹ṛco akṣare ... samāsate›, line 9)."),
    (4, 9, 16, ["f05v"], "fol. 5v (10 lines): 4.9 begins in line 1 ‹chandāṃsi yajñāḥ kratavo vratāni›; 4.16 ends in line 10 "
                         "‹mucyate sarvapāśaiḥ 16›."),
    (4, 17, 22, ["f05v", "f06r"], "4.17 begins at fol. 5v line 10 ‹eṣa devo viśvakarmā mahātmā› and ends at fol. 6r line 1 ‹amṛtās "
                                  "te bhavanti 17›; 4.18-4.22 follow to line 7 ‹sadam it tvā havāmahe›, then the colophon ‹iti "
                                  "caturtho 'dhyāyaḥ 22›."),
    (5, 1, 1, ["f06r"], "fol. 6r line 7: 5.1 begins ‹dve akṣare brahmapare tv anante› and ends in line 8 ‹so 'nyaḥ›."),
    (5, 2, 8, ["f06r", "f06v"], "5.2 begins at fol. 6r line 8 ‹yo yoniṃ yonim adhitiṣṭhaty eko› and ends at fol. 6v line 1 "
                                "‹jāyamānaṃ ca paśyet ||2||›; 5.3-5.8 follow to line 9 ‹aparo 'pi dṛṣṭaḥ 8›."),
    (5, 9, 14, ["f06v", "f07r"], "5.9 begins at fol. 6v line 9 ‹bālāgraśatabhāgasya› and ends at fol. 7r line 1 ‹ānantyāya "
                                 "kalpate 9›; 5.10-5.14 follow to line 7 ‹te jahus tanuṃ ||13||›, then the colophon ‹iti pañcamo "
                                 "'dhyāyaḥ›."),
    (6, 1, 2, ["f07r"], "fol. 7r line 7: 6.1 begins ‹svabhāvam eke kavayo vadanti›; 6.2 ends in line 9 ‹pṛthivyaptejonilakhāni "
                        "cintyaṃ 2›."),
    (6, 3, 8, ["f07r", "f07v"], "6.3 begins at the end of fol. 7r line 9 ‹tat ka-› and goes on at fol. 7v line 1 ‹-rma kṛtvā "
                                "vinivartya bhūyaḥ›; 6.4-6.8 follow to line 9 ‹jñānabalakriyā ca 8›."),
    (6, 9, 15, ["f07v", "f08r"], "6.9 begins at fol. 7v line 9 ‹na tasya kaścit patir asti loke› and ends at fol. 8r line 1 ‹na "
                                 "cādhipaḥ 9›; 6.10-6.15 follow to line 9 ‹vidyate 'yanāya›."),
    (6, 16, 23, ["f08r", "f08v", "f09r"], "6.16 begins at fol. 8r line 9 ‹sa viśvakṛd viśvavid ātmayoniḥ› and ends at fol. 8v line "
                                          "1 ‹saṃsāramokṣasthitibandhahetuḥ›; 6.17-6.23 follow to line 9 ‹prakāśante mahātmanaḥ "
                                          "||24||›. The repeated closing words ‹prakāśante mahātma-› run over to fol. 9r, which "
                                          "has only ‹-na iti || oṃ ||› and the colophon ‹iti śvetāśvataropaniṣadi ṣaṣṭho "
                                          "'dhyāyaḥ›."),
]


# --------------------------------------------------------------------------------------------
# Taittiriya on Item 868 (valli, anuvaka, pages, note); readings in mapping_notes_868.txt. The scribe ends each
# anuvaka with its number and a short summary line (anukramani: first words and count of sentences).
TAITTIRIYA_MAP = [
    (1, 1, ["f01r"], "fol. 1r, first line: ‹śrīgaṇeśāya namaḥ || taittirīya upaniṣat prāraṃbhaḥ || hariḥ oṃ śaṃ no mitraḥ "
                     "śaṃ varuṇaḥ›; the anuvāka ends in line 4 ‹avatu vaktāram || oṃ śāntiḥ śāntiḥ śāntiḥ›."),
    (1, 2, ["f01r"], "fol. 1r lines 4-5: ‹śīkṣāṃ vyākhyāsyāmaḥ || varṇaḥ svaraḥ || mātrā balam || sāma saṃtānaḥ || "
                     "ityuktaḥ śīkṣādhyāyaḥ›, followed by the summary ‹śīkṣāṃ pañca ||2||›."),
    (1, 3, ["f01r", "f01v"], "begins fol. 1r line 5 ‹saha nau yaśaḥ || saha nau brahmavarcasam›; fol. 1r ends ‹āpaḥ "
                             "saṃdhiḥ || vaidyutaḥ saṃdhānam ity adhijyautiṣam›; fol. 1v begins ‹athādhividyam || ācāryaḥ "
                             "pūrvarūpam›; the anuvāka ends on fol. 1v ‹brahmavarcasenānnādyena suvargyeṇa lokena›."),
    (1, 4, ["f01v", "f02r"], "begins fol. 1v ‹yaś chandasām ṛṣabho viśvarūpaḥ›; fol. 1v ends ‹ā mā yantu brahmacāriṇaḥ "
                             "svāhā || vi mā yantu brahma-›; fol. 2r begins ‹-cāriṇaḥ svāhā || pra mā yantu›; the anuvāka "
                             "ends on fol. 2r ‹prativeśo 'si pra mā bhāhi pra mā padyasva›, followed by its summary."),
    (1, 5, ["f02r", "f02v"], "begins fol. 2r ‹bhūr bhuvaḥ suvar iti vā etās tisro vyāhṛtayaḥ›; fol. 2r ends ‹bhūr iti vā "
                             "ṛcaḥ || bhuva iti sāmāni || su-›; fol. 2v begins ‹-var iti yajūṃṣi ||3|| maha iti brahma›; "
                             "the anuvāka ends on fol. 2v ‹sarve 'smai devā balim āvahanti ||4||›."),
    (1, 6, ["f02v"], "fol. 2v from ‹sa ya eṣo 'ntarhṛdaya ākāśaḥ› to the last line ‹iti prācīnayogyopāssva ||2||›; a "
                     "marginal note below the last line reads ‹sendrayoniḥ› (a word of 1.6.1). The summary line ‹vāyāv "
                     "amṛtam ... ekaṃ ca ||6||› runs on to the head of fol. 3r."),
    (1, 7, ["f03r"], "fol. 3r from ‹pṛthivy antarikṣaṃ dyaur diśo 'vāntaradiśāḥ› to ‹pāṅktenaiva pāṅktaṃ spṛṇotīti ||1||›, "
                     "followed by ‹sarvam ekaṃ ca ||7||›."),
    (1, 8, ["f03r"], "fol. 3r from ‹om iti brahma || om itīdaṃ sarvam› to ‹brahmaivopāpnoti ||1||›, followed by ‹oṃ daśa ||8||›."),
    (1, 9, ["f03r", "f03v"], "begins in the last lines of fol. 3r ‹ṛtaṃ ca svādhyāyapravacane ca›; fol. 3r ends "
                             "‹agnihotraṃ ca›; fol. 3v begins ‹svādhyāyapravacane ca || atithayaś ca›; the anuvāka ends on "
                             "fol. 3v ‹tad dhi tapas tad dhi tapaḥ ||1||›, followed by ‹... ṣaṭ ca ||9||›."),
    (1, 10, ["f03v"], "fol. 3v from ‹ahaṃ vṛkṣasya rerivā› to ‹iti triśaṅkor vedānuvacanam ||1||›, followed by ‹ahaṃ ṣaṭ ||10||›."),
    (1, 11, ["f03v", "f04r"], "begins fol. 3v ‹vedam anūcyācāryo 'ntevāsinam anuśāsti || satyaṃ vada || dharmaṃ cara›; "
                              "fol. 3v ends ‹mātṛdevo bhava || pitṛdevo bhava || ācāryadevo bhava›; fol. 4r begins ‹atithidevo "
                              "bhava› (the omitted ‹no itarāṇi› is written above the first line); the anuvāka ends on fol. 4r "
                              "‹evam u caitad upāsyam ||4||›, followed by its summary ending ‹||11||›."),
    (1, 12, ["f04r", "f04v"], "begins in the last lines of fol. 4r ‹śaṃ no mitraḥ śaṃ varuṇaḥ›; fol. 4r ends ‹śaṃ no "
                              "viṣṇur uru-›; fol. 4v begins ‹-kramaḥ || namo brahmaṇe || namas te vāyo›; the anuvāka ends on "
                              "fol. 4v ‹āvīd vaktāram || oṃ śāntiḥ śāntiḥ śāntiḥ ||1||›, followed by the summaries of the vallī."),
    (2, 1, ["f04v", "f05r"], "on fol. 4v, after the invocation ‹hariḥ om || saha nāv avatu ... oṃ śāntiḥ śāntiḥ śāntiḥ›, "
                             "the vallī begins ‹om brahmavid āpnoti param || tad eṣābhyuktā›; fol. 4v ends ‹so 'śnute sarvān "
                             "kāmān saha || brahma-›; fol. 5r begins ‹-ṇā vipaściteti || tasmād vā etasmād ātmana ākāśaḥ "
                             "saṃbhūtaḥ›; the anuvāka ends on fol. 5r ‹idaṃ pucchaṃ pratiṣṭhā || tad apy eṣa śloko bhavati ||1||›."),
    (2, 2, ["f05r", "f05v"], "begins fol. 5r ‹annād vai prajāḥ prajāyante›; fol. 5r ends ‹sa vā eṣa puruṣavidha eva || "
                             "tasya puruṣavidhatām || a-›; fol. 5v begins ‹-nvayaṃ puruṣavidhaḥ || tasya prāṇa eva śiraḥ›; "
                             "the anuvāka ends on fol. 5v ‹pṛthivī pucchaṃ pratiṣṭhā || tad apy eṣa śloko bhavati ||2||›."),
    (2, 3, ["f05v"], "fol. 5v from ‹prāṇaṃ devā anu prāṇanti› to ‹atharvāṅgirasaḥ pucchaṃ pratiṣṭhā || tad apy eṣa śloko "
                     "bhavati ||3||›."),
    (2, 4, ["f05v", "f06r"], "begins fol. 5v ‹yato vāco nivartante || aprāpya manasā saha›; fol. 5v ends ‹anyo 'ntara ātmā "
                             "vijñānamayaḥ›; fol. 6r begins ‹tenaiṣa pūrṇaḥ›; the anuvāka ends on fol. 6r ‹mahaḥ pucchaṃ "
                             "pratiṣṭhā || tad apy eṣa śloko bhavati ||4||›."),
    (2, 5, ["f06r"], "fol. 6r from ‹vijñānaṃ yajñaṃ tanute› to ‹brahma pucchaṃ pratiṣṭhā || tad apy eṣa śloko bhavati ||5||›."),
    (2, 6, ["f06r", "f06v"], "begins in the last lines of fol. 6r ‹asann eva sa bhavati›; fol. 6r ends ‹athāto 'nupraśnāḥ›; "
                             "fol. 6v begins ‹utāvidvān amuṃ lokaṃ pretya›; the anuvāka ends on fol. 6v ‹tat satyam ity "
                             "ācakṣate || tad apy eṣa śloko bhavati ||6||›."),
    (2, 7, ["f06v", "f07r"], "begins fol. 6v ‹asad vā idam agra āsīt›; fol. 6v ends ‹atha tasya bhayaṃ bhavati›; the "
                             "anuvāka ends in the first line of fol. 7r ‹tat tv eva bhayaṃ viduṣo 'manvānasya || tad apy eṣa "
                             "śloko bhavati ||7||›."),
    (2, 8, ["f07r", "f07v"], "begins in the first line of fol. 7r ‹bhīṣāsmād vātaḥ pavate›; fol. 7r ends ‹sa ekaḥ prajā-›; "
                             "fol. 7v begins ‹-pater ānandaḥ || śrotriyasya cākāmahatasya›; the anuvāka ends on fol. 7v "
                             "‹etam ānandamayam ātmānam upasaṃkrāmati || tad apy eṣa śloko bhavati ||8||›."),
    (2, 9, ["f07v"], "fol. 7v from ‹yato vāco nivartante› to ‹ya evaṃ veda || ity upaniṣat ||9||›, followed by the "
                     "invocation ‹saha nāv avatu ...› and the summary of the vallī."),
    (3, 1, ["f08r"], "fol. 8r: after ‹śrīgurubhyo namaḥ hariḥ om› and the invocation ‹saha nāv avatu ... oṃ śāntiḥ śāntiḥ "
                     "śāntiḥ›, the vallī begins ‹hariḥ om || bhṛgur vai vāruṇiḥ || varuṇaṃ pitaram upasasāra›; the anuvāka "
                     "ends ‹sa tapo 'tapyata || sa tapas taptvā ||1||›."),
    (3, 2, ["f08r"], "fol. 8r from ‹annaṃ brahmeti vyajānāt› to the end of the page ‹sa tapas taptvā›, numbered 2 in the "
                     "right margin."),
    (3, 3, ["f08v"], "fol. 8v, first line ‹prāṇo brahmeti vyajānāt›, to ‹sa tapas taptvā ||3||›."),
    (3, 4, ["f08v"], "fol. 8v from ‹mano brahmeti vyajānāt› to ‹sa tapas taptvā ||4||›."),
    (3, 5, ["f08v", "f09r"], "begins fol. 8v ‹vijñānaṃ brahmeti vyajānāt›; fol. 8v ends ‹tapo bra-›; the anuvāka ends in the "
                             "first line of fol. 9r ‹-hmeti || sa tapo 'tapyata || sa tapas taptvā ||5||›."),
    (3, 6, ["f09r"], "fol. 9r from ‹ānando brahmeti vyajānāt› to ‹mahān kīrtyā ||6||›."),
    (3, 7, ["f09r"], "fol. 9r from ‹annaṃ na nindyāt› to ‹mahān kīrtyā ||7||›."),
    (3, 8, ["f09r", "f09v"], "begins fol. 9r ‹annaṃ na paricakṣīta›; fol. 9r ends ‹sa ya etad annam anne pra-›; the anuvāka "
                             "ends on fol. 9v ‹mahān kīrtyā ||8||›."),
    (3, 9, ["f09v"], "fol. 9v from ‹annaṃ bahu kurvīta› to ‹mahān kīrtyā ||9||›."),
    (3, 10, ["f09v", "f10r", "f10v"], "begins fol. 9v ‹na kaṃcana vasatau pratyācakṣīta›; fol. 9v ends ‹iti mānuṣīḥ samājñāḥ "
                                      "|| atha daivīḥ›; fol. 10r runs from ‹tṛptir iti vṛṣṭau› to ‹aham annam annam adantam "
                                      "ā3dmi || ahaṃ vi-›; fol. 10v begins ‹-śvaṃ bhuvanam abhyabhavām || suvarṇa jyotīḥ || ya "
                                      "evaṃ veda || ity upaniṣat ||10||›, followed by the invocation, the summary of the vallī "
                                      "and a verse naming the ten Upanishads (‹īśā kena kaṭha praśna ...›)."),
]
TAITTIRIYA_VALLI = {1: ("Siksha Valli (on pronunciation)", "Śikṣā Vallī"),
                    2: ("Brahmananda Valli (on bliss)", "Brahmānanda Vallī"),
                    3: ("Bhrigu Valli", "Bhṛgu Vallī")}


def sup_join(pairs):
    return "<br>".join(f"<sup>{n}</sup>{t}" for n, t in pairs)


def build_section(sid, ref, sa, en, pages, note, extra="", item="869"):
    pages_txt = ", ".join("fol. " + p[1:3].lstrip("0") + p[3] for p in pages)
    return {
        "section": sid,
        "original_ref": ref,
        "original_text": sa,
        "text": en,
        "scan_pages": [scan(p, item) for p in pages],
        "scan_note": f"{ITEMS[item]['name']}, {pages_txt}. {note}{extra} Checked on the image; readings logged in "
                     f"{ITEMS[item]['notes']}.",
    }


def entry_json(tid, title, description, intro, notes, sections, sa_src, sa_lic, en_src, en_lic, translator, mapping_urls,
               item="869", sa_label="GRETIL Sanskrit"):
    cfg = ITEMS[item]
    pages = []
    for s in sections:
        for p in s["scan_pages"]:
            if p not in pages:
                pages.append(p)
    return {
        "id": tid, "slug": tid, "title": title,
        "language": "Sanskrit (IAST) / English",
        "source": f"{cfg['name']} (OPenn, public domain) + {sa_label} + {translator} English",
        "description": description,
        "introduction": intro,
        "translator_notes": notes,
        "translation": sections,
        "verification": {
            "scan_source": f"University of Pennsylvania Libraries, OPenn: {cfg['url']}",
            "scan_license": SCAN_LICENSE.replace("Item 869", f"Item {item}"),
            "scan_manuscript": {"869": MS_DESC, "1213": MS_DESC_1213, "945": MS_DESC_945, "1216": MS_DESC_1216,
                                "1203": MS_DESC_1203, "868": MS_DESC_868,
                                **{k: MS_DESC_BRIHAD for k in BRIHAD_MS}}[item],
            "scan_mapping": "Each section was located by reading the manuscript page images (the manuscript has no verse "
                            "numbers; verses were identified by their words, chapter ends by the scribe's colophons and "
                            "numbers). Line-level readings are recorded in each scan_note and in "
                            f"{cfg['notes']}.",
            "scan_mapping_urls": mapping_urls,
            "scan_local_paths": pages,
            "original_text_source": sa_src,
            "original_text_license": sa_lic,
            "translation_source": en_src,
            "translation_license": en_lic,
            "translator": translator,
            "verified_date": TODAY,
        },
    }


# --------------------------------------------------------------------------------------------
# Chandogya 1-5, 7, 8 on Item 945
# --------------------------------------------------------------------------------------------
CHU_TITLES = {
    1: "the udgitha and the syllable Om",
    2: "the Saman, fivefold and sevenfold",
    3: "the honey of the gods; Sandilya; Ghora Angirasa",
    4: "Raikva; Satyakama Jabala; Upakosala",
    5: "the breath; the five fires; Asvapati and the universal self",
    7: "Narada and Sanatkumara: the infinite (bhuman)",
    8: "the space in the heart; Indra and Virocana",
}
CHU_SUMMARY = {
    1: "It opens the Upanishad with meditations on the udgitha, the chanted portion of a Saman, identified with the "
       "syllable Om. It tells how the gods used the udgitha against the demons, how the priests Silaka, Caikitayana "
       "and the king Pravahana Jaivali debated the support of the Saman, how the impoverished Usasti Cakrayana "
       "challenged the priests at a royal sacrifice, and closes with the 'udgitha of the dogs' and the stobha syllables.",
    2: "It treats the Saman as a whole: the fivefold and sevenfold Saman meditated on in the worlds, the rain, the "
       "waters, the seasons, the animals and the breaths, the Samans woven into the world (2.11-21), the 'three "
       "branches of law' (2.23) and the rites that win the worlds of the three daily soma pressings (2.24).",
    3: "It contains the meditation on the sun as the honey of the gods (3.1-11), the Gayatri (3.12), the doors of the "
       "heart (3.13), Sandilya's teaching that 'all this is Brahman' and the self within the heart is smaller than a "
       "grain and greater than the worlds (3.14), the universe as a chest (3.15), man as a sacrifice (3.16), Ghora "
       "Angirasa's teaching to Krishna son of Devaki (3.17), mind and space as Brahman (3.18) and the world egg (3.19).",
    4: "It tells of King Janasruti and Raikva 'with the cart' who teaches that wind and breath are the gatherers "
       "(4.1-3), of Satyakama Jabala, accepted as a student for his truthfulness and taught by a bull, the fire, a "
       "swan and a diver bird (4.4-9), of Upakosala taught by his teacher's sacred fires (4.10-15), and of the "
       "Brahman priest who mends the sacrifice (4.16-17).",
    5: "It tells of the dispute of the senses and the breath (5.1-2), of Svetaketu and King Pravahana Jaivali on the "
       "five fires and the paths of the dead (5.3-10), and of King Asvapati Kaikeya teaching six learned householders "
       "the universal self, Vaisvanara, and the offering to the breaths (5.11-24).",
    7: "Narada, learned in all the Vedas and sciences, comes to Sanatkumara for help against sorrow. Sanatkumara leads "
       "him step by step from name, speech and mind up to breath and to the infinite (bhuman), which is happiness: "
       "'where one sees nothing else, hears nothing else, knows nothing else, that is the infinite'.",
    8: "It teaches the small space within the heart, the 'city of Brahman' that holds heaven and earth (8.1-6), and "
       "tells how the god Indra and the demon Virocana lived as students with Prajapati to learn the self that is free "
       "from evil, age and death; Virocana leaves with the teaching that the body is the self, Indra returns three times "
       "(8.7-12). It closes with verses on the way to Brahman (8.13-15).",
}


def chu_order(pr):
    return 15 + pr


def chandogya_sections(pr, sa, en_lab, pages):
    """Build sections for one prapathaka from the page table (mapping_945.json).
    A paragraph belongs to every page whose span covers it; a section holds the paragraphs that end on one page
    (with all pages they occupy). Khandas whose paragraph division in Müller differs from the Sanskrit are kept whole
    in one section."""
    paras = sorted(sa)
    pos = {k: i for i, k in enumerate(paras)}
    omitted = set()
    for pg in pages:
        if pg.get("omits"):
            a, b = [tuple(x) for x in pg["omits"]]
            omitted |= {k for k in paras if pos[a] <= pos[k] <= pos[b]}
    on_pages = {k: [] for k in paras}
    for i, pg in enumerate(pages):
        a, b = pos[tuple(pg["start"])], pos[tuple(pg["end"])]
        for k in paras[a:b + 1]:
            if k not in omitted:
                on_pages[k].append(i)
    missing = [k for k in paras if not on_pages[k] and k not in omitted]
    assert not missing, (pr, missing)
    mism = set()
    for k in sorted({x[0] for x in paras}):
        n = max(v for kk, v in paras if kk == k)
        if [l for l, _ in en_lab.get(k, [])] != [str(v) for v in range(1, n + 1)]:
            mism.add(k)
    groups = {}
    for k in paras:
        if k in omitted:
            continue
        groups.setdefault(on_pages[k][-1], []).append(k)
    seq = [groups[i] for i in sorted(groups)]
    # merge groups so that a mismatched khanda stays in one section
    merged = []
    for g in seq:
        g_mism = {k[0] for k in g if k[0] in mism}
        if merged and g_mism & {k[0] for k in merged[-1]}:
            merged[-1] = merged[-1] + g
        else:
            merged.append(g)
    out = []
    for g in merged:
        pg_idx = sorted({i for k in g for i in on_pages[k]})
        (k1, v1), (k2, v2) = g[0], g[-1]
        sid = f"{pr}.{k1}.{v1}" if (k1, v1) == (k2, v2) else (
            f"{pr}.{k1}.{v1}-{v2}" if k1 == k2 else f"{pr}.{k1}.{v1}-{k2}.{v2}")
        sa_html = "<br>".join(f"<sup>{k}.{v}</sup>{sa[(k, v)]}" for k, v in g)
        en_parts, done = [], set()
        for k, v in g:
            if k in mism:
                if k in done:
                    continue
                done.add(k)
                en_parts += [f"<sup>{k}.{l}</sup>{t}" for l, t in en_lab[k]]
            else:
                en_parts.append(f"<sup>{k}.{v}</sup>{en_lab[k][v - 1][1]}")
        notes = []
        for i in pg_idx:
            pg = pages[i]
            fol = pg["page"]
            notes.append(f"fol. {fol[1:3].lstrip('0')}{fol[3]} begins ‹{pg['first_words']}› and ends ‹{pg['last_words']}›")
        extra = [pages[i]["note"] for i in pg_idx if pages[i].get("note")]
        sec_om = sorted(k for k in omitted if pos[g[0]] <= pos[k] <= pos[g[-1]])
        if sec_om:
            extra.append(f"Paragraphs {pr}.{sec_om[0][0]}.{sec_om[0][1]}-{sec_om[-1][1]} are not in this manuscript and are "
                         "not shown")
        mk = sorted({k for k, _ in g if k in mism})
        if mk:
            extra.append("Müller divides khanda " + ", ".join(f"{pr}.{k}" for k in mk) + " into paragraphs differently "
                         "from the Sanskrit edition; the whole khanda is given here with his own numbers")
        note = "; ".join(notes) + " (first and last words read on the image, transliterated). " + \
               ("Notes: " + ". ".join(extra) + ". " if extra else "")
        out.append({
            "section": sid,
            "original_ref": f"Chāndogya Upaniṣad {sid}",
            "original_text": sa_html,
            "text": "<br>".join(en_parts),
            "scan_pages": [scan(pages[i]["page"], "945") for i in pg_idx],
            "scan_note": f"{ITEMS['945']['name']}. {note}The words were located in the GRETIL text by string matching "
                         "and the page boundaries follow from them; readings and results are stored in "
                         "data/sources/upanishads/mapping_945.json.",
        })
    return out, sorted(omitted)


# --------------------------------------------------------------------------------------------
# Brihadaranyaka on Items 994-999: page spans and sections
# --------------------------------------------------------------------------------------------
BRIHAD_MS = ("994", "995", "996", "997", "998", "999")
MS_DESC_BRIHAD = ("University of Pennsylvania, Kislak Center for Special Collections, Ms. Coll. 390 Items 994-999 "
                  "(Brhadaranyakopanisad, Kanva recension, text without commentary), one paper manuscript of 46 leaves "
                  "kept as six items, one per adhyaya (9, 7, 9, 10, 3 and 8 leaves), 13 x 31 cm, 10-11 lines per side, "
                  "Devanagari; dated samvat 1846 (1789 CE) and written at Varanasi by a scribe named Govinda "
                  "(scribe's note on Item 999 fol. 8r)")
# Müller's paragraphs that do not end where the kandikas of the Sanskrit edition end: (kandikas, his numbers).
# Each such passage is shown whole, in one section, with his own numbers.
BRIHAD_TIES = {(1, 3): [((17, 18), (17, 18)), ((21, 22), (21, 22)), ((27, 28), (27, 28))],
               (2, 4): [((13, 14), (13,))],
               (3, 9): [((18, 19), (18, 19))],
               (5, 15): [((1,), (1, 2, 3, 4))]}
BRIHAD_TITLES = {1: "The World as Sacrifice; the Self in the Beginning", 2: "Ajatasatru; Yajnavalkya and Maitreyi",
                 3: "Yajnavalkya at the Court of Janaka", 4: "Yajnavalkya Teaches Janaka",
                 5: "Supplementary Teachings", 6: "The Five Fires; Rites"}
BRIHAD_SUMMARY = {
    1: "It opens with the sacrificial horse seen as the whole world, tells how Death, who is hunger, made the world, and "
       "how the gods overcame the demons through the breath in the mouth; the prayer 'Lead me from the unreal to the "
       "real' stands in 1.3.28. Then the Self alone is in the beginning in the shape of a person and says 'I am'; "
       "whoever knows 'I am Brahman' becomes all this. The chapter ends with the seven kinds of food and with name, "
       "form and work.",
    2: "The proud Gargya offers to teach King Ajatasatru about Brahman and ends as his pupil, learning of the Self in "
       "sleep. Two forms of Brahman are described, and the teaching 'not this, not this'. Yajnavalkya, about to leave "
       "home, teaches his wife Maitreyi that everything is dear for the sake of the Self. The honey teaching follows, "
       "and a line of teachers.",
    3: "At the court of King Janaka of Videha, Yajnavalkya claims a prize of a thousand cows and is questioned in turn "
       "by seven brahmans and, twice, by Gargi Vacaknavi: on death, on what becomes of the dead, on the thread that "
       "holds the world together, on the inner ruler and on the imperishable. Sakalya, the last to question him, "
       "loses his head.",
    4: "Yajnavalkya teaches King Janaka: what other teachers have said of Brahman, the light a man has when sun, moon "
       "and fire are gone, the states of waking, dream and deep sleep, what happens at death, and the Self that is "
       "'not this, not this'. The conversation with Maitreyi is told again, and a second line of teachers follows.",
    5: "A supplement of short teachings: the verse 'That is full, this is full'; Prajapati's syllable 'da', which gods, "
       "men and demons each understand in their own way and which the thunder repeats; the heart, the true, the person "
       "in the sun and in the eye, lightning, speech as a cow, the fire within man, the Gayatri verse, and the prayer of "
       "the dying to the sun and to Agni.",
    6: "The senses quarrel over which of them is best, and breath wins. Svetaketu cannot answer the questions of King "
       "Pravahana Jaivali, who then teaches his father the five fires and the two paths of the dead. The chapter ends "
       "with rites: the mixed drink for one who wishes to become great, rites for begetting a child, and the line of "
       "teachers of the school.",
}
BRIHAD_EN_FIXES = {
    1: "1.3.18 'anyone' (printed any one), 1.5.2 'imperishable one, I then' (imperishable one,' then)",
    2: "2.4.8 the lost paragraph number and opening quotation mark ('8., And as')",
    3: "3.1.3 a wrong paragraph number and a lost quotation mark (\"1. 'Yâgñavalkya, he said\" for \"3. 'Yâgñavalkya,' "
       "he said\"), 3.9.10 'light.' (light,)",
    4: "4.3.34 'as be came' (as he came)",
    5: "5.1.1 'is full}' (is full.), 5.11.1 the lost paragraph number",
}
BRIHAD_TIE_NOTES = {
    1: "Müller's paragraphs follow the kandikas of the Kanva text. At 1.3.17-18, 1.3.21-22 and 1.3.27-28 his breaks fall "
       "elsewhere than the Sanskrit ones; each pair is given whole in one section with his numbers.",
    2: "Müller's paragraphs follow the kandikas of the Kanva text. He prints 2.4.13 and 2.4.14 as one paragraph (his 13), "
       "so the two stand together in one section.",
    3: "Müller's paragraphs follow the kandikas of the Kanva text. At 3.9.18-19 his break falls elsewhere than the "
       "Sanskrit one, so the two are given whole in one section with his numbers. Elsewhere a break of his sometimes "
       "falls a clause earlier or later than the Sanskrit one: at the end of 3.7.14 the manuscript has 'ity adhidaivatam "
       "athādhibhūtam' and Müller translates both phrases there, while the GRETIL text lacks 'ity adhidaivatam' and "
       "puts 'athādhibhūtam' at the head of 3.7.15.",
    4: "Müller's paragraphs follow the kandikas of the Kanva text.",
    5: "Müller's paragraphs follow the kandikas of the Kanva text. He numbers the four verses of 5.15 as paragraphs 1 to "
       "4; the Sanskrit edition counts them as one kandika, and they are given with his numbers.",
    6: "Müller's paragraphs follow the kandikas of the Kanva text.",
}


def brihad_units(adh, en, hume):
    """English of one adhyaya in order: [(kandikas [(brahmana, kandika)], [(label, html)], 'M' or 'H')].
    A unit is one kandika with the paragraph of the same number, or one passage of BRIHAD_TIES. In adhyaya 6 the
    kandikas for which there is a Hume text (6.2.13 and 6.4) take it in place of Müller's."""
    units = []
    for br, n in enumerate(BRIHAD_COUNTS[adh], start=1):
        paras = en[(adh, br)]
        by_lab = dict(paras)
        assert len(by_lab) == len(paras), (adh, br)
        ties = {ks[0]: (ks, ls) for ks, ls in BRIHAD_TIES.get((adh, br), [])}
        used, k = [], 1
        while k <= n:
            ks, ls = ties.get(k, ((k,), (k,)))
            if adh == 6 and (br, k) in hume:
                assert len(ks) == 1
                units.append(([(br, k)], [(f"{br}.{k}", hume[(br, k)])], "H"))
            else:
                units.append(([(br, x) for x in ks], [(f"{br}.{l}", by_lab[str(l)]) for l in ls], "M"))
            used += [str(l) for l in ls]
            k = ks[-1] + 1
        assert used == [l for l, _ in paras], (adh, br, used[-3:], [l for l, _ in paras][-3:])
    return units


def brihad_place_pages(adh, sa, readings):
    """Find the first and last words of every page (brihad_readings.json) in the edition text of the adhyaya.
    Returns (keys, starts, ends, spans, info, owner); spans[i] = (first letter, letter after the last) of page i in
    the reduced text of the adhyaya. Checked here: every page begins exactly where the page before it ended, unless
    the reading file declares letters the scribe left out (gap_before); the first page begins at the first letter and
    the last page ends at the last; every page end is found at one place only, or else the next page begins right
    after it at a place found without a rival."""
    keys, skel, owner, starts = brihad_index(sa, adh)
    ends = starts[1:] + [len(skel)]
    spans, info, prev_end = [], [], 0
    for pg in readings:
        s, d1, n1, r1 = brihad_locate(pg["first"], skel, prev_end, "start")
        e, d2, n2, r2 = brihad_locate(pg["last"], skel, s + 1100, "end")
        assert s - prev_end == pg.get("gap_before", 0), (adh, pg["page"], "gap", s - prev_end)
        assert e > s, (adh, pg["page"])
        spans.append((s, e))
        info.append((d1, n1, r1, d2, n2, r2))
        prev_end = e
    assert prev_end == len(skel), (adh, prev_end, len(skel))
    for i, x in enumerate(info):
        if x[5]:
            assert i + 1 < len(info) and info[i + 1][2] == 0 and not readings[i + 1].get("gap_before"), \
                (adh, readings[i]["page"], "page end found at more than one place")
    return keys, starts, ends, spans, info, owner


def brihad_page_table(adh, readings, placed):
    """The result of the search, one record per page, for mapping_brihad.json."""
    keys, starts, ends, spans, info, owner = placed
    out = []
    for pg, (s, e), (d1, n1, r1, d2, n2, r2) in zip(readings, spans, info):
        a, b = owner[s], owner[e - 1]
        rec = {"page": pg["page"], "item": BRIHAD_ITEMS[adh][0], "first_words": pg["first"], "last_words": pg["last"],
               "start": [adh, keys[a][1], keys[a][2]], "start_at_letter": s - starts[a],
               "end": [adh, keys[b][1], keys[b][2]], "end_complete": e == ends[b], "letters": e - s,
               "letters_differing_first": f"{d1} of {n1}", "letters_differing_last": f"{d2} of {n2}"}
        for f in ("gap_before", "gap_note", "omits", "completes", "note"):
            if pg.get(f):
                rec[f] = pg[f]
        out.append(rec)
    return out


def brihad_sections(adh, sa, units, readings, placed):
    """Sections of one adhyaya: a section holds the kandikas that end on one page, with every page they occupy.
    A passage of BRIHAD_TIES stays whole; Hume's 6.4 and Müller's text never share a section; a kandika that the
    scribe left out ('omits' in the reading file) is not shown."""
    item = BRIHAD_ITEMS[adh][0]
    keys, starts, ends, spans = placed[:4]
    idx = {(k[1], k[2]): n for n, k in enumerate(keys)}
    omitted = {tuple(x) for pg in readings for x in pg.get("omits", [])}
    on_pages = {}
    for bk, n in idx.items():
        on_pages[bk] = [i for i, (s, e) in enumerate(spans) if s < ends[n] and e > starts[n]]
    for i, pg in enumerate(readings):
        if pg.get("completes"):                       # the page carries the closing words of this kandika
            on_pages[tuple(pg["completes"])].append(i)
        for x in pg.get("omits", []):
            assert on_pages[tuple(x)] == [i], (adh, x)
    assert all(on_pages[bk] for bk in idx), adh
    gaps = []
    for i, pg in enumerate(readings):
        if pg.get("gap_before"):
            a, b = spans[i - 1][1], spans[i][0]
            hit = {bk for bk, n in idx.items() if starts[n] < b and ends[n] > a} - omitted
            if pg.get("completes"):
                hit.add(tuple(pg["completes"]))
            gaps.append((hit, pg["gap_note"]))
    groups = []
    for ks, en_parts, who in units:
        if any(bk in omitted for bk in ks):
            assert len(ks) == 1, ks
            continue
        last = max(i for bk in ks for i in on_pages[bk])
        if groups and groups[-1][0] == (last, who):
            groups[-1][1].append((ks, en_parts))
        else:
            assert not groups or groups[-1][0][0] <= last
            groups.append(((last, who), [(ks, en_parts)]))
    fol = lambda f: f"{f[1:3].lstrip('0')}{f[3]}"
    out = []
    for (last, who), us in groups:
        g = [bk for ks, _ in us for bk in ks]
        pg_idx = sorted({i for bk in g for i in on_pages[bk]})
        (b1, k1), (b2, k2) = g[0], g[-1]
        sid = f"{adh}.{b1}.{k1}" if g[0] == g[-1] else (
            f"{adh}.{b1}.{k1}-{k2}" if b1 == b2 else f"{adh}.{b1}.{k1}-{b2}.{k2}")
        notes = []
        for i in pg_idx:
            pg = readings[i]
            notes.append(f"fol. {fol(pg['page'])} begins ‹{' '.join(pg['first'].split()[:6])}› and ends "
                         f"‹{' '.join(pg['last'].split()[-6:])}›")
        extra = [readings[i]["note"] for i in pg_idx if readings[i].get("note")]
        extra += [note for hit, note in gaps if hit & set(g)]
        for ks, parts in us:
            labs = [l for l, _ in parts]
            if labs != [f"{b}.{k}" for b, k in ks]:
                extra.append(f"Müller divides {adh}.{ks[0][0]}.{ks[0][1]}" + (f"-{ks[-1][1]}" if len(ks) > 1 else "") +
                             " differently from the Sanskrit edition (his " +
                             (f"paragraphs {labs[0]} to {labs[-1]}" if len(labs) > 1 else f"paragraph {labs[0]}") +
                             "); the passage is given whole with his numbers")
            elif len(ks) > 1:
                extra.append(f"Müller's paragraphs {adh}.{ks[0][0]}.{ks[0][1]}-{ks[-1][1]} do not end where the kandikas "
                             "of the Sanskrit edition end; the two are given together")
        if who == "H":
            extra.append("The English of 6.2.13 is R. E. Hume's (1921), because Max Müller left one sentence of it in "
                         "Sanskrit" if g[0][0] == 2 else
                         "The English of 6.4 is R. E. Hume's (1921), because Max Müller left nine of its paragraphs "
                         "in Sanskrit")
        note = "; ".join(notes) + " (first and last words read on the image, transliterated). " + \
               ("Notes: " + ". ".join(extra) + ". " if extra else "")
        out.append({
            "section": sid,
            "original_ref": f"Bṛhadāraṇyaka Upaniṣad {sid}",
            "original_text": "<br>".join(f"<sup>{b}.{k}</sup>{sa[(adh, b, k)]}" for b, k in g),
            "text": "<br>".join(f"<sup>{lab}</sup>{t}" for _, parts in us for lab, t in parts),
            "scan_pages": [scan(readings[i]["page"], item) for i in pg_idx],
            "scan_note": f"{ITEMS[item]['name']}. {note}The words were found in the edition text by letter matching "
                         "that allows for differences of spelling, and the page boundaries follow from them; the full "
                         "readings and the results are stored in data/sources/upanishads/brihad_readings.json and "
                         "mapping_brihad.json.",
        })
    return out, sorted(omitted)


# reading order of the works in the collection (the first six in the order of Item 869)
WORK_SEQUENCE = ["isa", "kena", "katha", "prasna", "mundaka", "mandukya", "aitareya", "taittiriya", "svetasvatara",
                 "chandogya", "brihadaranyaka"]

MS_INTRO = (
    "<p>The page images come from a single paper manuscript in the University of Pennsylvania Libraries, "
    "Ms. Coll. 390 Item 869, catalogued as 'Six early upanisads'. It has 16 leaves (13 x 27 cm) written in Devanagari, "
    "11 to 13 lines to a side, and is undated (the library assigns it to the 18th or 19th century). It contains the "
    "Isa, Kena, Katha, Prasna, Mundaka and Mandukya Upanisads in that order; its title page names a set of ten. "
    "Leaves are numbered in the right margin of each verso and carry abbreviated titles in the upper left margin.</p>"
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tif-dir", action="append", default=[], help="directory with OPenn TIFFs (repeatable)")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    make_scans(args.tif_dir, args.force)
    PUB_DIR.mkdir(parents=True, exist_ok=True)

    gretil_lic = "CC BY-NC-SA 4.0 (GRETIL, SUB Göttingen)"
    mapping_urls = [OPENN_ITEM, "https://openn.library.upenn.edu/Data/0002/mscoll390_item869/data/mscoll390_item869_TEI.xml"]
    rows, entries = [], []

    # ---------------- Isa ----------------
    sa, en = load_isa(), eng_isa()
    secs = []
    for _, a, b, pages, note in ISA_MAP:
        vs = range(a, b + 1)
        secs.append(build_section(f"{a}-{b}", f"Īśā Upaniṣad {a}-{b} (Kāṇva recension)",
                                  sup_join((v, sa[v]) for v in vs), sup_join((v, en[v]) for v in vs), pages, note))
    tid = PREFIX + "isa"
    entries.append((tid, entry_json(
        tid, "Isa Upanishad (Isavasya)",
        "The Isa (Isavasya) Upanishad, the closing chapter of the White Yajurveda Samhita, in Sanskrit and Max Müller's "
        "English, on two pages of a Sanskrit manuscript in the University of Pennsylvania.",
        "<p>The Isa or Isavasya Upanishad is the fortieth and last chapter of the Vajasaneyi Samhita of the White "
        "Yajurveda. Its eighteen verses open with the line that gives the text its name, 'All this is to be hidden in the "
        "Lord'. The Sanskrit here is the Kanva recension, the version commented on by Samkara, which matches the order of "
        "verses in the manuscript; the Madhyandina recension orders verses 9-14 differently.</p>"
        + MS_INTRO +
        "<p>The Isa occupies fol. 1v and 2r. The manuscript ends it with a colophon that names it as a chapter of the "
        "Yajurveda Samhita. Verses 1-9 stand on fol. 1v and verses 10-18 on fol. 2r.</p>",
        ["Sanskrit: GRETIL, Isopanisad (Kanva recension) with the commentary ascribed to Samkara, mula text only; input by the "
         "Sansknet project, checked by GRETIL against Limaye and Vadekar, Eighteen Principal Upanisads (1958).",
         "English: F. Max Müller, 'Vagasaneyi-samhita-upanishad', The Upanishads part I, Sacred Books of the East 1 (1879), "
         "from the proofread English Wikisource transcription; Müller's footnotes are not reproduced. Italic letters in "
         "Müller's spellings of Sanskrit names follow the printed book.",
         "The invocation 'oṃ pūrṇam adaḥ ...' written before verse 1 on fol. 1v is not translated by Müller and is not shown."],
        secs,
        GRETIL + "sa_IzopaniSad-or-IzAvAsyopaniSadkANva-recension-comm.xml", gretil_lic,
        f"F. Max Müller, The Upanishads I, SBE 1 (Oxford, 1879), {WS}{WS_PAGES['isa'].replace(' ', '_')}",
        "public domain (1879); Wikisource transcription CC BY-SA 4.0", "F. Max Müller (1879)", mapping_urls)))
    rows.append((tid, "Isa Upanishad (Isavasya)", 1, "isa", "Isa Upanishad, 18 verses (Kanva recension)"))

    # ---------------- Kena and Mundaka (Sanskrit: Nirnaya Sagar 1925, typed from the page images) ----------------
    ns_notes = (
        "Words are divided as in the print, which writes Sanskrit with sandhi and joins words in the usual Devanagari way; "
        "its sign for anusvara before a sibilant or h is given as ṃ. The printed verse numbers and colophons are left out.")
    sa, en = load_ns1925("kena"), eng_kena()
    keys = list(sa)
    secs = []
    for a, b, pages, note in KENA_MAP:
        ks = keys[keys.index(a):keys.index(b) + 1]
        kh = int(a.split(".")[0])
        v1, v2 = int(a.split(".")[1]), int(b.split(".")[1])
        secs.append(build_section(f"{kh}.{v1}-{v2}", f"Kena Upaniṣad {kh}.{v1}-{v2}",
                                  sup_join((k, sa[k]) for k in ks),
                                  sup_join((f"{kh}.{v}", en[(kh, v)]) for v in range(v1, v2 + 1)), pages, note))
    tid = PREFIX + "kena"
    entries.append((tid, entry_json(
        tid, "Kena Upanishad (Talavakara)",
        "The Kena Upanishad of the Samaveda, 'by whom is the mind sent forth?', in Sanskrit and Max Müller's English, "
        "on three pages of a Sanskrit manuscript at the University of Pennsylvania.",
        "<p>The Kena Upanishad takes its name from its first word, kena, 'by whom?'. It belongs to the Samaveda and is "
        "also called the Talavakara Upanishad, because it forms part of the Upanishad Brahmana of the Jaiminiya or "
        "Talavakara school. Its first two sections are in verse: a pupil asks by whose will the mind, the breath, speech, "
        "the eye and the ear do their work, and the teacher answers that it is Brahman, which is not the thing people "
        "worship as an object and which is known only by one who does not claim to know it. The last two sections are "
        "in prose. They tell how Brahman won a victory for the gods and appeared to them as a spirit (yaksha) that "
        "Agni could not burn and Vayu could not lift, and how Uma, daughter of Himavat, told Indra that it was Brahman.</p>"
        + MS_INTRO +
        "<p>The Kena follows the Isa in the manuscript. Its opening invocation begins at the foot of fol. 2r; the text "
        "itself runs from fol. 2v line 1 to fol. 3v line 10, where the scribe closes it with the colophon 'iti "
        "kenopaniṣat samāptaḥ'. Each section below holds the verses of one khanda that end on one page; a verse that "
        "begins at the foot of the previous page is shown with both pages.</p>"
        "<p>No openly licensed digital text of the Sanskrit Kena was found, so the Sanskrit here was typed from the "
        "page images of a printed edition of 1925 and transliterated. The manuscript's readings differ from it in a few "
        "places; the scan notes name those checked on the pages.</p>",
        ["Sanskrit: Isadyastottarasatopanisadah (108 Upanishads), ed. V. L. Sharma Panshikar (Bombay: Nirnaya Sagar "
         "Press, 1925), pp. 2-3, typed for this collection from the page images of the archive.org copy and transliterated "
         "from Devanagari into IAST letter by letter (data/sources/upanishads/ns1925/kena.txt). GRETIL has no Kena of "
         "its own and points to TITUS, whose files may not be republished. " + ns_notes,
         "The edition prints verses 1.3 and 1.4 as one verse (its no. 3), joined by sandhi (anuśiṣyād anyad eva); they "
         "are shown together as 1.3-4. Müller numbers them 3 and 4.",
         "Readings of this printing that differ from most editions are kept as printed: 1.9 prāṇīyate (praṇīyate), 3.5 "
         "yasmiṃstvayi (tasmiṃs tvayi, as in 3.9), 4.7 uktā ya upaniṣad (uktā ta upaniṣad), 4.9 pāpmānamante (pāpmānam "
         "anante). The manuscript has the usual readings in all four places (see the scan notes).",
         "English: F. Max Müller, 'Talavakara-upanishad', The Upanishads part I, Sacred Books of the East 1 (1879), "
         "pp. 147-152, from the proofread English Wikisource transcription, compared word by word with the archive.org OCR "
         "of the printed book (copy upanishads01mluoft); no differences other than OCR errors were found. Footnotes are not "
         "reproduced.",
         "The invocation 'oṃ āpyāyantu mamāṅgāni ...' that opens the Kena in the edition and in the manuscript (fol. 2r "
         "line 11 to fol. 2v line 1) is not translated by Müller and is not shown."],
        secs, NS1925 + ", pp. 2-3", NS1925_LIC,
        f"F. Max Müller, The Upanishads I, SBE 1 (Oxford, 1879), {WS}{WS_PAGES['kena'].replace(' ', '_')}",
        "public domain (1879); Wikisource transcription CC BY-SA 4.0", "F. Max Müller (1879)", mapping_urls,
        sa_label="Nirnaya Sagar 1925 Sanskrit")))
    rows.append((tid, "Kena Upanishad (Talavakara)", 1.5, "kena", "Kena Upanishad"))

    sa, en = load_ns1925("mundaka"), eng_mundaka()
    keys = list(sa)
    mtitle = {1: "the higher and the lower knowledge", 2: "the imperishable Person and the bow of Om",
              3: "the two birds; truth alone conquers"}
    msum = {1: "The first mundaka gives the line of teachers from Brahma to Angiras, Saunaka's question 'what is that "
               "through which, when it is known, everything else becomes known?', and the answer: there are two "
               "kinds of knowledge, the lower (the four Vedas and the six auxiliary sciences) and the higher, by which the "
               "imperishable is apprehended. It then describes the fire sacrifice and its seven tongues of flame and "
               "warns that sacrifices are frail boats; the wise go to a teacher, fuel in hand, to learn of Brahman.",
            2: "The second mundaka teaches that all things come forth from the imperishable Person as sparks from a "
               "fire, describes the cosmic body of that Person, and compares meditation to archery: the Upanishad is the "
               "bow, Om the bow-string, the self the arrow, Brahman the target.",
            3: "The third mundaka opens with the two birds on one tree, one eating the fruit and one looking on, and "
               "contains the line 'truth alone conquers, not untruth' (satyam eva jayate, 3.1.6), now the national motto "
               "of India. It ends with the sage freed from name and form as rivers lose name and form in the sea."}
    for mu in (1, 2, 3):
        secs = []
        for a, b, pages, note in MUNDAKA_MAP[mu]:
            ks = keys[keys.index(a):keys.index(b) + 1]
            kh = int(a.split(".")[1])
            v1, v2 = int(a.split(".")[2]), int(b.split(".")[2])
            secs.append(build_section(f"{mu}.{kh}.{v1}-{v2}", f"Muṇḍaka Upaniṣad {mu}.{kh}.{v1}-{v2}",
                                      sup_join((k, sa[k]) for k in ks),
                                      sup_join((f"{mu}.{kh}.{v}", en[(mu, kh, v)]) for v in range(v1, v2 + 1)),
                                      pages, note))
        tid = PREFIX + f"mundaka-{mu}"
        title = f"Mundaka Upanishad, Mundaka {mu} ({mtitle[mu]})"
        fols = {1: "fol. 12v-13v", 2: "fol. 13v-14v", 3: "fol. 14v-15v"}[mu]
        entries.append((tid, entry_json(
            tid, title,
            f"The Mundaka Upanishad, chapter {mu} of 3, in Sanskrit and Max Müller's English, mapped to the pages of an "
            "18th or 19th century Sanskrit manuscript at the University of Pennsylvania.",
            "<p>The Mundaka Upanishad belongs to the Atharvaveda. In three chapters (mundakas) of two sections (khandas) "
            "each, the sage Angiras answers the householder Saunaka, who has asked what it is that, once known, makes "
            f"everything known. This entry gives chapter {mu}. {msum[mu]}</p>" + MS_INTRO +
            "<p>The Mundaka follows the Prasna in the manuscript and runs from fol. 12v line 7 to fol. 15v line 12; this "
            f"chapter stands on {fols}. The scribe numbers the khandas continuously (||1|| to ||6||, the fourth written "
            "below the last line of fol. 14v) and closes the second and third chapters with colophons. Each section below "
            "holds the verses of one khanda that end on one page; a verse that begins at the foot of the previous page is "
            "shown with both pages.</p>"
            "<p>No openly licensed digital text of the Sanskrit Mundaka was found, so the Sanskrit here was typed from the "
            "page images of a printed edition of 1925 and transliterated.</p>",
            ["Sanskrit: Isadyastottarasatopanisadah (108 Upanishads), ed. V. L. Sharma Panshikar (Bombay: Nirnaya Sagar "
             "Press, 1925), pp. 14-18, typed for this collection from the page images of the archive.org copy and "
             "transliterated from Devanagari into IAST letter by letter (data/sources/upanishads/ns1925/mundaka.txt). "
             "GRETIL has no Mundaka of its own and points to TITUS, whose files may not be republished; the Sanskrit "
             "Wikisource text has many misprints. " + ns_notes,
             "Readings of this printing that differ from most editions are kept as printed, among them 2.1.8 praṇā "
             "(prāṇā), 2.1.9 rasāś ca (rasaś ca; the manuscript also has rasāś ca) and 3.2.6 parāmṛtāt (parāmṛtāḥ).",
             "English: F. Max Müller, 'Mundaka-upanishad', The Upanishads part II, Sacred Books of the East 15 (1884), "
             "pp. 27-42, from the English Wikisource transcription, compared word by word with the archive.org OCR of the "
             "printed book (copy p2upanishads00mluoft). Three transcription slips are corrected to the printed page "
             "(checked on the page images, pp. 27, 31, 37): 1.1.1 'knowlede', 1.2.4 'Visvarutpi' (printed Visvarupi), "
             "2.2.9 'the light of light' (printed 'the light of lights'). Footnotes are not reproduced."],
            secs, NS1925 + ", pp. 14-18", NS1925_LIC,
            f"F. Max Müller, The Upanishads II, SBE 15 (Oxford, 1884), {WS}{WS_PAGES['mundaka'].replace(' ', '_')}",
            "public domain (1884); Wikisource transcription CC BY-SA 4.0", "F. Max Müller (1884)", mapping_urls,
            sa_label="Nirnaya Sagar 1925 Sanskrit")))
        rows.append((tid, title, 13 + mu / 10, "mundaka", f"Mundaka Upanishad {mu}"))

    # ---------------- Svetasvatara (Item 1203) ----------------
    sa, en = load_svetasvatara(), eng_svetasvatara()
    secs = []
    for a, v1, v2, pages, note in SVETASVATARA_MAP:
        sid = f"{a}.{v1}" if v1 == v2 else f"{a}.{v1}-{v2}"
        secs.append(build_section(sid, f"Śvetāśvatara Upaniṣad {sid}", sup_join((f"{a}.{v}", sa[(a, v)]) for v in range(v1, v2 + 1)),
                                  sup_join((f"{a}.{v}", en[(a, v)]) for v in range(v1, v2 + 1)), pages, note, item="1203"))
    tid = PREFIX + "svetasvatara"
    m1203 = ["https://openn.library.upenn.edu/Data/0002/html/mscoll390_item1203.html",
             "https://openn.library.upenn.edu/Data/0002/mscoll390_item1203/data/mscoll390_item1203_TEI.xml"]
    entries.append((tid, entry_json(
        tid, "Svetasvatara Upanishad",
        "The Svetasvatara Upanishad of the Black Yajurveda, on the one god Rudra-Siva who rules the wheel of Brahman, in "
        "Sanskrit and Max Müller's English, mapped verse by verse to a Sanskrit manuscript at the University of Pennsylvania.",
        "<p>The Svetasvatara Upanishad belongs to the Black Yajurveda and is named after the sage Svetasvatara, who is said "
        "in its last chapter to have taught it. In six chapters (adhyayas) of verse it asks what the cause of the world is, "
        "and answers with a personal god, Rudra or Siva, the lord who rules nature (prakriti) as a magician rules his art "
        "(maya) and who is known in the heart through meditation and yoga. Its second chapter gives the earliest description "
        "of yogic practice in the Upanishads; its last verses speak of devotion (bhakti) to God and to the teacher. Several "
        "verses are shared with the Katha and Mundaka Upanishads and with the Vedic hymns.</p>"
        "<p>The page images come from University of Pennsylvania Libraries, Ms. Coll. 390 Item 1203, a paper manuscript of "
        "nine leaves (11 x 25 cm) in Devanagari, 9 lines to a side, undated (catalogued 18th or 19th century). Mistakes are "
        "blacked out and a few omitted words are added in the margins. The scribe numbers most verses and closes each "
        "adhyaya with a colophon; his numbers run behind the edition's in some chapters, so the verses were identified by "
        "their words. He abbreviates four verses that occur elsewhere (3.14, 3.15, 4.6, 4.8) to their first and last words. "
        "Each section below holds the verses of one adhyaya that end on one page; a verse that begins on the previous page "
        "is shown with both pages.</p>",
        ["Sanskrit: GRETIL, Svetasvataropanisad (input by S. H., proofread by John Manetta, after the electronic text of "
         "Sanskrit Documents), verse numbers adhyaya.verse. The opening words 'oṃ brahmavādino vadanti', which the file "
         "prints before 1.1, are not shown; the manuscript has them at the start of fol. 1v.",
         "Verses 3.14, 3.15, 4.6 and 4.8 are given in full in the Sanskrit and English, but the manuscript writes only their "
         "first and last words (see the scan notes).",
         "English: F. Max Müller, 'Svetasvatara-upanishad', The Upanishads part II, Sacred Books of the East 15 (1884), "
         "pp. 231-267. No proofread transcription exists online, so the text was transcribed for this collection from the "
         "page images of the archive.org copy p2upanishads00mluoft and checked word by word against the OCR of that copy and "
         "of a second copy (upanishads02ml); every difference was looked up on the page images "
         "(data/sources/upanishads/english/muller1884_svetasvatara.txt). Footnotes are not reproduced. Müller's verse "
         "numbers agree with the Sanskrit edition throughout."],
        secs,
        GRETIL + "sa_zvetAzvataropaniSad.xml", gretil_lic,
        "F. Max Müller, The Upanishads II, SBE 15 (Oxford, 1884), pp. 231-267, transcribed from the page images: "
        "https://archive.org/details/p2upanishads00mluoft/page/n288",
        "public domain (1884)", "F. Max Müller (1884)", m1203, item="1203")))
    rows.append((tid, "Svetasvatara Upanishad", 0, "svetasvatara", "Svetasvatara Upanishad"))

    # ---------------- Taittiriya (Item 868) ----------------
    sa, en = load_taittiriya(), eng_taittiriya()
    m868 = ["https://openn.library.upenn.edu/Data/0002/html/mscoll390_item868.html",
            "https://openn.library.upenn.edu/Data/0002/mscoll390_item868/data/mscoll390_item868_TEI.xml"]
    for valli in (1, 2, 3):
        secs = []
        for v, a, pages, note in TAITTIRIYA_MAP:
            if v != valli:
                continue
            paras = sa[(v, a)]
            pnums = {p for p, _ in paras}
            sa_html = sup_join(paras)
            en_lines = []
            for ln in en[(v, a)]:
                m = re.match(r"^(\d+)\.\s+(.*)$", ln)
                if m and int(m.group(1)) in pnums:
                    en_lines.append(f"<sup>{m.group(1)}</sup>{m.group(2)}")
                else:
                    en_lines.append(ln)
            extra = ""
            if (v, a) in ((2, 1), (3, 1)):
                extra = (" The invocation on this page (‹saha nāv avatu›) is not in the Sanskrit text used and its English is "
                         "not shown.")
            if (v, a) == (3, 10):
                extra = (" The manuscript has ‹ya evaṃ veda› before ‹kṣema iti vāci›, which the Sanskrit text used does not "
                         "print.")
            secs.append(build_section(f"{v}.{a}", f"Taittirīya Upaniṣad {v}.{a} ({TAITTIRIYA_VALLI[v][1]}, anuvāka {a})",
                                      sa_html, "<br>".join(en_lines), pages, note, extra, item="868"))
        tid = PREFIX + f"taittiriya-{valli}"
        title = f"Taittiriya Upanishad, {TAITTIRIYA_VALLI[valli][0]}"
        intro_valli = {
            1: "<p>The first vallī (chapter) is a manual for the Vedic student: it opens with prayers for the teacher and "
               "pupil, explains the 'great combinations' (mahāsaṃhitā) of the worlds, lights, knowledge, offspring and "
               "body, teaches the sacred interjections bhūḥ, bhuvaḥ, suvaḥ and mahaḥ and the syllable Om, and ends with "
               "the teacher's charge to the departing pupil ('Say what is true! Do thy duty! ... Let thy mother be to thee "
               "like unto a god!').</p>",
            2: "<p>The second vallī, on bliss (ānanda), describes the Self in five sheaths, one inside the other: the self "
               "made of food, of breath, of mind, of understanding and of bliss. It contains the account of creation from "
               "the Self (ether, air, fire, water, earth) and a scale of bliss rising by hundreds from the human to the "
               "bliss of Brahman.</p>",
            3: "<p>The third vallī tells how Bhṛgu, son of Varuṇa, learned by penance (tapas) that Brahman is food, then "
               "breath, mind, understanding, and at last bliss, and closes with rules about food and the song of the one "
               "who has reached the Self ('I am food, I am food, I am food!').</p>",
        }[valli]
        entries.append((tid, entry_json(
            tid, title,
            f"The {['first', 'second', 'third'][valli - 1]} chapter of the Taittiriya Upanishad of the Black Yajurveda in "
            "Sanskrit and Max Müller's English, mapped section by section to a Sanskrit manuscript at the University of "
            "Pennsylvania.",
            "<p>The Taittiriya Upanishad belongs to the Taittiriya school of the Black Yajurveda, where it forms "
            "chapters 7-9 of the Taittiriya Aranyaka. It has three chapters (vallīs), each divided into lessons "
            "(anuvākas).</p>" + intro_valli +
            "<p>The page images come from University of Pennsylvania Libraries, Ms. Coll. 390 Item 868, a paper manuscript "
            "of ten leaves (13 x 28 cm) in Devanagari, 10 to 12 lines to a side, with red accent marks and double red "
            "margin lines, undated (catalogued 18th or 19th century). The scribe closes each anuvāka with its number and a "
            "short summary line naming its first words and its number of sentences, so every anuvāka could be found on the "
            "pages; each section below is one anuvāka, shown with the page or pages that carry it.</p>",
            ["Sanskrit: GRETIL, Taittirīya-Upaniṣad with Śaṃkarabhāṣya (data entry Ivan Andrijanić, after Ten Principal "
             "Upaniṣads with Śaṅkarabhāṣya, Motilal Banarsidass 1964), the text of the Upanishad only, paragraph numbers "
             "vallī.anuvāka.paragraph. The edition's closing words for anuvākas 1 and 2 of the first vallī ('iti ... "
             "'nuvākaḥ') are left out. The Sanskrit shown is the edition text, not a transcription of the manuscript; "
             "the manuscript's summary lines and invocations are not shown.",
             "English: F. Max Müller, 'Taittirîyaka-upanishad', The Upanishads part II, Sacred Books of the East 15 (1884), "
             "pp. 45-69. No proofread transcription exists online, so the text was transcribed for this collection from the "
             "page images of the archive.org copy p2upanishads00mluoft and checked word by word against the OCR of that "
             "copy; every difference was looked up on the page images "
             "(data/sources/upanishads/english/muller1884_taittiriya.txt). Footnotes are not reproduced. Müller's "
             "parenthesized numbers such as '(1-5)' count the short sentences of the anuvāka and are kept as printed.",
             ] + (["Müller prints an invocation ('Harih, Om! May it (the Brahman) protect us both ...') before the first "
                   "anuvāka of this vallī and does not count it as an anuvāka. The Sanskrit text used does not include it, so "
                   "it is not shown; the manuscript has it before the vallī."] if valli in (2, 3) else []),
            secs,
            GRETIL + "sa_taittirIyopaniSad-zaMkarabhASya.xml", gretil_lic,
            "F. Max Müller, The Upanishads II, SBE 15 (Oxford, 1884), pp. 45-69, transcribed from the page images: "
            "https://archive.org/details/p2upanishads00mluoft/page/n102",
            "public domain (1884)", "F. Max Müller (1884)", m868, item="868")))
        rows.append((tid, title, valli, "taittiriya", f"Taittiriya Upanishad {valli}"))

    # ---------------- Katha ----------------
    sa, en = load_katha(), eng_katha()
    vnames = {1: ("I", 1), 2: ("I", 2), 3: ("I", 3), 4: ("II", 1), 5: ("II", 2), 6: ("II", 3)}
    for v in range(1, 7):
        adh, val = vnames[v]
        secs = []
        for a, b, pages, note in KATHA_MAP[v]:
            vs = range(a, b + 1)
            ad_n = 1 if adh == "I" else 2
            secs.append(build_section(f"{ad_n}.{val}.{a}-{b}", f"Kaṭha Upaniṣad {ad_n}.{val}.{a}-{b} (vallī {v})",
                                      sup_join((x, sa[(v, x)]) for x in vs), sup_join((x, en[(v, x)]) for x in vs), pages, note))
        tid = PREFIX + f"katha-{v}"
        title = f"Katha Upanishad, Adhyaya {adh}, Valli {val}"
        intro = (
            f"<p>The Katha Upanishad belongs to the Black Yajurveda. It tells how the boy Naciketas, given to Death by his "
            f"father, waits three nights at Death's house and is granted three wishes; the third, to know what happens to a "
            f"man after death, leads to Death's teaching on the Self. The text has two adhyayas of three vallis each. This "
            f"entry gives valli {v} of 6 (adhyaya {adh}, valli {val}).</p>" + MS_INTRO +
            "<p>The Katha runs from fol. 3v to fol. 8v of the manuscript. The scribe closes each valli with a colophon "
            "(for example 'iti prathamādhyāye prathamavallī'), which makes the valli boundaries visible on the pages. "
            "Each section below holds the verses that end on one page; a verse that begins at the foot of the previous "
            "page is shown with both pages.</p>")
        entries.append((tid, entry_json(
            tid, title,
            f"Katha Upanishad {adh}.{val} (valli {v} of 6) in Sanskrit and Max Müller's English, mapped verse by verse to the "
            f"pages of an 18th or 19th century Sanskrit manuscript at the University of Pennsylvania.",
            intro,
            ["Sanskrit: GRETIL, Kathopanisad, input by the Vienna University student team after P. Olivelle, The Early "
             "Upanisads (1998). Verse numbers follow the edition; the manuscript has none.",
             "English: F. Max Müller, 'Katha-upanishad', The Upanishads part II, Sacred Books of the East 15 (1884), from the "
             "proofread English Wikisource transcription. Müller numbers the vallis of the second adhyaya IV-VI; his verse "
             "numbers agree with the Sanskrit. Footnotes are not reproduced.",
             "Four slips in the Wikisource transcription are corrected to the printed page (SBE 15 pp. 4, 11, 13, 23): "
             "I.1.13 'fire-sacrificef', I.2.23 'can be can gained', I.3.13 'whichs', II.3.15 'Whean'. The transcription "
             "also numbers I.3.15-17 as 18-20; the book has 15-17.",
             "Müller ends the sixth valli with a 19th paragraph, the closing prayer 'May He protect us both!' "
             "(saha nāv avatu). It is not part of the edited Sanskrit text and is not shown; in the manuscript this prayer "
             "stands on fol. 8v line 11 as the opening invocation of the Prasna."],
            secs,
            GRETIL + "sa_kathopaniSad.xml", gretil_lic,
            f"F. Max Müller, The Upanishads II, SBE 15 (Oxford, 1884), {WS}{WS_PAGES['katha'].replace(' ', '_')}",
            "public domain (1884); Wikisource transcription CC BY-SA 4.0", "F. Max Müller (1884)", mapping_urls)))
        rows.append((tid, title, 1 + v, "katha", f"Katha Upanishad {adh}.{val}"))

    # ---------------- Prasna ----------------
    sa, en = load_prasna(), eng_prasna()
    asker = {1: "Kabandhin Katyayana", 2: "Bhargava Vaidarbhi", 3: "Kausalya Asvalayana",
             4: "Sauryayanin Gargya", 5: "Saibya Satyakama", 6: "Sukesas Bharadvaja"}
    for q in range(1, 7):
        secs = []
        for a, b, pages, note in PRASNA_MAP[q]:
            vs = range(a, b + 1)
            secs.append(build_section(f"{q}.{a}-{b}", f"Praśna Upaniṣad {q}.{a}-{b}",
                                      sup_join((x, sa[(q, x)]) for x in vs), sup_join((x, en[(q, x)]) for x in vs), pages, note))
        tid = PREFIX + f"prasna-{q}"
        title = f"Prasna Upanishad, Question {q}"
        intro = (
            "<p>The Prasna ('Question') Upanishad belongs to the Atharvaveda (Paippalada school). Six students come to the "
            "sage Pippalada, and after a year of discipline each asks one question: on the origin of creatures, the powers "
            "that sustain the body, the breath, sleep and dreaming, meditation on the syllable Om, and the person of "
            f"sixteen parts. This entry gives question {q}, asked by {asker[q]}.</p>" + MS_INTRO +
            "<p>The Prasna runs from fol. 8v to fol. 12v. The scribe numbers the end of each question (||1|| to ||6||) and "
            "groups the questions in pairs as three adhyayas. Each section below holds the paragraphs that end on one page; "
            "a paragraph that begins on the previous page is shown with both pages.</p>")
        entries.append((tid, entry_json(
            tid, title,
            f"Prasna Upanishad, question {q} of 6, in Sanskrit and Max Müller's English, mapped to the pages of an 18th or "
            f"19th century Sanskrit manuscript at the University of Pennsylvania.",
            intro,
            ["Sanskrit: GRETIL, Prasnopanisad with the commentary ascribed to Samkara, mula text only; input by the Sansknet "
             "project. Paragraph numbers follow the edition; the manuscript has none.",
             "Prasna 2.9: the GRETIL file (TEI and legacy mula file alike) prints Samkara's paraphrase in place of this verse, "
             "so its Sanskrit is left out and marked [...]; the verse itself can be read on fol. 10r lines 7-8 of the manuscript.",
             "English: F. Max Müller, 'Prasña-upanishad', The Upanishads part II, Sacred Books of the East 15 (1884), from the "
             "proofread English Wikisource transcription. Footnotes are not reproduced."],
            secs,
            GRETIL + "sa_praznopaniSad-comm.xml", gretil_lic,
            f"F. Max Müller, The Upanishads II, SBE 15 (Oxford, 1884), {WS}{WS_PAGES['prasna'].replace(' ', '_')}",
            "public domain (1884); Wikisource transcription CC BY-SA 4.0", "F. Max Müller (1884)", mapping_urls)))
        rows.append((tid, title, 7 + q, "prasna", f"Prasna Upanishad, question {q}"))

    # ---------------- Chandogya 6 (item 1213) ----------------
    sa, en = load_chandogya6(), eng_chandogya6()
    secs = []
    for k, a, b, pages, note in CHANDOGYA6_MAP:
        vs = list(range(a, b + 1))
        sa_html = sup_join((v, sa[(k, v)]) for v in vs)
        en_pairs = []
        for v in vs:
            if k in (15, 16) and v == 3:
                continue                        # Müller's paragraph 2 covers the edition's 2 and 3
            label = "2-3" if (k in (15, 16) and v == 2) else v
            en_pairs.append((label, en[(k, v)]))
        sid = f"6.{k}.{a}" if a == b else f"6.{k}.{a}-{b}"
        secs.append(build_section(sid, f"Chāndogya Upaniṣad {sid}", sa_html, sup_join(en_pairs), pages, note, item="1213"))
    tid = PREFIX + "chandogya-6"
    m1213 = ["https://openn.library.upenn.edu/Data/0002/html/mscoll390_item1213.html",
             "https://openn.library.upenn.edu/Data/0002/mscoll390_item1213/data/mscoll390_item1213_TEI.xml"]
    entries.append((tid, entry_json(
        tid, "Chandogya Upanishad, Prapathaka 6 (Tat tvam asi)",
        "The sixth chapter of the Chandogya Upanishad, Uddalaka's teaching to his son Svetaketu ending 'thou art that' "
        "(tat tvam asi), in Sanskrit and Max Müller's English, mapped to a Sanskrit manuscript copied in 1836.",
        "<p>The Chandogya Upanishad belongs to the Samaveda. Its sixth chapter (prapathaka) is a dialogue between the "
        "teacher Uddalaka Aruni and his son Svetaketu, who returns home proud of his learning after twelve years of study. "
        "Through a series of examples (clay and its products, honey gathered from many trees, rivers merging in the sea, "
        "the seed of the banyan, salt dissolved in water) the father teaches that all things come from Being (sat), and "
        "closes each lesson with the words 'that is the Self; thou art that, Svetaketu' (tat tvam asi). The chapter has "
        "sixteen khandas.</p>"
        "<p>The page images come from University of Pennsylvania Libraries, Ms. Coll. 390 Item 1213, a paper manuscript of "
        "seven leaves (11 x 24 cm) that holds the sixth prapathaka alone, in Devanagari with red accent marks, 9 to 10 "
        "lines to a side. Its colophon on fol. 7v is dated saka 1758 (1836 CE). The scribe marks the end of each khanda "
        "with its number (||1|| to ||16||) but does not number paragraphs; paragraphs were located by their words. Each "
        "section below holds the paragraphs of one khanda that end on one page; a paragraph that begins on the previous "
        "page is shown with both pages.</p>",
        ["Sanskrit: GRETIL, Chandogyopanisad with the commentary ascribed to Samkara, mula text only; input by the Sansknet "
         "project. In 6.13.2 a legacy encoding artifact ('an;gāsyāntād') is shown as aṅgāsyāntād. Paragraph 6.2.4 is "
         "entered in GRETIL without word division; it is shown as given.",
         "English: F. Max Müller, 'Khandogya-upanishad, Sixth Prapathaka', The Upanishads part I, Sacred Books of the East 1 "
         "(1879), from the proofread English Wikisource transcription; footnotes are not reproduced. One transcription slip "
         "is corrected to the printed page (6.11.2 'leaves at second' for 'leaves a second').",
         "Müller divides khandas 15 and 16 into two paragraphs each; his second paragraph covers Sanskrit paragraphs 2 and 3 "
         "and is numbered 2-3 here. Elsewhere his paragraph breaks fall in a few places a clause earlier or later than the "
         "Sanskrit numbering (6.7.3-5, 6.11.2-3, 6.12.2-3, 6.13.1-2); each such case lies inside one section except 6.11, "
         "explained in its scan note."],
        secs,
        GRETIL + "sa_chAndogyopaniSad-comm.xml", gretil_lic,
        f"F. Max Müller, The Upanishads I, SBE 1 (Oxford, 1879), {WS}{WS_PAGES['chandogya6'].replace(' ', '_')}",
        "public domain (1879); Wikisource transcription CC BY-SA 4.0", "F. Max Müller (1879)", m1213, item="1213")))
    rows.append((tid, "Chandogya Upanishad, Prapathaka 6 (Tat tvam asi)", chu_order(6), "chandogya", "Chandogya Upanishad 6"))

    # ---------------- Aitareya (item 1216) ----------------
    sa = load_aitareya()
    mu = json.loads((SRC / "english" / "muller1879_aitareya.json").read_text(encoding="utf-8"))
    en = dict(mu["verses"])
    en["1.1.1"] = mu["preface_1.1.1"] + "<br>" + en["1.1.1"]
    en["2.1"] = mu["pre_2.1"] + "<br>" + en["2.1"]
    en["3.1"] = mu["pre_3.1"] + "<br>" + en["3.1"]
    order_ait = list(sa)
    secs = []
    for a, b, pages, note in AITAREYA_MAP:
        vs = order_ait[order_ait.index(a):order_ait.index(b) + 1]
        sid = a if a == b else f"{a}-{b}"
        secs.append(build_section(sid, f"Aitareya Upaniṣad {sid}", sup_join((v, sa[v]) for v in vs),
                                  sup_join((v, en[v]) for v in vs), pages, note, item="1216"))
    tid = PREFIX + "aitareya"
    m1216 = ["https://openn.library.upenn.edu/Data/0002/html/mscoll390_item1216.html",
             "https://openn.library.upenn.edu/Data/0002/mscoll390_item1216/data/mscoll390_item1216_TEI.xml"]
    entries.append((tid, entry_json(
        tid, "Aitareya Upanishad",
        "The Aitareya Upanishad of the Rigveda, on the Self that created the worlds and entered the body, ending 'knowledge "
        "is Brahman', in Sanskrit and Max Müller's English, mapped to the pages of a Sanskrit manuscript at the University "
        "of Pennsylvania.",
        "<p>The Aitareya Upanishad belongs to the Rigveda and forms chapters 4-6 of the second book of the Aitareya "
        "Aranyaka. It tells how the Self, alone in the beginning, sent forth the worlds and a cosmic person, from whose "
        "body the senses and their gods came forth; how the gods were given a place in man; how the Self entered the body "
        "through the suture of the skull; and, in its last chapter, identifies the Self with knowledge (prajnana): "
        "'knowledge is Brahman'. Its second chapter speaks of the three births of a man.</p>"
        "<p>The page images come from University of Pennsylvania Libraries, Ms. Coll. 390 Item 1216, a paper manuscript of "
        "seven leaves (10 x 24 cm) written in Devanagari with red accent marks, 7 lines to a side, undated (catalogued 18th "
        "or 19th century). The scribe numbers the khandas continuously from 1 to 5 and closes with a colophon naming the "
        "text as the Aitareyopanisad of the Asvalayana school of the Rigveda. On fol. 6v he began to copy the next text, "
        "a Narayanopanisad, by mistake, then covered those six lines in yellow and finished the Aitareya.</p>"
        "<p>The verse division is Samkara's (1.1.1-3.4), which Müller marks with numbers in parentheses. Each section "
        "below holds the verses that end on one page, with the pages they occupy.</p>",
        ["Sanskrit: GRETIL, Aitareyopanisad with the commentary ascribed to Samkara, mula text only (input by the Sansknet "
         "project).",
         "English: F. Max Müller, The Upanishads part I, Sacred Books of the East 1 (1879), Aitareya-aranyaka II.4-6, "
         "pp. 237-246, transcribed for this edition from the page images of the 1879 printing (Wikimedia Commons scan of "
         "SBE vol. 1) with the archive.org OCR as a draft. Müller's paragraph numbers (after Sayana) and footnotes are left "
         "out; his parenthesized numbers for Samkara's divisions give the verse division used here. Müller places the "
         "words 'And this has been declared by a Rishi' at the end of 2.4; the Sanskrit edition begins 2.5 with them.",
         "Müller's opening 'Adoration to the Highest Self. Hari, Om!' and his sentences 'Let the women who are with child "
         "move away!' (before 2.1) and 'Let the women go back to their place.' (before 3.1) translate words that stand in "
         "this manuscript ('apakrāmantu garbhiṇyaḥ', fol. 4v line 4; 'yathāsthānaṃ garbhiṇyaḥ', fol. 5v line 4) but not "
         "in the GRETIL text, so the English has them while the Sanskrit shown does not.",
         "Müller's seventh adhyaya, the closing prayer 'My speech rests in the mind' (vāṅ me manasi), is written in the "
         "manuscript on fol. 7r but is not part of the GRETIL text and is not shown."],
        secs,
        GRETIL + "sa_aitareyopaniSad-comm.xml", gretil_lic,
        "F. Max Müller, The Upanishads I, SBE 1 (Oxford, 1879), pp. 237-246, transcribed from the page images: "
        "https://commons.wikimedia.org/wiki/File:Sacred_Books_of_the_East_-_Volume_1.djvu (pages 351-360)",
        "public domain (1879)", "F. Max Müller (1879)", m1216, item="1216")))
    rows.append((tid, "Aitareya Upanishad", 15, "aitareya", "Aitareya Upanishad"))

    # ---------------- Chandogya 1-5, 7, 8 (item 945) ----------------
    m945 = json.loads((SRC / "mapping_945.json").read_text(encoding="utf-8"))
    urls945 = ["https://openn.library.upenn.edu/Data/0002/html/mscoll390_item945.html",
               "https://openn.library.upenn.edu/Data/0002/mscoll390_item945/data/mscoll390_item945_TEI.xml"]
    for pr in (1, 2, 3, 4, 5, 7, 8):
        sa_pr, en_pr = load_chandogya(pr), eng_chandogya_labeled(pr)
        pages_pr = m945[str(pr)]
        secs, omitted = chandogya_sections(pr, sa_pr, en_pr, pages_pr)
        f_first, f_last = pages_pr[0]["page"], pages_pr[-1]["page"]
        fol = lambda f: f"{f[1:3].lstrip('0')}{f[3]}"
        tid = PREFIX + f"chandogya-{pr}"
        title = f"Chandogya Upanishad, Prapathaka {pr} ({CHU_TITLES[pr]})"
        gap_txt = ""
        if omitted:
            gap_txt = (f" The copyist left out paragraphs {pr}.{omitted[0][0]}.{omitted[0][1]}-{omitted[-1][1]} (his eye "
                       "passed between repeated words); they are not shown, because no page of this manuscript carries them.")
        notes_pr = [pg["note"] for pg in pages_pr if pg.get("note")]
        intro = (
            "<p>The Chandogya Upanishad belongs to the Samaveda and is one of the two longest and oldest Upanishads. "
            f"It has eight chapters (prapathakas). This entry gives chapter {pr}. {CHU_SUMMARY[pr]}</p>"
            "<p>The page images come from University of Pennsylvania Libraries, Ms. Coll. 390 Item 945, a paper manuscript of "
            "74 leaves (11 x 17 cm) holding the whole Chandogya Upanishad, written in Devanagari, 10 to 11 lines to a side, on "
            "blue machine-made paper with watermarks; it is undated (catalogued 18th or 19th century). The scribe numbers the "
            "khandas and closes each chapter with a colophon, but does not number paragraphs. "
            f"Chapter {pr} runs from fol. {fol(f_first)} to fol. {fol(f_last)}.</p>"
            "<p>For every page, the first and last words were read on the image and found in the edited text; the page "
            "boundaries follow from them. Each section below holds the paragraphs that end on one page, with every page "
            f"they occupy.{gap_txt}</p>")
        tnotes = [
            "Sanskrit: GRETIL, Chandogyopanisad with the commentary ascribed to Samkara, mula text only (input by the Sansknet "
            "project). Paragraph numbers (khanda.paragraph) follow the edition. Three legacy encoding artifacts in GRETIL "
            "chapter 2 ('saptavidh.am', 'brahmavarcasy:', 'tejasvy:') are normalized.",
            "English: F. Max Müller, 'Khandogya-upanishad', The Upanishads part I, Sacred Books of the East 1 (1879), from the "
            "proofread English Wikisource transcription; footnotes are not reproduced. Where Müller divides a khanda into a "
            "different number of paragraphs than the Sanskrit edition, the whole khanda stands in one section and keeps his "
            "numbers. In other khandas his paragraph breaks sometimes fall a clause earlier or later than the Sanskrit ones.",
            "Transcription slips corrected to the printed page: 1.9.2 'udîttha' (printed udgîtha), 3.16.2 'sacrifices' "
            "(sacrificer,), 4.6.1 'toward' (towards), 7.25.1 'alt' (all); the stray heading 'Elventh Khanda' inside 2.10.6 "
            "is removed. 1.2.1 'Whent he' is a misprint in the book itself and is kept as printed.",
            "The manuscript readings differ from the edition in places; the Sanskrit shown is the edition text."] + notes_pr
        entries.append((tid, entry_json(
            tid, title,
            f"Chapter {pr} of the Chandogya Upanishad in Sanskrit and Max Müller's English, each passage linked to the page "
            "of a Sanskrit manuscript of the whole Upanishad at the University of Pennsylvania (Ms. Coll. 390 Item 945).",
            intro, tnotes, secs,
            GRETIL + "sa_chAndogyopaniSad-comm.xml", gretil_lic,
            f"F. Max Müller, The Upanishads I, SBE 1 (Oxford, 1879), {WS}{WS_PAGES[f'chandogya{pr}'].replace(' ', '_')}",
            "public domain (1879); Wikisource transcription CC BY-SA 4.0", "F. Max Müller (1879)", urls945, item="945")))
        rows.append((tid, title, chu_order(pr), "chandogya", f"Chandogya Upanishad {pr}"))

    # ---------------- Mandukya ----------------
    sa, en = load_mandukya(), eng_mandukya()
    secs = []
    for _, a, b, pages, note in MANDUKYA_MAP:
        vs = range(a, b + 1)
        secs.append(build_section(f"{a}-{b}", f"Māṇḍūkya Upaniṣad {a}-{b}",
                                  sup_join((v, sa[v]) for v in vs), sup_join((v, en[v]) for v in vs), pages, note))
    tid = PREFIX + "mandukya"
    entries.append((tid, entry_json(
        tid, "Mandukya Upanishad",
        "The Mandukya Upanishad, twelve short paragraphs on the syllable Om and the four states of the self, in Sanskrit "
        "and R. E. Hume's English, on the last leaf of a Sanskrit manuscript at the University of Pennsylvania.",
        "<p>The Mandukya, the shortest of the principal Upanishads, belongs to the Atharvaveda. In twelve paragraphs it "
        "identifies the syllable Om with all that is, past, present and future, and with the self, whose four 'quarters' "
        "are waking, dreaming, deep sleep and a fourth state beyond them; the sounds a, u and m stand for the first three. "
        "Gaudapada's verse commentary on it (the Mandukya Karika) is a founding text of Advaita Vedanta.</p>"
        + MS_INTRO +
        "<p>The Mandukya is the last text in the manuscript, on fol. 16r and 16v (the catalogue gives 15v-16v; fol. 15v "
        "carries the end of the Mundaka). Max Müller did not translate it, so the English is R. E. Hume's (1921).</p>",
        ["Sanskrit: GRETIL, Mandukyopanisad (alternative version), input by Jeff Samuels; line breaks are those of the "
         "GRETIL file. In paragraph 7 GRETIL reads adṛśyam where the manuscript reads adṛṣṭam.",
         "English: R. E. Hume, The Thirteen Principal Upanishads (Oxford University Press, 1921), pp. 391-393, transcribed "
         "from the page images of archive.org copy thirteenprincipa00hume. Hume's footnote numbers and his two editorial "
         "sub-headings are left out."],
        secs,
        GRETIL + "sa_mANDUkyopaniSad-alt.xml", gretil_lic,
        "R. E. Hume, The Thirteen Principal Upanishads (London: Oxford University Press, 1921), pp. 391-393, "
        "https://archive.org/details/thirteenprincipa00hume/page/391",
        "public domain in the US (published 1921)", "R. E. Hume (1921)", mapping_urls)))
    rows.append((tid, "Mandukya Upanishad", 14, "mandukya", "Mandukya Upanishad, 12 paragraphs"))

    # ---------------- Brihadaranyaka 1-6 (items 994-999) ----------------
    sa_b = brihad_sanskrit()
    en_b, loose_b = eng_brihadaranyaka()
    assert len(loose_b) == 1 and "Adoration" in loose_b[0][1], loose_b     # Müller's line before 3.1.1: not shown
    hume_b = eng_hume_brihad()
    rd_all = json.loads((SRC / "brihad_readings.json").read_text(encoding="utf-8"))
    map_b = {"about": "Result of finding the first and last words of every page (brihad_readings.json) in the edition "
                      "text, written by scripts/import_upanishads.py. start and end are [adhyaya, brahmana, kandika]; "
                      "start_at_letter counts letters of the reduced text from the beginning of that kandika; "
                      "letters_differing_* is the edit distance between the reading and the edition at the place found."}
    fol = lambda f: f"{f[1:3].lstrip('0')}{f[3]}"
    for adh in range(1, 7):
        item = BRIHAD_ITEMS[adh][0]
        rd = rd_all[str(adh)]
        assert [p["page"] for p in rd] == brihad_pages(adh), adh
        placed = brihad_place_pages(adh, sa_b, rd)
        secs, omitted = brihad_sections(adh, sa_b, brihad_units(adh, en_b, hume_b), rd, placed)
        map_b[str(adh)] = brihad_page_table(adh, rd, placed)
        tid = PREFIX + f"brihadaranyaka-{adh}"
        title = f"Brihadaranyaka Upanishad, Adhyaya {adh} ({BRIHAD_TITLES[adh]})"
        gloss = (" Small notes between the lines and in the margins of this part explain single words; they are not part "
                 "of the Upanishad and are not transcribed." if adh in (3, 4) else "")
        gap_txt = {2: " At the turn from fol. 4r to 4v the copyist left out six words of 2.4.5; the paragraph is shown "
                      "whole from the edition and the omission is noted in its section.",
                   6: " At the turn from fol. 1r to 1v the copyist's eye passed between repeated words and paragraph "
                      "6.1.10 was left out; it is not shown, because no page of this manuscript carries it."}.get(adh, "")
        intro = (
            "<p>The Brihadaranyaka Upanishad ('great forest teaching') closes the Satapatha Brahmana of the White "
            "Yajurveda and is, with the Chandogya, the oldest and longest of the Upanishads. It has six chapters "
            f"(adhyayas). This entry gives chapter {adh}. {BRIHAD_SUMMARY[adh]}</p>"
            "<p>The page images come from University of Pennsylvania Libraries, Ms. Coll. 390 Items 994 to 999: one "
            "paper manuscript of 46 leaves (13 x 31 cm), written in Devanagari with 10 to 11 lines to a side and kept "
            "as six items, one for each chapter. The scribe's note at the end of the last chapter (Item 999, fol. 8r) "
            "says that Govinda wrote it at Varanasi in samvat 1846, which is 1789 CE. The manuscript gives the Kanva "
            "recension, the one Max Müller translated: its paragraph numbers and section endings agree with the edited "
            "Kanva text. The scribe numbers the paragraphs (kandikas) and closes each section (brahmana) with a note; "
            "his chapter endings count the chapters twice, as chapters 3 to 8 of the Aranyaka and as chapters 1 to 6 by "
            f"the commentary's count. Chapter {adh} is Item {item}, fol. {fol(rd[0]['page'])} to fol. "
            f"{fol(rd[-1]['page'])}.{gloss}</p>"
            "<p>For every page, the first and last words were read on the image and found in the edited text; the page "
            "boundaries follow from them. Each section below holds the paragraphs that end on one page, with every page "
            f"they occupy.{gap_txt}</p>")
        tnotes = [
            "Sanskrit: GRETIL, Brhadaranyakopanisad (Kanva recension) with the commentary ascribed to Samkara, mula text "
            "only. Paragraph numbers (brahmana.kandika) follow the edition. Editorial marks inside the e-text are removed "
            "('add.' at 2.1.19, 3.9.26 and 4.3.7; a variant note at 3.8.8)."]
        if adh == 4:
            tnotes.append(
                "The GRETIL e-text of 4.4.22 breaks off after 'pravrajanti' (the Sanskrit Wikisource copy has the same "
                "break). The rest of the paragraph, from 'etaddha sma', is given from Isadyastottarasatopanisadah, ed. "
                "Vasudev Laxman Sharma Panshikar (Bombay: Nirnaya Sagar Press, 1925), p. 107, typed from the page image "
                "and transliterated letter by letter, so its words are not divided as in the GRETIL text. The manuscript "
                "(fol. 8r, lines 6-10) and Müller's English both have the whole paragraph.")
        tnotes.append(
            "English: F. Max Müller, 'Brihadâranyaka-upanishad', The Upanishads part II, Sacred Books of the East 15 "
            "(Oxford, 1884), pp. 73-227, in the transcription of sacred-texts.com (J. B. Hare), taken from Internet "
            "Archive Wayback Machine copies of 2015-2016 because sacred-texts.com refuses automated requests. Every word "
            "was compared with the archive.org text of two scanned copies of the book; footnotes are not reproduced." +
            (f" Transcription slips corrected to the printed page, each checked on the page image: {BRIHAD_EN_FIXES[adh]}."
             if adh in BRIHAD_EN_FIXES else ""))
        tnotes.append(BRIHAD_TIE_NOTES[adh])
        if adh == 6:
            tnotes.append(
                "Müller printed nine of the 28 paragraphs of 6.4 (3-5, 9-11 and 21-23) in Sanskrit instead of translating "
                "them, and in 6.2.13 he left one sentence in Sanskrit in a footnote. So that every paragraph has an "
                "English translation, the whole of 6.4 and paragraph 6.2.13 are given in R. E. Hume's translation (The "
                "Thirteen Principal Upanishads, Oxford University Press, 1921, pp. 168-174 and 162), transcribed from "
                "the page images of archive.org copy thirteenprincipa00hume and compared word by word with its OCR "
                "text; Hume's footnotes and sub-heading are not reproduced. Hume prints the numbers of 6.4.5 and "
                "6.2.14 inside sentences that begin at the end of the paragraph before; the text is divided at those "
                "marks.")
        tnotes.append("The manuscript readings differ from the edition in places; the Sanskrit shown is the edition text." +
                      (" In 3.9.15 the GRETIL text reads 'hṛdayaṃ loko'; the manuscript has 'cakṣur loko', which is what "
                       "Müller translates ('whose sight is the eye')." if adh == 3 else ""))
        not_shown = {
            1: "the scribe's invocation on fol. 1v and his chapter ending on fol. 9v",
            2: "the scribe's invocation on fol. 1v and his chapter ending on fol. 7v",
            3: "the scribe's invocation on fol. 1v, his chapter ending and three verses added in another hand on fol. 9v, "
               "the small glosses, and Müller's line 'Adoration to the Highest Self (Paramâtman)!' before 3.1.1, which "
               "has no counterpart in the Sanskrit text",
            4: "the scribe's invocation on fol. 1v, his chapter ending and a verse in praise of Kashi on fol. 10v, and the "
               "small glosses",
            5: "the scribe's invocation on fol. 1r and his chapter ending on fol. 3v",
            6: "paragraph 6.1.10, which the scribe left out; his invocation on fol. 1r; and, on fol. 8r, his chapter "
               "ending, his note of date and place, a verse in praise of Kashi and a table of the sections",
        }[adh]
        tnotes.append(f"Not shown: {not_shown}.")
        tnotes += [pg["note"] + "." for pg in rd if pg.get("note")] + [pg["gap_note"] + "." for pg in rd if pg.get("gap_note")]
        e = entry_json(
            tid, title,
            f"Chapter {adh} of the Brihadaranyaka Upanishad in Sanskrit and " +
            ("Max Müller's English (R. E. Hume's for 6.2.13 and 6.4)" if adh == 6 else "Max Müller's English") +
            ", each passage linked to its page in a Sanskrit manuscript written at Varanasi in 1789, now at the "
            f"University of Pennsylvania (Ms. Coll. 390 Item {item}).",
            intro, tnotes, secs,
            GRETIL + "sa_bRhadAraNyakopaniSadkANva-recension-comm.xml",
            gretil_lic + ("; the second half of 4.4.22 from the Nirnaya Sagar edition of 1925 (public domain)"
                          if adh == 4 else ""),
            "F. Max Müller, The Upanishads II, SBE 15 (Oxford, 1884), pp. 73-227, transcription of sacred-texts.com read "
            "from the Internet Archive Wayback Machine, http://web.archive.org/web/2015/http://www.sacred-texts.com/hin/"
            "sbe15/index.htm" +
            ("; 6.2.13 and 6.4: R. E. Hume, The Thirteen Principal Upanishads (Oxford University Press, 1921), pp. 162 and 168-174, "
             "https://archive.org/details/thirteenprincipa00hume/page/168" if adh == 6 else ""),
            "public domain (1884)" + ("; Hume: public domain in the US (published 1921)" if adh == 6 else ""),
            "F. Max Müller (1884)" + ("; R. E. Hume (1921) for 6.2.13 and 6.4" if adh == 6 else ""),
            [ITEMS[item]["url"],
             f"https://openn.library.upenn.edu/Data/0002/mscoll390_item{item}/data/mscoll390_item{item}_TEI.xml"],
            item=item)
        e["verification"]["scan_mapping"] = (
            "For every page of the manuscript the first and last words were read on the page image, transliterated and "
            "found in the edition text; every page begins where the page before it ends, and the scribe's paragraph "
            "numbers and section endings were read as a check. A section holds the paragraphs that end on one page and "
            "lists every page they occupy; each scan_note quotes the words read. The full readings are in "
            "data/sources/upanishads/brihad_readings.json and the results in data/sources/upanishads/mapping_brihad.json.")
        entries.append((tid, e))
        rows.append((tid, title, adh, "brihadaranyaka", f"Brihadaranyaka Upanishad {adh}"))
    (SRC / "mapping_brihad.json").write_text(json.dumps(map_b, indent=1, ensure_ascii=False), encoding="utf-8")

    # ---------------- write ----------------
    for tid, e in entries:
        p = PUB_DIR / f"{tid}.json"
        if p.exists():          # an entry whose content has not changed keeps the date it was verified on
            old = json.loads(p.read_text(encoding="utf-8"))
            was = old.get("verification", {}).get("verified_date")
            if was and was != e["verification"]["verified_date"]:
                e["verification"]["verified_date"] = was
                if json.loads(json.dumps(e)) != old:
                    e["verification"]["verified_date"] = TODAY
        p.write_text(json.dumps(e, indent=2, ensure_ascii=False), encoding="utf-8")
    by_id = dict(entries)
    texts = []
    rank = {w: i for i, w in enumerate(WORK_SEQUENCE)}
    rows = sorted(rows, key=lambda r: (rank[r[3]], r[2]))
    for order, (tid, title, _, work, short) in enumerate(rows, start=1):
        e = by_id[tid]
        texts.append({
            "id": tid, "slug": tid, "order": order, "title": title, "author_id": "upanishads",
            "language": "Sanskrit", "era": "Axial Age", "tradition": "hindu", "category": "sacred-text",
            "date_approx": ("c. 700-200 BCE (composition); manuscript copied 1836" if tid.endswith("chandogya-6")
                            else "c. 700-200 BCE (composition); manuscript copied 1789" if work == "brihadaranyaka"
                            else "c. 700-200 BCE (composition); 18th or 19th c. (Penn manuscript)"), "century": -5,
            "source": e["source"], "description": e["description"],
            "themes": ["upanishads", work, "vedanta", "sanskrit", "manuscript", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": p, "caption": f"Penn Ms. Coll. 390 Item {Path(p).stem.split('-')[0][4:]}, "
                                                        f"fol. {Path(p).stem.split('-f')[1].lstrip('0')}"}
                                for p in e["verification"]["scan_local_paths"]]},
        })
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX, "label": "Principal Upanishads",
            "group": "India", "date_sort": -600,
            "author_name": "Principal Upanishads (c. 700-200 BCE; Penn manuscripts, 18th-19th c.)",
            "source_url": OPENN_ITEM,
            "critical_edition": "GRETIL Sanskrit e-texts (Isa, Katha, Prasna, Mandukya, Aitareya, Taittiriya, Svetasvatara, Chandogya, "
                                "Brihadaranyaka); Nirnaya Sagar edition of 1925, transcribed (Kena, Mundaka, half of "
                                "Brihadaranyaka 4.4.22)",
            "translator_name": "F. Max Müller (1879, 1884); R. E. Hume (1921) for the Mandukya and Brihadaranyaka 6.2.13 and 6.4",
            "original_lang_label": "Sanskrit (IAST)",
            "original_lang_code": "sa",
            "edition_label": "",
            "search_terms": "upanishad upanisad taittiriya bhrigu varuna anandamaya five sheaths svetasvatara rudra siva maya yoga isa isavasya kena talavakara katha kathopanishad naciketas prasna pippalada mundaka angiras saunaka satyam eva jayate two birds mandukya aitareya prajnanam brahma chandogya uddalaka svetaketu tat tvam asi om atman brahman vedanta brihadaranyaka brhadaranyaka yajnavalkya maitreyi gargi janaka ajatasatru neti neti aham brahmasmi asato ma sad gamaya purnam adah five fires pravahana jaivali satapatha",
            "description": "Principal Upanishads in Sanskrit and English, each passage mapped to its page in Sanskrit "
                           "manuscripts at the University of Pennsylvania: the Isa, the Kena, the Katha (six vallis), the "
                           "Prasna (six questions), the Mundaka (three chapters) and the Mandukya from Ms. Coll. 390 Item "
                           "869, the Aitareya from Item 1216, the Taittiriya from Item 868, the Svetasvatara from Item 1203, and the complete Chandogya "
                           "in eight chapters from Item 945 (chapter 6, 'thou art that', from Item 1213, copied in 1836), and the "
                           "Brihadaranyaka in six chapters from Items 994 to 999, one manuscript written at Varanasi "
                           "in 1789.",
        },
        "texts": texts,
        "authors": [{
            "id": "upanishads", "name": "Upanishads (Vedic tradition)", "dates": "c. 700-200 BCE", "century": -5,
            "era": "Axial Age", "tradition": "hindu", "language": "Sanskrit",
            "bio": "Anonymous philosophical texts attached to the Vedas, transmitted orally in Vedic schools and later in manuscripts.",
        }],
    }
    COLL.parent.mkdir(parents=True, exist_ok=True)
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")

    # mapping log
    log = {"manuscripts": {"869": MS_DESC, "1213": MS_DESC_1213, "945": MS_DESC_945, "1216": MS_DESC_1216,
                           "1203": MS_DESC_1203, "868": MS_DESC_868, "994-999": MS_DESC_BRIHAD},
           "images": [ITEMS[k]["url"] for k in ("869", "1213", "945", "1216", "1203", "868") + BRIHAD_MS],
           "notes_869": (SRC / "mapping_notes_869.txt").read_text(encoding="utf-8").splitlines(),
           "notes_1213": (SRC / "mapping_notes_1213.txt").read_text(encoding="utf-8").splitlines(),
           "notes_1216": (SRC / "mapping_notes_1216.txt").read_text(encoding="utf-8").splitlines(),
           "notes_1203": (SRC / "mapping_notes_1203.txt").read_text(encoding="utf-8").splitlines(),
           "notes_868": (SRC / "mapping_notes_868.txt").read_text(encoding="utf-8").splitlines(),
           "pages_945": "see data/sources/upanishads/mapping_945.json (first and last words of every page, read on "
                        "the images, and the resulting page spans)",
           "pages_brihad": "see data/sources/upanishads/brihad_readings.json (first and last words of every page of "
                           "Items 994-999, read on the images) and mapping_brihad.json (the resulting page spans)",
           "sections": {tid: [{"section": s["section"], "scan_pages": s["scan_pages"], "scan_note": s["scan_note"]}
                              for s in e["translation"]] for tid, e in entries}}
    (SRC / "mapping_log.json").write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {len(entries)} entries, {sum(len(e['translation']) for _, e in entries)} sections")


if __name__ == "__main__":
    main()
