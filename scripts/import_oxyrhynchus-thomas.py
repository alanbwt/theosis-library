#!/usr/bin/env python3
"""
import_oxyrhynchus-thomas.py: the three Greek papyri of the Gospel of Thomas from
Oxyrhynchus (P.Oxy. 1, 654 and 655, 3rd century AD).

Three parts, one section per side or column:

  photograph   P.Oxy. 1    Oxford, Bodleian Library, MS. Gr. th. e. 7 (P), verso and recto
                           (Digital Bodleian IIIF, CC BY-NC 4.0)
               P.Oxy. 654  London, British Library, Papyrus 1531 verso
                           (British Library photograph on Wikimedia Commons, CC0)
               P.Oxy. 655  Cambridge (Mass.), Houghton Library, MS Gr SM4367
                           (Harvard Library IIIF, Harvard viewer terms)
  Greek        Grenfell and Hunt's uncial transcript, line by line as printed in
               The Oxyrhynchus Papyri I (1898) and IV (1904), typed by hand from the page
               images and kept in data/sources/oxyrhynchus-thomas/*.txt; for 654 and 655
               their restored reading text is added as edition_text
  English      Grenfell and Hunt's own translations from the same pages (public domain)

Left out, and why (see docs/collections/oxyrhynchus-thomas.md): P.Oxy. 655 column ii and
the small fragments (c)-(h). Only the first letters of each line survive there and the one
English passage the editors give (lines 41-46) translates their restoration, not the papyrus.

Re-runnable. Images are downloaded once into site/assets/scans/oxyrhynchus-thomas/ and
reused (--force fetches them again). One request at a time, 1.5 s apart.

  python3 scripts/import_oxyrhynchus-thomas.py [--force]
"""
import argparse
import io
import json
import re
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "translations" / "published"
SCANS = ROOT / "site" / "assets" / "scans"
COLL = ROOT / "data" / "collections"
KEY = "oxyrhynchus-thomas"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (static reference library)"
OVER = "\u0305"
DOT = "\u0323"

BOD = "https://iiif.bodleian.ox.ac.uk/iiif/image/{id}/{region}/,2000/0/default.jpg"
BOD_OBJ = "https://digital.bodleian.ox.ac.uk/objects/3c1b64e8-991a-449c-86d4-bc48b80280e1/"
BOD_MANIFEST = "https://iiif.bodleian.ox.ac.uk/iiif/manifest/3c1b64e8-991a-449c-86d4-bc48b80280e1.json"
BL_COMMONS_PAGE = ("https://commons.wikimedia.org/wiki/File:Preface_and_Sayings_of_Jesus_-_Gospel_of_Thomas_"
                   "(3rd_C),_verso_-_BL_Papyrus_1531.jpg")
BL_COMMONS_FILE = ("https://upload.wikimedia.org/wikipedia/commons/e/ec/Preface_and_Sayings_of_Jesus_-_"
                   "Gospel_of_Thomas_%283rd_C%29%2C_verso_-_BL_Papyrus_1531.jpg")
HARV_MANIFEST = "https://nrs.lib.harvard.edu/URN-3:FHCL.HOUGH:1180790:MANIFEST:2"
HARV_IMG = "https://mps.lib.harvard.edu/assets/images/drs:7456518/{region}/,2000/0/default.jpg"
POXY1_IA = "https://archive.org/details/oxyrhynchuspapyr01grenuoft/page/n26/mode/1up"
POXY4_IA = "https://archive.org/details/oxyrhynchuspapyr04gren"

IMAGES = {
    # The papyrus sits in a mount beside a ruler and colour chart; the region keeps the mount only.
    "poxy1-verso.jpg": BOD.format(id="e8f88f09-c0d7-482d-aca9-f54b69857a36", region="713,648,4666,6610"),
    "poxy1-recto.jpg": BOD.format(id="8abf8afa-64ea-4299-b2da-4e5a2003c0df", region="713,648,4666,6610"),
    "poxy654.jpg": BL_COMMONS_FILE,
    # Fragments (a), (b) and (c) as mounted; (d), (e) and (g) lie elsewhere on the same mount.
    "poxy655.jpg": HARV_IMG.format(region="2280,60,2340,3080"),
}


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def fetch(url, timeout=180):
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
            time.sleep(1.5)
            return data
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(4 * (attempt + 1))
    raise SystemExit(f"download failed: {url}: {last}")


def save_jpeg(data, path, long_side=2000, quality=82):
    from PIL import Image
    im = Image.open(io.BytesIO(data)).convert("RGB")
    if max(im.size) > long_side:
        k = long_side / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "JPEG", quality=quality, optimize=True)


def get_images(force=False):
    for name, url in IMAGES.items():
        path = SCANS / KEY / name
        if path.exists() and not force:
            continue
        save_jpeg(fetch(url), path)
        print(f"  image {name}")


def read_rows(name):
    """Rows of a data/sources file: [(label, text)], '=' rows as ('=', '')."""
    rows = []
    for ln in (SRC / name).read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        if ln.strip() == "=":
            rows.append(("=", ""))
            continue
        parts = ln.split("|")
        rows.append((parts[0], parts[1:]))
    return rows


def marks(s):
    """X~ -> letter with dot below; X^ -> letter with bar above."""
    return s.replace("~", DOT).replace("^", OVER)


def dipl_html(name):
    out = []
    for label, parts in read_rows(name):
        t = marks(parts[0])
        out.append(t if label == "pn" else f"<sup>{label}</sup> {t}")
    return "<p>" + "<br>".join(out) + "</p>"


def edition_html(name):
    paras, cur = [], []
    for label, parts in read_rows(name):
        if label == "=":
            paras.append(cur)
            cur = []
        else:
            cur.append(f"<sup>{label}</sup> {marks(parts[0])}")
    paras.append(cur)
    return "".join("<p>" + "<br>".join(p) + "</p>" for p in paras if p)


def english_html(name):
    out = []
    for label, parts in read_rows(name):
        head, text = parts[0].strip(), parts[1].strip()
        out.append(f"<p><sup>{label}</sup> " + (f"<em>{head}</em> " if head else "") + text + "</p>")
    return "".join(out)


def line_count(name):
    return sum(1 for label, _ in read_rows(name) if label.isdigit())


def write_entry(entry):
    PUB.mkdir(parents=True, exist_ok=True)
    (PUB / f"{entry['id']}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n",
                                             encoding="utf-8")


def write_collection(collection, rows, authors):
    d = {"collection": collection, "texts": rows, "authors": authors}
    (COLL / f"{KEY}.json").write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def remove_stale(keep_ids):
    for f in PUB.glob(f"{PREFIX}*.json"):
        if f.stem not in keep_ids:
            f.unlink()


# ---------------------------------------------------------------------------
# shared notes
# ---------------------------------------------------------------------------
SIGNS_NOTE = ("Greek: Grenfell and Hunt's transcript in capitals, line for line with the papyrus and numbered as "
              "in their edition. Square brackets enclose letters that are gone from the papyrus; a bracket left "
              "open runs to the broken end of the line. A dot stands for one missing or illegible letter, as the "
              "editors counted them; a dot under a letter marks a doubtful reading. A bar over letters is the "
              "scribe's: it marks a sacred name written short (Ι̅Ϲ̅ and Ι̅Η̅Ϲ̅ Jesus, Θ̅Υ̅ of God, Π̅Ρ̅Α̅ Father, "
              "Α̅Ν̅Ω̅Ν̅ of men, Π̅Ρ̅Ι̅Δ̅Ι̅ country), the numeral Β̅ (two), or an n dropped at the end of a line. Letters "
              "between \\ and / were added above the line. The papyri have no accents, breathings or word "
              "division; the spacing between words is the editors'.")
ENGLISH_NOTE = ("English: Grenfell and Hunt's own translation, printed with their text. Round brackets and question "
                "marks are theirs and mark words that rest on a restoration. Rows of dots are theirs and mark "
                "what they could not recover. The small numbers give the lines of the papyrus that each passage "
                "covers.")
THOMAS_NOTE = ("Saying numbers of the Gospel of Thomas follow the Coptic text of Nag Hammadi Codex II, found in "
               "1945, which showed what book these three papyri come from. Grenfell and Hunt, writing in 1897 "
               "and 1904, called them Sayings of Jesus and a lost gospel and numbered the sayings their own way.")

GH = "B. P. Grenfell and A. S. Hunt"
POXY1_ED = f"{GH}, The Oxyrhynchus Papyri, Part I (London: Egypt Exploration Fund, 1898), no. 1, p. 3"
POXY4_ED = f"{GH}, The Oxyrhynchus Papyri, Part IV (London: Egypt Exploration Fund, 1904)"
PD = "public domain (published 1898 and 1904; Grenfell died 1926, Hunt 1934)"


def verification(scan_source, scan_license, manuscript, mapping, urls, files, text_src, en_src, edition_src=None):
    v = {
        "scan_source": scan_source,
        "scan_license": scan_license,
        "scan_manuscript": manuscript,
        "scan_mapping": mapping,
        "scan_mapping_urls": urls,
        "scan_local_paths": [f"{KEY}/{f}" for f in files],
        "original_text_source": text_src,
        "original_text_license": PD,
        "translation_source": en_src,
        "translation_license": PD,
        "translator": "Bernard P. Grenfell and Arthur S. Hunt",
        "verified_date": TODAY,
    }
    if edition_src:
        v["edition_text_source"] = edition_src
        v["edition_text_license"] = PD
    return v


# ---------------------------------------------------------------------------
# entries
# ---------------------------------------------------------------------------
def entry_poxy1():
    n_v, n_r = line_count("poxy1-verso-dipl.txt"), line_count("poxy1-recto-dipl.txt")
    sections = [
        {
            "section": "verso",
            "original_ref": f"P.Oxy. 1 verso, lines 1-{n_v} (codex page 11): Gospel of Thomas 26-28",
            "original_text": dipl_html("poxy1-verso-dipl.txt"),
            "text": english_html("poxy1-verso-en.txt"),
            "scan_pages": [f"{KEY}/poxy1-verso.jpg"],
            "scan_note": (
                "Digital Bodleian, MS. Gr. th. e. 7 (P), the image labelled verso, cropped to the papyrus. This is "
                "the side Grenfell and Hunt print first: it carries the page number ΙΑ (11) in the top right "
                "corner, so the leaf comes from a codex. Checked on the photograph: ΙΑ above the first line; "
                "line 1 ΚΑΙ ΤΟΤΕ ΔΙΑΒΛΕΨΕΙϹ; line 2 ΕΚΒΑΛΕΙΝ ΤΟ ΚΑΡΦΟϹ; line 3 ΤΟ ΕΝ ΤΩ ΟΦΘΑΛΜΩ and the hooked "
                "filling stroke; line 4 ΤΟΥ ΑΔΕΛΦΟΥ ϹΟΥ ΛΕΓΕΙ; line 14 ΑΥΤΟΙϹ ΚΑΙ ΕΥΡΟΝ ΠΑΝ; line 15 ΤΑϹ "
                "ΜΕΘΥΟΝΤΑϹ ΚΑΙ; line 18 ΝΕΙ Η ΨΥΧΗ ΜΟΥ ΕΠΙ; line 19 ΤΟΙϹ ΥΙΟΙϹ ΤΩΝ ΑΝΩΝ with the bar over the "
                "last word; line 20 ΟΤΙ ΤΥΦΛΟΙ ΕΙϹΙΝ ΤΗ ΚΑΡ; the tops of the letters of line 21 along the lower "
                "edge. Of line 22 only what the editors restore in brackets is given, and the English ends there "
                "with their dots."),
        },
        {
            "section": "recto",
            "original_ref": f"P.Oxy. 1 recto, lines 1-{n_r}: Gospel of Thomas 29 (end), 30 with 77, 31-33",
            "original_text": dipl_html("poxy1-recto-dipl.txt"),
            "text": english_html("poxy1-recto-en.txt"),
            "scan_pages": [f"{KEY}/poxy1-recto.jpg"],
            "scan_note": (
                "Digital Bodleian, MS. Gr. th. e. 7 (P), the image labelled recto, cropped to the papyrus. The "
                "left edge of this side is rubbed, so the line beginnings are in brackets in the Greek. Checked "
                "on the photograph: line 1 ΗΝ ΠΤΩΧΙΑ with a bar and a small Ε added above; line 2 ΟΥ ΕΑΝ ΩϹΙΝ; "
                "line 3 ΕΟΙ ΚΑΙ; line 4 ΕϹΤΙΝ ΜΟΝΟϹ; line 5 ΕΓΩ ΕΙΜΙ ΜΕΤ ΑΥ; line 6 ΟΝ ΤΟΝ ΛΙΘΟ; line 7 ΚΑΚΕΙ "
                "ΕΥΡΗϹΕΙϹ ΜΕ; line 8 ϹΧΙϹΟΝ ΤΟ ΞΥΛΟΝ ΚΑΓΩ; line 9 ΕΚΕΙ ΕΙΜΙ ΛΕΓΕΙ ΙϹ ΟΥ; line 10 Κ ΕϹΤΙΝ ΔΕΚΤΟϹ "
                "ΠΡΟ; line 12 ΟΥΔΕ ΙΑΤΡΟϹ ΠΟΙΕΙ. Line 22 is wholly the editors' restoration from the sense, "
                "which is why the English prints its last clause in round brackets."),
        },
    ]
    return {
        "id": PREFIX + "p-oxy-1",
        "slug": PREFIX + "p-oxy-1",
        "title": "P.Oxy. 1: Sayings of Jesus (Gospel of Thomas 26-33)",
        "language": "Greek",
        "source": ("Oxford, Bodleian Library, MS. Gr. th. e. 7 (P) (Digital Bodleian) + Grenfell and Hunt's "
                   "transcript and English, The Oxyrhynchus Papyri I (1898), no. 1"),
        "description": ("A leaf of a papyrus book of sayings of Jesus, found at Oxyrhynchus in 1897: both sides in "
                        "the Bodleian's photographs, with Grenfell and Hunt's line-by-line Greek and their English."),
        "introduction": (
            "<p>In 1897 Bernard Grenfell and Arthur Hunt, in their first season at Oxyrhynchus "
            "(el-Bahnasa) in Middle Egypt, found a single leaf of a papyrus book with seven or eight sayings, each "
            "opening <em>Jesus saith</em>. They published it that summer as <strong>ΛΟΓΙΑ ΙΗΣΟΥ, Sayings of Our "
            "Lord</strong>, and again, with corrected readings, as the first text of <em>The Oxyrhynchus "
            "Papyri</em> (1898). The leaf is now in the Bodleian Library, Oxford.</p>"
            "<p>What book the leaf came from stayed unknown until 1945, when a complete Coptic "
            "<strong>Gospel of Thomas</strong> was found near Nag Hammadi. The leaf holds its sayings 26 to 33 in "
            "Greek. One line here (<em>Raise the stone, and there thou shalt find Me, cleave the wood and there am "
            "I</em>) stands in the Coptic book much later, in saying 77.</p>"
            "<p>The leaf was page 11 of its book: the number ΙΑ is written in the top right corner of the side "
            "shown first. Each side has 22 lines. The foot of the leaf is torn away, so each side breaks off in "
            "the middle of a saying. The Bodleian dates the hand to the 3rd century with a query; Grenfell and "
            "Hunt in 1904 also placed it in the 3rd century, a little earlier than P.Oxy. 654.</p>"
            "<p>The Coptic text of the whole gospel is in the library as "
            "<em>Gospel of Thomas (Nag Hammadi Codex II)</em>.</p>"),
        "translator_notes": [
            SIGNS_NOTE + " The 7 at the end of four lines on the verso stands for a hooked stroke the scribe used "
            "to fill a short line; the edition prints it the same way.",
            ENGLISH_NOTE + " The headings Logion I to VIII are the editors' numbering of 1898.",
            THOMAS_NOTE,
            "Text and English are those of the 1898 volume, which corrects several readings of the first edition "
            "of 1897 (recto lines 2-5 above all).",
        ],
        "translation": sections,
        "verification": verification(
            f"Bodleian Libraries, University of Oxford, Digital Bodleian, MS. Gr. th. e. 7 (P) ({BOD_OBJ}; IIIF "
            f"manifest {BOD_MANIFEST})",
            "Photo: © Bodleian Libraries, University of Oxford. Terms of use: CC BY-NC 4.0 (statement in the IIIF "
            "manifest)",
            "Oxford, Bodleian Library, MS. Gr. th. e. 7 (P) (P.Oxy. I 1; Trismegistos 63016), one leaf of a "
            "papyrus codex, 3rd century (?), Oxyrhynchus",
            "The Bodleian manifest labels the two images recto and verso. Each was matched to Grenfell and Hunt's "
            "printed side by reading it: the image labelled verso has the page number ΙΑ and opens ΚΑΙ ΤΟΤΕ "
            "ΔΙΑΒΛΕΨΕΙϹ (their Verso, line 1); the image labelled recto opens with ΗΝ ΠΤΩΧΙΑ (their Recto, line 1). "
            "Lines read on the downloaded images are listed in each scan note.",
            [BOD_OBJ, BOD_MANIFEST, POXY1_IA],
            ["poxy1-verso.jpg", "poxy1-recto.jpg"],
            f"{POXY1_ED}, uncial transcript ({POXY1_IA}), typed from the page image into "
            f"data/sources/{KEY}/poxy1-*-dipl.txt",
            f"{POXY1_ED}, translation of Logia I-VIII ({POXY1_IA})"),
    }


def entry_poxy654():
    n = line_count("poxy654-dipl.txt")
    sections = [{
        "section": "column",
        "original_ref": f"P.Oxy. 654, lines 1-{n}: Gospel of Thomas, opening and sayings 1-7",
        "original_text": dipl_html("poxy654-dipl.txt"),
        "edition_text": edition_html("poxy654-ed.txt"),
        "text": english_html("poxy654-en.txt"),
        "scan_pages": [f"{KEY}/poxy654.jpg"],
        "scan_note": (
            "British Library photograph of Papyrus 1531, the side with the sayings (the back of a land survey "
            "list), shown whole. The papyrus keeps the left half of each of its 42 lines; the right half is "
            "broken away, and from line 32 the line beginnings are gone as well. The first Greek column is what "
            "the papyrus has. The second is Grenfell and Hunt's reading text, with their restorations of the "
            "missing halves in square brackets. Their English translates that restored text line by line; its "
            "round brackets, question marks and dots are theirs and show where it rests on restoration or gives "
            "up. Checked on the photograph: line 1 ΟΙ ΤΟΙΟΙ ΟΙ ΛΟΓΟΙ ΟΙ; line 2 ΛΗϹΕΝ ΙΗϹ Ο ΖΩΝ Κ with a bar over "
            "ΙΗϹ; line 3 ΚΑΙ ΘΩΜΑ ΚΑΙ ΕΙΠΕΝ; line 4 ΑΝ ΤΩΝ ΛΟΓΩΝ ΤΟΥΤ; line 5 ΟΥ ΜΗ ΓΕΥϹΗΤΑΙ followed by the wedge "
            "and dash, with a short rule below the line; line 6 ΜΗ ΠΑΥϹΑϹΘΩ Ο ΖΗ; line 9 ΗϹΕΤΑΙ, wedge and dash, "
            "ΛΕΓΕΙ; line 10 ΟΙ ΕΛΚΟΝΤΕϹ ΗΜΑϹ; line 19 ΕϹΤΕ ΤΟΥ ΠΑΤΡΟϹ ΤΟΥ with ΥΜΕΙϹ in small letters above; "
            "line 22 ΟΥΚ ΑΠΟΚΝΗϹΕΙ ΑΝΘ; line 25 ϹΕΤΕ ΠΟΛΛΟΙ ΕϹΟΝΤΑΙ with ΟΤΙ above; line 26 ΟΙ ΕϹΧΑΤΟΙ ΠΡΩΤΟΙ "
            "ΚΑΙ; line 27 ϹΙΝ, a space, ΛΕΓΕΙ ΙΗϹ; line 28 ΘΕΝ ΤΗϹ ΟΨΕΩϹ ϹΟΥ ΚΑΙ; line 33 ΓΟΥϹΙΝ ΠΩϹ ΝΗϹΤΕΥ; "
            "line 36 ΛΕΓΕΙ ΙΗϹ; line 40 ΚΑΡΙ and ΕϹΤΙΝ; line 42 two letters at the lower tip."),
    }]
    return {
        "id": PREFIX + "p-oxy-654",
        "slug": PREFIX + "p-oxy-654",
        "title": "P.Oxy. 654: the opening of the Gospel of Thomas (sayings 1-7)",
        "language": "Greek",
        "source": ("London, British Library, Papyrus 1531 verso (British Library photograph, Wikimedia Commons) + "
                   "Grenfell and Hunt's transcript, restored text and English, The Oxyrhynchus Papyri IV (1904), "
                   "no. 654"),
        "description": ("The first 42 lines of the Greek Gospel of Thomas, written in the 3rd century on the back "
                        "of a land survey list: the British Library's photograph, Grenfell and Hunt's Greek line "
                        "by line, their restored text and their English."),
        "introduction": (
            "<p>Grenfell and Hunt went back to Oxyrhynchus in 1903 and found a second piece of the same kind as "
            "their leaf of 1897: a strip of papyrus with 42 lines, the left half of a column. It was written on "
            "the back of a roll that had first been used for a land survey list. They published it in 1904 as "
            "<strong>New Sayings of Jesus</strong> and as no. 654 of <em>The Oxyrhynchus Papyri</em>, Part IV, and "
            "dated the hand to the middle or end of the 3rd century. It is now British Library Papyrus 1531.</p>"
            "<p>The strip holds the beginning of the book: <em>These are the words which Jesus the living spake "
            "... and Thomas</em>, and then five sayings as the editors counted them. The Coptic "
            "<strong>Gospel of Thomas</strong> found near Nag Hammadi in 1945 opens the same way, and its sayings "
            "1 to 7 cover these 42 lines.</p>"
            "<p>Because only half of every line is left, most of what can be read as sentences depends on "
            "restoration. Grenfell and Hunt restored the missing halves from the sense and from parallels in the "
            "gospels, without the Coptic text, and several of their supplements were shown to be wrong once it was "
            "known. The page keeps the two apart: the Greek of the papyrus as it stands, the editors' restored "
            "text beside it, and their English of that restored text.</p>"
            "<p>The scribe marks the end of a saying with a wedge and dash in the line and a short rule under "
            "the line beginning. The edition reports those rules under lines 5, 9, 21, 27 and 31.</p>"),
        "translator_notes": [
            SIGNS_NOTE + " The sign ›– is the wedge and dash that close a saying in lines 5, 9, 27 and 36.",
            "Restored text: Grenfell and Hunt's reading text of 1904, printed saying by saying, so lines 5, 9, 21 "
            "and 27 appear twice, once at the end of a saying and once at the start of the next. Square brackets "
            "are restorations, round brackets fill out the short writing of the name Jesus, angle brackets are "
            "letters the editors add or correct, braces letters they strike out. The counts of dots are theirs.",
            ENGLISH_NOTE + " The headings Introduction and First to Fifth Saying are theirs.",
            THOMAS_NOTE,
        ],
        "translation": sections,
        "verification": verification(
            f"British Library, Papyrus 1531 verso; photograph provided by the British Library, on Wikimedia Commons "
            f"({BL_COMMONS_PAGE})",
            "CC0 1.0 (as released by the British Library; stated on the Wikimedia Commons file page)",
            "London, British Library, Papyrus 1531 verso (P.Oxy. IV 654), papyrus roll, the back of a land survey "
            "list, 3rd century, Oxyrhynchus",
            "One photograph of the whole written side. All 42 lines of Grenfell and Hunt's transcript were followed "
            "on the downloaded image from line 1 (ΟΙ ΤΟΙΟΙ ΟΙ ΛΟΓΟΙ) to line 42 at the lower tip; lines read are "
            "listed in the scan note.",
            [BL_COMMONS_PAGE, POXY4_IA + "/page/n18/mode/1up"],
            ["poxy654.jpg"],
            f"{POXY4_ED}, no. 654, p. 3, uncial transcript ({POXY4_IA}/page/n18/mode/1up), typed from the page "
            f"image into data/sources/{KEY}/poxy654-dipl.txt",
            f"{POXY4_ED}, no. 654, pp. 3-7, translations printed after each saying",
            edition_src=f"{POXY4_ED}, no. 654, pp. 3-7, restored text printed saying by saying, typed from the "
                        f"page images into data/sources/{KEY}/poxy654-ed.txt"),
    }


def entry_poxy655():
    n = line_count("poxy655-dipl.txt")
    sections = [{
        "section": "column-i",
        "original_ref": f"P.Oxy. 655, column i, lines 1-{n} (fragments a and b): Gospel of Thomas 36-37",
        "original_text": dipl_html("poxy655-dipl.txt"),
        "edition_text": edition_html("poxy655-ed.txt"),
        "text": english_html("poxy655-en.txt"),
        "scan_pages": [f"{KEY}/poxy655.jpg"],
        "scan_note": (
            "Harvard, Houghton Library, MS Gr SM4367, image 1 (the written side), cropped to the three fragments "
            "that carry these lines and the next column: (a) upper left, (b) the large piece below, (c) the strip "
            "at the upper right. Column i is the left-hand column. Lines 1-6 and the right-hand part of lines "
            "7-11 are on fragment (a); the left-hand part of lines 7-11 and lines 12-23 are on fragment (b). The "
            "edition marks the join in lines 7-11 with a double upright, shown here as ‖. The first Greek column "
            "is what the papyrus has; the second is Grenfell and Hunt's reading text with their restorations in "
            "square brackets, and the English translates that text, with their round brackets where a word rests "
            "on restoration. Checked on the photograph: on (a) ΠΟ ΠΡΩΙ, then Ε ΑΦ ΕϹΠ, ΡΩΙ ΜΗΤΕ, ΜΩΝ ΤΙ ΦΑ, ΤΗ ϹΤ, "
            "ΤΙ ΕΝΔΥ; on (b) line 13 ΥΜΕΙϹ ΤΙϹ ΑΝ ΠΡΟϹΘ; line 14 ΕΠΙ ΤΗΝ ΕΙΛΙΚΙΑΝ; line 16 ΥΜΕΙΝ ΤΟ ΕΝΔΥΜΑ Υ; "
            "line 17 ΜΩΝ ΛΕΓΟΥϹΙΝ ΑΥ; line 18 ΤΩ ΟΙ ΜΑΘΗΤΑΙ ΑΥΤΟΥ; line 19 ΠΟΤΕ ΗΜΕΙΝ ΕΜΦΑ; line 20 ΝΗϹ ΕϹΕΙ ΚΑΙ "
            "ΠΟΤΕ; line 21 ϹΕ ΟΨΟΜΕΘΑ ΛΕΓΕΙ; line 22 ΟΤΑΝ ΕΚΔΥϹΗϹΘΕ ΚΑΙ; line 23 ΜΗ ΑΙϹΧΥΝΘΗΤΕ along the lower "
            "edge. The right-hand column on the same photograph (column ii: ΕΛ, ΤΗϹ, ΚΡΥ, ΕΙϹΗ, ΕΙϹΕΡ, ΚΑΝ, ΔΕ "
            "ΓΕΙ, ΜΟΙΩ, ΚΕΡΑΙ at the line beginnings) has no section here: see the introduction."),
    }]
    return {
        "id": PREFIX + "p-oxy-655",
        "slug": PREFIX + "p-oxy-655",
        "title": "P.Oxy. 655: Gospel of Thomas 36-37 (take no thought; when ye shall be stripped)",
        "language": "Greek",
        "source": ("Harvard University, Houghton Library, MS Gr SM4367 (Harvard Library IIIF) + Grenfell and "
                   "Hunt's transcript, restored text and English, The Oxyrhynchus Papyri IV (1904), no. 655"),
        "description": ("Fragments of a 3rd-century papyrus roll of the Greek Gospel of Thomas: the first column "
                        "(sayings 36-37) in Harvard's photograph, with Grenfell and Hunt's Greek line by line, "
                        "their restored text and their English."),
        "introduction": (
            "<p>With the strip of sayings found in 1903 (P.Oxy. 654) Grenfell and Hunt published eight small "
            "pieces of another roll as no. 655, <strong>Fragment of a Lost Gospel</strong>. The pieces come from "
            "two narrow columns. They dated the small sloping hand to the 3rd century, not later than 250. Six of "
            "the eight fragments are now in the Houghton Library at Harvard (MS Gr SM4367); the library's record "
            "notes that the two smallest, (f) and (h), are wanting.</p>"
            "<p>The Coptic <strong>Gospel of Thomas</strong> found in 1945 showed that this roll too was a copy "
            "of that gospel. The first column, given here, holds sayings 36 and 37: do not be anxious about food "
            "and clothing, and the disciples' question <em>When wilt thou be manifest to us?</em></p>"
            "<p><strong>Not included.</strong> Of the second column only the first one to five letters of each "
            "line survive (lines 29-50), and of fragments (d) to (h) a few letters each. Grenfell and Hunt "
            "translate lines 41-46 alone, as a saying about the key of knowledge (saying 39 of the Coptic), and "
            "that English rests almost wholly on their restoration from Luke 11:52. The library shows no English "
            "that is not carried by the photographed text, so those lines are left out. They can be seen at the "
            "right of the photograph.</p>"),
        "translator_notes": [
            SIGNS_NOTE + " The sign ‖ in lines 7-11 marks where fragment (b) on the left meets fragment (a) on "
            "the right.",
            "Restored text: Grenfell and Hunt's reading text of 1904. Square brackets are restorations, angle "
            "brackets a letter the editors add. Their restoration of lines 7-10 was revised by later editors; it "
            "is given as they printed it.",
            ENGLISH_NOTE,
            THOMAS_NOTE,
        ],
        "translation": sections,
        "verification": verification(
            f"Harvard University, Houghton Library, MS Gr SM4367, Harvard Library digital collections (IIIF "
            f"manifest {HARV_MANIFEST}; image drs:7456518)",
            "Provided by Harvard University under the Harvard Library viewer terms "
            "(https://nrs.lib.harvard.edu/urn-3:hul.ois:hlviewerterms), as stated in the IIIF manifest; shown "
            "with credit for non-commercial reference",
            "Cambridge (Mass.), Harvard University, Houghton Library, MS Gr SM4367 (P.Oxy. IV 655), six fragments "
            "of a papyrus roll, c. 200-250, Oxyrhynchus",
            "Harvard's image 1 shows the written side of all six fragments on one mount. The fragments were "
            "matched to Grenfell and Hunt's letters (a), (b), (c) by reading them: the large piece has the two "
            "columns they print for (b), the piece above it the six line ends they print for (a), the strip at "
            "the right the single letters of (c). Lines read on the downloaded image are listed in the scan note.",
            [HARV_MANIFEST, POXY4_IA + "/page/n38/mode/1up"],
            ["poxy655.jpg"],
            f"{POXY4_ED}, no. 655, pp. 23-24, uncial transcript ({POXY4_IA}/page/n38/mode/1up), typed from the "
            f"page images into data/sources/{KEY}/poxy655-dipl.txt",
            f"{POXY4_ED}, no. 655, p. 25, translation of lines 1-23",
            edition_src=f"{POXY4_ED}, no. 655, p. 24, restored text of lines 1-23, typed from the page image into "
                        f"data/sources/{KEY}/poxy655-ed.txt"),
    }


ROWS = {
    "p-oxy-1": {
        "date_approx": "composed 1st/2nd c. AD; papyrus leaf 3rd century (?)",
        "captions": ["P.Oxy. 1, verso (codex page 11): Bodleian MS. Gr. th. e. 7 (P)",
                     "P.Oxy. 1, recto: Bodleian MS. Gr. th. e. 7 (P)"],
        "themes": ["gospel-of-thomas", "oxyrhynchus", "sayings-of-jesus", "papyrus", "logia", "greek", "verified"],
    },
    "p-oxy-654": {
        "date_approx": "composed 1st/2nd c. AD; papyrus roll 3rd century",
        "captions": ["P.Oxy. 654: British Library Papyrus 1531 verso"],
        "themes": ["gospel-of-thomas", "oxyrhynchus", "sayings-of-jesus", "papyrus", "kingdom-within", "greek",
                   "verified"],
    },
    "p-oxy-655": {
        "date_approx": "composed 1st/2nd c. AD; papyrus roll c. 200-250",
        "captions": ["P.Oxy. 655, fragments (a), (b) and (c): Houghton Library MS Gr SM4367"],
        "themes": ["gospel-of-thomas", "oxyrhynchus", "sayings-of-jesus", "papyrus", "lilies", "greek", "verified"],
    },
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="download the images again")
    args = ap.parse_args()
    get_images(args.force)

    entries = [entry_poxy1(), entry_poxy654(), entry_poxy655()]
    rows = []
    for i, e in enumerate(entries, 1):
        for s in e["translation"]:
            for p in s["scan_pages"]:
                if not (SCANS / p).exists():
                    raise SystemExit(f"missing image {p}")
        write_entry(e)
        slug = e["id"][len(PREFIX):]
        meta = ROWS[slug]
        files = [p for s in e["translation"] for p in s["scan_pages"]]
        rows.append({
            "id": e["id"], "slug": e["id"], "order": i, "title": e["title"],
            "author_id": "gospel-of-thomas-greek", "language": "Greek", "era": "Apostolic",
            "tradition": "christian", "category": "sacred-text", "date_approx": meta["date_approx"],
            "century": 3, "source": e["source"], "description": e["description"], "themes": meta["themes"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": f, "caption": c} for f, c in zip(files, meta["captions"])]},
        })
    remove_stale({e["id"] for e in entries})

    collection = {
        "key": KEY,
        "prefix": PREFIX,
        "label": "Gospel of Thomas: the Greek papyri from Oxyrhynchus",
        "group": "Early Christian",
        "date_sort": 200,
        "author_name": "Gospel of Thomas in Greek (Oxyrhynchus papyri, 3rd c. AD)",
        "source_url": BOD_OBJ,
        "critical_edition": "Grenfell and Hunt, The Oxyrhynchus Papyri I (1898) no. 1 and IV (1904) nos. 654, 655",
        "translator_name": "B. P. Grenfell and A. S. Hunt (1898, 1904)",
        "original_lang_label": "Greek · Grenfell and Hunt (line by line)",
        "original_lang_code": "grc",
        "edition_label": "Restored text · Grenfell and Hunt 1904",
        "search_terms": ("gospel of thomas greek oxyrhynchus papyri p.oxy. 1 654 655 logia iesou sayings of jesus "
                         "new sayings of jesus lost gospel grenfell hunt bodleian british library houghton "
                         "raise the stone cleave the wood kingdom within you lilies"),
        "description": ("The three 3rd-century Greek papyri of the Gospel of Thomas from Oxyrhynchus (P.Oxy. 1, "
                        "654 and 655), each side or column in the holding library's photograph with Grenfell and "
                        "Hunt's line-by-line Greek and their English."),
    }
    authors = [{
        "id": "gospel-of-thomas-greek", "name": "Gospel of Thomas (Greek papyri)",
        "dates": "1st/2nd c. AD (composition); papyri 3rd c.", "century": 2, "era": "Apostolic",
        "tradition": "christian", "language": "Greek",
        "bio": ("A collection of sayings of Jesus written in the name of Didymus Judas Thomas. The whole book "
                "survives in Coptic; three papyri from Oxyrhynchus keep parts of it in Greek."),
    }]
    write_collection(collection, rows, authors)
    n_sec = sum(len(e["translation"]) for e in entries)
    print(f"{KEY}: {len(entries)} entries, {n_sec} sections, {len(IMAGES)} images")


if __name__ == "__main__":
    sys.exit(main())
