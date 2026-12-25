#!/usr/bin/env python3
"""Ben Sira in Hebrew: the last three leaves of Genizah manuscript B (Ecclesiasticus 49:12-51:30).

    python3 scripts/import_ben_sira_hebrew.py [--force-images]

Three parts for every section, one section per page of the manuscript:

  photograph  Cambridge University Library, Taylor-Schechter Genizah Collection, T-S 16.314 (one leaf) and
              T-S 16.315 (a bifolium, two leaves), from the Cambridge Digital Library IIIF image service. The
              photographs of T-S 16.315 show the open bifolium, two pages side by side; each page is requested
              as its own region.
  Hebrew      S. Schechter's text of these leaves in S. Schechter and C. Taylor, The Wisdom of Ben Sira
              (Cambridge, 1899), part III, which prints each page of the manuscript as one page, line for line.
              Transcribed by hand from the page images into
              data/sources/ben-sira-hebrew/schechter-taylor1899/schechter1899_hebrew_B5-B7.txt.
  English     C. Taylor's translation in the same volume (part I, pp. xlv-liii), printed line for line with the
              Hebrew and marked in the margin with the folios. Transcribed into
              data/sources/ben-sira-hebrew/schechter-taylor1899/taylor1899_translation_B5-B7.txt.

The page of each line is documentary (the signatures "B 5r" ... "B 7v" of the Hebrew text pages and the folio
marks of the translation) and was then read on the photographs; what was read is in each section's scan note.
Nothing else of the Hebrew Ben Sira is built under this key (see docs/collections/ben-sira-hebrew.md).

Writes only this key's files. Fixes live here; the published JSON is never edited by hand.
"""
import html
import io
import json
import re
import sys
import time
import urllib.request
from collections import OrderedDict
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEY = "ben-sira-hebrew"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
CUDL_DIR = SRC / "cudl"
EDITION = SRC / "schechter-taylor1899"
HEBREW = EDITION / "schechter1899_hebrew_B5-B7.txt"
ENGLISH = EDITION / "taylor1899_translation_B5-B7.txt"
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (static reference library builder; python-urllib)"

ID_314 = "MS-TS-00016-00314"
ID_315 = "MS-TS-00016-00315"
SHELF = {ID_314: "T-S 16.314", ID_315: "T-S 16.315"}
CUDL_VIEW = "https://cudl.lib.cam.ac.uk/view/"
CUDL_MANIFEST = "https://cudl.lib.cam.ac.uk/iiif/"
IA_ITEM = "https://archive.org/details/wisdomofbensirap00scheuoft"
SLUG = f"{PREFIX}ms-b-49-51"
MAX_SIDE = 2000
GAP = "\u2003\u2003"          # the blank between the two halves of a line

# The library's own statement of terms, as carried in the "attribution" of both IIIF manifests.
CUL_TERMS = ("Provided by Cambridge University Library. Cambridge University Library This image may be used in "
             "accord with fair use and fair dealing provisions, including teaching and research. If you wish to "
             "reproduce it within publications or on the public web, please contact genizah@lib.cam.ac.uk. This "
             "metadata is published free of restrictions, under the terms of the Creative Commons CC0 1.0 "
             "Universal Public Domain Dedication.")

# ---------------------------------------------------------------------------
# Photographs: file -> library item, canvas number, the library's label of that canvas, IIIF region
# (x, y, w, h in full-size pixels). T-S 16.314: the leaf with a narrow border. T-S 16.315: one page of the open
# bifolium, cut at the fold (x = 4686 on canvas 1, x = 4295 on canvas 2) with 40 px of the facing page.
# ---------------------------------------------------------------------------
IMAGES = OrderedDict([
    ("bs-b5-recto.jpg", (ID_314, 2, "1v", (140, 440, 4290, 5000))),
    ("bs-b5-verso.jpg", (ID_314, 1, "1r", (240, 380, 4300, 4950))),
    ("bs-b6-recto.jpg", (ID_315, 2, "1v", (107, 120, 4228, 4780))),
    ("bs-b6-verso.jpg", (ID_315, 1, "1r", (4646, 130, 4227, 4776))),
    ("bs-b7-recto.jpg", (ID_315, 1, "1r", (470, 130, 4256, 4776))),
    ("bs-b7-verso.jpg", (ID_315, 2, "1v", (4255, 120, 4227, 4780))),
])

# section id (= page key in the two transcription files), folio in Schechter and Taylor's numbering, leaf in the
# numbering of bensira.org, verses, image, where the page stands on the library's photograph, lines expected,
# contents, what was read on the image
SECTIONS = [
    ("B5r", "B 5 recto", "B XIX recto", "49:12-50:10", "bs-b5-recto.jpg", "the whole photograph", 18,
     "Nehemiah; Enoch, Joseph, Shem, Seth, Enosh and Adam; Simon the high priest, his buildings and his glory",
     "18 lines; the shelfmark T-S 16.314 is pencilled at the top, a quire mark stands at the top centre and the library's label lies at the lower left; line 1 reads וירימו היכל קדש and, after the space, המכונן לכבוד עולם; line 7 begins גדול אחיו ותפארת עמו (50:1); there is a hole in the first half of line 17 and a stain over the first half of line 18, which ends וכעץ שמן מרוה ענף."),
    ("B5v", "B 5 verso", "B XIX verso", "50:11-22", "bs-b5-verso.jpg", "the whole photograph", 18,
     "Simon at the altar, the sons of Aaron, the trumpets, the people's prayer and the blessing",
     "18 lines; the shelfmark T-S 16.314 is pencilled at the top and the library's label lies at the lower right; line 1 reads בעטותו בגדי כבוד and, after the space, והתלבשו בגדי תפארת; line 6 has the divine name written with three yods (ואשי ייי בידם); stains lie over the second halves of lines 15-17 and there is a hole in the second half of line 17, before מפניו; line 18 (עתה ברכו נא) runs across the page without a space and ends לעשות בארץ."),
    ("B6r", "B 6 recto", "B XX recto", "50:22-51:5", "bs-b6-recto.jpg",
     "the left-hand page of the open bifolium", 18,
     "the blessing; the two nations and the third; the author's name; the thanksgiving begins",
     "18 lines; the fold of the bifolium runs down the right edge of the image; line 1 reads המגדל אדם מרחם and, after the space, ויעשהו כרצונו; line 7 ends with the author's name, לשמעון בן ישוע בן אלעזר בן סירא; line 10 has three parts (כי יראת ייי חיים, then אהללך אלהי ישעי, then a third whose first word is holed); the lower left corner of the leaf is torn away, taking the ends of lines 16 and 17, and there is a hole in the second half of line 17; line 18 reads משפתי זמה וטפלי שקר and וחצי לשון מרמה."),
    ("B6v", "B 6 verso", "B XX verso", "51:6-12", "bs-b6-verso.jpg",
     "the right-hand page of the open bifolium", 18,
     "the thanksgiving ends; the litany \"O give thanks\", lines (1)-(7)",
     "18 lines; the fold of the bifolium runs down the left edge of the image and the shelfmark T-S 16.315 is pencilled at the foot; line 1 reads ותגע למות נפשי and, after the space, וחיתי לשאול תחתיות; the letter פ with dots over it stands in the right margin beside line 12 (הודו לייי כי טוב), where the litany begins, and lines 12-18 each end כי לעולם חסדו; the lower right corner of the leaf is torn away, taking the first letters of lines 16 and 17; line 18 begins הודו לבונה עירו ומקדשו."),
    ("B7r", "B 7 recto", "B XXI recto", "51:12-20", "bs-b7-recto.jpg",
     "the left-hand page of the open bifolium", 17,
     "the litany, lines (8)-(15); the poem on the search for wisdom begins",
     "17 written lines; the fold of the bifolium runs down the right edge of the image; line 1 reads הודו למצמיח קרן לבית דוד and, after the space, כי לעולם חסדו, the refrain that also ends lines 2-7; line 8 (וירם קרן לעמו) runs across the page and ends הללויה; the space of one line is left blank below it; line 9 begins אני נער הייתי; the lower left corner of the leaf is torn away, taking the ends of lines 15-17, and there is a hole in the second half of line 16; line 17 (ובטהרה מצאתיה) runs across the page."),
    ("B7v", "B 7 verso", "B XXI verso", "51:21-30", "bs-b7-verso.jpg",
     "the right-hand page of the open bifolium", 15,
     "the poem on wisdom ends; the subscriptions with the author's name",
     "15 lines, the rest of the page blank; the fold of the bifolium runs down the left edge of the image and the shelfmark T-S 16.315 is pencilled at the foot; line 1 begins מעי יהמו כתנור and ends קנין טוב; line 5 (פי פתחתי ודברתי בה) is written without a space between its halves; line 12 reads ברוך ייי לעולם and ומשובח שמו לדר ודר; lines 13-15 are the subscriptions, each written without a space: עד הנה דברי שמעון בן ישוע שנקרא בן סירא, then חכמת שמעון בן ישוע בן אלעזר בן סירא, then יהי שם ייי מבורך מעתה ועד עולם."),
]


# ---------------------------------------------------------------------------
# Images
# ---------------------------------------------------------------------------
def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def manifest(item):
    p = CUDL_DIR / f"{item}.manifest.json"
    if not p.exists():
        CUDL_DIR.mkdir(parents=True, exist_ok=True)
        p.write_bytes(fetch(CUDL_MANIFEST + item))
        time.sleep(1)
    return json.loads(p.read_text(encoding="utf-8"))


def service_of(item, canvas_no):
    cv = manifest(item)["sequences"][0]["canvases"][canvas_no - 1]
    return cv["label"], cv["images"][0]["resource"]["service"]["@id"], cv["width"], cv["height"]


def image_ok(path):
    if not path.exists() or path.stat().st_size < 10_000:
        return False
    with Image.open(path) as im:
        return max(im.size) <= MAX_SIDE


def build_images(force):
    """One IIIF region request per image; the server's JPEG is kept as sent."""
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    prev_file = CUDL_DIR / "crops.json"
    prev = json.loads(prev_file.read_text(encoding="utf-8")) if prev_file.exists() else {}
    record = OrderedDict()
    for name, (item, canvas_no, label_expected, (x, y, w, h)) in IMAGES.items():
        label, service, cw, ch = service_of(item, canvas_no)
        assert label == label_expected, (name, label, label_expected)
        assert x + w <= cw and y + h <= ch, (name, "region outside the canvas")
        out = SCAN_DIR / name
        url = None
        same_region = (prev.get(name) or {}).get("region") == [x, y, w, h]
        if force or not same_region or not image_ok(out):
            for side in (MAX_SIDE, MAX_SIDE - 1, MAX_SIDE - 2):
                size = f",{side}" if h >= w else f"{side},"
                url = f"{service}/{x},{y},{w},{h}/{size}/0/default.jpg"
                data = fetch(url)
                time.sleep(1)
                with Image.open(io.BytesIO(data)) as im:
                    if max(im.size) <= MAX_SIDE:
                        out.write_bytes(data)
                        break
            else:
                raise SystemExit(f"{name}: the image service returned more than {MAX_SIDE} px")
        with Image.open(out) as im:
            px = list(im.size)
        assert max(px) <= MAX_SIDE, (name, px)
        record[name] = {"item": item, "canvas": canvas_no, "label": label, "service": service,
                        "region": [x, y, w, h], "px": px, "bytes": out.stat().st_size}
        if url:
            record[name]["fetched"] = url
    for stale in sorted(SCAN_DIR.glob("*.jpg")):
        if stale.name not in IMAGES:
            stale.unlink()
            print("  removed stale image", stale.name)
    (CUDL_DIR / "crops.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    assert len(record) <= 40
    return record


# ---------------------------------------------------------------------------
# Text
# ---------------------------------------------------------------------------
def read_pages(path, fields):
    """{page: [(line number, ...fields)]} from one of the two transcription files."""
    pages, cur = OrderedDict(), None
    for ln in path.read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "):
            cur = ln[3:].split("|")[0].strip()
            pages[cur] = []
            continue
        if ln.startswith("#") or not ln.strip():
            continue
        parts = ln.split("\t")
        assert cur and len(parts) == fields, (path.name, ln[:40])
        pages[cur].append((int(parts[0]),) + tuple(p.strip() for p in parts[1:]))
    for page, rows in pages.items():
        assert [r[0] for r in rows] == list(range(1, len(rows) + 1)), (path.name, page)
    return pages


def hebrew_line(text):
    assert not re.search(r"[A-Za-z]", text), text
    return html.escape(text, quote=False).replace(" | ", GAP)


def english_line(text):
    assert "|" not in text
    t = html.escape(text, quote=False)
    return re.sub(r"_([^_]+)_", r"<em>\1</em>", t)


def verse_label(lab, state):
    """Schechter's verse numbers of one line, with the chapter in front. state = [chapter, last numbered verse]:
    he prints the chapter only where it changes, and the lines of the litany after the first as "(2)" ... "(15)",
    short for 12c(2) ... 12c(15)."""
    out = []
    for part in lab.split(";"):
        part = part.strip()
        m = re.match(r"(\d+)\.(.+)$", part)
        if m:
            state[0], part = int(m.group(1)), m.group(2)
        m = re.match(r"(\d+[a-e]*)\(\d+\)$", part)
        if m:
            state[1] = m.group(1)
        elif re.fullmatch(r"\(\d+\)", part):
            part = state[1] + part
        out.append(f"{state[0]}:{part}")
    return " and ".join(out)


# ---------------------------------------------------------------------------
# Entry texts
# ---------------------------------------------------------------------------
TITLE = "The Wisdom of Ben Sira in Hebrew, Genizah manuscript B: chapters 49:12-51:30"
DESCRIPTION = ("The last three leaves of the Hebrew Ben Sira in manuscript B from the Cairo Genizah, now in "
               "Cambridge University Library: Simon the high priest, the closing thanksgiving, the litany \"O give "
               "thanks\" and the poem on wisdom, page by page on the library's photographs with Schechter's Hebrew "
               "text and Taylor's English of 1899.")

INTRODUCTION = (
    "<p>The Wisdom of Ben Sira (Ecclesiasticus, Sirach) is a book of instruction written in Hebrew in Jerusalem "
    "early in the second century BCE. For many centuries it was read only in Greek, Syriac and Latin. In 1896 "
    "Solomon Schechter recognised a leaf of the Hebrew text, and in the following years leaves of several "
    "medieval copies were found among the manuscripts of the Cairo Genizah. The leaves "
    "that Schechter and Charles Taylor brought to Cambridge were published by them in 1899 as <em>The Wisdom of "
    "Ben Sira: Portions of the Book of Ecclesiasticus from Hebrew Manuscripts in the Cairo Genizah Collection "
    "presented to the University of Cambridge by the Editors</em>.</p>"
    "<p>This entry gives the last three leaves of the copy known as manuscript B, six pages that carry the book "
    "from chapter 49 verse 12 to its end: the close of the Praise of the Fathers, the portrait of the high priest "
    "Simon son of Johanan at the altar (chapter 50), the blessing, the saying on the two nations and the third, "
    "the author's name, the thanksgiving (51:1-12), a litany of fifteen lines, fourteen of them ending \"for his "
    "mercy endureth for ever\", the poem on the search for wisdom, and the subscriptions that name the author "
    "\"Simon, son of Jesus, son of Eleazar, son of Sira\". The leaves are Cambridge University Library T-S 16.314 "
    "(one leaf) and T-S 16.315 (two leaves joined as a bifolium); the library's catalogue dates them to the "
    "10th century. Manuscript B is written as verse: each line of a page holds one verse in two halves with a "
    "space between them, eighteen lines to a full page.</p>"
    "<p>Every section is one page of the manuscript. The photograph is Cambridge University Library's own. The "
    "Hebrew is Schechter's printed text of 1899, which sets each page of the manuscript on a page of its own, "
    "line for line; the English is Taylor's translation from the same volume, which follows the Hebrew line for "
    "line. The small numbers count the lines of the page, so that line 5 of the Hebrew, line 5 of the English "
    "and the fifth line on the photograph are the same line; the chapter and verse of every line are listed in "
    "the note under the photograph. In the Hebrew a wide space stands where the manuscript leaves a space "
    "between the halves of a line, ׃ is the pair of dots that ends a line, ייי is the manuscript's way of "
    "writing the divine name, square brackets [ ] enclose letters supplied by Schechter and dots stand for "
    "letters he could not read. In the English (?) is Taylor's mark of a doubtful sense or a conjectural "
    "reading, and (H), (S) and (G) are his signs for the Hebrew, the Syriac and the Greek.</p>"
)

TRANSLATOR_NOTES = [
    "Taylor's English is given as printed in 1899 (pp. xlv-liii). He prints two lines, the second set in, for the "
    "two halves of a line of the manuscript; here the printed lines that belong to one line of the manuscript are "
    "joined in the printed order, and the line numbers of the page are added. His verse numbers stand in the "
    "notes under the photographs and his footnotes are not reproduced.",
    "Taylor's signs, from his list of abbreviations: \"The letters [G, H, S, printed in black letter] stand for "
    "Greek, Hebrew, and Syriac\"; \"A note of interrogation in brackets (?) means that the sense is doubtful, or "
    "that a conjectural reading of [the Hebrew] has been adopted.\" The black-letter signs are shown here as "
    "(H), (S) and (G S). Words in italics are his.",
    "The Hebrew was transcribed by hand from the page images of Schechter's text (text pages 19-24 of the 1899 "
    "volume), compared word by word with the Hebrew of David Kahana's edition as digitised at Hebrew Wikisource "
    "and Sefaria, every difference being looked up again in Schechter's print, and then read against the "
    "photographs. Kahana's edition corrects the manuscript in places; the text shown is Schechter's.",
    "Schechter prints small marks over letters of the words העם כלו (page B 5 verso, line 17), over the first "
    "letters of אודיך (B 6 recto, line 10) and over the last letters of אחוז (B 7 recto, line 16), and the letter "
    "פ in the margin beside line 12 of B 6 verso, where the litany begins. They are not reproduced in the Hebrew "
    "given here. On the photographs the paper is holed at each of the three marked words, and the letter פ, with "
    "dots over it, stands in the margin of the manuscript.",
    "The verse numbers are those of Schechter's text, which follow the numbering of the Greek; where the "
    "manuscript has the verses in another order (50:3 stands before 50:2) or has lines the Greek lacks, his "
    "numbers show it: the fifteen lines of the litany are numbered 51:12c(1) to (15).",
    "Taylor's marginal mark \"Fol. B 7 recto\" is printed beside the second line of that page, \"O give thanks "
    "unto him that chose the sons of Zadok to be priests\". Schechter's Hebrew text and the photograph both begin "
    "the page one line earlier, with \"O give thanks unto him that maketh the horn of the house of David to "
    "bud\", and the lines are divided here as in the Hebrew text and on the photograph.",
    "Cambridge University Library labels the photographs of each shelfmark 1r and 1v. For T-S 16.314 the "
    "photograph labelled 1v shows the page that Schechter and Taylor call B 5 recto and the one labelled 1r shows "
    "B 5 verso. For T-S 16.315 the photograph labelled 1r shows the inner side of the open bifolium (B 6 verso on "
    "the right, B 7 recto on the left) and the one labelled 1v the outer side (B 7 verso on the right, B 6 recto "
    "on the left).",
]

SCAN_SOURCE = (f"Cambridge University Library, Cambridge Digital Library (Cairo Genizah collection): T-S 16.314, "
               f"{CUDL_VIEW}{ID_314} (ark:/12090/cula/2tggbh8jd), and T-S 16.315, {CUDL_VIEW}{ID_315} "
               f"(ark:/12090/cula/dmhvnhxzn); IIIF manifests {CUDL_MANIFEST}{ID_314} and {CUDL_MANIFEST}{ID_315}; "
               f"image service https://images.lib.cam.ac.uk/iiif/")
SCAN_LICENSE = ("As stated by Cambridge University Library in the IIIF manifests of both items: \"" + CUL_TERMS +
                "\" The photographs are shown here, with credit to Cambridge University Library, in a "
                "non-commercial reference library for teaching and research; the library's terms ask to be "
                "contacted about reproduction on the public web.")
SCAN_MANUSCRIPT = ("Cambridge University Library, Taylor-Schechter Genizah Collection, T-S 16.314 (1 leaf, 19.5 x "
                   "17.7 cm) and T-S 16.315 (2 leaves, a bifolium, 19.5 x 34.8 cm): the last three leaves of "
                   "manuscript B of the Hebrew Ben Sira, paper, 18 lines to the page; \"10th century\" in the "
                   "library catalogue; from the Cairo Genizah, given by Solomon Schechter and Charles Taylor in "
                   "1898")
SCAN_MAPPING = ("Documentary, then read by eye. Schechter's Hebrew text (1899, part III) prints each page of the "
                "manuscript as one page, line for line, with the signatures B 5r, B 5v, B 6r, B 6v, B 7r, B 7v at "
                "the foot and the verses in the running head; Taylor's translation in the same volume follows the "
                "Hebrew line for line and marks the folios in its margin (\"Fol. B 5 recto\" and so on). The "
                "library's catalogue gives the same contents for the two shelfmarks (T-S 16.314: Ben Sira "
                "49:12-50:22; T-S 16.315: 50:22-51:30), and bensira.org lists the same six pages as B XIX recto to "
                "B XXI verso. Which photograph, and which half of it, shows each page was then settled by reading "
                "the first and last lines of every page on the photographs and counting the lines; this is "
                "recorded in each section's note. Each image is one IIIF region of the library's photograph "
                "(regions in the importer); for the bifolium T-S 16.315 the region is one page, cut at the fold.")
ORIGINAL_SOURCE = ("S. Schechter and C. Taylor, The Wisdom of Ben Sira: Portions of the Book of Ecclesiasticus "
                   "from Hebrew Manuscripts in the Cairo Genizah Collection presented to the University of "
                   "Cambridge by the Editors (Cambridge: University Press, 1899), part III, The Text, text pages "
                   f"19-24 (folios B 5 recto to B 7 verso); Internet Archive, {IA_ITEM}; transcribed by hand from "
                   "the page images")
ORIGINAL_LICENSE = "Public domain: published in Cambridge in 1899; Solomon Schechter died in 1915"
TRANSLATION_SOURCE = ("C. Taylor, in S. Schechter and C. Taylor, The Wisdom of Ben Sira (Cambridge: University "
                      f"Press, 1899), part I, The Translation, pp. xlv-liii; Internet Archive, {IA_ITEM}; "
                      "transcribed from the page images and compared with the OCR of that item and with the "
                      "digitised text of the same edition at Sefaria")
TRANSLATION_LICENSE = "Public domain: published in Cambridge in 1899; Charles Taylor died in 1908"
ROW_SOURCE = ("Cambridge University Library photographs of T-S 16.314 and T-S 16.315 (Cambridge Digital Library) "
              "+ Schechter's Hebrew text and Taylor's English in The Wisdom of Ben Sira (Cambridge, 1899)")


def main():
    force = "--force-images" in sys.argv
    record = build_images(force)
    heb = read_pages(HEBREW, 3)
    eng = read_pages(ENGLISH, 2)
    assert list(heb) == list(eng) == [s[0] for s in SECTIONS]

    secs, files, captions = [], [], []
    state = [49, ""]
    for sid, folio, modern, verses, img, where, n_lines, contents, checked in SECTIONS:
        assert checked != "CHECK", f"{sid}: the photograph has not been read yet"
        h, e = heb[sid], eng[sid]
        assert len(h) == len(e) == n_lines, (sid, len(h), len(e))
        item, canvas_no, label, _region = IMAGES[img]
        shelf = SHELF[item]
        original = "<br>".join(f"<sup>{n}</sup>{hebrew_line(t)}" for n, _lab, t in h)
        text = "<p>" + "<br>".join(f"<sup>{n}</sup>{english_line(t)}" for n, t in e) + "</p>"
        concord = []
        for n, lab, _t in h:
            concord.append(f"{n} = {verse_label(lab, state)}")
        ref = (f"Ben Sira {verses}, manuscript B, folio {folio} (Schechter and Taylor) = Cambridge University "
               f"Library {shelf} ({contents})")
        note = (f"Image {img}: Cambridge University Library, {shelf}, the photograph labelled {label} in the "
                f"Cambridge Digital Library (canvas {canvas_no} of {CUDL_VIEW}{item}/{canvas_no}), {where}. This "
                f"is folio {folio} in Schechter and Taylor's numbering ({modern} at bensira.org). Checked on the "
                f"image: {checked} Chapter and verse of each line, as numbered in Schechter's text: "
                + "; ".join(concord) + ".")
        rel = f"{KEY}/{img}"
        secs.append({"section": sid, "original_ref": ref, "original_text": original, "text": text,
                     "scan_pages": [rel], "scan_note": note})
        files.append(rel)
        captions.append({"file": rel, "caption": f"{shelf}, folio {folio}: Ben Sira {verses} "
                                                 f"(Cambridge University Library)"})

    pub = {
        "id": SLUG,
        "slug": SLUG,
        "title": TITLE,
        "language": "Hebrew (Genizah manuscript B, Schechter's text of 1899) / English (C. Taylor, 1899)",
        "source": ROW_SOURCE,
        "description": DESCRIPTION,
        "introduction": INTRODUCTION,
        "translator_notes": TRANSLATOR_NOTES,
        "translation": secs,
        "verification": {
            "scan_source": SCAN_SOURCE,
            "scan_license": SCAN_LICENSE,
            "scan_manuscript": SCAN_MANUSCRIPT,
            "scan_mapping": SCAN_MAPPING,
            "scan_mapping_urls": [f"{CUDL_VIEW}{ID_314}", f"{CUDL_VIEW}{ID_315}", f"{CUDL_MANIFEST}{ID_314}",
                                  f"{CUDL_MANIFEST}{ID_315}", IA_ITEM, "https://www.bensira.org/navigator.php"],
            "scan_local_paths": files,
            "original_text_source": ORIGINAL_SOURCE,
            "original_text_license": ORIGINAL_LICENSE,
            "translation_source": TRANSLATION_SOURCE,
            "translation_license": TRANSLATION_LICENSE,
            "translator": "C. Taylor (1899)",
            "verified_date": TODAY,
        },
    }
    PUB.mkdir(parents=True, exist_ok=True)
    (PUB / f"{SLUG}.json").write_text(json.dumps(pub, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for f in sorted(PUB.glob(f"{PREFIX}*.json")):
        if f.stem != SLUG:
            f.unlink()
            print("  removed stale entry", f.name)

    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX,
            "label": "Ben Sira in Hebrew (Cairo Genizah manuscript B)",
            "group": "Dead Sea Scrolls & Second Temple",
            "date_sort": -180,
            "author_name": "Ben Sira (Jerusalem, early 2nd century BCE; Genizah copy)",
            "source_url": f"{CUDL_VIEW}{ID_314}",
            "critical_edition": "S. Schechter and C. Taylor, The Wisdom of Ben Sira (Cambridge, 1899)",
            "translator_name": "C. Taylor (1899)",
            "original_lang_label": "Hebrew · Schechter's text (1899)",
            "original_lang_code": "hbo",
            "edition_label": "",
            "search_terms": ("ben sira sirach ecclesiasticus wisdom of ben sira wisdom of jesus son of sirach hebrew "
                             "cairo genizah manuscript b schechter taylor taylor-schechter t-s 16.314 t-s 16.315 "
                             "simon the high priest simon son of johanan praise of the fathers o give thanks his "
                             "mercy endureth for ever sons of zadok thanksgiving acrostic wisdom poem apocrypha "
                             "deuterocanonical second temple"),
            "description": ("The Hebrew of Ben Sira (Ecclesiasticus) on the last three leaves of Genizah "
                            "manuscript B in Cambridge University Library, chapters 49:12 to 51:30: each page on "
                            "the library's photograph with Schechter's Hebrew text line by line and Charles "
                            "Taylor's English of 1899."),
        },
        "texts": [{
            "id": SLUG, "slug": SLUG, "order": 1, "title": TITLE,
            "author_id": "ben-sira", "language": "Hebrew", "era": "Second Temple",
            "tradition": "jewish", "category": "sacred-text",
            "date_approx": "composed early 2nd century BCE; this copy 10th century CE (library catalogue)",
            "century": -2,
            "source": ROW_SOURCE,
            "description": DESCRIPTION,
            "themes": ["ben-sira", "sirach", "wisdom", "cairo-genizah", "second-temple", "high-priest",
                       "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": captions},
        }],
        "authors": [{
            "id": "ben-sira",
            "name": "Ben Sira (Simon son of Jesus son of Eleazar son of Sira)",
            "dates": "early 2nd century BCE",
            "century": -2, "era": "Second Temple", "tradition": "jewish", "language": "Hebrew",
            "bio": ("A teacher of wisdom in Jerusalem whose book, written in Hebrew early in the second century "
                    "BCE, is known in the Greek Bible as Sirach or Ecclesiasticus. The subscription of Genizah "
                    "manuscript B names him \"Simon, son of Jesus, son of Eleazar, son of Sira\"."),
        }],
    }
    COLL.parent.mkdir(parents=True, exist_ok=True)
    COLL.write_text(json.dumps(coll, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    total = sum(r["bytes"] for r in record.values())
    n_lines = sum(s[6] for s in SECTIONS)
    print(f"{KEY}: 1 entry, {len(secs)} sections, {n_lines} lines, {len(record)} images ({total / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
