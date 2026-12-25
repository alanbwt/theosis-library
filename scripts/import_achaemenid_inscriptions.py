#!/usr/bin/env python3
"""Import the Old Persian royal inscriptions of Cyrus, Darius and Xerxes (key: achaemenid-inscriptions).

Entries (one per inscription; sections are Tolman's paragraphs, each with the lines of the stone it covers):
  CMa  Cyrus, Pasargadae            2 lines   1 section
  DE   Darius, Ganj Nameh           20 lines  2 sections
  DPa  Darius, Tachara, Persepolis  6 lines   1 section
  XPa  Xerxes, Gate of All Nations  20 lines  4 sections
  XE   Xerxes, Ganj Nameh           20 lines  2 sections
  XV   Xerxes, rock of Van          27 lines  3 sections

Chain of evidence
  Photographs  Wikimedia Commons, cached in data/sources/achaemenid-inscriptions/photos/ (credits in PHOTOS
               below and in commons_meta.json). Only photographs of the monuments are used; no drawings.
  Text         H. C. Tolman, Ancient Persian Lexicon and the Texts of the Achaemenidan Inscriptions
               Transliterated and Translated (1908), pp. 31-56: transliteration with his line numbers and his
               English, transcribed from the page images (archive.org cu31924026893150) into
               data/sources/achaemenid-inscriptions/tolman_1908_transcription.txt and proofread against them.
  Mapping      Old Persian is a syllabary of 36 signs with a slanting word divider. Tolman's transliteration
               of every line was converted to the signs it stands for and compared, line by line, with the
               photograph (the conversion was itself checked against the ARIo sign transcriptions). For each
               panel the corners of the Old Persian text block (quad) and the positions of the ruled lines
               between the rows (ys, measured on the squared image) are recorded in PANELS; a section image is
               the rows of its lines, squared to the rulings, with a margin of a third of a row or a little more.
               The row boundaries are rulings measured on the photograph (in the shadowed top rows of the two
               sunlit Ganj Nameh photographs the rows were found by brightening the image), every panel was
               then checked by reading, and the signs read in each section are recorded in its scan_note,
               together with what is hidden or could not be read.

Run:  python3 scripts/import_achaemenid_inscriptions.py
Re-runnable; rewrites the scans, the six published entries and data/collections/achaemenid-inscriptions.json.
"""
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = None

ROOT = Path(__file__).resolve().parent.parent
KEY = "achaemenid-inscriptions"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (non-commercial research)"

TOLMAN_URL = "https://archive.org/details/cu31924026893150"
TOLMAN = ("H. C. Tolman, Ancient Persian Lexicon and the Texts of the Achaemenidan Inscriptions Transliterated and "
          "Translated (Vanderbilt Oriental Series VI; New York: American Book Company, 1908)")
TOLMAN_LICENSE = "public domain (published in the United States in 1908; Tolman died in 1923)"
MAX_SIDE = 2000
QUALITY = 82

# ------------------------------------------------------------------ photographs
PHOTOS = {
    "cma_r": dict(file="Palace_S_of_Cyrus_inscription.jpg", title="File:Palace S of Cyrus inscription.jpg",
                  by="Carole Raddato", lic="CC BY-SA 2.0", year="2019"),
    "cma_t": dict(file="I_am_Cyrus_Achaemenid_King_-_Pasargadae.JPG", title="File:I am Cyrus, Achaemenid King - Pasargadae.JPG",
                  by="Truth Seeker (Persian Wikipedia)", lic="CC BY-SA 3.0", year="2010"),
    "de_m": dict(file="Darius_Inschrift.JPG", title="File:Darius Inschrift.JPG",
                 by="Klaus-Norbert Müller", lic="CC BY-SA 3.0", year="2008"),
    "de_h": dict(file="ganjnameh_01b353fd.jpg", title="File:گنجنامه کتیبه بالایی.jpg",
                 by="Homan pedia", lic="CC BY-SA 4.0", year="2020"),
    "xe_m": dict(file="Xerxes_Inschrift.JPG", title="File:Xerxes Inschrift.JPG",
                 by="Klaus-Norbert Müller", lic="CC BY-SA 3.0", year="2008"),
    "xe_h": dict(file="ganjnameh_314fcb6d.jpg", title="File:گنجنامه کتیبه پایینی.jpg",
                 by="Homan pedia", lic="CC BY-SA 4.0", year="2020"),
    "dpa": dict(file="Persepolis_Palace_of_Darius_Inscription_DPa_b134d7a8.jpg",
                title="File:Persepolis, Palace of Darius, Inscription DPa.jpg",
                by="Marco Prins", lic="CC0 1.0 (public domain dedication)", year="2020"),
    "xpa": dict(file="Inscription_at_Gate_of_all_Nations_1.jpg", title="File:Inscription at Gate of all Nations 1.jpg",
                by="Davide Mauro", lic="CC BY-SA 4.0", year="2016"),
    "xv": dict(file="Xerxes_Cuneiform_Van.JPG", title="File:Xerxes Cuneiform Van.JPG",
               by="Bjørn Christian Tørrissen", lic="CC BY-SA 3.0", year="2009"),
}


def page_url(pid):
    return "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(PHOTOS[pid]["title"].replace(" ", "_"), safe=":/,()")


def credit(pid):
    p = PHOTOS[pid]
    return f"{p['by']}, {p['year']}, Wikimedia Commons, {p['lic']}"


def photo(pid):
    """Open a cached photograph; fetch it from Commons (politely, once) when the cache is empty."""
    p = PHOTOS[pid]
    path = SRC / "photos" / p["file"]
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(p["title"][5:])
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        time.sleep(1.5)
        with urllib.request.urlopen(req, timeout=120) as r:   # an HTTP 429 stops the run; wait and run again
            path.write_bytes(r.read())
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


# ------------------------------------------------------------------ geometry
# quad: top-left, top-right, bottom-right, bottom-left of the Old Persian text block in source pixels.
# ys:   positions of the rulings between rows, in pixels of the squared block (0 = top edge of the quad);
#       ys[k-1] is the ruling above line k and ys[k] the ruling below it. Where no ys is given the rows
#       divide the block evenly (checked on the photograph).
# curves: rulings that are not straight on the photograph, as (x, y) points in the squared block.
# mx:   margin kept left and right of the block; m: margin above and below, as a share of a row.
PANELS = {
    "xv": dict(photo="xv", quad=[(330, 477), (1690, 544), (1690, 2057), (330, 2078)], n=27,
               ys=[26, 82, 137, 191, 243, 297, 353, 410, 465, 522, 582, 637, 696, 755, 815, 874, 930, 988, 1046,
                   1104, 1163, 1221, 1280, 1338, 1397, 1452, 1510, 1568],
               curves={8: [(40, 459), (360, 465), (680, 470), (1000, 467), (1320, 466)],
                       9: [(40, 514), (200, 519), (360, 522), (680, 526), (1000, 525), (1320, 522)],
                       15: [(20, 846), (140, 855), (260, 862), (380, 867), (540, 871), (700, 874), (1060, 876), (1340, 870)],
                       16: [(20, 899), (140, 909), (260, 917), (380, 922), (540, 926), (660, 930), (1340, 929)],
                       27: [(20, 1506), (140, 1520), (260, 1539), (380, 1552), (500, 1560), (620, 1566), (740, 1571),
                            (980, 1575), (1340, 1570)]},
               mx=(22, 25), m=0.4),
    "de_m": dict(photo="de_m", quad=[(20, 330), (1090, 330), (1090, 1880), (20, 1880)], n=20,
                 ys=[3, 66, 128, 190, 256, 336, 419, 501, 581, 660, 745, 827, 909, 995, 1077, 1162, 1250, 1334, 1413,
                     1494, 1575], mx=(15, 25)),
    "de_h": dict(photo="de_h", quad=[(40, 262), (1040, 262), (1040, 1672), (40, 1672)], n=20,
                 ys=[0, 64, 128, 192, 253, 320, 391, 460, 530, 599, 674, 745, 816, 892, 964, 1041, 1119, 1194, 1266,
                     1339, 1410], mx=(30, 12)),
    "xe_m": dict(photo="xe_m", quad=[(190, 270), (1105, 345), (1105, 1760), (190, 1685)], n=20,
                 ys=[-25, 37, 100, 170, 240, 310, 380, 450, 520, 591, 665, 738, 811, 884, 959, 1034, 1108, 1182, 1257,
                     1335, 1410], mx=(25, 25)),
    "xe_h": dict(photo="xe_h", quad=[(235, 45), (1425, 45), (1425, 1885), (235, 1885)], n=20,
                 ys=[0, 87, 174, 261, 348, 435, 522, 610, 696, 785, 879, 970, 1063, 1157, 1253, 1349, 1447, 1544, 1644,
                     1743, 1840], mx=(25, 25)),
    "xpa": dict(photo="xpa", quad=[(1752, 856), (2697, 1437), (2872, 2286), (1880, 1718)], n=20, mx=(14, 14)),
    "cma_t": dict(photo="cma_t", quad=[(127, 62), (3085, 398), (3090, 808), (128, 495)], n=2, mx=(60, 60), m=0.22),
}


def homography(dst, src):
    """8 coefficients mapping a point of the squared block (dst) to the source photograph (src)."""
    import numpy as np
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def dist(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def interp(points, x):
    if x <= points[0][0]:
        return points[0][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def panel_rows(pid, a, b):
    """The rows of lines a..b of a panel, squared to the rulings. Never larger than the source resolution."""
    P = PANELS[pid]
    q = P["quad"]
    w = int(min(dist(q[0], q[1]), dist(q[3], q[2])))
    h = int(min(dist(q[0], q[3]), dist(q[1], q[2])))
    c = homography([(0, 0), (w, 0), (w, h), (0, h)], q)

    def src(x, y):
        d = c[6] * x + c[7] * y + 1
        return ((c[0] * x + c[1] * y + c[2]) / d, (c[3] * x + c[4] * y + c[5]) / d)

    n = P["n"]
    ys = P.get("ys") or [h * i / n for i in range(n + 1)]
    curves = P.get("curves", {})
    top = (lambda x: interp(curves[a - 1], x)) if (a - 1) in curves else (lambda x: ys[a - 1])
    bot = (lambda x: interp(curves[b], x)) if b in curves else (lambda x: ys[b])
    row = (ys[-1] - ys[0]) / n
    mt = mb = P.get("m", 0.35) * row
    ml, mr = P.get("mx", (20, 20))
    W = w + ml + mr
    xs = list(range(0, W, 40)) + [W]
    im = photo(P["photo"])
    # keep the margins inside the photograph (no black edges)
    while mt > 0 and min(src(x - ml, top(x - ml) - mt)[1] for x in xs) < 0:
        mt -= 1
    while mb > 0 and max(src(x - ml, bot(x - ml) + mb)[1] for x in xs) > im.height - 1:
        mb -= 1
    H = round(sum(bot(x - ml) - top(x - ml) for x in xs) / len(xs) + mt + mb)
    bands = 12
    mesh = []
    for x0, x1 in zip(xs, xs[1:]):
        for k in range(bands):
            y0, y1 = H * k / bands, H * (k + 1) / bands

            def pt(tx, ty):
                rx = tx - ml
                t0, t1 = top(rx) - mt, bot(rx) + mb
                return src(rx, t0 + (t1 - t0) * ty / H)

            nw, sw, se, ne = pt(x0, y0), pt(x0, y1), pt(x1, y1), pt(x1, y0)
            mesh.append(((x0, round(y0), x1, round(y1)), (*nw, *sw, *se, *ne)))
    return im.transform((W, H), Image.MESH, mesh, Image.BICUBIC)


def save(im, name):
    if max(im.size) > MAX_SIDE:
        s = MAX_SIDE / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    im.save(SCAN_DIR / name, "JPEG", quality=QUALITY, optimize=True, progressive=True)
    return f"{KEY}/{name}"


# ------------------------------------------------------------------ Tolman's text
def parse_tolman():
    out, cur, par = {}, None, None
    for ln in (SRC / "tolman_1908_transcription.txt").read_text(encoding="utf-8").splitlines():
        if ln.startswith("#") or not ln.strip():
            continue
        if ln.startswith("=== "):
            cur = {"key": ln[4:].strip(), "pars": []}
            out[cur["key"]] = cur
        elif ln.startswith("tolman:"):
            cur["siglum"], cur["text_pages"], cur["tr_pages"] = [s.strip() for s in ln[7:].split("|")]
        elif ln.startswith("place:"):
            cur["place"] = ln[6:].strip()
        elif ln.startswith("--- "):
            par = {"n": int(ln[4:])}
            cur["pars"].append(par)
        elif ln.startswith("O: "):
            par["O"] = ln[3:].strip()
        elif ln.startswith("E: "):
            par["E"] = ln[3:].strip()
    return out


def original_html(o):
    """Tolman's transliteration with his line numbers as raised figures."""
    return re.sub(r"\{(\d+)\}", r"<sup>\1</sup>", o)


def line_span(pars, i):
    """First and last line of the stone touched by paragraph i (a paragraph may begin inside a line)."""
    nums = [int(n) for n in re.findall(r"\{(\d+)\}", pars[i]["O"])]
    first = nums[0] if pars[i]["O"].startswith("{") else nums[0] - 1 if nums else None
    if first is None:                                   # paragraph wholly inside one line
        prev = [int(n) for p in pars[:i] for n in re.findall(r"\{(\d+)\}", p["O"])]
        first = prev[-1]
    last = nums[-1] if nums else first
    return first, last


# ------------------------------------------------------------------ the six inscriptions
SHARED_NOTES = [
    "The Old Persian is given in H. C. Tolman's transliteration of 1908 and the English is his translation, both transcribed "
    "from the pages of his book and proofread against them. His readings and spellings are kept as printed, including where "
    "later editions read differently (he writes vazarka where editions now write vazraka).",
    "A raised figure stands before the first word of each line of the inscription, as Tolman numbers the lines; a hyphen "
    "before a raised figure marks a word that runs over from one line to the next. The figures of his footnotes are left out.",
    "Round brackets in the English are Tolman's own additions to complete the sense.",
]

ENTRIES = [
    dict(
        slug="cma-pasargadae", tkey="cma", siglum="CMa", order=1, author_id="cyrus-ii",
        title="Cyrus at Pasargadae: \"I am Cyrus the king, an Achaemenid\" (CMa)",
        date_approx="c. 540-500 BCE", century=-6,
        place="Pasargadae (Fars, Iran)", monument="Pasargadae, Palace S, stone pillar with the trilingual inscription CMa "
        "(Old Persian, Elamite, Babylonian); a second copy on another pillar of the site",
        themes=["cyrus", "pasargadae", "achaemenid", "old-persian", "cuneiform", "royal-inscription", "persia", "verified"],
        description="The two-line Old Persian inscription on the palace pillars of Pasargadae, \"I am Cyrus the king, an "
                    "Achaemenid\", with two photographs of the stone, Tolman's 1908 transliteration and his English.",
        intro=(
            "<p><strong>CMa</strong> is the short inscription carved high on the stone pillars of the palaces of "
            "<strong>Cyrus the Great</strong> at Pasargadae, his capital in Fars. It is written three times over: two lines of "
            "Old Persian, then one line of Elamite and one of Babylonian, each saying the same thing: \"I am Cyrus the king, "
            "an Achaemenid.\"</p>"
            "<p>The palaces were built in Cyrus's reign (559-530 BCE). Many scholars think the Old Persian lines were added "
            "under Darius I, after 520 BCE, when the Old Persian script came into use; the inscription names Cyrus in either "
            "case, and the date given here covers both views.</p>"
            "<p>The text and translation are those of H. C. Tolman (1908), who calls it the Inscription of Murghab after the "
            "plain where Pasargadae lies. The photographs show the Old Persian lines on two of the pillars.</p>"
        ),
        notes=["Tolman's heading: \"Inscription of Murghab. On monolith, above winged figure clad in long garments, repeated on "
               "other pillars; Persian, Elamite, Babylonian.\" The winged figure is the relief of Gate R; the photographs here are "
               "of copies on palace pillars."],
        context=("cma_r", "cma-pasargadae-palace-s.jpg",
                 "Pasargadae, Palace S: the pillar with CMa. The upper two lines are the Old Persian; the single lines below are "
                 "the Elamite and Babylonian versions"),
        sections=[dict(par=0, images=[
            ("box", "cma_r", (700, 590, 3740, 1400), "cma-old-persian-palace-s.jpg",
             "CMa, the two Old Persian lines on the pillar of Palace S"),
            ("rows", "cma_t", (1, 2), "cma-old-persian-second-pillar.jpg",
             "CMa, the two Old Persian lines on a second pillar, in raking light"),
        ], note=(
            "The two Old Persian lines of the pillar, in two photographs. First image (Palace S, Carole Raddato): cropped to "
            "the framed Old Persian lines, with the bare stone above and below. Second image (another pillar, Truth Seeker): "
            "the Old Persian lines squared from a slightly oblique view; the round stickers are survey targets on the stone. "
            "Read sign by sign on both: line 1 a-d-m : ku-u-ru-u-š : x-š-a-y, line 2 θ-i-y : h-x-a-m-n-i-š-i-y, with the "
            "slanting word divider after adam and after Kūruš in line 1 and after xšāyaθiya in line 2. This is Tolman's "
            "division of the lines (xšāya- / θiya). The Elamite and Babylonian lines lower on the pillar are outside the crops."))],
    ),
    dict(
        slug="de-ganj-nameh", tkey="de", siglum="DE", order=2, author_id="darius-i",
        title="Darius I at Ganj Nameh, Mount Alvand (DE)",
        date_approx="c. 520-486 BCE", century=-6,
        place="Ganj Nameh, Mount Alvand, near Hamadan (Iran)",
        monument="Ganj Nameh, Mount Alvand near Hamadan: rock niche of Darius I (the upper left of the two niches), inscription DE, "
                 "three columns of 20 lines; the Old Persian is the left column",
        themes=["darius", "ganj-nameh", "hamadan", "ecbatana", "ahura-mazda", "achaemenid", "old-persian", "cuneiform",
                "royal-inscription", "persia", "verified"],
        description="The rock inscription of Darius I at Ganj Nameh near Hamadan: praise of Ahura Mazda the creator and the titles "
                    "of the king, 20 lines of Old Persian with photographs of the rock, Tolman's 1908 transliteration and his English.",
        intro=(
            "<p><strong>DE</strong> is cut into a granite face of Mount Alvand at <strong>Ganj Nameh</strong>, a few miles from "
            "Hamadan, the ancient Ecbatana, beside the old road over the mountain. Two niches stand side by side: the one on the "
            "left, set a little higher, is of Darius I (reigned 522-486 BCE) and the one on the right of his son Xerxes. Each "
            "holds three columns of twenty lines, in Old Persian, Elamite and Babylonian.</p>"
            "<p>The text is a creed in small: Ahura Mazda, the great god, made earth, sky, man and man's happiness, and made "
            "Darius king; then the king's titles and descent. The same opening stands at the head of many inscriptions of "
            "Darius and Xerxes.</p>"
            "<p>Text and translation are H. C. Tolman's (1908), who calls the place Elvend. Each section shows the rows of the "
            "Old Persian column it covers, in two photographs taken in different light.</p>"
        ),
        notes=["Tolman's heading: \"Inscriptions of Elvend. Dar. Elv. On steep rock in niche to left; Persian, Elamite, Babylonian.\""],
        context=("de_h", "de-ganj-nameh-darius-niche.jpg",
                 "Ganj Nameh, the niche of Darius: three columns of 20 lines; the Old Persian is the left column. The top rows are "
                 "in the shadow of the niche"),
        sections=[
            dict(par=1, images=[
                ("rows", "de_m", (1, 11), "de-lines-01-11-diffuse-light.jpg", "DE lines 1-11, Old Persian column, in diffuse light"),
                ("rows", "de_h", (1, 11), "de-lines-01-11-sunlight.jpg", "DE lines 1-11, Old Persian column, in sunlight (lines 1-3 in shadow)"),
            ], note=(
                "Rows 1 to 11 of the 20 rows of the Old Persian (left) column, squared to the ruled lines. First image (Klaus-Norbert "
                "Müller, diffuse light): rows 1 and 2 are worn and dark under the upper edge of the niche and their signs could "
                "not be read here; they are the two rows above the row that begins a-d-a : h-y : a-v-m (line 3). Read from there: "
                "line 3 a-d-a : h-y : a-v-m : a-s-m-a, line 7 h-y : d-a-r-y-v-u-m : x-š-a-y, line 11 f-r-m-a-t-a-r-m : a-d-m. "
                "Second image (Homan pedia, sunlight): rows 1 to 3 are in the shadow of the niche and the left end of rows 4 to 8 "
                "in the shadow of its side wall; read on the lit stone: line 4 a-d-a : h-y : m-r-t-i-y (after n-m in the shadow), line 6 a-d-a : "
                "m-r-t-i-y-h-y-a, line 7 h-y : d-a-r-y-v-u-m : x-š-a-y, line 10 i-y-m : a-i-v-m : p-ru-u-n-a-m, line 11 "
                "f-r-m-a-t-a-r-m : a-d-m. The paragraph ends with framātāram; the word adam after it in line 11 opens the next section.")),
            dict(par=2, images=[
                ("rows", "de_h", (11, 20), "de-lines-11-20-sunlight.jpg", "DE lines 11-20, Old Persian column, in sunlight"),
                ("rows", "de_m", (11, 20), "de-lines-11-20-diffuse-light.jpg", "DE lines 11-20, Old Persian column, in diffuse light"),
            ], note=(
                "Rows 11 to 20 of the Old Persian (left) column, squared to the ruled lines; the section begins with adam, the last "
                "word of line 11, so line 11 is shown in both sections. First image (Homan pedia, sunlight), read: line 11 "
                "f-r-m-a-t-a-r-m : a-d-m, line 12 d-a-r-y-v-u-š : x-š-a-y-θ-i, line 15 ends d-h-y-u-n-a-m : p, line 16 "
                "ru-u-z-n-a-n-a-m, line 18 ends du-u-r-i-y, line 19 a-p-i-y : vi-i-š-t-a-s-p-h-y, line 20 a : p-u-ç. A dark "
                "stain and a crack cross the left of lines 13 to 17, and a hole broken in the rock interrupts line 19. The "
                "ledge of rock in front of the niche hides line 20 after its first signs. Second image (Klaus-Norbert Müller, "
                "diffuse light): the same rows; lines 11 to 13 read as above, and lines 14 to 20 are more weathered on this "
                "photograph but agree where signs are clear (line 19 begins a-p-i-y). Here the ledge hides the right half of "
                "line 20. The last word of the section, Haxāmanišiya, stands in the part of line 20 behind the ledge and is "
                "not visible on either photograph.")),
        ],
    ),
    dict(
        slug="dpa-persepolis-tachara", tkey="dpa", siglum="DPa", order=3, author_id="darius-i",
        title="Darius I, Palace of Darius (Tachara) at Persepolis (DPa)",
        date_approx="c. 500-486 BCE", century=-5,
        place="Persepolis (Fars, Iran)",
        monument="Persepolis, Palace of Darius (Tachara), door jamb: inscription DPa above the relief of the king, the Old Persian "
                 "version, 6 lines",
        themes=["darius", "persepolis", "tachara", "achaemenid", "old-persian", "cuneiform", "royal-inscription", "persia", "verified"],
        description="The six-line Old Persian label over the figure of Darius I in his palace at Persepolis, \"Darius the great "
                    "king ... who built this tacara\", with a photograph of the stone, Tolman's 1908 transliteration and his English.",
        intro=(
            "<p><strong>DPa</strong> is carved on the door jambs of the <strong>Tachara</strong>, the small palace of Darius I "
            "(reigned 522-486 BCE) on the terrace of Persepolis, above the relief of the king walking with his attendants. "
            "It names the king and his house, and calls the building by its Old Persian name, <em>tacara</em>. The same words "
            "stand there in Elamite and Babylonian.</p>"
            "<p>Text and translation are H. C. Tolman's (1908). The photograph is small, but the six Old Persian lines are whole "
            "and can be read on it.</p>"
        ),
        notes=["Tolman's heading: \"Dar. Pers. a. On the door-posts of the tacara, above sculpture of the king; Persian, Elamite, "
               "Babylonian.\" Tolman leaves tacara untranslated; it is the Old Persian name of this palace."],
        context=None,
        sections=[dict(par=0, images=[
            ("whole", "dpa", None, "dpa-tachara-door-jamb.jpg", "DPa, the six Old Persian lines on a door jamb of the Tachara"),
        ], note=(
            "The whole photograph (500 by 470 pixels, the full size of the published file; shown as it is, not enlarged): the "
            "framed block of six Old Persian lines on the door jamb, seen from below, with the shadow of the lintel across the "
            "right half of lines 1 to 3. Read at the start of each line: line 1 d-a-r-y, line 2 v-z-r-k : x-š, line 3 "
            "y-θ-i-y-a-n-a-m, line 4 d-h-y-u-n-a-m : vi-i-š, line 5 a : p-u-ç : h-x-a-m, line 6 y : i-m-m : t-c-r-m. These "
            "are Tolman's six lines and his line breaks. A crack runs down through the middle of the block; the signs in the "
            "shadow at the right of lines 1 to 3 are dim but visible."))],
    ),
    dict(
        slug="xpa-gate-of-all-nations", tkey="xpa", siglum="XPa", order=4, author_id="xerxes-i",
        title="Xerxes I, Gate of All Nations at Persepolis (XPa)",
        date_approx="486-465 BCE", century=-5,
        place="Persepolis (Fars, Iran)",
        monument="Persepolis, Gate of All Nations: inscription XPa above the bull colossi, one of its four copies; three panels, "
                 "the Old Persian in the middle, 20 lines",
        themes=["xerxes", "persepolis", "gate-of-all-nations", "ahura-mazda", "achaemenid", "old-persian", "cuneiform",
                "royal-inscription", "persia", "verified"],
        description="The inscription of Xerxes I on the Gate of All Nations at Persepolis: Ahura Mazda the creator, the king's "
                    "titles, and \"this colonnade of all countries I made\", 20 lines of Old Persian with photographs of the "
                    "stone, Tolman's 1908 transliteration and his English.",
        intro=(
            "<p><strong>XPa</strong> is the building inscription of the <strong>Gate of All Nations</strong>, the gatehouse "
            "through which visitors entered the terrace of Persepolis. Xerxes I (reigned 486-465 BCE) had it carved four "
            "times, high on the inner walls above the great stone bulls, each time in three panels: Old Persian, Elamite and "
            "Babylonian.</p>"
            "<p>After the praise of Ahura Mazda and the king's titles, Xerxes says that he built this gate, which he calls "
            "<em>duvarθim visadahyum</em>, \"of all countries\", and that much else that is beautiful in Persia was built by "
            "him and by his father Darius; he asks Ahura Mazda to protect him, his kingdom and their work.</p>"
            "<p>Text and translation are H. C. Tolman's (1908). The photograph was taken from the ground, looking up at one "
            "of the copies; the section images are the rows of the Old Persian panel squared from that view.</p>"
        ),
        notes=["Tolman's heading: \"Xerx. Pers. a. Four times repeated on propylaea of Xerxes, above the sculptured winged bulls; "
               "Persian, Elamite, Babylonian.\" The copy photographed divides its lines as Tolman's main text does.",
               "Tolman prints Hāxāmanišiya in lines 10-11 as it stands on the stone and notes that it is written wrongly for "
               "Haxāmanišiya.",
               "Tolman translates duvarθim as \"colonnade\"; it is the gate building itself."],
        context=("xpa", "xpa-gate-of-all-nations-panels.jpg",
                 "Persepolis, Gate of All Nations: the three panels of one copy of XPa seen from the ground; the Old Persian is "
                 "the middle panel"),
        sections=[
            dict(par=1, images=[("rows", "xpa", (1, 6), "xpa-lines-01-06.jpg", "XPa lines 1-6, Old Persian panel")], note=(
                "Rows 1 to 6 of the 20 rows of the middle (Old Persian) panel, squared from the oblique photograph to the "
                "panel's frame. Read: line 1, after a flaked beginning, a-u-r-m-z-d-a : h-y and at its end b-u-mi-i-m : a; line 3 a-d-a : "
                "h-y : š-i-y-a-t-i-m : a-d-a : m-r-t-i-y-h-y-a : h-y; line 6 a-t-a-r-m : a-d-m : x-š-y-a-r-š-a. The surface "
                "is flaked at the start of lines 1 and 2 and in patches of lines 4 and 5. The paragraph ends with -ātāram at "
                "the start of line 6; the rest of line 6 belongs to the next section.")),
            dict(par=2, images=[("rows", "xpa", (6, 11), "xpa-lines-06-11.jpg", "XPa lines 6-11, Old Persian panel")], note=(
                "Rows 6 to 11 of the Old Persian panel, squared as above; the section begins with adam in line 6. Read: line 7 "
                "x-š-a-y-θ-i-y : x-š-a-y-θ-i-y-a-n-a-m : x-š-a-y-θ-i-y : d-h-y; line 8 u-n-a-m : p-ru-u-v : z-n-a-n-a-m; "
                "line 9 a : b-u-mi-i-y-a : v-z-r-k-a-y-a; line 10 r-y-v-h-u-š : x-š-a-y-θ-i-y-h-y-a : p-u-ç; line 11 i-y : "
                "θ-a-t-i-y : x-š-y-a-r-š-a. The paragraph ends with -iya at the start of line 11.")),
            dict(par=3, images=[("rows", "xpa", (11, 17), "xpa-lines-11-17.jpg", "XPa lines 11-17, Old Persian panel")], note=(
                "Rows 11 to 17 of the Old Persian panel, squared as above; the section begins with θātiy in line 11. Read: "
                "line 12 a-u-r-m-z-d-a-h-a : i-m-m : du-u-v-r-θ-i-m; line 15 u-t-m-i-y : t-y : p-i-t-a : a-ku-u-n-u-š; "
                "line 17 u-r-m-z-d-a-h-a : a-ku-u-m-a : θ-a-t-i-y : x-š-y-a-r-š-a. The joint between two stone courses runs "
                "between lines 14 and 15, with line 14 partly chipped along it. The paragraph ends with akumā in line 17.")),
            dict(par=4, images=[("rows", "xpa", (17, 20), "xpa-lines-17-20.jpg", "XPa lines 17-20, Old Persian panel")], note=(
                "Rows 17 to 20, the last of the Old Persian panel, squared as above; the section begins with θātiy Xšayāršā at "
                "the end of line 17. Read: line 18 x-š-a-y-θ-i-y : m-a-m : a-u-r-m-z-d-a : p-a-tu-u-v : u-t-m-i; line 19 "
                "y : x-š-ç-m : u-t-a : t-y : m-n-a : k-r-t-m; line 20 y : p-i-ç : k-r-t-m : a-v-š-c-i-y : a-u-r-m-z-d-a : "
                "p-a-tu-u-v, the last words of the inscription.")),
        ],
    ),
    dict(
        slug="xe-ganj-nameh", tkey="xe", siglum="XE", order=5, author_id="xerxes-i",
        title="Xerxes I at Ganj Nameh, Mount Alvand (XE)",
        date_approx="486-465 BCE", century=-5,
        place="Ganj Nameh, Mount Alvand, near Hamadan (Iran)",
        monument="Ganj Nameh, Mount Alvand near Hamadan: rock niche of Xerxes I (the lower right of the two niches), inscription XE, "
                 "three columns of 20 lines; the Old Persian is the left column",
        themes=["xerxes", "ganj-nameh", "hamadan", "ecbatana", "ahura-mazda", "achaemenid", "old-persian", "cuneiform",
                "royal-inscription", "persia", "verified"],
        description="The rock inscription of Xerxes I at Ganj Nameh near Hamadan: Ahura Mazda, \"greatest of the gods\", and the "
                    "titles of the king, 20 lines of Old Persian with photographs of the rock, Tolman's 1908 transliteration and "
                    "his English.",
        intro=(
            "<p><strong>XE</strong> is the second of the two rock inscriptions at <strong>Ganj Nameh</strong> on Mount Alvand "
            "near Hamadan, the ancient Ecbatana. It stands to the right of his father's and a little lower, and follows it "
            "almost word for word: Xerxes I (reigned 486-465 BCE) adds that Ahura Mazda is \"the greatest of the gods\" and "
            "puts his own name and descent in place of his father's.</p>"
            "<p>Like its neighbour it has three columns of twenty lines, in Old Persian, Elamite and Babylonian.</p>"
            "<p>Text and translation are H. C. Tolman's (1908), who calls the place Elvend. Each section shows the rows of the "
            "Old Persian column it covers, in two photographs taken in different light.</p>"
        ),
        notes=["Tolman's heading: \"Xerx. Elv. On same rock in niche to right; Persian, Elamite, Babylonian.\""],
        context=("xe_h", "xe-ganj-nameh-xerxes-niche.jpg",
                 "Ganj Nameh, the niche of Xerxes: three columns of 20 lines; the Old Persian is the left column. The top rows are "
                 "in the shadow of the niche"),
        sections=[
            dict(par=1, images=[
                ("rows", "xe_m", (1, 11), "xe-lines-01-11-diffuse-light.jpg", "XE lines 1-11, Old Persian column, in diffuse light"),
                ("rows", "xe_h", (1, 11), "xe-lines-01-11-sunlight.jpg", "XE lines 1-11, Old Persian column, in sunlight (lines 1-3 in shadow)"),
            ], note=(
                "Rows 1 to 11 of the 20 rows of the Old Persian (left) column, squared to the ruled lines. First image (Klaus-Norbert "
                "Müller, diffuse light), read: line 1 is dim under the upper edge of the niche, with b-g : v-z-r-k and the end "
                "of a-u-r-m-z-d-a visible; line 2 h-y : m-θ-i-š-t : b-g-a-n-a-m; line 3 h-y : i-m-a-m : b-u-mi-i-m : a-d; "
                "line 5 a-d-a : h-y : m-r-t-i-y-m : a-d; line 9 a-ku-u-n-u-š : a-i-v-m; line 11 p-ru-u-n-a-m : "
                "f-r-m-a-t-a-r-m. Second image (Homan pedia, sunlight): rows 1 to 3 are in the shadow of the niche, where the "
                "signs are dim but can be followed when the image is brightened (line 2 h-y : m-θ-i-š-t : b-g-a-n-a-m); read "
                "on the lit rows: line 4 a : h-y : a-v-m : a-s-m-a-n-m, line 5 a-d-a : h-y : m-r-t-i-y-m : a-d, line 8 "
                "y-a-r-š-a-m : x-š-a-y-θ-i-y-m, line 11 p-ru-u-n-a-m : f-r-m-a-t-a-r-m. The paragraph ends with the end of line 11.")),
            dict(par=2, images=[
                ("rows", "xe_h", (12, 20), "xe-lines-12-20-sunlight.jpg", "XE lines 12-20, Old Persian column, in sunlight"),
                ("rows", "xe_m", (12, 20), "xe-lines-12-20-diffuse-light.jpg", "XE lines 12-20, Old Persian column, in diffuse light"),
            ], note=(
                "Rows 12 to 20 of the Old Persian (left) column, squared to the ruled lines. First image (Homan pedia, sunlight), "
                "read: line 12 a-d-m : x-š-y-a-r-š-a : x-š-a; line 13 y-θ-i-y : v-z-r-k; line 15 a-y-θ-i-y : d-h-y-u-n-a-m : "
                "p-ru; line 17 a-h-i-y-a-y-a : b-u-mi-i-y-a : v (the first sign is in the side-wall shadow on this photograph); line 18 z-r-k-a-y-a : du-u-r-i-y : a-p-i-y; line 19 "
                "d-a-r-y-v-h-u-š; line 20 h-y-a : p-u-ç. The ledge of rock in front of the niche hides line 20 after those "
                "signs and the lower right of line 19. Second image (Klaus-Norbert Müller, diffuse light): the same rows, "
                "read line by line with the same result; the ledge hides the right half of line 20 here too. The last word "
                "of the section, Haxāmanišiya, stands in the part of line 20 behind the ledge and is not visible on either "
                "photograph.")),
        ],
    ),
    dict(
        slug="xv-van", tkey="xv", siglum="XV", order=6, author_id="xerxes-i",
        title="Xerxes I on the Rock of Van (XV)",
        date_approx="486-465 BCE", century=-5,
        place="Van citadel (Van Kalesi), eastern Turkey",
        monument="Van, citadel rock (Van Kalesi), south face: rock niche of Xerxes I, inscription XV, three columns of 27 lines; "
                 "the Old Persian is the left column",
        themes=["xerxes", "van", "urartu", "armenia", "darius", "ahura-mazda", "achaemenid", "old-persian", "cuneiform",
                "royal-inscription", "persia", "verified"],
        description="The inscription of Xerxes I high on the citadel rock of Van: his father Darius had the niche cut but left it "
                    "blank, \"afterwards I commanded to write this inscription\"; 27 lines of Old Persian with photographs of "
                    "the rock, Tolman's 1908 transliteration and his English.",
        intro=(
            "<p><strong>XV</strong> is cut into the south face of the citadel rock of <strong>Van</strong> in eastern Turkey, "
            "the old Urartian capital Tushpa, some twenty metres above the ground. It is the only Achaemenid royal inscription "
            "outside Iran still standing where it was carved. The niche holds three columns of 27 lines, in Old Persian, "
            "Elamite and Babylonian.</p>"
            "<p>After the praise of Ahura Mazda and his own titles, Xerxes I (reigned 486-465 BCE) explains the monument: his "
            "father Darius had this place dug out of the rock but had no inscription written on it, and Xerxes then ordered "
            "this one to be written.</p>"
            "<p>Text and translation are H. C. Tolman's (1908). Each section shows the rows of the Old Persian column it "
            "covers, squared from the photograph.</p>"
        ),
        notes=["Tolman's heading: \"Inscription of Van. Xerx. Van. On niche in perpendicular rock of citadel; Persian, Elamite, "
               "Babylonian.\"",
               "Square brackets are Tolman's: in 1908 the end of the text, from mām in line 25, was printed as restored from the "
               "parallel passages. The photograph shows signs carved in these lines; what can be read of them is given in the note to "
               "section 3."],
        context=("xv", "xv-van-niche.jpg",
                 "Van citadel rock: the niche of Xerxes with its three columns of 27 lines; the Old Persian is the left column"),
        sections=[
            dict(par=1, images=[("rows", "xv", (1, 9), "xv-lines-01-09.jpg", "XV lines 1-9, Old Persian column")], note=(
                "Rows 1 to 9 of the 27 rows of the Old Persian (left) column, squared to the ruled lines. Line 1 is the first row "
                "under the dark overhang of the niche; its left half is in shadow. Read: line 1 ends a-u-r-m-z-d-a : h-y : "
                "m-θ-i; line 2 š-t : b-g-a-n-a-m : h-y : i-m-a-m : b-u-m; line 3 i-m : a-d-a : h-y : a-v-m : a-s-m-a-n-m; "
                "line 4 a-d-a : h-y : m-r-t-i-y-m : a-d-a : h-y; line 8 š-a-y-θ-i-y-m : a-i-v-m : p-ru-u-n-a-m; line 9 "
                "f-r-m-a-t-a-r-m : a-d-m : x-š-y-a-r-š-a. The paragraph ends with framātāram in line 9; the rest of that "
                "line belongs to the next section.")),
            dict(par=2, images=[("rows", "xv", (9, 16), "xv-lines-09-16.jpg", "XV lines 9-16, Old Persian column")], note=(
                "Rows 9 to 16 of the Old Persian column, squared to the ruled lines; the section begins with adam Xšayāršā in "
                "line 9. Read: line 10 x-š-a-y-θ-i-y : v-z-r-k : x-š-a-y-θ-i-y; line 11 x-š-a-y-θ-i-y-a-n-a-m : "
                "x-š-a-y-θ-i-y : d; line 12 h-y-u-n-a-m : p-ru-u-v : z-n-a-n-a-m : x-š; line 14 z-r-k-a-y-a : du-u-r-i-y : "
                "a-p-i-y : d-a-r-y; line 15 v-h-u-š : x-š-a-y-θ-i-y-h-y-a : p-u-ç : h; line 16 x-a-m-n-i-š-i-y : θ-a-t-i-y : "
                "x-š-y-a-r-š-a. The paragraph ends with the first word of line 16.")),
            dict(par=3, images=[("rows", "xv", (16, 27), "xv-lines-16-27.jpg", "XV lines 16-27, Old Persian column")], note=(
                "Rows 16 to 27, the last of the Old Persian column, squared to the ruled lines (the rulings bend upward at the "
                "lower left of the photograph and were followed there); the section begins with θātiy Xšayāršā in line 16. "
                "Read: line 17 x-š-a-y-θ-i-y : d-a-r-y-v-u-š : x-š-a-y; line 18 ends p-i-t-a : h-u-v : v; line 19 "
                "š-n-a : a-u-r-m-z-d-a-h; line 20 n-i-b-m : a-ku-u-n-u-š; line 22 y-n-i-y : di-i-p-i-m. Dry grass growing in "
                "front of the rock covers parts of lines 22 to 27, and a boulder hides line 27 except its first signs at "
                "the left (y : x-š-ç). In line 25 the photograph shows i-š-t-n-i-y : m-a-m and the beginning of "
                "a-u-r-m-z-d-a before the grass, and line 26 begins tu-u-v; from mām onward Tolman printed the text in "
                "square brackets as restored. The words behind the grass and the boulder (parts of lines 22 to 26 and "
                "most of line 27) are not visible on this photograph.")),
        ],
    ),
]


def build_images(e):
    """Write every image of an entry; return (section image lists, gallery pages, all paths)."""
    pages, per_section = [], []
    if e["context"]:
        pid, name, caption = e["context"]
        f = save(photo(pid), name)
        pages.append({"file": f, "caption": f"{caption}. Photograph: {credit(pid)}"})
    for s in e["sections"]:
        files = []
        for mode, pid, arg, name, caption in s["images"]:
            if mode == "rows":
                im = panel_rows(pid, *arg)
            elif mode == "box":
                im = photo(pid).crop(arg)
            else:
                im = photo(pid)
            f = save(im, name)
            files.append(f)
            pages.append({"file": f, "caption": f"{caption}. Photograph: {credit(pid)}"})
        per_section.append(files)
    return per_section, pages, [p["file"] for p in pages]


def main():
    T = parse_tolman()
    PUB_DIR.mkdir(parents=True, exist_ok=True)
    rows, n_sections, n_images = [], 0, 0
    for e in ENTRIES:
        t = T[e["tkey"]]
        tid = PREFIX + e["slug"]
        per_section, pages, paths = build_images(e)
        pids = []
        for s in e["sections"]:
            for _, pid, *_ in s["images"]:
                if pid not in pids:
                    pids.append(pid)
        sections = []
        for s, files in zip(e["sections"], per_section):
            i = next(k for k, p in enumerate(t["pars"]) if p["n"] == s["par"])
            p = t["pars"][i]
            a, b = line_span(t["pars"], i)
            for mode, pid, arg, *_ in s["images"]:
                if mode == "rows" and tuple(arg) != (a, b):
                    raise SystemExit(f"{tid} §{s['par']}: image rows {arg} do not match text lines {a}-{b}")
            sid = str(s["par"]) if s["par"] else "1"
            lines = f"line {a}" if a == b else f"lines {a}-{b}"
            ref = f"{e['siglum']} ({t['siglum']}), {lines}" if not s["par"] else f"{e['siglum']} ({t['siglum']}) §{s['par']}, {lines}"
            sections.append({
                "section": sid,
                "original_ref": ref,
                "original_text": original_html(p["O"]),
                "text": p["E"],
                "scan_pages": files,
                "scan_note": s["note"],
            })
        photo_credits = "; ".join(f"{page_url(pid)} (photograph by {credit(pid)})" for pid in pids)
        licences = "; ".join(f"{PHOTOS[pid]['lic']} ({PHOTOS[pid]['by']})" for pid in pids)
        short = " and ".join(sorted({PHOTOS[pid]["by"] for pid in pids}))
        source = (f"{'Photograph' if len(pids) == 1 else 'Photographs'} of the inscription by {short} (Wikimedia Commons; "
                  f"{', '.join(sorted({PHOTOS[pid]['lic'].split(' (')[0] for pid in pids}))}) + H. C. Tolman's 1908 "
                  f"transliteration and translation (public domain)")
        entry = {
            "id": tid, "slug": tid,
            "title": e["title"],
            "language": "Old Persian (Tolman's 1908 transliteration) / English (Tolman 1908)",
            "source": source,
            "description": e["description"],
            "introduction": e["intro"],
            "translator_notes": e["notes"] + SHARED_NOTES + (
                ["Square brackets in the Old Persian and the English are Tolman's and inclose what he restored."]
                if any("[" in p["O"] for p in t["pars"]) and e["siglum"] != "XV" else []),
            "translation": sections,
            "verification": {
                "scan_source": f"Wikimedia Commons: {photo_credits}",
                "scan_license": licences,
                "scan_manuscript": e["monument"],
                "scan_mapping": (
                    "Sections are Tolman's paragraphs; each image is the rows of the Old Persian text that carry the section's "
                    "lines, cut from the photograph along the ruled lines between the rows (and squared to them where the view "
                    "is oblique). The rows were identified by reading: Tolman's transliteration of each line was converted to "
                    "the Old Persian signs it stands for and compared with the signs on the photograph, line by line; what was "
                    "read is recorded in each section's scan note. Where a paragraph begins or ends inside a line, that line "
                    "is shown in both sections. Tolman's line numbers are those of the monument."),
                "scan_mapping_urls": [page_url(pid) for pid in pids] + [TOLMAN_URL],
                "scan_local_paths": paths,
                "original_text_source": f"{TOLMAN}, {t['text_pages']} ({t['siglum']}), transcribed from the page images ({TOLMAN_URL})",
                "original_text_license": TOLMAN_LICENSE,
                "translation_source": f"{TOLMAN}, {t['tr_pages']} ({t['siglum']}), transcribed from the page images ({TOLMAN_URL})",
                "translation_license": TOLMAN_LICENSE,
                "translator": "H. C. Tolman (1908)",
                "verified_date": TODAY,
            },
        }
        (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
        rows.append({
            "id": tid, "slug": tid, "order": e["order"], "title": e["title"], "author_id": e["author_id"],
            "language": "Old Persian", "era": "Ancient Near East", "tradition": "persian", "category": "inscription",
            "date_approx": e["date_approx"], "century": e["century"], "source": source, "description": e["description"],
            "themes": e["themes"], "is_first_translation": False, "status": "published",
            "scans": {"pages": pages},
        })
        n_sections += len(sections)
        n_images += len(paths)
        print(f"wrote {tid} ({len(sections)} sections, {len(paths)} images)")

    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX, "label": "Achaemenid Royal Inscriptions",
            "group": "Persia", "date_sort": -520,
            "author_name": "Cyrus II, Darius I and Xerxes I, kings of Persia (6th-5th century BCE)",
            "source_url": TOLMAN_URL,
            "critical_edition": "H. C. Tolman, Ancient Persian Lexicon and Texts (1908)",
            "translator_name": "H. C. Tolman (1908)",
            "original_lang_label": "Old Persian · Tolman's transliteration",
            "original_lang_code": "peo",
            "edition_label": "",
            "search_terms": "achaemenid royal inscriptions old persian cuneiform cyrus darius xerxes pasargadae persepolis gate of all "
                            "nations tachara ganj nameh ganjnameh alvand elvend hamadan ecbatana van ahura mazda auramazda "
                            "cma de dpa xpa xe xv tolman",
            "description": "Old Persian royal inscriptions of Cyrus, Darius and Xerxes at Pasargadae, Persepolis, Ganj Nameh and Van "
                           "(6th-5th century BCE), each with photographs of the stone cut to the lines of the text, H. C. Tolman's "
                           "1908 transliteration and his English.",
        },
        "texts": rows,
    }
    COLL.parent.mkdir(parents=True, exist_ok=True)
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {COLL.relative_to(ROOT)}: {len(rows)} entries, {n_sections} sections, {n_images} images")


if __name__ == "__main__":
    main()
