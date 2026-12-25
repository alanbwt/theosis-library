#!/usr/bin/env python3
"""import_damascus_document.py: the Damascus Document in its two Cairo Genizah manuscripts.

Collection key: damascus-document. Three entries, 20 sections, 20 photographs:

  verified-damascus-document-ms-a-admonition   MS A (T-S 10K6), pages 1-8    8 sections (one per page)
  verified-damascus-document-ms-a-laws         MS A (T-S 10K6), pages 9-16   8 sections (one per page)
  verified-damascus-document-ms-b              MS B (T-S 16.311), pages 19-20   4 sections (half pages)

Chain of evidence
-----------------
PHOTOGRAPHS. Cambridge University Library, Cambridge Digital Library (Cairo Genizah collection):
  T-S 10K6   https://cudl.lib.cam.ac.uk/view/MS-TS-00010-K-00006   (8 leaves; canvases 1r..8v = pages 1-16)
  T-S 16.311 https://cudl.lib.cam.ac.uk/view/MS-TS-00016-00311     (1 leaf; canvases 1r, 1v = pages 19, 20)
The IIIF manifests are cached in data/sources/damascus-document/cudl/. Each image is one IIIF region
request to the library's image service (https://images.lib.cam.ac.uk/iiif/<id>.jp2/<x,y,w,h>/<size>/0/
default.jpg), cut to the leaf with a narrow border, long side at most 2,000 px, saved as the server sent
it. The regions (full-resolution pixels) are the table IMAGES below; they were found with a mask of the
blue background and checked by eye on a contact sheet. The single tall leaf of MS B (35 and 34 lines)
is given as two images a page so that its small script can be read.

MAPPING (documentary, then read by eye). Schechter's edition numbers the pages of the manuscripts
themselves: "TEXT A extending from page 1 to 16 (inclusive) consists of eight leaves, or sixteen pages ...
TEXT B, covering pages 19 and 20, consists of one leaf, or two pages" (Introduction, pp. ix-x). His
English marks every manuscript line with a bar and numbers the lines in the margin; the Hebrew
transcription is keyed to the same pages ("columns" 1-16, 19, 20) and lines. So page n of T-S 10K6 is
canvas n of the library's photographs (folio (n+1)/2, recto for odd n), and pages 19 and 20 are the two
sides of T-S 16.311. Every image was then opened and read: the first and last words of the page (or
half page) and the number of lines, against the Hebrew. What was seen is recorded per section in
SECTIONS[...]["checked"] and published in scan_note.

HEBREW. ETCBC dss Text-Fabric dataset tf/2.0 (github.com/ETCBC/dss, pinned commit, CC BY-NC 4.0), scroll
"CD": the transcription of M. G. Abegg Jr., J. E. Bowley and E. M. Cook, 6,113 words, each with its
page and line. Read with the Text-Fabric reader of scripts/import_qumran_1qphab.py. The words of CD
are cached in data/sources/damascus-document/etcbc_cd_words.json; if that file is absent the importer
downloads the seven feature files into data/sources/damascus-document/etcbc/ and rebuilds it.
(Sefaria has no Damascus Document and the Hebrew Wikisource page is empty; checked 2026-12-24.)

ENGLISH. S. Schechter, Documents of Jewish Sectaries, vol. 1: Fragments of a Zadokite Work (Cambridge:
University Press, 1910), pp. xxxi-lvi; Internet Archive item documentsofjewis01scheuoft. Public domain
(published 1910; Schechter died in 1915). Transcribed by hand from the page images into
data/sources/damascus-document/schechter1910/schechter1910_translation.txt (conventions in its header),
then compared word by word, both ways, with the OCR of that item and of the item
SchechterFragmentsOfAZadokiteWork1910 (also kept there): no difference remained other than OCR noise.

Lines left out (table OMITTED): four Hebrew lines at the torn feet of pages 13-16 for which Schechter
has no English. Nothing else is left out; the importer asserts that the English and Hebrew line numbers
of every page are otherwise the same.

Re-runnable:  python3 scripts/import_damascus_document.py [--force-images]
"""
import argparse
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_qumran_1qphab as qp  # noqa: E402  (shared Text-Fabric reader and Hebrew rendering)

ROOT = Path(__file__).resolve().parent.parent
KEY = "damascus-document"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
CUDL_DIR = SRC / "cudl"
TF_DIR = SRC / "etcbc"
WORDS_CACHE = SRC / "etcbc_cd_words.json"
ENGLISH = SRC / "schechter1910" / "schechter1910_translation.txt"
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (static reference library builder; python-urllib)"

SCROLL = "CD"
ETCBC_COMMIT = qp.ETCBC_COMMIT
ETCBC_RAW = f"https://raw.githubusercontent.com/ETCBC/dss/{ETCBC_COMMIT}/tf/2.0/"

A_ID = "MS-TS-00010-K-00006"
B_ID = "MS-TS-00016-00311"
CUDL_VIEW = "https://cudl.lib.cam.ac.uk/view/"
CUDL_MANIFEST = "https://cudl.lib.cam.ac.uk/iiif/"
CUDL_IMAGES = "https://images.lib.cam.ac.uk/iiif/"
ARK = {A_ID: "https://resolver.ark.lib.cam.ac.uk/ark:/12090/cula/1k4z6qq7r",
       B_ID: "https://resolver.ark.lib.cam.ac.uk/ark:/12090/cula/vkjjfzd7n"}
IA_ITEM = "https://archive.org/details/documentsofjewis01scheuoft"
IA_ITEM_2 = "https://archive.org/details/SchechterFragmentsOfAZadokiteWork1910"
MAX_SIDE = 2000

# The library's own statement of terms, as carried in the "attribution" of both IIIF manifests.
CUL_TERMS = ("Provided by Cambridge University Library. Cambridge University Library This image may be used in "
             "accord with fair use and fair dealing provisions, including teaching and research. If you wish to "
             "reproduce it within publications or on the public web, please contact genizah@lib.cam.ac.uk. This "
             "metadata is published free of restrictions, under the terms of the Creative Commons CC0 1.0 "
             "Universal Public Domain Dedication.")

# ---------------------------------------------------------------------------
# Photographs: file -> library item, canvas number, folio, IIIF region (x, y, w, h in full-size pixels)
# ---------------------------------------------------------------------------
IMAGES = OrderedDict([
    ("cd-a-p01.jpg", (A_ID, 1, "1r", (355, 217, 4947, 5433))),
    ("cd-a-p02.jpg", (A_ID, 2, "1v", (0, 557, 5006, 5393))),
    ("cd-a-p03.jpg", (A_ID, 3, "2r", (338, 311, 4709, 5355))),
    ("cd-a-p04.jpg", (A_ID, 4, "2v", (0, 458, 4825, 5341))),
    ("cd-a-p05.jpg", (A_ID, 5, "3r", (413, 355, 4938, 5423))),
    ("cd-a-p06.jpg", (A_ID, 6, "3v", (0, 248, 4758, 5397))),
    ("cd-a-p07.jpg", (A_ID, 7, "4r", (428, 290, 4992, 5450))),
    ("cd-a-p08.jpg", (A_ID, 8, "4v", (0, 301, 4802, 5436))),
    ("cd-a-p09.jpg", (A_ID, 9, "5r", (373, 369, 4723, 5348))),
    ("cd-a-p10.jpg", (A_ID, 10, "5v", (0, 512, 4975, 5390))),
    ("cd-a-p11.jpg", (A_ID, 11, "6r", (357, 576, 4660, 5325))),
    ("cd-a-p12.jpg", (A_ID, 12, "6v", (0, 534, 4693, 5379))),
    ("cd-a-p13.jpg", (A_ID, 13, "7r", (516, 551, 4707, 5282))),
    ("cd-a-p14.jpg", (A_ID, 14, "7v", (0, 557, 4871, 5288))),
    ("cd-a-p15.jpg", (A_ID, 15, "8r", (420, 437, 4627, 5272))),
    ("cd-a-p16.jpg", (A_ID, 16, "8v", (0, 507, 4641, 5300))),
    # MS B: whole leaf 1r = (761, 234, 5138, 8381), 1v = (584, 454, 5123, 8337); each cut in two between
    # lines 18/19 (page 19) and 17/18 (page 20), the two halves sharing a strip 77 and 76 px high.
    ("cd-b-p19-upper.jpg", (B_ID, 1, "1r", (761, 234, 5138, 4338))),
    ("cd-b-p19-lower.jpg", (B_ID, 1, "1r", (761, 4495, 5138, 4120))),
    ("cd-b-p20-upper.jpg", (B_ID, 2, "1v", (584, 454, 5123, 4282))),
    ("cd-b-p20-lower.jpg", (B_ID, 2, "1v", (584, 4660, 5123, 4131))),
])

FOLIO_WORDS = {"r": "recto", "v": "verso"}

# ---------------------------------------------------------------------------
# Hebrew lines that are not shown, each with its reason (page, line) -> reason
# ---------------------------------------------------------------------------
OMITTED = {
    (13, 23): ("The transcription's line 23 stands wholly inside square brackets (the editors' restoration); "
               "Schechter has no English for it (his note: \"Only a few letters giving no words remain of l. 22, "
               "whilst l. 23 is entirely missing\"). It is left out here."),
    (14, 23): ("For line 23 the transcription reads a single letter between gaps and Schechter prints no English "
               "(his note: \"Line 23 is entirely missing\"). It is left out here."),
    (15, 19): ("The transcription's line 19 is a gap in which no letter is read, and Schechter's English ends "
               "with line 18 (his note: \"The last six lines are entirely missing\"). It is left out here."),
    (16, 20): ("The transcription's line 20 (two doubtful letters, then the editors' restoration in square "
               "brackets) has no English in Schechter, whose page ends with line 19 (his note: \"The last lines "
               "are entirely missing\"). It is left out here."),
}

# Remarks on single lines, added to the scan note of their section.
LINE_REMARKS = {
    (14, 6): ("Schechter prints the margin number 6 but no bar before the English of line 6; the line is begun "
              "here at \"third\", which renders the first word of the Hebrew line (שלושתם)."),
}

# ---------------------------------------------------------------------------
# Sections: what is on each photograph and what was read on it
# ---------------------------------------------------------------------------
# id, page, (first line, last line), image, contents, checked
SECTIONS = [
    ("1", 1, (1, 21), "cd-a-p01.jpg",
     "exhortation to all who know righteousness; the remnant, the root of planting and the teacher of "
     "righteousness; the man of scoffing",
     "the stamp of the University Library and the shelfmark T-S 10K6 stand at the top; 21 lines; line 1, set "
     "in from the right margin, begins ועתה שמעו כל יודעי צדק ובינו במעשי; line 11 (ויקם להם מורה צדק) has a "
     "blank space before its last word; line 21 ends לריב עם ויחר אף."),
    ("2", 2, (1, 21), "cd-a-p02.jpg",
     "God's anger with those who turn from the way; \"hearken unto me, ye children\"; the fall of the "
     "Watchers of heaven",
     "21 lines; line 1 begins אל בעדתם להשם את כל המונם; lines 3 and 12 have a blank space in mid line and "
     "line 14 (ועתה בנים שמעו לי) is indented; line 21 ends עד אשר חרה אפו בם."),
    ("3", 3, (1, 21), "cd-a-p03.jpg",
     "from the sons of Noah to the kings of Israel; the covenant with those who held fast; the sure house "
     "in Israel",
     "the pencilled folio number 2 stands at the top; 21 lines; line 1, set in from the right margin, begins "
     "בה תעי בני נח ומשפחותיהם; line 21 ends לאמר הכהנים והלוים ובני; the stamp of the University Library is "
     "below the text."),
    ("4", 4, (1, 21), "cd-a-p04.jpg",
     "the sons of Zadok; the three nets of Belial; the builders of the wall; against taking two wives",
     "21 lines; line 1 begins צדוק אשר שמרו את משמרת מקדשו; line 21 ends זכר ונקבה ברא אותם."),
    ("5", 5, (1, 21), "cd-a-p05.jpg",
     "David and the sealed Book of the Law; the defiling of the sanctuary; Moses and Aaron, Yochaneh and "
     "his brother",
     "the pencilled folio number 3 stands at the top; 21 lines; line 1 begins ובאי התבה שנים שנים באו אל "
     "התבה; line 19 is a short line and line 20 (ובקץ חרבן הארץ) is indented; line 21 ends ביד משה וגם."),
    ("6", 6, (1, 21), "cd-a-p06.jpg",
     "the well and the Lawgiver; the duties of those brought into the new covenant in the land of Damascus",
     "21 lines; line 1 begins במשיחו הקודש וינבאו שקר; the words הברית החדשה בארץ דמשק close line 19; line "
     "21 ends ולדרוש איש את שלום."),
    ("7", 7, (1, 21), "cd-a-p07.jpg",
     "the duties, continued; those who walk in the perfection of holiness; the camps; the words of Isaiah "
     "and of Amos; the sceptre",
     "the pencilled folio number 4 stands at the top; 21 lines; line 1 begins אחיהו ולא ימעל איש בשאר בשרו; "
     "line 21 ends בקץ הפקודה הראשון and stops short of the left margin."),
    ("8", 8, (1, 21), "cd-a-p08.jpg",
     "the princes of Judah; the head of the kings of Javan; the builders of the wall; all the men who "
     "entered the new covenant in the land of Damascus",
     "21 lines; line 1 begins והנסוגים הסגירו לחרב וכן משפט; line 21 ends בברית החדשה בארץ דמשק. Schechter "
     "notes that the manuscript breaks off after this line."),
    ("9", 9, (1, 23), "cd-a-p09.jpg",
     "laws on devoting a man to death, vengeance and reproof, oaths, lost property and witnesses",
     "the pencilled folio number 5 stands at the top; 23 lines; line 1 begins כל אדם אשר יחרים אדם מאדם; "
     "the ink of lines 22-23 is faint; line 23 ends הטהרה ואל יקובל."),
    ("10", 10, (1, 23), "cd-a-p10.jpg",
     "witnesses and judges; cleansing in water; the Sabbath",
     "23 lines; line 1 begins עיד לשופטים להמית על פיהו; line 4 (וזה סרך לשפטי העדה) is indented; line 23 "
     "ends כי אם היה במחנה."),
    ("11", 11, (1, 23), "cd-a-p11.jpg",
     "the Sabbath, continued; offerings sent to the altar; the house of worship",
     "the pencilled folio number 6 and the shelfmark T-S 10K6 stand at the top; 23 lines; line 1 begins "
     "בדרך וירד לרחוץ ישתה על עומדו; line 23 (יתקדם או יתאחר ...) runs along a row of holes at the foot."),
    ("12", 12, (1, 23), "cd-a-p12.jpg",
     "the city of the sanctuary; the Sabbath; unclean things; the settlement of the cities of Israel and of "
     "the camps",
     "23 lines; line 1 begins קודש הוא אל ישכב איש עם אשה; line 23, its first words broken by a row of holes, "
     "ends עד עמוד משוח אהרן; the stamp of the University Library is at the foot."),
    ("13", 13, (1, 22), "cd-a-p13.jpg",
     "the groups of ten and the priest learned in the Book of the Hagu; the Censor of the camp",
     "the pencilled folio number 7 stands at the top; line 1 begins וישראל עד עשרה אנשים למועט; lines 1-15 "
     "run the width of the page; the lower corners of the leaf are torn off, so that lines 16-21 are broken "
     "at the sides (line 20 reads וזה מושב המחנות in the middle of the page) and of line 22 only traces stand "
     "at the torn edge; the leaf is mounted on a grey backing."),
    ("14", 14, (1, 22), "cd-a-p14.jpg",
     "the settlement of all the camps; priests, Levites, the children of Israel and the proselyte; the "
     "Censor of all the camps; the wages given for the poor",
     "line 1 begins אשר לא באו מיום סור אפרים מעל יהודה; line 6 begins שלושתם והגר רביע; the foot of the "
     "leaf is torn: from line 18 (וזה פרוש) down only the middle of each line stands, the last of them at "
     "the torn edge."),
    ("15", 15, (1, 18), "cd-a-p15.jpg",
     "oaths; the oath of the covenant taken before the Censor",
     "the pencilled folio number 8 stands at the top; line 1 is faint (... וגם באלף ולמד וגם באלף ודלת כי אם "
     "שבועת ...); lines 1-8 run the width of the page; from line 9 (משה עם ישראל) the paper is broken into "
     "patches, and the foot of the leaf is gone, the last traces of writing standing at the lower left."),
    ("16", 16, (1, 19), "cd-a-p16.jpg",
     "the oath to return to the Law of Moses; the Book of the Divisions of the Seasons; oaths, vows and "
     "gifts to the altar",
     "the stamp of the University Library is at the top; line 1 begins עמכם ברית ועם כל ישראל על כן יקום "
     "האיש; lines 1-8 run the width of the page; from line 9 the paper has holes, and below line 15 only the "
     "right-hand ends of the lines stand, down to the torn edge."),
    ("19a", 19, (1, 18), "cd-b-p19-upper.jpg",
     "Text B, running beside page 7 (from the end of line 5) and page 8: the words of Zechariah and of "
     "Ezekiel; the princes of Judah",
     "the shelfmark T-S 16.311 and the library stamp stand at the top; line 1 begins נאמנות להם לחיותם "
     "לאלפי דורות; the second half of line 2 (ואם מחנות ישבו) is written a little higher than the first; "
     "line 18, the last on this image, begins ונקום ונטור איש לאחיהו."),
    ("19b", 19, (19, 35), "cd-b-p19-lower.jpg",
     "Text B: the head of the kings of Javan; the builders of the wall; those who turned from the new "
     "covenant in the land of Damascus",
     "17 lines; line 19, the first on this image, begins בשאר בשרו ויגשו לזמה (the tails of letters of line "
     "18 show at the upper edge); line 24 begins מלכי יון; "
     "line 34 begins החדשה בארץ דמשק; line 35 begins לא יחשבו בסוד עם and its last words are struck "
     "through; a piece is torn out of the lower edge below it and the shelfmark is pencilled at the lower "
     "right."),
    ("20a", 20, (1, 17), "cd-b-p20-upper.jpg",
     "Text B: from the gathering in of the only teacher until the Anointed from Aaron and from Israel; the "
     "man expelled from the congregation; about forty years",
     "the library stamp stands at the top; line 1 reads ... מורה היחיד עד עמוד משיח מאהרן ומישראל, with וכן "
     "המשפט at its left end; words are struck through at the end of line 5 and the start of line 6; line 17, "
     "the last on this image, begins מוכיח בצדק (the tops of letters of line 18 show at the lower edge)."),
    ("20b", 20, (18, 34), "cd-b-p20-lower.jpg",
     "Text B: the book of remembrance; the house of Peleg; those who hold fast to these laws and listen to "
     "the teacher of righteousness",
     "17 lines; line 18, the first on this image, begins אל רעהו; the ink of the first ten lines is faded in "
     "places; line 34 ends כי חסו בשם קדשו; a piece is torn out of the lower edge below it and the shelfmark "
     "T-S 16.311 is pencilled at the lower right."),
]

ENTRIES = [
    {
        "slug": f"{PREFIX}ms-a-admonition",
        "order": 1,
        "title": "The Damascus Document, Genizah manuscript A: the Admonition (pages 1-8)",
        "sections": ["1", "2", "3", "4", "5", "6", "7", "8"],
        "ms": "A",
        "description": ("The Admonition of the Damascus Document, pages 1-8 of the tenth-century Cairo Genizah "
                        "manuscript T-S 10K6: each page on Cambridge University Library's photograph, with its "
                        "Hebrew line by line and Solomon Schechter's English of 1910."),
    },
    {
        "slug": f"{PREFIX}ms-a-laws",
        "order": 2,
        "title": "The Damascus Document, Genizah manuscript A: the Laws (pages 9-16)",
        "sections": ["9", "10", "11", "12", "13", "14", "15", "16"],
        "ms": "A",
        "description": ("The Laws of the Damascus Document, pages 9-16 of the Cairo Genizah manuscript T-S 10K6: "
                        "oaths, witnesses, judges, the Sabbath, the camps and their Censor, each page on "
                        "Cambridge University Library's photograph with its Hebrew and Schechter's English "
                        "of 1910."),
    },
    {
        "slug": f"{PREFIX}ms-b",
        "order": 3,
        "title": "The Damascus Document, Genizah manuscript B (pages 19-20)",
        "sections": ["19a", "19b", "20a", "20b"],
        "ms": "B",
        "description": ("The second Genizah manuscript of the Damascus Document, the single leaf T-S 16.311: "
                        "another form of the end of the Admonition, shown in four half-page photographs with "
                        "its Hebrew line by line and Schechter's English of 1910."),
    },
]


# ---------------------------------------------------------------------------
# Fetching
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
    for name, (item, canvas_no, folio, (x, y, w, h)) in IMAGES.items():
        label, service, cw, ch = service_of(item, canvas_no)
        assert label == folio, (name, label, folio)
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
        record[name] = {"item": item, "canvas": folio, "service": service, "region": [x, y, w, h],
                        "px": px, "bytes": out.stat().st_size}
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
# Hebrew
# ---------------------------------------------------------------------------
def load_cd_words():
    if WORDS_CACHE.exists():
        words = json.loads(WORDS_CACHE.read_text(encoding="utf-8"))
    else:
        TF_DIR.mkdir(parents=True, exist_ok=True)
        for f in qp.TF_FEATURES:
            p = TF_DIR / f"{f}.tf"
            if not p.exists() or p.stat().st_size < 100:
                p.write_bytes(fetch(ETCBC_RAW + f + ".tf"))
                time.sleep(1)
        words = [list(w) for w in qp.load_words(SCROLL, TF_DIR)]
        WORDS_CACHE.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    assert len(words) == 6113, len(words)
    return words


def tidy_hebrew(s):
    s = html.escape(s, quote=False)
    s = s.replace("{ }", "{…}")
    s = re.sub(r"(?<!\{)\{ ", "{", s)                         # { x } -> {x}  (removed by the editors)
    s = re.sub(r" \}(?!\})", "}", s)
    s = re.sub(r"\(&lt;\s*(.*?)\s*&gt;\)", r"&lt;\1&gt;", s)  # (< y >) -> <y>  (corrected by the editors)
    s = re.sub(r"\(\s+([^()]*?)\s+\)", r"(\1)", s)            # ( a ) -> (a)   (alternative reading)
    return s


def hebrew_pages():
    pages = OrderedDict()
    for _s0, c, ln, f, a in load_cd_words():
        pages.setdefault(c, OrderedDict()).setdefault(ln, []).append((f, a))
    out = OrderedDict()
    for c, lines in pages.items():
        out[c] = OrderedDict((ln, tidy_hebrew(qp.line_text(ws))) for ln, ws in sorted(lines.items()))
    return out


# ---------------------------------------------------------------------------
# English
# ---------------------------------------------------------------------------
MARK = re.compile(r"\{(\d+)\}")


def english_pages():
    """-> {page: OrderedDict(line -> raw text)} from the hand transcription."""
    raw, cur = OrderedDict(), None
    for ln in ENGLISH.read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "):
            ms, page = ln[3:].split()
            cur = int(page)
            assert (ms == "A") == (cur <= 16), ln
            raw.setdefault(cur, [])
            continue
        if ln.startswith("#") or cur is None:
            continue
        raw[cur].append(ln)
    out = OrderedDict()
    for page, lines in raw.items():
        parts = MARK.split(" ".join(lines))
        assert not parts[0].strip(), (page, "text before the first line number")
        rows = OrderedDict()
        for i in range(1, len(parts), 2):
            rows[int(parts[i])] = re.sub(r"\s+", " ", parts[i + 1]).strip()
        assert list(rows) == list(range(1, len(rows) + 1)), (page, list(rows))
        out[page] = rows
    return out


def render_english_line(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"_(.+?)_", r"<em>\1</em>", t)
    t = re.sub(r"\.{3,}(\s+\.{3,})+|\.{4,}", " . . . . . . ", t)   # a printed row of dots (unread words)
    t = re.sub(r"(?<!\.)\.{3}(?!\.)", " ... ", t)           # the shorter breaks he prints as three dots
    return re.sub(r"\s+", " ", t).strip()


def render_english(rows, first, last):
    """Lines first..last of one page: <p> per Schechter paragraph, ' | ' and the line number at each line."""
    chunks = []
    for n in range(first, last + 1):
        t = rows[n]
        lead = ""
        if t.startswith("¶"):
            lead, t = "¶", t[1:].lstrip()
        bar = "" if n == first else " | "
        chunks.append(f"{lead}{bar}<sup>{n}</sup>{render_english_line(t)}")
    body = "".join(chunks)
    paras = [re.sub(r"^\s*\|\s*", "", p).strip() for p in body.split("¶")]
    return "".join(f"<p>{p}</p>" for p in paras if p)


# ---------------------------------------------------------------------------
# Texts of the entries
# ---------------------------------------------------------------------------
SIGLA = ("In the Hebrew, square brackets [ ] enclose letters supplied by the modern editors where the paper is "
         "torn or the ink gone, and … marks a gap; a dot under a letter marks a doubtful reading; { } encloses "
         "letters the editors delete and &lt; &gt; letters they correct; {{ }} marks words cancelled by the scribe, "
         "⟨ ⟩ letters written above the line, ⟪ ⟫ a correction by an early hand and ( ) an alternative reading.")

INTRO_WORK = (
    "<p>The Damascus Document is a Hebrew work of a Jewish covenant community of the Second Temple period. It "
    "takes its modern name from \"the new covenant in the land of Damascus\" of which it speaks (page 6 line "
    "19, page 8 line 21, page 19 lines 33-34, page 20 line 12). Its first part, the Admonition, reads the "
    "history of Israel as a lesson for \"all who entered into the covenant\" and tells of a remnant, a "
    "\"teacher of righteousness\" and their opponents; its second part, the Laws, gives the community's "
    "rules on oaths, witnesses, judges, the Sabbath, purity, and the ordering of the \"camps\" under an "
    "overseer, whom Schechter calls the Censor.</p>"
    "<p>The work was unknown until Solomon Schechter found two medieval copies of it among the manuscripts of "
    "the Cairo Genizah now in Cambridge University Library (the Taylor-Schechter Collection) and published them "
    "in 1910 as <em>Fragments of a Zadokite Work</em>. Manuscript A (T-S 10K6) has eight paper leaves, sixteen "
    "pages, and is dated by the library to the tenth century; manuscript B (T-S 16.311) is a single tall leaf, "
    "which Schechter thought \"perhaps\" of the eleventh or twelfth century and which gives another form of "
    "the end of the Admonition. Schechter numbered the pages of A 1-16 and the two pages of B 19 and 20; there "
    "are no pages 17 and 18. From 1947 on, fragments of ten older copies of the same work were found in Caves "
    "4, 5 and 6 at Qumran (4Q266-273, 5Q12, 6Q15), which is why the work stands with the Dead Sea Scrolls. "
    "Editors since then place pages 15-16 before page 9; here the pages keep the order of the leaves as "
    "Schechter numbered them.</p>")

INTRO_HOW = (
    "<p>Every section is one page of the manuscript (for manuscript B, half a page). The photograph is "
    "Cambridge University Library's own, from the Cambridge Digital Library. The Hebrew is the transcription of "
    "M. G. Abegg Jr., J. E. Bowley and E. M. Cook as published in the ETCBC <em>dss</em> dataset, with the "
    "manuscript's own line numbers. The English is Schechter's translation of 1910, the first ever made, which "
    "marks every line of the manuscript with a bar and its number; those numbers are kept, so each English "
    "line can be set against the Hebrew line and the line on the photograph. " + SIGLA + "</p>")

INTRO_ENTRY = {
    f"{PREFIX}ms-a-admonition": (
        "<p>This entry gives pages 1-8 of manuscript A, the Admonition, each page with 21 lines. The manuscript "
        "may have lost leaves before page 1, and Schechter notes that it breaks off after the last line of page "
        "8; the end of the Admonition survives in another form on the leaf of manuscript B (pages 19-20), which "
        "runs beside pages 7-8 and goes on beyond them.</p>"),
    f"{PREFIX}ms-a-laws": (
        "<p>This entry gives pages 9-16 of manuscript A, the Laws. Pages 9-12 have 23 lines each. The lower "
        "parts of pages 13-16 are torn away: there the Hebrew transcription fills some gaps in square brackets "
        "from what the modern editors restore, while Schechter, who had only these leaves, translated what he "
        "could read and printed rows of dots for the rest. Four lines at the torn feet of those pages (13:23, "
        "14:23, 15:19, 16:20), for which Schechter has no English, are left out; each is named in the note of "
        "its page. The manuscript breaks off at the foot of page 16.</p>"),
    f"{PREFIX}ms-b": (
        "<p>This entry gives manuscript B, one leaf written on both sides (page 19, 35 lines; page 20, 34 "
        "lines). Page 19 runs beside page 7 (from the end of line 5) and page 8 of manuscript A in a different "
        "wording; its last lines and page 20 carry the Admonition further than manuscript A does. Because the "
        "leaf is tall and its "
        "script small, each page is shown in two photographs, upper and lower half, and the text is divided "
        "with them. In Schechter's English of page 19 the italics are his: \"The italics throughout denote "
        "agreement between Text A and Text B.\"</p>"),
}

NOTES_COMMON = [
    "Schechter's English is given as he printed it in 1910 (pp. xxxi-lvi of his edition), with his own marks: a bar "
    "at each line division of the manuscript and the line numbers of his margin (here the small numbers), and an "
    "asterisk at \"words or phrases based on an emendation of the original which was evident to me\" (Preface). "
    "The paragraph breaks are his (\"The divisions into paragraphs were supplied by me\"); his paragraph numerals, "
    "footnote numbers and notes are not reproduced. His rows of dots, of varying length, for words he could not "
    "read are shown at one length.",
    "Because English word order differs from Hebrew, a word or two of the English can stand on the other side of "
    "a line number or page break from its Hebrew; the first English word of page 8 (\"visitation\"), for "
    "instance, renders a word of the last line of page 7.",
    "Schechter translated his own reading of the leaves. The Hebrew shown is a modern transcription, which reads "
    "some damaged words differently and restores others in square brackets; the bracketed restorations have no "
    "counterpart in Schechter's English.",
    "Schechter's own \"Additions and Corrections to Translation and Notes\" (p. lix) are not worked into the "
    "text. Two of them touch the translation: at page 2 line 10 he reports the suggestion that the Hebrew there "
    "\"has to be translated until that\", and at page 6 line 2 he corrects the Hebrew to read \"and He raised "
    "up\" where the translation prints \"And He took\".",
]

NOTES_ENTRY = {
    f"{PREFIX}ms-a-admonition": [],
    f"{PREFIX}ms-a-laws": [
        "Pages 13-16: Schechter describes them as \"badly mutilated, both on the edges and at the bottom of the "
        "page\" (Introduction, p. ix). The Hebrew lines 13:23, 14:23, 15:19 and 16:20 of the transcription are "
        "left out because Schechter has no English for them; see the notes of those pages.",
    ],
    f"{PREFIX}ms-b": [
        "Schechter's note on page 19 line 35 says that the last word translated there \"is followed by\" two "
        "words \"which are both cancelled\"; the transcription shows them inside {{ }}, and on the photograph they "
        "are struck through.",
        "Cambridge University Library's catalogue describes the leaf as having \"two columns labelled 18 and "
        "19\" and gives its layout as \"34 lines (recto); 35 lines (verso)\". Schechter and the Hebrew "
        "transcription number the two pages 19 and 20, and on the library's photographs the side labelled 1r "
        "(page 19) has 35 lines and the side labelled 1v (page 20) has 34.",
    ],
}

SCAN_SOURCE = (f"Cambridge University Library, Cambridge Digital Library (Cairo Genizah collection): T-S 10K6, "
               f"{CUDL_VIEW}{A_ID} ({ARK[A_ID]}), and T-S 16.311, {CUDL_VIEW}{B_ID} ({ARK[B_ID]}); IIIF manifests "
               f"{CUDL_MANIFEST}{A_ID} and {CUDL_MANIFEST}{B_ID}; image service {CUDL_IMAGES}")
SCAN_LICENSE = ("As stated by Cambridge University Library in the IIIF manifests of both items: \"" + CUL_TERMS +
                "\" The photographs are shown here, with credit to Cambridge University Library, in a "
                "non-commercial reference library for teaching and research; the library's terms ask to be "
                "contacted about reproduction on the public web.")
SCAN_MANUSCRIPT = {
    "A": ("Cambridge University Library, Taylor-Schechter Genizah Collection, T-S 10K6: manuscript A of the "
          "Damascus Document, paper, 8 leaves (16 pages), 10th century (library catalogue); from the Cairo "
          "Genizah, given by Solomon Schechter and Charles Taylor in 1898"),
    "B": ("Cambridge University Library, Taylor-Schechter Genizah Collection, T-S 16.311: manuscript B of the "
          "Damascus Document, paper, 1 leaf (2 pages), 35 x 21 cm; no date in the library catalogue, \"perhaps "
          "the 11th or 12th century\" according to Schechter (1910); from the Cairo Genizah, given by Solomon "
          "Schechter and Charles Taylor in 1898"),
}
SCAN_MAPPING = {
    "A": ("Documentary, then read by eye. Schechter's edition numbers the pages of the manuscript itself (\"TEXT "
          "A extending from page 1 to 16 (inclusive) consists of eight leaves, or sixteen pages\", Introduction, "
          "p. ix), his English numbers every line of each page, and the Hebrew transcription is keyed to the "
          "same pages and lines. Page n is therefore the n-th photograph of T-S 10K6 in the Cambridge Digital "
          "Library (folios 1r to 8v). Each photograph was cut to the leaf (IIIF region in the importer) and then "
          "opened and read: the first and last words of the page and its number of lines, against the Hebrew. "
          "What was read is recorded in each section's note."),
    "B": ("Documentary, then read by eye. Schechter: \"TEXT B, covering pages 19 and 20, consists of one leaf, or "
          "two pages\" (Introduction, p. x); the Hebrew transcription is keyed to the same pages and lines. The "
          "side labelled 1r in the Cambridge Digital Library is page 19 and the side labelled 1v is page 20, "
          "as the first and last lines read on the photographs show. Each side is given as two images, cut in "
          "the space between two lines (after line 18 on page 19, after line 17 on page 20; IIIF regions in the "
          "importer), and the text is divided at the same line. On every image the first and last lines and the "
          "number of lines were read against the Hebrew; this is recorded in each section's note."),
}
ORIGINAL_SOURCE = (f"ETCBC dss Text-Fabric dataset tf/2.0 (github.com/ETCBC/dss, commit {ETCBC_COMMIT}), scroll CD "
                   f"(the Cairo Damascus Document, pages 1-16, 19 and 20), from the transcriptions of M. G. Abegg "
                   f"Jr., J. E. Bowley and E. M. Cook")
TRANSLATION_SOURCE = ("S. Schechter, Documents of Jewish Sectaries, vol. 1: Fragments of a Zadokite Work, edited from "
                      "Hebrew manuscripts in the Cairo Genizah collection now in the possession of the University "
                      "Library, Cambridge, and provided with an English translation, introduction and notes "
                      f"(Cambridge: University Press, 1910), pp. xxxi-lvi; Internet Archive, {IA_ITEM}; transcribed "
                      "by hand from the page images and compared with the OCR of that item and of "
                      f"{IA_ITEM_2}")
TRANSLATION_LICENSE = ("Public domain: published in Cambridge in 1910; Solomon Schechter died in 1915")
ROW_SOURCE = ("Cambridge University Library photographs of {shelf} (Cambridge Digital Library) + ETCBC dss "
              "transcription of CD (Abegg, Bowley, Cook; CC BY-NC 4.0) + English of S. Schechter, Fragments of a "
              "Zadokite Work (1910), public domain")


def folio_words(folio):
    return f"folio {folio[:-1]} {FOLIO_WORDS[folio[-1]]}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force-images", action="store_true", help="fetch every image again")
    args = ap.parse_args()

    heb = hebrew_pages()
    eng = english_pages()
    assert list(heb) == list(range(1, 17)) + [19, 20], list(heb)
    assert sorted(eng) == list(heb), sorted(eng)

    # English and Hebrew line numbers must agree on every page, apart from the OMITTED lines
    for page in heb:
        shown = [n for n in heb[page] if (page, n) not in OMITTED]
        e_lines = [n for n, t in eng[page].items() if t.replace("¶", "").strip()]
        e_empty = [n for n, t in eng[page].items() if not t.replace("¶", "").strip()]
        assert e_lines == shown, (page, e_lines, shown)
        assert all((page, n) in OMITTED for n in e_empty), (page, e_empty)
    for (page, n) in OMITTED:
        assert n == max(heb[page]), (page, n)
    covered = {}
    for sid, page, (a, b), _img, _c, _chk in SECTIONS:
        covered.setdefault(page, []).extend(range(a, b + 1))
    for page in heb:
        assert covered[page] == [n for n in heb[page] if (page, n) not in OMITTED], (page, covered[page])

    record = build_images(args.force_images)
    by_id = {s[0]: s for s in SECTIONS}
    rows, written = [], []
    for e in ENTRIES:
        ms = e["ms"]
        item = A_ID if ms == "A" else B_ID
        shelf = "T-S 10K6" if ms == "A" else "T-S 16.311"
        secs, files, captions = [], [], []
        for sid in e["sections"]:
            _sid, page, (a, b), img, contents, checked = by_id[sid]
            _item, canvas_no, folio, _region = IMAGES[img]
            assert _item == item
            lines = [n for n in range(a, b + 1)]
            original = "<br>".join(f"<sup>{n}</sup>{heb[page][n]}" for n in lines)
            text = render_english(eng[page], a, b)
            where = f"{shelf}, {folio_words(folio)}"
            half = ""
            if ms == "B":
                half = ", upper half" if a == 1 else ", lower half"
            ref = (f"Damascus Document (CD), manuscript {ms}, page {page}, lines {a}-{b} = {where}{half} "
                   f"({contents})")
            note = (f"Image {img}: Cambridge University Library, {where}{half} (page {page} in Schechter's "
                    f"numbering; canvas {canvas_no} of {CUDL_VIEW}{item}/{canvas_no}). Checked on the image: "
                    f"{checked}")
            for (p, n), remark in LINE_REMARKS.items():
                if p == page and a <= n <= b:
                    note += " " + remark
            for (p, n), reason in OMITTED.items():
                if p == page and n == b + 1:
                    note += " " + reason
            note += (" Page and line numbers of the Hebrew are those of the ETCBC/Abegg transcription; they are "
                     "the same as the line numbers in the margin of Schechter's English.")
            rel = f"{KEY}/{img}"
            secs.append({"section": sid, "original_ref": ref, "original_text": original, "text": text,
                         "scan_pages": [rel], "scan_note": note})
            files.append(rel)
            captions.append({"file": rel,
                             "caption": f"{shelf}, {folio_words(folio)}{half}: page {page}, lines {a}-{b} "
                                        f"(Cambridge University Library)"})
        pages_txt = "pages 1-8" if e["order"] == 1 else ("pages 9-16" if e["order"] == 2 else "pages 19-20")
        pub = {
            "id": e["slug"],
            "slug": e["slug"],
            "title": e["title"],
            "language": "Hebrew (Genizah manuscript, modern transcription) / English (S. Schechter, 1910)",
            "source": ROW_SOURCE.format(shelf=shelf),
            "description": e["description"],
            "introduction": INTRO_WORK + INTRO_ENTRY[e["slug"]] + INTRO_HOW,
            "translator_notes": NOTES_COMMON + NOTES_ENTRY[e["slug"]],
            "translation": secs,
            "verification": {
                "scan_source": SCAN_SOURCE,
                "scan_license": SCAN_LICENSE,
                "scan_manuscript": SCAN_MANUSCRIPT[ms],
                "scan_mapping": SCAN_MAPPING[ms],
                "scan_mapping_urls": [f"{CUDL_VIEW}{item}", f"{CUDL_MANIFEST}{item}", IA_ITEM],
                "scan_local_paths": files,
                "original_text_source": ORIGINAL_SOURCE,
                "original_text_license": "CC BY-NC 4.0",
                "translation_source": TRANSLATION_SOURCE,
                "translation_license": TRANSLATION_LICENSE,
                "translator": "S. Schechter (1910)",
                "verified_date": TODAY,
            },
        }
        PUB.mkdir(parents=True, exist_ok=True)
        (PUB / f"{e['slug']}.json").write_text(json.dumps(pub, ensure_ascii=False, indent=2) + "\n",
                                               encoding="utf-8")
        written.append(e["slug"])
        rows.append({
            "id": e["slug"], "slug": e["slug"], "order": e["order"], "title": e["title"],
            "author_id": "damascus-covenant-community", "language": "Hebrew", "era": "Second Temple",
            "tradition": "jewish", "category": "sacred-text",
            "date_approx": ("composed 2nd-1st century BCE; this copy 10th century CE" if ms == "A" else
                            "composed 2nd-1st century BCE; this copy perhaps 11th-12th century CE"),
            "century": -2,
            "source": ROW_SOURCE.format(shelf=shelf),
            "description": e["description"],
            "themes": ["dead-sea-scrolls", "damascus-document", "cairo-genizah", "covenant", "second-temple",
                       "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": captions},
        })
        print(f"  {e['slug']}: {len(secs)} sections, {pages_txt}, {len(files)} images")

    # no orphan published files of this key
    for f in sorted(PUB.glob(f"{PREFIX}*.json")):
        if f.stem not in written:
            f.unlink()
            print("  removed stale entry", f.name)

    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX,
            "label": "The Damascus Document (Cairo Genizah manuscripts)",
            "group": "Dead Sea Scrolls & Second Temple",
            "date_sort": -100,
            "author_name": "Second Temple covenant community (Genizah copies, 10th-12th century)",
            "source_url": f"{CUDL_VIEW}{A_ID}",
            "critical_edition": "ETCBC dss Text-Fabric transcription of CD (Abegg, Bowley, Cook)",
            "translator_name": "S. Schechter (1910)",
            "original_lang_label": "Hebrew · transcription (Abegg, ETCBC)",
            "original_lang_code": "hbo",
            "edition_label": "",
            "search_terms": ("damascus document zadokite fragments zadokite work cairo damascus cd covenant of "
                             "damascus new covenant teacher of righteousness cairo genizah schechter taylor-schechter "
                             "t-s 10k6 t-s 16.311 dead sea scrolls qumran 4q266 sons of zadok belial camps mevaqqer "
                             "censor sabbath laws admonition"),
            "description": ("The Damascus Document in its two medieval manuscripts from the Cairo Genizah, now in "
                            "Cambridge University Library: all sixteen pages of manuscript A and the leaf of "
                            "manuscript B, each page on the library's photograph with its Hebrew line by line and "
                            "Solomon Schechter's English of 1910."),
        },
        "texts": rows,
        "authors": [{
            "id": "damascus-covenant-community",
            "name": "Community of the new covenant (Damascus Document)",
            "dates": "2nd-1st century BCE",
            "century": -2, "era": "Second Temple", "tradition": "jewish", "language": "Hebrew",
            "bio": ("The Jewish covenant community of the Second Temple period that speaks in the Damascus "
                    "Document of \"the new covenant in the land of Damascus\"; copies of its book were found "
                    "in the Cairo Genizah and, later, in Qumran Caves 4, 5 and 6."),
        }],
    }
    COLL.parent.mkdir(parents=True, exist_ok=True)
    COLL.write_text(json.dumps(coll, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    n_sec = sum(len(e["sections"]) for e in ENTRIES)
    total = sum(r["bytes"] for r in record.values())
    print(f"{KEY}: {len(ENTRIES)} entries, {n_sec} sections, {len(record)} images "
          f"({total / 1e6:.1f} MB), {len(OMITTED)} Hebrew lines left out")


if __name__ == "__main__":
    main()
