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
IA_RED = {1: ("TheCodexAlexandrinusV.1", "The Codex Alexandrinus v.1"),   # reduced facsimile, OT Part I (1915)
          2: ("TheCodexAlexandrinusV.2", "The Codex Alexandrinus v.2"),   # reduced facsimile, OT Part II (1930)
          3: ("TheCodexAlexandrinusV.3", "The Codex Alexandrinus v.3"),   # reduced facsimile, OT Part III (1936)
          4: ("TheCodexAlexandrinusV.4", "The Codex Alexandrinus v.4")}   # reduced facsimile, OT Part IV (1957)
# Per facsimile volume: year, part title, British Library volume, first plate leaf and its folio number.
VOLS = {
    1: dict(year=1915, part="Old Testament, Part I: Genesis-Ruth", ms="Royal MS 1 D. V",
            msdesc="Royal MS 1 D. V, the first of its four volumes", red0=11, fol0=1),
    2: dict(year=1930, part="Old Testament, Part II: 1 Samuel-2 Chronicles", ms="Royal MS 1 D. V",
            msdesc="Royal MS 1 D. V, the first of its four volumes", red0=6, fol0=161),
    3: dict(year=1936, part="Old Testament, Part III: Hosea-Judith", ms="Royal MS 1 D. VI",
            msdesc="Royal MS 1 D. VI, the second of its four volumes", red0=6, fol0=277,
            # fol. 330v (after Isaiah) is blank: the full-size item shows it (leaf 685), the 1936
            # facsimile omits it, so from its leaf 113 (fol. 331r, Jeremiah 1) folios move on one page.
            shift=[(113, 1)]),
    # Part IV runs on into Royal MS 1 D. VII at the Psalms; only its D. VI pages (1 Esdras-4 Maccabees) are used.
    4: dict(year=1957, part="Old Testament, Part IV: 1 Esdras-Ecclesiasticus", ms="Royal MS 1 D. VI",
            msdesc="Royal MS 1 D. VI, the second of its four volumes", red0=12, fol0=438,
            # the folio numbers written on the plates jump from 460 (end of 2 Esdras) to 470 (1 Maccabees 1);
            # no leaf is missing (the facsimile captions run on), so from leaf 58 the numbers move on 9 leaves.
            shift=[(58, 18)]),
}
# Swete volume holding each book (for the citation of the Greek text)
SWETE_VOL = {"I": ("Gen", "Exo", "Lev", "Num", "Deu", "Jos", "Jdg", "Rut", "1Sa", "2Sa", "1Ki", "2Ki"),
             "II": ("1Ch", "2Ch", "1Es", "Ezr", "Neh", "Psa", "Pro", "Ecc", "Sol", "Job", "Wis", "Sir", "Est", "Jdt", "Tob")}
SWETE_ED = {"I": "vol. I (Cambridge, 4th ed. 1909)", "II": "vol. II (Cambridge, 3rd ed. 1907)",
            "III": "vol. III (Cambridge, 4th ed. 1912)"}


def swete_vol(code):
    for k, codes in SWETE_VOL.items():
        if code in codes:
            return k
    return "III"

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
    "1kingdoms": ("1Sa", "10-1SAeng-Brenton.usfm", "1 Kingdoms (1 Samuel)", 31, "1 Sam."),
    "2kingdoms": ("2Sa", "11-2SAeng-Brenton.usfm", "2 Kingdoms (2 Samuel)", 24, "2 Sam."),
    "3kingdoms": ("1Ki", "12-1KIeng-Brenton.usfm", "3 Kingdoms (1 Kings)", 22, "1 Kings"),
    "4kingdoms": ("2Ki", "13-2KIeng-Brenton.usfm", "4 Kingdoms (2 Kings)", 25, "2 Kings"),
    "1chronicles": ("1Ch", "14-1CHeng-Brenton.usfm", "1 Chronicles", 29, "1 Chron."),
    "2chronicles": ("2Ch", "15-2CHeng-Brenton.usfm", "2 Chronicles", 36, "2 Chron."),
    "hosea": ("Hos", "29-HOSeng-Brenton.usfm", "Hosea", 14, "Hos."),
    "amos": ("Amo", "31-AMOeng-Brenton.usfm", "Amos", 9, "Amos"),
    "micah": ("Mic", "34-MICeng-Brenton.usfm", "Micah", 7, "Mic."),
    "joel": ("Joe", "30-JOLeng-Brenton.usfm", "Joel", 3, "Joel"),
    "obadiah": ("Oba", "32-OBAeng-Brenton.usfm", "Obadiah", 1, "Obad."),
    "jonah": ("Jon", "33-JONeng-Brenton.usfm", "Jonah", 4, "Jonah"),
    "nahum": ("Nah", "35-NAMeng-Brenton.usfm", "Nahum", 3, "Nahum"),
    "habakkuk": ("Hab", "36-HABeng-Brenton.usfm", "Habakkuk", 3, "Hab."),
    "zephaniah": ("Zep", "37-ZEPeng-Brenton.usfm", "Zephaniah", 3, "Zeph."),
    "haggai": ("Hag", "38-HAGeng-Brenton.usfm", "Haggai", 2, "Hag."),
    "zechariah": ("Zec", "39-ZECeng-Brenton.usfm", "Zechariah", 14, "Zech."),
    "malachi": ("Mal", "40-MALeng-Brenton.usfm", "Malachi", 4, "Mal."),
    "isaiah": ("Isa", "24-ISAeng-Brenton.usfm", "Isaiah", 66, "Is."),
    "jeremiah": ("Jer", "25-JEReng-Brenton.usfm", "Jeremiah", 52, "Jer."),
    "baruch": ("Bar", "47-BAReng-Brenton.usfm", "Baruch", 5, "Bar."),
    "lamentations": ("Lam", "26-LAMeng-Brenton.usfm", "Lamentations", 5, "Lam."),
    "epistle-of-jeremiah": ("Epj", "48-LJEeng-Brenton.usfm", "Epistle of Jeremiah", 1, "Ep. of Jer."),
    "ezekiel": ("Eze", "27-EZKeng-Brenton.usfm", "Ezekiel", 48, "Ezek."),
    "susanna": ("Sut", "50-SUSeng-Brenton.usfm", "Susanna (Theodotion)", 1, "Susanna"),
    "daniel": ("Dat", "66-DAGeng-Brenton.usfm", "Daniel (Theodotion)", 12, "Dan."),
    "bel-and-the-dragon": ("Bet", "51-BELeng-Brenton.usfm", "Bel and the Dragon (Theodotion)", 1, "Bel and the Dragon"),
    "esther": ("Est", "43-ESGeng-Brenton.usfm", "Esther", 10, "Esther"),
    "tobit": ("Tob", "41-TOBeng-Brenton.usfm", "Tobit", 14, "Tobit"),
    "judith": ("Jdt", "42-JDTeng-Brenton.usfm", "Judith", 16, "Judith"),
    "1esdras": ("1Es", "54-1ESeng-Brenton.usfm", "1 Esdras", 9, "1 Esdras"),
    "ezra": ("Ezr", "16-EZReng-Brenton.usfm", "2 Esdras (Ezra)", 10, "2 Esdras (Ezra)"),
    "nehemiah": ("Neh", "17-NEHeng-Brenton.usfm", "2 Esdras (Nehemiah)", 13, "2 Esdras"),
    "1maccabees": ("1Ma", "52-1MAeng-Brenton.usfm", "1 Maccabees", 16, "1 Maccabees"),
    "2maccabees": ("2Ma", "53-2MAeng-Brenton.usfm", "2 Maccabees", 15, "2 Maccabees"),
    "3maccabees": ("3Ma", "57-3MAeng-Brenton.usfm", "3 Maccabees", 7, "3 Maccabees"),
    "4maccabees": ("4Ma", "59-4MAeng-Brenton.usfm", "4 Maccabees", 18, "4 Maccabees"),
}
# Brenton files that hold more than the Swete book: last Brenton chapter to use
# (the eBible Ezra file also carries 2 Esdras 11-23, i.e. Nehemiah, which has its own file)
BRENTON_LAST_CH = {"Ezr": 10}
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
    # vol 2 = Part II (1 Samuel-2 Chronicles, 1930), British Library Royal MS 1 D. V continued
    dict(vol=2, red=6, cap="1 Sam. i. 1-20", first="1Sa 1:1", mid=False, full=342, read="ΚΑΙ ΕΓΕΝΕΤΟ ΑΝΘΡΩΠΟΣ ΕΙΣ ΕΞ ΑΡΜΑΘΑΙΜ ΣΕΙΦΑ ΕΞ ΟΡΟΥΣ ΕΦΡΑΙΜ", nocheck=True,
         note="the page begins at the start of 1 Kgdms 1:1, which Codex Alexandrinus opens ΚΑΙ ΕΓΕΝΕΤΟ ΑΝΘΡΩΠΟΣ ΕΙΣ, where Swete's text begins ἄνθρωπος ἦν"),
    dict(vol=2, red=7, cap="1 Sam. i. 20-ii. 11", first="1Sa 1:20", mid=True, full=343, read="ΤΟ ΟΝΟΜΑ ΑΥΤΟΥ ΣΑΜΟΥΗΛ ΚΑΙ ΕΙΠΕΝ ΟΤΙ ΠΑΡΑ ΚΥ ΘΥ ΣΑΒΑΩΘ ΗΤΗΣΑΜΗΝ ΑΥΤΟΝ"),
    dict(vol=2, red=8, cap="1 Sam. ii. 12-32", first="1Sa 2:12", mid=False, full=344, read="ΚΑΙ ΟΙ ΥΙΟΙ ΗΛΕΙ ΤΟΥ ΙΕΡΕΩΣ ΥΙΟΙ ΛΟΙΜΟΙ ΟΥΚ ΕΙΔΟΤΕΣ ΤΟΝ ΚΝ"),
    dict(vol=2, red=9, cap="1 Sam. ii. 32-iii. 18", first="1Sa 2:32", mid=True, full=345, read="ΠΡΕΣΒΥΤΗΣ ΕΝ ΟΙΚΩ ΜΟΥ ΚΑΙ ΕΠΙΒΛΕΨΕΙ ΚΡΑΤΑΙΩΜΑ", nocheck=True,
         note="Codex Alexandrinus' wording here differs from Swete's (Codex Vaticanus) text, so the opening words were identified by eye in Alexandrinus' wording of this verse"),
    dict(vol=2, red=10, cap="1 Sam. iii. 18-iv. 15", first="1Sa 3:18", mid=True, full=346, read="ΚΑΙ ΕΙΠΕΝ ΗΛΕΙ ΚΣ ΑΥΤΟΣ ΤΟ ΑΓΑΘΟΝ ΕΝΩΠΙΟΝ ΑΥΤΟΥ ΠΟΙΗΣΕΙ ΚΑΙ ΕΜΕΓΑΛΥΝΘΗ ΣΑΜΟΥΗΛ"),
    dict(vol=2, red=11, cap="1 Sam. iv. 15-v. 8", first="1Sa 4:15", mid=True, full=347, read="ΟΙ ΟΦΘΑΛΜΟΙ ΑΥΤΟΥ ΕΠΑΝΕΣΤΗΣΑΝ ΚΑΙ ΟΥΚ ΕΒΛΕΠΕΝ ΚΑΙ ΕΙΠΕΝ ΗΛΕΙ ΤΟΙΣ ΑΝΔΡΑΣΙΝ"),
    dict(vol=2, red=12, cap="1 Sam. v. 8-vi. 12", first="1Sa 5:8", mid=True, full=348, read="ΠΡΟΣ ΑΥΤΟΥΣ ΚΑΙ ΛΕΓΟΥΣΙΝ ΤΙ ΠΟΙΗΣΩΜΕΝ ΚΙΒΩΤΩ ΘΥ ΙΣΡΑΗΛ ΚΑΙ ΛΕΓΟΥΣΙΝ ΟΙ ΓΕΘΘΑΙΟΙ"),
    dict(vol=2, red=13, cap="1 Sam. vi. 12-vii. 8", first="1Sa 6:12", mid=True, full=349, read="ΤΩΝ ΑΛΛΟΦΥΛΩΝ ΕΠΟΡΕΥΟΝΤΟ ΟΠΙΣΩ ΑΥΤΗΣ ΕΩΣ ΟΡΙΩΝ ΒΕΘΣΑΜΥΣ ΚΑΙ ΟΙ ΕΝ ΒΕΘΣΑΜΥΣ ΕΘΕΡΙΖΟΝ"),
    dict(vol=2, red=14, cap="1 Sam. vii. 8-viii. 12", first="1Sa 7:8", mid=True, full=350, read="ΠΡΟΣ ΚΝ ΘΝ ΣΟΥ ΚΑΙ ΣΩΣΕΙ ΗΜΑΣ ΕΚ ΧΕΙΡΟΣ ΑΛΛΟΦΥΛΩΝ ΚΑΙ ΕΛΑΒΕΝ ΣΑΜΟΥΗΛ ΑΡΝΑ ΓΑΛΑΘΗΝΟΝ"),
    dict(vol=2, red=15, cap="1 Sam. viii. 12-ix. 11", first="1Sa 8:12", mid=True, full=None, read="ΑΥΤΟΥ ΚΑΙ ΣΚΕΥΗ ΑΡΜΑΤΩΝ ΑΥΤΟΥ ΚΑΙ ΤΑΣ ΘΥΓΑΤΕΡΑΣ ΥΜΩΝ ΛΗΜΨΕΤΑΙ ΕΙΣ ΜΥΡΕΨΟΥΣ",
         note="this page is missing from the full-size facsimile item (it photographs the preceding page twice, leaves 350 and 351); the 1930 reduced plate is shown"),
    dict(vol=2, red=16, cap="1 Sam. ix. 11-x. 2", first="1Sa 9:11", mid=True, full=352, read="ΕΞΕΛΗΛΥΘΟΤΑ ΥΔΡΕΥΣΑΣΘΑΙ ΥΔΩΡ ΚΑΙ ΛΕΓΟΥΣΙΝ ΑΥΤΑΙΣ ΕΙ ΕΣΤΙΝ ΕΝΤΑΥΘΑ Ο ΒΛΕΠΩΝ"),
    dict(vol=2, red=17, cap="1 Sam. x. 2-21", first="1Sa 10:2", mid=True, full=353, read="ΤΟ ΣΗΜΕΙΟΝ ΟΤΙ ΕΧΡΙΣΕΝ ΣΕ ΚΣ ΕΠΙ ΚΛΗΡΟΝΟΜΙΑΝ ΑΥΤΟΥ ΕΙΣ ΑΡΧΟΝΤΑ"),
    dict(vol=2, red=18, cap="1 Sam. x. 21-xi. 13", first="1Sa 10:21", mid=True, full=354, read="ΚΑΙ ΚΑΤΑΚΛΗΡΟΥΤΑΙ ΦΥΛΗ ΜΑΤΤΑΡΕΙ ΚΑΙ ΠΡΟΣΑΓΟΥΣΙΝ ΤΗΝ ΦΥΛΗΝ ΜΑΤΤΑΡΕΙ ΕΙΣ ΑΝΔΡΑΣ"),
    dict(vol=2, red=19, cap="1 Sam. xi. 13-xii. 17", first="1Sa 11:13", mid=True, full=355, read="ΣΗΜΕΡΟΝ ΚΣ ΕΠΟΙΗΣΕΝ ΣΩΤΗΡΙΑΝ ΕΝ ΙΣΡΑΗΛ ΚΑΙ ΕΙΠΕΝ ΣΑΜΟΥΗΛ ΠΡΟΣ ΤΟΝ ΛΑΟΝ ΛΕΓΩΝ", last="1Sa 12:17",
         note="the page ends with 12:17 (last line read: ΑΙΤΗΣΑΝΤΕΣ ΕΑΥΤΟΙΣ ΒΑΣΙΛΕΑ); the next leaf of the codex (1 Kgdms 12:18-14:8) is lost, and a later hand notes the gap at the foot of the page"),
    dict(vol=2, red=22, cap="1 Sam. xiv. 9-28", first="1Sa 14:9", mid=True, full=356, read="ΚΑΙ ΟΥ ΜΗ ΑΝΑΒΩΜΕΝ ΕΠ ΑΥΤΟΥΣ ΚΑΙ ΕΑΝ ΤΑΔΕ ΕΙΠΩΣΙΝ ΠΡΟΣ ΗΜΑΣ"),
    dict(vol=2, red=23, cap="1 Sam. xiv. 28-45", first="1Sa 14:28", mid=True, full=357, read="ΟΡΚΙΣΑΣ ΩΡΚΙΣΕΝ Ο ΠΗΡ ΣΟΥ ΤΟΝ ΛΑΟΝ ΛΕΓΩΝ ΕΠΙΚΑΤΑΡΑΤΟΣ Ο ΑΝΟΣ ΟΣ ΦΑΓΕΤΑΙ"),
    dict(vol=2, red=24, cap="1 Sam. xiv. 45-xv. 13", first="1Sa 14:45", mid=True, full=358, read="ΟΤΙ ΛΑΟΣ ΤΟΥ ΘΥ ΕΠΟΙΗΣΕΝ ΤΗΝ ΗΜΕΡΑΝ ΤΑΥΤΗΝ ΚΑΙ ΠΡΟΣΗΥΞΑΤΟ ΙΩΝΑΘΑΝ"),
    dict(vol=2, red=25, cap="1 Sam. xv. 13-35", first="1Sa 15:13", mid=True, full=359, read="ΑΥΤΟΣ ΑΝΕΦΕΡΕΝ ΟΛΟΚΑΥΤΩΣΙΝ ΤΩ ΚΩ ΤΑ ΠΡΩΤΑ ΤΩΝ ΣΚΥΛΩΝ ΩΝ ΗΝΕΓΚΕΝ ΕΞ ΑΜΑΛΗΚ"),
    dict(vol=2, red=26, cap="1 Sam. xv. 35-xvi. 19", first="1Sa 15:35", mid=True, full=360, read="ΕΩΣ ΗΜΕΡΑΣ ΘΑΝΑΤΟΥ ΑΥΤΟΥ ΟΤΙ ΕΠΕΝΘΕΙ ΣΑΜΟΥΗΛ ΕΠΙ ΣΑΟΥΛ"),
    dict(vol=2, red=27, cap="1 Sam. xvi. 19-xvii. 17", first="1Sa 16:19", mid=True, full=361, read="ΔΑΥΕΙΔ ΤΟΝ ΥΙΟΝ ΣΟΥ ΤΟΝ ΕΝ ΤΩ ΠΟΙΜΝΙΩ ΣΟΥ ΚΑΙ ΕΛΑΒΕΝ ΙΕΣΣΑΙ ΓΟΜΟΡ ΑΡΤΩΝ"),
    dict(vol=2, red=28, cap="1 Sam. xvii. 17-36", first="1Sa 17:32", mid=False, full=362, read="ΤΟΥΤΟΥΣ ΚΑΙ ΔΡΑΜΕ ΕΙΣ ΤΗΝ ΠΑΡΕΜΒΟΛΗΝ ΚΑΙ ΔΟΣ ΤΟΙΣ ΑΔΕΛΦΟΙΣ ΣΟΥ", nocheck=True,
         note="the page begins inside 1 Kgdms 17:17, in the passage 17:12-31 that Codex Alexandrinus contains but Codex Vaticanus, and therefore Swete's Greek, lacks; the first verse of Swete's text on this page is 17:32"),
    dict(vol=2, red=29, cap="1 Sam. xvii. 36-52", first="1Sa 17:36", mid=True, full=363, read="ΑΠΕΡΙΤΜΗΤΟΣ ΩΣ ΕΝ ΤΟΥΤΩΝ ΟΥΧΙ ΠΟΡΕΥΣΟΜΑΙ ΚΑΙ ΠΑΤΑΞΩ ΑΥΤΟΝ ΚΑΙ ΑΦΕΛΩ ΣΗΜΕΡΟΝ ΟΝΕΙΔΟΣ"),
    dict(vol=2, red=30, cap="1 Sam. xvii. 52-xviii. 17", first="1Sa 17:52", mid=True, full=364, read="ΚΑΙ ΕΩΣ ΑΣΚΑΛΩΝΟΣ ΚΑΙ ΑΝΕΣΤΡΕΨΑΝ ΑΝΔΡΕΣ ΙΣΡΑΗΛ ΕΚΚΛΙΝΟΝΤΕΣ"),
    dict(vol=2, red=31, cap="1 Sam. xviii. 17-xix. 7", first="1Sa 18:20", mid=False, full=365, read="ΑΥΤΗΝ ΔΩΣΩ ΣΟΙ ΕΙΣ ΓΥΝΑΙΚΑ ΠΛΗΝ ΓΙΝΟΥ ΜΟΙ ΕΙΣ ΥΙΟΝ ΔΥΝΑΜΕΩΣ ΚΑΙ ΠΟΛΕΜΕΙ ΤΟΥΣ ΠΟΛΕΜΟΥΣ ΚΥ", nocheck=True,
         note="the page begins inside 1 Kgdms 18:17, in the passage 18:17-19 that Codex Alexandrinus contains but Codex Vaticanus, and therefore Swete's Greek, lacks; the first verse of Swete's text on this page is 18:20"),
    dict(vol=2, red=32, cap="1 Sam. xix. 7-xx. 1", first="1Sa 19:7", mid=True, full=366, read="ΚΑΙ ΑΠΗΓΓΕΙΛΕΝ ΑΥΤΩ ΙΩΝΑΘΑΝ ΠΑΝΤΑ ΤΑ ΡΗΜΑΤΑ ΤΑΥΤΑ ΚΑΙ ΕΙΣΗΓΑΓΕΝ ΙΩΝΑΘΑΝ ΤΟΝ ΔΑΥΕΙΔ"),
    dict(vol=2, red=33, cap="1 Sam. xx. 1-23", first="1Sa 20:1", mid=True, full=367, read="ΕΝΩΠΙΟΝ ΤΟΥ ΠΡΣ ΣΟΥ ΟΤΙ ΕΠΙΖΗΤΕΙ ΤΗΝ ΨΥΧΗΝ ΜΟΥ ΚΑΙ ΕΙΠΕΝ ΑΥΤΩ ΙΩΝΑΘΑΝ"),
    dict(vol=2, red=34, cap="1 Sam. xx. 23-43", first="1Sa 20:23", mid=True, full=368, read="ΚΣ ΜΑΡΤΥΣ ΑΝΑ ΜΕΣΟΝ ΕΜΟΥ ΚΑΙ ΣΟΥ ΕΩΣ ΑΙΩΝΟΣ ΚΑΙ ΕΚΡΥΒΗ ΔΑΥΕΙΔ ΕΝ ΤΩ ΑΓΡΩ"),
    dict(vol=2, red=35, cap="1 Sam. xxi. 1-xxii. 4", first="1Sa 21:1", mid=False, full=369, read="ΚΑΙ ΕΡΧΕΤΑΙ ΔΑΥΕΙΔ ΕΙΣ ΝΟΜΒΑ ΠΡΟΣ ΑΒΙΜΕΛΕΧ ΤΟΝ ΙΕΡΕΑ"),
    dict(vol=2, red=36, cap="1 Sam. xxii. 4-23", first="1Sa 22:4", mid=True, full=370, read="ΤΑΣ ΗΜΕΡΑΣ ΤΟΥ ΔΑΥΕΙΔ ΕΝ ΤΗ ΠΕΡΙΟΧΗ ΚΑΙ ΕΙΠΕΝ ΓΑΔ Ο ΠΡΟΦΗΤΗΣ ΠΡΟΣ ΔΑΥΕΙΔ"),
    dict(vol=2, red=37, cap="1 Sam. xxii. 23-xxiii. 22", first="1Sa 22:23", mid=True, full=371, read="ΟΤΙ ΟΥ ΕΑΝ ΖΗΤΩ ΤΗ ΨΥΧΗ ΜΟΥ ΤΟΠΟΝ ΖΗΤΗΣΩ ΤΗ ΨΥΧΗ ΣΟΥ ΟΤΙ ΠΕΦΥΛΑΞΑΙ ΣΥ"),
    dict(vol=2, red=38, cap="1 Sam. xxiii. 22-xxiv. 11", first="1Sa 23:22", mid=True, full=372, read="ΚΑΙ ΓΝΩΤΕ ΚΑΙ ΙΔΕΤΕ ΤΟΝ ΤΟΠΟΝ ΟΥ ΕΣΤΑΙ Ο ΠΟΥΣ ΑΥΤΟΥ ΕΝ ΤΑΧΕΙ ΕΚΕΙ"),
    dict(vol=2, red=39, cap="1 Sam. xxiv. 11-xxv. 8", first="1Sa 24:11", mid=True, full=373, read="ΧΡΙΣΤΟΣ ΚΥ ΕΣΤΙΝ ΚΑΙ ΠΑΤΕΡ ΜΟΥ ΙΔΕ ΤΟ ΠΤΕΡΥΓΙΟΝ ΤΗΣ ΔΙΠΛΟΙΔΟΣ ΣΟΥ"),
    dict(vol=2, red=40, cap="1 Sam. xxv. 9-26", first="1Sa 25:9", mid=False, full=374, read="ΚΑΙ ΕΡΧΟΝΤΑΙ ΤΑ ΠΑΙΔΑΡΙΑ ΔΑΥΕΙΔ ΚΑΙ ΛΑΛΟΥΣΙΝ ΤΩ ΝΑΒΑΛ ΚΑΤΑ ΠΑΝΤΑ ΤΑ ΡΗΜΑΤΑ ΤΑΥΤΑ"),
    dict(vol=2, red=41, cap="1 Sam. xxv. 26-xxvi. 3", first="1Sa 25:26", mid=True, full=375, read="ΚΑΙ ΟΙ ΖΗΤΟΥΝΤΕΣ ΤΩ ΚΥΡΙΩ ΜΟΥ ΚΑΚΑ ΚΑΙ ΝΥΝ ΛΑΒΕ ΤΗΝ ΕΥΛΟΓΙΑΝ"),
    dict(vol=2, red=42, cap="1 Sam. xxvi. 3-20", first="1Sa 26:1", mid=True, full=376, read="ΤΟΥ ΚΑΤΑ ΠΡΟΣΩΠΟΝ ΤΟΥ ΙΕΣΣΑΙΜΟΥ ΚΑΙ ΚΑΤΕΒΗ ΣΑΟΥΛ ΚΑΙ ΕΠΟΡΕΥΘΗ ΕΙΣ ΤΗΝ ΕΡΗΜΟΝ ΖΕΙΦ ΚΑΙ ΜΕΤ ΑΥΤΟΥ ΤΡΕΙΣ ΧΙΛΙΑΔΕΣ ΑΝΔΡΩΝ ΕΚΛΕΚΤΩΝ", nocheck=True,
         note="the caption reads xxvi. 3, but the page begins inside 26:1: the preceding page ends ΕΝ ΤΩ ΒΟΥΝΩ ΤΟΥ ΑΧΕ- and this page begins -ΛΑ ΤΟΥ ΚΑΤΑ ΠΡΟΣΩΠΟΝ ΤΟΥ ΙΕΣΣΑΙΜΟΥ, followed by 26:2"),
    dict(vol=2, red=43, cap="1 Sam. xxvi. 20-xxviii. 1", first="1Sa 26:20", mid=True, full=377, read="ΚΑΘΩΣ ΚΑΤΑΔΙΩΚΕΙ Ο ΝΥΚΤΙΚΟΡΑΞ ΕΝ ΤΟΙΣ ΟΡΕΣΙΝ ΚΑΙ ΕΙΠΕΝ ΣΑΟΥΛ ΗΜΑΡΤΗΚΑ"),
    dict(vol=2, red=44, cap="1 Sam. xxviii. 2-21", first="1Sa 28:2", mid=False, full=378, read="ΚΑΙ ΕΙΠΕΝ ΔΑΥΕΙΔ ΠΡΟΣ ΑΓΧΟΥΣ ΟΥΤΩ ΝΥΝ ΓΝΩΣΗ Α ΠΟΙΗΣΕΙ Ο ΔΟΥΛΟΣ ΣΟΥ"),
    dict(vol=2, red=45, cap="1 Sam. xxviii. 21-xxx. 2", first="1Sa 28:21", mid=True, full=379, read="ΙΔΟΥ ΔΗ ΗΚΟΥΣΕΝ Η ΔΟΥΛΗ ΣΟΥ ΤΗΣ ΦΩΝΗΣ ΣΟΥ ΚΑΙ ΕΘΕΜΗΝ ΤΗΝ ΨΥΧΗΝ ΜΟΥ ΕΝ ΤΗ ΧΕΙΡΙ ΜΟΥ"),
    dict(vol=2, red=46, cap="1 Sam. xxx. 2-21", first="1Sa 30:2", mid=True, full=380, read="ΜΕΓΑΛΟΥ ΟΥΚ ΕΘΑΝΑΤΩΣΑΝ ΑΝΔΡΑ ΚΑΙ ΓΥΝΑΙΚΑ ΑΛΛ ΗΧΜΑΛΩΤΕΥΣΑΝ"),
    dict(vol=2, red=47, cap="1 Sam. xxx. 21-xxxi. 12", first="1Sa 30:21", mid=True, full=381, read="ΤΟΥ ΛΑΟΥ ΚΑΙ ΗΡΩΤΗΣΑΝ ΑΥΤΟΝ ΕΙΣ ΕΙΡΗΝΗΝ ΚΑΙ ΑΠΕΚΡΙΘΗ ΠΑΣ ΑΝΗΡ ΛΟΙΜΟΣ"),
    dict(vol=2, red=48, cap="1 Sam. xxxi. 12-2 Sam. i. 12", first="1Sa 31:12", mid=True, full=382, read="ΑΠΟ ΤΟΥ ΤΕΙΧΟΥΣ ΒΗΘΣΑΝ ΚΑΙ ΦΕΡΟΥΣΙΝ ΑΥΤΟΥΣ ΕΙΣ ΙΑΒΕΙΣ ΚΑΙ ΚΑΤΑΚΑΙΟΥΣΙΝ ΑΥΤΟΥΣ ΕΚΕΙ"),
    dict(vol=2, red=49, cap="2 Sam. i. 12-ii. 9", first="2Sa 1:12", mid=True, full=383, read="ΟΙΚΟΝ ΙΣΡΑΗΛ ΟΤΙ ΕΠΛΗΓΗΣΑΝ ΕΝ ΡΟΜΦΑΙΑ ΚΑΙ ΕΙΠΕΝ ΔΑΥΕΙΔ ΤΩ ΠΑΙΔΑΡΙΩ ΤΩ ΑΠΑΓΓΕΛΛΟΝΤΙ"),
    dict(vol=2, red=50, cap="2 Sam. ii. 9-29", first="2Sa 2:9", mid=True, full=384, read="ΚΑΙ ΕΠΙ ΠΑΝΤΑ ΙΣΡΑΗΛ ΤΕΣΣΕΡΑΚΟΝΤΑ ΕΤΩΝ ΙΕΒΟΣΘΕ ΥΙΟΣ ΣΑΟΥΛ ΟΤΕ ΕΒΑΣΙΛΕΥΣΕΝ"),
    dict(vol=2, red=51, cap="2 Sam. ii. 30-iii. 20", first="2Sa 2:30", mid=False, full=385, read="ΚΑΙ ΙΩΑΒ ΑΝΕΣΤΡΕΨΕΝ ΑΠΟ ΟΠΙΣΘΕΝ ΑΒΕΝΝΗΡ ΚΑΙ ΣΥΝΗΘΡΟΙΣΕΝ ΠΑΝΤΑ ΤΟΝ ΛΑΟΝ"),
    dict(vol=2, red=52, cap="2 Sam. iii. 20-39", first="2Sa 3:20", mid=True, full=386, read="ΑΝΔΡΕΣ ΚΑΙ ΕΠΟΙΗΣΕΝ ΔΑΥΕΙΔ ΤΩ ΑΒΕΝΝΗΡ ΚΑΙ ΤΟΙΣ ΑΝΔΡΑΣΙΝ ΤΟΙΣ ΜΕΤ ΑΥΤΟΥ ΠΟΤΟΝ"),
    dict(vol=2, red=53, cap="2 Sam. iii. 39-v. 6", first="2Sa 3:39", mid=True, full=387, read="ΠΟΝΗΡΑ ΚΑΤΑ ΤΗΝ ΚΑΚΙΑΝ ΑΥΤΟΥ ΚΑΙ ΗΚΟΥΣΕΝ ΜΕΜΦΙΒΟΣΘΕ ΥΙΟΣ ΣΑΟΥΛ"),
    dict(vol=2, red=54, cap="2 Sam. v. 6-vi. 6", first="2Sa 5:6", mid=True, full=388, read="ΚΑΙ ΕΡΡΕΘΗ ΤΩ ΔΑΥΕΙΔ ΟΥΚ ΕΙΣΕΛΕΥΣΗ ΩΔΕ ΟΤΙ ΑΝΤΕΣΤΗΣΑΝ ΟΙ ΤΥΦΛΟΙ"),
    dict(vol=2, red=55, cap="2 Sam. vi. 6-vii. 6", first="2Sa 6:6", mid=True, full=389, read="ΚΑΙ ΕΞΕΤΕΙΝΕΝ ΟΖΑ ΤΗΝ ΧΕΙΡΑ ΑΥΤΟΥ ΕΠΙ ΤΗΝ ΚΙΒΩΤΟΝ ΤΟΥ ΘΥ ΚΑΤΑΣΧΕΙΝ ΑΥΤΗΝ"),
    dict(vol=2, red=56, cap="2 Sam. vii. 6-27", first="2Sa 7:6", mid=True, full=390, read="ΕΝ ΟΙΚΩ ΑΦ ΗΣ ΗΜΕΡΑΣ ΑΝΗΓΑΓΟΝ ΤΟΥΣ ΥΙΟΥΣ ΙΣΡΑΗΛ ΕΞ ΑΙΓΥΠΤΟΥ ΕΩΣ ΤΗΣ ΗΜΕΡΑΣ ΤΑΥΤΗΣ"),
    dict(vol=2, red=57, cap="2 Sam. vii. 28-ix. 3", first="2Sa 7:28", mid=False, full=391, read="ΚΑΙ ΝΥΝ ΚΕ ΜΟΥ ΚΕ ΣΥ ΕΙ Ο ΘΣ ΚΑΙ ΟΙ ΛΟΓΟΙ ΣΟΥ ΕΣΟΝΤΑΙ ΑΛΗΘΙΝΟΙ"),
    dict(vol=2, red=58, cap="2 Sam. ix. 3-x. 9", first="2Sa 9:3", mid=True, full=392, read="ΟΙΚΩ ΣΑΟΥΛ ΕΤΙ ΑΝΗΡ ΚΑΙ ΠΟΙΗΣΩ ΜΕΤ ΑΥΤΟΥ ΕΛΕΟΣ ΘΥ ΚΑΙ ΕΙΠΕΝ ΣΕΙΒΑ ΠΡΟΣ ΤΟΝ ΒΑΣΙΛΕΑ"),
    dict(vol=2, red=59, cap="2 Sam. x. 9-xi. 12", first="2Sa 10:9", mid=True, full=393, read="ΚΑΙ ΠΑΡΕΤΑΞΑΝΤΟ ΕΞ ΕΝΑΝΤΙΑΣ ΣΥΡΙΑΣ ΚΑΙ ΤΟ ΚΑΤΑΛΟΙΠΟΝ ΤΟΥ ΛΑΟΥ ΕΔΩΚΕΝ ΕΝ ΧΕΙΡΙ ΑΒΕΣΣΑ"),
    dict(vol=2, red=60, cap="2 Sam. xi. 12-xii. 4", first="2Sa 11:12", mid=True, full=394, read="ΚΑΙ ΤΗ ΕΠΑΥΡΙΟΝ ΚΑΙ ΕΚΑΛΕΣΕΝ ΑΥΤΟΝ ΔΑΥΕΙΔ ΚΑΙ ΕΦΑΓΕΝ ΕΝΩΠΙΟΝ ΑΥΤΟΥ"),
    dict(vol=2, red=61, cap="2 Sam. xii. 4-25", first="2Sa 12:4", mid=True, full=395, read="ΤΩ ΑΝΔΡΙ ΤΩ ΕΛΘΟΝΤΙ ΠΡΟΣ ΑΥΤΟΝ ΚΑΙ ΕΘΥΜΩΘΗ ΟΡΓΗ ΔΑΥΕΙΔ ΣΦΟΔΡΑ"),
    dict(vol=2, red=62, cap="2 Sam. xii. 25-xiii. 15", first="2Sa 12:25", mid=True, full=396, read="ΤΟ ΟΝΟΜΑ ΑΥΤΟΥ ΙΔΕΔΙΑ ΕΝΕΚΕΝ ΚΥ ΚΑΙ ΕΠΟΛΕΜΗΣΕΝ ΙΩΑΒ ΕΝ ΡΑΒΒΑΘ"),
    dict(vol=2, red=63, cap="2 Sam. xiii. 15-34", first="2Sa 13:15", mid=True, full=397, read="ΚΑΙ ΕΙΠΕΝ ΑΥΤΗ ΑΜΝΩΝ ΑΝΑΣΤΗΘΙ ΚΑΙ ΠΟΡΕΥΟΥ ΚΑΙ ΕΙΠΕΝ ΑΥΤΩ ΘΗΜΑΡ"),
    dict(vol=2, red=64, cap="2 Sam. xiii. 34-xiv. 17", first="2Sa 13:34", mid=True, full=398, read="ΤΟ ΠΑΙΔΑΡΙΟΝ Ο ΣΚΟΠΟΣ ΤΟΥΣ ΟΦΘΑΛΜΟΥΣ ΑΥΤΟΥ ΚΑΙ ΕΙΔΕΝ ΚΑΙ ΙΔΟΥ ΛΑΟΣ ΠΟΛΥΣ ΠΟΡΕΥΟΜΕΝΟΣ"),
    dict(vol=2, red=65, cap="2 Sam. xiv. 17-xv. 1", first="2Sa 14:17", mid=True, full=399, read="ΘΥΣΙΑΝ ΟΤΙ ΚΑΘΩΣ ΑΓΓΕΛΟΣ ΘΥ ΟΥΤΩΣ Ο ΚΥΡΙΟΣ ΜΟΥ Ο ΒΑΣΙΛΕΥΣ ΤΟΥ ΑΚΟΥΕΙΝ ΤΟ ΑΓΑΘΟΝ"),
    dict(vol=2, red=66, cap="2 Sam. xv. 2-23", first="2Sa 15:2", mid=False, full=400, read="ΚΑΙ ΩΡΘΡΙΣΕΝ ΑΒΕΣΣΑΛΩΜ ΚΑΙ ΕΣΤΗ ΑΝΑ ΧΕΙΡΑ ΤΗΣ ΠΥΛΗΣ ΚΑΙ ΕΓΕΝΕΤΟ ΠΑΣ ΑΝΗΡ"),
    dict(vol=2, red=67, cap="2 Sam. xv. 23-xvi. 8", first="2Sa 15:23", mid=True, full=401, read="ΤΗΝ ΕΡΗΜΟΝ ΚΑΙ ΙΔΟΥ ΚΑΙ ΓΕ ΣΑΔΩΚ ΚΑΙ ΠΑΝΤΕΣ ΟΙ ΛΕΥΙΤΑΙ ΜΕΤ ΑΥΤΟΥ ΑΙΡΟΝΤΕΣ ΤΗΝ ΚΙΒΩΤΟΝ"),
    dict(vol=2, red=68, cap="2 Sam. xvi. 8-xvii. 9", first="2Sa 16:8", mid=True, full=402, read="ΑΝΤ ΑΥΤΟΥ ΚΑΙ ΕΔΩΚΕΝ ΚΣ ΤΗΝ ΒΑΣΙΛΕΙΑΝ ΕΝ ΧΕΙΡΙ ΑΒΕΣΣΑΛΩΜ ΤΟΥ ΥΙΟΥ ΣΟΥ"),
    dict(vol=2, red=69, cap="2 Sam. xvii. 9-28", first="2Sa 17:9", mid=True, full=403, read="ΕΓΕΝΗΘΗ ΘΡΑΥΣΙΣ ΕΝ ΤΩ ΛΑΩ ΤΩ ΟΠΙΣΩ ΑΒΕΣΣΑΛΩΜ ΚΑΙ ΓΕ ΑΥΤΟΣ ΥΙΟΣ ΔΥΝΑΜΕΩΣ"),
    dict(vol=2, red=70, cap="2 Sam. xvii. 28-xviii. 19", first="2Sa 17:28", mid=True, full=404, read="ΚΑΙ ΚΥΑΜΟΝ ΚΑΙ ΦΑΚΟΝ ΚΑΙ ΜΕΛΙ ΚΑΙ ΒΟΥΤΥΡΟΝ ΚΑΙ ΠΡΟΒΑΤΑ"),
    dict(vol=2, red=71, cap="2 Sam. xviii. 19-xix. 5", first="2Sa 18:19", mid=True, full=405, read="ΚΑΙ ΕΥΑΓΓΕΛΙΩ ΤΩ ΒΑΣΙΛΕΙ ΟΤΙ ΕΚΡΙΝΕΝ ΑΥΤΩ ΚΣ ΕΚ ΧΕΙΡΟΣ ΤΩΝ ΕΧΘΡΩΝ ΑΥΤΟΥ"),
    dict(vol=2, red=72, cap="2 Sam. xix. 5-21", first="2Sa 19:5", mid=True, full=406, read="ΚΑΙ ΤΩΝ ΘΥΓΑΤΕΡΩΝ ΣΟΥ ΚΑΙ ΤΗΝ ΨΥΧΗΝ ΤΩΝ ΓΥΝΑΙΚΩΝ ΣΟΥ ΚΑΙ ΤΩΝ ΠΑΛΛΑΚΩΝ ΣΟΥ"),
    dict(vol=2, red=73, cap="2 Sam. xix. 22-41", first="2Sa 19:22", mid=False, full=407, read="ΚΑΙ ΕΙΠΕΝ ΔΑΥΕΙΔ ΤΙ ΕΜΟΙ ΚΑΙ ΥΜΙΝ ΥΙΟΙ ΣΑΡΟΥΙΑΣ ΟΤΙ ΓΙΝΕΣΘΕ ΜΟΙ ΣΗΜΕΡΟΝ ΕΙΣ ΕΠΙΒΟΥΛΟΝ"),
    dict(vol=2, red=74, cap="2 Sam. xix. 41-xx. 15", first="2Sa 19:41", mid=True, full=408, read="ΟΙΚΟΝ ΑΥΤΟΥ ΤΟΝ ΙΟΡΔΑΝΗΝ ΚΑΙ ΠΑΝΤΕΣ ΑΝΔΡΕΣ ΔΑΥΕΙΔ ΜΕΤ ΑΥΤΟΥ"),
    dict(vol=2, red=75, cap="2 Sam. xx. 15-xxi. 8", first="2Sa 20:15", mid=True, full=409, read="ΠΟΛΙΝ ΚΑΙ ΕΣΤΗ ΕΝ ΤΩ ΠΡΟΤΕΙΧΙΣΜΑΤΙ ΚΑΙ ΠΑΣ Ο ΛΑΟΣ Ο ΜΕΤΑ ΙΩΑΒ ΕΝΟΟΥΣΑΝ ΚΑΤΑΒΑΛΕΙΝ ΤΟ ΤΕΙΧΟΣ"),
    dict(vol=2, red=76, cap="2 Sam. xxi. 8-xxii. 4", first="2Sa 21:8", mid=True, full=410, read="ΚΑΙ ΤΟΥΣ ΠΕΝΤΕ ΥΙΟΥΣ ΜΕΡΟΒ ΘΥΓΑΤΡΟΣ ΣΑΟΥΛ ΟΥΣ ΕΤΕΚΕΝ ΤΩ ΕΣΔΡΙΗΛ ΤΩ ΥΙΩ ΒΕΡΖΕΛΛΕΙ"),
    dict(vol=2, red=77, cap="2 Sam. xxii. 4-40", first="2Sa 22:4", mid=True, full=411, read="ΕΚ ΤΩΝ ΕΧΘΡΩΝ ΜΟΥ ΣΩΘΗΣΟΜΑΙ ΟΤΙ ΠΕΡΙΕΣΧΟΝ ΜΕ ΣΥΝΤΡΙΜΜΟΙ ΘΑΝΑΤΟΥ"),
    dict(vol=2, red=78, cap="2 Sam. xxii. 40-xxiii. 16", first="2Sa 22:40", mid=True, full=412, read="ΤΟΥΣ ΕΠΑΝΙΣΤΑΜΕΝΟΥΣ ΜΟΙ ΥΠΟΚΑΤΩ ΜΟΥ ΚΑΙ ΤΟΥΣ ΕΧΘΡΟΥΣ ΜΟΥ ΕΔΩΚΑΣ ΜΟΙ ΝΩΤΟΝ"),
    dict(vol=2, red=79, cap="2 Sam. xxiii. 16-xxiv. 9", first="2Sa 23:16", mid=True, full=413, read="ΚΑΙ ΠΑΡΕΓΕΝΗΘΗΣΑΝ ΠΡΟΣ ΔΑΥΕΙΔ ΚΑΙ ΟΥΚ ΕΒΟΥΛΕΤΟ ΠΙΕΙΝ ΑΥΤΟ ΚΑΙ ΕΣΠΕΙΣΕΝ ΑΥΤΟ ΤΩ ΚΩ"),
    dict(vol=2, red=80, cap="2 Sam. xxiv. 9-25", first="2Sa 24:9", mid=True, full=414, read="ΑΝΔΡΩΝ ΔΥΝΑΜΕΩΣ ΣΠΩΜΕΝΩΝ ΡΟΜΦΑΙΑΝ ΚΑΙ ΑΝΗΡ ΙΟΥΔΑ ΠΕΝΤΑΚΟΣΙΑΙ ΧΙΛΙΑΔΕΣ"),
    dict(vol=2, red=81, cap="2 Sam. xxiv. 25", first="2Sa 24:25", mid=True, full=415, read="ΕΠ ΕΣΧΑΤΩ ΟΤΙ ΜΙΚΡΟΝ ΗΝ ΕΝ ΠΡΩΤΟΙΣ ΚΑΙ ΕΠΗΚΟΥΣΕΝ ΚΣ ΤΗ ΓΗ"),
    dict(vol=2, red=82, cap="1 Kings i. 1-20", first="1Ki 1:1", mid=False, full=416, read="ΚΑΙ Ο ΒΑΣΙΛΕΥΣ ΔΑΥΕΙΔ ΠΡΕΣΒΥΤΕΡΟΣ ΠΡΟΒΕΒΗΚΩΣ ΗΜΕΡΑΙΣ ΚΑΙ ΠΕΡΙΕΒΑΛΛΟΝ ΑΥΤΟΝ ΙΜΑΤΙΟΙΣ"),
    dict(vol=2, red=83, cap="1 Kings i. 20-39", first="1Ki 1:20", mid=True, full=417, read="ΚΑΙ ΕΣΤΑΙ ΩΣ ΑΝ ΚΟΙΜΗΘΗ Ο ΚΥΡΙΟΣ ΜΟΥ Ο ΒΑΣΙΛΕΥΣ ΜΕΤΑ ΤΩΝ ΠΑΤΕΡΩΝ"),
    dict(vol=2, red=84, cap="1 Kings i. 39-ii. 3", first="1Ki 1:39", mid=True, full=418, read="ΣΑΔΩΚ Ο ΙΕΡΕΥΣ ΤΟ ΚΕΡΑΣ ΤΟΥ ΕΛΑΙΟΥ ΕΚ ΤΗΣ ΣΚΗΝΗΣ ΚΑΙ ΕΧΡΙΣΕΝ ΤΟΝ ΣΑΛΩΜΩΝ"),
    dict(vol=2, red=85, cap="1 Kings ii. 3-20", first="1Ki 2:3", mid=True, full=419, read="ΤΟΥ ΠΟΡΕΥΕΣΘΑΙ ΕΝ ΤΑΙΣ ΟΔΟΙΣ ΑΥΤΟΥ ΦΥΛΑΣΣΕΙΝ ΤΑΣ ΕΝΤΟΛΑΣ ΑΥΤΟΥ ΚΑΙ ΤΑ ΔΙΚΑΙΩΜΑΤΑ"),
    dict(vol=2, red=86, cap="1 Kings ii. 20-33", first="1Ki 2:20", mid=True, full=420, read="ΑΙΤΗΣΙΝ ΜΙΑΝ ΜΙΚΡΑΝ ΕΓΩ ΑΙΤΟΥΜΑΙ ΠΑΡΑ ΣΟΥ ΜΗ ΑΠΟΣΤΡΕΨΗΣ ΤΟ ΠΡΟΣΩΠΟΝ ΣΟΥ"),
    dict(vol=2, red=87, cap="1 Kings ii. 33-37", first="1Ki 2:33", mid=True, full=421, read="ΕΙΣ ΚΕΦΑΛΗΝ ΑΥΤΟΥ ΚΑΙ ΕΙΣ ΚΕΦΑΛΗΝ ΤΟΥ ΣΠΕΡΜΑΤΟΣ ΑΥΤΟΥ ΕΙΣ ΤΟΝ ΑΙΩΝΑ"),
    dict(vol=2, red=88, cap="1 Kings ii. 37-iii. 7", first="1Ki 2:37", mid=True, full=422, read="Ο ΒΑΣΙΛΕΥΣ ΕΝ ΤΗ ΗΜΕΡΑ ΕΚΕΙΝΗ ΚΑΙ ΕΙΠΕΝ ΣΕΜΕΕΙ ΠΡΟΣ ΤΟΝ ΒΑΣΙΛΕΑ ΑΓΑΘΟΝ ΤΟ ΡΗΜΑ"),
    dict(vol=2, red=89, cap="1 Kings iii. 7-26", first="1Ki 3:7", mid=True, full=423, read="ΤΗΝ ΕΙΣΟΔΟΝ ΜΟΥ ΟΔΕ ΔΟΥΛΟΣ ΣΟΥ ΕΝ ΜΕΣΩ ΤΟΥ ΛΑΟΥ ΣΟΥ ΟΝ ΕΞΕΛΕΞΩ"),
    dict(vol=2, red=90, cap="1 Kings iii. 26-iv. 24", first="1Ki 3:26", mid=True, full=424, read="ΘΑΝΑΤΩ ΜΗ ΘΑΝΑΤΩΣΗΤΕ ΑΥΤΟ ΚΑΙ ΑΥΤΗ ΕΙΠΕΝ ΜΗΤΕ ΕΜΟΙ ΜΗΤΕ ΑΥΤΗ ΕΣΤΩ"),
    dict(vol=2, red=91, cap="1 Kings iv. 24-v. 8", first="1Ki 4:24", mid=True, full=425, read="ΚΑΙ ΚΑΤΩΚΕΙ ΙΟΥΔΑΣ ΚΑΙ ΙΣΡΑΗΛ ΠΕΠΟΙΘΟΤΕΣ ΕΚΑΣΤΟΣ ΥΠΟ ΤΗΝ ΑΜΠΕΛΟΝ ΑΥΤΟΥ", nocheck=True,
         note="the page begins with Codex Alexandrinus' text of 3 Kgdms 4:24-25 in the order of the Hebrew text (ΚΑΙ ΚΑΤΩΚΕΙ ΙΟΥΔΑΣ ΚΑΙ ΙΣΡΑΗΛ ΠΕΠΟΙΘΟΤΕΣ, a verse that Swete's text has elsewhere); the caption gives iv. 24"),
    dict(vol=2, red=92, cap="1 Kings v. 8-vi. 12", first="1Ki 5:8", mid=True, full=426, read="ΠΑΝΤΩΝ ΩΝ ΑΠΕΣΤΑΛΚΑΣ ΠΡΟΣ ΜΕ ΕΓΩ ΠΟΙΗΣΩ ΠΑΝ ΘΕΛΗΜΑ ΣΟΥ"),
    dict(vol=2, red=93, cap="1 Kings vi. 13-28", first="1Ki 6:13", mid=False, full=427, read="ΚΑΙ Ο ΠΥΛΩΝ ΤΗΣ ΠΛΕΥΡΑΣ ΤΗΣ ΥΠΟΚΑΤΩΘΕΝ ΥΠΟ ΤΗΝ ΩΜΙΑΝ ΤΟΥ ΟΙΚΟΥ"),
    dict(vol=2, red=94, cap="1 Kings vi. 28-34, vii. 38-50", first="1Ki 6:28", mid=True, full=428, read="ΤΟΥ ΟΙΚΟΥ ΚΥΚΛΩ ΕΝΚΟΛΑΠΤΑ ΕΓΡΑΨΕΝ ΓΡΑΦΙΔΙ ΧΕΡΟΥΒΕΙΝ ΚΑΙ ΦΟΙΝΙΚΕΣ", ranges=[('1Ki 6:28', '1Ki 6:34'), ('1Ki 7:38', '1Ki 7:50')]),
    dict(vol=2, red=95, cap="1 Kings vii. 50, 1-16", first="1Ki 7:49", mid=True, full=429, read="ΑΥΛΗ ΟΙΚΟΥ ΚΥ Η ΕΣΩΤΑΤΗ ΚΑΙ ΤΟ ΑΙΛΑΜ ΤΟΥ ΟΙΚΟΥ ΤΟΥ ΚΑΤΑ ΠΡΟΣΩΠΟΝ ΤΟΥ ΝΑΟΥ", ranges=[('1Ki 7:1', '1Ki 7:16')], extra=['1Ki 7:49', '1Ki 7:50'], nocheck=True,
         note="the page begins with the end of the palace account in Codex Alexandrinus' wording (ΑΥΛΗ ΟΙΚΟΥ ΚΥ Η ΕΣΩΤΑΤΗ ΚΑΙ ΤΟ ΑΙΛΑΜ, words that Swete's 7:49 lacks) and goes on with 7:1; the caption gives vii. 50, 1-16, so Swete's 7:49-50 are credited to this page and to the preceding one"),
    dict(vol=2, red=96, cap="1 Kings vii. 16-33", first="1Ki 7:16", mid=True, full=430, read="ΚΑΙ ΥΠΟΚΑΤΩΘΕΝ ΤΩΝ ΛΕΟΝΤΩΝ ΚΑΙ ΤΩΝ ΒΟΩΝ ΧΩΡΑΘ ΕΡΓΟΝ ΚΑΤΑΒΑΣΕΩΣ"),
    dict(vol=2, red=97, cap="1 Kings vii. 33-37, viii. 1-15", first="1Ki 7:33", mid=True, full=431, read="ΜΕΣΟΝ ΣΟΚΧΩΘ ΚΑΙ ΑΝΑ ΜΕΣΟΝ ΣΙΡΑ ΚΑΙ ΕΔΩΚΕΝ Ο ΒΑΣΙΛΕΥΣ ΣΑΛΩΜΩΝ ΤΑ ΣΚΕΥΗ", ranges=[('1Ki 7:33', '1Ki 7:37'), ('1Ki 8:1', '1Ki 8:15')]),
    dict(vol=2, red=98, cap="1 Kings viii. 15-31", first="1Ki 8:15", mid=True, full=432, read="Ο ΕΛΑΛΗΣΕΝ ΕΝ ΤΩ ΣΤΟΜΑΤΙ ΑΥΤΟΥ ΠΕΡΙ ΔΑΥΕΙΔ ΤΟΥ ΠΡΣ ΜΟΥ ΚΑΙ ΕΝ ΤΑΙΣ ΧΕΡΣΙΝ ΑΥΤΟΥ ΕΠΛΗΡΩΣΕΝ"),
    dict(vol=2, red=99, cap="1 Kings viii. 31-46", first="1Ki 8:31", mid=True, full=433, read="ΕΝ ΤΩ ΟΙΚΩ ΤΟΥΤΩ ΚΑΙ ΣΥ ΕΙΣΑΚΟΥΣΗ ΕΚ ΤΟΥ ΟΥΡΑΝΟΥ ΚΑΙ ΠΟΙΗΣΕΙΣ ΚΑΙ ΚΡΙΝΕΙΣ ΤΟΝ ΛΑΟΝ ΣΟΥ"),
    dict(vol=2, red=100, cap="1 Kings viii. 46-61", first="1Ki 8:46", mid=True, full=434, read="ΑΙΧΜΑΛΩΤΙΖΟΝΤΕΣ ΑΥΤΟΥΣ ΕΙΣ ΓΗΝ ΤΟΥ ΕΧΘΡΟΥ ΜΑΚΡΑΝ ΚΑΙ ΕΓΓΥΣ ΚΑΙ ΕΠΙΣΤΡΕΨΟΥΣΙΝ ΚΑΡΔΙΑΣ ΑΥΤΩΝ", nocheck=True,
         note="Codex Alexandrinus' wording here differs from Swete's (Codex Vaticanus) text, so the opening words were identified by eye in Alexandrinus' wording of this verse"),
    dict(vol=2, red=101, cap="1 Kings viii. 61-ix. 8", first="1Ki 8:61", mid=True, full=435, read="ΑΙ ΚΑΡΔΙΑΙ ΗΜΩΝ ΤΕΛΕΙΑΙ ΠΡΟΣ ΚΝ ΤΟΝ ΘΝ ΗΜΩΝ ΚΑΙ ΟΣΙΩΣ ΠΟΡΕΥΕΣΘΑΙ ΕΝ ΤΟΙΣ ΠΡΟΣΤΑΓΜΑΣΙΝ ΑΥΤΟΥ"),
    dict(vol=2, red=102, cap="1 Kings ix. 8-24", first="1Ki 9:8", mid=True, full=436, read="ΚΑΙ ΕΡΟΥΣΙΝ ΕΝΕΚΑ ΤΙΝΟΣ ΕΠΟΙΗΣΕΝ ΚΣ ΟΥΤΩΣ ΤΗ ΓΗ ΤΑΥΤΗ ΚΑΙ ΤΩ ΟΙΚΩ ΤΟΥΤΩ"),
    dict(vol=2, red=103, cap="1 Kings ix. 24-x. 13", first="1Ki 9:26", mid=False, full=437, read="ΕΚ ΠΟΛΕΩΣ ΔΑΥΕΙΔ ΠΡΟΣ ΟΙΚΟΝ ΑΥΤΗΣ ΟΝ ΩΚΟΔΟΜΗΣΕΝ ΑΥΤΗ ΚΑΙ ΑΝΕΒΙΒΑΣΕΝ ΣΑΛΩΜΩΝ ΤΡΕΙΣ ΕΝ ΤΩ ΕΝΙΑΥΤΩ ΟΛΟΚΑΥΤΩΜΑΤΑ", nocheck=True,
         note="this page begins inside 3 Kgdms 9:24 in Codex Alexandrinus, which has 9:15-25 here in the order of the Hebrew text; Swete's text (Codex Vaticanus) has no verses 9:15-25 at this point, so the first verse of Swete's text on this page is 9:26"),
    dict(vol=2, red=104, cap="1 Kings x. 13-xi. 1", first="1Ki 10:13", mid=True, full=438, read="ΑΥΤΩ ΔΙΑ ΧΕΙΡΟΣ ΤΟΥ ΒΑΣΙΛΕΩΣ ΣΑΛΩΜΩΝ ΚΑΙ ΑΠΕΣΤΡΑΦΗ ΚΑΙ ΗΛΘΕΝ ΕΙΣ ΤΗΝ ΓΗΝ ΑΥΤΗΣ"),
    dict(vol=2, red=105, cap="1 Kings xi. 1-20", first="1Ki 11:1", mid=True, full=439, read="ΤΩΝ ΕΘΝΩΝ ΩΝ ΑΠΕΙΠΕΝ ΚΣ ΤΟΙΣ ΥΙΟΙΣ ΙΣΡΑΗΛ ΟΥΚ ΕΙΣΕΛΕΥΣΕΣΘΕ"),
    dict(vol=2, red=106, cap="1 Kings xi. 20-37", first="1Ki 11:20", mid=True, full=440, read="ΥΙΟΝ ΑΥΤΗΣ ΚΑΙ ΕΞΕΘΡΕΨΕΝ ΑΥΤΟΝ ΘΕΚΕΜΙΝΑ ΕΝ ΜΕΣΩ ΥΙΩΝ ΦΑΡΑΩ"),
    dict(vol=2, red=107, cap="1 Kings xi. 37-xii. 10", first="1Ki 11:37", mid=True, full=441, read="ΚΑΙ ΒΑΣΙΛΕΥΣΕΙΣ ΕΝ ΟΙΣ ΕΠΙΘΥΜΕΙ Η ΨΥΧΗ ΣΟΥ ΚΑΙ ΣΥ ΕΣΗ ΒΑΣΙΛΕΥΣ ΕΠΙ ΙΣΡΑΗΛ"),
    dict(vol=2, red=108, cap="1 Kings xii. 10-27", first="1Ki 12:10", mid=True, full=442, read="ΚΡΟΤΗΣ ΜΟΥ ΠΑΧΥΤΕΡΑ ΥΠΕΡ ΤΗΝ ΟΣΦΥΝ ΤΟΥ ΠΡΣ ΜΟΥ"),
    dict(vol=2, red=109, cap="1 Kings xii. 27-xiii. 9", first="1Ki 12:27", mid=True, full=443, read="ΚΑΙ ΕΠΙΣΤΡΑΦΗΣΕΤΑΙ ΚΑΡΔΙΑ ΤΟΥ ΛΑΟΥ ΠΡΟΣ ΚΝ"),
    dict(vol=2, red=110, cap="1 Kings xiii. 9-29", first="1Ki 13:9", mid=True, full=444, read="ΚΑΙ ΜΗ ΕΠΙΣΤΡΕΨΗΣ ΕΝ ΤΗ ΟΔΩ Η ΕΠΟΡΕΥΘΗΣ ΕΝ ΑΥΤΗ ΚΑΙ ΑΠΗΛΘΕΝ ΕΝ ΟΔΩ ΑΛΛΗ"),
    dict(vol=2, red=111, cap="1 Kings xiii. 29-xiv. 10", first="1Ki 13:29", mid=True, full=445, read="ΤΟΥ ΘΥ ΚΑΙ ΕΠΕΘΗΚΕΝ ΑΥΤΟ ΕΠΙ ΤΟΝ ΟΝΟΝ ΚΑΙ ΕΠΕΣΤΡΕΨΕΝ ΑΥΤΟΝ"),
    dict(vol=2, red=112, cap="1 Kings xiv. 10-28", first="1Ki 14:21", mid=False, full=446, read="ΑΠΟΛΕΛΕΙΜΜΕΝΟΝ ΕΝ ΙΣΡΑΗΛ ΚΑΙ ΕΠΙΛΕΞΩ ΟΠΙΣΩ ΟΙΚΟΥ ΙΕΡΟΒΟΑΜ ΚΑΘΩΣ ΕΠΙΛΕΓΕΤΑΙ Η ΚΟΠΡΟΣ", nocheck=True,
         note="the page begins inside 3 Kgdms 14:10, in the passage 14:1-20 that Codex Alexandrinus contains but Codex Vaticanus, and therefore Swete's Greek, lacks; the first verse of Swete's text on this page is 14:21"),
    dict(vol=2, red=113, cap="1 Kings xiv. 28-xv. 18", first="1Ki 14:28", mid=True, full=447, read="Ο ΒΑΣΙΛΕΥΣ ΕΙΣ ΟΙΚΟΝ ΚΥ ΚΑΙ ΗΡΟΝ ΑΥΤΑ ΟΙ ΠΑΡΑΤΡΕΧΟΝΤΕΣ"),
    dict(vol=2, red=114, cap="1 Kings xv. 18-xvi. 4", first="1Ki 15:18", mid=True, full=448, read="ΔΙΑΘΟΥ ΔΙΑΘΗΚΗΝ ΑΝΑ ΜΕΣΟΝ ΕΜΟΥ ΚΑΙ ΑΝΑ ΜΕΣΟΝ ΣΟΥ"),
    dict(vol=2, red=115, cap="1 Kings xvi. 4-25", first="1Ki 16:4", mid=True, full=449, read="ΑΥΤΟΝ ΤΑ ΠΕΤΕΙΝΑ ΤΟΥ ΟΥΡΑΝΟΥ ΚΑΙ ΤΑ ΛΟΙΠΑ ΤΩΝ ΛΟΓΩΝ ΒΑΑΣΑ"),
    dict(vol=2, red=116, cap="1 Kings xvi. 25-xvii. 13", first="1Ki 16:25", mid=True, full=450, read="ΖΑΜΒΡΕΙ ΤΟ ΠΟΝΗΡΟΝ ΕΝΩΠΙΟΝ ΚΥ ΚΑΙ ΕΠΟΝΗΡΕΥΣΑΤΟ ΥΠΕΡ ΠΑΝΤΑΣ ΤΟΥΣ ΓΕΝΟΜΕΝΟΥΣ"),
    dict(vol=2, red=117, cap="1 Kings xvii. 13-xviii. 10", first="1Ki 17:13", mid=True, full=451, read="ΕΝ ΠΡΩΤΟΙΣ ΚΑΙ ΕΞΟΙΣΕΙΣ ΜΟΙ ΣΑΥΤΗ ΔΕ ΚΑΙ ΤΟΙΣ ΤΕΚΝΟΙΣ ΣΟΥ ΠΟΙΗΣΕΙΣ ΕΠ ΕΣΧΑΤΩ"),
    dict(vol=2, red=118, cap="1 Kings xviii. 10-28", first="1Ki 18:10", mid=True, full=452, read="ΤΗΝ ΒΑΣΙΛΕΙΑΝ ΚΑΙ ΤΑΣ ΧΩΡΑΣ ΑΥΤΗΣ ΟΤΙ ΟΥΧ ΕΥΡΗΚΕΝ ΣΕ ΚΑΙ ΝΥΝ ΣΥ ΛΕΓΕΙΣ"),
    dict(vol=2, red=119, cap="1 Kings xviii. 28-xix. 1", first="1Ki 18:28", mid=True, full=453, read="ΜΑΣΤΑΙΣ ΕΩΣ ΕΚΧΥΣΕΩΣ ΑΙΜΑΤΟΣ ΕΠ ΑΥΤΟΥΣ ΚΑΙ ΕΓΕΝΕΤΟ ΩΣ ΠΑΡΗΛΘΕΝ ΤΟ ΜΕΣΗΜΒΡΙΝΟΝ"),
    dict(vol=2, red=120, cap="1 Kings xix. 1-19", first="1Ki 19:1", mid=True, full=454, read="ΓΥΝΑΙΚΙ ΑΥΤΟΥ ΠΑΝΤΑ Α ΕΠΟΙΗΣΕΝ ΗΛΕΙΟΥ ΚΑΙ ΩΣ ΑΠΕΚΤΕΙΝΕΝ ΤΟΥΣ ΠΡΟΦΗΤΑΣ ΕΝ ΡΟΜΦΑΙΑ"),
    dict(vol=2, red=121, cap="1 Kings xix. 19-21, xxi. 1-15", first="1Ki 19:19", mid=True, full=455, read="ΔΩΔΕΚΑ ΚΑΙ ΑΥΤΟΣ ΕΝ ΤΟΙΣ ΔΩΔΕΚΑ ΚΑΙ ΕΠΗΛΘΕΝ ΕΠ ΑΥΤΟΝ ΚΑΙ ΕΠΕΡΡΙΨΕΝ ΤΗΝ ΜΗΛΩΤΗΝ ΑΥΤΟΥ ΕΠ ΑΥΤΟΝ", ranges=[('1Ki 19:19', '1Ki 19:21'), ('1Ki 21:1', '1Ki 21:15')]),
    dict(vol=2, red=122, cap="1 Kings xxi. 15-33", first="1Ki 21:15", mid=True, full=456, read="ΚΑΙ ΕΓΕΝΟΝΤΟ ΔΙΑΚΟΣΙΟΙ ΤΡΙΑΚΟΝΤΑ"),
    dict(vol=2, red=123, cap="1 Kings xxi. 33-43, xx. 1-7", first="1Ki 21:33", mid=True, full=457, read="ΚΑΙ ΕΞΗΛΘΕΝ ΠΡΟΣ ΑΥΤΟΝ ΥΙΟΣ ΑΔΕΡ ΚΑΙ ΑΝΑΒΙΒΑΖΟΥΣΙΝ ΑΥΤΟΝ ΠΡΟΣ ΑΥΤΟΝ ΕΠΙ ΤΟ ΑΡΜΑ", ranges=[('1Ki 21:33', '1Ki 21:43'), ('1Ki 20:1', '1Ki 20:7')]),
    dict(vol=2, red=124, cap="1 Kings xx. 7-25", first="1Ki 20:7", mid=True, full=458, read="ΦΑΓΕ ΑΡΤΟΝ ΚΑΙ ΣΕΑΥΤΟΥ ΓΕΝΟΥ ΕΓΩ ΔΩΣΩ ΣΟΙ ΤΟΝ ΑΜΠΕΛΩΝΑ ΝΑΒΟΥΘΑΙ ΤΟΥ ΙΣΡΑΗΛΙΤΟΥ"),
    dict(vol=2, red=125, cap="1 Kings xx. 25-29, xxii. 1-17", first="1Ki 20:25", mid=True, full=459, read="ΑΥΤΟΝ ΙΕΖΑΒΕΛ Η ΓΥΝΗ ΑΥΤΟΥ ΚΑΙ ΕΒΔΕΛΥΧΘΗ ΣΦΟΔΡΑ ΠΟΡΕΥΕΣΘΑΙ ΟΠΙΣΩ ΤΩΝ ΒΔΕΛΥΓΜΑΤΩΝ", ranges=[('1Ki 20:25', '1Ki 20:29'), ('1Ki 22:1', '1Ki 22:17')]),
    dict(vol=2, red=126, cap="1 Kings xxii. 17-36", first="1Ki 22:17", mid=True, full=460, read="ΠΑΝΤΑ ΤΟΝ ΙΣΡΑΗΛ ΔΙΕΣΠΑΡΜΕΝΟΝ ΕΝ ΤΟΙΣ ΟΡΕΣΙΝ ΩΣ ΠΟΙΜΝΙΟΝ Ω ΟΥΚ ΕΣΤΙΝ ΠΟΙΜΗΝ"),
    dict(vol=2, red=127, cap="1 Kings xxii. 36-54", first="1Ki 22:36", mid=True, full=461, read="ΕΑΥΤΟΥ ΠΟΛΙΝ ΚΑΙ ΕΙΣ ΤΗΝ ΕΑΥΤΟΥ ΓΗΝ ΑΠΟΤΡΕΧΕΤΩ ΟΤΙ ΤΕΘΝΗΚΕΝ Ο ΒΑΣΙΛΕΥΣ"),
    dict(vol=2, red=128, cap="2 Kings i. 1-15", first="2Ki 1:1", mid=False, full=462, read="ΚΑΙ ΗΘΕΤΗΣΕΝ ΜΩΑΒ ΕΝ ΙΣΡΑΗΛ ΜΕΤΑ ΤΟ ΑΠΟΘΑΝΕΙΝ ΑΧΑΑΒ ΚΑΙ ΕΠΕΣΕΝ ΟΧΟΖΙΑΣ"),
    dict(vol=2, red=129, cap="2 Kings i. 15-ii. 12", first="2Ki 1:15", mid=True, full=463, read="ΚΑΙ ΑΝΕΣΤΗ ΗΛΙΟΥ ΚΑΙ ΚΑΤΕΒΗ ΜΕΤ ΑΥΤΟΥ ΠΡΟΣ ΤΟΝ ΒΑΣΙΛΕΑ"),
    dict(vol=2, red=130, cap="2 Kings ii. 12-iii. 8", first="2Ki 2:12", mid=True, full=464, read="ΑΥΤΑ ΕΙΣ ΔΥΟ ΡΗΓΜΑΤΑ ΚΑΙ ΥΨΩΣΕΝ ΤΗΝ ΜΗΛΩΤΗΝ ΗΛΙΟΥ Η ΕΠΕΣΕΝ ΕΠΑΝΩΘΕΝ ΕΛΙΣΑΙΕ"),
    dict(vol=2, red=131, cap="2 Kings iii. 9-iv. 1", first="2Ki 3:9", mid=False, full=465, read="ΚΑΙ ΕΠΟΡΕΥΘΗ Ο ΒΑΣΙΛΕΥΣ ΙΣΡΑΗΛ ΚΑΙ Ο ΒΑΣΙΛΕΥΣ ΙΟΥΔΑ ΚΑΙ Ο ΒΑΣΙΛΕΥΣ ΕΔΩΜ"),
    dict(vol=2, red=132, cap="2 Kings iv. 1-23", first="2Ki 4:1", mid=True, full=466, read="ΣΥ ΕΓΝΩΣ ΟΤΙ ΔΟΥΛΟΣ ΗΝ ΦΟΒΟΥΜΕΝΟΣ ΤΟΝ ΚΝ ΚΑΙ Ο ΔΑΝΙΣΤΗΣ ΗΛΘΕΝ ΛΑΒΕΙΝ ΤΟΥΣ ΔΥΟ ΥΙΟΥΣ ΜΟΥ"),
    dict(vol=2, red=133, cap="2 Kings iv. 24-41", first="2Ki 4:24", mid=False, full=467, read="ΚΑΙ ΕΠΕΣΑΞΕΝ ΤΗΝ ΟΝΟΝ ΚΑΙ ΕΙΠΕΝ ΠΡΟΣ ΤΟ ΠΑΙΔΑΡΙΟΝ ΑΥΤΗΣ ΑΠΕ ΠΟΡΕΥΟΥ"),
    dict(vol=2, red=134, cap="2 Kings iv. 41-v. 15", first="2Ki 4:41", mid=True, full=468, read="ΚΑΙ ΕΙΠΕΝ ΕΓΧΕΑΤΕ ΤΩ ΛΑΩ ΚΑΙ ΕΣΘΙΕΤΩΣΑΝ ΚΑΙ ΟΥΚ ΕΓΕΝΗΘΗ ΕΚΕΙ ΡΗΜΑ ΠΟΝΗΡΟΝ ΕΝ ΤΩ ΛΕΒΗΤΙ"),
    dict(vol=2, red=135, cap="2 Kings v. 15-vi. 6", first="2Ki 5:15", mid=True, full=469, read="ΟΥΚ ΕΣΤΙΝ ΘΣ ΕΝ ΠΑΣΗ ΤΗ ΓΗ ΟΤΙ ΑΛΛ Η ΕΝ ΤΩ ΙΣΡΑΗΛ ΚΑΙ ΝΥΝ ΛΑΒΕ ΤΗΝ ΕΥΛΟΓΙΑΝ"),
    dict(vol=2, red=136, cap="2 Kings vi. 6-25", first="2Ki 6:6", mid=True, full=470, read="ΚΑΙ ΑΠΕΚΝΙΣΕΝ ΞΥΛΟΝ ΚΑΙ ΕΡΡΙΨΕΝ ΕΚΕΙ ΚΑΙ ΕΠΕΠΟΛΑΣΕΝ ΤΟ ΣΙΔΗΡΙΟΝ"),
    dict(vol=2, red=137, cap="2 Kings vi. 25-vii. 8", first="2Ki 6:25", mid=True, full=471, read="ΚΕΦΑΛΗ ΟΝΟΥ ΠΕΝΤΗΚΟΝΤΑ ΣΙΚΛΩΝ ΑΡΓΥΡΙΟΥ ΚΑΙ ΤΕΤΑΡΤΟΝ ΤΟΥ ΚΑΒ ΚΟΠΡΟΥ ΠΕΡΙΣΤΕΡΩΝ ΠΕΝΤΕ ΣΙΚΛΩΝ ΑΡΓΥΡΙΟΥ"),
    dict(vol=2, red=138, cap="2 Kings vii. 8-viii. 4", first="2Ki 7:8", mid=True, full=472, read="ΠΑΡΕΜΒΟΛΗΣ ΚΑΙ ΕΙΣΗΛΘΟΝ ΕΙΣ ΣΚΗΝΗΝ ΜΙΑΝ ΚΑΙ ΕΦΑΓΟΝ ΚΑΙ ΕΠΙΟΝ ΚΑΙ ΗΡΑΝ ΕΚΕΙΘΕΝ ΑΡΓΥΡΙΟΝ ΚΑΙ ΧΡΥΣΙΟΝ"),
    dict(vol=2, red=139, cap="2 Kings viii. 4-22", first="2Ki 8:4", mid=True, full=473, read="ΤΟ ΠΑΙΔΑΡΙΟΝ ΕΛΙΣΑΙΕ ΤΟΥ ΑΝΘΡΩΠΟΥ ΤΟΥ ΘΥ ΛΕΓΩΝ ΔΙΗΓΗΣΑΙ ΔΗ ΜΟΙ ΠΑΝΤΑ ΤΑ ΜΕΓΑΛΑ"),
    dict(vol=2, red=140, cap="2 Kings viii. 23-ix. 13", first="2Ki 8:23", mid=False, full=474, read="ΚΑΙ ΤΑ ΛΟΙΠΑ ΤΩΝ ΛΟΓΩΝ ΙΩΡΑΜ ΚΑΙ ΠΑΝΤΑ ΟΣΑ ΕΠΟΙΗΣΕΝ ΟΥΧΙ ΤΑΥΤΑ ΓΕΓΡΑΜΜΕΝΑ"),
    dict(vol=2, red=141, cap="2 Kings ix. 14-29", first="2Ki 9:14", mid=False, full=475, read="ΚΑΙ ΣΥΝΕΣΤΡΑΦΗ ΙΟΥ ΥΙΟΣ ΙΩΣΑΦΑΤ ΥΙΟΥ ΝΑΜΕΣΣΑ ΠΡΟΣ ΙΩΡΑΜ"),
    dict(vol=2, red=142, cap="2 Kings ix. 30-x. 11", first="2Ki 9:30", mid=False, full=476, read="ΚΑΙ ΗΛΘΕΝ ΙΟΥ ΕΙΣ ΙΣΡΑΗΛ ΚΑΙ ΙΕΖΑΒΕΛ ΗΚΟΥΣΕΝ"),
    dict(vol=2, red=143, cap="2 Kings x. 11-30", first="2Ki 10:11", mid=True, full=477, read="ΩΣΤΕ ΜΗ ΚΑΤΑΛΙΠΕΙΝ ΑΥΤΟΥ ΚΑΤΑΛΕΙΜΜΑ ΚΑΙ ΑΝΕΣΤΗ ΚΑΙ ΕΠΟΡΕΥΘΗ ΕΙΣ ΣΑΜΑΡΙΑΝ"),
    dict(vol=2, red=144, cap="2 Kings x. 30-xi. 14", first="2Ki 10:30", mid=True, full=478, read="ΥΙΟΙ ΤΕΤΑΡΤΟΙ ΚΑΘΗΣΟΝΤΑΙ ΣΟΙ ΕΠΙ ΘΡΟΝΟΥ ΙΣΡΑΗΛ ΚΑΙ ΙΟΥ ΟΥΚ ΕΦΥΛΑΞΕΝ ΠΟΡΕΥΕΣΘΑΙ ΕΝ ΝΟΜΩ ΚΥ"),
    dict(vol=2, red=145, cap="2 Kings xi. 14-xii. 12", first="2Ki 11:14", mid=True, full=479, read="ΚΡΙΜΑ ΚΑΙ ΟΙ ΩΔΟΙ ΚΑΙ ΑΙ ΣΑΛΠΙΓΓΕΣ ΠΡΟΣ ΤΟΝ ΒΑΣΙΛΕΑ ΚΑΙ ΠΑΣ Ο ΛΑΟΣ ΤΗΣ ΓΗΣ ΧΑΙΡΩΝ"),
    dict(vol=2, red=146, cap="2 Kings xii. 12-xiii. 10", first="2Ki 12:12", mid=True, full=480, read="ΚΑΙ ΤΟΙΣ ΤΕΧΝΙΤΑΙΣ ΚΑΙ ΤΟΙΣ ΛΑΤΟΜΟΙΣ ΤΩΝ ΛΙΘΩΝ ΤΟΥ ΚΤΗΣΑΣΘΑΙ ΞΥΛΑ ΚΑΙ ΛΙΘΟΥΣ", nocheck=True,
         note="4 Kgdms 12:12 is divided between this page and the preceding one, as both captions show (xii. 12); the first line reads ΚΑΙ ΤΟΙΣ ΤΕΧΝΙΤΑΙΣ where Swete's text has καὶ τοῖς τειχισταῖς"),
    dict(vol=2, red=147, cap="2 Kings xiii. 10-xiv. 6", first="2Ki 13:10", mid=True, full=481, read="ΕΞ ΚΑΙ ΔΕΚΑ ΕΤΗ ΚΑΙ ΕΠΟΙΗΣΕΝ ΤΟ ΠΟΝΗΡΟΝ ΕΝ ΟΦΘΑΛΜΟΙΣ ΚΥ ΟΥΚ ΑΠΕΣΤΗ ΑΠΟ ΠΑΣΩΝ ΤΩΝ ΑΜΑΡΤΙΩΝ ΙΕΡΟΒΟΑΜ"),
    dict(vol=2, red=148, cap="2 Kings xiv. 6-26", first="2Ki 14:6", mid=True, full=482, read="ΚΣ ΛΕΓΩΝ ΟΥΚ ΑΠΟΘΑΝΟΥΝΤΑΙ ΠΑΤΕΡΕΣ ΥΠΕΡ ΥΙΩΝ ΚΑΙ ΥΙΟΙ ΟΥΚ ΑΠΟΘΑΝΟΥΝΤΑΙ ΥΠΕΡ ΠΑΤΕΡΩΝ"),
    dict(vol=2, red=149, cap="2 Kings xiv. 26-xv. 20", first="2Ki 14:26", mid=True, full=483, read="ΣΥΝΚΕΧΥΜΕΝΟΥΣ ΚΑΙ ΕΣΠΑΝΙΣΜΕΝΟΥΣ ΚΑΙ ΕΓΚΑΤΑΛΕΛΕΙΜΜΕΝΟΥΣ ΚΑΙ ΟΥΚ ΗΝ Ο ΒΟΗΘΩΝ ΤΩ ΙΣΡΑΗΛ"),
    dict(vol=2, red=150, cap="2 Kings xv. 20-xvi. 3", first="2Ki 15:20", mid=True, full=484, read="ΤΟ ΑΡΓΥΡΙΟΝ ΕΠΙ ΤΟΝ ΙΣΡΑΗΛ ΕΠΙ ΠΑΝ ΔΥΝΑΤΟΝ ΙΣΧΥΙ ΔΟΥΝΑΙ ΤΩ ΒΑΣΙΛΕΙ ΑΣΣΥΡΙΩΝ"),
    dict(vol=2, red=151, cap="2 Kings xvi. 3-xvii. 1", first="2Ki 16:3", mid=True, full=485, read="ΚΑΤΑ ΤΑ ΒΔΕΛΥΓΜΑΤΑ ΤΩΝ ΕΘΝΩΝ ΩΝ ΕΞΗΡΕΝ ΚΣ ΑΠΟ ΠΡΟΣΩΠΟΥ ΤΩΝ ΥΙΩΝ ΙΣΡΑΗΛ"),
    dict(vol=2, red=152, cap="2 Kings xvii. 1-21", first="2Ki 17:1", mid=True, full=486, read="ΥΙΟΣ ΗΛΑ ΕΝ ΣΑΜΑΡΕΙΑ ΕΝΝΕΑ ΕΤΗ ΚΑΙ ΕΠΟΙΗΣΕΝ ΤΟ ΠΟΝΗΡΟΝ ΕΝ ΟΦΘΑΛΜΟΙΣ ΚΥ"),
    dict(vol=2, red=153, cap="2 Kings xvii. 21-40", first="2Ki 17:21", mid=True, full=487, read="ΚΑΙ ΕΞΕΩΣΕΝ ΙΕΡΟΒΟΑΜ ΤΟΝ ΙΣΡΑΗΛ ΕΞΟΠΙΣΘΕΝ ΚΥ ΚΑΙ ΕΞΗΜΑΡΤΗΣΕΝ ΑΥΤΟΥΣ ΑΜΑΡΤΙΑΝ ΜΕΓΑΛΗΝ"),
    dict(vol=2, red=154, cap="2 Kings xvii. 40-xviii. 20", first="2Ki 17:40", mid=True, full=488, read="ΚΡΙΜΑ ΑΥΤΩΝ Ο ΑΥΤΟΙ ΠΟΙΟΥΣΙΝ ΚΑΙ ΗΣΑΝ ΤΑ ΕΘΝΗ ΤΑΥΤΑ ΦΟΒΟΥΜΕΝΟΙ ΤΟΝ ΚΝ"),
    dict(vol=2, red=155, cap="2 Kings xviii. 20-xix. 3", first="2Ki 18:20", mid=True, full=489, read="ΧΕΙΛΕΩΝ ΒΟΥΛΗ ΚΑΙ ΔΥΝΑΜΙΣ ΕΙΣ ΠΟΛΕΜΟΝ ΝΥΝ ΟΥΝ ΤΙΝΙ ΠΕΠΟΙΘΩΣ ΗΘΕΤΗΣΑΣ ΕΝ ΕΜΟΙ"),
    dict(vol=2, red=156, cap="2 Kings xix. 3-25", first="2Ki 19:3", mid=True, full=490, read="ΤΑΔΕ ΛΕΓΕΙ ΕΖΕΚΙΑΣ ΗΜΕΡΑ ΘΛΙΨΕΩΣ ΚΑΙ ΕΛΕΓΜΟΥ ΚΑΙ ΠΑΡΟΡΓΙΣΜΟΥ ΗΔΕ Η ΗΜΕΡΑ ΟΤΙ ΗΛΘΟΣΑΝ ΥΙΟΙ ΕΩΣ ΩΔΙΝΩΝ"),
    dict(vol=2, red=157, cap="2 Kings xix. 25-xx. 10", first="2Ki 19:25", mid=True, full=491, read="ΑΠΟ ΜΑΚΡΟΘΕΝ ΑΥΤΗΝ ΕΠΟΙΗΣΑ ΕΞ ΗΜΕΡΩΝ ΑΡΧΗΣ ΕΠΛΑΣΑ ΑΥΤΗΝ ΚΑΙ ΝΥΝ ΗΓΑΓΟΝ ΑΥΤΗΝ", nocheck=True,
         note="the page begins inside 4 Kgdms 19:25, in words of Codex Alexandrinus (ΑΠΟ ΜΑΚΡΟΘΕΝ ΑΥΤΗΝ ΕΠΟΙΗΣΑ ΕΞ ΗΜΕΡΩΝ ΑΡΧΗΣ) that Swete's shorter text of this verse lacks"),
    dict(vol=2, red=158, cap="2 Kings xx. 10-xxi. 8", first="2Ki 20:10", mid=True, full=492, read="ΟΥΧΙ ΑΛΛ ΕΠΙΣΤΡΑΦΗΤΩ Η ΣΚΙΑ ΔΕΚΑ ΒΑΘΜΟΥΣ ΕΙΣ ΤΑ ΟΠΙΣΩ ΚΑΙ ΕΒΟΗΣΕΝ ΗΣΑΙΑΣ Ο ΠΡΟΦΗΤΗΣ ΠΡΟΣ ΚΝ"),
    dict(vol=2, red=159, cap="2 Kings xxi. 8-xxii. 3", first="2Ki 21:8", mid=True, full=493, read="ΟΣΑ ΕΝΕΤΕΙΛΑΜΗΝ ΑΥΤΟΙΣ ΚΑΤΑ ΠΑΣΑΝ ΤΗΝ ΕΝΤΟΛΗΝ ΗΝ ΕΝΕΤΕΙΛΑΤΟ ΑΥΤΟΙΣ Ο ΔΟΥΛΟΣ ΜΟΥ ΜΩΥΣΗΣ"),
    dict(vol=2, red=160, cap="2 Kings xxii. 3-xxiii. 2", first="2Ki 22:3", mid=True, full=494, read="ΤΟΥ ΟΙΚΟΥ ΛΕΓΩΝ ΑΝΑΒΗΘΙ ΠΡΟΣ ΧΕΛΚΙΑΝ ΤΟΝ ΙΕΡΕΑ ΤΟΝ ΜΕΓΑΝ ΚΑΙ ΣΦΡΑΓΙΣΟΝ ΤΟ ΑΡΓΥΡΙΟΝ"),
    dict(vol=2, red=161, cap="2 Kings xxiii. 2-16", first="2Ki 23:2", mid=True, full=495, read="ΚΥ ΚΑΙ ΠΑΣ ΑΝΗΡ ΙΟΥΔΑ ΚΑΙ ΠΑΝΤΕΣ ΟΙ ΚΑΤΟΙΚΟΥΝΤΕΣ ΙΕΡΟΥΣΑΛΗΜ ΜΕΤ ΑΥΤΟΥ ΚΑΙ ΟΙ ΙΕΡΕΙΣ ΚΑΙ ΟΙ ΠΡΟΦΗΤΑΙ"),
    dict(vol=2, red=162, cap="2 Kings xxiii. 16-33", first="2Ki 23:16", mid=True, full=496, read="ΤΟΥΣ ΤΑΦΟΥΣ ΤΟΥΣ ΕΚΕΙ ΕΝ ΤΗ ΠΟΛΕΙ ΚΑΙ ΑΠΕΣΤΕΙΛΕΝ ΚΑΙ ΕΛΑΒΕΝ ΤΑ ΟΣΤΑ ΕΚ ΤΩΝ ΤΑΦΩΝ ΚΑΙ ΚΑΤΕΚΑΥΣΕΝ"),
    dict(vol=2, red=163, cap="2 Kings xxiii. 33-xxiv. 16", first="2Ki 23:33", mid=True, full=497, read="ΒΑΣΙΛΕΥΕΙΝ ΑΥΤΟΝ ΕΝ ΙΕΡΟΥΣΑΛΗΜ ΚΑΙ ΕΔΩΚΕ ΖΗΜΙΑΝ ΕΠΙ ΤΗΝ ΓΗΝ ΕΚΑΤΟΝ ΤΑΛΑΝΤΑ ΑΡΓΥΡΙΟΥ"),
    dict(vol=2, red=164, cap="2 Kings xxiv. 16-xxv. 19", first="2Ki 24:16", mid=True, full=498, read="ΔΥΝΑΤΟΙ ΠΟΙΟΥΝΤΕΣ ΠΟΛΕΜΟΝ ΚΑΙ ΗΓΑΓΕΝ ΑΥΤΟΥΣ Ο ΒΑΣΙΛΕΥΣ ΒΑΒΥΛΩΝΟΣ ΜΕΤΟΙΚΕΣΙΑΝ ΕΙΣ ΒΑΒΥΛΩΝΑ"),
    dict(vol=2, red=165, cap="2 Kings xxv. 19-30", first="2Ki 25:19", mid=True, full=499, read="ΕΛΑΒΕΝ ΕΥΝΟΥΧΟΝ ΕΝΑ ΟΣ ΗΝ ΕΠΙΣΤΑΤΗΣ ΤΩΝ ΑΝΔΡΩΝ ΤΩΝ ΠΟΛΕΜΙΣΤΩΝ ΚΑΙ ΠΕΝΤΕ ΑΝΔΡΑΣ"),
    dict(vol=2, red=166, cap="1 Chron. i. 1-45", first="1Ch 1:1", mid=False, full=500, read="ΑΔΑΜ ΣΗΘ ΕΝΩΣ ΚΑΙΝΑΝ ΜΑΛΕΛΕΗΛ ΙΑΡΕΔ ΕΝΩΧ ΜΑΘΟΥΣΑΛΑ"),
    dict(vol=2, red=167, cap="1 Chron. i. 46-ii. 28", first="1Ch 1:46", mid=False, full=501, read="ΚΑΙ ΑΠΕΘΑΝΕΝ ΑΣΟΜ ΚΑΙ ΕΒΑΣΙΛΕΥΣΕΝ ΑΝΤ ΑΥΤΟΥ ΑΔΑΔ ΥΙΟΣ ΒΑΡΑΔ"),
    dict(vol=2, red=168, cap="1 Chron. ii. 29-iii. 14", first="1Ch 2:29", mid=False, full=502, read="ΚΑΙ ΟΝΟΜΑ ΤΗΣ ΓΥΝΑΙΚΟΣ ΑΒΙΣΟΥΡ ΑΒΙΓΑΙΑ ΚΑΙ ΕΤΕΚΕΝ ΑΥΤΩ ΤΟΝ ΟΧΑ"),
    dict(vol=2, red=169, cap="1 Chron. iii. 15-iv. 25", first="1Ch 3:15", mid=False, full=503, read="ΚΑΙ ΥΙΟΙ ΙΩΣΙΑ ΠΡΩΤΟΤΟΚΟΣ ΙΩΑΝΑΝ Ο ΔΕΥΤΕΡΟΣ ΙΩΑΚΕΙΜ Ο ΤΡΙΤΟΣ ΣΕΔΕΚΙΑΣ"),
    dict(vol=2, red=170, cap="1 Chron. iv. 25-v. 15", first="1Ch 4:26", mid=True, full=504, read="ΖΑΚΧΟΥΡ ΥΙΟΣ ΑΥΤΟΥ ΣΕΜΕΕΙ ΥΙΟΣ ΑΥΤΟΥ ΚΑΙ ΤΩ ΣΕΜΕΕΙ ΥΙΟΙ ΕΚΚΑΙΔΕΚΑ ΚΑΙ ΘΥΓΑΤΕΡΕΣ ΤΡΕΙΣ", nocheck=True,
         note="the caption begins at iv. 25, but the first line of the page is inside 4:26, in names (ΖΑΚΧΟΥΡ ΥΙΟΣ ΑΥΤΟΥ) that Codex Alexandrinus has and Swete's shorter text of the verse lacks"),
    dict(vol=2, red=171, cap="1 Chron. v. 15-vi. 28", first="1Ch 5:15", mid=True, full=505, read="ΟΙΚΟΥ ΠΑΤΡΙΩΝ ΚΑΤΩΚΟΥΝ ΕΝ ΓΑΛΑΑΔ ΕΝ ΒΑΣΑΝ ΚΑΙ ΕΝ ΤΑΙΣ ΚΩΜΑΙΣ ΑΥΤΩΝ ΚΑΙ ΠΑΝΤΑ ΤΑ ΠΕΡΙΧΩΡΑ ΣΑΡΩΝ"),
    dict(vol=2, red=172, cap="1 Chron. vi. 28-57", first="1Ch 6:28", mid=True, full=506, read="ΚΑΙ ΑΒΙΑ ΥΙΟΙ ΜΕΡΑΡΙ ΜΟΟΛΙ ΛΟΒΕΝΙ ΥΙΟΣ ΑΥΤΟΥ ΣΕΜΕΙ ΥΙΟΣ ΑΥΤΟΥ ΟΖΑ ΥΙΟΣ ΑΥΤΟΥ", nocheck=True,
         note="Codex Alexandrinus' wording here differs from Swete's (Codex Vaticanus) text, so the opening words were identified by eye in Alexandrinus' wording of this verse (Alexandrinus has ΥΙΟΙ ΜΕΡΑΡΙ ΜΟΟΛΙ, which Swete's text lacks)"),
    dict(vol=2, red=173, cap="1 Chron. vi. 57-vii. 3", first="1Ch 6:57", mid=True, full=507, read="ΤΩΝ ΦΥΓΑΔΕΥΤΗΡΙΩΝ ΤΗΝ ΧΕΒΡΩΝ ΚΑΙ ΤΗΝ ΛΟΒΝΑ ΚΑΙ ΤΑ ΠΕΡΙΣΠΟΡΙΑ ΑΥΤΗΣ"),
    dict(vol=2, red=174, cap="1 Chron. vii. 3-34", first="1Ch 7:3", mid=True, full=508, read="ΚΑΙ ΜΕΤ ΑΥΤΩΝ ΚΑΤΑ ΓΕΝΕΣΕΙΣ ΑΥΤΩΝ ΚΑΤ ΟΙΚΟΥΣ ΠΑΤΡΙΚΟΥΣ ΑΥΤΩΝ ΙΣΧΥΡΟΙ ΠΑΡΑΤΑΞΑΣΘΑΙ ΕΙΣ ΠΟΛΕΜΟΝ"),
    dict(vol=2, red=175, cap="1 Chron. vii. 34-ix. 1", first="1Ch 7:34", mid=True, full=509, read="ΚΑΙ ΑΡΑΜ ΚΑΙ ΥΙΟΣ ΕΛΑΜ ΑΔΕΛΦΟΥ ΑΥΤΟΥ ΣΩΦΑΡ ΚΑΙ ΙΜΑΝΑ ΚΑΙ ΣΕΛΛΗΣ ΚΑΙ ΑΜΑΛ", nocheck=True,
         note="Codex Alexandrinus' wording here differs from Swete's (Codex Vaticanus) text, so the opening words were identified by eye in Alexandrinus' wording of this verse (the names in this genealogy differ)"),
    dict(vol=2, red=176, cap="1 Chron. ix. 1-32", first="1Ch 9:1", mid=True, full=510, read="ΚΑΙ ΟΥΤΟΙ ΚΑΤΑΓΕΓΡΑΜΜΕΝΟΙ ΕΝ ΒΙΒΛΙΩ ΤΩΝ ΒΑΣΙΛΕΩΝ ΙΣΡΑΗΛ ΚΑΙ ΙΟΥΔΑ ΜΕΤΑ ΤΩΝ ΑΠΟΙΚΙΣΘΕΝΤΩΝ ΕΙΣ ΒΑΒΥΛΩΝΑ"),
    dict(vol=2, red=177, cap="1 Chron. ix. 32-xi. 1", first="1Ch 9:32", mid=True, full=511, read="ΑΥΤΩΝ ΕΠΙ ΤΩΝ ΑΡΤΩΝ ΤΗΣ ΠΡΟΘΕΣΕΩΣ ΤΟΥ ΕΤΟΙΜΑΣΑΙ ΣΑΒΒΑΤΟΝ ΚΑΤΑ ΣΑΒΒΑΤΟΝ ΚΑΙ ΟΥΤΟΙ ΨΑΛΤΩΔΟΙ"),
    dict(vol=2, red=178, cap="1 Chron. xi. 1-23", first="1Ch 11:1", mid=True, full=512, read="ΚΑΙ ΣΑΡΞ ΣΟΥ ΗΜΕΙΣ ΚΑΙ ΕΧΘΕΣ ΚΑΙ ΤΡΙΤΗΝ ΟΝΤΟΣ ΣΑΟΥΛ ΒΑΣΙΛΕΩΣ ΣΥ ΗΣΘΑ Ο ΕΞΑΓΩΝ ΚΑΙ ΕΙΣΑΓΩΝ"),
    dict(vol=2, red=179, cap="1 Chron. xi. 23-xii. 19", first="1Ch 11:23", mid=True, full=513, read="ΤΑΥΤΑ ΕΠΟΙΗΣΕΝ ΒΑΝΑΙΑΣ ΥΙΟΣ ΙΩΔΑΕ ΚΑΙ ΤΟΥΤΩ ΟΝΟΜΑ ΕΝ ΤΟΙΣ ΤΡΙΣΙΝ ΔΥΝΑΤΟΙΣ"),
    dict(vol=2, red=180, cap="1 Chron. xii. 19-xiii. 6", first="1Ch 12:19", mid=True, full=514, read="ΠΡΟΣ ΔΑΥΕΙΔ ΕΝ ΤΩ ΕΛΘΕΙΝ ΤΟΥΣ ΑΛΛΟΦΥΛΟΥΣ ΕΠΙ ΣΑΟΥΛ ΕΙΣ ΠΟΛΕΜΟΝ"),
    dict(vol=2, red=181, cap="1 Chron. xiii. 6-xv. 7", first="1Ch 13:6", mid=True, full=515, read="ΟΥ ΕΠΕΚΛΗΘΗ ΟΝΟΜΑ ΑΥΤΟΥ ΚΑΙ ΕΠΕΘΗΚΑΝ ΤΗΝ ΚΙΒΩΤΟΝ ΤΟΥ ΘΥ ΕΠΙ ΑΜΑΞΑΝ ΚΑΙΝΗΝ"),
    dict(vol=2, red=182, cap="1 Chron. xv. 7-xvi. 4", first="1Ch 15:7", mid=True, full=516, read="ΚΑΙ ΟΙ ΑΔΕΛΦΟΙ ΑΥΤΟΥ ΕΚΑΤΟΝ ΠΕΝΤΗΚΟΝΤΑ ΤΩΝ ΥΙΩΝ ΕΛΙΣΑΦΑΝ ΣΕΜΕΙΑ Ο ΑΡΧΩΝ ΚΑΙ ΟΙ ΑΔΕΛΦΟΙ ΑΥΤΟΥ"),
    dict(vol=2, red=183, cap="1 Chron. xvi. 4-36", first="1Ch 16:4", mid=True, full=517, read="ΚΑΙ ΑΙΝΕΙΝ ΤΟΝ ΚΝ ΤΟΝ ΘΝ ΙΣΡΑΗΛ ΑΣΑΦ Ο ΗΓΟΥΜΕΝΟΣ ΚΑΙ ΔΕΥΤΕΡΕΥΩΝ ΑΥΤΩ ΖΑΧΑΡΙΑΣ"),
    dict(vol=2, red=184, cap="1 Chron. xvi. 37-xvii. 18", first="1Ch 16:37", mid=False, full=518, read="ΚΑΙ ΚΑΤΕΛΙΠΕΝ ΕΚΕΙ ΕΝΑΝΤΙ ΤΗΣ ΚΙΒΩΤΟΥ ΔΙΑΘΗΚΗΣ ΚΥ ΤΟΝ ΑΣΑΦ"),
    dict(vol=2, red=185, cap="1 Chron. xvii. 19-xix. 1", first="1Ch 17:19", mid=False, full=519, read="ΚΑΙ ΚΑΤΑ ΤΗΝ ΚΑΡΔΙΑΝ ΣΟΥ ΕΠΟΙΗΣΑΣ ΤΗΝ ΠΑΣΑΝ ΜΕΓΑΛΩΣΥΝΗΝ ΚΕ ΟΥΚ ΕΣΤΙΝ ΟΜΟΙΟΣ ΣΟΙ"),
    dict(vol=2, red=186, cap="1 Chron. xix. 2-xx. 2", first="1Ch 19:2", mid=False, full=520, read="ΚΑΙ ΕΙΠΕΝ ΔΑΥΕΙΔ ΠΟΙΗΣΩ ΕΛΕΟΣ ΜΕΤΑ ΑΝΑΝ ΥΙΟΥ ΝΑΑΣ ΩΣ ΕΠΟΙΗΣΕΝ Ο ΠΗΡ ΑΥΤΟΥ ΜΕΤ ΕΜΟΥ ΕΛΕΟΣ"),
    dict(vol=2, red=187, cap="1 Chron. xx. 2-xxi. 16", first="1Ch 20:2", mid=True, full=521, read="ΒΑΣΙΛΕΩΣ ΑΥΤΩΝ ΑΠΟ ΤΗΣ ΚΕΦΑΛΗΣ ΑΥΤΟΥ ΚΑΙ ΕΥΡΕΘΗ Ο ΣΤΑΘΜΟΣ ΑΥΤΟΥ ΤΑΛΑΝΤΟΝ ΧΡΥΣΙΟΥ"),
    dict(vol=2, red=188, cap="1 Chron. xxi. 16-xxii. 9", first="1Ch 21:16", mid=True, full=522, read="ΚΑΙ ΟΙ ΠΡΕΣΒΥΤΕΡΟΙ ΠΕΡΙΒΕΒΛΗΜΕΝΟΙ ΕΝ ΣΑΚΚΟΙΣ ΕΠΙ ΠΡΟΣΩΠΟΝ ΑΥΤΩΝ"),
    dict(vol=2, red=189, cap="1 Chron. xxii. 9-xxiii. 23", first="1Ch 22:9", mid=True, full=523, read="ΟΤΙ ΣΑΛΩΜΩΝ ΟΝΟΜΑ ΑΥΤΩ ΚΑΙ ΕΙΡΗΝΗΝ ΚΑΙ ΗΣΥΧΙΑΝ ΔΩΣΩ ΕΠΙ ΙΣΡΑΗΛ ΕΝ ΤΑΙΣ ΗΜΕΡΑΙΣ ΑΥΤΟΥ"),
    dict(vol=2, red=190, cap="1 Chron. xxiii. 23-xxiv. 26", first="1Ch 23:23", mid=True, full=524, read="ΤΡΕΙΣ ΟΥΤΟΙ ΥΙΟΙ ΛΕΥΙ ΚΑΤ ΟΙΚΟΥΣ ΠΑΤΡΙΩΝ ΑΥΤΩΝ ΑΡΧΟΝΤΕΣ ΤΩΝ ΠΑΤΡΙΩΝ ΑΥΤΩΝ"),
    dict(vol=2, red=191, cap="1 Chron. xxiv. 26-xxvi. 2", first="1Ch 24:26", mid=True, full=525, read="ΜΟΟΛΙ ΚΑΙ ΟΜΟΥΣΙ ΥΙΟΙ ΟΖΙΑ ΥΙΟΙ ΜΕΡΑΡΙ ΤΩ ΟΖΙΑ"),
    dict(vol=2, red=192, cap="1 Chron. xxvi. 2-31", first="1Ch 26:2", mid=True, full=526, read="Ο ΤΡΙΤΟΣ ΝΑΘΑΝΑΗΛ Ο ΤΕΤΑΡΤΟΣ ΙΩΝΟΥΗΛ Ο ΠΕΜΠΤΟΣ ΙΩΑΝΑΝ Ο ΕΚΤΟΣ ΕΛΙΩΗΝΑΙ Ο ΕΒΔΟΜΟΣ", nocheck=True,
         note="Codex Alexandrinus' wording here differs from Swete's (Codex Vaticanus) text, so the opening words were identified by eye in Alexandrinus' wording of this verse (the names in this list differ)"),
    dict(vol=2, red=193, cap="1 Chron. xxvi. 31-xxvii. 24", first="1Ch 26:31", mid=True, full=527, read="ΕΝ ΤΩ ΤΕΣΣΕΡΑΚΟΣΤΩ ΕΤΕΙ ΤΗΣ ΒΑΣΙΛΕΙΑΣ ΑΥΤΟΥ ΕΠΕΣΚΕΠΗΣΑΝ ΚΑΙ ΕΥΡΕΘΗ ΑΝΗΡ ΔΥΝΑΤΟΣ ΕΝ ΑΥΤΟΙΣ ΕΝ ΙΑΖΗΡ"),
    dict(vol=2, red=194, cap="1 Chron. xxvii. 24-xxviii. 12", first="1Ch 27:24", mid=True, full=528, read="ΚΑΙ ΟΥ ΚΑΤΕΧΩΡΙΣΘΗ Ο ΑΡΙΘΜΟΣ ΕΝ ΒΙΒΛΙΩ ΛΟΓΩΝ ΤΩΝ ΗΜΕΡΩΝ ΤΟΥ ΒΑΣΙΛΕΩΣ ΔΑΥΕΙΔ"),
    dict(vol=2, red=195, cap="1 Chron. xxviii. 12-xxix. 11", first="1Ch 28:12", mid=True, full=529, read="Ο ΕΙΧΕΝ ΕΝ ΠΝΙ ΑΥΤΟΥ ΤΩΝ ΑΥΛΩΝ ΟΙΚΟΥ ΚΥ ΚΑΙ ΠΑΝΤΩΝ ΤΩΝ ΠΑΣΤΟΦΟΡΙΩΝ ΤΩΝ ΚΥΚΛΩ"),
    dict(vol=2, red=196, cap="1 Chron. xxix. 11-30", first="1Ch 29:11", mid=True, full=530, read="ΤΑΡΑΣΣΕΤΑΙ ΠΑΣ ΒΑΣΙΛΕΥΣ ΚΑΙ ΕΘΝΟΣ ΠΑΡΑ ΣΟΥ Ο ΠΛΟΥΤΟΣ ΚΑΙ Η ΔΟΞΑ ΣΥ ΠΑΝΤΩΝ ΑΡΧΕΙΣ"),
    dict(vol=2, red=197, cap="2 Chron. i. 1-ii. 5", first="2Ch 1:1", mid=False, full=531, read="ΚΑΙ ΕΝΙΣΧΥΣΕΝ ΣΑΛΩΜΩΝ ΥΙΟΣ ΔΑΥΕΙΔ ΕΠΙ ΤΗΝ ΒΑΣΙΛΕΙΑΝ ΑΥΤΟΥ ΚΑΙ ΚΣ Ο ΘΣ ΑΥΤΟΥ ΜΕΤ ΑΥΤΟΥ"),
    dict(vol=2, red=198, cap="2 Chron. ii. 6-iii. 8", first="2Ch 2:6", mid=False, full=532, read="ΚΑΙ ΤΙΣ ΙΣΧΥΣΕΙ ΑΥΤΩ ΟΙΚΟΔΟΜΗΣΑΙ ΟΙΚΟΝ ΟΤΙ Ο ΟΥΡΑΝΟΣ ΚΑΙ Ο ΟΥΡΑΝΟΣ ΤΟΥ ΟΥΡΑΝΟΥ ΟΥ ΦΕΡΟΥΣΙΝ ΑΥΤΟΥ"),
    dict(vol=2, red=199, cap="2 Chron. iii. 8-iv. 13", first="2Ch 3:8", mid=True, full=533, read="ΠΗΧΕΩΝ ΕΙΚΟΣΙ ΚΑΙ ΚΑΤΕΧΡΥΣΩΣΕΝ ΑΥΤΟΝ ΧΡΥΣΙΩ ΚΑΘΑΡΩ ΕΙΣ ΧΕΡΟΥΒΕΙΝ ΕΙΣ ΤΑΛΑΝΤΑ ΕΞΑΚΟΣΙΑ"),
    dict(vol=2, red=200, cap="2 Chron. iv. 13-v. 13", first="2Ch 4:13", mid=True, full=534, read="ΤΟΥ ΣΥΓΚΑΛΥΨΑΙ ΤΑΣ ΔΥΟ ΓΩΛΑΘ ΤΩΝ ΧΩΘΑΡΕΘ Α ΕΣΤΙΝ ΕΠΑΝΩ ΤΩΝ ΣΤΥΛΩΝ"),
    dict(vol=2, red=201, cap="2 Chron. v. 13-vi. 20", first="2Ch 5:13", mid=True, full=535, read="ΚΑΙ ΩΣ ΥΨΩΣΑΝ ΤΗΝ ΦΩΝΗΝ ΕΝ ΣΑΛΠΙΓΞΙΝ ΚΑΙ ΕΝ ΚΥΜΒΑΛΟΙΣ ΚΑΙ ΕΝ ΟΡΓΑΝΟΙΣ ΤΩΝ ΩΔΩΝ"),
    dict(vol=2, red=202, cap="2 Chron. vi. 20-36", first="2Ch 6:20", mid=True, full=536, read="ΕΙΣ ΤΟΝ ΤΟΠΟΝ ΤΟΥΤΟΝ ΟΝ ΕΙΠΑΣ ΕΠΙΚΛΗΘΗΝΑΙ ΤΟ ΟΝΟΜΑ ΣΟΥ ΕΚΕΙ ΤΟΥ ΑΚΟΥΣΑΙ ΤΗΣ ΠΡΟΣΕΥΧΗΣ"),
    dict(vol=2, red=203, cap="2 Chron. vi. 37-vii. 14", first="2Ch 6:37", mid=False, full=537, read="ΚΑΙ ΕΠΙΣΤΡΕΨΟΥΣΙΝ ΚΑΡΔΙΑΝ ΑΥΤΩΝ ΕΝ ΤΗ ΓΗ ΑΥΤΩΝ ΟΥ ΜΕΤΗΧΘΗΣΑΝ ΕΚΕΙ ΚΑΙ ΓΕ ΕΠΙΣΤΡΕΨΟΥΣΙΝ"),
    dict(vol=2, red=204, cap="2 Chron. vii. 14-viii. 14", first="2Ch 7:14", mid=True, full=538, read="ΚΑΙ ΕΓΩ ΕΙΣΑΚΟΥΣΟΜΑΙ ΕΚ ΤΟΥ ΟΥΡΑΝΟΥ ΚΑΙ ΙΛΕΩΣ ΕΣΟΜΑΙ ΤΑΙΣ ΑΜΑΡΤΙΑΙΣ ΑΥΤΩΝ ΚΑΙ ΙΑΣΟΜΑΙ ΤΗΝ ΓΗΝ ΑΥΤΩΝ"),
    dict(vol=2, red=205, cap="2 Chron. viii. 14-ix. 17", first="2Ch 8:14", mid=True, full=539, read="ΤΩΝ ΙΕΡΕΩΝ ΚΑΤΑ ΤΟΝ ΛΟΓΟΝ ΗΜΕΡΑΣ ΕΝ ΤΗ ΗΜΕΡΑ ΚΑΙ ΟΙ ΠΥΛΩΡΟΙ ΚΑΤΑ ΤΑΣ ΔΙΑΙΡΕΣΕΙΣ"),
    dict(vol=2, red=206, cap="2 Chron. ix. 17-x. 10", first="2Ch 9:17", mid=True, full=540, read="ΚΑΙ ΕΞ ΑΝΑΒΑΘΜΟΙ ΤΩ ΘΡΟΝΩ ΕΝΔΕΔΕΜΕΝΟΙ ΧΡΥΣΙΩ ΚΑΙ ΑΓΚΩΝΕΣ ΕΝΘΕΝ ΚΑΙ ΕΝΘΕΝ ΕΠΙ ΤΟΥ ΘΡΟΝΟΥ ΤΗΣ ΚΑΘΕΔΡΑΣ"),
    dict(vol=2, red=207, cap="2 Chron. x. 10-xi. 17", first="2Ch 10:10", mid=True, full=541, read="ΒΑΡΥΝΕΝ ΤΟΝ ΖΥΓΟΝ ΗΜΩΝ ΚΑΙ ΣΥ ΑΦΕΣ ΑΦ ΗΜΩΝ ΟΥΤΩΣ ΕΡΕΙΣ Ο ΜΙΚΡΟΣ ΔΑΚΤΥΛΟΣ ΜΟΥ ΠΑΧΥΤΕΡΟΣ ΤΗΣ ΟΣΦΥΟΣ ΤΟΥ ΠΡΣ ΜΟΥ"),
    dict(vol=2, red=208, cap="2 Chron. xi. 18-xii. 16", first="2Ch 11:18", mid=False, full=542, read="ΚΑΙ ΕΛΑΒΕΝ ΕΑΥΤΩ ΡΟΒΟΑΜ ΓΥΝΑΙΚΑ ΤΗΝ ΜΟΛΛΑΘ ΘΥΓΑΤΕΡΑ ΙΕΡΙΜΟΥΘ"),
    dict(vol=2, red=209, cap="2 Chron. xiii. 1-xiv. 2", first="2Ch 13:1", mid=False, full=543, read="ΕΝ ΤΩ ΟΚΤΩΚΑΙΔΕΚΑΤΩ ΕΤΕΙ ΤΗΣ ΒΑΣΙΛΕΙΑΣ ΙΕΡΟΒΟΑΜ ΕΒΑΣΙΛΕΥΣΕΝ ΑΒΙΑ"),
    dict(vol=2, red=210, cap="2 Chron. xiv. 2-xv. 9", first="2Ch 14:1", mid=True, full=544, read="ΗΣΥΧΑΣΕΝ Η ΓΗ ΙΟΥΔΑ ΕΤΗ ΔΕΚΑ ΚΑΙ ΕΠΟΙΗΣΕΝ ΤΟ ΚΑΛΟΝ ΚΑΙ ΤΟ ΕΥΘΕΣ ΕΝΩΠΙΟΝ ΚΥ ΤΟΥ ΘΥ ΑΥΤΟΥ",
         note="the caption begins at xiv. 2, but the first line of the page holds the last words of 14:1"),
    dict(vol=2, red=211, cap="2 Chron. xv. 9-xvi. 14", first="2Ch 15:9", mid=True, full=545, read="ΚΣ Ο ΘΣ ΑΥΤΟΥ ΜΕΤ ΑΥΤΟΥ ΚΑΙ ΣΥΝΗΧΘΗΣΑΝ ΕΙΣ ΙΕΡΟΥΣΑΛΗΜ ΕΝ ΤΩ ΜΗΝΙ ΤΩ ΤΡΙΤΩ"),
    dict(vol=2, red=212, cap="2 Chron. xvi. 14-xviii. 5", first="2Ch 16:14", mid=True, full=546, read="ΕΝ ΤΩ ΜΝΗΜΑΤΙ Ω ΩΡΥΞΕΝ ΕΑΥΤΩ ΕΝ ΠΟΛΕΙ ΔΑΥΕΙΔ ΚΑΙ ΕΚΟΙΜΙΣΑΝ ΑΥΤΟΝ ΕΠΙ ΤΗΣ ΚΛΙΝΗΣ"),
    dict(vol=2, red=213, cap="2 Chron. xviii. 5-26", first="2Ch 18:5", mid=True, full=547, read="ΠΡΟΦΗΤΑΣ ΤΕΤΡΑΚΟΣΙΟΥΣ ΑΝΔΡΑΣ"),
    dict(vol=2, red=214, cap="2 Chron. xviii. 27-xx. 1", first="2Ch 18:27", mid=False, full=548, read="ΚΑΙ ΕΙΠΕΝ ΜΙΧΑΙΑΣ ΕΑΝ ΕΠΙΣΤΡΕΦΩΝ ΕΠΙΣΤΡΕΨΗΣ ΕΝ ΕΙΡΗΝΗ ΟΥΚ ΕΛΑΛΗΣΕΝ ΚΣ ΕΝ ΕΜΟΙ"),
    dict(vol=2, red=215, cap="2 Chron. xx. 1-23", first="2Ch 20:1", mid=True, full=549, read="ΕΙΣ ΠΟΛΕΜΟΝ ΚΑΙ ΗΛΘΟΝ ΚΑΙ ΑΠΗΓΓΕΙΛΑΝ ΤΩ ΙΩΣΑΦΑΤ ΛΕΓΟΝΤΕΣ ΗΚΕΙ ΕΠΙ ΣΕ ΠΛΗΘΟΣ ΠΟΛΥ ΕΚ ΠΕΡΑΝ ΤΗΣ ΘΑΛΑΣΣΗΣ ΑΠΟ ΣΥΡΙΑΣ"),
    dict(vol=2, red=216, cap="2 Chron. xx. 23-xxi. 8", first="2Ch 20:23", mid=True, full=550, read="ΚΑΙ ΜΩΑΒ ΕΠΙ ΤΟΥΣ ΚΑΤΟΙΚΟΥΝΤΑΣ ΟΡΟΣ ΣΗΕΙΡ ΕΞΟΛΕΘΡΕΥΣΑΙ ΚΑΙ ΕΚΤΡΙΨΑΙ ΚΑΙ ΩΣ ΣΥΝΕΤΕΛΕΣΑΝ ΤΟΥΣ ΚΑΤΟΙΚΟΥΝΤΑΣ ΣΗΕΙΡ"),
    dict(vol=2, red=217, cap="2 Chron. xxi. 8-xxii. 7", first="2Ch 21:8", mid=True, full=551, read="ΚΑΙ ΕΒΑΣΙΛΕΥΣΑΝ ΕΦ ΕΑΥΤΟΥΣ ΒΑΣΙΛΕΑ ΚΑΙ ΩΧΕΤΟ ΙΩΡΑΜ ΜΕΤΑ ΤΩΝ ΑΡΧΟΝΤΩΝ ΚΑΙ ΠΑΣΑ Η ΙΠΠΟΣ ΜΕΤ ΑΥΤΟΥ"),
    dict(vol=2, red=218, cap="2 Chron. xxii. 7-xxiii. 13", first="2Ch 22:7", mid=True, full=552, read="ΥΙΟΝ ΝΑΜΕΣΣΕΙ ΧΡΙΣΤΟΝ ΚΥ ΚΑΙ ΕΓΕΝΕΤΟ ΩΣ ΕΞΕΔΙΚΗΣΕΝ ΙΟΥ ΤΟΝ ΟΙΚΟΝ ΑΧΑΑΒ", nocheck=True,
         note="Codex Alexandrinus' wording here differs from Swete's (Codex Vaticanus) text, so the opening words were identified by eye in Alexandrinus' wording of this verse (Alexandrinus spells the name ΙΟΥ where Swete has Εἰού)"),
    dict(vol=2, red=219, cap="2 Chron. xxiii. 13-xxiv. 11", first="2Ch 23:13", mid=True, full=553, read="ΚΑΙ ΑΙ ΣΑΛΠΙΓΓΕΣ ΑΡΧΟΝΤΕΣ ΠΕΡΙ ΤΟΝ ΒΑΣΙΛΕΑ ΚΑΙ ΠΑΣ Ο ΛΑΟΣ ΤΗΣ ΓΗΣ ΗΥΦΡΑΝΘΗ ΚΑΙ ΕΣΑΛΠΙΣΑΝ ΕΝ ΣΑΛΠΙΓΞΙΝ"),
    dict(vol=2, red=220, cap="2 Chron. xxiv. 11-xxv. 4", first="2Ch 24:11", mid=True, full=554, read="ΚΑΙ ΕΞΕΚΕΝΩΣΑΝ ΤΟ ΓΛΩΣΣΟΚΟΜΟΝ ΚΑΙ ΚΑΤΕΣΤΗΣΑΝ ΕΙΣ ΤΟΝ ΤΟΠΟΝ ΑΥΤΟΥ ΟΥΤΩΣ ΕΠΟΙΟΥΝ ΗΜΕΡΑΝ ΕΞ ΗΜΕΡΑΣ"),
    dict(vol=2, red=221, cap="2 Chron. xxv. 4-21", first="2Ch 25:4", mid=True, full=555, read="ΥΙΟΥΣ ΑΥΤΩΝ ΟΥΚ ΑΠΕΚΤΕΙΝΕΝ ΚΑΤΑ ΤΗΝ ΔΙΑΘΗΚΗΝ ΝΟΜΟΥ ΚΥ ΚΑΘΩΣ ΓΕΓΡΑΠΤΑΙ ΩΣ ΕΝΕΤΕΙΛΑΤΟ ΚΣ ΛΕΓΩΝ"),
    dict(vol=2, red=222, cap="2 Chron. xxv. 21-xxvi. 15", first="2Ch 25:21", mid=True, full=556, read="ΚΑΙ ΕΤΡΟΠΩΘΗ ΙΟΥΔΑΣ ΚΑΤΑ ΠΡΟΣΩΠΟΝ ΙΣΡΑΗΛ ΚΑΙ ΕΦΥΓΕΝ ΕΚΑΣΤΟΣ"),
    dict(vol=2, red=223, cap="2 Chron. xxvi. 15-xxviii. 4", first="2Ch 26:15", mid=True, full=557, read="ΤΟΥ ΒΟΗΘΗΘΗΝΑΙ ΕΩΣ ΟΥ ΚΑΤΙΣΧΥΣΕΝ ΚΑΙ ΩΣ ΚΑΤΙΣΧΥΣΕΝ ΥΨΩΘΗ Η ΚΑΡΔΙΑ ΑΥΤΟΥ ΤΟΥ ΚΑΤΑΦΘΕΙΡΑΙ"),
    dict(vol=2, red=224, cap="2 Chron. xxviii. 4-21", first="2Ch 28:4", mid=True, full=558, read="ΚΑΙ ΕΠΙ ΤΩΝ ΔΩΜΑΤΩΝ ΚΑΙ ΥΠΟΚΑΤΩ ΠΑΝΤΟΣ ΞΥΛΟΥ ΑΛΣΩΔΟΥΣ ΚΑΙ ΠΑΡΕΔΩΚΕΝ ΑΥΤΟΝ ΚΣ Ο ΘΣ ΑΥΤΟΥ"),
    dict(vol=2, red=225, cap="2 Chron. xxviii. 21-xxix. 17", first="2Ch 28:21", mid=True, full=559, read="ΑΡΧΟΝΤΩΝ ΚΑΙ ΕΔΩΚΕΝ ΤΩ ΒΑΣΙΛΕΙ ΑΣΣΟΥΡ"),
    dict(vol=2, red=226, cap="2 Chron. xxix. 17-36", first="2Ch 29:17", mid=True, full=560, read="ΕΙΣ ΤΟΝ ΝΑΟΝ ΚΥ ΚΑΙ ΗΓΝΙΣΑΝ ΤΟΝ ΟΙΚΟΝ ΚΥ ΕΝ ΗΜΕΡΑΙΣ ΟΚΤΩ ΚΑΙ ΤΗ ΗΜΕΡΑ ΤΗ"),
    dict(vol=2, red=227, cap="2 Chron. xxix. 36-xxx. 19", first="2Ch 29:36", mid=True, full=561, read="ΤΩ ΛΑΩ ΟΤΙ ΕΞΑΠΙΝΑ ΕΓΕΝΕΤΟ Ο ΛΟΓΟΣ ΚΑΙ ΑΠΕΣΤΕΙΛΕΝ ΕΖΕΚΙΑΣ ΕΠΙ ΠΑΝΤΑ ΙΣΡΑΗΛ ΚΑΙ ΙΟΥΔΑΝ"),
    dict(vol=2, red=228, cap="2 Chron. xxx. 19-xxxi. 10", first="2Ch 30:19", mid=True, full=562, read="ΚΑΙ ΟΥ ΚΑΤΑ ΤΗΝ ΑΓΝΙΑΝ ΤΩΝ ΑΓΙΩΝ ΚΑΙ ΕΠΗΚΟΥΣΕΝ ΚΣ ΤΩ ΕΖΕΚΙΑ ΚΑΙ ΙΑΣΑΤΟ ΤΟΝ ΛΑΟΝ"),
    dict(vol=2, red=229, cap="2 Chron. xxxi. 10-xxxii. 9", first="2Ch 31:10", mid=True, full=563, read="ΤΟ ΠΛΗΘΟΣ ΤΟΥΤΟ ΚΑΙ ΕΙΠΕΝ ΕΖΕΚΙΑΣ ΕΤΟΙΜΑΣΑΙ ΠΑΣΤΟΦΟΡΙΑ ΕΙΣ ΟΙΚΟΝ ΚΥ"),
    dict(vol=2, red=230, cap="2 Chron. xxxii. 9-28", first="2Ch 32:9", mid=True, full=564, read="ΑΣΣΥΡΙΩΝ ΤΟΥΣ ΠΑΙΔΑΣ ΑΥΤΟΥ ΕΠΙ ΙΕΡΟΥΣΑΛΗΜ ΚΑΙ ΑΥΤΟΣ ΕΠΙ ΛΑΧΕΙΣ ΚΑΙ ΠΑΣΑ Η ΣΤΡΑΤΙΑ ΜΕΤ ΑΥΤΟΥ"),
    dict(vol=2, red=231, cap="2 Chron. xxxii. 28-xxxiii. 14", first="2Ch 32:28", mid=True, full=565, read="ΚΑΙ ΜΑΝΔΡΑΣ ΕΙΣ ΤΑ ΠΟΙΜΝΙΑ ΚΑΙ ΠΟΛΕΙΣ ΑΣ ΩΚΟΔΟΜΗΣΕΝ ΑΥΤΩ"),
    dict(vol=2, red=232, cap="2 Chron. xxxiii. 14-xxxiv. 9", first="2Ch 33:14", mid=True, full=566, read="ΚΑΙ ΠΟΡΕΥΟΜΕΝΩΝ ΚΑΤΑ ΤΗΝ ΠΥΛΗΝ ΤΗΝ ΚΥΚΛΟΘΕΝ ΚΑΙ ΕΙΣ ΤΟ ΑΦΑΛ ΚΑΙ ΥΨΩΣΕΝ ΣΦΟΔΡΑ"),
    dict(vol=2, red=233, cap="2 Chron. xxxiv. 9-28", first="2Ch 34:9", mid=True, full=567, read="ΚΑΙ ΕΔΩΚΑΝ ΑΥΤΟ ΕΠΙ ΧΕΙΡΑ"),
    dict(vol=2, red=234, cap="2 Chron. xxxiv. 28-xxxv. 13", first="2Ch 34:28", mid=True, full=568, read="ΚΑΙ ΑΠΕΣΤΕΙΛΕΝ Ο ΒΑΣΙΛΕΥΣ ΚΑΙ ΣΥΝΗΓΑΓΕΝ"),
    dict(vol=2, red=235, cap="2 Chron. xxxv. 13-26", first="2Ch 35:13", mid=True, full=569, read="ΕΝ ΤΟΙΣ ΧΑΛΚΙΟΙΣ ΚΑΙ ΕΝ ΤΟΙΣ ΛΕΒΗΣΙΝ ΚΑΙ ΕΥΟΔΩΘΗ ΚΑΙ ΕΔΡΑΜΟΝ ΠΡΟΣ ΠΑΝΤΑΣ ΤΟΥΣ ΥΙΟΥΣ ΤΟΥ ΛΑΟΥ"),
    dict(vol=2, red=236, cap="2 Chron. xxxv. 27-xxxvi. 13", first="2Ch 35:27", mid=False, full=570, read="ΚΑΙ ΟΙ ΛΟΓΟΙ ΑΥΤΟΥ ΟΙ ΠΡΩΤΟΙ ΚΑΙ ΟΙ ΕΣΧΑΤΟΙ ΙΔΟΥ ΓΕΓΡΑΜΜΕΝΟΙ"),
    dict(vol=2, red=237, cap="2 Chron. xxxvi. 14-23", first="2Ch 36:14", mid=False, full=571, read="ΚΑΙ ΠΑΝΤΕΣ ΟΙ ΕΝΔΟΞΟΙ ΙΟΥΔΑ ΚΑΙ ΟΙ ΙΕΡΕΙΣ ΚΑΙ Ο ΛΑΟΣ ΤΗΣ ΓΗΣ ΕΠΛΗΘΥΝΑΝ", last="2Ch 36:23"),
    # vol 3 = Part III (Hosea-Judith, 1936), British Library Royal MS 1 D. VI
    dict(vol=3, red=6, cap="Hos. i. 1-ii. 10", first="Hos 1:1", mid=False, full=578, read="ΛΟΓΟΣ ΚΥ ΟΣ ΕΓΕΝΗΘΗ ΠΡΟΣ ΩΣΗΕ ΤΟΝ ΤΟΥ ΒΕΗΡΕΙ ΕΝ ΗΜΕΡΑΙΣ ΟΖΙΟΥ ΚΑΙ ΙΩΑΘΑΜ"),
    dict(vol=3, red=7, cap="Hos. ii. 10-iv. 2", first="Hos 2:10", mid=True, full=579, read="ΤΩΝ ΕΡΑΣΤΩΝ ΑΥΤΗΣ ΚΑΙ ΟΥΔΕΙΣ ΟΥ ΜΗ ΕΞΕΛΗΤΑΙ ΑΥΤΗΝ ΕΚ ΧΕΙΡΟΣ ΜΟΥ ΚΑΙ ΑΠΟΣΤΡΕΨΩ ΠΑΣΑΣ ΤΑΣ ΕΥΦΡΟΣΥΝΑΣ"),
    dict(vol=3, red=8, cap="Hos. iv. 3-v. 6", first="Hos 4:3", mid=False, full=580, read="ΔΙΑ ΤΟΥΤΟ ΠΕΝΘΗΣΕΙ Η ΓΗ ΚΑΙ ΣΜΙΚΡΥΝΘΗΣΕΤΑΙ ΣΥΝ ΠΑΣΙ ΤΟΙΣ ΚΑΤΟΙΚΟΥΣΙΝ ΑΥΤΗΝ"),
    dict(vol=3, red=9, cap="Hos. v. 6-vii. 5", first="Hos 5:6", mid=True, full=581, read="ΕΥΡΩΣΙΝ ΑΥΤΟΝ ΟΤΙ ΕΞΕΚΛΙΝΕΝ ΑΠ ΑΥΤΩΝ ΟΤΙ ΤΟΝ ΚΝ ΕΓΚΑΤΕΛΙΠΟΝ ΟΤΙ ΤΕΚΝΑ ΑΛΛΟΤΡΙΑ ΕΓΕΝΝΗΘΗΣΑΝ ΑΥΤΟΙΣ"),
    dict(vol=3, red=10, cap="Hos. vii. 5-viii. 13", first="Hos 7:5", mid=True, full=582, read="ΧΕΙΡΑ ΑΥΤΟΥ ΜΕΤΑ ΛΟΙΜΩΝ ΔΙΟΤΙ ΑΝΕΚΑΥΘΗΣΑΝ ΩΣ ΚΛΙΒΑΝΟΣ ΑΙ ΚΑΡΔΙΑΙ ΑΥΤΩΝ"),
    dict(vol=3, red=11, cap="Hos. viii. 14-x. 4", first="Hos 8:14", mid=False, full=583, read="ΚΑΙ ΕΠΕΛΑΘΕΤΟ ΙΣΡΑΗΛ ΤΟΥ ΠΟΙΗΣΑΝΤΟΣ ΑΥΤΟΝ ΚΑΙ ΩΚΟΔΟΜΗΣΑΝ ΤΕΜΕΝΗ ΚΑΙ ΙΟΥΔΑΣ ΕΠΛΗΘΥΝΕΝ ΠΟΛΕΙΣ"),
    dict(vol=3, red=12, cap="Hos. x. 4-xi. 10", first="Hos 10:4", mid=True, full=584, read="ΕΠΙ ΧΕΡΣΟΝ ΑΓΡΟΥ ΤΩ ΜΟΣΧΩ ΤΟΥ ΟΙΚΟΥ ΩΝ ΠΑΡΟΙΚΗΣΟΥΣΙΝ ΟΙ ΚΑΤΟΙΚΟΥΝΤΕΣ ΣΑΜΑΡΕΙΑΝ"),
    dict(vol=3, red=13, cap="Hos. xi. 10-xiii. 7", first="Hos 11:10", mid=True, full=585, read="ΩΣ ΛΕΩΝ ΕΡΕΥΞΕΤΑΙ ΟΤΙ ΑΥΤΟΣ ΩΡΥΣΕΤΑΙ ΚΑΙ ΕΚΣΤΗΣΟΝΤΑΙ ΤΕΚΝΑ ΥΔΑΤΩΝ"),
    dict(vol=3, red=14, cap="Hos. xiii. 8-xiv. 10", first="Hos 13:8", mid=False, full=586, read="ΑΠΑΝΤΗΣΟΜΑΙ ΑΥΤΟΙΣ ΩΣ ΑΡΚΟΣ ΑΠΟΡΟΥΜΕΝΗ ΚΑΙ ΔΙΑΡΡΗΞΩ ΣΥΓΚΛΕΙΣΜΟΝ ΚΑΡΔΙΑΣ ΑΥΤΩΝ"),
    dict(vol=3, red=15, cap="Amos i. 1-ii. 4", first="Amo 1:1", mid=False, full=587, read="ΛΟΓΟΙ ΑΜΩΣ ΟΙ ΕΓΕΝΟΝΤΟ ΕΝ ΑΚΚΑΡΕΙΜ ΕΚ ΘΕΚΟΥΕ ΟΥΣ ΕΙΔΕΝ ΥΠΕΡ ΙΕΡΟΥΣΑΛΗΜ"),
    dict(vol=3, red=16, cap="Amos ii. 4-iii. 11", first="Amo 2:4", mid=True, full=588, read="ΦΗΣΟΜΑΙ ΑΥΤΟΥΣ ΕΝΕΚΕΝ ΤΟΥ ΑΠΩΣΑΣΘΑΙ ΑΥΤΟΥΣ ΤΟΝ ΝΟΜΟΝ ΚΥ ΚΑΙ ΤΑ ΠΡΟΣΤΑΓΜΑΤΑ ΑΥΤΟΥ ΟΥΚ ΕΦΥΛΑΞΑΝΤΟ"),
    dict(vol=3, red=17, cap="Amos iii. 11-v. 2", first="Amo 3:11", mid=True, full=589, read="ΚΑΙ ΔΙΑΡΠΑΓΗΣΟΝΤΑΙ ΑΙ ΧΩΡΑΙ ΣΟΥ ΤΑΔΕ ΛΕΓΕΙ ΚΣ ΟΝ ΤΡΟΠΟΝ ΟΤΑΝ ΕΚΣΠΑΣΗ Ο ΠΟΙΜΗΝ"),
    dict(vol=3, red=18, cap="Amos v. 3-vi. 1", first="Amo 5:3", mid=False, full=590, read="ΔΙΟΤΙ ΤΑΔΕ ΛΕΓΕΙ ΚΣ Ο ΘΣ Η ΠΟΛΙΣ ΕΞ ΗΣ ΕΞΕΠΟΡΕΥΟΝΤΟ ΧΙΛΙΟΙ ΥΠΟΛΕΙΦΘΗΣΟΝΤΑΙ ΕΚΑΤΟΝ", nocheck=True,
         note="the page begins at the start of Amos 5:3, which Codex Alexandrinus opens ΔΙΟΤΙ where Swete's text has διὰ τοῦτο"),
    dict(vol=3, red=19, cap="Amos vi. 1-vii. 10", first="Amo 6:1", mid=True, full=591, read="ΕΠΙ ΤΟ ΟΡΟΣ ΣΑΜΑΡΕΙΑΣ ΑΠΕΤΡΥΓΗΣΑΝ ΑΡΧΑΣ ΕΘΝΩΝ ΚΑΙ ΕΙΣΗΛΘΟΝ ΑΥΤΟΙ ΟΙΚΟΣ ΤΟΥ ΙΣΡΑΗΛ"),
    dict(vol=3, red=20, cap="Amos vii. 10-ix. 1", first="Amo 7:10", mid=True, full=592, read="ΥΠΕΝΕΓΚΕΙΝ ΑΠΑΝΤΑΣ ΤΟΥΣ ΛΟΓΟΥΣ ΑΥΤΟΥ ΔΙΟΤΙ ΤΑΔΕ ΛΕΓΕΙ ΑΜΩΣ ΕΝ ΡΟΜΦΑΙΑ ΤΕΛΕΥΤΗΣΕΙ ΙΕΡΟΒΟΑΜ"),
    dict(vol=3, red=21, cap="Amos ix. 1-15", first="Amo 9:1", mid=True, full=593, read="ΤΟΥΣ ΚΑΤΑΛΟΙΠΟΥΣ ΑΥΤΩΝ ΕΝ ΡΟΜΦΑΙΑ ΑΠΟΚΤΕΝΩ ΟΥ ΔΙΑΦΕΥΞΕΤΑΙ ΕΞ ΑΥΤΩΝ ΦΕΥΓΩΝ"),
    dict(vol=3, red=22, cap="Mic. i. 1-ii. 7", first="Mic 1:1", mid=False, full=594, read="ΚΑΙ ΕΓΕΝΕΤΟ ΛΟΓΟΣ ΚΥ ΠΡΟΣ ΜΙΧΑΙΑΝ ΤΟΝ ΤΟΥ ΜΩΡΑΣΘΕΙ ΕΝ ΗΜΕΡΑΙΣ ΙΩΑΘΑΜ ΚΑΙ ΑΧΑΖ"),
    dict(vol=3, red=23, cap="(caption not legible in the scan; range bounded by the captions of leaves 22 and 24)", first="Mic 2:7", mid=True, full=595, read="Ο ΟΙΚΟΣ ΙΑΚΩΒ ΠΑΡΩΡΓΙΣΕΝ ΠΝΑ ΚΥ ΕΙ ΤΑΥΤΑ ΤΑ ΕΠΙΤΗΔΕΥΜΑΤΑ ΑΥΤΟΥ ΕΣΤΙΝ ΟΥΧ ΟΙ ΛΟΓΟΙ ΑΥΤΟΥ ΕΙΣΙΝ ΚΑΛΟΙ"),
    dict(vol=3, red=24, cap="Mic. iv. 1-v. 6", first="Mic 4:1", mid=True, full=596, read="ΚΑΙ ΣΠΕΥΣΟΥΣΙΝ ΠΡΟΣ ΑΥΤΟ ΛΑΟΙ ΚΑΙ ΠΟΡΕΥΣΟΝΤΑΙ ΕΘΝΗ ΠΟΛΛΑ ΚΑΙ ΕΡΟΥΣΙΝ ΔΕΥΤΕ ΑΝΑΒΩΜΕΝ"),
    dict(vol=3, red=25, cap="(caption not legible in the scan; range bounded by the captions of leaves 24 and 26)", first="Mic 5:7", mid=False, full=597, read="ΚΑΙ ΕΣΤΑΙ ΤΟ ΥΠΟΛΕΙΜΜΑ ΤΟΥ ΙΑΚΩΒ ΕΝ ΤΟΙΣ ΕΘΝΕΣΙΝ ΕΝ ΜΕΣΩ ΛΑΩΝ ΠΟΛΛΩΝ ΩΣ ΔΡΟΣΟΣ ΠΑΡΑ ΚΥ"),
    dict(vol=3, red=26, cap="Mic. vi. 16-vii. 20", first="Mic 6:16", mid=True, full=598, read="ΛΗΜΨΕΣΘΕ ΟΙΜΜΟΙ ΟΤΙ ΕΓΕΝΟΜΗΝ ΩΣ ΣΥΝΑΓΩΝ ΚΑΛΑΜΗΝ ΕΝ ΑΜΗΤΩ"),
    dict(vol=3, red=27, cap="Joel i. 1-ii. 3", first="Joe 1:1", mid=False, full=599, read="ΛΟΓΟΣ ΚΥ ΟΣ ΕΓΕΝΗΘΗ ΠΡΟΣ ΙΩΗΛ ΤΟΝ ΤΟΥ ΒΑΘΟΥΗΛ ΑΚΟΥΣΑΤΕ ΔΗ ΤΑΥΤΑ ΟΙ ΠΡΕΣΒΥΤΕΡΟΙ"),
    dict(vol=3, red=28, cap="Joel ii. 4-25", first="Joe 2:4", mid=False, full=600, read="ΩΣ ΟΡΑΣΙΣ ΙΠΠΩΝ Η ΟΨΙΣ ΑΥΤΩΝ ΚΑΙ ΩΣ ΙΠΠΕΙΣ ΟΥΤΩΣ ΚΑΤΑΔΙΩΞΟΝΤΑΙ ΩΣ ΦΩΝΗ ΑΡΜΑΤΩΝ"),
    dict(vol=3, red=29, cap="Joel ii. 25-iii. 16", first="Joe 2:25", mid=True, full=601, read="ΗΝ ΕΞΑΠΕΣΤΕΙΛΑ ΕΦ ΥΜΑΣ ΚΑΙ ΦΑΓΕΣΘΕ ΕΣΘΙΟΝΤΕΣ ΚΑΙ ΕΜΠΛΗΣΘΗΣΕΣΘΕ"),
    dict(vol=3, red=30, cap="Joel iii. 16-21, Obad. 1-12", first="Joe 3:16", mid=True, full=602, read="Ο ΔΕ ΚΣ ΦΕΙΣΕΤΑΙ ΤΟΥ ΛΑΟΥ ΑΥΤΟΥ ΚΑΙ ΕΝΙΣΧΥΣΕΙ ΤΟΥΣ ΥΙΟΥΣ ΙΣΡΑΗΛ"),
    dict(vol=3, red=31, cap="Obad. 13-21", first="Oba 1:13", mid=False, full=603, read="ΜΗΔΕ ΕΙΣΕΛΘΗΣ ΕΙΣ ΠΥΛΑΣ ΛΑΟΥ ΕΝ ΗΜΕΡΑ ΠΟΝΩΝ ΑΥΤΩΝ ΜΗΔΕ ΕΠΙΔΗΣ ΚΑΙ ΣΥ ΤΗΝ ΣΥΝΑΓΩΓΗΝ ΑΥΤΩΝ",
         note="the page also carries Jonah 1:1-11 in its second column (read on the plate: ΚΑΙ ΕΒΑΛΟΝ ΚΛΗΡΟΥΣ ΚΑΙ ΕΠΕΣΕΝ Ο ΚΛΗΡΟΣ ΕΠΙ ΙΩΝΑΝ, Jonah 1:7, down to Jonah 1:11), where the next page begins"),
    dict(vol=3, red=32, cap="Jonah i. 11-iii. 9", first="Jon 1:11", mid=True, full=604, read="ΣΩΜΕΝ ΚΑΙ ΚΟΠΑΣΕΙ Η ΘΑΛΑΣΣΑ ΑΦ ΗΜΩΝ ΟΤΙ Η ΘΑΛΑΣΣΑ ΕΠΟΡΕΥΕΤΟ ΚΑΙ ΕΞΗΓΕΙΡΕΝ ΜΑΛΛΟΝ ΚΛΥΔΩΝΑ"),
    dict(vol=3, red=33, cap="Jonah iii. 9-iv. 11, Nahum i. 1-6", first="Jon 3:9", mid=True, full=605, read="ΚΑΙ ΑΠΟΣΤΡΕΨΕΙ ΕΞ ΟΡΓΗΣ ΘΥΜΟΥ ΑΥΤΟΥ ΚΑΙ ΟΥ ΜΗ ΑΠΟΛΩΜΕΘΑ ΚΑΙ ΕΙΔΕΝ Ο ΘΣ ΤΑ ΕΡΓΑ ΑΥΤΩΝ"),
    dict(vol=3, red=34, cap="Nahum i. 6-iii. 2", first="Nah 1:6", mid=True, full=606, read="ΚΑΙ ΑΙ ΠΕΤΡΑΙ ΔΙΕΘΡΥΒΗΣΑΝ ΑΠ ΑΥΤΟΥ ΧΡΗΣΤΟΣ ΚΣ ΤΟΙΣ ΥΠΟΜΕΝΟΥΣΙΝ ΑΥΤΟΝ"),
    dict(vol=3, red=35, cap="Nahum iii. 2-19", first="Nah 3:2", mid=True, full=607, read="ΚΑΙ ΙΠΠΟΥ ΔΙΩΚΟΝΤΟΣ ΚΑΙ ΑΡΜΑΤΟΣ ΑΝΑΒΡΑΣΣΟΝΤΟΣ ΚΑΙ ΙΠΠΕΩΣ ΑΝΑΒΑΙΝΟΝΤΟΣ ΚΑΙ ΣΤΙΛΒΟΥΣΗΣ ΡΟΜΦΑΙΑΣ"),
    dict(vol=3, red=36, cap="Hab. i. 1-ii. 5", first="Hab 1:1", mid=False, full=608, read="ΤΟ ΛΗΜΜΑ Ο ΕΙΔΕΝ ΑΜΒΑΚΟΥΜ Ο ΠΡΟΦΗΤΗΣ ΕΩΣ ΤΙΝΟΣ ΚΕ ΚΕΚΡΑΞΟΜΑΙ ΚΑΙ ΟΥ ΜΗ ΕΙΣΑΚΟΥΣΗΣ"),
    dict(vol=3, red=37, cap="Hab. ii. 5-iii. 8", first="Hab 2:5", mid=True, full=609, read="ΚΑΙ ΕΙΣΔΕΞΕΤΑΙ ΠΡΟΣ ΑΥΤΟΝ ΠΑΝΤΑΣ ΤΟΥΣ ΛΑΟΥΣ ΟΥΧΙ ΤΑΥΤΑ ΠΑΝΤΑ ΠΑΡΑΒΟΛΗΝ ΚΑΤ ΑΥΤΟΥ ΛΗΜΨΟΝΤΑΙ"),
    dict(vol=3, red=38, cap="Hab. iii. 8-19, Zeph. i. 1-11", first="Hab 3:8", mid=True, full=610, read="ΟΤΙ ΕΠΙΒΗΣΗ ΕΠΙ ΤΟΥΣ ΙΠΠΟΥΣ ΣΟΥ ΚΑΙ Η ΙΠΠΑΣΙΑ ΣΟΥ ΣΩΤΗΡΙΑ ΕΝΤΕΙΝΩΝ ΕΝΤΕΝΕΙΣ ΤΟ ΤΟΞΟΝ ΣΟΥ"),
    dict(vol=3, red=39, cap="Zeph. i. 12-iii. 1", first="Zep 1:12", mid=False, full=611, read="ΚΑΙ ΕΣΤΑΙ ΕΝ ΕΚΕΙΝΗ ΤΗ ΗΜΕΡΑ ΕΞΕΡΕΥΝΗΣΩ ΤΗΝ ΙΕΡΟΥΣΑΛΗΜ ΜΕΤΑ ΛΥΧΝΟΥ"),
    dict(vol=3, red=40, cap="Zeph. iii. 1-20", first="Zep 3:1", mid=True, full=612, read="ΕΓΩ ΕΙΜΙ ΚΑΙ ΟΥΚ ΕΣΤΙ ΜΕΤ ΕΜΕ ΕΤΙ ΠΩΣ ΕΓΕΝΗΘΗ ΕΙΣ ΑΦΑΝΙΣΜΟΝ ΝΟΜΗ ΘΗΡΙΩΝ"),
    dict(vol=3, red=41, cap="Hag. i. 1-ii. 7", first="Hag 1:1", mid=False, full=613, read="ΕΝ ΤΩ ΔΕΥΤΕΡΩ ΕΤΕΙ ΕΠΙ ΔΑΡΕΙΟΥ ΤΟΥ ΒΑΣΙΛΕΩΣ ΕΝ ΤΩ ΜΗΝΙ ΤΩ ΕΚΤΩ ΜΙΑ ΤΟΥ ΜΗΝΟΣ"),
    dict(vol=3, red=42, cap="Hag. ii. 7-23", first="Hag 2:7", mid=True, full=614, read="ΤΟΥΤΟΝ ΔΟΞΗΣ ΛΕΓΕΙ ΚΣ ΠΑΝΤΟΚΡΑΤΩΡ ΕΜΟΝ ΤΟ ΑΡΓΥΡΙΟΝ ΚΑΙ ΕΜΟΝ ΤΟ ΧΡΥΣΙΟΝ"),
    dict(vol=3, red=43, cap="Zech. i. 1-21", first="Zec 1:1", mid=False, full=615, read="ΕΝ ΤΩ ΟΓΔΟΩ ΜΗΝΙ ΕΤΟΥΣ ΔΕΥΤΕΡΟΥ ΕΠΙ ΔΑΡΕΙΟΥ ΕΓΕΝΕΤΟ ΛΟΓΟΣ ΚΥ ΠΡΟΣ ΖΑΧΑΡΙΑΝ"),
    dict(vol=3, red=44, cap="Zech. ii. 1-iv. 1", first="Zec 2:1", mid=False, full=616, read="ΚΑΙ ΗΡΑ ΤΟΥΣ ΟΦΘΑΛΜΟΥΣ ΜΟΥ ΚΑΙ ΕΙΔΟΝ ΚΑΙ ΙΔΟΥ ΑΝΗΡ ΚΑΙ ΕΝ ΤΗ ΧΕΙΡΙ ΑΥΤΟΥ ΣΧΟΙΝΙΟΝ ΓΕΩΜΕΤΡΙΚΟΝ"),
    dict(vol=3, red=45, cap="Zech. iv. 1-v. 10", first="Zec 4:1", mid=True, full=617, read="ΑΝΘΡΩΠΟΝ ΟΤΑΝ ΕΞΕΓΕΡΘΗ ΕΚ ΥΠΝΟΥ ΑΥΤΟΥ ΚΑΙ ΕΙΠΕΝ ΠΡΟΣ ΜΕ ΤΙ ΣΥ ΒΛΕΠΕΙΣ"),
    dict(vol=3, red=46, cap="Zech. v. 11-vii. 7", first="Zec 5:11", mid=False, full=618, read="ΚΑΙ ΕΙΠΕΝ ΠΡΟΣ ΜΕ ΟΙΚΟΔΟΜΗΣΑΙ ΑΥΤΩ ΟΙΚΙΑΝ ΕΝ ΓΗ ΒΑΒΥΛΩΝΟΣ ΚΑΙ ΕΤΟΙΜΑΣΑΙ"),
    dict(vol=3, red=47, cap="Zech. vii. 7-viii. 12", first="Zec 7:7", mid=True, full=619, read="ΤΩΝ ΕΜΠΡΟΣΘΕΝ ΟΤΕ ΗΝ ΙΕΡΟΥΣΑΛΗΜ ΚΑΤΟΙΚΟΥΜΕΝΗ ΚΑΙ ΕΥΘΗΝΟΥΣΑ ΚΑΙ ΑΙ ΠΟΛΕΙΣ ΑΥΤΗΣ ΚΥΚΛΟΘΕΝ"),
    dict(vol=3, red=48, cap="Zech. viii. 12-ix. 10", first="Zec 8:12", mid=True, full=620, read="ΠΑΝΤΑ ΤΑΥΤΑ ΚΑΙ ΕΣΤΑΙ ΟΝ ΤΡΟΠΟΝ ΗΤΕ ΕΝ ΚΑΤΑΡΑ ΕΝ ΤΟΙΣ ΕΘΝΕΣΙΝ ΟΙΚΟΣ ΙΟΥΔΑ ΚΑΙ ΟΙΚΟΣ ΙΣΡΑΗΛ"),
    dict(vol=3, red=49, cap="Zech. ix. 10-xi. 2", first="Zec 9:10", mid=True, full=621, read="ΚΑΙ ΕΞΟΛΕΘΡΕΥΘΗΣΕΤΑΙ ΤΟΞΟΝ ΠΟΛΕΜΙΚΟΝ ΚΑΙ ΠΛΗΘΟΣ ΚΑΙ ΕΙΡΗΝΗ ΕΞ ΕΘΝΩΝ"),
    dict(vol=3, red=50, cap="Zech. xi. 2-xii. 4", first="Zec 11:2", mid=True, full=622, read="ΟΤΙ ΜΕΓΑΛΩΣ ΜΕΓΙΣΤΑΝΕΣ ΕΤΑΛΑΙΠΩΡΗΣΑΝ ΟΛΟΛΥΞΑΤΕ ΔΡΥΕΣ ΤΗΣ ΒΑΣΑΝΙΤΙΔΟΣ"),
    dict(vol=3, red=51, cap="Zech. xii. 4-xiii. 9", first="Zec 12:4", mid=True, full=623, read="ΤΟΥΣ ΟΦΘΑΛΜΟΥΣ ΜΟΥ ΚΑΙ ΠΑΝΤΑΣ ΤΟΥΣ ΙΠΠΟΥΣ ΤΩΝ ΛΑΩΝ ΠΑΤΑΞΩ ΕΝ ΑΠΟΤΥΦΛΩΣΕΙ"),
    dict(vol=3, red=52, cap="Zech. xiii. 9-xiv. 18", first="Zec 13:9", mid=True, full=624, read="ΑΥΤΟΣ ΕΠΙΚΑΛΕΣΕΤΑΙ ΤΟ ΟΝΟΜΑ ΜΟΥ ΚΑΙ ΕΓΩ ΕΠΑΚΟΥΣΟΜΑΙ ΑΥΤΩ ΚΑΙ ΕΡΩ ΛΑΟΣ ΜΟΥ ΟΥΤΟΣ ΕΣΤΙΝ"),
    dict(vol=3, red=53, cap="Zech. xiv. 18-21, Mal. i. 1-10", first="Zec 14:18", mid=True, full=625, read="ΜΗ ΑΝΑΒΗ ΕΚΕΙ ΕΠΙ ΤΟΥΤΟΙΣ ΕΣΤΑΙ Η ΠΤΩΣΙΣ ΗΝ ΠΑΤΑΞΕΙ ΚΣ ΠΑΝΤΑ ΤΑ ΕΘΝΗ"),
    dict(vol=3, red=54, cap="Mal. i. 10-ii. 14", first="Mal 1:10", mid=True, full=626, read="ΚΑΙ ΟΥ ΚΑΝΘΗΣΕΤΑΙ ΤΟ ΘΥΣΙΑΣΤΗΡΙΟΝ ΜΟΥ ΔΩΡΕΑΝ ΟΥΚ ΕΣΤΙΝ ΜΟΥ ΘΕΛΗΜΑ ΕΝ ΥΜΙΝ"),
    dict(vol=3, red=55, cap="Mal. ii. 14-iii. 17", first="Mal 2:14", mid=True, full=627, read="ΗΝ ΕΓΚΑΤΕΛΙΠΕΣ ΚΑΙ ΑΥΤΗ ΚΟΙΝΩΝΟΣ ΣΟΥ ΚΑΙ ΓΥΝΗ ΔΙΑΘΗΚΗΣ ΣΟΥ ΚΑΙ ΟΥΚ ΑΛΛΟΣ ΕΠΟΙΗΣΕΝ"),
    dict(vol=3, red=56, cap="Mal. iii. 17-iv. 6, Is. i. 1-13", first="Mal 3:17", mid=True, full=628, read="ΛΕΓΕΙ ΚΣ ΠΑΝΤΟΚΡΑΤΩΡ ΕΙΣ ΗΜΕΡΑΝ ΗΝ ΕΓΩ ΠΟΙΩ ΕΙΣ ΠΕΡΙΠΟΙΗΣΙΝ ΚΑΙ ΑΙΡΕΤΙΩ ΑΥΤΟΥΣ"),
    dict(vol=3, red=57, cap="(caption not legible in the scan; range bounded by the captions of leaves 56 and 58)", first="Isa 1:13", mid=True, full=629, read="ΤΑΣ ΝΟΥΜΗΝΙΑΣ ΥΜΩΝ ΚΑΙ ΤΑ ΣΑΒΒΑΤΑ ΚΑΙ ΗΜΕΡΑΝ ΜΕΓΑΛΗΝ ΟΥΚ ΑΝΕΧΟΜΑΙ ΝΗΣΤΕΙΑΝ ΚΑΙ ΑΡΓΙΑΝ"),
    dict(vol=3, red=58, cap="Is. ii. 4-iii. 8", first="Isa 2:4", mid=True, full=630, read="ΜΑΧΑΙΡΑΝ ΚΑΙ ΟΥ ΜΗ ΜΑΘΩΣΙΝ ΕΤΙ ΠΟΛΕΜΕΙΝ ΚΑΙ ΝΥΝ Ο ΟΙΚΟΣ ΙΑΚΩΒ ΔΕΥΤΕ ΠΟΡΕΥΘΩΜΕΝ"),
    dict(vol=3, red=59, cap="Is. iii. 8-iv. 5", first="Isa 3:8", mid=True, full=631, read="ΚΑΙ Η ΓΛΩΣΣΑ ΑΥΤΩΝ ΜΕΤΑ ΑΝΟΜΙΑΣ ΤΑ ΠΡΟΣ ΚΝ ΑΠΕΙΘΟΥΝΤΕΣ ΔΙΟΤΙ ΝΥΝ ΕΤΑΠΕΙΝΩΘΗ Η ΔΟΞΑ ΑΥΤΩΝ"),
    dict(vol=3, red=60, cap="Is. iv. 5-v. 22", first="Isa 4:5", mid=True, full=632, read="ΤΟ ΟΡΟΣ ΣΙΩΝ ΚΑΙ ΠΑΝΤΑ ΤΑ ΠΕΡΙΚΥΚΛΩ ΑΥΤΗΣ ΣΚΙΑΣΕΙ ΝΕΦΕΛΗ ΗΜΕΡΑΣ"),
    dict(vol=3, red=61, cap="Is. v. 22-vi. 10", first="Isa 5:22", mid=True, full=633, read="ΟΙ ΠΙΝΟΝΤΕΣ ΚΑΙ ΟΙ ΔΥΝΑΣΤΑΙ ΟΙ ΚΕΡΑΝΝΥΝΤΕΣ ΤΟ ΣΙΚΕΡΑ ΟΙ ΔΙΚΑΙΟΥΝΤΕΣ ΤΟΝ ΑΣΕΒΗ"),
    dict(vol=3, red=62, cap="Is. vi. 10-vii. 20", first="Isa 6:10", mid=True, full=634, read="ΕΠΙΣΤΡΕΨΩΣΙΝ ΚΑΙ ΙΑΣΟΜΑΙ ΑΥΤΟΥΣ ΚΑΙ ΕΙΠΑ ΕΩΣ ΠΟΤΕ ΚΕ ΚΑΙ ΕΙΠΕΝ ΕΩΣ ΑΝ ΕΡΗΜΩΘΩΣΙΝ ΠΟΛΕΙΣ"),
    dict(vol=3, red=63, cap="Is. vii. 21-viii. 19", first="Isa 7:21", mid=False, full=635, read="ΚΑΙ ΕΣΤΑΙ ΕΝ ΤΗ ΗΜΕΡΑ ΕΚΕΙΝΗ ΘΡΕΨΕΙ ΑΝΘΡΩΠΟΣ ΔΑΜΑΛΙΝ ΒΟΩΝ ΚΑΙ ΔΥΟ ΠΡΟΒΑΤΑ"),
    dict(vol=3, red=64, cap="Is. viii. 19-ix. 17", first="Isa 8:19", mid=True, full=636, read="ΚΑΙ ΤΟΥΣ ΕΓΓΑΣΤΡΙΜΥΘΟΥΣ ΤΟΥΣ ΚΕΝΟΛΟΓΟΥΝΤΑΣ ΟΙ ΕΚ ΤΗΣ ΚΟΙΛΙΑΣ ΦΩΝΟΥΣΙΝ", nocheck=True,
         note="Codex Alexandrinus' wording here differs from Swete's (Codex Vaticanus) text, so the opening words were identified by eye in Alexandrinus' wording of this verse"),
    dict(vol=3, red=65, cap="Is. ix. 17-x. 18", first="Isa 9:17", mid=True, full=637, read="ΚΑΙ ΠΑΝ ΣΤΟΜΑ ΛΑΛΕΙ ΑΔΙΚΑ ΕΠΙ ΠΑΣΙ ΤΟΥΤΟΙΣ ΟΥΚ ΑΠΕΣΤΡΑΦΗ Ο ΘΥΜΟΣ"),
    dict(vol=3, red=66, cap="Is. x. 19-xi. 11", first="Isa 10:19", mid=False, full=638, read="ΚΑΙ ΟΙ ΚΑΤΑΛΕΙΦΘΕΝΤΕΣ ΑΠ ΑΥΤΩΝ ΕΣΟΝΤΑΙ ΑΡΙΘΜΟΣ ΚΑΙ ΠΑΙΔΙΟΝ ΓΡΑΨΕΙ ΑΥΤΟΥΣ"),
    dict(vol=3, red=67, cap="Is. xi. 11-xiii. 12", first="Isa 11:11", mid=True, full=639, read="ΚΑΙ ΒΑΒΥΛΩΝΙΑΣ ΚΑΙ ΑΙΘΙΟΠΙΑΣ ΚΑΙ ΑΠΟ ΑΙΛΑΜΙΤΩΝ ΚΑΙ ΑΠΟ ΗΛΙΟΥ ΑΝΑΤΟΛΩΝ"),
    dict(vol=3, red=68, cap="Is. xiii. 12-xiv. 14", first="Isa 13:12", mid=True, full=640, read="ΤΟ ΕΝ ΣΟΥΦΕΙΡ Ο ΓΑΡ ΟΥΡΑΝΟΣ ΘΥΜΩΘΗΣΕΤΑΙ ΚΑΙ Η ΓΗ ΣΕΙΣΘΗΣΕΤΑΙ"),
    dict(vol=3, red=69, cap="(caption not legible in the scan; range bounded by the captions of leaves 68 and 70)", first="Isa 14:15", mid=False, full=641, read="ΝΥΝ ΔΕ ΕΙΣ ΑΔΟΥ ΚΑΤΑΒΗΣΗ ΚΑΙ ΕΙΣ ΤΑ ΘΕΜΕΛΙΑ ΤΗΣ ΓΗΣ ΟΙ ΙΔΟΝΤΕΣ ΣΕ ΘΑΥΜΑΣΟΥΣΙΝ"),
    dict(vol=3, red=70, cap="(caption not legible in the scan; range bounded by the captions of leaves 69 and 71)", first="Isa 15:6", mid=False, full=642, read="ΤΟ ΥΔΩΡ ΤΟΥ ΝΕΜΡΕΙΜ ΕΡΗΜΟΝ ΕΣΤΑΙ ΚΑΙ Ο ΧΟΡΤΟΣ ΑΥΤΗΣ ΕΚΛΕΙΨΕΙ"),
    dict(vol=3, red=71, cap="Is. xvii. 6-xix. 3", first="Isa 17:6", mid=True, full=643, read="ΜΕΤΕΩΡΟΥ Η ΤΕΣΣΑΡΕΣ Η ΠΕΝΤΕ ΕΠΙ ΤΩΝ ΚΛΑΔΩΝ ΑΥΤΟΥ ΚΑΤΑΛΕΙΦΘΗ"),
    dict(vol=3, red=72, cap="Is. xix. 3-xx. 1", first="Isa 19:3", mid=True, full=644, read="ΑΥΤΩΝ ΚΑΙ ΤΑ ΑΓΑΛΜΑΤΑ ΑΥΤΩΝ ΚΑΙ ΤΟΥΣ ΕΚ ΤΗΣ ΓΗΣ ΦΩΝΟΥΝΤΑΣ ΚΑΙ ΤΟΥΣ ΕΓΓΑΣΤΡΙΜΥΘΟΥΣ"),
    dict(vol=3, red=73, cap="Is. xx. 1-xxii. 1", first="Isa 20:1", mid=True, full=645, read="ΒΑΣΙΛΕΩΣ ΑΣΣΥΡΙΩΝ ΚΑΙ ΕΠΟΛΕΜΗΣΕΝ ΤΗΝ ΑΖΩΤΟΝ ΚΑΙ ΚΑΤΕΛΑΒΕΤΟ ΑΥΤΗΝ"),
    dict(vol=3, red=74, cap="Is. xxii. 2-25", first="Isa 22:2", mid=False, full=646, read="ΕΝΕΠΛΗΣΘΗ Η ΠΟΛΙΣ ΒΟΩΝΤΩΝ ΟΙ ΤΡΑΥΜΑΤΙΑΙ ΣΟΥ ΟΥ ΤΡΑΥΜΑΤΙΑΙ ΜΑΧΑΙΡΑΣ ΟΥΔΕ ΟΙ ΝΕΚΡΟΙ ΣΟΥ"),
    dict(vol=3, red=75, cap="Is. xxiii. 1-xxiv. 8", first="Isa 23:1", mid=False, full=647, read="ΟΛΟΛΥΖΕΤΕ ΠΛΟΙΑ ΚΑΡΧΗΔΟΝΟΣ ΟΤΙ ΑΠΩΛΕΤΟ ΚΑΙ ΟΥΚΕΤΙ ΕΡΧΟΝΤΑΙ", nocheck=True,
         note="the page begins at Isa. 23:1 (ΟΛΟΛΥΖΕΤΕ ΠΛΟΙΑ ΚΑΡΧΗΔΟΝΟΣ), as the captions show (xxii. 25 ends the preceding page); Swete's verse 23:1 also includes the heading Τὸ ὅραμα Τύρου"),
    dict(vol=3, red=76, cap="Is. xxiv. 8-xxv. 11", first="Isa 24:8", mid=True, full=648, read="ΚΑΙ ΠΛΟΥΤΟΣ ΑΣΕΒΩΝ ΠΕΠΑΥΤΑΙ ΦΩΝΗ ΚΙΘΑΡΑΣ ΗΣΧΥΝΘΗΣΑΝ ΟΥΚ ΕΠΙΟΝ ΟΙΝΟΝ"),
    dict(vol=3, red=77, cap="Is. xxv. 11-xxvii. 3", first="Isa 25:11", mid=True, full=649, read="ΚΑΙ ΤΑΠΕΙΝΩΣΕΙ ΤΗΝ ΥΒΡΙΝ ΑΥΤΟΥ ΕΦ Α ΤΑΣ ΧΕΙΡΑΣ ΕΠΕΒΑΛΕΝ ΚΑΙ ΤΟ ΥΨΟΣ ΤΗΣ ΚΑΤΑΦΥΓΗΣ"),
    dict(vol=3, red=78, cap="Is. xxvii. 3-xxviii. 11", first="Isa 27:3", mid=True, full=650, read="ΤΕΙΧΟΣ ΚΑΙ ΟΥΚ ΕΣΤΙΝ Η ΟΥΚ ΕΠΕΛΑΒΕΤΟ ΑΥΤΗΣ ΤΙΣ ΜΕ ΘΗΣΕΙ ΦΥΛΑΣΣΕΙΝ ΚΑΛΑΜΗΝ ΕΝ ΑΓΡΩ",
         note="the first line holds the last word of 27:3 (ΤΕΙΧΟΣ); 27:4 follows"),
    dict(vol=3, red=79, cap="Is. xxviii. 11-xxix. 5", first="Isa 28:11", mid=True, full=651, read="ΧΕΙΛΕΩΝ ΔΙΑ ΓΛΩΣΣΗΣ ΕΤΕΡΑΣ ΟΤΙ ΛΑΛΗΣΟΥΣΙΝ ΤΩ ΛΑΩ ΤΟΥΤΩ ΛΕΓΟΝΤΕΣ ΑΥΤΩ"),
    dict(vol=3, red=80, cap="Is. xxix. 5-xxx. 1", first="Isa 29:5", mid=True, full=652, read="ΩΣ ΧΝΟΥΣ ΦΕΡΟΜΕΝΟΣ ΚΑΙ ΕΣΤΑΙ ΩΣ ΣΤΙΓΜΗ ΠΑΡΑΧΡΗΜΑ ΠΑΡΑ ΚΥ ΣΑΒΑΩΘ", nocheck=True,
         note="Codex Alexandrinus' wording here differs from Swete's (Codex Vaticanus) text, so the opening words were identified by eye in Alexandrinus' wording of this verse"),
    dict(vol=3, red=81, cap="Is. xxx. 1-21", first="Isa 30:1", mid=True, full=653, read="ΤΑΔΕ ΛΕΓΕΙ ΚΣ ΟΥΑΙ ΤΕΚΝΑ ΑΠΟΣΤΑΤΑΙ ΕΠΟΙΗΣΑΤΕ ΒΟΥΛΗΝ ΟΥ ΔΙ ΕΜΟΥ", nocheck=True,
         note="Isa. 30:1 is divided between this page and the preceding one, as both captions show (xxx. 1); this page begins ΤΑΔΕ ΛΕΓΕΙ ΚΣ, where Codex Alexandrinus' word order differs from Swete's"),
    dict(vol=3, red=82, cap="Is. xxx. 21-xxxi. 6", first="Isa 30:21", mid=True, full=654, read="ΠΛΑΝΗΘΕΝΤΩΝ ΟΙ ΛΕΓΟΝΤΕΣ ΑΥΤΗ Η ΟΔΟΣ ΠΟΡΕΥΘΩΜΕΝ ΕΝ ΑΥΤΗ ΕΙΤΕ ΔΕΞΙΑ ΕΙΤΕ ΑΡΙΣΤΕΡΑ"),
    dict(vol=3, red=83, cap="Is. xxxi. 6-xxxiii. 3", first="Isa 31:6", mid=True, full=655, read="ΚΑΙ ΑΝΟΜΟΝ ΟΤΙ ΤΗ ΗΜΕΡΑ ΕΚΕΙΝΗ ΑΠΑΡΝΗΣΟΝΤΑΙ ΟΙ ΑΝΘΡΩΠΟΙ ΤΑ ΧΕΙΡΟΠΟΙΗΤΑ ΑΥΤΩΝ"),
    dict(vol=3, red=84, cap="Is. xxxiii. 3-xxxiv. 2", first="Isa 33:3", mid=True, full=656, read="ΔΙΑΣΠΑΡΗΣΑΝΤΑ ΕΘΝΗ ΝΥΝ ΔΕ ΣΥΝΑΧΘΗΣΕΤΑΙ ΤΑ ΣΚΥΛΑ ΥΜΩΝ ΑΠΟ ΜΙΚΡΟΥ ΚΑΙ ΜΕΓΑΛΟΥ"),
    dict(vol=3, red=85, cap="Is. xxxiv. 2-xxxv. 9", first="Isa 34:2", mid=True, full=657, read="ΚΑΙ ΟΡΓΗ ΕΠΙ ΤΟΝ ΑΡΙΘΜΟΝ ΑΥΤΩΝ ΤΟΥ ΑΠΟΛΕΣΑΙ ΑΥΤΟΥΣ ΚΑΙ ΠΑΡΑΔΟΥΝΑΙ ΑΥΤΟΥΣ ΕΙΣ ΣΦΑΓΗΝ"),
    dict(vol=3, red=86, cap="Is. xxxv. 9-xxxvi. 22", first="Isa 35:9", mid=True, full=658, read="ΟΥ ΜΗ ΑΝΑΒΗ ΕΠ ΑΥΤΗΝ ΟΥΔΕ ΜΗ ΕΥΡΕΘΗ ΕΚΕΙ ΑΛΛΑ ΠΟΡΕΥΣΟΝΤΑΙ ΕΝ ΑΥΤΗ ΛΕΛΥΤΡΩΜΕΝΟΙ"),
    dict(vol=3, red=87, cap="Is. xxxvi. 22-xxxvii. 24", first="Isa 36:22", mid=True, full=659, read="ΤΗΣ ΔΥΝΑΜΕΩΣ ΚΑΙ ΙΩΑΧ Ο ΤΟΥ ΑΣΑΦ Ο ΥΠΟΜΝΗΜΑΤΟΓΡΑΦΟΣ ΠΡΟΣ ΕΖΕΚΙΑΝ"),
    dict(vol=3, red=88, cap="Is. xxxvii. 24-xxxviii. 12", first="Isa 37:24", mid=True, full=660, read="ΚΑΙ ΤΟ ΚΑΛΛΟΣ ΤΗΣ ΚΥΠΑΡΙΣΣΟΥ ΚΑΙ ΕΙΣΗΛΘΟΝ ΕΙΣ ΥΨΟΣ ΤΟΥ ΔΡΥΜΟΥ"),
    dict(vol=3, red=89, cap="Is. xxxviii. 12-xl. 5", first="Isa 38:12", mid=True, full=661, read="ΓΕΝΕΙΑΣ ΜΟΥ ΕΞΗΛΘΕΝ ΚΑΙ ΑΠΗΛΘΕΝ ΑΠ ΕΜΟΥ ΩΣ Ο ΚΑΤΑΛΥΩΝ ΣΚΗΝΗΝ ΠΗΞΑΣ"),
    dict(vol=3, red=90, cap="Is. xl. 6-xli. 4", first="Isa 40:6", mid=False, full=662, read="ΦΩΝΗ ΛΕΓΟΝΤΟΣ ΒΟΗΣΟΝ ΚΑΙ ΕΙΠΑ ΤΙ ΒΟΗΣΩ ΠΑΣΑ ΣΑΡΞ ΧΟΡΤΟΣ ΚΑΙ ΠΑΣΑ ΔΟΞΑ ΑΝΘΡΩΠΟΥ"),
    dict(vol=3, red=91, cap="Is. xli. 4-xlii. 1", first="Isa 41:4", mid=True, full=663, read="ΚΑΙ ΕΠΟΙΗΣΕΝ ΤΑΥΤΑ ΚΑΛΕΣΑΣ ΑΥΤΗΝ ΑΠΟ ΓΕΝΕΩΝ ΑΡΧΗΣ ΕΓΩ ΘΣ ΠΡΩΤΟΣ"),
    dict(vol=3, red=92, cap="Is. xlii. 1-xliii. 2", first="Isa 42:1", mid=True, full=664, read="ΕΔΩΚΑ ΤΟ ΠΝΑ ΜΟΥ ΕΠ ΑΥΤΟΝ ΚΡΙΣΙΝ ΤΟΙΣ ΕΘΝΕΣΙΝ ΕΞΟΙΣΕΙ ΟΥ ΚΕΚΡΑΞΕΤΑΙ"),
    dict(vol=3, red=93, cap="Is. xliii. 2-xliv. 2", first="Isa 43:2", mid=True, full=665, read="ΚΑΙ ΠΟΤΑΜΟΙ ΟΥ ΣΥΓΚΛΥΣΟΥΣΙΝ ΣΕ ΚΑΙ ΕΑΝ ΔΙΕΛΘΗΣ ΔΙΑ ΠΥΡΟΣ ΟΥ ΜΗ ΚΑΤΑΚΑΥΘΗΣ"),
    dict(vol=3, red=94, cap="Is. xliv. 2-25", first="Isa 44:2", mid=True, full=666, read="ΜΗ ΦΟΒΟΥ ΠΑΙΣ ΜΟΥ ΙΑΚΩΒ ΚΑΙ Ο ΗΓΑΠΗΜΕΝΟΣ ΙΣΡΑΗΛ ΟΝ ΕΞΕΛΕΞΑΜΗΝ"),
    dict(vol=3, red=95, cap="Is. xliv. 25-xlv. 19", first="Isa 44:25", mid=True, full=667, read="ΑΠΟΣΤΡΕΦΩΝ ΦΡΟΝΙΜΟΥΣ ΕΙΣ ΤΑ ΟΠΙΣΩ ΚΑΙ ΤΗΝ ΒΟΥΛΗΝ ΑΥΤΩΝ ΜΩΡΕΥΩΝ"),
    dict(vol=3, red=96, cap="Is. xlv. 19-xlvii. 5", first="Isa 45:19", mid=True, full=668, read="ΛΑΛΩΝ ΔΙΚΑΙΟΣΥΝΗΝ ΚΑΙ ΑΝΑΓΓΕΛΛΩΝ ΑΛΗΘΕΙΑΝ ΣΥΝΑΧΘΗΤΕ ΚΑΙ ΗΚΕΤΕ ΒΟΥΛΕΥΣΑΣΘΕ"),
    dict(vol=3, red=97, cap="Is. xlvii. 6-xlviii. 13", first="Isa 47:6", mid=False, full=669, read="ΠΑΡΩΞΥΝΘΗΝ ΕΠΙ ΤΩ ΛΑΩ ΜΟΥ ΕΜΙΑΝΑΣ ΤΗΝ ΚΛΗΡΟΝΟΜΙΑΝ ΜΟΥ ΕΓΩ ΕΔΩΚΑ ΕΙΣ ΤΗΝ ΧΕΙΡΑ ΣΟΥ"),
    dict(vol=3, red=98, cap="Is. xlviii. 14-xlix. 11", first="Isa 48:14", mid=False, full=670, read="ΚΑΙ ΣΥΝΑΧΘΗΣΟΝΤΑΙ ΠΑΝΤΕΣ ΚΑΙ ΑΚΟΥΣΟΝΤΑΙ ΤΙΣ ΑΥΤΟΙΣ ΑΝΗΓΓΕΙΛΕΝ ΤΑΥΤΑ"),
    dict(vol=3, red=99, cap="Is. xlix. 12-l. 6", first="Isa 49:12", mid=False, full=671, read="ΙΔΟΥ ΟΥΤΟΙ ΠΟΡΡΩΘΕΝ ΕΡΧΟΝΤΑΙ ΟΥΤΟΙ ΑΠΟ ΒΟΡΡΑ ΚΑΙ ΟΥΤΟΙ ΑΠΟ ΘΑΛΑΣΣΗΣ",
         note="the page begins at the start of 49:12, which Codex Alexandrinus words ΕΡΧΟΝΤΑΙ where Swete's text has ἥξουσιν"),
    dict(vol=3, red=100, cap="Is. l. 6-li. 15", first="Isa 50:6", mid=True, full=672, read="ΤΟ ΔΕ ΠΡΟΣΩΠΟΝ ΜΟΥ ΟΥΚ ΑΠΕΣΤΡΕΨΑ ΑΠΟ ΑΙΣΧΥΝΗΣ ΕΜΠΤΥΣΜΑΤΩΝ"),
    dict(vol=3, red=101, cap="Is. li. 15-lii. 15", first="Isa 51:15", mid=True, full=673, read="ΘΑΛΑΣΣΑΝ ΚΑΙ ΗΧΟΥΝΤΑ ΚΥΜΑΤΑ ΑΥΤΗΣ ΚΣ ΣΑΒΑΩΘ ΟΝΟΜΑ ΜΟΥ"),
    dict(vol=3, red=102, cap="Is. lii. 15-liv. 11", first="Isa 52:15", mid=True, full=674, read="ΟΤΙ ΟΙΣ ΟΥΚ ΑΝΗΓΓΕΛΗ ΠΕΡΙ ΑΥΤΟΥ ΟΨΟΝΤΑΙ ΚΑΙ ΟΙ ΟΥΚ ΑΚΗΚΟΑΣΙΝ ΣΥΝΗΣΟΥΣΙΝ"),
    dict(vol=3, red=103, cap="Is. liv. 12-lvi. 4", first="Isa 54:12", mid=False, full=675, read="ΚΑΙ ΘΗΣΩ ΤΑΣ ΕΠΑΛΞΕΙΣ ΣΟΥ ΙΑΣΠΙΝ ΚΑΙ ΤΑΣ ΠΥΛΑΣ ΣΟΥ ΛΙΘΟΥΣ ΚΡΥΣΤΑΛΛΟΥ"),
    dict(vol=3, red=104, cap="Is. lvi. 4-lvii. 15", first="Isa 56:4", mid=True, full=676, read="ΚΑΙ ΑΝΤΕΧΩΝΤΑΙ ΤΗΣ ΔΙΑΘΗΚΗΣ ΜΟΥ ΔΩΣΩ ΑΥΤΟΙΣ ΕΝ ΤΩ ΟΙΚΩ ΜΟΥ ΚΑΙ ΕΝ ΤΩ ΤΕΙΧΕΙ ΜΟΥ ΤΟΠΟΝ"),
    dict(vol=3, red=105, cap="Is. lvii. 15-lviii. 12", first="Isa 57:15", mid=True, full=677, read="ΚΑΙ ΔΙΔΟΥΣ ΖΩΗΝ ΤΟΙΣ ΣΥΝΤΕΤΡΙΜΜΕΝΟΙΣ ΤΗΝ ΚΑΡΔΙΑΝ ΟΥ ΓΑΡ ΕΙΣ ΤΟΝ ΑΙΩΝΑ ΕΚΔΙΚΗΣΩ"),
    dict(vol=3, red=106, cap="(caption not legible in the scan; range bounded by the captions of leaves 105 and 107)", first="Isa 58:13", mid=False, full=678, read="ΕΑΝ ΑΠΟΣΤΡΕΨΗΣ ΤΟΝ ΠΟΔΑ ΣΟΥ ΑΠΟ ΤΩΝ ΣΑΒΒΑΤΩΝ ΤΟΥ ΜΗ ΠΟΙΕΙΝ ΤΑ ΘΕΛΗΜΑΤΑ ΣΟΥ"),
    dict(vol=3, red=107, cap="Is. lix. 21-lx. 21", first="Isa 59:21", mid=True, full=679, read="ΤΟ ΠΝΑ ΤΟ ΕΜΟΝ Ο ΕΣΤΙΝ ΕΠΙ ΣΟΙ ΚΑΙ ΤΑ ΡΗΜΑΤΑ Α ΕΔΩΚΑ ΕΙΣ ΤΟ ΣΤΟΜΑ ΣΟΥ"),
    dict(vol=3, red=108, cap="Is. lx. 21-lxii. 10", first="Isa 60:21", mid=True, full=680, read="ΕΡΓΑ ΧΕΙΡΩΝ ΑΥΤΟΥ ΕΙΣ ΔΟΞΑΝ Ο ΟΛΙΓΟΣΤΟΣ ΕΣΤΑΙ ΕΙΣ ΧΙΛΙΑΔΑΣ"),
    dict(vol=3, red=109, cap="Is. lxii. 10-lxiv. 2", first="Isa 62:10", mid=True, full=681, read="ΚΑΙ ΤΟΥΣ ΛΙΘΟΥΣ ΤΟΥΣ ΕΚ ΤΗΣ ΟΔΟΥ ΔΙΑΡΡΙΨΑΤΕ ΕΞΑΡΑΤΕ ΣΥΣΣΗΜΟΝ ΕΙΣ ΤΑ ΕΘΝΗ"),
    dict(vol=3, red=110, cap="Is. lxiv. 2-lxv. 13", first="Isa 64:2", mid=True, full=682, read="ΑΠΟ ΠΡΟΣΩΠΟΥ ΣΟΥ ΕΘΝΗ ΤΑΡΑΧΘΗΣΟΝΤΑΙ ΟΤΑΝ ΠΟΙΗΣΗΣ ΤΑ ΕΝΔΟΞΑ"),
    dict(vol=3, red=111, cap="Is. lxv. 13-lxvi. 6", first="Isa 65:13", mid=True, full=683, read="ΙΔΟΥ ΟΙ ΔΟΥΛΕΥΟΝΤΕΣ ΜΟΙ ΕΥΦΡΑΝΘΗΣΟΝΤΑΙ ΥΜΕΙΣ ΔΕ ΑΙΣΧΥΝΘΗΣΕΣΘΕ"),
    dict(vol=3, red=112, cap="Is. lxvi. 7-24", first="Isa 66:7", mid=False, full=684, read="ΠΡΙΝ ΤΗΝ ΩΔΙΝΟΥΣΑΝ ΤΕΚΕΙΝ ΠΡΙΝ ΕΛΘΕΙΝ ΤΟΝ ΠΟΝΟΝ ΤΩΝ ΩΔΙΝΩΝ ΕΞΕΦΥΓΕΝ ΚΑΙ ΕΤΕΚΕΝ ΑΡΣΕΝ"),
    dict(vol=3, red=113, cap="Jer. i. 1-ii. 8", first="Jer 1:1", mid=False, full=686, read="ΤΟ ΡΗΜΑ ΤΟΥ ΘΥ Ο ΕΓΕΝΕΤΟ ΕΠΙ ΙΕΡΕΜΙΑΝ ΤΟΝ ΤΟΥ ΧΕΛΚΙΟΥ ΕΚ ΤΩΝ ΙΕΡΕΩΝ ΟΣ ΚΑΤΩΚΕΙ ΕΝ ΑΝΑΘΩΘ"),
    dict(vol=3, red=114, cap="Jer. ii. 9-33", first="Jer 2:9", mid=False, full=687, read="ΔΙΑ ΤΟΥΤΟ ΕΤΙ ΚΡΙΘΗΣΟΜΑΙ ΠΡΟΣ ΥΜΑΣ ΛΕΓΕΙ ΚΣ ΚΑΙ ΠΡΟΣ ΤΟΥΣ ΥΙΟΥΣ ΤΩΝ ΥΙΩΝ ΥΜΩΝ ΚΡΙΘΗΣΟΜΑΙ"),
    dict(vol=3, red=115, cap="Jer. ii. 34-iii. 18", first="Jer 2:34", mid=False, full=688, read="ΚΑΙ ΕΝ ΤΑΙΣ ΧΕΡΣΙΝ ΣΟΥ ΕΥΡΕΘΗΣΑΝ ΑΙΜΑΤΑ ΨΥΧΩΝ ΑΘΩΩΝ ΟΥΚ ΕΝ ΔΙΟΡΥΓΜΑΣΙΝ ΕΥΡΟΝ ΑΥΤΟΥΣ"),
    dict(vol=3, red=116, cap="Jer. iii. 19-iv. 18", first="Jer 3:19", mid=False, full=689, read="ΚΑΙ ΕΓΩ ΕΙΠΑ ΓΕΝΟΙΤΟ ΚΕ ΟΤΙ ΤΑΞΩ ΣΕ ΕΙΣ ΤΕΚΝΑ ΚΑΙ ΔΩΣΩ ΣΟΙ ΓΗΝ ΕΚΛΕΚΤΗΝ ΚΛΗΡΟΝΟΜΙΑΝ ΠΑΝΤΟΚΡΑΤΟΡΟΣ"),
    dict(vol=3, red=117, cap="Jer. iv. 19-v. 10", first="Jer 4:19", mid=False, full=690, read="ΤΗΝ ΚΟΙΛΙΑΝ ΜΟΥ ΤΗΝ ΚΟΙΛΙΑΝ ΜΟΥ ΑΛΓΩ ΚΑΙ ΤΑ ΑΙΣΘΗΤΗΡΙΑ ΤΗΣ ΚΑΡΔΙΑΣ ΜΟΥ", nocheck=True,
         note="the page begins at the start of Jer. 4:19 (ΤΗΝ ΚΟΙΛΙΑΝ ΜΟΥ), as the captions show (iv. 18 ends the preceding page)"),
    dict(vol=3, red=118, cap="Jer. v. 10-vi. 4", first="Jer 5:10", mid=True, full=691, read="ΟΤΙ ΤΟΥ ΚΥ ΕΙΣΙΝ ΟΤΙ ΑΘΕΤΩΝ ΗΘΕΤΗΣΕΝ ΕΙΣ ΕΜΕ ΟΙΚΟΣ ΙΣΡΑΗΛ ΚΑΙ ΟΙΚΟΣ ΙΟΥΔΑ"),
    dict(vol=3, red=119, cap="Jer. vi. 4-27", first="Jer 6:4", mid=True, full=692, read="ΣΚΙΑΙ ΤΗΣ ΕΣΠΕΡΑΣ ΑΝΑΣΤΗΤΕ ΚΑΙ ΑΝΑΒΩΜΕΝ ΕΝ ΤΗ ΝΥΚΤΙ"),
    dict(vol=3, red=120, cap="Jer. vi. 28-vii. 23", first="Jer 6:28", mid=False, full=693, read="ΠΑΝΤΕΣ ΑΝΗΚΟΟΙ ΠΟΡΕΥΟΜΕΝΟΙ ΣΚΟΛΙΩΣ ΧΑΛΚΟΣ ΚΑΙ ΣΙΔΗΡΟΣ ΠΑΝΤΕΣ ΔΙΕΦΘΑΡΜΕΝΟΙ ΕΙΣΙΝ"),
    dict(vol=3, red=121, cap="Jer. vii. 23-viii. 8", first="Jer 7:23", mid=True, full=694, read="ΚΑΙ ΕΣΕΣΘΕ ΜΟΙ ΕΙΣ ΛΑΟΝ ΚΑΙ ΠΟΡΕΥΕΣΘΕ ΕΝ ΠΑΣΑΙΣ ΤΑΙΣ ΟΔΟΙΣ ΜΟΥ ΑΙΣ ΑΝ ΕΝΤΕΙΛΩΜΑΙ ΥΜΙΝ"),
    dict(vol=3, red=122, cap="Jer. viii. 8-ix. 11", first="Jer 8:8", mid=True, full=695, read="ΕΙΣ ΜΑΤΗΝ ΕΓΕΝΗΘΗ ΣΧΟΙΝΟΣ ΨΕΥΔΗΣ ΓΡΑΜΜΑΤΕΥΣΙΝ ΗΣΧΥΝΘΗΣΑΝ ΣΟΦΟΙ ΚΑΙ ΕΠΤΟΗΘΗΣΑΝ"),
    dict(vol=3, red=123, cap="Jer. ix. 11-x. 10", first="Jer 9:11", mid=True, full=696, read="ΕΙΣ ΑΦΑΝΙΣΜΟΝ ΘΗΣΟΜΑΙ ΠΑΡΑ ΤΟ ΜΗ ΚΑΤΟΙΚΕΙΣΘΑΙ ΤΙΣ Ο ΑΝΘΡΩΠΟΣ Ο ΣΥΝΕΤΟΣ"),
    dict(vol=3, red=124, cap="Jer. x. 10-xi. 11", first="Jer 10:11", mid=False, full=697, read="ΕΝ ΑΥΤΟΙΣ ΟΥΤΩΣ ΕΡΕΙΤΕ ΑΥΤΟΙΣ ΘΕΟΙ ΟΙ ΤΟΝ ΟΥΡΑΝΟΝ ΚΑΙ ΤΗΝ ΓΗΝ ΟΥΚ ΕΠΟΙΗΣΑΝ ΑΠΟΛΕΣΘΩΣΑΝ",
         note="the first line (ΕΝ ΑΥΤΟΙΣ) is the end of 10:10, a verse that Codex Alexandrinus has and Swete's text (Codex Vaticanus) lacks, as the caption (x. 10) shows; Swete's text resumes with 10:11 on the second line"),
    dict(vol=3, red=125, cap="Jer. xi. 11-xii. 8", first="Jer 11:11", mid=True, full=698, read="ΤΑΔΕ ΛΕΓΕΙ ΚΣ ΙΔΟΥ ΕΓΩ ΕΠΑΓΩ ΕΠΙ ΤΟΝ ΛΑΟΝ ΤΟΥΤΟΝ ΚΑΚΑ ΕΞ ΩΝ ΟΥ ΔΥΝΗΣΟΝΤΑΙ ΕΞΕΛΘΕΙΝ"),
    dict(vol=3, red=126, cap="Jer. xii. 8-xiii. 13", first="Jer 12:8", mid=True, full=699, read="ΔΙΑ ΤΟΥΤΟ ΕΜΙΣΗΣΑ ΑΥΤΗΝ ΜΗ ΣΠΗΛΑΙΟΝ ΥΑΙΝΗΣ Η ΚΛΗΡΟΝΟΜΙΑ ΜΟΥ ΕΜΟΙ"),
    dict(vol=3, red=127, cap="Jer. xiii. 13-xiv. 9", first="Jer 13:13", mid=True, full=700, read="ΤΟΥΣ ΚΑΘΗΜΕΝΟΥΣ ΥΙΟΥΣ ΔΑΥΕΙΔ ΕΠΙ ΘΡΟΝΟΥΣ ΑΥΤΩΝ ΚΑΙ ΤΟΥΣ ΙΕΡΕΙΣ ΚΑΙ ΤΟΥΣ ΠΡΟΦΗΤΑΣ"),
    dict(vol=3, red=128, cap="Jer. xiv. 9-xv. 3", first="Jer 14:9", mid=True, full=701, read="ΜΗ ΕΠΙΛΑΘΗ ΗΜΩΝ ΟΥΤΩΣ ΛΕΓΕΙ ΚΣ ΤΩ ΛΑΩ ΤΟΥΤΩ ΗΓΑΠΗΣΑΝ ΚΙΝΕΙΝ ΠΟΔΑΣ ΑΥΤΩΝ"),
    dict(vol=3, red=129, cap="Jer. xv. 3-xvi. 5", first="Jer 15:3", mid=True, full=702, read="ΒΡΩΣΙΝ ΚΑΙ ΕΙΣ ΔΙΑΦΘΟΡΑΝ ΚΑΙ ΠΑΡΑΔΩΣΩ ΑΥΤΟΥΣ ΕΙΣ ΑΝΑΓΚΑΣ ΠΑΣΑΙΣ ΤΑΙΣ ΒΑΣΙΛΕΙΑΙΣ ΤΗΣ ΓΗΣ"),
    dict(vol=3, red=130, cap="Jer. xvi. 5-xvii. 8", first="Jer 16:5", mid=True, full=703, read="ΟΤΙ ΑΦΕΣΤΑΚΑ ΤΗΝ ΕΙΡΗΝΗΝ ΜΟΥ ΑΠΟ ΤΟΥ ΛΑΟΥ ΤΟΥΤΟΥ"),
    dict(vol=3, red=131, cap="Jer. xvii. 8-27", first="Jer 17:8", mid=True, full=704, read="ΚΑΙ ΕΣΤΑΙ ΕΝ ΑΥΤΩ ΣΤΕΛΕΧΗ ΑΛΣΩΔΗ ΕΝ ΕΝΙΑΥΤΩ ΑΒΡΟΧΙΑΣ ΟΥ ΦΟΒΗΘΗΣΕΤΑΙ"),
    dict(vol=3, red=132, cap="Jer. xviii. 1-22", first="Jer 18:1", mid=False, full=705, read="Ο ΛΟΓΟΣ Ο ΓΕΝΟΜΕΝΟΣ ΠΑΡΑ ΚΥ ΠΡΟΣ ΙΕΡΕΜΙΑΝ ΛΕΓΩΝ ΑΝΑΣΤΗΘΙ ΚΑΙ ΚΑΤΑΒΗΘΙ ΕΙΣ ΟΙΚΟΝ ΤΟΥ ΚΕΡΑΜΕΩΣ"),
    dict(vol=3, red=133, cap="Jer. xviii. 22-xx. 1", first="Jer 18:22", mid=True, full=706, read="ΟΤΙ ΕΝΕΧΕΙΡΗΣΑΝ ΛΟΓΟΝ ΕΙΣ ΣΥΛΛΗΜΨΙΝ ΜΟΥ ΚΑΙ ΠΑΓΙΔΑΣ ΕΚΡΥΨΑΝ ΕΠ ΕΜΕ ΚΑΙ ΣΥ ΚΕ ΕΓΝΩΣ"),
    dict(vol=3, red=134, cap="Jer. xx. 1-xxi. 3", first="Jer 20:1", mid=True, full=707, read="ΠΡΟΦΗΤΕΥΟΝΤΟΣ ΤΟΥΣ ΛΟΓΟΥΣ ΤΟΥΤΟΥΣ ΚΑΙ ΕΠΑΤΑΞΕΝ ΑΥΤΟΝ ΚΑΙ ΕΝΕΒΑΛΕΝ ΑΥΤΟΝ ΕΙΣ ΤΟΝ ΚΑΤΑΡΡΑΚΤΗΝ"),
    dict(vol=3, red=135, cap="Jer. xxi. 3-xxii. 8", first="Jer 21:3", mid=True, full=708, read="ΟΥΤΩΣ ΕΡΕΙΤΕ ΠΡΟΣ ΣΕΔΕΚΙΑΝ ΒΑΣΙΛΕΑ ΙΟΥΔΑ ΤΑΔΕ ΛΕΓΕΙ ΚΣ ΙΔΟΥ ΕΓΩ ΜΕΤΑΣΤΡΕΦΩ ΤΑ ΟΠΛΑ ΤΑ ΠΟΛΕΜΙΚΑ"),
    dict(vol=3, red=136, cap="Jer. xxii. 8-xxiii. 2", first="Jer 22:8", mid=True, full=709, read="ΔΙΑ ΤΙ ΕΠΟΙΗΣΕΝ ΚΣ ΟΥΤΩΣ ΤΗ ΠΟΛΕΙ ΤΗ ΜΕΓΑΛΗ ΤΑΥΤΗ ΚΑΙ ΕΡΟΥΣΙΝ ΑΝΘ ΩΝ ΚΑΤΕΛΙΠΟΝ ΤΗΝ ΔΙΑΘΗΚΗΝ"),
    dict(vol=3, red=137, cap="Jer. xxiii. 3-26", first="Jer 23:3", mid=False, full=710, read="ΚΑΙ ΕΓΩ ΕΙΣΔΕΞΟΜΑΙ ΤΟΥΣ ΚΑΤΑΛΟΙΠΟΥΣ ΤΟΥ ΛΑΟΥ ΜΟΥ ΑΠΟ ΠΑΣΗΣ ΤΗΣ ΓΗΣ ΟΥ ΕΞΩΣΑ ΑΥΤΟΥΣ ΕΚΕΙ"),
    dict(vol=3, red=138, cap="Jer. xxiii. 26-xxiv. 6", first="Jer 23:26", mid=True, full=711, read="ΤΩΝ ΠΡΟΦΗΤΕΥΟΝΤΩΝ ΨΕΥΔΗ ΚΑΙ ΕΝ ΤΩ ΠΡΟΦΗΤΕΥΕΙΝ ΑΥΤΟΥΣ ΤΑ ΘΕΛΗΜΑΤΑ ΤΗΣ ΚΑΡΔΙΑΣ ΑΥΤΩΝ"),
    dict(vol=3, red=139, cap="Jer. xxiv. 6-xxv. 16", first="Jer 24:6", mid=True, full=712, read="ΕΙΣ ΤΗΝ ΓΗΝ ΤΑΥΤΗΝ ΕΙΣ ΑΓΑΘΑ ΚΑΙ ΑΝΟΙΚΟΔΟΜΗΣΩ ΑΥΤΟΥΣ ΚΑΙ ΟΥ ΜΗ ΚΑΘΕΛΩ ΚΑΙ ΚΑΤΑΦΥΤΕΥΣΩ ΑΥΤΟΥΣ"),
    dict(vol=3, red=140, cap="Jer. xxv. 17-xxvi. 21", first="Jer 25:17", mid=False, full=713, read="ΚΑΙ ΠΤΟΗΣΩ ΑΥΤΟΥΣ ΕΝΑΝΤΙΟΝ ΤΩΝ ΕΧΘΡΩΝ ΑΥΤΩΝ ΤΩΝ ΖΗΤΟΥΝΤΩΝ ΤΗΝ ΨΥΧΗΝ ΑΥΤΩΝ"),
    dict(vol=3, red=141, cap="Jer. xxvi. 21-xxvii. 15", first="Jer 26:21", mid=True, full=714, read="ΔΙΟΤΙ ΚΑΙ ΑΥΤΟΙ ΑΠΕΣΤΡΑΦΗΣΑΝ ΚΑΙ ΕΦΥΓΟΝ ΟΜΟΘΥΜΑΔΟΝ ΟΥΚ ΕΣΤΗΣΑΝ ΟΤΙ ΗΜΕΡΑ ΑΠΩΛΕΙΑΣ"),
    dict(vol=3, red=142, cap="Jer. xxvii. 15-36", first="Jer 27:15", mid=True, full=715, read="ΚΑΙ ΚΑΤΕΣΚΑΦΗ ΤΟ ΤΕΙΧΟΣ ΑΥΤΗΣ ΟΤΙ ΕΚΔΙΚΗΣΙΣ ΠΑΡΑ ΘΥ ΕΣΤΙΝ ΕΚΔΙΚΕΙΤΕ ΕΠ ΑΥΤΗΝ ΚΑΘΩΣ ΕΠΟΙΗΣΕΝ"),
    dict(vol=3, red=143, cap="Jer. xxvii. 36-xxviii. 10", first="Jer 27:36", mid=True, full=716, read="ΚΑΙ ΠΑΡΑΛΥΘΗΣΟΝΤΑΙ ΜΑΧΑΙΡΑ ΕΠΙ ΤΟΥΣ ΙΠΠΟΥΣ ΑΥΤΩΝ ΚΑΙ ΕΠΙ ΤΑ ΑΡΜΑΤΑ ΑΥΤΩΝ"),
    dict(vol=3, red=144, cap="Jer. xxviii. 11-31", first="Jer 28:11", mid=False, full=717, read="ΠΑΡΑΣΚΕΥΑΣΑΤΕ ΤΑ ΤΟΞΕΥΜΑΤΑ ΠΛΗΡΟΥΤΕ ΤΑΣ ΦΑΡΕΤΡΑΣ ΗΓΕΙΡΕ ΚΣ ΤΟ ΠΝΑ ΒΑΣΙΛΕΩΣ ΜΗΔΩΝ"),
    dict(vol=3, red=145, cap="Jer. xxviii. 31-59", first="Jer 28:31", mid=True, full=718, read="ΑΝΑΓΓΕΛΛΟΝΤΟΣ ΤΟΥ ΑΝΑΓΓΕΙΛΑΙ ΤΩ ΒΑΣΙΛΕΙ ΒΑΒΥΛΩΝΟΣ ΟΤΙ ΕΑΛΩΚΕΝ Η ΠΟΛΙΣ ΑΥΤΟΥ"),
    dict(vol=3, red=146, cap="Jer. xxviii. 59-xxix. 16", first="Jer 28:59", mid=True, full=719, read="ΕΙΣ ΒΑΒΥΛΩΝΑ ΕΝ ΤΩ ΤΕΤΑΡΤΩ ΕΤΕΙ ΤΗΣ ΒΑΣΙΛΕΙΑΣ ΑΥΤΟΥ ΚΑΙ ΣΑΡΑΙΑΣ ΑΡΧΩΝ ΔΩΡΩΝ"),
    dict(vol=3, red=147, cap="Jer. xxix. 16-xxx. 10", first="Jer 29:16", mid=True, full=720, read="ΤΟΝ ΕΝ ΑΝΘΡΩΠΟΙΣ Η ΠΑΙΓΝΙΑ ΣΟΥ ΕΝΕΧΕΙΡΗΣΕΝ ΣΟΙ ΙΤΑΜΙΑ ΚΑΡΔΙΑΣ ΣΟΥ ΚΑΤΕΛΥΣΕΝ ΤΡΥΜΑΛΙΑΣ ΠΕΤΡΩΝ"),
    dict(vol=3, red=148, cap="Jer. xxx. 11-xxxi. 19", first="Jer 30:11", mid=False, full=721, read="ΚΑΙ ΕΣΤΑΙ Η ΑΥΛΗ ΔΙΑΤΡΙΒΗ ΣΕΙΡΗΝΩΝ ΚΑΙ ΑΒΑΤΟΣ ΕΩΣ ΑΙΩΝΟΣ ΟΥ ΜΗ ΚΑΘΙΣΗ ΕΚΕΙ ΑΝΘΡΩΠΟΣ"),
    dict(vol=3, red=149, cap="Jer. xxxi. 19-xxxii. 4", first="Jer 31:19", mid=True, full=722, read="ΚΑΙ ΕΙΠΟΝ ΤΙ ΕΓΕΝΕΤΟ ΚΑΤΗΣΧΥΝΘΗ ΜΩΑΒ ΟΤΙ ΣΥΝΕΤΡΙΒΗ ΟΛΟΛΥΞΟΝ ΚΑΙ ΚΕΚΡΑΞΟΝ"),
    dict(vol=3, red=150, cap="Jer. xxxii. 5-xxxiii. 3", first="Jer 32:5", mid=False, full=723, read="ΚΑΙ ΤΟΝ ΦΑΡΑΩ ΒΑΣΙΛΕΑ ΑΙΓΥΠΤΟΥ ΚΑΙ ΤΟΥΣ ΠΑΙΔΑΣ ΑΥΤΟΥ ΚΑΙ ΤΟΥΣ ΜΕΓΙΣΤΑΝΑΣ ΑΥΤΟΥ ΚΑΙ ΠΑΝΤΑ ΤΟΝ ΛΑΟΝ ΑΥΤΟΥ"),
    dict(vol=3, red=151, cap="Jer. xxxiii. 3-20", first="Jer 33:3", mid=True, full=724, read="ΤΟΥ ΠΟΙΗΣΑΙ ΑΥΤΟΙΣ ΕΝΕΚΕΝ ΤΩΝ ΠΟΝΗΡΩΝ ΕΠΙΤΗΔΕΥΜΑΤΩΝ ΑΥΤΩΝ ΚΑΙ ΕΡΕΙΣ ΠΡΟΣ ΑΥΤΟΥΣ"),
    dict(vol=3, red=152, cap="Jer. xxxiii. 20-xxxiv. 16", first="Jer 33:20", mid=True, full=725, read="ΣΑΜΑΙΟΥ ΕΚ ΚΑΡΙΑΘΙΑΡΕΙΜ ΚΑΙ ΕΠΡΟΦΗΤΕΥΣΕΝ ΠΕΡΙ ΤΗΣ ΓΗΣ ΤΑΥΤΗΣ ΚΑΤΑ ΠΑΝΤΑΣ ΤΟΥΣ ΛΟΓΟΥΣ ΙΕΡΕΜΙΟΥ"),
    dict(vol=3, red=153, cap="Jer. xxxiv. 17-xxxvi. 7", first="Jer 34:17", mid=False, full=726, read="ΩΝ ΟΥΚ ΕΛΑΒΕΝ ΒΑΣΙΛΕΥΣ ΒΑΒΥΛΩΝΟΣ ΟΤΕ ΑΠΩΚΙΣΕΝ ΤΟΝ ΙΕΧΟΝΙΑΝ ΕΞ ΙΕΡΟΥΣΑΛΗΜ"),
    dict(vol=3, red=154, cap="Jer. xxxvi. 7-xxxvii. 6", first="Jer 36:7", mid=True, full=727, read="ΚΑΙ ΠΡΟΣΕΥΞΑΣΘΕ ΠΕΡΙ ΑΥΤΩΝ ΠΡΟΣ ΚΝ ΟΤΙ ΕΝ ΕΙΡΗΝΗ ΑΥΤΩΝ ΕΣΤΑΙ ΕΙΡΗΝΗ ΥΜΩΝ"),
    dict(vol=3, red=155, cap="Jer. xxxvii. 6-xxxviii. 9", first="Jer 37:6", mid=True, full=728, read="ΕΓΕΝΗΘΗ ΟΤΙ ΜΕΓΑΛΗ Η ΗΜΕΡΑ ΕΚΕΙΝΗ ΚΑΙ ΟΥΚ ΕΣΤΙΝ ΤΟΙΑΥΤΗ ΚΑΙ ΧΡΟΝΟΣ ΣΤΕΝΟΣ ΕΣΤΙΝ ΤΩ ΙΑΚΩΒ"),
    dict(vol=3, red=156, cap="Jer. xxxviii. 9-30", first="Jer 38:9", mid=True, full=729, read="ΑΥΤΟΥΣ ΑΥΛΙΖΩΝ ΕΠΙ ΔΙΩΡΥΓΑΣ ΥΔΑΤΩΝ ΕΝ ΟΔΩ ΟΡΘΗ ΚΑΙ ΟΥ ΜΗ ΠΛΑΝΗΘΩΣΙΝ ΕΝ ΑΥΤΗ"),
    dict(vol=3, red=157, cap="Jer. xxxviii. 30-xxxix. 8", first="Jer 38:30", mid=True, full=730, read="ΟΙ ΟΔΟΝΤΕΣ ΑΥΤΟΥ ΙΔΟΥ ΗΜΕΡΑΙ ΕΡΧΟΝΤΑΙ ΦΗΣΙΝ ΚΣ ΚΑΙ ΔΙΑΘΗΣΟΜΑΙ ΤΩ ΟΙΚΩ ΙΣΡΑΗΛ"),
    dict(vol=3, red=158, cap="Jer. xxxix. 8-29", first="Jer 39:8", mid=True, full=731, read="ΚΑΙ ΕΓΝΩΝ ΟΤΙ ΛΟΓΟΣ ΚΥ ΕΣΤΙΝ ΚΑΙ ΕΚΤΗΣΑΜΗΝ ΤΟΝ ΑΓΡΟΝ ΑΝΑΜΕΗΛ ΥΙΟΥ ΑΔΕΛΦΟΥ ΠΑΤΡΟΣ ΜΟΥ"),
    dict(vol=3, red=159, cap="Jer. xxxix. 29-xl. 5", first="Jer 39:29", mid=True, full=732, read="ΠΑΡΑΠΙΚΡΑΝΑΙ ΜΕ ΟΤΙ ΗΣΑΝ ΟΙ ΥΙΟΙ ΙΣΡΑΗΛ ΚΑΙ ΟΙ ΥΙΟΙ ΙΟΥΔΑ ΜΟΝΟΙ ΠΟΙΟΥΝΤΕΣ ΤΟ ΠΟΝΗΡΟΝ"),
    dict(vol=3, red=160, cap="Jer. xl. 5-xli. 9", first="Jer 40:5", mid=True, full=733, read="ΚΑΙ ΑΠΕΣΤΡΕΨΑ ΤΟ ΠΡΟΣΩΠΟΝ ΜΟΥ ΑΠ ΑΥΤΩΝ ΠΕΡΙ ΠΑΣΩΝ ΤΩΝ ΠΟΝΗΡΙΩΝ ΑΥΤΩΝ"),
    dict(vol=3, red=161, cap="Jer. xli. 9-xlii. 7", first="Jer 41:9", mid=True, full=734, read="ΕΚΑΣΤΟΝ ΤΟΝ ΠΑΙΔΑ ΑΥΤΟΥ ΚΑΙ ΕΚΑΣΤΟΝ ΤΗΝ ΠΑΙΔΙΣΚΗΝ ΑΥΤΟΥ ΤΟΝ ΕΒΡΑΙΟΝ ΚΑΙ ΤΗΝ ΕΒΡΑΙΑΝ ΕΛΕΥΘΕΡΟΥΣ"),
    dict(vol=3, red=162, cap="Jer. xlii. 7-xliii. 8", first="Jer 42:7", mid=True, full=735, read="ΟΥΚ ΕΣΤΑΙ ΥΜΙΝ ΟΤΙ ΕΝ ΣΚΗΝΑΙΣ ΚΑΤΟΙΚΗΣΕΤΑΙ ΠΑΣΑΣ ΤΑΣ ΗΜΕΡΑΣ ΥΜΩΝ ΟΠΩΣ ΑΝ ΖΗΣΗΤΕ"),
    dict(vol=3, red=163, cap="Jer. xliii. 8-27", first="Jer 43:8", mid=True, full=736, read="ΙΕΡΕΜΙΑΣ ΤΟΥ ΑΝΑΓΝΩΝΑΙ ΕΝ ΤΩ ΒΙΒΛΙΩ ΤΟΥΣ ΛΟΓΟΥΣ ΚΥ ΚΑΙ ΕΓΕΝΗΘΗ ΕΝ ΤΩ ΕΤΕΙ ΤΩ ΠΕΜΠΤΩ"),
    dict(vol=3, red=164, cap="Jer. xliii. 28-xliv. 15", first="Jer 43:28", mid=False, full=737, read="ΠΑΛΙΝ ΛΑΒΕ ΣΕΑΥΤΩ ΧΑΡΤΙΟΝ ΕΤΕΡΟΝ ΚΑΙ ΓΡΑΨΟΝ ΠΑΝΤΑΣ ΤΟΥΣ ΛΟΓΟΥΣ ΤΟΥΣ ΟΝΤΑΣ ΕΠΙ ΤΟΥ ΧΑΡΤΙΟΥ"),
    dict(vol=3, red=165, cap="Jer. xliv. 15-xlv. 14", first="Jer 44:15", mid=True, full=738, read="ΕΙΣ ΤΗΝ ΟΙΚΙΑΝ ΙΩΝΑΘΑΝ ΤΟΥ ΓΡΑΜΜΑΤΕΩΣ ΟΤΙ ΤΑΥΤΗΝ ΕΠΟΙΗΣΑΝ ΕΙΣ ΟΙΚΙΑΝ ΦΥΛΑΚΗΣ"),
    dict(vol=3, red=166, cap="Jer. xlv. 14-xlvi. 14", first="Jer 45:14", mid=True, full=739, read="ΚΑΙ ΕΙΠΕΝ ΑΥΤΩ Ο ΒΑΣΙΛΕΥΣ ΕΡΩΤΗΣΩ ΣΕ ΛΟΓΟΝ ΚΑΙ ΜΗ ΚΡΥΨΗΣ ΑΠ ΕΜΟΥ ΡΗΜΑ"),
    dict(vol=3, red=167, cap="Jer. xlvi. 15-xlvii. 14", first="Jer 46:15", mid=False, full=740, read="ΚΑΙ ΠΡΟΣ ΙΕΡΕΜΙΑΝ ΕΓΕΝΕΤΟ ΛΟΓΟΣ ΚΥ ΕΝ ΤΗ ΑΥΛΗ ΤΗΣ ΦΥΛΑΚΗΣ ΛΕΓΩΝ ΠΟΡΕΥΟΥ ΚΑΙ ΕΙΠΟΝ ΠΡΟΣ ΑΒΔΕΜΕΛΕΧ"),
    dict(vol=3, red=168, cap="Jer. xlvii. 14-xlviii. 18", first="Jer 47:14", mid=True, full=741, read="ΚΑΙ ΟΥΚ ΕΠΙΣΤΕΥΣΕΝ ΑΥΤΟΙΣ ΓΟΔΟΛΙΑΣ ΚΑΙ ΙΩΑΝΑΝ ΕΙΠΕΝ ΤΩ ΓΟΔΟΛΙΑ ΚΡΥΦΗ"),
    dict(vol=3, red=169, cap="Jer. xlviii. 18-xlix. 21", first="Jer 48:18", mid=True, full=742, read="ΑΠ ΑΥΤΩΝ ΟΤΙ ΕΠΑΤΑΞΕΝ ΙΣΜΑΗΛ ΤΟΝ ΓΟΔΟΛΙΑΝ ΟΝ ΚΑΤΕΣΤΗΣΕΝ"),
    dict(vol=3, red=170, cap="Jer. xlix. 22-li. 6", first="Jer 49:22", mid=False, full=743, read="ΚΑΙ ΝΥΝ ΕΝ ΡΟΜΦΑΙΑ ΚΑΙ ΕΝ ΛΙΜΩ ΕΚΛΕΙΨΕΤΕ ΕΝ ΤΩ ΤΟΠΩ ΟΥ ΥΜΕΙΣ ΒΟΥΛΕΣΘΕ ΕΙΣΕΛΘΕΙΝ"),
    dict(vol=3, red=171, cap="Jer. li. 6-22", first="Jer 51:6", mid=True, full=744, read="ΩΣ Η ΗΜΕΡΑ ΑΥΤΗ ΚΑΙ ΝΥΝ ΟΥΤΩΣ ΕΙΠΕΝ ΚΣ ΙΝΑ ΤΙ ΥΜΕΙΣ ΠΟΙΕΙΤΕ ΚΑΚΑ ΜΕΓΑΛΑ"),
    dict(vol=3, red=172, cap="Jer. li. 23-lii. 7", first="Jer 51:23", mid=False, full=745, read="ΕΘΥΜΙΑΤΕ ΚΑΙ ΩΝ ΗΜΑΡΤΕΤΕ ΤΩ ΚΩ ΚΑΙ ΟΥΚ ΗΚΟΥΣΑΤΕ ΤΗΣ ΦΩΝΗΣ ΚΥ", nocheck=True,
         note="the page begins at the start of Jer. 51:23 (ΑΠΟ ΠΡΟΣΩΠΟΥ ΩΝ ΕΘΥΜΙΑΤΕ), as the captions show (li. 22 ends the preceding page)"),
    dict(vol=3, red=173, cap="Jer. lii. 7-31", first="Jer 52:7", mid=True, full=746, read="ΠΟΛΕΩΣ ΚΥΚΛΩ ΚΑΙ ΩΧΟΝΤΟ ΟΔΟΝ ΤΗΝ ΕΙΣ ΑΡΑΒΑ"),
    dict(vol=3, red=174, cap="Jer. lii. 31-34, Bar. i. 1-10", first="Jer 52:31", mid=True, full=747, read="ΜΑΡΩΔΑΧ ΒΑΣΙΛΕΥΣ ΒΑΒΥΛΩΝΟΣ ΕΝ ΤΩ ΕΝΙΑΥΤΩ"),
    dict(vol=3, red=175, cap="Bar. i. 10-ii. 9", first="Bar 1:10", mid=True, full=748, read="ΕΠΙ ΤΟ ΘΥΣΙΑΣΤΗΡΙΟΝ ΚΥ ΘΥ ΗΜΩΝ ΚΑΙ ΠΡΟΣΕΥΞΑΣΘΕ ΠΕΡΙ ΤΗΣ ΖΩΗΣ ΝΑΒΟΥΧΟΔΟΝΟΣΟΡ"),
    dict(vol=3, red=176, cap="Bar. ii. 10-30", first="Bar 2:10", mid=False, full=749, read="ΚΑΙ ΟΥΚ ΗΚΟΥΣΑΜΕΝ ΤΗΣ ΦΩΝΗΣ ΑΥΤΟΥ ΠΟΡΕΥΕΣΘΑΙ ΤΟΙΣ ΠΡΟΣΤΑΓΜΑΣΙΝ ΚΥ ΟΙΣ ΕΔΩΚΕΝ ΚΑΤΑ ΠΡΟΣΩΠΟΝ ΗΜΩΝ"),
    dict(vol=3, red=177, cap="Bar. ii. 30-iii. 23", first="Bar 2:30", mid=True, full=750, read="ΣΩΣΙΝ ΜΟΥ ΟΤΙ ΛΑΟΣ ΣΚΛΗΡΟΤΡΑΧΗΛΟΣ ΕΣΤΙΝ ΚΑΙ ΕΠΙΣΤΡΕΨΟΥΣΙΝ"),
    dict(vol=3, red=178, cap="Bar. iii. 23-iv. 15", first="Bar 3:23", mid=True, full=751, read="ΚΑΙ ΟΙ ΜΥΘΟΛΟΓΟΙ ΚΑΙ ΟΙ ΕΚΖΗΤΗΤΑΙ ΤΗΣ ΣΥΝΕΣΕΩΣ ΟΔΟΝ ΤΗΣ ΣΟΦΙΑΣ"),
    dict(vol=3, red=179, cap="Bar. iv. 16-v. 6", first="Bar 4:16", mid=False, full=752, read="ΚΑΙ ΗΓΑΓΟΝ ΤΟΥΣ ΑΓΑΠΗΤΟΥΣ ΤΗΣ ΧΗΡΑΣ ΚΑΙ ΑΠΟ ΤΩΝ ΘΥΓΑΤΕΡΩΝ"),
    dict(vol=3, red=180, cap="Bar. v. 7-9, Lam. i. 1-6", first="Bar 5:7", mid=False, full=753, read="ΣΥΝΕΤΑΞΕΝ ΓΑΡ Ο ΘΣ ΤΑΠΕΙΝΟΥΣΘΑΙ ΠΑΝ ΟΡΟΣ ΥΨΗΛΟΝ ΚΑΙ ΘΙΝΑΣ"),
    dict(vol=3, red=181, cap="Lam. i. 6-19", first="Lam 1:6", mid=True, full=754, read="ΩΣ ΚΡΙΟΙ ΟΥΧ ΕΥΡΙΣΚΟΝΤΕΣ ΝΟΜΗΝ ΚΑΙ ΕΠΟΡΕΥΟΝΤΟ ΕΝ ΟΥΚ ΙΣΧΥΙ ΚΑΤΑ ΠΡΟΣΩΠΟΝ ΔΙΩΚΟΝΤΟΣ"),
    dict(vol=3, red=182, cap="Lam. i. 20-ii. 11", first="Lam 1:20", mid=False, full=755, read="ΙΔΕ ΚΕ ΟΤΙ ΘΛΙΒΟΜΑΙ Η ΚΟΙΛΙΑ ΜΟΥ ΕΤΑΡΑΧΘΗ ΚΑΙ Η ΚΑΡΔΙΑ ΜΟΥ", nocheck=True,
         note="the page begins at the start of Lam. 1:20, under the letter name ΡΗΧΣ that Swete prints at the head of the verse"),
    dict(vol=3, red=183, cap="Lam. ii. 11-iii. 5", first="Lam 2:11", mid=True, full=756, read="ΜΟΙ ΜΟΥ ΕΤΑΡΑΧΘΗ Η ΚΑΡΔΙΑ ΜΟΥ ΕΞΕΧΥΘΗ ΕΙΣ ΓΗΝ Η ΔΟΞΑ ΜΟΥ"),
    dict(vol=3, red=184, cap="Lam. iii. 5-51", first="Lam 3:5", mid=True, full=757, read="ΚΑΙ ΕΜΟΧΘΗΣΕΝ ΕΝ ΣΚΟΤΙΝΟΙΣ ΕΚΑΘΙΣΕΝ ΜΕ ΩΣ ΝΕΚΡΟΥΣ ΑΙΩΝΟΣ"),
    dict(vol=3, red=185, cap="Lam. iii. 51-iv. 13", first="Lam 3:51", mid=True, full=758, read="ΚΟΣ ΜΟΥ ΕΠΙΦΥΛΛΙΕΙ ΕΠΙ ΤΗΝ ΨΥΧΗΝ ΜΟΥ ΠΑΡΑ ΠΑΣΑΣ ΘΥΓΑΤΕΡΑΣ"),
    dict(vol=3, red=186, cap="Lam. iv. 14-v. 19", first="Lam 4:14", mid=False, full=759, read="ΕΣΑΛΕΥΘΗΣΑΝ ΕΓΡΗΓΟΡΟΙ ΑΥΤΗΣ ΕΝ ΤΑΙΣ ΕΞΟΔΟΙΣ ΑΥΤΗΣ ΕΜΟΛΥΝΘΗΣΑΝ ΕΝ ΑΙΜΑΤΙ"),
    dict(vol=3, red=187, cap="Lam. v. 19-22, Ep. of Jer. (= Bar. vi.) 1-12", first="Lam 5:19", mid=True, full=760, read="Ο ΘΡΟΝΟΣ ΣΟΥ ΕΙΣ ΓΕΝΕΑΝ ΚΑΙ ΓΕΝΕΑΝ ΙΝΑ ΤΙ ΕΙΣ ΝΙΚΟΣ ΕΠΙΛΗΣΗ ΗΜΩΝ"),
    dict(vol=3, red=188, cap="Ep. of Jer. (= Bar. vi.) 12-36", first="Epj 1:12", mid=True, full=761, read="ΕΚ ΤΗΣ ΟΙΚΙΑΣ ΚΟΝΙΟΡΤΟΝ ΟΣ ΕΣΤΙΝ ΠΛΕΙΩΝ ΕΠ ΑΥΤΟΙΣ"),
    dict(vol=3, red=189, cap="Ep. of Jer. (= Bar. vi.) 37-61", first="Epj 1:37", mid=False, full=762, read="ΧΗΡΑΝ ΟΥ ΜΗ ΕΛΕΗΣΩΣΙΝ ΟΥΤΕ ΟΡΦΑΝΟΝ ΕΥ ΠΟΙΗΣΩΣΙΝ"),
    dict(vol=3, red=190, cap="Ep. of Jer. (= Bar. vi.) 62-72", first="Epj 1:62", mid=True, full=763, read="ΜΕΝΑ ΕΣΤΙΝ ΟΘΕΝ ΟΥΤΕ ΝΟΜΙΣΤΕΟΝ ΟΥΤΕ ΚΛΗΤΕΟΝ ΥΠΑΡΧΕΙΝ ΑΥΤΟΥΣ",
         note="the caption gives vi. 62-72 and the preceding caption ends at vi. 61, but this page begins inside verse 62 (ΜΕΝΑ ΕΣΤΙΝ, the last words of Swete's verse 62), so verse 62 is credited to both pages"),
    dict(vol=3, red=191, cap="Ezek. i. 1-23", first="Eze 1:1", mid=False, full=764, read="ΚΑΙ ΕΓΕΝΕΤΟ ΕΝ ΤΩ ΤΡΙΑΚΟΣΤΩ ΕΤΕΙ ΕΝ ΤΩ ΤΕΤΑΡΤΩ ΜΗΝΙ"),
    dict(vol=3, red=192, cap="Ezek. i. 23-iii. 6", first="Eze 1:23", mid=True, full=765, read="ΤΑ ΣΩΜΑΤΑ ΑΥΤΩΝ ΚΑΙ ΗΚΟΥΣΑ ΤΗΝ ΦΩΝΗΝ ΤΩΝ ΠΤΕΡΥΓΩΝ ΑΥΤΩΝ"),
    dict(vol=3, red=193, cap="Ezek. iii. 6-26", first="Eze 3:6", mid=True, full=766, read="ΕΙΣΗΚΟΥΣΑΝ ΣΟΥ Ο ΔΕ ΟΙΚΟΣ ΙΣΡΑΗΛ ΟΥ ΜΗ ΘΕΛΗΣΩΣΙΝ ΕΙΣΑΚΟΥΣΑΙ ΣΟΥ"),
    dict(vol=3, red=194, cap="Ezek. iii. 27-v. 1", first="Eze 3:27", mid=False, full=767, read="ΚΑΙ ΕΝ ΤΩ ΛΑΛΕΙΝ ΜΕ ΠΡΟΣ ΣΕ ΑΝΟΙΞΩ ΤΟ ΣΤΟΜΑ ΣΟΥ ΚΑΙ ΕΡΕΙΣ ΠΡΟΣ ΑΥΤΟΥΣ ΤΑΔΕ ΛΕΓΕΙ ΚΣ"),
    dict(vol=3, red=195, cap="Ezek. v. 1-vi. 3", first="Eze 5:1", mid=True, full=768, read="ΚΑΙ ΕΠΑΞΕΙΣ ΑΥΤΗΝ ΕΠΙ ΤΗΝ ΚΕΦΑΛΗΝ ΣΟΥ ΚΑΙ ΕΠΙ ΤΟΝ ΠΩΓΩΝΑ"),
    dict(vol=3, red=196, cap="Ezek. vi. 3-vii. 7", first="Eze 6:3", mid=True, full=769, read="ΤΑΙΣ ΦΑΡΑΓΞΙΝ ΚΑΙ ΤΑΙΣ ΝΑΠΑΙΣ ΙΔΟΥ ΕΓΩ ΕΠΑΓΩ ΕΦ ΥΜΑΣ ΡΟΜΦΑΙΑΝ"),
    dict(vol=3, red=197, cap="Ezek. vii. 8-viii. 2", first="Eze 7:8", mid=False, full=770, read="ΦΕΙΣΕΤΑΙ Ο ΟΦΘΑΛΜΟΣ ΜΟΥ ΟΥΔΕ ΜΗ ΕΛΕΗΣΩ ΔΙΟΤΙ ΤΑΣ ΟΔΟΥΣ ΣΟΥ ΕΠΙ ΣΕ ΔΩΣΩ", nocheck=True,
         note="the caption gives vii. 8 and the preceding caption ends at vii. 7; Codex Alexandrinus arranges Ezek. 7:3-9 differently from Swete's text (the phrase read on the first line, ΦΕΙΣΕΤΑΙ Ο ΟΦΘΑΛΜΟΣ ΜΟΥ ΟΥΔΕ ΜΗ ΕΛΕΗΣΩ, recurs in these verses), so the page start follows the caption"),
    dict(vol=3, red=198, cap="Ezek. viii. 3-ix. 2", first="Eze 8:3", mid=False, full=771, read="ΚΑΙ ΕΞΕΤΕΙΝΕΝ ΟΜΟΙΩΜΑ ΧΕΙΡΟΣ ΚΑΙ ΑΝΕΛΑΒΕΝ ΜΕ ΤΗΣ ΚΟΡΥΦΗΣ ΜΟΥ"),
    dict(vol=3, red=199, cap="Ezek. ix. 2-x. 9", first="Eze 9:2", mid=True, full=772, read="ΕΝΔΕΔΥΚΩΣ ΠΟΔΗΡΗ ΚΑΙ ΖΩΝΗ ΣΑΠΦΕΙΡΟΥ ΕΠΙ ΤΗΣ ΟΣΦΥΟΣ ΑΥΤΟΥ ΚΑΙ ΕΙΣΗΛΘΟΣΑΝ"),
    dict(vol=3, red=200, cap="Ezek. x. 9-xi. 9", first="Eze 10:9", mid=True, full=773, read="ΚΑΙ Η ΟΨΙΣ ΤΩΝ ΤΡΟΧΩΝ ΩΣ ΟΨΙΣ ΛΙΘΟΥ ΑΝΘΡΑΚΟΣ"),
    dict(vol=3, red=201, cap="Ezek. xi. 9-xii. 6", first="Eze 11:9", mid=True, full=774, read="ΚΡΙΜΑΤΑ ΕΝ ΡΟΜΦΑΙΑ ΠΕΣΕΙΣΘΕ ΕΠΙ ΤΩΝ ΟΡΙΩΝ ΤΟΥ ΙΣΡΑΗΛ"),
    dict(vol=3, red=202, cap="Ezek. xii. 6-28", first="Eze 12:6", mid=True, full=775, read="ΔΙΟΤΙ ΤΕΡΑΣ ΔΕΔΩΚΑ ΣΕ ΤΩ ΟΙΚΩ ΙΣΡΑΗΛ ΚΑΙ ΕΠΟΙΗΣΑ ΟΥΤΩΣ ΚΑΤΑ ΠΑΝΤΑ ΟΣΑ ΕΝΕΤΕΙΛΑΤΟ ΜΟΙ"),
    dict(vol=3, red=203, cap="Ezek. xii. 28-xiii. 20", first="Eze 12:28", mid=True, full=776, read="ΜΗΚΥΝΩΣΙΝ ΟΥΚΕΤΙ ΠΑΝΤΕΣ ΟΙ ΛΟΓΟΙ ΜΟΥ ΟΥΣ ΑΝ ΛΑΛΗΣΩ"),
    dict(vol=3, red=204, cap="Ezek. xiii. 20-xiv. 15", first="Eze 13:20", mid=True, full=777, read="ΚΑΙ ΔΙΑΡΡΗΞΩ ΑΥΤΑ ΑΠΟ ΤΩΝ ΒΡΑΧΙΟΝΩΝ ΥΜΩΝ ΚΑΙ ΕΞΑΠΟΣΤΕΛΩ ΤΑΣ ΨΥΧΑΣ"),
    dict(vol=3, red=205, cap="Ezek. xiv. 15-xvi. 5", first="Eze 14:15", mid=True, full=778, read="ΚΑΙ ΕΣΤΑΙ ΕΙΣ ΑΦΑΝΙΣΜΟΝ ΚΑΙ ΟΥΚ ΕΣΤΑΙ Ο ΔΙΟΔΕΥΩΝ ΑΠΟ ΠΡΟΣΩΠΟΥ ΤΩΝ ΘΗΡΙΩΝ"),
    dict(vol=3, red=206, cap="Ezek. xvi. 6-27", first="Eze 16:6", mid=False, full=779, read="ΚΑΙ ΔΙΗΛΘΟΝ ΕΠΙ ΣΕ ΚΑΙ ΙΔΟΝ ΣΕ ΠΕΦΥΡΜΕΝΗΝ ΕΝ ΤΩ ΑΙΜΑΤΙ ΣΟΥ"),
    dict(vol=3, red=207, cap="Ezek. xvi. 27-46", first="Eze 16:27", mid=True, full=780, read="ΜΙΣΟΥΝΤΩΝ ΣΕ ΘΥΓΑΤΕΡΑΣ ΑΛΛΟΦΥΛΩΝ ΤΑΣ ΕΚΚΛΙΝΟΥΣΑΣ"),
    dict(vol=3, red=208, cap="Ezek. xvi. 46-xvii. 4", first="Eze 16:46", mid=True, full=781, read="ΕΚ ΔΕΞΙΩΝ ΣΟΥ ΣΟΔΟΜΑ ΚΑΙ ΑΙ ΘΥΓΑΤΕΡΕΣ ΑΥΤΗΣ ΚΑΙ ΟΥΔ ΩΣ ΕΝ ΤΑΙΣ ΟΔΟΙΣ"),
    dict(vol=3, red=209, cap="Ezek. xvii. 4-22", first="Eze 17:4", mid=True, full=782, read="ΕΘΕΤΟ ΑΥΤΑ ΚΑΙ ΕΛΑΒΕΝ ΑΠΟ ΤΟΥ ΣΠΕΡΜΑΤΟΣ ΤΗΣ ΓΗΣ ΚΑΙ ΕΔΩΚΕΝ ΑΥΤΟ ΕΙΣ ΠΕΔΙΟΝ ΦΥΤΟΝ"),
    dict(vol=3, red=210, cap="Ezek. xvii. 22-xviii. 17", first="Eze 17:22", mid=True, full=783, read="ΚΑΙ ΚΑΤΑΦΥΤΕΥΣΩ ΕΓΩ ΕΠ ΟΡΟΣ ΥΨΗΛΟΝ ΚΑΙ ΚΡΕΜΑΣΩ ΑΥΤΟ"),
    dict(vol=3, red=211, cap="Ezek. xviii. 17-xix. 4", first="Eze 18:17", mid=True, full=784, read="ΤΟΚΟΝ ΟΥΔΕ ΠΛΕΟΝΑΣΜΟΝ ΟΥΚ ΕΛΑΒΕΝ ΔΙΚΑΙΟΣΥΝΗΝ ΕΠΟΙΗΣΕΝ ΚΑΙ ΕΝ ΤΟΙΣ ΠΡΟΣΤΑΓΜΑΣΙΝ ΜΟΥ ΕΠΟΡΕΥΘΗ"),
    dict(vol=3, red=212, cap="Ezek. xix. 4-xx. 9", first="Eze 19:4", mid=True, full=785, read="ΕΝ ΚΗΜΩ ΕΙΣ ΓΗΝ ΑΙΓΥΠΤΟΥ ΚΑΙ ΕΙΔΕΝ ΟΤΙ ΑΠΩΣΤΑΙ ΑΠ ΑΥΤΗΣ ΚΑΙ ΑΠΩΛΕΤΟ Η ΥΠΟΣΤΑΣΙΣ ΑΥΤΗΣ ΚΑΙ ΕΛΑΒΕΝ ΑΛΛΟΝ"),
    dict(vol=3, red=213, cap="Ezek. xx. 9-27", first="Eze 20:9", mid=True, full=786, read="ΕΚ ΓΗΣ ΑΙΓΥΠΤΟΥ ΚΑΙ ΕΞΗΓΑΓΟΝ ΑΥΤΟΥΣ ΕΚ ΓΗΣ ΑΙΓΥΠΤΟΥ ΚΑΙ ΗΓΑΓΟΝ ΑΥΤΟΥΣ ΕΙΣ ΤΗΝ ΕΡΗΜΟΝ"),
    dict(vol=3, red=214, cap="Ezek. xx. 27-44", first="Eze 20:27", mid=True, full=787, read="ΤΟΥ ΙΣΡΑΗΛ ΥΙΕ ΑΝΘΡΩΠΟΥ ΚΑΙ ΕΡΕΙΣ ΠΡΟΣ ΑΥΤΟΥΣ ΤΑΔΕ ΛΕΓΕΙ ΑΔΩΝΑΙ ΚΣ ΕΩΣ ΤΟΥΤΟΥ ΠΑΡΩΡΓΙΣΑΝ ΜΕ ΟΙ ΠΑΤΕΡΕΣ ΥΜΩΝ"),
    dict(vol=3, red=215, cap="Ezek. xx. 44-xxi. 17", first="Eze 20:44", mid=True, full=788, read="ΤΑΣ ΚΑΚΑΣ ΚΑΙ ΚΑΤΑ ΤΑ ΕΠΙΤΗΔΕΥΜΑΤΑ ΥΜΩΝ ΤΑ ΔΙΕΦΘΑΡΜΕΝΑ"),
    dict(vol=3, red=216, cap="Ezek. xxi. 17-xxii. 5", first="Eze 21:17", mid=True, full=789, read="ΤΟΝ ΘΥΜΟΝ ΜΟΥ ΕΓΩ ΚΣ ΛΕΛΑΛΗΚΑ ΚΑΙ ΕΓΕΝΕΤΟ ΛΟΓΟΣ ΚΥ ΠΡΟΣ ΜΕ ΛΕΓΩΝ"),
    dict(vol=3, red=217, cap="Ezek. xxii. 5-27", first="Eze 22:5", mid=True, full=790, read="ΟΙ ΑΦΗΓΟΥΜΕΝΟΙ ΟΙΚΟΥ ΙΣΡΑΗΛ ΕΚΑΣΤΟΣ ΠΡΟΣ ΤΟΥΣ ΣΥΓΓΕΝΕΙΣ ΑΥΤΟΥ ΣΥΝΑΝΕΦΥΡΟΝΤΟ ΕΝ ΣΟΙ"),
    dict(vol=3, red=218, cap="(caption not legible in the scan; range bounded by the captions of leaves 217 and 219)", first="Eze 22:27", mid=True, full=791, read="ΤΟΥ ΕΚΧΕΑΙ ΑΙΜΑ ΟΠΩΣ ΠΛΕΟΝΕΞΙΑΝ ΠΛΕΟΝΕΚΤΩΣΙΝ ΚΑΙ ΟΙ ΠΡΟΦΗΤΑΙ ΑΥΤΗΣ ΑΛΕΙΦΟΝΤΕΣ"),
    dict(vol=3, red=219, cap="Ezek. xxiii. 17-37", first="Eze 23:17", mid=True, full=792, read="ΚΑΙ ΑΠΕΣΤΗ Η ΨΥΧΗ ΑΥΤΗΣ ΑΠ ΑΥΤΩΝ ΚΑΙ ΑΠΕΚΑΛΥΨΕΝ ΤΗΝ ΠΟΡΝΕΙΑΝ ΑΥΤΗΣ"),
    dict(vol=3, red=220, cap="Ezek. xxiii. 37-xxiv. 8", first="Eze 23:37", mid=True, full=793, read="ΚΑΙ ΤΑ ΤΕΚΝΑ ΑΥΤΩΝ Α ΕΓΕΝΝΗΣΑΝ ΜΟΙ ΔΙΗΓΑΓΟΝ ΑΥΤΟΙΣ ΔΙ ΕΜΠΥΡΩΝ"),
    dict(vol=3, red=221, cap="Ezek. xxiv. 8-xxv. 3", first="Eze 24:8", mid=True, full=794, read="ΕΙΣ ΕΚΔΙΚΗΣΙΝ ΕΚΔΙΚΗΘΗΝΑΙ ΕΔΩΚΑ ΤΟ ΑΙΜΑ ΑΥΤΗΣ ΕΠΙ ΛΕΩΠΕΤΡΙΑΝ"),
    dict(vol=3, red=222, cap="Ezek. xxv. 3-xxvi. 6", first="Eze 25:3", mid=True, full=795, read="ΤΟΙΣ ΥΙΟΙΣ ΑΜΜΩΝ ΑΚΟΥΣΑΤΕ ΛΟΓΟΝ ΚΥ ΤΑΔΕ ΛΕΓΕΙ ΑΔΩΝΑΙ ΚΣ ΑΝΘ ΩΝ ΕΠΕΧΑΡΗΤΕ"),
    dict(vol=3, red=223, cap="Ezek. xxvi. 6-xxvii. 3", first="Eze 26:6", mid=True, full=796, read="ΚΑΙ ΑΙ ΘΥΓΑΤΕΡΕΣ ΑΥΤΗΣ ΑΙ ΕΝ ΤΩ ΠΕΔΙΩ ΜΑΧΑΙΡΑ ΑΝΑΙΡΕΘΗΣΟΝΤΑΙ ΚΑΙ ΓΝΩΣΟΝΤΑΙ ΟΤΙ ΕΓΩ ΕΙΜΙ ΚΣ", nocheck=True,
         note="Ezek. 26:6 is divided between this page and the preceding one, as both captions show (xxvi. 6); this page begins ΑΙ ΘΥΓΑΤΕΡΕΣ ΑΥΤΗΣ"),
    dict(vol=3, red=224, cap="Ezek. xxvii. 3-25", first="Eze 27:3", mid=True, full=797, read="ΤΑΔΕ ΛΕΓΕΙ ΑΔΩΝΑΙ ΚΣ ΤΗ ΣΟΡ ΣΥ ΕΙΠΑΣ ΕΓΩ ΠΕΡΙΕΘΗΚΑ ΕΜΑΥΤΗ ΚΑΛΛΟΣ ΜΟΥ"),
    dict(vol=3, red=225, cap="Ezek. xxvii. 25-xxviii. 8", first="Eze 27:25", mid=True, full=798, read="ΚΑΡΧΗΔΟΝΙΟΙ ΕΜΠΟΡΟΙ ΣΟΥ ΘΑΡΣΟΣ ΕΜΠΟΡΟΙ ΣΟΥ ΕΝ ΤΩ ΠΛΗΘΕΙ ΕΝ ΤΩ ΣΥΜΜΙΚΤΩ ΣΟΥ", nocheck=True,
         note="Codex Alexandrinus' wording here differs from Swete's (Codex Vaticanus) text, so the opening words were identified by eye in Alexandrinus' wording of this verse"),
    dict(vol=3, red=226, cap="Ezek. xxviii. 9-xxix. 1", first="Eze 28:9", mid=False, full=799, read="ΜΗ ΛΕΓΩΝ ΕΡΕΙΣ ΘΣ ΕΙΜΙ ΕΓΩ ΕΝΩΠΙΟΝ ΤΩΝ ΑΝΑΙΡΟΥΝΤΩΝ ΣΕ"),
    dict(vol=3, red=227, cap="Ezek. xxix. 1-19", first="Eze 29:1", mid=True, full=800, read="ΤΟΥ ΜΗΝΟΣ ΕΓΕΝΕΤΟ ΛΟΓΟΣ ΚΥ ΠΡΟΣ ΜΕ ΛΕΓΩΝ ΥΙΕ ΑΝΘΡΩΠΟΥ ΣΤΗΡΙΣΟΝ ΤΟ ΠΡΟΣΩΠΟΝ ΣΟΥ ΕΠΙ ΦΑΡΑΩ"),
    dict(vol=3, red=228, cap="Ezek. xxix. 20-xxx. 21", first="Eze 29:20", mid=False, full=801, read="ΑΝΤΙ ΤΗΣ ΛΕΙΤΟΥΡΓΙΑΣ ΑΥΤΟΥ ΗΣ ΕΔΟΥΛΕΥΣΕΝ ΕΠΙ ΤΥΡΟΝ ΔΕΔΩΚΑ ΑΥΤΩ ΓΗΝ ΑΙΓΥΠΤΟΥ ΤΑΔΕ ΛΕΓΕΙ ΑΔΩΝΑΙ ΚΣ"),
    dict(vol=3, red=229, cap="Ezek. xxx. 21-xxxi. 13", first="Eze 30:21", mid=True, full=802, read="ΔΟΘΗΝΑΙ ΙΣΧΥΝ ΕΠΙΛΑΒΕΣΘΑΙ ΜΑΧΑΙΡΑΣ ΔΙΑ ΤΟΥΤΟ ΤΑΔΕ ΛΕΓΕΙ ΚΣ"),
    dict(vol=3, red=230, cap="Ezek. xxxi. 13-xxxii. 12", first="Eze 31:13", mid=True, full=803, read="ΚΑΙ ΕΠΙ ΠΑΣΑΣ ΤΑΣ ΣΤΕΛΕΧΗ ΑΥΤΟΥ ΕΓΕΝΟΝΤΟ ΠΑΝΤΑ ΤΑ ΘΗΡΙΑ ΤΟΥ ΑΓΡΟΥ"),
    dict(vol=3, red=231, cap="Ezek. xxxii. 12-30", first="Eze 32:12", mid=True, full=804, read="ΚΑΙ ΣΥΝΤΡΙΒΗΣΕΤΑΙ ΠΑΣΑ Η ΙΣΧΥΣ ΑΥΤΗΣ ΚΑΙ ΑΠΟΛΩ ΠΑΝΤΑ ΤΑ ΚΤΗΝΗ ΑΥΤΗΣ"),
    dict(vol=3, red=232, cap="Ezek. xxxii. 30-xxxiii. 14", first="Eze 32:30", mid=True, full=805, read="ΑΠΕΡΙΤΜΗΤΟΙ ΜΕΤΑ ΤΡΑΥΜΑΤΙΩΝ ΜΑΧΑΙΡΑΣ ΚΑΙ ΕΛΑΒΟΝ ΤΗΝ ΒΑΣΑΝΟΝ ΑΥΤΩΝ ΜΕΤΑ ΤΩΝ ΚΑΤΑΒΑΙΝΟΝΤΩΝ ΕΙΣ ΒΟΘΡΟΝ"),
    dict(vol=3, red=233, cap="Ezek. xxxiii. 14-xxxiv. 1", first="Eze 33:14", mid=True, full=806, read="ΚΑΙ ΑΠΟΣΤΡΕΨΗ ΑΠΟ ΤΗΣ ΑΜΑΡΤΙΑΣ ΑΥΤΟΥ ΚΑΙ ΠΟΙΗΣΗ ΚΡΙΜΑ ΚΑΙ ΔΙΚΑΙΟΣΥΝΗΝ"),
    dict(vol=3, red=234, cap="Ezek. xxxiv. 1-19", first="Eze 34:1", mid=True, full=807, read="ΠΡΟΦΗΤΕΥΣΟΝ ΚΑΙ ΕΙΠΟΝ ΑΥΤΟΙΣ ΤΑΔΕ ΛΕΓΕΙ ΚΣ Ω ΠΟΙΜΕΝΕΣ ΙΣΡΑΗΛ ΜΗ ΒΟΣΚΟΥΣΙΝ ΠΟΙΜΕΝΕΣ ΕΑΥΤΟΥΣ"),
    dict(vol=3, red=235, cap="Ezek. xxxiv. 19-xxxv. 13", first="Eze 34:19", mid=True, full=808, read="ΕΝΕΜΟΝΤΟ ΚΑΙ ΤΟ ΤΕΤΑΡΑΓΜΕΝΟΝ ΥΔΩΡ ΥΠΟ ΤΩΝ ΠΟΔΩΝ ΥΜΩΝ ΕΠΙΝΟΝ ΔΙΑ ΤΟΥΤΟ"),
    dict(vol=3, red=236, cap="Ezek. xxxv. 14-xxxvi. 19", first="Eze 35:14", mid=False, full=809, read="ΤΑΔΕ ΛΕΓΕΙ ΚΣ ΕΝ ΤΗ ΕΥΦΡΟΣΥΝΗ ΠΑΣΗΣ ΤΗΣ ΓΗΣ ΕΡΗΜΟΝ ΣΕ ΠΟΙΗΣΩ"),
    dict(vol=3, red=237, cap="Ezek. xxxvi. 20-xxxvii. 2", first="Eze 36:20", mid=False, full=810, read="ΚΑΙ ΕΙΣΗΛΘΟΣΑΝ ΕΙΣ ΤΑ ΕΘΝΗ ΟΥ ΕΙΣΗΛΘΟΣΑΝ ΕΚΕΙ ΚΑΙ ΕΒΕΒΗΛΩΣΑΝ ΤΟ ΟΝΟΜΑ ΜΟΥ ΤΟ ΑΓΙΟΝ"),
    dict(vol=3, red=238, cap="Ezek. xxxvii. 2-22", first="Eze 37:2", mid=True, full=811, read="ΜΕΣΩ ΑΥΤΑ ΚΥΚΛΟΘΕΝ ΚΥΚΛΩ ΚΑΙ ΙΔΟΥ ΠΟΛΛΑ ΣΦΟΔΡΑ ΕΠΙ ΠΡΟΣΩΠΟΥ ΤΟΥ ΠΕΔΙΟΥ ΞΗΡΑ ΣΦΟΔΡΑ"),
    dict(vol=3, red=239, cap="Ezek. xxxvii. 22-xxxviii. 12", first="Eze 37:22", mid=True, full=812, read="ΕΙΣ ΕΘΝΟΣ ΕΝ ΤΗ ΓΗ ΜΟΥ ΚΑΙ ΕΝ ΤΟΙΣ ΟΡΕΣΙΝ ΙΣΡΑΗΛ ΚΑΙ ΑΡΧΩΝ ΕΙΣ ΕΣΤΑΙ ΠΑΝΤΩΝ ΑΥΤΩΝ"),
    dict(vol=3, red=240, cap="Ezek. xxxviii. 12-xxxix. 8", first="Eze 38:12", mid=True, full=813, read="ΓΗΣ ΣΑΒΑ ΚΑΙ ΔΑΙΔΑΝ ΚΑΙ ΕΜΠΟΡΟΙ ΚΑΡΧΗΔΟΝΙΟΙ ΚΑΙ ΠΑΣΑΙ ΑΙ ΚΩΜΑΙ ΑΥΤΩΝ ΕΡΟΥΣΙΝ ΣΟΙ"),
    dict(vol=3, red=241, cap="Ezek. xxxix. 9-27", first="Eze 39:9", mid=False, full=814, read="ΚΑΙ ΕΞΕΛΕΥΣΟΝΤΑΙ ΟΙ ΚΑΤΟΙΚΟΥΝΤΕΣ ΤΑΣ ΠΟΛΕΙΣ ΙΣΡΑΗΛ ΚΑΙ ΚΑΥΣΟΥΣΙΝ ΕΝ ΤΟΙΣ ΟΠΛΟΙΣ"),
    dict(vol=3, red=242, cap="Ezek. xxxix. 27-xl. 17", first="Eze 39:27", mid=True, full=815, read="ΚΑΙ ΣΥΝΑΓΑΓΕΙΝ ΜΕ ΑΥΤΟΥΣ ΕΚ ΤΩΝ ΧΩΡΩΝ ΤΩΝ ΕΘΝΩΝ ΚΑΙ ΑΓΙΑΣΘΗΣΟΜΑΙ ΕΝ ΑΥΤΟΙΣ ΕΝΩΠΙΟΝ ΤΩΝ ΕΘΝΩΝ"),
    dict(vol=3, red=243, cap="Ezek. xl. 18-38", first="Eze 40:18", mid=False, full=816, read="ΚΑΙ ΤΟ ΑΙΛΑΜ ΚΑΤΑ ΝΩΤΟΥ ΤΩΝ ΠΥΛΩΝ ΠΕΝΤΗΚΟΝΤΑ ΠΗΧΕΩΝ"),
    dict(vol=3, red=244, cap="Ezek. xl. 38-xli. 4", first="Eze 40:38", mid=True, full=817, read="ΕΠΙ ΤΗΣ ΠΥΛΗΣ ΤΗΣ ΔΕΥΤΕΡΑΣ ΕΘΥΣΙΑΣ ΚΑΙ ΕΠΙ ΤΗΝ ΤΟΥ ΑΙΛΑΜ"),
    dict(vol=3, red=245, cap="Ezek. xli. 4-22", first="Eze 41:4", mid=True, full=818, read="ΚΑΙ ΕΙΠΕΝ ΠΡΟΣ ΜΕ ΤΟΥΤΟ ΤΟ ΑΓΙΟΝ ΤΩΝ ΑΓΙΩΝ ΚΑΙ ΕΜΕΤΡΗΣΕΝ ΤΟΝ ΤΟΙΧΟΝ ΤΟΥ ΟΙΚΟΥ"),
    dict(vol=3, red=246, cap="Ezek. xli. 22-xlii. 13", first="Eze 41:22", mid=True, full=819, read="ΚΑΙ ΑΙ ΘΥΡΩΜΑΤΑ ΤΩΝ ΑΓΙΩΝ ΚΑΙ ΤΩ ΑΓΙΩ ΔΥΟ ΘΥΡΩΜΑΤΑ ΤΟΙΣ ΔΥΣΙΝ ΘΥΡΩΜΑΣΙΝ"),
    dict(vol=3, red=247, cap="Ezek. xlii. 14-xliii. 9", first="Eze 42:14", mid=False, full=820, read="ΟΥΚ ΕΙΣΕΛΕΥΣΕΤΑΙ ΕΚΕΙ ΠΑΡΕΞ ΤΩΝ ΙΕΡΕΩΝ ΚΑΙ ΟΥΚ ΕΞΕΛΕΥΣΟΝΤΑΙ ΕΚ ΤΟΥ ΑΓΙΟΥ"),
    dict(vol=3, red=248, cap="Ezek. xliii. 10-25", first="Eze 43:10", mid=False, full=821, read="ΚΑΙ ΣΥ ΥΙΕ ΑΝΘΡΩΠΟΥ ΔΕΙΞΟΝ ΤΩ ΟΙΚΩ ΙΣΡΑΗΛ ΤΟΝ ΟΙΚΟΝ ΚΑΙ ΚΟΠΑΣΑΤΩΣΑΝ ΑΠΟ ΤΩΝ ΑΜΑΡΤΙΩΝ ΑΥΤΩΝ"),
    dict(vol=3, red=249, cap="Ezek. xliii. 25-xliv. 15", first="Eze 43:25", mid=True, full=822, read="ΠΡΟΒΑΤΩΝ ΑΜΩΜΑ ΠΟΙΗΣΟΥΣΙΝ ΕΠΤΑ ΗΜΕΡΑΣ ΚΑΙ ΕΞΙΛΑΣΟΝΤΑΙ ΤΟ ΘΥΣΙΑΣΤΗΡΙΟΝ"),
    dict(vol=3, red=250, cap="Ezek. xliv. 15-xlv. 1", first="Eze 44:15", mid=True, full=823, read="ΟΙ ΛΕΥΙΤΑΙ ΟΙ ΥΙΟΙ ΣΑΔΔΟΥΚ ΟΙΤΙΝΕΣ ΕΦΥΛΑΞΑΝΤΟ ΤΑΣ ΦΥΛΑΚΑΣ ΤΩΝ ΑΓΙΩΝ ΜΟΥ"),
    dict(vol=3, red=251, cap="Ezek. xlv. 1-18", first="Eze 45:1", mid=True, full=824, read="ΑΠΑΡΧΗΝ ΤΩ ΚΩ ΑΓΙΟΝ ΑΠΟ ΤΗΣ ΓΗΣ ΠΕΝΤΕ ΚΑΙ ΕΙΚΟΣΙ ΧΙΛΙΑΔΑΣ ΜΗΚΟΣ ΚΑΙ ΕΥΡΟΣ ΕΙΚΟΣΙ ΧΙΛΙΑΔΑΣ"),
    dict(vol=3, red=252, cap="Ezek. xlv. 18-xlvi. 9", first="Eze 45:18", mid=True, full=825, read="ΜΙΑ ΤΟΥ ΜΗΝΟΣ ΛΗΜΨΕΣΘΕ ΜΟΣΧΟΝ ΕΚ ΒΟΩΝ ΑΜΩΜΟΝ ΤΟΥ ΕΞΙΛΑΣΑΣΘΑΙ ΤΟ ΑΓΙΟΝ"),
    dict(vol=3, red=253, cap="Ezek. xlvi. 9-xlvii. 2", first="Eze 46:9", mid=True, full=826, read="Η ΕΙΣΕΛΗΛΥΘΕΝ ΑΛΛ Η ΚΑΤ ΕΥΘΥ ΑΥΤΗΣ ΕΞΕΛΕΥΣΕΤΑΙ ΚΑΙ Ο ΑΦΗΓΟΥΜΕΝΟΣ ΕΝ ΜΕΣΩ"),
    dict(vol=3, red=254, cap="Ezek. xlvii. 2-20", first="Eze 47:2", mid=True, full=827, read="ΤΗΣ ΠΥΛΗΣ ΤΗΣ ΠΡΟΣ ΒΟΡΡΑΝ ΚΑΙ ΠΕΡΙΗΓΑΓΕΝ ΜΕ ΤΗΝ ΟΔΟΝ ΕΞΩΘΕΝ ΠΡΟΣ ΤΗΝ ΠΥΛΗΝ ΤΗΣ ΑΥΛΗΣ"),
    dict(vol=3, red=255, cap="Ezek. xlvii. 20-xlviii. 16", first="Eze 47:20", mid=True, full=828, read="ΤΗΣ ΘΑΛΑΣΣΗΣ ΤΗΣ ΜΕΓΑΛΗΣ ΟΡΙΖΕΙ ΕΩΣ ΚΑΤΕΝΑΝΤΙ ΤΗΣ ΕΙΣΟΔΟΥ ΗΜΑΘ ΕΩΣ ΕΙΣΟΔΟΥ"),
    dict(vol=3, red=256, cap="Ezek. xlviii. 16-35", first="Eze 48:16", mid=True, full=829, read="ΠΕΝΤΑΚΟΣΙΟΙ ΚΑΙ ΤΕΤΡΑΚΙΣΧΙΛΙΟΙ ΚΑΙ ΑΠΟ ΤΟΥ ΝΟΤΟΥ ΠΕΝΤΑΚΟΣΙΟΙ ΚΑΙ ΤΕΤΡΑΚΙΣΧΙΛΙΟΙ", last="Eze 48:35"),
    dict(vol=3, red=257, cap="Susanna 1-26", first="Sut 1:1", mid=False, full=830, read="ΚΑΙ ΗΝ ΑΝΗΡ ΟΙΚΩΝ ΕΝ ΒΑΒΥΛΩΝΙ ΚΑΙ ΟΝΟΜΑ ΑΥΤΩ ΙΩΑΚΕΙΜ ΚΑΙ ΕΛΑΒΕΝ ΓΥΝΑΙΚΑ"),
    dict(vol=3, red=258, cap="Susanna 26-52", first="Sut 1:26", mid=True, full=831, read="ΠΑΡΑΔΕΙΣΩ ΟΙ ΑΠΟ ΤΗΣ ΟΙΚΙΑΣ ΕΙΣΕΠΗΔΗΣΑΝ ΔΙΑ ΤΗΣ ΠΛΑΓΙΑΣ ΘΥΡΑΣ ΙΔΕΙΝ ΤΟ ΣΥΜΒΕΒΗΚΟΣ"),
    dict(vol=3, red=259, cap="Susanna 52-64, Dan. i. 1-5", first="Sut 1:52", mid=True, full=832, read="ΠΕΠΑΛΑΙΩΜΕΝΕ ΗΜΕΡΩΝ ΚΑΚΩΝ ΝΥΝ ΗΚΑΣΙΝ ΑΙ ΑΜΑΡΤΙΑΙ ΣΟΥ ΑΣ ΕΠΟΙΕΙΣ ΤΟ ΠΡΟΤΕΡΟΝ"),
    dict(vol=3, red=260, cap="Dan. i. 5-21", first="Dat 1:5", mid=True, full=833, read="ΚΑΙ ΘΡΕΨΑΙ ΑΥΤΟΥΣ ΕΤΗ ΤΡΙΑ ΚΑΙ ΜΕΤΑ ΤΑΥΤΑ ΣΤΗΝΑΙ ΕΝΩΠΙΟΝ ΤΟΥ ΒΑΣΙΛΕΩΣ"),
    dict(vol=3, red=261, cap="Dan. ii. 1-20", first="Dat 2:1", mid=False, full=834, read="ΕΝ ΤΩ ΕΤΕΙ ΤΩ ΔΕΥΤΕΡΩ ΤΗΣ ΒΑΣΙΛΕΙΑΣ ΝΑΒΟΥΧΟΔΟΝΟΣΟΡ ΕΝΥΠΝΙΑΣΘΗ ΝΑΒΟΥΧΟΔΟΝΟΣΟΡ ΕΝΥΠΝΙΟΝ"),
    dict(vol=3, red=262, cap="Dan. ii. 20-38", first="Dat 2:20", mid=True, full=835, read="ΟΤΙ Η ΣΟΦΙΑ ΚΑΙ Η ΣΥΝΕΣΙΣ ΚΑΙ Η ΙΣΧΥΣ ΑΥΤΟΥ ΕΣΤΙΝ ΚΑΙ ΑΥΤΟΣ ΑΛΛΟΙΟΙ ΚΑΙΡΟΥΣ ΚΑΙ ΧΡΟΝΟΥΣ"),
    dict(vol=3, red=263, cap="Dan. ii. 39-iii. 3", first="Dat 2:39", mid=False, full=836, read="ΚΑΙ ΟΠΙΣΩ ΣΟΥ ΑΝΑΣΤΗΣΕΤΑΙ ΒΑΣΙΛΕΙΑ ΕΤΕΡΑ ΗΤΤΩΝ ΣΟΥ ΚΑΙ ΒΑΣΙΛΕΙΑ ΤΡΙΤΗ"),
    dict(vol=3, red=264, cap="Dan. iii. 3-20", first="Dat 3:3", mid=True, full=837, read="ΚΑΙ ΠΑΝΤΕΣ ΟΙ ΑΡΧΟΝΤΕΣ ΤΩΝ ΧΩΡΩΝ ΕΙΣ ΤΟΝ ΕΓΚΑΙΝΙΣΜΟΝ ΤΗΣ ΕΙΚΟΝΟΣ ΗΣ ΕΣΤΗΣΕΝ ΝΑΒΟΥΧΟΔΟΝΟΣΟΡ"),
    dict(vol=3, red=265, cap="Dan. iii. 20-44", first="Dat 3:20", mid=True, full=838, read="ΕΜΒΑΛΕΙΝ ΕΙΣ ΤΗΝ ΚΑΜΙΝΟΝ ΤΟΥ ΠΥΡΟΣ ΤΗΝ ΚΑΙΟΜΕΝΗΝ"),
    dict(vol=3, red=266, cap="Dan. iii. 45-72", first="Dat 3:45", mid=False, full=839, read="ΓΝΩΤΩΣΑΝ ΟΤΙ ΣΥ ΕΙ ΚΣ Ο ΘΣ ΜΟΝΟΣ ΚΑΙ ΕΝΔΟΞΟΣ ΕΦ ΟΛΗΝ ΤΗΝ ΟΙΚΟΥΜΕΝΗΝ"),
    dict(vol=3, red=267, cap="Dan. iii. 73-95", first="Dat 3:73", mid=False, full=840, read="ΕΥΛΟΓΕΙΤΕ ΑΣΤΡΑΠΑΙ ΚΑΙ ΝΕΦΕΛΑΙ ΤΟΝ ΚΝ ΥΜΝΕΙΤΕ ΚΑΙ ΥΠΕΡΥΨΟΥΤΕ ΑΥΤΟΝ ΕΙΣ ΤΟΥΣ ΑΙΩΝΑΣ"),
    dict(vol=3, red=268, cap="Dan. iii. 95-iv. 13", first="Dat 3:95", mid=True, full=841, read="ΑΥΤΩΝ ΕΙΣ ΠΥΡ ΟΠΩΣ ΜΗ ΛΑΤΡΕΥΣΩΣΙΝ ΠΑΝΤΙ ΘΕΩ ΑΛΛ Η ΤΩ ΘΩ ΑΥΤΩΝ"),
    dict(vol=3, red=269, cap="Dan. iv. 13-23", first="Dat 4:13", mid=True, full=842, read="ΚΑΙ ΚΑΡΔΙΑ ΘΗΡΙΟΥ ΔΟΘΗΣΕΤΑΙ ΑΥΤΩ ΚΑΙ ΕΠΤΑ ΚΑΙΡΟΙ ΑΛΛΑΓΗΣΟΝΤΑΙ ΕΠ ΑΥΤΟΝ"),
    dict(vol=3, red=270, cap="Dan. iv. 23-v. 7", first="Dat 4:22", mid=True, full=843, read="ΑΛΛΑΓΗΣΟΝΤΑΙ ΕΠΙ ΣΕ ΕΩΣ ΟΥ ΓΝΩΣ ΟΤΙ ΚΥΡΙΕΥΕΙ Ο ΥΨΙΣΤΟΣ ΤΗΣ ΒΑΣΙΛΕΙΑΣ ΤΩΝ ΑΝΩΝ", note="the caption gives iv. 23, but the page begins inside Swete's verse 4:22 (its last clause, ΑΛΛΑΓΗΣΟΝΤΑΙ ΕΠΙ ΣΕ ΕΩΣ ΟΥ ΓΝΩΣ...), so the caption divides these verses differently; verse 4:22 is credited to both pages"),
    dict(vol=3, red=271, cap="Dan. v. 7-23", first="Dat 5:7", mid=True, full=844, read="ΚΑΙ ΤΡΙΤΟΣ ΕΝ ΤΗ ΒΑΣΙΛΕΙΑ ΜΟΥ ΑΡΞΕΙ ΚΑΙ ΕΙΣΕΠΟΡΕΥΟΝΤΟ ΠΑΝΤΕΣ ΟΙ ΣΟΦΟΙ"),
    dict(vol=3, red=272, cap="Dan. v. 23-vi. 10", first="Dat 5:23", mid=True, full=845, read="ΠΑΡΑΚΟΙΤΟΙ ΣΟΥ ΟΙΝΟΝ ΕΠΙΝΕΤΕ ΕΝ ΑΥΤΟΙΣ ΚΑΙ ΤΟΥΣ ΘΕΟΥΣ ΤΟΥΣ ΧΡΥΣΟΥΣ"),
    dict(vol=3, red=273, cap="Dan. vi. 10-25", first="Dat 6:10", mid=True, full=846, read="ΕΝ ΤΟΙΣ ΥΠΕΡΩΟΙΣ ΑΥΤΟΥ ΚΑΤΕΝΑΝΤΙ ΙΛΗΜ ΚΑΙ ΚΑΙΡΟΥΣ ΤΡΕΙΣ ΤΗΣ ΗΜΕΡΑΣ"),
    dict(vol=3, red=274, cap="Dan. vi. 26-vii. 8", first="Dat 6:26", mid=False, full=847, read="ΕΚ ΠΡΟΣΩΠΟΥ ΜΟΥ ΕΤΕΘΗ ΔΟΓΜΑ ΤΟΥ ΕΝ ΠΑΣΗ ΑΡΧΗ ΤΗΣ ΒΑΣΙΛΕΙΑΣ ΜΟΥ ΕΙΝΑΙ ΤΡΕΜΟΝΤΑΣ"),
    dict(vol=3, red=275, cap="Dan. vii. 8-27", first="Dat 7:8", mid=True, full=848, read="ΚΑΙ ΣΤΟΜΑ ΛΑΛΟΥΝ ΜΕΓΑΛΑ ΕΘΕΩΡΟΥΝ ΕΩΣ ΟΤΟΥ ΘΡΟΝΟΙ ΕΤΕΘΗΣΑΝ"),
    dict(vol=3, red=276, cap="Dan. vii. 28-viii. 17", first="Dat 7:28", mid=False, full=849, read="ΕΓΩ ΔΑΝΙΗΛ ΕΠΙ ΠΟΛΥ ΟΙ ΔΙΑΛΟΓΙΣΜΟΙ ΜΟΥ ΣΥΝΕΤΑΡΑΣΣΟΝ ΜΕ"),
    dict(vol=3, red=277, cap="Dan. viii. 17-ix. 10", first="Dat 8:17", mid=True, full=850, read="ΚΑΙ ΕΙΠΕΝ ΠΡΟΣ ΜΕ ΣΥΝΕΣ ΥΙΕ ΑΝΟΥ ΕΤΙ ΓΑΡ ΕΙΣ ΚΑΙΡΟΥ ΠΕΡΑΣ Η ΟΡΑΣΙΣ"),
    dict(vol=3, red=278, cap="Dan. ix. 10-25", first="Dat 9:10", mid=True, full=851, read="ΕΝ ΧΕΡΣΙΝ ΤΩΝ ΔΟΥΛΩΝ ΑΥΤΟΥ ΤΩΝ ΠΡΟΦΗΤΩΝ ΚΑΙ ΠΑΣ ΙΣΡΑΗΛ ΠΑΡΕΒΗΣΑΝ ΤΟΝ ΝΟΜΟΝ ΣΟΥ"),
    dict(vol=3, red=279, cap="Dan. ix. 26-x. 13", first="Dat 9:26", mid=False, full=852, read="ΚΑΙ ΜΕΤΑ ΤΑΣ ΕΒΔΟΜΑΔΑΣ ΤΑΣ ΕΞΗΚΟΝΤΑ ΔΥΟ ΕΞΟΛΕΘΡΕΥΘΗΣΕΤΑΙ ΧΡΙΣΜΑ ΚΑΙ ΚΡΙΜΑ ΟΥΚ ΕΣΤΙΝ ΕΝ ΑΥΤΩ"),
    dict(vol=3, red=280, cap="Dan. x. 13-xi. 11", first="Dat 10:13", mid=True, full=853, read="ΗΜΕΡΑΝ ΚΑΙ ΙΔΟΥ ΜΙΧΑΗΛ ΕΙΣ ΤΩΝ ΑΡΧΟΝΤΩΝ ΤΩΝ ΠΡΩΤΩΝ ΗΛΘΕ ΒΟΗΘΗΣΑΙ ΜΟΙ"),
    dict(vol=3, red=281, cap="Dan. xi. 11-30", first="Dat 11:11", mid=True, full=854, read="ΜΕΤΑ ΒΑΣΙΛΕΩΣ ΤΟΥ ΒΟΡΡΑ ΚΑΙ ΣΤΗΣΕΙ ΟΧΛΟΝ ΠΟΛΥΝ ΚΑΙ ΠΑΡΑΔΟΘΗΣΕΤΑΙ Ο ΟΧΛΟΣ ΕΝ ΧΕΙΡΙ ΑΥΤΟΥ"),
    dict(vol=3, red=282, cap="Dan. xi. 30-xii. 4", first="Dat 11:30", mid=True, full=855, read="ΚΙΤΙΟΙ ΚΑΙ ΤΑΠΕΙΝΩΘΗΣΕΤΑΙ ΚΑΙ ΕΠΙΣΤΡΕΨΕΙ ΚΑΙ ΘΥΜΩΘΗΣΕΤΑΙ ΕΠΙ ΔΙΑΘΗΚΗΝ ΑΓΙΑΝ"),
    dict(vol=3, red=283, cap="Dan. xii. 4-13, Bel and the Dragon 1-11", first="Dat 12:4", mid=True, full=856, read="ΤΟ ΒΙΒΛΙΟΝ ΚΑΙ ΣΦΡΑΓΙΣΟΝ ΤΟΥΣ ΛΟΓΟΥΣ ΕΩΣ ΚΑΙΡΟΥ ΣΥΝΤΕΛΕΙΑΣ ΕΩΣ ΔΙΔΑΧΘΩΣΙΝ ΠΟΛΛΟΙ", nocheck=True,
         note="Codex Alexandrinus reads ΤΟ ΒΙΒΛΙΟΝ ΚΑΙ ΣΦΡΑΓΙΣΟΝ ΤΟΥΣ ΛΟΓΟΥΣ where Swete's text (Codex Vaticanus) has τοὺς λοιποὺς καὶ σφράγισον τὸ βιβλίον; the words that follow (ΕΩΣ ΚΑΙΡΟΥ ΣΥΝΤΕΛΕΙΑΣ ΕΩΣ ΔΙΔΑΧΘΩΣΙΝ ΠΟΛΛΟΙ) are those of Dan. 12:4"),
    dict(vol=3, red=284, cap="Bel and the Dragon 11-34", first="Bet 1:11", mid=True, full=857, read="ΚΑΙ ΣΦΡΑΓΙΣΟΝ ΤΩ ΔΑΚΤΥΛΙΩ ΣΟΥ ΚΑΙ ΕΛΘΩΝ ΠΡΩΙ ΕΑΝ ΜΗ ΕΥΡΗΣ ΠΑΝΤΑ ΒΕΒΡΩΜΕΝΑ ΥΠΟ ΤΟΥ ΒΗΛ"),
    dict(vol=3, red=285, cap="Bel and the Dragon 34-42", first="Bet 1:34", mid=True, full=858, read="ΕΙΣ ΤΟΝ ΛΑΚΚΟΝ ΤΩΝ ΛΕΟΝΤΩΝ ΚΑΙ ΕΙΠΕΝ ΔΑΝΙΗΛ ΚΕ ΒΑΒΥΛΩΝΑ ΟΥΚ ΕΩΡΑΚΑ", last='Bet 1:42'),
    dict(vol=3, red=287, cap="Esther [A=xi. 2-xii. 6], i. 1-8", first="Est 1:1", mid=False, full=860, read="ΕΤΟΥΣ ΔΕΥΤΕΡΟΥ ΒΑΣΙΛΕΥΟΝΤΟΣ ΑΡΤΑΞΕΡΞΟΥ ΤΟΥ ΜΕΓΑΛΟΥ"),
    dict(vol=3, red=288, cap="Esther i. 8-ii. 8", first="Est 1:8", mid=True, full=861, read="ΝΟΜΟΝ ΕΓΕΙΝΕΤΟ ΟΥΤΩΣ ΓΑΡ ΗΘΕΛΗΣΕΝ Ο ΒΑΣΙΛΕΥΣ ΚΑΙ ΕΠΕΤΑΞΕΝ ΤΟΙΣ ΟΙΚΟΝΟΜΟΙΣ"),
    dict(vol=3, red=289, cap="Esther ii. 8-iii. 5", first="Est 2:8", mid=True, full=862, read="ΣΙΛΕΩΣ ΠΡΟΣΤΑΓΜΑ ΣΥΝΗΧΘΗΣΑΝ ΚΟΡΑΣΙΑ ΠΟΛΛΑ ΕΙΣ ΣΟΥΣΑΝ ΤΗΝ ΠΟΛΙΝ ΥΠΟ ΧΕΙΡΑ ΓΑΙ", note='the first letters of the column are hidden by a fold in the leaf'),
    dict(vol=3, red=290, cap="Esther iii. 5-13, [B=xiii. 1-7], iii. 14", first="Est 3:5", mid=True, full=863, read="ΚΑΙ ΕΘΥΜΩΘΗ ΑΜΑΝ ΣΦΟΔΡΑ ΚΑΙ ΕΒΟΥΛΕΥΣΑΤΟ ΑΦΑΝΙΣΑΙ ΠΑΝΤΑΣ ΤΟΥΣ ΥΠΟ ΤΗΝ ΑΡΤΑΞΕΡΞΟΥ ΒΑΣΙΛΕΙΑΝ ΙΟΥΔΑΙΟΥΣ"),
    dict(vol=3, red=291, cap="Esther iii. 14-iv. 17, [C=xiii. 8-12]", first="Est 3:14", mid=True, full=864, read="ΗΜΕΡΑΝ ΤΑΥΤΗΝ ΕΣΠΕΥΔΕΤΟ ΔΕ ΤΟ ΠΡΑΓΜΑ ΚΑΙ ΕΙΣ ΣΟΥΣΑΝ", note='the first words of the column are hidden by a fold in the leaf'),
    dict(vol=3, red=292, cap="Esther [C=xiii. 12-xiv. 19]", first="Est 4:17", mid=True, full=865, read="ΡΗΦΑΝΙΑ ΟΥΔΕ ΕΝ ΦΙΛΟΔΟΞΙΑ ΕΠΟΙΗΣΑ ΤΟΥΤΟ ΤΟ ΜΗ ΠΡΟΣΚΥΝΕΙΝ ΤΟΝ ΥΠΕΡΗΦΑΝΟΝ ΑΜΑΝ"),
    dict(vol=3, red=293, cap="Esther [C=xiv. 19, D=xv. 1-16], v. 3-14", first="Est 4:17", mid=True, full=866, read="ΕΚ ΧΕΙΡΟΣ ΤΩΝ ΠΟΝΗΡΕΥΟΜΕΝΩΝ ΚΑΙ ΡΥΣΑΙ ΜΕ ΕΚ ΤΟΥ ΦΟΒΟΥ ΜΟΥ"),
    dict(vol=3, red=294, cap="Esther v. 14-vii. 8", first="Est 5:14", mid=True, full=867, read="ΗΤΟΙΜΑΣΘΗ ΤΟ ΞΥΛΟΝ Ο ΔΕ ΚΣ ΑΠΕΣΤΗΣΕΝ ΤΟΝ ΥΠΝΟΝ ΑΠΟ ΤΟΥ ΒΑΣΙΛΕΩΣ ΤΗΝ ΝΥΚΤΑ ΕΚΕΙΝΗΝ"),
    dict(vol=3, red=295, cap="Esther vii. 8-viii. 12, [E=xvi. 1-5]", first="Est 7:8", mid=True, full=868, read="ΕΙΠΕΝ ΔΕ Ο ΒΑΣΙΛΕΥΣ ΩΣΤΕ ΚΑΙ ΤΗΝ ΓΥΝΑΙΚΑ ΒΙΑΖΗ", note='the first lines of the column are faint on the plate; the words given are the first that can be read with confidence (the third line, ΕΙΠΕΝ ΔΕ Ο ΒΑΣΙΛΕΥΣ, is inside Esth. 7:8, as the caption shows)'),
    dict(vol=3, red=296, cap="Esther [E=xvi. 5-24], viii. 13-15", first="Est 8:12", mid=True, full=869, read="ΤΩΝ ΕΠ ΕΞΟΥΣΙΑΙΣ ΤΕΤΑΓΜΕΝΩΝ ΠΙΣΤΕΥΘΕΝΤΩΝ ΧΕΙΡΙΖΕΙΝ ΦΙΛΩΝ ΤΑ ΠΡΑΓΜΑΤΑ"),
    dict(vol=3, red=297, cap="Esther viii. 15-ix. 25", first="Est 8:15", mid=True, full=870, read="ΧΡΥΣΟΥΝ ΚΑΙ ΔΙΑΔΗΜΑ ΒΥΣΣΙΝΟΝ ΠΟΡΦΥΡΟΥΝ ΙΔΟΝΤΕΣ ΔΕ ΟΙ ΕΝ ΣΟΥΣΟΙΣ ΕΧΑΡΗΣΑΝ"),
    dict(vol=3, red=298, cap="Esther ix. 25-[xi. 1]", first="Est 9:25", mid=True, full=871, read="ΟΣΑ ΕΠΕΧΕΙΡΗΣΕΝ ΕΠΑΞΑΙ ΤΟΥΣ ΙΟΥΔΑΙΟΥΣ ΚΑΚΑ ΕΠ ΑΥΤΟΝ ΕΓΕΝΕΤΟ ΕΚΡΕΜΑΣΘΗ ΑΥΤΟΣ ΚΑΙ ΤΑ ΤΕΚΝΑ ΑΥΤΟΥ", last='Est 10:3'),
    dict(vol=3, red=299, cap="Tobit i. 1-22", first="Tob 1:1", mid=False, full=872, read="ΒΙΒΛΟΣ ΛΟΓΩΝ ΤΩΒΙΤ ΤΟΥ ΤΩΒΙΗΛ ΤΟΥ ΑΝΑΝΙΗΛ ΤΟΥ ΑΔΟΥΗΛ ΤΟΥ ΓΑΒΑΗΛ"),
    dict(vol=3, red=300, cap="Tobit i. 22-iii. 8", first="Tob 1:22", mid=True, full=873, read="ΚΑΙ ΗΛΘΟΝ ΕΙΣ ΝΙΝΕΥΗ ΑΧΙΑΧΑΡΟΣ ΔΕ ΗΝ Ο ΟΙΝΟΧΟΟΣ ΚΑΙ ΕΠΙ ΤΟΥ ΔΑΚΤΥΛΙΟΥ"),
    dict(vol=3, red=301, cap="Tobit iii. 8-iv. 12", first="Tob 3:8", mid=True, full=874, read="ΩΣ ΕΝ ΓΥΝΑΙΞΙΝ ΚΑΙ ΕΙΠΕΝ ΑΥΤΗ ΟΥ ΣΥΝΙΕΙΣ ΑΠΟΠΝΙΓΟΥΣΑ ΣΟΥ ΤΟΥΣ ΑΝΔΡΑΣ"),
    dict(vol=3, red=302, cap="Tobit iv. 12-v. 14", first="Tob 4:12", mid=True, full=875, read="ΟΙ ΠΡΕΣ ΗΜΩΝ ΑΠΟ ΤΟΥ ΑΙΩΝΟΣ ΜΝΗΣΘΗΤΙ ΠΑΙΔΙΟΝ ΟΤΙ ΟΥΤΟΙ ΠΑΝΤΕΣ"),
    dict(vol=3, red=303, cap="Tobit v. 14-vi. 15", first="Tob 5:14", mid=True, full=876, read="ΣΥ ΤΥΓΧΑΝΕΙΣ ΑΔΕΛΦΟΣ ΜΟΥ ΕΚ ΤΗΣ ΚΑΛΗΣ ΚΑΙ ΑΓΑΘΗΣ ΓΕΝΕΑΣ ΕΠΕΓΙΝΩΣΚΟΝ ΓΑΡ ΕΓΩ ΑΝΑΝΙΑΝ ΚΑΙ ΙΑΘΑΝ", note='the first line of the column is faint on the plate; the words given are the first that can be read with confidence'),
    dict(vol=3, red=304, cap="Tobit vi. 15-vii. 17", first="Tob 6:15", mid=True, full=877, read="ΑΥΤΗ ΚΑΙ ΝΥΝ ΕΓΩ ΦΟΒΟΥΜΑΙ ΜΗ ΑΠΟΘΑΝΩ ΚΑΙ ΚΑΤΑΞΩ ΤΗΝ ΖΩΗΝ ΤΟΥ ΠΡΣ ΜΟΥ"),
    dict(vol=3, red=305, cap="Tobit vii. 17-x. 4", first="Tob 7:17", mid=True, full=878, read="ΤΑΥΤΗΣ ΘΑΡΣΕΙ ΘΥΓΑΤΕΡ ΟΤΕ ΔΕ ΣΥΝΕΤΕΛΕΣΑΝ ΔΕΙΠΝΟΥΝΤΕΣ ΕΙΣΗΓΑΓΟΝ ΤΟΝ ΤΩΒΙΑΝ ΠΡΟΣ ΑΥΤΗΝ"),
    dict(vol=3, red=306, cap="Tobit x. 4-xi. 17", first="Tob 10:4", mid=True, full=879, read="ΚΑΙ ΗΡΞΑΤΟ ΘΡΗΝΕΙΝ ΑΥΤΟΝ ΚΑΙ ΕΙΠΕΝ ΟΥ ΜΕΛΕΙ ΜΟΙ ΤΕΚΝΟΝ ΟΤΙ ΑΦΗΚΑ ΣΕ ΤΟ ΦΩΣ ΤΩΝ ΟΦΘΑΛΜΩΝ ΜΟΥ"),
    dict(vol=3, red=307, cap="Tobit xi. 17-xiii. 4", first="Tob 11:16", mid=True, full=880, read="ΟΤΙ ΕΒΛΕΨΕΝ ΚΑΙ ΤΩΒΙΤ ΕΞΩΜΟΛΟΓΕΙΤΟ", note="the caption gives xi. 17, but the page begins with ΟΤΙ ΕΒΛΕΨΕΝ, the last words of Swete's verse 11:16, so verse 11:16 is credited to both pages"),
    dict(vol=3, red=308, cap="Tobit xiii. 4-xiv. 5", first="Tob 13:4", mid=True, full=881, read="ΥΨΟΥΤΕ ΑΥΤΟΝ ΕΝΩΠΙΟΝ ΠΑΝΤΟΣ ΖΩΝΤΟΣ ΚΑΘΟΤΙ ΑΥΤΟΣ ΚΣ ΗΜΩΝ"),
    dict(vol=3, red=309, cap="Tobit xiv. 5-15, Judith i. 1-9", first="Tob 14:5", mid=True, full=882, read="ΕΝ ΑΥΤΗ ΟΙΚΟΔΟΜΗΘΗΣΕΤΑΙ ΕΙΣ ΠΑΣΑΣ ΤΑΣ ΓΕΝΕΑΣ ΤΟΥ ΑΙΩΝΟΣ ΟΙΚΟΔΟΜΗ ΕΝΔΟΞΩ", nocheck=True, note="Codex Alexandrinus' wording here differs from Swete's (Codex Vaticanus) text: after ΕΝ ΑΥΤΗ ΟΙΚΟΔΟΜΗΘΗΣΕΤΑΙ (Tob. 14:5) it reads ΕΙΣ ΠΑΣΑΣ ΤΑΣ ΓΕΝΕΑΣ ΤΟΥ ΑΙΩΝΟΣ ΟΙΚΟΔΟΜΗ ΕΝΔΟΞΩ where Swete has ἐνδόξως"),
    dict(vol=3, red=310, cap="Judith i. 9-ii. 13", first="Jdt 1:9", mid=True, full=883, read="ΚΑΙ ΠΑΣΑΝ ΓΗΝ ΓΕΣΕΜ ΕΩΣ ΤΟΥ ΕΛΘΕΙΝ ΕΠΑΝΩ ΤΑΝΕΩΣ ΚΑΙ ΜΕΜΦΕΩΣ ΚΑΙ ΠΑΝΤΑΣ ΤΟΥΣ", note='the first word of the column is faint on the plate'),
    dict(vol=3, red=311, cap="Judith ii. 13-iii. 8", first="Jdt 2:13", mid=True, full=884, read="ΤΕΛΩΣ ΕΠΙΤΕΛΕΣΕΙΣ ΚΑΘΟΤΙ ΠΡΟΣΤΕΤΑΧΑ ΣΟΙ ΚΑΙ ΟΥ ΜΗ ΑΝΑΒΑΛΗ ΤΟΥ ΠΟΙΗΣΑΙ ΑΥΤΑ"),
    dict(vol=3, red=312, cap="Judith iii. 8-v. 3", first="Jdt 3:8", mid=True, full=885, read="ΧΟΔΟΝΟΣΟΡ ΛΑΤΡΕΥΣΙ ΠΑΝΤΑ ΤΑ ΕΘΝΗ ΚΑΙ ΠΑΣΑΙ ΑΙ ΓΛΩΣΣΑΙ ΚΑΙ ΑΙ ΦΥΛΑΙ ΑΥΤΩΝ"),
    dict(vol=3, red=313, cap="Judith v. 3-vi. 1", first="Jdt 5:3", mid=True, full=886, read="ΙΣΧΥΣ ΑΥΤΩΝ ΚΑΙ ΤΙΣ ΑΝΕΣΤΗΚΕΝ ΕΠ ΑΥΤΩΝ ΒΑΣΙΛΕΥΣ ΗΓΟΥΜΕΝΟΣ ΣΤΡΑΤΕΙΑΣ ΑΥΤΩΝ"),
    dict(vol=3, red=314, cap="Judith vi. 1-21", first="Jdt 6:1", mid=True, full=887, read="ΚΑΙ ΕΙΠΕΝ ΟΛΟΦΕΡΝΗΣ ΑΡΧΙΣΤΡΑΤΗΓΟΣ ΤΗΣ ΔΥΝΑΜΕΩΣ ΑΣΣΟΥΡ ΠΡΟΣ ΑΧΙΩΡ"),
    dict(vol=3, red=315, cap="Judith vi. 21-vii. 18", first="Jdt 6:21", mid=True, full=888, read="ΚΑΙ ΕΠΟΙΗΣΕΝ ΠΟΤΟΝ ΤΟΙΣ ΠΡΕΣΒΥΤΕΡΟΙΣ ΚΑΙ ΕΠΕΚΑΛΕΣΑΝΤΟ ΤΟΝ ΘΝ ΙΣΡΑΗΛ"),
    dict(vol=3, red=316, cap="Judith vii. 19-viii. 7", first="Jdt 7:19", mid=False, full=889, read="ΚΑΙ ΟΙ ΥΙΟΙ ΙΣΡΑΗΛ ΑΝΕΒΟΗΣΑΝ ΠΡΟΣ ΚΝ ΘΝ ΑΥΤΩΝ ΟΤΙ ΩΛΙΓΟΨΥΧΗΣΕΝ"),
    dict(vol=3, red=317, cap="Judith viii. 7-27", first="Jdt 8:7", mid=True, full=890, read="ΚΑΙ ΑΓΡΟΥΣ ΚΑΙ ΕΜΕΙΝΕΝ ΕΠ ΑΥΤΩΝ ΚΑΙ ΟΥΚ ΗΝ ΟΣ ΕΠΗΝΕΓΚΕΝ ΑΥΤΗ ΡΗΜΑ ΠΟΝΗΡΟΝ"),
    dict(vol=3, red=318, cap="Judith viii. 27-ix. 12", first="Jdt 8:27", mid=True, full=891, read="ΑΥΤΩ ΚΑΙ ΕΙΠΕΝ ΠΡΟΣ ΑΥΤΗΝ ΟΖΕΙΑΣ ΠΑΝΤΑ ΟΣΑ ΕΙΠΑΣ ΕΝ ΑΓΑΘΗ ΚΑΡΔΙΑ ΕΛΑΛΗΣΑΣ"),
    dict(vol=3, red=319, cap="Judith ix. 12-x. 17", first="Jdt 9:12", mid=True, full=892, read="ΒΑΣΙΛΕΥ ΠΑΣΗΣ ΚΤΙΣΕΩΣ ΣΟΥ ΕΙΣΑΚΟΥΣΟΝ ΤΗΣ ΔΕΗΣΕΩΣ ΜΟΥ ΚΑΙ ΔΟΣ ΛΟΓΟΝ ΜΟΥ ΚΑΙ ΑΠΑΤΗΝ"),
    dict(vol=3, red=320, cap="Judith x. 17-xi. 13", first="Jdt 10:17", mid=True, full=893, read="ΕΠΙ ΤΗΝ ΣΚΗΝΗΝ ΟΛΟΦΕΡΝΟΥ ΚΑΙ ΕΓΕΝΕΤΟ ΣΥΝΔΡΟΜΗ ΕΝ ΠΑΣΗ ΤΗ ΠΑΡΕΜΒΟΛΗ"),
    dict(vol=3, red=321, cap="Judith xi. 13-xii. 10", first="Jdt 11:13", mid=True, full=894, read="ΤΟΥ ΠΡΟΣΩΠΟΥ ΤΟΥ ΘΥ ΗΜΩΝ ΚΕΚΡΙΚΑΣΙΝ ΕΞΑΝΑΛΩΣΑΙ"),
    dict(vol=3, red=322, cap="Judith xii. 11-xiii. 10", first="Jdt 12:11", mid=False, full=895, read="ΚΑΙ ΕΙΠΕΝ ΒΑΓΩΑ ΤΩ ΕΥΝΟΥΧΩ ΟΣ ΗΝ ΕΦΕΣΤΗΚΩΣ ΕΠΙ ΠΑΝΤΩΝ ΤΩΝ ΑΥΤΟΥ"),
    dict(vol=3, red=323, cap="Judith xiii. 10-xiv. 5", first="Jdt 13:10", mid=True, full=896, read="ΤΟΝ ΕΘΙΣΜΟΝ ΑΥΤΩΝ ΕΠΙ ΤΗΝ ΠΡΟΣΕΥΧΗΝ ΚΑΙ ΔΙΕΛΘΟΥΣΑΙ ΤΗΝ ΠΑΡΕΜΒΟΛΗΝ ΕΚΥΚΛΩΣΑΝ ΤΗΝ ΦΑΡΑΓΓΑ", nocheck=True, note="Codex Alexandrinus adds ΕΠΙ ΤΗΝ ΠΡΟΣΕΥΧΗΝ after ΤΟΝ ΕΘΙΣΜΟΝ ΑΥΤΩΝ (Jdt. 13:10), words that Swete's text (Codex Vaticanus) lacks; the rest of the line matches 13:10"),
    dict(vol=3, red=324, cap="Judith xiv. 5-xv. 5", first="Jdt 14:5", mid=True, full=897, read="ΛΑΝΤΑ ΕΙΣ ΗΜΑΣ ΚΑΙ ΕΚΑΛΕΣΑΝ ΤΟΝ ΑΧΙΩΡ ΕΚ ΤΟΥ ΟΙΚΟΥ ΟΖΕΙΑ"),
    dict(vol=3, red=325, cap="Judith xv. 5-xvi. 11", first="Jdt 15:5", mid=True, full=898, read="ΜΕΓΑΛΗ ΕΩΣ ΟΥ ΠΑΡΗΛΘΟΝ ΔΑΜΑΣΚΟΝ ΚΑΙ ΤΑ ΟΡΙΑ ΑΥΤΗΣ ΟΙ ΔΕ ΛΟΙΠΟΙ ΟΙ ΚΑΤΟΙΚΟΥΝΤΕΣ"),
    dict(vol=3, red=326, cap="Judith xvi. 11-25", first="Jdt 16:11", mid=True, full=899, read="ΚΑΙ ΕΦΟΒΗΘΗΣΑΝ ΟΙ ΑΣΘΕΝΟΥΝΤΕΣ ΜΟΥ ΚΑΙ ΕΠΤΟΗΘΗΣΑΝ ΥΨΩΣΑΝ ΤΗΝ ΦΩΝΗΝ ΑΥΤΩΝ", last='Jdt 16:25'),
    dict(vol=4, red=12, cap="1 Esdras i. 1-i. 21 (23)", first="1Es 1:1", mid=False, full=900, read="ΚΑΙ ΗΓΑΓΕΝ ΙΩΣΙΑΣ ΤΟ ΠΑΣΧΑ"),
    dict(vol=4, red=13, cap="1 Esdras i. 21 (23)-i. 43 (45)", first="1Es 1:21", mid=True, full=901, read="ΠΙΟΝ ΤΟΥ ΚΥ ΑΥΤΟΥ ΕΝ ΚΑΡΔΙΑ ΠΛΗΡΕΙ ΕΥΣΕΒΕΙΑΣ ΚΑΙ ΤΑ ΚΑΤ ΑΥΤΟΝ ΔΕ ΑΝΑΓΕΓΡΑΠΤΑΙ"),
    dict(vol=4, red=14, cap="1 Esdras i. 43 (45)-ii. 9 (10)", first="1Es 1:43", mid=True, full=902, read="ΙΕΡΟΙΣ ΣΚΕΥΕΣΙΝ ΤΟΥ ΚΥ ΚΑΙ ΑΝΕΔΕΙΞΕΝ ΣΕΔΕΚΙΑΝ ΒΑΣΙΛΕΑ ΤΗΣ ΙΟΥΔΑΙΑΣ"),
    dict(vol=4, red=15, cap="1 Esdras ii. 9 (10)-ii. 25 (30)", first="1Es 2:9", mid=True, full=903, read="ΤΑ ΙΕΡΑ ΣΚΕΥΗ ΤΟΥ ΚΥ Α ΜΕΤΗΝΕΓΚΕΝ ΝΑΒΟΥΧΟΔΟΝΟΣΟΡ ΕΞ ΙΛΗΜ"),
    dict(vol=4, red=16, cap="1 Esdras ii. 25 (30)-iv. 2", first="1Es 2:25", mid=True, full=904, read="ΤΑΞΕΩΣ ΗΡΞΑΝΤΟ ΚΩΛΥΕΙΝ ΤΟΥΣ ΟΙΚΟΔΟΜΟΥΝΤΑΣ ΚΑΙ ΗΡΓΕΙ Η ΟΙΚΟΔΟΜΗ ΤΟΥ ΙΕΡΟΥ"),
    dict(vol=4, red=17, cap="1 Esdras iv. 2-iv. 28", first="1Es 4:2", mid=True, full=905, read="ΟΥΣΙΝ ΟΙ ΑΝΟΙ ΤΗΝ ΓΗΝ ΚΑΙ ΤΗΝ ΘΑΛΑΣΣΑΝ ΚΑΤΑΚΡΑΤΟΥΝΤΕΣ ΚΑΙ ΠΑΝΤΑ ΤΑ ΕΝ ΑΥΤΟΙΣ"),
    dict(vol=4, red=18, cap="1 Esdras iv. 28-iv. 49", first="1Es 4:28", mid=True, full=906, read="ΑΙ ΧΩΡΑΙ ΕΥΛΑΒΟΥΝΤΑΙ ΑΥΤΟΝ ΑΨΑΣΘΑΙ ΑΥΤΟΥ ΕΘΕΩΡΟΥΝ ΑΥΤΟΝ ΚΑΙ ΑΠΑΜΗΝ ΤΗΝ ΘΥΓΑΤΕΡΑ"),
    dict(vol=4, red=19, cap="1 Esdras iv. 49-v. 9", first="1Es 4:49", mid=True, full=907, read="ΕΛΕΥΘΕΡΙΑΣ ΠΑΝΤΑ ΔΥΝΑΤΟΝ ΚΑΙ ΣΑΤΡΑΠΗΝ ΚΑΙ ΤΟΠΑΡΧΗΝ ΚΑΙ ΟΙΚΟΝΟΜΟΝ"),
    dict(vol=4, red=20, cap="1 Esdras v. 9-v. 38", first="1Es 5:9", mid=True, full=908, read="ΥΙΟΙ ΦΟΡΟΣ ΔΥΟ ΧΙΛΙΑΔΕΣ ΚΑΙ ΕΚΑΤΟΝ ΕΒΔΟΜΗΚΟΝΤΑ ΔΥΟ ΥΙΟΙ ΣΑΦΑΤ ΤΕΤΡΑΚΟΣΙΟΙ", nocheck=True, note="Codex Alexandrinus' wording here differs from Swete's (Codex Vaticanus) text: in 1 Esd. 5:9 it numbers the sons of Phoros ΔΥΟ ΧΙΛΙΑΔΕΣ ΚΑΙ ΕΚΑΤΟΝ ΕΒΔΟΜΗΚΟΝΤΑ ΔΥΟ where Swete has ἑβδομήκοντα δύο χιλιάδες"),
    dict(vol=4, red=21, cap="1 Esdras v. 38-v. 56 (58)", first="1Es 5:38", mid=True, full=909, read="ΤΟΥ ΛΑΒΟΝΤΟΣ ΑΓΙΑ ΓΥΝΑΙΚΑ ΤΩΝ ΘΥΓΑΤΕΡΩΝ ΒΑΡΖΕΛΛΑΙΟΥ", note='the first word of the column (a name) is unclear on the plate'),
    dict(vol=4, red=22, cap="1 Esdras v. 56 (58)-vi. 6", first="1Es 5:56", mid=True, full=910, read="ΤΟΥ ΚΥ ΚΑΙ ΕΣΤΗ ΙΗΣΟΥΣ ΚΑΙ ΟΙ ΥΙΟΙ ΚΑΙ ΟΙ ΑΔΕΛΦΟΙ ΚΑΔΜΙΗΛ ΚΑΙ Ο ΑΔΕΛΦΟΣ"),
    dict(vol=4, red=23, cap="1 Esdras vi. 6-vi. 24 (25)", first="1Es 6:6", mid=True, full=911, read="ΘΗΣΑΝ ΤΗΣ ΟΙΚΟΔΟΜΗΣ ΜΕΧΡΙ ΤΟΥ ΥΠΟΣΗΜΑΝΘΗΝΑΙ ΔΑΡΕΙΩ ΠΕΡΙ ΑΥΤΩΝ"),
    dict(vol=4, red=24, cap="1 Esdras vi. 24 (25)-vii. 11", first="1Es 6:24", mid=True, full=912, read="ΚΥΡΟΥ ΤΟΥ ΒΑΣΙΛΕΩΣ ΚΑΙ ΤΑ ΙΕΡΑ ΣΚΕΥΗ ΤΟΥ ΟΙΚΟΥ ΚΥ ΤΑ ΧΡΥΣΕΑ ΚΑΙ ΤΑ ΑΡΓΥΡΕΑ"),
    dict(vol=4, red=25, cap="1 Esdras vii. 11-viii. 19 (21)", first="1Es 7:11", mid=True, full=913, read="ΑΜΑ ΠΑΝΤΕΣ ΗΓΝΙΣΘΗΣΑΝ ΚΑΙ ΕΘΥΣΑΝ ΤΟ ΠΑΣΧΑ ΠΑΣΙ ΤΟΙΣ ΥΙΟΙΣ ΤΗΣ ΑΙΧΜΑΛΩΣΙΑΣ"),
    dict(vol=4, red=26, cap="1 Esdras viii. 19 (21)-viii. 45 (47)", first="1Es 8:19", mid=True, full=914, read="ΑΡΓΥΡΙΟΥ ΤΑΛΑΝΤΩΝ ΕΚΑΤΟΝ ΟΜΟΙΩΣ ΔΕ ΚΑΙ ΕΩΣ ΠΥΡΟΥ ΚΟΡΩΝ ΕΚΑΤΟΝ"),
    dict(vol=4, red=27, cap="1 Esdras viii. 45 (47)-viii. 66 (69)", first="1Es 8:45", mid=True, full=915, read="ΤΟΥ ΚΥ ΗΜΩΝ ΚΑΙ ΗΓΑΓΕΝ ΗΜΙΝ ΚΑΤΑ ΤΗΝ ΚΡΑΤΑΙΑΝ ΧΕΙΡΑ ΤΟΥ ΚΥ ΗΜΩΝ", nocheck=True, note="the first word of the column is unclear on the plate; ΤΟΥ ΚΥ ΗΜΩΝ ends 1 Esd. 8:45 and ΚΑΙ ΗΓΑΓΕΝ ΗΜΙΝ (Swete: καὶ ἤγαγον ἡμῖν) begins 8:46, so the page begins inside 8:45, as the caption shows"),
    dict(vol=4, red=28, cap="1 Esdras viii. 66 (69)-viii. 87 (91)", first="1Es 8:66", mid=True, full=916, read="ΙΕΡΕΙΣ ΚΑΙ ΟΙ ΛΕΥΙΤΑΙ ΤΑ ΑΛΛΟΓΕΝΗ ΕΘΝΗ ΤΗΣ ΓΗΣ ΚΑΙ ΤΑΣ ΑΚΑΘΑΡΣΙΑΣ"),
    dict(vol=4, red=29, cap="1 Esdras viii. 87 (91)-ix. 22", first="1Es 8:87", mid=True, full=917, read="ΕΠΙ ΤΟΥΤΟΙΣ ΚΑΙ ΟΤΕ ΠΡΟΣΕΥΧΟΜΕΝΟΣ ΕΖΡΑΣ ΑΝΘΩΜΟΛΟΓΕΙΤΟ ΚΛΑΙΩΝ"),
    dict(vol=4, red=30, cap="1 Esdras ix. 22-ix. 51 (52)", first="1Es 9:22", mid=True, full=918, read="ΣΑΛΘΑΣ ΚΑΙ ΕΚ ΤΩΝ ΛΕΥΙΤΩΝ ΙΩΖΑΒΔΟΣ ΚΑΙ ΣΕΜΕΙΣ ΚΑΙ ΚΩΛΙΟΣ", note='the first line of the column (names) is faint on the plate; the words given begin on its second line'),
    dict(vol=4, red=31, cap="1 Esdras ix. 51 (52)-ix. 55 [end], 2 Esdras (Ezra) i. 1-i. 11", first="1Es 9:51", mid=True, full=919, read="ΦΑΓΕΤΕ ΛΙΠΑΣΜΑΤΑ ΚΑΙ ΠΙΕΤΕ ΓΛΥΚΑΣΜΑΤΑ ΚΑΙ ΑΠΟΣΤΕΙΛΑΤΕ ΑΠΟΣΤΟΛΑΣ ΤΟΙΣ ΜΗ ΕΧΟΥΣΙΝ", nocheck=True, note="in 1 Esd. 9:51 Codex Alexandrinus adds ΚΑΙ ΠΙΕΤΕ ΓΛΥΚΑΣΜΑΤΑ, which Swete's text (Codex Vaticanus) lacks"),
    dict(vol=4, red=32, cap="2 Esdras (Ezra) i. 11-ii. 61", first="Ezr 1:11", mid=True, full=920, read="ΚΑΙ ΟΥΤΟΙ ΟΙ ΥΙΟΙ ΤΗΣ ΧΩΡΑΣ", note='the first line of the column (the end of Ezra 1:11) is faint on the plate; the words given are the second line, the start of 2:1'),
    dict(vol=4, red=33, cap="2 Esdras (Ezra) ii. 61-iii. 11", first="Ezr 2:61", mid=True, full=921, read="ΚΑΙ ΕΚΛΗΘΗ ΕΠΙ ΤΩ ΟΝΟΜΑΤΙ ΑΥΤΩΝ ΟΥΤΟΙ ΕΖΗΤΗΣΑΝ ΓΡΑΦΗΝ ΑΥΤΩΝ"),
    dict(vol=4, red=34, cap="2 Esdras (Ezra) iii. 11-iv. 17", first="Ezr 3:11", mid=True, full=922, read="ΟΙΚΟΥ ΚΥ ΚΑΙ ΠΟΛΛΟΙ ΑΠΟ ΤΩΝ ΙΕΡΕΩΝ ΚΑΙ ΤΩΝ ΛΕΥΙΤΩΝ ΚΑΙ ΑΡΧΟΝΤΕΣ ΤΩΝ ΠΑΤΡΙΩΝ"),
    dict(vol=4, red=35, cap="2 Esdras (Ezra) iv. 17-v. 13", first="Ezr 4:17", mid=True, full=923, read="ΣΥΝΔΟΥΛΟΙ ΑΥΤΩΝ ΤΟΥΣ ΟΙΚΟΥΝΤΑΣ ΕΝ ΣΑΜΑΡΕΙΑ ΚΑΙ ΤΟΥΣ ΚΑΤΑΛΟΙΠΟΥΣ ΠΕΡΑΝ ΤΟΥ ΠΟΤΑΜΟΥ"),
    dict(vol=4, red=36, cap="2 Esdras (Ezra) v. 14-vi. 14", first="Ezr 5:14", mid=False, full=924, read="ΚΑΙ ΤΑ ΣΚΕΥΗ ΤΟΥ ΟΙΚΟΥ ΤΟΥ ΘΥ ΤΑ ΧΡΥΣΕΑ ΚΑΙ ΤΑ ΑΡΓΥΡΑ Α ΝΑΒΟΥΧΟΔΟΝΟΣΟΡ ΕΞΗΝΕΓΚΕΝ", nocheck=True, note="in Ezra 5:14 Codex Alexandrinus reads ΤΟΥ ΟΙΚΟΥ ΤΟΥ ΘΥ ΤΑ ΧΡΥΣΕΑ ΚΑΙ ΤΑ ΑΡΓΥΡΑ where Swete's text (Codex Vaticanus) has τοῦ θεοῦ τὰ ἀργυρᾶ καὶ τὰ χρυσᾶ"),
    dict(vol=4, red=37, cap="2 Esdras (Ezra) vi. 14-vii. 17", first="Ezr 6:14", mid=True, full=925, read="ΩΚΟΔΟΜΗΣΑΝ ΚΑΙ ΚΑΤΗΡΤΙΣΑΝΤΟ ΑΠΟ ΓΝΩΜΗΣ ΘΥ ΙΣΡΑΗΛ ΚΑΙ ΑΠΟ ΓΝΩΜΗΣ ΚΥΡΟΥ"),
    dict(vol=4, red=38, cap="2 Esdras (Ezra) vii. 17-viii. 15", first="Ezr 7:17", mid=True, full=926, read="ΚΑΙ ΕΙ ΤΙ ΕΠΙ ΣΕ ΚΑΙ ΤΟΥΣ ΑΔΕΛΦΟΥΣ ΣΟΥ ΑΓΑΘΥΝΘΗ ΕΝ ΚΑΤΑΛΟΙΠΩ ΤΟΥ ΑΡΓΥΡΙΟΥ", note='the first words of the column are faint on the plate; the words given are the first that can be read with confidence'),
    dict(vol=4, red=39, cap="2 Esdras (Ezra) viii. 15-viii. 36", first="Ezr 8:15", mid=True, full=927, read="ΚΑΙ ΟΙ ΣΥΜΒΟΥΛΟΙ ΑΥΤΟΥ ΚΑΙ ΟΙ ΑΡΧΟΝΤΕΣ ΑΥΤΟΥ ΚΑΙ ΠΑΣ ΙΣΡΑΗΛ", nocheck=True, note='the upper part of column 1 is darkened on the leaf and cannot be read on either facsimile, so the page start follows the caption (viii. 15); the words given are the first line of column 2 (Ezra 8:25), which confirm the page'),
    dict(vol=4, red=40, cap="2 Esdras (Ezra) viii. 36-x. 1", first="Ezr 8:36", mid=True, full=928, read="ΤΟΥ ΒΑΣΙΛΕΩΣ ΤΟΙΣ ΔΙΟΙΚΗΤΑΙΣ ΤΟΥ ΒΑΣΙΛΕΩΣ ΚΑΙ ΕΠΑΡΧΟΙΣ ΠΕΡΑΝ ΤΟΥ ΠΟΤΑΜΟΥ"),
    dict(vol=4, red=41, cap="2 Esdras (Ezra) x. 1-x. 22", first="Ezr 10:1", mid=True, full=929, read="ΕΞΗΓΟΡΕΥΣΕΝ ΚΛΑΙΩΝ ΚΑΙ ΠΡΟΣΕΥΧΟΜΕΝΟΣ ΕΝΩΠΙΟΝ ΟΙΚΟΥ ΤΟΥ ΘΥ ΣΥΝΗΧΘΗΣΑΝ ΠΡΟΣ ΑΥΤΟΝ"),
    dict(vol=4, red=42, cap="2 Esdras (Ezra) x. 22-2 Esdras xi. 11 (Nehemiah i. 11)", first="Ezr 10:22", mid=True, full=930, read="ΚΑΙ ΗΛΑΣΑ ΚΑΙ ΑΠΟ ΤΩΝ ΛΕΥΙΤΩΝ ΙΩΖΑΒΑΔ ΚΑΙ ΣΑΜΟΥ ΚΑΙ ΚΩΛΙΑ"),
    dict(vol=4, red=43, cap="2 Esdras xi. 11-xii. 20 (Nehemiah i. 11-ii. 20)", first="Neh 1:11", mid=True, full=931, read="ΚΑΙ ΕΓΩ ΗΜΗΝ ΟΙΝΟΧΟΟΣ ΤΩ ΒΑΣΙΛΕΙ ΚΑΙ ΕΓΕΝΕΤΟ ΕΝ ΜΗΝΙ ΝΕΙΣΑΝ"),
    dict(vol=4, red=44, cap="2 Esdras xii. 20-xiii. 26 (Nehemiah ii. 20-iii. 26)", first="Neh 2:20", mid=True, full=932, read="ΚΑΙ ΟΙΚΟΔΟΜΗΣΟΜΕΝ ΚΑΙ ΥΜΙΝ ΟΥΚ ΕΣΤΙΝ ΜΕΡΙΣ ΚΑΙ ΔΙΚΑΙΟΣΥΝΗ ΚΑΙ ΜΝΗΜΟΣΥΝΟΝ ΕΝ ΙΛΗΜ"),
    dict(vol=4, red=45, cap="2 Esdras xiii. 26-xiv. 18 (Nehemiah iii. 26-iv. 12)", first="Neh 3:26", mid=True, full=933, read="ΩΦΑΛΕΩΣ ΚΗΠΟΥ ΠΥΛΗΣ ΤΟΥ ΥΔΑΤΟΣ ΕΙΣ ΑΝΑΤΟΛΑΣ ΚΑΙ Ο ΠΥΡΓΟΣ Ο ΕΞΕΧΩΝ"),
    dict(vol=4, red=46, cap="2 Esdras xiv. 18-xv. 15 (Nehemiah iv. 12-v. 15)", first="Neh 4:18", mid=True, full=934, read="ΚΑΙ ΟΙ ΟΙΚΟΔΟΜΟΥΝΤΕΣ ΚΑΙ Ο ΣΑΛΠΙΖΩΝ ΕΝ ΤΗ ΚΕΡΑΤΙΝΗ ΕΧΟΜΕΝΑ ΑΥΤΟΥ"),
    dict(vol=4, red=47, cap="(no caption on this plate in the scan; range bounded by the captions of leaves 46 and 48)", first="Neh 5:15", mid=True, full=935, read="ΑΥΤΩΝ ΕΞΟΥΣΙΑΖΟΝΤΕΣ ΕΠΙ ΤΟΝ ΛΑΟΝ ΚΑΙ ΕΓΩ ΟΥΚ ΕΠΟΙΗΣΑ ΟΥΤΩΣ ΑΠΟ ΠΡΟΣΩΠΟΥ ΦΟΒΟΥ ΘΥ"),
    dict(vol=4, red=48, cap="2 Esdras xvi. 19-xvii. 49 (Nehemiah vi. 19-vii. 49)", first="Neh 6:19", mid=True, full=936, read="ΕΚΦΕΡΟΝΤΕΣ ΑΥΤΩ ΚΑΙ ΕΠΙΣΤΟΛΑΣ ΑΠΕΣΤΕΙΛΕΝ ΤΩΒΙΑΣ ΦΟΒΕΡΙΣΑΙ ΜΕ"),
    dict(vol=4, red=49, cap="2 Esdras xvii. 50-xviii. 6 (Nehemiah vii. 50-viii. 6)", first="Neh 7:50", mid=False, full=937, read="ΥΙΟΙ ΡΑΑΙΑ ΥΙΟΙ ΡΑΣΩΝ ΥΙΟΙ ΝΕΚΩΔΑ ΥΙΟΙ ΓΗΖΑΜ ΥΙΟΙ ΟΖΙ"),
    dict(vol=4, red=50, cap="2 Esdras xviii. 6-xix. 6 (Nehemiah viii. 6-ix. 6)", first="Neh 8:6", mid=True, full=938, read="ΑΜΗΝ ΕΠΑΡΑΝΤΕΣ ΧΕΙΡΑΣ ΑΥΤΩΝ ΚΑΙ ΕΚΥΨΑΝ ΚΑΙ ΠΡΟΣΕΚΥΝΗΣΑΝ ΤΩ ΚΩ", nocheck=True, note="in Neh. 8:6 Codex Alexandrinus adds ΕΠΑΡΑΝΤΕΣ ΧΕΙΡΑΣ ΑΥΤΩΝ after ΑΜΗΝ, words that Swete's text (Codex Vaticanus) lacks"),
    dict(vol=4, red=51, cap="2 Esdras xix. 6-xix. 24 (Nehemiah ix. 6-ix. 24)", first="Neh 9:6", mid=True, full=939, read="ΖΩΟΠΟΙΕΙΣ ΤΑ ΠΑΝΤΑ ΚΑΙ ΣΟΙ ΠΡΟΣΚΥΝΟΥΣΙΝ ΑΙ ΣΤΡΑΤΙΑΙ ΤΩΝ ΟΥΡΑΝΩΝ"),
    dict(vol=4, red=52, cap="2 Esdras xix. 24-xx. 1 (Nehemiah ix. 24-x. 2)", first="Neh 9:24", mid=True, full=940, read="ΕΝΩΠΙΟΝ ΑΥΤΩΝ ΤΟΥΣ ΚΑΤΟΙΚΟΥΝΤΑΣ ΤΗΝ ΓΗΝ ΤΩΝ ΧΑΝΑΝΑΙΩΝ"),
    dict(vol=4, red=53, cap="2 Esdras xx. 1-xx. 39 (Nehemiah x. 2-x. 40)", first="Neh 10:1", mid=True, full=941, read="ΝΕΕΜΙΑΣ ΥΙΟΣ ΑΧΑΛΙΑ ΚΑΙ ΣΕΔΕΚΙΑΣ ΥΙΟΣ ΣΑΡΑΙΑ ΚΑΙ ΑΖΑΡΙΑ ΚΑΙ ΙΕΡΜΙΑ"),
    dict(vol=4, red=54, cap="2 Esdras xx. 39-xxii. 14 (Nehemiah x. 40-xii. 14)", first="Neh 10:39", mid=True, full=942, read="ΚΑΙ ΟΙ ΠΥΛΩΡΟΙ ΚΑΙ ΟΙ ΑΔΟΝΤΕΣ ΚΑΙ ΟΥΚ ΕΓΚΑΤΑΛΕΙΨΟΜΕΝ ΤΟΝ ΟΙΚΟΝ ΘΥ ΗΜΩΝ"),
    dict(vol=4, red=55, cap="2 Esdras xxii. 22-xxiii. 2 (Nehemiah xii. 22-xiii. 2)", first="Neh 12:22", mid=False, full=943, read="ΟΙ ΛΕΥΙΤΑΙ ΕΝ ΗΜΕΡΑΙΣ ΕΛΙΑΣΕΙΒ ΙΩΑΔΑ ΚΑΙ ΙΩΑ ΚΑΙ ΙΩΑΝΑΝ ΚΑΙ ΙΑΔΟΥΑ ΓΕΓΡΑΜΜΕΝΟΙ"),
    dict(vol=4, red=56, cap="2 Esdras xxiii. 2-xxiii. 21 (Nehemiah xiii. 2-xiii. 21)", first="Neh 13:2", mid=True, full=944, read="ΣΑΝΤΟ ΕΠ ΑΥΤΟΝ ΤΟΝ ΒΑΛΑΑΜ ΚΑΤΑΡΑΣΑΣΘΑΙ ΚΑΙ ΕΣΤΡΕΨΕΝ Ο ΘΣ ΗΜΩΝ ΤΗΝ ΚΑΤΑΡΑΝ"),
    dict(vol=4, red=57, cap="2 Esdras xxiii. 21-xxiii. 31 [end] (Nehemiah xiii. 21-xiii. 31)", first="Neh 13:21", mid=True, full=945, read="ΕΚΤΕΝΩ ΤΗΝ ΧΕΙΡΑ ΜΟΥ ΕΝ ΥΜΙΝ ΑΠΟ ΤΟΥ ΚΑΙΡΟΥ ΕΚΕΙΝΟΥ ΟΥΚ ΗΛΘΟΣΑΝ ΕΝ ΣΑΒΒΑΤΩ", last='Neh 13:31'),
    dict(vol=4, red=58, cap="1 Maccabees i. 1-i. 23", first="1Ma 1:1", mid=False, full=946, read="ΚΑΙ ΕΓΕΝΕΤΟ ΜΕΤΑ ΤΟ ΠΑΤΑΞΑΙ ΑΛΕΞΑΝΔΡΟΝ ΤΟΝ ΦΙΛΙΠΠΟΥ ΤΟΝ ΜΑΚΕΔΟΝΑ"),
    dict(vol=4, red=59, cap="1 Maccabees i. 23-i. 51", first="1Ma 1:23", mid=True, full=947, read="ΚΑΙ ΤΑ ΣΚΕΥΗ ΤΑ ΕΠΙΘΥΜΗΤΑ ΚΑΙ ΕΛΑΒΕΝ ΤΟΥΣ ΘΗΣΑΥΡΟΥΣ ΤΟΥΣ ΑΠΟΚΡΥΦΟΥΣ ΟΥΣ ΕΥΡΕΝ"),
    dict(vol=4, red=60, cap="1 Maccabees i. 51-ii. 16", first="1Ma 1:51", mid=True, full=948, read="ΣΙΛΕΙΑΝ ΑΥΤΟΥ ΚΑΙ ΕΠΟΙΗΣΕΝ ΕΠΙΣΚΟΠΟΥΣ ΕΠΙ ΠΑΝΤΑ ΤΟΝ ΛΑΟΝ"),
    dict(vol=4, red=61, cap="1 Maccabees ii. 17-ii. 39", first="1Ma 2:17", mid=False, full=949, read="ΚΑΙ ΑΠΕΚΡΙΘΗΣΑΝ ΟΙ ΠΑΡΑ ΤΟΥ ΒΑΣΙΛΕΩΣ ΚΑΙ ΕΙΠΑΝ ΤΩ ΜΑΤΤΑΘΙΑ ΛΕΓΟΝΤΕΣ ΑΡΧΩΝ"),
    dict(vol=4, red=62, cap="1 Maccabees ii. 39-ii. 66", first="1Ma 2:39", mid=True, full=950, read="ΑΥΤΟΥ ΚΑΙ ΕΠΕΝΘΗΣΑΝ ΕΠ ΑΥΤΟΙΣ ΕΩΣ ΣΦΟΔΡΑ ΚΑΙ ΕΙΠΕΝ ΑΝΗΡ ΠΡΟΣ ΤΟΝ ΠΛΗΣΙΟΝ ΑΥΤΟΥ"),
    dict(vol=4, red=63, cap="1 Maccabees ii. 66-iii. 20", first="1Ma 2:66", mid=True, full=951, read="ΣΤΡΑΤΙΑΣ ΚΑΙ ΠΟΛΕΜΗΣΕΤΕ ΠΟΛΕΜΟΝ ΛΑΩΝ ΚΑΙ ΥΜΕΙΣ ΠΡΟΣΑΞΕΤΑΙ ΠΡΟΣ ΥΜΑΣ ΠΑΝΤΑΣ ΤΟΥΣ ΠΟΙΗΤΑΣ ΤΟΥ ΝΟΜΟΥ"),
    dict(vol=4, red=64, cap="1 Maccabees iii. 20-iii. 40", first="1Ma 3:20", mid=True, full=952, read="ΗΜΑΣ ΕΝ ΠΛΗΘΕΙ ΥΒΡΕΩΣ ΚΑΙ ΑΝΟΜΙΑΣ ΤΟΥ ΕΞΑΡΑΙ ΗΜΑΣ ΚΑΙ ΤΑΣ ΓΥΝΑΙΚΑΣ ΗΜΩΝ"),
    dict(vol=4, red=65, cap="1 Maccabees iii. 40-iv. 2", first="1Ma 3:40", mid=True, full=953, read="ΤΗ ΔΥΝΑΜΕΙ ΑΥΤΩΝ ΚΑΙ ΗΛΘΟΝ ΚΑΙ ΠΑΡΕΝΕΒΑΛΟΝ ΠΛΗΣΙΟΝ ΑΜΜΑΟΥΜ ΕΝ ΤΗ ΓΗ ΤΗ ΠΕΔΙΝΗ"),
    dict(vol=4, red=66, cap="1 Maccabees iv. 2-iv. 28", first="1Ma 4:2", mid=True, full=954, read="ΕΠΙΒΑΛΕΙΝ ΕΠΙ ΤΗΝ ΠΑΡΕΜΒΟΛΗΝ ΤΩΝ ΙΟΥΔΑΙΩΝ ΚΑΙ ΠΑΤΑΞΑΙ ΑΥΤΟΥΣ ΑΦΝΩ"),
    dict(vol=4, red=67, cap="1 Maccabees iv. 28-iv. 50", first="1Ma 4:28", mid=True, full=955, read="ΣΥΝΕΛΟΧΗΣΕΝ ΑΝΔΡΩΝ ΕΠΙΛΕΚΤΩΝ ΕΞΗΚΟΝΤΑ ΧΙΛΙΑΔΑΣ"),
    dict(vol=4, red=68, cap="1 Maccabees iv. 50-v. 7", first="1Ma 4:50", mid=True, full=956, read="ΕΠΙ ΤΟ ΘΥΣΙΑΣΤΗΡΙΟΝ ΚΑΙ ΕΞΗΨΑΝ ΤΟΥΣ ΛΥΧΝΟΥΣ ΤΟΥΣ ΕΠΙ ΤΗΣ ΛΥΧΝΙΑΣ"),
    dict(vol=4, red=69, cap="1 Maccabees v. 7-v. 27", first="1Ma 5:7", mid=True, full=957, read="ΚΑΙ ΕΠΑΤΑΞΕΝ ΑΥΤΟΥΣ ΚΑΙ ΠΡΟΚΑΤΕΛΑΒΕΤΟ ΤΗΝ ΙΑΖΗΡ ΚΑΙ ΤΑΣ ΘΥΓΑΤΕΡΑΣ ΑΥΤΗΣ"),
    dict(vol=4, red=70, cap="1 Maccabees v. 27-v. 45", first="1Ma 5:27", mid=True, full=958, read="ΣΥΝΕΙΛΗΜΜΕΝΟΙ ΕΙΣΙΝ ΑΥΡΙΟΝ ΤΑΣΣΟΝΤΑΙ ΠΑΡΕΜΒΑΛΕΙΝ ΕΠΙ ΤΑ ΟΧΥΡΩΜΑΤΑ"),
    dict(vol=4, red=71, cap="1 Maccabees v. 45-v. 68", first="1Ma 5:45", mid=True, full=959, read="ΠΑΝΤΑΣ ΤΟΥΣ ΕΝ ΤΗ ΓΑΛΑΑΔΙΤΙΔΙ ΑΠΟ ΜΙΚΡΟΥ ΕΩΣ ΜΕΓΑΛΟΥ ΚΑΙ ΤΑΣ ΓΥΝΑΙΚΑΣ ΑΥΤΩΝ"),
    dict(vol=4, red=72, cap="1 Maccabees v. 68-vi. 21", first="1Ma 5:68", mid=True, full=960, read="ΚΑΙ ΕΠΕΣΤΡΕΨΕΝ ΕΙΣ ΤΗΝ ΓΗΝ ΙΟΥΔΑ ΚΑΙ Ο ΒΑΣΙΛΕΥΣ ΑΝΤΙΟΧΟΣ ΔΙΕΠΟΡΕΥΕΤΟ ΤΑΣ ΕΠΑΝΩ ΧΩΡΑΣ"),
    dict(vol=4, red=73, cap="1 Maccabees vi. 22-vi. 42", first="1Ma 6:22", mid=False, full=961, read="ΚΑΙ ΕΠΟΡΕΥΘΗΣΑΝ ΠΡΟΣ ΤΟΝ ΒΑΣΙΛΕΑ ΚΑΙ ΕΙΠΑΝ ΕΩΣ ΠΟΤΕ ΟΥ ΠΟΙΗΣΕΙΣ ΚΡΙΣΙΝ"),
    dict(vol=4, red=74, cap="1 Maccabees vi. 42-vi. 62", first="1Ma 6:42", mid=True, full=962, read="ΚΑΙ ΕΠΕΣΑΝ ΑΠΟ ΤΗΣ ΠΑΡΕΜΒΟΛΗΣ ΤΟΥ ΒΑΣΙΛΕΩΣ ΕΞΑΚΟΣΙΟΙ ΑΝΔΡΕΣ"),
    dict(vol=4, red=75, cap="1 Maccabees vi. 62-vii. 19", first="1Ma 6:62", mid=True, full=963, read="ΟΡΚΙΣΜΟΝ ΟΝ ΩΜΟΣΕΝ ΚΑΙ ΕΝΕΤΕΙΛΑΤΟ ΚΑΘΕΛΕΙΝ ΤΟ ΤΕΙΧΟΣ ΚΥΚΛΟΘΕΝ"),
    dict(vol=4, red=76, cap="1 Maccabees vii. 19-vii. 41", first="1Ma 7:19", mid=True, full=964, read="ΚΑΙ ΕΘΥΣΕΝ ΑΥΤΟΥΣ ΕΙΣ ΤΟ ΦΡΕΑΡ ΤΟ ΜΕΓΑ ΚΑΙ ΚΑΤΕΣΤΗΣΕΝ ΤΗΝ ΧΩΡΑΝ ΤΩ ΑΛΚΙΜΩ"),
    dict(vol=4, red=77, cap="1 Maccabees vii. 41-viii. 10", first="1Ma 7:41", mid=True, full=965, read="ΛΟΣ ΣΟΥ ΚΑΙ ΕΠΑΤΑΞΕΝ ΕΝ ΑΥΤΟΙΣ ΕΚΑΤΟΝ ΟΓΔΟΗΚΟΝΤΑ ΠΕΝΤΕ ΧΙΛΙΑΔΑΣ"),
    dict(vol=4, red=78, cap="1 Maccabees viii. 10-viii. 30", first="1Ma 8:10", mid=True, full=966, read="ΠΡΟΣ ΑΥΤΟΥΣ ΚΑΙ ΕΠΕΣΑΝ ΕΞ ΑΥΤΩΝ ΤΡΑΥΜΑΤΙΑΙ ΠΟΛΛΟΙ ΚΑΙ ΗΧΜΑΛΩΤΙΣΑΝ ΤΑΣ ΓΥΝΑΙΚΑΣ ΑΥΤΩΝ"),
    dict(vol=4, red=79, cap="1 Maccabees viii. 30-ix. 16", first="1Ma 8:30", mid=True, full=967, read="ΤΟΥΤΟΥΣ ΒΟΥΛΕΥΣΩΝΤΑΙ ΟΥΤΟΙ ΚΑΙ ΟΥΤΟΙ ΠΡΟΣΘΕΙΝΑΙ Η ΑΦΕΛΕΙΝ ΠΟΙΗΣΟΝΤΑΙ ΕΞ ΑΙΡΕΣΕΩΣ ΑΥΤΩΝ"),
    dict(vol=4, red=80, cap="1 Maccabees ix. 16-ix. 40", first="1Ma 9:16", mid=True, full=968, read="ΙΟΥΔΑ ΚΑΙ ΤΩΝ ΜΕΤ ΑΥΤΟΥ ΕΚ ΤΩΝ ΟΠΙΣΘΕΝ ΚΑΙ ΕΒΑΡΥΝΘΗ Ο ΠΟΛΕΜΟΣ ΚΑΙ ΕΠΕΣΑΝ ΤΡΑΥΜΑΤΙΑΙ ΠΟΛΛΟΙ"),
    dict(vol=4, red=81, cap="1 Maccabees ix. 40-ix. 60", first="1Ma 9:40", mid=True, full=969, read="ΕΠ ΑΥΤΟΥΣ ΑΠΟ ΤΟΥ ΕΝΕΔΡΟΥ ΚΑΙ ΑΠΕΚΤΕΙΝΑΝ ΑΥΤΟΥΣ ΚΑΙ ΕΠΕΣΑΝ ΤΡΑΥΜΑΤΙΑΙ ΠΟΛΛΟΙ"),
    dict(vol=4, red=82, cap="1 Maccabees ix. 60-x. 8", first="1Ma 9:60", mid=True, full=970, read="ΚΑΙ ΟΥΚ ΗΔΥΝΑΤΟ ΟΤΙ ΕΓΝΩΣΘΗ ΑΥΤΟΙΣ Η ΒΟΥΛΗ ΑΥΤΩΝ ΚΑΙ ΣΥΝΕΛΑΒΟΝ ΑΠΟ ΤΩΝ ΑΝΔΡΩΝ"),
    dict(vol=4, red=83, cap="1 Maccabees x. 8-x. 31", first="1Ma 10:8", mid=True, full=971, read="ΦΟΒΟΝ ΜΕΓΑΝ ΟΤΕ ΗΚΟΥΣΑΝ ΟΤΙ ΕΔΩΚΕΝ ΑΥΤΟΙΣ Ο ΒΑΣΙΛΕΥΣ ΕΞΟΥΣΙΑΝ ΣΥΝΑΓΑΓΕΙΝ ΔΥΝΑΜΙΝ"),
    dict(vol=4, red=84, cap="1 Maccabees x. 31-x. 47", first="1Ma 10:31", mid=True, full=972, read="ΚΑΙ ΤΑ ΤΕΛΗ ΑΦΙΗΜΙ ΚΑΙ ΤΗΝ ΕΞΟΥΣΙΑΝ ΤΗΣ ΑΚΡΑΣ ΤΗΣ ΕΝ ΙΛΗΜ ΚΑΙ ΔΙΔΩΜΙ ΤΩ ΑΡΧΙΕΡΕΙ"),
    dict(vol=4, red=85, cap="1 Maccabees x. 47-x. 67", first="1Ma 10:47", mid=True, full=973, read="ΠΑΣΑΣ ΤΑΣ ΗΜΕΡΑΣ ΚΑΙ ΣΥΝΗΓΑΓΕΝ ΑΛΕΞΑΝΔΡΟΣ Ο ΒΑΣΙΛΕΥΣ ΔΥΝΑΜΙΣ ΜΕΓΑΛΑΣ"),
    dict(vol=4, red=86, cap="1 Maccabees x. 67-x. 88", first="1Ma 10:67", mid=True, full=974, read="ΗΛΘΕΝ ΔΗΜΗΤΡΙΟΣ ΥΙΟΣ ΔΗΜΗΤΡΙΟΥ ΕΚ ΚΡΗΤΗΣ ΕΙΣ ΤΗΝ ΓΗΝ ΤΩΝ ΠΑΤΕΡΩΝ ΑΥΤΟΥ"),
    dict(vol=4, red=87, cap="1 Maccabees x. 88-xi. 20", first="1Ma 10:88", mid=True, full=975, read="ΙΩΝΑΘΑΝ ΚΑΙ ΑΠΕΣΤΕΙΛΕΝ ΑΥΤΩ ΠΟΡΠΗΝ ΧΡΥΣΗΝ ΩΣ ΕΘΟΣ ΕΣΤΙΝ ΔΙΔΟΣΘΑΙ ΤΟΙΣ ΣΥΓΓΕΝΕΣΙΝ"),
    dict(vol=4, red=88, cap="1 Maccabees xi. 20-xi. 38", first="1Ma 11:20", mid=True, full=976, read="ΤΟΥ ΕΚΠΟΛΕΜΗΣΑΙ ΤΗΝ ΑΚΡΑΝ ΤΗΝ ΕΝ ΙΛΗΜ ΚΑΙ ΕΠΟΙΗΣΕΝ ΕΠ ΑΥΤΗΝ ΜΗΧΑΝΑΣ ΠΟΛΛΑΣ"),
    dict(vol=4, red=89, cap="1 Maccabees xi. 38-xi. 57", first="1Ma 11:38", mid=True, full=977, read="ΠΑΤΕΡΩΝ ΤΡΥΦΩΝ ΔΕ ΗΝ ΤΩΝ ΠΑΡΑ ΑΛΕΞΑΝΔΡΟΥ ΤΟ ΠΡΟΤΕΡΟΝ"),
    dict(vol=4, red=90, cap="1 Maccabees xi. 57-xii. 4", first="1Ma 11:57", mid=True, full=978, read="ΚΑΙ ΚΑΘΙΣΤΗΜΙ ΣΕ ΕΠΙ ΤΩΝ ΤΕΣΣΑΡΩΝ ΝΟΜΩΝ ΚΑΙ ΕΙΝΑΙ ΣΕ ΤΩΝ ΦΙΛΩΝ ΤΟΥ ΒΑΣΙΛΕΩΣ"),
    dict(vol=4, red=91, cap="1 Maccabees xii. 4-xii. 27", first="1Ma 12:4", mid=True, full=979, read="ΠΡΟΠΕΜΠΕΙΝ ΑΥΤΟΥΣ ΕΙΣ ΓΗΝ ΙΟΥΔΑ ΜΕΤ ΕΙΡΗΝΗΣ ΚΑΙ ΤΟΥΤΟ ΑΝΤΙΓΡΑΦΟΝ ΤΩΝ ΕΠΙΣΤΟΛΩΝ"),
    dict(vol=4, red=92, cap="1 Maccabees xii. 27-xii. 48", first="1Ma 12:27", mid=True, full=980, read="ΤΟΙΣ ΟΠΛΟΙΣ ΕΤΟΙΜΑΖΕΣΘΑΙ ΕΙΣ ΠΟΛΕΜΟΝ ΔΙΑ ΟΛΗΣ ΤΗΣ ΝΥΚΤΟΣ"),
    dict(vol=4, red=93, cap="1 Maccabees xii. 48-xiii. 18", first="1Ma 12:48", mid=True, full=981, read="ΚΑΙ ΣΥΝΕΛΑΒΟΝ ΑΥΤΟΝ ΚΑΙ ΠΑΝΤΑΣ ΤΟΥΣ ΣΥΝΕΙΣΕΛΘΟΝΤΑΣ ΜΕΤ ΑΥΤΟΥ ΑΠΕΚΤΕΙΝΑΝ ΕΝ ΡΟΜΦΑΙΑ"),
    dict(vol=4, red=94, cap="1 Maccabees xiii. 19-xiii. 42", first="1Ma 13:19", mid=False, full=982, read="ΚΑΙ ΑΠΕΣΤΕΙΛΕΝ ΤΑ ΠΑΙΔΑΡΙΑ ΚΑΙ ΤΑ ΕΚΑΤΟΝ ΤΑΛΑΝΤΑ"),
    dict(vol=4, red=95, cap="1 Maccabees xiii. 42-xiv. 8", first="1Ma 13:42", mid=True, full=983, read="ΕΤΟΥΣ ΠΡΩΤΟΥ ΕΠΙ ΣΙΜΩΝΟΣ ΑΡΧΙΕΡΕΩΣ ΜΕΓΑΛΟΥ ΚΑΙ ΣΤΡΑΤΗΓΟΥ ΚΑΙ ΗΓΟΥΜΕΝΟΥ ΙΟΥΔΑΙΩΝ"),
    dict(vol=4, red=96, cap="1 Maccabees xiv. 9-xiv. 29", first="1Ma 14:9", mid=False, full=984, read="ΠΡΕΣΒΥΤΕΡΟΙ ΕΝ ΤΑΙΣ ΠΛΑΤΕΙΑΙΣ ΕΚΑΘΗΝΤΟ ΠΑΝΤΕΣ ΠΕΡΙ ΑΓΑΘΩΝ ΕΚΟΙΝΟΛΟΓΟΥΝΤΟ"),
    dict(vol=4, red=97, cap="1 Maccabees xiv. 29-xiv. 47", first="1Ma 14:29", mid=True, full=985, read="ΕΔΟΞΑΣΑΝ ΤΟ ΕΘΝΟΣ ΑΥΤΩΝ ΚΑΙ ΗΘΡΟΙΣΕΝ ΙΩΝΑΘΑΝ ΤΟ ΕΘΝΟΣ ΑΥΤΩΝ"),
    dict(vol=4, red=98, cap="1 Maccabees xiv. 47-xv. 21", first="1Ma 14:47", mid=True, full=986, read="ΠΡΟΣΤΑΤΗΣΑΙ ΠΑΝΤΩΝ ΚΑΙ ΤΗΝ ΓΡΑΦΗΝ ΤΑΥΤΗΝ ΕΙΠΑΝ ΘΕΣΘΑΙ ΕΝ ΔΕΛΤΟΙΣ ΧΑΛΚΑΙΣ"),
    dict(vol=4, red=99, cap="1 Maccabees xv. 21-xv. 40", first="1Ma 15:21", mid=True, full=987, read="ΟΠΩΣ ΕΚΔΙΚΗΣΗ ΑΥΤΟΥΣ ΚΑΤΑ ΤΟΝ ΝΟΜΟΝ ΑΥΤΩΝ ΚΑΙ ΤΑΥΤΑ ΕΓΡΑΨΕΝ ΔΗΜΗΤΡΙΩ ΤΩ ΒΑΣΙΛΕΙ"),
    dict(vol=4, red=100, cap="1 Maccabees xv. 40-xvi. 16", first="1Ma 15:40", mid=True, full=988, read="ΕΙΣ ΙΑΜΝΕΙΑΝ ΚΑΙ ΗΡΞΑΤΟ ΤΟΥ ΕΡΕΘΙΖΕΙΝ ΤΟΝ ΛΑΟΝ ΚΑΙ ΕΜΒΑΤΕΥΕΙΝ ΕΙΣ ΤΗΝ ΙΟΥΔΑΙΑΝ"),
    dict(vol=4, red=101, cap="1 Maccabees xvi. 16-xvi. 24 [end], 2 Maccabees i. 1-i. 11", first="1Ma 16:16", mid=True, full=989, read="ΚΑΙ ΑΠΕΚΤΕΙΝΑΝ ΑΥΤΟΝ ΚΑΙ ΤΟΥΣ ΔΥΟ ΥΙΟΥΣ ΑΥΤΟΥ ΚΑΙ ΤΙΝΑΣ ΤΩΝ ΠΑΙΔΑΡΙΩΝ ΑΥΤΟΥ"),
    dict(vol=4, red=102, cap="2 Maccabees i. 11-i. 32", first="2Ma 1:11", mid=True, full=990, read="ΕΥΧΑΡΙΣΤΟΥΜΕΝ ΑΥΤΩ ΩΣ ΑΝ ΠΡΟΣ ΒΑΣΙΛΕΑ ΠΑΡΑΤΑΣΣΟΜΕΝΟΙ"),
    dict(vol=4, red=103, cap="2 Maccabees i. 32-ii. 18", first="2Ma 1:32", mid=True, full=991, read="ΤΟΥ ΔΕ ΑΠΟ ΤΟΥ ΘΥΣΙΑΣΤΗΡΙΟΥ ΑΝΤΙΛΑΜΨΑΝΤΟΣ ΦΩΤΟΣ"),
    dict(vol=4, red=104, cap="2 Maccabees ii. 18-iii. 5", first="2Ma 2:18", mid=True, full=992, read="ΕΞΕΙΛΑΤΟ ΓΑΡ ΗΜΑΣ ΕΚ ΜΕΓΑΛΩΝ ΚΑΚΩΝ ΚΑΙ ΤΟΝ ΤΟΠΟΝ ΕΚΑΘΑΡΙΣΕΝ"),
    dict(vol=4, red=105, cap="2 Maccabees iii. 5-iii. 24", first="2Ma 3:5", mid=True, full=993, read="ΚΑΙ ΦΟΙΝΙΚΗΣ ΣΤΡΑΤΗΓΟΝ ΚΑΙ ΠΡΟΣΗΓΓΕΙΛΕΝ ΠΕΡΙ ΤΟΥ ΧΡΗΜΑΤΩΝ ΑΜΥΘΗΤΩΝ ΓΕΜΕΙΝ"),
    dict(vol=4, red=106, cap="2 Maccabees iii. 24-iv. 2", first="2Ma 3:24", mid=True, full=994, read="Ο ΤΩΝ ΠΝΕΥΜΑΤΩΝ ΚΑΙ ΠΑΣΗΣ ΕΞΟΥΣΙΑΣ ΔΥΝΑΣΤΗΣ ΕΠΙΦΑΝΙΑΝ ΜΕΓΑΛΗΝ ΕΠΟΙΗΣΕΝ"),
    dict(vol=4, red=107, cap="2 Maccabees iv. 2-iv. 21", first="2Ma 4:2", mid=True, full=995, read="ΚΑΙ ΤΟΝ ΚΗΔΕΜΟΝΑ ΤΩΝ ΟΜΟΕΘΝΩΝ ΚΑΙ ΖΗΛΩΤΗΝ ΤΩΝ ΝΟΜΩΝ ΕΠΙΒΟΥΛΟΝ ΤΩΝ ΠΡΑΓΜΑΤΩΝ"),
    dict(vol=4, red=108, cap="2 Maccabees iv. 21-iv. 39", first="2Ma 4:21", mid=True, full=996, read="ΕΙΣ ΙΟΠΠΗΝ ΠΑΡΑΓΕΝΟΜΕΝΟΣ ΚΑΤΗΝΤΗΣΕΝ ΕΙΣ ΙΕΡΟΣΟΛΥΜΑ"),
    dict(vol=4, red=109, cap="2 Maccabees iv. 39-v. 6", first="2Ma 4:39", mid=True, full=997, read="ΣΥΛΗΜΑΤΩΝ ΚΑΤΑ ΤΗΝ ΠΟΛΙΝ ΥΠΟ ΤΟΥ ΛΥΣΙΜΑΧΟΥ ΜΕΤΑ ΤΗΣ ΤΟΥ ΜΕΝΕΛΑΟΥ ΓΝΩΜΗΣ"),
    dict(vol=4, red=110, cap="2 Maccabees v. 6-v. 24", first="2Ma 5:6", mid=True, full=998, read="ΠΟΛΕΜΙΩΝ ΚΑΙ ΟΥΚ ΟΜΟΕΘΝΩΝ ΤΡΟΠΑΙΑ ΚΑΤΑΒΑΛΛΕΣΘΑΙ ΤΗΣ ΜΕΝ ΑΡΧΗΣ ΟΥΚ ΕΚΡΑΤΗΣΕΝ"),
    dict(vol=4, red=111, cap="2 Maccabees v. 24-vi. 15", first="2Ma 5:24", mid=True, full=999, read="ΤΕΥΜΑΤΟΣ ΔΙΣΜΥΡΙΟΥΣ ΔΕ ΤΟΙΣ ΔΙΣΧΙΛΙΟΙΣ ΠΡΟΣΤΑΞΑΣ ΤΟΥΣ ΕΝ ΗΛΙΚΙΑ ΠΑΝΤΑΣ ΚΑΤΑΣΦΑΞΑΙ"),
    dict(vol=4, red=112, cap="2 Maccabees vi. 15-vii. 1", first="2Ma 6:15", mid=True, full=1000, read="ΥΣΤΕΡΟΝ ΗΜΑΣ ΕΚΔΙΚΑ ΔΙΟΠΕΡ ΟΥΔΕ ΠΟΤΕ ΜΕΝ ΤΟΝ ΕΛΕΟΝ ΑΦ ΗΜΩΝ ΑΦΙΣΤΗΣΙΝ"),
    dict(vol=4, red=113, cap="2 Maccabees vii. 1-vii. 21", first="2Ma 7:1", mid=True, full=1001, read="ΡΑΙΣ ΑΙΚΙΖΟΜΕΝΟΥΣ ΕΙΣ ΔΕ ΑΥΤΩΝ ΓΕΝΟΜΕΝΟΣ Ο ΠΡΟΗΓΟΡΟΣ"),
    dict(vol=4, red=114, cap="2 Maccabees vii. 21-viii. 1", first="2Ma 7:21", mid=True, full=1002, read="ΘΥΜΩ ΔΙΕΓΕΙΡΑΣΑ ΛΕΓΟΥΣΑ ΠΡΟΣ ΑΥΤΟΥΣ ΟΥΚ ΟΙΔ ΟΠΩΣ ΕΙΣ ΤΗΝ ΕΜΗΝ ΕΦΑΝΗΤΕ ΚΟΙΛΙΑΝ"),
    dict(vol=4, red=115, cap="2 Maccabees viii. 1-viii. 18", first="2Ma 8:1", mid=True, full=1003, read="ΣΥΝ ΑΥΤΩ ΠΑΡΕΙΣΠΟΡΕΥΟΜΕΝΟΙ ΛΕΛΗΘΟΤΩΣ ΕΙΣ ΤΑΣ ΚΩΜΑΣ ΠΡΟΣΕΚΑΛΟΥΝΤΟ ΤΟΥΣ ΣΥΓΓΕΝΕΙΣ"),
    dict(vol=4, red=116, cap="2 Maccabees viii. 18-viii. 35", first="2Ma 8:18", mid=True, full=1004, read="ΗΜΕΙΣ ΔΕ ΕΠΙ ΤΩ ΠΑΝΤΟΚΡΑΤΟΡΙ ΘΩ ΔΥΝΑΜΕΝΩ ΚΑΙ ΤΟΥΣ ΕΡΧΟΜΕΝΟΥΣ ΕΦ ΗΜΑΣ"),
    dict(vol=4, red=117, cap="2 Maccabees viii. 35-ix. 13", first="2Ma 8:35", mid=True, full=1005, read="ΤΗΝ ΔΟΞΙΚΗΝ ΑΠΟΘΕΜΕΝΟΣ ΕΣΘΗΤΑ ΔΙΑ ΤΗΣ ΜΕΣΟΓΕΙΟΥ ΔΡΑΠΕΤΟΥ ΤΡΟΠΟΝ"),
    dict(vol=4, red=118, cap="2 Maccabees ix. 14-x. 3", first="2Ma 9:14", mid=False, full=1006, read="ΤΗΝ ΜΕΝ ΑΓΙΑΝ ΠΟΛΙΝ ΗΝ ΣΠΕΥΔΩΝ ΠΑΡΕΓΕΙΝΕΤΟ ΙΣΟΠΕΔΟΝ ΠΟΙΗΣΑΙ"),
    dict(vol=4, red=119, cap="2 Maccabees x. 3-x. 21", first="2Ma 10:3", mid=True, full=1007, read="ΘΥΣΙΑ ΜΕΤΑ ΔΙΕΤΗ ΧΡΟΝΟΝ ΚΑΙ ΘΥΜΙΑΜΑ ΚΑΙ ΛΥΧΝΟΥΣ ΚΑΙ ΤΩΝ ΑΡΤΩΝ ΤΗΝ ΠΡΟΘΕΣΙΝ"),
    dict(vol=4, red=120, cap="2 Maccabees x. 21-x. 38", first="2Ma 10:21", mid=True, full=1008, read="ΣΥΝΑΓΑΓΩΝ ΤΟΥΣ ΗΓΟΥΜΕΝΟΥΣ ΤΟΥ ΛΑΟΥ ΚΑΤΗΓΟΡΗΣΕΝ ΩΣ ΑΡΓΥΡΙΟΥ ΠΕΠΡΑΚΑΝ"),
    dict(vol=4, red=121, cap="2 Maccabees x. 38-xi. 19", first="2Ma 10:38", mid=True, full=1009, read="ΔΙΔΟΝΤΙ ΜΕΤ ΟΛΙΓΟΝ ΔΕ ΠΑΝΤΕΛΩΣ ΧΡΟΝΙΣΚΟΝ ΛΥΣΙΑΣ ΕΠΙΤΡΟΠΟΣ ΤΟΥ ΒΑΣΙΛΕΩΣ"),
    dict(vol=4, red=122, cap="2 Maccabees xi. 20-xii. 4", first="2Ma 11:20", mid=False, full=1010, read="ΥΠΕΡ ΔΕ ΤΟΥΤΩΝ ΚΑΤΑ ΜΕΡΟΣ ΕΝΤΕΤΑΛΜΑΙ ΤΟΥΤΟΙΣ ΤΕ ΚΑΙ ΤΟΙΣ ΠΑΡ ΕΜΟΥ ΔΙΑΛΕΧΘΗΝΑΙ ΥΜΙΝ"),
    dict(vol=4, red=123, cap="2 Maccabees xii. 4-xii. 21", first="2Ma 12:4", mid=True, full=1011, read="ΨΗΦΙΣΜΑ ΚΑΙ ΤΟΥΤΩΝ ΕΠΙΔΕΞΑΜΕΝΩΝ ΩΣ ΑΝ ΕΙΡΗΝΕΥΕΙΝ ΘΕΛΟΝΤΩΝ"),
    dict(vol=4, red=124, cap="2 Maccabees xii. 21-xii. 39", first="2Ma 12:21", mid=True, full=1012, read="ΚΑΙ ΤΗΝ ΑΛΛΗΝ ΑΠΟΣΚΕΥΗΝ ΕΙΣ ΤΟ ΛΕΓΟΜΕΝΟΝ ΚΑΡΝΙΟΝ ΗΝ ΓΑΡ ΔΥΣΠΟΛΙΟΡΚΗΤΟΝ"),
    dict(vol=4, red=125, cap="2 Maccabees xii. 39-xiii. 11", first="2Ma 12:39", mid=True, full=1013, read="ΑΠΟΚΑΤΑΣΤΗΣΑΙ ΕΙΣ ΤΟΥΣ ΠΑΤΡΩΟΥΣ ΤΑΦΟΥΣ ΕΥΡΟΝ ΔΕ ΕΚΑΣΤΟΥ ΤΩΝ ΤΕΘΝΗΚΟΤΩΝ"),
    dict(vol=4, red=126, cap="2 Maccabees xiii. 12-xiv. 4", first="2Ma 13:12", mid=False, full=1014, read="ΠΑΝΤΩΝ ΔΕ ΤΟ ΑΥΤΟ ΠΟΙΗΣΑΝΤΩΝ ΚΑΙ ΚΑΤΑΞΙΩΣΑΝΤΩΝ ΤΟΝ ΕΛΕΗΜΟΝΑ ΚΝ"),
    dict(vol=4, red=127, cap="2 Maccabees xiv. 4-xiv. 23", first="2Ma 14:4", mid=True, full=1015, read="ΔΗΜΗΤΡΙΟΝ ΩΣ ΠΡΩΤΩ ΚΑΙ ΕΚΑΤΟΣΤΩ ΚΑΙ ΠΕΝΤΗΚΟΣΤΩ ΕΤΕΙ"),
    dict(vol=4, red=128, cap="2 Maccabees xiv. 23-xiv. 43", first="2Ma 14:23", mid=True, full=1016, read="ΟΥΘΕΝ ΑΤΟΠΟΝ ΤΟΥΣ ΔΕ ΣΥΝΑΧΘΕΝΤΑΣ ΑΓΕΛΑΙΟΥΣ ΟΧΛΟΥΣ ΑΠΕΛΥΣΕΝ"),
    dict(vol=4, red=129, cap="2 Maccabees xiv. 43-xv. 16", first="2Ma 14:43", mid=True, full=1017, read="ΕΣΩ ΤΩΝ ΘΥΡΩΜΑΤΩΝ ΕΙΣΒΙΑΖΟΜΕΝΩΝ ΑΝΑΔΡΑΜΩΝ ΓΕΝΝΑΙΩΣ ΕΠΙ ΤΟ ΤΕΙΧΟΣ ΚΑΤΕΚΡΗΜΝΙΣΕΝ ΕΑΥΤΟΝ"),
    dict(vol=4, red=130, cap="2 Maccabees xv. 16-xv. 35", first="2Ma 15:16", mid=True, full=1018, read="ΥΠΕΝΑΝΤΙΟΥΣ ΠΑΡΑΚΛΗΘΕΝΤΕΣ ΔΕ ΤΟΙΣ ΙΟΥΔΟΥ ΛΟΓΟΙΣ ΠΑΝΥ ΚΑΛΟΙΣ"),
    dict(vol=4, red=131, cap="2 Maccabees xv. 35-xv. 39 [end], 3 Maccabees i. 1-i. 7", first="2Ma 15:35", mid=True, full=1019, read="ΠΡΟΤΟΜΗΝ ΕΚ ΤΗΣ ΑΚΡΑΣ ΕΠΙΔΗΛΟΝ ΠΑΣΙΝ ΚΑΙ ΦΑΝΕΡΟΝ ΤΗΣ ΤΟΥ ΚΥ ΒΟΗΘΕΙΑΣ ΣΗΜΕΙΟΝ"),
    dict(vol=4, red=132, cap="3 Maccabees i. 8-i. 26", first="3Ma 1:8", mid=False, full=1020, read="ΤΩΝ ΔΕ ΙΟΥΔΑΙΩΝ ΔΙΑΠΕΜΨΑΜΕΝΩΝ ΠΡΟΣ ΑΥΤΟΝ ΑΠΟ ΤΗΣ ΓΕΡΟΥΣΙΑΣ ΚΑΙ ΤΩΝ ΠΡΕΣΒΥΤΕΡΩΝ"),
    dict(vol=4, red=133, cap="3 Maccabees i. 27-ii. 18", first="3Ma 1:27", mid=False, full=1021, read="ΤΑΥΤΑ ΟΥΝ ΚΑΙ ΟΙ ΠΕΡΙ ΑΥΤΟΝ ΟΝΤΕΣ ΘΕΩΡΟΥΝΤΕΣ ΕΤΡΑΠΗΣΑΝ ΕΙΣ ΤΟ ΣΥΝ ΤΟΙΣ ΗΜΕΤΕΡΟΙΣ"),
    dict(vol=4, red=134, cap="3 Maccabees ii. 19-iii. 1", first="3Ma 2:19", mid=False, full=1022, read="ΑΠΑΛΕΙΨΟΝ ΤΑΣ ΑΜΑΡΤΙΑΣ ΗΜΩΝ ΚΑΙ ΔΙΑΣΚΕΔΑΣΟΝ ΤΑΣ ΑΜΠΛΑΚΙΑΣ ΗΜΩΝ"),
    dict(vol=4, red=135, cap="3 Maccabees iii. 2-iii. 19", first="3Ma 3:2", mid=False, full=1023, read="ΤΟΥΤΩΝ ΔΕ ΟΙΚΟΝΟΜΟΥΜΕΝΩΝ ΦΗΜΗ ΔΥΣΜΕΝΗΣ ΕΞΗΧΕΙΤΟ ΚΑΤΑ ΤΟΥ ΓΕΝΟΥΣ ΑΝΟΙΣ ΣΥΜΦΡΟΝΟΥΣΙΝ"),
    dict(vol=4, red=136, cap="3 Maccabees iii. 20-iv. 4", first="3Ma 3:20", mid=False, full=1024, read="ΗΜΕΙΣ ΔΕ ΤΗ ΤΟΥΤΩΝ ΑΝΟΙΑ ΠΕΡΙΕΝΕΧΘΕΝΤΕΣ ΚΑΙ ΜΕΤΑ ΝΙΚΗΣ"),
    dict(vol=4, red=137, cap="3 Maccabees iv. 5-iv. 18", first="3Ma 4:5", mid=False, full=1025, read="ΗΓΕΤΟ ΓΑΡ ΓΕΡΟΝΤΩΝ ΠΛΗΘΟΣ ΠΟΛΙΑ ΠΕΠΥΚΑΣΜΕΝΩΝ"),
    dict(vol=4, red=138, cap="3 Maccabees iv. 19-v. 18", first="3Ma 4:19", mid=False, full=1026, read="ΑΠΕΙΛΗΣΑΝΤΟΣ ΔΕ ΑΥΤΟΙΣ ΣΚΛΗΡΟΤΕΡΟΝ ΩΣ ΔΕΔΩΡΟΚΟΠΗΜΕΝΟΙΣ"),
    dict(vol=4, red=139, cap="3 Maccabees v. 18-v. 39", first="3Ma 5:18", mid=True, full=1027, read="ΜΕΤΑ ΠΙΚΡΙΑΣ ΑΠΕΙΛΗΣ ΕΠΥΝΘΑΝΕΤΟ ΤΙΝΟΣ ΕΝΕΚΕΝ ΑΙΤΙΑΣ"),
    dict(vol=4, red=140, cap="3 Maccabees v. 39-vi. 4", first="3Ma 5:39", mid=True, full=1028, read="ΠΡΟΣΕΦΕΡΟΝΤΟ ΤΑΔΕ ΒΑΣΙΛΕΥ ΜΕΧΡΙ ΤΙΝΟΣ ΩΣ ΗΜΑΣ ΔΙΑΠΕΙΡΑΖΕΙΣ"),
    dict(vol=4, red=141, cap="3 Maccabees vi. 4-vi. 24", first="3Ma 6:4", mid=True, full=1029, read="ΦΕΓΓΟΣ ΕΠΙΦΑΝΑΣ ΕΛΕΟΥΣ ΙΣΡΑΗΛ ΓΕΝΕΙ ΣΥ ΤΟΝ ΑΝΑΡΙΘΜΗΤΟΙΣ ΔΥΝΑΜΕΣΙ"),
    dict(vol=4, red=142, cap="3 Maccabees vi. 24-vi. 41", first="3Ma 6:24", mid=True, full=1030, read="ΑΥΤΟΝ ΤΟΝ ΥΜΩΝ ΕΥΕΡΓΕΤΗΝ ΕΠΙΧΕΙΡΕΙΤΕ ΤΗΣ ΑΡΧΗΣ"),
    dict(vol=4, red=143, cap="3 Maccabees vi. 41-vii. 16", first="3Ma 6:41", mid=True, full=1031, read="ΠΡΟΣ ΤΟΥΣ ΚΑΤΑ ΠΟΛΙΝ ΣΤΡΑΤΗΓΟΥΣ ΜΕΓΑΛΟΨΥΧΩΣ ΤΗΝ ΕΚΤΕΝΙΑΝ ΕΧΟΥΣΑΝ"),
    dict(vol=4, red=144, cap="3 Maccabees vii. 16-vii. 23 [end], 4 Maccabees i. 1-i. 11", first="3Ma 7:16", mid=True, full=1032, read="ΤΟΙΣ ΑΝΘΕΣΙΝ ΚΑΤΕΣΤΕΜΜΕΝΟΙ ΜΕΤ ΕΥΦΡΟΣΥΝΗΣ ΚΑΙ ΒΟΗΣ"),
    dict(vol=4, red=145, cap="4 Maccabees i. 11-i. 35", first="4Ma 1:11", mid=True, full=1033, read="ΕΠΙ ΤΗ ΑΝΔΡΙΑ ΚΑΙ ΤΗ ΥΠΟΜΟΝΗ ΑΛΛΑ ΚΑΙ ΥΠΟ ΤΩΝ ΑΙΚΙΣΑΜΕΝΩΝ"),
    dict(vol=4, red=146, cap="4 Maccabees ii. 1-ii. 24", first="4Ma 2:1", mid=False, full=1034, read="ΚΑΙ ΤΙ ΘΑΥΜΑΣΤΟΝ ΕΙ ΑΙ ΤΗΣ ΨΥΧΗΣ ΕΠΙΘΥΜΙΑΙ"),
    dict(vol=4, red=147, cap="4 Maccabees iii. 1-iv. 3", first="4Ma 3:1", mid=False, full=1035, read="ΕΣΤΙ ΔΕ ΚΟΜΙΔΗ ΓΕΛΟΙΟΣ Ο ΛΟΓΙΣΜΟΣ ΟΥ ΓΑΡ ΤΩΝ ΕΑΥΤΟΥ ΠΑΘΩΝ"),
    dict(vol=4, red=148, cap="4 Maccabees iv. 3-iv. 26", first="4Ma 4:3", mid=True, full=1036, read="ΤΩ ΒΑΣΙΛΕΙ ΤΟΥΤΩΝ ΕΚΑΣΤΑ ΓΝΟΥΣ Ο ΑΠΟΛΛΩΝΙΟΣ ΤΟΝ ΜΕΝ ΣΙΜΩΝΑ ΤΗΣ ΕΙΣ ΤΟΝ ΒΑΣΙΛΕΑ"),
    dict(vol=4, red=149, cap="4 Maccabees iv. 26-v. 23", first="4Ma 4:26", mid=True, full=1037, read="ΒΑΣΑΝΩΝ ΕΝΑ ΕΚΑΣΤΟΝ ΤΟΥ ΓΕΝΟΥΣ ΗΝΑΓΚΑΖΕΝ ΜΙΑΡΩΝ ΑΠΟΓΕΥΟΜΕΝΟΥΣ ΤΡΟΦΩΝ"),
    dict(vol=4, red=150, cap="4 Maccabees v. 23-vi. 14", first="4Ma 5:23", mid=True, full=1038, read="ΥΠΟΜΕΝΕΙΝ ΚΑΙ ΔΙΚΑΙΟΣΥΝΗΝ ΠΑΙΔΕΥΕΙ ΩΣΤΕ ΔΙΑ ΠΑΝΤΩΝ ΤΩΝ ΗΘΩΝ ΙΣΟΝΟΜΕΙΝ"),
    dict(vol=4, red=151, cap="4 Maccabees vi. 15-vii. 5", first="4Ma 6:15", mid=False, full=1039, read="ΗΜΕΙΣ ΜΕΝ ΤΩΝ ΗΨΗΜΕΝΩΝ ΒΡΩΜΑΤΩΝ ΠΑΡΑΘΗΣΟΜΕΝ ΣΥ ΔΕ ΥΠΟΚΡΙΝΟΜΕΝΟΣ ΤΩΝ ΥΕΙΩΝ"),
    dict(vol=4, red=152, cap="4 Maccabees vii. 5-viii. 5", first="4Ma 7:5", mid=True, full=1040, read="ΤΟΥΣ ΜΑΙΝΟΜΕΝΟΥΣ ΤΩΝ ΠΑΘΩΝ ΚΛΥΔΩΝΑΣ Ω ΑΞΙΕ ΤΗΣ ΙΕΡΩΣΥΝΗΣ ΙΕΡΕΥ"),
    dict(vol=4, red=153, cap="4 Maccabees viii. 5-viii. 29", first="4Ma 8:5", mid=True, full=1041, read="ΟΥ ΜΟΝΟΝ ΣΥΜΒΟΥΛΕΥΩ ΜΗ ΜΑΝΗΝΑΙ ΤΗΝ ΑΥΤΗΝ ΤΩ ΠΡΟΒΑΣΑΝΙΣΘΕΝΤΙ ΓΕΡΟΝΤΙ ΜΑΝΙΑΝ"),
    dict(vol=4, red=154, cap="4 Maccabees ix. 1-ix. 24", first="4Ma 9:1", mid=False, full=1042, read="ΤΙ ΜΕΛΛΕΙΣ Ω ΤΥΡΑΝΝΕ ΕΤΟΙΜΟΙ ΓΑΡ ΕΣΜΕΝ ΑΠΟΘΝΗΣΚΕΙΝ Η ΠΑΡΑΒΑΙΝΕΙΝ ΤΑΣ ΠΑΤΡΙΟΥΣ ΗΜΩΝ ΕΝΤΟΛΑΣ"),
    dict(vol=4, red=155, cap="4 Maccabees ix. 25-x. 17", first="4Ma 9:25", mid=False, full=1043, read="ΚΑΙ ΤΑΥΤΑ ΕΙΠΩΝ Ο ΙΕΡΟΠΡΕΠΗΣ ΝΕΑΝΙΑΣ ΑΠΕΡΡΗΞΕΝ ΤΗΝ ΨΥΧΗΝ"),
    dict(vol=4, red=156, cap="4 Maccabees x. 17-xii. 1", first="4Ma 10:17", mid=True, full=1044, read="ΤΗΝ ΓΛΩΤΤΑΝ ΑΥΤΟΥ ΕΚΤΕΜΕΙΝ Ο ΔΕ ΕΦΗ ΚΑΝ ΑΦΕΛΗΣ ΤΟ ΤΗΣ ΦΩΝΗΣ ΟΡΓΑΝΟΝ"),
    dict(vol=4, red=157, cap="4 Maccabees xii. 1-xiii. 9", first="4Ma 12:1", mid=True, full=1045, read="ΚΑΤΑΒΛΗΘΕΙΣ ΕΙΣ ΛΕΒΗΤΑ Ο ΕΒΔΟΜΟΣ ΠΑΡΕΓΕΙΝΕΤΟ ΠΑΝΤΩΝ ΝΕΩΤΕΡΟΣ"),
    dict(vol=4, red=158, cap="4 Maccabees xiii. 9-xiv. 6", first="4Ma 13:9", mid=True, full=1046, read="ΟΙ ΤΗΣ ΙΣΟΠΑΛΙΔΟΣ ΚΑΜΙΝΟΥ ΚΑΤΕΦΡΟΝΗΣΑΝ ΜΗ ΔΕΙΛΑΝΔΡΗΣΩΜΕΝ ΠΡΟΣ ΤΗΝ ΤΗΣ ΕΥΣΕΒΕΙΑΣ ΑΠΟΔΕΙΞΙΝ"),
    dict(vol=4, red=159, cap="4 Maccabees xiv. 7-xv. 10", first="4Ma 14:7", mid=False, full=1047, read="Ω ΠΑΝΑΓΙΑ ΣΥΜΦΩΝΩΝ ΑΔΕΛΦΩΝ ΕΒΔΟΜΑΣ ΚΑΘΑΠΕΡ ΓΑΡ ΕΠΤΑ ΤΗΣ ΚΟΣΜΟΠΟΙΙΑΣ ΗΜΕΡΑΙ"),
    dict(vol=4, red=160, cap="4 Maccabees xv. 10-xvi. 1", first="4Ma 15:10", mid=True, full=1048, read="ΚΑΙ ΦΙΛΟΜΗΤΟΡΕΣ ΟΥΤΩΣ ΩΣΤΕ ΚΑΙ ΜΕΧΡΙ ΘΑΝΑΤΟΥ ΤΑ ΝΟΜΙΜΑ"),
    dict(vol=4, red=161, cap="4 Maccabees xvi. 2-xvii. 1", first="4Ma 16:2", mid=False, full=1049, read="ΑΠΕΔΕΙΞΑ ΟΥΝ ΟΤΙ ΟΥ ΜΟΝΟΝ ΤΩΝ ΠΑΘΩΝ ΑΝΔΡΕΣ ΕΠΕΚΡΑΤΗΣΑΝ ΑΛΛΑ ΚΑΙ ΓΥΝΗ ΤΩΝ ΜΕΓΙΣΤΩΝ ΒΑΣΑΝΩΝ ΥΠΕΡΕΦΡΟΝΗΣΕΝ"),
    dict(vol=4, red=162, cap="4 Maccabees xvii. 2-xviii. 5", first="4Ma 17:2", mid=False, full=1050, read="Ω ΜΗΤΗΡ ΣΥΝ ΕΠΤΑ ΠΑΙΣΙΝ ΚΑΤΑΛΥΣΑΣΑ ΤΗΝ ΤΟΥ ΤΥΡΑΝΝΟΥ ΒΙΑΝ"),
    dict(vol=4, red=163, cap="4 Maccabees xviii. 5-xviii. 24 [end]", first="4Ma 18:5", mid=True, full=1051, read="ΑΛΛΟΦΥΛΗΣΑΙ ΚΑΙ ΤΩΝ ΠΑΤΡΙΩΝ ΕΘΩΝ ΕΚΔΙΑΙΤΗΘΗΝΑΙ", last="4Ma 18:24", note="the opening lines of the column are faint on the plate"),
]

# Where A breaks off in Genesis (Swete marks the break and the resumption; the
# lower part of fol. 8 is torn away, checked on the plates of fol. 8r and 8v).
# Word ids of Swete's begin/break signs: words strictly between are not in A.
A_LACUNAE = [(7229, 7299), (7466, 7553), (7715, 7785), (7946, 8028)]
# Swete's text is that of A up to this word id (Gen. 46:28 "...καθ' Ἡρώων"), then B.
A_TEXT_END_WORD = 30073

MS_VOLDESC = {"Royal MS 1 D. V": "vol. I: Genesis-2 Chronicles", "Royal MS 1 D. VI": "vol. II: Hosea-4 Maccabees",
              "Royal MS 1 D. VII": "vol. III: Psalms-Sirach"}
# Books whose base text in Swete is Codex Alexandrinus (greek_desc override)
_MACC = ("Swete's edition, which in the books of Maccabees prints the text of Codex Alexandrinus itself (Codex Vaticanus does not contain these books), with the readings of other manuscripts in his apparatus. Swete adds accents, breathings and punctuation and expands the abbreviated sacred names, so the plate shows the same text in unaccented capitals.")
A_BASE_BOOKS = {"1Ma": _MACC, "2Ma": _MACC, "3Ma": _MACC, "4Ma": _MACC}
# Daniel with Susanna and Bel: Alexandrinus carries Theodotion's version, which Swete prints from B.
THEODOTION = ("Sut", "Dat", "Bet")
THEOD_DESC = ("Swete's edition of the Greek version of Daniel ascribed to Theodotion, which Codex Alexandrinus "
              "carries, as almost all Greek manuscripts do, in place of the older Septuagint version (Swete prints "
              "that older version, known from the Chigi manuscript, on facing pages; it is not used here). Swete's "
              "text of Theodotion is that of Codex Vaticanus (Vat. gr. 1209), with Alexandrinus' readings in his "
              "apparatus, so the Greek column is Vaticanus' text; where Alexandrinus differs, the plate shows what "
              "Alexandrinus reads. Brenton's English also translates Theodotion's version.")
# Notes printed in every entry of a book: code -> html
BOOK_NOTES = {
    "Sut": ("<p><strong>Place in the codex:</strong> as in Swete's edition, Susanna stands before Daniel 1 in Codex "
            "Alexandrinus; Daniel begins on the page on which Susanna ends.</p>"),
    "Bet": ("<p><strong>Place in the codex:</strong> Bel and the Dragon follows Daniel 12 in Codex Alexandrinus, "
            "beginning on the page on which Daniel ends.</p>"),
    "Est": ("<p><strong>The Greek additions:</strong> the Greek book of Esther has six passages that the Hebrew "
            "book lacks (often lettered A to F; in the Latin Bible they are gathered as 10:4-16:24). Swete prints "
            "them in their places in the story, inside the verses they follow (1:1, 3:13, 4:17, 5:1-2, 8:12 and "
            "10:3), marking their own verses with numbers in square brackets, and Brenton's English does the same. "
            "The captions of the 1936 facsimile name them by letter and by their Latin chapter and verse.</p>"),
    "Ezr": ("<p><strong>2 Esdras:</strong> the Septuagint gives Ezra and Nehemiah as one book, 2 Esdras (Esdras B); "
            "its chapters 1-10 are the book of Ezra, numbered here as in Ezra.</p>"),
    "Neh": ("<p><strong>2 Esdras:</strong> the Septuagint gives Ezra and Nehemiah as one book, 2 Esdras (Esdras B); "
            "its chapters 11-23 are the book of Nehemiah. This entry uses Nehemiah's chapter numbers, as the digital "
            "Swete text does (2 Esdras 11 = Nehemiah 1, and so on); the captions of the 1957 facsimile give both.</p>"),
    "Tob": ("<p><strong>Two Greek forms of Tobit:</strong> Tobit survives in a shorter and a longer Greek form. "
            "Codex Alexandrinus, like Codex Vaticanus, has the shorter form, which Swete prints from Vaticanus as "
            "his main text (he prints the longer form of Codex Sinaiticus beneath it; that form is not used here). "
            "Brenton's English also translates the shorter form.</p>"),
}
# Chapters with leaves lost from the codex: (code, chapter) -> sentence
LOST = {
    ("1Sa", 12): "a leaf of the codex is lost after fol. 167v (1 Kgdms 12:18-14:8); the facsimile marks the gap.",
    ("1Sa", 13): "a leaf of the codex is lost after fol. 167v (1 Kgdms 12:18-14:8); the facsimile marks the gap.",
    ("1Sa", 14): "a leaf of the codex is lost after fol. 167v (1 Kgdms 12:18-14:8); the facsimile marks the gap.",
}
GAP_NOTE_BOOKS = ("1Sa", "2Sa", "1Ki", "2Ki", "1Ch", "2Ch")
# Extra per-chapter notes (code, chapter) -> sentence(s)
CHAPTER_NOTES = {
    ("1Ki", 7): ("<strong>Order:</strong> Codex Alexandrinus gives the account of Solomon's palace (Swete 7:38-50) "
                 "before the bronze work for the temple (Swete 7:1-37), in the order of the Hebrew text; Swete follows "
                 "Codex Vaticanus. Each section links to the page that actually carries its verses."),
    ("1Ki", 20): ("<strong>Order:</strong> Codex Alexandrinus gives Swete's chapters 20 (Naboth's vineyard) and 21 (the "
                  "wars with the king of Syria) in the order of the Hebrew text, 21 before 20; Swete follows Codex "
                  "Vaticanus. Each section links to the page that actually carries its verses."),
    ("Dat", 3): ("<strong>The Prayer of Azariah and the Song of the Three:</strong> verses 24-90 of this chapter "
                  "are the prayer and the hymn sung in the furnace, part of the Greek book of Daniel. Swete's text "
                  "(Codex Vaticanus) has no verses numbered 67 and 68; according to Swete's apparatus, Codex "
                  "Alexandrinus has two more lines of the hymn after verse 66 (\u201cbless the Lord, cold and heat\u201d "
                  "and \u201cdews and snows\u201d); they have no Greek or English column here."),
    ("1Ki", 21): ("<strong>Order:</strong> Codex Alexandrinus gives Swete's chapters 20 (Naboth's vineyard) and 21 (the "
                  "wars with the king of Syria) in the order of the Hebrew text, 21 before 20; Swete follows Codex "
                  "Vaticanus. Each section links to the page that actually carries its verses."),
}

# Swete's digital text joins some verses that Brenton (and Swete's own page)
# divide: (book, chapter, verse, split-before text, new (chapter, verse) for the first part)
RESEGMENT = [
    ("Gen", 3, 1, "Ὁ δὲ ὄφις", (2, 25)),
    ("Gen", 6, 1, "Καὶ ἐγένετο ἡνίκα", (5, 32)),
]
# Verse ranges inside which the two texts divide or order the material
# differently; no section boundary may fall inside them (book, chapter, first, last).
NO_CUT = [("Gen", 31, 43, 55), ("Gen", 35, 20, 23), ("Gen", 47, 3, 7)]

NOMINA = {"ΚΕ": "ΚΥΡΙΕ", "ΘΣ": "ΘΕΟΣ", "ΘΥ": "ΘΕΟΥ", "ΘΩ": "ΘΕΩ", "ΘΝ": "ΘΕΟΝ", "ΚΣ": "ΚΥΡΙΟΣ", "ΚΥ": "ΚΥΡΙΟΥ",
          "ΚΩ": "ΚΥΡΙΩ", "ΚΝ": "ΚΥΡΙΟΝ", "ΠΡΣ": "ΠΑΤΡΟΣ", "ΠΗΡ": "ΠΑΤΗΡ", "ΠΡΑ": "ΠΑΤΕΡΑ",
          "ΑΝΟΣ": "ΑΝΘΡΩΠΟΣ", "ΑΝΟΙ": "ΑΝΘΡΩΠΟΙ", "ΑΝΟΙΣ": "ΑΝΘΡΩΠΟΙΣ", "ΠΡΕΣ": "ΠΑΤΕΡΕΣ", "ΜΡΣ": "ΜΗΤΡΟΣ", "ΑΝΩΝ": "ΑΝΘΡΩΠΩΝ", "ΑΝΟΝ": "ΑΝΘΡΩΠΟΝ", "ΙΗΛ": "ΙΣΡΑΗΛ", "ΙΛΗΜ": "ΙΕΡΟΥΣΑΛΗΜ"}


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
    out, ch, last = {}, 0, None
    for line in open(BRENTON / fname, encoding="utf-8"):
        m = re.match(r"\\c (\d+)", line)
        if m:
            ch, last = int(m.group(1)), None
            out.setdefault(ch, {})
            continue
        if re.match(r"\\(id|ide|h|toc\d|mt\d?|ms\d?|s\d?|cl|r|rem)\b", line):
            continue
        parts = re.split(r"\\v (\d+)([a-z]?)\s*", line)
        # text before the first verse number continues the verse above (a paragraph break inside a verse)
        segs = ([(last, parts[0])] if last else []) + [(int(parts[i]), parts[i + 2]) for i in range(1, len(parts), 3)]
        for v, t in segs:
            last = v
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


ALIGN = {"dele": 4.5, "same": 0.6}
# Hand-checked pairings (read in both texts) that replace the automatic alignment for a stretch:
# (code, chapter) -> [([Swete (c, v), ...], [Brenton (c, v), ...]), ...]; an empty Swete side drops a
# Brenton verse that has no Greek in Swete.
ALIGN_OVERRIDES = {
    ("1Ki", 20): [([(20, 8)], [(20, 8)]), ([(20, 9)], [(20, 9)]), ([(20, 10)], [(20, 10)]), ([], [(20, 11)]), ([], [(20, 12)])],
    ("2Sa", 22): [([(22, 51)], [(22, 51)]), ([(23, 1)], [(23, 1)])],
    ("2Sa", 23): [([(23, 29), (23, 30), (23, 31), (23, 32)], [(23, 29), (23, 32)])],
    ("1Ch", 1): [([(1, 47), (1, 49)], [(1, 47), (1, 48), (1, 49)]), ([(1, 50)], [(1, 50)]), ([(1, 51)], [(1, 51)])],
    ("1Sa", 18): [([(18, 8)], [(18, 8)]), ([(18, 9)], [])],
    # eBible numbers Brenton's Tob. 4:8-18 as 4:7a-7l (joined to 4:7 here)
    ("Tob", 4): [([(4, v) for v in range(7, 19)], [(4, 7)]), ([(4, 19)], [(4, 19)])],
    ("Neh", 7): [([(7, 25)], [(7, 25)]), ([], [(7, 26)]), ([], [(7, 27)]), ([(7, 28)], [(7, 28)]), ([(7, 29)], [(7, 29)])],
    ("Dat", 3): [([(3, 66)], [(3, 66)]), ([(3, 69)], []), ([(3, 70)], []), ([(3, 71)], [(3, 71)]), ([(3, 72)], [(3, 72)])],
}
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
    B = [(c, v, len(t)) for c in sorted(br) if c <= BRENTON_LAST_CH.get(code, 999) for v, t in sorted(br[c].items())]
    SN = [greek_names(verse_text(code, c, v)) | greek_words(verse_text(code, c, v)) for (c, v, _) in S]
    sset = {x[:2] for x in S}; bset = {x[:2] for x in B}
    smax, bmax = {}, {}
    for c, v, _ in S: smax[c] = max(smax.get(c, 0), v)
    for c, v, _ in B: bmax[c] = max(bmax.get(c, 0), v)
    # Brenton verses whose numbers fall in a run of 3 or more numbers missing from Swete's chapter
    # (passages that Codex Vaticanus lacks, e.g. 1 Kgdms 17:12-31): these are dropped cheaply.
    SGAP = set()
    for c in smax:
        miss = [v for v in range(1, smax[c]) if (c, v) not in sset]
        run = []
        for v in miss + [None]:
            if run and (v is None or v != run[-1] + 1):
                if len(run) >= 3:
                    SGAP.update(((c, x), 0.5) for x in run)
                run = []
            if v is not None:
                run.append(v)
    SGAPD = dict(SGAP)
    BGAP = set()
    BN = [english_names(br[c][v]) | english_words(br[c][v]) for (c, v, _) in B]
    k = sum(x[2] for x in B) / sum(x[2] for x in S)
    n, m = len(S), len(B)
    dele, same = ALIGN["dele"], ALIGN["same"]
    beads = [(1, 1, 0.0), (1, 0, dele), (0, 1, dele), (2, 1, 2.2), (1, 2, 2.2), (2, 2, 3.6)]
    beads += [(n, 1, 3.4 + 0.3 * n) for n in range(3, 9)] + [(1, n, 3.4 + 0.3 * n) for n in range(3, 9)]
    D = {(0, 0): (0.0, None)}

    def cost(i0, i1, j0, j1, pen):
        a = sum(S[x][2] for x in range(i0, i1))
        b = sum(B[x][2] for x in range(j0, j1))
        c = pen + 6.0 * (math.log((b + 15) / (a * k + 15))) ** 2
        if i1 == i0 and all(B[x][:2] in SGAPD for x in range(j0, j1)):
            c = sum(SGAPD[B[x][:2]] for x in range(j0, j1))   # Brenton verse whose number Swete lacks
        if j1 == j0 and all(S[x][:2] in BGAP for x in range(i0, i1)):
            c = 0.5          # a Swete verse whose number is missing from Brenton: keep it without English
        if i1 - i0 == 1 and j1 - j0 == 1 and S[i0][:2] == B[j0][:2]:
            c -= same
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
                if di >= 2 and S[pi][0] != S[i - 1][0]:
                    continue          # a bead never joins Greek verses of two chapters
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
    for (oc, ch), pairs in ALIGN_OVERRIDES.items():
        if oc != code:
            continue
        keep = [bd for bd in out if not ((bd[0] and bd[0][0][0] == ch) or (not bd[0] and bd[1] and bd[1][0][0] == ch
                                                                            and any(x[0][0] == ch for x in [bd[1]])))]
        # rebuild: drop every bead whose Swete side lies in this chapter, and every Brenton verse named in the override
        named_b = {tuple(x) for sv, bv in pairs for x in bv}
        named_s = {tuple(x) for sv, bv in pairs for x in sv}
        new_out, inserted = [], False
        for sv, bv in out:
            in_ch = any(x in named_s for x in sv) or any(x in named_b for x in bv)
            if in_ch:
                if not inserted:
                    new_out += [([tuple(x) for x in a], [tuple(x) for x in b]) for a, b in pairs]
                    inserted = True
                continue
            new_out.append((sv, bv))
        out = new_out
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
        if p.get("ranges"):
            vs = []
            for r0, r1 in p["ranges"]:
                vs += gv[idx[parse_ref(r0)]:idx[parse_ref(r1)] + 1]
            p["verses"] = vs + [parse_ref(x) for x in p.get("extra", [])]
            p["folio"] = folio(p)
            continue
        a = idx[parse_ref(p["first"])]
        if p.get("last"):
            b = idx[parse_ref(p["last"])]
        elif i + 1 < len(PAGES):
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
    v = VOLS[p["vol"]]
    n = p["red"] - v["red0"] + sum(k for r, k in v.get("shift", []) if p["red"] >= r)
    return f"{v['fol0'] + n // 2:03d}{'r' if n % 2 == 0 else 'v'}"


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
        im.thumbnail((1800, 1800), Image.LANCZOS)
    else:
        im = Image.open(red_leaf_path(p["vol"], p["red"])).convert("L")
    im.save(dest, "JPEG", quality=80, optimize=True)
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
        if not sv and cnt >= 3 and cur and cur[-1][0]:
            secs.append(cur)            # close the section before a run of Brenton-only verses
            cur, cnt = [], 0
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


def ref_range_list(refs):
    """[(17, 12), (17, 13), ..., (17, 31)] -> '17:12-31'"""
    runs = []
    for c, v in refs:
        if runs and runs[-1][0] == c and runs[-1][2] == v - 1:
            runs[-1][2] = v
        else:
            runs.append([c, v, v])
    return ", ".join(f"{c}:{a}" + (f"-{b}" if b != a else "") for c, a, b in runs)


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
    renum_notes, dropped_b, greek_only = [], [], []
    for sec in secs:
        nums = [v for sv, bv in sec for (c, v) in sv]
        bvs = [x for sv, bv in sec if sv for x in bv]
        for sv, bv in sec:
            if not sv:
                dropped_b.extend(bv)
            elif not bv:
                greek_only.extend(sv)
            elif not (len(sv) == 1 and len(bv) == 1 and sv[0] == bv[0]):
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
            yr = VOLS[p["vol"]]["year"]
            src = ("full-size facsimile of 1879-83, Internet Archive codex-alexandrinus leaf "
                   f"{p['full']}") if p["full"] is not None else (
                   f"{yr} reduced facsimile, Internet Archive {IA_RED[p['vol']][0]} leaf {p['red']}")
            notes.append(
                f"{title} {rng} is on {folio_label(p)} ({src}). The {yr} reduced facsimile prints "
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
    ordered = sorted(used.values(), key=lambda p: (p["vol"], p["red"]))
    fols = [folio_label(p) for p in ordered]
    vols = sorted({p["vol"] for p in ordered})
    V = VOLS[vols[0]]
    years = " and ".join(str(VOLS[v]["year"]) for v in vols)
    parts = "; ".join(f"Internet Archive item {IA_RED[v][0]} ({VOLS[v]['part']}, {VOLS[v]['year']})" for v in vols)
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
        if code in A_BASE_BOOKS:
            greek_desc = A_BASE_BOOKS[code]
        if code in THEODOTION:
            greek_desc = THEOD_DESC
    else:
        greek_desc = ("Swete's edition. Up to Gen. 46:28 (\"...καθ' Ἡρώων\") Swete prints the text of Codex "
                      "Alexandrinus itself; from there on he prints Codex Vaticanus, giving Alexandrinus' "
                      "readings only in his apparatus.")
    lac = ""
    if missing:
        lac = (f"<p><strong>Not on the pages:</strong> verse(s) {', '.join(map(str, missing))} of Swete's "
               f"text are not carried by the pages shown and are left out.</p>")
        if (code, ch) in LOST:
            lac = (f"<p><strong>Lost in the manuscript:</strong> {LOST[(code, ch)]} Verse(s) "
                   f"{', '.join(map(str, missing))} are therefore not published here.</p>")
    for (b_, c_), txt in CHAPTER_NOTES.items():
        if b_ == code and c_ == ch:
            lac += f"<p>{txt}</p>"
    lac += BOOK_NOTES.get(code, "")
    if code in GAP_NOTE_BOOKS:
        nums_all = [v for (c, v) in verses]
        gaps = [v for v in range(1, max(nums_all) + 1) if v not in nums_all]
        if gaps:
            lac += (f"<p><strong>Verses not in Swete's text:</strong> Swete's Greek (Codex Vaticanus) has no verse "
                    f"numbered {', '.join(map(str, gaps))} in this chapter. In the books of Kingdoms and Chronicles "
                    f"Codex Alexandrinus often follows the Hebrew text more closely and may have text at such points; "
                    f"any such lines on the pages shown have no Greek column here. Brenton, translating a Vaticanus-type "
                    f"text, mostly lacks them too.</p>")
    num_note = ""
    if renum_notes:
        pairs = "; ".join(f"Swete {a} = Brenton {b}" for a, b in describe_beads(renum_notes))
        num_note = (f"<p><strong>Numbering:</strong> Swete's Greek and Brenton's English number or divide some "
                    f"verses of this chapter differently ({pairs}). Each column keeps its own verse numbers, "
                    f"and sections are cut only where the two texts agree, so each section holds the same "
                    f"passage in both languages.</p>")
    if greek_only:
        num_note += (f"<p><strong>Greek without English:</strong> Swete's verse(s) {ref_range_list(greek_only)} have "
                     f"no counterpart in Brenton's English, which translates a text without them, so the English "
                     f"column has nothing for them.</p>")
    if dropped_b:
        num_note += (f"<p><strong>English without Greek:</strong> Brenton's verse(s) {ref_range_list(dropped_b)} "
                     f"translate text that Swete's Greek (Codex Vaticanus) lacks at this point, so they are left out "
                     f"of the English column.</p>")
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
        f"the British Library ({V['msdesc']}). It is one of the three great "
        f"early codices of the whole Greek Bible, with Codex Vaticanus and Codex Sinaiticus"
        f"{', and for most of Genesis it is the oldest surviving Greek manuscript' if code == 'Gen' else ''}.</p>"
        f"{lac}{num_note}"
        f"<p>This entry meets the strict three-criteria standard of the Theosis Library:</p><ol>"
        f"<li><strong>Manuscript scan:</strong> the page{'s' if len(fols) > 1 else ''} of Codex Alexandrinus "
        f"carrying this chapter ({', '.join(fols)}), from the full-size photographic (autotype) facsimile "
        f"published by the British Museum in 1879-1883, as digitised on the Internet Archive. The verse range "
        f"of every page comes from the reduced photographic facsimile of {years}, which prints it beneath each "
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
        "source": (f"Codex Alexandrinus (British Library {V['ms']}) via the British Museum photographic "
                   f"facsimiles of 1879-83 and {years} (Internet Archive) + Swete's Septuagint + Brenton's English"),
        "description": (f"{title} {ch} in the Septuagint, page by page in Codex Alexandrinus (5th century), "
                        f"with Swete's Greek and Brenton's English."),
        "introduction": intro,
        "translator_notes": [],
        "translation": sections,
        "verification": {
            "scan_source": ("Internet Archive item codex-alexandrinus (British Museum full-size autotype facsimile "
                            "of Codex Alexandrinus, 1879-1883, ed. E. Maunde Thompson); page identification and "
                            f"verse ranges from {parts}, the British Museum's reduced photographic facsimile"),
            "scan_license": ("Public domain: photographic facsimiles published by the British Museum in 1881 and "
                             f"{years}; the Internet Archive items carry the Public Domain Mark"),
            "scan_manuscript": f"Codex Alexandrinus, British Library {V['ms']} ({MS_VOLDESC[V['ms']]}), 5th century",
            "scan_mapping": (f"Verse range of each page printed beneath the plate in the {years} reduced facsimile (read "
                             "by eye); the matching full-size plate identified and the start of every page confirmed "
                             "by reading its first lines on the plate and locating them in Swete's Greek"),
            "scan_mapping_urls": [f"https://archive.org/details/{IA_RED[v][0]}" for v in vols]
                                 + ["https://archive.org/details/codex-alexandrinus"],
            "scan_folios": fols,
            "scan_folio_basis": ("folio numbers written at the head of each recto, visible on the plates (e.g. 36 on "
                                 "the plate of Exod. 4:8-31); the British Library's current foliation may differ"),
            "scan_local_paths": [scan_rel(p) for p in ordered],
            "page_captions": [
                {"folio": folio_label(p), f"printed_caption_{VOLS[p['vol']]['year']}": p["cap"],
                 "reduced_facsimile_leaf": p["red"], "full_size_facsimile_leaf": p["full"],
                 "page_begins": f"{'inside ' if p['mid'] else ''}{p['first']}",
                 "first_words_read": p["read"], **({"note": p["note"]} if p.get("note") else {})}
                for p in ordered
            ],
            "original_text_source": (f"H. B. Swete, The Old Testament in Greek according to the Septuagint, "
                                     f"{SWETE_ED[swete_vol(code)]}, digital text {SWETE_URL}"),
            "original_text_license": (f"public domain (Swete {SWETE_ED[swete_vol(code)][-5:-1]}); digitisation by P. Amicarelli distributed under GPL-3.0"),
            "original_text_note": ("Theodotion's version in the text of Codex Vaticanus (Swete's base text); "
                                   "Alexandrinus differs in places" if code in THEODOTION else
                                   "Text of Codex Alexandrinus (Swete's base for this book)" if code in A_BASE_BOOKS else
                                   "Text of Codex Alexandrinus (Gen. 1:1-46:28)" if a_text else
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


EXCLUDED_BOOKS = {"judges"}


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
    # Judges is excluded: Alexandrinus carries the A text of Judges, while Swete prints (and Brenton
    # translates) the B text, so the Greek shown would not be the text on the page (QC wave 2, 2026-11-13).
    books = [b for b in books if b not in EXCLUDED_BOOKS]
    today = str(date.today())
    for b in books:
        code, _, title, nch, _ = BOOKS[b]
        for ch in range(1, nch + 1):
            e = build_chapter(b, ch, pages, today)
            if e:
                print(f"  {e['id']}: {len(e['translation'])} sections, pages {', '.join(e['verification']['scan_folios'])}")
    ids = sorted((f.stem for f in PUB.glob(f"{PREFIX}*.json")),
                 key=lambda t: (ORDER.index(t[len(PREFIX):].rsplit("-", 1)[0]), int(t.rsplit("-", 1)[1])))
    write_collection(ids)


if __name__ == "__main__":
    main()
