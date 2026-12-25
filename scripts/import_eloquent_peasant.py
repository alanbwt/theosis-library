#!/usr/bin/env python3
"""
import_eloquent_peasant.py -- the Tale of the Eloquent Peasant as far as an open photograph of a papyrus
reaches and can be tied to its lines: the opening of the tale on the Ramesseum papyrus (pBerlin P 10499
recto, pages 1 to 7 = lines R 1-48 of the older count), and the ninth petition with the start of the
conclusion on the roll B2 (pBerlin P 3025, lines 91-125).

Collection key: eloquent-peasant
  verified-eloquent-peasant-opening-ramesseum          pages 1-7       7 sections (one per page of the papyrus)
  verified-eloquent-peasant-ninth-petition-berlin-3025 lines 91-125    3 sections (one per cut of the photographs)

Chain of evidence
-----------------
1. OBJECT   Berlin, Aegyptisches Museum und Papyrussammlung, P 10499 ("Ramesseum papyrus A"), found 1896 in
            a tomb under the Ramesseum at Thebes; the Eloquent Peasant on the recto (copy "R"), Sinuhe on the
            verso, in pages of horizontal hieratic lines.
2. SCAN     SMB photograph of frames A to C, recto (digital asset 454246, 9416 x 1181, photo Sandra Steiss),
            record https://id.smb.museum/object/606744. The photograph shows the pages side by side, page 1
            at the right with the blank start of the roll beyond it. Each page was cut out as its own file
            (no rescaling).
            Mapping, checked by eye on the photograph against the page and line count of the TLA text
            (pages of 7, 7, 7, 7, 6, 7, 7, 8 lines):
            page 1  seven lines; the first begins in red; a stretch in the middle of line 2 and the beginning
                    of line 5 are in red, where the TLA text has the two "And this peasant said to his wife";
            pages 2-5  four narrow columns of short entries (the list of the peasant's goods); pages 3, 4
                    and 5 have 7, 7 and 6 lines; page 2 is broken in its upper half (its lines cannot be
                    counted one by one), its two bottom lines are long and the closing groups of its first
                    four entries are strokes, strokes, bar, bar (two plants, natron, salt); the first line of
                    page 3 is long; on pages 4 and 5 the closing group of each entry (slanting strokes or
                    level bars) follows the order of plants against stones and birds in the list;
            page 6  seven lines; a stretch in red in the last line, where line 6,7 has "And this Nemtynakht
                    said" in mid-line;
            page 7  seven lines; a long stretch in red in the sixth line, where line 7,6 has "And this
                    Nemtynakht said to his servant".
            Page 8 (eight lines, red in lines 4 and 7, as in the TLA text) is on the photograph too but is not
            built: from the middle of its fourth line Gardiner's English follows the Berlin roll B1, whose
            wording differs.
3. ORIGINAL Thesaurus Linguae Aegyptiae, "Der beredte Bauer (Version R)", edition by Peter Dils; TLA database
            extract (urn:nbn:de:kobv:b4-opus4-29190) as converted to TEI by S. D. Schweitzer, AED-TEI
            (github.com/simondschweitzer/aed-tei, commit 462c722e), CC BY-SA 4.0: transliteration with page
            and line numbers ("1,1/alt 1": page 1, line 1, older running count 1), and Unicode hieroglyphs.
4. ENGLISH  Alan H. Gardiner, "The Eloquent Peasant", Journal of Egyptian Archaeology 9 (1923), pp. 5-25;
            the Introductory Narrative, pp. 7-8 (archive.org in.ernet.dli.2015.70982, leaves 17 and 18).
            Gardiner follows R, with R numbers in his margin, as far as the words "Then came this peasant
            along the public road", and B1 from there. The passage was typed from the page images (cached
            under data/sources/eloquent-peasant/gardiner1923_pages/) and is kept in this file (GARDINER); the
            importer checks it word by word against the archive.org OCR text and stops if a word of the
            transcription has no counterpart there beyond the recorded OCR misreadings.

Second entry (B2)
-----------------
SCAN     SMB photographs of P 3025, frames D and E (digital assets 2675794 and 2675824, photo Sandra Steiss):
         29 and 28 upright columns, read from right to left, without numbers. Tied to the lines of B2 by eye:
         * frame D has one column that opens in red, the seventh from its left edge, and that column closes
           with nine strokes and a round sign: line 91, "Then this peasant came to make petition to him a
           ninth time" (the seventh and eighth petitions open in line 21 and in the middle of line 50);
         * counted from it, line 72 has the four like groups of "nfr", line 81 three times the basket (=k),
           line 82 again three times, line 94 the basket at its foot;
         * frame E goes on with line 98: the basket stands at the foot of 106 and 107, the field sign
           (of sxtj, peasant) in 117, 118, 123 and 124, the water signs in 119, two reeds and legs open 122, the eye 124.
         Frame D is thus lines 69-97 and frame E lines 98-125.
ENGLISH  Gardiner 1923, pp. 20-21. From the ninth petition on he translates B2 and prints its line numbers in
         his margin (B 2, 91; 95; 100; 105; 110; 115; 120; 125). Lines 69-90 of B2 are not built, because
         there his English follows the roll B1, whose wording differs.

Usage:  python3 scripts/import_eloquent_peasant.py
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
KEY = "eloquent-peasant"
PREFIX = f"verified-{KEY}-"
EID = PREFIX + "opening-ramesseum"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()

T = "{http://www.tei-c.org/ns/1.0}"
XID = "{http://www.w3.org/XML/1998/namespace}id"
AED_COMMIT = "462c722e0323e05641aea2eee8cdf1e27303d939"
TLA_R = "2NTZNJ65V5FZBCZ3BM55HZEQDQ"
AED_RAW = f"https://raw.githubusercontent.com/simondschweitzer/aed-tei/{AED_COMMIT}/files/"
AED_BLOB = f"https://github.com/simondschweitzer/aed-tei/blob/{AED_COMMIT}/files/"
UA = "TheosisLibrary/1.0 (https://theosislibrary.com; non-commercial research)"

SMB_ASSET = "https://id.smb.museum/digital-asset/"
SMB_OBJ = "https://id.smb.museum/object/606744"
IA_IIIF = "https://iiif.archive.org/image/iiif/3/"
JEA_ITEM = "in.ernet.dli.2015.70982"
JEA_DOC = "2015.70982.Journal-Of-Egyptian-Archaeology-Vol9"
JEA_PAGE = f"https://archive.org/details/{JEA_ITEM}/page/n17/mode/1up"
JEA_OCR = f"https://archive.org/download/{JEA_ITEM}/{JEA_DOC}_djvu.txt"
JEA_LEAF = (f"{IA_IIIF}{JEA_ITEM}%2f{JEA_DOC}_jp2.zip%2f{JEA_DOC}_jp2%2f{JEA_DOC}_" "{:04d}.jp2/full/max/0/default.jpg")

EID2 = PREFIX + "ninth-petition-berlin-3025"
TLA_B2 = "TTH5MM5DPRBI5MM2U5M5YT3RME"
MD_D = "https://smb.museum-digital.de/object/279329"
MD_E = "https://smb.museum-digital.de/object/279330"
JEA_PAGE20 = f"https://archive.org/details/{JEA_ITEM}/page/n30/mode/1up"
PHOTO = "photos/smb-asset-454246-P10499-PlA-C-recto.jpg"

# pages of the recto of P 10499 on the SMB photograph (left, top, right, bottom in its 9416 x 1181 pixels)
PAGES = {
    1: ("p10499-recto-page1-r001-007.jpg", (7150, 40, 9150, 1080)),
    2: ("p10499-recto-page2-r008-014.jpg", (6112, 40, 7150, 1080)),
    3: ("p10499-recto-page3-r015-021.jpg", (5390, 40, 6118, 1080)),
    4: ("p10499-recto-page4-r022-028.jpg", (4760, 40, 5275, 1080)),
    5: ("p10499-recto-page5-r029-034.jpg", (4205, 40, 4745, 1080)),
    6: ("p10499-recto-page6-r035-041.jpg", (2970, 40, 4225, 1080)),
    7: ("p10499-recto-page7-r042-048.jpg", (1440, 40, 2790, 1080)),
}
# lines on each page in the TLA text, and the older running count of its first line
PAGE_LINES = {1: (7, 1), 2: (7, 8), 3: (7, 15), 4: (7, 22), 5: (6, 29), 6: (7, 35), 7: (7, 42)}

# ----------------------------------------------------------------------------------------------
# Gardiner 1923, p. 7 (Introductory Narrative) and the first two lines of p. 8, typed from the page images.
# Gardiner prints his English in italics and, in upright type, the Egyptian words he leaves untranslated.
# Footnote numbers and the R numbers of his margin are left out. Paragraphs as printed. The closing
# quotation mark of the peasant's second speech is wanting in the print.
GARDINER = (
    "There was once a man whose name was Khunan\u016bp, a peasant of the Sekhet \u1e24m\u016bet; and he had "
    "a wife whose name was [Ma]rye.\n"
    "And this peasant said to her his wife: \u201cBehold I am going down into Egypt to [bring] food thence "
    "for my children. Go now, measure out for me the corn which is in the barn, the remainder of [last "
    "harvest\u2019s (?)] corn.\u201d Then he measured out to her [six (?)] gallons of corn.\n"
    "And this peasant said to his wife: \u201cBehold, [there are left over (?)] twenty gallons of corn to "
    "(be) food for thee and thy children; but make thou for me these six gallons of corn into bread and "
    "beer for every day in which [I shall be travelling (?)].\n"
    "So this peasant went down into Egypt, after that he had loaded his asses with rushes, rrmt-plants, "
    "natron, salt, sticks of......tyw, rods of Te-e\u1e25ew, leopard skins, wolf furs, bamboo (?), pebbles "
    "(?), tnm-plants, \u1e2bprwr-plants, s\ua723hwt, s\ua723skwt, m\u1ec9swt-plants, snwt-stones, "
    "\ua725b[\ua723]w-stones, \u1ec9bs\ua723-plants, \u1ec9nb\u1ec9-plants, doves, n\ua725rw-birds, "
    "wgs-birds, wbn-plants, tbsw-plants, gngnt, earth-hair, \u1ec9nst,\u2014full measure of all the goodly "
    "products of the Sekhet \u1e24m\u016bet. And this peasant departed southward toward Nen\u0113su and "
    "arrived in the vicinity of Per-fiofi to the north of Med\u0113ne; and he found a man standing on the "
    "river-bank named D\u1e25utnakht, the son of a man whose name was Isry, a vassal of the high steward "
    "Rensi, the son of Meru.\n"
    "And this D\u1e25utnakht said, when he saw asses belonging to this peasant which were desirable in his "
    "heart: \u201cWould that I had some potent idol that I might steal away the belongings of this peasant "
    "withal!\u201d Now the house of this D\u1e25utnakht was on the riverside path, which was narrow and not "
    "broad, equal to (?) the breadth of a loin-cloth; and the one side of it was under water, and the other "
    "under corn.\n"
    "And this D\u1e25utnakht said to his servant: \u201cGo, bring me a cloth from my house.\u201d And it was "
    "brought to him straightway."
)

# Words of the transcription that the archive.org OCR misreads or splits (checked against the page images).
# Every other word of the transcription must stand in the OCR text in the same order.
OCR_MISREADINGS = [
    # names and Egyptian words printed with diacritics (the word list splits them at the special letters)
    "bs", "d", "d", "d", "d", "e", "et", "et", "ew", "khunan", "m", "m", "m", "ma", "med", "nb", "ne", "nen",
    "nst", "p", "prwr", "rrmt", "su", "swt", "tbsw", "tnm", "tyw", "utnakht", "utnakht", "utnakht", "utnakht",
    # English words the OCR misreads: "[Ar (?)]" for [six (?)], "[/ shall" for [I shall, "southivard",
    # "ivhich" (twice), "tlie", "Xow", "Merit" for Meru, and two garbled "-stones"
    "i", "meru", "now", "six", "southward", "stones", "stones", "the", "which", "which",
]

# page, first words, last words of Gardiner's run, note
SECTIONS = [
    (1, "There was once a man", "he had loaded his asses",
     "Page 1 of the recto of P 10499, cut from the right-hand end of the museum's photograph of frames A to C; "
     "the blank start of the roll is at the right. Checked on the image: seven horizontal lines of hieratic, "
     "read from right to left, on a page broken into upright strips. The first line begins in red at the top "
     "right (the opening words of the tale). A stretch in the middle of the second line is in red, where line "
     "1,2 of the TLA text has {said2} ('And this peasant said to her his wife'), and the beginning of the "
     "fifth line is in red, where line 1,5 begins with the same words. Gardiner follows this papyrus here. "
     "His sentence 'So this peasant went down into Egypt, after that he had loaded his asses with rushes ...' "
     "begins in line 1,7 ({went}) and runs on through the list of goods on the next four pages; it is divided "
     "here at the ends of the pages, and its word 'with' ({with}) opens page 2. In line 1,4 the TLA editor "
     "changes two signs to read 'she measured for him' (braces and angle brackets); Gardiner translates what "
     "is written, 'he measured out to her'. In line 1,5 the TLA marks one unread word with ___; Gardiner fills "
     "the place with '[there are left over (?)]'."),
    (2, "with rushes,", "leopard skins,",
     "Page 2 of the recto, the first of four narrow columns in which the peasant's goods are listed, one "
     "article to a line. The page is badly broken. Checked on the image: the first signs of the lines stand "
     "on the strip at the right; the middle of the upper lines is a hole; the groups that close the entries "
     "stand on the strip at the left, where the first four can be made out: slanting strokes twice, then "
     "twice a sign over a short level bar, where Gardiner has two plants (rushes, rrmt-plants) and then "
     "natron and salt. The two lines at the foot are long and run across the page. This fits the TLA text, "
     "which has the ends of the words of lines 2,1, 2,3 and 2,4 and part of 2,5 in square brackets and its "
     "two longest entries in lines 2,6 and 2,7 ({l6}; {l7}). Because of the breaks the seven lines cannot be "
     "counted one by one on this page; it is fixed as page 2 by these marks and by its place between page 1 "
     "and the column that opens with a long line (page 3). Gardiner's English has one article for each line: "
     "with rushes; rrmt-plants; natron; salt; sticks of......tyw; rods of Te-e\u1e25ew; leopard skins."),
    (3, "wolf furs,", "s\ua723skwt,",
     "Page 3 of the recto, the second column of the list. Checked on the image: seven lines; the first is "
     "long, where line 3,1 of the TLA text has the one entry of three words on this page ({l1}, Gardiner's "
     "'wolf furs'); the others are short. The last signs of each line stand on a separate strip at the left. "
     "Gardiner's English has one article for each line: wolf furs; bamboo (?); pebbles (?); tnm-plants; "
     "\u1e2bprwr-plants; s\ua723hwt; s\ua723skwt (the TLA reads the last word {l7})."),
    (4, "m\u1ec9swt-plants,", "n\ua725rw-birds,",
     "Page 4 of the recto, the third column of the list. Checked on the image: seven lines of one word each. "
     "Every entry ends at the left with a closing group, either slanting strokes or a group with short "
     "level bars: strokes in lines 1, 4 and 5, bars in lines 2, 3, 6 and 7. In Gardiner's English lines 1, 4 and 5 "
     "are the plants of this page (m\u1ec9swt, \u1ec9bs\ua723, \u1ec9nb\u1ec9) and lines 2, 3, 6 and 7 its "
     "stones and birds (snwt-stones, \ua725b[\ua723]w-stones, doves, n\ua725rw-birds), one article for each "
     "line."),
    (5, "wgs-birds,", "\u1ec9nst,",
     "Page 5 of the recto, the fourth and last column of the list. Checked on the image: six lines of one word "
     "each, where the three columns before it have seven; page 5 of the TLA text has six lines. The closing "
     "groups stand on the strip at the left: slanting strokes in lines 2, 3 and 5, where Gardiner has "
     "wbn-plants, tbsw-plants and earth-hair, and short level bars in lines 1, 4 and 6 (wgs-birds, gngnt, "
     "\u1ec9nst). One "
     "article of Gardiner's English for each line. His sentence ends in the first line of the next page."),
    (6, "\u2014full measure", "when he saw",
     "Page 6 of the recto. Checked on the image: seven lines of prose in a large hand. In the last line a "
     "stretch in mid-line is written in red, with black words to its right and left; line 6,7 of the TLA text "
     "has {said} ('And this D\u1e25utnakht said', the formula that opens a speech) between {before} and "
     "{after}. The first line ({l1}) closes the list: 'full measure of all the goodly products of the Sekhet "
     "\u1e24m\u016bet'. Gardiner's sentence 'And this D\u1e25utnakht said, when he saw asses ...' runs on to "
     "the next page and is divided here at the end of line 6,7."),
    (7, "asses belonging to this peasant", "brought to him straightway.",
     "Page 7 of the recto. Checked on the image: seven lines of prose. Most of the sixth line is written in "
     "red, with black words before it at the right and one black word after it at the left; line 7,6 of the "
     "TLA text has {said} ('And this D\u1e25utnakht said to his servant') after {before} and before {after} "
     "('Go'). Gardiner's first words here continue the sentence begun in the red words at the foot of page 6. "
     "His 'And it was brought to him straightway' ends with the last word of line 7,7 ({last}). The words in "
     "square and angle brackets in line 7,1 are the TLA editor's."),
]


# ---------------------------- downloads -----------------------------------
def fetch(url):
    return subprocess.run(["curl", "-sL", "--compressed", "-m", "300", "-A", UA, url],
                          capture_output=True, check=True).stdout


def source(name, url, kind):
    """Cache a download under data/sources/eloquent-peasant/. kind: 'tei', 'jpeg' or 'text'; a wrong body (for
    example the HTML error page GitHub serves when busy) is not cached and the download is tried again."""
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
    out = re.sub(r"\s+", "", walk(el))
    return out.replace("\u2e22\u2e22", "\u2e22").replace("\u2e23\u2e23", "\u2e23")   # damaged and unclear at once


def tla_lines(tla_id):
    """{(page, line): (older running number, [(translit, word_id) | None for a gap])}"""
    root = parse_tei(source(f"aedtei/{tla_id}.xml", AED_RAW + f"{tla_id}.xml", "tei"))
    ab = root.find(f".//{T}body/{T}ab")
    out, cur = {}, [None]

    def walk(e):
        tag = e.tag.replace(T, "")
        if tag == "lb":
            # labels read "[1,1/alt 1]"; a few are miswritten in the file ("{7,1/alt 42]", "13,7/alt 92]")
            m = re.fullmatch(r"[\[{]?(\d+),(\d+)/alt (\d+)\]?", e.get("n"))
            if not m:
                raise RuntimeError(f"unexpected line label {e.get('n')!r}")
            cur[0] = (int(m.group(1)), int(m.group(2)))
            assert cur[0] not in out, cur[0]
            out[cur[0]] = (int(m.group(3)), [])
            return
        if tag == "w":
            out[cur[0]][1].append((render_word(e), e.get(XID)))
        elif tag == "gap":
            out[cur[0]][1].append(None)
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


def render(lines, page, hiero):
    n, first_old = PAGE_LINES[page]
    assert sorted(l for p, l in lines if p == page) == list(range(1, n + 1)), page
    egy, hie = [], []
    for ln in range(1, n + 1):
        old, words_ = lines[(page, ln)]
        assert old == first_old + ln - 1, (page, ln, old)
        tw, hw = [], []
        for w in words_:
            if w is None:
                tw.append('<span class="lacuna">[\u2026]</span>')
                hw.append('<span class="lacuna">[\u2026]</span>')
            else:
                tw.append(w[0])
                h = hiero.get(w[1], "")
                hw.append(h if h else f"<em>{w[0]}</em>")
        egy.append(f"<sup>{page},{ln}</sup>" + " ".join(tw))
        hie.append(f"<sup>{page},{ln}</sup>" + " ".join(hw))
    return "<br>".join(egy), "<br>".join(hie)


# ---------------------------- Gardiner ------------------------------------
def words(s):
    return re.findall(r"[a-zA-Z0-9]+", s.lower())


def check_against_ocr(mine, first, last, allowed):
    """Every word of the transcription must be in the OCR text in order, apart from OCR_MISREADINGS."""
    ocr = source("jea9_1923_djvu.txt", JEA_OCR, "text").read_text(encoding="utf-8", errors="replace")
    toks = words(ocr)
    mt = words(mine)

    def find(seq, start=0):
        for k in range(start, len(toks) - len(seq) + 1):
            if toks[k:k + len(seq)] == seq:
                return k
        raise RuntimeError(f"OCR anchor not found: {seq}")

    ka = find(words(first))
    kb = find(words(last), ka)
    win = toks[ka:kb + len(words(last))]
    sm = difflib.SequenceMatcher(None, mt, win, autojunk=False)
    bad = sorted(w for op, i1, i2, _, _ in sm.get_opcodes() if op in ("replace", "delete") for w in mt[i1:i2])
    if bad != sorted(allowed):
        raise RuntimeError("Gardiner: transcription words without a counterpart in the OCR text differ from "
                           f"the recorded list: {bad}")


def run(block, first, last, start):
    flat = block.replace("\n", " ")
    i = flat.index(first, start)
    j = flat.index(last, i) + len(last)
    return flat[i:j], i, j


# ---------------------------- images --------------------------------------
def save(im, name):
    im = im.convert("RGB")
    if max(im.size) > 2000:
        im.thumbnail((2000, 2000), Image.LANCZOS)
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    im.save(SCAN_DIR / name, "JPEG", quality=82, optimize=True)


def build_scans():
    Image.MAX_IMAGE_PIXELS = None
    recto = Image.open(io.BytesIO(source(PHOTO, SMB_ASSET + "454246", "jpeg").read_bytes()))
    assert recto.size == (9416, 1181), recto.size
    for name, box in PAGES.values():
        save(recto.crop(box), name)
    for asset, frame, name, x0, x1 in B2_CUTS:
        im = Image.open(io.BytesIO(source(f"photos/smb-asset-{asset}-P3025-{frame}.jpg", f"{SMB_ASSET}{asset}",
                                          "jpeg").read_bytes()))
        assert im.size == {"D": (4005, 1181), "E": (3951, 1181)}[frame], im.size
        save(im.crop((x0, 0, x1, 1140)), name)
    for leaf in (17, 18, 30, 31):
        source(f"gardiner1923_pages/leaf{leaf:04d}.jpg", JEA_LEAF.format(leaf), "jpeg")


BRACKETS = ("Signs restored by the editor are in square brackets, signs the scribe left out in angle brackets, "
            "signs written in error in braces, damaged signs in half brackets.")


# ---------------------------- B2: the ninth petition ----------------------
# (digital asset, frame, file, left, right): cuts in the pixels of the photograph
B2_CUTS = [
    (2675794, "D", "p3025-frame-d-l091-097.jpg", 0, 1060),
    (2675824, "E", "p3025-frame-e-l098-110.jpg", 1975, 3951),
    (2675824, "E", "p3025-frame-e-l111-125.jpg", 0, 2010),
]
B2_MARK = "<em>[line 126, not on this photograph]</em>"
# (first line, last line, English, note). Gardiner 1923, pp. 20-21, typed from the page images; footnote and margin
# numbers and the heading "Conclusion" left out.
B2_SECTIONS = [
    (91, 97,
     "<p>Then this peasant came to make petition to him a ninth time, and said: \u201cO high steward, my lord! The "
     "tongue of men is their stand-balance. The balance it is which searches out deficiencies. Deal punishment upon "
     "him who should be punished, and none shall resemble thy rectitude ......falsehood, its business (?) is settled "
     "(?). Truth returneth confronting it (?). Truth is the wealth (?) of falsehood; it causes to flourish (?), it is "
     "not......ed.</p>",
     "The left end of the museum\u2019s photograph of frame D: seven columns, read from right to left. "
     "The first opens in red with {l91red}, \u2018Then this peasant came\u2019, and closes "
     "with nine strokes and a round sign, \u2018a ninth time\u2019; it is the only column of the frame that opens in red. "
     "The papyrus has no line numbers: the other columns were counted from this one. The dots are Gardiner\u2019s, for "
     "words he did not translate (lines 95 and 97)."),
    (98, 110,
     "<p>If falsehood walk (abroad), it strayeth, it doth not cross in the ferry-boat, it maketh no progress (?). As "
     "for him who grows rich through it, he hath no children, he hath no heirs upon earth. He who sails with it (for "
     "a cargo), reaches not land, his boat does not moor at its city.</p><p>\u201cBe not heavy, who are not light; do "
     "not lag, who dost not haste. Be not partial; do not listen to \u27e8thy\u27e9 heart. Veil not thy face from one "
     "whom thou knowest. Be not blind to one whom thou hast beheld. Rebuff not him who puts a claim upon thee. "
     "Forsake thou this sluggishness, in order that thy maxim \u2018Do (good) unto him who does (good) to "
     "thee\u2019 may be reported, yea in the hearing of all mankind, and in order that (?) a man may invoke (thee) "
     "concerning his own right cause. A sluggard has no yesterday; one deaf to justice has no companion; the "
     "rapacious man has no holiday.</p>",
     "The right half of the museum\u2019s photograph of frame E: thirteen columns, 98 at the right edge. "
     "Frame E carries on where frame D ends. Checked on the photograph: the basket sign (=k, "
     "\u2018thou\u2019, \u2018thy\u2019) stands at the foot of the ninth and tenth columns, as in lines 106 ({l106}) and 107 "
     "({l107}). The last clause ends with the first words of line 111, {l111}, \u2018the rapacious man\u2019, on the next "
     "picture."),
    (111, 125,
     "<p>He against whom accusation is brought (?) becomes a poor man, and the poor man will be a petitioner; the "
     "enemy becomes a slayer (?). Behold, I make petition to thee, and thou hearest it not. I will go and make "
     "petition on thy behalf to Anubis.\u201d</p><p>Then the high steward Rensi, the son of Meru, caused two "
     "apparitors to go and bring him back. And this peasant was afraid, thinking that it was being done in order to "
     "punish him for this speech which he had spoken.</p><p>And this peasant said: \u201cThe approach of a thirsty "
     "man to the waters, the reaching of a suckling\u2019s lips after milk, such is a death which has been desired to "
     "be seen in its coming, when his death comes tardily to him.\u201d</p><p>But the high steward Rensi, the son of "
     "Meru, said: \u201cFear not, peasant. Behold, thou shalt arrange to live (?) with me.\u201d</p><p>And this "
     "peasant said (?): \u201cAm I to live saying \u2018Let me eat of thy bread and drink " + B2_MARK + "</p>",
     "The left half of the museum\u2019s photograph of frame E: fifteen columns, 125 at the left edge. "
     "Checked on the photograph: the field sign of {sxtj}, \u2018peasant\u2019, stands in lines 117, 118, 123 "
     "and 124, the water signs in 119, and line 122 opens with two reeds and a pair of legs ({l122}). Line 121 is "
     "damaged by a crack. The first words of line 111 are translated at the end of the previous section. Frame E stops "
     "in the middle of the peasant\u2019s question; its end, \u2018(of) thy (beer)\u2019 to eternity?\u2019, is line 126, and "
     "a marker stands for it in both columns."),
]
# (misread letters and diacritics; every word was read on the page images)
B2_OCR_MISREADINGS = ["be", "him", "live", "meru", "meru", "o", "was", "when", "who"]


def b2_lines():
    """{line: [(translit, word_id) | None]} for B2; the Amherst scraps before line 1 are skipped."""
    ab = parse_tei(source(f"aedtei/{TLA_B2}.xml", AED_RAW + f"{TLA_B2}.xml", "tei")).find(f".//{T}body/{T}ab")
    out, cur = {}, [None]

    def walk(e):
        tag = e.tag.replace(T, "")
        if tag == "lb":
            m = re.fullmatch(r"\[(?:B2, )?(\d+)\]", e.get("n"))
            assert m or e.get("n").startswith("[Amherst"), e.get("n")
            cur[0] = int(m.group(1)) if m else None
            if m:
                assert cur[0] not in out, cur[0]
                out[cur[0]] = []
        elif tag in ("w", "gap"):
            if cur[0]:
                out[cur[0]].append((render_word(e), e.get(XID)) if tag == "w" else None)
        else:
            for c in e:
                walk(c)

    for c in ab:
        walk(c)
    assert sorted(out) == list(range(1, 143))
    return out


def b2_entry():
    lines, hiero = b2_lines(), tla_hiero(TLA_B2)

    def q(n, i, j):
        return " ".join(w[0] for w in lines[n][i:j] if w)

    quotes = {"l91red": q(91, 0, 3), "l106": q(106, len(lines[106]) - 2, None), "l107": q(107, len(lines[107]) - 2, None),
              "l111": q(111, 0, 3), "sxtj": q(117, 1, 2), "l122": q(122, 0, 1)}
    assert q(91, 0, 1) == "jwi\u032f.jn" and quotes["sxtj"] == "s\u1e2b,tj" and q(125, 0, 1) == "\u02bfn\u1e2b".replace("\u02bf", "\ua725"), quotes
    secs = []
    for (a, b, eng, note), cut in zip(B2_SECTIONS, B2_CUTS):
        egy, hie = [], []
        for n in range(a, b + 1):
            ws = lines[n]
            egy.append(f"<sup>{n}</sup>" + " ".join(w[0] if w else '<span class="lacuna">[\u2026]</span>' for w in ws))
            hie.append(f"<sup>{n}</sup>" + " ".join((hiero.get(w[1]) or f"<em>{w[0]}</em>") if w else
                                                    '<span class="lacuna">[\u2026]</span>' for w in ws))
        if b == 125:
            egy.append(B2_MARK)
            hie.append(B2_MARK)
        secs.append({
            "section": f"B2 {a}-{b}",
            "original_ref": f"pBerlin P 3025, frame {cut[1]}, lines {a}-{b} (B2 {a}-{b}); Gardiner 1923, p. "
                            f"{'20' if a == 91 else '20-21' if a == 98 else '21'}",
            "original_text": "<br>".join(egy), "edition_text": "<br>".join(hie), "text": eng,
            "scan_pages": [f"{KEY}/{cut[2]}"], "scan_note": note.format(**quotes),
        })
    intro = (
        "<p>The peasant has come before the high steward Rensi eight times and has had no answer. In his ninth and "
        "last petition he speaks of the tongue as a balance and of falsehood as a bad cargo, and ends by saying that "
        "he will take his plea to Anubis, god of the dead. Rensi sends two men to bring him back. The peasant expects "
        "to be punished; Rensi tells him not to be afraid.</p>"
        "<p>The passage is given from the Berlin papyrus P 3025, known as B2, a 12th Dynasty roll written in upright "
        "columns that are read from right to left. It is the copy that keeps the end of the tale. The Berlin museum "
        "has photographs of two of its frames online: frame D, with lines 69-97, and frame E, with lines 98-125. "
        "Given here are lines 91-125. For lines 69-90, the eighth petition, Gardiner\u2019s English follows another "
        "roll (P 3023, or B1), and no open photograph was found of the last lines, 126-142, in which the petitions "
        "are read out and judgment is given.</p>"
        "<p>The Egyptian is the transliteration of the Thesaurus Linguae Aegyptiae (edition by Peter Dils), numbered "
        "by the lines of the papyrus. " + BRACKETS + " The hieroglyphic transcription is the TLA\u2019s. The English "
        "is Alan Gardiner\u2019s of 1923; from the ninth petition on he translates this roll and prints its line numbers "
        "in his margin.</p>")
    return {
        "id": EID2, "slug": EID2,
        "title": "Tale of the Eloquent Peasant: the ninth petition (Berlin papyrus 3025, lines 91-125)",
        "language": "Egyptian (transliteration and hieroglyphs) / English",
        "source": "Papyrus Berlin P 3025 (photographs: Staatliche Museen zu Berlin, \u00c4gyptisches Museum und "
                  "Papyrussammlung / Sandra Stei\u00df) + TLA transliteration and hieroglyphs (AED-TEI, CC BY-SA 4.0) + "
                  "A. H. Gardiner, The Eloquent Peasant, Journal of Egyptian Archaeology 9 (1923)",
        "description": "The peasant\u2019s last petition to the high steward Rensi, and how he is called back, on the "
                       "Berlin roll B2, with the TLA text and Gardiner\u2019s English.",
        "introduction": intro,
        "translator_notes": [
            "Gardiner calls the first part of the petition \u2018exceedingly obscure\u2019. The dots and (?) are his own; "
            "round brackets mark words he adds for the sense, angle brackets a word he supplies.",
            "His footnote numbers, the line numbers of his margin and his heading \u2018Conclusion\u2019 (before "
            "\u2018Then the high steward Rensi\u2019, line 115) are left out. \u2018Be not heavy, who are not light\u2019 "
            "stands as printed.",
            "In lines 124-125 the papyrus has the words for \u2018caused to live\u2019; Gardiner takes them as a slip for "
            "\u2018said\u2019, hence his \u2018said (?)\u2019.",
        ],
        "translation": secs,
        "verification": {
            "scan_source": "Staatliche Museen zu Berlin, \u00c4gyptisches Museum und Papyrussammlung, P 3025, frames D "
                           "and E (digital assets 2675794 and 2675824, photo Sandra Stei\u00df): "
                           f"{MD_D} and {MD_E} ; images {SMB_ASSET}2675794 and {SMB_ASSET}2675824",
            "scan_license": "CC BY-NC-SA as stated on the museum\u2019s records at smb.museum-digital.de "
                            "(\u00c4gyptisches Museum und Papyrussammlung, Staatliche Museen zu Berlin / Sandra "
                            "Stei\u00df)",
            "scan_manuscript": "Berlin, \u00c4gyptisches Museum und Papyrussammlung, P 3025 (copy B2 of the Eloquent "
                               "Peasant), 12th Dynasty; frames D and E, lines 91-125",
            "scan_mapping": "Checked by eye on the museum\u2019s photographs against the TLA text. The papyrus and the "
                            "records give no line numbers. Frame D has 29 columns, and one of them, the seventh from the "
                            "left, opens in red and closes with nine strokes: line 91, the opening of the ninth petition. "
                            "The columns counted from it agree with the text: line 72 has the repeated groups of the word "
                            "nfr, line 81 three baskets (=k), line 94 a basket at its foot. Frame E has 28 columns and "
                            "goes on with line 98: baskets at the foot of 106 and 107, the field sign of \u2018peasant\u2019 in 117, 118, 123 "
                            "and 124, water signs in 119, two reeds and legs at the head of 122.",
            "scan_mapping_urls": [MD_D, MD_E, AED_BLOB + f"{TLA_B2}.xml", JEA_PAGE20],
            "scan_local_paths": [f"{KEY}/{c[2]}" for c in B2_CUTS],
            "original_text_source": "Thesaurus Linguae Aegyptiae, Der beredte Bauer (Version B2), pBerlin P 3025, edition "
                                    "by Peter Dils; TLA database extract (urn:nbn:de:kobv:b4-opus4-29190) via AED-TEI "
                                    f"(S. D. Schweitzer), commit {AED_COMMIT[:8]}: {AED_BLOB}{TLA_B2}.xml",
            "original_text_license": "CC BY-SA 4.0 (BBAW / SAW Leipzig, Thesaurus Linguae Aegyptiae; AED-TEI)",
            "translation_source": "Alan H. Gardiner, The Eloquent Peasant, Journal of Egyptian Archaeology 9 (1923), pp. "
                                  "5-25, Ninth Petition and Conclusion, pp. 20-21; typed from the page images of the "
                                  f"archive.org copy: {JEA_PAGE20}",
            "translation_license": "public domain (published 1923)",
            "translator": "Alan H. Gardiner (1923)",
            "verified_date": TODAY,
        },
    }


def main():
    build_scans()
    check_against_ocr(GARDINER, "There was once a man whose name was", "brought to him straightway",
                      OCR_MISREADINGS)
    check_against_ocr(" ".join(re.sub(r"<[^>]+>", " ", b[2].replace(B2_MARK, "")) for b in B2_SECTIONS), "Then this peasant came to make "
                      "petition to him a ninth time", "of thy bread and drink", B2_OCR_MISREADINGS)
    (SRC / "gardiner1923_transcription.txt").write_text(
        "Alan H. Gardiner, The Eloquent Peasant, Journal of Egyptian Archaeology 9 (1923), pp. 7-8: the\n"
        "Introductory Narrative as far as the end of line R 48 of the TLA count.\n"
        "Typed from the page images (gardiner1923_pages/); written by scripts/import_eloquent_peasant.py.\n\n"
        + GARDINER + "\n", encoding="utf-8")

    lines, hiero = tla_lines(TLA_R), tla_hiero(TLA_R)
    assert min(lines) == (1, 1) and max(lines) == (31, 8) and lines[(31, 8)][0] == 229, (min(lines), max(lines))

    def q(page, ln, i, j):
        return " ".join(w[0] for w in lines[(page, ln)][1][i:j])

    def whole(page, ln):
        return " ".join(w[0] for w in lines[(page, ln)][1])

    quotes = {
        1: {"said2": q(1, 2, 7, 14), "went": q(1, 7, 0, 7), "with": q(2, 1, 0, 1)},
        2: {"l6": whole(2, 6), "l7": whole(2, 7)},
        3: {"l1": whole(3, 1), "l7": whole(3, 7)},
        4: {}, 5: {},
        6: {"said": q(6, 7, 3, 6), "before": q(6, 7, 0, 3), "after": q(6, 7, 6, 8), "l1": whole(6, 1)},
        7: {"said": q(7, 6, 5, 11), "before": q(7, 6, 0, 5), "after": q(7, 6, 11, 12), "last": q(7, 7, 11, 12)},
    }
    assert quotes[1]["said2"].startswith("\u1e0fd.jn s\u1e2b,tj pn") and q(1, 5, 0, 7) == quotes[1]["said2"], quotes[1]
    assert quotes[1]["with"] == "m" and quotes[6]["said"].startswith("\u1e0fd.jn Nm,tj-n\u1e2bt"), quotes
    assert quotes[7]["said"].startswith("\u1e0fd.jn") and quotes[7]["after"] == "jz", quotes[7]

    secs, pos = [], 0
    for page, first, last, note in SECTIONS:
        n, old = PAGE_LINES[page]
        egy, hie = render(lines, page, hiero)
        eng, i, pos = run(GARDINER, first, last, pos)
        secs.append({
            "section": f"R{old}-{old + n - 1}",
            "original_ref": f"pBerlin P 10499 recto, page {page}, lines {page},1-{page},{n} (R {old}-{old + n - 1} "
                            f"in the older running count); Gardiner 1923, p. {'7-8' if page == 7 else '7'}",
            "original_text": egy,
            "edition_text": hie,
            "text": eng,
            "scan_pages": [f"{KEY}/{PAGES[page][0]}"],
            "scan_note": note.format(**quotes[page]),
        })
    # the sections, put end to end, are Gardiner's text (the dash after the list follows its comma without a space)
    assert (re.sub(r"\s+", "", "".join(s["text"] for s in secs)) == re.sub(r"\s+", "", GARDINER)), \
        "sections do not add up to Gardiner"

    intro = (
        "<p>The Tale of the Eloquent Peasant was composed in the 12th Dynasty and is set some two centuries "
        "earlier, under a king of Herakleopolis. A peasant of the Wadi Natrun goes down to Egypt with his asses "
        "to trade for food. A vassal of the high steward Rensi tricks him and seizes the asses; the peasant "
        "appeals to the high steward, who is so taken with his speech that the king has him kept waiting, so "
        "that he will go on speaking and his words can be written down. After nine petitions he is given "
        "justice.</p>"
        "<p>This entry gives the opening of the tale as it stands on the Ramesseum papyrus (Berlin P 10499, "
        "known as R): the peasant and his wife, the list of the goods he loads on his asses, his journey south "
        "towards Herakleopolis, and the vassal who sees the asses and lays his trap by the riverside path. R is "
        "the only copy that keeps the first lines of the tale.</p>"
        "<p>The papyrus was found in 1896 in a tomb under the Ramesseum at Thebes, in a box of papyri. It is a "
        "small roll written on both sides in pages of short horizontal lines: the Eloquent Peasant on the front, "
        "the Story of Sinuhe on the back. The Berlin museum dates it to the 12th Dynasty (with the 12th to 13th "
        "as a variant); it is usually placed in the late Middle Kingdom.</p>"
        "<p>The museum's photograph shows the first frames of the roll with the pages side by side, the first at "
        "the right. Each section here is one page, shown on its own cut from that photograph: a first page of "
        "seven long lines, four narrow columns with the list of goods (one article to a line), and two pages of "
        "seven lines in a larger hand. Formulas such as 'And this peasant said' are written in red, and their "
        "places on the pages were used to tie each page to its lines.</p>"
        "<p>The ninth petition is given in a second entry, from the Berlin roll P 3025. The rest of the tale is "
        "not given. The eighth page is on the same photograph, but from its fourth "
        "line Gardiner's English follows the other Berlin roll, whose wording differs; no open photograph of "
        "the later pages of this roll was found, and no open photograph was found of the main Berlin "
        "roll, P 3023.</p>"
        "<p>The Egyptian is the transliteration of the Thesaurus Linguae Aegyptiae (edition by Peter Dils), "
        "numbered by page and line of the papyrus. " + BRACKETS + " The hieroglyphic transcription is the "
        "TLA's. The English is Alan Gardiner's translation of 1923. Gardiner does not divide by line; the notes "
        "say where a sentence runs from one page to the next.</p>")

    scans = [f"{KEY}/{v[0]}" for v in PAGES.values()]
    entry = {
        "id": EID, "slug": EID,
        "title": "Tale of the Eloquent Peasant: the opening (Ramesseum papyrus, pages 1-7)",
        "language": "Egyptian (transliteration and hieroglyphs) / English",
        "source": "Papyrus Berlin P 10499 recto (photograph: Staatliche Museen zu Berlin, \u00c4gyptisches Museum "
                  "und Papyrussammlung / Sandra Stei\u00df) + TLA transliteration and hieroglyphs (AED-TEI, CC "
                  "BY-SA 4.0) + A. H. Gardiner, The Eloquent Peasant, Journal of Egyptian Archaeology 9 (1923)",
        "description": "The opening of the Tale of the Eloquent Peasant on the Ramesseum papyrus in Berlin: the "
                       "peasant, his list of goods and the trap by the riverside path, page by page on the "
                       "museum's photograph with the TLA text and Gardiner's English.",
        "introduction": intro,
        "translator_notes": [
            "Gardiner's names against the TLA text: Khunan\u016bp is \u1e2awi.n-Jnpw; the Sekhet \u1e24m\u016bet "
            "(S\u1e2b,t-\u1e25m\ua723,t, 'Field of Salt') is the Wadi Natrun; Te-e\u1e25ew is the oasis of "
            "Farafra; Nen\u0113su (Nn-nswt) is Herakleopolis. Gardiner read the name of the vassal as "
            "D\u1e25utnakht; the TLA reads it Nm,tj-n\u1e2bt (Nemtynakht).",
            "Gardiner left in transliteration the names of plants, stones and birds that he could not identify, "
            "and they stand here as he printed them. He prints his English in italics and these words in upright "
            "type; that difference is not kept here.",
            "Gardiner's footnote numbers and the line numbers of his margin (R 5, R 10, R 20, R 30, R 35, R 40, "
            "R 45, R 50) are left out. The closing quotation mark of the peasant's second speech is wanting in "
            "the print and has not been added.",
            "Square brackets in the English are Gardiner's own, for words he restores where the papyrus is "
            "broken; (?) marks his doubts.",
        ],
        "translation": secs,
        "verification": {
            "scan_source": "Staatliche Museen zu Berlin, \u00c4gyptisches Museum und Papyrussammlung, P 10499, "
                           "photograph of frames A to C, recto (digital asset 454246, photo Sandra Stei\u00df): "
                           f"{SMB_OBJ} ; image {SMB_ASSET}454246",
            "scan_license": "CC BY-SA 4.0 as stated on the museum's record (search.smb.museum, obj 606744: "
                            "'Staatliche Museen zu Berlin, \u00c4gyptisches Museum und Papyrussammlung / Sandra "
                            "Stei\u00df CC BY-SA 4.0'); the photographs of this papyrus are marked CC BY-NC-SA on "
                            "smb.museum-digital.de",
            "scan_manuscript": "Berlin, \u00c4gyptisches Museum und Papyrussammlung, P 10499 (Ramesseum papyrus "
                               "A), recto; found 1896 in a tomb under the Ramesseum, Thebes; late Middle Kingdom "
                               "(museum: 12th Dynasty, variant 12th-13th); pages 1-7 of the Eloquent Peasant "
                               "(copy R), lines 1,1-7,7",
            "scan_mapping": "Checked by eye on the museum's photograph against the page and line count of the "
                            "TLA text. Page 1, at the right-hand end with the blank start of the roll beyond it, "
                            "has seven lines, begins in red and has red in the middle of line 2 and at the "
                            "beginning of line 5, where the TLA text has the formula 'And this peasant said to "
                            "his wife'. Four narrow columns of short entries follow, as pages 2 to 5 of the TLA "
                            "text (the list of goods): the first is broken, with two long lines at its foot "
                            "(lines 2,6 and 2,7); the second, third and fourth have 7, 7 and 6 lines, the "
                            "second opening with a long line (3,1); the closing groups of the entries on pages "
                            "2, 4 and 5 change with the plants, minerals, stones and birds of the list. Page 6 has "
                            "seven lines with red in the middle of the last, and page 7 seven lines with red in "
                            "the sixth, where lines 6,7 and 7,6 have the formula 'And this Nemtynakht said'.",
            "scan_mapping_urls": [SMB_OBJ, AED_BLOB + f"{TLA_R}.xml", JEA_PAGE],
            "scan_local_paths": scans,
            "original_text_source": "Thesaurus Linguae Aegyptiae, Der beredte Bauer (Version R), pRamesseum A = "
                                    "pBerlin P 10499 recto, edition by Peter Dils; TLA database extract "
                                    "(urn:nbn:de:kobv:b4-opus4-29190) via AED-TEI (S. D. Schweitzer), commit "
                                    f"{AED_COMMIT[:8]}: {AED_BLOB}{TLA_R}.xml",
            "original_text_license": "CC BY-SA 4.0 (BBAW / SAW Leipzig, Thesaurus Linguae Aegyptiae; AED-TEI)",
            "translation_source": "Alan H. Gardiner, The Eloquent Peasant, Journal of Egyptian Archaeology 9 "
                                  "(1923), pp. 5-25, Introductory Narrative, pp. 7-8; typed from the page images "
                                  f"of the archive.org copy: {JEA_PAGE}",
            "translation_license": "public domain (published 1923)",
            "translator": "Alan H. Gardiner (1923)",
            "verified_date": TODAY,
        },
    }
    PUB.mkdir(parents=True, exist_ok=True)
    (PUB / f"{EID}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")

    entry2 = b2_entry()
    (PUB / f"{EID2}.json").write_text(json.dumps(entry2, indent=2, ensure_ascii=False), encoding="utf-8")

    coll = {
        "collection": {
            "key": KEY,
            "prefix": PREFIX,
            "label": "Tale of the Eloquent Peasant",
            "group": "Egypt",
            "date_sort": -1850,
            "author_name": "Papyri Berlin P 10499 and P 3025 (Middle Kingdom, c. 1850-1650 BCE)",
            "source_url": SMB_OBJ,
            "critical_edition": "Thesaurus Linguae Aegyptiae, ed. P. Dils (AED-TEI)",
            "translator_name": "Alan H. Gardiner (1923)",
            "original_lang_label": "Egyptian \u00b7 TLA transliteration",
            "original_lang_code": "egy",
            "edition_label": "Hieroglyphic transcription (TLA, Unicode)",
            "search_terms": "eloquent peasant khunanup khuninpu khun-anup beredte bauer berlin 10499 3025 ramesseum "
                            "rensi nemtynakht wadi natrun herakleopolis middle kingdom tale gardiner",
            "description": "The Tale of the Eloquent Peasant as far as an open photograph of a papyrus reaches: "
                           "the opening on the Ramesseum papyrus in Berlin (pages 1-7) and the ninth petition on the "
                           "Berlin roll P 3025 (lines 91-125), with the TLA transliteration and hieroglyphs and Gardiner's English.",
        },
        "texts": [{
            "id": EID, "slug": EID, "order": 1, "title": entry["title"], "author_id": "pberlin-p-10499-recto",
            "language": "Egyptian", "era": "Ancient Near East", "tradition": "egyptian", "category": "literature",
            "date_approx": "c. 1800-1650 BCE (late Middle Kingdom copy)", "century": -18,
            "source": entry["source"], "description": entry["description"],
            "themes": ["eloquent-peasant", "middle-kingdom", "tale", "egypt", "papyrus", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [
                {"file": f"{KEY}/{PAGES[p][0]}",
                 "caption": f"pBerlin P 10499 recto, page {p}, lines {p},1-{p},{PAGE_LINES[p][0]} "
                            f"(R {PAGE_LINES[p][1]}-{PAGE_LINES[p][1] + PAGE_LINES[p][0] - 1})"} for p in PAGES]},
        }, {
            "id": EID2, "slug": EID2, "order": 2, "title": entry2["title"], "author_id": "pberlin-p-3025",
            "language": "Egyptian", "era": "Ancient Near East", "tradition": "egyptian", "category": "literature",
            "date_approx": "c. 1850-1800 BCE (12th Dynasty copy)", "century": -19,
            "source": entry2["source"], "description": entry2["description"],
            "themes": ["eloquent-peasant", "middle-kingdom", "tale", "justice", "egypt", "papyrus", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": f"{KEY}/{c[2]}",
                                 "caption": f"pBerlin P 3025, frame {c[1]}, lines {b[0]}-{b[1]}"}
                                for c, b in zip(B2_CUTS, B2_SECTIONS)]},
        }],
        "authors": [
            {"id": "pberlin-p-10499-recto", "name": "Papyrus Berlin P 10499 (Ramesseum papyrus A), recto",
             "dates": "late Middle Kingdom (c. 1800-1650 BCE)", "century": -18, "era": "Ancient Near East",
             "tradition": "egyptian", "language": "Egyptian",
             "bio": "Hieratic roll found in 1896 in a tomb under the Ramesseum at Thebes, with the Tale of the "
                    "Eloquent Peasant on the front and the Story of Sinuhe on the back."},
            {"id": "pberlin-p-3025", "name": "Papyrus Berlin P 3025", "dates": "12th Dynasty (c. 1850-1800 BCE)",
             "century": -19, "era": "Ancient Near East", "tradition": "egyptian", "language": "Egyptian",
             "bio": "Hieratic roll of the 12th Dynasty in Berlin, copy B2 of the Tale of the Eloquent Peasant, which "
                    "keeps the end of the tale."},
        ],
    }
    COLL.parent.mkdir(parents=True, exist_ok=True)
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {EID}: {len(secs)} sections, {EID2}: {len(B2_SECTIONS)} sections; "
          f"{len(PAGES) + len(B2_CUTS)} images; {COLL.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
