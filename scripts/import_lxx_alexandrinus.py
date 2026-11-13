#!/usr/bin/env python3
"""
import_lxx_alexandrinus.py -- The Greek Old Testament (Septuagint) in Codex
Alexandrinus (British Library Royal MS 1 D. V, 5th c.), chapter by chapter.

Collection key: lxx-alexandrinus (prefix verified-lxx-alexandrinus-).

Chain of evidence for every section
-----------------------------------
1. Page identity and verse range: the British Museum's reduced photographic
   facsimile, "The Codex Alexandrinus (Royal MS. 1 D. V-VIII) in reduced
   photographic facsimile. Old Testament, Part I: Genesis-Ruth" (London,
   1915). Each plate reproduces one page of the manuscript and prints the
   verse range of that page beneath it (e.g. "Gen. xix. 6-27"). Scanned copy:
   Internet Archive item TheCodexAlexandrinusV.1 (public domain mark). Every
   caption used here was read by eye from the scan (contact sheets of the
   caption strips) and is recorded in PAGES below with the leaf number.
2. Page image shown on the site: the full-size autotype facsimile of the
   whole codex published by the British Museum in 1879-1883 (ed. E. Maunde
   Thompson), Internet Archive item codex-alexandrinus (public domain mark;
   high-resolution photographs of the 1881 plates). The full-size item is
   NOT a clean page sequence: it photographs fol. 23v twice (leaves 66 and 67)
   and lacks fol. 23r. Therefore every page used was matched by reading:
   the first lines of column 1 on the full-size plate were read by eye and
   located in the Greek text, which confirms both that the plate is the page
   the 1915 caption describes and exactly where the page begins (verse start
   or mid-verse). The words read are recorded in PAGES ("read"). Where the
   full-size item lacks a page, the 1915 reduced plate itself is used.
   Folio numbers are those written at the head of each recto and visible on
   the plates (36 on the plate of Exod. 4:8-31, 60 on Lev. 2:6-3:16, 90 on
   Num. 16:36-17:9, 146 on Judg. 6:25-7:2, 160 on Ruth 4:11-22); the reduced
   facsimile reproduces one page per leaf in order, so fol. = (reduced leaf - 9)
   // 2, recto on odd leaves. A few leaves carry a second number at the top
   right (e.g. 150 beside 146); the British Library's current foliation may
   follow that second series. Full-size leaf = reduced leaf + 11 for every page
   except fol. 23r (see PAGES).
3. Verse range of each page: from the first verse read on the page to the
   verse in which the next page begins (or the verse before it, when the next
   page begins at a verse start). The 1915 printed caption is kept beside it.
4. Greek: H. B. Swete, The Old Testament in Greek according to the Septuagint
   (Cambridge, vol. I 4th ed. 1909; public domain), digital text of
   github.com/eliranwong/LXX-Swete-1930 (P. Amicarelli; repository GPL-3.0),
   cached in data/sources/lxx-alexandrinus/. Swete prints the text of Codex
   Alexandrinus itself for Gen. 1:1-46:28 (Vaticanus is lost there) and the
   text of Codex Vaticanus from Gen. 46:28 onward, with Alexandrinus' variants
   in his apparatus (not reproduced). Each entry says which.
   Swete's square brackets (Gen. 1:20-2:3) enclose letters lost from the
   damaged first leaf of A. The signs that mark where a manuscript begins or
   breaks off in Swete are dropped, except that the four places where A
   breaks off (Gen. 14:14-17, 15:1-5, 15:16-19, 16:6-9; the torn lower part of
   fol. 8, checked on the plates) are shown as lacunae: the Greek Swete
   supplies there from other manuscripts is not printed.
5. English: L. C. L. Brenton, The Septuagint Version of the Old Testament
   (1844; 1851 edition), public domain, ebible.org eng-Brenton USFM
   (data/sources/ebible-eng-Brenton). Brenton's verse numbers are shown as he
   prints them, except where his chapter or verse division differs from
   Swete's; those places are listed in each entry's numbering note.

Run (from the repo root):
  python3 scripts/import_lxx_alexandrinus.py --check-pages   # verify the page table
  python3 scripts/import_lxx_alexandrinus.py --book genesis  # build one book
  python3 scripts/import_lxx_alexandrinus.py --all

Outputs:
  site/assets/scans/lxx-alexandrinus/lxxa-f<folio>.jpg
  translations/published/verified-lxx-alexandrinus-<book>-<chapter>.json
  data/collections/lxx-alexandrinus.json
"""
from __future__ import annotations

import argparse
import difflib
import math
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
KEY = "lxx-alexandrinus"
PREFIX = f"verified-{KEY}-"
PUB = ROOT / "translations" / "published"
SRC = ROOT / "data" / "sources" / KEY
BRENTON = ROOT / "data" / "sources" / "ebible-eng-Brenton"
SCANS = ROOT / "site" / "assets" / "scans"
SCAN_DIR = SCANS / KEY
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
CACHE = Path(os.environ.get(
    "LXXA_CACHE",
    "/private/tmp/claude-501/-Users-mattimore/6bec278f-c0ba-4e5f-8b63-5cff5e06e3d8/scratchpad/lxx",
))
UA = "TheosisLibraryBot/1.0 (+https://theosislibrary.com)"

IA_FULL = ("codex-alexandrinus", "CodexAlexandrinus")              # 1879-83 full-size autotype
IA_RED = {1: ("TheCodexAlexandrinusV.1", "The Codex Alexandrinus v.1")}  # 1915 reduced facsimile, Part I
SWETE_URL = "https://github.com/eliranwong/LXX-Swete-1930"
BRENTON_URL = "https://ebible.org/details.php?id=eng-Brenton"

# ---------------------------------------------------------------------------
# Books: key -> (Swete code, Brenton file, title, chapters, 1915 caption abbrev.)
# ---------------------------------------------------------------------------
BOOKS = {
    "genesis": ("Gen", "02-GENeng-Brenton.usfm", "Genesis", 50, "Gen."),
    "exodus": ("Exo", "03-EXOeng-Brenton.usfm", "Exodus", 40, "Exod."),
    "leviticus": ("Lev", "04-LEVeng-Brenton.usfm", "Leviticus", 27, "Levit."),
    "numbers": ("Num", "05-NUMeng-Brenton.usfm", "Numbers", 36, "Num."),
    "deuteronomy": ("Deu", "06-DEUeng-Brenton.usfm", "Deuteronomy", 34, "Deut."),
    "joshua": ("Jos", "07-JOSeng-Brenton.usfm", "Joshua", 24, "Jos."),
    "judges": ("Jdg", "08-JDGeng-Brenton.usfm", "Judges", 21, "Judges"),
    "ruth": ("Rut", "09-RUTeng-Brenton.usfm", "Ruth", 4, "Ruth"),
}
CODE2BOOK = {v[0]: k for k, v in BOOKS.items()}
ORDER = list(BOOKS)

# ---------------------------------------------------------------------------
# PAGES -- one row per manuscript page, in codex order.
#   red   = leaf of the 1915 reduced facsimile (Internet Archive item, 0-based)
#   cap   = the verse range printed beneath the 1915 plate, read by eye
#   first = verse in which the page begins (Swete numbering), checked on the plate
#   mid   = True when the page begins inside that verse
#   full  = leaf of the full-size facsimile item showing this page (None: not in that item)
#   read  = the first words of column 1 as read on the plate (nomina sacra as written)
# ---------------------------------------------------------------------------
PAGES = [
    # vol 1 = Part I (Genesis-Ruth), British Library Royal MS 1 D. V
    dict(vol=1, red=11, cap="Gen. i. 1-25", first="Gen 1:1", mid=False, full=22, read="ΕΝ ΑΡΧΗ ΕΠΟΙΗΣΕΝ Ο ΘΣ ΤΟΝ ΟΥΡΑΝΟΝ ΚΑΙ ΤΗΝ ΓΗΝ"),
    dict(vol=1, red=12, cap="Gen. i. 25-ii. 15", first="Gen 1:25", mid=True, full=23, read="ΚΑΙ ΕΙΔΕΝ Ο ΘΣ ΟΤΙ ΚΑΛΑ ΚΑΙ ΕΙΠΕΝ Ο ΘΣ ΠΟΙΗΣΩΜΕΝ ΑΝΘΡΩΠΟΝ"),
    dict(vol=1, red=13, cap="Gen. ii. 15-iii. 13", first="Gen 2:15", mid=True, full=24, read="ΑΥΤΟΝ ΚΑΙ ΦΥΛΑΣΣΕΙΝ ΚΑΙ ΕΝΕΤΕΙΛΑΤΟ ΚΣ Ο ΘΣ ΤΩ ΑΔΑΜ ΛΕΓΩΝ"),
    dict(vol=1, red=14, cap="Gen. iii. 14-iv. 11", first="Gen 3:14", mid=False, full=25, read="ΚΑΙ ΕΙΠΕΝ ΚΣ Ο ΘΣ ΤΩ ΟΦΕΙ ΟΤΙ ΕΠΟΙΗΣΑΣ ΤΟΥΤΟ ΕΠΙΚΑΤΑΡΑΤΟΣ"),
    dict(vol=1, red=15, cap="Gen. iv. 11-v. 9", first="Gen 4:11", mid=True, full=26, read="ΤΗΣ ΓΗΣ Η ΕΧΑΝΕΝ ΤΟ ΣΤΟΜΑ ΑΥΤΗΣ ΔΕΞΑΣΘΑΙ ΤΟ ΑΙΜΑ ΤΟΥ ΑΔΕΛΦΟΥ ΣΟΥ"),
    dict(vol=1, red=16, cap="Gen. v. 10-vi. 4", first="Gen 5:10", mid=False, full=27, read="ΚΑΙ ΕΖΗΣΕΝ ΕΝΩΣ ΜΕΤΑ ΤΟ ΓΕΝΝΗΣΑΙ ΑΥΤΟΝ ΤΟΝ ΚΑΙΝΑΝ"),
    dict(vol=1, red=17, cap="Gen. vi. 4-vii. 5", first="Gen 6:4", mid=True, full=28, read="ΟΙ ΑΠ ΑΙΩΝΟΣ ΟΙ ΑΝΘΡΩΠΟΙ ΟΙ ΟΝΟΜΑΣΤΟΙ ΙΔΩΝ ΔΕ ΚΣ Ο ΘΣ"),
    dict(vol=1, red=18, cap="Gen. vii. 6-viii. 6", first="Gen 7:6", mid=False, full=29, read="ΝΩΕ ΔΕ ΗΝ ΕΤΩΝ ΕΞΑΚΟΣΙΩΝ ΚΑΙ Ο ΚΑΤΑΚΛΥΣΜΟΣ ΕΓΕΝΕΤΟ"),
    dict(vol=1, red=19, cap="Gen. viii. 6-ix. 7", first="Gen 8:6", mid=True, full=30, read="ΤΗΣ ΚΙΒΩΤΟΥ ΗΝ ΕΠΟΙΗΣΕ ΚΑΙ ΑΠΕΣΤΕΙΛΕΝ ΤΟΝ ΚΟΡΑΚΑ"),
    dict(vol=1, red=20, cap="Gen. ix. 7-x. 7", first="Gen 9:7", mid=True, full=31, read="ΚΑΙ ΠΛΗΘΥΝΕΣΘΕ ΕΠΙ ΤΗΣ ΓΗΣ ΚΑΙ ΕΙΠΕΝ Ο ΘΣ ΤΩ ΝΩΕ"),
    dict(vol=1, red=21, cap="Gen. x. 8-xi. 7", first="Gen 10:8", mid=False, full=32, read="ΧΟΥΣ ΔΕ ΕΓΕΝΝΗΣΕΝ ΤΟΝ ΝΕΒΡΩΔ"),
    dict(vol=1, red=22, cap="Gen. xi. 8-32", first="Gen 11:8", mid=False, full=33, read="ΚΑΙ ΔΙΕΣΠΕΙΡΕΝ ΑΥΤΟΥΣ ΚΣ ΕΚΕΙΘΕΝ ΕΠΙ ΠΡΟΣΩΠΟΝ ΠΑΣΗΣ ΤΗΣ ΓΗΣ"),
    dict(vol=1, red=23, cap="Gen. xi. 32-xiii. 3", first="Gen 11:32", mid=True, full=34, read="ΕΝ ΧΑΡΡΑΝ ΔΙΑΚΟΣΙΑ ΠΕΝΤΕ ΕΤΗ ΚΑΙ ΑΠΕΘΑΝΕΝ ΘΑΡΡΑ"),
    dict(vol=1, red=24, cap="Gen. xiii. 4-xiv. 8", first="Gen 13:4", mid=False, full=35, read="ΕΙΣ ΤΟΝ ΤΟΠΟΝ ΤΟΥ ΘΥΣΙΑΣΤΗΡΙΟΥ ΟΥ ΕΠΟΙΗΣΕΝ ΕΚΕΙ"),
    dict(vol=1, red=25, cap="Gen. xiv. 8-xv. 1", first="Gen 14:8", mid=True, full=36, read="ΣΙΛΕΥΣ ΑΔΑΜΑ ΚΑΙ ΒΑΣΙΛΕΥΣ ΣΕΒΩΕΙΜ ΚΑΙ ΒΑΣΙΛΕΥΣ ΒΑΛΑΚ"),
    dict(vol=1, red=26, cap="Gen. xv. 6-xvi. 6", first="Gen 15:6", mid=False, full=37, read="ΚΑΙ ΕΠΙΣΤΕΥΣΕΝ ΑΒΡΑΜ ΤΩ ΘΩ ΚΑΙ ΕΛΟΓΙΣΘΗ ΑΥΤΩ ΕΙΣ ΔΙΚΑΙΟΣΥΝΗΝ"),
    dict(vol=1, red=27, cap="Gen. xvi. 10-xvii. 19", first="Gen 16:10", mid=False, full=38, read="ΚΑΙ ΕΙΠΕΝ ΑΥΤΗ Ο ΑΓΓΕΛΟΣ ΚΥ ΠΛΗΘΥΝΩΝ ΠΛΗΘΥΝΩ ΤΟ ΣΠΕΡΜΑ ΣΟΥ"),
    dict(vol=1, red=28, cap="Gen. xvii. 19-xviii. 16", first="Gen 17:19", mid=True, full=39, read="ΙΔΟΥ ΣΑΡΡΑ Η ΓΥΝΗ ΣΟΥ ΤΕΞΕΤΑΙ ΣΟΙ ΥΙΟΝ ΚΑΙ ΚΑΛΕΣΕΙΣ ΤΟ ΟΝΟΜΑ ΑΥΤΟΥ"),
    dict(vol=1, red=29, cap="Gen. xviii. 16-xix. 6", first="Gen 18:16", mid=True, full=40, read="ΣΟΔΟΜΩΝ ΚΑΙ ΓΟΜΟΡΡΑΣ ΑΒΡΑΑΜ ΔΕ ΣΥΝΕΠΟΡΕΥΕΤΟ ΜΕΤ ΑΥΤΩΝ"),
    dict(vol=1, red=30, cap="Gen. xix. 6-27", first="Gen 19:6", mid=True, full=41, read="ΚΑΙ ΤΗΝ ΘΥΡΑΝ ΠΡΟΣΕΩΞΕΝ ΟΠΙΣΩ ΑΥΤΟΥ ΕΙΠΕΝ ΔΕ ΠΡΟΣ ΑΥΤΟΥΣ ΜΗΔΑΜΩΣ"),
    dict(vol=1, red=31, cap="Gen. xix. 27-xx. 8", first="Gen 19:27", mid=True, full=42, read="ΕΙΣ ΤΟΝ ΤΟΠΟΝ ΟΥ ΕΙΣΤΗΚΕΙ ΕΝΑΝΤΙΟΝ ΚΥ ΚΑΙ ΕΠΕΒΛΕΨΕΝ ΕΠΙ ΠΡΟΣΩΠΟΝ ΣΟΔΟΜΩΝ"),
    dict(vol=1, red=32, cap="Gen. xx. 8-xxi. 14", first="Gen 20:8", mid=True, full=43, read="ΑΥΤΟΥ ΚΑΙ ΕΛΑΛΗΣΕΝ ΠΑΝΤΑ ΤΑ ΡΗΜΑΤΑ ΤΑΥΤΑ ΕΙΣ ΤΑ ΩΤΑ ΑΥΤΩΝ"),
    dict(vol=1, red=33, cap="Gen. xxi. 14-xxii. 3", first="Gen 21:14", mid=True, full=44, read="ΠΑΙΔΙΟΝ ΚΑΙ ΑΠΕΣΤΕΙΛΕΝ ΑΥΤΗΝ ΑΠΕΛΘΟΥΣΑ ΔΕ ΕΠΛΑΝΑΤΟ ΤΗΝ ΕΡΗΜΟΝ"),
    dict(vol=1, red=34, cap="Gen. xxii. 3-xxiii. 4", first="Gen 22:3", mid=True, full=45, read="ΟΝ ΕΙΠΕΝ ΑΥΤΩ Ο ΘΣ ΤΗ ΗΜΕΡΑ ΤΗ ΤΡΙΤΗ ΚΑΙ ΑΝΑΒΛΕΨΑΣ ΑΒΡΑΑΜ"),
    dict(vol=1, red=35, cap="Gen. xxiii. 4-xxiv. 7", first="Gen 23:4", mid=True, full=46, read="ΔΟΤΕ ΟΥΝ ΜΟΙ ΚΤΗΣΙΝ ΤΑΦΟΥ ΜΕΘ ΥΜΩΝ ΚΑΙ ΘΑΨΩ ΤΟΝ ΝΕΚΡΟΝ ΜΟΥ"),
    dict(vol=1, red=36, cap="Gen. xxiv. 7-28", first="Gen 24:7", mid=True, full=47, read="ΟΣ ΕΛΑΛΗΣΕΝ ΜΟΙ ΚΑΙ ΩΜΟΣΕΝ ΜΟΙ ΛΕΓΩΝ ΣΟΙ ΔΩΣΩ ΤΗΝ ΓΗΝ ΤΑΥΤΗΝ"),
    dict(vol=1, red=37, cap="Gen. xxiv. 29-49", first="Gen 24:29", mid=False, full=48, read="ΤΗ ΔΕ ΡΕΒΕΚΚΑ ΑΔΕΛΦΟΣ ΗΝ Ω ΟΝΟΜΑ ΛΑΒΑΝ ΚΑΙ ΕΔΡΑΜΕΝ ΛΑΒΑΝ"),
    dict(vol=1, red=38, cap="Gen. xxiv. 49-xxv. 6", first="Gen 24:49", mid=True, full=49, read="ΕΛΕΟΣ ΚΑΙ ΔΙΚΑΙΟΣΥΝΗΝ ΠΡΟΣ ΤΟΝ ΚΥΡΙΟΝ ΜΟΥ ΑΠΑΓΓΕΙΛΑΤΕ ΜΟΙ"),
    dict(vol=1, red=39, cap="Gen. xxv. 6-30", first="Gen 25:6", mid=True, full=50, read="ΑΠΕΣΤΕΙΛΕΝ ΑΥΤΟΥΣ ΑΠΟ ΙΣΑΑΚ ΤΟΥ ΥΙΟΥ ΑΥΤΟΥ ΕΤΙ ΖΩΝΤΟΣ ΑΥΤΟΥ"),
    dict(vol=1, red=40, cap="Gen. xxv. 31-xxvi. 18", first="Gen 25:31", mid=False, full=51, read="ΕΙΠΕΝ ΔΕ ΙΑΚΩΒ ΤΩ ΗΣΑΥ ΑΠΟΔΟΥ ΜΟΙ ΣΗΜΕΡΟΝ ΤΑ ΠΡΩΤΟΤΟΚΙΑ ΣΟΥ"),
    dict(vol=1, red=41, cap="Gen. xxvi. 18-xxvii. 5", first="Gen 26:18", mid=True, full=52, read="ΜΕΤΑ ΤΟ ΑΠΟΘΑΝΕΙΝ ΑΒΡΑΑΜ ΤΟΝ ΠΑΤΕΡΑ ΑΥΤΟΥ ΚΑΙ ΕΠΩΝΟΜΑΣΕΝ ΑΥΤΟΙΣ ΟΝΟΜΑΤΑ"),
    dict(vol=1, red=42, cap="Gen. xxvii. 6-30", first="Gen 27:6", mid=False, full=53, read="ΡΕΒΕΚΚΑ ΔΕ ΕΙΠΕΝ ΠΡΟΣ ΙΑΚΩΒ ΤΟΝ ΥΙΟΝ ΑΥΤΗΣ ΤΟΝ ΕΛΑΣΣΩ"),
    dict(vol=1, red=43, cap="Gen. xxvii. 30-xxviii. 5", first="Gen 27:30", mid=True, full=54, read="ΚΑΙ ΕΓΕΝΕΤΟ ΩΣ ΕΞΗΛΘΕΝ ΙΑΚΩΒ ΑΠΟ ΠΡΟΣΩΠΟΥ ΙΣΑΑΚ ΤΟΥ ΠΑΤΡΟΣ ΑΥΤΟΥ"),
    dict(vol=1, red=44, cap="Gen. xxviii. 5-xxix. 6", first="Gen 28:5", mid=True, full=55, read="ΚΑΙ ΕΠΟΡΕΥΘΗ ΕΙΣ ΤΗΝ ΜΕΣΟΠΟΤΑΜΙΑΝ ΠΡΟΣ ΛΑΒΑΝ ΤΟΝ ΥΙΟΝ ΒΑΘΟΥΗΛ"),
    dict(vol=1, red=45, cap="Gen. xxix. 6-33", first="Gen 29:6", mid=True, full=56, read="ΟΙ ΔΕ ΕΙΠΑΝ ΥΓΙΑΙΝΕΙ ΕΤΙ ΑΥΤΟΥ ΛΑΛΟΥΝΤΟΣ ΚΑΙ ΙΔΟΥ ΡΑΧΗΛ Η ΘΥΓΑΤΗΡ ΑΥΤΟΥ ΗΡΧΕΤΟ"),
    dict(vol=1, red=46, cap="Gen. xxix. 33-xxx. 24", first="Gen 29:33", mid=True, full=57, read="ΚΑΙ ΕΙΠΕΝ ΟΤΙ ΗΚΟΥΣΕΝ ΚΣ ΟΤΙ ΜΙΣΟΥΜΑΙ ΚΑΙ ΠΡΟΣΕΔΩΚΕΝ ΜΟΙ"),
    dict(vol=1, red=47, cap="Gen. xxx. 25-xxxi. 5", first="Gen 30:25", mid=False, full=58, read="ΕΓΕΝΕΤΟ ΔΕ ΩΣ ΕΤΕΚΕΝ ΡΑΧΗΛ ΤΟΝ ΙΩΣΗΦ ΕΙΠΕΝ ΙΑΚΩΒ ΤΩ ΛΑΒΑΝ"),
    dict(vol=1, red=48, cap="Gen. xxxi. 5-30", first="Gen 31:5", mid=True, full=59, read="ΗΜΕΡΑΝ Ο ΔΕ ΘΣ ΤΟΥ ΠΡΣ ΜΟΥ ΗΝ ΜΕΤ ΕΜΟΥ"),
    dict(vol=1, red=49, cap="Gen. xxxi. 30-48", first="Gen 31:30", mid=True, full=60, read="ΤΟΥ ΠΡΣ ΣΟΥ ΑΠΕΛΘΕΙΝ ΚΑΙ ΙΝΑ ΤΙ ΕΚΛΕΨΑΣ ΤΟΥΣ ΘΕΟΥΣ ΜΟΥ"),
    dict(vol=1, red=50, cap="Gen. xxxi. 48-xxxii. 18", first="Gen 31:48", mid=True, full=61, read="ΔΙΑ ΤΟΥΤΟ ΕΚΛΗΘΗ ΤΟ ΟΝΟΜΑ ΑΥΤΟΥ ΒΟΥΝΟΣ ΜΑΡΤΥΡΕΙ ΚΑΙ Η ΟΡΑΣΙΣ ΗΝ ΕΙΠΕΝ"),
    dict(vol=1, red=51, cap="Gen. xxxii. 18-xxxiii. 10", first="Gen 32:18", mid=True, full=62, read="ΑΠΕΣΤΑΛΚΕΝ ΤΩ ΚΩ ΜΟΥ ΗΣΑΥ ΚΑΙ ΙΔΟΥ ΑΥΤΟΣ ΟΠΙΣΩ ΗΜΩΝ ΚΑΙ ΕΝΕΤΕΙΛΑΤΟ ΤΩ ΠΡΩΤΩ"),
    dict(vol=1, red=52, cap="Gen. xxxiii. 10-xxxiv. 13", first="Gen 33:10", mid=True, full=63, read="ΕΝΑΝΤΙΟΝ ΣΟΥ ΔΕΞΑΙ ΤΑ ΔΩΡΑ ΔΙΑ ΤΩΝ ΕΜΩΝ ΧΕΙΡΩΝ ΕΝΕΚΕΝ ΤΟΥΤΟΥ"),
    dict(vol=1, red=53, cap="Gen. xxxiv. 13-xxxv. 1", first="Gen 34:13", mid=True, full=64, read="ΜΕΤΑ ΔΟΛΟΥ ΚΑΙ ΕΛΑΛΗΣΑΝ ΑΥΤΟΙΣ ΟΤΙ ΕΜΙΑΝΑΝ ΔΕΙΝΑΝ ΤΗΝ ΑΔΕΛΦΗΝ"),
    dict(vol=1, red=54, cap="Gen. xxxv. 1-26", first="Gen 35:1", mid=True, full=65, read="ΑΠΟ ΠΡΟΣΩΠΟΥ ΗΣΑΥ ΤΟΥ ΑΔΕΛΦΟΥ ΣΟΥ ΕΙΠΕΝ ΔΕ ΙΑΚΩΒ ΤΩ ΟΙΚΩ ΑΥΤΟΥ"),
    dict(vol=1, red=55, cap="Gen. xxxv. 26-xxxvi. 24", first="Gen 35:26", mid=True, full=None, read="ΠΟΤΑΜΙΑ ΤΗΣ ΣΥΡΙΑΣ ΗΛΘΕΝ ΔΕ ΙΑΚΩΒ ΠΡΟΣ ΙΣΑΑΚ ΤΟΝ ΠΑΤΕΡΑ ΑΥΤΟΥ ΕΙΣ ΜΑΜΒΡΗ",
         note="fol. 23r is missing from the full-size facsimile item (it photographs fol. 23v twice, leaves 66 and 67); the 1915 reduced plate is shown"),
    dict(vol=1, red=56, cap="Gen. xxxvi. 25-xxxvii. 8", first="Gen 36:25", mid=False, full=66, read="ΟΥΤΟΙ ΔΕ ΥΙΟΙ ΑΝΑ ΔΗΣΩΝ ΚΑΙ ΟΛΙΒΕΜΑ ΘΥΓΑΤΗΡ ΑΝΑ"),
    dict(vol=1, red=57, cap="Gen. xxxvii. 8-29", first="Gen 37:8", mid=True, full=68, read="ΕΝΥΠΝΙΩΝ ΑΥΤΟΥ ΚΑΙ ΕΝΕΚΕΝ ΤΩΝ ΡΗΜΑΤΩΝ ΑΥΤΟΥ ΕΙΔΕΝ ΔΕ ΕΝΥΠΝΙΟΝ ΕΤΕΡΟΝ"),
    dict(vol=1, red=58, cap="Gen. xxxvii. 29-xxxviii. 16", first="Gen 37:30", mid=False, full=69, read="ΚΑΙ ΑΝΕΣΤΡΕΨΕΝ ΠΡΟΣ ΤΟΥΣ ΑΔΕΛΦΟΥΣ ΑΥΤΟΥ ΚΑΙ ΕΙΠΕΝ ΤΟ ΠΑΙΔΑΡΙΟΝ ΟΥΚ ΕΣΤΙΝ",
         note="the caption begins at xxxvii. 29, but verse 29 ends on the preceding page (its last line reads ΚΑΙ ΔΙΕΡΡΗΞΕΝ ΤΑ ΙΜΑΤΙΑ ΑΥΤΟΥ) and this page begins at verse 30"),
    dict(vol=1, red=59, cap="Gen. xxxviii. 16-xxxix. 6", first="Gen 38:16", mid=True, full=70, read="ΚΑΙ ΕΙΠΕΝ ΑΥΤΗ ΕΑΣΟΝ ΜΕ ΕΙΣΕΛΘΕΙΝ ΠΡΟΣ ΣΕ ΟΥ ΓΑΡ ΕΓΝΩ ΟΤΙ Η ΝΥΜΦΗ ΑΥΤΟΥ ΕΣΤΙΝ"),
    dict(vol=1, red=60, cap="Gen. xxxix. 6-xl. 5", first="Gen 39:6", mid=True, full=71, read="ΚΑΙ ΗΝ ΙΩΣΗΦ ΚΑΛΟΣ ΤΩ ΕΙΔΕΙ ΚΑΙ ΩΡΑΙΟΣ ΤΗ ΟΨΕΙ ΣΦΟΔΡΑ"),
    dict(vol=1, red=61, cap="Gen. xl. 5-xli. 5", first="Gen 40:5", mid=True, full=72, read="ΕΚΑΤΕΡΟΣ ΕΝΥΠΝΙΟΝ ΕΝ ΜΙΑ ΝΥΚΤΙ ΟΡΑΣΙΣ ΤΟΥ ΕΝΥΠΝΙΟΥ ΑΥΤΟΥ"),
    dict(vol=1, red=62, cap="(caption not legible in the scan; range bounded by the captions of leaves 61 and 63)", first="Gen 41:5", mid=True, full=73, read="ΤΟ ΔΕΥΤΕΡΟΝ ΚΑΙ ΙΔΟΥ ΕΠΤΑ ΣΤΑΧΥΕΣ ΑΝΕΒΑΙΝΟΝ ΕΝ ΠΥΘΜΕΝΙ ΕΝΙ ΕΚΛΕΚΤΟΙ ΚΑΙ ΚΑΛΟΙ"),
    dict(vol=1, red=63, cap="Gen. xli. 29-52", first="Gen 41:29", mid=True, full=74, read="ΠΟΛΛΗ ΕΝ ΠΑΣΗ ΓΗ ΑΙΓΥΠΤΩ ΗΞΕΙ ΔΕ ΕΠΤΑ ΕΤΗ ΛΙΜΟΥ ΜΕΤΑ ΤΑΥΤΑ"),
    dict(vol=1, red=64, cap="Gen. xli. 53-xlii. 21", first="Gen 41:53", mid=False, full=75, read="ΠΑΡΗΛΘΟΝ ΔΕ ΤΑ ΕΠΤΑ ΕΤΗ ΤΗΣ ΕΥΘΗΝΙΑΣ Α ΕΓΕΝΕΤΟ ΕΝ ΓΗ ΑΙΓΥΠΤΩ"),
    dict(vol=1, red=65, cap="Gen. xlii. 21-xliii. 3", first="Gen 42:21", mid=True, full=76, read="ΟΤΙ ΥΠΕΡΕΙΔΟΜΕΝ ΤΗΝ ΘΛΙΨΙΝ ΤΗΣ ΨΥΧΗΣ ΑΥΤΟΥ ΟΤΕ ΚΑΤΕΔΕΕΤΟ ΗΜΩΝ"),
    dict(vol=1, red=66, cap="Gen. xliii. 3-22", first="Gen 43:3", mid=True, full=77, read="ΕΑΝ ΜΗ Ο ΑΔΕΛΦΟΣ ΥΜΩΝ Ο ΝΕΩΤΕΡΟΣ ΚΑΤΑΒΗ ΠΡΟΣ ΜΕ"),
    dict(vol=1, red=67, cap="Gen. xliii. 22-xliv. 7", first="Gen 43:22", mid=True, full=78, read="ΟΥΚ ΟΙΔΑΜΕΝ ΤΙΣ ΕΝΕΒΑΛΕΝ ΤΟ ΑΡΓΥΡΙΟΝ ΕΙΣ ΤΟΥΣ ΜΑΡΣΙΠΠΟΥΣ ΗΜΩΝ"),
    dict(vol=1, red=68, cap="Gen. xliv. 8-30", first="Gen 44:8", mid=False, full=79, read="ΕΙ ΤΟ ΜΕΝ ΑΡΓΥΡΙΟΝ Ο ΕΥΡΑΜΕΝ ΕΝ ΤΟΙΣ ΜΑΡΣΙΠΠΟΙΣ ΗΜΩΝ ΑΠΕΣΤΡΕΨΑΜΕΝ ΠΡΟΣ ΣΕ"),
    dict(vol=1, red=69, cap="Gen. xliv. 31-xlv. 18", first="Gen 44:31", mid=False, full=80, read="ΚΑΙ ΕΣΤΑΙ ΕΝ ΤΩ ΙΔΕΙΝ ΑΥΤΟΝ ΜΗ ΟΝ ΤΟ ΠΑΙΔΑΡΙΟΝ ΜΕΘ ΗΜΩΝ ΤΕΛΕΥΤΗΣΕΙ"),
    dict(vol=1, red=70, cap="Gen. xlv. 18-xlvi. 14", first="Gen 45:18", mid=True, full=81, read="ΚΑΙ ΔΩΣΩ ΥΜΙΝ ΠΑΝΤΩΝ ΤΩΝ ΑΓΑΘΩΝ ΑΙΓΥΠΤΟΥ ΚΑΙ ΦΑΓΕΣΘΑΙ ΤΟΝ ΜΥΕΛΟΝ ΤΗΣ ΓΗΣ"),
    dict(vol=1, red=71, cap="Gen. xlvi. 14-xlvii. 4", first="Gen 46:14", mid=True, full=82, read="ΚΑΙ ΑΛΟΗΛ ΟΥΤΟΙ ΥΙΟΙ ΛΕΙΑΣ ΟΥΣ ΕΤΕΚΕΝ ΤΩ ΙΑΚΩΒ ΕΝ ΜΕΣΟΠΟΤΑΜΙΑ ΤΗΣ ΣΥΡΙΑΣ"),
    dict(vol=1, red=72, cap="Gen. xlvii. 4-21", first="Gen 47:4", mid=True, full=83, read="ΕΝΙΣΧΥΣΕΝ ΓΑΡ Ο ΛΙΜΟΣ ΕΝ ΓΗ ΧΑΝΑΑΝ ΝΥΝ ΟΥΝ ΚΑΤΟΙΚΗΣΩΜΕΝ ΟΙ ΠΑΙΔΕΣ ΣΟΥ ΕΝ ΓΗ ΓΕΣΕΜ"),
    dict(vol=1, red=73, cap="Gen. xlvii. 21-xlviii. 12", first="Gen 47:21", mid=True, full=84, read="ΑΙΓΥΠΤΟΥ ΕΩΣ ΤΩΝ ΑΚΡΩΝ"),
    dict(vol=1, red=74, cap="Gen. xlviii. 12-xlix. 11", first="Gen 48:12", mid=True, full=85, read="ΑΥΤΩ ΕΠΙ ΠΡΟΣΩΠΟΝ ΕΠΙ ΤΗΣ ΓΗΣ"),
    dict(vol=1, red=75, cap="Gen. xlix. 11-l. 4", first="Gen 49:11", mid=True, full=86, read="ΠΛΥΝΕΙ ΕΝ ΟΙΝΩ ΤΗΝ ΣΤΟΛΗΝ ΑΥΤΟΥ ΚΑΙ ΕΝ ΑΙΜΑΤΙ ΣΤΑΦΥΛΗΣ ΤΗΝ ΠΕΡΙΒΟΛΗΝ ΑΥΤΟΥ"),
    dict(vol=1, red=76, cap="Gen. l. 4-24", first="Gen 50:4", mid=True, full=87, read="ΠΡΟΣ ΤΟΥΣ ΔΥΝΑΣΤΑΣ ΦΑΡΑΩ ΛΕΓΩΝ ΕΙ ΕΥΡΟΝ ΧΑΡΙΝ ΕΝΑΝΤΙΟΝ ΥΜΩΝ"),
    dict(vol=1, red=77, cap="Gen. l. 25-Exod. i. 15", first="Gen 50:25", mid=False, full=88, read="ΚΑΙ ΩΡΚΙΣΕΝ ΙΩΣΗΦ ΤΟΥΣ ΥΙΟΥΣ ΙΣΡΑΗΛ ΛΕΓΩΝ"),
    dict(vol=1, red=78, cap="Exod. i. 15-ii. 14", first="Exo 1:15", mid=True, full=89, read="ΤΑΙΣ ΜΑΙΑΙΣ ΤΩΝ ΕΒΡΑΙΩΝ ΤΗ ΜΙΑ ΑΥΤΩΝ Η ΟΝΟΜΑ ΣΕΠΦΩΡΑ"),
    dict(vol=1, red=79, cap="Exod. ii. 14-iii. 10", first="Exo 2:14", mid=True, full=90, read="ΕΙ ΟΥΤΩΣ ΕΜΦΑΝΕΣ ΓΕΓΟΝΕΝ ΤΟ ΡΗΜΑ ΤΟΥΤΟ ΗΚΟΥΣΕΝ ΔΕ ΦΑΡΑΩ"),
    dict(vol=1, red=80, cap="Exod. iii. 11-iv. 8", first="Exo 3:12", mid=False, full=91, read="ΕΙΠΕΝ ΔΕ ΟΤΙ ΕΣΟΜΑΙ ΜΕΤΑ ΣΟΥ ΚΑΙ ΤΟΥΤΟ ΣΟΙ ΤΟ ΣΗΜΕΙΟΝ", nocheck=True,
         note="the caption begins at iii. 11, but in Swete's numbering 3:11 ends the preceding page (its last lines read ΚΑΙ ΕΙΠΕΝ ΜΩΥΣΗΣ ΠΡΟΣ ΤΟΝ ΘΝ ΤΙΣ ΕΙΜΙ ΕΓΩ) and this page begins at 3:12, which Codex Alexandrinus opens with ΕΙΠΕΝ ΔΕ ΟΤΙ ΕΣΟΜΑΙ, without Swete's ὁ θεὸς Μωυσεῖ λέγων"),
    dict(vol=1, red=81, cap="Exod. iv. 8-31", first="Exo 4:9", mid=True, full=92, read="ΤΗΣ ΦΩΝΗΣ ΣΟΥ ΛΗΜΨΗ ΑΠΟ ΤΟΥ ΥΔΑΤΟΣ ΤΟΥ ΠΟΤΑΜΟΥ",
         note="the caption begins at iv. 8, but the first line of the page is inside 4:9 in Swete's numbering"),
    dict(vol=1, red=82, cap="Exod. v. 1-21", first="Exo 5:1", mid=False, full=93, read="ΚΑΙ ΜΕΤΑ ΤΑΥΤΑ ΕΙΣΗΛΘΕΝ ΜΩΥΣΗΣ ΚΑΙ ΑΑΡΩΝ ΠΡΟΣ ΦΑΡΑΩ"),
    dict(vol=1, red=83, cap="Exod. v. 22-vi. 25", first="Exo 5:22", mid=False, full=94, read="ΕΠΕΣΤΡΕΨΕΝ ΔΕ ΜΩΥΣΗΣ ΠΡΟΣ ΚΝ ΚΑΙ ΕΙΠΕΝ ΚΕ ΔΙΑ ΤΙ ΕΚΑΚΩΣΑΣ ΤΟΝ ΛΑΟΝ ΤΟΥΤΟΝ"),
    dict(vol=1, red=84, cap="Exod. vi. 25-vii. 18", first="Exo 6:25", mid=True, full=95, read="ΑΥΤΩ ΤΟΝ ΦΙΝΕΕΣ ΑΥΤΑΙ ΑΙ ΑΡΧΑΙ ΠΑΤΡΙΑΣ ΛΕΥΙΤΩΝ ΚΑΤΑ ΓΕΝΕΣΕΙΣ ΑΥΤΩΝ"),
    dict(vol=1, red=85, cap="Exod. vii. 18-viii. 11", first="Exo 7:18", mid=True, full=96, read="ΚΑΙ ΟΥ ΔΥΝΗΣΟΝΤΑΙ ΟΙ ΑΙΓΥΠΤΙΟΙ ΠΙΕΙΝ ΥΔΩΡ ΑΠΟ ΤΟΥ ΠΟΤΑΜΟΥ ΕΙΠΕΝ ΔΕ ΚΣ ΠΡΟΣ ΜΩΥΣΗΝ"),
    dict(vol=1, red=86, cap="Exod. viii. 12-31", first="Exo 8:12", mid=False, full=97, read="ΕΞΗΛΘΕΝ ΔΕ ΜΩΥΣΗΣ ΚΑΙ ΑΑΡΩΝ ΑΠΟ ΦΑΡΑΩ ΚΑΙ ΕΒΟΗΣΕΝ ΜΩΥΣΗΣ ΠΡΟΣ ΚΝ"),
    dict(vol=1, red=87, cap="Exod. viii. 31-ix. 22", first="Exo 8:31", mid=True, full=98, read="ΜΩΥΣΗΣ ΚΑΙ ΠΕΡΙΕΙΛΕΝ ΤΗΝ ΚΥΝΟΜΥΙΑΝ ΑΠΟ ΦΑΡΑΩ ΚΑΙ ΑΠΟ ΤΩΝ ΘΕΡΑΠΟΝΤΩΝ ΑΥΤΟΥ"),
    dict(vol=1, red=88, cap="Exod. ix. 22-x. 8", first="Exo 9:22", mid=True, full=99, read="ΕΠΙ ΤΕ ΤΟΥΣ ΑΝΟΥΣ ΚΑΙ ΤΑ ΚΤΗΝΗ ΚΑΙ ΕΠΙ ΠΑΣΑΝ ΒΟΤΑΝΗΝ ΤΗΝ ΕΠΙ ΤΗΣ ΓΗΣ"),
    dict(vol=1, red=89, cap="Exod. x. 8-28", first="Exo 10:8", mid=True, full=100, read="ΚΑΙ ΑΑΡΩΝ ΠΡΟΣ ΦΑΡΑΩ ΚΑΙ ΕΙΠΕΝ ΑΥΤΟΙΣ ΦΑΡΑΩ ΠΟΡΕΥΕΣΘΕ ΚΑΙ ΛΑΤΡΕΥΣΑΤΕ"),
    dict(vol=1, red=90, cap="Exod. x. 28-xii. 11", first="Exo 10:28", mid=True, full=101, read="ΙΔΕΙΝ ΜΟΥ ΤΟ ΠΡΟΣΩΠΟΝ Η ΔΑΝ ΗΜΕΡΑ ΟΦΘΗΣ ΜΟΙ ΑΠΟΘΑΝΗ"),
    dict(vol=1, red=91, cap="Exod. xii. 11-29", first="Exo 12:11", mid=True, full=102, read="ΕΖΩΣΜΕΝΑΙ ΚΑΙ ΤΑ ΥΠΟΔΗΜΑΤΑ ΥΜΩΝ ΕΝ ΤΟΙΣ ΠΟΣΙΝ ΥΜΩΝ ΚΑΙ ΑΙ ΒΑΚΤΗΡΙΑΙ"),
    dict(vol=1, red=92, cap="Exod. xii. 29-xiii. 5", first="Exo 12:29", mid=True, full=103, read="ΚΑΙ ΠΡΩΤΟΤΟΚΟΥ ΚΤΗΝΟΥΣ ΚΑΙ ΑΝΕΣΤΗ ΦΑΡΑΩ ΝΥΚΤΟΣ ΚΑΙ ΠΑΝΤΕΣ ΟΙ ΘΕΡΑΠΟΝΤΕΣ"),
    dict(vol=1, red=93, cap="Exod. xiii. 5-xiv. 5", first="Exo 13:5", mid=True, full=104, read="ΚΑΙ ΑΜΟΡΡΑΙΩΝ ΚΑΙ ΕΥΑΙΩΝ ΚΑΙ ΙΕΒΟΥΣΑΙΩΝ ΚΑΙ ΓΕΡΓΕΣΑΙΩΝ ΚΑΙ ΦΕΡΕΖΑΙΩΝ"),
    dict(vol=1, red=94, cap="Exod. xiv. 5-24", first="Exo 14:5", mid=True, full=105, read="ΤΙ ΤΟΥΤΟ ΕΠΟΙΗΣΑΜΕΝ ΤΟΥ ΕΞΑΠΟΣΤΕΙΛΑΙ ΤΟΥΣ ΥΙΟΥΣ ΙΣΡΑΗΛ ΤΟΥ ΜΗ ΔΟΥΛΕΥΕΙΝ ΗΜΙΝ"),
    dict(vol=1, red=95, cap="Exod. xiv. 24-xv. 17", first="Exo 14:24", mid=True, full=106, read="ΚΑΙ ΣΥΝΕΤΑΡΑΞΕΝ ΤΗΝ ΠΑΡΕΜΒΟΛΗΝ ΤΩΝ ΑΙΓΥΠΤΙΩΝ ΚΑΙ ΣΥΝΕΔΗΣΕΝ"),
    dict(vol=1, red=96, cap="Exod. xv. 17-xvi. 8", first="Exo 15:17", mid=True, full=107, read="ΕΙΣ ΟΡΟΣ ΚΛΗΡΟΝΟΜΙΑΣ ΣΟΥ ΕΙΣ ΕΤΟΙΜΟΝ ΚΑΤΟΙΚΗΤΗΡΙΟΝ ΣΟΥ Ο ΚΑΤΗΡΤΙΣΩ ΚΕ"),
    dict(vol=1, red=97, cap="Exod. xvi. 8-32", first="Exo 16:8", mid=True, full=108, read="ΥΜΩΝ ΕΣΤΙΝ ΑΛΛ Η ΚΑΤΑ ΤΟΥ ΘΥ ΕΙΠΕΝ ΔΕ ΜΩΥΣΗΣ ΠΡΟΣ ΑΑΡΩΝ"),
    dict(vol=1, red=98, cap="Exod. xvi. 32-xviii. 1", first="Exo 16:32", mid=True, full=109, read="ΟΝ ΕΦΑΓΕΤΕ ΥΜΕΙΣ ΕΝ ΤΗ ΕΡΗΜΩ ΩΣ ΕΞΗΓΑΓΕΝ ΥΜΑΣ ΚΣ ΕΚ ΓΗΣ ΑΙΓΥΠΤΟΥ"),
    dict(vol=1, red=99, cap="Exod. xviii. 2-25", first="Exo 18:2", mid=False, full=110, read="ΕΛΑΒΕΝ ΔΕ ΙΟΘΟΡ Ο ΓΑΜΒΡΟΣ ΜΩΥΣΗ ΣΕΠΦΩΡΑΝ ΤΗΝ ΓΥΝΑΙΚΑ"),
    dict(vol=1, red=100, cap="Exod. xviii. 25-xix. 19", first="Exo 18:25", mid=True, full=111, read="ΑΝΔΡΑΣ ΔΥΝΑΤΟΥΣ ΑΠΟ ΠΑΝΤΟΣ ΙΣΡΑΗΛ ΚΑΙ ΕΠΟΙΗΣΕΝ ΑΥΤΟΥΣ ΕΠ ΑΥΤΩΝ ΧΙΛΙΑΡΧΟΥΣ"),
    dict(vol=1, red=101, cap="Exod. xix. 19-xx. 20", first="Exo 19:19", mid=True, full=112, read="ΣΑΛΠΙΓΓΟΣ ΠΡΟΒΑΙΝΟΥΣΑΙ ΙΣΧΥΡΟΤΕΡΑΙ ΣΦΟΔΡΑ ΜΩΥΣΗΣ ΕΛΑΛΗΣΕΝ Ο ΔΕ ΘΣ ΑΠΕΚΡΙΝΑΤΟ"),
    dict(vol=1, red=102, cap="Exod. xx. 20-xxi. 20", first="Exo 20:20", mid=True, full=113, read="ΙΝΑ ΜΗ ΑΜΑΡΤΑΝΗΤΕ ΙΣΤΗΚΕΙ ΔΕ Ο ΛΑΟΣ ΜΑΚΡΟΘΕΝ ΜΩΥΣΗΣ ΔΕ ΕΙΣΗΛΘΕΝ ΕΙΣ ΤΟΝ ΓΝΟΦΟΝ"),
    dict(vol=1, red=103, cap="Exod. xxi. 20-xxii. 6", first="Exo 21:20", mid=True, full=114, read="ΔΙΚΗ ΕΚΔΙΚΗΘΗΤΩ ΕΑΝ ΔΕ ΔΙΑΒΙΩΣΗ ΗΜΕΡΑΝ ΜΙΑΝ Η ΔΥΟ ΟΥΚ ΕΚΔΙΚΗΘΗΣΕΤΑΙ"),
    dict(vol=1, red=104, cap="Exod. xxii. 6-xxiii. 2", first="Exo 22:6", mid=True, full=115, read="Ο ΤΟ ΠΥΡ ΕΚΚΑΥΣΑΣ ΕΑΝ ΔΕ ΤΙΣ ΔΩ ΤΩ ΠΛΗΣΙΟΝ ΑΡΓΥΡΙΟΝ"),
    dict(vol=1, red=105, cap="Exod. xxiii. 2-23", first="Exo 23:2", mid=True, full=116, read="ΟΥ ΠΡΟΣΤΕΘΗΣΗ ΜΕΤΑ ΠΛΗΘΟΥΣ ΕΚΚΛΙΝΑΙ ΜΕΤΑ ΠΛΕΙΟΝΩΝ ΩΣΤΕ ΕΚΚΛΕΙΣΑΙ ΚΡΙΣΙΝ"),
    dict(vol=1, red=106, cap="Exod. xxiii. 23-xxiv. 11", first="Exo 23:23", mid=True, full=117, read="ΚΑΙ ΦΕΡΕΖΑΙΟΝ ΚΑΙ ΧΑΝΑΝΑΙΟΝ ΚΑΙ ΓΕΡΓΕΣΑΙΟΝ ΚΑΙ ΕΥΑΙΟΝ ΚΑΙ ΙΕΒΟΥΣΑΙΟΝ"),
    dict(vol=1, red=107, cap="Exod. xxiv. 12-xxv. 21", first="Exo 24:12", mid=False, full=118, read="ΚΑΙ ΕΙΠΕΝ ΚΣ ΠΡΟΣ ΜΩΥΣΗΝ ΑΝΑΒΗΘΙ ΠΡΟΣ ΜΕ ΕΙΣ ΤΟ ΟΡΟΣ"),
    dict(vol=1, red=108, cap="Exod. xxv. 22-xxvi. 7", first="Exo 25:22", mid=False, full=119, read="ΚΑΙ ΠΟΙΗΣΕΙΣ ΤΡΑΠΕΖΑΝ ΧΡΥΣΙΟΥ ΚΑΘΑΡΟΥ ΔΥΟ ΠΗΧΕΩΝ ΤΟ ΜΗΚΟΣ"),
    dict(vol=1, red=109, cap="Exod. xxvi. 7-33", first="Exo 26:7", mid=True, full=120, read="ΕΝΔΕΚΑ ΔΕΡΡΕΙΣ ΠΟΙΗΣΕΙΣ ΑΥΤΑΣ ΤΟ ΜΗΚΟΣ ΤΗΣ ΔΕΡΡΕΩΣ ΤΗΣ ΜΙΑΣ"),
    dict(vol=1, red=110, cap="Exod. xxvi. 33-xxvii. 19", first="Exo 26:33", mid=True, full=121, read="ΚΑΙ ΕΙΣΟΙΣΕΙΣ ΕΚΕΙ ΕΣΩΤΕΡΟΝ ΤΟΥ ΚΑΤΑΠΕΤΑΣΜΑΤΟΣ ΤΗΝ ΚΙΒΩΤΟΝ ΤΟΥ ΜΑΡΤΥΡΙΟΥ"),
    dict(vol=1, red=111, cap="Exod. xxvii. 19-xxviii. 22", first="Exo 27:19", mid=True, full=122, read="ΚΑΙ ΠΑΝΤΑ ΤΑ ΕΡΓΑΛΕΙΑ ΚΑΙ ΟΙ ΠΑΣΣΑΛΟΙ ΤΗΣ ΑΥΛΗΣ ΧΑΛΚΟΙ ΚΑΙ ΣΥ ΣΥΝΤΑΞΟΝ"),
    dict(vol=1, red=112, cap="Exod. xxviii. 22-xxix. 6", first="Exo 28:22", mid=True, full=123, read="ΕΚ ΧΡΥΣΙΟΥ ΚΑΘΑΡΟΥ ΚΑΙ ΛΗΜΨΕΤΑΙ ΑΑΡΩΝ ΤΑ ΟΝΟΜΑΤΑ ΤΩΝ ΥΙΩΝ ΙΣΡΑΗΛ"),
    dict(vol=1, red=113, cap="Exod. xxix. 6-27", first="Exo 29:6", mid=True, full=124, read="ΚΕΦΑΛΗΝ ΑΥΤΟΥ ΚΑΙ ΕΠΙΘΗΣΕΙΣ ΤΟ ΠΕΤΑΛΟΝ ΤΟ ΑΓΙΑΣΜΑ ΕΠΙ ΤΗΝ ΜΙΤΡΑΝ"),
    dict(vol=1, red=114, cap="Exod. xxix. 28-xxx. 5", first="Exo 29:28", mid=False, full=125, read="ΚΑΙ ΕΣΤΑΙ ΑΑΡΩΝ ΚΑΙ ΤΟΙΣ ΥΙΟΙΣ ΑΥΤΟΥ ΝΟΜΙΜΟΝ ΑΙΩΝΙΟΝ"),
    dict(vol=1, red=115, cap="Exod. xxx. 6-32", first="Exo 30:6", mid=False, full=126, read="ΚΑΙ ΘΗΣΕΙΣ ΑΥΤΟ ΑΠΕΝΑΝΤΙ ΤΟΥ ΚΑΤΑΠΕΤΑΣΜΑΤΟΣ ΤΟΥ ΟΝΤΟΣ"),
    dict(vol=1, red=116, cap="Exod. xxx. 32-xxxii. 1", first="Exo 30:32", mid=True, full=127, read="ΚΑΙ ΚΑΤΑ ΤΗΝ ΣΥΝΘΕΣΙΝ ΤΑΥΤΗΝ ΟΥ ΠΟΙΗΘΗΣΕΤΑΙ ΥΜΙΝ ΕΑΥΤΟΙΣ"),
    dict(vol=1, red=117, cap="Exod. xxxii. 2-24", first="Exo 32:2", mid=False, full=128, read="ΚΑΙ ΛΕΓΕΙ ΑΥΤΟΙΣ ΑΑΡΩΝ ΠΕΡΙΕΛΕΣΘΑΙ ΤΑ ΕΝΩΤΙΑ ΤΑ ΧΡΥΣΑ"),
    dict(vol=1, red=118, cap="Exod. xxxii. 24-xxxiii. 9", first="Exo 32:24", mid=True, full=129, read="ΜΟΣΧΟΣ ΟΥΤΟΣ ΚΑΙ ΙΔΩΝ ΜΩΥΣΗΣ ΤΟΝ ΛΑΟΝ ΟΤΙ ΔΙΕΣΚΕΔΑΣΤΑΙ"),
    dict(vol=1, red=119, cap="Exod. xxxiii. 10-xxxiv. 10", first="Exo 33:10", mid=False, full=130, read="ΚΑΙ ΕΩΡΑ ΠΑΣ Ο ΛΑΟΣ ΤΟΝ ΣΤΥΛΟΝ ΤΗΣ ΝΕΦΕΛΗΣ ΕΣΤΩΤΑ ΕΠΙ ΤΗΣ ΘΥΡΑΣ"),
    dict(vol=1, red=120, cap="Exod. xxxiv. 10-31", first="Exo 34:10", mid=True, full=131, read="ΠΟΙΗΣΩ ΕΝΔΟΞΑ Α ΟΥ ΓΕΓΟΝΕΝ ΕΝ ΠΑΣΗ ΤΗ ΓΗ ΚΑΙ ΕΝ ΠΑΝΤΙ ΕΘΝΕΙ"),
    dict(vol=1, red=121, cap="Exod. xxxiv. 31-xxxv. 25", first="Exo 34:31", mid=True, full=132, read="ΚΑΙ ΕΛΑΛΗΣΕΝ ΜΩΥΣΗΣ ΠΡΟΣ ΑΥΤΟΥΣ ΚΑΙ ΜΕΤΑ ΤΑΥΤΑ ΠΡΟΣΗΛΘΟΝ ΠΡΟΣ ΑΥΤΟΝ ΠΑΝΤΕΣ"),
    dict(vol=1, red=122, cap="Exod. xxxv. 26-xxxvi. 14", first="Exo 35:26", mid=False, full=133, read="ΚΑΙ ΠΑΣΑΙ ΑΙ ΓΥΝΑΙΚΕΣ ΑΙΣ ΕΔΟΞΕ ΤΗ ΔΙΑΝΟΙΑ ΑΥΤΩΝ ΕΝ ΣΟΦΙΑ"),
    dict(vol=1, red=123, cap="Exod. xxxvi. 14-xxxvii. 2", first="Exo 36:14", mid=True, full=134, read="ΜΝΗΜΟΣΥΝΟΥ ΤΩΝ ΥΙΩΝ ΙΣΡΑΗΛ ΚΑΘΑ ΣΥΝΕΤΑΞΕΝ ΚΣ ΤΩ ΜΩΥΣΗ ΚΑΙ ΕΠΟΙΗΣΑΝ ΛΟΓΙΟΝ"),
    dict(vol=1, red=124, cap="Exod. xxxvii. 3-xxxviii. 10", first="Exo 37:3", mid=False, full=135, read="ΚΑΙ ΕΠΟΙΗΣΑΝ ΤΟ ΚΑΤΑΠΕΤΑΣΜΑ ΕΞ ΥΑΚΙΝΘΟΥ ΚΑΙ ΠΟΡΦΥΡΑΣ ΚΑΙ ΚΟΚΚΙΝΟΥ"),
    dict(vol=1, red=125, cap="Exod. xxxviii. 10-xxxix. 3", first="Exo 38:10", mid=True, full=136, read="ΤΟΙΣ ΔΙΩΣΤΗΡΣΙΝ ΚΑΙ ΤΟΥΣ ΔΙΩΣΤΗΡΑΣ ΤΗΣ ΚΙΒΩΤΟΥ ΚΑΙ ΤΗΣ ΤΡΑΠΕΖΗΣ ΕΠΟΙΗΣΕΝ"),
    dict(vol=1, red=126, cap="Exod. xxxix. 4-xl. 8", first="Exo 39:4", mid=False, full=137, read="ΚΑΙ ΕΓΕΝΗΘΗ ΤΑ ΕΚΑΤΟΝ ΤΑΛΑΝΤΑ ΤΟΥ ΑΡΓΥΡΙΟΥ"),
    dict(vol=1, red=127, cap="Exod. xl. 9-32", first="Exo 40:9", mid=False, full=138, read="ΚΑΙ ΑΓΙΑΣΕΙΣ ΤΟ ΘΥΣΙΑΣΤΗΡΙΟΝ ΚΑΙ ΕΣΤΑΙ ΤΟ ΘΥΣΙΑΣΤΗΡΙΟΝ ΑΓΙΟΝ ΤΩΝ ΑΓΙΩΝ"),
    dict(vol=1, red=128, cap="Levit. i. 1-ii. 6", first="Lev 1:1", mid=False, full=139, read="ΚΑΙ ΑΝΕΚΑΛΕΣΕΝ ΜΩΥΣΗΝ ΚΑΙ ΕΛΑΛΗΣΕΝ ΚΣ ΑΥΤΩ ΕΚ ΤΗΣ ΣΚΗΝΗΣ ΤΟΥ ΜΑΡΤΥΡΙΟΥ"),
    dict(vol=1, red=129, cap="Levit. ii. 6-iii. 16", first="Lev 2:6", mid=True, full=140, read="ΑΥΤΑ ΚΛΑΣΜΑΤΑ ΚΑΙ ΕΠΙΧΕΕΙΣ ΕΠ ΑΥΤΑ ΕΛΑΙΟΝ ΘΥΣΙΑ ΕΣΤΙΝ ΚΩ"),
    dict(vol=1, red=130, cap="Levit. iii. 16-iv. 20", first="Lev 3:16", mid=True, full=141, read="ΚΑΡΠΩΜΑ ΟΣΜΗ ΕΥΩΔΙΑΣ ΤΩ ΚΩ ΠΑΝ ΤΟ ΣΤΕΑΡ ΤΩ ΚΩ ΝΟΜΙΜΟΝ ΕΙΣ ΤΟΝ ΑΙΩΝΑ"),
    dict(vol=1, red=131, cap="Levit. iv. 20-v. 4", first="Lev 4:20", mid=True, full=142, read="ΚΑΙ ΕΞΙΛΑΣΕΤΑΙ ΠΕΡΙ ΑΥΤΩΝ Ο ΙΕΡΕΥΣ ΚΑΙ ΑΦΕΘΗΣΕΤΑΙ ΑΥΤΟΙΣ"),
    dict(vol=1, red=132, cap="Levit. v. 4-vi. 5", first="Lev 5:4", mid=True, full=143, read="ΠΡΟ ΟΦΘΑΛΜΩΝ ΚΑΙ ΟΥΤΟΣ ΓΝΩ ΚΑΙ ΠΛΗΜΜΕΛΗΣΗ ΕΝ ΤΙ ΤΟΥΤΩΝ ΚΑΙ ΕΞΑΓΟΡΕΥΣΕΙ"),
    dict(vol=1, red=133, cap="Levit. vi. 5-33", first="Lev 6:5", mid=True, full=144, read="Η ΗΜΕΡΑ ΕΛΕΓΧΘΗ ΚΑΙ ΤΗΣ ΠΛΗΜΜΕΛΙΑΣ ΑΥΤΟΥ ΟΙΣΕΙ ΤΩ ΚΩ"),
    dict(vol=1, red=134, cap="Levit. vi. 33-vii. 21", first="Lev 6:33", mid=True, full=145, read="ΕΝΔΟΣΘΙΩΝ ΚΑΙ ΤΟΥΣ ΔΥΟ ΝΕΦΡΟΥΣ ΚΑΙ ΤΟ ΣΤΕΑΡ ΤΟ ΕΠ ΑΥΤΩΝ"),
    dict(vol=1, red=135, cap="Levit. vii. 21-viii. 15", first="Lev 7:21", mid=True, full=146, read="ΑΑΡΩΝ ΚΑΙ ΕΣΤΑΙ ΤΟΙΣ ΥΙΟΙΣ ΑΥΤΟΥ ΚΑΙ ΤΟΝ ΒΡΑΧΙΟΝΑ ΤΟΝ ΔΕΞΙΟΝ ΔΩΣΕΤΕ ΑΦΑΙΡΕΜΑ"),
    dict(vol=1, red=136, cap="Levit. viii. 16-35", first="Lev 8:16", mid=True, full=147, read="ΤΟΥΣ ΝΕΦΡΟΥΣ ΚΑΙ ΤΟ ΣΤΕΑΡ ΤΟ ΕΠ ΑΥΤΩΝ ΚΑΙ ΑΝΗΝΕΓΚΕΝ ΜΩΥΣΗΣ",
         note="the top of the leaf is torn away, so the opening lines of this page are lost; the first legible line is inside Lev. 8:16, the verse the caption gives"),
    dict(vol=1, red=137, cap="Levit. viii. 35-ix. 23", first="Lev 8:35", mid=True, full=148, read="ΘΥΡΑΝ ΤΗΣ ΣΚΗΝΗΣ ΤΟΥ ΜΑΡΤΥΡΙΟΥ ΚΑΘΗΣΕΣΘΕ ΕΠΤΑ ΗΜΕΡΑΣ ΗΜΕΡΑΝ ΚΑΙ ΝΥΚΤΑ"),
    dict(vol=1, red=138, cap="Levit. ix. 24-x. 19", first="Lev 9:24", mid=False, full=149, read="ΚΑΙ ΕΞΗΛΘΕΝ ΠΥΡ ΠΑΡΑ ΚΥ ΚΑΙ ΚΑΤΕΦΑΓΕΝ ΤΑ ΕΠΙ ΤΟΥ ΘΥΣΙΑΣΤΗΡΙΟΥ"),
    dict(vol=1, red=139, cap="Levit. x. 19-xi. 28", first="Lev 10:19", mid=True, full=150, read="ΚΑΙ ΦΑΓΟΜΑΙ ΤΑ ΠΕΡΙ ΤΗΣ ΑΜΑΡΤΙΑΣ ΣΗΜΕΡΟΝ ΜΗ ΑΡΕΣΤΟΝ ΕΣΤΑΙ ΚΩ",
         note="the first line of the page is faded; the second line is inside Lev. 10:19"),
    dict(vol=1, red=140, cap="Levit. xi. 29-xii. 5", first="Lev 11:29", mid=False, full=151, read="ΚΑΙ ΤΑΥΤΑ ΥΜΙΝ ΑΚΑΘΑΡΤΑ ΑΠΟ ΤΩΝ ΕΡΠΕΤΩΝ ΤΩΝ ΕΡΠΟΝΤΩΝ ΕΠΙ ΤΗΣ ΓΗΣ"),
    dict(vol=1, red=141, cap="Levit. xii. 5-xiii. 20", first="Lev 12:5", mid=True, full=152, read="ΕΠΤΑ ΗΜΕΡΑΣ ΚΑΤΑ ΤΗΝ ΑΦΕΔΡΟΝ ΚΑΙ ΕΞΗΚΟΝΤΑ ΗΜΕΡΑΣ ΚΑΙ ΕΞ ΚΑΘΕΣΘΗΣΕΤΑΙ"),
    dict(vol=1, red=142, cap="Levit. xiii. 20-41", first="Lev 13:20", mid=True, full=153, read="ΑΥΤΗΣ ΜΕΤΕΒΑΛΕΝ ΕΙΣ ΛΕΥΚΗΝ ΚΑΙ ΜΙΑΝΕΙ ΑΥΤΟΝ Ο ΙΕΡΕΥΣ ΛΕΠΡΑ ΕΣΤΙΝ"),
    dict(vol=1, red=143, cap="Levit. xiii. 42-xiv. 6", first="Lev 13:42", mid=False, full=154, read="ΕΑΝ ΔΕ ΓΕΝΗΤΑΙ ΕΝ ΤΩ ΦΑΛΑΚΡΩΜΑΤΙ ΑΥΤΟΥ Η ΕΝ ΤΩ ΑΝΑΦΑΛΑΝΤΩΜΑΤΙ"),
    dict(vol=1, red=144, cap="Levit. xiv. 6-25", first="Lev 14:6", mid=True, full=155, read="ΤΟ ΟΡΝΙΘΙΟΝ ΤΟ ΣΦΑΓΕΝ ΕΦ ΥΔΑΤΙ ΖΩΝΤΙ ΚΑΙ ΠΕΡΙΡΑΝΕΙ ΕΠΙ ΤΟΝ ΚΑΘΑΡΙΣΘΕΝΤΑ"),
    dict(vol=1, red=145, cap="Levit. xiv. 25-50", first="Lev 14:25", mid=True, full=156, read="ΔΕΞΙΑΣ ΚΑΙ ΕΠΙ ΤΟ ΑΚΡΟΝ ΤΟΥ ΠΟΔΟΣ ΤΟΥ ΔΕΞΙΟΥ ΚΑΙ ΑΠΟ ΤΟΥ ΕΛΑΙΟΥ ΕΠΙΧΕΕΙ Ο ΙΕΡΕΥΣ"),
    dict(vol=1, red=146, cap="Levit. xiv. 50-xv. 17", first="Lev 14:50", mid=True, full=157, read="ΤΟ ΕΝ ΕΙΣ ΣΚΕΥΟΣ ΟΣΤΡΑΚΙΝΟΝ ΕΦ ΥΔΑΤΙ ΖΩΝΤΙ ΚΑΙ ΛΗΜΨΕΤΑΙ ΤΟ ΞΥΛΟΝ ΤΟ ΚΕΔΡΙΝΟΝ"),
    dict(vol=1, red=147, cap="Levit. xv. 18-xvi. 4", first="Lev 15:18", mid=False, full=158, read="ΚΑΙ ΓΥΝΗ ΕΑΝ ΚΟΙΜΗΘΗ ΑΝΗΡ ΜΕΤ ΑΥΤΗΣ ΚΟΙΤΗΝ ΣΠΕΡΜΑΤΟΣ"),
    dict(vol=1, red=148, cap="Levit. xvi. 4-23", first="Lev 16:4", mid=True, full=159, read="ΚΑΙ ΕΝΔΥΣΕΤΑΙ ΑΥΤΑ ΚΑΙ ΠΑΡΑ ΤΗΣ ΣΥΝΑΓΩΓΗΣ ΤΩΝ ΥΙΩΝ ΙΣΡΑΗΛ ΛΗΜΨΕΤΑΙ"),
    dict(vol=1, red=149, cap="Levit. xvi. 23-xvii. 8", first="Lev 16:23", mid=True, full=160, read="ΗΝ ΕΝΕΔΕΔΥΚΕΙ ΕΙΣΠΟΡΕΥΟΜΕΝΟΥ ΑΥΤΟΥ ΕΙΣ ΤΟ ΑΓΙΟΝ ΚΑΙ ΑΠΟΘΗΣΕΙ ΑΥΤΗΝ ΕΚΕΙ"),
    dict(vol=1, red=150, cap="Levit. xvii. 8-xviii. 17", first="Lev 17:8", mid=True, full=161, read="ΟΛΟΚΑΥΤΩΜΑ Η ΘΥΣΙΑΝ ΚΑΙ ΕΠΙ ΤΗΝ ΘΥΡΑΝ ΤΗΣ ΣΚΗΝΗΣ ΤΟΥ ΜΑΡΤΥΡΙΟΥ ΜΗ ΕΝΕΓΚΗ"),
    dict(vol=1, red=151, cap="Levit. xviii. 17-xix. 14", first="Lev 18:17", mid=True, full=162, read="ΓΑΤΡΟΣ ΑΥΤΗΣ ΟΥ ΛΗΜΨΗ ΑΠΟΚΑΛΥΨΑΙ ΤΗΝ ΑΣΧΗΜΟΣΥΝΗΝ ΑΥΤΩΝ ΟΙΚΕΙΑΙ ΓΑΡ ΣΟΥ ΕΙΣΙΝ"),
    dict(vol=1, red=152, cap="Levit. xix. 15-xx. 2", first="Lev 19:15", mid=False, full=163, read="ΟΥ ΠΟΙΗΣΕΤΕ ΑΔΙΚΟΝ ΕΝ ΚΡΙΣΕΙ ΟΥ ΛΗΜΨΗ ΠΡΟΣΩΠΟΝ ΠΤΩΧΟΥ"),
    dict(vol=1, red=153, cap="Levit. xx. 2-24", first="Lev 20:2", mid=True, full=164, read="ΤΟ ΕΘΝΟΣ ΤΟ ΕΠΙ ΤΗΣ ΓΗΣ ΛΙΘΟΒΟΛΗΣΟΥΣΙΝ ΑΥΤΟΝ ΕΝ ΛΙΘΟΙΣ ΚΑΙ ΕΓΩ ΕΠΙΣΤΗΣΩ ΤΟ ΠΡΟΣΩΠΟΝ ΜΟΥ"),
    dict(vol=1, red=154, cap="Levit. xx. 24-xxi. 21", first="Lev 20:24", mid=True, full=165, read="ΥΜΕΙΣ ΚΛΗΡΟΝΟΜΗΣΑΤΕ ΤΗΝ ΓΗΝ ΑΥΤΩΝ ΚΑΙ ΕΓΩ ΔΩΣΩ ΥΜΙΝ ΑΥΤΗΝ ΕΝ ΚΤΗΣΕΙ"),
    dict(vol=1, red=155, cap="Levit. xxi. 21-xxii. 21", first="Lev 21:21", mid=True, full=166, read="ΟΥ ΠΡΟΣΕΓΓΙΕΙ ΤΟΥ ΠΡΟΣΕΝΕΓΚΕΙΝ ΤΑΣ ΘΥΣΙΑΣ ΤΩ ΘΩ ΣΟΥ ΟΤΙ ΜΩΜΟΣ ΕΝ ΑΥΤΩ"),
    dict(vol=1, red=156, cap="Levit. xxii. 22-xxiii. 18", first="Lev 22:22", mid=False, full=167, read="ΤΥΦΛΟΝ Η ΣΥΝΤΕΤΡΙΜΜΕΝΟΝ Η ΓΛΩΣΣΟΤΜΗΤΟΝ Η ΜΥΡΜΗΚΙΩΝΤΑ"),
    dict(vol=1, red=157, cap="Levit. xxiii. 18-43", first="Lev 23:18", mid=True, full=168, read="ΚΑΙ ΜΟΣΧΟΝ ΕΝΑ ΕΚ ΒΟΥΚΟΛΙΟΥ ΚΑΙ ΚΡΙΟΥΣ ΔΥΟ ΑΜΩΜΟΥΣ"),
    dict(vol=1, red=158, cap="Levit. xxiii. 44-xxv. 6", first="Lev 23:44", mid=False, full=169, read="ΚΑΙ ΕΛΑΛΗΣΕΝ ΜΩΥΣΗΣ ΤΑΣ ΕΟΡΤΑΣ ΚΥ ΤΟΙΣ ΥΙΟΙΣ ΙΣΡΑΗΛ"),
    dict(vol=1, red=159, cap="Levit. xxv. 6-31", first="Lev 25:6", mid=True, full=170, read="ΒΡΩΜΑΤΑ ΣΟΙ ΚΑΙ ΤΩ ΠΑΙΔΙ ΣΟΥ ΚΑΙ ΤΗ ΠΑΙΔΙΣΚΗ ΣΟΥ ΚΑΙ ΤΩ ΜΙΣΘΩΤΩ ΣΟΥ"),
    dict(vol=1, red=160, cap="Levit. xxv. 31-xxvi. 1", first="Lev 25:31", mid=True, full=171, read="ΤΕΙΧΟΣ ΚΥΚΛΩ ΠΡΟΣ ΤΟΝ ΑΓΡΟΝ ΤΗΣ ΓΗΣ ΛΟΓΙΣΘΗΤΩΣΑΝ ΛΥΤΡΩΤΑΙ ΔΙΑ ΠΑΝΤΟΣ ΕΣΟΝΤΑΙ"),
    dict(vol=1, red=161, cap="Levit. xxvi. 1-26", first="Lev 26:1", mid=True, full=172, read="ΕΝ ΤΗ ΓΗ ΥΜΩΝ ΠΡΟΣΚΥΝΗΣΑΙ ΑΥΤΩ ΕΓΩ ΕΙΜΙ ΚΣ Ο ΘΣ ΥΜΩΝ ΤΑ ΣΑΒΒΑΤΑ ΜΟΥ ΦΥΛΑΞΕΣΘΕ"),
    dict(vol=1, red=162, cap="Levit. xxvi. 26-xxvii. 3", first="Lev 26:26", mid=True, full=173, read="ΕΝ ΣΤΑΘΜΩ ΚΑΙ ΦΑΓΕΣΘΕ ΚΑΙ ΟΥ ΜΗ ΕΜΠΛΗΣΘΗΤΕ ΕΑΝ ΔΕ ΕΠΙ ΤΟΥΤΟΙΣ ΜΗ ΥΠΑΚΟΥΣΗΤΕ ΜΟΥ"),
    dict(vol=1, red=163, cap="Levit. xxvii. 4-29", first="Lev 27:4", mid=False, full=174, read="ΤΗΣ ΔΕ ΘΗΛΕΙΑΣ ΕΣΤΑΙ Η ΣΥΝΤΙΜΗΣΙΣ ΤΡΙΑΚΟΝΤΑ ΔΙΔΡΑΧΜΑ"),
    dict(vol=1, red=164, cap="Levit. xxvii. 29-34", first="Lev 27:29", mid=True, full=175, read="ΟΥ ΛΥΤΡΩΘΗΣΕΤΑΙ ΑΛΛΑ ΘΑΝΑΤΩ ΘΑΝΑΤΩΘΗΣΕΤΑΙ ΠΑΣΑ ΔΕΚΑΤΗ ΤΗΣ ΓΗΣ"),
    dict(vol=1, red=165, cap="Num. i. 1-29", first="Num 1:1", mid=False, full=176, read="ΚΑΙ ΕΛΑΛΗΣΕΝ ΚΣ ΠΡΟΣ ΜΩΥΣΗΝ ΕΝ ΤΗ ΕΡΗΜΩ ΤΗ ΣΙΝΑ ΕΝ ΤΗ ΣΚΗΝΗ ΤΟΥ ΜΑΡΤΥΡΙΟΥ"),
    dict(vol=1, red=166, cap="Num. i. 30-51", first="Num 1:30", mid=False, full=177, read="ΤΟΙΣ ΥΙΟΙΣ ΙΩΣΗΦ ΥΙΟΙΣ ΕΦΡΑΙΜ ΚΑΤΑ ΣΥΓΓΕΝΕΙΑΣ ΑΥΤΩΝ ΚΑΤΑ ΔΗΜΟΥΣ ΑΥΤΩΝ"),
    dict(vol=1, red=167, cap="Num. i. 52-ii. 27", first="Num 1:52", mid=False, full=178, read="ΚΑΙ ΠΑΡΕΜΒΑΛΟΥΣΙΝ ΟΙ ΥΙΟΙ ΙΣΡΑΗΛ ΑΝΗΡ ΕΝ ΤΗ ΕΑΥΤΟΥ ΤΑΞΕΙ"),
    dict(vol=1, red=168, cap="Num. ii. 27-iii. 21", first="Num 2:27", mid=True, full=179, read="ΑΥΤΟΥ ΦΥΛΗΣ ΑΣΗΡ ΚΑΙ Ο ΑΡΧΩΝ ΤΩΝ ΥΙΩΝ ΑΣΗΡ ΦΑΓΑΙΗΛ ΥΙΟΣ ΕΧΡΑΝ"),
    dict(vol=1, red=169, cap="Num. iii. 21-47", first="Num 3:21", mid=True, full=180, read="ΚΑΙ ΔΗΜΟΣ ΤΟΥ ΣΕΜΕΕΙ ΟΥΤΟΙ ΔΗΜΟΙ ΤΟΥ ΓΕΔΣΩΝ Η ΕΠΙΣΚΕΨΙΣ ΑΥΤΩΝ"),
    dict(vol=1, red=170, cap="Num. iii. 47-iv. 15", first="Num 3:47", mid=True, full=181, read="ΕΙΚΟΣΙ ΟΒΟΛΟΥΣ ΤΟΝ ΣΙΚΛΟΝ ΚΑΙ ΔΩΣΕΙΣ ΤΟ ΑΡΓΥΡΙΟΝ ΑΑΡΩΝ ΚΑΙ ΤΟΙΣ ΥΙΟΙΣ ΑΥΤΟΥ"),
    dict(vol=1, red=171, cap="Num. iv. 16-37", first="Num 4:16", mid=False, full=182, read="ΕΠΙΣΚΟΠΟΣ ΕΛΕΑΖΑΡ ΥΙΟΣ ΑΑΡΩΝ ΤΟΥ ΙΕΡΕΩΣ ΤΟ ΕΛΑΙΟΝ ΤΟΥ ΦΩΤΟΣ"),
    dict(vol=1, red=172, cap="Num. iv. 37-v. 15", first="Num 4:37", mid=True, full=183, read="ΚΑΘΑ ΕΠΕΣΚΕΨΑΤΟ ΜΩΥΣΗΣ ΚΑΙ ΑΑΡΩΝ ΔΙΑ ΦΩΝΗΣ ΚΥ ΕΝ ΧΕΙΡΙ ΜΩΥΣΗ ΚΑΙ ΕΠΕΣΚΕΠΗΣΑΝ ΥΙΟΙ ΓΕΔΣΩΝ"),
    dict(vol=1, red=173, cap="Num. v. 15-vi. 7", first="Num 5:15", mid=True, full=184, read="ΠΡΟΣ ΤΟΝ ΙΕΡΕΑ ΚΑΙ ΠΡΟΣΟΙΣΕΙ ΤΟ ΔΩΡΟΝ ΠΕΡΙ ΑΥΤΗΣ ΤΟ ΔΕΚΑΤΟΝ ΤΟΥ ΟΙΦΙ"),
    dict(vol=1, red=174, cap="Num. vi. 7-vii. 5", first="Num 6:7", mid=True, full=185, read="ΟΥ ΜΙΑΝΘΗΣΕΤΑΙ ΕΠ ΑΥΤΟΙΣ ΑΠΟΘΑΝΟΝΤΩΝ ΑΥΤΩΝ ΟΤΙ ΕΥΧΗ ΘΥ ΑΥΤΟΥ ΕΠ ΑΥΤΩ"),
    dict(vol=1, red=175, cap="Num. vii. 5-31", first="Num 7:5", mid=True, full=186, read="ΣΚΗΝΗΣ ΤΟΥ ΜΑΡΤΥΡΙΟΥ ΚΑΙ ΔΩΣΕΙΣ ΑΥΤΑ ΤΟΙΣ ΛΕΥΙΤΑΙΣ ΕΚΑΣΤΩ ΚΑΤΑ ΤΗΝ ΑΥΤΟΥ ΛΕΙΤΟΥΡΓΙΑΝ"),
    dict(vol=1, red=176, cap="Num. vii. 31-72", first="Num 7:31", mid=True, full=187, read="ΑΜΦΟΤΕΡΑ ΠΛΗΡΗ ΣΕΜΙΔΑΛΕΩΣ ΑΝΑΠΕΠΟΙΗΜΕΝΗΣ ΕΝ ΕΛΑΙΩ ΕΙΣ ΘΥΣΙΑΝ ΘΥΙΣΚΗΝ ΜΙΑΝ"),
    dict(vol=1, red=177, cap="Num. vii. 73-viii. 10", first="Num 7:73", mid=False, full=188, read="ΤΟ ΔΩΡΟΝ ΑΥΤΟΥ ΤΡΥΒΛΙΟΝ ΑΡΓΥΡΟΥΝ ΕΝ ΤΡΙΑΚΟΝΤΑ ΚΑΙ ΕΚΑΤΟΝ ΟΛΚΗ ΑΥΤΟΥ"),
    dict(vol=1, red=178, cap="Num. viii. 10-ix. 7", first="Num 8:10", mid=True, full=189, read="ΚΑΙ ΕΠΙΘΗΣΟΥΣΙΝ ΟΙ ΥΙΟΙ ΙΣΡΑΗΛ ΤΑΣ ΧΕΙΡΑΣ ΑΥΤΩΝ ΕΠΙ ΤΟΥΣ ΛΕΥΙΤΑΣ ΚΑΙ ΑΦΟΡΙΕΙ ΑΑΡΩΝ"),
    dict(vol=1, red=179, cap="Num. ix. 8-x. 10", first="Num 9:8", mid=False, full=190, read="ΚΑΙ ΕΙΠΕΝ ΠΡΟΣ ΑΥΤΟΥΣ ΜΩΥΣΗΣ ΣΤΗΤΕ ΑΥΤΟΥ ΚΑΙ ΑΚΟΥΣΟΜΑΙ ΤΙ ΕΝΤΕΛΕΙΤΑΙ ΚΣ ΠΕΡΙ ΥΜΩΝ"),
    dict(vol=1, red=180, cap="Num. x. 10-xi. 5", first="Num 10:10", mid=True, full=191, read="ΟΛΟΚΑΥΤΩΜΑΣΙΝ ΚΑΙ ΕΠΙ ΤΑΙΣ ΘΥΣΙΑΙΣ ΤΩΝ ΣΩΤΗΡΙΩΝ ΥΜΩΝ ΚΑΙ ΕΣΤΑΙ ΥΜΙΝ ΑΝΑΜΝΗΣΙΣ"),
    dict(vol=1, red=181, cap="Num. xi. 5-27", first="Num 11:5", mid=True, full=192, read="ΚΑΙ ΤΟΥΣ ΣΙΚΥΑΣ ΚΑΙ ΤΟΥΣ ΠΕΠΟΝΑΣ ΚΑΙ ΤΑ ΠΡΑΣΑ ΚΑΙ ΤΑ ΚΡΟΜΜΥΑ ΚΑΙ ΤΑ ΣΚΟΡΔΑ"),
    dict(vol=1, red=182, cap="Num. xi. 27-xiii. 3", first="Num 11:27", mid=True, full=193, read="ΕΛΔΑΔ ΚΑΙ ΜΩΔΑΔ ΠΡΟΦΗΤΕΥΟΥΣΙΝ ΕΝ ΤΗ ΠΑΡΕΜΒΟΛΗ ΚΑΙ ΑΠΟΚΡΙΘΕΙΣ ΙΗΣΟΥΣ"),
    dict(vol=1, red=183, cap="Num. xiii. 3-32", first="Num 13:3", mid=True, full=194, read="ΤΟΙΣ ΥΙΟΙΣ ΙΣΡΑΗΛ ΕΙΣ ΚΑΤΑΣΧΕΣΙΝ ΑΝΔΡΑ ΕΝΑ ΚΑΤΑ ΦΥΛΗΝ ΚΑΤΑ ΔΗΜΟΥΣ"),
    dict(vol=1, red=184, cap="Num. xiii. 32-xiv. 21", first="Num 13:32", mid=True, full=195, read="ΟΤΙ ΟΥ ΜΗ ΔΥΝΩΜΕΘΑ ΑΝΑΒΗΝΑΙ ΠΡΟΣ ΤΟ ΕΘΝΟΣ ΟΤΙ ΙΣΧΥΡΟΤΕΡΟΝ ΕΣΤΙΝ ΗΜΩΝ"),
    dict(vol=1, red=185, cap="Num. xiv. 22-44", first="Num 14:22", mid=False, full=196, read="ΟΤΙ ΠΑΝΤΕΣ ΟΙ ΑΝΔΡΕΣ ΟΙ ΟΡΩΝΤΕΣ ΤΗΝ ΔΟΞΑΝ ΜΟΥ ΚΑΙ ΤΑ ΣΗΜΕΙΑ"),
    dict(vol=1, red=186, cap="Num. xiv. 44-xv. 24", first="Num 14:44", mid=True, full=197, read="ΕΚ ΜΕΣΟΥ ΤΗΣ ΠΑΡΕΜΒΟΛΗΣ ΚΑΙ ΚΑΤΕΒΗ Ο ΑΜΑΛΗΚ ΚΑΙ Ο ΧΑΝΑΝΑΙΟΣ"),
    dict(vol=1, red=187, cap="Num. xv. 25-xvi. 9", first="Num 15:25", mid=False, full=198, read="ΚΑΙ ΕΞΙΛΑΣΕΤΑΙ Ο ΙΕΡΕΥΣ ΠΕΡΙ ΠΑΣΗΣ ΣΥΝΑΓΩΓΗΣ ΥΙΩΝ ΙΣΡΑΗΛ ΚΑΙ ΑΦΕΘΗΣΕΤΑΙ ΑΥΤΟΙΣ", nocheck=True,
         note="the page begins at the start of Num. 15:25, which Codex Alexandrinus words ΚΑΙ ΕΞΙΛΑΣΕΤΑΙ Ο ΙΕΡΕΥΣ ΠΕΡΙ ΠΑΣΗΣ, in a different order from Swete's text"),
    dict(vol=1, red=188, cap="Num. xvi. 9-36", first="Num 16:9", mid=True, full=199, read="ΚΑΙ ΠΑΡΙΣΤΑΣΘΑΙ ΕΝΑΝΤΙ ΤΗΣ ΣΥΝΑΓΩΓΗΣ ΛΑΤΡΕΥΕΙΝ ΑΥΤΟΙΣ ΚΑΙ ΠΡΟΣΗΓΑΓΕΤΟ ΣΕ"),
    dict(vol=1, red=189, cap="Num. xvi. 36-xvii. 9", first="Num 16:37", mid=True, full=200, read="ΕΛΕΑΖΑΡ ΤΟΝ ΥΙΟΝ ΑΑΡΩΝ ΤΟΝ ΙΕΡΕΑ ΑΝΕΛΕΣΘΕ ΤΑ ΠΥΡΕΙΑ ΤΑ ΧΑΛΚΑ ΕΚ ΜΕΣΟΥ ΤΩΝ ΚΑΤΑΚΕΚΑΥΜΕΝΩΝ",
         note="the caption begins at xvi. 36, but verse 36 (ΚΑΙ ΕΙΠΕΝ ΚΣ ΠΡΟΣ ΜΩΥΣΗΝ) ends the preceding page and this page begins inside 16:37"),
    dict(vol=1, red=190, cap="Num. xvii. 9-xviii. 17", first="Num 17:9", mid=True, full=201, read="ΚΑΙ ΕΙΔΟΝ ΚΑΙ ΕΛΑΒΟΝ ΕΚΑΣΤΟΣ ΤΗΝ ΡΑΒΔΟΝ ΑΥΤΟΥ ΚΑΙ ΕΙΠΕΝ ΚΣ ΠΡΟΣ ΜΩΥΣΗΝ"),
    dict(vol=1, red=191, cap="Num. xviii. 17-xix. 6", first="Num 18:17", mid=True, full=202, read="ΠΡΩΤΟΤΟΚΑ ΠΡΟΒΑΤΩΝ ΚΑΙ ΠΡΩΤΟΤΟΚΑ ΑΙΓΩΝ ΟΥ ΛΥΤΡΩΣΗ ΑΓΙΑ ΕΣΤΙΝ"),
    dict(vol=1, red=192, cap="Num. xix. 7-xx. 5", first="Num 19:7", mid=False, full=203, read="ΚΑΙ ΠΛΥΝΕΙ ΤΑ ΙΜΑΤΙΑ ΑΥΤΟΥ Ο ΙΕΡΕΥΣ ΚΑΙ ΛΟΥΣΕΤΑΙ ΤΟ ΣΩΜΑ ΑΥΤΟΥ"),
    dict(vol=1, red=193, cap="Num. xx. 5-28", first="Num 20:5", mid=True, full=204, read="ΤΟΝ ΠΟΝΗΡΟΝ ΤΟΥΤΟΝ ΤΟΠΟΣ ΟΥ ΟΥ ΣΠΕΙΡΕΤΑΙ ΟΥΔΕ ΣΥΚΑΙ ΟΥΔΕ ΑΜΠΕΛΟΙ"),
    dict(vol=1, red=194, cap="Num. xx. 28-xxi. 23", first="Num 20:28", mid=True, full=205, read="ΕΚ ΤΟΥ ΟΡΟΥΣ ΚΑΙ ΕΙΔΕΝ ΠΑΣΑ Η ΣΥΝΑΓΩΓΗ ΟΤΙ ΑΠΕΛΥΘΗ ΑΑΡΩΝ"),
    dict(vol=1, red=195, cap="Num. xxi. 24-xxii. 11", first="Num 21:24", mid=False, full=206, read="ΚΑΙ ΕΠΑΤΑΞΕΝ ΑΥΤΟΝ ΙΣΡΑΗΛ ΦΟΝΩ ΜΑΧΑΙΡΗΣ ΚΑΙ ΚΑΤΕΚΥΡΙΕΥΣΑΝ ΤΗΣ ΓΗΣ ΑΥΤΟΥ"),
    dict(vol=1, red=196, cap="Num. xxii. 12-35", first="Num 22:12", mid=False, full=207, read="ΚΑΙ ΕΙΠΕΝ Ο ΘΣ ΠΡΟΣ ΒΑΛΑΑΜ ΟΥ ΠΟΡΕΥΣΗ ΜΕΤ ΑΥΤΩΝ ΟΥΔΕ ΚΑΤΑΡΑΣΗ ΤΟΝ ΛΑΟΝ"),
    dict(vol=1, red=197, cap="Num. xxii. 35-xxiii. 19", first="Num 22:35", mid=True, full=208, read="ΚΑΙ ΕΠΟΡΕΥΘΗ ΒΑΛΑΑΜ ΜΕΤΑ ΤΩΝ ΑΡΧΟΝΤΩΝ ΒΑΛΑΚ ΚΑΙ ΑΚΟΥΣΑΣ ΒΑΛΑΚ ΟΤΙ ΗΚΕΙ ΒΑΛΑΑΜ"),
    dict(vol=1, red=198, cap="Num. xxiii. 19-xxiv. 17", first="Num 23:19", mid=True, full=209, read="ΑΥΤΟΣ ΕΙΠΑΣ ΟΥΧΙ ΠΟΙΗΣΕΙ ΛΑΛΗΣΕΙ ΚΑΙ ΟΥΧΙ ΕΜΜΕΝΕΙ ΙΔΟΥ ΕΥΛΟΓΕΙΝ ΠΑΡΕΙΛΗΜΜΑΙ"),
    dict(vol=1, red=199, cap="Num. xxiv. 17-xxvi. 3", first="Num 24:17", mid=True, full=210, read="ΑΝΑΤΕΛΕΙ ΑΣΤΡΟΝ ΕΞ ΙΑΚΩΒ ΚΑΙ ΑΝΑΣΤΗΣΕΤΑΙ ΑΝΟΣ ΕΞ ΙΣΡΑΗΛ ΚΑΙ ΘΡΑΥΣΕΙ ΤΟΥΣ ΑΡΧΗΓΟΥΣ ΜΩΑΒ"),
    dict(vol=1, red=200, cap="Num. xxvi. 4-39", first="Num 26:4", mid=False, full=211, read="ΑΠΟ ΕΙΚΟΣΑΕΤΟΥΣ ΚΑΙ ΕΠΑΝΩ ΟΝ ΤΡΟΠΟΝ ΣΥΝΕΤΑΞΕΝ ΚΣ ΤΩ ΜΩΥΣΗ"),
    dict(vol=1, red=201, cap="Num. xxvi. 39-xxvii. 3", first="Num 26:39", mid=True, full=212, read="ΤΩ ΤΑΝΑΧ ΔΗΜΟΣ Ο ΤΑΝΑΧΙ ΟΥΤΟΙ ΥΙΟΙ ΣΟΥΘΑΛΑ ΤΩ ΕΔΕΝ ΔΗΜΟΣ Ο ΕΔΕΝΙ"),
    dict(vol=1, red=202, cap="Num. xxvii. 3-xxviii. 6", first="Num 27:3", mid=True, full=213, read="ΚΑΙ ΑΥΤΟΣ ΟΥΚ ΗΝ ΕΝ ΜΕΣΩ ΤΗΣ ΣΥΝΑΓΩΓΗΣ ΤΗΣ ΕΠΙΣΥΣΤΑΣΗΣ ΕΝΑΝΤΙ ΚΥ"),
    dict(vol=1, red=203, cap="Num. xxviii. 6-xxix. 5", first="Num 28:6", mid=True, full=214, read="Η ΓΕΝΟΜΕΝΗ ΕΝ ΤΩ ΟΡΕΙ ΣΙΝΑ ΕΙΣ ΟΣΜΗΝ ΕΥΩΔΙΑΣ ΚΩ ΚΑΙ ΣΠΟΝΔΗΝ ΑΥΤΟΥ ΤΟ ΤΕΤΑΡΤΟΝ"),
    dict(vol=1, red=204, cap="Num. xxix. 5-27", first="Num 29:5", mid=True, full=215, read="ΠΕΡΙ ΑΜΑΡΤΙΑΣ ΕΞΙΛΑΣΑΣΘΑΙ ΠΕΡΙ ΥΜΩΝ ΠΛΗΝ ΤΩΝ ΟΛΟΚΑΥΤΩΜΑΤΩΝ ΤΗΣ ΝΟΥΜΗΝΙΑΣ"),
    dict(vol=1, red=205, cap="Num. xxix. 27-xxx. 13", first="Num 29:27", mid=True, full=216, read="ΚΑΙ ΤΟΙΣ ΑΜΝΟΙΣ ΚΑΤΑ ΑΡΙΘΜΟΝ ΑΥΤΩΝ ΚΑΤΑ ΤΗΝ ΣΥΓΚΡΙΣΙΝ ΑΥΤΩΝ ΚΑΙ ΧΙΜΑΡΟΝ ΕΞ ΑΙΓΩΝ ΕΝΑ"),
    dict(vol=1, red=206, cap="Num. xxx. 13-xxxi. 19", first="Num 30:13", mid=True, full=217, read="Ο ΑΝΗΡ ΑΥΤΗΣ ΠΕΡΙΕΙΛΕΝ ΚΑΙ ΚΣ ΚΑΘΑΡΙΕΙ ΑΥΤΗΝ ΠΑΣΑ ΕΥΧΗ ΚΑΙ ΠΑΣ ΟΡΚΟΣ ΔΕΣΜΟΥ"),
    dict(vol=1, red=207, cap="Num. xxxi. 19-47", first="Num 31:19", mid=True, full=218, read="ΥΜΕΙΣ ΚΑΙ Η ΑΙΧΜΑΛΩΣΙΑ ΥΜΩΝ ΚΑΙ ΠΑΝ ΠΕΡΙΒΛΗΜΑ ΚΑΙ ΠΑΝ ΣΚΕΥΟΣ ΔΕΡΜΑΤΙΝΟΝ"),
    dict(vol=1, red=208, cap="Num. xxxi. 47-xxxii. 16", first="Num 31:47", mid=True, full=219, read="ΤΩ ΜΩΥΣΗ ΚΑΙ ΠΡΟΣΗΛΘΟΝ ΠΡΟΣ ΜΩΥΣΗΝ ΠΑΝΤΕΣ ΟΙ ΚΑΘΕΣΤΑΜΕΝΟΙ"),
    dict(vol=1, red=209, cap="Num. xxxii. 16-39", first="Num 32:16", mid=True, full=220, read="ΗΜΩΝ ΚΑΙ ΗΜΕΙΣ ΕΝΟΠΛΙΣΑΜΕΝΟΙ ΠΡΟΦΥΛΑΚΗΝ ΠΡΟΤΕΡΟΙ ΤΩΝ ΥΙΩΝ ΙΣΡΑΗΛ"),
    dict(vol=1, red=210, cap="Num. xxxii. 39-xxxiii. 34", first="Num 32:39", mid=True, full=221, read="ΚΑΙ ΑΠΩΛΕΣΕΝ ΤΟΝ ΑΜΟΡΡΑΙΟΝ ΤΟΝ ΚΑΤΟΙΚΟΥΝΤΑ ΕΝ ΑΥΤΗ ΚΑΙ ΕΔΩΚΕΝ ΜΩΥΣΗΣ ΤΗΝ ΓΑΛΑΑΔ"),
    dict(vol=1, red=211, cap="Num. xxxiii. 35-xxxiv. 6", first="Num 33:35", mid=False, full=222, read="ΚΑΙ ΑΠΗΡΑΝ ΕΞ ΕΒΡΩΝΑ ΚΑΙ ΠΑΡΕΝΕΒΑΛΟΝ ΕΙΣ ΓΕΣΙΩΝ ΓΑΒΕΡ"),
    dict(vol=1, red=212, cap="Num. xxxiv. 6-xxxv. 7", first="Num 34:6", mid=True, full=223, read="ΕΣΤΑΙ ΥΜΙΝ ΤΟ ΟΡΙΟΝ ΤΗΣ ΘΑΛΑΣΣΗΣ ΚΑΙ ΤΟΥΤΟ ΕΣΤΑΙ ΥΜΙΝ ΤΑ ΟΡΙΑ ΠΡΟΣ ΒΟΡΡΑΝ"),
    dict(vol=1, red=213, cap="Num. xxxv. 8-31", first="Num 35:8", mid=False, full=224, read="ΚΑΙ ΤΑΣ ΠΟΛΕΙΣ ΑΣ ΔΩΣΕΤΕ ΑΠΟ ΤΗΣ ΚΑΤΑΣΧΕΣΕΩΣ ΤΩΝ ΥΙΩΝ ΙΣΡΑΗΛ"),
    dict(vol=1, red=214, cap="Num. xxxv. 31-xxxvi. 15", first="Num 35:31", mid=True, full=225, read="ΘΑΝΑΤΩ ΘΑΝΑΤΩΘΗΣΕΤΑΙ ΟΥ ΛΗΜΨΕΣΘΕ ΛΥΤΡΑ ΤΟΥ ΦΥΓΕΙΝ ΕΙΣ ΠΟΛΙΝ ΤΩΝ ΦΥΓΑΔΕΥΤΗΡΙΩΝ"),
    dict(vol=1, red=215, cap="Deut. i. 1-22", first="Deu 1:1", mid=False, full=226, read="ΟΥΤΟΙ ΟΙ ΛΟΓΟΙ ΟΥΣ ΕΛΑΛΗΣΕΝ ΜΩΥΣΗΣ ΠΑΝΤΙ ΙΣΡΑΗΛ"),
    dict(vol=1, red=216, cap="Deut. i. 22-44", first="Deu 1:22", mid=True, full=227, read="ΠΡΟΤΕΡΟΥΣ ΗΜΩΝ ΚΑΙ ΕΦΟΔΕΥΣΑΤΩΣΑΝ ΗΜΙΝ ΤΗΝ ΓΗΝ ΚΑΙ ΑΝΑΓΓΕΙΛΑΤΩΣΑΝ ΗΜΙΝ ΑΠΟΚΡΙΣΙΝ"),
    dict(vol=1, red=217, cap="Deut. i. 44-ii. 21", first="Deu 1:44", mid=True, full=228, read="ΕΚΕΙΝΩ ΕΙΣ ΣΥΝΑΝΤΗΣΙΝ ΥΜΙΝ ΚΑΙ ΚΑΤΕΔΙΩΞΑΝ ΥΜΑΣ ΩΣ ΕΙ ΠΟΙΗΣΑΙΣΑΝ ΑΙ ΜΕΛΙΣΣΑΙ"),
    dict(vol=1, red=218, cap="Deut. ii. 22-iii. 3", first="Deu 2:22", mid=False, full=229, read="ΩΣΠΕΡ ΕΠΟΙΗΣΕΝ ΤΟΙΣ ΥΙΟΙΣ ΗΣΑΥ ΤΟΙΣ ΚΑΤΟΙΚΟΥΣΙΝ ΕΝ ΣΗΕΙΡ"),
    dict(vol=1, red=219, cap="Deut. iii. 4-26", first="Deu 3:4", mid=False, full=230, read="ΚΑΙ ΕΚΡΑΤΗΣΑΜΕΝ ΠΑΣΩΝ ΤΩΝ ΠΟΛΕΩΝ ΑΥΤΟΥ ΕΝ ΤΩ ΚΑΙΡΩ ΕΚΕΙΝΩ"),
    dict(vol=1, red=220, cap="Deut. iii. 26-iv. 17", first="Deu 3:26", mid=True, full=231, read="ΚΑΙ ΟΥΚ ΕΙΣΗΚΟΥΣΕΝ ΜΟΥ ΚΑΙ ΕΙΠΕΝ ΚΣ ΠΡΟΣ ΜΕ ΙΚΑΝΟΥΣΘΩ ΣΟΙ ΜΗ ΠΡΟΣΘΗΣ ΕΤΙ ΛΑΛΗΣΑΙ"),
    dict(vol=1, red=221, cap="Deut. iv. 17-39", first="Deu 4:17", mid=True, full=232, read="Ο ΠΕΤΑΤΑΙ ΥΠΟ ΤΟΝ ΟΥΡΑΝΟΝ ΟΜΟΙΩΜΑ ΠΑΝΤΟΣ ΕΡΠΕΤΟΥ Ο ΕΡΠΕΙ ΕΠΙ ΤΗΣ ΓΗΣ"),
    dict(vol=1, red=222, cap="Deut. iv. 39-v. 16", first="Deu 4:39", mid=True, full=233, read="ΟΥΤΟΣ ΘΣ ΕΝ ΤΩ ΟΥΡΑΝΩ ΑΝΩ ΚΑΙ ΕΠΙ ΤΗΣ ΓΗΣ ΚΑΤΩ ΚΑΙ ΟΥΚ ΕΣΤΙΝ ΕΤΙ ΠΛΗΝ ΑΥΤΟΥ"),
    dict(vol=1, red=223, cap="Deut. v. 16-vi. 7", first="Deu 5:16", mid=True, full=234, read="ΟΝ ΤΡΟΠΟΝ ΕΝΕΤΕΙΛΑΤΟ ΣΟΙ ΚΣ Ο ΘΣ ΣΟΥ ΙΝΑ ΕΥ ΣΟΙ ΓΕΝΗΤΑΙ ΚΑΙ ΙΝΑ ΜΑΚΡΟΧΡΟΝΙΟΣ"),
    dict(vol=1, red=224, cap="Deut. vi. 7-vii. 5", first="Deu 6:7", mid=True, full=235, read="ΚΑΙ ΛΑΛΗΣΕΙΣ ΕΝ ΑΥΤΟΙΣ ΚΑΘΗΜΕΝΟΣ ΕΝ ΟΙΚΩ ΚΑΙ ΠΟΡΕΥΟΜΕΝΟΣ ΕΝ ΟΔΩ"),
    dict(vol=1, red=225, cap="Deut. vii. 5-24", first="Deu 7:5", mid=True, full=236, read="ΚΑΙ ΤΑΣ ΣΤΗΛΑΣ ΑΥΤΩΝ ΣΥΝΤΡΙΨΕΤΕ ΚΑΙ ΤΑ ΑΛΣΗ ΑΥΤΩΝ ΕΚΚΟΨΕΤΕ ΚΑΙ ΤΑ ΓΛΥΠΤΑ ΤΩΝ ΘΕΩΝ ΑΥΤΩΝ"),
    dict(vol=1, red=226, cap="Deut. vii. 25-ix. 1", first="Deu 7:25", mid=False, full=237, read="ΤΑ ΓΛΥΠΤΑ ΤΩΝ ΘΕΩΝ ΑΥΤΩΝ ΚΑΤΑΚΑΥΣΕΤΑΙ ΠΥΡΙ ΚΑΙ ΟΥΚ ΕΠΙΘΥΜΗΣΕΙΣ ΑΡΓΥΡΙΟΝ"),
    dict(vol=1, red=227, cap="Deut. ix. 1-20", first="Deu 9:1", mid=True, full=238, read="ΤΟΝ ΙΟΡΔΑΝΗΝ ΕΙΣΕΛΘΕΙΝ ΚΑΙ ΚΛΗΡΟΝΟΜΗΣΑΙ ΕΘΝΗ ΜΕΓΑΛΑ ΚΑΙ ΙΣΧΥΡΟΤΕΡΑ ΜΑΛΛΟΝ Η ΥΜΕΙΣ"),
    dict(vol=1, red=228, cap="Deut. ix. 20-x. 11", first="Deu 9:20", mid=True, full=239, read="ΤΟΥ ΕΞΟΛΟΘΡΕΥΣΑΙ ΑΥΤΟΝ ΚΑΙ ΗΥΞΑΜΗΝ ΚΑΙ ΠΕΡΙ ΑΑΡΩΝ ΕΝ ΤΩ ΚΑΙΡΩ ΕΚΕΙΝΩ"),
    dict(vol=1, red=229, cap="Deut. x. 11-xi. 12", first="Deu 10:11", mid=True, full=240, read="ΔΟΥΝΑΙ ΑΥΤΗΝ ΑΥΤΟΙΣ ΚΑΙ ΝΥΝ ΙΣΡΑΗΛ ΤΙ ΚΣ Ο ΘΣ ΣΟΥ ΑΙΤΕΙΤΑΙ ΠΑΡΑ ΣΟΥ"),
    dict(vol=1, red=230, cap="Deut. xi. 12-xii. 1", first="Deu 11:12", mid=True, full=241, read="ΕΠ ΑΥΤΗΣ ΑΠ ΑΡΧΗΣ ΤΟΥ ΕΝΙΑΥΤΟΥ ΚΑΙ ΕΩΣ ΣΥΝΤΕΛΕΙΑΣ ΤΟΥ ΕΝΙΑΥΤΟΥ ΕΑΝ ΔΕ ΑΚΟΗ ΑΚΟΥΣΗ"),
    dict(vol=1, red=231, cap="Deut. xii. 1-21", first="Deu 12:1", mid=True, full=242, read="ΕΠΙ ΤΗΣ ΓΗΣ ΑΠΩΛΕΙΑ ΑΠΟΛΕΙΤΑΙ ΠΑΝΤΑΣ ΤΟΥΣ ΤΟΠΟΥΣ ΕΝ ΟΙΣ ΕΛΑΤΡΕΥΣΑΝ"),
    dict(vol=1, red=232, cap="Deut. xii. 21-xiii. 8", first="Deu 12:21", mid=True, full=243, read="ΚΑΙ ΑΠΟ ΤΩΝ ΠΡΟΒΑΤΩΝ ΣΟΥ ΩΝ ΑΝ ΔΩ Ο ΘΣ ΣΟΙ ΟΝ ΤΡΟΠΟΝ ΕΝΕΤΕΙΛΑΜΗΝ ΣΟΙ"),
    dict(vol=1, red=233, cap="Deut. xiii. 8-xiv. 17", first="Deu 13:8", mid=True, full=244, read="ΑΥΤΟΥ ΚΑΙ ΟΥ ΦΕΙΣΕΤΑΙ Ο ΟΦΘΑΛΜΟΣ ΣΟΥ ΕΠ ΑΥΤΩ ΟΥΚ ΕΠΙΠΟΘΗΣΕΙΣ ΕΠ ΑΥΤΩ", extra=["Deu 14:16", "Deu 14:17"]),
    dict(vol=1, red=234, cap="Deut. xiv. 16-xv. 10", first="Deu 14:16", mid=False, full=245, read="ΚΑΙ ΚΑΤΑΡΑΚΤΗΝ ΚΑΙ ΥΠΟΠΑ ΚΑΙ ΠΟΡΦΥΡΙΩΝΑ ΚΑΙ ΧΑΡΑΔΡΙΟΝ", nocheck=True,
         note="the list of birds in Deut. 14:16-17 is in a different order in Codex Alexandrinus and is divided between this page and the preceding one (the captions give xiv. 17 as the last verse of the preceding page and xiv. 16 as the first of this one), so both pages are given for 14:16-17"),
    dict(vol=1, red=235, cap="Deut. xv. 10-xvi. 14", first="Deu 15:10", mid=True, full=246, read="ΚΑΙ ΕΝ ΠΑΣΙΝ ΟΥ ΑΝ ΕΠΙΒΑΛΗΣ ΤΗΝ ΧΕΙΡΑ ΣΟΥ ΟΥ ΓΑΡ ΜΗ ΕΚΛΙΠΗ ΕΝΔΕΗΣ"),
    dict(vol=1, red=236, cap="Deut. xvi. 14-xvii. 10", first="Deu 16:14", mid=True, full=247, read="ΚΑΙ Η ΧΗΡΑ Η ΕΝ ΥΜΙΝ ΕΝ ΤΩ ΤΟΠΩ Ω ΑΝ ΕΚΛΕΞΗΤΑΙ ΚΣ Ο ΘΣ ΣΟΥ"),
    dict(vol=1, red=237, cap="Deut. xvii. 10-xviii. 12", first="Deu 17:10", mid=True, full=248, read="Ο ΕΑΝ ΝΟΜΟΘΕΤΗΘΗ ΣΟΙ ΚΑΤΑ ΤΟΝ ΝΟΜΟΝ ΚΑΙ ΚΑΤΑ ΤΗΝ ΚΡΙΣΙΝ"),
    dict(vol=1, red=238, cap="Deut. xviii. 12-xix. 12", first="Deu 18:12", mid=True, full=249, read="ΕΞΟΛΕΘΡΕΥΣΕΙ ΑΥΤΟΥΣ ΑΠΟ ΠΡΟΣΩΠΟΥ ΣΟΥ ΤΕΛΕΙΟΣ ΕΣΗ ΕΝΑΝΤΙ ΚΥ ΤΟΥ ΘΥ ΣΟΥ"),
    dict(vol=1, red=239, cap="Deut. xix. 12-xx. 11", first="Deu 19:12", mid=True, full=250, read="Η ΓΕΡΟΥΣΙΑ ΤΗΣ ΠΟΛΕΩΣ ΑΥΤΟΥ ΚΑΙ ΛΗΜΨΟΝΤΑΙ ΑΥΤΟΝ ΕΚΕΙΘΕΝ ΚΑΙ ΠΑΡΑΔΩΣΟΥΣΙΝ ΑΥΤΟΝ"),
    dict(vol=1, red=240, cap="Deut. xx. 11-xxi. 12", first="Deu 20:11", mid=True, full=251, read="ΟΙ ΕΥΡΕΘΕΝΤΕΣ ΕΝ ΑΥΤΗ ΕΣΟΝΤΑΙ ΣΟΙ ΦΟΡΟΛΟΓΗΤΟΙ ΚΑΙ ΥΠΗΚΟΟΙ ΣΟΥ ΕΑΝ ΔΕ ΜΗ ΥΠΑΚΟΥΣΩΣΙΝ"),
    dict(vol=1, red=241, cap="Deut. xxi. 12-xxii. 10", first="Deu 21:12", mid=True, full=252, read="ΚΑΙ ΠΕΡΙΟΝΥΧΙΕΙΣ ΑΥΤΗΝ ΚΑΙ ΠΕΡΙΕΛΕΙΣ ΤΑ ΙΜΑΤΙΑ ΤΗΣ ΑΙΧΜΑΛΩΣΙΑΣ ΑΠ ΑΥΤΗΣ"),
    dict(vol=1, red=242, cap="Deut. xxii. 11-xxiii. 4", first="Deu 22:11", mid=False, full=253, read="ΟΥΚ ΕΝΔΥΣΗ ΚΙΒΔΗΛΟΝ ΕΡΙΑ ΚΑΙ ΛΙΝΟΝ ΕΝ ΤΩ ΑΥΤΩ ΣΤΡΕΠΤΑ ΠΟΙΗΣΕΙΣ ΣΕΑΥΤΩ"),
    dict(vol=1, red=243, cap="Deut. xxiii. 4-xxiv. 5", first="Deu 23:4", mid=True, full=254, read="ΚΑΙ ΟΤΙ ΕΜΙΣΘΩΣΑΝΤΟ ΕΠΙ ΣΕ ΤΟΝ ΒΑΛΑΑΜ ΥΙΟΝ ΒΕΩΡ ΕΚ ΤΗΣ ΜΕΣΟΠΟΤΑΜΙΑΣ"),
    dict(vol=1, red=244, cap="Deut. xxiv. 5-xxv. 6", first="Deu 24:5", mid=True, full=255, read="ΕΝΙΑΥΤΟΝ ΕΥΦΡΑΝΕΙ ΤΗΝ ΓΥΝΑΙΚΑ ΑΥΤΟΥ ΗΝ ΕΛΑΒΕΝ ΟΥΚ ΕΝΕΧΥΡΑΣΕΙΣ ΜΥΛΟΝ"),
    dict(vol=1, red=245, cap="Deut. xxv. 7-xxvi. 11", first="Deu 25:7", mid=False, full=256, read="ΕΑΝ ΔΕ ΜΗ ΒΟΥΛΗΤΑΙ Ο ΑΝΘΡΩΠΟΣ ΛΑΒΕΙΝ ΤΗΝ ΓΥΝΑΙΚΑ ΤΟΥ ΑΔΕΛΦΟΥ ΑΥΤΟΥ"),
    dict(vol=1, red=246, cap="Deut. xxvi. 11-xxvii. 15", first="Deu 26:11", mid=True, full=257, read="ΚΑΙ Η ΟΙΚΙΑ ΣΟΥ ΚΑΙ Ο ΛΕΥΙΤΗΣ ΚΑΙ Ο ΠΡΟΣΗΛΥΤΟΣ Ο ΕΝ ΣΟΙ ΕΑΝ ΔΕ ΣΥΝΤΕΛΕΣΗΣ"),
    dict(vol=1, red=247, cap="Deut. xxvii. 15-xxviii. 17", first="Deu 27:15", mid=True, full=258, read="ΚΑΙ ΑΠΟΚΡΙΘΕΙΣ ΠΑΣ Ο ΛΑΟΣ ΕΡΕΙ ΓΕΝΟΙΤΟ ΕΠΙΚΑΤΑΡΑΤΟΣ Ο ΑΤΙΜΑΖΩΝ ΠΑΤΕΡΑ ΑΥΤΟΥ"),
    dict(vol=1, red=248, cap="Deut. xxviii. 18-45", first="Deu 28:18", mid=False, full=259, read="ΕΠΙΚΑΤΑΡΑΤΑ ΤΑ ΕΚΓΟΝΑ ΤΗΣ ΚΟΙΛΙΑΣ ΣΟΥ ΚΑΙ ΤΑ ΓΕΝΗΜΑΤΑ ΤΗΣ ΓΗΣ ΣΟΥ"),
    dict(vol=1, red=249, cap="Deut. xxviii. 45-65", first="Deu 28:45", mid=True, full=260, read="ΑΥΤΑΙ ΚΑΙ ΚΑΤΑΔΙΩΞΟΝΤΑΙ ΣΕ ΚΑΙ ΚΑΤΑΛΗΜΨΟΝΤΑΙ ΣΕ ΕΩΣ ΑΝ ΕΞΟΛΕΘΡΕΥΣΗ ΣΕ"),
    dict(vol=1, red=250, cap="Deut. xxviii. 65-xxix. 20", first="Deu 28:65", mid=True, full=261, read="ΟΥΔΕ ΜΗ ΓΕΝΗΤΑΙ ΣΤΑΣΙΣ ΤΩ ΙΧΝΕΙ ΤΟΥ ΠΟΔΟΣ ΣΟΥ ΚΑΙ ΔΩΣΕΙ ΣΟΙ ΚΣ ΕΚΕΙ ΚΑΡΔΙΑΝ"),
    dict(vol=1, red=251, cap="Deut. xxix. 20-xxx. 12", first="Deu 29:20", mid=True, full=262, read="ΑΛΛ Η ΤΟΤΕ ΕΚΚΑΥΘΗΣΕΤΑΙ ΟΡΓΗ ΚΥ ΚΑΙ Ο ΖΗΛΟΣ ΑΥΤΟΥ ΕΝ ΤΩ ΑΝΘΡΩΠΩ ΕΚΕΙΝΩ"),
    dict(vol=1, red=252, cap="Deut. xxx. 12-xxxi. 12", first="Deu 30:12", mid=True, full=263, read="ΗΜΙΝ ΑΥΤΗΝ ΚΑΙ ΑΚΟΥΣΑΝΤΕΣ ΑΥΤΗΝ ΠΟΙΗΣΟΜΕΝ ΟΥΔΕ ΠΕΡΑΝ ΤΗΣ ΘΑΛΑΣΣΗΣ"),
    dict(vol=1, red=253, cap="Deut. xxxi. 12-29", first="Deu 31:12", mid=True, full=264, read="ΛΟΓΟΥΣ ΤΟΥ ΝΟΜΟΥ ΤΟΥΤΟΥ ΚΑΙ ΟΙ ΥΙΟΙ ΑΥΤΩΝ ΟΙ ΟΥΚ ΟΙΔΑΣΙΝ ΑΚΟΥΣΟΝΤΑΙ"),
    dict(vol=1, red=254, cap="Deut. xxxi. 29-xxxii. 29", first="Deu 31:29", mid=True, full=265, read="ΟΤΙ ΠΟΙΗΣΕΤΕ ΤΟ ΠΟΝΗΡΟΝ ΕΝΑΝΤΙ ΚΥ ΠΑΡΟΡΓΙΣΑΙ ΑΥΤΟΝ ΕΝ ΤΟΙΣ ΕΡΓΟΙΣ ΤΩΝ ΧΕΙΡΩΝ ΥΜΩΝ"),
    dict(vol=1, red=255, cap="Deut. xxxii. 29-xxxiii. 3", first="Deu 32:29", mid=True, full=266, read="ΚΑΤΑΔΕΞΑΣΘΩΣΑΝ ΕΙΣ ΤΟΝ ΕΠΙΟΝΤΑ ΧΡΟΝΟΝ ΠΩΣ ΔΙΩΞΕΤΑΙ ΕΙΣ ΧΙΛΙΟΥΣ"),
    dict(vol=1, red=256, cap="Deut. xxxiii. 3-xxxiv. 1", first="Deu 33:3", mid=True, full=267, read="ΥΠΟ ΤΑΣ ΧΕΙΡΑΣ ΣΟΥ ΚΑΙ ΟΥΤΟΙ ΥΠΟ ΣΕ ΕΙΣΙΝ ΚΑΙ ΕΔΕΞΑΤΟ ΑΠΟ ΤΩΝ ΛΟΓΩΝ ΑΥΤΟΥ"),
    dict(vol=1, red=257, cap="Deut. xxxiv. 1-12", first="Deu 34:1", mid=True, full=268, read="ΚΑΙ ΕΔΕΙΞΕΝ ΑΥΤΩ ΚΣ ΠΑΣΑΝ ΤΗΝ ΓΗΝ ΓΑΛΑΑΔ ΕΩΣ ΔΑΝ ΚΑΙ ΠΑΣΑΝ ΤΗΝ ΓΗΝ ΝΕΦΘΑΛΕΙΜ"),
    dict(vol=1, red=259, cap="Jos. i. 1-ii. 1", first="Jos 1:1", mid=False, full=270, read="ΚΑΙ ΕΓΕΝΕΤΟ ΜΕΤΑ ΤΗΝ ΤΕΛΕΥΤΗΝ ΜΩΥΣΗ ΚΑΙ ΕΙΠΕΝ ΚΣ ΤΩ ΙΗΣΟΥ ΥΙΩ ΝΑΥΗ"),
    dict(vol=1, red=260, cap="Jos. ii. 1-20", first="Jos 2:1", mid=True, full=271, read="ΙΕΡΙΧΩ ΚΑΙ ΠΟΡΕΥΘΕΝΤΕΣ ΟΙ ΔΥΟ ΝΕΑΝΙΣΚΟΙ ΗΛΘΟΝ ΕΙΣ ΙΕΡΙΧΩ ΚΑΙ ΕΙΣΗΛΘΟΝ ΕΙΣ ΤΗΝ ΟΙΚΙΑΝ"),
    dict(vol=1, red=261, cap="Jos. ii. 20-iii. 15", first="Jos 2:20", mid=True, full=272, read="ΑΠΟΚΑΛΥΨΗ ΤΟΥΣ ΛΟΓΟΥΣ ΗΜΩΝ ΤΟΥΤΟΥΣ ΕΣΟΜΕΘΑ ΑΘΩΟΙ ΤΩ ΟΡΚΩ ΣΟΥ ΤΟΥΤΩ ΚΑΙ ΕΙΠΕΝ ΑΥΤΟΙΣ"),
    dict(vol=1, red=262, cap="Jos. iii. 15-iv. 16", first="Jos 3:15", mid=True, full=273, read="ΚΙΒΩΤΟΝ ΕΒΑΦΗΣΑΝ ΕΙΣ ΤΟ ΜΕΡΟΣ ΤΟΥ ΥΔΑΤΟΣ ΤΟΥ ΙΟΡΔΑΝΟΥ Ο ΔΕ ΙΟΡΔΑΝΗΣ ΕΠΛΗΡΟΥ"),
    dict(vol=1, red=263, cap="Jos. iv. 16-v. 10", first="Jos 4:16", mid=True, full=274, read="ΤΟΥ ΜΑΡΤΥΡΙΟΥ ΚΥ ΕΚΒΗΝΑΙ ΕΚ ΤΟΥ ΙΟΡΔΑΝΟΥ ΚΑΙ ΕΝΕΤΕΙΛΑΤΟ ΙΗΣΟΥΣ ΤΟΙΣ ΙΕΡΕΥΣΙΝ"),
    dict(vol=1, red=264, cap="Jos. v. 10-vi. 17", first="Jos 5:10", mid=True, full=275, read="ΤΟΥ ΜΗΝΟΣ ΑΦ ΕΣΠΕΡΑΣ ΕΠΙ ΔΥΣΜΩΝ ΙΕΡΙΧΩ ΕΝ ΤΩ ΠΕΔΙΩ ΚΑΙ ΕΦΑΓΟΣΑΝ ΑΠΟ ΤΟΥ ΣΙΤΟΥ ΤΗΣ ΓΗΣ"),
    dict(vol=1, red=265, cap="Jos. vi. 17-vii. 4", first="Jos 6:17", mid=True, full=276, read="ΑΥΤΗ ΚΑΙ ΠΑΝΤΑ ΟΣΑ ΕΣΤΙΝ ΕΝ ΑΥΤΗ ΤΩ ΚΩ ΤΩΝ ΔΥΝΑΜΕΩΝ ΠΛΗΝ ΡΑΑΒ ΤΗΝ ΠΟΡΝΗΝ"),
    dict(vol=1, red=266, cap="Jos. vii. 4-24", first="Jos 7:4", mid=True, full=277, read="ΑΝΔΡΕΣ ΚΑΙ ΕΦΥΓΟΝ ΑΠΟ ΠΡΟΣΩΠΟΥ ΑΝΔΡΩΝ ΓΑΙ ΚΑΙ ΑΠΕΚΤΕΙΝΑΝ ΑΠ ΑΥΤΩΝ"),
    dict(vol=1, red=267, cap="Jos. vii. 24-viii. 19", first="Jos 7:24", mid=True, full=278, read="ΖΑΡΑ ΚΑΙ ΑΝΗΓΑΓΕΝ ΑΥΤΟΝ ΕΙΣ ΦΑΡΑΓΓΑ ΑΧΩΡ ΚΑΙ ΤΟΥΣ ΥΙΟΥΣ ΑΥΤΟΥ ΚΑΙ ΤΑΣ ΘΥΓΑΤΕΡΑΣ ΑΥΤΟΥ"),
    dict(vol=1, red=268, cap="Jos. viii. 19-ix. 1", first="Jos 8:19", mid=True, full=279, read="ΚΑΙ ΕΞΗΛΘΟΣΑΝ ΟΤΕ ΕΞΕΤΕΙΝΕΝ ΤΗΝ ΧΕΙΡΑ ΚΑΙ ΕΙΣΗΛΘΟΝ ΕΙΣ ΤΗΝ ΠΟΛΙΝ ΚΑΙ ΚΑΤΕΛΑΒΟΝΤΟ ΑΥΤΗΝ"),
    dict(vol=1, red=269, cap="Jos. ix. 1-24", first="Jos 9:1", mid=True, full=280, read="ΠΡΟΣ ΤΩ ΑΝΤΙΛΙΒΑΝΩ ΚΑΙ ΟΙ ΧΕΤΤΑΙΟΙ ΚΑΙ ΟΙ ΑΜΟΡΡΑΙΟΙ ΚΑΙ ΟΙ ΓΕΡΓΕΣΑΙΟΙ ΚΑΙ ΟΙ ΧΑΝΑΝΑΙΟΙ"),
    dict(vol=1, red=270, cap="Jos. ix. 25-x. 8", first="Jos 9:25", mid=False, full=281, read="ΚΑΙ ΕΙΠΑΝ ΠΑΝΤΕΣ ΟΙ ΑΡΧΟΝΤΕΣ ΤΗ ΣΥΝΑΓΩΓΗ ΗΜΕΙΣ ΩΜΟΣΑΜΕΝ ΑΥΤΟΙΣ ΚΝ ΤΟΝ ΘΝ ΙΣΡΑΗΛ"),
    dict(vol=1, red=271, cap="Jos. x. 8-25", first="Jos 10:8", mid=True, full=282, read="ΤΑΣ ΧΕΙΡΑΣ ΣΟΥ ΠΑΡΑΔΕΔΩΚΑ ΑΥΤΟΥΣ ΟΥΧ ΥΠΟΣΤΗΣΕΤΑΙ ΕΞ ΑΥΤΩΝ ΟΥΔΕΙΣ ΕΝΩΠΙΟΝ ΥΜΩΝ"),
    dict(vol=1, red=272, cap="Jos. x. 25-40", first="Jos 10:25", mid=True, full=283, read="ΠΟΛΕΜΕΙΤΕ ΑΥΤΟΥΣ ΚΑΙ ΑΠΕΚΤΕΙΝΕΝ ΑΥΤΟΥΣ ΙΗΣΟΥΣ ΚΑΙ ΕΚΡΕΜΑΣΕΝ ΑΥΤΟΥΣ ΕΠΙ ΠΕΝΤΕ ΞΥΛΩΝ"),
    dict(vol=1, red=273, cap="Jos. x. 41-xi. 16", first="Jos 10:41", mid=False, full=284, read="ΚΑΙ ΑΠΕΚΤΕΙΝΕΝ ΑΥΤΟΥΣ ΙΗΣΟΥΣ ΑΠΟ ΚΑΔΗΣ ΒΑΡΝΗ ΕΩΣ ΓΑΖΗΣ ΠΑΣΑΝ ΤΗΝ ΓΟΣΟΜ", nocheck=True,
         note="Codex Alexandrinus opens 10:41 with words that Swete's text lacks (ΚΑΙ ΑΠΕΚΤΕΙΝΕΝ ΑΥΤΟΥΣ ΙΗΣΟΥΣ); the page begins with this verse, as the captions (x. 40 / x. 41) also show"),
    dict(vol=1, red=274, cap="Jos. xi. 16-xii. 13", first="Jos 11:16", mid=True, full=285, read="ΚΑΙ ΤΗΝ ΠΡΟΣ ΔΥΣΜΑΙΣ ΚΑΙ ΤΟ ΟΡΟΣ ΙΣΡΑΗΛ ΚΑΙ ΤΑ ΤΑΠΕΙΝΑ ΤΑ ΠΡΟΣ ΤΩ ΟΡΕΙ"),
    dict(vol=1, red=275, cap="Jos. xii. 13-xiii. 14", first="Jos 12:13", mid=True, full=286, read="ΒΑΣΙΛΕΑ ΔΑΒΕΙΡ ΒΑΣΙΛΕΑ ΕΡΜΑ ΒΑΣΙΛΕΑ ΓΑΔΕΡ ΒΑΣΙΛΕΑ ΛΕΒΝΑ ΒΑΣΙΛΕΑ ΟΔΟΛΛΑΜ", nocheck=True,
         note="the list of kings in Josh. 12 is written in two narrow columns and its order differs from Swete's; both captions name xii. 13, so the verse is given to both pages"),
    dict(vol=1, red=276, cap="Jos. xiii. 14-xiv. 6", first="Jos 13:14", mid=True, full=287, read="ΥΙΟΙΣ ΙΣΡΑΗΛ ΕΝ ΑΡΑΒΩΘ ΜΩΑΒ ΕΝ ΤΩ ΠΕΡΑΝ ΤΟΥ ΙΟΡΔΑΝΟΥ ΙΕΡΙΧΩ ΚΑΙ ΕΔΩΚΕΝ ΜΩΥΣΗΣ ΤΗ ΦΥΛΗ ΡΟΥΒΗΝ"),
    dict(vol=1, red=277, cap="Jos. xiv. 6-xv. 9", first="Jos 14:6", mid=True, full=288, read="ΠΕΡΙ ΕΜΟΥ ΚΑΙ ΣΟΥ ΕΝ ΚΑΔΗΣ ΒΑΡΝΗ ΤΕΣΣΕΡΑΚΟΝΤΑ ΓΑΡ ΕΤΩΝ ΗΜΗΝ ΟΤΕ ΑΠΕΣΤΕΙΛΕΝ ΜΕ ΜΩΥΣΗΣ"),
    dict(vol=1, red=278, cap="Jos. xv. 9-47", first="Jos 15:9", mid=True, full=289, read="ΟΡΟΥΣ ΕΦΡΩΝ ΚΑΙ ΑΞΕΙ ΤΟ ΟΡΙΟΝ ΕΙΣ ΒΑΑΛ ΑΥΤΗ ΕΣΤΙΝ ΠΟΛΙΣ ΙΑΡΙΜ"),
    dict(vol=1, red=279, cap="(caption not legible in the scan; range bounded by the captions of leaves 278 and 280)", first="Jos 15:48", mid=False, full=290, read="ΚΑΙ ΕΝ ΤΗ ΟΡΕΙΝΗ ΣΑΦΕΙΡ ΚΑΙ ΓΕΘΕΡ ΚΑΙ ΣΩΧΩ ΚΑΙ ΡΕΝΝΑ ΠΟΛΙΣ ΓΡΑΜΜΑΤΩΝ ΑΥΤΗ ΕΣΤΙΝ ΔΑΒΕΙΡ",
         note="the caption under this plate is not legible in the scan; the range is bounded by the captions of leaves 278 (xv. 9-47) and 280 (xvii. 2-xviii. 3), and the first line was read on the plate"),
    dict(vol=1, red=280, cap="Jos. xvii. 2-xviii. 3", first="Jos 17:2", mid=True, full=291, read="ΚΑΙ ΤΟΙΣ ΥΙΟΙΣ ΟΦΕΡ ΟΥΤΟΙ ΑΡΣΕΝΕΣ ΚΑΤΑ ΔΗΜΟΥΣ ΑΥΤΩΝ ΚΑΙ ΤΩ ΣΑΛΦΑΑΔ ΥΙΩ ΟΦΕΡ ΟΥΚ ΗΝ"),
    dict(vol=1, red=281, cap="Jos. xviii. 3-23", first="Jos 18:3", mid=True, full=292, read="ΗΜΙΝ ΚΣ Ο ΘΣ ΤΩΝ ΠΡΩΝ ΗΜΩΝ ΔΟΤΕ ΕΞ ΥΜΩΝ ΤΡΙΣ ΑΝΔΡΑΣ ΕΚ ΦΥΛΗΣ"),
    dict(vol=1, red=282, cap="Jos. xviii. 24-xix. 29", first="Jos 18:24", mid=True, full=293, read="ΚΑΙ ΓΑΒΑΑ ΠΟΛΕΙΣ ΔΩΔΕΚΑ ΚΑΙ ΑΙ ΚΩΜΑΙ ΑΥΤΩΝ ΓΑΒΑΩΝ ΚΑΙ ΡΑΜΑ"),
    dict(vol=1, red=283, cap="Jos. xix. 29-xx. 4", first="Jos 19:29", mid=True, full=294, read="ΚΑΙ ΑΦΕΚ ΚΑΙ ΡΑΩΒ ΠΟΛΕΙΣ ΕΙΚΟΣΙ ΔΥΟ ΑΥΤΗ Η ΚΛΗΡΟΝΟΜΙΑ ΦΥΛΗΣ ΥΙΩΝ ΑΣΗΡ", nocheck=True,
         note="the list of towns in Josh. 19 differs in Codex Alexandrinus; the first line ends 19:29 (ΑΧΖΕΙΦ) and the second begins 19:30 (ΚΑΙ ΑΜΜΑ ΚΑΙ ΑΦΕΚ ΚΑΙ ΡΑΩΒ)"),
    dict(vol=1, red=284, cap="Jos. xx. 4-xxi. 14", first="Jos 20:7", mid=False, full=295, read="ΤΟΝ ΦΟΝΕΥΣΑΝΤΑ ΕΝ ΤΗ ΧΕΙΡΙ ΑΥΤΟΥ ΟΤΙ ΟΥΚ ΕΙΔΩΣ ΕΠΑΤΑΞΕΝ ΤΟΝ ΠΛΗΣΙΟΝ ΑΥΤΟΥ", nocheck=True,
         note="this page begins inside Josh. 20:5, part of a passage (20:4-6) that Codex Alexandrinus contains but Codex Vaticanus, and therefore Swete's Greek, lacks; the first verse of Swete's text on this page is 20:7"),
    dict(vol=1, red=285, cap="Jos. xxi. 14-36", first="Jos 21:14", mid=True, full=296, read="ΚΑΙ ΤΑ ΑΦΩΡΙΣΜΕΝΑ ΤΑ ΠΡΟΣ ΑΥΤΗ ΚΑΙ ΤΗΝ ΔΑΒΕΙΡ ΚΑΙ ΤΑ ΑΦΩΡΙΣΜΕΝΑ", nocheck=True,
         note="the list of Levitical towns in Josh. 21 differs in Codex Alexandrinus from Swete's text; both captions name xxi. 14, so the verse is given to both pages"),
    dict(vol=1, red=286, cap="Jos. xxi. 36-xxii. 7", first="Jos 21:36", mid=True, full=297, read="ΕΝ ΤΗ ΕΡΗΜΩ ΤΗΝ ΜΙΣΩΡ ΚΑΙ ΤΑ ΠΕΡΙΣΠΟΡΙΑ ΑΥΤΗΣ ΚΑΙ ΤΗΝ ΙΑΖΗΡ ΚΑΙ ΤΑ ΠΕΡΙΣΠΟΡΙΑ ΑΥΤΗΣ"),
    dict(vol=1, red=287, cap="Jos. xxii. 7-23", first="Jos 22:7", mid=True, full=298, read="ΙΗΣΟΥΣ ΜΕΤΑ ΤΩΝ ΑΔΕΛΦΩΝ ΑΥΤΩΝ ΠΑΡΑ ΘΑΛΑΣΣΑΝ ΚΑΙ ΗΝΙΚΑ ΕΞΑΠΕΣΤΕΙΛΕΝ ΑΥΤΟΥΣ ΙΗΣΟΥΣ"),
    dict(vol=1, red=288, cap="Jos. xxii. 23-xxiii. 2", first="Jos 22:23", mid=True, full=299, read="ΟΛΟΚΑΥΤΩΜΑΤΩΝ Η ΩΣΤΕ ΠΟΙΗΣΑΙ ΕΠ ΑΥΤΟΥ ΘΥΣΙΑΝ ΣΩΤΗΡΙΟΥ ΚΣ ΑΥΤΟΣ ΕΚΖΗΤΗΣΕΙ"),
    dict(vol=1, red=289, cap="Jos. xxiii. 2-xxiv. 4", first="Jos 23:2", mid=True, full=300, read="ΡΑΙΣ ΥΜΕΙΣ ΔΕ ΕΟΡΑΚΑΤΕ ΠΑΝΤΑ ΟΣΑ ΕΠΟΙΗΣΕΝ ΚΣ Ο ΘΣ ΗΜΩΝ ΠΑΣΙ ΤΟΙΣ ΕΘΝΕΣΙ ΤΟΥΤΟΙΣ"),
    dict(vol=1, red=290, cap="Jos. xxiv. 4-20", first="Jos 24:4", mid=True, full=301, read="ΚΑΙ ΤΟΝ ΗΣΑΥ ΚΑΙ ΕΔΩΚΑ ΤΩ ΗΣΑΥ ΤΟ ΟΡΟΣ ΤΟ ΣΗΕΙΡ ΚΛΗΡΟΝΟΜΙΑΝ ΑΥΤΩ"),
    dict(vol=1, red=291, cap="Jos. xxiv. 20-33", first="Jos 24:20", mid=True, full=302, read="ΕΝΚΑΤΑΛΙΠΗΤΕ ΤΟΝ ΚΝ ΚΑΙ ΛΑΤΡΕΥΣΗΤΕ ΘΕΟΙΣ ΑΛΛΟΤΡΙΟΙΣ ΚΑΙ ΕΠΕΛΘΩΝ ΚΑΚΩΣΕΙ ΥΜΑΣ"),
    dict(vol=1, red=292, cap="Judges i. 1-17", first="Jdg 1:1", mid=False, full=303, read="ΚΑΙ ΕΓΕΝΕΤΟ ΜΕΤΑ ΤΗΝ ΤΕΛΕΥΤΗΝ ΙΗΣΟΥ ΚΑΙ ΕΠΗΡΩΤΩΝ ΟΙ ΥΙΟΙ ΙΣΡΑΗΛ"),
    dict(vol=1, red=293, cap="Judges i. 17-34", first="Jdg 1:17", mid=True, full=304, read="ΤΟΥ ΑΔΕΛΦΟΥ ΑΥΤΟΥ ΚΑΙ ΕΠΑΤΑΞΑΝ ΤΟΝ ΧΑΝΑΝΑΙΟΝ ΤΟΝ ΚΑΤΟΙΚΟΥΝΤΑ ΣΕΦΕΡ"),
    dict(vol=1, red=294, cap="Judges i. 34-ii. 17", first="Jdg 1:34", mid=True, full=305, read="ΟΡΟΣ ΟΤΙ ΟΥΚ ΑΦΗΚΕΝ ΑΥΤΗΝ ΚΑΤΑΒΗΝΑΙ ΕΙΣ ΤΗΝ ΚΟΙΛΑΔΑ ΚΑΙ ΗΡΞΑΤΟ Ο ΑΜΟΡΡΑΙΟΣ"),
    dict(vol=1, red=295, cap="Judges ii. 17-iii. 14", first="Jdg 2:17", mid=True, full=306, read="ΕΠΟΡΕΥΘΗΣΑΝ ΟΙ ΠΑΤΕΡΕΣ ΑΥΤΩΝ ΤΟΥ ΕΙΣΑΚΟΥΕΙΝ ΕΝΤΟΛΑΣ ΚΥ ΟΥΚ ΕΠΟΙΗΣΑΝ ΟΥΤΩΣ"),
    dict(vol=1, red=296, cap="Judges iii. 14-iv. 2", first="Jdg 3:14", mid=True, full=307, read="ΒΑΣΙΛΕΙ ΜΩΑΒ ΕΤΗ ΔΕΚΑ ΟΚΤΩ ΚΑΙ ΕΚΕΚΡΑΞΑΝ ΟΙ ΥΙΟΙ ΙΣΡΑΗΛ ΠΡΟΣ ΚΝ"),
    dict(vol=1, red=297, cap="Judges iv. 2-19", first="Jdg 4:2", mid=True, full=308, read="ΣΙΣΑΡΑ ΚΑΙ ΑΥΤΟΣ ΚΑΤΩΚΕΙ ΕΝ ΑΡΙΣΩΘ ΤΩΝ ΕΘΝΩΝ ΚΑΙ ΕΚΕΚΡΑΞΑΝ"),
    dict(vol=1, red=298, cap="Judges iv. 19-v. 16", first="Jdg 4:19", mid=True, full=309, read="ΟΤΙ ΕΔΙΨΗΣΕΝ ΚΑΙ ΗΝΟΙΞΕΝ ΤΟΝ ΑΣΚΟΝ ΤΟΥ ΓΑΛΑΚΤΟΣ ΚΑΙ ΕΠΟΤΙΣΕΝ ΑΥΤΟΝ"),
    dict(vol=1, red=299, cap="Judges v. 16-vi. 6", first="Jdg 5:16", mid=True, full=310, read="ΣΥΡΙΣΜΟΥ ΕΞΕΓΕΙΡΟΝΤΩΝ ΤΟΥ ΔΙΕΛΘΕΙΝ ΕΙΣ ΤΑ ΤΟΥ ΡΟΥΒΗΝ ΜΕΓΑΛΟΙ ΕΞΙΧΝΙΑΣΜΟΙ ΚΑΡΔΙΑΣ", nocheck=True,
         note="Codex Alexandrinus' text of Judges differs widely from that of Codex Vaticanus, which Swete prints; the opening words were read on the plate and identified in Alexandrinus' wording of this verse"),
    dict(vol=1, red=300, cap="Judges vi. 7-25", first="Jdg 6:7", mid=False, full=311, read="ΚΑΙ ΕΚΕΚΡΑΞΑΝ ΟΙ ΥΙΟΙ ΙΣΡΑΗΛ ΠΡΟΣ ΚΝ ΚΑΙ ΕΓΕΝΕΤΟ ΕΠΕΙ ΕΚΕΚΡΑΞΑΝ ΟΙ ΥΙΟΙ ΙΣΡΑΗΛ ΠΡΟΣ ΚΝ ΠΕΡΙ ΜΑΔΙΑΜ"),
    dict(vol=1, red=301, cap="Judges vi. 25-vii. 2", first="Jdg 6:25", mid=True, full=312, read="ΘΥΣΙΑΣΤΗΡΙΟΝ ΤΟΥ ΒΑΑΛ Ο ΕΣΤΙΝ ΤΟΥ ΠΡΣ ΣΟΥ ΚΑΙ ΤΟ ΑΛΣΟΣ ΤΟ ΕΠ ΑΥΤΟ ΕΚΚΟΨΕΙΣ ΚΑΙ ΟΙΚΟΔΟΜΗΣΕΙΣ ΘΥΣΙΑΣΤΗΡΙΟΝ ΚΩ ΤΩ ΘΩ"),
    dict(vol=1, red=302, cap="Judges vii. 2-15", first="Jdg 7:2", mid=True, full=313, read="ΠΟΛΥΣ Ο ΛΑΟΣ Ο ΜΕΤΑ ΣΟΥ ΩΣΤΕ ΜΗ ΠΑΡΑΔΟΥΝΑΙ ΜΕ ΤΗΝ ΜΑΔΙΑΜ ΕΝ ΧΕΙΡΙ ΑΥΤΩΝ ΜΗΠΟΤΕ ΚΑΥΧΗΣΗΤΑΙ"),
    dict(vol=1, red=303, cap="Judges vii. 16-viii. 7", first="Jdg 7:16", mid=False, full=314, read="ΚΑΙ ΔΙΕΙΛΕΝ ΤΟΥΣ ΤΡΙΑΚΟΣΙΟΥΣ ΑΝΔΡΑΣ ΤΡΕΙΣ ΑΡΧΑΣ ΚΑΙ ΕΔΩΚΕΝ ΚΕΡΑΤΙΝΑΣ ΕΝ ΧΕΙΡΙ ΠΑΝΤΩΝ"),
    dict(vol=1, red=304, cap="Judges viii. 8-25", first="Jdg 8:8", mid=False, full=315, read="ΚΑΙ ΑΝΕΒΗ ΕΚΕΙΘΕΝ ΕΙΣ ΦΑΝΟΥΗΛ ΚΑΙ ΕΛΑΛΗΣΕΝ ΠΡΟΣ ΑΥΤΟΥΣ ΚΑΤΑ ΤΑΥΤΑ ΚΑΙ ΑΠΕΚΡΙΘΗΣΑΝ ΑΥΤΩ ΟΙ ΑΝΔΡΕΣ ΦΑΝΟΥΗΛ"),
    dict(vol=1, red=305, cap="Judges viii. 26-ix. 8", first="Jdg 8:26", mid=False, full=316, read="ΚΑΙ ΕΓΕΝΗΘΗ Ο ΣΤΑΘΜΟΣ ΤΩΝ ΕΝΩΤΙΩΝ ΤΩΝ ΧΡΥΣΩΝ ΩΝ ΗΤΗΣΑΤΟ"),
    dict(vol=1, red=306, cap="Judges ix. 9-28", first="Jdg 9:9", mid=False, full=317, read="ΚΑΙ ΕΙΠΕΝ ΑΥΤΟΙΣ Η ΕΛΑΙΑ ΑΦΕΙΣΑ ΤΗΝ ΠΙΟΤΗΤΑ ΜΟΥ ΗΝ ΕΝ ΕΜΟΙ ΕΔΟΞΑΣΕΝ Ο ΘΣ ΚΑΙ ΑΝΘΡΩΠΟΙ"),
    dict(vol=1, red=307, cap="Judges ix. 29-49", first="Jdg 9:29", mid=False, full=318, read="ΚΑΙ ΤΙΣ ΔΩΗ ΤΟΝ ΛΑΟΝ ΤΟΥΤΟΝ ΕΝ ΧΕΙΡΙ ΜΟΥ ΚΑΙ ΜΕΤΑΣΤΗΣΩ ΤΟΝ ΑΒΙΜΕΛΕΧ"),
    dict(vol=1, red=308, cap="Judges ix. 49-x. 13", first="Jdg 9:49", mid=True, full=319, read="ΚΑΙ ΕΠΕΘΗΚΑΝ ΕΠΙ ΤΟ ΟΧΥΡΩΜΑ ΚΑΙ ΕΝΕΠΡΗΣΑΝ ΕΠ ΑΥΤΟΥΣ ΤΟ ΟΧΥΡΩΜΑ ΕΝ ΠΥΡΙ ΚΑΙ ΑΠΕΘΑΝΟΝ ΠΑΝΤΕΣ ΟΙ ΑΝΔΡΕΣ ΠΥΡΓΟΥ", nocheck=True,
         note="Codex Alexandrinus' text of Judges differs widely from that of Codex Vaticanus, which Swete prints; the opening words were read on the plate and identified in Alexandrinus' wording of this verse"),
    dict(vol=1, red=309, cap="Judges x. 13-xi. 16", first="Jdg 10:13", mid=True, full=320, read="ΜΕ ΚΑΙ ΕΛΑΤΡΕΥΣΑΤΕ ΘΕΟΙΣ ΕΤΕΡΟΙΣ ΔΙΑ ΤΟΥΤΟ ΟΥ ΠΡΟΣΘΗΣΩ ΤΟΥ ΣΩΣΑΙ ΥΜΑΣ ΒΑΔΙΖΕΤΕ ΚΑΙ ΒΟΑΤΕ ΠΡΟΣ ΤΟΥΣ ΘΕΟΥΣ"),
    dict(vol=1, red=310, cap="Judges xi. 16-34", first="Jdg 11:16", mid=True, full=321, read="ΕΠΟΡΕΥΘΗ ΙΣΡΑΗΛ ΕΝ ΤΗ ΕΡΗΜΩ ΕΩΣ ΘΑΛΑΣΣΗΣ ΕΡΥΘΡΑΣ ΚΑΙ ΗΛΘΕΝ ΕΩΣ ΚΑΔΗΣ ΚΑΙ ΕΞΑΠΕΣΤΕΙΛΕΝ ΙΣΡΑΗΛ ΑΓΓΕΛΟΥΣ"),
    dict(vol=1, red=311, cap="Judges xi. 34-xii. 12", first="Jdg 11:34", mid=True, full=322, read="ΜΟΝΟΓΕΝΗΣ ΑΥΤΩ ΑΓΑΠΗΤΗ ΚΑΙ ΟΥΚ ΗΝ ΑΥΤΩ ΠΛΗΝ ΑΥΤΗΣ ΥΙΟΣ Η ΘΥΓΑΤΗΡ ΚΑΙ ΕΓΕΝΕΤΟ ΗΝΙΚΑ ΕΙΔΕΝ ΑΥΤΗΝ", nocheck=True,
         note="Codex Alexandrinus' text of Judges differs widely from that of Codex Vaticanus, which Swete prints; the opening words were read on the plate and identified in Alexandrinus' wording of this verse"),
    dict(vol=1, red=312, cap="Judges xii. 13-xiii. 19", first="Jdg 12:13", mid=False, full=323, read="ΚΑΙ ΕΚΡΙΝΕΝ ΜΕΤ ΑΥΤΟΝ ΤΟΝ ΙΣΡΑΗΛ ΑΒΔΩΝ ΥΙΟΣ ΕΛΛΗΛ Ο ΦΡΑΘΩΝΙΤΗΣ"),
    dict(vol=1, red=313, cap="Judges xiii. 19-xiv. 12", first="Jdg 13:19", mid=True, full=324, read="ΤΩΝ ΑΙΓΩΝ ΚΑΙ ΤΗΝ ΘΥΣΙΑΝ ΚΑΙ ΑΝΗΝΕΓΚΕΝ ΕΠΙ ΤΗΝ ΠΕΤΡΑΝ ΤΩ ΚΩ ΤΩ ΘΑΥΜΑΣΤΑ ΠΟΙΟΥΝΤΙ ΚΩ"),
    dict(vol=1, red=314, cap="Judges xiv. 12-xv. 7", first="Jdg 14:12", mid=True, full=325, read="ΑΠΑΓΓΕΙΛΗΤΕ ΜΟΙ ΤΟ ΠΡΟΒΛΗΜΑ ΕΝ ΤΑΙΣ ΕΠΤΑ ΗΜΕΡΑΙΣ ΤΟΥ ΠΟΤΟΥ ΚΑΙ ΕΥΡΗΤΕ ΔΩΣΩ ΥΜΙΝ ΤΡΙΑΚΟΝΤΑ ΣΙΝΔΟΝΑΣ"),
    dict(vol=1, red=315, cap="Judges xv. 8-xvi. 4", first="Jdg 15:7", mid=True, full=326, read="ΚΑΙ ΕΚΑΣΤΟΥ ΥΜΩΝ ΠΟΙΗΣΟΜΑΙ ΚΑΙ ΕΠΑΤΑΞΕΝ ΑΥΤΟΥΣ ΚΝΗΜΗΝ ΕΠΙ ΜΗΡΟΝ ΠΛΗΓΗΝ ΜΕΓΑΛΗΝ", nocheck=True,
         note="the caption begins at xv. 8, but the first line of the page holds the last words of 15:7 in Codex Alexandrinus' wording (ΚΑΙ ΕΚΑΣΤΟΥ ΥΜΩΝ ΠΟΙΗΣΟΜΑΙ), which differs from Swete's; the second line begins 15:8"),
    dict(vol=1, red=316, cap="Judges xvi. 4-18", first="Jdg 16:4", mid=True, full=327, read="ΕΠΙ ΤΟΥ ΧΕΙΜΑΡΡΟΥ ΣΩΡΗΧ ΚΑΙ ΟΝΟΜΑ ΑΥΤΗ ΔΑΛΙΛΑ ΚΑΙ ΑΝΕΒΗΣΑΝ ΠΡΟΣ ΑΥΤΗΝ ΟΙ ΣΑΤΡΑΠΑΙ ΤΩΝ ΑΛΛΟΦΥΛΩΝ", nocheck=True,
         note="Codex Alexandrinus' text of Judges differs widely from that of Codex Vaticanus, which Swete prints; the opening words were read on the plate and identified in Alexandrinus' wording of this verse"),
    dict(vol=1, red=317, cap="Judges xvi. 18-xvii. 3", first="Jdg 16:18", mid=True, full=328, read="ΧΕΡΣΙΝ ΑΥΤΩΝ ΚΑΙ ΕΚΟΙΜΙΣΕΝ ΑΥΤΟΝ ΔΑΛΙΛΑ ΕΠΙ ΤΑ ΓΟΝΑΤΑ ΑΥΤΗΣ ΚΑΙ ΕΚΑΛΕΣΕΝ ΤΟΝ ΚΟΥΡΕΑ"),
    dict(vol=1, red=318, cap="Judges xvii. 3-xviii. 9", first="Jdg 17:3", mid=True, full=329, read="ΤΩ ΚΩ ΕΚ ΧΕΙΡΟΣ ΜΟΥ ΚΑΤΑ ΜΟΝΑΣ ΤΟΥ ΥΙΟΥ ΜΟΥ ΤΟΥ ΠΟΙΗΣΑΙ ΓΛΥΠΤΟΝ ΚΑΙ ΧΩΝΕΥΤΟΝ ΚΑΙ ΝΥΝ ΕΠΙΣΤΡΕΨΩ ΑΥΤΟ ΣΟΙ", nocheck=True,
         note="Codex Alexandrinus' text of Judges differs widely from that of Codex Vaticanus, which Swete prints; the opening words were read on the plate and identified in Alexandrinus' wording of this verse"),
    dict(vol=1, red=319, cap="Judges xviii. 9-26", first="Jdg 18:9", mid=True, full=330, read="ΚΑΙ ΑΝΑΒΩΜΕΝ ΕΠ ΑΥΤΗΝ ΟΤΙ ΕΙΣΗΛΘΑΜΕΝ ΚΑΙ ΕΝΕΠΕΡΙΕΠΑΤΗΣΑΜΕΝ ΕΝ ΤΗ ΓΗ ΕΩΣ ΛΑΙΣΑ ΚΑΙ ΕΙΔΟΜΕΝ ΤΟΝ ΛΑΟΝ", nocheck=True,
         note="Codex Alexandrinus' text of Judges differs widely from that of Codex Vaticanus, which Swete prints; the opening words were read on the plate and identified in Alexandrinus' wording of this verse"),
    dict(vol=1, red=320, cap="Judges xviii. 26-xix. 11", first="Jdg 18:26", mid=True, full=331, read="ΕΙΣ ΤΟΝ ΟΙΚΟΝ ΑΥΤΟΥ ΚΑΙ ΑΥΤΟΙ ΕΛΑΒΟΝ Ο ΕΠΟΙΗΣΕΝ ΜΕΙΧΑ ΚΑΙ ΤΟΝ ΙΕΡΕΑ ΟΣ ΗΝ ΑΥΤΩ ΚΑΙ ΗΛΘΟΝ ΕΩΣ ΛΑΙΣΑ"),
    dict(vol=1, red=321, cap="Judges xix. 11-28", first="Jdg 19:11", mid=True, full=332, read="ΕΝ ΑΥΤΗ ΚΑΙ ΕΙΠΕΝ Ο ΚΣ ΑΥΤΟΥ ΠΡΟΣ ΑΥΤΟΝ ΟΥ ΜΗ ΕΚΚΛΙΝΩ ΕΙΣ ΠΟΛΙΝ ΑΛΛΟΤΡΙΟΥ Η ΟΥΚ ΕΣΤΙΝ ΕΚ ΤΩΝ ΥΙΩΝ ΙΣΡΑΗΛ"),
    dict(vol=1, red=322, cap="Judges xix. 28-xx. 16", first="Jdg 19:28", mid=True, full=333, read="ΚΑΙ ΑΝΕΛΑΒΕΝ ΑΥΤΗΝ ΕΠΙ ΤΟ ΥΠΟΖΥΓΙΟΝ ΚΑΙ ΑΝΕΣΤΗ Ο ΑΝΗΡ ΚΑΙ ΑΠΗΛΘΕΝ ΕΙΣ ΤΟΝ ΤΟΠΟΝ ΑΥΤΟΥ ΚΑΙ ΗΛΘΕΝ ΕΙΣ ΤΟΝ ΟΙΚΟΝ ΑΥΤΟΥ"),
    dict(vol=1, red=323, cap="Judges xx. 16-35", first="Jdg 20:16", mid=True, full=334, read="ΑΜΦΟΤΕΡΟΔΕΞΙΟΙ ΠΑΝΤΕΣ ΟΥΤΟΙ ΣΦΕΝΔΟΝΗΤΑΙ ΒΑΛΛΟΝΤΕΣ ΛΙΘΟΥΣ ΠΡΟΣ ΤΗΝ ΤΡΙΧΑ ΚΑΙ ΟΥ ΔΙΑΜΑΡΤΑΝΟΝΤΕΣ"),
    dict(vol=1, red=324, cap="Judges xx. 35-xxi. 7", first="Jdg 20:35", mid=True, full=335, read="ΟΙ ΥΙΟΙ ΙΣΡΑΗΛ ΕΝ ΤΩ ΒΕΝΙΑΜΕΙΝ ΕΝ ΤΗ ΗΜΕΡΑ ΕΚΕΙΝΗ ΕΙΚΟΣΙ ΚΑΙ ΠΕΝΤΕ ΧΙΛΙΑΔΑΣ ΚΑΙ ΕΚΑΤΟΝ ΑΝΔΡΑΣ"),
    dict(vol=1, red=325, cap="Judges xxi. 8-25", first="Jdg 21:8", mid=False, full=336, read="ΚΑΙ ΕΙΠΑΝ ΤΙΣ ΜΙΑ ΤΩΝ ΦΥΛΩΝ ΙΣΡΑΗΛ ΗΤΙΣ ΟΥΚ ΑΝΕΒΗ ΠΡΟΣ ΚΝ ΕΙΣ ΜΑΣΣΗΦΑ ΚΑΙ ΙΔΟΥ ΟΥΚ ΗΛΘΕΝ ΑΝΗΡ ΕΙΣ ΤΗΝ ΠΑΡΕΜΒΟΛΗΝ"),
    dict(vol=1, red=326, cap="Ruth i. 1-20", first="Rut 1:1", mid=False, full=337, read="ΚΑΙ ΕΓΕΝΕΤΟ ΕΝ ΤΑΙΣ ΗΜΕΡΑΙΣ ΕΝ ΤΩ ΚΡΙΝΕΙΝ ΤΟΥΣ ΚΡΙΤΑΣ ΚΑΙ ΕΓΕΝΕΤΟ ΛΙΜΟΣ ΕΝ ΤΗ ΓΗ ΚΑΙ ΕΠΟΡΕΥΘΗ ΑΝΗΡ", nocheck=True,
         note="the page begins at Ruth 1:1, which Codex Alexandrinus opens ΚΑΙ ΕΓΕΝΕΤΟ ΕΝ ΤΑΙΣ ΗΜΕΡΑΙΣ ΕΝ ΤΩ ΚΡΙΝΕΙΝ, with words that Swete's text lacks"),
    dict(vol=1, red=327, cap="Ruth i. 20-ii. 16", first="Rut 1:20", mid=True, full=338, read="ΝΩΕΜΕΙΝ ΚΑΛΕΣΑΤΕ ΜΕ ΠΙΚΡΑΝ ΟΤΙ ΕΠΙΚΡΑΝΘΗ ΕΝ ΕΜΟΙ Ο ΙΚΑΝΟΣ ΣΦΟΔΡΑ ΕΓΩ ΠΛΗΡΗΣ ΕΠΟΡΕΥΘΗΝ"),
    dict(vol=1, red=328, cap="Ruth ii. 16-iii. 14", first="Rut 2:16", mid=True, full=339, read="ΚΑΙ ΑΦΗΣΕΤΕ ΚΑΙ ΣΥΛΛΕΞΕΙ ΚΑΙ ΟΥΚ ΕΠΙΤΙΜΗΣΕΤΑΙ ΑΥΤΗ ΚΑΙ ΣΥΝΕΛΕΞΕΝ ΕΝ ΤΩ ΑΓΡΩ ΕΩΣ ΕΣΠΕΡΑΣ"),
    dict(vol=1, red=329, cap="Ruth iii. 14-iv. 11", first="Rut 3:14", mid=True, full=340, read="ΠΡΟΣ ΠΟΔΩΝ ΑΥΤΟΥ ΕΩΣ ΠΡΩΙ Η ΔΕ ΑΝΕΣΤΗ ΠΡΟ ΤΟΥ ΕΠΙΓΝΩΝΑΙ ΑΝΔΡΑ ΤΟΝ ΠΛΗΣΙΟΝ ΑΥΤΟΥ"),
    dict(vol=1, red=330, cap="Ruth iv. 11-22", first="Rut 4:11", mid=True, full=341, read="ΚΑΙ ΕΣΤΑΙ ΟΝΟΜΑ ΕΝ ΒΗΘΛΕΕΜ ΚΑΙ ΓΕΝΟΙΤΟ Ο ΟΙΚΟΣ ΣΟΥ ΩΣ Ο ΟΙΚΟΣ ΦΑΡΕΣ", last="Rut 4:22"),
]

# Where A breaks off in Genesis (Swete marks the break and the resumption; the
# lower part of fol. 8 is torn away, checked on the plates of fol. 8r and 8v).
# Word ids of Swete's begin/break signs: words strictly between are not in A.
A_LACUNAE = [(7229, 7299), (7466, 7553), (7715, 7785), (7946, 8028)]
# Swete's text is that of A up to this word id (Gen. 46:28 "...καθ' Ἡρώων"), then B.
A_TEXT_END_WORD = 30073

# Swete's digital text joins some verses that Brenton (and Swete's own page)
# divide: (book, chapter, verse, split-before text, new (chapter, verse) for the first part)
RESEGMENT = [
    ("Gen", 3, 1, "Ὁ δὲ ὄφις", (2, 25)),
    ("Gen", 6, 1, "Καὶ ἐγένετο ἡνίκα", (5, 32)),
]
# Verse ranges inside which the two texts divide or order the material
# differently; no section boundary may fall inside them (book, chapter, first, last).
NO_CUT = [("Gen", 31, 43, 55), ("Gen", 35, 20, 23), ("Gen", 47, 3, 7)]

NOMINA = {"ΘΣ": "ΘΕΟΣ", "ΘΥ": "ΘΕΟΥ", "ΘΩ": "ΘΕΩ", "ΘΝ": "ΘΕΟΝ", "ΚΣ": "ΚΥΡΙΟΣ", "ΚΥ": "ΚΥΡΙΟΥ",
          "ΚΩ": "ΚΥΡΙΩ", "ΚΝ": "ΚΥΡΙΟΝ", "ΠΡΣ": "ΠΑΤΡΟΣ", "ΠΗΡ": "ΠΑΤΗΡ", "ΠΡΑ": "ΠΑΤΕΡΑ",
          "ΑΝΟΣ": "ΑΝΘΡΩΠΟΣ", "ΑΝΩΝ": "ΑΝΘΡΩΠΩΝ", "ΑΝΟΝ": "ΑΝΘΡΩΠΟΝ", "ΙΗΛ": "ΙΣΡΑΗΛ", "ΙΛΗΜ": "ΙΕΡΟΥΣΑΛΗΜ"}


# ---------------------------------------------------------------------------
# Texts
# ---------------------------------------------------------------------------
_sw = {}


def swete():
    """{'Gen': [(c, v, text_html, first_word_id, last_word_id)], ...} in Swete order."""
    if _sw:
        return _sw
    vers = [l.rstrip("\n").split("\t") for l in open(SRC / "00-Swete_versification.csv", encoding="utf-8")]
    words = {}
    for l in open(SRC / "01-Swete_word_with_punctuations.csv", encoding="utf-8"):
        a, b = l.rstrip("\n").split("\t", 1)
        words[int(a)] = unicodedata.normalize("NFC", b)
    starts = [(int(w), ref) for w, ref in vers]
    maxw = max(words) + 1
    lac_inside = set()
    for s, e in A_LACUNAE:
        lac_inside.update(range(s + 1, e))
    for i, (w, ref) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else maxw
        bk, cv = ref.split(".", 1)
        c, v = (int(x) for x in cv.split(":"))
        toks, in_lac = [], False
        raw = " ".join(re.sub(r"[⸂⸃⸆\[\]]", "", words.get(k, "")) for k in range(w, end)).split()
        rawlen = len(" ".join(raw))
        for k in range(w, end):
            t = words.get(k)
            if t is None:
                continue
            if bk == "Gen" and k in lac_inside:
                if not in_lac:
                    toks.append('<span class="lacuna">[…lost in A…]</span>')
                    in_lac = True
                continue
            in_lac = False
            t = re.sub(r"[⸂⸃⸆]", "", t)
            if t:
                toks.append(t)
        html = " ".join(toks).strip()
        _sw.setdefault(bk, []).append([c, v, html, w, end - 1, rawlen])
    # re-segment joined verses
    for bk, c, v, marker, (nc, nv) in RESEGMENT:
        rows = _sw[bk]
        for i, r in enumerate(rows):
            if r[0] == c and r[1] == v:
                j = r[2].find(unicodedata.normalize("NFC", marker))
                assert j > 0, (bk, c, v, marker)
                first, rest = r[2][:j].strip(), r[2][j:].strip()
                rows[i] = [c, v, rest, r[3], r[4], len(rest)]
                rows.insert(i, [nc, nv, first, r[3], r[4], len(first)])
                break
    return _sw


def verse_text(bk, c, v):
    for r in swete()[bk]:
        if r[0] == c and r[1] == v:
            return r[2]
    return None


def verse_list(bk):
    """Ordered [(c, v)] of verses with Greek text in Swete."""
    return [(r[0], r[1]) for r in swete()[bk] if r[2].strip()]


def is_a_text(bk, c, v):
    """True when Swete's text of this verse is that of Codex A (Gen. 1:1-46:28)."""
    if bk != "Gen":
        return False
    for r in swete()[bk]:
        if r[0] == c and r[1] == v:
            return r[4] <= A_TEXT_END_WORD
    return False


_br = {}


def brenton(fname):
    """{chapter: {verse: text}}; '50a'-style sub-verses are appended to their verse."""
    if fname in _br:
        return _br[fname]
    out, ch = {}, 0
    for line in open(BRENTON / fname, encoding="utf-8"):
        m = re.match(r"\\c (\d+)", line)
        if m:
            ch = int(m.group(1))
            out.setdefault(ch, {})
            continue
        parts = re.split(r"\\v (\d+)([a-z]?)\s*", line)
        for i in range(1, len(parts), 3):
            v = int(parts[i])
            t = parts[i + 2]
            t = re.sub(r"\\f\s.*?\\f\*", "", t)
            t = re.sub(r"\\x\s.*?\\x\*", "", t)
            t = re.sub(r"\\[a-z]+\d?\*?\s?", " ", t).strip()
            t = re.sub(r"\s+", " ", t)
            t = re.sub(r"\s+([,.;:!?])", r"\1", t)
            if t:
                prev = out.setdefault(ch, {}).get(v, "")
                out[ch][v] = (prev + " " + t).strip()
    _br[fname] = out
    return out



GR2LAT = str.maketrans({"α": "a", "β": "b", "γ": "g", "δ": "d", "ε": "e", "ζ": "z", "η": "e", "θ": "t", "ι": "i",
                        "κ": "k", "λ": "l", "μ": "m", "ν": "n", "ξ": "x", "ο": "o", "π": "p", "ρ": "r", "σ": "s",
                        "ς": "s", "τ": "t", "υ": "u", "φ": "f", "χ": "k", "ψ": "s", "ω": "o"})
NAME_STOP = {"the", "and", "lord", "god", "i", "o", "he", "behold", "thou", "ye", "let", "if", "for", "but",
             "now", "then", "this", "these", "what", "who", "why", "when", "as", "my", "a", "in", "is", "do",
             "go", "come", "not", "be", "we", "they", "there", "so", "how", "that", "take", "give", "say", "see"}


def _skel(w):
    """Consonant skeleton of a transliterated name, for loose matching across Greek and English."""
    w = w.lower().replace("ph", "f").replace("th", "t").replace("ch", "k").replace("c", "k").replace("j", "i")
    w = re.sub(r"[^a-z]", "", w)
    w = re.sub(r"[aeiouyhw]", "", w)
    w = re.sub(r"(.)\1+", r"\1", w)
    return w[:4]


def greek_names(html):
    t = re.sub(r"<[^>]+>", " ", html or "")
    toks = re.findall(r"[\w\u0370-\u03ff\u1f00-\u1fff]+", t)
    out = set()
    for i, w in enumerate(toks):
        if i == 0 or not w[0].isupper():
            continue
        base = "".join(ch for ch in unicodedata.normalize("NFD", w) if unicodedata.category(ch) != "Mn").lower()
        if base in ("κυριος", "κυριου", "κυριω", "κυριον", "κυριε", "θεος"):
            continue
        sk = _skel(base.translate(GR2LAT))
        if len(sk) >= 2:
            out.add(sk)
    return out


def english_names(text):
    toks = re.findall(r"[A-Za-z]+", text or "")
    out = set()
    for i, w in enumerate(toks):
        if i == 0 or not w[0].isupper() or w.lower() in NAME_STOP:
            continue
        sk = _skel(w)
        if len(sk) >= 2:
            out.add(sk)
    return out


# A small Greek -> English list of distinctive words (Greek stems without accents, English stems),
# used only as a weak signal for pairing verses whose numbering differs between Swete and Brenton.
LEXICON = [
    (("γυναι", "γυνη"), ("wife", "wive", "woman", "women")), (("πατρ", "πατηρ", "πατερ"), ("father",)),
    (("μητρ", "μητηρ", "μητερ"), ("mother",)), (("θυγατ",), ("daughter",)), (("αδελφ",), ("brother", "sister", "brethren")),
    (("βασιλε", "βασιλι"), ("king",)), (("ονομα",), ("name",)), (("ιερευ", "ιερεα", "ιερεω", "ιερει"), ("priest",)),
    (("θυσιαστηρ",), ("altar",)), (("ολοκαυτ",), ("burnt", "whole")), (("αρτο", "αρτω", "αρτου"), ("bread", "loaf", "loave")),
    (("υδωρ", "υδατ"), ("water",)), (("πολι", "πολεω", "πολεσ"), ("city", "cities")), (("ποταμ",), ("river",)),
    (("θαλασσ",), ("sea",)), (("χρυσ",), ("gold",)), (("αργυρ",), ("silver", "money")), (("χαλκ",), ("brass", "bronze")),
    (("λιθ",), ("stone",)), (("πυρ", "πυρι", "πυρος"), ("fire",)), (("αιμα",), ("blood",)), (("σαρκ", "σαρξ"), ("flesh",)),
    (("καρδι",), ("heart",)), (("χειρ", "χερσ"), ("hand",)), (("οφθαλμ",), ("eye",)), (("κεφαλ",), ("head",)),
    (("προβατ",), ("sheep", "flock")), (("μοσχ",), ("calf", "calve", "bullock")), (("χιμαρ", "αιγων", "αιγα"), ("goat", "kid")),
    (("κριο", "κριου", "κριω"), ("ram",)), (("αμνο", "αμνου", "αμνω", "αμναδ"), ("lamb",)), (("ιππ",), ("horse",)),
    (("αρμα",), ("chariot",)), (("ρομφαι", "μαχαιρ"), ("sword",)), (("πολεμ",), ("war", "battle", "fight")),
    (("σκην",), ("tabernacle", "tent")), (("κιβωτ",), ("ark",)), (("νεφελ",), ("cloud",)), (("αγγελ",), ("angel", "messenger")),
    (("νομο", "νομου", "νομω", "νομον"), ("law",)), (("διαθηκ",), ("covenant",)), (("δωδεκα",), ("twelve",)),
    (("εκατον",), ("hundred",)), (("χιλι",), ("thousand",)), (("πεντηκοντ",), ("fifty",)), (("τεσσερακοντ", "τεσσαρακοντ"), ("forty",)),
    (("τριακοντ",), ("thirty",)), (("εικοσι",), ("twenty",)), (("επτα",), ("seven",)), (("ταυρ", "βοων", "βοας", "βουν"), ("ox", "oxen", "bull", "cattle", "herd")),
    (("εκκλησι",), ("assembly", "congregation")), (("συναγωγ",), ("congregation", "synagogue", "assembly")),
    (("ορει", "ορος", "ορους"), ("mountain", "mount")), (("ερημ",), ("wilderness", "desert")), (("ξυλ",), ("wood", "tree", "timber")),
    (("ελαι",), ("oil", "olive")), (("οιν",), ("wine",)), (("σαββατ",), ("sabbath",)), (("ημερ",), ("day",)),
    (("ενιαυτ", "ετους", "ετη", "ετων"), ("year",)), (("αγρ",), ("field",)), (("δουλ", "παιδισκ"), ("servant", "bondm", "maid")),
]


def _plain(w):
    return "".join(ch for ch in unicodedata.normalize("NFD", w) if unicodedata.category(ch) != "Mn").lower()


def greek_words(html):
    toks = [_plain(w) for w in re.findall(r"[\u0370-\u03ff\u1f00-\u1fff]+", re.sub(r"<[^>]+>", " ", html or ""))]
    out = set()
    for i, (gs, es) in enumerate(LEXICON):
        if any(t.startswith(g) for t in toks for g in gs):
            out.add(f"#{i}")
    return out


def english_words(text):
    toks = [w.lower() for w in re.findall(r"[A-Za-z]+", text or "")]
    out = set()
    for i, (gs, es) in enumerate(LEXICON):
        if any(t.startswith(e) for t in toks for e in es):
            out.add(f"#{i}")
    return out


_al = {}


def align(code, fname, band=90):
    """Length-based alignment (Gale-Church style) of Swete's verses with Brenton's
    verses for one book. Both follow the order of the Greek text; only the
    numbering and the verse division differ. Returns a list of beads
    ([(c, v) Swete], [(c, v) Brenton]); identical numbers are preferred."""
    if (code, fname) in _al:
        return _al[(code, fname)]
    S = [(r[0], r[1], r[5]) for r in swete()[code] if r[2].strip()]
    br = brenton(fname)
    B = [(c, v, len(t)) for c in sorted(br) for v, t in sorted(br[c].items())]
    SN = [greek_names(verse_text(code, c, v)) | greek_words(verse_text(code, c, v)) for (c, v, _) in S]
    BN = [english_names(br[c][v]) | english_words(br[c][v]) for (c, v, _) in B]
    k = sum(x[2] for x in B) / sum(x[2] for x in S)
    n, m = len(S), len(B)
    beads = [(1, 1, 0.0), (1, 0, 4.5), (0, 1, 4.5), (2, 1, 2.2), (1, 2, 2.2), (2, 2, 3.6)]
    beads += [(n, 1, 3.4 + 0.3 * n) for n in range(3, 9)] + [(1, n, 3.4 + 0.3 * n) for n in range(3, 9)]
    D = {(0, 0): (0.0, None)}

    def cost(i0, i1, j0, j1, pen):
        a = sum(S[x][2] for x in range(i0, i1))
        b = sum(B[x][2] for x in range(j0, j1))
        c = pen + 6.0 * (math.log((b + 15) / (a * k + 15))) ** 2
        if i1 - i0 == 1 and j1 - j0 == 1 and S[i0][:2] == B[j0][:2]:
            c -= 0.6
        gn = set().union(*(SN[x] for x in range(i0, i1))) if i1 > i0 else set()
        en = set().union(*(BN[x] for x in range(j0, j1))) if j1 > j0 else set()
        if gn or en:
            # proper names shared by both sides pull a pairing together; names on one side only push it apart
            c -= 1.0 * len(gn & en) - 0.35 * len(gn ^ en)
        return c

    for i in range(n + 1):
        jlo, jhi = max(0, int(i * m / n) - band), min(m, int(i * m / n) + band)
        for j in range(jlo, jhi + 1):
            if (i, j) == (0, 0):
                continue
            best = (float("inf"), None)
            for di, dj, pen in beads:
                pi, pj = i - di, j - dj
                if pi < 0 or pj < 0 or (pi, pj) not in D:
                    continue
                c = D[(pi, pj)][0] + cost(pi, i, pj, j, pen)
                if c < best[0]:
                    best = (c, (pi, pj))
            if best[1] is not None:
                D[(i, j)] = best
    out, i, j = [], n, m
    while (i, j) != (0, 0):
        pi, pj = D[(i, j)][1]
        out.append(([S[x][:2] for x in range(pi, i)], [B[x][:2] for x in range(pj, j)]))
        i, j = pi, pj
    out.reverse()
    _al[(code, fname)] = out
    return out


def chapter_beads(code, fname, ch):
    """Beads belonging to Swete chapter ch (a Brenton-only bead goes with the
    Swete verse before it)."""
    res, last_ch = [], None
    for sv, bv in align(code, fname):
        c = sv[0][0] if sv else last_ch
        if sv:
            last_ch = sv[-1][0]
        if c == ch:
            res.append((sv, bv))
    return res


# ---------------------------------------------------------------------------
# Page table -> verse coverage
# ---------------------------------------------------------------------------
def parse_ref(s):
    bk, cv = s.split(" ")
    c, v = cv.split(":")
    return bk, int(c), int(v)


def global_verses():
    out = []
    for b in ORDER:
        code = BOOKS[b][0]
        out += [(code, c, v) for c, v in verse_list(code)]
    return out


def page_coverage():
    """For each page row add 'verses': [(bk, c, v), ...] it carries."""
    gv = global_verses()
    idx = {x: i for i, x in enumerate(gv)}
    for i, p in enumerate(PAGES):
        a = idx[parse_ref(p["first"])]
        if i + 1 < len(PAGES):
            n = PAGES[i + 1]
            b = idx[parse_ref(n["first"])]
            if not n["mid"]:
                b -= 1
        else:
            b = idx[parse_ref(p["last"])] if p.get("last") else a
        p["verses"] = gv[a:b + 1] + [parse_ref(x) for x in p.get("extra", [])]
        p["folio"] = folio(p)
    # the final page of the table is only used for its start (it bounds the previous page)
    return PAGES


def folio(p):
    n = p["red"] - 9
    return f"{n // 2:03d}{'r' if n % 2 == 0 else 'v'}"


def folio_label(p):
    f = p.get("folio") or folio(p)
    return f"fol. {int(f[:3])}{f[3]}"


# ---------------------------------------------------------------------------
# Images
# ---------------------------------------------------------------------------
def ia_url(item, prefix, leaf):
    inner = f"{prefix}_jp2/{prefix}_{leaf:04d}.jp2"
    return (f"https://archive.org/download/{item}/{urllib.parse.quote(prefix)}_jp2.zip/"
            f"{urllib.parse.quote(inner, safe='')}&ext=jpg")


def fetch(url, dest):
    if dest.exists() and dest.stat().st_size > 20000:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    for t in range(5):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=180)
            d = r.read()
            r.close()
            if len(d) > 20000:
                dest.write_bytes(d)
                return dest
        except Exception:  # noqa: BLE001
            time.sleep(3 * (t + 1))
    raise RuntimeError(f"download failed: {url}")


def full_leaf_path(leaf):
    return fetch(ia_url(*IA_FULL, leaf), CACHE / "full" / f"{leaf:04d}.jpg")


def red_leaf_path(vol, leaf):
    item, prefix = IA_RED[vol]
    return fetch(ia_url(item, prefix, leaf), CACHE / f"v{vol}" / f"{leaf:04d}.jpg")


def scan_rel(p):
    return f"{KEY}/lxxa-f{p['folio']}.jpg"


def produce_scan(p):
    dest = SCANS / scan_rel(p)
    if dest.exists() and dest.stat().st_size > 10000:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    if p["full"] is not None:
        im = Image.open(full_leaf_path(p["full"])).convert("L")
        # trim the black photographic background around the mounted plate
        bw = im.point(lambda x: 255 if x > 70 else 0)
        box = bw.getbbox()
        if box:
            im = im.crop(box)
        im.thumbnail((2000, 2400), Image.LANCZOS)
    else:
        im = Image.open(red_leaf_path(p["vol"], p["red"])).convert("L")
    im.save(dest, "JPEG", quality=84, optimize=True)
    return dest


# ---------------------------------------------------------------------------
# Page-table check: the words read on each plate must occur in the Greek of the
# first verse (start or inside, as recorded) or the verse after it.
# ---------------------------------------------------------------------------
def norm(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = s.upper().replace("Σ", "Σ").replace("ς", "Σ")
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"[^Α-Ω]", "", s)


def norm_read(s):
    words = [NOMINA.get(w, w) for w in s.split()]
    return norm(" ".join(words))


def best_match(needle, hay):
    """(ratio, position) of the best fuzzy match of needle inside hay."""
    n = len(needle)
    best = (0.0, -1)
    if n == 0 or not hay:
        return best
    for i in range(0, max(1, len(hay) - n + 1)):
        r = difflib.SequenceMatcher(None, needle, hay[i:i + n], autojunk=False).ratio()
        if r > best[0]:
            best = (r, i)
    return best


def check_pages(verbose=True):
    gv = global_verses()
    idx = {x: i for i, x in enumerate(gv)}
    bad = 0
    for p in PAGES:
        bk, c, v = parse_ref(p["first"])
        i = idx[(bk, c, v)]
        t0 = norm(verse_text(bk, c, v) or "")
        nxt = gv[i + 1] if i + 1 < len(gv) else None
        t1 = norm(verse_text(*nxt) or "") if nxt else ""
        needle = norm_read(p["read"])[:40]
        r, pos = best_match(needle, t0 + t1)
        where = "start" if pos <= 2 else ("inside" if pos < len(t0) else "next verse")
        ok = r >= 0.72 and ((p["mid"] and where in ("inside", "next verse") and pos > 2) or (not p["mid"] and where == "start"))
        if p.get("nocheck"):
            ok, where = True, "read by eye (" + where + ")"
        if not ok:
            bad += 1
        if verbose or not ok:
            print(f"  leaf {p['red']:3d} {folio_label(p):10} {p['first']:10} mid={str(p['mid']):5} "
                  f"match={r:.2f} at {where:10} {'OK' if ok else 'CHECK'}")
    print(f"page table: {len(PAGES)} pages, {bad} to check")
    return bad


# ---------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------
def chunk(beads, bk, ch, target=8):
    """Group a chapter's alignment beads into sections of about `target` Greek
    verses. Sections end only on bead boundaries (where Swete's and Brenton's
    verse divisions agree) and never inside a NO_CUT range."""
    nocut = set()
    for b, c, a, z in NO_CUT:
        if b == bk and c == ch:
            nocut.update(range(a, z))
    total = sum(len(sv) for sv, bv in beads)
    secs, cur, cnt, done = [], [], 0, 0
    for sv, bv in beads:
        cur.append((sv, bv))
        cnt += len(sv)
        done += len(sv)
        lastv = sv[-1][1] if sv else None
        if cnt >= target and sv and lastv not in nocut and total - done >= 3:
            secs.append(cur)
            cur, cnt = [], 0
    if cur:
        if secs and sum(len(sv) for sv, bv in cur) < 3:
            secs[-1] += cur
        else:
            secs.append(cur)
    return secs


def ref_range(xs):
    if not xs:
        return "(none)"
    (c0, v0), (c1, v1) = xs[0], xs[-1]
    if (c0, v0) == (c1, v1):
        return f"{c0}:{v0}"
    return f"{c0}:{v0}-{v1}" if c0 == c1 else f"{c0}:{v0}-{c1}:{v1}"


def describe_beads(beads):
    """Human-readable list of non-identical beads; runs of 1:1 beads with a
    constant offset are merged ("32:1-32 = 32:2-33")."""
    runs = []
    for sv, bv in beads:
        if len(sv) == 1 and len(bv) == 1 and runs and runs[-1][2]:
            (s0, b0, one) = runs[-1]
            ps, pb = s0[-1], b0[-1]
            if sv[0][0] == ps[0] and sv[0][1] == ps[1] + 1 and bv[0][0] == pb[0] and bv[0][1] == pb[1] + 1:
                runs[-1] = (s0 + sv, b0 + bv, True)
                continue
        runs.append((list(sv), list(bv), len(sv) == 1 and len(bv) == 1))
    return [(ref_range(sv), ref_range(bv)) for sv, bv, one in runs]


def compress_pairs(pairs):
    """[('32:1','32:2'), ('32:2','32:3'), ...] -> [('32:1-32','32:2-33')] for runs with a constant offset."""
    out = []
    for a, b in pairs:
        ca, va = (int(x) for x in a.split(":"))
        cb, vb = (int(x) for x in b.split(":"))
        if out:
            (ca0, va0, va1, cb0, vb0, vb1) = out[-1]
            if ca == ca0 and cb == cb0 and va == va1 + 1 and vb == vb1 + 1:
                out[-1] = (ca0, va0, va, cb0, vb0, vb)
                continue
        out.append((ca, va, va, cb, vb, vb))
    res = []
    for (ca, va0, va1, cb, vb0, vb1) in out:
        res.append((f"{ca}:{va0}" + (f"-{va1}" if va1 != va0 else ""), f"{cb}:{vb0}" + (f"-{vb1}" if vb1 != vb0 else "")))
    return res


def fmt(nums):
    return f"{nums[0]}-{nums[-1]}" if nums[0] != nums[-1] else str(nums[0])


def build_chapter(book, ch, pages, today):
    code, bfile, title, nch, capab = BOOKS[book]
    tid = f"{PREFIX}{book}-{ch}"
    verses = [(c, v) for (c, v) in verse_list(code) if c == ch]
    if not verses:
        return None
    eng = brenton(bfile)
    # page(s) per verse
    vpages = {}
    for p in pages:
        for (b, c, v) in p.get("verses", []):
            if b == code and c == ch:
                vpages.setdefault(v, []).append(p)
    missing = [v for (c, v) in verses if v not in vpages]
    present = [(c, v) for (c, v) in verses if v in vpages]
    if not present:
        return None
    beads = [(sv, bv) for sv, bv in chapter_beads(code, bfile, ch)
             if not sv or all(x[1] in vpages and x[0] == ch for x in sv)]
    stray = [x for sv, bv in chapter_beads(code, bfile, ch) for x in sv if x[0] != ch]
    if stray:
        raise RuntimeError(f"{tid}: alignment puts verses of another chapter here: {stray}")
    secs = chunk(beads, code, ch)
    sections, used = [], {}
    renum_notes = []
    for sec in secs:
        nums = [v for sv, bv in sec for (c, v) in sv]
        bvs = [x for sv, bv in sec for x in bv]
        for sv, bv in sec:
            if not (len(sv) == 1 and len(bv) == 1 and sv[0] == bv[0]):
                renum_notes.append((sv, bv))
        sp = []
        for v in nums:
            for p in vpages[v]:
                if p not in sp:
                    sp.append(p)
        for p in sp:
            used[p["red"]] = p
        greek = " ".join(f"<sup>{v}</sup>{verse_text(code, ch, v)}" for v in nums)
        eng_parts = [f"<sup>{v if c == ch else f'{c}:{v}'}</sup>{eng[c][v]}" for (c, v) in bvs]
        notes = []
        for p in sp:
            pv = [x for x in p["verses"] if x[0] == code and x[1] == ch and x[2] in nums]
            rng = f"{ch}:{pv[0][2]}" + (f"-{pv[-1][2]}" if pv[-1][2] != pv[0][2] else "")
            src = ("full-size facsimile of 1879-83, Internet Archive codex-alexandrinus leaf "
                   f"{p['full']}") if p["full"] is not None else (
                   f"1915 reduced facsimile, Internet Archive {IA_RED[p['vol']][0]} leaf {p['red']}")
            notes.append(
                f"{title} {rng} is on {folio_label(p)} ({src}). The 1915 reduced facsimile prints "
                f"beneath this page: {p['cap']}. Checked on the plate: the page begins "
                f"{'inside' if p['mid'] else 'at the start of'} {p['first'].replace(code, title)} "
                f"(first words read: {p['read']})." + (f" Note: {p['note']}." if p.get("note") else ""))
        if code == "Gen" and any(v in (14, 15, 16, 17) for v in nums) and ch in (14, 15, 16):
            if "lacuna" in greek:
                notes.append("The lower part of fol. 8 is torn away, so part of this text is lost in "
                             "Codex Alexandrinus (Swete: Gen. 14:14-17, 15:1-5, 15:16-19, 16:6-9). The Greek "
                             "column marks the gap; the English translates the full text as Brenton "
                             "printed it from other manuscripts.")
        if code == "Gen" and ch in (1, 2) and "[" in greek:
            notes.append("The first leaf of the codex is damaged. Letters in square brackets are lost "
                         "on the leaf and supplied by Swete.")
        if code == "Gen" and not all(is_a_text(code, ch, v) for v in nums):
            notes.append("From Gen. 46:28 Swete prints the text of Codex Vaticanus, so the Greek here "
                         "is Vaticanus' text; Alexandrinus' own readings on the page differ in places.")
        sections.append({
            "section": f"{ch}.{fmt(nums)}",
            "original_ref": f"{title} {ch}:{fmt(nums)}",
            "original_text": greek,
            "text": " ".join(eng_parts),
            "scan_pages": [scan_rel(p) for p in sp],
            "scan_note": " ".join(notes),
        })
    for p in used.values():
        produce_scan(p)
    ordered = sorted(used.values(), key=lambda p: p["red"])
    fols = [folio_label(p) for p in ordered]
    a_text = all(is_a_text(code, ch, v) for (c, v) in present)
    b_text = not any(is_a_text(code, ch, v) for (c, v) in present)
    if a_text:
        greek_desc = ("Swete's edition, which in Genesis 1:1-46:28 prints the text of Codex Alexandrinus "
                      "itself (Codex Vaticanus has lost these chapters), with the spelling of A for the "
                      "most part. Swete adds accents, breathings and punctuation and expands the "
                      "abbreviated sacred names, so the plate shows the same text in unaccented capitals.")
    elif b_text:
        greek_desc = ("Swete's edition, which here prints the text of Codex Vaticanus (Vat. gr. 1209), "
                      "the base of his edition, and gives the readings of Alexandrinus only in his "
                      "apparatus. The Greek column is therefore Vaticanus' text; where Alexandrinus differs, "
                      "the plate shows what Alexandrinus reads.")
    else:
        greek_desc = ("Swete's edition. Up to Gen. 46:28 (\"...καθ' Ἡρώων\") Swete prints the text of Codex "
                      "Alexandrinus itself; from there on he prints Codex Vaticanus, giving Alexandrinus' "
                      "readings only in his apparatus.")
    lac = ""
    if missing:
        lac = (f"<p><strong>Not on the pages:</strong> verse(s) {', '.join(map(str, missing))} of Swete's "
               f"text are not carried by the pages shown and are left out.</p>")
    num_note = ""
    if renum_notes:
        pairs = "; ".join(f"Swete {a} = Brenton {b}" for a, b in describe_beads(renum_notes))
        num_note = (f"<p><strong>Numbering:</strong> Swete's Greek and Brenton's English number or divide some "
                    f"verses of this chapter differently ({pairs}). Each column keeps its own verse numbers, "
                    f"and sections are cut only where the two texts agree, so each section holds the same "
                    f"passage in both languages.</p>")
    resegs = [r for r in RESEGMENT if r[0] == code and (r[1] == ch or r[4][0] == ch)]
    for (b, c, v, mk, (nc, nv)) in resegs:
        where = "it is shown here as" if nc == ch else f"it is shown in the entry for chapter {nc} as"
        num_note += (f"<p><strong>Verse division:</strong> the digital Swete text prints {nc}:{nv} at the "
                     f"head of {c}:{v}; {where} {nc}:{nv}, as Brenton numbers it.</p>")
    if book == "judges":
        num_note += ("<p><strong>Two Greek forms of Judges:</strong> the Greek text of Judges survives in two "
                     "distinct forms. Codex Alexandrinus carries one (often called the A text) and Codex Vaticanus "
                     "the other (the B text). Swete prints the B text and gives Alexandrinus' readings only in his "
                     "apparatus, and Brenton translates a B-type text, so the wording on the page differs from both "
                     "columns in many places even where the verse numbers coincide. The page images show what "
                     "Alexandrinus itself reads.</p>")
    intro = (
        f"<p>{title} {ch} in the Greek Old Testament (the Septuagint) as written in <strong>Codex "
        f"Alexandrinus</strong>, a Greek Bible copied in the fifth century, probably in Egypt, and now in "
        f"the British Library (Royal MS 1 D. V, the first of its four volumes). It is one of the three great "
        f"early codices of the whole Greek Bible, with Codex Vaticanus and Codex Sinaiticus, and for most of "
        f"Genesis it is the oldest surviving Greek manuscript.</p>"
        f"{lac}{num_note}"
        f"<p>This entry meets the strict three-criteria standard of the Theosis Library:</p><ol>"
        f"<li><strong>Manuscript scan:</strong> the page{'s' if len(fols) > 1 else ''} of Codex Alexandrinus "
        f"carrying this chapter ({', '.join(fols)}), from the full-size photographic (autotype) facsimile "
        f"published by the British Museum in 1879-1883, as digitised on the Internet Archive. The verse range "
        f"of every page comes from the reduced photographic facsimile of 1915, which prints it beneath each "
        f"plate, and the opening words of every page were read on the plate to confirm the page and the verse it begins with. "
        f"Each section links to the page or pages that hold its verses. Folio numbers are those written at "
        f"the head of each leaf and visible on the plates.</li>"
        f"<li><strong>Original text:</strong> {greek_desc}</li>"
        f"<li><strong>English translation:</strong> Sir Lancelot C. L. Brenton, The Septuagint Version of the "
        f"Old Testament (1844; 1851 edition), a translation of the Greek, public domain, from the eBible.org "
        f"text.</li></ol>"
    )
    entry = {
        "id": tid,
        "slug": tid,
        "title": f"{title}, Chapter {ch} (Codex Alexandrinus)",
        "language": "Greek (Septuagint, Swete) / English (Brenton)",
        "source": ("Codex Alexandrinus (British Library Royal MS 1 D. V) via the British Museum photographic "
                   "facsimiles of 1879-83 and 1915 (Internet Archive) + Swete's Septuagint + Brenton's English"),
        "description": (f"{title} {ch} in the Septuagint, page by page in Codex Alexandrinus (5th century), "
                        f"with Swete's Greek and Brenton's English."),
        "introduction": intro,
        "translator_notes": [],
        "translation": sections,
        "verification": {
            "scan_source": ("Internet Archive item codex-alexandrinus (British Museum full-size autotype facsimile "
                            "of Codex Alexandrinus, 1879-1883, ed. E. Maunde Thompson); page identification and "
                            "verse ranges from Internet Archive item TheCodexAlexandrinusV.1 (British Museum reduced "
                            "photographic facsimile, Old Testament Part I, 1915)"),
            "scan_license": ("Public domain: photographic facsimiles published by the British Museum in 1881 and "
                             "1915; both Internet Archive items carry the Public Domain Mark"),
            "scan_manuscript": "Codex Alexandrinus, British Library Royal MS 1 D. V (vol. I: Genesis-2 Chronicles), 5th century",
            "scan_mapping": ("Verse range of each page printed beneath the plate in the 1915 reduced facsimile (read "
                             "by eye); the matching full-size plate identified and the start of every page confirmed "
                             "by reading its first lines on the plate and locating them in Swete's Greek"),
            "scan_mapping_urls": ["https://archive.org/details/TheCodexAlexandrinusV.1",
                                  "https://archive.org/details/codex-alexandrinus"],
            "scan_folios": fols,
            "scan_folio_basis": ("folio numbers written at the head of each recto, visible on the plates (e.g. 36 on "
                                 "the plate of Exod. 4:8-31); the British Library's current foliation may differ"),
            "scan_local_paths": [scan_rel(p) for p in ordered],
            "page_captions": [
                {"folio": folio_label(p), "printed_caption_1915": p["cap"],
                 "reduced_facsimile_leaf": p["red"], "full_size_facsimile_leaf": p["full"],
                 "page_begins": f"{'inside ' if p['mid'] else ''}{p['first']}",
                 "first_words_read": p["read"], **({"note": p["note"]} if p.get("note") else {})}
                for p in ordered
            ],
            "original_text_source": (f"H. B. Swete, The Old Testament in Greek according to the Septuagint, vol. I "
                                     f"(Cambridge, 4th ed. 1909), digital text {SWETE_URL}"),
            "original_text_license": ("public domain (Swete 1909); digitisation by P. Amicarelli distributed under GPL-3.0"),
            "original_text_note": ("Text of Codex Alexandrinus (Gen. 1:1-46:28)" if a_text else
                                   "Text of Codex Vaticanus (Swete's base text); Alexandrinus differs in places" if b_text else
                                   "Codex Alexandrinus to Gen. 46:28, Codex Vaticanus after it"),
            "translation_source": f"L. C. L. Brenton, The Septuagint Version of the Old Testament (1851), {BRENTON_URL}",
            "translation_license": "public domain (1844/1851)",
            "translator": "L. C. L. Brenton (1851)",
            "verified_date": today,
        },
    }
    (PUB / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
    return entry


# ---------------------------------------------------------------------------
# Collection file
# ---------------------------------------------------------------------------
def write_collection(ids):
    rows = []
    for order, tid in enumerate(ids, 1):
        pub = json.loads((PUB / f"{tid}.json").read_text(encoding="utf-8"))
        rows.append({
            "id": tid, "slug": tid, "order": order, "title": pub["title"],
            "author_id": "biblical-authors", "language": "Greek",
            "era": "Old Testament", "tradition": "jewish", "category": "sacred-text",
            "date_approx": "c. 3rd-2nd c. BCE (Greek translation); 5th c. AD (Codex Alexandrinus)",
            "century": 5,
            "source": pub["source"], "description": pub["description"],
            "themes": ["bible", "old-testament", "septuagint", "codex-alexandrinus", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": f, "caption": f"Codex Alexandrinus, {fo}"}
                                for f, fo in zip(pub["verification"]["scan_local_paths"],
                                                 pub["verification"]["scan_folios"])]},
        })
    coll = {
        "collection": {
            "key": KEY,
            "prefix": PREFIX,
            "label": "Septuagint in Codex Alexandrinus",
            "group": "Old Testament",
            "date_sort": 450,
            "author_name": "Codex Alexandrinus (5th century)",
            "source_url": "https://archive.org/details/codex-alexandrinus",
            "critical_edition": "H. B. Swete, The Old Testament in Greek according to the Septuagint (1909)",
            "translator_name": "L. C. L. Brenton (1851)",
            "original_lang_label": "Greek · Septuagint (Swete)",
            "original_lang_code": "grc",
            "edition_label": "",
            "search_terms": "septuagint lxx greek old testament codex alexandrinus genesis",
            "description": ("The Greek Old Testament, chapter by chapter on the pages of Codex Alexandrinus, the "
                            "fifth-century Greek Bible in the British Library, with Swete's Greek and Brenton's "
                            "English. For most of Genesis it is the oldest surviving Greek manuscript."),
        },
        "texts": rows,
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  {COLL.relative_to(ROOT)}: {len(rows)} rows")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-pages", action="store_true")
    ap.add_argument("--book", action="append")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    if args.check_pages:
        sys.exit(1 if check_pages() else 0)
    if check_pages(verbose=False):
        sys.exit("page table check failed; fix PAGES first")
    pages = page_coverage()
    books = args.book or (ORDER if args.all else [])
    today = str(date.today())
    for b in books:
        code, _, title, nch, _ = BOOKS[b]
        for ch in range(1, nch + 1):
            e = build_chapter(b, ch, pages, today)
            if e:
                print(f"  {e['id']}: {len(e['translation'])} sections, pages {', '.join(e['verification']['scan_folios'])}")
    ids = sorted((f.stem for f in PUB.glob(f"{PREFIX}*.json")),
                 key=lambda t: (ORDER.index(re.match(PREFIX + r"([a-z0-9]+)-", t).group(1)), int(t.rsplit("-", 1)[1])))
    write_collection(ids)


if __name__ == "__main__":
    main()
