#!/usr/bin/env python3
"""
import_merneptah_stele.py -- the Victory Stele of Merneptah ("Israel Stele"), Cairo CG 34025
(JE 31408), year 5 of Merneptah, c. 1208 BCE.

One entry, seven sections of four lines each (28 lines in all). Every section has the
photograph of exactly those four rows of the stele, the hieroglyphic text of those lines
and Breasted's 1906 English of those lines.

Chain of evidence
-----------------
1. PHOTOGRAPHS    Wikimedia Commons, photographs of the stele in the Egyptian Museum, Cairo:
                    lines 1-16   "Merneptah Stele 2022 12.jpg" (Onceinawhile, 2022, CC BY-SA 4.0),
                                 frontal view of the upper rows;
                    lines 17-28  "Merneptah Stele 2022 11.jpg" (Onceinawhile, 2022, CC BY-SA 4.0),
                                 the lower rows, taken at an angle (the importer straightens each
                                 band so the incised rules run level);
                    whole stele  "Kairo Museum Merenptah-Stele 01.jpg" (Olaf Tausch, 2019, CC BY 3.0);
                    close view   'Closeup of the Merenptah Stele, mentioning ysrỉꜣr ("Israel").jpg'
                                 (Darer101, 2023, CC BY-SA 4.0): part of lines 26-28.
                  Petrie's plate XIV (a hand copy) and the retouched Wellcome photograph were used
                  as reference only and are not published.
2. ORIGINAL TEXT  The hieroglyphic text of the St Andrews Corpus: "Merneptah stela", encoded by
                  Mark-Jan Nederhof (created 2008-07-30, modified 2019-10-25) from Serge Rosmorduc's
                  Manuel de Codage version, reworked after Petrie's copy (Six Temples at Thebes,
                  1897, pl. 13-14). File corpus/resources/MerneptahHi.xml in PhilologEg-0.5.14.jar
                  (https://sites.cs.st-andrews.ac.uk/people/mn31/egyptian/align/). The encoding is
                  in Nederhof's Revised Encoding Scheme (RES) and is numbered by stele line 1-28.
                  This importer turns each line into Unicode hieroglyphs sign for sign, in the
                  order of the encoding, with the sign tables shipped in the same package
                  (data/ortho/mnemonics.xml, data/fonts/signunicode.xml). Nothing is added: the
                  grouping of signs into squares is flattened, spaces stand between the top-level
                  groups of the encoding, cartouches are marked with the Unicode cartouche signs.
                  The encoder's own caution is passed on in the notes: "Further corrections are
                  needed, and the transcription given here may not be reliable."
                  No transliteration is published: the Thesaurus Linguae Aegyptiae has one, but its
                  website sits behind a bot check and the open TLA data sets (AED-TEI 2018, the
                  Hugging Face corpora) do not contain this stele.
3. ENGLISH        James Henry Breasted, Ancient Records of Egypt, vol. III (Chicago 1906),
                  §§ 607-617, pp. 259-264 (public domain). Transcribed from the page images of the
                  archive.org copy ancientrecordsof03brea_0 (leaves n292-n297) into
                  data/sources/merneptah-stele/breasted/breasted_607_617_verified.txt and compared
                  word by word with the archive.org OCR text. Breasted's superscript numbers mark
                  the beginning of each stele line; they are the line numbers used here.
4. MAPPING        The 28 rows are divided by incised rules. Rows were counted from the first row
                  under the lunette scene and checked three ways: (a) the royal cartouches stand in
                  lines 1, 2, 4, 9, 15, 17, 19, 20, 21, 26 and 28 of the encoded text (2, 2, 2, 2, 1,
                  1, 2, 1, 3, 2, 2 cartouches) and in the same rows of the photographs, at matching
                  places along the row; (b) Petrie's numbered copy, pl. XIV, shows the same pattern;
                  (c) line 1 opens at the right with the year date and line 28 ends at the left with
                  the two cartouches and "given life like Re every day". The name Israel is in
                  line 27, the second row from the bottom.

Usage:
    python3 scripts/import_merneptah_stele.py
"""

import collections
import json
import re
import subprocess
import time
import urllib.parse
import zipfile
from datetime import date
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
KEY = "merneptah-stele"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
TID = PREFIX + "cg34025"
UA = "TheosisLibrary/1.0 (https://theosislibrary.com; non-commercial research)"

COMMONS = "https://commons.wikimedia.org/wiki/"
PHOTOS = {
    # local name: (Commons title, credit)
    "Merneptah_Stele_2022_12.jpg": ("File:Merneptah Stele 2022 12.jpg", "Onceinawhile, 2022, CC BY-SA 4.0"),
    "Merneptah_Stele_2022_11.jpg": ("File:Merneptah Stele 2022 11.jpg", "Onceinawhile, 2022, CC BY-SA 4.0"),
    "Kairo_Museum_Merenptah-Stele_01.jpg": ("File:Kairo Museum Merenptah-Stele 01.jpg", "Olaf Tausch, 2019, CC BY 3.0"),
    "Closeup_of_the_Merenptah_Stele_mentioning_ysrỉꜣr_Israel.jpg": (
        'File:Closeup of the Merenptah Stele, mentioning ysrỉꜣr ("Israel").jpg', "Darer101, 2023, CC BY-SA 4.0"),
}
PETRIE_PLATE = COMMONS + "File:Petrie_1897_plate14.png"
JAR_URL = "https://sites.cs.st-andrews.ac.uk/people/mn31/egyptian/align/PhilologEg-0.5.14.jar"
CORPUS_URL = "https://sites.cs.st-andrews.ac.uk/people/mn31/egyptian/texts/corpus/pdf/index.html"
NED = SRC / "nederhof" / "philologeg-0.5.14"
JAR_MEMBERS = {
    "MerneptahHi.xml": "corpus/resources/MerneptahHi.xml",
    "mnemonics.xml": "data/ortho/mnemonics.xml",
    "signunicode.xml": "data/fonts/signunicode.xml",
}
ARE_URL = "https://archive.org/details/ancientrecordsof03brea_0"
ARE_PAGES = "https://archive.org/details/ancientrecordsof03brea_0/page/259/mode/1up"
CAIRO = "https://commons.wikimedia.org/wiki/Category:Merenptah_Stele"

LONG = 2000
QUALITY = 82

GROUPS = [
    (1, 4, "date and titulary of Merneptah; the deliverance of Egypt (Breasted §§ 607-608)"),
    (5, 8, "the rout of the Libyans and the flight of their chief (Breasted §§ 608-610)"),
    (9, 12, "the Libyan chief cursed; Merneptah's fame in Libya (Breasted §§ 610-612)"),
    (13, 16, "the gods protect Egypt and give the sword to Merneptah (Breasted §§ 612-614)"),
    (17, 20, "Heliopolis praises Merneptah; Ptah delivers the Libyan chief to him (Breasted §§ 614-615)"),
    (21, 24, "the rejoicing of Egypt in peace (Breasted §§ 615-616)"),
    (25, 28, "peace in Egypt and the closing strophe: Canaan, Ashkelon, Gezer, Yenoam, Israel (Breasted §§ 616-617)"),
]

# Rows of the encoded text that hold royal cartouches (count per line); asserted below.
CARTOUCHES = {1: 2, 2: 2, 4: 2, 9: 2, 15: 1, 17: 1, 19: 2, 20: 1, 21: 3, 26: 2, 28: 2}

# ---- where the rules are on the photographs (pixels of the EXIF-upright photograph) -----------------
# Photograph "2022 12" (frontal): the rule under line n at x = 2000, read off the horizontal brightness
# profile (rules every 153 px) and checked on the crops; rules rise 0.012 px per px to the right.
P12_SLOPE = -0.012
P12_RULE = {0: 53, 4: 667, 8: 1285, 12: 1897, 16: 2512}
P12_X = (340, 3640)
# Photograph "2022 11" (lower rows, taken at an angle): each rule by two points (x, y), read on enlarged
# strips of the photograph at x = 550 and x = 3550 and checked on the straightened crops.
P11_RULE = {16: ((550, 60), (3550, 400)), 20: ((550, 931), (3550, 1108)),
            24: ((550, 1733), (3550, 1747)), 28: ((550, 2500), (3550, 2380))}
P11_X = (215, 3990)


def curl(url, dest, timeout=300):
    dest.parent.mkdir(parents=True, exist_ok=True)
    time.sleep(1.5)
    subprocess.run(["curl", "-sL", "-m", str(timeout), "-A", UA, "-o", str(dest), url], check=True)


def ensure_sources():
    for name, (title, _) in PHOTOS.items():
        p = SRC / "photos" / name
        if not p.exists() or p.stat().st_size < 100_000:
            curl(COMMONS + "Special:FilePath/" + urllib.parse.quote(title[5:]), p)
        with Image.open(p) as im:
            im.verify()
    if not all((NED / n).exists() for n in JAR_MEMBERS):
        jar = SRC / "nederhof" / "PhilologEg-0.5.14.jar"
        curl(JAR_URL, jar, timeout=900)
        NED.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(jar) as z:
            for n, member in JAR_MEMBERS.items():
                (NED / n).write_bytes(z.read(member))
        jar.unlink()
    assert (SRC / "breasted" / "breasted_607_617_verified.txt").exists(), "hand-checked Breasted text missing"


# ---- original text: RES -> Unicode --------------------------------------------------------------------
TOK = re.compile(r'\[[^\]]*\]|"[^"]*"|[A-Za-z][A-Za-z0-9]*|[0-9]+|[-:*(),.^!]|\s+')
BOX = {"cartouche": ("\U00013379", "\U0001337A"), "Hwtcloseover": ("\U00013258", "\U0001325D")}


def sign_tables():
    uni = {m.group(1): chr(int(m.group(2), 16)) for m in re.finditer(
        r'<sign id="([^"]+)" code="0x([0-9A-Fa-f]+)"', (NED / "signunicode.xml").read_text(encoding="utf-8"))}
    mn = {m.group(1): m.group(2) for m in re.finditer(
        r'<transform from="([^"]+)" to="([^"]+)"', (NED / "mnemonics.xml").read_text(encoding="utf-8"))}
    return uni, mn


def res_to_unicode(res, uni, mn):
    """One RES line -> Unicode signs in the order of the encoding. Returns (text, number of signs).

    '-' between top-level groups (and white space between fragments) becomes a space; ':' and '*'
    (signs stacked or side by side in one square), insert(...) and empty spacers add nothing;
    cartouche(...) and Hwtcloseover(...) are marked by the Unicode begin/end signs; [arguments]
    (scaling, mirroring, fitting) are dropped; a note ^"?" on a sign becomes "(?)" after it."""
    toks, pos = [], 0
    while pos < len(res):
        m = TOK.match(res, pos)
        if not m:
            raise ValueError(f"cannot read RES at {pos}: {res[pos:pos + 30]!r}")
        toks.append(m.group(0))
        pos = m.end()
    out, stack, signs, i = [], [], 0, 0

    def skip_to_paren(j):
        while toks[j].startswith("[") or toks[j].isspace():
            j += 1
        if toks[j] != "(":
            raise ValueError(f"expected ( after {toks[i]}")
        return j

    while i < len(toks):
        t = toks[i]
        if t.isspace() or t == "-":
            if not stack and out and out[-1] != " ":
                out.append(" ")
        elif t == "^":
            j = i + 1
            if not toks[j].startswith('"'):
                raise ValueError("note without text")
            out.append("(" + toks[j][1:-1] + ")")
            i = j
        elif t.startswith('"'):
            raise ValueError(f"unexpected string glyph {t}")
        elif t.startswith("[") or t in ":*,.!" or t == "empty":
            pass
        elif t in ("insert", "stack", "modify"):
            i = skip_to_paren(i + 1)
            stack.append("fn")
        elif t in BOX:
            i = skip_to_paren(i + 1)
            out.append(BOX[t][0])
            stack.append(t)
        elif t == "(":
            stack.append("grp")
        elif t == ")":
            k = stack.pop()
            if k in BOX:
                out.append(BOX[k][1])
        else:
            g = t if t in uni else mn.get(t)
            if g not in uni:
                raise ValueError(f"sign {t!r} has no Unicode code point in the package tables")
            out.append(uni[g])
            signs += 1
        i += 1
    if stack:
        raise ValueError("unbalanced brackets")
    return "".join(out).strip(), signs


def hieroglyphs():
    uni, mn = sign_tables()
    xml = (NED / "MerneptahHi.xml").read_text(encoding="utf-8")
    assert "Stela Cairo CGC 34025" in xml and 'creator="Mark-Jan Nederhof"' in xml
    lines, total = {}, 0
    for seg in re.findall(r"<texthi>(.*?)</texthi>", xml, flags=re.S):
        cid = re.search(r'<coord id="([^"]+)"/>', seg).group(1)
        if not cid.isdigit():
            continue  # a-g: the labels of the lunette scene, not published (no English)
        seg = re.sub(r"<coord[^>]*/>", "", seg)
        seg = re.sub(r"<note[^>]*>.*?</note>", "", seg, flags=re.S)  # "Sitting Ptah." remarks on the cartouche sign
        seg = seg.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&amp;", "&")
        text, n = res_to_unicode(seg.strip(), uni, mn)
        lines[int(cid)] = text
        total += n
    assert sorted(lines) == list(range(1, 29)), sorted(lines)
    for n in range(1, 29):
        assert lines[n].count("\U00013379") == CARTOUCHES.get(n, 0), (n, lines[n].count("\U00013379"))
    inv = {v: k for k, v in uni.items()}
    codes = lambda s: [inv.get(c, c) for c in s if c != " "]
    # line 1 opens with the regnal year (M4 X1 O50 + five strokes); line 27 has the name Israel with the
    # throw-stick, man, woman and plural strokes; line 28 ends "given life like Re every day".
    assert codes(lines[1])[:8] == ["M4", "X1", "O50", "Z1", "Z1", "Z1", "Z1", "Z1"]
    assert " ".join(codes(lines[27])).count("M17 M17 O34 Z1 Z1 D21 M17 G1 D21 Z1 T14 A1 B1 Z2") == 1
    assert codes(lines[28])[-6:] == ["X8", "S34", "W19", "N5", "N5", "V30"]
    return lines, total


# ---- English -------------------------------------------------------------------------------------------
def breasted():
    lines = {}
    for ln in (SRC / "breasted" / "breasted_607_617_verified.txt").read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        n, t = ln.split("|", 1)
        t = re.sub(r"\s*\{h:([^}]*)\}\{s:(\d+)\}", r"<br><em>§ \2. \1</em><br>", t.strip())
        t = re.sub(r"^<br>", "", t)                      # a heading that opens the line needs no break before it
        t = re.sub(r" /$", "<br>", t).replace(" / ", "<br>")   # Breasted's verse lines in § 617
        t = t.replace("⌈————⌉", '<span class="lacuna">⌈————⌉</span>').replace("⌈—⌉", '<span class="lacuna">⌈—⌉</span>')
        t = re.sub(r"(?:\. ){11}\.", '<span class="lacuna">. . . . . . . . . . . .</span>', t)
        assert "{" not in t and "}" not in t, t
        lines[int(n)] = t
    assert sorted(lines) == list(range(1, 29)), sorted(lines)
    assert "Israel (ʾ-s-r-ʾ-r) is desolated, his seed is not" in lines[27]
    return lines


# ---- images --------------------------------------------------------------------------------------------
def load(name):
    return ImageOps.exif_transpose(Image.open(SRC / "photos" / name)).convert("RGB")


def band(im, top, bot, xl, xr, pad):
    """Cut the band between two rules (each given by two points) and map it to a rectangle."""
    def f(rule):
        (x1, y1), (x2, y2) = rule
        m = (y2 - y1) / (x2 - x1)
        return lambda x: y1 + m * (x - x1)
    ft, fb = f(top), f(bot)
    quad = (xl, ft(xl) - pad, xl, fb(xl) + pad, xr, fb(xr) + pad, xr, ft(xr) - pad)
    h = round(((fb(xl) - ft(xl)) + (fb(xr) - ft(xr))) / 2 + 2 * pad)
    return im.transform((xr - xl, h), Image.QUAD, quad, resample=Image.BICUBIC)


def save(im, name):
    if max(im.size) > LONG:
        s = LONG / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im.save(SCAN_DIR / name, quality=QUALITY, optimize=True)
    return f"{KEY}/{name}"


def build_images():
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    p12 = load("Merneptah_Stele_2022_12.jpg")
    p11 = load("Merneptah_Stele_2022_11.jpg")
    assert p12.size == (4032, 3024) and p11.size == (4032, 3024), (p12.size, p11.size)
    files = {}
    for a, b, _ in GROUPS:
        if b <= 16:
            def rule(n):
                y = P12_RULE[n]
                return ((500, y + P12_SLOPE * (500 - 2000)), (3500, y + P12_SLOPE * (3500 - 2000)))
            strip = band(p12, rule(a - 1), rule(b), *P12_X, pad=12)
        else:
            strip = band(p11, P11_RULE[a - 1], P11_RULE[b], *P11_X, pad=14)
        w = strip.width
        half = min(LONG - 10, round(w * 0.53))
        stem = f"lines-{a:02d}-{b:02d}"
        files[(a, b)] = [
            save(strip, stem + ".jpg"),
            save(strip.crop((w - half, 0, w, strip.height)), stem + "-right.jpg"),
            save(strip.crop((0, 0, half, strip.height)), stem + "-left.jpg"),
        ]
    whole = save(load("Kairo_Museum_Merenptah-Stele_01.jpg"), "stele-whole.jpg")
    closeup = save(load("Closeup_of_the_Merenptah_Stele_mentioning_ysrỉꜣr_Israel.jpg"), "lines-26-28-israel-closeup.jpg")
    return files, whole, closeup


ROW_CHECK = {
    (1, 4): "two cartouches in the first, second and fourth rows and none in the third",
    (5, 8): "no cartouche in any of the four rows",
    (9, 12): "two cartouches in the first row (line 9) and none in the other three",
    (13, 16): "one cartouche in the third row (line 15), towards the left end, and none in the other three",
    (17, 20): "one cartouche at the right end of the first row (line 17), two in the middle of the third row (line 19) and one "
              "in the right part of the fourth row (line 20)",
    (21, 24): "three cartouches in the first row (line 21), two at the right and one at the left, and none in the other three",
    (25, 28): "two cartouches in the right part of the second row (line 26) and two in the left part of the fourth row "
              "(line 28), which closes at the left end with the signs for 'given life like Re every day'",
}
ENGLISH_GAPS = {
    (5, 8): " Breasted leaves one word of line 6 untranslated (⌈—⌉); the signs are on the stone and in the hieroglyphic text.",
    (9, 12): " Breasted leaves one word of line 11 untranslated (⌈—⌉); the signs are on the stone and in the hieroglyphic text.",
    (13, 16): " Breasted does not translate the last phrase of line 13, which he calls corrupt (⌈————⌉); the signs are on the "
              "stone and in the hieroglyphic text.",
    (17, 20): " Breasted passes over some words of line 18 with a row of dots; the signs are on the stone and in the "
              "hieroglyphic text.",
}


def main():
    ensure_sources()
    hiero, nsigns = hieroglyphs()
    eng = breasted()
    files, whole, closeup = build_images()

    sections = []
    for a, b, topic in GROUPS:
        upper = b <= 16
        photo = "Merneptah Stele 2022 12" if upper else "Merneptah Stele 2022 11"
        how = ("a frontal photograph of the upper rows" if upper else
               "a photograph of the lower rows taken at an angle; the band has been straightened so that the rules run level")
        note = (
            f"Lines {a}-{b} of the 28 lines: rows {a} to {b} counted from the first row under the lunette scene. The first image "
            f"is the band between the incised rule above line {a} and the rule below line {b}, cut from the Commons photograph "
            f"'{photo}' ({how}). The second and third images are the right half (where each line begins; the stele reads from "
            f"right to left) and the left half of the same band at the full resolution of the photograph. Checked on the image: "
            f"four rows, with {ROW_CHECK[(a, b)]}; the encoded text and Petrie's numbered copy (Six Temples at Thebes, pl. XIV) "
            f"have the cartouches in the same lines."
        )
        pages = list(files[(a, b)])
        if a == 1:
            note += (" Line 1 opens at the right end with the regnal year sign and five strokes (year 5). The fourth image is the "
                     "whole stele: the lunette scene of the king before Amun, and the 28 lines below it.")
            pages.append(whole)
        if b == 28:
            note += (" The name Israel is in line 27, the third row of this band, left of the middle. The fourth image is a close "
                     "view of part of lines 26-28: in its middle row are the signs that close the name Israel, a mouth sign above, "
                     "a throw-stick, and a seated man and woman over three strokes; a cartouche of line 28 is at the lower left.")
            pages.append(closeup)
        note += ENGLISH_GAPS.get((a, b), "")
        sections.append({
            "section": f"{a}-{b}",
            "original_ref": f"Merneptah Stele (Cairo CG 34025) lines {a}-{b}: {topic}",
            "original_text": "<br>".join(f"<sup>{n}</sup> {hiero[n]}" for n in range(a, b + 1)),
            "text": re.sub(r"<br> ", "<br>", " ".join(f"<sup>{n}</sup>{eng[n]}" for n in range(a, b + 1))),
            "scan_pages": pages,
            "scan_note": note,
        })

    all_files = [f for a, b, _ in GROUPS for f in files[(a, b)]] + [whole, closeup]
    intro = (
        "<p>The <strong>Victory Stele of Merneptah</strong> is a slab of black granite a little over three metres high, found by "
        "Flinders Petrie in 1896 in the ruins of Merneptah's funerary temple at Thebes and now in the Egyptian Museum in Cairo "
        "(CG 34025, JE 31408). It had first been a stele of Amenhotep III; Merneptah's scribes used its back. Under a scene of "
        "the king before Amun are 28 lines of hieroglyphs dated to year 5 of Merneptah, about 1208 BCE.</p>"
        "<p>Nearly all of the text is a hymn on the king's victory over the Libyans and their chief Meryey. The last lines turn "
        "to Canaan: Ashkelon is carried off, Gezer seized, Yenoam made as nothing, and 'Israel is desolated, his seed is not'. "
        "This is the oldest known mention of Israel outside the Bible, and it writes the name with the sign for a people, not "
        "for a land or a city. For that reason the monument is often called the Israel Stele.</p>"
        "<p>The 28 lines are shown here in seven groups of four. Each group has a photograph of exactly those four rows, cut "
        "from photographs taken in the Cairo museum, the hieroglyphic text of the lines and James Henry Breasted's English of "
        "1906. The stele is read from right to left; the Unicode hieroglyphs on this page run from left to right, each line "
        "beginning with the signs that stand at the right end of the row on the stone. The short labels of the scene at the "
        "top are not included.</p>"
    )
    entry = {
        "id": TID, "slug": TID,
        "title": "Victory Stele of Merneptah (Israel Stele), Cairo CG 34025",
        "language": "Egyptian (hieroglyphs) / English (Breasted 1906)",
        "source": "Cairo CG 34025 photographs (Wikimedia Commons, CC BY-SA 4.0 and CC BY 3.0) + hieroglyphic text of the St Andrews "
                  "Corpus (Nederhof, after Rosmorduc and Petrie) + English of J. H. Breasted, Ancient Records of Egypt III (1906, "
                  "public domain)",
        "description": "The Victory Stele of Merneptah (c. 1208 BCE), with the oldest known mention of Israel: all 28 lines in "
                       "photographs of the stone, in hieroglyphs and in Breasted's 1906 English.",
        "introduction": intro,
        "translator_notes": [
            "The hieroglyphic text is the encoding of the St Andrews Corpus by Mark-Jan Nederhof (2008, revised 2019), adopted from "
            "Serge Rosmorduc's version and reworked after Petrie's copy of 1897. Nederhof's own caution applies: \"Further corrections "
            "are needed, and the transcription given here may not be reliable.\"",
            f"The encoding was turned into Unicode hieroglyphs sign for sign ({nsigns} signs in the 28 lines). The arrangement of signs "
            "in squares is not shown: spaces separate the sign groups of the encoding, not words. 𓍹 and 𓍺 open and close a royal "
            "cartouche, 𓉘 and 𓉝 an enclosure. (?) after a sign is the encoder's query (lines 6, 11, 14 and 27).",
            "No transliteration is given. The open data of the Thesaurus Linguae Aegyptiae do not include this stele.",
            "English: J. H. Breasted, Ancient Records of Egypt, vol. III (1906), §§ 607-617. His superscript numbers, kept here, mark "
            "where each line of the stele begins, so a number can fall in the middle of a sentence. The italic headings with § numbers "
            "are Breasted's own. Half brackets ⌈ ⌉ are his mark for a doubtful rendering, ⌈—⌉ for a word he leaves untranslated; "
            "round brackets hold words he adds or his spellings of names. His footnote letters are left out.",
            "Breasted's note on the end of line 13: \"This phrase, to the end of l. 13, is corrupt.\"",
            "Breasted's note on Tomeri (line 21): \"Another name for Egypt.\" On Pekanan (line 26): \"Lit., 'the Canaan.'\"",
            "Breasted's note on 'Palestine has become a widow for Egypt' (lines 27-28): \"The meaning of this phrase is rendered evident "
            "by an epithet applied to Ramses II on his Tanis stela (§ 490, l. 9), viz., 'husband of Egypt,' meaning, of course, "
            "'protector of Egypt.' Hence a land may be widowed (= without a 'husband,' = without a protector), and Palestine had no "
            "protector against Egypt.\"",
            "Breasted's 'Palestine' renders the Egyptian name Kharu; his 'Kheta' is Hatti, 'Tehenu' Libya.",
        ],
        "translation": sections,
        "verification": {
            "scan_source": "Wikimedia Commons photographs of the stele in the Egyptian Museum, Cairo: "
                           + "; ".join(f"{COMMONS}{urllib.parse.quote(t.replace(' ', '_'), safe=':,()')} ({c})" for t, c in PHOTOS.values()),
            "scan_license": "CC BY-SA 4.0 (Onceinawhile; Darer101) and CC BY 3.0 (Olaf Tausch), as stated on the Commons file pages; "
                            "object: Egyptian Museum, Cairo",
            "scan_manuscript": "Cairo, Egyptian Museum CG 34025 (JE 31408): granite stele of Merneptah, year 5 (c. 1208 BCE), from his "
                               "funerary temple at Thebes (found by W. M. Flinders Petrie, 1896)",
            "scan_mapping": "Rows counted on the photographs from the first row under the lunette (28 rows divided by incised rules) and "
                            "checked against the royal cartouches, which stand in lines 1, 2, 4, 9, 15, 17, 19, 20, 21, 26 and 28 in the "
                            "encoded text, in Petrie's numbered hand copy (pl. XIV) and in the same rows of the photographs; line 1 opens "
                            "with the year date, line 28 closes with the cartouches and 'given life like Re every day'. Breasted's line "
                            "numbers are the same 28 lines",
            "scan_mapping_urls": [COMMONS + urllib.parse.quote(t.replace(" ", "_"), safe=":,()") for t, _ in PHOTOS.values()]
                                 + [PETRIE_PLATE, ARE_PAGES],
            "scan_local_paths": all_files,
            "original_text_source": "St Andrews Corpus, 'Merneptah stela' (hieroglyphic encoding by Mark-Jan Nederhof, 2008, modified "
                                    "2019-10-25, adopted from Serge Rosmorduc and reworked after W. M. F. Petrie, Six Temples at Thebes, "
                                    f"1897, pl. 13-14): corpus/resources/MerneptahHi.xml in {JAR_URL} (corpus list: {CORPUS_URL}); "
                                    "converted from RES to Unicode by scripts/import_merneptah_stele.py",
            "original_text_license": "Ancient text, public domain. The sign encoding is distributed by its author with the PhilologEg "
                                     "package (software under the GNU GPL); no separate licence is stated for the corpus texts. Credit: "
                                     "M.-J. Nederhof and S. Rosmorduc",
            "translation_source": "James Henry Breasted, Ancient Records of Egypt, vol. III: The Nineteenth Dynasty (Chicago: University "
                                  f"of Chicago Press, 1906), §§ 607-617, pp. 259-264; copy used: {ARE_URL}, transcribed from the page images",
            "translation_license": "public domain (published 1906; Breasted died 1935)",
            "translator": "James Henry Breasted (1906)",
            "verified_date": TODAY,
        },
    }
    PUB_DIR.mkdir(parents=True, exist_ok=True)
    (PUB_DIR / f"{TID}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")

    captions = [(whole, "The whole stele: lunette scene and 28 lines")]
    for a, b, _ in GROUPS:
        captions.append((files[(a, b)][0], f"Lines {a}-{b}"))
        captions.append((files[(a, b)][1], f"Lines {a}-{b}, right half (line beginnings)"))
        captions.append((files[(a, b)][2], f"Lines {a}-{b}, left half (line ends)"))
    captions.append((closeup, "Close view of lines 26-28 with the name Israel"))
    row = {
        "id": TID, "slug": TID, "order": 1, "title": entry["title"], "author_id": "merneptah",
        "language": "Egyptian", "era": "Ancient Near East", "tradition": "egyptian", "category": "inscription",
        "date_approx": "Year 5 of Merneptah, c. 1208 BCE", "century": -13,
        "source": entry["source"], "description": entry["description"],
        "themes": ["merneptah", "israel", "canaan", "libya", "ashkelon", "gezer", "stele", "egypt", "verified"],
        "is_first_translation": False, "status": "published",
        "scans": {"pages": [{"file": f, "caption": c} for f, c in captions]},
    }
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX, "label": "Victory Stele of Merneptah (Israel Stele)",
            "group": "Egypt", "date_sort": -1208,
            "author_name": "Merneptah, king of Egypt (stele of year 5, c. 1208 BCE)",
            "source_url": CAIRO,
            "critical_edition": "St Andrews Corpus hieroglyphic text (M.-J. Nederhof, after S. Rosmorduc and Petrie 1897)",
            "translator_name": "James Henry Breasted (1906)",
            "original_lang_label": "Egyptian · hieroglyphs (Unicode)",
            "original_lang_code": "egy",
            "edition_label": "",
            "search_terms": "merneptah merenptah stele stela israel stele victory hymn libya libyans meryey canaan ashkelon gezer "
                            "yenoam kharu cairo cg 34025 je 31408 petrie thebes breasted",
            "description": "The Victory Stele of Merneptah (Cairo CG 34025, c. 1208 BCE), whose closing lines hold the oldest known "
                           "mention of Israel: all 28 lines, four rows at a time, in photographs of the stone, in hieroglyphs and in "
                           "Breasted's 1906 English.",
        },
        "texts": [row],
        "authors": [{
            "id": "merneptah", "name": "Merneptah", "dates": "reigned c. 1213-1203 BCE", "century": -13,
            "era": "Ancient Near East", "tradition": "egyptian", "language": "Egyptian",
            "bio": "King of Egypt of the 19th Dynasty, thirteenth son and successor of Ramesses II, who in his fifth year "
                   "defeated a Libyan invasion and set up the stele that names Israel.",
        }],
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {TID}: {len(sections)} sections, {len(all_files)} image files, {nsigns} signs")


if __name__ == "__main__":
    main()
