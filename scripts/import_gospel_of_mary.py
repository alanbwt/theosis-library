#!/usr/bin/env python3
"""
import_gospel_of_mary.py: the Gospel of Mary in the Berlin Codex (Papyrus Berolinensis 8502,
Berlin, Agyptisches Museum und Papyrussammlung; tractate BG 1), codex pages 17-19.

Collection key: gospel-of-mary.  One entry, three sections (codex pages 17, 18 and 19: the end of
Mary's vision, the dispute of Andrew, Peter, Mary and Levi, and the closing title).  The other
surviving pages of the work (7-10 and 15-16) and the Greek fragments are not included; see the
report docs/collections/gospel-of-mary.md.

Chain of evidence
-----------------
1. SCAN     Staatliche Museen zu Berlin, Agyptisches Museum und Papyrussammlung, scans by Sandra
            Steiss (SMB-digital objects https://id.smb.museum/object/1388776 and /3555461), as
            uploaded to Wikimedia Commons under CC BY-SA 4.0: "Papyrus Berlin 8502-130-17.jpg"
            (a sheet with pages 130 and 17; page 17 is the right half), "Papyrus Berlin
            8502-18-129.jpg" (pages 18 and 129; page 18 is the left half) and "Papyrus Berlin 8502
            (page 19).tif" (a 3840 px wide JPEG rendering from Commons).  Each page is cropped out
            and reduced to at most 2600 px.  BerlPap (berlpap.smb.museum/17878) and SMB-digital
            offer no photographs of pages 7-10 and 15-16.
2. COPTIC   Marcion 1.8 (Milan Konvicka), text package "CodexAkhmim.msql" (book 820, "Gospel of
            Mary"), from the Marcion project on SourceForge (project licence GNU GPL v2; the printed
            edition behind the text is not named).  Converted to Unicode with decode_marcion() from
            import_gospel_of_philip.py.  Two codes are not reproduced: "{2#262}2" before 17.10
            (meaning not stated by the source; see PAGE_CHECKS) and the contents of the gap at the
            start of 19.1, which the source gives in an unreadable symbol coding; the gap is shown
            as an empty pair of brackets.
3. MAPPING  Codex page and line numbers come from the Marcion records.  The first and last line
            of each page were read on the photograph (PAGE_CHECKS; stated in each scan_note).
4. ENGLISH  Mark M. Mattison, The Gospel of Mary (gospels.net/mary), "committed to the public
            domain and may be freely copied and used, changed or unchanged, for any purpose",
            translated from the Coptic of the Berlin Codex; split at Mattison's bold page numbers.

Usage:
    python3 scripts/import_gospel_of_mary.py            # build
    python3 scripts/import_gospel_of_mary.py --force    # re-download sources and scans
"""

import argparse
import io
import json
from collections import OrderedDict
from datetime import date

from PIL import Image

from import_gospel_of_philip import (MARCION_AKHMIM_URL, MARCION_PROJECT, MATTISON_LICENSE, PUB, ROOT, cached,
                                     decode_marcion, fetch, lines_html, load_marcion, mattison_notes,
                                     mattison_pages)

KEY = "gospel-of-mary"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
MATTISON_URL = "https://www.gospels.net/mary"
MARCION_LICENSE = ("Distributed in the Marcion project on SourceForge, whose stated licence is GNU GPL v2 "
                   "(Milan Konvicka, 2009-2016). Marcion does not name the printed edition from which its "
                   "Coptic text was keyed, so the licence status of the underlying edition is not stated.")

COMMONS = "https://commons.wikimedia.org/wiki/File:"
# page -> (Commons file, download URL, crop box as fractions (x0, y0, x1, y1), SMB object)
SCANS = {
    17: ("Papyrus_Berlin_8502-130-17.jpg",
         "https://upload.wikimedia.org/wikipedia/commons/f/fc/Papyrus_Berlin_8502-130-17.jpg",
         (0.47, 0.0, 1.0, 0.93), "https://id.smb.museum/object/1388776"),
    18: ("Papyrus_Berlin_8502-18-129.jpg",
         "https://upload.wikimedia.org/wikipedia/commons/5/5b/Papyrus_Berlin_8502-18-129.jpg",
         (0.0, 0.0, 0.54, 0.93), "https://id.smb.museum/object/1388776"),
    19: ("Papyrus_Berlin_8502_(page_19).tif",
         "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a0/Papyrus_Berlin_8502_%28page_19%29.tif/"
         "lossy-page1-3840px-Papyrus_Berlin_8502_%28page_19%29.tif.jpg",
         # QC wave 2 (2026-11-12): the earlier box started at x 0.62 and cut off page 19's own left fragment
         # (the first word of 19.2 and the first letter of 19.5); the box now holds the whole sheet.
         (0.43, 0.08, 0.95, 0.92), "https://id.smb.museum/object/3555461"),
}
PAGES = [17, 18, 19]
SCAN_LICENSE = ("CC BY-SA 4.0 (Wikimedia Commons). Credit: Staatliche Museen zu Berlin, Agyptisches Museum und "
                "Papyrussammlung, photo/scan Sandra Steiss (SMB-digital). Cropped to the single page.")
SOURCE_FIXES = {(17, 10): ("{2#262}2", ""), (19, 1): ("[ &`8+-$  ]", "[ ]")}
EXTRA = {"=": "̂", "%": ""}

# Visual check of every page photograph (2026-11-12).
# page -> (first line, last line, first line as read, last line as read, remark)
PAGE_CHECKS = {
    17: (1, 22, "'ⲃⲟⲗ ϩⲛ̄ⲛ ⲟⲩⲕⲟⲥⲙⲟⲥ ... ϩⲛ ⲟⲩ', below the page number ⲓⲍ (17)",
         "'ⲛⲥⲱⲥ ⲛ̄ⲧ.ϥⲥⲟⲧⲡⲥ ⲛϩⲟⲩⲟ ⲉⲣⲟⲛ' (without the ⲁ the editor adds)",
         "line 10, 'ⲁϥⲟⲩⲱϣⲃ̄ ⲇⲉ ⲛ̄ϭⲓ ⲁⲛⲇⲣⲉⲁⲥ', begins a new paragraph: a long horizontal stroke runs below line 9 "
         "into the left margin (a paragraph mark), at the place where the source has a code it does not explain"),
    18: (1, 21, "'ⲧⲟⲧⲉ ... ⲣⲓⲙⲉ ⲡⲉϫⲁⲥ ⲙ̄', below the page number ⲓⲏ (18)",
         "'ⲣⲁ ⲡⲉⲛⲧⲁⲡⲥ︤ⲱ︦ⲣ︥ ϫⲟⲟϥ ...' (faint), below line 20 'ⲛⲕⲉϩⲟⲣⲟⲥ ⲟⲩⲇⲉ ⲕⲉⲛⲟⲙⲟⲥ ⲡⲁ'",
         "the lower lines are faded"),
    19: (1, 5, "'...ⲁⲓ̈ ⲁⲩⲱ ⲁⲩⲣ̄ⲁⲣⲭⲉⲓ ⲛ̄'", "'...ⲣⲓϩⲁⲙⲙ', the last of three short centred title lines (ⲡⲉⲩⲁⲅⲅⲉⲗⲓⲟⲛ, ⲕⲁⲧⲁ, ⲙⲁⲣⲓϩⲁⲙⲙ)",
         "the page is broken into a left and a right fragment: on line 2 'ⲃⲱⲕ' stands on the left fragment and "
         "'...ⲁⲙⲟ ⲛ̄ⲥⲉⲧⲁϣⲉⲟⲉⲓϣ' on the right one; the first letter of 'ⲙⲁⲣⲓϩⲁⲙⲙ' (line 5) is at the right edge of "
         "the left fragment, and a sign with a stroke above it stands in the left margin beside the title; the "
         "Apocryphon of John begins below the title; at the far left of the photograph is a narrow strip with no "
         "writing on it"),
}


def scan_rel(page):
    return f"{KEY}/bg8502-p{page}.jpg"


def get_scan(pg, force=False):
    path = SCAN_DIR / f"bg8502-p{pg}.jpg"
    if path.exists() and not force:
        return path
    name, url, (x0, y0, x1, y1), _ = SCANS[pg]
    im = Image.open(io.BytesIO(fetch(url))).convert("RGB")
    w, h = im.size
    im = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
    scale = min(1.0, 2600 / max(im.size))
    if scale < 1:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    im.save(path, quality=85)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    SRC.mkdir(parents=True, exist_ok=True)
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    marc = cached(SRC, "CodexAkhmim.msql.bz2", MARCION_AKHMIM_URL, args.force)
    mat = cached(SRC, "mattison_gospels_net_mary.html", MATTISON_URL, args.force)
    by_page = OrderedDict()
    for pg, ln, x in sorted(load_marcion(marc, 820)):
        if pg not in PAGES:
            continue
        if (pg, ln) in SOURCE_FIXES:
            a, b = SOURCE_FIXES[(pg, ln)]
            assert a in x, (pg, ln, x)
            x = x.replace(a, b)
        by_page.setdefault(pg, []).append((pg, ln, decode_marcion(x, EXTRA)))
    assert list(by_page) == PAGES
    for pg, lines in by_page.items():
        assert [ln for _, ln, _ in lines] == list(range(1, len(lines) + 1)), pg
    eng = mattison_pages(mat, "An Eternal Perspective")
    assert all(p in eng for p in PAGES), list(eng)
    notes = mattison_notes(mat)
    for pg in PAGES:
        get_scan(pg, args.force)
    if not PAGE_CHECKS:
        print("PAGE_CHECKS empty: scans fetched, nothing written")
        return
    build(by_page, eng, notes)


SIGN_NOTES = [
    "Coptic: Marcion 1.8 (Milan Konvicka), Berlin Codex text package, converted here from its ASCII font coding to "
    "Unicode Coptic letter for letter. Marcion does not name the printed edition behind its text. The small numbers "
    "are codex page and line (for example 18.6) as given in the source.",
    "Signs in the Coptic: a stroke over a letter is the scribe's supralinear stroke; a line over a group of letters "
    "marks an abbreviated holy name (ⲥ︤ⲱ︦ⲣ︥, Saviour); a dot under a letter marks an uncertain reading; square brackets "
    "mark letters lost in a gap (restored by the editor, or dots for the number of lost letters); angle brackets mark "
    "a letter added by the editor; \\ / letters written above the line by the scribe. A hyphen at the end of a line "
    "marks a word that runs on to the next line (the transcription's convention).",
    "Two codes of the source are not reproduced: one before the first word of 17.10 (its meaning is not stated; on "
    "the photograph a paragraph stroke runs into the margin there), and "
    "the editor's restoration in the gap at the start of 19.1, which the source gives in a symbol coding that cannot "
    "be read; the gap is shown as [ ]. Mattison restores it as '[Levi said these things]'.",
    "English: Mark M. Mattison, The Gospel of Mary (public domain), split at Mattison's own page numbers. Mattison's "
    "symbols: [ ] gap in the text, / \\ editorial correction of a scribal error, ( ) editorial insertion. The headings "
    "in italics are his.",
]


def build(by_page, eng, notes):
    secs = []
    for pg in PAGES:
        lines = by_page[pg]
        first, last, w_first, w_last, remark = PAGE_CHECKS[pg]
        assert (first, last) == (lines[0][1], lines[-1][1]), (pg, lines[0][1], lines[-1][1])
        name, _, _, smb = SCANS[pg]
        note = (f"Page {pg}, lines {first}-{last} (Berlin, P. 8502, page {pg}; SMB scan via Wikimedia Commons, "
                f"{COMMONS}{name}, cropped to page {pg}). Checked on the photograph: line {first} begins {w_first}; "
                f"line {last} reads {w_last}{'; ' + remark if remark else ''}. Page and line numbers from the Marcion "
                f"transcription; English from Mattison's text between his page marks {pg} and "
                f"{pg + 1 if pg < 19 else 'the end'}.")
        secs.append({
            "section": str(pg),
            "original_ref": f"BG 8502 {pg}.{first}-{last}",
            "original_text": lines_html(lines),
            "text": "".join(eng[pg]),
            "scan_pages": [scan_rel(pg)],
            "scan_note": note,
        })
    slug = f"{PREFIX}pages-17-19"
    title = "Gospel of Mary, pages 17-19 (Berlin Codex, Papyrus Berolinensis 8502)"
    checks = "; ".join(f"{pg}: {PAGE_CHECKS[pg][2]} ... {PAGE_CHECKS[pg][3]}" for pg in PAGES)
    intro = (
        "<p>The Gospel of Mary is a 2nd-century Christian dialogue in which the Saviour teaches the disciples about "
        "matter and sin, and Mary (Mary Magdalene) then tells them of a vision of the soul rising past the powers that "
        "try to hold it. It was written in Greek; the fullest copy is the Coptic translation at the start of the Berlin "
        "Codex (Papyrus Berolinensis 8502), a papyrus book of the 4th or 5th century bought in Cairo in 1896 and now in "
        "the Agyptisches Museum und Papyrussammlung, Berlin. Pages 1-6 and 11-14 of the codex are lost; the work "
        "survives on pages 7-10 and 15-19, and two Greek fragments (P. Oxy. 3525 and P. Rylands 463) preserve parts "
        "of it.</p>"
        "<p>This entry covers pages 17-19, the only pages of the work with photographs published online by the "
        "museum: the end of Mary's account, Andrew's and Peter's objections, Mary's reply, Levi's defence of her, and "
        "the closing title 'The Gospel according to Mary' (19.3-5). One section per page; the Coptic is given line by "
        "line with page and line numbers, and the English is Mark M. Mattison's public domain translation divided at "
        "the page numbers he prints. Pages 7-10 and 15-16 and the Greek fragments are not shown here.</p>"
        "<p>Photographs: Staatliche Museen zu Berlin, Agyptisches Museum und Papyrussammlung (scans by Sandra "
        "Steiss), CC BY-SA 4.0, via Wikimedia Commons. Coptic: Marcion (Milan Konvicka), which does not name the "
        f"printed edition behind its transcription. First and last line read on each photograph: {checks}.</p>"
    )
    pg_notes = [n for n in notes if any(str(p) in n.split(":")[0] for p in PAGES)]
    entry = {
        "id": slug, "slug": slug, "title": title,
        "language": "Coptic (Sahidic) / English",
        "source": ("Berlin Codex page photographs (Staatliche Museen zu Berlin, CC BY-SA 4.0, via Wikimedia Commons) + "
                   "Coptic transcription from Marcion (Milan Konvicka) + English by Mark M. Mattison (public domain)"),
        "description": ("The end of the Gospel of Mary (Berlin Codex pages 17-19): Mary's vision, the disciples' "
                        "dispute and Levi's defence of Mary, in Coptic line by line with the page photographs and a "
                        "public domain English translation."),
        "introduction": intro,
        "translator_notes": SIGN_NOTES + [f"Mattison's note, {n}" for n in pg_notes],
        "translation": secs,
        "verification": {
            "scan_source": "Staatliche Museen zu Berlin, SMB-digital (" + ", ".join(sorted({s[3] for s in SCANS.values()}))
                           + "), files on Wikimedia Commons: " + "; ".join(f"page {p}: {COMMONS}{SCANS[p][0]}" for p in PAGES),
            "scan_license": SCAN_LICENSE,
            "scan_manuscript": ("Berlin, Agyptisches Museum und Papyrussammlung, P. 8502 (Berlin Codex, Akhmim Codex), "
                                "papyrus codex, 4th-5th century, bought in Cairo by Carl Schmidt in 1896; Gospel of Mary = "
                                "BG 1, pages 7-10 and 15-19; this entry: pages 17-19"),
            "scan_mapping": ("Codex page and line numbers from the Marcion transcription, one record per codex line; each "
                             "photograph identified by the page numbers in the museum's file names and by reading it; the "
                             "first and last line of each page read on the photograph (recorded in each scan_note)."),
            "scan_mapping_urls": [MARCION_PROJECT, "https://berlpap.smb.museum/17878/"] + [COMMONS + SCANS[p][0] for p in PAGES],
            "scan_local_paths": [scan_rel(p) for p in PAGES],
            "original_text_source": ("Marcion 1.8 (Milan Konvicka), text package CodexAkhmim.msql, book 820 'Gospel of Mary', "
                                     f"{MARCION_AKHMIM_URL}; converted from the package's ASCII font coding to Unicode by "
                                     "scripts/import_gospel_of_philip.py (decode_marcion)"),
            "original_text_license": MARCION_LICENSE,
            "translation_source": f"Mark M. Mattison, The Gospel of Mary, {MATTISON_URL}",
            "translation_license": MATTISON_LICENSE,
            "translator": "Mark M. Mattison",
            "verified_date": TODAY,
        },
    }
    (PUB / f"{slug}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
    for f in PUB.glob(f"{PREFIX}*.json"):
        if f.stem != slug:
            f.unlink()
    row = {
        "id": slug, "slug": slug, "order": 1, "title": title,
        "author_id": "gospel-of-mary", "language": "Coptic",
        "era": "Apostolic", "tradition": "gnostic", "category": "sacred-text",
        "date_approx": "composed 2nd c. AD (Greek); Coptic copy 4th-5th c. (Berlin Codex)",
        "century": 2,
        "source": entry["source"], "description": entry["description"],
        "themes": ["gospel-of-mary", "mary-magdalene", "berlin-codex", "coptic", "gnostic", "verified"],
        "is_first_translation": False, "status": "published",
        "scans": {"pages": [{"file": scan_rel(p), "caption": f"Berlin Codex (P. 8502), page {p}"} for p in PAGES]},
    }
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX,
            "label": "Gospel of Mary (Berlin Codex)",
            "group": "Early Christian",
            "date_sort": 160,
            "author_name": "Gospel of Mary (Berlin Codex, 4th-5th c.)",
            "source_url": "https://berlpap.smb.museum/17878/",
            "critical_edition": "Coptic transcription from Marcion (Milan Konvicka; printed edition not named)",
            "translator_name": "Mark M. Mattison (public domain)",
            "original_lang_label": "Coptic · Marcion transcription",
            "original_lang_code": "cop",
            "edition_label": "",
            "search_terms": "gospel of mary magdalene berlin codex papyrus berolinensis 8502 akhmim coptic levi peter andrew",
            "description": ("The Gospel of Mary, a 2nd-century Christian dialogue in which Mary Magdalene recounts a "
                            "vision, in the Coptic of the Berlin Codex (4th-5th century): its last three pages (17-19), "
                            "each linked to the museum's photograph."),
        },
        "texts": [row],
        "authors": [{
            "id": "gospel-of-mary", "name": "Gospel of Mary", "dates": "2nd c. AD (composition)", "century": 2,
            "era": "Apostolic", "tradition": "gnostic", "language": "Coptic",
            "bio": "Anonymous 2nd-century Christian dialogue centred on Mary Magdalene; extant in Coptic (Berlin Codex) and two Greek fragments.",
        }],
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print("wrote 1 entry, 3 sections")


if __name__ == "__main__":
    main()
