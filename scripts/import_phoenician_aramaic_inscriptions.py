#!/usr/bin/env python3
"""
import_phoenician_aramaic_inscriptions.py -- Phoenician and Old Aramaic royal and funerary
inscriptions of the first millennium BCE, one entry per inscription.

Every section shows three parts for the same stone lines: a photograph on which those lines
can be found, the text in Hebrew square letters as the edition prints it (with a mechanical
letter-for-letter Latin line under each line), and a public-domain English translation
divided at the edition's own line numbers.

Chain of evidence
-----------------
1. ORIGINAL TEXT  Copied by hand from page scans of two public-domain editions that print the
                  inscriptions in Hebrew square letters, line for line with the stone:
                  - G. A. Cooke, A Text-Book of North-Semitic Inscriptions (Oxford: Clarendon
                    Press, 1903), archive.org item textbookofnorths00cook (leaf nNN = printed
                    page NN minus 27). Page scans: data/sources/<key>/cooke/pages/.
                  - C. C. Torrey, "The Zakar and Kalamu Inscriptions", Journal of the American
                    Oriental Society 35 (1915-17) 353-369 (archive.org jstor-592658), and "The
                    Ahiram Inscription of Byblos", JAOS 45 (1925) 269-279 (archive.org
                    sim_journal-of-the-american-oriental-society_1925-09_45_3). Page scans:
                    data/sources/<key>/torrey1917/ and torrey1925/.
                  Each transcription is a file data/sources/<key>/transcriptions/*_hebrew.txt
                  (header = citation, page image, conventions and every judgement call; then
                  number|text). Letters were read on enlarged slices of the page image, compared
                  letter by letter with a tesseract reading of the same block, and every
                  difference and every editor's point was settled at 3x to 4x enlargement.
                  Square brackets (restorations), dots (lost letters, in the printed number) and
                  the point over a doubtful letter (written U+0307) are the edition's own.
                  The Latin line is made by this script from the square-script line with the
                  table HEB2LAT; it adds no reading.
2. ENGLISH        The same editions' translations (Cooke 1903; Torrey 1917 and 1925), all first
                  published before 1930 and in the public domain. Copied from the same page
                  scans into transcriptions/*_english.txt, starting from the archive.org OCR and
                  corrected word by word against the page; divided at the superscript line
                  numbers the editions print.
3. PHOTOGRAPHS    Wikimedia Commons originals (file names, photographers and licences are in
                  PHOTOS below and in data/sources/<key>/photos/commons_metadata.json), cropped
                  by this script to the inscribed lines of each section. Two are photographic
                  plates of old publications (Luschan 1911 for Bar-Rakib; the Corpus
                  Inscriptionum Semiticarum heliogravure for Carpentras); the rest are museum
                  photographs of the stones.
4. MAPPING        By eye on each photograph: the lines were counted on the stone, and features
                  that the edition's text predicts (numerals, short lines, gaps, lines broken by
                  a carved figure, a lost corner) were looked for. Each scan_note says where the
                  lines of its section are on the image and what was checked.

Usage:
    python3 scripts/import_phoenician_aramaic_inscriptions.py
"""
import html
import json
import re
from datetime import date
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent.parent
KEY = "phoenician-aramaic-inscriptions"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
TR = SRC / "transcriptions"
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
MAX_SIDE = 2000
JPEG_QUALITY = 82

COOKE = "https://archive.org/details/textbookofnorths00cook"
TORREY17 = "https://archive.org/details/jstor-592658"
TORREY25 = "https://archive.org/details/sim_journal-of-the-american-oriental-society_1925-09_45_3"
COOKE_CITE = "G. A. Cooke, A Text-Book of North-Semitic Inscriptions (Oxford: Clarendon Press, 1903)"
PD_COOKE = "public domain (published 1903; G. A. Cooke died 1939)"
PD_TORREY17 = "public domain (published 1917 in the United States)"
PD_TORREY25 = "public domain (published 1925 in the United States)"

HEB2LAT = {
    "א": "ʾ", "ב": "b", "ג": "g", "ד": "d", "ה": "h", "ו": "w", "ז": "z", "ח": "ḥ", "ט": "ṭ",
    "י": "y", "כ": "k", "ך": "k", "ל": "l", "מ": "m", "ם": "m", "נ": "n", "ן": "n", "ס": "s",
    "ע": "ʿ", "פ": "p", "ף": "p", "צ": "ṣ", "ץ": "ṣ", "ק": "q", "ר": "r", "ש": "š", "ת": "t",
}
# Numeral signs that the editions print with special sorts are written in the transcription files with the
# Unicode Phoenician and Imperial Aramaic number characters; the Latin line gives each sign by its value.
NUMERALS = {
    "\U00010916": "1", "\U00010917": "10", "\U00010918": "20", "\U00010919": "100",
    "\U00010858": "1", "\U00010859": "2", "\U0001085A": "3", "\U0001085B": "10", "\U0001085C": "20",
}
KEEP = set(" .[]()?|-:,;·") | {"\u0307"}
LACUNA = re.compile(r"\.(?: \.)*")


def romanize(heb):
    out = []
    prev_numeral = False
    for ch in heb:
        if ch in NUMERALS:
            out.append(("+" if prev_numeral else "") + NUMERALS[ch])
            prev_numeral = True
            continue
        prev_numeral = False
        if ch in HEB2LAT:
            out.append(HEB2LAT[ch])
        elif ch in KEEP:
            out.append(ch)
        else:
            raise ValueError(f"unexpected character {ch!r} (U+{ord(ch):04X}) in {heb!r}")
    return "".join(out)


def lac(t):
    """The edition's dots for lost letters, shown in the lacuna style."""
    return LACUNA.sub(lambda m: f'<span class="lacuna">{m.group(0)}</span>', t)


def read_rows(name):
    """number|text rows of a transcription file, in file order; keys stay strings ('7', 'b1')."""
    out = {}
    for ln in (TR / name).read_text(encoding="utf-8").splitlines():
        if ln.startswith("#") or not ln.strip():
            continue
        n, t = ln.split("|", 1)
        n = n.strip()
        if n in out:
            raise ValueError(f"{name}: line number {n} twice")
        out[n] = t.strip()
    return out


def eng_html(t):
    """Printed English: escape, then the two marks of the transcription files (<i>, trailing ~)."""
    t = html.escape(t.rstrip("~"), quote=False)
    return t.replace("&lt;i&gt;", "<em>").replace("&lt;/i&gt;", "</em>")


def original_html(heb, keys):
    return "".join(
        f'<span class="native-rtl"><sup>{k}</sup> {lac(html.escape(heb[k], quote=False))}</span>'
        f'<span class="translit"><sup>{k}</sup> {lac(html.escape(romanize(heb[k]), quote=False))}</span>'
        for k in keys)


def english_html(eng, keys, plain=False):
    """plain=True: the edition sets its whole translation in italic type; the <i> tags of the file are dropped."""
    out = []
    for i, k in enumerate(keys):
        joiner = "" if i == 0 else ("" if eng[keys[i - 1]].endswith("~") else "<br>")
        t = eng[k]
        if plain:
            t = t.replace("<i>", "").replace("</i>", "")
        out.append(f"{joiner}<sup>{k}</sup>{eng_html(t)}")
    return "".join(out)


def span(a, b):
    return [str(n) for n in range(a, b + 1)]


def make_image(name, src, box, turn=None):
    """Crop a source photograph (box = fractions x0, y0, x1, y1), cap the long side, save as JPEG.

    turn = (degrees, cx, cy): the photograph is first turned counter-clockwise by that angle about the
    point (cx, cy) (fractions), so that rows which run downhill in the photograph lie level in the crop.
    """
    dest = SCAN_DIR / f"{name}.jpg"
    im = Image.open(SRC / "photos" / src).convert("RGB")
    w, h = im.size
    if turn:
        im = im.rotate(turn[0], resample=Image.BICUBIC, center=(turn[1] * w, turn[2] * h))
    im = im.crop((round(box[0] * w), round(box[1] * h), round(box[2] * w), round(box[3] * h)))
    s = min(1.0, MAX_SIDE / max(im.size))
    if s < 1:
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im.save(dest, quality=JPEG_QUALITY)
    return f"{KEY}/{name}.jpg"


# ---------------------------------------------------------------------------------------------
# Photographs. name -> (file in data/sources/<key>/photos, who made it, licence). The Commons page
# address of each file is read from photos/commons_metadata.json.
# ---------------------------------------------------------------------------------------------
PHOTOS = {
    "ahiram-a": ("National_Museum_of_Beirut_Ahiram_sarcophagus_inscription_2.jpg", "Onceinawhile, 2019", "CC BY-SA 4.0"),
    "ahiram-b": ("National_Museum_of_Beirut_Ahiram_sarcophagus_inscription_1.jpg", "Onceinawhile, 2019", "CC BY-SA 4.0"),
    "ahiram-whole": ("Ahiram_Sarcophagus_1.JPG", "O. Mustafin, 2010", "public domain (released by the photographer)"),
    "kilamuwa": ("Pergamon_Museum_Kilamuwa_Stela_from_Sam_al_Zincirli_1583.jpg", "Dosseman, 2022", "CC BY-SA 4.0"),
    "bar-rakib": ("Bar_Rakib_Stele_I_KAI_216_.jpg",
                  "photographic plate in F. von Luschan and others, Ausgrabungen in Sendschirli, part 4 (Berlin 1911)",
                  "public domain"),
    "nerab1": ("Siria_stele_funeraria_di_Sin-Zer-Ibni_con_iscrizione_in_aramaico_in_basalto_da_al-nayrab_presso_aleppo_700-600_ac_ca_AO_3026.jpg",
               "Sailko (Francesco Bini), 2024", "CC BY-SA 4.0"),
    "nerab2": ("F1317_Louvre_Stele_Si_Gabbor_AO3027_rwk.jpg", "Mbzt, 2017", "CC BY-SA 4.0"),
    "tabnit": ("Tabnit_phoenician.jpg", "Onceinawhile, 2014", "CC BY-SA 3.0"),
    "eshmunazar": ("Sarcophagus_of_Eshmunazor_II_inscription_52524421856_.jpg", "Matthew Suriano, 2022", "CC0 1.0"),
    "eshmunazar-lid": ("F8131_Louvre_sarcophage_de_Eshmunazor_II_AO4806_rwk.jpg", "Mbzt, 2024", "CC BY 4.0"),
    "carpentras": ("Carpentras_Stela_in_CIS_II_141.jpg",
                   "heliogravure plate XIII of the Corpus Inscriptionum Semiticarum, Pars II (Paris, 19th century)",
                   "public domain"),
}
_META = json.loads((SRC / "photos" / "commons_metadata.json").read_text(encoding="utf-8"))


def page_url(photo):
    return _META[PHOTOS[photo][0]]["page"]


NOTE_LATIN = ("The Latin line under each line is a mechanical letter-for-letter rendering of the square-script line "
              "(ʾ b g d h w z ḥ ṭ y k l m n s ʿ p ṣ q r š t); it adds no reading of its own.")
NOTE_COOKE_TEXT = ("The original is given as G. A. Cooke prints it in Hebrew square letters, line for line with the stone. "
                   "Square brackets enclose letters that Cooke restores, dots stand for letters that cannot be read (as many "
                   "dots as he prints), and a dot over a letter marks a letter he reads with doubt.")
NOTE_COOKE_ENG = ("The English is Cooke's of 1903, divided at the small line numbers he prints inside his translation. "
                  "Where he sets a line number inside a word, the word is divided there, as the stone divides it.")


def cooke_text_source(no, pages, leaves):
    return (f"{COOKE_CITE}, no. {no}, {pages}, copied from the page images ({COOKE}, {leaves}) into "
            f"data/sources/{KEY}/transcriptions/")


# ---------------------------------------------------------------------------------------------
# The entries. Each: images = [(name, photo, box as fractions x0 y0 x1 y1, caption)],
# sections = [(line keys, [image names], scan_note)].
# ---------------------------------------------------------------------------------------------
ENTRIES = []

# ---- Tabnit -------------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="tabnit-sidon", order=5,
    title="Tabnit, king of Sidon: the sarcophagus inscription (KAI 13)",
    lang="Phoenician", author=("tabnit-king-of-sidon", "Tabnit, king of Sidon", "c. 500 BCE", -6,
                               "Priest of Ashtart and king of Sidon, father of Eshmunazar II; his epitaph is cut on the sarcophagus in which he was buried."),
    date_approx="c. 500 BCE", century=-6,
    heb="cooke004_tabnith_hebrew.txt", eng="cooke004_tabnith_english.txt",
    ref="Tabnit sarcophagus (KAI 13; Cooke no. 4)",
    editor="Cooke 1903", translator="G. A. Cooke (1903)",
    text_source=cooke_text_source(4, "p. 26", "leaf n53"), text_license=PD_COOKE,
    eng_source=cooke_text_source(4, "pp. 26-27", "leaves n53-n54"), eng_license=PD_COOKE,
    edition_url=COOKE,
    object="Istanbul Archaeology Museums, sarcophagus of Tabnit, king of Sidon (black stone, an Egyptian sarcophagus used a second time; "
           "from the royal burial ground of Sidon, found 1887); the Phoenician inscription of eight lines is at the foot of the lid",
    source="Istanbul Archaeology Museums, sarcophagus of Tabnit (photograph on Wikimedia Commons, CC BY-SA 3.0) + G. A. Cooke's 1903 "
           "text and translation (public domain)",
    description="The eight-line Phoenician epitaph of Tabnit, priest of Ashtart and king of Sidon, cut at the foot of the Egyptian "
                "sarcophagus in which he was buried: Cooke's 1903 text and translation with a photograph of the inscribed lines.",
    themes=["tabnit", "sidon", "phoenician-inscription", "sarcophagus", "ashtart", "curse", "epitaph"],
    intro=(
        "<p><strong>Tabnit</strong>, priest of Ashtart and king of the Sidonians, was buried in an Egyptian sarcophagus of black "
        "stone that had been made for someone else and still carries its first owner's hieroglyphic text. His own epitaph, eight "
        "lines of Phoenician, was cut at the foot of the lid, under the hieroglyphs. It names him and his father Eshmunazar, tells "
        "whoever brings the coffin to light that he has no silver or gold with him, forbids him to open it because that is an "
        "abomination to Ashtart, and curses the one who does: no seed among the living, no resting place among the shades.</p>"
        "<p>The sarcophagus was found in 1887 in the royal burial ground of Sidon and taken to Constantinople; it is in the "
        "Istanbul Archaeology Museums. Tabnit was the father of the Eshmunazar whose sarcophagus is in the Louvre. Cooke in 1903 "
        "placed the inscription about 300 BCE; the two kings are now generally dated to the late sixth or early fifth century BCE.</p>"
        "<p>The text and the English are G. A. Cooke's (1903). Each line of the stone is one numbered line here.</p>"),
    notes=[NOTE_COOKE_TEXT, NOTE_LATIN, NOTE_COOKE_ENG,
           "Cooke spells the king's name Tabnith and dates the inscription 'circ. 300 B.C.'; the date given in the catalogue row is the one now usual."],
    images=[
        ("tabnit-foot", "tabnit", (0, 0, 1, 1), "Tabnit sarcophagus, foot of the lid: hieroglyphs above, the eight Phoenician lines below"),
        ("tabnit-inscription", "tabnit", (0.0, 0.276, 1.0, 0.7525), "Tabnit inscription, lines 1 to 8"),
    ],
    mapping="Eight rows of Phoenician letters at the foot of the lid, counted on the photograph; the eighth is short, as line 8 "
            "is in Cooke's text. Two sections of four lines each, both on the same close view.",
    sections=[
        (span(1, 4), ["tabnit-inscription", "tabnit-foot"],
         "The photograph shows the foot of the sarcophagus lid. The columns of Egyptian hieroglyphs of its first owner end at the "
         "top, and the Phoenician epitaph is cut below them: eight rows of letters (counted on the image), reading right to left, "
         "each row beginning at the right-hand side. Lines 1 and 2 are the two rows on the upper band, directly under the "
         "hieroglyphs; below them the surface turns at a slight edge, and lines 3 and 4 are the first two rows under that edge. "
         "Checked on the image: line 1 opens at the right with the letters aleph, nun, kaph (the word for 'I'), and line 2 opens "
         "with aleph, shin, mem, nun and the round ayin (the name Eshmunazar), as in Cooke's text. The second image is the whole "
         "photograph, the first is cut down to the inscribed rows. Line numbers are Cooke's, who prints the text line for line with the stone."),
        (span(5, 8), ["tabnit-inscription", "tabnit-foot"],
         "Same photograph. Lines 5 to 8 are the four lowest rows of the eight. Lines 5, 6 and 7 run the whole width of the "
         "stone; line 8 is the short row at the bottom, which begins at the right like the others and stops before the middle "
         "(twelve letters in Cooke's text against 33 to 41 in the three rows above it). Checked on the image: eight rows in all, "
         "the last one short."),
    ],
))

# ---- Bar-Rakib ----------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="bar-rakib-samal", order=3,
    title="Bar-Rakib, king of Sam'al: the building inscription (KAI 216)",
    lang="Old Aramaic", author=("bar-rakib-king-of-samal", "Bar-Rakib, king of Sam'al", "c. 730 BCE", -8,
                                "Son of Panamuwa and king of Sam'al (Zincirli) under Tiglath-pileser III of Assyria; he set up this inscription in his new palace."),
    date_approx="c. 730 BCE", century=-8,
    heb="cooke063_barrekub_hebrew.txt", eng="cooke063_barrekub_english.txt",
    ref="Bar-Rakib inscription (KAI 216; Cooke no. 63)",
    editor="Cooke 1903", translator="G. A. Cooke (1903)",
    text_source=cooke_text_source(63, "pp. 180-181", "leaves n207-n208"), text_license=PD_COOKE,
    eng_source=cooke_text_source(63, "p. 181", "leaf n208"), eng_license=PD_COOKE,
    edition_url=COOKE,
    object="Istanbul, Museum of the Ancient Orient (Istanbul Archaeology Museums), orthostat of King Bar-Rakib with a building "
           "inscription of twenty lines in raised letters; from the palace at Zincirli (ancient Sam'al), about 730 BCE",
    source="Istanbul, Museum of the Ancient Orient, orthostat of Bar-Rakib from Zincirli (photographic plate of the 1911 excavation "
           "report, public domain) + G. A. Cooke's 1903 text and translation (public domain)",
    description="The Old Aramaic building inscription of Bar-Rakib, king of Sam'al and vassal of Tiglath-pileser of Assyria, "
                "twenty lines in raised letters beside the king's figure: Cooke's 1903 text and translation with the excavators' photograph.",
    themes=["bar-rakib", "samal", "zincirli", "old-aramaic", "tiglath-pileser", "assyria", "building-inscription"],
    intro=(
        "<p><strong>Bar-Rakib</strong>, son of Panamuwa, was king of Sam'al, a small kingdom at the foot of the Amanus mountains "
        "(the mound of Zincirli in southern Turkey), in the years when Tiglath-pileser III of Assyria (745 to 727 BCE) was master "
        "of Syria. On a stone slab from his palace the king stands with a flower in his hand, and before him, in twenty lines of "
        "Old Aramaic cut in raised letters, he speaks: he is the servant of Tiglath-pileser, lord of the four parts of the "
        "earth; for his father's righteousness and his own, his lord Rekub-el and his lord Tiglath-pileser seated him on his "
        "father's throne; he has run at the wheel of his lord the king of Assyria among mighty kings; and because his fathers, "
        "the kings of Sam'al, had no good house, he has built this one.</p>"
        "<p>The slab was found in the German excavations at Zincirli and is in Istanbul. The photograph shown here is the plate "
        "from the excavators' own publication of 1911.</p>"
        "<p>The text and the English are G. A. Cooke's (1903), who calls the king Bar-rekub. The stone separates its words with "
        "dots, and Cooke prints them; they are kept here.</p>"),
    notes=[NOTE_COOKE_TEXT, "The raised dots between the words are the word dividers of the stone, as Cooke prints them.",
           NOTE_LATIN, NOTE_COOKE_ENG,
           "Words that run over the end of a line on the stone are left divided, as Cooke prints them, in the text and in the English "
           "(for example 'Sam' at the end of line 2 and the rest of the name at the start of line 3)."],
    images=[
        ("bar-rakib-plate", "bar-rakib", (0, 0, 1, 1), "Orthostat of Bar-Rakib with the building inscription (plate of 1911)"),
        ("bar-rakib-lines-01-11", "bar-rakib", (0.516, 0.3194, 0.858, 0.589), "Bar-Rakib inscription, lines 1 to 11"),
        ("bar-rakib-lines-12-20", "bar-rakib", (0.516, 0.5858, 0.858, 0.8118), "Bar-Rakib inscription, lines 12 to 20"),
    ],
    mapping="Twenty rows of raised letters between ruled lines in the field before the king, counted on the plate; the first two "
            "rows are short, as lines 1 and 2 are in Cooke's text. Four sections on two close views (lines 1 to 11 and 12 to 20).",
    sections=[
        (span(1, 5), ["bar-rakib-lines-01-11", "bar-rakib-plate"],
         "Photographic plate of the 1911 excavation report (caption: 'Orthostat mit einer Bauinschrift des Königs Barrekub'). "
         "The king stands on the left; the inscription fills the field before him, twenty rows of raised letters between ruled "
         "lines (counted on the plate), reading right to left. The first image is cut down to rows 1 to 11, the second is the "
         "whole plate. Lines 1 to 5 are the five highest rows. Rows 1 and 2 are short and begin level with the king's raised "
         "hand, which takes up the left of the field there; from row 3 on the rows run the whole width. This agrees with Cooke's "
         "text, where lines 1 and 2 have 12 and 14 letters and the rest 16 to 23. Line numbers are Cooke's, who prints the text "
         "line for line with the stone."),
        (span(6, 11), ["bar-rakib-lines-01-11", "bar-rakib-plate"],
         "Same plate, same close view (rows 1 to 11). Lines 6 to 11 are the sixth to the eleventh row counted from the top, "
         "which is the lower six rows of this view; the eleventh row is the last complete row at its foot. Each row begins at "
         "the right-hand ruled edge."),
        (span(12, 15), ["bar-rakib-lines-12-20", "bar-rakib-plate"],
         "Same plate; the close view is cut down to rows 12 to 20, the lower nine rows of the inscription (counted on the "
         "image: nine rows between ruled lines). Lines 12 to 15 are the four highest rows of this view."),
        (span(16, 20), ["bar-rakib-lines-12-20", "bar-rakib-plate"],
         "Same plate, same close view (rows 12 to 20). Lines 16 to 20 are the five lowest rows; line 20 is the last row of the "
         "inscription, above the plain foot of the slab."),
    ],
))

# ---- Nerab 1 ------------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="nerab-sin-zer-ibni", order=4,
    title="Sin-zer-ibni, priest of Sahar at Nerab: the funerary stele (KAI 225)",
    lang="Old Aramaic", author=("sin-zer-ibni-of-nerab", "Sin-zer-ibni, priest of Sahar at Nerab", "7th century BCE", -7,
                                "Priest of the moon god Sahar at Nerab near Aleppo; his gravestone carries his image and a curse on anyone who moves it."),
    date_approx="7th century BCE", century=-7,
    heb="cooke064_nerab1_hebrew.txt", eng="cooke064_nerab1_english.txt",
    ref="Nerab stele of Sin-zer-ibni (KAI 225; Cooke no. 64)",
    editor="Cooke 1903", translator="G. A. Cooke (1903)",
    text_source=cooke_text_source(64, "p. 186", "leaf n213"), text_license=PD_COOKE,
    eng_source=cooke_text_source(64, "p. 186", "leaf n213"), eng_license=PD_COOKE,
    edition_url=COOKE,
    object="Paris, Musée du Louvre, AO 3026: basalt funerary stele of Sin-zer-ibni, priest of Sahar, from Nerab (Neirab) near Aleppo, "
           "7th century BCE; Aramaic inscription of fourteen lines round the head of the figure and across its robe",
    source="Musée du Louvre AO 3026 (photograph on Wikimedia Commons, CC BY-SA 4.0) + G. A. Cooke's 1903 text and translation (public domain)",
    description="The Aramaic gravestone of Sin-zer-ibni, priest of the moon god Sahar at Nerab near Aleppo (7th century BCE), "
                "with its curse on whoever removes the image: Cooke's 1903 text and translation with a photograph of the stele.",
    themes=["nerab", "neirab", "aleppo", "old-aramaic", "funerary-stele", "sahar", "moon-god", "curse", "epitaph"],
    intro=(
        "<p>Two gravestones of priests of <strong>Sahar</strong>, the moon god, were found in 1891 at Nerab (Neirab), a village "
        "south-east of Aleppo, and are in the Louvre. This one shows the priest <strong>Sin-zer-ibni</strong> standing with his "
        "hands raised in prayer. The Aramaic inscription is cut round his head and across his robe. It names him, says that this "
        "is his image and his couch, and calls on Sahar, Shamash, Nikal and Nusk to pluck out the name and destroy the seed of "
        "anyone who plunders them; whoever protects them is wished a protector for his own.</p>"
        "<p>The text and the English are G. A. Cooke's (1903), who reads the name Sin-zir-ban. Cooke places the stele in the "
        "seventh century BCE.</p>"),
    notes=[NOTE_COOKE_TEXT, NOTE_LATIN, NOTE_COOKE_ENG,
           "On the stone lines 3 to 8 are broken in two by the head of the figure. Each of these lines is given here as one line: first "
           "the part to the right of the head, then the part to the left. In line 4 the break falls inside a word (Cooke's note reads it "
           "as one word, 'and his couch'), so that word appears here in two pieces.",
           "Cooke reads the priest's name Sin-zir-ban; the form Sin-zer-ibni used in the title is the one now usual."],
    images=[
        ("nerab1-stele", "nerab1", (0, 0, 1, 1), "Stele of Sin-zer-ibni, Louvre AO 3026"),
        ("nerab1-lines-01-08", "nerab1", (0.204, 0.073, 0.843, 0.353), "Sin-zer-ibni stele, lines 1 to 8, round the head"),
        ("nerab1-lines-09-14", "nerab1", (0.153, 0.657, 0.843, 0.843), "Sin-zer-ibni stele, lines 9 to 14, across the robe"),
    ],
    mapping="Two groups of lines, as Cooke describes them ('the upper part of the inscr. surrounds the head and hands, the lower part "
            "is written across the robe'): lines 1 to 8 round the head, lines 9 to 14 across the skirt. One section and one close view for each group.",
    sections=[
        (span(1, 8), ["nerab1-lines-01-08", "nerab1-stele"],
         "The first image is the top of the stele, the second the whole stele. Cooke (p. 186): 'the upper part of the inscr. "
         "surrounds the head and hands, the lower part is written across the robe'. Lines 1 to 8 are the upper part. Lines 1 "
         "and 2 run across the top of the niche, above the head, following its curve. Lines 3 to 8 are each broken in two by "
         "the head: every line begins in front of the face, on the right, and is carried on behind the head, on the left "
         "(counted on the image: six short rows on each side of the head, below the two rows at the top). The script reads "
         "right to left. Line numbers are Cooke's, who prints lines 3 to 8 in two columns in the same way."),
        (span(9, 14), ["nerab1-lines-09-14", "nerab1-stele"],
         "The first image is the lower part of the figure, the second the whole stele. Lines 9 to 14 are the lower part of the "
         "inscription, cut across the skirt of the robe above its fringed hem and on the ground of the niche at both sides of "
         "it. Lines 9 to 12 are the four rows that cross the skirt (counted on the image: four rows on the robe); each begins "
         "on the ground at the right of the figure, crosses the robe and ends on the ground at the left. Checked on the image: "
         "the second of these rows has, on the robe, the letters aleph, shin, resh, kaph one after another, the word that "
         "Cooke's line 10 has in second place. Lines 13 and 14 are short and do not cross the robe: line 13 is the letters on "
         "the ground level with the plain band of the hem, at the right and at the left of the figure, and line 14 is the "
         "small group of letters below that at the right, beside the fringe. Cooke prints line 13 as two words and line 14 as "
         "a short line at the right."),
    ],
))

# ---- Carpentras ---------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="carpentras-stele", order=11,
    title="The Carpentras stele: epitaph of Taba, worshipper of Osiris (KAI 269)",
    lang="Aramaic", author=("carpentras-stele-taba", "Epitaph of Taba, daughter of Tahapi", "5th to 4th century BCE", -4,
                            "A woman buried in Egypt whose Aramaic gravestone calls her a devoted worshipper of the god Osiris."),
    date_approx="5th to 4th century BCE", century=-4,
    heb="cooke075_carpentras_hebrew.txt", eng="cooke075_carpentras_english.txt",
    ref="Carpentras stele (KAI 269; CIS ii 141; Cooke no. 75)",
    editor="Cooke 1903", translator="G. A. Cooke (1903)",
    text_source=cooke_text_source(75, "p. 205", "leaf n232"), text_license=PD_COOKE,
    eng_source=cooke_text_source(75, "p. 205", "leaf n232"), eng_license=PD_COOKE,
    edition_url=COOKE,
    object="Carpentras (southern France), Bibliothèque Inguimbertine: limestone funerary stele from Egypt with an Egyptian funeral "
           "scene and an Aramaic epitaph of four lines (CIS ii 141), 5th to 4th century BCE",
    source="Carpentras stele (heliogravure plate of the Corpus Inscriptionum Semiticarum, public domain) + G. A. Cooke's 1903 text "
           "and translation (public domain)",
    description="The Aramaic epitaph of Taba, daughter of Tahapi, 'devoted worshipper of the god Osiris', on a gravestone from Egypt kept at "
                "Carpentras: Cooke's 1903 text and translation with the photographic plate of the Corpus Inscriptionum Semiticarum.",
    themes=["carpentras", "aramaic", "egypt", "osiris", "funerary-stele", "epitaph", "blessing"],
    intro=(
        "<p>The <strong>Carpentras stele</strong> is a small gravestone from Egypt that has been kept at Carpentras in the south "
        "of France since the eighteenth century; it was first published in 1704. Above, in two "
        "bands, is an Egyptian funeral scene: the dead woman before Osiris, and her mummy on the lion bier. Below are four lines "
        "of Aramaic. They bless <strong>Taba</strong>, daughter of Tahapi, 'devoted worshipper of the god Osiris', say that she did "
        "nothing evil and spoke no calumny against anyone, and bid her take water from before Osiris and be among the favoured. "
        "The end of the last line is broken away.</p>"
        "<p>The text and the English are G. A. Cooke's (1903), who dates the stele to the fifth or fourth century BCE.</p>"),
    notes=[NOTE_COOKE_TEXT, NOTE_LATIN, NOTE_COOKE_ENG],
    images=[
        ("carpentras-inscription", "carpentras", (0.155, 0.645, 0.91, 0.875), "Carpentras stele, the four lines of the epitaph (CIS ii 141 a)"),
        ("carpentras-stele", "carpentras", (0.30, 0.13, 0.76, 0.56), "Carpentras stele, whole (CIS ii 141)"),
    ],
    mapping="Four rows of Aramaic letters in the band under the funeral scene, counted on both views of the plate; one section.",
    sections=[
        (span(1, 4), ["carpentras-inscription", "carpentras-stele"],
         "Both images are from one photographic plate (heliogravure) of the Corpus Inscriptionum Semiticarum, Pars II, plate "
         "XIII: number 141 on the plate is the whole stele, number 141 a the inscribed band enlarged. The first image here is "
         "141 a, the second 141. The epitaph is the band of four rows under the lower scene (counted on both: four rows), "
         "reading right to left, line 1 at the top. Lines 1 to 3 run the whole width. Line 4 begins at the right like the "
         "others and breaks off near the middle, where the lower left of the band is broken away; Cooke prints dots there for "
         "the letters that cannot be read. Line numbers are Cooke's."),
    ],
))

# ---- Nerab 2 ------------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="nerab-si-gabbar", order=5,
    title="Si-gabbar, priest of Sahar at Nerab: the funerary stele (KAI 226)",
    lang="Old Aramaic", author=("si-gabbar-of-nerab", "Si-gabbar, priest of Sahar at Nerab", "7th century BCE", -7,
                                "Priest of the moon god Sahar at Nerab near Aleppo; on his gravestone he speaks of his long life and the children of the fourth generation who mourned him."),
    date_approx="7th century BCE", century=-7,
    heb="cooke065_nerab2_hebrew.txt", eng="cooke065_nerab2_english.txt",
    ref="Nerab stele of Si-gabbar (KAI 226; Cooke no. 65)",
    editor="Cooke 1903", translator="G. A. Cooke (1903)",
    text_source=cooke_text_source(65, "pp. 189-190", "leaves n216-n217"), text_license=PD_COOKE,
    eng_source=cooke_text_source(65, "p. 190", "leaf n217"), eng_license=PD_COOKE,
    edition_url=COOKE,
    object="Paris, Musée du Louvre, AO 3027: basalt funerary stele of Si-gabbar, priest of Sahar, from Nerab (Neirab) near Aleppo, "
           "7th century BCE; Aramaic inscription of ten lines above a relief of the priest at table",
    source="Musée du Louvre AO 3027 (photograph on Wikimedia Commons, CC BY-SA 4.0) + G. A. Cooke's 1903 text and translation (public domain)",
    description="The Aramaic gravestone of Si-gabbar, priest of the moon god Sahar at Nerab near Aleppo (7th century BCE), who "
                "tells of his good name, his long life and his burial without silver or bronze: Cooke's 1903 text and translation "
                "with a photograph of the stele.",
    themes=["nerab", "neirab", "aleppo", "old-aramaic", "funerary-stele", "sahar", "moon-god", "curse", "epitaph"],
    intro=(
        "<p>The second of the two priests' gravestones from Nerab (Neirab) near Aleppo, found in 1891 and now in the Louvre. "
        "Below the inscription the priest <strong>Si-gabbar</strong> sits before a table of offerings with a cup in his hand, "
        "and a servant stands facing him. The ten lines above are spoken by the dead man. For his righteousness before him, "
        "Sahar gave him a good name and prolonged his days; on the day he died his mouth was not closed from words, and his "
        "eyes saw children of the fourth generation, who wept for him. Nothing of silver or bronze was laid with him, only "
        "his shroud, so that no one should have a reason to plunder his couch; and whoever does him injury, may Sahar, Nikal "
        "and Nusk make his death miserable.</p>"
        "<p>The text and the English are G. A. Cooke's (1903). Cooke takes the first letter of the inscription as the word "
        "'of' and so calls the priest Agbar; the name is now read Si-gabbar.</p>"),
    notes=[NOTE_COOKE_TEXT, NOTE_LATIN, NOTE_COOKE_ENG,
           "The last word of line 5 runs over into line 6 on the stone (its final letter, yod, stands first in line 6). The lines are "
           "left as the stone and Cooke divide them; his English puts 'They wept' at the end of line 5 and 'for me' at the head of line 6.",
           "Cooke reads the priest's name Agbar; the form Si-gabbar used in the title is the one now usual. The long dash in line 9 "
           "of the English is Cooke's."],
    images=[
        ("nerab2-stele", "nerab2", (0, 0, 1, 1), "Stele of Si-gabbar, Louvre AO 3027"),
        ("nerab2-lines-01-05", "nerab2", (0.11, 0.03, 0.88, 0.203), "Si-gabbar stele, lines 1 to 5"),
        ("nerab2-lines-06-10", "nerab2", (0.11, 0.203, 0.88, 0.375), "Si-gabbar stele, lines 6 to 10"),
    ],
    mapping="Ten rows of letters across the rounded top of the stele, above the relief, counted on the photograph; the tenth is "
            "short, as line 10 is in Cooke's text. Two sections of five lines, each with its own close view.",
    sections=[
        (span(1, 5), ["nerab2-lines-01-05", "nerab2-stele"],
         "The first image is the top of the stele, the second the whole stele. The inscription fills the rounded top above "
         "the relief: ten rows of letters (counted on the photograph), reading right to left. Lines 1 to 5 are the five "
         "highest rows, all in the first image. Row 1 is the shortest of them because it follows the curve of the top, and "
         "rows 4 and 5 run the whole width, as in Cooke's text (15 letters in line 1, 21 and 23 in lines 4 and 5). Checked "
         "on the image: row 1 begins at the right with the letter shin, the first letter of Cooke's line 1. Line numbers "
         "are Cooke's, who prints the text line for line with the stone."),
        (span(6, 10), ["nerab2-lines-06-10", "nerab2-stele"],
         "The first image is the lower half of the inscribed field, the second the whole stele. Lines 6 to 10 are the five "
         "lower rows of the ten, all in the first image, above the heads of the two figures. Lines 6 to 9 run the whole "
         "width; line 10 is the short row at the bottom (three words in Cooke's text), standing clear of both edges."),
    ],
))

# ---- Eshmunazar ---------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="eshmunazar-sidon", order=7,
    title="Eshmunazar II, king of Sidon: the sarcophagus inscription (KAI 14)",
    lang="Phoenician", author=("eshmunazar-ii-king-of-sidon", "Eshmunazar II, king of Sidon", "5th century BCE", -5,
                               "King of Sidon, son of Tabnit and of Amashtart; he died young in the fourteenth year of his reign and was buried in an Egyptian sarcophagus inscribed with his epitaph."),
    date_approx="5th century BCE", century=-5,
    heb="cooke005_eshmunazar_hebrew.txt", eng="cooke005_eshmunazar_english.txt",
    ref="Eshmunazar sarcophagus (KAI 14; CIS i 3; Cooke no. 5)",
    editor="Cooke 1903", translator="G. A. Cooke (1903)",
    text_source=cooke_text_source(5, "pp. 30-31", "leaves n57-n58"), text_license=PD_COOKE,
    eng_source=cooke_text_source(5, "pp. 31-32", "leaves n58-n59"), eng_license=PD_COOKE,
    edition_url=COOKE,
    object="Paris, Musée du Louvre, AO 4806: sarcophagus of Eshmunazar II, king of Sidon (black stone, an Egyptian sarcophagus in the "
           "shape of a mummy; found 1855 in the burial ground south-east of Sidon); Phoenician inscription of 22 lines on the lid, below the collar",
    source="Musée du Louvre AO 4806, sarcophagus of Eshmunazar II (photographs on Wikimedia Commons, CC0 and CC BY 4.0) + "
           "G. A. Cooke's 1903 text and translation (public domain)",
    description="The 22-line Phoenician inscription on the sarcophagus of Eshmunazar II, king of Sidon: the dead king speaks, "
                "curses whoever opens his coffin, and records the temples he and his mother built and the gift of Dor and Joppa: "
                "Cooke's 1903 text and translation with photographs of the inscribed lid.",
    themes=["eshmunazar", "sidon", "phoenician-inscription", "sarcophagus", "ashtart", "eshmun", "curse", "epitaph", "dor", "joppa", "sharon"],
    intro=(
        "<p>The sarcophagus of <strong>Eshmunazar II</strong>, king of Sidon, was found in 1855 in the burial ground south-east "
        "of the city and has been in the Louvre since. It is an Egyptian mummy-shaped coffin of black stone. On the lid, below "
        "the broad collar, twenty-two lines of Phoenician are cut with great care: the longest Phoenician inscription known "
        "from the homeland.</p>"
        "<p>The king speaks in the fourteenth year of his reign. He has been carried off before his time, an orphan, the son "
        "of a widow, and lies in the coffin and the grave he made. He forbids every prince and every man to open his resting "
        "place, to look for treasure in it, or to carry the coffin away, and he calls on the holy gods to cut off anyone who "
        "does, root and fruit. Then he sets down what he and his mother Amashtart, priestess of Ashtart, did: they built the "
        "houses of the gods of Sidon, and the lord of kings gave them Dor and Joppa, the rich corn lands in the plain of "
        "Sharon, to belong to the Sidonians for ever. The warning is repeated at the end.</p>"
        "<p>Eshmunazar was the son of the Tabnit whose sarcophagus is in Istanbul. Cooke discusses the date at length; the "
        "king is now generally placed in the late sixth or the fifth century BCE.</p>"
        "<p>The text and the English are G. A. Cooke's (1903). Each line of the stone is one numbered line here.</p>"),
    notes=[NOTE_COOKE_TEXT,
           "In line 1 the stone writes the number of the year twice, in words and in figures; Cooke prints the figures as signs, and they "
           "are given here with the Phoenician number signs (one sign for ten and four strokes). The Latin line writes them 10+1+1+1 1.",
           NOTE_LATIN, NOTE_COOKE_ENG,
           "The lines of the stone often end in the middle of a word; text and English are left divided where the stone and Cooke divide them."],
    images=[
        ("eshmunazar-lid", "eshmunazar-lid", (0, 0, 1, 1), "Sarcophagus of Eshmunazar II, Louvre AO 4806: the head of the lid"),
        ("eshmunazar-inscription", "eshmunazar", (0.07, 0.0, 0.93, 0.93), "Eshmunazar inscription, all 22 lines"),
        # The rows of the lid run downhill to the right in the photograph, by a different amount in each part
        # (measured: 0 degrees at row 1, 3 at row 8, 4.7 at row 14, 2.5 at row 22). Each close view is turned by
        # the mean slope of its rows so that they lie level and no row is cut by the edge of the view.
        ("eshmunazar-lines-01-08", "eshmunazar", (0.1790, 0.1448, 0.8110, 0.4331), "Eshmunazar inscription, lines 1 to 8",
         (1.09, 0.4950, 0.2881)),
        ("eshmunazar-lines-09-14", "eshmunazar", (0.1790, 0.4007, 0.8110, 0.6139), "Eshmunazar inscription, lines 9 to 14",
         (3.71, 0.4950, 0.5073)),
        ("eshmunazar-lines-15-22", "eshmunazar", (0.1880, 0.5837, 0.8020, 0.8117), "Eshmunazar inscription, lines 15 to 22",
         (3.17, 0.4950, 0.7005)),
    ],
    mapping="Twenty-two rows of letters on the lid, counted on the photograph and checked against two features of Cooke's text: the "
            "number signs in line 1 and the count of rows above and below the one row with a blank space (row 13). Six sections on three "
            "close views (lines 1 to 8, 9 to 14, 15 to 22), each turned a few degrees so that its rows lie level.",
    sections=[],   # filled below
))

ESH_COMMON = ("The first image is a close view of the lid, cut from the photograph of the whole inscription (the second image) "
              "and turned a few degrees so that the rows lie level. The 22 lines are cut in even rows across the lid below the "
              "collar, reading right to left (counted on the photograph: 22 rows). ")
ENTRIES[-1]["sections"] = [
    (span(1, 4), ["eshmunazar-lines-01-08", "eshmunazar-inscription", "eshmunazar-lid"],
     ESH_COMMON + "This view holds rows 1 to 8 whole; the upper half of row 9 shows along its lower edge. Lines 1 to 4 are the "
     "four highest rows. Checked on the image: in row 1, a little to the right of the middle, a level stroke is followed "
     "on its left by three upright strokes close together and then one more, the figures 10, 3 and 1, where Cooke's line 1 "
     "prints the figures for 14 after the words for 'fourteenth year'. The third image is the head of the sarcophagus: "
     "row 1 of the inscription and the top of row 2 show at its lower edge, under the collar, with the same figures in row 1. "
     "Line numbers are Cooke's, who prints the text line for line with the stone."),
    (span(5, 8), ["eshmunazar-lines-01-08", "eshmunazar-inscription"],
     ESH_COMMON + "This view holds rows 1 to 8 whole; lines 5 to 8 are the fifth to the eighth row from the top. The eighth is "
     "the last whole row; what shows below it is the upper half of row 9. Checked on the image: row 8 ends at the left with "
     "the round letter ayin, the last letter of Cooke's line 8."),
    (span(9, 11), ["eshmunazar-lines-09-14", "eshmunazar-inscription"],
     ESH_COMMON + "This view holds rows 9 to 14 whole. Along its upper edge the lower part of row 8 shows, and the last "
     "letters of row 8, at the left end, are whole there; the lowest strip is the top of row 15. Lines 9 to 11 are the "
     "first three whole rows: the first of them is the first row that runs the full width of the view."),
    (span(12, 14), ["eshmunazar-lines-09-14", "eshmunazar-inscription"],
     ESH_COMMON + "This view holds rows 9 to 14 whole; lines 12 to 14 are its three lowest whole rows. Checked on the image: "
     "the middle one of these three, row 13 of the stone, has a stretch of blank stone a little to the left of its middle. "
     "Twelve rows stand above that row and nine below it, on the photograph as in Cooke's text."),
    (span(15, 18), ["eshmunazar-lines-15-22", "eshmunazar-inscription"],
     ESH_COMMON + "This view holds rows 15 to 22, the last eight, whole; the lower half of row 14 shows along its upper edge. "
     "Lines 15 to 18 are the four highest whole rows. The pale patch on the right is a chip in the stone at rows 16 and 17."),
    (span(19, 22), ["eshmunazar-lines-15-22", "eshmunazar-inscription"],
     ESH_COMMON + "This view holds rows 15 to 22 whole; lines 19 to 22 are the last four rows. Line 22 is the last row of the "
     "inscription, with plain stone below it; it begins further in from the right-hand edge than the rows above."),
]


# ---- Ahiram -------------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="ahiram-byblos", order=1,
    title="The sarcophagus of Ahiram, king of Byblos: the inscription on the lid (KAI 1)",
    lang="Phoenician", author=("ahiram-son-king-of-byblos", "The son of Ahiram, king of Byblos", "c. 1000 BCE", -10,
                               "King of Byblos who made the sarcophagus for his father Ahiram and had the warning cut on its lid."),
    date_approx="c. 1000 BCE", century=-10,
    heb="torrey_ahiram_hebrew.txt", eng="torrey_ahiram_english.txt", plain_english=True,
    ref="Ahiram sarcophagus (KAI 1; Torrey 1925)",
    editor="Torrey 1925", translator="C. C. Torrey (1925)",
    text_source=f"C. C. Torrey, 'The Ahiram Inscription of Byblos', Journal of the American Oriental Society 45 (1925) 269-279, "
                f"text on p. 270, copied from the page image ({TORREY25}, leaf n83) into data/sources/{KEY}/transcriptions/",
    text_license=PD_TORREY25,
    eng_source=f"C. C. Torrey, 'The Ahiram Inscription of Byblos', Journal of the American Oriental Society 45 (1925), "
               f"translation on pp. 270-271, copied from the page images ({TORREY25}, leaves n83-n84) into "
               f"data/sources/{KEY}/transcriptions/",
    eng_license=PD_TORREY25,
    edition_url=TORREY25,
    object="Beirut, National Museum: limestone sarcophagus of Ahiram, king of Byblos, found 1923 in tomb V of the royal burial "
           "ground of Byblos; Phoenician inscription in two lines, the second cut along the edge of the lid",
    source="National Museum of Beirut, sarcophagus of Ahiram (photographs on Wikimedia Commons, CC BY-SA 4.0 and public domain) + "
           "C. C. Torrey's 1925 text and translation (public domain)",
    description="The warning cut along the lid of the sarcophagus of Ahiram, king of Byblos (about 1000 BCE), among the oldest "
                "inscriptions in the Phoenician alphabet: Torrey's 1925 text and translation with photographs of the lid edge.",
    themes=["ahiram", "byblos", "gebal", "phoenician-inscription", "sarcophagus", "alphabet", "curse", "epitaph"],
    intro=(
        "<p>The stone coffin of <strong>Ahiram</strong>, king of Byblos (Gebal), was found in 1923 in a shaft tomb of the royal "
        "burial ground of Byblos and is in the National Museum of Beirut. It stands on four lions; on its sides the dead king "
        "sits on a throne flanked by winged sphinxes while a procession brings offerings, and women mourn at the ends. Its "
        "inscription is among the oldest connected texts in the Phoenician alphabet of twenty-two letters. It is generally "
        "dated about 1000 BCE; the first editors put it in the thirteenth century because vases of Ramesses II lay in the tomb.</p>"
        "<p>The inscription is in two lines on two different surfaces. The first, short line says that the king's son made "
        "the coffin for his father when he laid him to rest. The second runs the whole length of the lid along its edge: a "
        "warning to any king, governor or army commander who should come up against Byblos and uncover the coffin. His sceptre "
        "shall be broken, his throne overturned, and peace shall leave Byblos.</p>"
        "<p>Only the second line, the one on the lid, is given here, because the open photographs show that line and not the "
        "first. Text and English are C. C. Torrey's, printed in 1925, two years after the find. The words on the stone are "
        "separated by short upright strokes, which Torrey prints and which are kept here.</p>"),
    notes=["The original is given as C. C. Torrey prints it in Hebrew square letters (1925). The upright strokes are the word "
           "dividers of the stone as he prints them. Square brackets enclose a letter he supplies: in the fifth word he holds that "
           "the stonecutter left out a kaph.",
           NOTE_LATIN,
           "Torrey prints no line numbers. He says the inscription is 'in two lines, the first ending with the word בעלם, the "
           "second, on another surface of the sarcophagus, including all the remainder'; the number 2 here is that second line, "
           "and the English is the second paragraph of his translation, which renders it. He sets his whole translation in italic "
           "type; it is given here in upright type.",
           "The second word is printed מלד in Torrey's article, a printer's slip for מלך; his translation has 'king'. It is "
           "left as printed.",
           "Torrey's reading was made from the first photographs of squeezes. Later study reads the last two words differently "
           "(Torrey himself says the letter before the last 'might be either' of two letters), and reads the name of Ahiram's "
           "son in line 1 as Ittobaal where Torrey restores Pilles-Baal."],
    images=[
        ("ahiram-lid-1", "ahiram-a", (0.48, 0.37, 1.0, 0.57), "Ahiram sarcophagus, lid edge: the beginning of the line, at the corner"),
        ("ahiram-lid-2", "ahiram-a", (0.0, 0.37, 0.52, 0.57), "Ahiram sarcophagus, lid edge: second stretch of the line"),
        ("ahiram-lid-3", "ahiram-b", (0.48, 0.325, 1.0, 0.525), "Ahiram sarcophagus, lid edge: third stretch of the line"),
        ("ahiram-lid-4", "ahiram-b", (0.0, 0.325, 0.52, 0.525), "Ahiram sarcophagus, lid edge: the end of the line"),
        ("ahiram-sarcophagus", "ahiram-whole", (0, 0, 1, 1), "Sarcophagus of Ahiram, National Museum of Beirut"),
    ],
    mapping="One line of letters along the edge of the lid, followed from its beginning at the corner to the broken end on two "
            "overlapping photographs (four close views in reading order).",
    sections=[
        (["2"], ["ahiram-lid-1", "ahiram-lid-2", "ahiram-lid-3", "ahiram-lid-4", "ahiram-sarcophagus"],
         "PLACEHOLDER"),
    ],
))

# ---------------------------------------------------------------------------------------------
def sec_label(keys):
    return keys[0] if len(keys) == 1 else f"{keys[0]}-{keys[-1]}"


def build(e):
    heb = read_rows(e["heb"])
    eng = read_rows(e["eng"])
    files = {}
    for name, photo, box, caption, *turn in e["images"]:
        files[name] = (make_image(name, PHOTOS[photo][0], box, turn[0] if turn else None), photo, caption)
    used_photos = []
    for _, photo, _ in files.values():
        if photo not in used_photos:
            used_photos.append(photo)
    sections = []
    covered = []
    for keys, names, note in e["sections"]:
        for k in keys:
            if k not in heb or k not in eng:
                raise ValueError(f"{e['slug']}: line {k} missing in text or English")
        covered += keys
        lab = sec_label(keys)
        sections.append({
            "section": lab,
            "original_ref": f"{e['ref']}, line{'s' if len(keys) > 1 else ''} {lab}",
            "original_text": original_html(heb, keys),
            "text": english_html(eng, keys, plain=e.get("plain_english", False)),
            "scan_pages": [files[n][0] for n in names],
            "scan_note": note,
        })
    if len(covered) != len(set(covered)):
        raise ValueError(f"{e['slug']}: a line is in two sections")
    slug = PREFIX + e["slug"]
    src_parts = [f"{page_url(p)} ({PHOTOS[p][1]})" for p in used_photos]
    lic_parts = []
    for p in used_photos:
        t = f"{PHOTOS[p][2]} ({PHOTOS[p][1]})"
        if t not in lic_parts:
            lic_parts.append(t)
    entry = {
        "id": slug, "slug": slug,
        "title": e["title"],
        "language": f"{e['lang']} (Hebrew square letters and transliteration, {e['editor']}) / English ({e['editor']})",
        "source": e["source"],
        "description": e["description"],
        "introduction": e["intro"],
        "translator_notes": e["notes"],
        "translation": sections,
        "verification": {
            "scan_source": "Wikimedia Commons: " + "; ".join(src_parts),
            "scan_license": "; ".join(lic_parts) + ", as stated on Commons",
            "scan_manuscript": e["object"],
            "scan_mapping": e["mapping"] + " Line numbers are the edition's, which prints the text line for line with the stone.",
            "scan_mapping_urls": [page_url(p) for p in used_photos] + [e["edition_url"]],
            "scan_local_paths": [files[n][0] for n in files],
            "original_text_source": e["text_source"],
            "original_text_license": e["text_license"],
            "translation_source": e["eng_source"],
            "translation_license": e["eng_license"],
            "translator": e["translator"],
            "verified_date": TODAY,
        },
    }
    (PUB_DIR / f"{slug}.json").write_text(json.dumps(entry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    aid, aname, adates, acent, abio = e["author"]
    row = {
        "id": slug, "slug": slug, "order": 0, "title": e["title"], "author_id": aid,
        "language": e["lang"], "era": "Ancient Near East", "tradition": "canaanite", "category": "inscription",
        "date_approx": e["date_approx"], "century": e["century"],
        "source": e["source"], "description": e["description"],
        "themes": e["themes"] + ["verified"],
        "is_first_translation": False, "status": "published",
        "scans": {"pages": [{"file": files[n][0], "caption": files[n][2]} for n in files]},
    }
    author = {"id": aid, "name": aname, "dates": adates, "century": acent, "era": "Ancient Near East",
              "tradition": "canaanite", "language": e["lang"], "bio": abio}
    return row, author, len(sections), len(files), len(covered)


def main():
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    for old in SCAN_DIR.glob("*.jpg"):
        old.unlink()
    for old in PUB_DIR.glob(f"{PREFIX}*.json"):
        old.unlink()
    rows, authors = [], []
    total_s = total_i = 0
    for i, e in enumerate(sorted(ENTRIES, key=lambda x: x["order"]), 1):
        row, author, ns, ni, nl = build(e)
        row["order"] = i
        rows.append(row)
        authors.append(author)
        total_s += ns
        total_i += ni
        print(f"  {row['slug']}: {ns} sections, {nl} lines, {ni} images")
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX,
            "label": "Phoenician & Aramaic Inscriptions",
            "group": "Levant & Israel",
            "date_sort": -1000,
            "author_name": "Kings and priests of Byblos, Sidon, Sam'al and Nerab (c. 1000 to 300 BCE)",
            "source_url": COOKE,
            "critical_edition": "G. A. Cooke, A Text-Book of North-Semitic Inscriptions (1903); C. C. Torrey in the Journal of the "
                                "American Oriental Society 35 (1917) and 45 (1925)",
            "translator_name": "G. A. Cooke (1903); C. C. Torrey (1917, 1925)",
            "original_lang_label": "Phoenician and Old Aramaic · Hebrew square letters (as the editions print them) and transliteration",
            "original_lang_code": "phn",
            "edition_label": "",
            "search_terms": "phoenician aramaic inscriptions kai ahiram byblos kilamuwa kalamu bar-rakib bar-rekub zincirli samal "
                            "nerab neirab sin-zer-ibni si-gabbar agbar tabnit tabnith eshmunazar sidon sarcophagus carpentras stele "
                            "taba osiris cooke north-semitic torrey louvre istanbul beirut pergamon",
            "description": "Royal and funerary inscriptions of the Phoenician cities and the Aramaean kingdoms of Syria, from the "
                           "sarcophagus of Ahiram of Byblos to the gravestone of Taba in Egypt (about 1000 to 300 BCE). Each is shown "
                           "line for line: a photograph of the stone, the text in Hebrew square letters as G. A. Cooke (1903) or "
                           "C. C. Torrey (1917, 1925) prints it with a letter-for-letter transliteration, and their English.",
        },
        "texts": rows,
        "authors": authors,
    }
    COLL.write_text(json.dumps(coll, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(rows)} entries, {total_s} sections, {total_i} image files -> {COLL.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
