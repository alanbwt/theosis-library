#!/usr/bin/env python3
"""
import_sinuhe.py -- the Story of Sinuhe on the two Berlin papyri, as far as open photographs reach:
the opening of the tale on the Ramesseum papyrus (pBerlin P 10499 verso, lines R 1-30) and Sinuhe's
audience with the king on the Berlin roll (pBerlin P 3022, lines B 263-282).

Collection key: sinuhe
  verified-sinuhe-opening-ramesseum       R 1-30    5 sections (one per page of the papyrus)
  verified-sinuhe-audience-berlin-3022    B 263-282 2 sections (the page of horizontal lines, the columns)

Chain of evidence
-----------------
1. OBJECTS
   R  Berlin, Aegyptisches Museum und Papyrussammlung, P 10499 ("Ramesseum papyrus A"), found 1896 in a
      tomb under the Ramesseum at Thebes; the Eloquent Peasant on the recto, Sinuhe on the verso, in pages
      of horizontal hieratic lines. Museum date: 12th Dynasty (variant 12th-13th); TLA: 13th/14th Dynasty.
   B  Berlin, P 3022, the main copy of Sinuhe, 311 lines, 12th Dynasty (museum record: Amenemhat IV).
2. SCANS
   R  SMB photograph of frames A to C, verso (digital asset 2647485, 9092 x 1181, photo Sandra Steiss),
      record https://id.smb.museum/object/606744. The photograph shows the pages side by side, page 1 at
      the right. Each page was cut out as its own file (no rescaling).
      Mapping: (a) the Wikimedia Commons photograph File:Papyrus_Ramesseum_A_01.jpg (Olaf Tausch, 2017,
      taken in the Neues Museum) is described there as "Papyrus P 10499 B, Zeilen 13-30"; its three pages
      were compared side by side with the SMB photograph and are the third, fourth and fifth pages from
      the right. (b) Checked by eye on the SMB photograph: each of the five pages has six lines; the first
      line of page 1 begins in red at the top right (the opening titles) and the end of its fifth line is
      in red, where the TLA text of line 5 ends with the date; the first line of page 3 has a cartouche in
      mid-line, where TLA line 13 has the name of Senwosret. Hence pages 1-5 = lines 1-6, 7-12, 13-18,
      19-24, 25-30. The two pages of frame C at the left of the photograph are too rubbed to tie to line
      numbers by eye and are not used.
   B  SMB photograph of frame H (digital asset 5043823, 2074 x 1181, photo Lisa Baylis), record
      https://id.smb.museum/object/2048808, and the collotype of the same stretch in G. Moeller,
      Hieratische Palaeographie I (Leipzig 1909), Tafel VI, "Berl. Pap. 3022 ... Aus der Geschichte des
      Sinuhe", listed in the volume as "Pap. Berl. 3022 (Sinuhe) Z 263-281" (archive.org
      hieratischepalao01moll, leaf 195; printed sideways, turned upright here).
      Mapping: line numbers are pencilled on the papyrus itself and can be read on the photographs: 263,
      265 and 270 beside the first, third and eighth horizontal lines (SMB photograph and Moeller), 275 and
      276 beside the last two horizontal lines, 277 under the first column and 280 under the fourth
      (Moeller). Counted by eye: 14 horizontal lines (263-276), the first in red, then vertical columns
      read from right to left: six on the SMB photograph (277-282), five on Moeller's plate (277-281).
3. ORIGINAL  Thesaurus Linguae Aegyptiae, Sinuhe, pBerlin P 10499 (R) and pBerlin P 3022 (B), edition by
      Frank Feder; TLA database extract (urn:nbn:de:kobv:b4-opus4-29190) as converted to TEI by
      S. D. Schweitzer, AED-TEI (github.com/simondschweitzer/aed-tei, commit 462c722e), CC BY-SA 4.0:
      transliteration with the line numbers of Gardiner's edition, and Unicode hieroglyphs.
4. ENGLISH   Alan H. Gardiner, Notes on the Story of Sinuhe (Paris: Champion, 1916), chapter VII,
      "Translation", pp. 168-176 (archive.org notes-on-the-story-of-sinuhe, leaves 174, 175, 181). Public
      domain. The archive.org OCR of this book is poor, so the passages were typed from the page images
      (cached under data/sources/sinuhe/gardiner1916_pages/) and are kept in this file (GARDINER_R,
      GARDINER_B); the importer checks them word by word against the OCR text and stops if a word of the
      transcription has no counterpart there beyond the recorded OCR misreadings.
      Gardiner translates "an eclectic text" and prints a line number in the margin every fifth line
      (R 5 ... R 20, then B 1, 5, ...). He does not divide by line, so each section takes whole sentences
      and its note says where a sentence runs across a page.

Usage:  python3 scripts/import_sinuhe.py
"""

import difflib
import io
import json
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEY = "sinuhe"
PREFIX = f"verified-{KEY}-"
EID_R = PREFIX + "opening-ramesseum"
EID_B = PREFIX + "audience-berlin-3022"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()

T = "{http://www.tei-c.org/ns/1.0}"
XID = "{http://www.w3.org/XML/1998/namespace}id"
AED_COMMIT = "462c722e0323e05641aea2eee8cdf1e27303d939"
TLA_R = "QZCOZWR7YVAGNLPTMZIMHL6TYQ"
TLA_B = "JIPPXMXOTNCQDIKJIQVYWMKOWU"
AED_RAW = f"https://raw.githubusercontent.com/simondschweitzer/aed-tei/{AED_COMMIT}/files/"
AED_BLOB = f"https://github.com/simondschweitzer/aed-tei/blob/{AED_COMMIT}/files/"
UA = "TheosisLibrary/1.0 (https://theosislibrary.com; non-commercial research)"

SMB_ASSET = "https://id.smb.museum/digital-asset/"
SMB_R_OBJ = "https://id.smb.museum/object/606744"
SMB_B_OBJ = "https://id.smb.museum/object/2048808"
COMMONS_R = "https://commons.wikimedia.org/wiki/File:Papyrus_Ramesseum_A_01.jpg"
IA_IIIF = "https://iiif.archive.org/image/iiif/3/"
MOELLER_ITEM = "hieratischepalao01moll"
MOELLER_URL = (f"{IA_IIIF}{MOELLER_ITEM}%2f{MOELLER_ITEM}_jp2.zip%2f{MOELLER_ITEM}_jp2%2f{MOELLER_ITEM}_0195.jp2"
               "/full/2400,/0/default.jpg")
MOELLER_PAGE = "https://archive.org/details/hieratischepalao01moll/page/n195/mode/1up"
GARDINER_ITEM = "notes-on-the-story-of-sinuhe"
GARDINER_PAGE = "https://archive.org/details/notes-on-the-story-of-sinuhe/page/n174/mode/1up"
GARDINER_OCR = ("https://archive.org/download/notes-on-the-story-of-sinuhe/"
                "Notes%20on%20the%20Story%20of%20Sinuhe_djvu.txt")
GARDINER_LEAF = (f"{IA_IIIF}{GARDINER_ITEM}%2fNotes%20on%20the%20Story%20of%20Sinuhe_jp2.zip%2f"
                 "Notes%20on%20the%20Story%20of%20Sinuhe_jp2%2fNotes%20on%20the%20Story%20of%20Sinuhe_{:04d}.jp2"
                 "/full/1500,/0/default.jpg")

PHOTO_R = "photos/smb-asset-2647485-P10499-PlA-C-verso.jpg"
PHOTO_B = "photos/smb-asset-5043823-P3022-PlH-recto.jpg"
PHOTO_M = "photos/moeller1909-taf6-leaf0195.jpg"

# pages of the verso of P 10499 on the SMB photograph (left, top, right, bottom in its 9092 x 1181 pixels)
R_PAGES = {
    1: ("p10499-verso-page1-r001-006.jpg", (6410, 30, 8000, 1070)),
    2: ("p10499-verso-page2-r007-012.jpg", (5170, 30, 6545, 1070)),
    3: ("p10499-verso-page3-r013-018.jpg", (3800, 30, 5170, 1070)),
    4: ("p10499-verso-page4-r019-024.jpg", (2230, 30, 3760, 1070)),
    5: ("p10499-verso-page5-r025-030.jpg", (1385, 30, 2265, 1070)),
}
B_FILE = "p3022-frame-h-b263-282.jpg"
M_FILE = "p3022-moeller-1909-taf6-b263-281.jpg"

# ----------------------------------------------------------------------------------------------
# Gardiner 1916, pp. 168-169 (R 1 to B 7) and p. 175 (B 263-283), typed from the page images.
# The whole translation is printed in italics; paragraphs as printed.
GARDINER_R = (
    "The hereditary prince and count, governor of the domains of the Sovereign in the lands of the Setiu, "
    "true acquaintance of the king, beloved of him, the henchman Sinuhe; he says: \u2014\n"
    "I was a henchman who followed his lord, a servant of the Royal har\u00eem attending on the hereditary "
    "princess, the highly-praised Royal Consort of Sesostris in the Pyramid-town of Khnem-esut, the Royal "
    "Daughter of Amenemmes in the Pyramid-town of Ka-nofru, even Nofru, the revered.\n"
    "In year 30, third month of Inundation, day 7, the god attained his horizon, the King of Upper and Lower "
    "Egypt Sehetepebr\u0113. He flew to heaven and was united with the sun\u2019s disk; the flesh of the god "
    "was merged in him who made him. Then was the Residence hushed; hearts were filled with mourning; the "
    "Great Portals were closed; the courtiers crouched head on lap; the people grieved.\n"
    "Now His Majesty had despatched an army to the land of the Temhi, and his eldest son was the captain "
    "thereof, the good god Sesostris. Even now he was returning, having carried away captives of the Tehenu "
    "and cattle of all kinds beyond number. And the Companions of the Royal Palace sent to the western border "
    "to acquaint the king\u2019s son with the matters that had come to pass at the Court. And the messengers "
    "met him on the road, they reached him at time of night. Not a moment did he wait; the Falcon flew away "
    "with his henchmen, not suffering it to be known to his army. Howbeit, message had been sent to the Royal "
    "Children who were with him in this army, and one of them had been summoned. And lo, I stood and heard his "
    "voice as he was speaking, being a little distance aloof; and my heart became distraught, my arms spread "
    "apart, trembling having fallen on all my limbs. Leaping I betook myself thence to seek me a hiding-place, "
    "and placed me between two brambles so as to sunder the road from its traveller.\n"
    "I set out southward, yet purposed not to approach the Residence; for I thought there would be strife, "
    "and I had no mind to live after him."
)
GARDINER_B = (
    "Behold, I am in thy presence. Thine is life; may Thy Majesty do as pleaseth thee.\n"
    "The Royal Children were caused to be ushered in. Then His Majesty said to the Royal Consort: Behold "
    "Sinuhe, who is come as an \u2018A\u2019am, an offspring of Setiu-folk. She gave a great cry, and the "
    "Royal Children shrieked out all together. And they said to His Majesty: It is not really he, O Sovereign, "
    "my lord. And His Majesty said: Yea, it is really he.\n"
    "Then brought they their necklaces, their rattles and their sistra, and presented them to His Majesty: "
    "\u2014 Thy hands be on the Beauteous one, O enduring King, on the ornament of the Lady of Heaven. May Nub "
    "give life to thy nose, may the Lady of the Stars join herself to thee. Let the goddess of Upper Egypt "
    "fare north, and the goddess of Lower Egypt fare south, united and conjoined in the name of Thy Majesty. "
    "May the Uraeus be set upon thy brow. Thou hast delivered thy subjects out of evil. May R\u0113, lord of "
    "the lands, show thee grace. Hail to thee, and also to our Sovereign Lady. The horn of thy bow is slacked, "
    "thine arrow loosened. Give breath to one that is stifled, and grant us our goodly guerdon in the person "
    "of this sheikh Si-mehyt, the Pedti born in Ti-muri. He fled through fear of thee; he left this land "
    "through dread of thee. But as for the face of him who sees Thy Majesty, it blenches not; as for the eye "
    "that regardeth thee, it fears not.\n"
    "Then said His Majesty: Nay, but he shall not fear, he shall not dread. For he shall be a Companion among "
    "the magistrates, he shall be set in the midst of the nobles. Get you gone to the Chamber of Adornment to "
    "wait upon him."
)

# Words of the transcription that the archive.org OCR misreads or splits (checked against the page images).
# Every other word of the transcription must stand in the OCR text in the same order.
OCR_MISREADINGS = {
    "R": ["hereditary", "king", "i", "was", "har", "m", "praised", "royal", "pyramid", "amenemmes", "horizon",
          "sehetepebr", "merged", "majesty", "his", "returning", "wait", "between", "its", "residence"],
    "B": ["am", "and", "and", "and", "arrow", "caused", "enduring", "herself", "i", "in", "is", "is", "it",
          "life", "majesty", "majesty", "majesty", "o", "of", "presence", "presented", "rattles", "really",
          "sovereign", "sovereign", "the", "the", "their", "this", "thy", "ti"],
}

MARK_31 = "<em>[line 31, on the next page of the roll, is not shown here]</em>"

# section id, page, first line, last line, first words, last words of Gardiner's run, cut marker, note
R_SECTIONS = [
    ("R1-6", 1, 1, 6, "The hereditary prince and count", "Egypt Sehetepebr\u0113.", "",
     "Page 1 of the verso of P 10499, cut from the right-hand end of the museum's photograph of frames A to C. "
     "Checked on the image: six horizontal lines of hieratic, read from right to left; the page is broken into "
     "upright strips and is dark and rubbed. The beginnings of the lines are on the narrow strip at the right, "
     "with the blank start of the roll beyond it. The first line begins in red at the top right (the titles "
     "that open the tale), and the left end of the fifth line is in red, where line 5 of the TLA "
     "text ends with the date ({date}). Gardiner's three sentences end "
     "with the end of line 6. The two titles in angle brackets in line 1 are additions of the TLA editor and "
     "are not written on the papyrus; Gardiner's English does not have them."),
    ("R7-12", 2, 7, 12, "He flew to heaven", "the good god Sesostris.", "",
     "Page 2 of the verso, the second page from the right on the museum's photograph. Checked on the image: "
     "six horizontal lines; the beginnings of lines 4 to 6, at the right, are mostly broken away. Line 12 ends with {son} "
     "('his eldest son'); the last words of Gardiner's sentence, 'was the captain thereof, the good god "
     "Sesostris', translate the first half of line 13, at the top of the next page."),
    ("R13-18", 3, 13, 18, "Even now he was returning", "at the Court.", "",
     "Page 3 of the verso, the right-hand page of frame B. Checked on the image: six horizontal lines; the "
     "first line has a cartouche in mid-line, where line 13 of the TLA text has the name {name} "
     "(Senwosret). The Wikimedia Commons photograph of frame B gives its three pages as lines 13-30, and its "
     "right-hand page is this page (compared side by side). The first half of line 13 is translated at the "
     "end of the previous section. Gardiner's English, made from an eclectic text, has no words for the "
     "clause {clause} (second half of line 13 and line 14), which this papyrus carries. His last words here, "
     "'at the Court', translate the first words of line 19 ({court}), at the top of the next page."),
    ("R19-24", 4, 19, 24, "And the messengers met him", "had been summoned.", "",
     "Page 4 of the verso, the middle page of frame B. Checked on the image: six horizontal lines. The first "
     "words of line 19 ({court}, 'at the Court') are translated at the end of the previous section; the last "
     "words of line 24 ({stood}, 'And lo, I stood') begin the sentence given in the next section."),
    ("R25-30", 5, 25, 30, "And lo, I stood", "for I thought", MARK_31,
     "Page 5 of the verso, the left-hand page of frame B. Checked on the image: six horizontal lines. 'And lo, "
     "I stood' translates the last words of line 24, at the foot of the previous page. From this point "
     "Gardiner's margin counts by the lines of the Berlin roll (B 1 and following), which runs parallel. Line "
     "30 ends with {thought} ('for I thought'); the rest of Gardiner's sentence translates line 31, on the "
     "next page of the roll (frame C), which could not be tied to its line numbers by eye and is left out. "
     "The same bracketed marker stands in both columns."),
]

B_SECTIONS = [
    ("B263-276", 263, 276, "Behold, I am in thy presence.", "the Pedti born in Ti-muri.",
     "The page of horizontal lines in the right half of frame H. Checked on the images: 14 horizontal lines, "
     "read from right to left, the first written in red. Line numbers are pencilled in the right margin of the "
     "papyrus: 263 beside the first line, 265 beside the third and 270 beside the eighth (on both the museum "
     "photograph and M\u00f6ller's plate), 275 and 276 beside the last two (clear on M\u00f6ller's plate). "
     "Gardiner follows the Berlin roll here. His sentence 'Behold, I am in thy presence' begins with the first "
     "word of line 263, and 'the Pedti born in Ti-muri' ends line 276. Angle brackets in the "
     "Egyptian mark what the TLA editor supplies: \u1e25m =f in line 263 and the whole clause \u1e0fd.jn =sn \u1e2bft "
     "\u1e25m =f in line 269 are not on the papyrus, and Gardiner's English for 269 has no words for them. In line "
     "276 hrw pn nfr ('this beautiful day') comes from another copy and is neither on this papyrus nor in the "
     "English; but a word does stand on the papyrus between the first sign and 'son of', although the TLA has it in "
     "angle brackets too: m\u1e6fn, which Gardiner (p. 107) prints as the reading of this roll and translates 'this "
     "sheikh'."),
    ("B277-282", 277, 282, "He fled through fear of thee;", "to wait upon him.",
     "The vertical columns in the left half of frame H, read from right to left. Checked on the images: the "
     "museum photograph shows six columns (277-282); M\u00f6ller's plate of 1909 shows five (277-281, the "
     "fifth at the edge of the plate), with the pencilled numbers 277 under the first column and 280 under the "
     "fourth. Line 282 ends with {make}; the last word of Gardiner's sentence 'to wait upon him' ({attend}) "
     "is the first word of line 283, in the next column to the left, beyond the edge of the photograph."),
]


# ---------------------------- downloads -----------------------------------
def fetch(url):
    return subprocess.run(["curl", "-sL", "--compressed", "-m", "300", "-A", UA, url],
                          capture_output=True, check=True).stdout


def source(name, url, kind):
    """Cache a download under data/sources/sinuhe/. kind: 'tei', 'jpeg' or 'text'; a wrong body (for example
    the HTML error page GitHub serves when busy) is not cached and the download is tried again."""
    p = SRC / name
    if p.exists():
        return p
    p.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(6):
        data = fetch(url)
        ok = ((kind == "tei" and b"<TEI" in data[:2000] and b"</TEI>" in data[-200:])
              or (kind == "jpeg" and data[:3] == b"\xff\xd8\xff" and len(data) > 20000)
              or (kind == "text" and len(data) > 100000 and b"<html" not in data[:500].lower()))
        if ok:
            p.write_bytes(data)
            time.sleep(0.5)
            return p
        time.sleep(8 + 6 * attempt)
    raise RuntimeError(f"could not download {url}")


def parse_tei(path):
    raw = path.read_text(encoding="utf-8")
    raw = re.sub(r"&(?![a-zA-Z#][a-zA-Z0-9]*;)", "&amp;", raw)
    return ET.fromstring(raw)


# ---------------------------- TLA TEI -------------------------------------
def render_word(el):
    def walk(e):
        tag = e.tag.replace(T, "")
        if tag == "fs":
            return e.tail or ""
        inner = (e.text or "") + "".join(walk(c) for c in e)
        if tag == "supplied":
            inner = f"[{inner}]" if e.get("reason") == "lost" else f"\u3008{inner}\u3009"
        elif tag == "surplus":
            inner = "{" + inner + "}"
        elif tag in ("damage", "unclear"):
            inner = f"\u2e22{inner}\u2e23"
        elif tag == "add":
            inner = f"\\{inner}/"
        elif tag == "gap":
            inner = "[\u2026]"
        return inner + (e.tail or "") if tag != "w" else inner
    return re.sub(r"\s+", "", walk(el))


def tla_lines(tla_id):
    """[(label, [(translit, word_id) | None for a gap])] in text order."""
    root = parse_tei(source(f"aedtei/{tla_id}.xml", AED_RAW + f"{tla_id}.xml", "tei"))
    ab = root.find(f".//{T}body/{T}ab")
    out = []

    def walk(e):
        tag = e.tag.replace(T, "")
        if tag == "lb":
            out.append((e.get("n").strip("[]"), []))
            return
        if tag in ("w", "gap") and not out:
            out.append(("", []))          # text that stands before the first line number
        if tag == "w":
            out[-1][1].append((render_word(e), e.get(XID)))
        elif tag == "gap":
            out[-1][1].append(None)
        else:
            for c in e:
                walk(c)

    for c in ab:
        walk(c)
    return out


def tla_hiero(tla_id):
    p = source(f"aedtei/{tla_id}_hiero.xml", AED_RAW + f"{tla_id}_hiero.xml", "tei")
    txt = p.read_text(encoding="utf-8")
    return {m.group(1): m.group(2).strip() for m in re.finditer(r'<w corresp="src:([^"]+)">([^<]*)</w>', txt)}


def quoter(lines):
    """Quote words i..j of a TLA line exactly as rendered in the original column."""
    by_label = dict(lines)
    return lambda label, i, j: " ".join(w[0] for w in by_label[label][i:j])


def render(lines, a, b, hiero):
    egy, hie, seen = [], [], []
    for label, words in lines:
        if not label.isdigit() or not a <= int(label) <= b:
            continue
        seen.append(int(label))
        tw, hw = [], []
        for w in words:
            if w is None:
                tw.append('<span class="lacuna">[\u2026]</span>')
                hw.append('<span class="lacuna">[\u2026]</span>')
            else:
                tw.append(w[0])
                h = hiero.get(w[1], "")
                hw.append(h if h else f"<em>{w[0]}</em>")
        egy.append(f"<sup>{label}</sup>" + " ".join(tw))
        hie.append(f"<sup>{label}</sup>" + " ".join(hw))
    assert seen == list(range(a, b + 1)), (a, b, seen)
    return "<br>".join(egy), "<br>".join(hie)


# ---------------------------- Gardiner ------------------------------------
def words(s):
    return re.findall(r"[a-zA-Z0-9]+", s.lower())


def check_against_ocr(name, mine, first, last):
    """Every word of the transcription must be in the OCR text in order, apart from OCR_MISREADINGS."""
    ocr = source("gardiner1916_notes_djvu.txt", GARDINER_OCR, "text").read_text(encoding="utf-8", errors="replace")
    toks = words(ocr[ocr.index("TRANSLATION", 440000):])
    mt = words(mine)

    def find(seq, start=0):
        for k in range(start, len(toks) - len(seq) + 1):
            if toks[k:k + len(seq)] == seq:
                return k
        raise RuntimeError(f"OCR anchor not found: {seq}")

    kb = find(words(last))
    if first:           # an anchor inside the passage (the OCR garbles its first words)
        fw = words(first)
        at = next(k for k in range(len(mt)) if mt[k:k + len(fw)] == fw)
        ka = find(fw) - at - 2
    else:
        ka = kb - len(mt) - 20
    win = toks[ka:kb + len(words(last))]
    sm = difflib.SequenceMatcher(None, mt, win, autojunk=False)
    bad = sorted(w for op, i1, i2, _, _ in sm.get_opcodes() if op in ("replace", "delete") for w in mt[i1:i2])
    if bad != sorted(OCR_MISREADINGS[name]):
        raise RuntimeError(f"Gardiner {name}: transcription words without a counterpart in the OCR text "
                           f"differ from the recorded list: {bad}")


def run(block, first, last):
    flat = block.replace("\n", " ")
    i = flat.index(first)
    j = flat.index(last, i) + len(last)
    return flat[i:j]


# ---------------------------- images --------------------------------------
def save(im, name):
    im = im.convert("RGB")
    if max(im.size) > 2000:
        im.thumbnail((2000, 2000), Image.LANCZOS)
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    im.save(SCAN_DIR / name, "JPEG", quality=82, optimize=True)


def build_scans():
    Image.MAX_IMAGE_PIXELS = None
    verso = Image.open(io.BytesIO(source(PHOTO_R, SMB_ASSET + "2647485", "jpeg").read_bytes()))
    assert verso.size == (9092, 1181), verso.size
    for name, box in R_PAGES.values():
        save(verso.crop(box), name)
    frame_h = Image.open(io.BytesIO(source(PHOTO_B, SMB_ASSET + "5043823", "jpeg").read_bytes()))
    assert frame_h.size == (2074, 1181), frame_h.size
    save(frame_h, B_FILE)
    # Moeller's plate is printed sideways: turn it a quarter clockwise, then trim the blank paper margins
    # (the printed captions "Berl. Pap. 3022.", "Aus der Geschichte des Sinuhe" and "Tafel VI." stay in).
    plate = Image.open(io.BytesIO(source(PHOTO_M, MOELLER_URL, "jpeg").read_bytes())).rotate(-90, expand=True)
    w, h = plate.size
    save(plate.crop((int(w * 0.035), int(h * 0.06), int(w * 0.985), int(h * 0.92))), M_FILE)
    for leaf in (112, 174, 175, 181):
        source(f"gardiner1916_pages/leaf{leaf:04d}.jpg", GARDINER_LEAF.format(leaf), "jpeg")


TLA_SRC = ("Thesaurus Linguae Aegyptiae, Sinuhe, {ms}, edition by Frank Feder; TLA database extract "
           f"(urn:nbn:de:kobv:b4-opus4-29190) via AED-TEI (S. D. Schweitzer), commit {AED_COMMIT[:8]}: "
           "{url}")
TLA_LIC = "CC BY-SA 4.0 (BBAW / SAW Leipzig, Thesaurus Linguae Aegyptiae; AED-TEI)"
GARD_SRC = ("Alan H. Gardiner, Notes on the Story of Sinuhe (Paris: Librairie Honor\u00e9 Champion, 1916), "
            "chapter VII, Translation, {pp}; typed from the page images of the archive.org copy: "
            + GARDINER_PAGE)
GARD_LIC = "public domain (published 1916)"
BRACKETS = ("Signs restored by the editor are in square brackets, signs the scribe left out in angle brackets, "
            "signs written in error in braces, damaged signs in half brackets.")


def main():
    build_scans()
    check_against_ocr("R", GARDINER_R, "in the lands of the", "no mind to live after him")
    check_against_ocr("B", GARDINER_B, "", "wait upon him")
    (SRC / "gardiner1916_transcription.txt").write_text(
        "Alan H. Gardiner, Notes on the Story of Sinuhe (1916), chapter VII, Translation.\n"
        "Typed from the page images (gardiner1916_pages/); written by scripts/import_sinuhe.py.\n\n"
        "pp. 168-169 (R 1 to B 7):\n" + GARDINER_R + "\n\np. 175 (B 263-283):\n" + GARDINER_B + "\n",
        encoding="utf-8")

    # ---------------- entry 1: R 1-30 ----------------
    lines_r, hiero_r = tla_lines(TLA_R), tla_hiero(TLA_R)
    assert lines_r[0][0] == "1" and lines_r[-1][0] == "202", (lines_r[0][0], lines_r[-1][0])
    qr = quoter(lines_r)
    quotes = {"date": qr("5", 4, 11), "son": qr("12", 3, 6), "name": qr("13", 4, 5),
              "clause": qr("13", 5, 8) + " " + qr("14", 0, 7), "court": qr("19", 0, 2),
              "stood": qr("24", 5, 8), "thought": qr("30", 7, 9)}
    assert quotes["date"].startswith("rnp,t-zp 30") and quotes["name"] == "Z-n-wsr,t", quotes
    secs_r = []
    for sid, page, a, b, first, last, marker, note in R_SECTIONS:
        egy, hie = render(lines_r, a, b, hiero_r)
        eng = run(GARDINER_R, first, last)
        if marker:
            egy, hie, eng = f"{egy} {marker}", f"{hie} {marker}", f"{eng} {marker}"
        secs_r.append({
            "section": sid,
            "original_ref": f"pBerlin P 10499 verso, page {page}, lines R {a}-{b}; Gardiner 1916, "
                            f"p. {'168' if page < 3 else '168-169' if page == 3 else '169'}",
            "original_text": egy,
            "edition_text": hie,
            "text": eng,
            "scan_pages": [f"{KEY}/{R_PAGES[page][0]}"],
            "scan_note": note.format(**quotes),
        })
    joined = " ".join(s["text"].replace(" " + MARK_31, "") for s in secs_r)
    assert joined == GARDINER_R.replace("\n", " ")[:len(joined)], "R sections do not add up to Gardiner's text"

    intro_r = (
        "<p>The Story of Sinuhe is the best known tale of ancient Egypt, composed in the 12th Dynasty: a courtier "
        "overhears the news of the death of King Amenemhat I, flees to Syria-Palestine, makes his fortune there, "
        "and in old age is called home by King Senwosret I to be buried in Egypt. This entry gives the opening "
        "of the tale as it stands on the Ramesseum papyrus (Berlin P 10499, known as R): Sinuhe's titles, the "
        "death of the old king in year 30, the message to the king's son on campaign in Libya, and Sinuhe's "
        "flight.</p>"
        "<p>The papyrus was found in 1896 in a tomb under the Ramesseum at Thebes, in a box of papyri. It is a "
        "small roll written on both sides in pages of short horizontal lines: the Tale of the Eloquent Peasant "
        "on the front, Sinuhe on the back. The Berlin museum dates it to the 12th Dynasty (with the 12th to 13th "
        "as a variant), the Thesaurus Linguae Aegyptiae to the 13th Dynasty or a little later. It matters "
        "because the main copy of the tale, Berlin P 3022, has lost its beginning; the first lines are known "
        "chiefly from this roll.</p>"
        "<p>The museum's photograph shows the first frames of the roll with the pages side by side, the first at "
        "the right. Each section here is one page of six lines, shown on its own cut from that photograph. Lines "
        "R 31-202 are not given: the two pages that follow on the same photograph are too rubbed to tie to "
        "their line numbers by eye, and no open photograph of the rest of the roll was found.</p>"
        "<p>The Egyptian is the transliteration of the Thesaurus Linguae Aegyptiae (edition by Frank Feder) with "
        "its line numbers. " + BRACKETS + " The hieroglyphic transcription is the TLA's. The English is Alan "
        "Gardiner's translation of 1916. Gardiner does not divide by line, so each section takes whole sentences "
        "and its note says where a sentence runs over to the next page.</p>")

    entry_r = {
        "id": EID_R, "slug": EID_R,
        "title": "Story of Sinuhe: the opening (Ramesseum papyrus, lines R 1-30)",
        "language": "Egyptian (transliteration and hieroglyphs) / English",
        "source": "Papyrus Berlin P 10499 verso (photograph: Staatliche Museen zu Berlin, \u00c4gyptisches Museum "
                  "und Papyrussammlung / Sandra Stei\u00df) + TLA transliteration and hieroglyphs (AED-TEI, CC "
                  "BY-SA 4.0) + A. H. Gardiner, Notes on the Story of Sinuhe (1916)",
        "description": "The opening of the Story of Sinuhe, lines R 1-30 of the Ramesseum papyrus in Berlin: the "
                       "death of Amenemhat I and Sinuhe's flight, page by page on the museum's photograph with "
                       "the TLA text and Gardiner's English.",
        "introduction": intro_r,
        "translator_notes": [
            "Gardiner translated what he calls an eclectic text, drawn from all the copies. In lines 1-30 it "
            "differs from this papyrus in one place: it has no words for the clause in lines 13-14 that only "
            "this papyrus carries (see the note on that page).",
            "Gardiner prints a line number in the margin every fifth line: R 5, R 10, R 15, R 20, and then B 1 "
            "and B 5, counting by the lines of the Berlin roll from the point where its text begins.",
            "Gardiner's names: Sesostris is Senwosret I, Amenemmes and Sehetepebr\u0113 are Amenemhat I, the "
            "Temhi and Tehenu are peoples of Libya.",
        ],
        "translation": secs_r,
        "verification": {
            "scan_source": "Staatliche Museen zu Berlin, \u00c4gyptisches Museum und Papyrussammlung, P 10499, "
                           "photograph of frames A to C, verso (digital asset 2647485, photo Sandra Stei\u00df): "
                           f"{SMB_R_OBJ} ; image {SMB_ASSET}2647485",
            "scan_license": "CC BY-SA 4.0 as stated on the museum's record (search.smb.museum, obj 606744: "
                            "'Staatliche Museen zu Berlin, \u00c4gyptisches Museum und Papyrussammlung / Sandra "
                            "Stei\u00df CC BY-SA 4.0'); the same photograph is marked CC BY-NC-SA on "
                            "smb.museum-digital.de",
            "scan_manuscript": "Berlin, \u00c4gyptisches Museum und Papyrussammlung, P 10499 (Ramesseum papyrus "
                               "A), verso; found 1896 in a tomb under the Ramesseum, Thebes; late Middle Kingdom "
                               "(museum: 12th Dynasty, variant 12th-13th; TLA: 13th/14th Dynasty); pages 1-5, "
                               "lines R 1-30",
            "scan_mapping": "The Wikimedia Commons photograph of frame B (File:Papyrus_Ramesseum_A_01.jpg, Olaf "
                            "Tausch, 2017) gives its three pages as 'Papyrus P 10499 B, Zeilen 13-30'; compared "
                            "side by side, they are the third to fifth pages from the right on the museum's "
                            "photograph. Checked by eye on the museum's photograph: each of the five pages has "
                            "six lines; page 1 begins in red and has the end of its fifth line in red, where the "
                            "TLA text of line 5 has the date; the first line of page 3 has a cartouche where "
                            "line 13 has the name of Senwosret. Pages 1-5 are therefore lines 1-6, 7-12, 13-18, "
                            "19-24 and 25-30.",
            "scan_mapping_urls": [SMB_R_OBJ, COMMONS_R, AED_BLOB + f"{TLA_R}.xml"],
            "scan_local_paths": [f"{KEY}/{v[0]}" for v in R_PAGES.values()],
            "original_text_source": TLA_SRC.format(ms="pBerlin P 10499 (R), verso", url=AED_BLOB + f"{TLA_R}.xml"),
            "original_text_license": TLA_LIC,
            "translation_source": GARD_SRC.format(pp="pp. 168-169"),
            "translation_license": GARD_LIC,
            "translator": "Alan H. Gardiner (1916)",
            "verified_date": TODAY,
        },
    }

    # ---------------- entry 2: B 263-282 ----------------
    lines_b, hiero_b = tla_lines(TLA_B), tla_hiero(TLA_B)
    assert lines_b[-1][0] == "311", lines_b[-1][0]
    qb = quoter(lines_b)
    quotes_b = {"make": qb("282", 4, 6), "attend": qb("283", 0, 2)}
    secs_b = []
    for sid, a, b, first, last, note in B_SECTIONS:
        egy, hie = render(lines_b, a, b, hiero_b)
        secs_b.append({
            "section": sid,
            "original_ref": f"pBerlin P 3022, lines B {a}-{b}; Gardiner 1916, p. 175",
            "original_text": egy,
            "edition_text": hie,
            "text": run(GARDINER_B, first, last),
            "scan_pages": [f"{KEY}/{B_FILE}", f"{KEY}/{M_FILE}"],
            "scan_note": note.format(**quotes_b),
        })
    assert " ".join(s["text"] for s in secs_b) == GARDINER_B.replace("\n", " "), "B sections do not add up"

    intro_b = (
        "<p>Near the end of the Story of Sinuhe the old exile, called home by King Senwosret I, is brought into "
        "the palace. This entry gives that scene from the main copy of the tale, the Berlin roll P 3022 (known "
        "as B): Sinuhe's last words to the king, the queen and the royal children failing to recognise him, the "
        "song the royal children sing to the king as they hold out their necklaces and sistra, and the king's "
        "answer that Sinuhe shall not fear.</p>"
        "<p>Berlin P 3022 is a roll of the 12th Dynasty with 311 lines of the tale, written partly in vertical "
        "columns and partly in pages of horizontal lines; its beginning is lost. It is mounted in glass frames. "
        "The museum has published a photograph of one stretch of frame H, and Georg M\u00f6ller printed a "
        "collotype of nearly the same stretch in 1909. Both show a page of 14 horizontal lines, the first in "
        "red, and the vertical columns that follow it to the left. Line numbers pencilled on the papyrus (263, "
        "265, 270, 275, 276, 277, 280) can be read on the photographs and fix the lines as B 263-282.</p>"
        "<p>Lines B 1-262 and B 283-311 are not given: no open photograph of them was found. The full "
        "photographic editions (A. H. Gardiner, 1909; R. B. Parkinson and L. Baylis, 2012) are not openly "
        "available online.</p>"
        "<p>The Egyptian is the transliteration of the Thesaurus Linguae Aegyptiae (edition by Frank Feder) with "
        "its line numbers. " + BRACKETS + " The hieroglyphic transcription is the TLA's. The English is Alan "
        "Gardiner's translation of 1916, which follows the Berlin roll here.</p>")

    entry_b = {
        "id": EID_B, "slug": EID_B,
        "title": "Story of Sinuhe: Sinuhe before the king (Berlin papyrus 3022, lines B 263-282)",
        "language": "Egyptian (transliteration and hieroglyphs) / English",
        "source": "Papyrus Berlin P 3022, frame H (photograph: Staatliche Museen zu Berlin, \u00c4gyptisches "
                  "Museum und Papyrussammlung / Lisa Baylis; collotype in G. M\u00f6ller, Hieratische "
                  "Pal\u00e4ographie I, 1909) + TLA transliteration and hieroglyphs (AED-TEI, CC BY-SA 4.0) + "
                  "A. H. Gardiner, Notes on the Story of Sinuhe (1916)",
        "description": "Sinuhe's audience with the king and the song of the royal children, lines B 263-282 of "
                       "the Berlin roll of the Story of Sinuhe, on two photographs of the papyrus with the TLA "
                       "text and Gardiner's English.",
        "introduction": intro_b,
        "translator_notes": [
            "Gardiner's \u2018A\u2019am is the Egyptian \ua725\ua723m, an Asiatic; the Setiu are Asiatics and "
            "a Pedti is a 'bowman', a foreigner of the desert lands; Ti-muri (T\ua723-mrj) is Egypt; Nub, 'the "
            "Golden', is a name of the goddess Hathor.",
            "Si-mehyt, 'son of the north wind', is the name the royal children give Sinuhe in their song.",
        ],
        "translation": secs_b,
        "verification": {
            "scan_source": "Staatliche Museen zu Berlin, \u00c4gyptisches Museum und Papyrussammlung, P 3022/H "
                           f"(digital asset 5043823, photo Lisa Baylis): {SMB_B_OBJ} ; image {SMB_ASSET}5043823. "
                           "Second photograph: Georg M\u00f6ller, Hieratische Pal\u00e4ographie I (Leipzig: "
                           "Hinrichs, 1909), Tafel VI (collotype of the papyrus, printed sideways and turned "
                           f"upright here), Boston Public Library copy on archive.org: {MOELLER_PAGE}",
            "scan_license": "Museum photograph: CC BY-NC-SA 4.0 as stated on the museum's record ('Staatliche "
                            "Museen zu Berlin, \u00c4gyptisches Museum und Papyrussammlung / Lisa Baylis CC "
                            "BY-NC-SA 4.0'). M\u00f6ller's plate: public domain (published 1909).",
            "scan_manuscript": "Berlin, \u00c4gyptisches Museum und Papyrussammlung, P 3022, frame H; 12th "
                               "Dynasty (museum record: Amenemhat IV), from Thebes according to the TLA "
                               "(provenance unknown according to the museum); lines B 263-282",
            "scan_mapping": "Line numbers pencilled on the papyrus and legible on the photographs: 263, 265, 270 "
                            "(museum photograph and M\u00f6ller), 275, 276, 277 and 280 (M\u00f6ller). "
                            "M\u00f6ller's list of plates gives 'Pap. Berl. 3022 (Sinuhe) Z 263-281'. Counted by "
                            "eye: 14 horizontal lines (263-276), then six vertical columns on the museum "
                            "photograph (277-282), five on M\u00f6ller's plate (277-281).",
            "scan_mapping_urls": [SMB_B_OBJ, MOELLER_PAGE, AED_BLOB + f"{TLA_B}.xml"],
            "scan_local_paths": [f"{KEY}/{B_FILE}", f"{KEY}/{M_FILE}"],
            "original_text_source": TLA_SRC.format(ms="pBerlin P 3022 and fragments pAmherst m-q (B)",
                                                   url=AED_BLOB + f"{TLA_B}.xml"),
            "original_text_license": TLA_LIC,
            "translation_source": GARD_SRC.format(pp="p. 175"),
            "translation_license": GARD_LIC,
            "translator": "Alan H. Gardiner (1916)",
            "verified_date": TODAY,
        },
    }

    PUB.mkdir(parents=True, exist_ok=True)
    for e in (entry_r, entry_b):
        (PUB / f"{e['id']}.json").write_text(json.dumps(e, indent=2, ensure_ascii=False), encoding="utf-8")

    def row(e, order, author, date_approx, century, pages):
        return {
            "id": e["id"], "slug": e["id"], "order": order, "title": e["title"], "author_id": author,
            "language": "Egyptian", "era": "Ancient Near East", "tradition": "egyptian", "category": "literature",
            "date_approx": date_approx, "century": century, "source": e["source"],
            "description": e["description"],
            "themes": ["sinuhe", "middle-kingdom", "tale", "egypt", "papyrus", "verified"],
            "is_first_translation": False, "status": "published", "scans": {"pages": pages},
        }

    coll = {
        "collection": {
            "key": KEY,
            "prefix": PREFIX,
            "label": "Story of Sinuhe",
            "group": "Egypt",
            "date_sort": -1900,
            "author_name": "Papyri Berlin P 10499 and P 3022 (12th-13th Dynasty, c. 1850-1700 BCE)",
            "source_url": SMB_B_OBJ,
            "critical_edition": "Thesaurus Linguae Aegyptiae, ed. F. Feder (AED-TEI)",
            "translator_name": "Alan H. Gardiner (1916)",
            "original_lang_label": "Egyptian \u00b7 TLA transliteration",
            "original_lang_code": "egy",
            "edition_label": "Hieroglyphic transcription (TLA, Unicode)",
            "search_terms": "sinuhe sanehat berlin 3022 10499 ramesseum amenemhat senwosret sesostris retenu "
                            "middle kingdom tale gardiner",
            "description": "The Story of Sinuhe on the two Berlin papyri, as far as open photographs reach: the "
                           "opening of the tale on the Ramesseum papyrus (lines R 1-30) and Sinuhe's audience "
                           "with the king on the Berlin roll (lines B 263-282), with the TLA transliteration and "
                           "hieroglyphs and Gardiner's English.",
        },
        "texts": [
            row(entry_r, 1, "pberlin-p-10499", "c. 1800-1650 BCE (late Middle Kingdom copy)", -18,
                [{"file": f"{KEY}/{R_PAGES[p][0]}",
                  "caption": f"pBerlin P 10499 verso, page {p}, lines R {6 * p - 5}-{6 * p}"} for p in R_PAGES]),
            row(entry_b, 2, "pberlin-p-3022", "c. 1850-1800 BCE (12th Dynasty copy)", -19,
                [{"file": f"{KEY}/{B_FILE}", "caption": "pBerlin P 3022, frame H, lines B 263-282 (museum photograph)"},
                 {"file": f"{KEY}/{M_FILE}", "caption": "pBerlin P 3022, lines B 263-281 (M\u00f6ller 1909, Tafel VI)"}]),
        ],
        "authors": [
            {"id": "pberlin-p-10499", "name": "Papyrus Berlin P 10499 (Ramesseum papyrus A)",
             "dates": "late Middle Kingdom (c. 1800-1650 BCE)", "century": -18, "era": "Ancient Near East",
             "tradition": "egyptian", "language": "Egyptian",
             "bio": "Hieratic roll found in 1896 in a tomb under the Ramesseum at Thebes, with the Tale of the "
                    "Eloquent Peasant on the front and the Story of Sinuhe on the back."},
            {"id": "pberlin-p-3022", "name": "Papyrus Berlin P 3022",
             "dates": "12th Dynasty (c. 1850-1800 BCE)", "century": -19, "era": "Ancient Near East",
             "tradition": "egyptian", "language": "Egyptian",
             "bio": "Hieratic roll of the 12th Dynasty in Berlin, the main copy of the Story of Sinuhe."},
        ],
    }
    COLL.parent.mkdir(parents=True, exist_ok=True)
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {EID_R}: {len(secs_r)} sections; {EID_B}: {len(secs_b)} sections; "
          f"{len(R_PAGES) + 2} images; {COLL.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
