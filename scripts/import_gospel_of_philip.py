#!/usr/bin/env python3
"""
import_gospel_of_philip.py: the Gospel of Philip in Nag Hammadi Codex II
(Cairo, Coptic Museum, inv. 10544; tractate II,3, codex pages 51.29-86.19).

Collection key: gospel-of-philip.  Six entries of six codex pages each; one section per
codex page (51 to 86).  Each section gives the Coptic lines of that page with page.line
numbers and Mattison's English for the same page (Mattison marks the page breaks in his
translation).

This file also holds the shared helpers used by import_gospel_of_truth.py and
import_gospel_of_mary.py (Marcion decoder, Mattison page splitter, CCDL image fetch).

Chain of evidence
-----------------
1. SCAN     Claremont Colleges Digital Library, Nag Hammadi Archive (collection "nha",
            CONTENTdm/IIIF at ccdl.claremont.edu).  A-Series negatives (one page per
            negative), published in The Facsimile Edition of the Nag Hammadi Codices:
            Codex II (Leiden: Brill, 1974), pp. 63-98 (page given per record in the CCDL
            "notes" field, saved in ccdl_item_metadata.json).  Rights statement of the
            holder: "Physical rights are retained by the institution. Copyright is retained
            in accordance with U. S. Copyright laws."  Fetched through the public IIIF image
            API, trimmed of the black negative border and reduced to 2400 px high.
2. COPTIC   Marcion 1.8 (Milan Konvicka), text package "NagHammadi.msql" (book 108,
            "( codex II ) The Gospel of Philip"), downloaded from the Marcion project on
            SourceForge, which lists the project licence as GNU GPL v2.  Marcion does not
            name the printed edition its Nag Hammadi text was keyed from.  The file gives one
            record per codex line (book, page, line, text) in an ASCII font coding; it is
            converted to Unicode Coptic letter for letter by decode_marcion() below.  The
            editorial brackets and dots are the source's.  Codes that are not manuscript
            signs are removed: %14 (a paragraph code; checked on the photographs, no mark
            stands at those places) and @10 (a layout code on the title lines).
3. MAPPING  Codex page and line numbers come from the Marcion records.  Their line division
            agrees line for line with the Coptic SCRIPTORIUM edition of the Gospel of Thomas
            in the same codex (pages 32-51), compared by compare_with_thomas() below.  Every
            page photograph was then read: the first and the last line of Philip on each page
            were compared with the Marcion lines of the same number (PAGE_CHECKS below; the
            words read are stated in each scan_note).
4. ENGLISH  Mark M. Mattison, The Gospel of Philip (gospels.net/philip), "committed to the
            public domain and may be freely copied and used, changed or unchanged, for any
            purpose".  Mattison marks each codex page break in bold in his translation; the
            English is split at those marks.  His section headings are kept in italics.

Usage:
    python3 scripts/import_gospel_of_philip.py            # build
    python3 scripts/import_gospel_of_philip.py --force    # re-download sources and scans
    python3 scripts/import_gospel_of_philip.py --compare  # Marcion vs Coptic SCRIPTORIUM (Thomas)
"""

import argparse
import bz2
import html
import io
import json
import re
import unicodedata
import urllib.parse
import urllib.request
from collections import OrderedDict
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "translations" / "published"
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (non-commercial research)"

KEY = "gospel-of-philip"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
COLL = ROOT / "data" / "collections" / f"{KEY}.json"

MARCION_PROJECT = "https://sourceforge.net/projects/marcion/"
MARCION_HOME = "https://marcion.sourceforge.net/"
MARCION_NH_URL = ("https://sourceforge.net/projects/marcion/files/1.8/texts/coptic%28sahidic%29/"
                  "NagHammadi.msql.bz2/download")
MARCION_AKHMIM_URL = ("https://sourceforge.net/projects/marcion/files/1.8/texts/coptic%28sahidic%29/"
                      "CodexAkhmim.msql.bz2/download")
MARCION_LICENSE = ("Distributed in the Marcion project on SourceForge, whose stated licence is GNU GPL v2 "
                   "(Milan Konvicka, 2009-2016). Marcion does not name the printed edition from which its "
                   "Coptic text was keyed, so the licence status of the underlying edition is not stated.")
MATTISON_URL = "https://www.gospels.net/philip"
MATTISON_LICENSE = ("public domain: 'committed to the public domain and may be freely copied and used, "
                    "changed or unchanged, for any purpose' (translator's statement)")
CCDL = "https://ccdl.claremont.edu"
CCDL_COLL = "https://ccdl.claremont.edu/digital/collection/nha"
CCDL_RIGHTS = ("Claremont Colleges Digital Library, Nag Hammadi Archive. Rights statement: 'Physical rights are "
               "retained by the institution. Copyright is retained in accordance with U. S. Copyright laws.' "
               "Reproduced for non-commercial scholarly reference with credit to the Institute for Antiquity and "
               "Christianity, Claremont.")
REGION_A = "pct:6,2,88,96"


# ---------------------------------------------------------------------------
# fetching
# ---------------------------------------------------------------------------
def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def cached(src_dir, name, url, force=False):
    p = src_dir / name
    if force or not p.exists() or p.stat().st_size < 1000:
        p.write_bytes(fetch(url))
    return p


def ccdl_records(src_dir, codex, pages, force=False):
    """CONTENTdm records for 'Codex <codex>, papyrus page <n>' (all negatives), cached as JSON."""
    path = src_dir / "ccdl_item_metadata.json"
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() and not force else {}
    changed = False
    for pg in pages:
        if str(pg) in data:
            continue
        term = f"Codex {codex}, papyrus page {pg}"
        url = (f"{CCDL}/digital/bl/dmwebservices/index.php?q=dmQuery/nha/title^{urllib.parse.quote(term)}"
               "^all^and/title!notes!source!descri!rights/title/50/1/0/0/0/0/json")
        recs = json.loads(fetch(url))["records"]
        data[str(pg)] = [r for r in recs if r["title"] == term]
        changed = True
    if changed:
        path.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    return data


def get_ccdl_scan(scan_dir, fname, pointer, region=REGION_A, force=False):
    path = scan_dir / fname
    if path.exists() and not force:
        return path
    img = Image.open(io.BytesIO(fetch(f"{CCDL}/iiif/2/nha:{pointer}/{region}/,2400/0/default.jpg"))).convert("RGB")
    img.save(path, quality=85)
    return path


# ---------------------------------------------------------------------------
# Marcion text package
# ---------------------------------------------------------------------------
ROW_RE = re.compile(r"values \((\d+),(\d+),(\d+),'((?:[^'\\]|\\.)*)'\)")


def load_marcion(bz2_path, book):
    """[(page, line, raw)] for one book of a Marcion .msql.bz2 package, in file order."""
    text = bz2.decompress(bz2_path.read_bytes()).decode("utf-8")
    out = []
    for b, c, v, x in ROW_RE.findall(text):
        if int(b) == book:
            raw = re.sub(r"\\(.)", r"\1", x)  # SQL string escapes (\\ -> \, \' -> ')
            out.append((int(c), int(v), raw))
    return out


LETTERS = {
    "A": "ⲁ", "B": "ⲃ", "G": "ⲅ", "D": "ⲇ", "E": "ⲉ", "Z": "ⲍ", "H": "ⲏ", "Q": "ⲑ", "I": "ⲓ", "K": "ⲕ",
    "L": "ⲗ", "M": "ⲙ", "N": "ⲛ", "C": "ⲝ", "O": "ⲟ", "P": "ⲡ", "R": "ⲣ", "S": "ⲥ", "T": "ⲧ", "U": "ⲩ",
    "F": "ⲫ", "X": "ⲭ", "Y": "ⲯ", "W": "ⲱ", "s": "ϣ", "f": "ϥ", "h": "ϩ", "j": "ϫ", "g": "ϭ", "t": "ϯ",
    "x": "⳨",  # staurogram (tau-rho), as in ⲡⲉⲥ⳨ⲟⲥ 'the cross'
}
STROKE = "̄"     # supralinear stroke over one letter (\X in the source)
DOT_BELOW = "̣"  # uncertain letter (X? in the source)
DIAERESIS = "̈"  # trema (I+ in the source)
OVER_L, OVER_M, OVER_R = "︤", "︦", "︥"  # overline across a group (<...> in the source)
APOS = "⳿"       # small stroke or point written after a letter (/ in the source)
BRACKETS = {"[1": "(", "]1": ")", "[2": "⟨", "]2": "⟩", "[3": "{", "]3": "}", "[4": "⟦", "]4": "⟧",
            "[12": "\\", "]12": "/"}
DROP = ("%14", "@10")
TOKEN_RE = re.compile(r"%14|@10|%\d*|\[12|\]12|\[[1-4]|\][1-4]|\\.|.", re.S)


class UnknownCode(ValueError):
    pass


def decode_marcion(raw, extra=None):
    """Convert one Marcion line to Unicode Coptic.  `extra` maps further codes to strings
    (decided per text after checking them on the photographs).  Unknown codes raise."""
    extra = extra or {}
    out = []
    in_over = False
    over_buf = []
    s = raw
    for tok in TOKEN_RE.findall(s):
        if tok in DROP:
            continue
        if tok in extra:
            piece = extra[tok]
        elif tok in BRACKETS:
            piece = BRACKETS[tok]
        elif tok.startswith("\\"):
            ch = tok[1]
            if ch not in LETTERS:
                raise UnknownCode(f"stroke over non-letter {tok!r} in {raw!r}")
            piece = LETTERS[ch] + STROKE
        elif tok in LETTERS:
            piece = LETTERS[tok]
        elif tok == "?":
            piece = DOT_BELOW
        elif tok == "+":
            piece = DIAERESIS
        elif tok == "/":
            piece = APOS
        elif tok == "<":
            in_over, over_buf = True, []
            continue
        elif tok == ">":
            # put the overline marks on the letters of the group
            letters = [i for i, p in enumerate(over_buf) if p and p[0] in LETTERS.values()]
            for n, i in enumerate(letters):
                mark = OVER_L if n == 0 else (OVER_R if n == len(letters) - 1 else OVER_M)
                if len(letters) == 1:
                    mark = "̅"
                p = over_buf[i]
                over_buf[i] = p[0] + mark + p[1:]
            out.extend(over_buf)
            in_over = False
            continue
        elif tok in " []-.:'":
            piece = tok
        else:
            raise UnknownCode(f"unknown code {tok!r} in {raw!r}")
        (over_buf if in_over else out).append(piece)
    if in_over:
        raise UnknownCode(f"unclosed < in {raw!r}")
    txt = "".join(out)
    txt = re.sub(r" {2,}", " ", txt).strip()
    return unicodedata.normalize("NFC", txt)


def lines_html(lines):
    return "<br>".join(f"<sup>{pg}.{ln}</sup>{html.escape(t, quote=False)}" for pg, ln, t in lines)


# ---------------------------------------------------------------------------
# Mattison (gospels.net) translations, split at his bold page numbers
# ---------------------------------------------------------------------------
def mattison_pages(path, first_heading, end_marker="Notes on Translation"):
    """Return (OrderedDict page -> [html paragraphs], intro_paras).  Headings become <p><em>..</em></p>.
    Text before the first page mark is attached to the first page."""
    t = path.read_text(encoding="utf-8")
    start = t.index(first_heading)
    start = t.rfind("<p", 0, start)
    end = t.index(end_marker)
    end = t.rfind("<p", 0, end)
    body = t[start:end]
    pages = OrderedDict()
    pending = []          # paragraphs before the first page mark
    cur = None
    for m in re.finditer(r"<p([^>]*)>(.*?)</p>", body, re.S):
        attrs, inner = m.group(1), m.group(2)
        inner = re.sub(r"<br\s*/?>", " ", inner)
        plain = html.unescape(re.sub(r"<[^>]+>", "", inner)).replace("\xa0", " ").strip()
        if not plain:
            continue
        if "text-align:center" in attrs:
            item = f"<p><em>{html.escape(re.sub(r'\s+', ' ', plain), quote=False)}</em></p>"
            (pages[cur] if cur is not None else pending).append(item)
            continue
        parts = re.split(r"<strong>\s*(\d+)\s*</strong>", inner)
        for i, part in enumerate(parts):
            if i % 2 == 1:
                n = int(part)
                if cur is None:
                    pages[n] = pending
                else:
                    pages[n] = []
                cur = n
                continue
            txt = html.unescape(re.sub(r"<[^>]+>", "", part)).replace("\xa0", " ")
            txt = re.sub(r"\s+", " ", txt).strip()
            if not txt:
                continue
            item = f"<p>{html.escape(txt, quote=False)}</p>"
            (pages[cur] if cur is not None else pending).append(item)
    return pages


def mattison_notes(path, end_marker="Notes on Translation"):
    t = path.read_text(encoding="utf-8")
    tail = t[t.index(end_marker):]
    out = []
    for p in re.findall(r"<p[^>]*>(.*?)</p>", tail, re.S):
        s = html.unescape(re.sub(r"<[^>]+>", "", p)).replace("\xa0", " ").strip()
        if s.startswith("Page"):
            out.append(re.sub(r"\s+", " ", s))
    return out


# ---------------------------------------------------------------------------
# Accuracy check of the Marcion line division against Coptic SCRIPTORIUM (Thomas)
# ---------------------------------------------------------------------------
def compare_with_thomas():
    import importlib.util
    spec = importlib.util.spec_from_file_location("th", ROOT / "scripts" / "import_gospel_of_thomas.py")
    th = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(th)
    pieces = th.parse_tt(ROOT / "data" / "sources" / "gospel-of-thomas" / "thomas_gospel.tt")
    dl = {(pg, ln): t for pg, ln, t in th.build_lines(pieces)}
    mc = {(c, v): x for c, v, x in load_marcion(SRC / "NagHammadi.msql.bz2", 107)}

    def letters(s):
        s = unicodedata.normalize("NFD", s)
        return "".join(ch for ch in s if "Ⲁ" <= ch <= "⳿" or "Ϣ" <= ch <= "ϯ")

    same = diff = 0
    for k in sorted(set(dl) & set(mc)):
        a = letters(decode_marcion(mc[k], {"%": "", "=": ""}))
        b = letters(dl[k])
        if a == b:
            same += 1
        else:
            diff += 1
    print(f"Thomas lines in both: {same + diff}; identical letters {same}; differing {diff}; "
          f"only Marcion {len(set(mc) - set(dl))}; only SCRIPTORIUM {len(set(dl) - set(mc))}")


# ---------------------------------------------------------------------------
# Gospel of Philip
# ---------------------------------------------------------------------------
PAGES = list(range(51, 87))
FIRST_LINE = {51: 29}
# Further codes in the Philip text, decided on the photographs:
#   "="   a circumflex over the preceding letter: seen over ⲱ at 55.23, 55.26 and 59.3 (ⲱ̂ 'conceive').
#   "%"   (21 places) and "%82" (58.14, 83.4): the source does not say what they mark.  Nothing is
#         visible at the "%" places (checked at 55.22, 61.18, 62.15); at 58.14 and 83.4 a small mark
#         stands after the word.  Neither code is reproduced (stated in the notes of every entry).
PHILIP_EXTRA = {"=": "̂", "%": "", "%82": ""}

# The photograph of page 86 shows the title beginning at the right end of line 18, after
# ⲙⲛ̄ ⲟⲩⲟⲉⲓⲛ ⲉϥⲟⲩⲁⲁⲃ, and ⲡⲕⲁⲧⲁ ⲫⲓⲗⲓⲡⲡⲟⲥ on line 19; Marcion gives the title as lines 19 and 20.
# (page, Marcion line) -> (codex line, join to the preceding line)
LINE_FIX = {(86, 19): (18, True), (86, 20): (19, False)}

# Visual check of every page photograph (2026-11-12): the first and the last line of Philip on each
# page were read and compared with the Marcion line of the same number.
# page -> (first line, last line, first line as read, last line as read, remark)
PAGE_CHECKS = {
    51: (29, 34, "'ⲟⲩϩⲉⲃⲣⲁⲓⲟⲥ ⲣ̄ⲣⲱⲙⲉ', directly below the title of the Gospel of Thomas (lines 27-28)",
         "'ⲁⲩⲱ ⲥⲉⲧⲁⲙⲉⲓⲟ ⲛ̄ϩⲛ̄ⲕⲟ', breaking off at the lower break", ""),
    52: (1, 35, "'...ⲣⲱϣⲉ ⲉⲣⲟⲟⲩ ϣⲓⲛⲁ ⲉⲩⲛⲁ' (its beginning lost)", "'...ⲁⲧⲕⲁⲣⲡⲟⲥ ⲧⲉ ⲁⲡⲉⲭⲣ︤ⲥ︥ ⲉⲓ'",
         "the left part of the page is broken away"),
    53: (1, 36, "'ϩⲟⲉⲓⲛⲉ ⲙⲉⲛ ⲉⲧⲣⲉϥⲧⲟⲟⲩ...'", "'ⲥⲉϣⲟⲟⲡ ϩⲙ̄ ⲡⲕⲟⲥⲙⲟ...'", ""),
    54: (1, 36, "'...ⲟⲟⲡ ϩⲙ̄ ⲡⲁⲓⲱⲛ ⲛⲉⲩⲛⲁ'", "'...ⲁⲩⲱ ⲛⲉⲩⲧⲁⲗⲉ ⲑⲏⲣⲓⲟⲛ'", ""),
    55: (1, 37, "'ⲉϩⲣⲁⲓ̈ ⲛ̄ⲛ̄ⲇⲩⲛⲁⲙⲓⲥ ⲛⲉ...'", "'ⲡⲉϫⲉ ⲡϫⲟⲉⲓⲥ ⲛ̄ⲙ̄ⲙⲁ...'",
         "the circumflex over ⲱ in ⲁⲙⲁⲣⲓⲁ ⲱ̂ ⲉⲃⲟⲗ (line 23) is visible"),
    56: (1, 34, "'...ⲉⲛⲓ ⲉϩⲟⲩⲛ⳿ ⲉⲡⲏⲉⲓ'", "'...ⲛⲓⲙ⳿ ⲧⲉ ⲧⲁⲉⲓ⳿ ⲉⲧⲛⲁⲕⲗⲏ'",
         "line 2 has ⲙ̄ⲡⲣ̄ϫⲓⲟⲩ without the ⲉ the editor adds in angle brackets"),
    57: (1, 35, "'ⲣⲟⲛⲟⲙⲉⲓ ⲁⲛ ⲧⲁⲉⲓ ⲉⲧϩⲓⲱⲱⲛ ⲛⲓⲙ ⲇⲉ ⲧⲉ'", "'ⲛ̄ⲕⲟⲩⲉⲓ ϩⲱⲥ ⲕⲟⲩⲉⲓ ⲁϥ...'", ""),
    58: (1, 34, "'...ⲁⲅⲅⲉⲗⲟⲥ ϩⲱⲥ ⲁⲅⲅⲉⲗⲟⲥ ⲁⲩⲱ'", "'...ⲡⲗⲟⲅⲟⲥ ⲉⲓ ⲉⲃⲟⲗ ⲙ̄ⲙⲁⲩ'", ""),
    59: (1, 35, "'ⲛⲉϥⲛⲁⲥⲟⲉⲓϣ ⲉⲃⲟⲗ ϩⲛ̄ ⲧⲧⲁⲡⲣⲟ ⲁⲩ...'", "'ⲛ̄ⲧⲟⲩϩⲉ ⲡⲡⲛ︤ⲁ︥ ⲉⲧⲟⲩⲁ...'", ""),
    60: (1, 35, "'...ⲛⲉⲥϣⲏⲣⲉ ⲡⲉⲧⲉⲩⲛ̄ⲧⲁϥϥ⳿'", "'...ⲕⲛⲁϩⲉ ⲁⲛⲉϥϣⲏⲣⲉ ⲉⲩⲟ'", ""),
    61: (1, 36, "'ⲙ̄ⲡⲗⲁⲥⲙⲁ ⲛ̄ⲉⲩⲅⲉⲛⲏⲥ ⲉϣϫⲉ ⲙ̄ⲡⲟⲩⲣ̄'", "'ⲧⲡⲓⲥⲧⲓⲥ ϫⲓ ⲧⲁⲅⲁⲡⲏ⳿ ⲥϯ'",
         "lines 29-31 read 'ⲡⲉ ⲛ̄ⲛⲉⲧⲙ̄ⲙⲁⲩ⳿ ⲁⲕⲛⲁⲩ ⲁⲡⲡ︤ⲛ︦ⲁ︥ ⲁⲕ', 'ϣⲱⲡⲉ ⲙ̄ⲡ︤ⲛ︦ⲁ︥ ⲁⲕ...ⲭ︤ⲥ︥ ⲁⲕϣⲱⲡⲉ', 'ⲛ̄ⲭ︤ⲥ︥ ⲁⲕⲛⲁⲩ "
         "ⲁ...ⲛⲁϣⲱⲡⲉ ⲛ̄ⲉⲓ', with a hole in the lower right; at line 20 the letters ⲟⲩ after ⲙⲛ̄ are struck "
         "through by the scribe"),
    62: (1, 35, "'...ⲁϫⲛ̄ ⲧⲡⲓⲥⲧⲓⲥ ... ⲗⲁⲁⲩ ⲛⲁϣϯ ⲁϫⲛ̄'", "'...ⲣⲁⲛ⳿ ⲡⲛⲟⲩⲧⲉ ⲟⲩⲁⲙⲣⲱ⳿'",
         "at line 15 ⲛⲉ after ⲍⲁⲣⲏⲛⲟⲥ is struck through by the scribe"),
    63: (1, 37, "'ⲙⲉ ⲡⲉ ⲇⲓⲁ ⲧⲟⲩⲧⲟ ⲥⲉ...'", "'ⲛ̄ⲥⲟⲡ⳿ ⲁⲡⲕⲉⲥⲉⲉⲡⲉ...'", ""),
    64: (1, 37, "'...ⲉⲣⲟ... ⲡⲉϫⲁⲩ ⲛⲁϥ ϫⲉ'", "'...ⲇⲩⲛⲁⲙⲓⲥ ⲧⲉⲥϩⲓⲕⲱⲛ'", ""),
    65: (1, 37, "'ⲉⲥϣⲟⲟⲡ ϩⲛ̄ ⲟⲩϫⲱ...'", "'ⲁⲛⲟⲛ ϩⲙ̄ⲡⲓⲥⲧⲟⲥ ϩⲟⲡ...'", ""),
    66: (1, 37, "'...ϩⲓ ⲇⲁⲓⲙⲟⲛⲓⲟⲛ'", "'...ⲕⲟⲗⲁⲥⲓⲥ ⲡⲁⲉⲓ ⲉⲧⲟⲩⲙⲟⲩⲧⲉ'", ""),
    67: (1, 38, "'ⲉⲣⲟϥ ϫⲉ ⲡⲕⲁⲕⲉ ⲉⲧ...'", "'ⲛⲁⲥⲑⲉ ⲡⲉⲧⲟⲩⲟⲛⲉϩ...'", ""),
    68: (1, 37, "'...ⲉⲧⲙ̄ⲙⲁⲩ ... ⲙⲟⲩⲧⲉ ⲉⲣⲟϥ ϫⲉ'", "'...ⲛ̄ϩⲓⲕⲱⲛ ⲛ̄ⲧⲁⲗⲏⲑⲉⲓⲛⲏ'", ""),
    69: (1, 37, "'ⲙⲁⲣⲉ ⲡⲁⲥⲧⲟⲥ ϣⲱⲡⲉ ⲛ̄ⲛ̄ⲑⲏⲣⲓⲟⲛ ⲟⲩ'", "'ⲡⲁⲥⲧⲟⲥ ⲉⲓ ⲙⲏ ⲑⲓⲕⲱⲛ...'", ""),
    70: (1, 37, "'...ⲥⲁ ⲛⲧⲡ... ⲁⲡⲉϥⲕⲁⲧⲁ'", "'...ⲁ ⲧⲉϩⲏ ⲙ̄ⲡⲧⲏⲣϥ ⲡⲁ⳿'", ""),
    71: (1, 35, "'ⲗⲓⲛ ⲁⲩϫⲡⲟϥ ⲡ...'", "'ⲡⲛⲟⲩⲧⲉ ⲧⲁⲙⲉⲓⲉ ⲡⲣ...'", ""),
    72: (1, 34, "'ⲙⲉ ⲧⲁⲙⲉⲓⲉ ... ⲧⲁⲉⲓ ⲧⲉ ⲑⲉ ϩⲙ̄ ⲡⲕⲟⲥ'", "'...ⲉ ⲉⲛⲁϫⲱⲕ⳿ ⲉⲃⲟⲗ ⲛ̄ⲇⲓⲕ'",
         "the last word ends in a long abbreviation stroke, which the editor writes out as (ⲁⲓ)"),
    73: (1, 35, "'ⲟⲥⲩⲛⲏ ⲛⲓⲙ⳿ ⲛⲉⲧϫⲱ ⲙ̄ⲙⲟⲥ ϫⲉ ⲥⲉⲛⲁ'", "'ⲙ̄ⲡⲁⲉⲓ ⲏ ⲙⲛ̄ⲟⲩⲱⲙ⳿...'", ""),
    74: (1, 36, "'ⲟⲩⲱϣ ⲡⲁⲉⲓ ⲡⲙⲁ ... ⲛ̄ⲕⲉ ⲛⲓⲙ⳿'", "'...ⲟⲗ ⲉϥⲥⲱⲃⲉ ⲧⲉⲉⲓϩⲉ ⲟⲛ ⲧⲉ'", ""),
    75: (1, 36, "'ϩⲓ ⲡⲟⲉⲓⲕ⳿ ⲙⲛ̄ ⲡⲡⲟ...ⲟⲛ ⲙⲛ̄ ⲡⲛⲏϩ'", "'ⲡⲅⲉⲛⲟⲥ ⲉⲧⲥⲟⲧⲡ⳿ ⲙ̄ⲡ...'", ""),
    76: (1, 36, "'ⲁⲩⲱ ⲡⲁⲗⲏⲑⲉⲓⲛⲟⲥ ⲣ̄ⲣⲱⲙⲉ ⲁⲩⲱ ⲡϣⲏⲣⲉ'", "'...ⲥⲟⲧⲏⲥ ϩⲱⲥ ⲁⲧϫⲱⲕ⳿ ⲉⲃⲟⲗ'", ""),
    77: (1, 36, "'ⲙⲟⲛⲟⲛ ⲓ︤ⲥ︥ ⲥⲟⲟⲩⲛ ⲙ̄ⲡⲧⲉⲗⲟⲥ ⲙ̄ⲡⲁⲉⲓ'", "'ⲟⲩⲏⲣⲡ⳿ ⲧⲉ ϩⲓ ⲥⲧⲟⲉⲓ ⲥⲉⲣ̄ⲁⲡ...'", ""),
    78: (1, 35, "'ⲙⲟⲥ ⲧⲏⲣⲟⲩ ⲛ̄ϭ... ⲉⲧⲛⲁⲧⲟϩⲥⲟⲩ ⲙ̄ⲙⲟⲥ'", "'...ⲱⲡⲉ ⲛ̄ⲗⲟ... ⲗⲟⲅⲟⲥ ⲡⲉⲧ⳿'",
         "a dark smudge covers the middle of the last line"),
    79: (1, 34, "'ⲛⲁⲧⲱϩ ⲛⲙ̄ⲙⲁⲕ⳿ ⲉ...ϣⲁⲛϣⲱⲡⲉ ⲛ̄ⲟⲩ'", "'ⲣⲓⲟⲥ ⲡⲉ ⲡⲁⲉⲓ ⲉⲙ⳿ⲡⲉϥⲗ...'", ""),
    80: (1, 34, "'ⲛⲟⲩⲯⲩⲭⲏ ⲡⲁⲉⲓ ⲡⲉ ⲓⲥ̄ ⲡⲭ︤ⲥ︥ ⲁϥⲣ̄ⲁⲡⲁ...'", "'...ⲛⲉϫ⳿ ⲃⲁⲗⲁⲛⲟⲥ ϩⲁⲣⲱⲟⲩ⳿'", ""),
    81: (1, 35, "'ϩⲓ̈ ⲙⲁⲙⲟⲩ ⲛ̄ⲟⲉⲓⲕ⳿ ⲧⲁⲉⲓ ⲧⲉ ⲑⲉ ⲙ̄ⲡⲙⲁⲑⲏ'", "'ⲥⲟⲟⲩⲛ ϫⲉ ⲁϣ ⲡⲉ ⲫⲟ...'", ""),
    82: (1, 34, "'ⲙⲛ̄ ⲧⲥϩⲓⲙⲉ ⲣ̄ⲕⲟⲓⲛⲱⲛⲉⲓ ⲙⲛ̄ ⲛⲟⲩⲉⲣⲏⲩ'", "'...ⲙ̄ⲙⲁϩⲧ⳿ ⲙ̄ⲡⲣⲱⲙⲉ ϩⲏⲡ⳿ ϥⲟⲛϩ'", ""),
    83: (1, 35, "'ⲛ̄ϭⲓ ⲡⲣⲱⲙⲉ ⲉⲩϣⲁϭⲱⲗⲡ⳿ ⲛ̄ϭⲓ ⲛⲉϥⲙⲁϩⲧ'", "'ⲟⲩⲧⲉ ⲥⲉⲛⲁϣⲱⲡⲉ ⲁⲛ...'", ""),
    84: (1, 35, "'ⲥⲉⲛⲁϫⲱⲕ⳿ ⲉⲃⲟⲗ ϩⲟⲧⲁⲛ ⲉⲣϣⲁ ⲧⲁⲗⲏⲑⲉⲓⲁ'", "'...ⲟⲩϫⲁⲉⲓ ⲛ̄ⲧⲁⲣⲉ ⲡⲕⲁⲧⲁⲕⲗⲩⲥ⳿'", ""),
    85: (1, 35, "'ⲙⲟⲥ ⲙ̄ⲙⲟⲟⲩ ⲉⲙⲁϩⲧⲉ ⲉϩⲣⲁⲓ̈ ⲉϫⲱⲟⲩ ⲉⲣϣⲁ'", "'ϣⲱⲡⲉ ⲛ̄ⲧⲟⲩϣⲏ ⲡⲕⲱϩⲧ⳿ ϣ...'", ""),
    86: (1, 19, "'ⲛ̄ⲧⲟⲩϣⲏ ϣⲁϥϫⲉⲛⲉ ⲙ̄ⲙⲩⲥⲧⲏⲣⲓⲟⲛ ⲇⲉ'", "'ⲡⲕⲁⲧⲁ ⲫⲓⲗⲓⲡⲡⲟⲥ' (the second line of the title)",
         "line 18 ends the text with 'ⲙⲛ̄ ⲟⲩⲟⲉⲓⲛ ⲉϥⲟⲩⲁⲁⲃ' and, after a space, the first word of the title "
         "'ⲡⲉⲩⲁⲅⲅⲉⲗⲓⲟⲛ'; Marcion gives the two title words as lines 19 and 20, renumbered here from the "
         "photograph as 18 (end) and 19; the Hypostasis of the Archons begins below"),
}

ENTRY_PAGES = [PAGES[i:i + 6] for i in range(0, len(PAGES), 6)]


def scan_rel(page):
    return f"{KEY}/nhc2-p{page}.jpg"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--compare", action="store_true")
    args = ap.parse_args()
    SRC.mkdir(parents=True, exist_ok=True)
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    marc = cached(SRC, "NagHammadi.msql.bz2", MARCION_NH_URL, args.force)
    mat = cached(SRC, "mattison_gospels_net_philip.html", MATTISON_URL, args.force)
    if args.compare:
        compare_with_thomas()
        return
    recs = ccdl_records(SRC, "II", PAGES, args.force)
    raw = load_marcion(marc, 108)
    by_page = OrderedDict()
    for pg, ln, x in raw:
        t = decode_marcion(x, PHILIP_EXTRA)
        if (pg, ln) in LINE_FIX:
            new, join = LINE_FIX[(pg, ln)]
            if join:
                prev = by_page[pg][-1]
                assert prev[1] == new, (pg, ln, prev)
                by_page[pg][-1] = (pg, new, prev[2] + " " + t)
                continue
            ln = new
        by_page.setdefault(pg, []).append((pg, ln, t))
    assert list(by_page) == PAGES, list(by_page)
    for pg, lines in by_page.items():
        nums = [ln for _, ln, _ in lines]
        assert nums == list(range(FIRST_LINE.get(pg, 1), FIRST_LINE.get(pg, 1) + len(nums))), (pg, nums)
    eng = mattison_pages(mat, "Gentiles, Hebrews, and Christians")
    assert list(eng) == PAGES, list(eng)
    notes = mattison_notes(mat)

    for pg in PAGES:
        a_recs = [r for r in recs[str(pg)] if "A-Series" in r.get("source", "")]
        assert len(a_recs) == 1, (pg, recs[str(pg)])
        get_ccdl_scan(SCAN_DIR, f"nhc2-p{pg}.jpg", a_recs[0]["pointer"], force=args.force)

    if not PAGE_CHECKS:
        print("PAGE_CHECKS empty: scans fetched, nothing written")
        for pg in PAGES:
            ls = by_page[pg]
            print(pg, ls[0][1], ls[0][2], "|", ls[-1][1], ls[-1][2])
        return
    build(by_page, eng, notes, recs)


def facs_page(rec):
    m = re.search(r"page (\d+)\.", rec.get("notes", ""))
    return m.group(1) if m else "?"


def photo_desc(pg, recs):
    r = [r for r in recs[str(pg)] if "A-Series" in r.get("source", "")][0]
    return (f"Codex II page {pg}, A-Series negative, Facsimile Edition (Codex II, 1974) p. {facs_page(r)}, "
            f"CCDL nha {r['pointer']}")


def viewer(pg, recs):
    r = [r for r in recs[str(pg)] if "A-Series" in r.get("source", "")][0]
    return f"{CCDL}/digital/collection/nha/id/{r['pointer']}"


SIGN_NOTES = [
    "Coptic: Marcion 1.8 (Milan Konvicka), Nag Hammadi text package, converted here from its ASCII font coding to "
    "Unicode Coptic letter for letter. Marcion does not name the printed edition behind its text. The small numbers "
    "are codex page and line (for example 61.30) as given in the source.",
    "Signs in the Coptic: a stroke over a letter is the scribe's supralinear stroke; a line over a group of letters "
    "marks an abbreviated holy name (for example ⲭ︤ⲥ︥, Christ); ⳿ marks the small stroke or point the scribe writes "
    "after some letters (the source does not distinguish the two); a dot under a letter marks an uncertain reading; "
    "square brackets mark letters lost in a gap (restored by the editor, or dots for the number of lost letters); "
    "round brackets write out an abbreviation; angle brackets mark letters added by the editor; curly brackets "
    "letters the editor removes; double square brackets letters cancelled by the scribe; a circumflex (as in ⲱ̂) is "
    "the scribe's. A hyphen at the end of a line marks a word that runs on to the next line (the transcription's "
    "convention, not a sign in the manuscript).",
    "Marcion's text also carries a paragraph code, and two further codes whose meaning it does not state (one at 21 "
    "places, one at 58.14 and 83.4). They are not reproduced: no mark stands at the paragraph or the first kind of "
    "place on the photographs, and at 58.14 and 83.4 the photograph shows only a small mark after the word.",
    "English: Mark M. Mattison, The Gospel of Philip (public domain), split at Mattison's own page numbers. "
    "Mattison's symbols: [ ] gap in the text, ( ) editorial insertion, / \\ editorial correction of a scribal error. "
    "The headings in italics are his.",
]


def build(by_page, eng, notes, recs):
    rows, written = [], []
    for order, pgs in enumerate(ENTRY_PAGES, 1):
        secs = []
        for pg in pgs:
            lines = by_page[pg]
            first, last, w_first, w_last, remark = PAGE_CHECKS[pg]
            assert (first, last) == (lines[0][1], lines[-1][1]), (pg, first, last, lines[0][1], lines[-1][1])
            note = (f"Page {pg}, lines {first}-{last} ({photo_desc(pg, recs)}). Checked on the photograph: line {first} "
                    f"begins {w_first}; line {last} reads {w_last}{'; ' + remark if remark else ''}. Page and line "
                    "numbers from the Marcion transcription; English from Mattison's text between his page marks "
                    f"{pg} and {pg + 1 if pg < 86 else 'the end'}.")
            secs.append({
                "section": str(pg),
                "original_ref": f"NHC II {pg}.{first}-{last}",
                "original_text": lines_html(lines),
                "text": "".join(eng[pg]),
                "scan_pages": [scan_rel(pg)],
                "scan_note": note,
            })
        slug = f"{PREFIX}pages-{pgs[0]}-{pgs[-1]}"
        title = f"Gospel of Philip, pages {pgs[0]}-{pgs[-1]} (Nag Hammadi Codex II)"
        theosis = ""
        if 61 in pgs:
            theosis = ("<p>Page 61, lines 29-35 hold the passage on becoming what one sees: 'You saw the Spirit, you "
                       "became spirit; you saw Christ, you became Christ; you saw [the Father, you] will become "
                       "father' (Mattison's English). In the Coptic it begins at the end of line 29 with ⲁⲕⲛⲁⲩ "
                       "ⲁⲡⲡ︤ⲛ︦ⲁ︥ ('you saw the Spirit').</p>")
        checks = "; ".join(f"{pg}: {PAGE_CHECKS[pg][2]} ... {PAGE_CHECKS[pg][3]}" for pg in pgs)
        intro = (
            "<p>The Gospel of Philip is a Christian anthology of short teachings, sayings and reflections on baptism, "
            "anointing, the bridal chamber and becoming what one perceives. It was composed in Greek, probably in the "
            "2nd or 3rd century, and survives only in a Coptic translation: the third tractate of Nag Hammadi Codex II, "
            "a papyrus book copied in the 4th century, found near Nag Hammadi in Upper Egypt in 1945 and now in the "
            "Coptic Museum, Cairo (inv. 10544). The text runs from page 51 line 29, directly after the Gospel of "
            "Thomas, to page 86 line 19, where the title 'The Gospel according to Philip' stands at the end.</p>"
            f"<p>This entry covers codex pages {pgs[0]}-{pgs[-1]}, one section per page. The Coptic is given line by "
            "line with codex page and line numbers, so each line can be found on the photograph. The English is Mark "
            "M. Mattison's public domain translation, divided at the page numbers Mattison prints in it; because "
            "English word order differs from Coptic, a sentence divided between two pages is divided where the "
            "translator put the page mark.</p>"
            + theosis +
            "<p>Photographs: A-Series negatives of the Facsimile Edition of the Nag Hammadi Codices, Nag Hammadi "
            "Archive of the Institute for Antiquity and Christianity, Claremont Colleges Digital Library. Coptic: "
            "Marcion (Milan Konvicka), which does not name the printed edition behind its transcription. First and "
            f"last line read on each photograph: {checks}.</p>"
        )
        pg_notes = [n for n in notes if any(re.search(rf"\b{p}\b", n.split(":")[0]) for p in pgs)]
        entry = {
            "id": slug, "slug": slug, "title": title,
            "language": "Coptic (Sahidic) / English",
            "source": ("Nag Hammadi Codex II page photographs (Claremont Colleges Digital Library, Nag Hammadi Archive) + "
                       "Coptic transcription from Marcion (Milan Konvicka) + English by Mark M. Mattison (public domain)"),
            "description": (f"Gospel of Philip, Nag Hammadi Codex II pages {pgs[0]}-{pgs[-1]}: the Coptic text line by "
                            "line, each page linked to its photograph, with a public domain English translation."),
            "introduction": intro,
            "translator_notes": SIGN_NOTES + [f"Mattison's note, {n}" for n in pg_notes],
            "translation": secs,
            "verification": {
                "scan_source": f"Claremont Colleges Digital Library, Nag Hammadi Archive ({CCDL_COLL}), IIIF image service; "
                               + "; ".join(f"page {p}: {viewer(p, recs)}" for p in pgs),
                "scan_license": CCDL_RIGHTS,
                "scan_manuscript": ("Nag Hammadi Codex II (Cairo, Coptic Museum, inv. 10544), papyrus codex, 4th century; "
                                    f"Gospel of Philip = tractate II,3, pages 51.29-86.19; this entry: pages {pgs[0]}-{pgs[-1]}"),
                "scan_mapping": ("Codex page and line numbers from the Marcion transcription, one record per codex line; its "
                                 "line division agrees with the Coptic SCRIPTORIUM edition of the Gospel of Thomas in the "
                                 "same codex. The first and the last line of each page were read on the photograph and "
                                 "matched to the transcription (recorded in each section's scan_note)."),
                "scan_mapping_urls": [MARCION_PROJECT] + [viewer(p, recs) for p in pgs],
                "scan_local_paths": [scan_rel(p) for p in pgs],
                "original_text_source": ("Marcion 1.8 (Milan Konvicka), text package NagHammadi.msql, book 108 '( codex II ) "
                                         f"The Gospel of Philip', {MARCION_NH_URL}; converted from the package's ASCII "
                                         "font coding to Unicode by scripts/import_gospel_of_philip.py"),
                "original_text_license": MARCION_LICENSE,
                "translation_source": f"Mark M. Mattison, The Gospel of Philip, {MATTISON_URL}",
                "translation_license": MATTISON_LICENSE,
                "translator": "Mark M. Mattison",
                "verified_date": TODAY,
            },
        }
        (PUB / f"{slug}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
        written.append(slug)
        rows.append({
            "id": slug, "slug": slug, "order": order, "title": title,
            "author_id": "gospel-of-philip", "language": "Coptic",
            "era": "Apostolic", "tradition": "gnostic", "category": "sacred-text",
            "date_approx": "composed 2nd-3rd c. AD (Greek); Coptic copy 4th c. (Nag Hammadi Codex II)",
            "century": 3,
            "source": entry["source"], "description": entry["description"],
            "themes": ["gospel-of-philip", "nag-hammadi", "coptic", "gnostic", "sacraments", "theosis", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": scan_rel(p), "caption": f"Nag Hammadi Codex II, page {p}"} for p in pgs]},
        })
    for f in PUB.glob(f"{PREFIX}*.json"):
        if f.stem not in written:
            f.unlink()
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX,
            "label": "Gospel of Philip (Nag Hammadi Codex II)",
            "group": "Early Christian",
            "date_sort": 250,
            "author_name": "Gospel of Philip (Nag Hammadi Codex II, 4th c.)",
            "source_url": CCDL_COLL,
            "critical_edition": "Coptic transcription from Marcion (Milan Konvicka; printed edition not named)",
            "translator_name": "Mark M. Mattison (public domain)",
            "original_lang_label": "Coptic · Marcion transcription",
            "original_lang_code": "cop",
            "edition_label": "",
            "search_terms": "gospel of philip nag hammadi codex ii coptic bridal chamber anointing chrism theosis valentinian",
            "description": ("The Gospel of Philip, a 2nd-3rd century Christian anthology on the sacraments and on becoming "
                            "what one sees, in its only copy: the Coptic text of Nag Hammadi Codex II (4th century), "
                            "pages 51-86, each page linked to its photograph."),
        },
        "texts": rows,
        "authors": [{
            "id": "gospel-of-philip", "name": "Gospel of Philip", "dates": "2nd-3rd c. AD (composition)", "century": 3,
            "era": "Apostolic", "tradition": "gnostic", "language": "Coptic",
            "bio": "Anonymous early Christian anthology named after the apostle Philip; extant only in Coptic in Nag Hammadi Codex II.",
        }],
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {len(rows)} entries, {sum(len(p) for p in ENTRY_PAGES)} sections")


if __name__ == "__main__":
    main()
