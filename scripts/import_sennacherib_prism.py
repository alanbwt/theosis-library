#!/usr/bin/env python3
"""
import_sennacherib_prism.py -- the Annals of Sennacherib on the Oriental Institute (Chicago) Prism,
Chicago, ISAC Museum A 2793, clay, Nineveh, dated in the eponymy of Gahilu (689 BCE).
COMPLETE: all six columns, 500 lines (i 82, ii 83, iii 81, iv 81, v 88, vi 85), in ten entries and
46 sections.  The ten entries follow the ruled lines with which the scribe divided the text (titles,
eight campaigns, the armory and date).

Every section shows a photograph of the lines on the prism, the transliteration of those lines as they
stand on this prism, and the RINAP English of the same lines.

Chain of evidence
-----------------
1. ORIGINAL TEXT  ORACC RINAP 3, Sennacherib 22 (Q003496; A. K. Grayson and J. Novotny).  RINAP's score
                  of the text gives every exemplar line by line; exemplar 1 is "A 02793", this prism.
                  The Akkadian printed here is the exemplar 1 row of the score
                  (https://oracc.museum.upenn.edu/rinap/scores/Q003496/score, saved as
                  data/sources/sennacherib-prism/rinap/Q003496_score.html).  RINAP's column and line
                  numbers are those of exemplar 1.  Determinatives are kept as superscripts; nothing
                  else is changed.  The importer compares the exemplar 1 rows with RINAP's master text
                  (Q003496.html): they are the same in 499 of 500 lines; in ii 31 the prism lacks the
                  word-sign SHU.II of the master text (see II_31 below).
                  Licence: CC BY-SA 3.0 (RINAP page credits).
2. ENGLISH        RINAP 3 Sennacherib 22, translation by A. K. Grayson and J. Novotny (same page,
                  CC BY-SA 3.0).  RINAP marks lines inside its paragraphs, "(iii 18)", "(iii 27b)"; the
                  markers are kept as superscripts.  A section begins only where RINAP has a marker at a
                  line start, so no English is moved or cut inside a sentence by this importer.  RINAP's
                  last line, "(vi 84B)" with the date of the Taylor Prism (691 BCE), is not on this prism
                  and is left out.
3. PHOTOGRAPHS    (a) D. D. Luckenbill, The Annals of Sennacherib (Oriental Institute Publications 2,
                  Chicago 1924, public domain), two halftone plates of photographs of the prism, "Detail
                  of columns I-III / IV-VI of the Oriental Institute Prism of Sennacherib", each column
                  captioned Col. I ... Col. VI.  Page images n206 and n208 of the Internet Archive scan of
                  the University of Illinois copy (identifier annalsofsennache00senn, 400 ppi).  Each
                  plate is cut into pieces at its own resolution (about 37 pixels to a line of writing);
                  nothing is turned, enlarged or drawn on.
                  (b) Six colour photographs of the prism in its case, one with each face turned to the
                  camera: Wikimedia Commons, "Six-sided clay prism, side 1 ... side 6, written on behalf
                  of Sennacherib ... Oriental Institute Museum, University of Chicago" (Daderot, 2015,
                  DSC07599, 07601, 07602, 07605, 07606, 07608; the local copies have the same SHA-1 as the
                  Commons files, see data/sources/sennacherib-prism/commons/allimages.json).  Each is cut
                  to the prism and reduced to 2,000 px.  Licence: CC0 as recorded by the first download;
                  the Commons API refused further requests on 2026-12-24, so it was not read again.
4. MAPPING        The plates name the columns.  On each plate column the lines were counted (with a
                  row-profile count on the scan, checked by eye strip by strip): i 82, ii 83, iii 81,
                  iv 81, v 88, vi 83 lines plus two date lines in larger writing.  The scribe ruled lines
                  across the columns after i 19, i 64, ii 36, iii 49, iii 74, iv 31, iv 53, v 16, vi 35
                  and vi 83.  RINAP records rulings at exactly those places and gives the same line
                  totals, so RINAP's line numbers can be read off the plate by counting from the top of
                  a column, from a ruled line, or from the foot of a column.  Each cut of a plate begins
                  and ends at such a landmark or at a counted line; the cuts were checked by eye against
                  the count (first and last line, ruled lines, neighbours in the corners).
                  The colour photographs: on each, the lines from the top of the face turned to the
                  camera down to its first ruled line were counted (19, 36, 49, 31, 16, 35 on sides 1-6),
                  which are the places of the first rulings of columns i-vi; side 6 also has the ruled
                  line and the two date lines at its foot.  So side 1 ... side 6 show columns i ... vi.
   NOT INCLUDED   The Taylor Prism (British Museum BM 91032) and the other exemplars of the text.

Usage:
    python3 scripts/import_sennacherib_prism.py
"""

import html
import json
import re
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEY = "sennacherib-prism"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
UA = "theosis-library-builder/1.0 (static reference library; research use)"

RINAP = "https://oracc.museum.upenn.edu/rinap/rinap3/Q003496/"
RINAP_HTML = "https://oracc.museum.upenn.edu/rinap/rinap3/Q003496/html"
SCORE = "https://oracc.museum.upenn.edu/rinap/scores/Q003496/score"
OIP2 = "https://archive.org/details/annalsofsennache00senn"
OIP2_ISAC = "https://isac.uchicago.edu/research/publications/oip/oip-2-annals-sennacherib"
COMMONS = "https://commons.wikimedia.org/wiki/File:"
DADEROT = {n: ("Six-sided clay prism, side %d, written on behalf of Sennacherib, king of Assyria, and containing "
               "narratives of his military campaigns, 704-681 BC - Oriental Institute Museum, University of Chicago - "
               "DSC%05d.JPG" % (n, dsc)).replace(" ", "_")
           for n, dsc in {1: 7599, 2: 7601, 3: 7602, 4: 7605, 5: 7606, 6: 7608}.items()}

# local file -> where it came from (fetched only when the file is missing)
SOURCES = {
    "rinap/Q003496.html": RINAP_HTML,
    "rinap/Q003496_score.html": SCORE,
    "oip2/uiuc_n206.jpg": "https://archive.org/download/annalsofsennache00senn/page/n206.jpg",
    "oip2/uiuc_n208.jpg": "https://archive.org/download/annalsofsennache00senn/page/n208.jpg",
}
for _n, _name in DADEROT.items():
    SOURCES[f"photos/daderot_side{_n}.jpg"] = ("https://commons.wikimedia.org/wiki/Special:FilePath/"
                                               + urllib.parse.quote(_name))

COLS = ["i", "ii", "iii", "iv", "v", "vi"]
NLINES = {"i": 82, "ii": 83, "iii": 81, "iv": 81, "v": 88, "vi": 85}
# ruled lines on the prism: column -> lines after which a line is ruled (seen on the plates; RINAP "nonl" rows)
RULED = {"i": [19, 64], "ii": [36], "iii": [49, 74], "iv": [31, 53], "v": [16], "vi": [35, 83]}
PLATE = {"i": "oip2/uiuc_n206.jpg", "ii": "oip2/uiuc_n206.jpg", "iii": "oip2/uiuc_n206.jpg",
         "iv": "oip2/uiuc_n208.jpg", "v": "oip2/uiuc_n208.jpg", "vi": "oip2/uiuc_n208.jpg"}
PLATE_NAME = {"oip2/uiuc_n206.jpg": "Detail of columns I-III of the Oriental Institute Prism of Sennacherib",
              "oip2/uiuc_n208.jpg": "Detail of columns IV-VI of the Oriental Institute Prism of Sennacherib"}

# Cuts of the plates.  column -> [(first line, last line, box on the page image x0, y0, x1, y1)].
# A cut begins at the top of the column, under a ruled line, or at a counted line; it ends at the foot of
# the column, at a ruled line, or at a counted line.  Because the lines of writing climb to the right, a
# level cut also takes in the starts of the line or two before its first line (upper left corner) and the
# ends of the line or two after its last line (lower right corner).  Checked by eye on every cut: the first
# line named is the first that crosses the whole width (or the first under the ruled line or the top edge),
# the line before it is the lowest line start in the upper left corner, and the line after the last line is
# the highest line end in the lower right corner.
CUTS = {
    "i": [(1, 19, (205, 446, 923, 1283)),
          (20, 42, (205, 1170, 942, 2099)),
          (43, 64, (214, 2003, 963, 2918)),
          (65, 82, (231, 2780, 975, 3595))],
    "ii": [(1, 14, (977, 429, 1725, 1032)),
           (15, 36, (977, 951, 1743, 1880)),
           (37, 64, (987, 1748, 1759, 2879)),
           (65, 83, (1007, 2758, 1771, 3565))],
    "iii": [(1, 17, (1791, 427, 2557, 1126)),
            (18, 49, (1792, 1036, 2581, 2313)),
            (50, 81, (1810, 2184, 2602, 3539))],
    "iv": [(1, 14, (201, 435, 965, 1033)),
           (15, 31, (197, 955, 962, 1669)),
           (32, 53, (195, 1571, 958, 2468)),
           (54, 81, (192, 2361, 956, 3480))],
    "v": [(1, 16, (1011, 450, 1744, 1094)),
          (17, 34, (1003, 998, 1743, 1678)),
          (35, 59, (1003, 1589, 1742, 2511)),
          (60, 88, (1003, 2434, 1739, 3527))],
    "vi": [(1, 23, (1783, 426, 2523, 1292)),
           (24, 54, (1781, 1212, 2523, 2411)),
           (55, 85, (1780, 2327, 2523, 3524))],
}
# colour photographs: side n shows column COLS[n-1]; box cuts the photograph to the prism
COLOUR_BOX = {1: (528, 48, 3168, 5443), 2: (672, 77, 3331, 5434), 3: (576, 48, 3139, 5347),
              4: (643, 115, 3197, 5251), 5: (509, 0, 3235, 5366), 6: (355, 77, 2880, 5366)}

# The one place where this prism differs from RINAP's master text (RINAP score, exemplar 1).
II_31 = ("In line ii 31 the scribe of this prism wrote i-na LÚ.šu-ut SAG-ia, leaving out the word-sign ŠU.II that the "
         "other copies have between i-na and LÚ (RINAP score, exemplar 1). The Akkadian here follows the prism; RINAP's "
         "English 'under the authority of' renders the fuller wording i-na ŠU.II.")

# Entries and sections.  A section is (first column, first line, last column, last line); it begins where
# RINAP has a line marker at a line start.  Three sections run over the foot of one column onto the top of
# the next, because RINAP has no marker at iv 1, v 1 and vi 1.
ENTRIES = [
    ("01-titles-of-sennacherib", "Annals of Sennacherib: the king's titles (Chicago Prism i 1-19)",
     "The opening of the prism: the titles and epithets of Sennacherib, king of Assyria, and the claim that the god "
     "Ashur made all peoples from the Upper Sea to the Lower Sea bow down at his feet.",
     ["titles", "ashur"],
     [("i", 1, "i", 9), ("i", 10, "i", 19)]),
    ("02-first-campaign-babylonia", "Annals of Sennacherib: first campaign, Marduk-apla-iddina and Babylonia (Chicago Prism i 20-64)",
     "The first campaign: Sennacherib defeats Marduk-apla-iddina (the Merodach-baladan of the Bible), king of Babylonia, "
     "and his Elamite allies in the plain of Kish, enters the palace in Babylon, takes the walled cities of Chaldea, "
     "carries off the Aramean tribes and destroys the city Hirimmu.",
     ["babylon", "merodach-baladan", "kish", "chaldea"],
     [("i", 20, "i", 24), ("i", 25, "i", 42), ("i", 43, "i", 53), ("i", 54, "i", 64)]),
    ("03-second-campaign-kassites-and-ellipi", "Annals of Sennacherib: second campaign, the Kassites and Ellipi (Chicago Prism i 65-ii 36)",
     "The second campaign, into the Zagros mountains: against the Kassites and the Yasubigallians, then against "
     "Ispabara, king of Ellipi; on the way back Sennacherib receives the tribute of the distant Medes.",
     ["kassites", "ellipi", "medes", "zagros"],
     [("i", 65, "i", 71), ("i", 72, "i", 82), ("ii", 1, "ii", 14), ("ii", 15, "ii", 32), ("ii", 33, "ii", 36)]),
    ("04-third-campaign-hezekiah-of-judah", "Annals of Sennacherib: third campaign, Phoenicia, Philistia and Hezekiah of Judah (Chicago Prism ii 37-iii 49)",
     "The third campaign (701 BCE), to the land Hatti: Luli of Sidon flees, the kings of the west bring tribute, "
     "Sidqa of Ashkelon is deported, an Egyptian army is beaten at Eltekeh, Ekron is punished and its king Padi "
     "restored, and Hezekiah of Judah is shut up in Jerusalem 'like a bird in a cage' and sends tribute to Nineveh.",
     ["hezekiah", "judah", "jerusalem", "lachish", "sidon", "ashkelon", "ekron", "eltekeh", "2-kings-18", "isaiah-36"],
     [("ii", 37, "ii", 46), ("ii", 47, "ii", 49), ("ii", 50, "ii", 64), ("ii", 65, "ii", 72), ("ii", 73, "ii", 81),
      ("ii", 82, "ii", 83), ("iii", 1, "iii", 17), ("iii", 18, "iii", 34), ("iii", 35, "iii", 49)]),
    ("05-fourth-campaign-bit-yakin", "Annals of Sennacherib: fourth campaign, Bit-Yakin (Chicago Prism iii 50-74)",
     "The fourth campaign, to the land Bit-Yakin in the marshes of the south: Shuzubu the Chaldean is defeated, "
     "Marduk-apla-iddina flees across the sea, and Sennacherib makes his eldest son Ashur-nadin-shumi ruler of Sumer "
     "and Akkad (Babylonia).",
     ["bit-yakin", "merodach-baladan", "ashur-nadin-shumi", "babylon"],
     [("iii", 50, "iii", 64), ("iii", 65, "iii", 74)]),
    ("06-fifth-campaign-mount-nipur-and-ukku", "Annals of Sennacherib: fifth campaign, Mount Nipur and Ukku (Chicago Prism iii 75-iv 31)",
     "The fifth campaign, in the mountains to the north: Sennacherib climbs Mount Nipur, partly on foot, against "
     "cities set 'like the nests of eagles' on its peak, then marches against Maniye, king of the city Ukku.",
     ["mount-nipur", "ukku", "mountains"],
     [("iii", 75, "iii", 80), ("iii", 81, "iv", 4), ("iv", 5, "iv", 14), ("iv", 15, "iv", 31)]),
    ("07-sixth-campaign-across-the-sea", "Annals of Sennacherib: sixth campaign, across the sea to Elam (Chicago Prism iv 32-53)",
     "The sixth campaign: Sennacherib crosses the sea in ships against the people of Bit-Yakin who had fled to the "
     "city Nagitu in Elam; on the way back he defeats and captures Shuzubu (Nergal-ushezib), a Babylonian who had "
     "made himself ruler of Sumer and Akkad, and beats the king of Elam who had come to his aid.",
     ["elam", "bit-yakin", "nagitu", "ships"],
     [("iv", 32, "iv", 39), ("iv", 40, "iv", 49), ("iv", 50, "iv", 53)]),
    ("08-seventh-campaign-elam", "Annals of Sennacherib: seventh campaign, Elam (Chicago Prism iv 54-v 16)",
     "The seventh campaign, against Elam: Sennacherib takes back two border cities, destroys a long list of Elamite "
     "cities, and Kudur-Nahundu, king of Elam, leaves his royal city Madaktu for the mountains; bitter cold and "
     "rain turn the Assyrian army back to Nineveh.",
     ["elam", "kudur-nahundu", "madaktu"],
     [("iv", 54, "iv", 59), ("iv", 60, "v", 5), ("v", 6, "v", 16)]),
    ("09-eighth-campaign-battle-of-halule", "Annals of Sennacherib: eighth campaign, the battle of Halule (Chicago Prism v 17-vi 35)",
     "The eighth campaign: the Babylonians make Shuzubu (Mushezib-Marduk) king and buy the help of Umman-menanu, king "
     "of Elam, with the treasure of the temple Esagil; Sennacherib meets their coalition at Halule on the Tigris "
     "and describes the battle at length.",
     ["halule", "elam", "babylon", "umman-menanu", "battle"],
     [("v", 17, "v", 30), ("v", 31, "v", 34), ("v", 35, "v", 59), ("v", 60, "v", 73), ("v", 74, "v", 79),
      ("v", 80, "vi", 1), ("vi", 2, "vi", 12), ("vi", 13, "vi", 23), ("vi", 24, "vi", 35)]),
    ("10-armory-at-nineveh-and-date", "Annals of Sennacherib: the armory at Nineveh and the date (Chicago Prism vi 36-85)",
     "The building report: Sennacherib tears down the old Rear Palace (the armory) of Nineveh, raises a larger "
     "terrace and builds a new armory for the camp, the horses and the tribute; he asks a later prince to restore it "
     "and to keep his inscription. The last two lines date the prism to the month Du'uzu in the eponymy of Gahilu (689 BCE).",
     ["nineveh", "armory", "building", "date"],
     [("vi", 36, "vi", 38), ("vi", 39, "vi", 44), ("vi", 45, "vi", 54), ("vi", 55, "vi", 83), ("vi", 84, "vi", 85)]),
]

# what each entry adds to the shared introduction
ENTRY_INTRO = {
    "01-titles-of-sennacherib":
        "This entry gives the opening of the text, column i 1-19: the king's titles, down to the first ruled line.",
    "02-first-campaign-babylonia":
        "This entry gives column i 20-64, between the first and second ruled lines of column i: the first campaign, "
        "against Marduk-apla-iddina II of Babylonia. He is the Merodach-baladan who sent envoys to Hezekiah in "
        "2 Kings 20:12 and Isaiah 39:1.",
    "03-second-campaign-kassites-and-ellipi":
        "This entry gives column i 65 to column ii 36, from the second ruled line of column i to the ruled line of "
        "column ii: the second campaign, in the Zagros mountains east of Assyria.",
    "04-third-campaign-hezekiah-of-judah":
        "This entry gives column ii 37 to column iii 49: the third campaign, of 701 BCE, the best known part of the "
        "text. Lines iii 18-49 are Sennacherib's own account of his attack on Judah: he says that he took forty-six "
        "of Hezekiah's walled cities, counted 200,150 people as booty, shut Hezekiah up in Jerusalem 'like a bird in "
        "a cage', and afterwards received thirty talents of gold, eight hundred talents of silver and much else in "
        "Nineveh. The Bible tells the same events from the other side in 2 Kings 18:13-19:37, Isaiah 36-37 and "
        "2 Chronicles 32; 2 Kings 18:14 gives the tribute as thirty talents of gold and three hundred of silver. The "
        "prism does not say that Jerusalem was taken.",
    "05-fourth-campaign-bit-yakin":
        "This entry gives column iii 50-74, between the two ruled lines of column iii: the fourth campaign, to "
        "Bit-Yakin in the far south of Babylonia.",
    "06-fifth-campaign-mount-nipur-and-ukku":
        "This entry gives column iii 75 to column iv 31: the fifth campaign, in the mountains north of Assyria.",
    "07-sixth-campaign-across-the-sea":
        "This entry gives column iv 32-53, between the two ruled lines of column iv: the sixth campaign, by ship "
        "across the head of the Persian Gulf to the coast of Elam.",
    "08-seventh-campaign-elam":
        "This entry gives column iv 54 to column v 16: the seventh campaign, against Elam.",
    "09-eighth-campaign-battle-of-halule":
        "This entry gives column v 17 to column vi 35: the eighth campaign and the battle of Halule (691 BCE), told "
        "at length and in vivid detail.",
    "10-armory-at-nineveh-and-date":
        "This entry gives column vi 36-85, the end of the text: the building of the armory at Nineveh, the address "
        "to a later ruler, and the date written under the last ruled line.",
}


# ---------------------------------------------------------------------------------------------- sources
def fetch():
    for rel, url in SOURCES.items():
        dest = SRC / rel
        if dest.exists() and dest.stat().st_size > 10_000:
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=180) as r:
            dest.write_bytes(r.read())
        print(f"fetched {rel} ({dest.stat().st_size} bytes)")


def render_tlit(cell):
    """ORACC transliteration cell -> HTML: determinatives kept as superscripts, all other markup dropped."""
    cell = re.sub(r'<a[^>]*>\s*<span class="marker ">[^<]*</span>\s*</a>', "", cell)       # note markers
    cell = re.sub(r"<sup[^>]*>(.*?)</sup>", lambda m: "\x01" + re.sub(r"<[^>]+>", "", m.group(1)) + "\x02", cell, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", "", cell)).replace("\u00ad", "").strip()
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"\s+", " ", t).replace("\x01", "<sup>").replace("\x02", "</sup>")


def label_key(lab):
    """'iii 27b' -> ('iii', 27, 'b');  'vi 84A' -> ('vi', 84, 'A')."""
    m = re.fullmatch(r"(i|ii|iii|iv|v|vi) (\d+)([A-Za-z]?)", lab.replace("\xa0", " ").strip())
    assert m, lab
    return m.group(1), int(m.group(2)), m.group(3)


def parse_master():
    """RINAP master page -> ({(col, n): transliteration}, ruled lines, English segments)."""
    h = (SRC / "rinap" / "Q003496.html").read_text(encoding="utf-8")
    assert "Creative Commons Attribution Share-Alike license 3.0" in h
    lines, ruled, segs, last = {}, [], [], None
    for m in re.finditer(r'<tr id="Q003496\.\d+" class="(l|nonl)"[^>]*>(.*?)</tr>', h, flags=re.S):
        kind, r = m.group(1), m.group(2)
        if kind == "nonl":
            assert "<hr" in r
            ruled.append(last)
            continue
        col, n, suf = label_key(html.unescape(re.search(r'<span class="xlabel ">([^<]*)</span>', r).group(1)))
        last = (col, n, suf)
        lines[(col, n, suf)] = render_tlit(re.search(r'<td class="tlit">(.*?)</td>', r, flags=re.S).group(1))
        tr = re.search(r'<td class="t1 xtr"[^>]*>(.*?)</td>', r, flags=re.S)
        if tr:
            segs += english_segments(tr.group(1))
    return lines, ruled, segs


def english_segments(cell):
    """One RINAP translation paragraph -> [(col, n, suffix, html, starts a paragraph)], split at its line markers."""
    out, pos, cell2 = [], 0, ""
    for m in re.finditer(r'<span class="i ">', cell):                # italics -> <em>, spans may nest
        depth, j = 1, m.end()
        while depth:
            k = re.compile(r"<span\b[^>]*/>|<span\b|</span>").search(cell, j)
            if k.group(0).endswith("/>"):
                pass
            elif k.group(0) == "</span>":
                depth -= 1
            else:
                depth += 1
            j = k.end()
        cell2 += cell[pos:m.start()] + "\x03" + cell[m.end():j - len("</span>")] + "\x04"
        pos = j
    cell2 += cell[pos:]
    t = html.unescape(re.sub(r"<[^>]+>", "", cell2)).replace("\u00ad", "").replace("\xa0", " ")
    t = re.sub(r"\s+", " ", t).strip()
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\x03", "<em>").replace("\x04", "</em>")
    parts = re.split(r"\(((?:i|ii|iii|iv|v|vi) \d+[A-Za-z]?)\)", t)
    assert parts[0].strip() == "", parts[0][:40]
    for i in range(1, len(parts), 2):
        col, n, suf = label_key(parts[i])
        out.append((col, n, suf, parts[i + 1].strip(), i == 1))
    return out


def parse_score():
    """RINAP score -> {(col, n, suffix): transliteration of exemplar 1 (A 02793, this prism)}."""
    h = (SRC / "rinap" / "Q003496_score.html").read_text(encoding="utf-8")
    ex1, cur = {}, None
    for m in re.finditer(r"<tr([^>]*)>(.*?)</tr>", h, flags=re.S):
        attr, body = m.group(1), m.group(2)
        if 'class="l"' in attr:
            cur = label_key(html.unescape(re.search(r'label="Sennacherib 22, ([^"]+)"', attr).group(1)))
        elif 'class="e"' in attr and cur is not None:
            tds = re.findall(r"<td[^>]*>(.*?)</td>", body, flags=re.S)
            wit = html.unescape(re.sub(r"<[^>]+>", "", tds[0])).replace("\xa0", " ").strip()
            w = re.fullmatch(r"1=A 02793, ((?:i|ii|iii|iv|v|vi) \d+[A-Za-z]?)", wit)
            if w:
                assert label_key(w.group(1))[:2] == cur[:2], (wit, cur)
                assert cur not in ex1, cur
                ex1[cur] = render_tlit(tds[1])
    return ex1


# ---------------------------------------------------------------------------------------------- images
def cut_name(col, a, b):
    return f"{KEY}/oip2-plate-col-{col}-lines-{a:02d}-{b:02d}.jpg"


def colour_name(n):
    return f"{KEY}/a2793-side-{n}-col-{COLS[n - 1]}-colour.jpg"


def save_images():
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    made = []
    pages = {}
    for col in COLS:
        for a, b, box in CUTS[col]:
            rel = cut_name(col, a, b)
            dest = ROOT / "site" / "assets" / "scans" / rel
            made.append(rel)
            if PLATE[col] not in pages:
                pages[PLATE[col]] = Image.open(SRC / PLATE[col]).convert("RGB")
            pages[PLATE[col]].crop(box).save(dest, quality=82)          # the plate's own resolution, not enlarged
    for n in range(1, 7):
        rel = colour_name(n)
        dest = ROOT / "site" / "assets" / "scans" / rel
        made.append(rel)
        im = Image.open(SRC / "photos" / f"daderot_side{n}.jpg").convert("RGB").crop(COLOUR_BOX[n])
        s = 2000 / max(im.size)
        assert s < 1
        im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS).save(dest, quality=82)
    return made


# ---------------------------------------------------------------------------------------------- notes
def ordinal(n):
    if 10 <= n % 100 <= 20:
        return f"{n}th"
    return f"{n}" + {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")


def cut_for(col, a, b):
    for A, B, _box in CUTS[col]:
        if A <= a and b <= B:
            return A, B
    raise AssertionError((col, a, b))


def plate_note(col, a, b, pic):
    """Where lines a-b of a column stand on the cut of Luckenbill's plate."""
    A, B = cut_for(col, a, b)
    n = NLINES[col]
    s = (f"{pic} is the photograph of column {col} in Luckenbill 1924 (plate '{PLATE_NAME[PLATE[col]].split(' of the ')[0]}', "
         f"a halftone of a photograph of the prism), cut to lines {A}-{B}. ")
    if A == 1:
        s += "The picture begins at the top edge of the column, so its first line is line 1. "
    elif A - 1 in RULED[col]:
        s += (f"A ruled line runs across the top of the picture, with the start of line {A - 1} above it at the left; "
              f"line {A} is the first line under the ruled line. ")
    else:
        s += (f"The lines climb to the right, so the upper left corner has the starts of the lines before it, line {A - 1} "
              f"the lowest of them; line {A} is the first line that crosses the whole width. ")
    k1, k2 = a - A + 1, b - A + 1
    if (col, a) == ("vi", 84):
        s += (f"Counting line {A} as the first, the two date lines in larger writing (84 and 85) are the {ordinal(k1)} "
              f"and {ordinal(k2)} lines down. ")
    elif a == b == A:
        s += f"Line {a} is that first line. "
    elif a == b:
        s += f"Counting line {A} as the first, line {a} is the {ordinal(k1)} line down. "
    elif k1 == 1:
        s += f"Lines {a}-{b} are the first {k2} lines, beginning with line {A}. "
    else:
        s += (f"Counting line {A} as the first, lines {a}-{b} are the {ordinal(k1)} "
              f"{'and' if k2 == k1 + 1 else 'to'} {ordinal(k2)} lines down. ")
    if B == n:
        s += "The picture ends at the foot of the column"
        if col == "vi":
            s += ", where a ruled line follows line 83 and the two date lines stand under it"
        s += ". "
    elif B in RULED[col]:
        s += (f"The ruled line after line {B} is at the bottom of the picture; under it at the right are the ends of the "
              f"next lines, beginning with line {B + 1}. ")
    else:
        s += f"The lower right corner has the ends of the lines that follow, line {B + 1} the highest of them. "
    inner = [r for r in RULED[col] if A <= r < B and (col, r) != ("vi", 83)]
    if inner:
        s += f"Inside the picture a ruled line follows line {inner[0]}. "
    return s


def colour_note(col, a, b, pic):
    """Where lines a-b stand on the colour photograph of the face."""
    n = COLS.index(col) + 1
    r = RULED[col]
    s = (f"{pic} is a colour photograph of the whole prism with column {col} turned to the camera (Daderot, 2015, "
         f"'side {n}'); {r[0]} lines were counted on it from the top of this face to its first ruled line, as in column {col}. ")
    def place(k1, k2, anchor):
        if a == b:
            return f"Line {a} is {anchor[0]}, the {ordinal(k1)} line {anchor[1]}. "
        return (f"Lines {a}-{b} are {anchor[0]}, the {ordinal(k1)} {'and' if k2 == k1 + 1 else 'to'} {ordinal(k2)} "
                f"lines {anchor[1]}. ")
    if b <= r[0]:
        s += place(a, b, ("above that ruled line", "from the top of the face"))
    elif len(r) == 1:
        s += place(a - r[0], b - r[0], ("below that ruled line", "under it"))
    elif b <= r[1]:
        s += place(a - r[0], b - r[0], ("between the two ruled lines of this face", "under the first ruled line"))
    elif col == "vi":
        s += "The two date lines are the last two lines of the face, under its second ruled line. "
    else:
        s += place(a - r[1], b - r[1], ("below the second ruled line of this face", "under it"))
    return s


METHOD = ("The lines were counted on the plate; the counts between the top of the column, its ruled lines and its foot "
          "agree with RINAP's line numbers and rulings for this prism (exemplar 1).")


# ---------------------------------------------------------------------------------------------- build
def build():
    master, ruled, segs = parse_master()
    ex1 = parse_score()

    # the photographed prism against RINAP's numbering
    order = [k for k in master if k[2] != "B"]                   # vi 84B-85B: the Taylor Prism's date, left out
    assert len(order) == 500 and len(master) == 502, (len(order), len(master))
    for col in COLS:
        assert [k[1] for k in order if k[0] == col] == list(range(1, NLINES[col] + 1)), col
    assert [(c, n) for c, n, _ in ruled] == [(c, n) for c in COLS for n in RULED[c]], ruled
    assert sorted(ex1) == sorted(order), (len(ex1), len(order))
    diff = [k for k in order if ex1[k] != master[k]]
    assert diff == [("ii", 31, "")], diff                        # the one variant of this prism (II_31)
    assert "ŠU.II" in master[("ii", 31, "")] and "ŠU.II" not in ex1[("ii", 31, "")]
    assert sum(t.count("[") for t in ex1.values()) == 0          # nothing restored in the exemplar 1 rows
    idx = {(c, n): i for i, (c, n, _) in enumerate(order)}

    # English segments in order, without the Taylor Prism's date
    segs = [s for s in segs if s[2] != "B"]
    assert len(segs) == 131, len(segs)
    seg_i = [idx[(c, n)] for c, n, _, _, _ in segs]
    assert seg_i == sorted(seg_i)
    clean = {idx[(c, n)] for c, n, suf, _, _ in segs if suf in ("", "A") and not (c == "vi" and n == 85)}

    made = save_images()
    entries, rows, covered = [], [], []
    for order_no, (slug, title, desc, themes, secs) in enumerate(ENTRIES, 1):
        tid = PREFIX + slug
        sections, used = [], []
        for c1, a, c2, b in secs:
            i0, i1 = idx[(c1, a)], idx[(c2, b)]
            assert i0 in clean, (c1, a)
            assert i1 + 1 == 500 or i1 + 1 in clean, (c2, b)
            covered += list(range(i0, i1 + 1))
            orig = "<br>".join(
                f"<sup>{c} {n}</sup>{ex1[(c, n, s)]}" for c, n, s in order[i0:i1 + 1])
            en = ""
            for c, n, suf, body, para in segs:
                if not i0 <= idx[(c, n)] <= i1:
                    continue
                en += ("" if not en else "<br>" if para else " ") + f"<sup>{c} {n}{suf if suf == 'b' else ''}</sup>{body}"
            assert en.startswith(f"<sup>{c1} {a}</sup>"), en[:30]
            # where on the pictures
            if c1 == c2:
                A, B = cut_for(c1, a, b)
                scans = [cut_name(c1, A, B), colour_name(COLS.index(c1) + 1)]
                note = plate_note(c1, a, b, "Picture 1") + colour_note(c1, a, b, "Picture 2")
                sec_id = f"{c1}-{a}-{b}" if a != b else f"{c1}-{a}"
                ref = f"Chicago Prism (RINAP 3 Sennacherib 22, ex. 1) column {c1} {a}-{b}"
            else:
                n1 = NLINES[c1]
                A1, B1 = cut_for(c1, a, n1)
                A2, B2 = cut_for(c2, 1, b)
                scans = [cut_name(c1, A1, B1), cut_name(c2, A2, B2),
                         colour_name(COLS.index(c1) + 1), colour_name(COLS.index(c2) + 1)]
                note = (f"This section runs from the foot of column {c1} to the top of column {c2}. "
                        + plate_note(c1, a, n1, "Picture 1") + plate_note(c2, 1, b, "Picture 2")
                        + colour_note(c1, a, n1, "Picture 3") + colour_note(c2, 1, b, "Picture 4"))
                sec_id = f"{c1}-{a}-{c2}-{b}"
                ref = f"Chicago Prism (RINAP 3 Sennacherib 22, ex. 1) column {c1} {a} to column {c2} {b}"
            if (c1, a) == ("vi", 84):
                ref = "Chicago Prism (RINAP 3 Sennacherib 22, ex. 1) column vi 84A-85A (date)"
            note += METHOD
            if idx[("ii", 31)] in range(i0, i1 + 1):
                note += " " + II_31
            for p in scans:
                if p not in used:
                    used.append(p)
            sections.append({"section": sec_id, "original_ref": ref, "original_text": orig, "text": en,
                             "scan_pages": scans, "scan_note": note.strip()})

        first, last = secs[0], secs[-1]
        intro = (
            "<p>The <strong>Oriental Institute Prism of Sennacherib</strong>, often called the Chicago Prism (Chicago, "
            "ISAC Museum A 2793), is a six-sided clay prism from Nineveh, written in Akkadian cuneiform for "
            "Sennacherib, king of Assyria (704-681 BCE). Its six columns hold 500 lines: the king's titles, eight military "
            "campaigns, and the building of the armory at Nineveh. It is the latest edition of his annals that survives and is "
            "dated in the eponymy of Gahilu, 689 BCE. The Taylor Prism in the British Museum carries the same text with a date in "
            "691 BCE.</p>"
            f"<p>{ENTRY_INTRO[slug]}</p>"
            "<p>The whole prism is given in ten entries, which follow the ruled lines that the scribe drew across the "
            "columns. Each section has three parts. The photograph is a piece of the plates in D. D. Luckenbill's "
            "edition of 1924, taken from a photograph of the prism and cut to the lines of the section and their "
            "neighbours; a colour photograph of the same face shows where those lines stand on the prism. The Akkadian "
            "is the transliteration of this prism's own lines (exemplar 1 in the score of RINAP 3, Sennacherib 22). The "
            "English is the RINAP translation by A. K. Grayson and J. Novotny. Numbers such as <em>iii 18</em> give the "
            "column and line of the prism, and stand in both texts. Nothing of the prism is left out; the date line of "
            "the Taylor Prism, which RINAP prints beside this prism's date, is not on this object and is not given.</p>"
        )
        cap = {}
        for col in COLS:
            for A, B, _box in CUTS[col]:
                cap[cut_name(col, A, B)] = f"Column {col}, lines {A}-{B} (photograph in Luckenbill 1924)"
        for n in range(1, 7):
            cap[colour_name(n)] = f"The prism with column {COLS[n - 1]} turned to the camera (colour photograph)"
        source = ("Chicago, ISAC Museum A 2793: photographs from D. D. Luckenbill, The Annals of Sennacherib (OIP 2, 1924, "
                  "public domain) and colour photographs by Daderot on Wikimedia Commons + ORACC RINAP 3 Sennacherib 22, "
                  "score exemplar 1 and translation (CC BY-SA 3.0)")
        entry = {
            "id": tid, "slug": tid, "title": title,
            "language": "Akkadian (RINAP transliteration of this prism) / English (RINAP, Grayson and Novotny)",
            "source": source,
            "description": desc,
            "introduction": intro,
            "translator_notes": [
                "The Akkadian is the row of exemplar 1 (A 02793, this prism) in the RINAP score of Sennacherib 22, line "
                "by line. It is the same as RINAP's master text in 499 of the 500 lines; in column ii 31 this prism "
                "lacks the word-sign ŠU.II.",
                "The transliteration follows RINAP: Sumerian word-signs in capitals, determinatives raised (m before a "
                "man's name, d before a god's name), half brackets round a damaged sign. No sign of the prism's text is restored.",
                "RINAP marks lines inside its English, and a number with b, such as iii 27b, marks a sentence that begins "
                "inside that line. Sections begin only where RINAP has a marker at the start of a line, so a sentence "
                "sometimes runs on from one section into the next (at column ii 1 and column vi 55), and three sections "
                "run from the foot of one column to the top of the next (iii 81-iv 4, iv 60-v 5, v 80-vi 1).",
                "Words in round brackets in the English are RINAP's additions for the sense.",
            ],
            "translation": sections,
            "verification": {
                "scan_source": (f"(1) D. D. Luckenbill, The Annals of Sennacherib (Oriental Institute Publications 2, Chicago 1924), "
                                f"plates 'Detail of columns I-III' and 'Detail of columns IV-VI of the Oriental Institute Prism of "
                                f"Sennacherib': Internet Archive scan of the University of Illinois copy, page images n206 and n208, "
                                f"{OIP2} (the publisher's own page for the book: {OIP2_ISAC}). (2) Wikimedia Commons, 'Six-sided clay "
                                f"prism, side 1 ... side 6, written on behalf of Sennacherib ... Oriental Institute Museum, University "
                                f"of Chicago' (Daderot, 2015), for example {COMMONS}{DADEROT[3]}"),
                "scan_license": ("(1) Luckenbill 1924: public domain (published in the United States in 1924). (2) Daderot's "
                                 "photographs: CC0 1.0 (public domain dedication), as recorded from Wikimedia Commons when the files "
                                 "were downloaded; credit Daderot / Wikimedia Commons"),
                "scan_manuscript": ("Chicago, Institute for the Study of Ancient Cultures (ISAC) Museum, A 2793, the Oriental "
                                    "Institute (Chicago) Prism of Sennacherib; six-sided clay prism, Nineveh, dated in the month "
                                    "Du'uzu of the eponymy of Gahilu (689 BCE)"),
                "scan_mapping": ("Luckenbill's plates name the columns (Col. I-VI). The lines of each column were counted on the "
                                 "plates: i 82, ii 83, iii 81, iv 81, v 88, vi 83 and two date lines, with ruled lines after i 19, "
                                 "i 64, ii 36, iii 49, iii 74, iv 31, iv 53, v 16, vi 35 and vi 83. RINAP 3 Sennacherib 22 gives "
                                 "the same line totals for exemplar 1 (this prism) and records rulings at the same places, so its "
                                 "column and line numbers were read off the plates by counting from the top of a column, a ruled "
                                 "line or the foot of a column; every cut of a plate was checked by eye against the count. The "
                                 "colour photographs were tied to the columns by counting the lines above the first ruled line of "
                                 "the face turned to the camera (19, 36, 49, 31, 16 and 35 lines on sides 1-6)"),
                "scan_mapping_urls": [OIP2, RINAP, SCORE] + [COMMONS + DADEROT[n] for n in range(1, 7)],
                "scan_local_paths": used,
                "original_text_source": (f"ORACC RINAP 3, Sennacherib 22 (Q003496), A. K. Grayson and J. Novotny: the exemplar 1 "
                                         f"(A 02793) rows of the score, {SCORE}; master text at {RINAP}"),
                "original_text_license": "CC BY-SA 3.0 (RINAP page credits)",
                "translation_source": (f"ORACC RINAP 3, Sennacherib 22 (Q003496), English translation by A. K. Grayson and "
                                       f"J. Novotny (The Royal Inscriptions of Sennacherib, King of Assyria, Part 1, 2012): {RINAP}"),
                "translation_license": "CC BY-SA 3.0 (RINAP page credits: 'released under the Creative Commons Attribution Share-Alike license 3.0')",
                "translator": "A. K. Grayson and J. Novotny (RINAP 3)",
                "verified_date": TODAY,
            },
        }
        (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
        entries.append(entry)
        rows.append({
            "id": tid, "slug": tid, "order": order_no, "title": title, "author_id": "sennacherib",
            "language": "Akkadian", "era": "Ancient Near East", "tradition": "mesopotamian", "category": "inscription",
            "date_approx": "689 BCE (annals of 704-691 BCE)", "century": -7, "source": source, "description": desc,
            "themes": ["sennacherib", "assyria", "annals", "chicago-prism", "nineveh"] + themes + ["verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": p, "caption": cap[p]} for p in used]},
        })

    assert covered == list(range(500)), "sections must cover every line of the prism once, in order"
    for f in PUB_DIR.glob(f"{PREFIX}*.json"):                      # no stale entries from an earlier run
        if f.stem not in {r["id"] for r in rows}:
            f.unlink()
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX, "label": "Sennacherib's Annals (Chicago Prism)",
            "group": "Mesopotamia", "date_sort": -689,
            "author_name": "Sennacherib, king of Assyria (704-681 BCE)",
            "source_url": RINAP,
            "critical_edition": "ORACC RINAP 3, Sennacherib 22, score exemplar 1 (Grayson and Novotny)",
            "translator_name": "A. K. Grayson and J. Novotny (RINAP 3)",
            "original_lang_label": "Akkadian · RINAP transliteration",
            "original_lang_code": "akk",
            "edition_label": "",
            "search_terms": ("sennacherib prism annals chicago prism oriental institute prism taylor prism hezekiah judah jerusalem "
                             "caged bird bird in a cage lachish assyria nineveh 701 2 kings 18 isaiah 36 merodach-baladan "
                             "babylon elam halule a 2793"),
            "description": ("The Annals of Sennacherib on the six-sided clay prism in Chicago (689 BCE): the king's titles, his "
                            "eight campaigns, among them the campaign of 701 BCE against Hezekiah of Judah, shut up in "
                            "Jerusalem 'like a bird in a cage', and the building of the armory at Nineveh. All 500 lines, each "
                            "passage with a photograph of its lines on the prism, the Akkadian of the prism and the RINAP English."),
        },
        "texts": rows,
        "authors": [{"id": "sennacherib", "name": "Sennacherib", "dates": "reigned 704-681 BCE", "century": -7,
                     "era": "Ancient Near East", "tradition": "mesopotamian", "language": "Akkadian",
                     "bio": "King of Assyria, son of Sargon II, who made Nineveh his capital and attacked Judah in 701 BCE; "
                            "named in 2 Kings 18-19 and Isaiah 36-37."}],
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    nsec = sum(len(e["translation"]) for e in entries)
    print(f"wrote {len(entries)} entries, {nsec} sections, {len(made)} image files")
    for e in entries:
        o = re.sub(r"<[^>]+>", " ", e["translation"][0]["original_text"]).split()
        t = re.sub(r"<[^>]+>", " ", e["translation"][-1]["text"]).split()
        print(f"  {e['id'][len(PREFIX):]}: {len(e['translation'])} sections; first Akkadian words '{' '.join(o[:5])}'; "
              f"last English words '{' '.join(t[-5:])}'")


if __name__ == "__main__":
    fetch()
    build()
