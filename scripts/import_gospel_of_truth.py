#!/usr/bin/env python3
"""
import_gospel_of_truth.py: the Gospel of Truth in Nag Hammadi Codex I (the Jung Codex;
Cairo, Coptic Museum; tractate I,3, codex pages 16.31-43.24).

Collection key: gospel-of-truth.  Five entries (pages 16-21, 22-27, 28-33, 34-39, 40-43);
one section per codex page.  Each section gives the Coptic lines of that page with
page.line numbers and Mattison's English for the same page.

Chain of evidence
-----------------
1. SCAN     Claremont Colleges Digital Library, Nag Hammadi Archive (CONTENTdm/IIIF at
            ccdl.claremont.edu).  Pages 17-42: A-Series negatives; pages 16 and 43: M-Series
            negatives (September 1974, with a centimetre scale), the only Facsimile Edition
            negatives of those pages in the archive besides an N-Series view of page 16 that also
            shows a second leaf.  All were published in The Facsimile Edition of the Nag Hammadi
            Codices: Codex I (Leiden: Brill, 1977), pp. 20-47 (page per record in the CCDL "notes"
            field, saved in ccdl_item_metadata.json).  Rights statement of the holder: "Physical
            rights are retained by the institution. Copyright is retained in accordance with U. S.
            Copyright laws."  Fetched through the public IIIF image API, reduced to 2400 px high
            (A-Series trimmed of the black negative border; M-Series shown whole).
2. COPTIC   Marcion 1.8 (Milan Konvicka), text package "NagHammadi.msql" (book 103, "( codex I )
            The Gospel of Truth"), from the Marcion project on SourceForge (project licence GNU
            GPL v2; the printed edition behind the text is not named).  Converted to Unicode with
            decode_marcion() from import_gospel_of_philip.py.  The colon (:) is kept as the source
            gives it.  One slip in the source coding is corrected before decoding: at 38.3 the
            deletion brackets are coded "<3EI>3" instead of "[3EI]3".
3. MAPPING  Codex page and line numbers come from the Marcion records.  The first and last
            line of every page were read on the photograph and compared with the Marcion lines
            of the same number (PAGE_CHECKS; the words read are stated in each scan_note).
4. ENGLISH  Mark M. Mattison, The Gospel of Truth (gospels.net/truth), "committed to the public
            domain and may be freely copied and used, changed or unchanged, for any purpose".  It
            translates the Codex I text; the English is split at Mattison's bold page numbers.
            The fragments of the work in Codex XII are not included.

Usage:
    python3 scripts/import_gospel_of_truth.py            # build
    python3 scripts/import_gospel_of_truth.py --force    # re-download sources and scans
"""

import argparse
import json
import re
from collections import OrderedDict
from datetime import date
from pathlib import Path

from import_gospel_of_philip import (CCDL, CCDL_COLL, CCDL_RIGHTS, MARCION_LICENSE, MARCION_NH_URL,
                                     MARCION_PROJECT, MATTISON_LICENSE, PUB, REGION_A, ROOT, cached,
                                     ccdl_records, decode_marcion, get_ccdl_scan, lines_html, load_marcion,
                                     mattison_notes, mattison_pages)

KEY = "gospel-of-truth"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
MATTISON_URL = "https://www.gospels.net/truth"

PAGES = list(range(16, 44))
FIRST_LINE = {16: 31}
ENTRY_PAGES = [PAGES[i:i + 6] for i in range(0, len(PAGES), 6)]
EXTRA = {"=": "̂", "%": "", "%85": ""}
SOURCE_FIXES = {(38, 3): ("<3EI>3", "[3EI]3")}
# negative series per page: A-Series where the archive has one; M-Series for 16 and 43
SERIES = {pg: "A-Series" for pg in PAGES}
SERIES[16] = "M-Series"
SERIES[43] = "M-Series"

# Visual check of every page photograph (2026-11-12).
# page -> (first line, last line, first line as read, last line as read, remark)
PAGE_CHECKS = {
    16: (31, 39, "'ⲡⲉⲩⲁⲅⲅⲉⲗⲓⲟⲛ ⲛ̄ⲧⲙⲏⲉ ⲟⲩⲧⲉⲗⲏⲗ ⲡⲉ', below the decorative band that ends the Apocryphon of James",
         "'ⲉⲉⲓϥ ⲡⲉ ⲁⲡⲥⲱⲧⲉ ⲛ̄ⲛⲉⲉⲓ ⲛ̄ⲧⲁϩ...'", ""),
    17: (1, 37, "'ⲁⲧⲥⲟⲩⲱⲛ ⲡⲓⲱⲧ ⲉⲡⲓⲣ...', with a diple (>) before it", "'ⲟⲩⲁⲛϩ̄ ⲁⲃⲁⲗ ⲉⲛ ... ⲥⲟⲉⲓ ⲛ̄ⲛⲟⲩ'", ""),
    18: (1, 40, "'...ⲉⲛ ϩⲁⲧⲙ̄ ⲡⲓⲱⲧ· ϯⲃ̄ϣⲉ ⲛ'", "'ⲧⲱϥ ⲙⲛ̄ ⲛⲉϥⲙⲉⲗⲟⲥ ⲉⲛⲉⲑⲉ'", ""),
    19: (1, 38, "'ⲛ̄ⲅⲁⲣ ⲛ̄ⲧⲁⲡⲓⲁⲓⲱⲛ...'", "'ⲛⲟⲩⲥ', a short last line at the right with a filler stroke", ""),
    20: (1, 39, "'...ⲱⲧ ⲁⲩⲱ ϫⲓⲛ̄ ϩⲁⲑⲏ ⲛ̄ⲧⲕⲁ'", "'ⲙⲛ̄ ⲟⲩϫⲱⲕ ⲉϥⲱϣ ⲛ̄ⲛⲉⲧⲛ̄ϩⲏⲧ'", ""),
    21: (1, 38, "'...ⲧⲁⲣ...' (the top line is broken)", "'ⲙⲁ\\ⲛ/ⲓⲥⲱϣ ⲁϩⲣⲁⲩ ⲙⲛ̄ⲧⲉⲩ ⲙ̄', with ⲛ written above the line",
         ""),
    22: (1, 40, "'...ⲛ̄ⲛⲟⲩⲣⲉⲛ ⲙⲙⲛ̄ⲧⲉⲩ'", "'...ⲟⲩⲁⲛϩϥ̄ ⲛ̄ⲛⲓ'", ""),
    23: (1, 35, "'ⲁⲓⲱⲛ ⲁⲧⲑⲁⲏ ⲛ̄...'", "'ⲁⲃⲁⲗ ϩⲛ̄ ⲡⲧⲏⲣϥ̄ ⲉⲡⲟⲩⲧⲁϩ'", ""),
    24: (1, 38, "'...ϩⲏⲧ ⲛ̄ⲧⲟⲟⲧϥ ⲡⲉ ⲁⲩⲱ'", "'ⲃⲱⲗ ⲁⲃⲁⲗ ⲉϥϣⲁⲛⲟⲩⲱⲛϩ̄'", ""),
    25: (1, 36, "'...ⲡⲟⲩⲁⲉⲓⲛ ⲙ̄ⲡⲓⲣⲏⲧⲉ ⲁⲛ'", "'ⲧⲉⲕⲣⲓⲥⲓⲥ ⲛ̄ⲧⲁϩⲉⲓ ⲁⲃⲁⲗ'", ""),
    26: (1, 36, "'ⲙ̄ⲡⲥⲁ ⲛⲧⲡⲉ ⲉⲁⲥϯ ϩⲉⲡ ⲁⲟⲩ'", "'ⲡⲛ̄ⲁ ⲉⲧⲟⲩⲁⲁⲃ· ⲡⲉⲧⲧⲱϭⲉ ⲙ̄'",
         "the photograph has the abbreviation ⲡⲛ̄ⲁ, which the source writes out as ⲡⲛ(ⲉⲩⲙ)ⲁ"),
    27: (1, 36, "'ⲙⲁϥ ⲁϯⲧⲙⲛ̄ⲧⲙⲏⲉ ⲉϥⲧⲱϭⲉ'", "'ⲧⲟⲩϣⲱⲡⲉ· ⲁⲗⲗⲁ ⲥⲉϣⲟⲟⲡ·'", ""),
    28: (1, 33, "'ϩⲙ̄ ⲡⲉⲧⲛⲁⲟⲩⲱϣⲉ'", "'ⲥⲁⲩⲛⲉ ⲁⲡⲓⲱⲧ ⲉⲛⲧⲁϥ ⲡⲉ'", ""),
    29: (1, 37, "'ⲉⲛⲉⲩⲛⲉⲩ ⲁⲣⲁϥ ⲉⲛ ⲉⲡⲓⲇⲏ ⲛⲉ'", "'ⲡⲉ ⲟⲩⲇⲉ ⲙⲁⲩⲱⲡ ⲛ̄ⲛⲉϥ'", ""),
    30: (1, 36, "'ⲕⲉϩⲃⲏⲩⲉ· ϫⲉ ϩⲛ̄ϩⲃⲏⲩⲉ ⲉ...'", "'ⲡⲟⲩⲁⲉⲓⲛ ⲛ̄ϭⲓ ϩⲁϩ· ⲁⲩⲕⲁⲧⲟⲩ'", ""),
    31: (1, 36, "'ⲁⲣⲁϥ ϫⲉ ⲛⲉⲩⲟⲉⲓ ⲛ̄ϣⲙ̄ⲙⲟ ⲡⲉ', below the page number ⲗⲁ", "'ⲉⲛⲧⲁϩⲕⲱⲉ ⲛ̄ⲥⲱϥ· ⲙ̄ⲡⲓⲡⲥⲧⲉ'",
         "a modern sticker on the glass reads 34; the label and the Coptic page number give 31"),
    32: (1, 39, "'ⲯⲓⲥ ⲛ̄ⲉⲥⲁⲩ ⲉⲧⲉⲙ̄ⲡⲟⲩⲥⲱⲣⲙ̄'", "'ⲛ̄ϩⲏⲧ', a short last line", ""),
    33: (1, 39, "'ⲧⲁϫⲣⲟ ⲛ̄ⲧⲟⲩⲣⲓⲧⲉ ⲛ̄ⲛⲉⲉⲓ ⲛ̄'", "'ⲧⲉ ⲛⲟⲩⲧⲛ̄ ⲛⲉ ϫⲉ ⲛ̄ϣⲏⲣⲉ ⲙ̄ⲡⲓⲱ\\ⲧ/', the ⲧ written above the line", ""),
    34: (1, 37, "'ⲛ̄ⲧⲁⲩ ⲛⲉ ⲡⲉϥⲥⲧⲁⲉⲓ ϫⲉ ϩⲛ̄ⲁ'", "'ⲉⲓ ⲉⲧⲥⲁⲙⲧ· ⲁⲃⲁⲗ ϩⲁϫⲱϥ'", ""),
    35: (1, 37, "'ⲙ̄ⲡⲓⲟⲩϫⲉⲉⲓ ⲧⲉⲉⲓ ⲉⲧⲛⲛⲏⲩ·'", "'ⲛ̄ⲧⲁϥ ϥⲙⲟⲩϩ ⲙ̄ⲙⲁϥ ⲡⲉⲛⲧⲁϥ'",
         "the letters ⲉⲓ that the editor removes in line 1 are written on the papyrus"),
    36: (1, 39, "'ⲧⲉⲉⲓϥ ⲁⲃ·ⲁⲗ ϩⲓ̈ⲧⲟⲟⲧϥ̄ ⲁⲙⲁϩ'", "'ⲡⲉ ⲡⲉϥⲙⲁ ⲛⲙ̄ⲧⲁⲛ ⲡⲉⲉⲓ'", ""),
    37: (1, 38, "'ⲡⲉ ⲡⲓϫⲱⲕ ⲁⲃⲁⲗ· ϩⲛ̄ ⲡⲓⲙⲉⲩⲉ'", "'ⲁⲡⲉⲉⲓ ⲉⲑⲏⲡ· ⲡⲉⲉⲓ ⲇⲉ ⲡⲉ ⲡⲓⲱⲧ'", ""),
    38: (1, 38, "'ⲡⲉⲉⲓ ⲛ̄ⲧⲁⲧⲉϩⲟⲩⲉⲓⲧⲉ ⲉⲓ̄ ⲁ'", "'ⲛ̄ϫⲁⲉⲓⲥ ⲉⲧⲉ ⲡⲉⲉⲓ ⲡⲉ ⲡⲣⲉⲛ'",
         "line 3 has ⲛⲉⲉⲓ on the papyrus, the ⲉⲓ that the editor removes"),
    39: (1, 33, "'ⲙⲁⲙⲏⲉ ⲉⲧⲁⲣϫ̄ ϩⲙ̄ ⲡⲉϥ'", "'ϩⲱⲥ ϭⲉ ⲡⲣⲉⲛ ⲉϣⲁⲣⲟⲩϫⲓⲧϥ̄'", ""),
    40: (1, 34, "'ⲉⲛ ⲛ̄ϭⲓ ⲙ̄ⲙⲓⲥⲉ ⲛ̄ⲧⲟⲟⲧϥ̄ ⲛ̄'", "'ϩⲏⲧϥ̄', a short last line at the right with a filler stroke", ""),
    41: (1, 35, "'ⲁⲩⲱ ⲛϥϯ ⲉⲁⲩ ⲙ̄ⲡⲓⲡⲗⲏⲣⲱⲙⲁ'", "'ⲙⲟⲥ ⲥⲉⲟⲩⲁⲛϩ ⲇⲉ ⲉⲛ'", ""),
    42: (1, 41, "'ⲁⲃⲁⲗ ⲛϭⲓ ⲛⲉⲉⲓ ⲙ̄ⲡⲓⲣⲏⲧⲉ·'", "'ⲡⲉⲧⲉϣϣⲉ ⲁⲣⲁⲉⲓ ⲉⲛ ⲡⲉ'", ""),
    43: (1, 24, "'ⲉⲁϩⲓϣⲱⲡⲉ ϩⲙ̄ ⲡⲙⲁ ⲛⲙ̄ⲧⲁⲛ'", "'ϣⲟⲩ', followed by filler signs and a decorative band",
         "the Treatise on the Resurrection begins below the band"),
}


def scan_rel(page):
    return f"{KEY}/nhc1-p{page}.jpg"


def rec_for(recs, pg):
    r = [r for r in recs[str(pg)] if SERIES[pg] in r.get("source", "")]
    assert len(r) == 1, (pg, recs[str(pg)])
    return r[0]


def facs_page(rec):
    m = re.search(r"page (\d+)\.", rec.get("notes", ""))
    return m.group(1) if m else "?"


def photo_desc(pg, recs):
    r = rec_for(recs, pg)
    return (f"Codex I page {pg}, {SERIES[pg].replace('-Series', '-Series negative')}, Facsimile Edition (Codex I, 1977) "
            f"p. {facs_page(r)}, CCDL nha {r['pointer']}")


def viewer(pg, recs):
    return f"{CCDL}/digital/collection/nha/id/{rec_for(recs, pg)['pointer']}"


SIGN_NOTES = [
    "Coptic: Marcion 1.8 (Milan Konvicka), Nag Hammadi text package, converted here from its ASCII font coding to "
    "Unicode Coptic letter for letter. Marcion does not name the printed edition behind its text. The small numbers "
    "are codex page and line (for example 18.11) as given in the source.",
    "Signs in the Coptic: a stroke over a letter, or a line over two letters, is the scribe's supralinear stroke; a "
    "dot under a letter marks an uncertain reading; square brackets mark letters lost in a gap (restored by the "
    "editor, or dots for the number of lost letters); round brackets write out an abbreviation (as in ⲓⲏ(ⲥⲟⲩ)ⲥ); "
    "angle brackets mark letters added by the editor; curly brackets letters the editor removes; double square "
    "brackets letters cancelled by the scribe; \\ / letters written above the line. The colon (:) is kept as the "
    "source gives it; the source does not say what it marks, and on the photographs it does not always match a "
    "visible point (the scribe's raised points are small, and some have no colon in the source). A hyphen at the end of a line marks a word that runs on to the next line (the "
    "transcription's convention).",
    "Marcion's text also carries a paragraph code and, at the end of 20.19, one further code whose meaning it does not "
    "state; neither is reproduced. A circumflex (as in the interjection ⲱ̂ at 20.27) is the scribe's. The diple (>) "
    "the scribe writes before some paragraph openings (for example 17.1) is not in the source text and is not shown.",
    "English: Mark M. Mattison, The Gospel of Truth (public domain), split at Mattison's own page numbers. "
    "Mattison's symbols: [ ] gap in the text, ( ) editorial insertion. The headings in italics are his.",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    SRC.mkdir(parents=True, exist_ok=True)
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    marc = cached(SRC, "NagHammadi.msql.bz2", MARCION_NH_URL, args.force)
    mat = cached(SRC, "mattison_gospels_net_truth.html", MATTISON_URL, args.force)
    recs = ccdl_records(SRC, "I", PAGES, args.force)
    by_page = OrderedDict()
    for pg, ln, x in load_marcion(marc, 103):
        if (pg, ln) in SOURCE_FIXES:
            a, b = SOURCE_FIXES[(pg, ln)]
            assert a in x, (pg, ln, x)
            x = x.replace(a, b)
        by_page.setdefault(pg, []).append((pg, ln, decode_marcion(x, EXTRA)))
    assert list(by_page) == PAGES, list(by_page)
    for pg, lines in by_page.items():
        nums = [ln for _, ln, _ in lines]
        assert nums == list(range(FIRST_LINE.get(pg, 1), FIRST_LINE.get(pg, 1) + len(nums))), (pg, nums)
    eng = mattison_pages(mat, "Prologue")
    assert list(eng) == PAGES, list(eng)
    notes = mattison_notes(mat)
    for pg in PAGES:
        region = REGION_A if SERIES[pg] == "A-Series" else "full"
        get_ccdl_scan(SCAN_DIR, f"nhc1-p{pg}.jpg", rec_for(recs, pg)["pointer"], region=region, force=args.force)
    if not PAGE_CHECKS:
        print("PAGE_CHECKS empty: scans fetched, nothing written")
        for pg in PAGES:
            ls = by_page[pg]
            print(pg, ls[0][1], ls[0][2], "|", ls[-1][1], ls[-1][2])
        return
    build(by_page, eng, notes, recs)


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
                    f"{pg} and {pg + 1 if pg < 43 else 'the end'}.")
            secs.append({
                "section": str(pg),
                "original_ref": f"NHC I {pg}.{first}-{last}",
                "original_text": lines_html(lines),
                "text": "".join(eng[pg]),
                "scan_pages": [scan_rel(pg)],
                "scan_note": note,
            })
        slug = f"{PREFIX}pages-{pgs[0]}-{pgs[-1]}"
        title = f"Gospel of Truth, pages {pgs[0]}-{pgs[-1]} (Nag Hammadi Codex I)"
        checks = "; ".join(f"{pg}: {PAGE_CHECKS[pg][2]} ... {PAGE_CHECKS[pg][3]}" for pg in pgs)
        intro = (
            "<p>The Gospel of Truth is a Christian meditation on the Father, the Word and the return of all things to "
            "the one from whom they came, through knowledge that ends forgetfulness and error. Many scholars connect it "
            "with the teacher Valentinus or his circle (mid 2nd century). It was written in Greek and survives in "
            "Coptic: complete as the third tractate of Nag Hammadi Codex I (the Jung Codex), a papyrus book copied in "
            "the 4th century and found near Nag Hammadi in 1945, now in the Coptic Museum, Cairo; small fragments of "
            "another copy are in Codex XII and are not shown here. The text runs from page 16 line 31 to page 43 line "
            "24. Its title is taken from its opening words.</p>"
            f"<p>This entry covers codex pages {pgs[0]}-{pgs[-1]}, one section per page. The Coptic is given line by "
            "line with codex page and line numbers, so each line can be found on the photograph. The English is Mark "
            "M. Mattison's public domain translation, divided at the page numbers Mattison prints in it; because "
            "English word order differs from Coptic, a sentence divided between two pages is divided where the "
            "translator put the page mark.</p>"
            "<p>Photographs: negatives of the Facsimile Edition of the Nag Hammadi Codices, Nag Hammadi Archive of the "
            "Institute for Antiquity and Christianity, Claremont Colleges Digital Library. Coptic: Marcion (Milan "
            "Konvicka), which does not name the printed edition behind its transcription. First and last line read on "
            f"each photograph: {checks}.</p>"
        )
        pg_notes = [n for n in notes if any(re.search(rf"\b{p}\b", n.split(":")[0]) for p in pgs)]
        entry = {
            "id": slug, "slug": slug, "title": title,
            "language": "Coptic (Lycopolitan) / English",
            "source": ("Nag Hammadi Codex I page photographs (Claremont Colleges Digital Library, Nag Hammadi Archive) + "
                       "Coptic transcription from Marcion (Milan Konvicka) + English by Mark M. Mattison (public domain)"),
            "description": (f"Gospel of Truth, Nag Hammadi Codex I pages {pgs[0]}-{pgs[-1]}: the Coptic text line by "
                            "line, each page linked to its photograph, with a public domain English translation."),
            "introduction": intro,
            "translator_notes": SIGN_NOTES + [f"Mattison's note, {n}" for n in pg_notes],
            "translation": secs,
            "verification": {
                "scan_source": f"Claremont Colleges Digital Library, Nag Hammadi Archive ({CCDL_COLL}), IIIF image service; "
                               + "; ".join(f"page {p}: {viewer(p, recs)}" for p in pgs),
                "scan_license": CCDL_RIGHTS,
                "scan_manuscript": ("Nag Hammadi Codex I, the Jung Codex (Cairo, Coptic Museum), papyrus codex, 4th century; "
                                    f"Gospel of Truth = tractate I,3, pages 16.31-43.24; this entry: pages {pgs[0]}-{pgs[-1]}"),
                "scan_mapping": ("Codex page and line numbers from the Marcion transcription, one record per codex line. The "
                                 "first and the last line of each page were read on the photograph and matched to the "
                                 "transcription (recorded in each section's scan_note)."),
                "scan_mapping_urls": [MARCION_PROJECT] + [viewer(p, recs) for p in pgs],
                "scan_local_paths": [scan_rel(p) for p in pgs],
                "original_text_source": ("Marcion 1.8 (Milan Konvicka), text package NagHammadi.msql, book 103 '( codex I ) "
                                         f"The Gospel of Truth', {MARCION_NH_URL}; converted from the package's ASCII font "
                                         "coding to Unicode by scripts/import_gospel_of_philip.py (decode_marcion)"),
                "original_text_license": MARCION_LICENSE,
                "translation_source": f"Mark M. Mattison, The Gospel of Truth, {MATTISON_URL}",
                "translation_license": MATTISON_LICENSE,
                "translator": "Mark M. Mattison",
                "verified_date": TODAY,
            },
        }
        (PUB / f"{slug}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
        written.append(slug)
        rows.append({
            "id": slug, "slug": slug, "order": order, "title": title,
            "author_id": "gospel-of-truth", "language": "Coptic",
            "era": "Apostolic", "tradition": "gnostic", "category": "sacred-text",
            "date_approx": "composed mid 2nd c. AD (Greek); Coptic copy 4th c. (Nag Hammadi Codex I)",
            "century": 2,
            "source": entry["source"], "description": entry["description"],
            "themes": ["gospel-of-truth", "nag-hammadi", "coptic", "gnostic", "valentinian", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": scan_rel(p), "caption": f"Nag Hammadi Codex I, page {p}"} for p in pgs]},
        })
    for f in PUB.glob(f"{PREFIX}*.json"):
        if f.stem not in written:
            f.unlink()
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX,
            "label": "Gospel of Truth (Nag Hammadi Codex I)",
            "group": "Early Christian",
            "date_sort": 150,
            "author_name": "Gospel of Truth (Nag Hammadi Codex I, 4th c.)",
            "source_url": CCDL_COLL,
            "critical_edition": "Coptic transcription from Marcion (Milan Konvicka; printed edition not named)",
            "translator_name": "Mark M. Mattison (public domain)",
            "original_lang_label": "Coptic · Marcion transcription",
            "original_lang_code": "cop",
            "edition_label": "",
            "search_terms": "gospel of truth evangelium veritatis nag hammadi codex i jung codex coptic valentinus valentinian",
            "description": ("The Gospel of Truth, a 2nd-century Christian meditation on the Father and the Word, in the "
                            "complete Coptic copy of Nag Hammadi Codex I (4th century), pages 16-43, each page linked to "
                            "its photograph."),
        },
        "texts": rows,
        "authors": [{
            "id": "gospel-of-truth", "name": "Gospel of Truth", "dates": "mid 2nd c. AD (composition)", "century": 2,
            "era": "Apostolic", "tradition": "gnostic", "language": "Coptic",
            "bio": "Anonymous 2nd-century Christian meditation, often linked with Valentinus; complete only in Coptic in Nag Hammadi Codex I.",
        }],
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {len(rows)} entries, {sum(len(p) for p in ENTRY_PAGES)} sections")


if __name__ == "__main__":
    main()
