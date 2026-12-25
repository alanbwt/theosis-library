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
                  inscriptions in Hebrew square letters, line for line with the stone
                  (Cooke and Torrey), and from two journals for the texts they lack (below):
                  - G. A. Cooke, A Text-Book of North-Semitic Inscriptions (Oxford: Clarendon
                    Press, 1903), archive.org item textbookofnorths00cook (leaf nNN = printed
                    page NN minus 27). Page scans: data/sources/<key>/cooke/pages/.
                  - C. C. Torrey, "The Zakar and Kalamu Inscriptions", Journal of the American
                    Oriental Society 35 (1915-17) 353-369 (archive.org jstor-592658), and "The
                    Ahiram Inscription of Byblos", JAOS 45 (1925) 269-279 (archive.org
                    sim_journal-of-the-american-oriental-society_1925-09_45_3). Page scans:
                    data/sources/<key>/torrey1917/ and torrey1925/.
                  - M. Lidzbarski, Ephemeris fuer semitische Epigraphik III (Giessen, part 4, 1912)
                    222-223, for Kilamuwa: Torrey translates that inscription but prints no text
                    (archive.org 32882013556066-ephemerisfursem). lidzbarski1915/.
                  - W. F. Albright, "The Phoenician Inscriptions of the Tenth Century B.C. from
                    Byblus", JAOS 67 (1947) 153-160, for Yehimilk and Shipitbaal (archive.org
                    sim_journal-of-the-american-oriental-society_july-september-1947_67_3_0).
                    albright1947/. The Online Books Page renewal list says of the JAOS "no issue
                    renewals found in CCE or CPRS; no contribution renewals found" (read 2026-12-24).
                  Each transcription is a file data/sources/<key>/transcriptions/*_hebrew.txt
                  (header = citation, page image, conventions and every judgement call; then
                  number|text). Letters were read on enlarged slices of the page image, compared
                  letter by letter with a tesseract reading of the same block, and every
                  difference and every editor's point was settled at 3x to 4x enlargement.
                  Square brackets (restorations), dots (lost letters, in the printed number) and
                  the point over a doubtful letter (written U+0307) are the edition's own.
                  The Latin line is made by this script from the square-script line with the
                  table HEB2LAT; it adds no reading.
2. ENGLISH        The same editions' translations (Cooke 1903; Torrey 1917 and 1925; Albright
                  1947), all in the public domain. Copied from the same page
                  scans into transcriptions/*_english.txt, starting from the archive.org OCR and
                  corrected word by word against the page; divided at the superscript line
                  numbers the editions print.
3. PHOTOGRAPHS    Wikimedia Commons originals (file names, photographers and licences are in
                  PHOTOS below and in data/sources/<key>/photos/commons_metadata.json), cropped
                  by this script to the inscribed lines of each section. Some are photographic
                  plates of old publications: Luschan 1911 for Bar-Rakib, a halftone plate for
                  Yehimilk, and heliogravures of the Corpus Inscriptionum Semiticarum for
                  Carpentras (Commons), Yehawmilk and Tema (taken from the archive.org page images
                  corpusinscriptio11acad n15-n16 and corpusinscriptio21acad_0 n27-n28, turned
                  upright). The rest are museum photographs of the stones.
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
ALBRIGHT = "https://archive.org/details/sim_journal-of-the-american-oriental-society_july-september-1947_67_3_0"
LIDZ = "https://archive.org/details/32882013556066-ephemerisfursem"
CIS1 = "https://archive.org/details/corpusinscriptio11acad"
CIS2 = "https://archive.org/details/corpusinscriptio21acad_0"
COOKE_CITE = "G. A. Cooke, A Text-Book of North-Semitic Inscriptions (Oxford: Clarendon Press, 1903)"
PD_COOKE = "public domain (published 1903; G. A. Cooke died 1939)"
PD_TORREY17 = "public domain (published 1917 in the United States)"
PD_LIDZ = "public domain (published 1912; Mark Lidzbarski died 1928)"
PD_ALBRIGHT = ("public domain in the United States (published 1947; the Online Books Page renewal list records no issue renewals and no "
               "contribution renewals for the Journal of the American Oriental Society; checked 2026-12-24)")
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
KEEP = set(" .[]()?|-:,;·<>⸢⸣") | {"\u0307"}
LACUNA = re.compile(r"\.(?: \.)*|-(?: -)+")


def romanize(heb):
    out = []
    prev_numeral = False
    # Torrey's type prints the small point of sin and shin on some letters; sin is written ś, everything else š.
    heb = heb.replace("ש\u05c2", "ś").replace("ש\u05c1", "š")
    for ch in heb:
        if ch in NUMERALS:
            out.append(("+" if prev_numeral else "") + NUMERALS[ch])
            prev_numeral = True
            continue
        prev_numeral = False
        if ch in HEB2LAT:
            out.append(HEB2LAT[ch])
        elif ch in KEEP or ch in "śš":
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
    "ahiram-end": ("Byblos_Sarcophagus_of_Ahiram_End_view_LOC_matpc.03493.jpg",
                   "Matson Collection, Library of Congress matpc.03493, 1936", "public domain"),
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
    "yehimilk": ("Yehimilk_of_Byblos_Inscription.jpg",
                 "photographic plate of the stone, credited on Commons to jstor.org/stable/44102431; uploaded by Onceinawhile", "CC BY-SA 4.0"),
    "shipitbaal": ("Inscription_lapidaire_de_Shipitbaal.jpg", "Faqscl, 2018", "CC BY-SA 4.0"),
    "zakkur": ("Zakkur_Stele_0157.jpg", "Rama, 2007", "CC BY-SA 2.0 FR"),
    "zakkur-whole": ("St_le_de_Zakkur_-_Mus_e_du_Louvre_Antiquit_s_orientales_AO_8185.jpg", "Shonagon, 2025", "CC0 1.0"),
    "bar-rakib-colour": ("Istanbul_Ancient_Orient_Museum_Neo-Hittite_King_Barecub_with_an_inscription_in_2014_8520.jpg", "Dosseman, 2014", "CC BY-SA 4.0"),
    "yehawmilk-whole": ("Stele_Yehawmilk_AO_22368.jpg", "Zunkir, 2020", "CC BY-SA 4.0"),
    "yehawmilk-a": ("cis1_plate1_upper.jpg", "heliogravure plate I of the Corpus Inscriptionum Semiticarum, Pars I, tabulae (Paris 1881), upper half",
                    "public domain", CIS1),
    "yehawmilk-b": ("cis1_plate1_lower.jpg", "heliogravure plate I of the Corpus Inscriptionum Semiticarum, Pars I, tabulae (Paris 1881), lower half",
                    "public domain", CIS1),
    "tema-whole": ("St_le_de_Teima_-_Mus_e_du_Louvre_Antiquit_s_orientales_AO_1505.jpg", "Shonagon, 2023", "CC0 1.0"),
    "tema-a": ("cis2_plate9_upper.jpg", "heliogravure plate IX of the Corpus Inscriptionum Semiticarum, Pars II, tabulae (Paris 1889), upper half",
               "public domain", CIS2),
    "tema-b": ("cis2_plate9_lower.jpg", "heliogravure plate IX of the Corpus Inscriptionum Semiticarum, Pars II, tabulae (Paris 1889), lower half",
               "public domain", CIS2),
}
_META = json.loads((SRC / "photos" / "commons_metadata.json").read_text(encoding="utf-8"))


def page_url(photo):
    if len(PHOTOS[photo]) > 3:      # not from Commons: the address of the scanned volume
        return PHOTOS[photo][3]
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
    slug="tabnit-sidon", order=90,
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
         "(twelve letters in Cooke's text against 33 to 37 in the three rows above it). Checked on the image: eight rows in all, "
         "the last one short."),
    ],
))

# ---- Bar-Rakib ----------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="bar-rakib-samal", order=60,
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
        "<p>The slab was found in the German excavations at Zincirli and is in Istanbul. The close views shown here are cut "
        "from the plate in the excavators' own publication of 1911; a modern photograph of the slab is given beside them.</p>"
        "<p>The text and the English are G. A. Cooke's (1903), who calls the king Bar-rekub. The stone separates its words with "
        "dots, and Cooke prints them; they are kept here.</p>"),
    notes=[NOTE_COOKE_TEXT, "The raised dots between the words are the word dividers of the stone, as Cooke prints them.",
           NOTE_LATIN, NOTE_COOKE_ENG,
           "Words that run over the end of a line on the stone are left divided, as Cooke prints them, in the text and in the English "
           "(for example 'Sam' at the end of line 2 and the rest of the name at the start of line 3)."],
    images=[
        ("bar-rakib-plate", "bar-rakib", (0, 0, 1, 1), "Orthostat of Bar-Rakib with the building inscription (plate of 1911)"),
        ("bar-rakib-orthostat", "bar-rakib-colour", (0, 0.03, 1, 0.94), "The same orthostat in the museum, Istanbul (photograph of 2014)"),
        ("bar-rakib-lines-01-11", "bar-rakib", (0.516, 0.3194, 0.858, 0.589), "Bar-Rakib inscription, lines 1 to 11"),
        ("bar-rakib-lines-12-20", "bar-rakib", (0.516, 0.5858, 0.858, 0.8118), "Bar-Rakib inscription, lines 12 to 20"),
    ],
    mapping="Twenty rows of raised letters between ruled lines in the field before the king, counted on the plate; the first two "
            "rows are short, as lines 1 and 2 are in Cooke's text. Four sections on two close views (lines 1 to 11 and 12 to 20).",
    sections=[
        (span(1, 5), ["bar-rakib-lines-01-11", "bar-rakib-plate", "bar-rakib-orthostat"],
         "Photographic plate of the 1911 excavation report (caption: 'Orthostat mit einer Bauinschrift des Königs Barrekub'). "
         "The king stands on the left; the inscription fills the field before him, twenty rows of raised letters between ruled "
         "lines (counted on the plate), reading right to left. The first image is cut down to rows 1 to 11, the second is the "
         "whole plate. Lines 1 to 5 are the five highest rows. Rows 1 and 2 are short: they stop before the king's raised "
         "hand, which takes up the upper left of the field (the third image, a modern colour photograph of the same slab, shows "
         "the same twenty rows); from row 3 on the rows run the whole width. This agrees with "
         "Cooke's text, where lines 1 and 2 have 8 and 11 letters and the rest 13 to 19. Line numbers are Cooke's, who "
         "prints the text line for line with the stone."),
        (span(6, 11), ["bar-rakib-lines-01-11", "bar-rakib-plate", "bar-rakib-orthostat"],
         "Same plate, same close view (rows 1 to 11). Lines 6 to 11 are the sixth to the eleventh row counted from the top, "
         "which is the lower six rows of this view; the eleventh row is the last complete row at its foot. Each row begins at "
         "the right-hand ruled edge."),
        (span(12, 15), ["bar-rakib-lines-12-20", "bar-rakib-plate", "bar-rakib-orthostat"],
         "Same plate; the close view is cut down to rows 12 to 20, the lower nine rows of the inscription (counted on the "
         "image: nine rows between ruled lines; the view begins just below row 11, the last row of the first close view). "
         "Lines 12 to 15 are the four highest rows of this view."),
        (span(16, 20), ["bar-rakib-lines-12-20", "bar-rakib-plate", "bar-rakib-orthostat"],
         "Same plate, same close view (rows 12 to 20). Lines 16 to 20 are the five lowest rows; line 20 is the last row of the "
         "inscription, above the plain foot of the slab."),
    ],
))

# ---- Nerab 1 ------------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="nerab-sin-zer-ibni", order=70,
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
         "(counted on the image: two rows at the top, then six short rows behind the head; their first halves, in front "
         "of the face and above the raised hands, are fainter). The script reads right to left. Line numbers are Cooke's, "
         "who prints lines 3 to 8 in two columns in the same way."),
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
    slug="carpentras-stele", order=130,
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
    slug="nerab-si-gabbar", order=80,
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
         "width; line 10 is the short row at the bottom: it begins at the right like the others and stops well short of the "
         "left-hand edge (15 letters in Cooke's text against 21 to 24 in lines 6 to 9)."),
    ],
))

# ---- Eshmunazar ---------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="eshmunazar-sidon", order=100,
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
     "first three whole rows: the first of them is the first row that runs the full width of the view. Checked on the "
     "image: that row ends at the left with qoph (a circle on a stem), the last letter of Cooke's line 9, and the row "
     "above it ends with the round ayin that closes line 8."),
    (span(12, 14), ["eshmunazar-lines-09-14", "eshmunazar-inscription"],
     ESH_COMMON + "This view holds rows 9 to 14 whole; lines 12 to 14 are its three lowest whole rows. Checked on the image: "
     "the middle one of these three, row 13 of the stone, has a stretch of blank stone a little to the left of its middle. "
     "Twelve rows stand above that row and nine below it, on the photograph as in Cooke's text."),
    (span(15, 18), ["eshmunazar-lines-15-22", "eshmunazar-inscription"],
     ESH_COMMON + "This view holds rows 15 to 22, the last eight, whole; the lower half of row 14 shows along its upper edge. "
     "Lines 15 to 18 are the four highest whole rows. The pale patch on the right is a chip in the stone at rows 16 and 17: "
     "there Cooke restores the letters he prints in square brackets, and in line 17 leaves one letter open; his English "
     "('the house of ʿAshtart', 'for Eshmun, in the holy field (?)') renders the restored words without brackets."),
    (span(19, 22), ["eshmunazar-lines-15-22", "eshmunazar-inscription"],
     ESH_COMMON + "This view holds rows 15 to 22 whole; lines 19 to 22 are the last four rows. Line 22 is the last row of the "
     "inscription, with plain stone below it; it is shorter than the rows above and stops well short of the left-hand "
     "edge (42 letters in Cooke's text against 49 to 55 in lines 17 to 21)."),
]


# ---- Ahiram -------------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="ahiram-byblos", order=10,
    title="The sarcophagus of Ahiram, king of Byblos: the inscription (KAI 1)",
    lang="Phoenician", author=("ahiram-son-king-of-byblos", "The son of Ahiram, king of Byblos", "c. 1000 BCE", -10,
                               "King of Byblos who made the sarcophagus for his father Ahiram and had the warning cut on its lid."),
    date_approx="c. 1000 BCE", century=-10,
    heb="torrey_ahiram_hebrew.txt", eng="torrey_ahiram_english.txt", plain_english=True,
    split={"2": ("ארן | זן |", "(it is said):")},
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
           "ground of Byblos; Phoenician inscription in two lines, the first on the rim of the coffin at one end, the second along the edge of the lid",
    source="National Museum of Beirut, sarcophagus of Ahiram (photographs on Wikimedia Commons, CC BY-SA 4.0 and public domain) + "
           "C. C. Torrey's 1925 text and translation (public domain)",
    description="The sarcophagus of Ahiram, king of Byblos (about 1000 BCE), with one of the oldest inscriptions in the Phoenician "
                "alphabet: his son's dedication and the warning on the lid. Torrey's 1925 text and translation with photographs of both lines.",
    themes=["ahiram", "byblos", "gebal", "phoenician-inscription", "sarcophagus", "alphabet", "curse", "epitaph"],
    intro=(
        "<p>The stone coffin of <strong>Ahiram</strong>, king of Byblos (Gebal), was found in 1923 in a shaft tomb of the royal "
        "burial ground of Byblos and is in the National Museum of Beirut. It stands on four lions; on its sides the dead king "
        "sits on a throne flanked by winged sphinxes while a procession brings offerings, and women mourn at the ends. Its "
        "inscription is among the oldest connected texts in the Phoenician alphabet of twenty-two letters. It is generally "
        "dated about 1000 BCE; the first editors put it in the thirteenth century because vases of Ramesses II lay in the tomb.</p>"
        "<p>The inscription is in two lines on two different surfaces. The first, short line, on the rim of the "
        "coffin at one end, just under the lid, says that the king's son made the coffin for his father when he laid him to rest. The second runs the whole length of the lid along its edge: a "
        "warning to any king, governor or military commander who uncovers the coffin. The sceptre of his rule shall be "
        "broken, the throne of his dominion overturned, and peace shall flee from Byblos, if he destroys or defaces the "
        "inscription.</p>"
        "<p>The first line is shown on a photograph of 1936 from the Matson Collection in the Library of Congress, the second on "
        "photographs taken in the museum in 2019. Text and English are C. C. Torrey's, printed in 1925, two years after the find. The words on the stone are "
        "separated by short upright strokes, which Torrey prints and which are kept here.</p>"),
    notes=["The original is given as C. C. Torrey prints it in Hebrew square letters (1925). The upright strokes are the word "
           "dividers of the stone as he prints them. Square brackets enclose letters he supplies: in line 1 the damaged beginning "
           "of the son's name, and in the fifth word of line 2 a kaph that he holds the stonecutter left out.",
           NOTE_LATIN,
           "Torrey prints no line numbers. He says the inscription is 'in two lines, the first ending with the word בעלם, the "
           "second, on another surface of the sarcophagus, including all the remainder'; the numbers 1 and 2 here are those lines, "
           "and the English is the first and the second paragraph of his translation. He sets his whole translation in italic "
           "type; it is given here in upright type.",
           "Line 2 is divided here into two parts, 2a and 2b, at the colon of Torrey's translation (after the twelfth word), so "
           "that each part can be followed on its own photographs. The division is made for this page; it is not on the stone "
           "and not in Torrey.",
           "The second word of line 2 is printed מלד in Torrey's article, a printer's slip for מלך; his translation has 'king'. It is "
           "left as printed.",
           "Torrey's reading was made from the first photographs of squeezes. Later study reads the last two words differently "
           "(Torrey himself says the letter before the last 'might be either' of two letters), and reads the name of Ahiram's "
           "son in line 1 as Ittobaal where Torrey restores Pilles-Baal."],
    images=[
        ("ahiram-rim-1", "ahiram-end", (0.256, 0.441, 0.407, 0.563), "Ahiram sarcophagus, rim of the coffin: the right-hand half of line 1, where it begins"),
        ("ahiram-rim-2", "ahiram-end", (0.137, 0.441, 0.274, 0.563), "Ahiram sarcophagus, rim of the coffin: the left-hand half of line 1, to its end"),
        ("ahiram-end", "ahiram-end", (0.02, 0.05, 0.48, 0.96), "Sarcophagus of Ahiram, end view, 1936 (left half of a stereo photograph)"),
        ("ahiram-lid-1", "ahiram-a", (0.48, 0.37, 1.0, 0.57), "Ahiram sarcophagus, lid edge: the beginning of the line, at the corner"),
        ("ahiram-lid-2", "ahiram-a", (0.0, 0.37, 0.52, 0.57), "Ahiram sarcophagus, lid edge: second stretch of the line"),
        ("ahiram-lid-3", "ahiram-b", (0.48, 0.325, 1.0, 0.525), "Ahiram sarcophagus, lid edge: third stretch of the line"),
        ("ahiram-lid-4", "ahiram-b", (0.0, 0.325, 0.52, 0.525), "Ahiram sarcophagus, lid edge: the end of the line"),
        ("ahiram-sarcophagus", "ahiram-whole", (0, 0, 1, 1), "Sarcophagus of Ahiram, National Museum of Beirut"),
    ],
    mapping="Line 1: one row of letters on the rim at the end of the coffin, read across two close views. Line 2: one line of letters along the edge of the lid, followed from its beginning at the corner to the broken end on two "
            "overlapping photographs (four close views in reading order). Line 2 has two sections: the first twelve words on views 1 and 2, "
            "the rest on views 2 to 4; landmarks checked on the images are the first ayin, the two teths and the samekh.",
    sections=[
        (["1"], ["ahiram-rim-1", "ahiram-rim-2", "ahiram-end"],
         "The line is cut on the rim of the coffin at one end, just under the lid and above a band of lotus buds, and reads right to left. "
         "The first two images are close views of the right-hand and the left-hand half, overlapping in the middle; the third is the end of the coffin. Checked on "
         "the image: after a blank stretch at the right corner come aleph, resh, nun ('sarcophagus'), then a stretch with pe, ayin, lamed "
         "('made'); a worn patch follows, where Torrey restores the beginning of the son's name in square brackets, and then beth, ayin, lamed, the end "
         "of that name. In the second view the name of Byblos (gimel, beth, lamed) follows 'king', and the line ends near the left corner with beth, ayin, lamed, mem "
         "and a stroke, as in Torrey's text; the rim is chipped above the last word. Torrey prints no line numbers; 1 is his 'first' line."),
        (["2a"], ["ahiram-lid-1", "ahiram-lid-2", "ahiram-sarcophagus"],
         "The line is cut along the edge of the lid and reads right to left. Its first part (as far as the colon in "
         "Torrey's English) is on two close views in reading order, cut from one photograph of the lid edge; the third "
         "image is the whole sarcophagus, where the line shows as a band of small letters along the lid, above the long "
         "side. View 1 begins at the corner of the lid: the line starts there after a short stretch of blank edge, and the "
         "view holds its opening words as far as the eighth (the first round letter of the line, the ayin of the eighth "
         "word, stands near the left edge). View 2 carries on from the ninth word; this part ends with the twelfth word, "
         "the two letters zayin and nun, a little to the right of the middle of view 2. The short upright strokes between "
         "the words can be seen in both views. Torrey prints no line numbers; 2 is his 'second line', and a and b mark the "
         "two parts into which it is divided here."),
        (["2b"], ["ahiram-lid-2", "ahiram-lid-3", "ahiram-lid-4"],
         "The second part of the line on the lid edge, in three close views in reading order, cut from two overlapping "
         "photographs. It begins a little to the right of the middle of the first image, after the stroke that follows the "
         "two-letter word zayin, nun, and runs on to the left. Checked on the image: the letter teth, a circle with a "
         "cross in it, stands twice in the left half of that view, a few letters apart, and Torrey's text has teth twice, "
         "in the second and third words of this part. The second image overlaps the first (the three-barred samekh with "
         "aleph beside it, the fifth word of this part, is in both) and runs on to the eleventh word; the one round ayin "
         "of this stretch, in a word of two letters, stands near its left end. The third image is the end of the lid, "
         "where the stone is broken and worn; the last words of the line stand on its right-hand half and are the hardest "
         "to make out."),
    ],
))

# ---- Yehimilk and Shipitbaal (Albright 1947) ------------------------------------------------------
def albright_source(no, pages, leaves):
    return (f"W. F. Albright, 'The Phoenician Inscriptions of the Tenth Century B.C. from Byblus', Journal of the American Oriental "
            f"Society 67 (1947) 153-160, no. {no}, {pages}, copied from the page images ({ALBRIGHT}, {leaves}) into "
            f"data/sources/{KEY}/transcriptions/")


NOTE_ALBRIGHT = ("The original is given as W. F. Albright prints it in Hebrew square letters (1947), line for line with the stone. The dots "
                 "between the words are the word dividers of the stone; he prints them as small diamonds.")
NOTE_ALBRIGHT_ENG = "The English is Albright's of 1947, divided at the line numbers he prints inside his translation."

ENTRIES.append(dict(
    slug="yehimilk-byblos", order=20,
    title="Yehimilk, king of Byblos: the building inscription (KAI 4)",
    lang="Phoenician", author=("yehimilk-king-of-byblos", "Yehimilk, king of Byblos", "mid-10th century BCE", -10,
                               "King of Byblos who recorded his building and repair of temples; Elibaal and Shipitbaal were his descendants."),
    date_approx="mid-10th century BCE", century=-10,
    heb="albright_yehimilk_hebrew.txt", eng="albright_yehimilk_english.txt",
    ref="Yehimilk inscription (KAI 4; Albright 1947, no. II)",
    editor="Albright 1947", translator="W. F. Albright (1947)",
    text_source=albright_source("II", "p. 156", "leaf n5"), text_license=PD_ALBRIGHT,
    eng_source=albright_source("II", "p. 157", "leaf n6"), eng_license=PD_ALBRIGHT,
    edition_url=ALBRIGHT,
    object="Limestone block with a Phoenician building inscription of seven lines, set up by Yehimilk, king of Byblos; found at Byblos, "
           "middle of the tenth century BCE",
    source="Building inscription of Yehimilk from Byblos (photographic plate, on Wikimedia Commons) + W. F. Albright's 1947 text and "
           "translation (public domain)",
    description="Seven lines of tenth-century Phoenician in which Yehimilk, king of Byblos, says that he restored the ruined temples and asks the "
                "gods of Byblos for long life: Albright's 1947 text and translation with a photograph of the stone.",
    themes=["yehimilk", "byblos", "gebal", "phoenician-inscription", "building-inscription", "baal-shamem", "temple"],
    intro=(
        "<p><strong>Yehimilk</strong> was king of Byblos (Gebal) about the middle of the tenth century BCE, a few generations at most "
        "after Ahiram. His inscription is seven lines on a block of stone, cut between ruled lines in the early Phoenician alphabet. "
        "He built a temple and restored the ruins of the others; may Baal-shamem, 'the Lord of Heaven', the Lady of Byblos and the "
        "assembly of the holy gods of Byblos make his days and his years long, as a rightful king and a true one.</p>"
        "<p>The whole inscription is on one photograph. The text and the English are W. F. Albright's (1947).</p>"),
    notes=[NOTE_ALBRIGHT,
           "Half brackets enclose letters that Albright reads although they are damaged. The angle brackets in line 3 enclose a letter that is not on the "
           "stone: he holds that the stonecutter left out the last letter of 'Baalath', the Lady of Byblos (others read 'the Baal of Byblos').",
           "In line 6 the name of Byblos is printed גכל in Albright's article, a printer's slip for גבל; his translation has 'Byblus'. It is left as printed.",
           NOTE_LATIN, NOTE_ALBRIGHT_ENG,
           "The English runs over the line ends in a few places: 'Gebal', put with line 3, is the first word of line 4 on the stone, 'holy', put with "
           "line 4, the first word of line 5, and 'true', put with line 6, the first word of line 7."],
    images=[("yehimilk", "yehimilk", (0, 0, 1, 1), "Building inscription of Yehimilk, king of Byblos, lines 1 to 7")],
    mapping="Seven rows of letters between ruled lines, counted on the photograph; one image for the whole inscription, two sections.",
    sections=[
        (span(1, 4), ["yehimilk"],
         "The photograph shows the whole face of the stone: seven rows of letters between ruled lines (counted on the image), reading right to "
         "left. Lines 1 to 4 are the four highest rows. Checked on the image: line 1 begins at the right with beth and taw and ends at the left "
         "with gimel, beth, lamed (the name of Byblos); line 2 ends with mem; line 3 ends with the round ayin and lamed, with no taw after it; line 4 "
         "begins and ends with gimel, beth, lamed. The first letter of line 2 is damaged."),
        (span(5, 7), ["yehimilk"],
         "Same photograph. Lines 5 to 7 are the three lowest rows. Checked on the image: line 5 begins with the round qoph, line 6 with the round "
         "ayin and lamed, and in line 6 the name of Byblos follows with a closed beth. The end of line 7 is at the broken lower left corner: the "
         "letters that Albright puts in half brackets stand there and are hard to make out."),
    ],
))

ENTRIES.append(dict(
    slug="shipitbaal-byblos", order=30,
    title="Shipitbaal, king of Byblos: the wall inscription (KAI 7)",
    lang="Phoenician", author=("shipitbaal-king-of-byblos", "Shipitbaal, king of Byblos", "late 10th century BCE", -10,
                               "King of Byblos, son of Elibaal; his inscription records a wall he built for the Lady of Byblos."),
    date_approx="end of the 10th century BCE", century=-10,
    heb="albright_shipitbaal_hebrew.txt", eng="albright_shipitbaal_english.txt",
    ref="Shipitbaal inscription (KAI 7; Albright 1947, no. V)",
    editor="Albright 1947", translator="W. F. Albright (1947)",
    text_source=albright_source("V", "p. 158", "leaf n7"), text_license=PD_ALBRIGHT,
    eng_source=albright_source("V", "p. 158", "leaf n7"), eng_license=PD_ALBRIGHT,
    edition_url=ALBRIGHT,
    object="Beirut, National Museum: block of shelly limestone, 48 x 69 x 26 cm, with a Phoenician building inscription of five lines of Shipitbaal, "
           "king of Byblos; from Byblos, end of the tenth century BCE (Albright; the exhibition label says ninth century)",
    source="National Museum of Beirut, inscription of Shipitbaal (photograph on Wikimedia Commons, CC BY-SA 4.0) + W. F. Albright's 1947 text and "
           "translation (public domain)",
    description="Five lines on a stone block from Byblos: Shipitbaal, son of Elibaal, son of Yehimilk, built a wall for the Lady of Byblos and asks "
                "her for long life. Albright's 1947 text and translation with a photograph of the stone.",
    themes=["shipitbaal", "byblos", "gebal", "phoenician-inscription", "building-inscription", "baalat-gebal"],
    intro=(
        "<p><strong>Shipitbaal</strong> gives three generations of the kings of Byblos in one sentence: himself, his father Elibaal and "
        "Yehimilk, whose own building inscription is also in this collection. He built a wall for the Lady of Byblos, the city's goddess, and "
        "asks her to prolong his days and his years over the city.</p>"
        "<p>The block is in the National Museum of Beirut. The photograph was taken through the glass of an exhibition case in Paris in 2018, and "
        "reflections cross the middle of the inscription. W. F. Albright, whose text and English of 1947 are given here, dates it to the end "
        "of the tenth century BCE.</p>"),
    notes=[NOTE_ALBRIGHT, NOTE_LATIN, NOTE_ALBRIGHT_ENG,
           "'Built', which the English puts with line 3, is the second word of line 1 on the stone."],
    images=[
        ("shipitbaal-inscription", "shipitbaal", (0.20, 0.25, 0.79, 0.62), "Shipitbaal inscription, lines 1 to 5"),
        ("shipitbaal-block", "shipitbaal", (0.08, 0.02, 0.94, 0.98), "The inscribed block of Shipitbaal, National Museum of Beirut"),
    ],
    mapping="Five rows of letters in the upper half of the block, counted on the photograph; one section.",
    sections=[
        (span(1, 5), ["shipitbaal-inscription", "shipitbaal-block"],
         "The first image is cut to the inscription, the second shows the block. Five rows of letters (counted on the image) run across the upper "
         "half of the face, reading right to left and slanting down to the right. Checked on the image: line 1 begins with the round qoph and "
         "resh; line 2 begins with gimel, beth, lamed and line 4 with gimel, beth, lamed, aleph, dalet; line 5 begins with yod, mem, taw. The case "
         "glass reflects light over the middle and left of lines 4 and 5, where the letters are the hardest to follow."),
    ],
))

# ---- Kilamuwa -----------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="kilamuwa-samal", order=40,
    title="Kilamuwa, king of Sam'al: the palace inscription (KAI 24)",
    lang="Phoenician", author=("kilamuwa-king-of-samal", "Kilamuwa, king of Sam'al", "c. 825 BCE", -9,
                               "King of Sam'al (Zincirli), son of Hayya, who set up a Phoenician inscription at the entrance of his palace."),
    date_approx="c. 825 BCE", century=-9,
    heb="lidzbarski_kilamuwa_hebrew.txt", eng="torrey_kalamu_english.txt",
    ref="Kilamuwa inscription (KAI 24; Lidzbarski 1912)",
    editor="Lidzbarski 1912", eng_editor="Torrey 1917", translator="C. C. Torrey (1917)",
    text_source=f"M. Lidzbarski, 'Eine phönizische Inschrift aus Zendschirli', Ephemeris für semitische Epigraphik III (Giessen: Töpelmann, part 4, "
                f"1912) 218-238, text on pp. 222-223, copied from the page images ({LIDZ}) into data/sources/{KEY}/transcriptions/",
    text_license=PD_LIDZ,
    eng_source=f"C. C. Torrey, 'The Zakar and Kalamu Inscriptions', Journal of the American Oriental Society 35 (1915-17) 353-369, translation on "
               f"pp. 364-365, copied from the page images ({TORREY17}) into data/sources/{KEY}/transcriptions/",
    eng_license=PD_TORREY17,
    edition_url=LIDZ,
    object="Berlin, Vorderasiatisches Museum (Pergamon Museum), S 6579: orthostat of King Kilamuwa with a Phoenician inscription of sixteen lines in "
           "raised letters; from the palace at Zincirli (ancient Sam'al), about 825 BCE",
    source="Berlin, Vorderasiatisches Museum, orthostat of Kilamuwa from Zincirli (photograph on Wikimedia Commons, CC BY-SA 4.0) + M. Lidzbarski's "
           "1912 text and C. C. Torrey's 1917 translation (both public domain)",
    description="Sixteen lines of Phoenician in raised letters: Kilamuwa, king of Sam'al, tells how his forefathers accomplished nothing and he "
                "became father, mother and brother to his people. Lidzbarski's 1912 text, Torrey's 1917 translation and a photograph of the slab.",
    themes=["kilamuwa", "kalamu", "samal", "zincirli", "phoenician-inscription", "palace-inscription", "assyria", "curse"],
    intro=(
        "<p><strong>Kilamuwa</strong>, son of Hayya, was king of Sam'al (the mound of Zincirli in southern Turkey) about 825 BCE, a "
        "century before Bar-Rakib. The slab stood in his palace. The king is carved at the upper left, pointing to the emblems of his gods; "
        "round him run sixteen lines of raised letters between ruled lines. His people spoke Aramaic and the language of Sam'al, but the "
        "inscription is in Phoenician.</p>"
        "<p>The first half tells of the kings before him, who 'accomplished nothing', and of the danger from mightier neighbours, against whom "
        "he hired the king of Assyria. After a double ruled band the second half tells what he was to his own people: to one a father, to another a mother, to "
        "another a brother; the man who had never seen a sheep he made owner of a flock. It ends with a curse, by the gods of his house, on "
        "whoever destroys the inscription.</p>"
        "<p>C. C. Torrey, whose English of 1917 is given here, calls the king Kalamu and prints no Phoenician text; the text is Mark "
        "Lidzbarski's of 1912, line for line with the stone. Torrey says that his rendering 'very closely resembles' Lidzbarski's own; the two "
        "places where the English rests on a different reading are listed in the notes.</p>"),
    notes=["The original is given as M. Lidzbarski prints it in Hebrew square letters (1912). The dots between the words are the word dividers, "
           "set only where the drawing he worked from shows them. Square brackets enclose letters he restores, a short dash stands for one lost letter, and a dot "
           "over a letter marks a letter he reads with doubt.",
           NOTE_LATIN,
           "The English is Torrey's of 1917, divided at the small line numbers he prints inside it. Words in round brackets are his additions.",
           "Places where Torrey reads or takes the text differently from Lidzbarski: in line 4 he takes the word after 'son of', broken in Lidzbarski's text, as "
           "'integrity' ('man of integrity'; Lidzbarski expected a name there); in line 6 he reads one verb with the restored letter he, 'humbled them', where "
           "Lidzbarski divides 'hand' from 'to f[igh]t'.",
           "The <em>Muškabīm</em> and <em>Baʿrīrīm</em> are, in Torrey's view, the two classes of the king's people, the one long put down, the other with the upper hand."],
    images=[
        ("kilamuwa-orthostat", "kilamuwa", (0, 0.13, 1, 0.92), "Orthostat of Kilamuwa, king of Sam'al, Berlin"),
        ("kilamuwa-lines-01-08", "kilamuwa", (0.20, 0.17, 0.96, 0.41), "Kilamuwa inscription, lines 1 to 8"),
        ("kilamuwa-lines-09-16", "kilamuwa", (0.0, 0.40, 0.98, 0.635), "Kilamuwa inscription, lines 9 to 16"),
    ],
    mapping="Sixteen rows of raised letters between ruled lines, counted on the photograph: eight above a double ruled band and eight below it, as "
            "Lidzbarski divides the text (a, lines 1 to 8; b, lines 9 to 16). Four sections on two close views.",
    sections=[
        (span(1, 4), ["kilamuwa-lines-01-08", "kilamuwa-orthostat"],
         "The first image is cut to the upper half of the inscription, the second shows the whole slab. Rows of raised letters between ruled lines, "
         "reading right to left; eight rows stand above a double ruled band (counted on the image). Lines 1 to 4 are the four highest. "
         "Checked on the image: rows 1 and 2 are short, because the emblems of the gods take up their left part; row 1 ends at the full moon "
         "after the letters heth and yod, and row 2 ends after the letter pe at the winged sun, where Lidzbarski restores the rest of the word. Rows 3 and 4 run on "
         "to the figure of the king."),
        (span(5, 8), ["kilamuwa-lines-01-08", "kilamuwa-orthostat"],
         "Same close view. Lines 5 to 8 are the fifth to the eighth row. Row 8 is the last above the double ruled band and is followed at its left end by "
         "two upright strokes that fill the line. Checked on the image: row 8 begins with aleph, nun, kaph and ayin, lamed, yod, the first words of "
         "Lidzbarski's line 8. The two small holes in the stone are in rows 5 and 7, where he restores letters in line 7."),
        (span(9, 12), ["kilamuwa-lines-09-16", "kilamuwa-orthostat"],
         "The first image is cut to the lower half of the inscription, the second shows the whole slab. Eight rows stand below the double ruled band "
         "(counted on the image). Lines 9 to 12 are the four highest of them: row 9 stops at the king's feet, and from row 10 on the rows run the "
         "whole width of the slab under him. Checked on the image: row 11 ends at the left with beth, ayin, lamed, as in Lidzbarski's text."),
        (span(13, 16), ["kilamuwa-lines-09-16", "kilamuwa-orthostat"],
         "Same close view. Lines 13 to 16 are the four lowest rows. Checked on the image: row 16 is the last, begins with waw, yod, shin, heth, taw, "
         "ends with beth and taw well short of the left-hand edge, and is closed by three upright strokes; the stone below it is plain."),
    ],
))

# ---- Zakkur -------------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="zakkur-hamath", order=50,
    title="Zakkur, king of Hamath and Luash: the stele from Tell Afis, front (KAI 202)",
    lang="Old Aramaic", author=("zakkur-king-of-hamath", "Zakkur, king of Hamath and Luash", "c. 800 BCE", -8,
                                "King of Hamath and Luash in Syria, who set up a stele to thank Baalshamin for saving him from a league of kings."),
    date_approx="c. 800 BCE", century=-8,
    heb="torrey_zakar_hebrew.txt", eng="torrey_zakar_english.txt",
    ref="Zakkur stele, front (KAI 202 A; Torrey 1917, first fragment)",
    editor="Torrey 1917", translator="C. C. Torrey (1917)",
    text_source=f"C. C. Torrey, 'The Zakar and Kalamu Inscriptions', Journal of the American Oriental Society 35 (1915-17) 353-369, text on "
                f"pp. 354-355, copied from the page images ({TORREY17}) into data/sources/{KEY}/transcriptions/",
    text_license=PD_TORREY17,
    eng_source=f"C. C. Torrey, 'The Zakar and Kalamu Inscriptions', Journal of the American Oriental Society 35 (1915-17), translation on p. 356, "
               f"copied from the page images ({TORREY17}) into data/sources/{KEY}/transcriptions/",
    eng_license=PD_TORREY17,
    edition_url=TORREY17,
    object="Paris, Musée du Louvre, AO 8185: basalt stele of Zakkur, king of Hamath and Luash, from Tell Afis in northern Syria, about 800 BCE; "
           "Aramaic inscription, seventeen lines on the front below the feet of a figure, continued on the side",
    source="Musée du Louvre AO 8185 (photographs on Wikimedia Commons, CC BY-SA 2.0 FR and CC0) + C. C. Torrey's 1917 text and translation "
           "(public domain)",
    description="The front of the Aramaic stele of Zakkur, king of Hamath: besieged by Bar-Hadad of Damascus and a league of kings, he prayed to "
                "Baalshamin, who answered him through seers. Torrey's 1917 text and translation with photographs of the inscribed face.",
    themes=["zakkur", "zakar", "hamath", "hazrek", "bar-hadad", "aram", "old-aramaic", "baalshamin", "seers", "prophecy", "siege"],
    intro=(
        "<p><strong>Zakkur</strong>, king of Hamath and Luash in Syria, set up this stele to thank his god. Bar-Hadad, son of Hazael, king of Aram "
        "(the Ben-Hadad of 2 Kings 13), brought a league of kings against him and laid siege to his city Hazrek, the Hadrach of "
        "Zechariah 9:1. Zakkur lifted up his hands to Baalshamin, the Lord of Heaven, and the god answered him 'by seers': fear not, for I "
        "made thee king, and I will stand by thee.</p>"
        "<p>The stone was found at Tell Afis, south-west of Aleppo, and is in the Louvre. Of the figure at the top only the feet and the hem of the robe are "
        "left, on a pedestal. The inscription on the front is in seventeen lines; the stone is broken across between lines 7 and 8, and its lower "
        "left corner is lost, so that the last lines are half gone. The story went on along the side of the stone. That part, which Torrey "
        "prints as a second fragment of 28 lines, is not given here, because the open photographs show only the front.</p>"
        "<p>The text and the English are C. C. Torrey's (1917), who calls the king Zakar. Words in square brackets are his restorations.</p>"),
    notes=["The original is given as C. C. Torrey prints it in Hebrew square letters (1917), line for line with the stone. Square brackets enclose "
           "words and letters he supplies by conjecture, dashes stand for lost letters (as many as he prints), and a heavy dot over a letter marks one that is "
           "damaged or uncertain on the stone. The small points of the letters shin and sin are his; the stone has one sign for both.",
           NOTE_LATIN + " Where Torrey points the letter as sin it is written ś.",
           "The English is Torrey's of 1917, divided at the small line numbers he prints inside it.",
           "In lines 7 and 8 much of what the English says is restored, because the break runs there. Torrey counts ten kings in line 5; later "
           "readers differ on the number and on the restoration of lines 7 and 8.",
           "Torrey's Zakar, Laaš and ALWR are now usually written Zakkur, Luash and Ilwer."],
    images=[
        ("zakkur-stele", "zakkur-whole", (0.08, 0.02, 0.92, 0.99), "Stele of Zakkur, Louvre AO 8185"),
        ("zakkur-lines-01-07", "zakkur", (0.16, 0.04, 0.84, 0.43), "Zakkur stele, lines 1 to 7"),
        ("zakkur-lines-08-17", "zakkur", (0.16, 0.40, 0.84, 0.885), "Zakkur stele, lines 8 to 17"),
    ],
    mapping="Seventeen rows of letters on the front, counted on the photograph: seven on the upper block and ten below the break, as Torrey's first "
            "fragment has seventeen lines. Three sections on two close views.",
    sections=[
        (span(1, 7), ["zakkur-lines-01-07", "zakkur-stele"],
         "The first image is the upper inscribed block, from the foot of the pedestal down to the break; the second is the whole stele. Seven rows of "
         "letters (counted on the image), reading right to left; the seventh is cut into by the break. The surface is rough and the letters are "
         "shallow; they stand out best in the middle and on the left. Line numbers are Torrey's, who prints the text line for line with the stone."),
        (span(8, 12), ["zakkur-lines-08-17", "zakkur-stele"],
         "The first image is the lower block, from the break down to the foot; the second is the whole stele. Ten rows stand below the break (counted on "
         "the image). Lines 8 to 12 are the five highest. The top row is damaged by the break, and most of what Torrey prints for line 8 is in square "
         "brackets. Checked on the image: the second row ends at the left with ayin, lamed, heth, zayin, the last words of line 9 ('to Hazrek') as "
         "far as they are preserved, and the third row ends with mem, nun, heth, resh, as line 10 does."),
        (span(13, 17), ["zakkur-lines-08-17", "zakkur-stele"],
         "Same close view. Lines 13 to 17 are the five lowest rows. The lower left corner of the stone is broken away and made up in smooth plaster, so that each row is "
         "shorter than the one above it; Torrey restores in square brackets or prints dashes there. Checked on the image: the last row, line "
         "17, is a few letters at the right."),
    ],
))

# ---- Yehawmilk ----------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="yehawmilk-byblos", order=110,
    title="Yehawmilk, king of Byblos: the stele for the Lady of Byblos (KAI 10)",
    lang="Phoenician", author=("yehawmilk-king-of-byblos", "Yehawmilk, king of Byblos", "c. 450 BCE", -5,
                               "King of Byblos in the Persian period, who dedicated a bronze altar, gold work and a portico to the Lady of Byblos."),
    date_approx="c. 450 BCE", century=-5,
    heb="cooke003_byblus_hebrew.txt", eng="cooke003_byblus_english.txt",
    ref="Yehawmilk stele (KAI 10; CIS i 1; Cooke no. 3)",
    editor="Cooke 1903", translator="G. A. Cooke (1903)",
    text_source=cooke_text_source(3, "p. 18", "leaf n45"), text_license=PD_COOKE,
    eng_source=cooke_text_source(3, "pp. 18-19", "leaves n45-n46"), eng_license=PD_COOKE,
    edition_url=COOKE,
    object="Paris, Musée du Louvre, AO 22368: limestone stele of Yehawmilk, king of Byblos, found at Byblos, about 450 BCE; the king offers a cup to the "
           "seated Lady of Byblos, and below are fifteen lines of Phoenician",
    source="Musée du Louvre AO 22368 (heliogravure plate of the Corpus Inscriptionum Semiticarum, 1881, public domain; photograph on Wikimedia "
           "Commons, CC BY-SA 4.0) + G. A. Cooke's 1903 text and translation (public domain)",
    description="The fifteen-line Phoenician stele of Yehawmilk, king of Byblos (about 450 BCE), who made a bronze altar, gold work and a portico for the Lady of "
                "Byblos because she heard his voice: Cooke's 1903 text and translation with the plate of the Corpus Inscriptionum Semiticarum.",
    themes=["yehawmilk", "byblos", "gebal", "phoenician-inscription", "baalat-gebal", "dedication", "altar", "persian-period"],
    intro=(
        "<p><strong>Yehawmilk</strong> was king of Byblos (Gebal) under the Persian empire, about 450 BCE. At the top of his stele he "
        "stands in Persian dress, holding out a cup to the Lady of Byblos, who sits on her throne under a winged sun disc, in the form "
        "of the Egyptian goddess Hathor. Below, in fifteen lines, he says what he made for her: an altar of bronze in the court, engraved work of "
        "gold, and a portico with its pillars and its roof, 'inasmuch as I invoked my lady, and she has heard my voice'. He asks for long life and "
        "for favour 'in the eyes of the gods and in the eyes of the people of this land', and warns whoever adds to the work and leaves out his name.</p>"
        "<p>The stele is in the Louvre. Its lower right corner is broken away, so that the beginnings of lines 10 to 15 are lost; in "
        "the last three lines little can be read. The stone is coarse and worn, and the letters are best seen on the "
        "plate of 1881, which is used for the close views.</p>"
        "<p>The text and the English are G. A. Cooke's (1903), who writes the name Yehaw-milk and the city Gebal.</p>"),
    notes=[NOTE_COOKE_TEXT, NOTE_LATIN, NOTE_COOKE_ENG,
           "The dots in the English of lines 13 to 15 are Cooke's; he does not give one dot for one lost letter there."],
    images=[
        ("yehawmilk-stele", "yehawmilk-whole", (0, 0, 1, 1), "Stele of Yehawmilk, Louvre AO 22368"),
        ("yehawmilk-lines-01-04", "yehawmilk-a", (0.17, 0.715, 0.82, 1.0), "Yehawmilk stele, lines 1 to 4 (plate of 1881)"),
        ("yehawmilk-lines-05-09", "yehawmilk-b", (0.17, 0.0, 0.82, 0.285), "Yehawmilk stele, lines 5 to 9 (plate of 1881)"),
        ("yehawmilk-lines-10-15", "yehawmilk-b", (0.17, 0.27, 0.82, 0.71), "Yehawmilk stele, lines 10 to 15 (plate of 1881)"),
    ],
    mapping="Fifteen rows of letters under the relief, counted on the two halves of the plate (four on the upper half, eleven on the lower), as "
            "Cooke's text has fifteen lines. Three sections, each with its own close view.",
    sections=[
        (span(1, 4), ["yehawmilk-lines-01-04", "yehawmilk-stele"],
         "The first image is cut from the upper half of the photographic plate (heliogravure) of the Corpus Inscriptionum Semiticarum, Pars I, plate I; the second "
         "is a modern photograph of the whole stele. Lines 1 to 4 are the first four rows under the two ruled lines that close the relief "
         "(counted on the plate), reading right to left. The plate is divided below row 4."),
        (span(5, 9), ["yehawmilk-lines-05-09", "yehawmilk-stele"],
         "The first image is the top of the lower half of the same plate. Five rows (counted on the plate): lines 5 to 9. Checked on the "
         "image: in row 8, the fourth, the name of Byblos stands near the right-hand end with a tall lamed, and near the middle two tall lameds "
         "stand side by side, where Cooke's line 8 has 'and done kindness to me' (one word ending and the next beginning with lamed). The round "
         "hole in the stone is just under that row."),
        (span(10, 15), ["yehawmilk-lines-10-15", "yehawmilk-stele"],
         "The first image is the lower part of the same plate: six rows (counted on the plate), lines 10 to 15, above the plain foot of the stele. The "
         "right-hand corner is broken away and filled, so that from row 10 on the beginnings of the lines are missing; Cooke restores some of the "
         "words in square brackets and shows the rest by dots. The surface is much worn here and single letters of the last three rows can hardly be "
         "made out on any photograph."),
    ],
))

# ---- Tema ---------------------------------------------------------------------------------------
ENTRIES.append(dict(
    slug="tema-stele", order=120,
    title="The Tema stele: Salm-shezeb, priest of Salm of Hajam (KAI 228)",
    lang="Aramaic", author=("tema-stele-salm-shezeb", "Stele of Salm-shezeb, priest at Tema", "5th century BCE", -5,
                            "Priest of the god Salm of Hajam in the oasis of Tema in Arabia; the stele records the grant made to him and his descendants."),
    date_approx="5th century BCE", century=-5,
    heb="cooke069_tema_hebrew.txt", eng="cooke069_tema_english.txt",
    ref="Tema stele (KAI 228; CIS ii 113; Cooke no. 69)",
    editor="Cooke 1903", translator="G. A. Cooke (1903)",
    text_source=cooke_text_source(69, "pp. 195-196", "leaves n222-n223"), text_license=PD_COOKE,
    eng_source=cooke_text_source(69, "p. 196", "leaf n223"), eng_license=PD_COOKE,
    edition_url=COOKE,
    object="Paris, Musée du Louvre, AO 1505: sandstone stele from the oasis of Tema (Tayma) in north-west Arabia, 5th century BCE; Aramaic inscription of "
           "twenty-three lines in raised letters on the front, and two lines under a relief on the side",
    source="Musée du Louvre AO 1505 (heliogravure plate of the Corpus Inscriptionum Semiticarum, public domain; photograph on Wikimedia Commons, CC0) + "
           "G. A. Cooke's 1903 text and translation (public domain)",
    description="The Aramaic stele from the oasis of Tema in Arabia: the gods of Tema grant Salm-shezeb and his descendants a priesthood and a yearly "
                "income of palms. Cooke's 1903 text and translation with the plate of the Corpus Inscriptionum Semiticarum.",
    themes=["tema", "tayma", "arabia", "aramaic", "salm", "priesthood", "grant", "date-palms", "curse", "persian-period"],
    intro=(
        "<p>Tema (Tayma) is an oasis on the caravan roads of north-west Arabia, named in Job 6:19 and Isaiah 21:14. This stele, brought from there to the Louvre in the 1880s, "
        "records how a new god, <strong>Salm of Hajam</strong>, was received among the gods of the town. His priest, <strong>Salm-shezeb</strong>, son of the "
        "man with the Egyptian name Pet-osiri, set up the pillar in his temple; the gods of Tema grant the god a yearly income of twenty-one "
        "palms and settle the priesthood on Salm-shezeb and his seed for ever. Whoever destroys the pillar, may they pluck out him and his seed "
        "and his name.</p>"
        "<p>The inscription is on the front of the stone in raised letters, twenty-three lines. The first eight are badly worn: of lines 5 to 7 "
        "almost nothing is left. On the narrow side the god stands in Assyrian dress, and below him a priest before an altar, with the priest's name in two "
        "lines under his feet.</p>"
        "<p>The text and the English are G. A. Cooke's (1903), who dates the stele to about the fifth century BCE.</p>"),
    notes=[NOTE_COOKE_TEXT,
           "Cooke prints the number signs of the stone; they are given here with the Aramaic number signs, and the Latin line writes them by value (20+2, 10 3+3, 3 2, 20+1).",
           NOTE_LATIN, NOTE_COOKE_ENG,
           "The two lines on the side of the stone, which Cooke calls b, are numbered b1 and b2 here; he prints them without numbers and "
           "translates them as one sentence, 'Ṣalm-shezeb the priest.'",
           "In line 2 Cooke prints a closing bracket after the fourth letter without an opening one before it; it is left as printed."],
    images=[
        ("tema-stele", "tema-whole", (0, 0, 1, 1), "The Tema stele, Louvre AO 1505"),
        ("tema-lines-01-11", "tema-a", (0.385, 0.165, 0.905, 1.0), "Tema stele, front, lines 1 to 11 (plate of the Corpus)"),
        ("tema-lines-12-17", "tema-b", (0.375, 0.0, 0.895, 0.375), "Tema stele, front, lines 12 to 17 (plate of the Corpus)"),
        ("tema-lines-18-23", "tema-b", (0.375, 0.36, 0.895, 0.85), "Tema stele, front, lines 18 to 23 (plate of the Corpus)"),
        ("tema-side", "tema-b", (0.09, 0.05, 0.29, 0.42), "Tema stele, side: the priest before the altar, with his name"),
    ],
    mapping="Rows counted on the two halves of the plate. The lower half begins with row 12; rows 18, 19 and 20 are fixed by the number signs "
            "that Cooke prints in those lines, and the rows above and below were counted from them. Four sections for the front, one for the side.",
    sections=[
        (span(1, 8), ["tema-lines-01-11", "tema-stele"],
         "The first image is cut from the upper half of the photographic plate (heliogravure) of the Corpus Inscriptionum Semiticarum, Pars II, plate IX; the "
         "second is a modern photograph of the whole stele. Lines 1 to 8 fill the rounded top, down to the three well preserved rows at the foot of the "
         "view. The surface is badly worn: traces of rows can be seen, but few letters, and the rows were placed by counting up from line 12. Cooke prints "
         "dots for what cannot be read, and in lines 5 to 7 almost nothing else."),
        (span(9, 11), ["tema-lines-01-11", "tema-stele"],
         "Same close view. Lines 10 and 11 are the two well preserved rows above the last one in the view, and line 9 is the fainter row over them; the "
         "last row in the view is line 12. Checked on the image: line 11 ends at the left with the name Salm-shezeb and 'son of Pet-osiri', as in "
         "Cooke's text."),
        (span(12, 17), ["tema-lines-12-17", "tema-stele"],
         "The first image is the top of the lower half of the same plate: six rows, lines 12 to 17 (counted on the plate). Checked on the image: line 13 "
         "begins with zayin, yod, yod, heth, beth, lamed (a tall lamed) and line 15 with taw, yod, mem, aleph, waw, he, aleph, as in Cooke's text."),
        (span(18, 23), ["tema-lines-18-23", "tema-stele"],
         "The first image is the lower part of the same plate: six rows, lines 18 to 23, down to the slanting broken foot. Checked on the image: line 19 has "
         "the group of three strokes and the group of two that Cooke prints for the number 5, and line 20 begins at the right with the sign for "
         "twenty and one stroke, for 21, followed by a damaged patch. Line 23 is broken at the left; Cooke restores its end in square brackets."),
        (["b1", "b2"], ["tema-side"],
         "The narrow side of the stone, from the lower half of the same plate. The priest stands with raised hands before an altar; the two short rows of "
         "raised letters under his feet are Cooke's text b: the name in the upper row, 'the priest' in the lower. Cooke (p. 196): 'below him a priest "
         "stands before an altar, with the inscr. b underneath'."),
    ],
))

# ---------------------------------------------------------------------------------------------
def sec_label(keys):
    return keys[0] if len(keys) == 1 else f"{keys[0]}-{keys[-1]}"


def build(e):
    heb = read_rows(e["heb"])
    eng = read_rows(e["eng"])
    # A long stone line may be divided into two parts (a, b) so that each can be followed on its own
    # photographs: split = {line: (last words of part a in the text, last words of part a in the English)}.
    for k, (hcut, ecut) in e.get("split", {}).items():
        h, t = heb[k], eng[k].replace("<i>", "").replace("</i>", "")
        if h.count(hcut) != 1 or t.count(ecut) != 1:
            raise ValueError(f"{e['slug']}: cannot divide line {k}")
        i, j = h.index(hcut) + len(hcut), t.index(ecut) + len(ecut)
        heb[k + "a"], heb[k + "b"] = h[:i].strip(), h[i:].strip()
        eng[k + "a"], eng[k + "b"] = t[:j].strip(), t[j:].strip()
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
        "language": f"{e['lang']} (Hebrew square letters and transliteration, {e['editor']}) / English ({e.get('eng_editor', e['editor'])})",
        "source": e["source"],
        "description": e["description"],
        "introduction": e["intro"],
        "translator_notes": e["notes"],
        "translation": sections,
        "verification": {
            "scan_source": "; ".join(src_parts),
            "scan_license": "; ".join(lic_parts) + (", as stated on Wikimedia Commons" if all(len(PHOTOS[p]) == 3 for p in used_photos)
                                                    else ". The licences of the modern photographs are as stated on Wikimedia Commons"),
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
            "author_name": "Kings and priests of Byblos, Sam'al, Hamath, Nerab, Sidon and Tema (c. 1000 to 300 BCE)",
            "source_url": COOKE,
            "critical_edition": "G. A. Cooke, A Text-Book of North-Semitic Inscriptions (1903); C. C. Torrey (1917, 1925) and W. F. "
                                "Albright (1947) in the Journal of the American Oriental Society; M. Lidzbarski, Ephemeris III (1912)",
            "translator_name": "G. A. Cooke (1903); C. C. Torrey (1917, 1925); W. F. Albright (1947)",
            "original_lang_label": "Phoenician and Old Aramaic · Hebrew square letters (as the editions print them) and transliteration",
            "original_lang_code": "phn",
            "edition_label": "",
            "search_terms": "phoenician aramaic inscriptions kai ahiram byblos kilamuwa kalamu bar-rakib bar-rekub zincirli samal "
                            "nerab neirab sin-zer-ibni si-gabbar agbar tabnit tabnith eshmunazar sidon sarcophagus carpentras stele "
                            "taba osiris cooke north-semitic torrey albright louvre istanbul beirut pergamon yehimilk shipitbaal elibaal "
                            "zakkur zakar hamath luash hazrek yehawmilk yehaumilk gebal baalat tema tayma teima salm salm-shezeb arabia",
            "description": "Royal, building and funerary inscriptions of the Phoenician cities and the Aramaean kingdoms of Syria, from the "
                           "sarcophagus of Ahiram of Byblos to the gravestone of Taba in Egypt (about 1000 to 300 BCE). Each is shown "
                           "line for line: a photograph of the stone, the text in Hebrew square letters as a named edition prints it, "
                           "with a letter-for-letter transliteration, and the English of G. A. Cooke (1903), C. C. Torrey (1917, 1925) "
                           "or W. F. Albright (1947).",
        },
        "texts": rows,
        "authors": authors,
    }
    COLL.write_text(json.dumps(coll, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(rows)} entries, {total_s} sections, {total_i} image files -> {COLL.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
