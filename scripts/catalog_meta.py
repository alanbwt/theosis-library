#!/usr/bin/env python3
"""catalog_meta.py — facts about collections shared by the home page, atlas, timeline and library:
language names, section counts, short date labels."""
import json
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "translations" / "published"

LANG = {"grc": "Greek", "la": "Latin", "hbo": "Hebrew", "he": "Hebrew", "arc": "Aramaic", "akk": "Akkadian",
        "sux": "Sumerian", "egy": "Egyptian", "lzh": "Classical Chinese", "och": "Old Chinese", "gez": "Ge'ez",
        "cop": "Coptic", "sa": "Sanskrit", "ae": "Avestan", "peo": "Old Persian", "obm": "Moabite",
        "phn": "Phoenician", "uga": "Ugaritic", "non": "Old Norse", "ar": "Arabic", "elx": "Elamite", "hit": "Hittite",
        "pi": "Pali", "pra": "Prakrit", "inc": "Prakrit", "syc": "Syriac"}


def lang_of(c):
    code = c.get("original_lang_code")
    lab = LANG.get(code) if code else None
    if not lab:
        lab = re.split(r"[·(/]", c.get("language") or c.get("original_lang_label", ""))[0].strip()
        lab = {"Ancient Greek": "Greek", "Vedic Sanskrit": "Sanskrit", "Old Aramaic": "Aramaic",
               "Ashokan Prakrit": "Prakrit", "Proto-cuneiform": "Sumerian"}.get(lab, lab)
    return lab


@lru_cache(maxsize=None)
def section_count(tid):
    p = PUB / f"{tid}.json"
    if not p.exists():
        return 0
    try:
        return len(json.loads(p.read_text(encoding="utf-8")).get("translation", []))
    except Exception:
        return 0


def year(v):
    return f"{-v} BCE" if v < 0 else f"{v} AD"


def span_label(a, b, exact=False):
    """Short date label for a [from, to] year pair."""
    c = "" if exact else "c. "
    if a == b:
        return c + year(a)
    if a < 0 and b < 0:
        return f"{c}{-a}-{-b} BCE"
    if a < 0 <= b:
        return f"{c}{-a} BCE-{max(b, 1)} AD"
    return f"{c}{a}-{b} AD"


def mid(pair):
    return (pair[0] + pair[1]) / 2


def first_scan(row):
    pages = (row.get("scans") or {}).get("pages") or []
    return pages[0]["file"] if pages else ""
