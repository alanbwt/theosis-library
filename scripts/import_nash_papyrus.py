#!/usr/bin/env python3
"""
import_nash_papyrus.py -- the Nash Papyrus (Cambridge University Library MS Or.233), 2nd century BCE:
the Ten Commandments followed by the Shema, 24 lines and traces of a 25th on one sheet.

Collection key: nash-papyrus   (prefix verified-nash-papyrus-)

One entry, five sections of consecutive lines, each with Burkitt's Hebrew text of those lines, his
line-by-line English, and photographs of the papyrus.

Chain of evidence
-----------------
1. PHOTOGRAPHS  Cambridge University Library, Cambridge Digital Library, MS Or.233. The library's IIIF
                manifest (https://cudl.lib.cam.ac.uk/iiif/MS-OR-00233, cached as
                data/sources/nash-papyrus/cudl_manifest.json) lists five images; two are used:
                image 1 "1r" (colour, 6090 x 10048 px) and image 2 "Infrared 1" (7760 x 10328 px, an
                infrared photograph on which the ink stands out black). Regions are requested from the
                library's IIIF image service (images.lib.cam.ac.uk/iiif/, which serves at most
                2,000 px a side) and cached under data/sources/nash-papyrus/cudl/. The item's web page
                (cudl.lib.cam.ac.uk/view/MS-OR-00233) refused an automated request (HTTP 403) and was
                not used; the manifest and the image service are the library's open interfaces.
                Terms as stated in the manifest: "Provided by Cambridge University Library. ... Images
                made available for download are licensed under a Creative Commons
                Attribution-NonCommercial 4.0 Unported License (CC BY-NC 4.0)".
2. HEBREW       F. C. Burkitt, "The Hebrew Papyrus of the Ten Commandments", Jewish Quarterly Review 15
                (1903), pp. 392-408; "Hebrew Text" pp. 394-395, printed line for line with the papyrus
                (lines 1-25). Public domain (published 1903; Burkitt died 1935). Page images:
                archive.org item jstor-1450625 (JSTOR Early Journal Content), leaves n4 and n5.
                Transcribed by hand into data/sources/nash-papyrus/burkitt1903_hebrew.txt: tesseract
                (Hebrew model) on the two printed blocks as a base, every line then read on the page
                image at full size, then a second separate pass on strips enlarged 1.7 times. The two
                passes agree. The OCR base differed from the print in 16 places (digits of line numbers
                read as letters, kaf/bet and dalet/resh confusions, word spacing at brackets; listed in
                ocr_differences.txt); the brackets and the 15 dots above letters were entered by eye.
                Two apparent misprints of Burkitt's text are kept as printed and explained in a
                translator note: line 12 b[ḥmtk] for b[hmtk], line 18 tʾnp for tnʾp.
3. ENGLISH      Burkitt 1903, pp. 395-396, "Translation", printed line for line with his Hebrew.
                Transcribed from the page images (leaves n5 and n6) into
                data/sources/nash-papyrus/burkitt1903_english.txt and compared word for word with the
                archive.org OCR text (6 differences, all OCR faults; ocr_differences_english.txt).
                As printed, line 11 has no opening bracket.
4. MAPPING      One sheet. Burkitt's line numbers follow the papyrus line for line. Each line group
                was located on the infrared photograph and read there (first and last legible words
                recorded in the section notes); the crop boxes below are pixel regions of the
                library's full-size images.
   Burkitt's own plate (facing p. 392) is his drawing of the letters over a photograph, not a
   photograph of the writing (he says so on p. 393), so it is not used as a scan.
   S. A. Cook's edition (Proceedings of the Society of Biblical Archaeology 25, 1903, pp. 34-56) was
   not found in an open copy by title search on archive.org and is not used.

Usage:
    python3 scripts/import_nash_papyrus.py           # build (downloads are cached)
    python3 scripts/import_nash_papyrus.py --force   # fetch the image regions again
"""
import argparse
import json
import time
import urllib.request
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEY = "nash-papyrus"
PREFIX = f"verified-{KEY}-"
TID = PREFIX + "decalogue-shema"
SRC = ROOT / "data" / "sources" / KEY
CUDL = SRC / "cudl"
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (https://theosislibrary.com; non-commercial research)"

MANIFEST = "https://cudl.lib.cam.ac.uk/iiif/MS-OR-00233"
ITEM_PAGE = "https://cudl.lib.cam.ac.uk/view/MS-OR-00233"
IIIF = "https://images.lib.cam.ac.uk/iiif/"
COLOUR = "MS-OR-00233-000-00001"      # manifest canvas "1r"
INFRARED = "MS-OR-00233-000-00002"    # manifest canvas "Infrared 1"
JQR_ITEM = "https://archive.org/details/jstor-1450625"
DOT = "\u05C4"                        # HEBREW MARK UPPER DOT: Burkitt's dot above a letter

# (output file, image, region x,y,w,h in pixels of the full-size image, IIIF size)
IMAGES = [
    ("or233-colour.jpg", COLOUR, (1950, 2250, 2550, 4200), ",2000"),
    ("or233-infrared-lines-01-07.jpg", INFRARED, (1650, 1150, 3800, 2850), "2000,"),
    ("or233-infrared-lines-08-12.jpg", INFRARED, (1650, 3900, 3800, 1680), "2000,"),
    ("or233-infrared-lines-13-18.jpg", INFRARED, (1650, 5430, 5100, 2000), "2000,"),
    ("or233-infrared-lines-19-21.jpg", INFRARED, (1650, 7330, 4300, 1150), "2000,"),
    ("or233-infrared-lines-22-25.jpg", INFRARED, (1650, 8430, 3800, 1130), "2000,"),
]
COLOUR_SCAN = f"{KEY}/or233-colour.jpg"

# Sections: first line, last line, heading, infrared crop, what was read on the photographs.
SECTIONS = [
    (1, 7, "I am the LORD thy God; no other gods; no image; a jealous God (Exodus 20:2-6; Deuteronomy 5:6-10)",
     "or233-infrared-lines-01-07.jpg", "@NOTE_1_7@"),
    (8, 12, "The name taken in vain; the Sabbath day (Exodus 20:7-10; Deuteronomy 5:11-14)",
     "or233-infrared-lines-08-12.jpg", "@NOTE_8_12@"),
    (13, 18, "Why the Sabbath is kept; honour thy father and thy mother; adultery; murder "
             "(Exodus 20:10-14; Deuteronomy 5:14-18)",
     "or233-infrared-lines-13-18.jpg", "@NOTE_13_18@"),
    (19, 21, "Stealing; false witness; coveting (Exodus 20:15-17; Deuteronomy 5:19-21)",
     "or233-infrared-lines-19-21.jpg", "@NOTE_19_21@"),
    (22, 25, "The heading before the Shema, and Hear, O Israel (Deuteronomy 6:4-5)",
     "or233-infrared-lines-22-25.jpg", "@NOTE_22_25@"),
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def cached_region(image, region, size, force=False):
    """One region of a library image from its IIIF image service, cached on disk."""
    CUDL.mkdir(parents=True, exist_ok=True)
    name = f"{image}_{'_'.join(str(v) for v in region)}_{size.replace(',', 'x')}.jpg"
    p = CUDL / name
    if force or not p.exists() or p.stat().st_size < 10_000:
        url = f"{IIIF}{image}.jp2/{','.join(str(v) for v in region)}/{size}/0/default.jpg"
        p.write_bytes(fetch(url))
        time.sleep(1.3)
    return p


def build_images(force=False):
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    if not (SRC / "cudl_manifest.json").exists():
        (SRC / "cudl_manifest.json").write_bytes(fetch(MANIFEST))
        time.sleep(1.3)
    for out, image, region, size in IMAGES:
        dst = SCAN_DIR / out
        if dst.exists() and not force:
            continue
        im = Image.open(cached_region(image, region, size, force)).convert("RGB")
        if max(im.size) > 2000:
            s = 2000 / max(im.size)
            im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        im.save(dst, quality=82)
        print(f"  {out}: {im.size}")


def read_lines(path):
    out = {}
    for ln in path.read_text(encoding="utf-8").splitlines():
        if ln.startswith("#") or "|" not in ln:
            continue
        n, t = ln.split("|", 1)
        out[int(n)] = t
    assert sorted(out) == list(range(1, 26)), sorted(out)
    return out


def mark_blank(t):
    return t.replace("[Blank]", '<span class="lacuna">[Blank]</span>')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    build_images(args.force)

    heb = read_lines(SRC / "burkitt1903_hebrew.txt")
    eng = read_lines(SRC / "burkitt1903_english.txt")
    # ties between the transcription and the print (checked on the page images)
    assert sum(t.count(DOT) for t in heb.values()) == 15
    assert heb[1].startswith("[. . . אנכי י]ה" + DOT + "וה אלהיך")
    assert "ב[חמתך]" in heb[12] and "לוא תאנף לוא תרצח" in heb[18]
    assert heb[21].endswith("לרעך [Blank]") and eng[21].endswith("[Blank]")
    assert eng[11].startswith("a Sabbath for Jahwe] thy God")
    assert eng[24] == "[O Isra]el: Jahwe our God, Jahwe is one; and thou shalt l[ove]"

    sections = []
    for a, b, topic, crop, note in SECTIONS:
        sections.append({
            "section": f"{a}-{b}",
            "original_ref": f"Nash Papyrus, lines {a}-{b}: {topic}",
            "original_text": "<br>".join(f"<sup>{n}</sup>{mark_blank(heb[n])}" for n in range(a, b + 1)),
            "text": "<br>".join(f"<sup>{n}</sup>{mark_blank(eng[n])}" for n in range(a, b + 1)),
            "scan_pages": [f"{KEY}/{crop}", COLOUR_SCAN],
            "scan_note": NOTES[note],
        })

    intro = (
        "<p>The <strong>Nash Papyrus</strong> is a single sheet of papyrus, about 14 cm high and 6 cm wide, with 24 lines "
        "of Hebrew and traces of a 25th. It holds the Ten Commandments, then a one-sentence heading, then the opening of "
        "the Shema, \"Hear, O Israel\" (Deuteronomy 6:4-5). W. L. Nash bought it from a dealer in Egypt; it was said to "
        "come from the Fayum. He gave it to Cambridge University Library in 1903, where it is MS Or.233. The library dates "
        "it to the middle of the second century BCE. Until the Dead Sea Scrolls were found in 1947 it was the oldest "
        "known Hebrew manuscript with a biblical text.</p>"
        "<p>The wording of the commandments is not that of the later standard (Masoretic) Hebrew Bible. It mixes the "
        "forms of Exodus 20 and Deuteronomy 5, puts adultery before murder, and before the Shema has the heading "
        "\"And these are the statutes and the judgements that Moses commanded the sons of Israel in the wilderness, when "
        "they went forth from the land of Egypt\"; the Greek Septuagint has a similar heading before Deuteronomy 6:4. The joining "
        "of the Commandments and the Shema on one small sheet points to a text for prayer or teaching; the library "
        "notes that it may come from a phylactery.</p>"
        "<p>The Hebrew and the English are those of F. C. Burkitt, who published the papyrus in 1903 line for line. "
        "Square brackets enclose what he restored where the papyrus is torn away: the right-hand edge is gone at most "
        "lines and the left-hand edge at nearly all, so the beginning and end of almost every line are his "
        "restoration. A dot above a Hebrew letter is also his; it stands on letters beside a break. Burkitt writes the divine name as "
        "Jahwe. Line 25 survives only as the tops of a few letters.</p>"
        "<p>Each section gives a group of lines with two photographs from Cambridge Digital Library: an infrared "
        "photograph of those lines, on which the ink shows black, and the colour photograph of the whole sheet in its "
        "mount. The text runs from right to left; line 1 is at the top.</p>"
    )
    notes = [
        "Burkitt prints the Hebrew and the English line for line with the papyrus, so words divided between two lines of "
        "the papyrus are divided in the English too (for example line 23 ends \"Hea[r]\" and line 24 begins \"[O Isra]el\").",
        "Square brackets are Burkitt's and enclose letters and words he restored. A dot above a Hebrew letter is printed "
        "by Burkitt on 15 letters, nearly all beside a break in the papyrus; he does not explain the mark.",
        "Line 12: Burkitt's printed Hebrew restores ב[חמתך]; the word meant is בהמתך, \"thy cattle\", as his translation "
        "shows. The letters are in his restoration, not on the papyrus. Printed here as in Burkitt.",
        "Line 18: Burkitt's printed Hebrew has תאנף; on the infrared photograph the word is written תנאף (nun before "
        "aleph), the form of Exodus 20:14, which his translation \"Thou shalt not do adultery\" renders. Printed here as "
        "in Burkitt.",
        "Line 11 of the English is printed without an opening bracket (\"a Sabbath for Jahwe] thy God\"); the Hebrew "
        "shows that the words \"a Sabbath for Jahwe\" are restored.",
        "\"[Blank]\" in line 21 is Burkitt's own word: the rest of that line is left empty on the papyrus, between the "
        "Commandments and the heading of the Shema.",
    ]
    entry = {
        "id": TID, "slug": TID,
        "title": "Nash Papyrus: the Ten Commandments and the Shema (Cambridge MS Or.233)",
        "language": "Hebrew (F. C. Burkitt's text, 1903) / English (Burkitt, 1903)",
        "source": "Cambridge University Library MS Or.233, photographs from Cambridge Digital Library (CC BY-NC 4.0) + "
                  "F. C. Burkitt's Hebrew text and English translation, Jewish Quarterly Review 15 (1903), public domain",
        "description": "The Nash Papyrus (2nd century BCE), the oldest Hebrew copy of the Ten Commandments and the Shema "
                       "known before the Dead Sea Scrolls, line by line with F. C. Burkitt's 1903 text and translation "
                       "and photographs of the papyrus.",
        "introduction": intro,
        "translator_notes": notes,
        "translation": sections,
        "verification": {
            "scan_source": f"Cambridge University Library, Cambridge Digital Library, MS Or.233: IIIF manifest {MANIFEST} "
                           f"(item page {ITEM_PAGE}); image 1 \"1r\" (colour) and image 2 \"Infrared 1\", regions from "
                           f"the library's IIIF image service {IIIF}",
            "scan_license": "As stated in the library's manifest: \"Provided by Cambridge University Library. ... Images "
                            "made available for download are licensed under a Creative Commons "
                            "Attribution-NonCommercial 4.0 Unported License (CC BY-NC 4.0)\". Credit: Cambridge "
                            "University Library.",
            "scan_manuscript": "Cambridge, University Library, MS Or.233 (Nash Papyrus); papyrus, one leaf of four joined "
                               "fragments, 140 x 60 mm, 24 lines and traces of a 25th; Hebrew; middle of the 2nd century "
                               "BCE (library's date); bought in Egypt, said to come from the Fayum; given by W. L. Nash, 1903",
            "scan_mapping": "One sheet. Burkitt's line numbers follow the papyrus line for line. Each line group was "
                            "found on the infrared photograph and its legible words read there and matched to Burkitt's "
                            "text (recorded in the section notes); the crops are pixel regions of the library's "
                            "full-size images, listed in scripts/import_nash_papyrus.py.",
            "scan_mapping_urls": [MANIFEST, ITEM_PAGE, JQR_ITEM],
            "scan_local_paths": [f"{KEY}/{n}" for n, _i, _r, _s in IMAGES],
            "original_text_source": f"F. C. Burkitt, \"The Hebrew Papyrus of the Ten Commandments\", Jewish Quarterly "
                                    f"Review 15 (1903), pp. 394-395 (Hebrew Text), transcribed from the page images of "
                                    f"{JQR_ITEM}",
            "original_text_license": "public domain (published 1903; F. C. Burkitt died 1935)",
            "translation_source": f"F. C. Burkitt, \"The Hebrew Papyrus of the Ten Commandments\", Jewish Quarterly "
                                  f"Review 15 (1903), pp. 395-396 (Translation), transcribed from the page images of "
                                  f"{JQR_ITEM}",
            "translation_license": "public domain (published 1903, before 1931; F. C. Burkitt died 1935)",
            "translator": "F. C. Burkitt (1903)",
            "verified_date": TODAY,
        },
    }
    PUB.mkdir(parents=True, exist_ok=True)
    (PUB / f"{TID}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")

    captions = {
        "or233-colour.jpg": "Nash Papyrus, MS Or.233, the whole sheet in colour (Cambridge University Library)",
        "or233-infrared-lines-01-07.jpg": "Nash Papyrus, lines 1-7, infrared (Cambridge University Library)",
        "or233-infrared-lines-08-12.jpg": "Nash Papyrus, lines 8-12, infrared (Cambridge University Library)",
        "or233-infrared-lines-13-18.jpg": "Nash Papyrus, lines 13-18, infrared (Cambridge University Library)",
        "or233-infrared-lines-19-21.jpg": "Nash Papyrus, lines 19-21, infrared (Cambridge University Library)",
        "or233-infrared-lines-22-25.jpg": "Nash Papyrus, lines 22-25, infrared (Cambridge University Library)",
    }
    row = {
        "id": TID, "slug": TID, "order": 1, "title": entry["title"], "author_id": "nash-papyrus-scribe",
        "language": "Hebrew", "era": "Second Temple", "tradition": "jewish", "category": "sacred-text",
        "date_approx": "middle of the 2nd century BCE (the papyrus)", "century": -2,
        "source": entry["source"], "description": entry["description"],
        "themes": ["nash-papyrus", "ten-commandments", "decalogue", "shema", "exodus", "deuteronomy", "papyrus",
                   "verified"],
        "is_first_translation": False, "status": "published",
        "scans": {"pages": [{"file": f"{KEY}/{n}", "caption": captions[n]} for n, _i, _r, _s in IMAGES]},
    }
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX, "label": "Nash Papyrus",
            "group": "Dead Sea Scrolls & Second Temple", "date_sort": -150,
            "author_name": "Nash Papyrus, Egypt (2nd century BCE)",
            "source_url": ITEM_PAGE,
            "critical_edition": "F. C. Burkitt, Jewish Quarterly Review 15 (1903)",
            "translator_name": "F. C. Burkitt (1903)",
            "original_lang_label": "Hebrew · Burkitt's text of the papyrus",
            "original_lang_code": "hbo",
            "edition_label": "",
            "search_terms": "nash papyrus ten commandments decalogue shema hear o israel exodus 20 deuteronomy 5 "
                            "deuteronomy 6 cambridge university library or.233 burkitt fayum pre-massoretic",
            "description": "The Nash Papyrus (2nd century BCE): the Ten Commandments and the Shema on one sheet of "
                           "papyrus from Egypt, line by line with F. C. Burkitt's 1903 Hebrew text and English and "
                           "Cambridge University Library's colour and infrared photographs.",
        },
        "texts": [row],
        "authors": [{
            "id": "nash-papyrus-scribe",
            "name": "Scribe of the Nash Papyrus",
            "dates": "2nd century BCE",
            "century": -2,
            "era": "Second Temple",
            "tradition": "jewish",
            "language": "Hebrew",
            "bio": "The unnamed Jewish scribe in Egypt who wrote the Ten Commandments and the Shema on the sheet now "
                   "called the Nash Papyrus.",
        }],
    }
    COLL.parent.mkdir(parents=True, exist_ok=True)
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {TID} ({len(sections)} sections) and {COLL.relative_to(ROOT)}")


COLOUR_NOTE = (" Second image: the colour photograph of the whole sheet in its mount, with the same lines; line 1 is the "
               "first written line below the unwritten top margin, and a fragment projects to the right at lines 15-19.")
BRACKETS = (" The bracketed beginnings and ends of the lines in the text are Burkitt's restoration of the torn right and "
            "left edges.")

# What was read on the photographs (Read tool, crops enlarged), section by section. Hebrew is quoted in
# the order it is written, right to left.
NOTES = {
    "@NOTE_1_7@": (
        "First image: infrared photograph of the top of the sheet, with lines 1-7 under the unwritten top margin "
        "(the ink shows black). Read on it: line 1 has הוה אלהיך אשר at the right, then a small hole, then תיך מארץ מ "
        "at the left; line 2 has ך אלהים אחרים, a hole, then ני לוא תעשה; line 3 reads אשר בשמים ממעל ואשר בארץ; "
        "line 4 begins ם מתחת לארץ and ends תשתחוה להם; line 5 begins אנכי יהוה אלהיך and ends אל קנוא פק; line 6 "
        "begins ם על שלשים and ends רבעים לשנאי; line 7 begins לאהבי ולשמרי and ends לוא ת." + BRACKETS + COLOUR_NOTE),
    "@NOTE_8_12@": (
        "First image: infrared photograph of lines 8-12 (the feet of the letters of line 7 show along the top edge). "
        "Read on it: line 8 begins להיך לשוא and ends ינקה יהוה; line 9 begins מה לשוא and ends את יום השבת; line 10 "
        "begins תעבוד ועשית and ends מלאכתך וביום; line 11 begins אלהיך לוא תעשה and ends כל מלאכה; line 12 begins "
        "עבדך ואמתך and ends וחמרך וכל ב." + BRACKETS + COLOUR_NOTE.replace(
            "with the same lines;", "where these are the 8th to 12th written lines;")),
    "@NOTE_13_18@": (
        "First image: infrared photograph of lines 13-18 (the foot of line 12 shows along the top edge and the top of "
        "line 19 along the bottom edge). From line 15 down, a fragment projecting to the right keeps the beginnings of "
        "the lines. Read on it: line 13 has בשעריך כי ששת, a hole, then ים עשה; line 14 begins ואת הארץ and ends כל א; "
        "line 15 has only traces of its first word at the top of the fragment, then השביעי עלכן ברך יהוה את; line 16 "
        "begins on the fragment with השביעי and ends את אביך ואת אמ; line 17 begins on the fragment with ייטב לך and "
        "ends על האדמה; line 18 begins on the fragment with יהוה אלהיך and ends לוא תנאף לוא תרצח לו (the papyrus has "
        "תנאף, where Burkitt's printed text has תאנף)." + BRACKETS + COLOUR_NOTE.replace(
            "with the same lines;", "where these are the 13th to 18th written lines;")),
    "@NOTE_19_21@": (
        "First image: infrared photograph of lines 19-21 (the feet of the letters of line 18 show along the top edge "
        "and the top of line 22 along the bottom edge). Read on it: line 19 begins on the projecting fragment at the "
        "right with נב לוא ת, has a small hole, and ends עד שוא לוא תחמוד; line 20 has וא תת, a damaged letter, וה את ב, "
        "then a hole at the join of two pieces, then ת רעך שד; line 21 begins ורו וחמרו and ends אשר לרעך, and the rest "
        "of that line, to the left, is unwritten (Burkitt's [Blank])." + BRACKETS + COLOUR_NOTE.replace(
            "with the same lines;", "where these are the 19th to 21st written lines, below the projecting fragment;")),
    "@NOTE_22_25@": (
        "First image: infrared photograph of the foot of the sheet, lines 22-25. Read on it: line 22 begins ים והמשפטים "
        "and ends משה את; line 23 ends מארץ מצרים שמ; line 24 begins ל יהוה אלהינו and ends אחד הוא וא. Of line 25 only "
        "the tips of tall letters remain on the lower edge, under line 24: one stroke under the right half of the line "
        "and a fainter mark under the middle. Burkitt prints three letters there (lamed three times, two of them "
        "dotted) and restores the rest." + BRACKETS + COLOUR_NOTE.replace(
            "with the same lines;", "where these are the last written lines at the foot;")),
}


if __name__ == "__main__":
    main()
