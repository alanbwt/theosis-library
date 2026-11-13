#!/usr/bin/env python3
"""
import_ashoka_edicts.py -- the Edicts of Ashoka (c. 260-232 BCE), site by site, on E. Hultzsch's
collotype plates of inked impressions of the rocks and pillars (and, where a photograph of the
stone can be mapped line by line, on that photograph).

One entry per inscribed rock or pillar (Girnar, Kalsi, ...). Inside each entry, one section per edict
(or per face, where an edict runs over two faces). Each section shows Hultzsch's transliteration of
exactly the lines of that edict at that site (his line numbers), Hultzsch's English for the same
edict at that site, and the plate (or photograph) that carries those lines.

Chain of evidence
-----------------
1. ORIGINAL TEXT  E. Hultzsch, Inscriptions of Asoka. New edition. Corpus Inscriptionum Indicarum,
                  vol. I (Oxford: Clarendon Press for the Government of India, 1925).
                  Scan: archive.org item InscriptionsOfAsoka.NewEditionByE.Hultzsch (300 ppi,
                  digitized by Artur Karp, University of Warsaw; Public Domain Mark 1.0).
                  The transliteration was transcribed from the page images: the archive.org OCR
                  (HultzschCorpusAsokaSearchable_djvu.txt), which loses most diacritics, was used
                  only as a starting point; every line was read and corrected on the printed page
                  image (bands of the page cut out at 0.75 of the 300 ppi scan, doubtful letters at
                  full resolution), and the result was compared word by word with the OCR to catch
                  omissions (scratch tool qc.py; every disagreement other than OCR noise was looked
                  up on the image again). The transcriptions are kept in
                  data/sources/ashoka-edicts/proofread/<site>.txt, one block per edict, with the
                  printed pages and archive.org leaf numbers.
                  Kept as printed: Hultzsch's brackets [ ] (letters damaged or uncertain on the
                  stone), dots for lost letters, his section letters (A), (B) ..., the punctuation
                  strokes | of the Kalsi rock, and his spelling. Hultzsch's footnote numbers are left
                  out; his footnotes (alternative readings of Senart and Buhler, corrections such as
                  "read ...") are not reproduced. Wrapped lines are joined to their numbered line.
2. ENGLISH        Hultzsch's own translation in the same volume, printed after each text, read from
                  the same page images (footnote numbers left out). Section letters as printed.
3. IMAGES         a) Hultzsch's plates: collotype reproductions of inked impressions (estampages)
                     taken on the rocks and pillars for the Archaeological Survey of India (preface,
                     p. iii; postscript, p. iv). An inked impression is a direct contact copy of the
                     stone; it is labelled as such on every section. The plates are leaves of the same
                     archive.org scan, fetched at full resolution through the archive.org BookReader
                     image service, and cropped to the band that holds the edict, keeping the plate's
                     margin labels (edict numerals and line numbers).
                  b) Rummindei (Lumbini) only: a colour photograph of the inscribed pillar, Wikimedia Commons
                     'Lumbini inscription (complete)' (Photo Dharma / Charlie Phillips, CC BY 2.0), on which the
                     five lines were counted and their first and last signs read.
4. MAPPING        Edict -> lines at a site: Hultzsch's line numbers in the transcription.
                  Lines -> plate: the plate's own margin labels (Roman numeral at the first line of
                  each edict, line numbers every second line), checked on each crop by counting the
                  lines of the band against the transcription. Nothing is interpolated.

Usage:
    python3 scripts/import_ashoka_edicts.py            # build entries + scans
    python3 scripts/import_ashoka_edicts.py --force-scans
"""

import html
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None

ROOT = Path(__file__).resolve().parent.parent
KEY = "ashoka-edicts"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
LEAVES = SRC / "hultzsch" / "leaves"
PROOF = SRC / "proofread"
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
FORCE = "--force-scans" in sys.argv

IA_ID = "InscriptionsOfAsoka.NewEditionByE.Hultzsch"
IA_FILE = "HultzschCorpusAsokaSearchable"
IA_PAGE = f"https://archive.org/details/{IA_ID}"
UA = "TheosisLibrary/1.0 (non-commercial research)"

HULTZSCH = ("E. Hultzsch, Inscriptions of Asoka. New Edition (Corpus Inscriptionum Indicarum, vol. I), "
            "Oxford: Clarendon Press for the Government of India, 1925")


def leaf_url(n):
    return (f"https://ia601005.us.archive.org/BookReader/BookReaderImages.php?zip=/32/items/{IA_ID}/{IA_FILE}_jp2.zip"
            f"&file={IA_FILE}_jp2/{IA_FILE}_{n:04d}.jp2&id={IA_ID}&scale=1&rotate=0")


def leaf_view(n):
    return f"https://archive.org/details/{IA_ID}/page/n{n}/mode/1up"


def fetch_leaf(n):
    p = LEAVES / f"leaf_{n:04d}_s1.jpg"
    if not p.exists() or p.stat().st_size < 5000:
        p.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["curl", "-sL", "-m", "600", "-A", UA, "-o", str(p), leaf_url(n)], check=True)
    return p


# ---------------------------------------------------------------------------
# Plates: archive.org leaf, Hultzsch's caption, the page it faces.
# ---------------------------------------------------------------------------
PLATES = {
    "girnar-1": (138, "First and second rock-edicts: Girnar", "facing p. 4"),
    "girnar-2": (145, "Third to fifth rock-edicts: Girnar", "facing p. 10"),
    "girnar-3": (150, "Sixth to eighth rock-edicts: Girnar", "facing p. 14"),
    "girnar-4": (159, "Ninth to twelfth rock-edicts: Girnar", "facing p. 22"),
    "girnar-5": (164, "Thirteenth and fourteenth rock-edicts: Girnar", "facing p. 26"),
    "kalsi-east": (183, "Kalsi rock: East face", "facing p. 44"),
    "kalsi-south": (190, "Kalsi rock: South face / Kalsi rock: North face", "facing p. 50"),
    "dhauli-left": (245, "Dhauli rock: left column", "facing p. 94"),
    "dhauli-right": (252, "Dhauli rock: right column", "facing p. 100"),
    "topra-north": (279, "Delhi-Topra pillar: North face", "facing p. 122"),
    "topra-west": (281, "Delhi-Topra pillar: West face", "facing p. 123"),
    "topra-south": (287, "Delhi-Topra pillar: South face", "facing p. 128"),
    "topra-east": (288, "Delhi-Topra pillar: East face", "facing p. 129"),
    "topra-circular": (295, "Delhi-Topra pillar: circular inscription", "facing p. 134"),
    "rummindei": (339, "Rummindei pillar-inscription / Nigali Sagar pillar-inscription", "facing p. 164"),
    "calcutta-bairat": (351, "Calcutta-Bairat rock-inscription", "facing p. 173"),
    "rupnath": (342, "Rupnath rock-inscription", "facing p. 166"),
    "allahabad-minor": (331, "Allahabad-Kosam pillar; minor edicts", "page 159"),
    "sahasram": (347, "Sahasram rock-inscription (lower figure: from an inked estampage)", "page 170"),
    "mirath-north": (300, "Delhi-Mirath pillar: North face", "facing p. 138"),
    "mirath-west": (301, "Delhi-Mirath pillar: West face", "facing p. 139"),
    "mirath-south": (304, "Delhi-Mirath pillar: South face", "facing p. 140"),
    "araraj-east": (307, "Lauriya-Araraj pillar: East face", "facing p. 142"),
    "araraj-west": (310, "Lauriya-Araraj pillar: West face", "facing p. 144"),
    "nandangarh-east": (315, "Lauriya-Nandangarh pillar: East face", "facing p. 148"),
    "nandangarh-west": (318, "Lauriya-Nandangarh pillar: West face", "facing p. 150"),
    "rampurva-north": (321, "Rampurva pillar: North face", "facing p. 152"),
    "dhauli-middle": (238, "Dhauli rock: middle column", "facing p. 88"),
    "jaugada-1": (257, "Jaugada rock: first column", "facing p. 104"),
    "jaugada-2": (264, "Jaugada rock: second column", "facing p. 110"),
    "jaugada-3": (271, "Jaugada rock: third column", "facing p. 116"),
    "shah-left": (197, "First to eleventh rock-edicts: Shahbazgarhi, left half", "between pp. 56 and 57"),
    "shah-right": (198, "First to eleventh rock-edicts: Shahbazgarhi, right half", "between pp. 56 and 57"),
    "shah-7-12": (207, "Seventh and twelfth rock-edicts: Shahbazgarhi", "facing p. 64"),
    "shah-13-left": (212, "Thirteenth and fourteenth rock-edicts: Shahbazgarhi, left half", "between pp. 68 and 69"),
    "shah-13-right": (213, "Thirteenth and fourteenth rock-edicts: Shahbazgarhi, right half", "between pp. 68 and 69"),
    "mans-1-8": (224, "First to eighth rock-edicts: Mansehra", "facing p. 78"),
    "mans-9-11": (227, "Ninth to eleventh rock-edicts: Mansehra", "facing p. 80"),
    "mans-12": (229, "Twelfth rock-edict: Mansehra", "facing p. 81"),
    "mans-13-14": (233, "Thirteenth and fourteenth rock-edicts: Mansehra", "facing p. 84"),
}

# Photographs of the stones (Wikimedia Commons), used where the lines can be read on the photograph.
PHOTOS = {
    "lumbini": {
        "path": SRC / "photos" / "Lumbini_inscription_complete.jpg",
        "url": "https://upload.wikimedia.org/wikipedia/commons/4/43/Lumbini_inscription_%28complete%29.jpg",
        "page": "https://commons.wikimedia.org/wiki/File:Lumbini_inscription_(complete).jpg",
        "credit": "Wikimedia Commons, 'Lumbini inscription (complete)', photographs by Photo Dharma (Anandajoti Bhikkhu, Penang) "
                  "and Charlie Phillips, joined into one image",
        "license": "CC BY 2.0 (as stated on Wikimedia Commons)",
    },
}

# ---------------------------------------------------------------------------
# Sites. For each section (edict name as in the proofread file): crop = (plate, x0, y0, x1, y1) in
# full-resolution leaf pixels, and a note on what the crop shows (checked on the image).
# ---------------------------------------------------------------------------
SITES = [
    {
        "slug": "girnar",
        "proof": "girnar.txt",
        "title": "Edicts of Ashoka at Girnar: the fourteen Major Rock Edicts",
        "place": "Girnar, near Junagadh (Gujarat)",
        "script": "Brahmi",
        "date_approx": "c. 256 BCE (edicts dated 12 and 13 years after Ashoka's consecration)",
        "manuscript": "Girnar rock, near Junagadh (Gujarat): the fourteen Major Rock Edicts of Ashoka in Brahmi script, c. 256 BCE; "
                      "impressions taken for the Archaeological Survey of India and reproduced in Hultzsch 1925",
        "desc": "Ashoka's fourteen Major Rock Edicts on the Girnar rock in Gujarat (c. 256 BCE): Hultzsch's transliteration of the "
                "Prakrit text and his 1925 English, edict by edict, each with the impression of the lines that carry it.",
        "themes": ["rock-edicts", "major-rock-edicts", "kalinga"],
        "sections": {
            "I": (("girnar-1", 0, 120, 2834, 2040), "the upper band of the plate, marked I in the left margin and numbered 2 to 12 in both margins: 12 lines, as in the transcription"),
            "II": (("girnar-1", 0, 1960, 2834, 3060), "the lower band of the plate, below the ruled line, marked II and numbered 2 to 8: 8 lines"),
            "III": (("girnar-2", 300, 330, 4342, 1140), "the top band of the plate, marked III and numbered 2 to 6: 6 lines"),
            "IV": (("girnar-2", 300, 1060, 4342, 2440), "the middle band, between the ruled lines, marked IV and numbered 2 to 12: 12 lines"),
            "V": (("girnar-2", 200, 2380, 4342, 3300), "the lowest band, marked V and numbered 2 to 8; the broken lower edge of the rock cuts the band, and only a few letters of line 9 survive at the right; line 10 is lost"),
            "VI": (("girnar-3", 300, 560, 3826, 2160), "the upper band, marked VI and numbered 2 to 14: 14 lines"),
            "VII": (("girnar-3", 300, 1950, 3826, 2630), "the narrow band marked VII between two ruled lines (3 lines, numbered 2 in the margins); the last line of VI shows above it and the first line of VIII below"),
            "VIII": (("girnar-3", 300, 2380, 3826, 3110), "the lowest band, marked VIII and numbered 2 and 4: 5 lines"),
            "IX": (("girnar-4", 100, 480, 5313, 1620), "the top band, marked IX and numbered 2 to 8: 9 lines"),
            "X": (("girnar-4", 100, 1250, 5313, 2300), "the band in the middle of the crop, marked X in the left margin and numbered 2 and 4 (4 lines), between the ruled lines; the end of IX shows above it and the start of XI below"),
            "XI": (("girnar-4", 100, 1650, 5313, 2700), "the band in the middle of the crop, marked XI and numbered 2 and 4 (4 lines); the end of X shows above it and the start of XII below"),
            "XII": (("girnar-4", 100, 2300, 5313, 3350), "the lowest band, marked XII and numbered 2 to 8: 9 lines"),
            "XIII": (("girnar-5", 250, 330, 5905, 2300), "the upper part of the plate, marked XIII and numbered 2 to 12: the two fragments on the left (recovered pieces of the left part of the edict, the second holding the beginnings of lines 11-12) and the main surface on the right; the gap between them is the part of the rock destroyed in the nineteenth century, which Hultzsch marks with dots"),
            "XIV": (("girnar-5", 1600, 2560, 4300, 3420), "the separate band at the foot of the plate, marked XIV and numbered 2 to 6: 6 lines"),
        },
    },
    {
        "slug": "kalsi",
        "proof": "kalsi.txt",
        "title": "Edicts of Ashoka at Kalsi: the fourteen Major Rock Edicts",
        "place": "Kalsi, near Dehradun (Uttarakhand)",
        "script": "Brahmi",
        "date_approx": "c. 256 BCE (edicts dated 12 and 13 years after Ashoka's consecration)",
        "manuscript": "Kalsi rock, near Dehradun (Uttarakhand), now in an ASI shelter: the fourteen Major Rock Edicts of Ashoka in "
                      "Brahmi script, c. 256 BCE; impressions taken for the Archaeological Survey of India and reproduced in Hultzsch 1925",
        "desc": "Ashoka's fourteen Major Rock Edicts on the Kalsi rock (c. 256 BCE), with the fullest Brahmi text of Edict XIII on the "
                "conquest of Kalinga and the Greek kings: Hultzsch's transliteration and 1925 English, each edict with the impression "
                "of the lines that carry it.",
        "themes": ["rock-edicts", "major-rock-edicts", "kalinga", "greek-kings"],
        "sections": {
            "I": (("kalsi-east", 600, 350, 5850, 1360), "the top of the east face: the edict begins at the numeral I in the left margin and runs over lines 1-4 (line numbers every second line in both margins)"),
            "II": (("kalsi-east", 600, 550, 5850, 1560), "lines 4-6 of the east face, from the numeral II in the left margin (part of line 4) to the numeral III"),
            "III": (("kalsi-east", 600, 650, 5850, 1660), "lines 6-8 of the east face, from the numeral III in the left margin to the end of line 8 (the numeral IV stands at line 9)"),
            "IV": (("kalsi-east", 600, 800, 5850, 1810), "lines 9-13 of the east face, from the numeral IV to the numeral V"),
            "V": (("kalsi-east", 600, 1100, 5850, 2110), "lines 13-17 of the east face, from the numeral V to the numeral VI"),
            "VI": (("kalsi-east", 600, 1450, 5850, 2460), "lines 17-21 of the east face, from the numeral VI to the numeral VII"),
            "VII": (("kalsi-east", 600, 1650, 5850, 2660), "lines 21-22 of the east face, from the numeral VII to the numeral VIII"),
            "VIII": (("kalsi-east", 600, 1750, 5850, 2760), "lines 22-23 of the east face, from the numeral VIII to the numeral IX"),
            "IX": (("kalsi-east", 600, 1950, 5850, 2960), "lines 24-27 of the east face, from the numeral IX to the numeral X"),
            "X": (("kalsi-east", 600, 2150, 5850, 3160), "lines 27-29 of the east face, from the numeral X to the numeral XI"),
            "XI": (("kalsi-east", 600, 2300, 5850, 3310), "lines 29-30 of the east face, from the numeral XI to the numeral XII"),
            "XII": (("kalsi-east", 600, 2450, 5850, 3460), "lines 30-35 of the east face, from the numeral XII to the numeral XIII"),
            "XIII-east": (("kalsi-east", 600, 2600, 5850, 3650), "lines 35-39 at the foot of the east face, from the numeral XIII in the left margin to the last line (38 is the last number printed in the margin; line 39 is the row below it)"),
            "XIII-south": (("kalsi-south", 550, 380, 2450, 1720), "the upper part of the south-face impression, numbered 4 to 18 in both margins. The impression begins at line 4; lines 1-3, of which only the syllables [ney]u (O) ichha of line 3 survive, are not on the plate"),
            "XIV": (("kalsi-south", 550, 1500, 2450, 2250), "the lower part of the south-face impression, from the numeral XIV in the left margin (line 19) to line 23, numbered 20 and 22"),
            "elephant": (("kalsi-south", 750, 2400, 2250, 3450), "the impression of the north face (lower figure of the plate): the outline of an elephant with the word gajatame written between its legs"),
        },
    },
    {
        "slug": "dhauli",
        "proof": "dhauli.txt",
        "title": "Edicts of Ashoka at Dhauli: Rock Edicts I-X and XIV and the two Separate Edicts",
        "place": "Dhauli, near Bhubaneswar (Odisha)",
        "script": "Brahmi",
        "ref_names": {"Sep-I": "First Separate Rock Edict", "Sep-II": "Second Separate Rock Edict"},
        "date_approx": "c. 256 BCE (Rock Edicts dated 12 and 13 years after Ashoka's consecration; Separate Edicts undated)",
        "manuscript": "Dhauli rock, near Bhubaneswar (Odisha), ancient Tosali in Kalinga: Major Rock Edicts I-X and XIV and the two "
                      "Separate Rock Edicts of Ashoka in Brahmi script, in three columns; impressions taken for the Archaeological "
                      "Survey of India and reproduced in Hultzsch 1925",
        "desc": "Ashoka's rock edicts at Dhauli in Kalinga: the Major Rock Edicts I-X and XIV and the two Separate Edicts, in which "
                "he tells the officers of Tosali that all men are his children: Hultzsch's transliteration and 1925 English, each "
                "edict with the inked impression of the rock.",
        "themes": ["rock-edicts", "major-rock-edicts", "separate-edicts", "kalinga", "tosali", "justice"],
        "en_ref": {"proof": "jaugada.txt", "place": "Jaugada", "joint": True},
        "en_notes": {"I": ("Hultzsch prints no English for the Dhauli version of Rock Edict I, of which only scattered words survive. "
                           "The English shown is his translation of the Jaugada version (Hultzsch 1925, {pages}), which names the "
                           "Khēpiṅgala mountain; at Dhauli the name of the hill is lost, and most of what the English says is "
                           "not on this rock.")},
        "sections": {
            "I": (("dhauli-middle", 120, 480, 3400, 930), "the top of the middle column, marked I in the left margin and numbered 2, 4: 4 lines, the upper part of the rock weathered"),
            "II": (("dhauli-middle", 120, 870, 3400, 1300), "the middle column from the numeral II in the left margin, numbered 2, 4: 4 lines"),
            "III": (("dhauli-middle", 120, 1240, 3400, 1560), "the middle column from the numeral III in the left margin, numbered 2: 3 lines"),
            "IV": (("dhauli-middle", 120, 1500, 3400, 2250), "the middle column from the numeral IV in the left margin, numbered 2 to 8: 8 lines"),
            "V": (("dhauli-middle", 120, 2190, 3400, 2920), "the middle column from the numeral V in the left margin, numbered 2 to 8: 8 lines"),
            "VI": (("dhauli-middle", 120, 2860, 3400, 3560), "the foot of the middle column, from the numeral VI in the left margin, numbered 2, 4, 6: 7 lines"),
            "VII": (("dhauli-right", 300, 490, 3400, 760), "the top of the right column, marked VII in the left margin and numbered 2: 2 lines"),
            "VIII": (("dhauli-right", 300, 700, 3400, 1000), "the right column from the numeral VIII in the left margin, numbered 2: 3 lines"),
            "IX": (("dhauli-right", 300, 940, 3400, 1650), "the right column from the numeral IX in the left margin, numbered 2, 4, 6: 7 lines, much of the surface weathered (Hultzsch's dots)"),
            "X": (("dhauli-right", 300, 1590, 3400, 2020), "the right column from the numeral X in the left margin, numbered 2, 4: 4 lines"),
            "XIV": (("dhauli-right", 300, 1960, 3400, 2300), "the right column from the numeral XIV in the left margin down to the ruled line above the Second Separate Edict, numbered 2: 3 lines"),
            "Sep-I": (("dhauli-left", 150, 380, 2720, 3360), "the whole left column of the rock, headed 'Sep. ed. I' in the margin and numbered 2 to 26 at the left (2 to 24 at the right): 26 lines. The upper left corner of the rock is broken away, so the first lines begin further right"),
            "Sep-II": (("dhauli-right", 120, 2330, 3260, 3520), "the lower part of the right column, from the label 'Sep. ed. II' in the left margin to the last line, numbered 2 to 10 in both margins: 11 lines. Above it on the plate are the ends of Rock Edicts VII-X and XIV"),
        },
    },
    {
        "slug": "delhi-topra",
        "proof": "delhi-topra.txt",
        "title": "Edicts of Ashoka on the Delhi-Topra pillar: the seven Pillar Edicts",
        "place": "Delhi-Topra pillar, Firoz Shah Kotla, Delhi (originally at Topra, Haryana)",
        "object": "pillar",
        "script": "Brahmi",
        "ref_kind": "Pillar Edict",
        "ref_names": {"VII-east": "Pillar Edict VII (east face)", "VII-round": "Pillar Edict VII (round the pillar)"},
        "date_approx": "c. 243-242 BCE (edicts dated 26 and 27 years after Ashoka's consecration)",
        "manuscript": "Delhi-Topra pillar, Firoz Shah Kotla, Delhi (brought from Topra, Haryana, by Firoz Shah Tughluq): the seven "
                      "Pillar Edicts of Ashoka in Brahmi script, c. 243-242 BCE; impressions taken for the Archaeological Survey of "
                      "India and reproduced in Hultzsch 1925",
        "desc": "The seven Pillar Edicts of Ashoka on the Delhi-Topra pillar (c. 243-242 BCE), the only pillar with all seven, "
                "including the long seventh edict on the Dharma-mahamatras and the religious communities: Hultzsch's transliteration "
                "and 1925 English, each edict with the impression of the face that carries it.",
        "themes": ["pillar-edicts", "delhi"],
        "sections": {
            "I": (("topra-north", 640, 470, 2120, 1800), "the upper part of the north face, from the numeral I in the left margin to line 10 (numbered 2 to 10): 10 lines"),
            "II": (("topra-north", 640, 1600, 2120, 2590), "lines 10-16 of the north face. The edict begins in the second half of line 10, after the last words of edict I; Hultzsch sets the numeral II in the margin at line 11. The crop ends with line 16, above the numeral III"),
            "III": (("topra-north", 640, 2470, 2120, 3260), "the foot of the north face, from the numeral III in the left margin (line 17) to line 22: 6 lines"),
            "IV": (("topra-west", 780, 560, 2200, 3100), "the whole west face, from the numeral IV in the left margin (line 1) to line 20"),
            "V": (("topra-south", 600, 480, 2150, 3150), "the whole south face, from the numeral V in the left margin (line 1) to line 20; the pale patch at lines 7-8 is a flaw of the impression, where Hultzsch's text has dots"),
            "VI": (("topra-east", 750, 470, 2200, 1810), "the upper part of the east face, from the numeral VI in the left margin (line 1) to line 10"),
            "VII-east": (("topra-east", 750, 1720, 2200, 3240), "the lower part of the east face, from the numeral VII in the left margin (line 11) to line 21"),
            "VII-round": (("topra-circular", 120, 850, 5850, 2450), "the band that runs round the whole shaft below the four faces, lines 22-32 (numbered 22 to 32 in both margins); line 32 is short and ends near the middle of the impression"),
        },
    },
    {
        "slug": "rummindei",
        "proof": "rummindei.txt",
        "title": "Ashoka's Rummindei (Lumbini) pillar inscription: the birthplace of the Buddha",
        "place": "Rummindei (Lumbini), Nepal",
        "object": "pillar",
        "script": "Brahmi",
        "ref_names": {"Rummindei": "Rummindei pillar inscription"},
        "date_approx": "c. 249 BCE (20 years after Ashoka's consecration)",
        "manuscript": "Ashoka pillar at Rummindei (Lumbini), Rupandehi district, Nepal, beside the Maya Devi temple: five-line "
                      "Brahmi inscription, c. 249 BCE, uncovered in 1896",
        "desc": "Ashoka's five-line inscription on the pillar at Lumbini (c. 249 BCE), recording his visit to the birthplace of the "
                "Buddha Sakyamuni: Hultzsch's transliteration and 1925 English, with a photograph of the inscription on the pillar "
                "and an inked impression.",
        "themes": ["lumbini", "buddha", "birthplace", "minor-pillar-inscriptions"],
        "mapping": ("The inscription has five lines (Hultzsch's line numbers). On the photograph the five lines were counted and "
                    "their first and last signs read in Brahmi against the transcription; on the plate the line numbers 2 and 4 "
                    "are printed in the margins."),
        "photos": {
            "Rummindei": ("lumbini", (0, 150, 3217, 3000), "the five lines of the inscription. Checked on the photograph: "
                          "line 1 begins with de-vā-na-pi-ye-na and ends with -bhi-si-te-na; line 2 ends sa-kya-mu-nī ti; "
                          "line 4 ends u-ba-li-ke ka-ṭe; the short line 5 (a-ṭha-bhā-gi-ye cha) stands alone at the foot. "
                          "The image joins two photographs: the seam runs above line 5"),
        },
        "sections": {
            "Rummindei": (("rummindei", 480, 380, 2420, 1760), "the upper figure of the plate (headed Rummindei pillar-inscription), with the line numbers 2 and 4 in both margins: 5 lines, the last one short"),
        },
    },
    {
        "slug": "nigali-sagar",
        "proof": "nigali-sagar.txt",
        "title": "Ashoka's Nigali Sagar pillar inscription: the stupa of the Buddha Konakamana",
        "place": "Nigali Sagar (Nigliva), Nepal",
        "object": "pillar",
        "script": "Brahmi",
        "ref_names": {"Nigali-Sagar": "Nigali Sagar pillar inscription"},
        "date_approx": "c. 254 BCE and c. 249 BCE (14 and [20] years after Ashoka's consecration)",
        "manuscript": "Lower fragment of the Ashoka pillar at Nigali Sagar near Nigliva, Kapilvastu district, Nepal (found 1895): "
                      "four-line Brahmi inscription; impression reproduced in Hultzsch 1925",
        "desc": "Ashoka's four-line inscription on the Nigali Sagar pillar in Nepal, recording that he enlarged the stupa of the "
                "Buddha Konakamana: Hultzsch's transliteration and 1925 English, with the inked impression of the stone.",
        "themes": ["konakamana", "stupa", "buddha", "minor-pillar-inscriptions"],
        "sections": {
            "Nigali-Sagar": (("rummindei", 500, 2000, 2400, 3200), "the lower figure of the plate (headed Nigali Sagar pillar-inscription), with the line numbers 2 and 4 in the margins: 4 lines, the beginnings of lines 3 and 4 broken away at the left"),
        },
    },
    {
        "slug": "calcutta-bairat",
        "proof": "calcutta-bairat.txt",
        "title": "Ashoka's Calcutta-Bairat (Bhabru) inscription: the edict that names Buddhist texts",
        "place": "Calcutta-Bairat boulder, Asiatic Society, Kolkata (found near Bairat, Rajasthan)",
        "object": "boulder",
        "script": "Brahmi",
        "ref_names": {"Calcutta-Bairat": "Calcutta-Bairat rock inscription"},
        "date_approx": "c. 260-232 BCE (undated; reign of Ashoka)",
        "manuscript": "Calcutta-Bairat (Bhabru) inscription, granite block found in 1840 near Bairat (Rajasthan), Asiatic Society, "
                      "Kolkata: eight-line Brahmi inscription of Ashoka; impression reproduced in Hultzsch 1925",
        "desc": "Ashoka's letter to the Buddhist Sangha on the Calcutta-Bairat stone, the only edict that names Buddhist scriptures: "
                "Hultzsch's transliteration and 1925 English, with the inked impression of the stone.",
        "themes": ["sangha", "buddhist-scripture", "minor-rock-inscriptions"],
        "rotate": {"Calcutta-Bairat": -90},
        "sections": {
            "Calcutta-Bairat": (("calcutta-bairat", 850, 620, 2100, 3260), "the whole impression; Hultzsch prints it sideways, and the crop is turned a quarter turn clockwise so that the lines run across the image, line 1 at the top, with his line numbers 2, 4, 6, 8 now in the left and right margins: 8 lines"),
        },
    },
    {
        "slug": "rupnath",
        "proof": "rupnath.txt",
        "title": "Ashoka's Rupnath minor rock edict: a lay follower's zeal",
        "place": "Rupnath, Jabalpur district, Madhya Pradesh",
        "object": "rock",
        "script": "Brahmi",
        "ref_names": {"Rupnath": "Minor Rock Edict I (Rupnath version)"},
        "date_approx": "c. 260-257 BCE (early in Ashoka's reign; undated)",
        "manuscript": "Rupnath rock (near the Rupnath linga shrine, Sleemanabad, Jabalpur district, Madhya Pradesh): six-line "
                      "Brahmi version of Ashoka's first Minor Rock Edict; impression reproduced in Hultzsch 1925",
        "desc": "The Rupnath version of Ashoka's first Minor Rock Edict, in which the king says he has been a Buddhist lay "
                "follower for more than two and a half years and zealous for more than one: Hultzsch's transliteration and "
                "1925 English, with the inked impression of the rock.",
        "themes": ["minor-rock-edicts", "sangha", "zeal"],
        "sections": {
            "Rupnath": (("rupnath", 156, 650, 2677, 2937), "the whole plate, which holds the entire inscription in two parts: the left half of the impression (above; six rows of letters, Hultzsch's line numbers 2, 4, 6 in its left margin beside rows 2, 4 and 6) and the right half (below; five rows of letters, the line numbers 2 and 4 in its right margin beside its third and fifth rows, the rock broken away at the upper right)"),
        },
    },
]

SITES.append({
    "slug": "allahabad-kosam-minor",
    "proof": "allahabad-kosam-minor.txt",
    "title": "Ashoka's Queen's Edict and Kausambi Edict on the Allahabad-Kosam pillar",
    "place": "Allahabad-Kosam pillar, Allahabad Fort, Prayagraj (Uttar Pradesh), probably brought from Kausambi",
    "object": "pillar",
    "script": "Brahmi",
    "ref_names": {"Queen": "Queen's Edict", "Kausambi": "Kausambi Edict (schism edict)"},
    "date_approx": "c. 260-232 BCE (undated; reign of Ashoka)",
    "manuscript": "Ashoka pillar in the Allahabad Fort, Prayagraj (Uttar Pradesh), probably brought from Kausambi (Kosam): the "
                  "Queen's Edict (5 lines) and the Kausambi Edict (4 lines) in Brahmi script, cut below the six Pillar Edicts; "
                  "impressions reproduced in Hultzsch 1925",
    "desc": "Two short edicts of Ashoka on the Allahabad-Kosam pillar: the Queen's Edict, the only one that names a queen of "
            "Ashoka, and the Kausambi Edict against monks and nuns who split the Samgha: Hultzsch's transliteration and 1925 "
            "English, each with the inked impression of the stone.",
    "themes": ["minor-pillar-edicts", "queen", "sangha", "schism", "allahabad", "kausambi"],
    "sections": {
        "Queen": (("allahabad-minor", 560, 600, 2300, 1580), "the upper figure of the plate (headed Queen's Edict), with Hultzsch's line numbers 2 and 4 in both margins: five lines of Brahmi, the fourth broken off at the right where the impression shows a damaged patch (Hultzsch's dots). The Nagari letters scratched between and around the Brahmi lines are later additions on the pillar, not part of the edict"),
        "Kausambi": (("allahabad-minor", 380, 1880, 2480, 2860), "the lower figure of the plate (headed Kausambi Edict), with Hultzsch's line numbers 2 and 4 in both margins: four lines of Brahmi, heavily overwritten by later Nagari inscriptions; the Brahmi of line 1 is the clearest, at the top. Hultzsch's text marks the beginnings of lines 2 and 3 as lost"),
    },
})

SITES.append({
    "slug": "sahasram",
    "proof": "sahasram.txt",
    "title": "Ashoka's Sahasram minor rock edict: the 256 nights on tour",
    "place": "Sahasram, Chandan Shahid hill near Sasaram (Bihar)",
    "object": "rock",
    "script": "Brahmi",
    "ref_names": {"Sahasram": "Minor Rock Edict I (Sahasram version)"},
    "date_approx": "c. 260-257 BCE (early in Ashoka's reign; undated)",
    "manuscript": "Rock inscription in a cave shelter on the Chandan Shahid hill near Sasaram (Sahasram), Rohtas district, Bihar: "
                  "eight-line Brahmi version of Ashoka's first Minor Rock Edict; impression reproduced in Hultzsch 1925",
    "desc": "The Sahasram version of Ashoka's first Minor Rock Edict, which counts 256 nights spent on tour and orders the text "
            "to be cut on rocks and stone pillars: Hultzsch's transliteration and 1925 English, with the inked impression of "
            "the rock.",
    "themes": ["minor-rock-edicts", "zeal", "upasaka"],
    "sections": {
        "Sahasram": (("sahasram", 170, 2089, 3539, 3304), "the lower figure of the plate, captioned 'From an inked estampage' (the upper figure, 'From Mr. Beglar's photograph', is not used): eight lines, numbered 2 to 8 in both margins; the upper middle of the rock is broken away, as Hultzsch's double brackets and dots show, and line 8 is short"),
    },
})

JAUGADA_JOINT = ("English: Hultzsch's joint translation of the Dhauli and Jaugada versions ('Translation (Dhauli and Jaugada)', Hultzsch 1925, {pages}); square brackets in it mark only words lost in both versions, so words without brackets may be lost at Jaugada (dots in the transliteration) and survive only at Dhauli.")

SITES.append({
    "slug": "jaugada",
    "proof": "jaugada.txt",
    "title": "Edicts of Ashoka at Jaugada: Rock Edicts I-X and XIV and the two Separate Edicts",
    "ref_names": {"Sep-I": "First Separate Rock Edict", "Sep-II": "Second Separate Rock Edict"},
    "place": "Jaugada, Ganjam district (Odisha)",
    "script": "Brahmi",
    "date_approx": "c. 256 BCE (Rock Edicts dated 12 and 13 years after Ashoka's consecration)",
    "manuscript": "Jaugada rock, in the ruined fort of Jaugada on the Rushikulya river, Ganjam district (Odisha), in ancient "
                  "Kalinga: Major Rock Edicts I-X and XIV and the two Separate Rock Edicts of Ashoka in Brahmi script, in three "
                  "columns; impressions reproduced in Hultzsch 1925",
    "desc": "Ashoka's Major Rock Edicts I-X and XIV and the two Separate Edicts to the officers at Samapa on the Jaugada rock in "
            "southern Kalinga (Odisha): Hultzsch's transliteration and 1925 English, each edict with the inked impression of the rock.",
    "themes": ["rock-edicts", "major-rock-edicts", "separate-edicts", "kalinga", "odisha", "samapa"],
    "en_notes": {k: JAUGADA_JOINT for k in ("II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XIV")},
    "sections": {
        "I": (("jaugada-1", 120, 360, 3560, 930), "the top of the first column, marked I in the left margin and numbered 2, 4: 5 lines"),
        "II": (("jaugada-1", 120, 890, 3560, 1320), "the first column from the numeral II in the left margin, numbered 2, 4: 4 lines"),
        "III": (("jaugada-1", 120, 1300, 3560, 1750), "the first column from the numeral III in the left margin, numbered 2, 4: 4 lines, their right ends lost where the surface has flaked away"),
        "IV": (("jaugada-1", 120, 1730, 3560, 2590), "the first column from the numeral IV in the left margin, numbered 2 to 8: 8 lines, of which only the left ends survive (the rest of the surface is broken, Hultzsch's dots)"),
        "V": (("jaugada-1", 120, 2560, 3560, 3380), "the foot of the first column, from the numeral V in the left margin, numbered 2, 4, 6: 8 lines, of which only a few letters at the left ends survive"),
        "VI": (("jaugada-2", 250, 480, 3700, 1200), "the top of the second column, marked VI in the left margin and numbered 2, 4, 6: 7 lines; the left ends of the lines are broken away (Hultzsch's dots)"),
        "VII": (("jaugada-2", 250, 1180, 3700, 1430), "the second column from the numeral VII in the left margin, numbered 2: 2 lines, their left ends broken away"),
        "VIII": (("jaugada-2", 250, 1400, 3700, 1800), "the second column from the numeral VIII in the left margin, numbered 2, 4: 4 lines, much of them lost in the broken middle of the rock"),
        "IX": (("jaugada-2", 250, 1780, 3700, 2480), "the second column from the numeral IX in the left margin, numbered 2, 4, 6: 7 lines; the left part of the lower lines is broken away"),
        "X": (("jaugada-2", 250, 2460, 3700, 2790), "the second column from the numeral X in the left margin, numbered 2: 3 lines; only the right halves survive"),
        "XIV": (("jaugada-2", 250, 2780, 3700, 3020), "the foot of the second column, from the numeral XIV in the left margin, numbered 2: the right halves of lines 1 and 2 (line 3 is lost)"),
        "Sep-I": (("jaugada-3", 150, 1960, 4250, 3260), "the lower part of the third column, below the long ruled line, labelled 'Sep. ed. I' in the left margin and numbered 2 to 12 in both margins: 12 lines; the two symbols above the ruled line at the left are not part of the text"),
        "Sep-II": (("jaugada-3", 1450, 400, 4250, 2040), "the upper part of the third column, labelled 'Sep. ed. II' in the left margin and numbered 2 to 16 at the right (2 to 12 at the left): 16 lines, down to the ruled line above the First Separate Edict"),
    },
})

# ---------------------------------------------------------------------------
# Shahbazgarhi (Kharoshthi, written from right to left). Edicts I-XI (except VII) run over lines 1-25 of the east face,
# which Hultzsch prints in two plates: the right half holds the beginnings of the lines, the left half their ends. The
# edicts are not marked on these plates and the lines bend downwards towards the left, so each of these sections shows
# both whole half-plates (shared files) and its note gives the line numbers to look for.
# ---------------------------------------------------------------------------
SHAH_LINES = {"I": "1-3", "II": "3-5", "III": "5-7", "IV": "7-10", "V": "11-13", "VI": "14-16", "VIII": "17",
              "IX": "18-20", "X": "21-22", "XI": "23-25"}


def shah_east(name):
    ln = SHAH_LINES[name]
    lines = f"line {ln}" if "-" not in ln else f"lines {ln}"
    return {"crops": [
        ("shah-right", (250, 330, 4450, 3520),
         f"the whole right half of the east face, which holds the beginnings of the lines (Kharoshthi runs from right to "
         f"left): Hultzsch's line numbers 2 to 24 stand in the left margin and, boxed, at the right edge where each even "
         f"line begins; edict {name} is {lines}", "shahbazgarhi-east-right.jpg"),
        ("shah-left", (200, 330, 5450, 3720),
         f"the whole left half, which holds the ends of the same lines (numbered 2 to 24 in the right margin; towards the "
         f"left the lines bend downwards, and the line numbers set beside the lower left part of the impression mark "
         f"where they end); edict {name} is {lines}. The small separate impression at the upper left is edict VII",
         "shahbazgarhi-east-left.jpg"),
    ]}


SITES.append({
    "slug": "shahbazgarhi",
    "proof": "shahbazgarhi.txt",
    "title": "Edicts of Ashoka at Shahbazgarhi: the fourteen Major Rock Edicts in Kharoshthi",
    "place": "Shahbazgarhi, Mardan district (Khyber Pakhtunkhwa, Pakistan)",
    "script": "Kharoshthi",
    "date_approx": "c. 256 BCE (edicts dated 12 and 13 years after Ashoka's consecration)",
    "manuscript": "Two boulders at Shahbazgarhi, Mardan district, Khyber Pakhtunkhwa, Pakistan: the fourteen Major Rock Edicts "
                  "of Ashoka in Kharoshthi script (I-XI and XIII-XIV on the large rock, XII on a separate boulder); "
                  "impressions reproduced in Hultzsch 1925",
    "desc": "The fourteen Major Rock Edicts of Ashoka at Shahbazgarhi in the far north-west, written in the Kharoshthi script, "
            "including the Kalinga edict XIII and its list of Greek kings: Hultzsch's transliteration and 1925 English, each "
            "edict with the inked impression of the rock.",
    "themes": ["rock-edicts", "major-rock-edicts", "kharoshthi", "gandhara", "kalinga", "greek-kings"],
    "sections": {
        "I": shah_east("I"), "II": shah_east("II"), "III": shah_east("III"), "IV": shah_east("IV"),
        "V": shah_east("V"), "VI": shah_east("VI"), "VIII": shah_east("VIII"), "IX": shah_east("IX"),
        "X": shah_east("X"), "XI": shah_east("XI"),
        "VII": (("shah-7-12", 1300, 380, 3850, 1650), "the upper figure of the plate (scale one-fourth), marked VII in the right margin and numbered 2, 4: five lines, cut separately at the top of the left part of the east face"),
        "XII": (("shah-7-12", 300, 1780, 5150, 3500), "the lower figure of the plate, the separate boulder, marked XII in the right margin and numbered 2 to 10 in both margins: 10 lines, the last short"),
        "XIII": {"crops": [
            ("shah-13-right", (250, 900, 3650, 2360), "the right half of the west face (beginnings of the lines), from the top down to line 12: numbered 2 to 12 at the right edge where the even lines begin and 2 to 10 in the left margin; the lines slope down towards the right", "shahbazgarhi-xiii-right.jpg"),
            ("shah-13-left", (300, 900, 3500, 2280), "the left half (ends of the same lines), numbered 2 to 10 in the right margin, down to line 12", "shahbazgarhi-xiii-left.jpg"),
        ]},
        "XIV": {"crops": [
            ("shah-13-right", (250, 2150, 3650, 2560), "the foot of the right half, lines 13 and 14 (numbered 13 and 14 in the left margin; line 14 begins at the boxed 14 at the lower right); the last line of edict XIII shows above", "shahbazgarhi-xiv-right.jpg"),
            ("shah-13-left", (300, 2150, 3500, 2520), "the foot of the left half, the ends of lines 13 and 14 (numbered 13 and 14 in the right margin)", "shahbazgarhi-xiv-left.jpg"),
        ]},
    },
})

# ---------------------------------------------------------------------------
# Mansehra (Kharoshthi). Hultzsch's plates carry several edicts each without edict numerals, only line numbers, so each
# section shows the whole plate that carries it (shared files) and its note gives the lines. Hultzsch prints no English
# for Mansehra: the English is his Shahbazgarhi translation of the same edict (the section letters agree).
# ---------------------------------------------------------------------------
MANS_LINES = {"I": "1-5", "II": "5-8", "III": "9-12", "IV": "12-18", "V": "19-26", "VI": "26-32", "VII": "32-34",
              "VIII": "34-37", "IX": "1-8", "X": "9-11", "XI": "12-14", "XII": "1-9", "XIII": "1-13", "XIV": "13-14"}


def mans(name):
    ln = MANS_LINES[name]
    if name in ("I", "II", "III", "IV", "V", "VI", "VII", "VIII"):
        return {"crops": [("mans-1-8", (130, 380, 3613, 3780),
                           f"the whole plate of the first rock (edicts I-VIII, 37 lines), which Hultzsch prints sideways; it is "
                           f"turned here a quarter turn clockwise so that the lines run across, line 1 at the top, with his line "
                           f"numbers 2 to 34 in both margins (the scan of the plate ends below line 34, so lines 35-37 are not "
                           f"on it). Edict {name} is lines {ln}; the edicts are not marked on the plate",
                           "mansehra-i-viii.jpg")]}
    if name in ("IX", "X", "XI"):
        return {"crops": [("mans-9-11", (450, 650, 5850, 3050),
                           f"the whole plate of the north face of the second rock (edicts IX-XI, 14 lines), numbered 2 to 12 in "
                           f"the right margin, where the lines begin (Kharoshthi runs from right to left), 10 and 12 at the left, "
                           f"and 14 boxed at the lower right. Edict {name} is lines {ln}; the edicts are not marked on the plate",
                           "mansehra-ix-xi.jpg")]}
    if name == "XII":
        return {"crops": [("mans-12", (100, 600, 5600, 2950),
                           "the whole plate of the south face of the second rock, which carries edict XII alone: lines 1-9, "
                           "numbered in the margins", "mansehra-xii.jpg")]}
    return {"crops": [("mans-13-14", (100, 300, 5905, 3600),
                       f"the whole plate of the west face of the second rock (edicts XIII and XIV, 14 lines), numbered in the "
                       f"margins. Edict {name} is lines {ln}; edict XIV begins in line 13", "mansehra-xiii-xiv.jpg")]}


SITES.append({
    "slug": "mansehra",
    "proof": "mansehra.txt",
    "title": "Edicts of Ashoka at Mansehra: the fourteen Major Rock Edicts in Kharoshthi",
    "place": "Mansehra, Mansehra district (Khyber Pakhtunkhwa, Pakistan)",
    "script": "Kharoshthi",
    "date_approx": "c. 256 BCE (edicts dated 12 and 13 years after Ashoka's consecration)",
    "manuscript": "Three boulders at Mansehra, Khyber Pakhtunkhwa, Pakistan: the fourteen Major Rock Edicts of Ashoka in "
                  "Kharoshthi script (I-VIII on the first rock, IX-XIV on the second); impressions reproduced in Hultzsch 1925",
    "desc": "The fourteen Major Rock Edicts of Ashoka at Mansehra in the far north-west, the second Kharoshthi version beside "
            "Shahbazgarhi: Hultzsch's transliteration, each edict with the inked impression of the rock, and Hultzsch's 1925 "
            "English of the Shahbazgarhi version of the same edict.",
    "themes": ["rock-edicts", "major-rock-edicts", "kharoshthi", "gandhara", "kalinga"],
    "en_ref": {"proof": "shahbazgarhi.txt", "place": "Shahbazgarhi", "ranges": {}},
    "en_intro": ("<p><strong>The English.</strong> Hultzsch prints no translation of the Mansehra text, since it agrees with "
                 "Shahbazgarhi edict by edict and section by section. Each section shows his Shahbazgarhi translation of the "
                 "same edict. Where the Mansehra rock has lost words (dots in the transliteration, much of edict XIII), the "
                 "English renders the Shahbazgarhi text, and each section's note says so.</p>"),
    "sections": {k: mans(k) for k in MANS_LINES},
    "rotate": {k: -90 for k in ("I", "II", "III", "IV", "V", "VI", "VII", "VIII")},
    # VIII (lines 34-37): the scanned plate ends below line 34, so lines 35-37 are on no image; not published.
    "skip": ["VIII"],
})

# ---------------------------------------------------------------------------
# Other pillars with Pillar Edicts I-VI. Hultzsch prints a translation only after the Delhi-Topra text; for the
# other pillars the English shown is his Delhi-Topra translation of the same edict (en_ref), limited to the
# sections (A), (B) ... whose words are on the stone, and every scan_note says so.
# The plates of the east faces of Lauriya-Araraj and Lauriya-Nandangarh are printed sideways; those crops are turned
# a quarter turn clockwise, which puts line 1 at the top and the plate's line numbers in the left margin.
# ---------------------------------------------------------------------------
PILLAR_EN = {"proof": "delhi-topra.txt", "place": "Delhi-Topra"}
PILLAR_DATE = "c. 243 BCE (Pillar Edicts dated 26 years after Ashoka's consecration)"

SITES.append({
    "slug": "delhi-mirath",
    "proof": "delhi-mirath.txt",
    "title": "Edicts of Ashoka on the Delhi-Mirath pillar: fragments of Pillar Edicts I-VI",
    "place": "Delhi-Mirath pillar, the Ridge, Delhi (originally at Meerut, Uttar Pradesh)",
    "object": "pillar",
    "script": "Brahmi",
    "ref_kind": "Pillar Edict",
    "date_approx": PILLAR_DATE,
    "manuscript": "Delhi-Mirath pillar on the Ridge, Delhi (brought from Meerut by Firoz Shah Tughluq, broken by an explosion "
                  "in the early eighteenth century and set up again in 1867): fragments of Pillar Edicts I-VI of Ashoka in "
                  "Brahmi script; impressions reproduced in Hultzsch 1925",
    "desc": "What survives of Ashoka's six Pillar Edicts on the broken Delhi-Mirath pillar: Hultzsch's transliteration, "
            "each edict with the inked impression of the face that carries it, and Hultzsch's 1925 English of the "
            "Delhi-Topra version for the same passages.",
    "themes": ["pillar-edicts", "delhi", "meerut"],
    "en_ref": dict(PILLAR_EN, ranges={"I": ("G", "G"), "IV": ("H", "O"), "V": ("C", "L"), "VI": ("F", "G")}),
    "sections": {
        "I": (("mirath-north", 300, 690, 2450, 1060), "the top of the north face, marked I in the left margin: the two damaged lines of the end of edict I (line 2 numbered), above the numeral II"),
        "II": (("mirath-north", 300, 1000, 2450, 1960), "the north face from the numeral II in the left margin to the row above the numeral III, numbered 2, 4, 6: 7 lines"),
        "III": (("mirath-north", 300, 1930, 2450, 2960), "the lower part of the north face, from the numeral III in the left margin to the foot of the plate, numbered 2, 4, 6: 6 lines"),
        "IV": (("mirath-west", 450, 560, 2620, 3060), "the whole west face, two pieces of the broken shaft: the narrow left piece marked IV and numbered 4 to 14 in the left margin, the wider right piece numbered 2 to 14 in the right margin; 15 lines, the first lost, the middle of every line lost in the gap between the pieces (Hultzsch's dots)"),
        "V": (("mirath-south", 380, 420, 2460, 2950), "the upper figure of the south-face plate, marked V and numbered 2 to 14 in both margins: 15 lines, their left ends worn (Hultzsch's dots)"),
        "VI": (("mirath-south", 780, 3080, 1980, 3570), "the small lower figure of the south-face plate, marked VI and 2: the two surviving lines of edict VI"),
    },
})

SITES.append({
    "slug": "lauriya-araraj",
    "proof": "lauriya-araraj.txt",
    "title": "Edicts of Ashoka on the Lauriya-Araraj pillar: Pillar Edicts I-VI",
    "place": "Lauriya-Araraj, East Champaran district (Bihar)",
    "object": "pillar",
    "script": "Brahmi",
    "ref_kind": "Pillar Edict",
    "date_approx": PILLAR_DATE,
    "manuscript": "Ashoka pillar at Lauriya-Araraj, East Champaran district, Bihar: Pillar Edicts I-VI in Brahmi script "
                  "(I-IV on the east face, V-VI on the west face); impressions reproduced in Hultzsch 1925",
    "desc": "Ashoka's six Pillar Edicts on the Lauriya-Araraj pillar in Bihar (c. 243 BCE): Hultzsch's transliteration, "
            "each edict with the inked impression of the face that carries it, and Hultzsch's 1925 English of the "
            "Delhi-Topra version of the same edict.",
    "themes": ["pillar-edicts", "bihar", "champaran"],
    "en_ref": dict(PILLAR_EN, ranges={}),
    "rotate": {"I": -90, "II": -90, "III": -90, "IV": -90},
    "sections": {
        "I": (("araraj-east", 380, 450, 1260, 3500), "the first band of the east-face impression (printed sideways on the plate; turned here so that the lines run across), marked I and numbered 2, 4, 6: 6 lines, the last short"),
        "II": (("araraj-east", 1240, 450, 1820, 3500), "the second band of the east-face impression (turned as for edict I), marked II and numbered 2, 4: 4 lines"),
        "III": (("araraj-east", 1800, 450, 2250, 3500), "the third band of the east-face impression (turned as for edict I), marked III and numbered 2: 3 lines"),
        "IV": (("araraj-east", 2240, 450, 3760, 3500), "the last band of the east-face impression (turned as for edict I), marked IV and numbered 2 to 10: 10 lines"),
        "V": (("araraj-west", 380, 480, 3420, 2430), "the upper part of the west-face impression, marked V and numbered 2 to 12 in both margins: 13 lines"),
        "VI": (("araraj-west", 380, 2390, 3420, 3200), "the lower part of the west-face impression, marked VI and numbered 2, 4: 5 lines"),
    },
})

SITES.append({
    "slug": "lauriya-nandangarh",
    "proof": "lauriya-nandangarh.txt",
    "title": "Edicts of Ashoka on the Lauriya-Nandangarh pillar: Pillar Edicts I-VI",
    "place": "Lauriya-Nandangarh, West Champaran district (Bihar)",
    "object": "pillar",
    "script": "Brahmi",
    "ref_kind": "Pillar Edict",
    "date_approx": PILLAR_DATE,
    "manuscript": "Ashoka pillar with its lion capital at Lauriya-Nandangarh, West Champaran district, Bihar: Pillar Edicts I-VI "
                  "in Brahmi script (I-IV on the east face, V-VI on the west face); impressions reproduced in Hultzsch 1925",
    "desc": "Ashoka's six Pillar Edicts on the Lauriya-Nandangarh pillar in Bihar, which still stands with its lion capital "
            "(c. 243 BCE): Hultzsch's transliteration, each edict with the inked impression of the face that carries it, "
            "and Hultzsch's 1925 English of the Delhi-Topra version of the same edict.",
    "themes": ["pillar-edicts", "bihar", "champaran", "lion-capital"],
    "en_ref": dict(PILLAR_EN, ranges={}),
    "rotate": {"I": -90, "II": -90, "III": -90, "IV": -90},
    "sections": {
        "I": (("nandangarh-east", 428, 560, 1498, 3420), "the first band of the east-face impression (printed sideways on the plate; turned here so that the lines run across), marked I and numbered 2, 4, 6: 7 lines, the last short"),
        "II": (("nandangarh-east", 1498, 560, 2238, 3420), "the second band of the east-face impression (turned as for edict I), marked II and numbered 2, 4: 5 lines"),
        "III": (("nandangarh-east", 2238, 560, 2843, 3420), "the third band of the east-face impression (turned as for edict I), marked III and numbered 2, 4: 4 lines"),
        "IV": (("nandangarh-east", 2843, 560, 4600, 3420), "the last band of the east-face impression (turned as for edict I), marked IV and numbered 2 to 10: 11 lines"),
        "V": (("nandangarh-west", 330, 760, 2907, 3720), "the first part of the west-face impression (printed sideways; turned as for the east face), marked V and numbered 2 to 14: 15 lines; the modern names scratched on the stone (A.C.S., S. N. Roy) are visitors' graffiti"),
        "VI": (("nandangarh-west", 2907, 760, 4150, 3720), "the last part of the west-face impression (turned as for the east face), marked VI and numbered 2, 4, 6: 6 lines; the names scratched over the right end and below (S. L. Hosain, Burrow) are modern graffiti"),
    },
})
SITES[-1]["rotate"].update({"V": -90, "VI": -90})

SITES.append({
    "slug": "rampurva",
    "proof": "rampurva.txt",
    "title": "Edicts of Ashoka on the Rampurva pillar: Pillar Edicts I-IV",
    "place": "Rampurva, West Champaran district (Bihar)",
    "object": "pillar",
    "script": "Brahmi",
    "ref_kind": "Pillar Edict",
    "date_approx": PILLAR_DATE,
    "manuscript": "Ashoka pillar at Rampurva, West Champaran district, Bihar (the pillar of the lion capital): Pillar Edicts I-IV "
                  "on the north face in Brahmi script; impression reproduced in Hultzsch 1925",
    "desc": "Pillar Edicts I-IV of Ashoka on the north face of the Rampurva pillar in Bihar (c. 243 BCE): Hultzsch's "
            "transliteration, each edict with the inked impression of the lines that carry it, and Hultzsch's 1925 English "
            "of the Delhi-Topra version of the same edict.",
    "themes": ["pillar-edicts", "bihar", "champaran"],
    "en_ref": dict(PILLAR_EN, ranges={}),
    "sections": {
        "I": (("rampurva-north", 100, 420, 3320, 1125), "the top of the north-face impression, marked I and numbered 2, 4 in both margins: 5 lines"),
        "II": (("rampurva-north", 100, 1110, 3320, 1545), "the band marked II and numbered 2: 3 lines"),
        "III": (("rampurva-north", 100, 1530, 3320, 1960), "the band marked III and numbered 2: 3 lines"),
        "IV": (("rampurva-north", 100, 1945, 3320, 3260), "the lower part of the north-face impression, marked IV and numbered 2 to 8 in both margins: 9 lines"),
    },
})

INTROS = {
    "mansehra": (
        "<p>Mansehra lies in the Hazara country of Khyber Pakhtunkhwa (Pakistan), north-east of Shahbazgarhi, on the road "
        "towards Kashmir. Its version of Ashoka's fourteen Major Rock Edicts is the second one written in the Kharoshthi "
        "script, which runs from right to left and does not mark long vowels. The text is cut on boulders: edicts I-VIII on "
        "the first rock (37 lines), IX-XI on the north face of a second rock, XII on its south face, and XIII and XIV on its "
        "west face. The wording follows Shahbazgarhi closely. Many letters are worn; Hultzsch marks damaged letters with "
        "square brackets and lost ones with dots, and edict XIII, on the Kalinga war and the Greek kings, survives only in "
        "part.</p>"
        "<p>Hultzsch's plates do not mark the edicts, only the lines, so each section shows the whole plate that carries it, "
        "and its note gives the lines to look for. Edict VIII (lines 34-37 of the first rock) is not included: in the scan "
        "used here the plate of the first rock ends below line 34.</p>"),
    "shahbazgarhi": (
        "<p>Shahbazgarhi lies near Mardan in Khyber Pakhtunkhwa (Pakistan), in ancient Gandhara, the north-western "
        "region where edict V names the Yonas, Kambojas and Gandharas. Here, and at Mansehra, "
        "Ashoka's fourteen Major Rock Edicts are written in Kharoshthi, a script derived from Aramaic that runs from right "
        "to left, instead of the Brahmi of the other sites. Edicts I-XI and XIII-XIV are cut on a large rock, XII on a "
        "separate boulder. The language is the north-western Prakrit of the region: it keeps "
        "<em>r</em> and groups like <em>pr</em> and <em>dhr</em> (<em>dhrama</em>, <em>Priyadraśi</em>), and Kharoshthi "
        "does not mark long vowels, so Hultzsch's transliteration has none.</p>"
        "<p>Edicts I-XI fill the east face of the rock in 25 long lines (VII is cut apart, at the top of the face); XIII and "
        "XIV are on the west face. Edict XIII tells of the conquest of Kalinga and names the Greek kings Amtiyoka "
        "(Antiochus II), Turamaya (Ptolemy II), Amtikini (Antigonus Gonatas), Maka (Magas) and Alikasudara (Alexander). "
        "Hultzsch prints the long faces in two plates each, a right half with the beginnings of the lines and a left half "
        "with their ends; the sections of edicts I-XI therefore show both whole halves, and each note gives the lines to "
        "look for by Hultzsch's line numbers.</p>"),
    "jaugada": (
        "<p>The Jaugada rock lies inside the ruined earthen fort of Jaugada on the Rushikulya river in the Ganjam district of "
        "Odisha, in the south of the ancient province of Kalinga. Like Dhauli it carries Ashoka's Major Rock Edicts I-X and "
        "XIV, without XI-XIII (the edict on the Kalinga war among them), and two Separate Edicts in their place. Its first "
        "edict names the place as the Khepingala mountain; the Separate Edicts are addressed to the <em>Mahāmātras</em> at "
        "Samāpā, the local seat of government.</p>"
        "<p>The text is cut in three columns. The first holds edicts I-V, the second VI-X and XIV, the third the two "
        "Separate Edicts, the second of them above the first. Much of the surface of the first two columns has flaked away, so "
        "many lines survive only in part; Hultzsch marks the losses with dots and damaged letters with square brackets. "
        "Hultzsch translates the Rock Edicts II-X and XIV of Dhauli and Jaugada together ('Translation (Dhauli and Jaugada)'), "
        "using square brackets only where words are lost in both versions; that joint translation is shown here, so some of "
        "its words survive only at Dhauli. Edict I and the two Separate Edicts have Hultzsch's own translations of the Jaugada "
        "text. The First Separate Edict tells the city judges that all men are the king's children and that no one should "
        "suffer imprisonment or harsh treatment without cause; the Second asks the officers to win the trust of the "
        "unconquered peoples on the border.</p>"),
    "delhi-mirath": (
        "<p>The Delhi-Mirath pillar stands on the Ridge in Delhi. Like the Delhi-Topra pillar it was brought to Delhi by the "
        "sultan Firoz Shah Tughluq (r. 1351-1388), from Meerut (Mirath). An explosion broke it into pieces in the early "
        "eighteenth century; the pieces were joined and the pillar set up again in 1867. It carried the first six Pillar "
        "Edicts of Ashoka (c. 243 BCE), the same texts as the other pillars, but much of the inscribed surface is lost.</p>"
        "<p>What survives: the last words of edict I and most of II and III on the north face; edict IV on the west face, "
        "where the shaft is split into two pieces and the middle of every line is lost; edict V on the south face; and two "
        "broken lines of VI. Hultzsch marks lost letters with dots and damaged ones with square brackets.</p>"),
    "lauriya-araraj": (
        "<p>The Lauriya-Araraj pillar is a plain polished shaft without its capital, standing near Lauriya in the East "
        "Champaran district of Bihar. It carries Ashoka's first six "
        "Pillar Edicts (c. 243 BCE): I-IV on the east face, V and VI on the west face. The text is well preserved. Its "
        "wording follows the Delhi-Topra version closely, with small differences of spelling (for example "
        "<em>vasābhisitena</em> where Delhi-Topra has <em>vasa-abhisitena</em>).</p>"
        "<p>The edicts speak of the king's zeal for dharma and the officers who carry it out (I), what dharma includes (II), "
        "self-examination (III), the powers of the <em>Lajūkas</em> and the respite for prisoners condemned to death (IV), "
        "the protection of animals (V), and the king's care for all classes and sects (VI).</p>"),
    "lauriya-nandangarh": (
        "<p>The Lauriya-Nandangarh pillar stands near the village of Lauriya in the West Champaran district of Bihar, close "
        "to a large brick stupa mound (Nandangarh). It is one of the best preserved Ashokan pillars and still carries its "
        "lion capital. Its first six Pillar Edicts (c. 243 BCE) are cut in two groups, I-IV on the east face and V-VI on the "
        "west face, in the same wording as at Lauriya-Araraj and close to the Delhi-Topra text.</p>"
        "<p>Later visitors scratched their names on the shaft; several of them (for example 'Burrow') "
        "show on the impressions and are not part of the inscription.</p>"),
    "rampurva": (
        "<p>Rampurva, in the West Champaran district of Bihar near the Nepal border, has two Ashokan pillars; the inscribed "
        "one bore the lion capital now in the Indian Museum, Kolkata. Its Pillar Edicts I-IV are on the north face, V and "
        "VI on the south face. This entry gives edicts I-IV. Edicts V and VI are not included, because the plate of the "
        "south face is missing from the scan of Hultzsch's book used here.</p>"),
}

SITE_ORDER = ["girnar", "kalsi", "shahbazgarhi", "mansehra", "dhauli", "jaugada", "delhi-topra", "delhi-mirath", "lauriya-araraj", "lauriya-nandangarh",
              "rampurva", "allahabad-kosam-minor", "rummindei", "nigali-sagar", "calcutta-bairat", "rupnath", "sahasram"]
SITES.sort(key=lambda st: SITE_ORDER.index(st["slug"]) if st["slug"] in SITE_ORDER else len(SITE_ORDER))

SECTION_REF_NAMES = {
    "XIII-east": "Rock Edict XIII (east face)", "XIII-south": "Rock Edict XIII (south face)",
    "elephant": "Label under the elephant (north face)",
}

EDICT_TOPICS = {
    "I": "ban on animal sacrifice and festival gatherings; the royal kitchen",
    "II": "medical care for men and animals; herbs, wells and trees",
    "III": "five-yearly tours of officials; duties of the dharma",
    "IV": "the sound of the drum becomes the sound of the dharma",
    "V": "appointment of the Dharma-mahamatras",
    "VI": "the king always available for public business",
    "VII": "all sects may live everywhere; self-control",
    "VIII": "tours of dharma replace pleasure tours; the visit to Sambodhi",
    "IX": "ceremonies of little fruit and the ceremony of dharma",
    "X": "the only glory the king seeks",
    "XI": "the gift of dharma",
    "XII": "honour for all sects; restraint of speech",
    "XIII": "the conquest of Kalinga and conquest by dharma",
    "XIV": "the edicts written in short, middle and full form",
}


# ---------------------------------------------------------------------------
def parse_proof(path):
    """Return ordered list of (name, pages, leaves, lines[(num, text)], english[paragraphs])."""
    out = []
    cur = None
    mode = None
    for ln in path.read_text(encoding="utf-8").split("\n"):
        if ln.startswith("#") or not ln.strip():
            continue
        if ln.startswith("@edict"):
            parts = [p.strip() for p in ln[len("@edict"):].split("|")]
            cur = {"name": parts[0], "pages": parts[1], "leaves": parts[2], "lines": [], "en": []}
            out.append(cur)
            mode = "orig"
            continue
        if ln.startswith("@en"):
            mode = "en"
            continue
        if ln.startswith("@end"):
            mode = None
            continue
        if mode == "orig":
            m = re.match(r"^(\d+) (.*)$", ln)
            assert m, (path.name, ln)
            cur["lines"].append((m.group(1), m.group(2).strip()))
        elif mode == "en":
            cur["en"].append(ln.strip())
    return out


_REF_CACHE = {}


def ref_english(site, name):
    """English for a site that Hultzsch does not translate: his translation of the same edict at the
    reference site (en_ref), limited to the section letters given in en_ref['ranges'] (inclusive)."""
    ref = site["en_ref"]
    if ref["proof"] not in _REF_CACHE:
        _REF_CACHE[ref["proof"]] = {e["name"]: e for e in parse_proof(PROOF / ref["proof"])}
    paras = _REF_CACHE[ref["proof"]][name]["en"]
    rng = ref.get("ranges", {}).get(name)
    if not rng:
        return paras, None
    letters = [re.match(r"^\(([A-Z]+)\)", p).group(1) for p in paras]
    i0, i1 = letters.index(rng[0]), letters.index(rng[1])
    return paras[i0:i1 + 1], rng


def esc(t):
    # keep <em> tags written in the transcription; escape everything else
    t = html.escape(t, quote=False)
    return t.replace("&lt;em&gt;", "<em>").replace("&lt;/em&gt;", "</em>")


def orig_html(lines):
    return "<br>".join(f"<sup>{n}</sup>{esc(t)}" for n, t in lines)


def en_html(paras):
    return "".join(f"<p>{esc(p)}</p>" for p in paras)


def pad_box(box, rotate=0, min_short=540):
    """Widen a narrow band (a single short edict) along its short axis so that the saved image keeps a short side of
    at least min_short px after the 2600 px reduction; returns (box, padded?). The extra strip shows the
    neighbouring lines of the plate and is mentioned in the scan note."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if rotate in (90, -90, 270):
        w, h = h, w
    s = min(1.0, 2600 / max(w, h))
    need = int(min_short / s) + 1
    if min(w, h) * s >= 500:          # only bands that would fall under 500 px are widened
        return box, False
    extra = (need - min(w, h) + 1) // 2
    across_y = (h <= w) != (rotate in (90, -90, 270))   # the short side of the saved image runs along source y
    if across_y:
        return (x0, max(0, y0 - extra), x1, y1 + extra), True
    return (max(0, x0 - extra), y0, x1 + extra, y1), True


def save_crop(src, box, out, rotate=0, mode="L"):
    if out.exists() and not FORCE:
        return
    im = Image.open(src).convert(mode)
    c = im.crop(box)
    if rotate:
        c = c.rotate(rotate, expand=True)
    s = min(1.0, 2600 / max(c.size))
    if s < 1:
        c = c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS)
    out.parent.mkdir(parents=True, exist_ok=True)
    c.save(out, quality=86)


def scan_file(site, sec):
    s = sec.lower().replace(" ", "-")
    return f"{KEY}/{site}-{s}.jpg"


def plate_desc(pk):
    leaf, cap, facing = PLATES[pk]
    return f"Hultzsch 1925, plate '{cap}' ({facing}; archive.org leaf {leaf})"


def section_ref(name, site=None):
    if name in SECTION_REF_NAMES:
        return SECTION_REF_NAMES[name]
    if site and site.get("ref_names", {}).get(name):
        return site["ref_names"][name]
    kind = (site or {}).get("ref_kind", "Rock Edict")
    return f"{kind} {name}"


def short_place(site):
    return site["place"].split(",")[0]


# ---------------------------------------------------------------------------
def intro_for(site, eds):
    slug = site["slug"]
    if slug == "girnar":
        body = (
            "<p>The Girnar rock stands at the foot of Mount Girnar, east of Junagadh in Gujarat. Its north-eastern face carries "
            "the fourteen Major Rock Edicts of the Maurya king Ashoka, who calls himself Devanampriya Priyadarsin "
            "('Beloved of the Gods', 'of gracious appearance'). They were cut in Brahmi script in the middle of the third century BCE: "
            "edicts III and IV say they were written twelve years after his consecration, and edict V refers to the thirteenth year. "
            "Girnar has the western version of the series. Its dialect keeps r where the eastern versions at Kalsi, Dhauli and "
            "Jaugada have l (<em>rājā</em> against <em>lājā</em>), and keeps some groups of consonants that they simplify "
            "(<em>prāṇa</em> against <em>pāna</em>).</p>"
            "<p>The edicts are laid out in two columns of ruled bands (I-V on the left, VI-XII on the right) with XIII and XIV below. "
            "Much of the thirteenth edict, which tells of the conquest of Kalinga, was blasted away during road building in the "
            "nineteenth century; two pieces of it were later recovered. The fourteen sections of this entry follow the edicts in order. "
            "Two short fragments below the thirteenth edict, one naming 'the entirely white elephant', are not included here.</p>")
    elif slug == "kalsi":
        body = (
            "<p>The Kalsi rock stands near the meeting of the Yamuna and Tons rivers, west of Dehradun in Uttarakhand, and is now "
            "kept in a shelter of the Archaeological Survey of India. It carries the most complete Brahmi copy of the fourteen "
            "Major Rock Edicts of Ashoka (Devanampriya Priyadarsin), cut in the middle of the third century BCE. Edicts I to XII "
            "and the first part of XIII fill the east face (39 lines); the rest of XIII and the whole of XIV are on the south face "
            "(23 lines); the north face bears the outline of an elephant labelled <em>gajatame</em>, 'the best elephant'.</p>"
            "<p>The thirteenth edict is complete here except for the opening lines of the south face, and it is the fullest Brahmi "
            "account of the conquest of Kalinga, Ashoka's remorse, and his 'conquest by dharma' reaching the Greek kings "
            "Antiyoga (Antiochus II), Tulamaya (Ptolemy II), Antekina (Antigonus Gonatas), Maka (Magas of Cyrene) and "
            "Alikyashudala (Alexander of Epirus or of Corinth). From edict X onwards the writer uses the letters s, sh and ś "
            "interchangeably for one sound, and separates words with a short stroke (shown |), as Hultzsch prints them.</p>")
    elif slug == "dhauli":
        body = (
            "<p>The Dhauli rock stands on a low hill south of Bhubaneswar in Odisha, the ancient Tosali, capital of the province of "
            "Kalinga that Ashoka conquered (Rock Edict XIII). Here, and at Jaugada, the series of Major Rock Edicts leaves out XI-XIII, "
            "the edict of the Kalinga war among them, and adds two Separate Edicts addressed to the king's officers in the conquered "
            "land. Above the inscription the rock is carved into the forepart of an elephant.</p>"
            "<p>The First Separate Edict is addressed to the <em>Mahāmātras</em> of Tosali who are judicial officers of the city: "
            "'All men are my children'; they must judge impartially, avoid anger and haste, and not let anyone be imprisoned or "
            "harshly treated without cause; inspectors will come every five years from the capital, and every three years from Ujjayini "
            "and Taxila. The Second Separate Edict, to the prince and the <em>Mahāmātras</em> of Tosali, concerns the unconquered peoples "
            "on the border: they should not fear the king, who wishes them only happiness and will forgive what can be forgiven. "
            "Both edicts are to be read out on the days of the Tishya constellation.</p>"
            "<p>The inscription is cut in three columns: Rock Edicts I-VI in the middle, VII-X and XIV with the Second Separate "
            "Edict on the right, and the First Separate Edict on the left. The rock is weathered and many letters are uncertain "
            "or lost; Hultzsch marks them with brackets and dots. Hultzsch translates the Rock Edicts II-X and XIV of Dhauli and "
            "Jaugada together, after the Jaugada texts; that joint translation is shown for them here. For Rock Edict I, of which "
            "only scattered words survive at Dhauli, his translation of the Jaugada version is shown.</p>")
    elif slug == "delhi-topra":
        body = (
            "<p>The Delhi-Topra pillar is a polished sandstone column that Ashoka set up at Topra (Haryana); the sultan Firoz Shah "
            "Tughluq (r. 1351-1388) had it brought to Delhi and raised on the roof of his palace citadel, the Firoz Shah Kotla. It is the only pillar that "
            "carries all seven Pillar Edicts. Edicts I-VI repeat the text found on the other Ashokan pillars; the seventh, the "
            "latest of Ashoka's dated edicts, is found only here. Edicts I, IV, V and VI are dated 26 years after his "
            "consecration and VII 27 years after it (c. 243-242 BCE).</p>"
            "<p>The edicts run round the four faces of the shaft: I-III on the north face, IV on the west, V on the south, and VI "
            "with the first part of VII on the east face; the rest of VII is a single band of eleven long lines running round the "
            "whole pillar below them. The pillar edicts speak of the king's officers, the <em>Lajūkas</em>, of the protection of "
            "animals, of mercy to prisoners condemned to death, and of the <em>Dharma-mahāmātras</em> sent to the Buddhist "
            "<em>Saṁgha</em>, the Brahmins, the Ājīvikas and the Jains (Nirgranthas). The whole text survives; small breaks are "
            "marked with dots and brackets.</p>")
    elif slug == "rummindei":
        body = (
            "<p>The Rummindei pillar stands at Lumbini in the Nepal Terai, beside the Maya Devi temple. Its inscription, five lines "
            "of Brahmi cut high on the polished shaft, records that Ashoka came in person to worship here twenty years after his "
            "consecration (c. 249 BCE) 'because the Buddha Śākyamuni was born here', set up a stone and the pillar, and reduced the "
            "village's tax. The pillar was uncovered in 1896, and the inscription fixed the site of the Buddha's birth, named "
            "Lumbini (Lummini) in Buddhist tradition. The inscription is complete.</p>"
            "<p>The section shows two images: a recent colour photograph of the inscription on the pillar, and Hultzsch's plate of "
            "an inked impression.</p>")
    elif slug == "nigali-sagar":
        body = (
            "<p>The Nigali Sagar (Nigliva) pillar lies in the Nepal Terai about thirteen miles (21 km) north-west of Lumbini; it is not "
            "in its original place, and only two pieces of its shaft survive. Its inscription records that Ashoka enlarged to double its size the stupa of the Buddha Konakamana "
            "(Kanakamuni, one of the Buddhas held to have preceded Gautama) fourteen years after his consecration, and later came "
            "to worship there. It is the oldest datable witness to the belief in earlier Buddhas. The beginnings of lines 3 and 4 "
            "are broken away; Hultzsch's English supplies the lost words in square brackets from the Rummindei inscription.</p>")
    elif slug == "calcutta-bairat":
        body = (
            "<p>The Calcutta-Bairat inscription (also called the Bhabru edict) is on a granite block found in 1840 by Captain Burt on a "
            "hill near Bairat in Rajasthan and taken to the Asiatic Society of Bengal in Calcutta. It is a letter from 'the Magadha king Priyadarśin' to the "
            "Buddhist <em>Saṁgha</em>: he declares his reverence for the Buddha, the Dharma and the Saṁgha, and names seven "
            "passages of scripture that he wishes monks, nuns and lay followers to hear and reflect on. It is the only Ashokan "
            "edict that names Buddhist texts, and the earliest list of Buddhist scripture. Several of the seven have been "
            "identified with suttas of the Pali canon (for example the Lāghulovāda with the Ambalaṭṭhika-Rāhulovāda Sutta, which "
            "speaks of lying). The eight lines are complete except for a few damaged letters.</p>")
    elif slug == "rupnath":
        body = (
            "<p>The Rupnath rock lies near a shrine of Siva (the Rupnath linga) at the foot of the Kaimur hills, about 35 miles "
            "(56 km) north of Jabalpur in Madhya Pradesh. It carries the Rupnath version of Ashoka's first Minor Rock Edict, an "
            "early text known from more than a dozen sites (Sahasram, Bairat, Maski, Brahmagiri and others). In it the king "
            "says that for more than two and a half years he has been a lay follower of the Buddha (here 'a Sakya') without "
            "much zeal, but for more than a year, since he went to the Samgha, he has been very zealous; that gods and men "
            "have been brought together in India; that even a humble man who exerts himself can reach heaven; and that the "
            "proclamation is to be engraved on rocks and stone pillars. The closing words give the figure 256, which Hultzsch "
            "takes as the number of nights the king had spent on tour.</p>"
            "<p>The six lines are long and the impression is printed in two halves, one above the other. Hultzsch reads all six "
            "lines; a few letters are damaged.</p>")
    elif slug == "allahabad-kosam-minor":
        body = (
            "<p>The Allahabad-Kosam pillar stands in the fort of Allahabad (Prayagraj); it was probably brought there from "
            "Kausambi (Kosam), about 30 miles (48 km) upstream on the Yamuna, and also carries the long inscription of the "
            "Gupta king Samudragupta and an inscription of the Mughal emperor Jahangir. Below Ashoka's six Pillar Edicts it has two "
            "short orders of his. The Queen's Edict tells the <em>Mahāmātras</em> to register the gifts of the second queen, "
            "Kāluvākī, mother of Tīvala, in her own name; it is the only edict that names a wife and a son of Ashoka. The "
            "Kausambi Edict, addressed to the <em>Mahāmātras</em> of Kausambi, orders that a monk or nun who splits the "
            "Buddhist <em>Saṁgha</em> is to be dressed in white (the dress of lay people) and made to live outside the "
            "monastery; the same order is found on the Sanchi and Sarnath pillars. Much of the Kausambi Edict is lost, and "
            "both edicts are overwritten by later Nagari inscriptions. This entry gives these two edicts; the six Pillar "
            "Edicts of this pillar are not yet included.</p>")
    elif slug == "sahasram":
        body = (
            "<p>The Sahasram inscription is cut on the wall of a small cave shelter near the top of the Chandan Shahid hill, "
            "east of Sasaram (Sahasram) in Bihar. It is a version of Ashoka's first Minor Rock Edict, the text also found at "
            "Rupnath, Bairat, Maski and Brahmagiri: the king says he has been a lay follower (<em>upāsaka</em>) for some "
            "years without much zeal, but for more than a year has been very zealous, and that even a humble man who exerts "
            "himself can reach heaven. The Sahasram copy is the one that names the number of nights the king had spent on "
            "tour, 256, in words and in figures, and asks for the text to be cut on rocks and on stone pillars.</p>"
            "<p>Much of the upper middle of the rock is broken away. Hultzsch prints in double brackets the letters that are "
            "now lost but could still be seen on an old photograph of the rock; single brackets mark damaged letters and dots "
            "lost ones. His plate gives two images of the rock: a photograph by J. D. Beglar and an inked impression; only the "
            "impression is shown here.</p>")
    elif slug in INTROS:
        body = INTROS[slug]
    else:
        body = ""
    if site.get("en_intro"):
        body += site["en_intro"]
    elif site.get("en_ref") and not site["en_ref"].get("joint"):
        body += ("<p><strong>The English.</strong> Hultzsch translates the Pillar Edicts once, after his Delhi-Topra text, and "
                 "prints the other pillars without a translation, since their wording is nearly the same. Each section "
                 "here therefore shows his Delhi-Topra English for the same edict" +
                 (", limited to the sections (A), (B) ... whose words survive on this pillar" if site["en_ref"].get("ranges") else "") +
                 ". Small differences of wording between the pillars are not reflected in it, and each section's note says so.</p>")
    obj = site.get("object", "rock")
    common = (
        f"<p><strong>Sources.</strong> Original text and English: {html.escape(HULTZSCH)}, transcribed from the page images of "
        f"the archive.org scan (public domain). Images: Hultzsch's collotype plates of inked impressions (estampages) of the "
        f"{html.escape(short_place(site) if short_place(site).lower().endswith(obj) else short_place(site) + ' ' + obj)}, taken on the stone for the Archaeological Survey of India. An impression is a contact copy pressed on paper from the "
        "inscribed surface itself, not a drawing; each section's image is the part of the plate that carries that text, "
        "with the plate's own numerals and line numbers in the margins.</p>"
        "<p><strong>Reading the text.</strong> Line numbers are Hultzsch's lines on the stone. Letters in square brackets are "
        "damaged or uncertain on the stone; dots mark lost letters. The capital letters in brackets, (A), (B) ..., are "
        "Hultzsch's sentence divisions and are the same in the transliteration and the English. Hultzsch's footnotes, which "
        "record other scholars' readings and his corrections, are not reproduced.</p>")
    return body + common


# ---------------------------------------------------------------------------
def build():
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    for pk, (leaf, cap, facing) in PLATES.items():
        fetch_leaf(leaf)
    for k, ph in PHOTOS.items():
        if not ph["path"].exists():
            ph["path"].parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["curl", "-sL", "-m", "600", "-A", UA, "-o", str(ph["path"]), ph["url"]], check=True)

    common_verif = {
        "scan_source": f"Collotype plates of inked impressions in {HULTZSCH}; archive.org scan {IA_PAGE} "
                       "(digitized by Artur Karp, University of Warsaw), page images fetched at full resolution from the "
                       "archive.org BookReader image service",
        "scan_license": "Public Domain Mark 1.0 (archive.org item); plates published 1925, public domain",
        "original_text_source": f"Hultzsch's transliteration in {HULTZSCH}, transcribed from the page images of {IA_PAGE} "
                                "(the archive.org OCR used as a starting point and corrected line by line on the images)",
        "original_text_license": "public domain (published 1925; E. Hultzsch died 1927)",
        "translation_source": f"Hultzsch's English translation in {HULTZSCH}, read from the page images of {IA_PAGE}",
        "translation_license": "public domain (published 1925; E. Hultzsch died 1927)",
        "translator": "E. Hultzsch (1925)",
        "verified_date": TODAY,
    }

    rows = []
    for order, site in enumerate(SITES, 1):
        eds = parse_proof(PROOF / site["proof"])
        sections = []
        local = []
        plate_keys = []
        place = short_place(site)
        obj = site.get("object", "rock")
        eds = [e for e in eds if e["name"] not in site.get("skip", ())]
        for ed in eds:
            name = ed["name"]
            if name not in site["sections"]:
                raise SystemExit(f"{site['slug']}: no image config for section {name}")
            spec = site["sections"][name]
            if isinstance(spec, dict):           # several crops (e.g. the two halves of a plate), files may be shared
                crops = spec["crops"]
            else:
                (pk0, bx0, by0, bx1, by1), what0 = spec
                crops = [(pk0, (bx0, by0, bx1, by1), what0, None)]
            for c_ in crops:
                if c_[0] not in plate_keys:
                    plate_keys.append(c_[0])
            first, last = ed["lines"][0][0], ed["lines"][-1][0]
            lines_ref = f"line {first}" if first == last else f"lines {first}-{last}"
            pages, notes = [], []
            ph = site.get("photos", {}).get(name)
            if ph:
                pkey, box, pwhat = ph
                out_p = scan_file(site["slug"], name + "-photo")
                save_crop(PHOTOS[pkey]["path"], box, ROOT / "site" / "assets" / "scans" / out_p, mode="RGB")
                pages.append(out_p)
                notes.append(f"Photograph of the stone: {PHOTOS[pkey]['credit']}, cropped to {pwhat}.")
            place_obj = place if place.lower().endswith(obj) else f"{place} {obj}"   # avoid 'pillar pillar'
            for ci, (pk, (x0, y0, x1, y1), what, fname) in enumerate(crops):
                leaf = PLATES[pk][0]
                out_rel = f"{KEY}/{fname}" if fname else scan_file(site["slug"], name)
                rot = site.get("rotate", {}).get(name, 0)
                box, padded = pad_box((x0, y0, x1, y1), rot)
                if padded:
                    what += "; a narrow strip of the neighbouring lines is included above and below"
                save_crop(fetch_leaf(leaf), box, ROOT / "site" / "assets" / "scans" / out_rel, rotate=rot)
                if out_rel not in pages:
                    pages.append(out_rel)
                lead = (f"Inked impression (estampage) of the {place_obj}, not a photograph of the stone: " if ci == 0
                        else "Second image, also an inked impression: ")
                notes.append(f"{lead}{plate_desc(pk)}, cropped to {what}.")
            for p_ in pages:
                if p_ not in local:
                    local.append(p_)
            note = " ".join(notes) + (f" Checked on the image against the transcription ({lines_ref}). "
                                      f"Text and English: Hultzsch 1925, {ed['pages']} (archive.org {ed['leaves']}).")
            en = ed["en"]
            if not en and site.get("en_ref"):
                ref = site["en_ref"]
                en, rng = ref_english(site, name)
                part = (f"sections ({rng[0]})" + (f" to ({rng[1]})" if rng[1] != rng[0] else "")
                        + ", the sections whose words survive on this stone") if rng else "the whole edict"
                note = note.replace(f"Text and English: Hultzsch 1925, {ed['pages']}", f"Text: Hultzsch 1925, {ed['pages']}")
                ref_pages = _REF_CACHE[ref['proof']][name]['pages']
                if name in site.get("en_notes", {}):
                    note += " " + site["en_notes"][name].format(pages=ref_pages)
                elif ref.get("joint"):
                    note += (f" English: Hultzsch's joint translation of the {place} and {ref['place']} versions ('Translation "
                             f"({place} and {ref['place']})'), printed after the {ref['place']} text (Hultzsch 1925, {ref_pages}); "
                             "square brackets in it mark words lost in both versions, so words in it without brackets may be "
                             "lost on this rock and survive only at " + ref['place'] + ".")
                else:
                    note += (f" Hultzsch prints no English for the {place} version. The English shown is his translation of "
                             f"the {ref['place']} version of the same edict, {part} (Hultzsch 1925, {ref_pages}); "
                             "it renders that text, so where this version differs in wording or has lost letters (dots in the "
                             "transliteration), the English goes beyond what this stone shows.")
            elif name in site.get("en_notes", {}):
                note += " " + site["en_notes"][name].format(pages=ed["pages"])
            assert en, (site["slug"], name, "no English")
            sections.append({
                "section": name,
                "original_ref": f"{section_ref(name, site)}, {place}, {lines_ref} (Hultzsch 1925, {ed['pages']})",
                "original_text": orig_html(ed["lines"]),
                "text": en_html(en),
                "scan_pages": pages,
                "scan_note": note,
            })
        tid = PREFIX + site["slug"]
        verif = dict(common_verif)
        photo_keys = [v[0] for v in site.get("photos", {}).values()]
        if photo_keys:
            verif["scan_source"] = (common_verif["scan_source"] + "; photograph: " +
                                    "; ".join(f"{PHOTOS[k]['credit']}, {PHOTOS[k]['page']}" for k in dict.fromkeys(photo_keys)))
            verif["scan_license"] = (common_verif["scan_license"] + "; photograph: " +
                                     "; ".join(PHOTOS[k]["license"] for k in dict.fromkeys(photo_keys)))
        if site.get("en_ref") and site["en_ref"].get("joint"):
            verif["translation_source"] = (common_verif["translation_source"] + f"; for the Rock Edicts, Hultzsch's joint "
                                           f"translation of the {place} and {site['en_ref']['place']} versions, printed after the "
                                           f"{site['en_ref']['place']} texts, as each section's note says")
        elif site.get("en_ref"):
            verif["translation_source"] = (common_verif["translation_source"] + f"; Hultzsch prints no English for this "
                                           f"{obj}, so his translation of the {site['en_ref']['place']} version of the same "
                                           "edicts is used, as each section's note says")
        verif["scan_manuscript"] = site["manuscript"]
        verif["scan_mapping"] = site.get("mapping", (
            "Edict to lines: Hultzsch's line numbers. Lines to image: the edict numerals and line numbers printed "
            "in the margins of Hultzsch's plates, checked on each crop by counting the lines of the band "
            "against the transcription."))
        verif["scan_mapping_urls"] = [leaf_view(PLATES[pk][0]) for pk in plate_keys] + \
            [PHOTOS[k]["page"] for k in dict.fromkeys(photo_keys)]
        verif["scan_local_paths"] = local
        intro = intro_for(site, eds)
        desc = site["desc"]
        entry = {
            "id": tid, "slug": tid, "title": site["title"],
            "language": "Ashokan Prakrit (Hultzsch transliteration) / English (Hultzsch 1925)",
            "source": (f"{site['place']}, {obj} inscription of Ashoka; Hultzsch's collotype plates of inked impressions (1925)"
                       + ("; photograph of the stone (Wikimedia Commons)" if photo_keys else "")
                       + "; Hultzsch's transliteration and English (CII I, 1925), read from the archive.org scan"),
            "description": desc,
            "introduction": intro,
            "translator_notes": [
                "Hultzsch translates dhamma as 'morality'; other translators use 'Dharma' or 'righteousness'.",
                "Words in round brackets in the English are Hultzsch's additions for sense; words in square brackets render damaged letters.",
            ],
            "translation": sections,
            "verification": verif,
        }
        (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, ensure_ascii=False, indent=1), encoding="utf-8")
        captions = []
        for sec in sections:
            for p_ in sec["scan_pages"]:
                kind = "photograph" if p_.endswith("-photo.jpg") else "inked impression, Hultzsch 1925"
                captions.append({"file": p_, "caption": f"{place}, {section_ref(sec['section'], site)} ({kind})"})
        rows.append({
            "id": tid, "slug": tid, "order": order, "title": site["title"], "author_id": "ashoka",
            "language": "Ashokan Prakrit", "era": "Axial Age", "tradition": "buddhist", "category": "inscription",
            "date_approx": site["date_approx"], "century": -3,
            "source": entry["source"], "description": desc,
            "themes": ["ashoka", "edicts-of-ashoka", "mauryan", "brahmi", "prakrit", "inscription", "dharma",
                       site["slug"]] + site.get("themes", []) + ["verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": captions},
        })

    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX, "label": "Edicts of Ashoka", "group": "India", "date_sort": -250,
            "author_name": "Ashoka (Devanampriya Priyadarsin), Maurya king (r. c. 268-232 BCE)",
            "source_url": IA_PAGE,
            "critical_edition": "E. Hultzsch, Inscriptions of Asoka (CII I, 1925), transliteration read from the scan",
            "translator_name": "E. Hultzsch (1925)",
            "original_lang_label": "Ashokan Prakrit · Hultzsch transliteration",
            "original_lang_code": "pra",
            "edition_label": "",
            "search_terms": "ashoka asoka edicts rock edicts pillar edicts minor rock edict maurya brahmi prakrit dhamma "
                            "dharma kalinga girnar kalsi rupnath devanampiya piyadasi buddhist inscriptions",
            "description": ("The edicts of the Maurya king Ashoka (c. 260-232 BCE), the earliest datable writing in India, "
                            "rock by rock: E. Hultzsch's 1925 transliteration and English, each edict shown on the inked "
                            "impression of the stone that carries it."),
        },
        "texts": rows,
    }
    COLL.write_text(json.dumps(coll, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(rows)} entries, {sum(len([e for e in parse_proof(PROOF / s['proof']) if e['name'] not in s.get('skip', ())]) for s in SITES)} sections")


if __name__ == "__main__":
    build()
