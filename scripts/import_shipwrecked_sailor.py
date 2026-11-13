#!/usr/bin/env python3
"""
import_shipwrecked_sailor.py -- the Tale of the Shipwrecked Sailor, papyrus Hermitage 1115
(St Petersburg): lines 24-50, the voyage and the shipwreck, the only lines of the roll with
an openly reachable photograph.

Collection key: shipwrecked-sailor   (entry verified-shipwrecked-sailor-lines-24-50)

Chain of evidence
-----------------
1. OBJECT   Papyrus St Petersburg, State Hermitage Museum 1115: the only copy of the Tale of
            the Shipwrecked Sailor, 189 lines of Middle Egyptian in hieratic, 12th Dynasty
            (TLA: 1992-1794 BCE; same date as papyrus Prisse on palaeography), provenance
            unknown. Published by W. Golenischeff in 1913 (plates I-VIII).
2. SCANS    Two photographs of the papyrus in its display case, taken by the Commons user
            NeoEuripides and published on Wikimedia Commons under CC BY-SA 4.0 (2023):
              File:Pap_1115_24_36.jpg  (4160 x 3120) "lines 24-36" in the photographer's title
              File:Pap_1115_37_50.jpg  (4160 x 3120) "lines 37-50"
            Reduced to 2600 px. Mapping: the line ranges are those the photographer gives, and
            were checked by eye: the first photograph shows 13 vertical columns of hieratic
            (24-36), the second 14 (37-50), read from right to left; in the second photograph
            the 11th column from the right (line 47, "gmi.n=j dAb.pl ...", "I found there figs
            ...") opens in red ink.
3. ORIGINAL Thesaurus Linguae Aegyptiae, "Die Geschichte des Schiffbruechigen", pPetersburg 1115,
            edition by Peter Dils and Heinz Felber; TLA database extract of January 2018
            (urn:nbn:de:kobv:b4-opus4-29190) as converted to TEI by S. D. Schweitzer, AED-TEI
            (github.com/simondschweitzer/aed-tei, commit 462c722e, files/
            QUFWZTEPLRE4NHKCPAJXGSAOSQ.xml and _hiero.xml), CC BY-SA 4.0: transliteration with
            line numbers, Unicode hieroglyphs. (The TEI header has an unescaped '&', which is
            escaped before parsing.)
4. ENGLISH  W. M. Flinders Petrie, Egyptian Tales, Translated from the Papyri, First Series,
            IVth to XIIth Dynasty (2nd ed., London: Methuen, 1899), "The Shipwrecked Sailor",
            Project Gutenberg #7386. Public domain. Petrie's continuous prose was divided at
            sentence ends and each run matched to the TLA lines by reading it against the
            TLA text (see SECTIONS).

Usage:  python3 scripts/import_shipwrecked_sailor.py
"""

import io
import json
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEY = "shipwrecked-sailor"
PREFIX = f"verified-{KEY}-"
EID = PREFIX + "lines-24-50"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()

T = "{http://www.tei-c.org/ns/1.0}"
XID = "{http://www.w3.org/XML/1998/namespace}id"
AED_COMMIT = "462c722e0323e05641aea2eee8cdf1e27303d939"
TLA_ID = "QUFWZTEPLRE4NHKCPAJXGSAOSQ"
AED_RAW = f"https://raw.githubusercontent.com/simondschweitzer/aed-tei/{AED_COMMIT}/files/"
COMMONS = "https://commons.wikimedia.org/w/index.php?title=Special:Redirect/file/"
GUTENBERG = "https://www.gutenberg.org/cache/epub/7386/pg7386.txt"
UA = "TheosisLibrary/1.0 (https://theosislibrary.com; non-commercial research)"

PHOTOS = {
    "a": ("Pap_1115_24_36.jpg", "phermitage-1115-lines-24-36.jpg", "24-36", 13),
    "b": ("Pap_1115_37_50.jpg", "phermitage-1115-lines-37-50.jpg", "37-50", 14),
}

# section id, photo, first and last TLA line, first and last words of Petrie's run, what was checked
SECTIONS = [
    ("24-36", "a", 24, 36, "I was going to the mines of Pharaoh", "threw up waves eight cubits high.",
     "Lines 24-36 are the 13 columns of the first photograph, read from the right-hand edge (line 24, beginning "
     "n〈,j〉 jtj, 'of the sovereign') to the left-hand edge (line 36). Petrie's sentence 'I was going to the mines of "
     "Pharaoh' begins with the last words of line 23 (šm.kw r bjꜣ), in the column just to the right of the "
     "photograph. The last words of line 36 (jn ḫt ḥwi̯) begin the next sentence and are translated in the next "
     "section ('As for me, I seized a piece of wood')."),
    ("37-50", "b", 37, 50, "As for me, I seized a piece of wood;", "fishes and birds.",
     "Lines 37-50 are the 14 columns of the second photograph, read from the right-hand edge (line 37) to the "
     "left-hand edge (line 50); the 11th column from the right (line 47, 'I found there figs and grapes') begins in "
     "red ink. 'As for me, I seized a piece of wood' begins with the last words of line 36, at the left edge of the "
     "first photograph; 'and birds' (ḥnꜥ ꜣpd.w.pl) is the beginning of line 51, in the column just to the left of this "
     "photograph."),
]


def fetch(url, binary=False):
    out = subprocess.run(["curl", "-sL", "--compressed", "-m", "300", "-A", UA, url], capture_output=True, check=True).stdout
    if not out:
        raise RuntimeError(f"empty download {url}")
    return out if binary else out.decode("utf-8")


def source(name, url):
    p = SRC / name
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(fetch(url, binary=True))
        time.sleep(0.3)
    return p


def parse_tei(path):
    raw = path.read_text(encoding="utf-8")
    raw = re.sub(r"&(?![a-zA-Z#][a-zA-Z0-9]*;)", "&amp;", raw)
    return ET.fromstring(raw)


# ---------------------------- TLA TEI -------------------------------------
def render_word(el):
    def walk(e):
        tag = e.tag.replace(T, "")
        if tag == "fs":
            return e.tail or ""
        inner = (e.text or "") + "".join(walk(c) for c in e)
        if tag == "supplied":
            inner = f"[{inner}]" if e.get("reason") == "lost" else f"\u3008{inner}\u3009"
        elif tag == "surplus":
            inner = "{" + inner + "}"
        elif tag in ("damage", "unclear"):
            inner = f"\u2e22{inner}\u2e23"
        elif tag == "add":
            inner = f"\\{inner}/"
        elif tag == "gap":
            inner = "[\u2026]"
        return inner + (e.tail or "") if tag != "w" else inner
    return re.sub(r"\s+", "", walk(el))


def tla_lines():
    """[(label, [(translit, word_id) | None for a gap])] in text order."""
    root = parse_tei(source(f"aedtei/{TLA_ID}.xml", AED_RAW + f"{TLA_ID}.xml"))
    ab = root.find(f".//{T}body/{T}ab")
    out = []

    def walk(e):
        tag = e.tag.replace(T, "")
        if tag == "lb":
            out.append((e.get("n").strip("[]"), []))
        elif tag == "w":
            out[-1][1].append((render_word(e), e.get(XID)))
        elif tag == "gap":
            out[-1][1].append(None)
        else:
            for c in e:
                walk(c)

    for c in ab:
        walk(c)
    return out


def tla_hiero():
    txt = source(f"aedtei/{TLA_ID}_hiero.xml", AED_RAW + f"{TLA_ID}_hiero.xml").read_text(encoding="utf-8")
    return {m.group(1): m.group(2).strip() for m in re.finditer(r'<w corresp="src:([^"]+)">([^<]*)</w>', txt)}


def line_no(label):
    return int(re.match(r"\d+", label).group(0))


def render(lines, a, b, hiero):
    egy, hie = [], []
    for label, words in lines:
        if not a <= line_no(label) <= b:
            continue
        tw, hw = [], []
        for w in words:
            if w is None:
                tw.append('<span class="lacuna">[\u2026]</span>')
                hw.append('<span class="lacuna">[\u2026]</span>')
            else:
                tw.append(w[0])
                h = hiero.get(w[1], "")
                hw.append(h if h else f"<em>{w[0]}</em>")
        egy.append(f"<sup>{label}</sup>" + " ".join(tw))
        hie.append(f"<sup>{label}</sup>" + " ".join(hw))
    return "<br>".join(egy), "<br>".join(hie)


# ---------------------------- Petrie --------------------------------------
def petrie_runs():
    txt = source("pg7386.txt", GUTENBERG).read_text(encoding="utf-8")
    i = txt.index("The sailor then answered,")
    j = txt.index("Nothing was lacking.", i)
    block = re.sub(r"\s+", " ", txt[i:j])
    out = {}
    for sid, _, _, _, first, last in [s[:6] for s in SECTIONS]:
        k = block.index(first)
        m = block.index(last, k) + len(last)
        out[sid] = block[k:m]
    return out


# ---------------------------- images --------------------------------------
def build_scan(key):
    src_name, local, _, _ = PHOTOS[key]
    dest = SCAN_DIR / local
    if dest.exists():
        return dest
    raw = source(f"photos/{src_name}", COMMONS + src_name).read_bytes()
    assert raw[:3] == b"\xff\xd8\xff", src_name
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    im.thumbnail((2600, 2600), Image.LANCZOS)
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    im.save(dest, "JPEG", quality=86, optimize=True)
    return dest


def main():
    for k in PHOTOS:
        build_scan(k)
    lines = tla_lines()
    assert line_no(lines[-1][0]) == 189
    hiero = tla_hiero()
    eng = petrie_runs()

    secs = []
    for sid, ph, a, b, first, last, check in SECTIONS:
        egy, hie = render(lines, a, b, hiero)
        secs.append({
            "section": sid,
            "original_ref": f"pHermitage 1115, lines {a}-{b}; Petrie 1899, 'The Shipwrecked Sailor'",
            "original_text": egy,
            "edition_text": hie,
            "text": eng[sid],
            "scan_pages": [f"{KEY}/{PHOTOS[ph][1]}"],
            "scan_note": check,
        })

    intro = (
        "<p>The Tale of the Shipwrecked Sailor is a Middle Kingdom story told by an attendant to his master, an "
        "official returning from an expedition to the south: he once sailed for the king's mines, was wrecked, and was "
        "cast up alone on an island ruled by a great serpent, who told him his own story and sent him home with "
        "gifts. Its only copy is papyrus Hermitage 1115 in St Petersburg, 189 lines of hieratic of the 12th Dynasty "
        "(about 1990-1800 BCE), of unknown provenance, first made known by W. Golenischeff in 1881 and published in full facsimile by him in 1913.</p>"
        "<p>This entry gives lines 24-50, the sailor's voyage and shipwreck and his first day on the island. They are "
        "the only lines of the papyrus with openly licensed photographs: two photographs of the roll in its display "
        "case, each showing one run of vertical columns. Lines 1-23 and 51-189 (the meeting with the serpent and the "
        "return home) are not given here.</p>"
        "<p>The Egyptian is the transliteration of the Thesaurus Linguae Aegyptiae (edition by Peter Dils and Heinz "
        "Felber) with its line numbers; the TLA labels '30-31' and '40-41' mark words it places between two columns. "
        "Signs restored by the editor are in square brackets, signs the scribe left out in angle brackets, signs "
        "written in error in braces, damaged signs in half brackets. The hieroglyphic transcription is the TLA's. The "
        "English is W. M. Flinders Petrie's free translation of 1895/1899; it does not follow the lines, so each "
        "section takes whole sentences of Petrie and its note says where they run past the photographed lines.</p>")

    e = {
        "id": EID,
        "slug": EID,
        "title": "Tale of the Shipwrecked Sailor: lines 24-50 (the shipwreck)",
        "language": "Egyptian (transliteration and hieroglyphs) / English",
        "source": "Papyrus Hermitage 1115 (photographs on Wikimedia Commons, CC BY-SA 4.0) + TLA transliteration and "
                  "hieroglyphs (AED-TEI, CC BY-SA 4.0) + W. M. F. Petrie, Egyptian Tales I (1895/1899)",
        "description": "The voyage and shipwreck from the Tale of the Shipwrecked Sailor, lines 24-50 of papyrus "
                       "Hermitage 1115, on photographs of the papyrus with the TLA text and Petrie's English.",
        "introduction": intro,
        "translator_notes": [
            "Petrie gives the ship as 150 cubits long with 150 sailors; the TLA text reads 120 (mḥ 120, sqd 120) in "
            "lines 26-27.",
            "Petrie's 'mines of Pharaoh' renders bjꜣ n〈,j〉 jtj, 'the mine of the sovereign' (lines 23-24).",
        ],
        "translation": secs,
        "verification": {
            "scan_source": "Wikimedia Commons, File:Pap_1115_24_36.jpg and File:Pap_1115_37_50.jpg (photographs by "
                           "NeoEuripides, 2023, State Hermitage Museum): https://commons.wikimedia.org/wiki/File:Pap_1115_24_36.jpg, "
                           "https://commons.wikimedia.org/wiki/File:Pap_1115_37_50.jpg",
            "scan_license": "CC BY-SA 4.0 (NeoEuripides, Wikimedia Commons)",
            "scan_manuscript": "St Petersburg, State Hermitage Museum, papyrus 1115 (Tale of the Shipwrecked Sailor), "
                               "12th Dynasty, provenance unknown; lines 24-36 and 37-50",
            "scan_mapping": "Line ranges as given in the photographer's file titles (lines 24-36, 37-50), checked by eye: "
                            "13 and 14 vertical columns, read from right to left; line 47 begins in red ink.",
            "scan_mapping_urls": ["https://commons.wikimedia.org/wiki/File:Pap_1115_24_36.jpg",
                                  "https://commons.wikimedia.org/wiki/File:Pap_1115_37_50.jpg",
                                  f"https://github.com/simondschweitzer/aed-tei/blob/{AED_COMMIT}/files/{TLA_ID}.xml"],
            "scan_local_paths": [f"{KEY}/{p[1]}" for p in PHOTOS.values()],
            "original_text_source": "Thesaurus Linguae Aegyptiae, Die Geschichte des Schiffbruechigen, pPetersburg 1115, "
                                    "ed. Peter Dils and Heinz Felber; TLA database extract January 2018 "
                                    f"(urn:nbn:de:kobv:b4-opus4-29190) via AED-TEI (S. D. Schweitzer), commit {AED_COMMIT[:8]}: "
                                    f"https://github.com/simondschweitzer/aed-tei/blob/{AED_COMMIT}/files/{TLA_ID}.xml",
            "original_text_license": "CC BY-SA 4.0 (BBAW / SAW Leipzig, Thesaurus Linguae Aegyptiae; AED-TEI)",
            "translation_source": "W. M. Flinders Petrie, Egyptian Tales, Translated from the Papyri, First Series, "
                                  "IVth to XIIth Dynasty (2nd ed., London: Methuen, 1899), 'The Shipwrecked Sailor', "
                                  "Project Gutenberg #7386: https://www.gutenberg.org/ebooks/7386",
            "translation_license": "public domain (published 1895/1899)",
            "translator": "W. M. Flinders Petrie (1899)",
            "verified_date": TODAY,
        },
    }
    PUB.mkdir(parents=True, exist_ok=True)
    (PUB / f"{EID}.json").write_text(json.dumps(e, indent=2, ensure_ascii=False), encoding="utf-8")

    coll = {
        "collection": {
            "key": KEY,
            "prefix": PREFIX,
            "label": "Tale of the Shipwrecked Sailor",
            "group": "Egypt",
            "date_sort": -1900,
            "author_name": "Papyrus Hermitage 1115 (12th Dynasty, c. 1990-1800 BCE)",
            "source_url": "https://commons.wikimedia.org/wiki/File:Pap_1115_24_36.jpg",
            "critical_edition": "Thesaurus Linguae Aegyptiae, ed. P. Dils and H. Felber (2018 data, AED-TEI)",
            "translator_name": "W. M. Flinders Petrie (1899)",
            "original_lang_label": "Egyptian \u00b7 TLA transliteration",
            "original_lang_code": "egy",
            "edition_label": "Hieroglyphic transcription (TLA, Unicode)",
            "search_terms": "shipwrecked sailor hermitage 1115 serpent island punt middle kingdom tale golenischeff",
            "description": "The Tale of the Shipwrecked Sailor, papyrus Hermitage 1115: lines 24-50 (the voyage and "
                           "the wreck) on two photographs of the papyrus, with the TLA transliteration and "
                           "hieroglyphs and Petrie's English.",
        },
        "texts": [{
            "id": EID, "slug": EID, "order": 1,
            "title": e["title"],
            "author_id": "phermitage-1115",
            "language": "Egyptian",
            "era": "Ancient Near East",
            "tradition": "egyptian",
            "category": "literature",
            "date_approx": "c. 1990-1800 BCE (12th Dynasty)",
            "century": -19,
            "source": e["source"],
            "description": e["description"],
            "themes": ["shipwrecked-sailor", "middle-kingdom", "tale", "egypt", "papyrus", "verified"],
            "is_first_translation": False,
            "status": "published",
            "scans": {"pages": [{"file": f"{KEY}/{PHOTOS['a'][1]}", "caption": "pHermitage 1115, lines 24-36"},
                                {"file": f"{KEY}/{PHOTOS['b'][1]}", "caption": "pHermitage 1115, lines 37-50"}]},
        }],
        "authors": [{
            "id": "phermitage-1115",
            "name": "Papyrus Hermitage 1115",
            "dates": "12th Dynasty (c. 1990-1800 BCE)",
            "century": -19,
            "era": "Ancient Near East",
            "tradition": "egyptian",
            "language": "Egyptian",
            "bio": "Middle Kingdom hieratic papyrus in the State Hermitage Museum, the only copy of the Tale of the "
                   "Shipwrecked Sailor.",
        }],
    }
    COLL.parent.mkdir(parents=True, exist_ok=True)
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {EID}: {len(secs)} sections; {COLL.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
