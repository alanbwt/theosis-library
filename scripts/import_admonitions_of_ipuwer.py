#!/usr/bin/env python3
"""
import_admonitions_of_ipuwer.py -- The Admonitions of Ipuwer (Papyrus Leiden I 344 recto).

Collection key: admonitions-of-ipuwer   (entry verified-admonitions-of-ipuwer-leiden-i-344-recto)

Chain of evidence
-----------------
1. OBJECT   Leiden, Rijksmuseum van Oudheden (RMO), AMS 27 = Papyrus Leiden I 344,
            bought in 1828 with the Anastasi collection; hieratic book hand of the
            19th Dynasty. The recto carries the Admonitions on 17 pages; the roll is
            cut into eight sheets (vel 1-8). The RMO catalogue (read through the
            museum's Europeana records, cached in data/sources/<key>/europeana/)
            gives for each sheet the pages, the lines per page and the lines that
            hold red rubrics: vel 1 = recto I (11 lines) and II (14); vel 2 = III, IV;
            vel 3 = V, VI; vel 4 = VII, VIII; vel 5 = IX (14), X (13); vel 6 = XI (13),
            XII (14); vel 7 = XIII (14), XIV (11 kept); vel 8 = XV, XVI, XVII.
2. SCANS    The museum's infrared photographs, one per page of the recto, each with
            a typed label on the print ("Hierat.Pap.Leiden I 344 Recto VII. = Gardiner
            Admonitions. = Leemans Monum.eg. IIe Partie Pl.CVIII") and a scale bar; and
            two of its colour photographs (sheet 1 with page II; sheet 6 with pages XI
            and XII). They are the files the museum's collection website serves as
            www.rmo.nl/imageproxy/jpg/<id>, 1600 px wide. That website answers
            automated requests with a bot check, and the museum's older image host
            (img.rmo.nl, the address in the Europeana records) returns HTTP 502; the
            files used here are therefore the Internet Archive Wayback Machine copies
            of those same addresses (captures of 2024). The Europeana records for
            AMS 27 vel 1-8 carry the rights statement CC BY 4.0 ("Creative Commons
            By-licensie: bron: Rijksmuseum van Oudheden, Leiden") and name images of
            this same series (148485, 148498, 148502, 148504, 247128).
            NOT AVAILABLE: the photographs of sheet 2 (ids 148486-148489, pages III
            and IV) were never captured by the Wayback Machine. Pages III and IV are
            therefore left out of this collection.
            Two more colour photographs come from Wikimedia Commons: page VII
            (File:Papyrus van Ipoewer - Google Art Project.jpg, public domain) and
            page I, cropped from a visitor's photograph of sheet 1 in its showcase
            (File:Ipuwer Papyrus.jpg, Yuropoulos, 2019, CC BY-SA 4.0). A small RMO
            colour photograph of sheet 4 (id 196207) is added for page VIII.
            LIMIT: infrared plates hardly register red ink, so on pages I, II and
            V-X the red opening words of the passages show only as faint traces on
            the plate. Pages I, II, VII and VIII also have a colour photograph that
            shows the red; pages V, VI, IX and X have the infrared plate alone.
            The plates of Gardiner 1909 are hand copies (hieroglyphic transcription),
            except one collotype of page VII, and are not used.
            Checked by eye on every photograph: the typed page label, the number of
            lines, and the damage against the RMO description (PAGES below).
3. ORIGINAL Thesaurus Linguae Aegyptiae, edition by Roland Enmarch, from the TLA
            database extract of January 2018 (urn:nbn:de:kobv:b4-opus4-29190) as
            converted to TEI by S. D. Schweitzer, AED-TEI
            (github.com/simondschweitzer/aed-tei), text GJA5VMSJDFAOPG6TP6ZYY3KCRI,
            CC BY-SA 4.0. Transliteration with the papyrus page,line numbers; Unicode
            hieroglyphs from the *_hiero.xml file.
4. ENGLISH  Alan H. Gardiner, The Admonitions of an Egyptian Sage from a Hieratic
            Papyrus in Leiden (Pap. Leiden 344 recto), Leipzig: J. C. Hinrichs, 1909
            (public domain). The translation printed in italics after each passage,
            pp. 19-95, transcribed by hand from the page images of the archive.org
            copy admonitionsofegy00gard_0 and compared word by word with the OCR text
            of three archive.org copies:
            data/sources/<key>/gardiner1909/gardiner_translation_verified.txt
            (the OCR itself is too poor to use: the translation is set in italics).
            Gardiner's passages are the section units. Each was matched to the TLA
            sentences by its opening formula (jw ms = "Forsooth", m=tn = "Behold",
            HDi = "Destroy(ed)", sxA = "Remember", jw jr=f Hm nfr = "It is however
            good") and its line numbers; the few boundaries without a formula were
            settled by reading Gardiner against the TLA text (SECTIONS below).

Usage:  python3 scripts/import_admonitions_of_ipuwer.py           (build)
        python3 scripts/import_admonitions_of_ipuwer.py --force   (rebuild the images)
"""

import argparse
import html
import io
import json
import re
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
KEY = "admonitions-of-ipuwer"
PREFIX = f"verified-{KEY}-"
ENTRY = PREFIX + "leiden-i-344-recto"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()

T = "{http://www.tei-c.org/ns/1.0}"
XID = "{http://www.w3.org/XML/1998/namespace}id"
UA = "TheosisLibrary/1.0 (https://theosislibrary.com; non-commercial research)"
TLA_ID = "GJA5VMSJDFAOPG6TP6ZYY3KCRI"
AED_RAW = "https://raw.githubusercontent.com/simondschweitzer/aed-tei/master/files/"
AED_API = "https://api.github.com/repos/simondschweitzer/aed-tei/contents/files/"
WAYBACK = "https://web.archive.org/web/2024id_/https://www.rmo.nl/imageproxy/jpg/"
GAP_FILE = "Papyrus_van_Ipoewer_-_Google_Art_Project.jpg"
COMMONS = "https://commons.wikimedia.org/wiki/File:"
GARDINER = SRC / "gardiner1909" / "gardiner_translation_verified.txt"
LONG, QUALITY = 2000, 82

ROMAN = {1: "I", 2: "II", 5: "V", 6: "VI", 7: "VII", 8: "VIII", 9: "IX", 10: "X", 11: "XI", 12: "XII",
         13: "XIII", 14: "XIV", 15: "XV", 16: "XVI", 17: "XVII"}

# --------------------------------------------------------------------------
# Photographs. page -> (local file, RMO image id, typed label read on the print,
# what was seen on the photograph)
# --------------------------------------------------------------------------
PAGES = {
    1: ("recto-01.jpg", 148481, "Recto I.",
        "11 lines counted; only the left part of the page survives, so every line lacks its beginning (RMO: 11 lines, rubric in line 9); "
        "the first signs of the lines of page II show at the left edge"),
    2: ("recto-02.jpg", 148485, "Recto II.",
        "14 lines counted (RMO: 14 lines, a rubric in every line); the line ends of page I show at the right edge"),
    5: ("recto-05.jpg", 148490, "Recto V.", "14 lines counted (RMO: 14 lines, rubrics in lines 3-7, 9, 11-12)"),
    6: ("recto-06.jpg", 148491, "Recto VI", "14 lines counted (RMO: 14 lines, rubrics in lines 1, 3-9, 11, 12 and 14)"),
    7: ("recto-07.jpg", 148493, "Recto VII.", "14 lines counted (RMO: 14 lines, a rubric in every line)"),
    8: ("recto-08.jpg", 148495, "Recto VIII.",
        "14 lines counted, the lower left corner of the page torn away (RMO: 14 lines, a rubric in every line, damage in lines 1-2 and 7-14)"),
    9: ("recto-09.jpg", 148496, "Recto IX.",
        "the first lines run the full width, then a large hole takes the middle of the lower lines (RMO: 14 lines, rubrics in 1-6 and 8, damage in 5-14)"),
    10: ("recto-10.jpg", 148498, "Recto X.",
         "four full lines at the top, two large holes below them (RMO: 13 lines, rubrics in 2, 3 and 12, damage in 5-13)"),
    11: ("recto-11.jpg", 148499, "Recto XI.",
         "four full lines at the top, large holes in the middle, the last two lines nearly whole at the foot (RMO: 13 lines, no rubric)"),
    12: ("recto-12.jpg", 148500, "Recto XII.", "14 lines counted, with holes in the middle lines (RMO: 14 lines, no rubric, two holes between lines 6 and 12)"),
    13: ("recto-13.jpg", 148501, "Recto,XIII.", "14 lines, a long hole across the middle (RMO: 14 lines, no rubric, holes between lines 5 and 11)"),
    14: ("recto-14.jpg", 148502, "Recto,XIV.",
         "the first lines at the top and the last lines at the foot, with a wide tear across the middle of the sheet (RMO: 11 lines kept, large gap between lines 6 and 7)"),
    15: ("recto-15.jpg", 148505, "Recto,XV.",
         "strips of the first lines at the top and of the last lines at the foot; the middle of the sheet is torn away (RMO: 10 lines kept, no line complete)"),
    16: ("recto-16-17.jpg", 148507, "Recto XVII,XVI.",
         "page XVI is the right half of this photograph: strips of the top and bottom lines (RMO: 8 lines kept)"),
    17: ("recto-16-17.jpg", 148507, "Recto XVII,XVI.",
         "page XVII is the left end of this photograph, where the text stops (RMO: 6 lines kept)"),
}
# Pages torn right across, on which the lines cannot be counted in one run from the top
TORN = {14, 15, 16, 17}
# Colour photographs: page -> (local file, source, caption, what was seen)
VISITOR_FILE = "Ipuwer_Papyrus.jpg"       # Commons, Yuropoulos, 2019, CC BY-SA 4.0: sheet 1 in its showcase
VISITOR_BOX = (2500, 0, 4064, 2048)       # the page I part of that 4064 x 2048 photograph
COLOUR = {
    1: ("recto-01-colour.jpg", ("commons", VISITOR_FILE, VISITOR_BOX),
        "Colour photograph of page I in the museum showcase (Yuropoulos, Wikimedia Commons, CC BY-SA 4.0)",
        "the same 11 lines with the same torn outline, and the red rubric in line 9"),
    2: ("recto-02-colour.jpg", ("rmo", 148484), "Colour photograph of sheet 1: page II and the line ends of page I (RMO)",
        "the same 14 lines as the infrared photograph, with the red rubrics"),
    7: ("recto-07-colour.jpg", ("commons", GAP_FILE, None), "Colour photograph of page VII (Wikimedia Commons, Google Art Project)",
        "the same 14 lines; the faded red rubrics (m=tn, 'Behold') open 2, 2, 1, 2, 1 and 1 passages in lines 1-6, as in the TLA text"),
    8: ("recto-07-08-colour.jpg", ("rmo", 196207), "Colour photograph of sheet 4, at small size: page VII (right) and page VIII (left) (RMO)",
        "page VIII is the left half, with the same 14 lines and torn lower left corner, and faint red rubrics in its lines; "
        "this photograph is small (1200 px for both pages)"),
    11: ("recto-11-12-colour.jpg", ("rmo", 247128), "Colour photograph of sheet 6: page XI (right) and page XII (left) (RMO)",
         "page XI on the right and page XII on the left, with the same holes as the infrared photographs"),
    12: ("recto-11-12-colour.jpg", ("rmo", 247128), "Colour photograph of sheet 6: page XI (right) and page XII (left) (RMO)",
         "page XI on the right and page XII on the left, with the same holes as the infrared photographs"),
}
# Pages with red rubrics: red ink hardly registers in infrared
RUBRIC_PAGES = {1, 2, 5, 6, 7, 8, 9, 10}
IR_RED = "on this infrared plate the red opening words of the passages show only as faint traces, the black text is clear"
RMO_RECORDS = {1: 170909, 2: 170909, 5: 170912, 6: 170912, 7: 170913, 8: 170913, 9: 170914, 10: 170914,
               11: 170915, 12: 170915, 13: 170916, 14: 170916, 15: 170917, 16: 170917, 17: 170917}

# --------------------------------------------------------------------------
# Sections: (Gardiner's heading, first TLA sentence, last TLA sentence, page of
# Gardiner 1909 on which the translation is printed, first words of the TLA
# sentence without brackets). Sentence numbers are 1-based indexes into the
# sentence list of the TEI file.
# Left out: TLA sentences 80-157 (Gardiner 3,1 to 4,13-5,2: pages III-IV and the
# two lines of page V that end the last passage of page IV), 473-474 (traces in
# 14,6-14,10 that Gardiner does not translate) and 522 (one word in 17,3).
# --------------------------------------------------------------------------
SECTIONS = [
    ("1,1-1,6", 1, 11, 19, "jr,j-ꜥꜣ.pl ḥr"),
    ("1,6-1,9", 12, 18, 20, "mḏd sw r"),
    ("1,9-1,11", 19, 21, 21, "jw ms ḥr"),
    ("1,14(?)-2,1", 22, 23, 23, "jw ms ___"),
    ("2,1-2,2", 24, 26, 23, "jw ms sf.pl"),
    ("2,2", 27, 30, 24, "jw ms ḥr"),
    ("2,2-2,3", 31, 33, 24, "jw ms ḥꜣq.w"),
    ("2,3", 34, 36, 24, "jw ms ḥꜥpj"),
    ("2,4", 37, 38, 24, "jw ms ḥm,t.pl"),
    ("2,4-2,5", 39, 40, 24, "jw ms šwꜣ,w.pl"),
    ("2,5", 41, 42, 25, "jw ms ḥm.pl"),
    ("2,5-2,6", 43, 47, 25, "jw ms jb"),
    ("2,6-2,7", 48, 50, 26, "jw ms mwt.pl"),
    ("2,7-2,8", 51, 54, 26, "jw ms šps,w.pl"),
    ("2,8", 55, 57, 26, "jw ms rmṯ.pl"),
    ("2,8-2,9", 58, 59, 27, "jw ms tꜣ"),
    ("2,9", 60, 61, 27, "jw ms kfꜣ.pl-jb.pl"),
    ("2,10", 62, 63, 27, "jw ms jtr,w"),
    ("2,10-2,11", 64, 65, 28, "jw ms sbḫ,t.pl"),
    ("2,11", 66, 67, 28, "jw ms swhꜣ"),
    ("2,12-2,13", 68, 74, 29, "jw ms msḥ.pl"),
    ("2,13-2,14", 75, 77, 30, "jw ms rmṯ.pl"),
    ("2,14", 78, 79, 30, "jw ms zꜣ-z"),
    ("5,2-5,3", 158, 159, 41, "jw ms sr.w.pl"),
    ("5,3", 160, 161, 42, "jw ms tꜣ,w"),
    ("5,3-5,4", 162, 163, 42, "jw ms mꜣꜥ,t"),
    ("5,4-5,5", 164, 165, 42, "jw ms sḫs.w.pl"),
    ("5,5", 166, 167, 42, "jw ms ꜥw,t"),
    ("5,6-5,7", 168, 170, 36, "jw ms ms.w.pl"),
    ("5,7-5,9", 171, 179, 43, "jw ms šꜥ,t"),
    ("5,9-5,11", 180, 183, 43, "jw ms kꜣ,t"),
    ("5,11-5,12", 184, 188, 44, "jw ms wꜣ,t.pl"),
    ("5,12-6,1", 189, 194, 45, "jw ms nfꜣj"),
    ("6,1-6,3", 195, 198, 45, "jw ms wnm"),
    ("6,3-6,5", 199, 207, 46, "jw ms jt"),
    ("6,5-6,6", 208, 209, 46, "jw ms ḫnt,j"),
    ("6,6-6,7", 210, 211, 47, "jw ms ḥkꜣ,w"),
    ("6,7-6,8", 212, 213, 48, "jw ms wn"),
    ("6,8", 214, 215, 48, "jw ms zẖꜣw.w.pl"),
    ("6,8-6,9", 216, 217, 49, "jw ms zẖꜣw.w.pl-n.w-tmꜣm"),
    ("6,9-6,11", 218, 220, 49, "jw ms hp.w.pl"),
    ("6,11", 221, 222, 50, "jw ms ḥwrw.pl"),
    ("6,12", 223, 224, 51, "jw ms ḫnr,t"),
    ("6,12-6,14", 225, 228, 52, "jw ms ms.w.pl"),
    ("6,14", 229, 230, 37, "jw ms wn.pl"),
    ("7,1", 231, 232, 52, "m =tn js"),
    ("7,1-7,2", 233, 233, 53, "m =tn js"),
    ("7,2", 234, 235, 54, "m =tn qrs"),
    ("7,2-7,3", 236, 236, 54, "m =tn js"),
    ("7,3-7,4", 237, 237, 54, "m =tn js"),
    ("7,4", 238, 239, 55, "m =tn sštꜣ"),
    ("7,4-7,5", 240, 241, 55, "m =tn Km,t"),
    ("7,5-7,6", 242, 243, 55, "m =tn šdi̯.w"),
    ("7,6-7,7", 244, 245, 56, "m =tn ẖnw"),
    ("7,7", 246, 247, 56, "m =tn tꜣ"),
    ("7,7-7,8", 248, 249, 56, "m =tn qrḥ,t"),
    ("7,8", 250, 251, 56, "m =tn nb.w.pl"),
    ("7,9", 252, 253, 57, "m =tn js"),
    ("7,9-7,10", 254, 255, 57, "m =tn qnb,t"),
    ("7,10", 256, 258, 57, "m =tn šps,t.pl"),
    ("7,10-7,11", 259, 260, 58, "m =tn nb"),
    ("7,11-7,12", 261, 262, 58, "m =tn nb.w.pl"),
    ("7,12", 263, 265, 58, "m =tn tm"),
    ("7,13", 266, 267, 58, "m =tn jw,tj"),
    ("7,13-7,14", 268, 269, 59, "m =tn ḫm"),
    ("7,14", 270, 270, 60, "m =tn nb.w.pl"),
    ("7,14-8,1", 271, 272, 60, "m =tn sḏr"),
    ("8,1-8,2", 273, 274, 61, "m =tn jw,tj"),
    ("8,2", 275, 276, 61, "m =tn šwꜣw.w"),
    ("8,2-8,3", 277, 278, 61, "m =tn wdp,w.pl"),
    ("8,3-8,4", 279, 280, 61, "m =tn jw,tj"),
    ("8,4", 281, 281, 62, "m =tn wš"),
    ("8,5", 282, 284, 62, "m =tn jw,tj.t"),
    ("8,5-8,7", 285, 289, 62, "m =tn nfr"),
    ("8,7-8,8", 290, 290, 63, "m =tn šps,t.pl"),
    ("8,8-8,9", 291, 292, 63, "m =tn js"),
    ("8,9-8,10", 293, 294, 64, "m =tn ms.pl"),
    ("8,10-8,11", 295, 296, 64, "m =tn nsw,y.w.pl"),
    ("8,11-8,12", 297, 298, 65, "m =tn tm"),
    ("8,12", 299, 300, 65, "m =tn nsw,y.w.pl"),
    ("8,12-8,13", 301, 302, 65, "m =tn ḥm,t.pl"),
    ("8,13-8,14", 303, 304, 65, "m =tn šps,t.pl"),
    ("8,14", 305, 306, 66, "m =tn ḥr,j.w.pl"),
    ("8,14-9,1", 307, 308, 66, "m =tn nb.w.pl"),
    ("9,1-9,2", 309, 310, 66, "m =tn šps,t.pl"),
    ("9,2", 311, 311, 66, "m =tn jꜣw,t.pl"),
    ("9,2-9,3", 312, 313, 67, "m =tn jḥ.pl"),
    ("9,3", 314, 316, 67, "m =tn smꜣmw.tw"),
    ("9,3-9,4", 317, 318, 68, "m =tn jw,tj"),
    ("9,4-9,5", 319, 320, 68, "m =tn jw,tj.pl"),
    ("9,5", 321, 322, 68, "m =tn jw,tj"),
    ("9,5-9,6", 323, 323, 69, "m =tn qn.pl"),
    ("9,6", 324, 324, 69, "m =tn ḥmw.w.pl"),
    ("9,7-9,8", 325, 328, 69, "m =tn _"),
    ("9,8-9,11", 329, 338, 70, "ḥḏi̯.pl"),
    ("9,11-10,2", 339, 352, 71, "ḥḏi̯.pl"),
    ("10,2-10,3", 353, 355, 72, "ḥḏi̯.t.pl jri̯.t hꜣb.tw"),
    ("10,3-10,6", 356, 362, 72, "rmi̯.y r =f"),
    ("10,6-10,7", 363, 365, 73, "ḥḏi̯.pl ḫft,j.w.pl n.w"),
    ("10,7-10,8", 366, 366, 73, "ḥḏi̯.pl ḫft,j.w.pl n.w"),
    ("10,8-10,9", 367, 369, 74, "ḥḏi̯.pl ḫft,j.w.pl n.w"),
    ("10,9-10,10", 370, 370, 74, "ḥḏi̯.pl ḫft,j.w.pl n.w"),
    ("10,10-10,11", 371, 372, 74, "ḥḏi̯.pl ḫft,j.w.pl n.w"),
    ("10,11-10,12", 373, 374, 74, "ḥḏi̯.pl ḫft,j.w.pl n.w"),
    ("10,12-10,13", 375, 378, 75, "sḫꜣ.pl tḫb"),
    ("10,13-11,1", 379, 379, 75, "sḫꜣ.pl sqd šnw,t"),
    ("11,1-11,2", 380, 380, 76, "sḫꜣ.pl jni̯.t rʾ.pl"),
    ("11,2", 381, 381, 76, "sḫꜣ.pl wšꜥ ḥsmn"),
    ("11,3-11,4", 382, 382, 76, "sḫꜣ.pl sꜥḥꜥ sn,wt.pl"),
    ("11,4-11,6", 383, 385, 77, "sḫꜣ.pl nḏri̯ tp-rd.pl"),
    ("11,6", 386, 386, 77, "sḫꜣ.pl sft jwꜣ.pl"),
    ("11,6-11,10", 387, 390, 77, "sḫꜣ.pl pri̯.t wḫꜣ"),
    ("11,11-12,6", 391, 412, 78, "n gꜣw,t rmṯ.pl"),
    ("12,6-12,11", 413, 428, 84, "jr snm.n.tw =n"),
    ("12,11-13,9", 429, 459, 84, "jr m jrr"),
    ("13,9", 460, 461, 87, "jw jr =f"),
    ("13,10", 462, 462, 87, "jw jr =f"),
    ("13,10-13,11", 463, 463, 87, "jw jr =f"),
    ("13,11-13,12", 464, 465, 88, "jw jr =f"),
    ("13,12-13,13", 466, 466, 88, "jw jr =f"),
    ("13,13-13,14", 467, 467, 88, "jw jr =f"),
    ("13,14-14,1", 468, 469, 89, "jw jr =f"),
    ("14,1-14,3", 470, 470, 89, "jw jr =f"),
    ("14,3-14,5", 471, 472, 90, "jw jr =f"),
    ("14,10-15,13", 475, 501, 91, "__w.wj rʾ nb"),
    ("15,13-16,1", 502, 505, 92, "ḏd.t.n J-pw-srwr wšb"),
    ("16,1-17,2", 506, 521, 94, "wn z pw"),
]
# Gardiner records that make up a section when it is not the heading itself
RECORDS = {"1,14(?)-2,1": ["1,14-2,1"], "8,5": ["8,5", "8,5b"]}


# --------------------------------------------------------------------------
def fetch(url, headers=()):
    cmd = ["curl", "-sL", "-m", "300", "-A", UA]
    for h in headers:
        cmd += ["-H", h]
    out = subprocess.run(cmd + [url], capture_output=True, check=True).stdout
    time.sleep(2)
    return out


def tla_file(name):
    p = SRC / name
    if not p.exists():
        SRC.mkdir(parents=True, exist_ok=True)
        data = fetch(AED_RAW + name)
        if not data.lstrip().startswith(b"<?xml"):
            data = fetch(AED_API + name, headers=("Accept: application/vnd.github.raw",))
        if not data.lstrip().startswith(b"<?xml"):
            raise RuntimeError(f"could not download {name}")
        p.write_bytes(data)
    return p


def rmo_image(rid):
    p = SRC / "wayback" / "img" / f"rmo_{rid}.jpg"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        data = fetch(f"{WAYBACK}{rid}")
        if data[:3] != b"\xff\xd8\xff":
            raise RuntimeError(f"Wayback Machine did not return a JPEG for RMO image {rid}")
        p.write_bytes(data)
    return p


def commons_image(name):
    p = SRC / "photos" / name
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        data = fetch(f"https://commons.wikimedia.org/w/index.php?title=Special:Redirect/file/{name}")
        if data[:3] != b"\xff\xd8\xff":
            raise RuntimeError(f"could not download {name}")
        p.write_bytes(data)
    return p


def build_scan(local, src, force):
    """RMO files (1600 or 1200 px JPEGs) are copied as delivered; Commons files are cropped if a box is
    given and reduced to LONG px."""
    dest = SCAN_DIR / local
    if dest.exists() and not force:
        return dest
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    path = rmo_image(src[1]) if src[0] == "rmo" else commons_image(src[1])
    im = Image.open(path)
    box = src[2] if len(src) > 2 else None
    if box is None and max(im.size) <= LONG and im.format == "JPEG":
        shutil.copyfile(path, dest)
    else:
        im = ImageOps.exif_transpose(im).convert("RGB")
        if box:
            im = im.crop(box)
        im.thumbnail((LONG, LONG), Image.LANCZOS)
        im.save(dest, "JPEG", quality=QUALITY, optimize=True)
    return dest


# ---------------------------- TLA TEI -------------------------------------
def render_word(el):
    """Transliteration of one <w>, with Leiden-style brackets for the TEI markup."""
    def walk(e):
        tag = e.tag.replace(T, "")
        if tag == "fs":
            return e.tail or ""
        inner = (e.text or "") + "".join(walk(c) for c in e)
        if tag == "supplied":
            inner = f"[{inner}]" if e.get("reason") == "lost" else f"〈{inner}〉"
        elif tag == "surplus":
            inner = "{" + inner + "}"
        elif tag in ("damage", "unclear"):
            inner = f"⸢{inner}⸣"
        elif tag == "add":
            inner = f"\\{inner}/"
        elif tag == "gap":
            inner = "[…]"
        return inner + (e.tail or "") if tag != "w" else inner
    return re.sub(r"\s+", "", walk(el))


def tla_sentences():
    """List of sentences; each sentence = list of tokens ('lb', n) | ('w', translit, word_id) | ('gap',)."""
    root = ET.parse(tla_file(f"{TLA_ID}.xml")).getroot()
    ab = root.find(f".//{T}body/{T}ab")
    sents = []

    def walk(e, cur):
        tag = e.tag.replace(T, "")
        if tag == "s":
            cur = []
            sents.append(cur)
            for c in e:
                walk(c, cur)
            return
        if cur is None:
            cur = []
            sents.append(cur)
        if tag == "lb":
            cur.append(("lb", e.get("n")))
        elif tag == "w":
            cur.append(("w", render_word(e), e.get(XID)))
        elif tag == "gap":
            cur.append(("gap",))
        else:
            for c in e:
                walk(c, cur)

    for child in ab:
        walk(child, None)
    return [s for s in sents if s]


def tla_hiero():
    txt = tla_file(f"{TLA_ID}_hiero.xml").read_text(encoding="utf-8")
    return {m.group(1): m.group(2).strip() for m in re.finditer(r'<w corresp="src:([^"]+)">([^<]*)</w>', txt)}


def norm_line(n):
    """'[5,6-7]' -> '5,6-7' ; '[2, 8]' -> '2,8'"""
    n = n.strip().strip("[]").replace(" ", "")
    return re.sub(r"^(\d+)\.(\d+)$", r"\1,\2", n)


def page_of(line):
    return int(line.split(",")[0])


def restored(word):
    """True for a word that the editor restores in full (nothing of it is on the papyrus)."""
    return bool(re.fullmatch(r"\[[^\[\]]*\]", word))


def render_range(sents, a, b, hiero):
    """Sentences a..b (1-based, inclusive) -> (translit html, hieroglyph html, lines that carry
    words of the range, pages on which at least one word is not a full restoration)."""
    cur = None
    for s in sents[:a - 1]:
        for t in s:
            if t[0] == "lb":
                cur = norm_line(t[1])
    out, hout, lines, kept = [], [], [], set()
    pending = cur
    for s in sents[a - 1:b]:
        for t in s:
            if t[0] == "lb":
                cur = pending = norm_line(t[1])
                continue
            if pending:
                out.append(f"<sup>{pending}</sup>")
                hout.append(f"<sup>{pending}</sup>")
                lines.append(pending)
                pending = None
            if t[0] == "gap":
                out.append('<span class="lacuna">[…]</span>')
                hout.append('<span class="lacuna">[…]</span>')
            else:
                out.append(html.escape(t[1], quote=False))
                h = hiero.get(t[2], "")
                hout.append(h if h else f"<em>{html.escape(t[1], quote=False)}</em>")
                if not restored(t[1]):
                    kept.add(page_of(cur))
    txt = " ".join(out).replace("</sup> ", "</sup>")
    htxt = " ".join(hout).replace("</sup> ", "</sup>")
    return txt, htxt, lines, kept


# ---------------------------- Gardiner 1909 -------------------------------
def gardiner_records():
    assert GARDINER.exists(), f"missing hand transcription {GARDINER}"
    recs = {}
    for ln in GARDINER.read_text(encoding="utf-8").splitlines():
        if not ln or ln.startswith("#"):
            continue
        ref, text = ln.split("|", 1)
        assert ref not in recs, ref
        recs[ref] = text.strip()
    return recs


DOTS = r"\. \. \. \. \."
LAC = '<span class="lacuna">. . . . .</span>'


def english(text):
    """Gardiner's paragraph as minimal HTML: his rows of dots become lacuna spans, his angular
    brackets (words supplied by emendation) are printed as such."""
    t = html.escape(text, quote=False)
    t = t.replace("&lt;", "⟨").replace("&gt;", "⟩")
    t = re.sub(r"(?<=\S)\. " + DOTS, ". @@", t)      # full stop of a sentence, then a row of dots
    t = re.sub(DOTS, "@@", t)
    assert ". . ." not in t, text
    return t.replace("@@", LAC)


# ---------------------------- entry ---------------------------------------
def line_words(lines):
    """'lines 3-4' / 'line 7' for the lines of one page."""
    nums = []
    for l in lines:
        for x in l.split(",")[1].split("-"):
            nums.append(int(x))
    lo, hi = min(nums), max(nums)
    return f"line {lo}" if lo == hi else f"lines {lo}-{hi}"


def make_sections(sents, hiero, gard):
    out, used = [], set()
    for label, a, b, gpage, anchor in SECTIONS:
        tr, hi, lines, kept = render_range(sents, a, b, hiero)
        first = re.sub(r"[\[\]⸢⸣〈〉{}]", "", " ".join(t[1] for t in sents[a - 1] if t[0] == "w"))
        assert first.startswith(anchor), (label, first[:40], anchor)
        refs = RECORDS.get(label, [label])
        for r in refs:
            assert r in gard and r not in used, r
            used.add(r)
        text = "<br>".join(english(gard[r]) for r in refs)
        pages = sorted({page_of(l) for l in lines})
        shown = [p for p in pages if p in kept]
        assert shown and all(p in PAGES for p in pages), (label, pages)
        scans, seen = [], []
        for p in shown:
            for f in (PAGES[p][0], COLOUR[p][0] if p in COLOUR else None):
                if f and f"{KEY}/{f}" not in scans:
                    scans.append(f"{KEY}/{f}")
        assert len(scans) <= 4, (label, scans)
        span = lines[0] if lines[0] == lines[-1] else f"{lines[0]}-{lines[-1]}"
        sent = f"sentence {a}" if a == b else f"sentences {a}-{b}"
        note = [f"Leiden I 344 recto {span} (TLA page,line numbers) = Gardiner's passage {label} (1909, p. {gpage}); TLA {sent}."]
        for p in shown:
            lw = line_words([l for l in lines if page_of(l) == p])
            how = (f"{lw} counted from the top" if p not in TORN else
                   f"{lw} in the edition's numbering (the sheet is torn across the middle: its upper lines are counted down "
                   f"from the top edge, its lower lines up from the foot)")
            red = f"; {IR_RED}" if p in RUBRIC_PAGES else ""
            if PAGES[p][0] in seen:
                where = f"Page {ROMAN[p]}, {how}: the same photograph; {PAGES[p][3]}."
            else:
                where = (f"Page {ROMAN[p]}, {how}: RMO infrared "
                         f"photograph with the typed label 'Hierat.Pap.Leiden I 344 {PAGES[p][2]}'; seen on it: {PAGES[p][3]}{red}.")
            seen.append(PAGES[p][0])
            note.append(where)
            if p in COLOUR and COLOUR[p][0] not in seen:
                seen.append(COLOUR[p][0])
                note.append(f"Colour photograph: {COLOUR[p][3]}.")
            elif p in (5, 6, 9, 10) and PAGES[p][0] not in seen[:-1]:
                note.append("This page has no colour photograph in the collection.")
        for p in pages:
            if p not in shown:
                note.append(f"The opening words stood at the foot of page {ROMAN[p]}, where the papyrus is torn away; they are the "
                            f"editor's restoration (square brackets) and are on no photograph.")
        if label == "1,14(?)-2,1":
            note.append("Gardiner numbers the torn foot of page I as line 14(?); the TLA counts it as 1,12.")
        if label == "8,5":
            note.append("Gardiner prints two passages under the heading 8,5; the second, which the scribe left unfinished, is the last line of the English.")
        if label in ("5,6-5,7", "6,14"):
            note.append("Gardiner prints this passage together with its doublet on page IV and translates the two once, on the page cited.")
        sec = {
            "section": label,
            "original_ref": f"Papyrus Leiden I 344 recto {span}; Gardiner 1909, p. {gpage} ({label})",
            "original_text": tr,
            "text": text,
            "scan_pages": scans,
            "scan_note": " ".join(note),
            "edition_text": hi,
        }
        out.append(sec)
    assert used == set(gard), sorted(set(gard) - used)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    sents = tla_sentences()
    assert len(sents) == 522, len(sents)
    hiero = tla_hiero()
    gard = gardiner_records()
    assert len(gard) == 128, len(gard)

    built = {}
    for p, (local, rid, _, _) in PAGES.items():
        built[local] = build_scan(local, ("rmo", rid), args.force)
    for p, (local, src, _, _) in COLOUR.items():
        built[local] = build_scan(local, src, args.force)

    secs = make_sections(sents, hiero, gard)
    ordered, captions = [], {}
    for p in sorted(PAGES):
        f = PAGES[p][0]
        if f not in captions:
            ordered.append(f)
            captions[f] = (f"Leiden I 344 recto, page {ROMAN[p]} (RMO infrared photograph)" if p < 16
                           else "Leiden I 344 recto, pages XVI (right) and XVII (left) (RMO infrared photograph)")
        if p in COLOUR and COLOUR[p][0] not in captions:
            ordered.append(COLOUR[p][0])
            captions[COLOUR[p][0]] = COLOUR[p][2]
    scans = [f"{KEY}/{f}" for f in ordered]
    assert {s for sec in secs for s in sec["scan_pages"]} == set(scans)

    source = ("Papyrus Leiden I 344 recto, Rijksmuseum van Oudheden AMS 27 (museum photographs, CC BY 4.0) + TLA transliteration and "
              "hieroglyphs (ed. R. Enmarch, CC BY-SA 4.0) + English of Alan H. Gardiner (1909, public domain)")
    description = ("The Admonitions of Ipuwer on the 19th Dynasty papyrus Leiden I 344: pages I, II and V-XVII of the recto, passage by "
                   "passage, with the museum's photograph of each page, the TLA transliteration and hieroglyphs, and Gardiner's 1909 English.")
    entry = {
        "id": ENTRY, "slug": ENTRY,
        "title": "The Admonitions of Ipuwer (Papyrus Leiden I 344 recto)",
        "language": "Egyptian (TLA transliteration and hieroglyphs) / English",
        "source": source,
        "description": description,
        "introduction": (
            "<p>The Admonitions of Ipuwer, also called the Dialogue of Ipuwer and the Lord of All, is a Middle Egyptian poem in which a man "
            "named Ipuwer describes a land turned upside down (the poor rich, the rich destitute, the river blood, the tombs emptied) and "
            "reproaches the Lord of All for allowing it. It was composed in the Middle Kingdom, most likely in its later part, and is known "
            "from one manuscript only: the recto of Papyrus Leiden I 344, written in a hieratic book hand of the 19th Dynasty (13th century "
            "BCE), bought for Leiden with the Anastasi collection in 1828 and thought to come from Saqqara. The beginning and the end of the "
            "poem are gone, and the later pages are badly torn.</p>\n\n"
            "<p>The recto has 17 pages of up to 14 lines. The poem is built of short passages that open with the same words, written in red: "
            "'Forsooth' (jw ms) on pages I-VI, 'Behold' (m=tn) on pages VII-IX, then 'Destroyed', 'Destroy the enemies of the noble "
            "Residence', 'Remember' and 'It is however good', with longer speeches on pages XI-XVI. Each section below is one of these "
            "passages, as Alan Gardiner divided them in the first full edition (1909): his heading (papyrus page and line), the Egyptian "
            "of that passage, his English, and the photograph of the page or pages on which it stands.</p>\n\n"
            "<p>The photographs are the Rijksmuseum van Oudheden's infrared plates, one for each page, each with a typed label naming the "
            "page, together with colour photographs of pages I, II, VII, VIII, XI and XII. Infrared shows the black ink sharply but "
            "hardly registers red, so on the plates the red opening words of the passages are only faint traces; the colour photographs "
            "show them, and pages V, VI, IX and X have the infrared plate alone. The scan note of every section says which lines of the "
            "page hold the passage. Pages III and IV are not included, because no photograph of them could be obtained; the collection "
            "therefore runs from 1,1 to 2,14 and from 5,2 to 17,2.</p>\n\n"
            "<p>The Egyptian is the Thesaurus Linguae Aegyptiae text edited by Roland Enmarch: a transliteration with the page and line "
            "number before each line, and a second block with the TLA hieroglyphic transcription in Unicode (a transcription of the "
            "hieratic, not a facsimile). Words for which the TLA has no complete hieroglyphic encoding are shown there in transliteration, "
            "in italics. Words in square brackets are lost and restored by the editor, [...] marks lost text that cannot be restored, "
            "half brackets mark damaged signs, angle brackets signs the scribe left out, and braces signs he wrote in error.</p>\n\n"
            "<p>Gardiner's translation is a century older than the Egyptian text shown beside it. He read and divided a number of damaged "
            "places differently from the present edition, so the two do not always match word for word, and many of his renderings are "
            "now understood differently. His English is given exactly as printed.</p>"
        ),
        "translator_notes": [
            "Gardiner's rows of dots (text lost or left untranslated) are all shown as five dots; his (?) and (??) mark doubt, square "
            "brackets his restorations, round brackets words he adds for sense, and angular brackets words he supplies by emendation.",
            "The English is Gardiner's wording of 1909 throughout, including the misprint 'nobles ladies' in 8,13-8,14 and names and "
            "terms no longer in use.",
            "Section headings are Gardiner's. At the foot of page I his line numbers differ from those of the TLA: his 1,14(?) is TLA 1,12.",
            "Gardiner prints the passages 5,6-5,7 and 6,14 together with their doublets on page IV (4,3-4,4 and 4,4) and translates each "
            "pair once; that translation is used here for the page V and page VI copies.",
            "Not included: Gardiner's passages 3,1 to 4,13-5,2 (pages III and IV and the first two lines of page V, which end the last "
            "passage of page IV), for want of a photograph of pages III and IV; the traces in lines 14,6-14,10, which Gardiner does not "
            "translate; and a single word in 17,3.",
            "A line number at the start of a section that does not begin a new line marks the line on which the section starts.",
        ],
        "translation": secs,
        "verification": {
            "scan_source": ("Rijksmuseum van Oudheden, Leiden: infrared photographs of AMS 27 (Papyrus Leiden I 344), one for each page of the "
                            "recto, with the page named on a typed label, and colour photographs of sheets 1, 4 and 6; the files of the museum's "
                            "collection website (www.rmo.nl/imageproxy/jpg/<id>, ids 148481-148507, 196207 and 247128), taken from the Internet "
                            "Archive Wayback Machine captures of 2024, e.g. " + WAYBACK + "148493. Colour photographs of page VII and page I: "
                            "Wikimedia Commons, " + COMMONS + GAP_FILE + " and " + COMMONS + VISITOR_FILE + " (cropped to page I)"),
            "scan_license": ("CC BY 4.0, Rijksmuseum van Oudheden, Leiden (rights statement of the museum's records for AMS 27 vel 1-8 in "
                             "Europeana: 'Creative Commons By-licensie: bron: Rijksmuseum van Oudheden, Leiden'); page VII colour photograph: "
                             "public domain (Wikimedia Commons, Google Art Project); page I colour photograph: CC BY-SA 4.0 (Yuropoulos, "
                             "Wikimedia Commons, 2019)"),
            "scan_manuscript": ("Leiden, Rijksmuseum van Oudheden, AMS 27 (Papyrus Leiden I 344), recto; hieratic, 19th Dynasty (TLA: "
                                "1292-1187 BCE, probably late in the dynasty); bought in 1828 with the Anastasi collection, probably from Saqqara"),
            "scan_mapping": ("Every photograph carries a typed label with the page number ('Hierat.Pap.Leiden I 344 Recto VII. = Gardiner "
                             "Admonitions.'), which was read on each print. The lines of each page were counted on the photograph and compared "
                             "with the Rijksmuseum's description of the sheet (lines per page, lines with rubrics, damage) and with the TLA "
                             "page,line numbers. On pages I, II and V-IX the lines in which the TLA text has a passage opening are the lines "
                             "the museum lists as having rubrics, except in four damaged or doubtful places (5,2; 6,4; 8,6; 9,11); page X is too "
                             "damaged for that comparison and pages XI-XVII have no rubrics. On pages IX-XIII the lines can still be counted "
                             "from the top along an unbroken edge; pages XIV-XVII are torn right across, and there the line numbers of the "
                             "lower fragments are those of the edition, counted up from the foot. Each section is linked to the page or pages "
                             "that hold its lines. The colour photographs were matched to the plates by their line count, torn outline and "
                             "holes; the red rubrics, which infrared hardly registers, are visible on them."),
            "scan_mapping_urls": [f"https://hdl.handle.net/21.12126/{n}" for n in sorted(set(RMO_RECORDS.values()))]
                                 + ["https://archive.org/details/admonitionsofegy00gard_0"],
            "scan_local_paths": scans,
            "original_text_source": ("Thesaurus Linguae Aegyptiae, edition by Roland Enmarch, TLA database extract January 2018 "
                                     "(urn:nbn:de:kobv:b4-opus4-29190), TEI by S. D. Schweitzer, AED-TEI text " + TLA_ID + ": "
                                     "https://github.com/simondschweitzer/aed-tei/blob/master/files/" + TLA_ID + ".xml"),
            "original_text_license": "CC BY-SA 4.0 (BBAW / SAW Leipzig, Thesaurus Linguae Aegyptiae; AED-TEI)",
            "translation_source": ("Alan H. Gardiner, The Admonitions of an Egyptian Sage from a Hieratic Papyrus in Leiden (Pap. Leiden 344 "
                                   "recto) (Leipzig: J. C. Hinrichs, 1909), pp. 19-95, transcribed from the page images of "
                                   "https://archive.org/details/admonitionsofegy00gard_0"),
            "translation_license": "public domain (published 1909)",
            "translator": "Alan H. Gardiner (1909)",
            "verified_date": TODAY,
        },
    }
    PUB.mkdir(parents=True, exist_ok=True)
    (PUB / f"{ENTRY}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {ENTRY}: {len(secs)} sections, {len(scans)} photographs")

    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX, "label": "Admonitions of Ipuwer (Papyrus Leiden I 344)", "group": "Egypt",
            "date_sort": -1250,
            "author_name": "Papyrus Leiden I 344 recto, Saqqara (19th Dynasty, c. 1250 BCE)",
            "source_url": "https://hdl.handle.net/21.12126/170909",
            "critical_edition": "Thesaurus Linguae Aegyptiae, ed. Roland Enmarch (2018 data, AED-TEI)",
            "translator_name": "Alan H. Gardiner (1909)",
            "original_lang_label": "Egyptian · TLA transliteration",
            "original_lang_code": "egy",
            "edition_label": "Hieroglyphic transcription (TLA, Unicode)",
            "search_terms": "ipuwer ipuur admonitions egyptian sage dialogue lord of all leiden 344 papyrus lament forsooth river is blood gardiner",
            "description": ("The Admonitions of Ipuwer on Papyrus Leiden I 344 (19th Dynasty copy of a Middle Kingdom poem): 15 of the 17 "
                            "pages photographed, TLA transliteration and hieroglyphs, Gardiner's 1909 English."),
        },
        "texts": [{
            "id": ENTRY, "slug": ENTRY, "order": 1, "title": entry["title"], "author_id": "ipuwer",
            "language": "Egyptian", "era": "Ancient Near East", "tradition": "egyptian", "category": "literature",
            "date_approx": "Middle Kingdom composition (c. 1850-1650 BCE); manuscript 19th Dynasty (c. 1250 BCE)",
            "century": -13, "source": source, "description": description,
            "themes": ["ipuwer", "admonitions", "lament", "middle-kingdom", "papyrus-leiden-344", "egypt", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": f"{KEY}/{f}", "caption": captions[f]} for f in ordered]},
        }],
        "authors": [{
            "id": "ipuwer", "name": "Ipuwer (speaker of the poem)", "dates": "Middle Kingdom setting; author unknown", "century": -18,
            "era": "Ancient Near East", "tradition": "egyptian", "language": "Egyptian",
            "bio": "The sage whose speeches to the Lord of All make up the Admonitions; nothing is known of him outside the poem, and its author is unknown.",
        }],
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {COLL.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
