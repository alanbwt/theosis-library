#!/usr/bin/env python3
"""
import_dispute_with_ba.py -- the Dispute of a Man with his Ba (pBerlin P 3024, lines 3-154), from the ten
photographic plates of Erman's edition of 1896 and the museum's colour photographs.

Collection key: dispute-with-ba
  verified-dispute-with-ba-berlin-3024    10 sections, one for each of Erman's plates

Chain of evidence
-----------------
1. OBJECT   Berlin, Aegyptisches Museum und Papyrussammlung, P 3024, the only copy: 155 vertical columns
            ("lines") of hieratic, 12th Dynasty (museum: 1853-1806 BCE). The beginning is lost; some scraps of
            it are in New York (P. Amherst III) and are not used here.
2. SCANS    (a) Adolf Erman, Gespraech eines Lebensmueden mit seiner Seele, Abhandlungen der Koeniglichen
            Preussischen Akademie der Wissenschaften zu Berlin 1896, Tafel 1-10: photographic plates of the
            papyrus itself (archive.org abhandlungenderk1896deut, leaves 345, 347 ... 363). Printed sideways;
            turned upright here.
            Mapping, documented on the plates: each caption gives its lines ("Tafel 1 (Zeile 1-16)",
            2: 17-32, 3: 33-47, 4: 48-63, 5: 64-78, 6: 79-94, 7: 95-110, 8: 111-125, 9: 126-140, 10: 141-155)
            and a number label is mounted above every fifth column. All ten were opened, the labels read and
            the columns counted. Tafel 2 and Tafel 10 are blurred in the archive.org scan (their captions and
            labels can still be read).
            (b) Staatliche Museen zu Berlin, colour photographs by Sandra Steiss: digital assets 2647565
            (31 columns), 2675787 (frame D, 31 columns) and 2675788 (frame E, 30 columns). Compared column by
            column at both ends and in the middle with Erman's plates they are lines 64-94, 95-125 and
            126-155. Each is cut in two between the columns that divide Erman's plates (78/79, 110/111,
            140/141), with a little overlap.
3. ORIGINAL Thesaurus Linguae Aegyptiae, "Der Lebensmuede", edition by Peter Dils; TLA database extract
            (urn:nbn:de:kobv:b4-opus4-29190) as converted to TEI by S. D. Schweitzer, AED-TEI
            (github.com/simondschweitzer/aed-tei, commit 462c722e), CC BY-SA 4.0: transliteration with the
            line numbers of the papyrus, and Unicode hieroglyphs.
4. ENGLISH  Adolf Erman, The Literature of the Ancient Egyptians, translated by Aylward M. Blackman (London:
            Methuen, 1927), "The dispute with his soul of one who is tired of life", pp. 86-92 (archive.org
            literatureofanci0000unse_q0r2, leaves 134-140). Typed from the page images and checked word by
            word against the archive.org OCR.
            Erman leaves some lines out or only summarises them (in italics). Those lines are taken out of
            the Egyptian and the English alike, and the same bracketed marker stands in both columns (DROPS).
            Where he prints dashes for words he did not translate, the dashes are kept.

Usage:  python3 scripts/import_dispute_with_ba.py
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
KEY = "dispute-with-ba"
PREFIX = f"verified-{KEY}-"
EID = PREFIX + "berlin-3024"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()

T = "{http://www.tei-c.org/ns/1.0}"
XID = "{http://www.w3.org/XML/1998/namespace}id"
AED_COMMIT = "462c722e0323e05641aea2eee8cdf1e27303d939"
TLA = "XZIG534KFVGODK6N7G5RP7SSDE"
AED_RAW = f"https://raw.githubusercontent.com/simondschweitzer/aed-tei/{AED_COMMIT}/files/"
AED_BLOB = f"https://github.com/simondschweitzer/aed-tei/blob/{AED_COMMIT}/files/"
UA = "TheosisLibrary/1.0 (https://theosislibrary.com; non-commercial research)"

IA_IIIF = "https://iiif.archive.org/image/iiif/3/"
SMB_ASSET = "https://id.smb.museum/digital-asset/"
SMB_OBJ = "https://smb.museum-digital.de/object/6192"
ABH = "abhandlungenderk1896deut"
ABH_LEAF = f"{IA_IIIF}{ABH}%2f{ABH}_jp2.zip%2f{ABH}_jp2%2f{ABH}_" "{:04d}.jp2/full/max/0/default.jpg"
ABH_PAGE = f"https://archive.org/details/{ABH}/page/n345/mode/1up"
LIT = "literatureofanci0000unse_q0r2"
LIT_LEAF = f"{IA_IIIF}{LIT}%2f{LIT}_jp2.zip%2f{LIT}_jp2%2f{LIT}_" "{:04d}.jp2/full/max/0/default.jpg"
LIT_OCR = f"https://archive.org/download/{LIT}/{LIT}_djvu.txt"
LIT_PAGE = f"https://archive.org/details/{LIT}/page/n134/mode/1up"

# Erman's plates: number -> (first line, last line), from the printed captions; leaf = 343 + 2 * number
PLATES = {1: (1, 16), 2: (17, 32), 3: (33, 47), 4: (48, 63), 5: (64, 78), 6: (79, 94), 7: (95, 110),
          8: (111, 125), 9: (126, 140), 10: (141, 155)}
# colour photographs: plate -> (digital asset, left, right) in the pixels of the photograph
COLOUR = {5: (2647565, 1475, 3065), 6: (2647565, 0, 1575), 7: (2675787, 1486, 3077), 8: (2675787, 20, 1586),
          9: (2675788, 1530, 3086), 10: (2675788, 0, 1628)}
ASSET_SIZE = {2647565: (3065, 1181), 2675787: (3077, 1181), 2675788: (3086, 1181)}
COLOUR_BOTTOM = 1125      # the papyrus; the museum's credit line below is given in scan_source

# Lines or parts of lines that Erman does not translate: line -> (first kept word, last kept word + 1), None = none
DROPS = {1: None, 2: None, 3: (5, 8), 43: (0, 2), **{n: None for n in range(44, 51)}, 51: (8, 9),
         80: (0, 3), 81: None, 82: None, 83: None, 84: None, 85: (4, 7), 154: (0, 5), 155: None}
M1 = "<em>[lines 1-3, broken; not translated by Erman, not shown]</em>"
M2 = "<em>[lines 43-47; Erman gives only a summary, not shown]</em>"
M3 = "<em>[lines 48-51; Erman gives only a summary, not shown]</em>"
M4 = "<em>[lines 80-85; Erman gives only a summary, not shown]</em>"
M5 = "<em>[lines 154-155, the copyist\u2019s closing note; not translated by Erman, not shown]</em>"
# where the marker stands in the Egyptian: line it is printed in front of ("<") or behind (">")
MARK_AT = {1: ("<", 3, M1), 3: (">", 43, M2), 4: ("<", 51, M3), 6: (">", 80, M4), 10: (">", 154, M5)}

D = "\u2013 \u2013 \u2013 \u2013"
ABH_NAME = "Lo, my name is abhorred,"
WHOM = "To whom do I speak to-day?"
DEATH = "Death is before me to-day"
YONDER = "Why he that is yonder will be"


def st(*lines):
    return "<p>" + "<br>".join(lines) + "</p>"


# Erman / Blackman 1927, pp. 86-92, typed from the page images. Footnote numbers are left out, as are the
# headings "[First poem.]" and so on and the passages in which Erman summarises (all but one are in italics).
ENGLISH = {
    1: f"<p>{M1}</p><p>Then opened I my mouth unto my soul, that I might answer what it had said: This is too much "
       f"for me at present, that my soul speaketh not with me {D}. My soul goeth forth; it shall stand there for "
       f"me {D}. It fleeth on the day of misfortune.</p><p>Behold, my soul thwarteth me, and I hearken not unto "
       f"it, and drag me to death ere I be come to it, and cast me upon the fire in order to burn me {D}. May it "
       "draw nigh to me on the day of misfortune and stand upon yon side, as a mourner doth</p>",
    2: f"<p>{D}. My soul, it is foolish, to hold back (?) one that is sorrowful on account of life; lead (?) me to "
       "death, ere I be come to it, and make the West pleasant for me. Is that then something grievous? "
       f"{D} Tread thou upon wrongdoing. The unhappy one will endure: Th\u014dth will judge me, he that contenteth "
       "the gods; Khons will defend me, he, the scribe of Right; R\u0113 will hearken unto my words, he that "
       f"guideth (?) the sun\u2019s ship; Isdes will maintain my cause {D}. My distress is heavy upon me and he "
       "beareth it for me . . . The gods avert the secret of my body.</p><p>This is what my soul said unto me in "
       f"answer: Thou art not a man (of high degree) {D} (and yet) thou carest for good things</p>",
    3: "<p>like one that possesseth treasures.</p><p>I said: I go not away so long as that one remaineth on the "
       f"earth {D} I will carry thee away. Thy lot (?) is to die, while thy name liveth on, and yonder is the "
       f"place where one alighteth {D}. If my soul will hearken unto me {D} and its heart agreeth (?) with me, it "
       "will be happy. I will cause it to reach the West, like the soul of one that is buried in his pyramid, "
       f"and at whose burial there stood a survivor.</p><p>{M2}</p>",
    4: f"<p>{M3}</p><p>Be so kind, my soul and my brother, and become mine heir (?), who shall make offering and "
       "stand upon my tomb on the day of burial, that he may prepare (?) the funeral bed.</p><p>Then my soul "
       "opened its mouth to me, to answer what I had said: If thou callest burial to mind, it is sadness, it is "
       "the bringing of tears, it is making a man sorrowful, it is haling a man from his house and casting him "
       "upon the hill. Never wilt thou go forth again to behold the sun. They that builded in granite and "
       "fashioned a hall (?) in the pyramid, that achieved what is goodly in this goodly work\u2014when the "
       "builders are become gods, then their offering-tables are empty (and they are) even as the weary ones</p>",
    5: "<p>which die upon the dyke without a survivor; the flood hath taken its end (of them) and likewise the "
       "heat of the sun, and the fish of the river-bank hold converse with them.</p><p>Hearken thou unto me, lo, "
       "it is good for a man when he hearkeneth. Follow the glad day and forget care.</p><p>A man of humble "
       "birth tilleth his field and loadeth his harvest on to a ship, that he may tow (it) . . ., when his "
       "festival approacheth. He seeth that the night of the flood (?) cometh on, keepeth watch in the ship "
       "until dusk, and goeth forth with his wife and his children; they perish upon the lake, endangered (?) in "
       "the night amid the crocodiles. <em>Then he sitteth him down and when he</em> hath a share in the voice "
       "<em>(i.e. can speak again?), he saith:</em> I am not weeping for that maid, who cannot come forth from "
       "the West to another woman upon earth; I am troubled for her children</p>",
    6: "<p>that are broken in the egg, that behold the face of the crocodile before they are yet alive.</p>"
       f"<p>{M4}</p><p>Then opened I my mouth to my soul, that I might answer what it had said:</p>"
       + st(ABH_NAME, "Lo, more than the odour of carrion", "On days in summer, when the sky is hot.")
       + st(ABH_NAME, "Lo, more than catching fish", "On the day of the catch, when the sky is hot.")
       + st(ABH_NAME, "Lo, more than the odour of birds,", "More than the hill of willows with the geese.")
       + st(ABH_NAME, "Lo, more than the odour of fishermen,",
            "More than the shores of the swamps, when they have fished."),
    7: st(ABH_NAME, "Lo, more than the odour of crocodiles,", "More than sitting on . . ., where are the crocodiles.")
       + st(ABH_NAME, "Lo, more than that of a wife", "When lies are told against her to the husband.")
       + st(ABH_NAME, "Lo, more than that of a stalwart child",
            "Against whom it is said, he . . . to him that hateth him,")
       + st(ABH_NAME, "Lo, more than that of a . . . city,", "(Than) that of a rebel, whose back is seen.")
       + st(WHOM, "Brothers are evil,", "Friends of to-day, they are not lovable.")
       + st(WHOM, "Men are covetous,", "Every one seizeth his neighbour\u2019s goods.")
       + st(WHOM, "Gentleness hath perished,", "Insolence hath come to all men.")
       + st(WHOM, "He that hath a contented countenance is bad,", "Good is disregarded in every place.")
       + st(WHOM, "He that maketh wrathful a (good) man by his evil deeds,",
            "The same moveth all men to laughter, when his iniquity is grievous."),
    8: st(WHOM, "Men rob,", "Every man seizeth his neighbour\u2019s (goods).")
       + st(WHOM, "The sick man is the trusty friend,", "The brother that is with him, hath become the enemy")
       + st(WHOM, "None remembereth the past,", "None at this moment doeth good to him that hath done it.")
       + st(WHOM, "Brothers are evil,", "A man is treated as an enemy (?) in spite of (?) a right disposition.")
       + st(WHOM, "Faces are invisible,", "Every man hath his face downcast against his brethren.")
       + st(WHOM, "Hearts are covetous,", "The man on whom men rely, hath no heart.")
       + st(WHOM, "There are none that are righteous,", "The earth is given over to the workers of iniquity.")
       + st(WHOM, "A trusty friend is lacking,",
            "A man is treated as one that is unknown, albeit (?) he have made (himself) known."),
    9: st(WHOM, "There is none that is peaceable;", "That one who went (?) with him, he is not existent (?).")
       + st(WHOM, "I am laden with misery,", "And lack a trusty friend.")
       + st("To whom do I speak to day?", "The sin that smiteth the land,", "It hath no end.")
       + st(DEATH, "As when a sick man becometh whole,", "As when one walketh abroad after sickness.")
       + st(DEATH, "As the odour of myrrh,", "As when one sitteth under the sail on a windy day.")
       + st(DEATH, "As the odour of lotus flowers,", "As when one sitteth on the shore of drunkenness.")
       + st(DEATH, "As a well-trodden (?) path,", "As when a man returneth from the war unto his house.")
       + st(DEATH, "As a clearing of the sky,", "As a man . . . to that which he knew not."),
    10: st(DEATH, "As when a man longeth to see his house again,",
           "After he hath spent many years in captivity.")
        + st(YONDER, "One that . . . as a living god,", "And will inflict punishment for sin on him that doeth it.")
        + st(YONDER, "One that standeth in the sun\u2019s ship,",
             "And will therein assign the choicest things unto the temples.")
        + st(YONDER, "A man of knowledge, and he is not hindered,", "And he petitioneth R\u0113 when he speaketh.")
        + f"<p>This is what my soul said unto me: Cast aside (?) lamentation, my comrade, my brother {D}. I will "
        "abide here, if thou rejectest the West. But when thou reachest the West, and thy body is united with the "
        f"earth, then I will alight after that thou restest. Let us have an abode together.</p><p>{M5}</p>",
}

# Words of the transcription that have no counterpart in the archive.org OCR (its misreadings; checked on the page
# images; diacritics split words). Every other word must stand in the OCR in the same order.
OCR_MISREADINGS = ["covetous", "endangered", "lamentation", "my", "r", "th", "th", "wrongdoing"]

NOTES = {
    1: "Erman\u2019s photograph shows columns 1-16, with number labels over 5, 10 and 15. The top and foot of many "
       "columns are broken away. Checked on the plate: sixteen columns, read from right to left; only "
       "pieces of the first two are left. Lines 1-3 as far as {w3} are left out of both columns: Erman gives no translation of them "
       "(his introduction says only that man and soul are arguing \u2018before certain judges, whose tongue is "
       "not biased\u2019). \u2018Then opened I my mouth\u2019 is {open}, in line 3. The dashes are Erman\u2019s, for "
       "words he did not translate (lines 6, 8-9 and 14).",
    2: "Erman\u2019s photograph shows columns 17-32, with labels over 20, 25 and 30; the scan of this plate in the "
       "Internet Archive copy is blurred, but the columns and the caption can be made out. Checked on the plate: "
       "sixteen columns; parts of columns 26 to 28 are broken away."
       " The dashes are Erman\u2019s, for words he did not translate: line 17; {tree} (lines 20-21); part "
       "of 27-28; and {alive} (lines 31-32). His last sentence here ends with the first words of line 33, on the next "
       "plate.",
    3: "Erman\u2019s photograph shows columns 33-47, with labels over 35, 40 and 45. Checked on the plate: fifteen "
       "columns; the head of column 39 is broken away. \u2018like one that possesseth "
       "treasures\u2019 is {rich}, at the head of line 33. The dashes are Erman\u2019s (parts of lines 34-35, 37-39 "
       "and 39-40). From the third word of line 43 to line 47 he only summarises what the man promises to do for "
       "his soul; those lines are left out of both columns.",
    4: "Erman\u2019s photograph shows columns 48-63, with labels over 50, 55 and 60. Checked on the plate: sixteen "
       "columns. Lines 48-51 as far as {west} are left out of both columns, because Erman summarises them; the "
       "last word of line 51, {kind}, begins \u2018Be so kind\u2019. The sentence about the builders runs on to the "
       "next plate and is divided where line 63 ends ({weary}, \u2018even as the weary ones\u2019).",
    5: "Erman\u2019s photograph shows columns 64-78, with labels over 65, 70 and 75. The colour photograph is the "
       "right half of the museum\u2019s photograph of the same stretch, fifteen columns, 64 at the right edge; it "
       "was compared with the plate at both ends. Checked on both. The words in italics are Erman\u2019s own, to make "
       "sense of {share} (line 76). His remarks between the soul\u2019s advice and the tale are left out. The last "
       "sentence is divided where line 78 ends ({children}, \u2018for her children\u2019).",
    6: "Erman\u2019s photograph shows columns 79-94, with labels over 80, 85 and 90. The colour photograph is the "
       "left half of the museum\u2019s photograph, sixteen columns, 94 at the left edge; compared with the plate at "
       "both ends. Checked on both. From {tale} in line 80 to the fourth word of line 85 stands a second tale, of "
       "a man who asks his wife for his supper; Erman, who says he understands still less of it than of the first, does not translate it, and "
       "it is left out of both columns. The last words of the fourth stanza, \u2018of the swamps, when they have "
       "fished\u2019, translate line 95, on the next plate.",
    7: "Erman\u2019s photograph shows columns 95-110, with labels over 95, 100, 105 and 110. The colour photograph is "
       "the right half of the museum\u2019s frame D, sixteen columns, 95 at the right edge; compared with the plate "
       "at both ends. Checked on both. Line 95 begins with the end of the stanza about the fishermen, given in the "
       "previous section. The second poem, \u2018To whom do I speak to-day?\u2019, begins in line 103 ({whom}). The "
       "last line of the stanza \u2018He that maketh wrathful\u2019 translates the first words of line 111, on the next plate.",
    8: "Erman\u2019s photograph shows columns 111-125, with labels over 115, 120 and 125. The colour photograph is "
       "the left half of the museum\u2019s frame D, fifteen columns, 125 at the left edge; compared with the plate at "
       "both ends. Checked on both. The first words of line 111 are translated at the end of the previous section. "
       "The question that opens the next stanza, and the word {none}, already stand at the end of line 125 and are "
       "translated in the next section.",
    9: "Erman\u2019s photograph shows columns 126-140, with labels over 130, 135 and 140. The colour photograph is "
       "the right half of the museum\u2019s frame E, fifteen columns, 126 at the right edge; compared with the plate "
       "at both ends. Checked on both. \u2018To whom do I speak to-day? There is none\u2019 translates the end of line "
       "125, on the previous plate. The third poem, \u2018Death is before me to-day\u2019, begins in line 130 "
       "({death}); the same words at the end of line 140 open the stanza given in the next section.",
    10: "Erman\u2019s photograph shows columns 141-155, with labels over 145, 150 and 155; the scan of this plate in "
        "the Internet Archive copy is blurred. The colour photograph is the left half of the museum\u2019s frame E, "
        "fifteen columns, and is clear. Checked on both. \u2018Death is before me to-day\u2019 translates the end of "
        "line 140, on the previous plate. The dashes are Erman\u2019s, for {offer} (lines 149-150). The copyist\u2019s "
        "closing note, {colophon}, begins in red at the foot of line 154 and fills line 155, all in red on the "
        "colour photograph; Erman does not translate it and it is left out of both columns.",
}


# ---------------------------- downloads -----------------------------------
def fetch(url):
    return subprocess.run(["curl", "-sL", "--compressed", "-m", "300", "-A", UA, url],
                          capture_output=True, check=True).stdout


def source(name, url, kind):
    """Cache a download under data/sources/dispute-with-ba/. kind: 'tei', 'jpeg' or 'text'; a wrong body (for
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


def tla_lines():
    """{line: [(translit, word_id) | None for a gap]} for the Berlin papyrus (the Amherst scraps are skipped)."""
    root = parse_tei(source(f"aedtei/{TLA}.xml", AED_RAW + f"{TLA}.xml", "tei"))
    ab = root.find(f".//{T}body/{T}ab")
    out, cur = {}, [None]

    def walk(e):
        tag = e.tag.replace(T, "")
        if tag == "lb":
            lab = e.get("n").strip("[]")
            if lab == "pBerlin P 3024, (x+)1":
                cur[0] = 1
            elif lab.isdigit():
                cur[0] = int(lab)
            else:
                assert lab.startswith("pAmherst 3"), lab
                cur[0] = None
                return
            assert cur[0] not in out, cur[0]
            out[cur[0]] = []
            return
        if tag in ("w", "gap"):
            if cur[0] is not None:
                out[cur[0]].append((render_word(e), e.get(XID)) if tag == "w" else None)
        else:
            for c in e:
                walk(c)

    for c in ab:
        walk(c)
    assert sorted(out) == list(range(1, 156))
    return out


def tla_hiero(tla_id):
    p = source(f"aedtei/{tla_id}_hiero.xml", AED_RAW + f"{tla_id}_hiero.xml", "tei")
    txt = p.read_text(encoding="utf-8")
    return {m.group(1): m.group(2).strip() for m in re.finditer(r'<w corresp="src:([^"]+)">([^<]*)</w>', txt)}


def render(lines, plate, hiero):
    a, b = PLATES[plate]
    side, at, mark = MARK_AT.get(plate, ("", 0, ""))
    egy, hie = [], []
    for n in range(a, b + 1):
        keep = DROPS.get(n, (0, None))
        if keep is None:
            continue
        tw, hw = [], []
        for w in lines[n][keep[0]:keep[1]]:
            if w is None:
                tw.append('<span class="lacuna">[\u2026]</span>')
                hw.append('<span class="lacuna">[\u2026]</span>')
            else:
                h = hiero.get(w[1], "")
                tw.append(w[0])
                hw.append(h if h else f"<em>{w[0]}</em>")
        for lst, ws in ((egy, tw), (hie, hw)):
            if side == "<" and n == at:
                lst.append(mark)
            lst.append(f"<sup>{n}</sup>" + " ".join(ws))
            if side == ">" and n == at:
                lst.append(mark)
    return "<br>".join(egy), "<br>".join(hie)


# ---------------------------- Erman / Blackman ----------------------------
def words(s):
    return re.findall(r"[a-zA-Z0-9]+", s.lower())


def plain(html):
    s = re.sub(r"<em>\[lines .*?</em>", " ", html)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()


def check_against_ocr():
    ocr = source("erman1927_q0r2_djvu.txt", LIT_OCR, "text").read_text(encoding="utf-8", errors="replace")
    ka = ocr.index("Then opened I my mouth unto my soul")
    win = words(ocr[ka:ocr.index("Let us have an abode together", ka) + 29])
    mt = words(" ".join(plain(ENGLISH[p]) for p in PLATES))
    sm = difflib.SequenceMatcher(None, mt, win, autojunk=False)
    bad = sorted(w for op, i1, i2, _, _ in sm.get_opcodes() if op in ("replace", "delete") for w in mt[i1:i2])
    if bad != sorted(OCR_MISREADINGS):
        raise RuntimeError(f"Erman: words without a counterpart in the OCR differ from the recorded list: {bad}")


# ---------------------------- images --------------------------------------
def save(im, name):
    im = im.convert("RGB")
    if max(im.size) > 2000:
        im.thumbnail((2000, 2000), Image.LANCZOS)
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    im.save(SCAN_DIR / name, "JPEG", quality=82, optimize=True)


def plate_file(p):
    a, b = PLATES[p]
    return f"p3024-erman-1896-taf{p:02d}-l{a:03d}-{b:03d}.jpg"


def colour_file(p):
    a, b = PLATES[p]
    return f"p3024-colour-l{a:03d}-{b:03d}.jpg"


def images(p):
    """The clearer picture first: the colour photograph where there is one."""
    return ([f"{KEY}/{colour_file(p)}"] if p in COLOUR else []) + [f"{KEY}/{plate_file(p)}"]


def build_scans():
    Image.MAX_IMAGE_PIXELS = None
    for p in PLATES:
        leaf = 343 + 2 * p
        raw = source(f"plates/erman1896-leaf{leaf:04d}.jpg", ABH_LEAF.format(leaf), "jpeg").read_bytes()
        im = Image.open(io.BytesIO(raw)).rotate(-90, expand=True)      # printed sideways
        w, h = im.size
        save(im.crop((int(w * 0.01), int(h * 0.02), w, int(h * 0.94))), plate_file(p))
    for p, (asset, x0, x1) in COLOUR.items():
        im = Image.open(io.BytesIO(source(f"photos/smb-asset-{asset}-P3024.jpg", f"{SMB_ASSET}{asset}",
                                          "jpeg").read_bytes()))
        assert im.size == ASSET_SIZE[asset], im.size
        save(im.crop((x0, 0, x1, COLOUR_BOTTOM)), colour_file(p))
    for leaf in range(134, 141):
        source(f"erman1927_pages/leaf{leaf:04d}.jpg", LIT_LEAF.format(leaf), "jpeg")


BRACKETS = ("Signs restored by the editor are in square brackets, signs the scribe left out in angle brackets, "
            "signs written in error in braces, damaged signs in half brackets.")


def main():
    build_scans()
    check_against_ocr()
    (SRC / "erman1927_transcription.txt").write_text(
        "Adolf Erman, The Literature of the Ancient Egyptians, tr. A. M. Blackman (1927), pp. 86-92.\n"
        "Typed from the page images (erman1927_pages/); written by scripts/import_dispute_with_ba.py.\n\n"
        + "\n\n".join(f"[plate {p}] {plain(ENGLISH[p])}" for p in PLATES) + "\n", encoding="utf-8")

    lines, hiero = tla_lines(), tla_hiero(TLA)

    def q(n, i, j):
        return " ".join(w[0] for w in lines[n][i:j] if w)

    quotes = {
        "w3": q(3, 1, 5), "open": q(3, 5, 8) + " " + q(4, 0, 2), "tree": q(20, 6, 7) + " " + q(21, 0, 6),
        "alive": q(31, 6, 8) + " " + q(32, 0, 4), "rich": q(33, 0, 2), "west": q(51, 6, 8), "kind": q(51, 8, 9),
        "weary": q(63, 5, 7), "share": q(76, 0, 6), "children": q(78, 6, 8), "tale": q(80, 3, 5),
        "whom": q(103, 3, 8), "none": q(125, 9, 10), "death": q(130, 3, 8),
        "offer": q(149, 3, 7) + " " + q(150, 0, 7), "colophon": q(154, 5, 8) + " " + q(155, 0, 8),
    }
    # the cuts fall where the notes say they do
    bare = lambda *a: re.sub(r"[\[\]{}\u2e22\u2e23\u3008\u3009]", "", q(*a))
    for at, want in (((3, 5, 7), "jw wpi\u032f.n"), ((43, 0, 3), "qrs =f jw"), ((51, 7, 9), "jmn,t w\ua723\u1e25"),
                     ((80, 2, 5), "=sn jw n\u1e0fs"), ((85, 3, 6), "wpw,tj.pl jw wpi\u032f.n"),
                     ((154, 4, 8), "n-sp jwi\u032f =f pw")):
        assert bare(*at) == want, (at, bare(*at))

    secs = []
    for p, (a, b) in PLATES.items():
        egy, hie = render(lines, p, hiero)
        shown = [n for n in range(a, b + 1) if DROPS.get(n, 1) is not None]
        secs.append({
            "section": f"{a}-{b}",
            "original_ref": f"pBerlin P 3024, lines {shown[0]}-{shown[-1]}; Erman 1896, Tafel {p}; Erman 1927, "
                            f"p. {PAGES[p]}",
            "original_text": egy,
            "edition_text": hie,
            "text": ENGLISH[p],
            "scan_pages": images(p),
            "scan_note": f"Tafel {p} of Erman\u2019s edition is captioned \u2018Zeile {a}-{b}\u2019. "
                         + NOTES[p].format(**quotes),
        })

    intro = (
        "<p>A man worn out by misfortune argues with his own soul, his <em>ba</em>, about death. The man longs for "
        "it and begs his soul to stay with him; the soul answers that burial is only sorrow, that even the "
        "builders of pyramids are forgotten, and that he should follow the glad day. The man replies in four "
        "poems: on his ruined name, on a world where no one can be trusted, on death as a homecoming, and on the "
        "blessed dead. At the end the soul agrees to share his lot. The work was composed in the Middle Kingdom, "
        "and is also known as the Dialogue of a Man with his Soul or The Man who was Tired of Life.</p>"
        "<p>It is known from one papyrus, Berlin P 3024, a roll of the 12th Dynasty (the museum gives "
        "1853-1806 BCE) said to come from the tombs of Thebes and sold in London in 1837 with the collection of "
        "Giovanni d\u2019Athanasi. It has 155 lines, written in upright columns and read from right to left. The "
        "beginning is lost.</p>"
        "<p>The sections follow the ten photographic plates of Adolf Erman\u2019s first edition (1896). Each plate is "
        "captioned with its lines and has a number over every fifth column. For lines 64-155 a colour photograph "
        "by the Berlin museum is shown as well, cut to the same columns.</p>"
        "<p>Four passages are left out, because the English does not translate them: the broken lines 1-3, lines "
        "43-51 (what the man promises to do for his soul), lines 80-85 (a short tale of a man and his wife) and "
        "the copyist\u2019s closing note in lines 154-155. A bracketed marker stands at each place in both columns. "
        "The scraps of the lost beginning in New York (Papyrus Amherst III) are not covered.</p>"
        "<p>The Egyptian is the transliteration of the Thesaurus Linguae Aegyptiae (edition by Peter Dils), "
        "numbered by the lines of the papyrus. " + BRACKETS + " The hieroglyphic transcription is the TLA\u2019s. "
        "The English is Aylward Blackman\u2019s of 1927, made from Erman\u2019s German. Dashes and dots in it are "
        "Erman\u2019s own, for words he could not translate.</p>")

    scans = [f for p in PLATES for f in images(p)]
    entry = {
        "id": EID, "slug": EID,
        "title": "Dispute of a Man with his Ba (Berlin papyrus 3024)",
        "language": "Egyptian (transliteration and hieroglyphs) / English",
        "source": "Papyrus Berlin P 3024 (plates in A. Erman, Gespr\u00e4ch eines Lebensm\u00fcden mit seiner Seele, "
                  "1896; photographs: Staatliche Museen zu Berlin, \u00c4gyptisches Museum und Papyrussammlung / "
                  "Sandra Stei\u00df) + TLA transliteration and hieroglyphs (AED-TEI, CC BY-SA 4.0) + A. Erman, The "
                  "Literature of the Ancient Egyptians, tr. A. M. Blackman (1927)",
        "description": "An Egyptian of the Middle Kingdom argues with his own soul about death. The one surviving "
                       "papyrus, column by column in photographs, with the TLA text and the English of Erman and "
                       "Blackman.",
        "introduction": intro,
        "translator_notes": [
            "Blackman translated from Erman\u2019s German. More recent readings of this "
            "difficult text, the TLA\u2019s among them, differ from Erman\u2019s in many places.",
            "What Erman calls the soul is the ba, the part of a person that could leave the body at death. The West "
            "is the land of the dead. \u2018He that is yonder\u2019 is a usual way of speaking of the dead.",
            "Erman\u2019s footnotes, his headings for the four poems and his linking remarks in italics are left out. "
            "In the tale of the man on the ship a few of his italic words are kept, because they carry the "
            "sentence. In the stanza on \u2018the sin that smiteth the land\u2019, \u2018to day\u2019 stands without its hyphen, as printed.",
            "In lines 87-103 the Egyptian says at each stanza \u2018through you\u2019 (m-\ua725 =k) where "
            "the English has a second \u2018Lo\u2019.",
        ],
        "translation": secs,
        "verification": {
            "scan_source": "Adolf Erman, Gespr\u00e4ch eines Lebensm\u00fcden mit seiner Seele (Abhandlungen der "
                           "K\u00f6niglichen Preu\u00dfischen Akademie der Wissenschaften zu Berlin, 1896), Tafel 1-10, "
                           "photographic plates of the papyrus, Smithsonian Libraries copy on archive.org: "
                           f"{ABH_PAGE} . Colour photographs of lines 64-155: Staatliche Museen zu Berlin, "
                           "\u00c4gyptisches Museum und Papyrussammlung, P 3024, photo Sandra Stei\u00df (digital assets "
                           f"2647565, 2675787, 2675788): {SMB_OBJ} ; images {SMB_ASSET}2647565 , "
                           f"{SMB_ASSET}2675787 , {SMB_ASSET}2675788",
            "scan_license": "Erman\u2019s plates: public domain (published 1896). Museum photographs: CC BY-NC-SA as "
                            "stated on the museum\u2019s records at smb.museum-digital.de (\u00c4gyptisches Museum und "
                            "Papyrussammlung, Staatliche Museen zu Berlin / Sandra Stei\u00df)",
            "scan_manuscript": "Berlin, \u00c4gyptisches Museum und Papyrussammlung, P 3024; 12th Dynasty (museum: "
                               "1853-1806 BCE); from the tombs of Thebes according to the sale catalogue of the "
                               "d\u2019Athanasi collection, 1837 (TLA); lines 1-155",
            "scan_mapping": "Documented on the plates: each of Erman\u2019s ten plates is captioned with its lines (1-16, "
                            "17-32, 33-47, 48-63, 64-78, 79-94, 95-110, 111-125, 126-140, 141-155) and carries a "
                            "number label over every fifth column; all ten were opened, the labels read and the "
                            "columns counted. The museum\u2019s colour photographs have no numbers; they were compared "
                            "with the plates column by column at both ends and at the cut in the middle, and the "
                            "columns were counted (31, 31 and 30: lines 64-94, 95-125, 126-155). The last column of "
                            "the third is in red, where line 155 has the copyist\u2019s closing note.",
            "scan_mapping_urls": [ABH_PAGE, SMB_OBJ, AED_BLOB + f"{TLA}.xml"],
            "scan_local_paths": scans,
            "original_text_source": "Thesaurus Linguae Aegyptiae, Der Lebensm\u00fcde, pAmherst 3 + pBerlin P 3024, "
                                    "edition by Peter Dils; TLA database extract (urn:nbn:de:kobv:b4-opus4-29190) "
                                    f"via AED-TEI (S. D. Schweitzer), commit {AED_COMMIT[:8]}: {AED_BLOB}{TLA}.xml",
            "original_text_license": "CC BY-SA 4.0 (BBAW / SAW Leipzig, Thesaurus Linguae Aegyptiae; AED-TEI)",
            "translation_source": "Adolf Erman, The Literature of the Ancient Egyptians: Poems, Narratives, and "
                                  "Manuals of Instruction, translated into English by Aylward M. Blackman (London: "
                                  "Methuen, 1927), pp. 86-92; typed from the page images of the archive.org copy: "
                                  + LIT_PAGE,
            "translation_license": "public domain in the United States (published 1927)",
            "translator": "Aylward M. Blackman, from Adolf Erman (1927)",
            "verified_date": TODAY,
        },
    }
    PUB.mkdir(parents=True, exist_ok=True)
    (PUB / f"{EID}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")

    pages = []
    for p, (a, b) in PLATES.items():
        for f in images(p):
            what = "museum photograph" if "colour" in f else f"Erman 1896, Tafel {p}"
            pages.append({"file": f, "caption": f"pBerlin P 3024, lines {a}-{b} ({what})"})
    coll = {
        "collection": {
            "key": KEY,
            "prefix": PREFIX,
            "label": "Dispute of a Man with his Ba",
            "group": "Egypt",
            "date_sort": -1840,
            "author_name": "Papyrus Berlin P 3024 (12th Dynasty, c. 1850-1800 BCE)",
            "source_url": SMB_OBJ,
            "critical_edition": "Thesaurus Linguae Aegyptiae, ed. P. Dils (AED-TEI)",
            "translator_name": "A. M. Blackman, from A. Erman (1927)",
            "original_lang_label": "Egyptian \u00b7 TLA transliteration",
            "original_lang_code": "egy",
            "edition_label": "Hieroglyphic transcription (TLA, Unicode)",
            "search_terms": "dispute dialogue man ba soul tired of life lebensmueder lebensm\u00fcde berlin 3024 death "
                            "is before me today to whom do i speak today middle kingdom erman blackman",
            "description": "A man weary of life argues with his own soul about death, in the one papyrus that "
                           "preserves the work, Berlin P 3024 of the 12th Dynasty: photographs of all its columns, "
                           "with the TLA transliteration and hieroglyphs and the English of Erman and Blackman.",
        },
        "texts": [{
            "id": EID, "slug": EID, "order": 1, "title": entry["title"], "author_id": "pberlin-p-3024",
            "language": "Egyptian", "era": "Ancient Near East", "tradition": "egyptian", "category": "literature",
            "date_approx": "c. 1850-1800 BCE (12th Dynasty)", "century": -19,
            "source": entry["source"], "description": entry["description"],
            "themes": ["dispute-with-ba", "soul", "death", "middle-kingdom", "egypt", "papyrus", "verified"],
            "is_first_translation": False, "status": "published", "scans": {"pages": pages},
        }],
        "authors": [
            {"id": "pberlin-p-3024", "name": "Papyrus Berlin P 3024", "dates": "12th Dynasty (c. 1850-1800 BCE)",
             "century": -19, "era": "Ancient Near East", "tradition": "egyptian", "language": "Egyptian",
             "bio": "Hieratic roll of the 12th Dynasty in Berlin, the only copy of the Dispute of a Man with his Ba."},
        ],
    }
    COLL.parent.mkdir(parents=True, exist_ok=True)
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {EID}: {len(secs)} sections; {len(scans)} images; {COLL.relative_to(ROOT)}")


PAGES = {1: "86", 2: "86-87", 3: "87", 4: "87-88", 5: "88", 6: "88-89", 7: "89-90", 8: "90-91", 9: "91-92", 10: "92"}

if __name__ == "__main__":
    main()
