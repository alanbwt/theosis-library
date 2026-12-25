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


def english_html(eng, keys):
    out = []
    for i, k in enumerate(keys):
        joiner = "" if i == 0 else ("" if eng[keys[i - 1]].endswith("~") else "<br>")
        out.append(f"{joiner}<sup>{k}</sup>{eng_html(eng[k])}")
    return "".join(out)


def span(a, b):
    return [str(n) for n in range(a, b + 1)]


def make_image(name, src, box):
    """Crop a source photograph (box = fractions x0, y0, x1, y1), cap the long side, save as JPEG."""
    dest = SCAN_DIR / f"{name}.jpg"
    im = Image.open(SRC / "photos" / src).convert("RGB")
    w, h = im.size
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
         "small group of letters below that at the right, beside the fringe. Cooke's page sets them the same way, line 13 as "
         "two words and line 14 as a short line at the right."),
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
