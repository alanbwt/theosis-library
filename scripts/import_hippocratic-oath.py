#!/usr/bin/env python3
"""
import_hippocratic-oath.py: the Hippocratic Oath (the classical, pagan Oath),
complete, on the one manuscript page that carries all of it: Oxford, Bodleian
Library, MS. Barocci 204, fol. 9r (paper, early 14th century).

One entry, 9 sections (the nine sentences of Jones's text), all on one page.

Chain of evidence
  1. MANUSCRIPT
     Oxford, Bodleian Library, MS. Barocci 204, "Hippocrates, works" (paper;
     catalogue date "14th century, early", Digital Bodleian "1301-1325").
     Digital Bodleian IIIF manifest
     https://iiif.bodleian.ox.ac.uk/iiif/manifest/9a09027b-4dff-4150-b03b-8bc28fc90b85.json
     (830 photographs, CC BY-NC 4.0). The photograph of fol. 9r (5327 x 6416 px,
     with ruler) is cut down to the leaf with the IIIF region in REGION and saved
     as one JPEG, 2,000 px high.
  2. MAPPING  The leaves before fol. 9 were looked through (fol. 1r a list in two
     columns; fol. 2r-8r a Hippocratic glossary; fol. 8r-9r the Life of
     Hippocrates under the red title 'Ἱπποκράτους γένος καὶ βίος κατὰ Σωρανόν').
     On fol. 9r the Life ends, the red title 'Ἱπποκράτους ὅρκος' follows, and the
     Oath runs for 24 lines to 'τἀναντία τουτέων', where the red title
     'νόμος Ἱπποκράτους' opens the next work on the same line. All 24 lines were
     read on enlarged crops at full IIIF resolution; the line on which each
     sentence opens and closes and the words read there are stored in SECTIONS.
  3. GREEK    W. H. S. Jones, Hippocrates, vol. 1 (Loeb Classical Library,
     1923), pp. 298-300, via Perseus canonical-greekLit
     tlg0627.tlg013.perseus-grc2 (CC BY-SA 4.0).
  4. ENGLISH  W. H. S. Jones, the facing translation in the same volume (1923,
     public domain in the US), via Perseus tlg0627.tlg013.perseus-eng5. Jones's
     three footnotes are left out.
  5. SECTIONS  Jones prints the Oath as one paragraph and so does the page. It is
     divided here at the full stops of Jones's Greek, with one cut at the colon
     after the opening period, into nine sentences; his English divides at the
     same places. The pieces put together again give his text exactly (asserted).

Usage:
    python3 scripts/import_hippocratic-oath.py           # build
    python3 scripts/import_hippocratic-oath.py --force   # re-download the scan
"""

import argparse
import io
import json
import re
import time
import urllib.request
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image

KEY = "hippocratic-oath"
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
PREFIX = f"verified-{KEY}-"
SLUG = "the-oath"
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (non-commercial research)"
TEI = "{http://www.tei-c.org/ns/1.0}"

OBJECT_ID = "9a09027b-4dff-4150-b03b-8bc28fc90b85"
MANIFEST_URL = f"https://iiif.bodleian.ox.ac.uk/iiif/manifest/{OBJECT_ID}.json"
MANIFEST = SRC / "iiif" / f"bodleian-{OBJECT_ID}-manifest.json"
OBJECT = f"https://digital.bodleian.ox.ac.uk/objects/{OBJECT_ID}/"
VIEWER = OBJECT + "surfaces/{uuid}/"
SHELFMARK = "Oxford, Bodleian Library, MS. Barocci 204"
SHORT = "Barocci 204"
HOLDER = "Bodleian Libraries, University of Oxford, Digital Bodleian (IIIF)"
LICENSE = ("Photo: (c) Bodleian Libraries, University of Oxford. Terms of use: CC BY-NC 4.0 "
           "(https://digital.bodleian.ox.ac.uk/terms/)")
CANVAS_LABEL = "fol. 9r"
REGION = (599, 257, 4170, 5880)          # x, y, w, h: the leaf, without the ruler
SCAN_NAME = "barocci204-f009r.jpg"

PERSEUS_GH = "https://github.com/PerseusDL/canonical-greekLit/tree/master/data/tlg0627/tlg013"
PERSEUS_API = "https://api.github.com/repos/PerseusDL/canonical-greekLit/contents/data/tlg0627/tlg013/"
GRC = "tlg0627.tlg013.perseus-grc2.xml"
ENG = "tlg0627.tlg013.perseus-eng5.xml"

MS_DESC = ("Oxford, Bodleian Library, MS. Barocci 204 (Summary Catalogue 204), paper, a collection of the works of Hippocrates "
           "written in the early 14th century (Digital Bodleian: 1301-1325), from the Barocci collection, "
           "which came to the Bodleian in 1629. Fol. 9r: end of the Life of Hippocrates, the Oath complete, opening of the Law.")

# ---------------------------------------------------------------------------
# The nine sentences. g / e = opening words in Jones's Greek and English (used
# to cut the text); lines = lines of the Oath on fol. 9r, counted from the line
# on which the Oath begins; opens / closes = words read on the page; diff =
# forms read on the page where Jones prints something else.
# ---------------------------------------------------------------------------
SECTIONS = [
    {"label": "1. The gods called to witness", "g": "ὄμνυμι Ἀπόλλωνα", "e": "I swear by Apollo Physician",
     "lines": (1, 4),
     "opens": "Ὄμνυμι Ἀπόλλωνα ἰητρὸν καὶ Ἀσκληπιὸν καὶ Ὑγείαν καὶ Πανάκειαν",
     "closes": "ὅρκον τόνδε καὶ συγγραφὴν τήνδε",
     "extra": "The red title 'Ἱπποκράτους ὅρκος' is divided between the end of the line above and the start of this one, and a large red Ο opens the text."},
    {"label": "2. Teacher and pupils", "g": "ἡγήσεσθαι μὲν", "e": "To hold my teacher",
     "lines": (4, 11),
     "opens": "ἡγήσασθαι δὲ τὸν διδάξαντά με τὴν τέχνην ταύτην",
     "closes": "νόμῳ ἰητρικῷ, ἄλλῳ δὲ οὐδενί",
     "diff": [("ἡγήσασθαι δὲ", "ἡγήσεσθαι μὲν"), ("ἐμοῖσι", "ἐμοῖς"), ("κοινώσασθαι", "κοινώσεσθαι"),
              ("ποιήσασθαι (twice)", "ποιήσεσθαι"), ("αὐτέου", "αὐτοῦ"), ("ἀδελφεοῖς", "ἀδελφοῖς"),
              ("ἐπικρινέειν", "ἐπικρινεῖν"), ("ξυγγραφῆς", "συγγραφῆς"),
              ("υἱοῖσί τε ἐμοῖσι καὶ τοῖσι", "υἱοῖς τε ἐμοῖς καὶ τοῖς"), ("μαθηταῖσι", "μαθητῇσι")],
     "extra": "The first word of line 5, where Jones prints γενέτῃσιν, was not read with confidence."},
    {"label": "3. Treatment", "g": "διαιτήμασί τε", "e": "I will use treatment",
     "lines": (11, 12),
     "opens": "διαιτήμασί τε χρήσομαι ἐπ' ὠφελείῃ καμνόντων",
     "closes": "ἐπὶ δηλήσει δὲ καὶ ἀδικίῃ εἴρξειν"},
    {"label": "4. Poison and pessary", "g": "οὐ δώσω δὲ", "e": "Neither will I administer",
     "lines": (12, 14),
     "opens": "οὐ δώσω δὲ οὐδὲ φάρμακον οὐδενὶ αἰτηθεὶς θανάσιμον",
     "closes": "ὁμοίως δὲ οὐδὲ γυναικὶ πεσσὸν φθόριον δώσω",
     "diff": [("ξυμβουλίην", "συμβουλίην")]},
    {"label": "5. Life and art", "g": "ἁγνῶς δὲ", "e": "But I will keep pure and holy",
     "lines": (14, 15),
     "opens": "ἁγνῶς δὲ καὶ ὁσίως διατηρήσω",
     "closes": "βίον τὸν ἐμὸν καὶ τέχνην τὴν ἐμήν"},
    {"label": "6. The knife", "g": "οὐ τεμέω", "e": "I will not use the knife",
     "lines": (15, 16),
     "opens": "οὐ τεμέω δὲ οὐδὲ μὴν λιθιῶντας",
     "closes": "ἐκχωρήσω δὲ ἐργάτῃσιν ἀνδράσι πρήξιος τῆσδε"},
    {"label": "7. Entering houses", "g": "ἐς οἰκίας", "e": "Into whatsoever houses",
     "lines": (16, 19),
     "opens": "ἐς οἰκίας δὲ ὁκόσας ἂν ἐσίω, ἐσελεύσομαι ἐπ' ὠφελείῃ καμνόντων",
     "closes": "ἐλευθέρων τε καὶ δούλων",
     "diff": [("ἀνδρείων", "ἀνδρῴων")]},
    {"label": "8. Silence", "g": "ἃ δ", "e": "And whatsoever I shall see",
     "lines": (19, 21),
     "opens": "ἃ δ' ἂν ἐν θεραπείῃ ἢ ἴδω ἢ ἀκούσω",
     "closes": "ἄρρητα ἡγεύμενος εἶναι τὰ τοιαῦτα",
     "diff": [("θεραπηΐης", "θεραπείης")]},
    {"label": "9. Keeping and breaking the oath", "g": "ὅρκον μὲν οὖν", "e": "Now if I carry out",
     "lines": (21, 24),
     "opens": "ὅρκον μὲν οὖν μοι τόνδε ἐπιτελέα ποιέοντι καὶ μὴ ξυγχέοντι",
     "closes": "παραβαίνοντι δὲ καὶ ἐπιορκοῦντι τἀναντία τουτέων",
     "diff": [("ξυγχέοντι", "συγχέοντι"), ("εἰς τὸν αἰεὶ χρόνον", "ἐς τὸν αἰεὶ χρόνον"),
              ("ἐπιορκοῦντι", "ἐπιορκέοντι"), ("τουτέων", "τούτων")],
     "extra": "On the same line the red title 'νόμος Ἱπποκράτους' opens the next work, the Law."},
]

# A Loeb line number falls inside this word in the Perseus file; the two halves are joined again.
SPLIT_WORD = ("συμ βουλίην", "συμβουλίην")


# ---------------------------------------------------------------------------
# Downloads
# ---------------------------------------------------------------------------
def fetch(url, accept=None, tries=3):
    last = None
    for i in range(tries):
        try:
            headers = {"User-Agent": UA}
            if accept:
                headers["Accept"] = accept
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=180) as r:
                data = r.read()
            time.sleep(1.1)
            return data
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(4 * (i + 1))
    raise last


def ensure_sources():
    (SRC / "iiif").mkdir(parents=True, exist_ok=True)
    if not MANIFEST.exists():
        MANIFEST.write_bytes(fetch(MANIFEST_URL))
    for name in (GRC, ENG):
        p = SRC / name
        if not p.exists():
            p.write_bytes(fetch(PERSEUS_API + name, accept="application/vnd.github.raw"))


def canvas():
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for c in m["sequences"][0]["canvases"]:
        if c["label"] == CANVAS_LABEL:
            return {"service": c["images"][0]["resource"]["service"]["@id"],
                    "uuid": c["@id"].rstrip("/").split("/")[-1].replace(".json", ""),
                    "w": c["width"], "h": c["height"]}
    raise SystemExit(f"canvas {CANVAS_LABEL} is not in the manifest")


def get_scan(cv, force=False):
    out = SCAN_DIR / SCAN_NAME
    if out.exists() and not force:
        return out
    x, y, w, h = REGION
    assert x + w <= cv["w"] and y + h <= cv["h"], (REGION, cv)
    im = Image.open(io.BytesIO(fetch(f"{cv['service']}/{x},{y},{w},{h}/,2000/0/default.jpg"))).convert("RGB")
    assert max(im.size) <= 2000, im.size
    im.save(out, quality=82, optimize=True)
    return out


# ---------------------------------------------------------------------------
# Perseus TEI
# ---------------------------------------------------------------------------
DROP = {"note", "head", "pb", "milestone", "lb"}


def render(el):
    if el.tag.replace(TEI, "") in DROP:
        return ""
    s = el.text or ""
    for ch in el:
        s += render(ch) + (ch.tail or "")
    return s


def clean(s):
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"\s+([,.;·:?!])", r"\1", s)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def oath_text(fname):
    root = ET.parse(SRC / fname).getroot()
    divs = [d for d in root.iter(TEI + "div") if d.get("subtype") == "oath"]
    assert len(divs) == 1, (fname, len(divs))
    return clean(" ".join(render(p) for p in divs[0].findall(TEI + "p")))


def cut(text, starts):
    idx, pos = [], 0
    for s in starts:
        assert text.count(s) == 1, ("opening words must occur once", s, text.count(s))
        i = text.find(s, pos)
        assert i >= 0, ("opening words out of order", s)
        idx.append(i)
        pos = i + len(s)
    assert idx[0] == 0, "text before the first sentence"
    parts = [text[a:b].strip() for a, b in zip(idx, idx[1:] + [len(text)])]
    assert " ".join(parts) == text, "the pieces do not give the text back"
    return parts


def load_texts():
    g, e = oath_text(GRC), oath_text(ENG)
    assert g.count(SPLIT_WORD[0]) == 1, "the divided word was not found; check the Perseus file"
    g = g.replace(*SPLIT_WORD)
    assert g.startswith("ὄμνυμι") and g.endswith("τἀναντία τούτων."), (g[:20], g[-20:])
    assert e.startswith("I swear by Apollo") and e.endswith("may the opposite befall me."), (e[:20], e[-30:])
    gs = cut(g, [s["g"] for s in SECTIONS])
    es = cut(e, [s["e"] for s in SECTIONS])
    for a in gs[1:-1] + es[:-1]:
        assert a.endswith("."), a[-30:]
    assert gs[0].endswith("τήνδε·"), gs[0][-20:]
    return gs, es


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
INTRO = (
    "<p>The Oath is the short promise sworn by a physician on entering the craft, handed down among the writings that carry the name of "
    "Hippocrates of Cos (c. 460-370 BCE). Its date is debated; most scholars place it in the late fifth or the fourth century BCE. "
    "The swearer calls Apollo, Asclepius, Hygieia and Panacea to witness, binds himself to his teacher and his teacher's sons, and "
    "promises to treat the sick for their good, to give no deadly drug, to leave the knife to others, to keep himself from wrongdoing "
    "in the houses he enters, and to keep silent about what he sees and hears.</p>\n\n"
    "<p>The page shown is fol. 9r of Oxford, Bodleian Library, MS. Barocci 204, a paper book of the works of Hippocrates written in the "
    "early 14th century. The whole Oath is on this one page. The Life of Hippocrates ends in the upper lines; then comes the title "
    "<em>Hippokratous horkos</em> in red, a large red initial, and the Oath in 24 lines; on its last line the red title "
    "<em>nomos Hippokratous</em> opens the next work, the Law. The small words written between the lines are a later reader's glosses, "
    "and in the lower margin a later hand has added four lines under the heading <em>heteros horkos Hippokratous</em>, "
    "\"another oath of Hippocrates\"; that addition is a different text and is not part of what is printed here.</p>\n\n"
    "<p><strong>How the page was matched.</strong> All 24 lines were read on enlarged photographs. Each section's note gives the lines "
    "on which the sentence opens and closes and the words read there.</p>\n\n"
    "<p><strong>Text.</strong> The Greek is W. H. S. Jones's Loeb text (1923) and the English is his facing translation. Jones prints "
    "a number of Attic forms where this copyist writes the Ionic ones (<em>emoisi</em> for "
    "<em>emois</em>, <em>touteon</em> for <em>touton</em>, <em>xyn-</em> for <em>syn-</em>) and aorist infinitives where Jones prints "
    "futures; the forms read on the page are listed in the notes. The wording and the sense are the same. The Oath is one unbroken "
    "paragraph in the edition and on the page; it is divided here into its nine sentences.</p>\n\n"
    "<p>This is the classical Oath, sworn by the Greek gods. A Christian adaptation, written in the shape of a cross in some Byzantine "
    "manuscripts, has different wording and is a different text.</p>"
)


def build(force=False):
    ensure_sources()
    cv = canvas()
    gs, es = load_texts()
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    scan = get_scan(cv, force)
    for p in SCAN_DIR.glob("*.jpg"):
        if p.name != scan.name:
            p.unlink()
            print(f"removed unused scan {p.name}")
    viewer = VIEWER.format(uuid=cv["uuid"])
    rel = f"{KEY}/{scan.name}"

    sections = []
    prev_end = 0
    for i, (s, g, e) in enumerate(zip(SECTIONS, gs, es), 1):
        a, b = s["lines"]
        assert prev_end <= a <= b and a - prev_end <= 1, (s["label"], "line ranges must follow on")
        prev_end = b
        where = f"line {a}" if a == b else f"lines {a}-{b}"
        note = (f"Fol. 9r, {where} of the 24 lines of the Oath (counted from the line on which the Oath begins, after the red title "
                f"'Ἱπποκράτους ὅρκος'). Read on the image: the sentence opens '{s['opens']}' and closes '{s['closes']}'.")
        if s.get("extra"):
            note += " " + s["extra"]
        if s.get("diff"):
            note += (" Forms read on the page where Jones prints another: "
                     + "; ".join(f"{p} (Jones {j})" for p, j in s["diff"]) + ".")
        note += (" The Greek shown is Jones's edition and the English his translation of it; the copyist's spelling differs "
                 "from the printed Greek in small details. Viewer: " + viewer)
        sections.append({
            "section": s["label"],
            "original_ref": f"Hippocrates, Oath, sentence {i} of 9 (Jones 1923); {SHORT} fol. 9r, {where}",
            "original_text": esc(g),
            "text": esc(e),
            "scan_pages": [rel],
            "scan_note": note,
        })
    assert sections[-1]["original_ref"].endswith("24") and SECTIONS[0]["lines"][0] == 1

    tid = PREFIX + SLUG
    title = "The Hippocratic Oath"
    desc = ("The physician's oath handed down under the name of Hippocrates, complete, on the page of an early 14th-century "
            "manuscript of his works (Oxford, Bodleian Library, MS. Barocci 204, fol. 9r), with Jones's Greek and English.")
    source = f"{SHELFMARK}, fol. 9r ({HOLDER}) + W. H. S. Jones Greek and English, Loeb 1923 (Perseus)"
    entry = {
        "id": tid, "slug": tid, "title": title,
        "language": "Greek (Jones) / English (W. H. S. Jones, 1923)",
        "source": source,
        "description": desc,
        "introduction": INTRO,
        "translator_notes": [
            "Greek: W. H. S. Jones, Hippocrates, vol. 1 (Loeb Classical Library; London: Heinemann, 1923), pp. 298-300, Perseus digital text.",
            "English: Jones's facing translation in the same volume (pp. 299-301), Perseus digital text. His three footnotes are left out.",
            "'Indenture' (syngraphe) is Jones's word for the written contract between master and pupil; 'Health' and 'Panacea' are the goddesses Hygieia and Panakeia.",
            "The division into nine sentences is made here for reading side by side; the edition and the manuscript run the Oath on as one paragraph.",
        ],
        "translation": sections,
        "verification": {
            "scan_source": f"{HOLDER}: {OBJECT} (fol. 9r, cut down to the leaf)",
            "scan_license": LICENSE,
            "scan_manuscript": MS_DESC,
            "scan_mapping": ("Fol. 9r found by looking through the opening leaves (fol. 1r-9r) and reading the red titles; all 24 lines "
                             "of the Oath read on enlarged crops at full IIIF resolution, from the title 'Ἱπποκράτους ὅρκος' to "
                             "'τἀναντία τουτέων' and the title of the Law that follows. The line and the words on which each sentence "
                             "opens and closes are recorded in its scan_note."),
            "scan_mapping_urls": [MANIFEST_URL, viewer],
            "scan_local_paths": [rel],
            "original_text_source": f"W. H. S. Jones, Hippocrates vol. 1 (Loeb Classical Library, 1923), Perseus canonical-greekLit tlg0627.tlg013.perseus-grc2 ({PERSEUS_GH})",
            "original_text_license": "edition public domain in the US (published 1923); Perseus digital text CC BY-SA 4.0",
            "translation_source": f"W. H. S. Jones, Hippocrates vol. 1 (Loeb Classical Library, 1923), Perseus canonical-greekLit tlg0627.tlg013.perseus-eng5 ({PERSEUS_GH})",
            "translation_license": "public domain in the US (published 1923); Perseus digital text CC BY-SA 4.0",
            "translator": "W. H. S. Jones (1923)",
            "verified_date": TODAY,
        },
    }
    PUB_DIR.mkdir(parents=True, exist_ok=True)
    (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
    row = {
        "id": tid, "slug": tid, "order": 1, "title": title, "author_id": "hippocrates",
        "language": "Greek", "era": "Classical", "tradition": "greek", "category": "philosophy",
        "date_approx": "late 5th or 4th century BCE (composition); manuscript early 14th century",
        "century": -4, "source": source, "description": desc,
        "themes": ["hippocrates", "oath", "medicine", "ethics", "physician", "asclepius", "greek", "verified"],
        "is_first_translation": False, "status": "published",
        "scans": {"pages": [{"file": rel, "caption": f"{SHORT} fol. 9r: the Oath, between the Life of Hippocrates and the Law"}]},
    }
    coll = {
        "collection": {
            "key": KEY,
            "prefix": PREFIX,
            "label": "Hippocrates: The Oath",
            "group": "Greece",
            "date_sort": -400,
            "author_name": "Hippocratic writings (5th-4th c. BCE); Bodleian MS. Barocci 204, early 14th c.",
            "source_url": OBJECT,
            "critical_edition": "W. H. S. Jones, Hippocrates vol. 1 (Loeb, 1923), via Perseus",
            "translator_name": "W. H. S. Jones (1923)",
            "original_lang_label": "Greek · Jones",
            "original_lang_code": "grc",
            "edition_label": "",
            "search_terms": "hippocrates hippocratic oath horkos physician doctor medicine medical ethics apollo asclepius hygieia panacea do no harm barocci 204 jones",
            "description": ("The Hippocratic Oath complete, shown on the single page of an early 14th-century manuscript of "
                            "Hippocrates that carries all of it (Bodleian MS. Barocci 204, fol. 9r)."),
        },
        "texts": [row],
        "authors": [
            {"id": "hippocrates", "name": "Hippocrates", "dates": "c. 460-370 BCE", "century": -5, "era": "Classical",
             "tradition": "greek", "language": "Greek",
             "bio": "Physician of the island of Cos, under whose name some sixty Greek medical writings of the fifth and fourth centuries BCE were collected, among them the Oath."},
        ],
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    go = sum(len(s["original_text"]) for s in sections)
    en = sum(len(s["text"]) for s in sections)
    print(f"wrote {tid}: {len(sections)} sections, 1 page image {Image.open(scan).size}, Greek {go} chars, English {en} chars")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="re-download the page image")
    args = ap.parse_args()
    build(args.force)


if __name__ == "__main__":
    main()
