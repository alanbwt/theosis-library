#!/usr/bin/env python3
"""
import_odes_of_solomon.py -- The Odes of Solomon (Odes 3-42) on the pages of the Syriac manuscript
discovered by J. Rendel Harris in 1909, Manchester, John Rylands Library, Syriac MS 9 (codex H).

Chain of evidence
-----------------
1. SCAN      The Rylands manuscript itself is not digitised (Manchester Digital Collections lists it
             among Syriac manuscripts not yet online). J. R. Harris and A. Mingana, The Odes and Psalms
             of Solomon I (Manchester 1916) reproduce every page of it in photographic facsimile
             (archive.org odespsalmsofsolo01harruoft, leaves 68-129 for the Odes; public domain). Each
             plate carries a printed caption giving its ode and verse range, and the manuscript's folio
             number written in pencil (1a, 1b, 2a ... 31b). Rule 5: photographic facsimile plates of the
             object count as photographs of the original.
2. MAPPING   Documented: the plate captions (table PLATES; Harris and Mingana's verse numbers). Read on
             the images (2026-11-12): the folio numbers on the plates, and the opening words of seven Odes
             (SPOT_CHECKS). Odes 7, 14, 39 and 42 open at the foot of a page, after a faded rubric, and run
             on to the next page; Odes 23, 29 and 38 open on the first line of a page (corrected after QC
             wave 2, 2026-11-12). An Ode section links to every plate whose caption range includes it, so
             the page where an Ode opens and the pages after it are all linked.
3. SYRIAC    Digital Syriac Corpus (syriaccorpus.org, TEI files 146-185), the text of J. H. Charlesworth,
             The Odes of Solomon: The Syriac Texts (1973); "The Syriac base text is in the public domain.
             The TEI XML edition is copyrighted by James E. Walters and is released under CC BY 4.0." The
             corpus marks these files as uncorrected transcriptions. The text is shown as given, with its
             vowel signs and its parentheses. Harris's own printed Syriac (1911) was read by OCR and
             aligned with it as a check (81% of words identical letter for letter; the rest are mostly OCR
             errors), but Harris's printed text could not be proofread to the standard required, so it is
             not used.
4. ENGLISH   J. Rendel Harris, The Odes and Psalms of Solomon (2nd ed., Cambridge 1911), pp. 89-136,
             archive.org odespsalmsofsolo00harruoft (public domain). Transcribed by OCR of the page images
             and proofread (data/sources/odes-of-solomon/harris1911-english.json; method in
             docs/collections/odes-of-solomon.md; the transcription itself is harris1911-english.txt). Harris numbers the verses differently from
             Charlesworth in places; each text keeps its own numbering.

Usage: python3 scripts/import_odes_of_solomon.py [--force]
"""
import argparse
import io
import json
import os
import re
import time
import urllib.request
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEY = "odes-of-solomon"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
CACHE = Path(os.environ.get("THEOSIS_CACHE", Path.home() / ".cache")) / f"theosis-{KEY}"
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (non-commercial research)"

HM_ID = "odespsalmsofsolo01harruoft"
HM_URL = f"https://archive.org/details/{HM_ID}"
HM_PAGE = "https://archive.org/download/" + HM_ID + "/page/n{n}_w2400.jpg"
H11_URL = "https://archive.org/details/odespsalmsofsolo00harruoft"
DSC_URL = "https://syriaccorpus.org/{n}"
DSC_GIT = "https://github.com/srophe/syriac-corpus/tree/master/data/tei"
MDC = "https://www.digitalcollections.manchester.ac.uk/collections/syriac/1"

# leaf of Harris-Mingana 1916 vol. I -> caption (ode, verse) range, as printed under each plate
PLATES = {
    129: "iii.1-iii.11", 128: "iii.11-iv.9", 127: "iv.9-v.5", 126: "v.5-vi.1", 125: "vi.1-vi.9", 124: "vi.9-vii.1",
    123: "vii.1-vii.9", 122: "vii.9-vii.16", 121: "vii.16-vii.23", 120: "vii.23-viii.6", 119: "viii.6-viii.16",
    118: "viii.16-viii.23", 117: "viii.23-ix.7", 116: "ix.7-x.3", 115: "x.4-xi.4", 114: "xi.4-xi.13", 113: "xi.13-xi.21",
    112: "xi.21-xii.4", 111: "xii.4-xii.11", 110: "xii.11-xiv.1", 109: "xiv.1-xiv.10", 108: "xiv.10-xv.9",
    107: "xv.9-xvi.5", 106: "xvi.5-xvi.16", 105: "xvi.16-xvii.6", 104: "xvii.6-xvii.13", 103: "xvii.13-xviii.6",
    102: "xviii.7-xviii.14", 101: "xviii.14-xix.7", 100: "xix.7-xx.5", 99: "xx.5-xxi.3", 98: "xxi.4-xxii.5",
    97: "xxii.5-xxii.fin", 96: "xxiii.1-xxiii.9", 95: "xxiii.9-xxiii.17", 94: "xxiii.17-xxiv.4", 93: "xxiv.4-xxiv.11",
    92: "xxiv.12-xxv.7", 91: "xxv.7-xxvi.3", 90: "xxvi.4-xxvi.12", 89: "xxvi.12-xxviii.3", 88: "xxviii.3-xxviii.13",
    87: "xxviii.13-xxviii.fin", 86: "xxix.1-xxix.10", 85: "xxix.10-xxx.6", 84: "xxx.6-xxxi.6", 83: "xxxi.6-xxxii.2",
    82: "xxxii.2-xxxiii.8", 81: "xxxiii.8-xxxiv.2", 80: "xxxiv.2-xxxv.4", 79: "xxxv.4-xxxvi.2", 78: "xxxvi.2-xxxvii.fin",
    77: "xxxviii.1-xxxviii.8", 76: "xxxviii.8-xxxviii.15", 75: "xxxviii.15-xxxix.1", 74: "xxxix.1-xxxix.11",
    73: "xxxix.11-xl.5", 72: "xl.5-xli.8", 71: "xli.8-xlii.1", 70: "xlii.1-xlii.10", 69: "xlii.10-xlii.18",
    68: "xlii.18-xlii.fin",
}
# Ode openings read on the images (2026-11-12; re-read after QC wave 2): ode -> (leaf where the Ode opens,
# where on that page, opening words, what precedes them, what the next page carries). Odes 7, 14, 39 and 42
# open at the foot of the page whose caption ends with verse 1 of the Ode, not at the top of the next one.
SPOT_CHECKS = {
    7: (124, "on the last line of", "ܐܝܟ ܪܗܛܗ ܕܚܡܬܐ", "after the faded rubric that closes Ode 6",
        "fol. 4a goes on with the rest of verse 1"),
    14: (110, "on the second-to-last line of", "ܐܝܟ ܥܝ̈ܢܘܗܝ", "after a faded rubric",
         "the last line goes on ‹ܕܒܪܐ ܥܠ ܐܒܘܗܝ ܗܟܢܐ ܥܝ̈ܢܝ›, and fol. 11a begins ‹ܡܪܝܐ ܒܟܠܙܒܢ ܠܘܬܟ ܐܝܬܝܗܝܢ›, the end of verse 1"),
    23: (96, "on the first line of", "ܚܕܘܬܐ ܕܩܕܝ̈ܫܐ ܗܝ ܘܡܢܘ ܢܠܒܫܝܗ", "", ""),
    29: (86, "on the first line of", "ܡܪܝܐ ܗܘ ܣܒܪܝ ܠܐ ܐܒܗܬ ܒܗ", "", ""),
    38: (77, "on the first line of", "ܣܠܩܬ ܠܢܘܗܪܐ ܕܫܪܪܐ ܐܝܟ", "", ""),
    39: (75, "on the second-to-last line of", "ܢܗܪ̈ܘܬܐ ܥܫܝ̈ܢܐ ܚܝܠܗ ܕܡܪܝܐ", "after the faded rubric that closes Ode 38",
         "fol. 28b goes on with the Ode"),
    42: (71, "on the last line of", "ܦܫܛܬ ܐܝܕ̈ܝ ܘܐܬܩܪܒܬ", "after a faded rubric",
         "fol. 30b begins ‹ܠܘܬ ܡܪܝ. ܡܛܠ ܕܡܬܚܐ ܕܐܝܕ̈ܝ›"),
}
ROMAN = {"i": 1, "v": 5, "x": 10, "l": 50}


def roman(s):
    total, prev = 0, 0
    for ch in reversed(s):
        v = ROMAN[ch]
        total = total - v if v < prev else total + v
        prev = max(prev, v)
    return total


def plate_range(leaf):
    a, b = PLATES[leaf].split("-")
    oa, va = a.split("."); ob, vb = b.split(".")
    return roman(oa), va, roman(ob), vb


def folio(leaf):
    p = 129 - leaf
    return f"{p // 2 + 1}{'a' if p % 2 == 0 else 'b'}"


def fetch(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=240) as r:
                return r.read()
        except Exception:  # noqa: BLE001
            if k == tries - 1:
                raise
            time.sleep(5 * (k + 1))


def plate_scan(leaf, force=False):
    dest = SCAN_DIR / f"rylands-syr-9-f{folio(leaf)}.jpg"
    if force or not (dest.exists() and dest.stat().st_size > 10_000):
        CACHE.mkdir(parents=True, exist_ok=True)
        p = CACHE / f"hm1_{leaf}.jpg"
        if not (p.exists() and p.stat().st_size > 50_000):
            data = fetch(HM_PAGE.format(n=leaf))
            Image.open(io.BytesIO(data)).verify()
            p.write_bytes(data)
        im = Image.open(p).convert("RGB")
        im = im.crop((300, 330, min(im.width, 2060), min(im.height, 2830)))   # the plate, without the printed caption
        im.save(dest, "JPEG", quality=85, optimize=True)
    return f"{KEY}/{dest.name}"


def syriac(ode):
    t = (SRC / f"dsc{143 + ode}.xml").read_text(encoding="utf-8")
    body = re.search(r"<body.*?</body>", t, re.S).group()
    verses = []
    for lg in re.finditer(r'<lg[^>]*n="([^"]+)"[^>]*>(.*?)</lg>', body, re.S):
        lines = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", l)).strip() for l in re.findall(r"<l[^>]*>(.*?)</l>", lg.group(2), re.S)]
        txt = " ".join(l for l in lines if l)
        if not re.search(r"[ܐ-ܯ]", txt):
            assert txt.strip() in ("...", "…"), (ode, lg.group(1), txt)
            txt = '<span class="lacuna">...</span>'     # the corpus marks a verse with no Syriac text
        verses.append((lg.group(1), txt))
    assert verses and sum(1 for _, v in verses if "lacuna" not in v) >= len(verses) - 1, ode
    return verses


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    PUB.mkdir(parents=True, exist_ok=True)
    eng = json.loads((SRC / "harris1911-english.json").read_text(encoding="utf-8"))
    sections, scan_paths = [], []
    for ode in range(3, 43):
        leaves = [lf for lf in sorted(PLATES, reverse=True) if plate_range(lf)[0] <= ode <= plate_range(lf)[2]]
        assert leaves, ode
        files = [plate_scan(lf, args.force) for lf in leaves]
        for f in files:
            if f not in scan_paths:
                scan_paths.append(f)
        syr = syriac(ode)
        en = eng[str(ode)]["verses"]
        notes = [f"fol. {folio(lf)} (plate captioned ‘Odes of Solomon, {PLATES[lf].replace('-', ' to ').replace('.fin', ' end')}’)" for lf in leaves]
        chk = ""
        if ode in SPOT_CHECKS:
            lf, where, words, before, after = SPOT_CHECKS[ode]
            assert any(f"rylands-syr-9-f{folio(lf)}.jpg" in f for f in files), (ode, lf)
            chk = (f" Checked on the image: the Ode opens {where} fol. {folio(lf)}"
                   + (f", {before}," if before else "") + f" with ‹{words}›" + (f"; {after}" if after else "") + ".")
        extra = ""
        if ode == 3:
            extra = (" The beginning of this Ode is lost with the first leaves of the manuscript, which starts with the words ‘I put on’; "
                     "the two Syriac words in square brackets before them are the editor's restoration and are not on the page.")
        sections.append({
            "section": str(ode),
            "original_ref": f"Ode {ode}; Rylands Syr. 9 fol. " + ", ".join(folio(lf) for lf in leaves),
            "original_text": "<p>" + " ".join(f"<sup>{n}</sup>{t}" for n, t in syr) + "</p>",
            "text": "<p>" + " ".join((f"<sup>{n}</sup>{t}" if n != "0" else t) for n, t in en) + "</p>",
            "scan_pages": files,
            "scan_note": ("Mapping from the plate captions in Harris and Mingana's photographic facsimile of the manuscript (1916): " + "; ".join(notes)
                          + ". The plates follow the manuscript's folio numbers, which are written on them." + chk + extra
                          + " The Syriac shown is Charlesworth's edited text (1973) from the Digital Syriac Corpus, with his vowel signs and verse numbers; "
                          "the manuscript is unvocalised and its wording differs in small details. The English is Harris's translation (1911), which numbers the verses in its own way."),
        })
    tid = f"{PREFIX}odes-3-42"
    intro = (
        "<p>The Odes of Solomon are 42 short hymns of the early Christian church, probably written in Syria in the late first or early second century; "
        "whether Syriac or Greek was their first language is debated. They speak in the voice of the singer, and at times of Christ, about rest in the Lord, "
        "living water, the virgin birth, the cross and the descent to the dead. The collection was lost until J. Rendel Harris found it in 1909 in a Syriac "
        "manuscript in his own library.</p>"
        "<p><strong>The manuscript.</strong> Harris's manuscript, now Manchester, John Rylands Library, Syriac MS 9 (15th-16th century, paper), lost its "
        "first leaves, so it begins in the middle of Ode 3. Ode 1 is known only in Coptic (in the Pistis Sophia) and Ode 2 is lost, so they are not included. "
        "The manuscript is not digitised; its pages are shown from the photographic facsimile published by Harris and Mingana in 1916, which reproduces "
        "every page. A second manuscript, British Library Add. 14538 (10th century), begins in Ode 17 (at verse 7) and runs to the end of Ode 42; it is not shown here. "
        "Each section is one Ode, linked to the page or pages that carry it, following the facsimile's captions. Several Odes begin at the foot of a page, "
        "so that page is linked together with the pages after it.</p>"
        "<p><strong>Texts.</strong> The Syriac is James H. Charlesworth's edition (1973) as published in the Digital Syriac Corpus, with his vowel signs. "
        "The English is Harris's translation of 1911. The Syriac and the English number the verses differently in some Odes.</p>")
    entry = {
        "id": tid, "slug": tid,
        "title": "The Odes of Solomon, Odes 3-42 (Rylands Syriac MS 9)",
        "language": "Syriac (Charlesworth 1973, Digital Syriac Corpus) / English (Harris 1911)",
        "source": "Rylands Syriac MS 9 in the Harris-Mingana photographic facsimile (1916) + Charlesworth's Syriac (Digital Syriac Corpus, CC BY 4.0) + Harris 1911 English (public domain)",
        "description": "The early Christian Odes of Solomon, Ode by Ode on the pages of the Syriac manuscript in which Rendel Harris discovered them in 1909.",
        "introduction": intro,
        "translator_notes": [
            "Syriac: Digital Syriac Corpus, Odes of Solomon (files 146-185), the text of J. H. Charlesworth, The Odes of Solomon: The Syriac Texts (Oxford 1973); "
            "TEI encoding by James E. Walters, CC BY 4.0. The corpus marks these files as uncorrected transcriptions. Vowel signs, punctuation and parentheses are given as in the corpus.",
            "Check of the Syriac: Harris's printed Syriac text (1911) was read by OCR and aligned with the corpus text; 81% of the words agree letter for letter, and the remaining "
            "differences are mostly OCR errors, so no word of the corpus text was changed.",
            "English: J. Rendel Harris, The Odes and Psalms of Solomon (2nd edition, Cambridge 1911), the translation on pp. 89-136 without Harris's notes; "
            "transcribed from the page images (archive.org odespsalmsofsolo00harruoft) by two OCR readings checked against each other and against the page images. "
            "Harris's footnote markers are not reproduced.",
        ],
        "translation": sections,
        "verification": {
            "scan_source": f"J. R. Harris and A. Mingana, The Odes and Psalms of Solomon I (Manchester 1916), photographic facsimile plates, {HM_URL} (leaves 68-129)",
            "scan_license": "public domain (published 1916); photographs of Manchester, John Rylands Library, Syriac MS 9, credit the John Rylands Library",
            "scan_manuscript": "Manchester, John Rylands Library, Syriac MS 9, paper, 15th-16th century; Odes of Solomon 3-42 on fol. 1a-31b, followed by the Psalms of Solomon",
            "scan_mapping": "Plate captions of the 1916 facsimile (table PLATES in scripts/import_odes_of_solomon.py); folio numbers and Ode openings checked on the images (SPOT_CHECKS)",
            "scan_mapping_urls": [HM_URL, MDC],
            "scan_local_paths": scan_paths,
            "original_text_source": f"Digital Syriac Corpus, Odes of Solomon, {DSC_URL.format(n='146')} to {DSC_URL.format(n='185')} ({DSC_GIT}); text of J. H. Charlesworth (1973)",
            "original_text_license": "Syriac base text public domain (stated by the Digital Syriac Corpus); TEI XML edition by James E. Walters, CC BY 4.0",
            "translation_source": f"J. Rendel Harris, The Odes and Psalms of Solomon, 2nd ed. (Cambridge 1911), {H11_URL}",
            "translation_license": "public domain (published 1911; Harris died 1941)",
            "translator": "J. Rendel Harris (1911)",
            "verified_date": TODAY,
        },
    }
    (PUB / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
    row = {
        "id": tid, "slug": tid, "order": 1, "title": entry["title"], "author_id": "odes-of-solomon-author", "language": "Syriac",
        "era": "Apostolic", "tradition": "christian", "category": "sacred-text",
        "date_approx": "late 1st or early 2nd c. AD (composition); 15th-16th c. (manuscript)", "century": 2,
        "source": entry["source"], "description": entry["description"],
        "themes": ["odes-of-solomon", "early-church", "hymns", "syriac", "harris", "verified"],
        "is_first_translation": False, "status": "published",
        "scans": {"pages": [{"file": p, "caption": "Rylands Syriac MS 9 fol. " + p.split("-f")[-1][:-4]} for p in scan_paths]},
    }
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX,
            "label": "Odes of Solomon",
            "group": "Early Christian",
            "date_sort": 100,
            "author_name": "Anonymous early Christian hymn writer (c. 100 AD); Rylands Syriac MS 9",
            "source_url": HM_URL,
            "critical_edition": "J. H. Charlesworth, The Odes of Solomon: The Syriac Texts (1973), via the Digital Syriac Corpus",
            "translator_name": "J. Rendel Harris (1911)",
            "original_lang_label": "Syriac · Charlesworth 1973",
            "original_lang_code": "syc",
            "edition_label": "",
            "search_terms": "odes of solomon syriac hymns rendel harris rylands psalms early christian",
            "description": "The Odes of Solomon (Odes 3-42), early Christian hymns preserved in Syriac, Ode by Ode on the pages of the manuscript Rendel Harris discovered in 1909.",
        },
        "texts": [row],
        "authors": [{
            "id": "odes-of-solomon-author", "name": "Author of the Odes of Solomon", "dates": "late 1st or early 2nd century AD", "century": 2,
            "era": "Apostolic", "tradition": "christian", "language": "Syriac",
            "bio": "Unknown early Christian poet, probably in Syria, whose 42 hymns were later attributed to Solomon.",
        }],
    }
    COLL.parent.mkdir(parents=True, exist_ok=True)
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {tid}: {len(sections)} sections, {len(scan_paths)} images")


if __name__ == "__main__":
    main()
