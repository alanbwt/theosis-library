#!/usr/bin/env python3
"""
import_elephantine_papyri.py -- Aramaic papyri of the Jewish garrison at Elephantine (5th century BCE).

Collection key: elephantine-papyri   (prefix verified-elephantine-papyri-)

Entries (see ENTRIES): the Passover letter (Cowley no. 21), the petition to Bagohi for the temple
of YHW (no. 30), its second copy (no. 31), the memorandum of the answer (no. 32), the marriage
contract of Mibtahiah (no. 15), the Words of Ahiqar (story and sayings) and the Aramaic copy of
Darius's Behistun inscription.

Chain of evidence
-----------------
1. PHOTOGRAPHS  Collotype plates, that is photographs of the papyri printed in the first editions:
     a. E. Sachau, Aramaeische Papyrus und Ostraka aus einer juedischen Militaer-Kolonie zu
        Elephantine (Leipzig: J. C. Hinrichs, 1911), plates volume (75 Tafeln): Tafel 1-2 = P. 1
        (Cowley 30), Tafel 3 = P. 2 (Cowley 31), Tafel 4 = P. 3 (Cowley 32), Tafel 6 = P. 6
        (Cowley 21), Tafeln 40-50 = Ahiqar, Tafeln 52-56 = Behistun. Internet Archive item
        aramaischepapyru02sach (Princeton Theological Seminary Library copy, fold-out plates
        scanned open, 300 ppi). Single page scans are taken from the item's jp2 archive
        (file number = Tafel + 4) and cached under data/sources/elephantine-papyri/sachau1911/.
     b. A. H. Sayce and A. E. Cowley, Aramaic Papyri Discovered at Assuan (London: A. Moring,
        1906), facsimile plates of papyrus G (Cowley 15). Internet Archive item
        233-urn-nbn-de-hebis-30-1-173784 (Frankfurt University Library copy), cached under
        data/sources/elephantine-papyri/saycecowley1906/. The plates are bound sideways and are
        turned upright here.
   Published 1906 and 1911: public domain.
2. ARAMAIC and 3. ENGLISH  A. E. Cowley, Aramaic Papyri of the Fifth Century B.C. (Oxford:
   Clarendon Press, 1923; public domain, Cowley died 1931): his text in square letters with his
   line numbers, and his translation, which carries the same line numbers. Internet Archive item
   aramaicpapyrioff00ahikuoft (University of Toronto copy; a reader has marked that copy in pencil
   and ink, so doubtful marks were settled on two other open scans of the same edition, items
   gtu_A32400007918240B and aramaicpapyrioff0000acow). No clean digital text of Cowley's
   edition exists (the archive.org OCR of the square script is unusable), so both were transcribed
   from the page images into data/sources/elephantine-papyri/cowley_<group>_aramaic.txt and
   cowley_<group>_english.txt: tesseract (Hebrew model) as a base for the Aramaic and the
   archive.org OCR as a base for the English, each line corrected by eye on enlarged crops of the
   page, then a second separate pass over every line. Correction counts are in the file headers;
   the conventions are in data/sources/elephantine-papyri/TRANSCRIPTION_CONVENTIONS.txt.
4. MAPPING  Cowley heads every text with Sachau's plate number (or the Sayce-Cowley letter).
   sections_<group>.json lists, for each section, the plate, the crop box and what was read on
   the plate itself (printed label, Sachau's margin line numbers, first and last legible words,
   line count). The importer cuts the crops from the cached scans.

Usage:
    python3 scripts/import_elephantine_papyri.py            # build (images kept if present)
    python3 scripts/import_elephantine_papyri.py --force    # re-cut the images
    python3 scripts/import_elephantine_papyri.py --partial  # build only the groups already transcribed
"""
import argparse
import json
import re
import time
import urllib.request
from collections import OrderedDict
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEY = "elephantine-papyri"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (https://theosislibrary.com; non-commercial research)"

GROUPS = ["c21", "c30-32", "c15", "ahiqar-a", "ahiqar-b", "behistun"]

IA = "https://archive.org/details/"
SACHAU_ITEM = "aramaischepapyru02sach"
SC_ITEM = "233-urn-nbn-de-hebis-30-1-173784"
SC_FILE = "233_urn_nbn_de_hebis_30_1_173784"
COWLEY_ITEM = "aramaicpapyrioff00ahikuoft"
SACHAU_URL = IA + SACHAU_ITEM
SC_URL = IA + SC_ITEM
COWLEY_URL = IA + COWLEY_ITEM
JP2_SOURCES = {
    "sachau1911": f"https://archive.org/download/{SACHAU_ITEM}/{SACHAU_ITEM}_jp2.zip/{SACHAU_ITEM}_jp2%2F",
    "saycecowley1906": f"https://archive.org/download/{SC_ITEM}/{SC_FILE}_jp2.zip/{SC_FILE}_jp2%2F",
}
BANNED = re.compile(r"\b(estimat\w*|approximat\w*|proportional\w*|roughly|assum\w*|guess\w*)\b", re.I)
LONG_SIDE, QUALITY = 2000, 82

SACHAU_SOURCE = ("E. Sachau, Aramäische Papyrus und Ostraka aus einer jüdischen Militär-Kolonie zu Elephantine "
                 "(Leipzig: J. C. Hinrichs, 1911), plates volume, collotype plates (photographs of the papyri); "
                 f"Internet Archive scan of the Princeton Theological Seminary Library copy, {SACHAU_URL}")
SACHAU_LICENSE = ("Public domain: collotype plates published in 1911. Scan by the Internet Archive from the copy of "
                  "Princeton Theological Seminary Library; the item carries no rights statement.")
SC_SOURCE = ("A. H. Sayce and A. E. Cowley, Aramaic Papyri Discovered at Assuan (London: A. Moring, 1906), facsimile "
             f"plates (collotype photographs of the papyri); scan of the copy of the Universitätsbibliothek Johann "
             f"Christian Senckenberg, Frankfurt am Main, on the Internet Archive, {SC_URL}")
SC_LICENSE = ("Public domain: collotype plates published in 1906. Scan of the copy of the Universitätsbibliothek Johann "
              "Christian Senckenberg, Frankfurt am Main; the Internet Archive item is marked with the Creative Commons "
              "Public Domain Mark 1.0 (http://creativecommons.org/publicdomain/mark/1.0/).")
COWLEY = "A. E. Cowley, Aramaic Papyri of the Fifth Century B.C. (Oxford: Clarendon Press, 1923)"
PD_COWLEY = "public domain (published 1923; A. E. Cowley died in 1931)"

NOTE_BRACKETS = ("Letters in square brackets in the Aramaic, and words in italics in the English, are Cowley's "
                 "restorations of text broken away from the papyrus; they are not on the photograph.")
COMMON_NOTES = [
    "The Aramaic is Cowley's text of 1923 in Hebrew square letters, line for line with the papyrus and with his line "
    "numbers. Square brackets enclose letters he restores; a line over a letter marks a doubtful reading; … marks lost "
    "text he does not restore. Cowley often prints no bracket at the edge of a line, so a restoration that runs to the "
    "beginning or end of a line is open on that side.",
    "Numbers are written on the papyri with signs, which Cowley copies in type. Here / is a unit stroke, \\ the thicker "
    "stroke that closes a group of units (or stands alone for 1), ¬ the sign for 10 and Ʒ the sign for 20, in reading "
    "order from right to left.",
    "In the English, italics are Cowley's: they mark words he restores where the papyrus is broken. The small numbers "
    "are the lines of the papyrus, the same in both columns. His footnote marks are left out.",
    "Cowley's edition is of 1923. Later editions (above all B. Porten and A. Yardeni, Textbook of Aramaic Documents "
    "from Ancient Egypt, 1986-1999) read and restore some passages differently.",
]

# ---------------------------------------------------------------------------------------------
# Entries.  "units" are unit ids of the transcription files, in reading order.
# ---------------------------------------------------------------------------------------------
ENTRIES = [
    {
        "slug": "passover-letter", "units": ["c21"], "plates": "sachau",
        "title": "The Passover Letter from Elephantine (Cowley 21), 419 BCE",
        "manuscript": "Berlin, Ägyptisches Museum und Papyrussammlung, P. 13464 (Sachau's papyrus 6); papyrus, written "
                      "on both sides, year 5 of Darius II (419 BCE), found at Elephantine",
        "cowley": "no. 21, pp. 60-65 (text and translation pp. 62-63)",
        "date_approx": "419 BCE (year 5 of Darius II)", "century": -5, "era": "Second Temple",
        "tradition": "jewish", "category": "historical-witness",
        "themes": ["elephantine", "passover", "unleavened-bread", "darius-ii", "hananiah", "aramaic", "papyrus",
                   "verified"],
        "description": "A letter of 419 BCE from Hananiah to the Jewish garrison at Elephantine, passing on an order of "
                       "King Darius about the days of Unleavened Bread from the 15th to the 21st of Nisan, on the "
                       "photograph of the papyrus with Cowley's Aramaic text and translation.",
        "intro": (
            "<p>The <strong>Passover letter</strong> was written in 419 BCE, the fifth year of the Persian king "
            "Darius II, by a man named Hananiah to Yedoniah and the Jewish garrison on the island of Elephantine "
            "(Yeb) at the southern border of Egypt. Hananiah says that word has been sent from the king to Arsames, "
            "the governor of Egypt, and then gives instructions: count fourteen days of Nisan, keep the days from the "
            "15th to the 21st, be clean, do no work on the first and the last day, drink no beer, eat nothing with "
            "leaven in it, and seal the leaven up in your rooms for those days. It is the oldest document outside "
            "the Bible about the festival of Unleavened Bread, written while the Second Temple stood.</p>"
            "<p>The papyrus (Berlin P. 13464) is small and badly broken. The right-hand part of most lines is gone, "
            "and with it the words Cowley prints in square brackets, among them the word Passover itself, which he "
            "restores from the sense. What survives names King Darius and Arsames, the count of days, the 15th and "
            "the 21st day, the command to be clean and to do no work, the ban on drink and on leaven from sunset, "
            "and the sealing up. The address on the back names the sender and the receivers.</p>"
            "<p>The photographs are the two halves of plate 6 in Eduard Sachau's first edition of 1911: the front "
            "with lines 1 to 7 and the back with lines 8 to 11. Cowley counts the traces of ink at the top of the "
            "front as line 1, so his line numbers are one higher than the numbers printed beside the plate.</p>"
        ),
    },
    {
        "slug": "temple-petition", "units": ["c30"], "plates": "sachau",
        "title": "Petition to Bagohi for the Temple of YHW at Elephantine (Cowley 30), 407 BCE",
        "manuscript": "Berlin, Ägyptisches Museum und Papyrussammlung, P. 13495 (Sachau's papyrus 1); papyrus, 30 lines "
                      "on front and back, dated 20 Marheshwan, year 17 of Darius II (407 BCE), found at Elephantine",
        "cowley": "no. 30, pp. 108-119",
        "date_approx": "407 BCE (year 17 of Darius II)", "century": -5, "era": "Second Temple",
        "tradition": "jewish", "category": "historical-witness",
        "themes": ["elephantine", "temple", "yhw", "bagohi", "judah", "sanballat", "johanan", "aramaic", "papyrus",
                   "verified"],
        "description": "The petition of 407 BCE from Yedoniah and the priests of Elephantine to Bagohi, governor of "
                       "Judah, asking leave to rebuild the temple of YHW destroyed three years before, on the "
                       "photographs of the papyrus with Cowley's Aramaic text and translation.",
        "intro": (
            "<p>In 407 BCE <strong>Yedoniah and the priests of the temple of YHW</strong> on the island of "
            "Elephantine wrote to Bagohi, the Persian governor of Judah, to ask for his help. Three years earlier, "
            "in the fourteenth year of Darius II (410 BCE), while Arsames the governor of Egypt was away with the "
            "king, the priests of the Egyptian god Khnub had come to an understanding with the local commander "
            "Waidrang, and his son had led Egyptian and other troops against the temple and destroyed it: the stone "
            "pillars, the five stone gateways, the cedar roof, the gold and silver basins. The writers say that their "
            "fathers built this temple in the days of the kings of Egypt and that Cambyses, when he conquered Egypt "
            "in 525 BCE, found it standing and did not harm it. Since its destruction they have worn sackcloth and "
            "fasted, and no meal-offering, incense or sacrifice has been offered. They had already written to "
            "Johanan the high priest in Jerusalem and received no answer, and they have also written to Delaiah and "
            "Shelemiah, the sons of Sanballat, governor of Samaria.</p>"
            "<p>The letter is one of the chief documents for the Jews of the Persian period. It names Johanan, a "
            "high priest known from the book of Nehemiah (12:22-23), and Sanballat, Nehemiah's opponent, and it shows "
            "a temple of YHW with sacrifices standing outside Jerusalem. Cowley's translation of 1923 writes the "
            "governor's name Bigvai and the divine name Ya'u.</p>"
            "<p>The papyrus (Berlin P. 13495) is almost complete. The photographs are plates 1 and 2 of Eduard "
            "Sachau's edition of 1911, which show the front and the back; the sections follow groups of lines, each "
            "with the part of the plate that holds them.</p>"
        ),
    },
    {
        "slug": "temple-petition-second-copy", "units": ["c31"], "plates": "sachau",
        "title": "Petition to Bagohi, the second copy (Cowley 31), 407 BCE",
        "manuscript": "Sachau's papyrus 2 (P. 13496 in the Berlin inventory of 1911); papyrus, 29 lines, the left side "
                      "of the sheet lost, 407 BCE, found at Elephantine",
        "cowley": "no. 31, pp. 119-122",
        "date_approx": "407 BCE (year 17 of Darius II)", "century": -5, "era": "Second Temple",
        "tradition": "jewish", "category": "historical-witness",
        "themes": ["elephantine", "temple", "yhw", "bagohi", "judah", "sanballat", "aramaic", "papyrus", "verified"],
        "description": "The second copy of the petition of 407 BCE to Bagohi, governor of Judah, for the rebuilding of "
                       "the temple of YHW at Elephantine, on the photograph of the papyrus with Cowley's Aramaic text "
                       "and translation.",
        "intro": (
            "<p>The Jews of Elephantine kept <strong>two copies</strong> of their petition of 407 BCE to Bagohi, "
            "governor of Judah, for the rebuilding of their temple of YHW (see the previous entry). This is the "
            "second. It tells the same story in nearly the same words, with small differences of wording and "
            "spelling, so that each copy helps to read the other.</p>"
            "<p>One side of the sheet is lost, and with it the end of every line; Cowley restores the lost ends in "
            "square brackets from the first copy, and prints the matching words of his translation in italics. The "
            "photograph is plate 3 of Eduard Sachau's edition of 1911; the sections follow groups of lines, each "
            "with the part of the plate that holds them.</p>"
        ),
    },
    {
        "slug": "memorandum-of-bagohi-and-delaiah", "units": ["c32"], "plates": "sachau",
        "title": "Memorandum of Bagohi and Delaiah on the Temple at Elephantine (Cowley 32)",
        "manuscript": "Berlin, Ägyptisches Museum und Papyrussammlung, P. 13497 (Sachau's papyrus 3); papyrus, 11 lines, "
                      "about 407 BCE, found at Elephantine",
        "cowley": "no. 32, pp. 122-124",
        "date_approx": "c. 407 BCE", "century": -5, "era": "Second Temple",
        "tradition": "jewish", "category": "historical-witness",
        "themes": ["elephantine", "temple", "yhw", "bagohi", "delaiah", "arsames", "aramaic", "papyrus", "verified"],
        "description": "The note of the answer given by Bagohi, governor of Judah, and Delaiah, son of Sanballat: the "
                       "altar-house of the God of Heaven at Elephantine may be rebuilt, on the photograph of the "
                       "papyrus with Cowley's Aramaic text and translation.",
        "intro": (
            "<p>This short <strong>memorandum</strong> records the answer to the petition of 407 BCE (see the two "
            "previous entries). Bagohi, governor of Judah, and Delaiah, a son of Sanballat of Samaria, tell the "
            "messenger what he is to say in Egypt before Arsames: the altar-house of the God of Heaven, which was "
            "built in the fortress of Yeb before Cambyses and which Waidrang destroyed in the fourteenth year of "
            "King Darius, is to be rebuilt in its place as it was before, and meal-offering and incense are to be "
            "offered on that altar as was done formerly. Burnt offerings of animals, which the petition had asked "
            "for, are not named.</p>"
            "<p>The papyrus (Berlin P. 13497) is complete in 11 lines. The photograph is the left half of plate 4 of "
            "Eduard Sachau's edition of 1911.</p>"
        ),
    },
    {
        "slug": "mibtahiah-marriage-contract", "units": ["c15"], "plates": "saycecowley",
        "title": "Marriage Contract of Mibtahiah (Cowley 15), c. 441 BCE",
        "manuscript": "Cairo, Egyptian Museum, no. 37110 (Sayce and Cowley's papyrus G); papyrus, reign of Artaxerxes I "
                      "(Cowley: about 441 BCE), bought at Aswan in 1904",
        "cowley": "no. 15, pp. 44-50",
        "date_approx": "c. 441 BCE (reign of Artaxerxes I)", "century": -5, "era": "Second Temple",
        "tradition": "jewish", "category": "law",
        "themes": ["elephantine", "marriage", "contract", "mibtahiah", "dowry", "divorce", "aramaic", "papyrus",
                   "verified"],
        "description": "The marriage contract of Mibtahiah, daughter of Mahseiah, a Jew of Elephantine, and Ashor the "
                       "royal builder: bride-price, dowry, and the terms of divorce and inheritance, on the "
                       "photographs of the papyrus with Cowley's Aramaic text and translation.",
        "intro": (
            "<p>This is the <strong>marriage contract</strong> of Mibtahiah (the name is spelled Miphtahiah in this "
            "deed), daughter of Mahseiah, a Jew of the garrison at Elephantine (he is styled here an Aramaean of "
            "Syene), and Ashor son of Zeho, a builder in the king's service. It was written in the reign of "
            "Artaxerxes I; the year is broken away, and Cowley puts it about 441 BCE. The deeds of Mibtahiah's family, which run from 471 to 410 BCE, were bought at "
            "Aswan in 1904 and published by A. H. Sayce and A. E. Cowley in 1906; this deed is their papyrus G.</p>"
            "<p>Ashor tells Mahseiah that he has come to his house to be given his daughter in marriage: she is his "
            "wife and he is her husband from this day for ever. He pays a bride-price of five shekels, and the deed "
            "lists what Mibtahiah brings with her, each thing with its value in silver: money, woollen garments, a "
            "bronze mirror, tray, cups and bowl, a couch of reeds and other household goods. Then come the terms. If "
            "either dies without children, the other inherits. If Mibtahiah stands up in the congregation and says "
            "that she divorces Ashor, she pays the price of divorce and leaves with all she brought; if Ashor "
            "divorces her, he loses the bride-price. Ashor may not claim another wife or other children. The deed "
            "shows a Jewish woman of the fifth century BCE who could divorce her husband and keep her own property.</p>"
            "<p>The photographs are the four facsimile plates of papyrus G in the edition of 1906 (Cairo Museum "
            "no. 37110); the plates are bound sideways in the book and are turned upright here. The sections follow "
            "the plates. In this deed the scribe added several words and numbers above the line; they are shown "
            "between ⟨ and ⟩.</p>"
        ),
    },
    {
        "slug": "ahiqar-story", "units": [f"ahiqar-col-{i:02d}" for i in range(1, 6)], "plates": "sachau",
        "title": "The Words of Ahiqar: the Story (columns i-v)",
        "manuscript": "Berlin, Ägyptisches Museum und Papyrussammlung, P. 13446 (Sachau's papyri 49-52); papyrus roll in "
                      "pieces, late 5th century BCE, found at Elephantine",
        "cowley": "\"The Words of Ahikar\", pp. 204-248 (columns i-v: text pp. 212-214, translation pp. 220-222)",
        "date_approx": "5th century BCE (copy); the story is set about 680 BCE", "century": -5,
        "era": "Ancient Near East", "tradition": "mesopotamian", "category": "literature",
        "themes": ["ahiqar", "wisdom", "assyria", "sennacherib", "esarhaddon", "elephantine", "tobit", "aramaic",
                   "papyrus", "verified"],
        "description": "The oldest copy of the story of Ahiqar, the wise counsellor of the kings of Assyria who was "
                       "betrayed by the nephew he had adopted, from the papyrus found at Elephantine, with Cowley's "
                       "Aramaic text and translation.",
        "intro": (
            "<p>The <strong>Words of Ahiqar</strong> is the oldest surviving copy of one of the most widely read "
            "stories of the ancient Near East. Ahiqar is a wise scribe, bearer of the seal of Sennacherib, king of "
            "Assyria (705-681 BCE), and counsellor of all Assyria. Having no son, he adopts his sister's son Nadin, "
            "teaches him, and presents him to King Esarhaddon as his successor. Nadin then accuses his uncle of "
            "treason, and Esarhaddon sends the officer Nabusumiskun to kill him. Ahiqar reminds the officer that he "
            "once saved him from the same fate under Sennacherib; the officer hides him and kills a slave in his "
            "place. Here the story breaks off on the papyrus. Later versions in Syriac, Arabic, Armenian and other "
            "languages tell how Ahiqar was restored and Nadin punished, and the book of Tobit knows the story "
            "(Tobit 1:21-22; 14:10).</p>"
            "<p>The papyrus (Berlin P. 13446) was found at Elephantine in the German excavations of 1906-1908, among "
            "the papers of the Jewish garrison, and was copied in the fifth century BCE. Cowley arranges the "
            "surviving sheets as fourteen columns with 223 lines: columns i to v, given here, hold the story, and "
            "columns vi to xiv the sayings (the next entry). Each section is one column, shown on its plate in "
            "Eduard Sachau's edition of 1911. Sachau numbers the lines of each column from 1 in the margin of the "
            "plate; Cowley numbers them through the whole work, and his numbers are used here. Many lines are "
            "broken at one end or both.</p>"
        ),
    },
    {
        "slug": "ahiqar-sayings", "units": [f"ahiqar-col-{i:02d}" for i in range(6, 15)], "plates": "sachau",
        "title": "The Words of Ahiqar: the Sayings (columns vi-xiv)",
        "manuscript": "Berlin, Ägyptisches Museum und Papyrussammlung, P. 13446 (Sachau's papyri 53-59); papyrus roll in "
                      "pieces, late 5th century BCE, found at Elephantine",
        "cowley": "\"The Words of Ahikar\", pp. 204-248 (columns vi-xiv: text pp. 214-219, translation pp. 222-226)",
        "date_approx": "5th century BCE (copy)", "century": -5,
        "era": "Ancient Near East", "tradition": "mesopotamian", "category": "literature",
        "themes": ["ahiqar", "wisdom", "proverbs", "sayings", "elephantine", "aramaic", "papyrus", "verified"],
        "description": "The sayings of Ahiqar, the oldest collection of Aramaic proverbs, on the photographs of the "
                       "papyrus found at Elephantine, with Cowley's Aramaic text and translation.",
        "intro": (
            "<p>After the story (the previous entry) the papyrus of the <strong>Words of Ahiqar</strong> gives his "
            "sayings: proverbs, riddles and short fables in Aramaic, the oldest collection of its kind in the "
            "language. They speak of the discipline of sons, of guarding the mouth, of the power of a king's word, "
            "of the gods, of debt, and of patience in misfortune, and among them are animal and plant fables. Some "
            "stand close to sayings in the biblical book of Proverbs.</p>"
            "<p>The papyrus (Berlin P. 13446) was found at Elephantine in the German excavations of 1906-1908 and "
            "was copied in the fifth century BCE. Cowley arranges the surviving sheets as fourteen columns with 223 "
            "lines; columns vi to xiv, given here, hold the sayings. The order in which the sheets of sayings once "
            "followed one another is not known for certain, and Cowley keeps the order of Sachau's plates. Each "
            "section is one column, shown on its plate in Eduard Sachau's edition of 1911. Sachau numbers the lines "
            "of each column from 1 in the margin of the plate; Cowley numbers them through the whole work, and his "
            "numbers are used here. Many lines are broken, and a number of sayings are too damaged to "
            "translate.</p>"
        ),
    },
    {
        "slug": "behistun-aramaic", "units": None, "unit_prefix": "behistun-", "plates": "sachau",
        "title": "The Behistun Inscription of Darius, Aramaic Copy from Elephantine",
        "manuscript": "Berlin, Ägyptisches Museum und Papyrussammlung, P. 13447 (Sachau's papyri 61 and 62); papyrus "
                      "roll in pieces, 5th century BCE, found at Elephantine",
        "cowley": "\"The Behistun Inscription\", pp. 248-271",
        "date_approx": "5th century BCE (copy); the inscription dates from about 520 BCE", "century": -5,
        "era": "Ancient Near East", "tradition": "persian", "category": "history",
        "themes": ["behistun", "bisitun", "darius-i", "persia", "achaemenid", "elephantine", "aramaic", "papyrus",
                   "verified"],
        "description": "The Aramaic translation of the Behistun inscription of Darius the Great, as copied on papyrus "
                       "and kept by the garrison at Elephantine, with Cowley's Aramaic text and translation.",
        "intro": (
            "<p>About 520 BCE <strong>Darius I</strong> had the story of his rise to the Persian throne carved on the "
            "cliff of Behistun (Bisitun) in Media in three languages, Old Persian, Elamite and Babylonian: how he "
            "killed the usurper Gaumata and put down the revolts that followed in one land after another. The "
            "inscription was also sent out through the empire. This papyrus is a copy of it in Aramaic, the "
            "language of the Persian administration, which the garrison at Elephantine kept about a century later. "
            "It stands closest to the Babylonian version and, like it, gives the numbers of the enemy killed and "
            "taken alive in each battle.</p>"
            "<p>The roll (Berlin P. 13447) is broken into many pieces. Cowley restores what is lost of each line "
            "from the Babylonian version: those restorations are in square brackets in the Aramaic and in italics "
            "in the English, and in columns ii and iii they make up more than half of the text: there the papyrus "
            "keeps only one end of each line. Each section is one column of Cowley's arrangement, shown on its "
            "plate in Eduard Sachau's edition of 1911. The photograph of column iv is very dark; Cowley says that "
            "the papyrus is so much damaged there, and the facsimile so difficult to read, that he has adopted "
            "Arthur Ungnad's transcription for the most part. Small pieces of a second copy, which Cowley prints "
            "without a translation, are left out.</p>"
        ),
    },
]


# Which scans of Cowley's edition each entry was read from (recorded in the headers of the transcription files).
GTU_URL = IA + "gtu_A32400007918240B"
ACOW_URL = IA + "aramaicpapyrioff0000acow"
COPY_OF = {"temple-petition": "gtu", "temple-petition-second-copy": "gtu",
           "memorandum-of-bagohi-and-delaiah": "gtu", "ahiqar-story": "acow", "ahiqar-sayings": "acow-part"}
COPY_NOTES = {
    "toronto": (f"transcribed from the page images of {COWLEY_URL} (University of Toronto copy) and proofread line by "
                "line against them",
                f"transcribed from the page images of {COWLEY_URL} and proofread against them"),
    "gtu": (f"transcribed from the page images of {GTU_URL} (Graduate Theological Union copy), compared with the "
            f"University of Toronto copy ({COWLEY_URL}), and proofread line by line against them",
            f"transcribed from the page images of {GTU_URL}, compared with {COWLEY_URL}, and proofread against them"),
    "acow": (f"transcribed from the page images of {COWLEY_URL} (University of Toronto copy) and proofread line by line "
             f"against a second scan of the same edition ({ACOW_URL})",
             f"transcribed from the page images of {COWLEY_URL} and proofread against them"),
    "acow-part": (f"transcribed from the page images of {COWLEY_URL} (University of Toronto copy) and proofread line by "
                  f"line against them; columns vi, vii and xii to xiv also against a second scan of the same edition "
                  f"({ACOW_URL})",
                  f"transcribed from the page images of {COWLEY_URL} and {ACOW_URL} and proofread against them"),
}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


# ---------------------------------------------------------------------------------------------
# Transcription files
# ---------------------------------------------------------------------------------------------
def read_aramaic(path):
    """unit id -> {"heading": str, "lines": OrderedDict(line id -> text)}"""
    units, cur = OrderedDict(), None
    for raw in path.read_text(encoding="utf-8").splitlines():
        if raw.startswith("#") or not raw.strip():
            continue
        if raw.startswith("@"):
            uid, _, head = raw[1:].partition("|")
            cur = units.setdefault(uid.strip(), {"heading": head.strip(), "lines": OrderedDict()})
            continue
        n, sep, t = raw.partition("|")
        assert sep and cur is not None, (path.name, raw[:40])
        n = n.strip()
        assert n not in cur["lines"], (path.name, n)
        cur["lines"][n] = t.strip()
    return units


MARK = re.compile(r"\{([^{}]+)\}")


def read_english(path):
    """unit id -> list of [line id or None, text] segments in reading order."""
    units, cur = OrderedDict(), None
    buf = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        if raw.startswith("#"):
            continue
        if raw.startswith("@"):
            cur = raw[1:].partition("|")[0].strip()
            buf[cur] = []
            continue
        if cur is not None:
            buf[cur].append(raw)
    for uid, rows in buf.items():
        text = "\n".join(rows).strip()
        text = re.sub(r"\n{2,}", "\u2029", text)          # paragraph breaks
        text = re.sub(r"\s*\n\s*", " ", text)
        segs, pos, cur_n = [], 0, None
        for m in MARK.finditer(text):
            if m.start() > pos and (text[pos:m.start()].strip() or cur_n is not None):
                segs.append([cur_n, text[pos:m.start()]])
            cur_n, pos = m.group(1).strip(), m.end()
        segs.append([cur_n, text[pos:]])
        units[uid] = [s for s in segs if s[1].strip() or s[0] is not None]
    return units


def balance_em(segs):
    """Close an <em> left open at the end of a segment and reopen it in the next."""
    out, carry = [], False
    for n, t in segs:
        t = ("<em>" if carry else "") + t
        opens, closes = t.count("<em>"), t.count("</em>")
        assert opens - closes in (0, 1), (n, t[:60])
        carry = opens > closes
        if carry:
            t = t.rstrip() + "</em> "
        out.append([n, t])
    assert not carry
    return out


def aramaic_html(lines):
    parts = []
    for n, t in lines:
        assert "<" not in t and ">" not in t and "&" not in t, (n, t)
        t = t.replace("…", '<span class="lacuna">…</span>')
        parts.append(f'<span class="native-rtl"><sup>{n}</sup> {t}</span>')
    return "".join(parts)


def english_html(segs):
    html = ""
    for n, t in segs:
        html += (f"<sup>{n}</sup>" if n is not None else "") + t
    html = re.sub(r"<em>\s*</em>", "", html)
    html = re.sub(r"[ \t]+", " ", html).strip()
    paras = [p.strip() for p in html.split("\u2029") if p.strip()]
    # an <em> may run across a paragraph break
    out, carry = [], False
    for p in paras:
        p = ("<em>" if carry else "") + p
        carry = p.count("<em>") > p.count("</em>")
        out.append(p + ("</em>" if carry else ""))
    return "".join(f"<p>{p}</p>" for p in out)


def line_slice(ids, first, last):
    ids = list(ids)
    a, b = ids.index(str(first)), ids.index(str(last))
    assert a <= b, (first, last)
    return ids[a:b + 1]


# ---------------------------------------------------------------------------------------------
# Images
# ---------------------------------------------------------------------------------------------
def ensure_jp2(sub, name):
    p = SRC / sub / name
    if not p.exists() or p.stat().st_size < 50_000:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(fetch(JP2_SOURCES[sub] + name))
        time.sleep(1.2)
    return p


_open = {}


def plate_image(sub, name, rotate_cw):
    k = (sub, name, rotate_cw)
    if k not in _open:
        _open.clear()                                   # keep one large image in memory
        im = Image.open(ensure_jp2(sub, name)).convert("RGB")
        if rotate_cw:
            im = im.rotate(-rotate_cw, expand=True)
        _open[k] = im
    return _open[k]


def build_image(sec, force):
    out = SCAN_DIR / sec["image"]
    if out.exists() and not force:
        return
    Image.MAX_IMAGE_PIXELS = None
    im = plate_image(sec.get("dir", "sachau1911"), sec["jp2"], sec.get("rotate_cw", 0))
    x0, y0, x1, y1 = sec["crop"]
    assert 0 <= x0 < x1 <= im.width and 0 <= y0 < y1 <= im.height, (sec["image"], sec["crop"], im.size)
    cr = im.crop((x0, y0, x1, y1))
    s = LONG_SIDE / max(cr.size)
    if s < 1:
        cr = cr.resize((round(cr.width * s), round(cr.height * s)), Image.LANCZOS)
    cr.save(out, quality=QUALITY)
    print(f"  {sec['image']}: {cr.size}")


# ---------------------------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------------------------
def load(partial):
    aram, eng, secs, missing = OrderedDict(), OrderedDict(), [], []
    for g in GROUPS:
        fa, fe, fs = SRC / f"cowley_{g}_aramaic.txt", SRC / f"cowley_{g}_english.txt", SRC / f"sections_{g}.json"
        if not (fa.exists() and fe.exists() and fs.exists()):
            missing.append(g)
            continue
        for uid, u in read_aramaic(fa).items():
            assert uid not in aram, uid
            aram[uid] = u
        for uid, s in read_english(fe).items():
            assert uid not in eng, uid
            eng[uid] = balance_em(s)
        secs += json.loads(fs.read_text(encoding="utf-8"))
    if missing and not partial:
        raise SystemExit(f"groups not transcribed yet: {missing} (use --partial to build the rest)")
    return aram, eng, secs, missing


def unit_label(uid):
    if uid.startswith("ahiqar-col-"):
        return "Words of Ahiqar"
    if uid.startswith("behistun"):
        return "Behistun inscription, Aramaic copy"
    return "Cowley no. " + uid[1:]


def plate_ref(sec):
    if sec.get("dir") == "saycecowley1906":
        return f"Sayce and Cowley 1906, plate \"{sec['plate_label']}\""
    return f"Sachau 1911, Tafel {sec['tafel']}"


def make_section(sec, aram, eng, is_first):
    uid = sec["unit"]
    ids = line_slice(aram[uid]["lines"], *sec["lines"])
    orig = aramaic_html([(n, aram[uid]["lines"][n]) for n in ids])
    idset = set(ids)
    all_ids = list(aram[uid]["lines"])

    def covered(marker):
        """Line ids of the unit that an English line number stands for (Cowley sometimes prints a range)."""
        if marker in all_ids:
            return [marker]
        m = re.match(r"(\d+)\s*[-–]\s*(\d+)$", marker)
        assert m, (uid, marker, "English line number not among the Aramaic lines")
        lo, hi = int(m.group(1)), int(m.group(2))
        got = [i for i in all_ids if re.match(r"\d+(-\d+)?$", i)
               and lo <= int(i.split("-")[0]) and int(i.split("-")[-1]) <= hi]
        assert got, (uid, marker)
        return got

    segs = [s for s in eng[uid] if s[0] is not None and covered(s[0])[0] in idset]
    assert segs, (uid, sec["section"], "no English for these lines")
    if is_first and eng[uid][0][0] is None:            # words Cowley prints before his first line number
        segs = [eng[uid][0]] + segs
    text = english_html(segs)
    have = {i for s in segs if s[0] is not None for i in covered(s[0])}
    lacking = [n for n in ids if n not in have]
    assert not BANNED.search(sec["checked"]), (sec["section"], BANNED.search(sec["checked"]).group(0))
    a, b = sec["lines"]
    title = re.sub(r"^(Lines?|Col(umn|\.)?)\s+[\divxlc.\- ,]+(\(lines? [\d\- ]+\))?:\s*", "", sec["title"]).strip()
    side = ""
    m = re.match(r"(Front|Back)([^:]*):\s*(.*)$", title)       # "Front, upper part: ..." -> "(front, upper part)"
    if m:
        side, title = f" ({m.group(1).lower()}{m.group(2)})", m.group(3)
    title = title[:1].upper() + title[1:]
    note = (f"Photograph: {plate_ref(sec)} (collotype plate, a photograph of the papyrus printed in the first "
            f"edition), cropped to lines {a}-{b}. {sec['checked'].strip()}")
    if "[" in orig or "]" in orig:
        note += " " + NOTE_BRACKETS
    if lacking:
        note += (" Cowley's translation prints no separate number for line" + ("s " if len(lacking) > 1 else " ")
                 + ", ".join(lacking) + ".")
    return {
        "section": sec["section"],
        "original_ref": f"{unit_label(uid)} ({aram[uid]['heading'].rstrip('. ')}), lines {a}-{b}{side}: {title}",
        "original_text": orig,
        "text": text,
        "scan_pages": [f"{KEY}/{sec['image']}"],
        "scan_note": note,
        "_caption": f"lines {a}-{b}",
    }


SIGN_NOTES = [
    ("⟨", "Letters between ⟨ and ⟩ are written above the line on the papyrus; Cowley prints them in small type "
          "above the line."),
    ("+", "In the sayings + stands for the mark the scribe wrote between one saying and the next, which Cowley "
          "prints as a small cross."),
    ("‖", "‖ marks a wide blank that Cowley leaves inside a line, where the pieces of the papyrus do not join."),
    ("%", "% stands for the sign for 100; the strokes before it count the hundreds. Thousands are written with "
          "strokes followed by לף (thousand)."),
    ("?", "A question mark in the Aramaic is Cowley's own, printed where he doubts a reading or a restoration."),
    ("A ", "In column xiv the capital letters A to H are Cowley's: they mark where each piece of the papyrus begins "
           "(the pieces are lettered a to h on the plate)."),
    ("(קבל", "In line 36 the round brackets are Cowley's: the words inside them were erased by the scribe, and his "
             "translation has [erasure] there."),
]


def sign_notes(units, aram, secs_by_unit):
    """Notes for the extra signs that occur in the lines an entry publishes."""
    text = ""
    for u in units:
        for sec in secs_by_unit[u]:
            ids = line_slice(aram[u]["lines"], *sec["lines"])
            text += " ".join(aram[u]["lines"][n] for n in ids) + " "
    return [note for sign, note in SIGN_NOTES if sign in text]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--partial", action="store_true")
    args = ap.parse_args()
    aram, eng, secs, missing = load(args.partial)
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    PUB.mkdir(parents=True, exist_ok=True)

    by_unit = OrderedDict()
    for s in secs:
        by_unit.setdefault(s["unit"], []).append(s)
    for s in secs:
        build_image(s, args.force)

    rows, built = [], []
    for order, e in enumerate(ENTRIES, 1):
        units = e["units"] if e["units"] is not None else [u for u in by_unit if u.startswith(e["unit_prefix"])]
        units = [u for u in units if u in by_unit]
        if not units:
            assert args.partial, e["slug"]
            continue
        tid = PREFIX + e["slug"]
        sections = []
        for u in units:
            for i, s in enumerate(by_unit[u]):
                sections.append(make_section(s, aram, eng, i == 0))
        captions = OrderedDict()
        for s in sections:
            captions.setdefault(s["scan_pages"][0], f"{e['title'].split(' (')[0]}, {s.pop('_caption')}")
            s.pop("_caption", None)
        ids = [s["section"] for s in sections]
        assert len(ids) == len(set(ids)), ids
        images = list(OrderedDict.fromkeys(p for s in sections for p in s["scan_pages"]))
        sayce = e["plates"] == "saycecowley"
        copy = COPY_OF.get(e["slug"], "toronto")
        intro = e["intro"]
        assert intro, e["slug"]
        entry = {
            "id": tid, "slug": tid, "title": e["title"],
            "language": "Aramaic (Cowley 1923, square script) / English (A. E. Cowley, 1923)",
            "source": (("Sayce and Cowley 1906" if sayce else "Sachau 1911") + " collotype plates of the papyrus + A. E. Cowley, "
                       "Aramaic Papyri of the Fifth Century B.C. (1923): Aramaic text and English translation (public domain)"),
            "description": e["description"],
            "introduction": intro,
            "translator_notes": COMMON_NOTES[:2] + sign_notes(units, aram, by_unit) + e.get("notes", []) + COMMON_NOTES[2:],
            "translation": sections,
            "verification": {
                "scan_source": SC_SOURCE if sayce else SACHAU_SOURCE,
                "scan_license": SC_LICENSE if sayce else SACHAU_LICENSE,
                "scan_manuscript": e["manuscript"],
                "scan_mapping": ("Cowley heads the text with the plate of the first edition; the lines of every section "
                                 "were then found on the plate by reading it (printed label, margin line numbers, first "
                                 "and last legible words, line count), as recorded in each section note."),
                "scan_mapping_urls": [SC_URL if sayce else SACHAU_URL, COWLEY_URL],
                "scan_local_paths": images,
                "original_text_source": f"{COWLEY}, {e['cowley']}; {COPY_NOTES[copy][0]}",
                "original_text_license": PD_COWLEY,
                "translation_source": f"{COWLEY}, {e['cowley']}; {COPY_NOTES[copy][1]}",
                "translation_license": PD_COWLEY,
                "translator": "A. E. Cowley (1923)",
                "verified_date": TODAY,
            },
        }
        (PUB / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
        rows.append({
            "id": tid, "slug": tid, "order": order, "title": e["title"], "author_id": "elephantine-garrison",
            "language": "Aramaic", "era": e["era"], "tradition": e["tradition"], "category": e["category"],
            "date_approx": e["date_approx"], "century": e["century"], "source": entry["source"],
            "description": e["description"], "themes": e["themes"], "is_first_translation": False,
            "status": "published",
            "scans": {"pages": [{"file": p, "caption": captions[p]} for p in images]},
        })
        built.append((tid, len(sections), len(images)))

    # remove published files of entries no longer built (never in --partial)
    if not args.partial:
        keep = {r["id"] for r in rows}
        for f in PUB.glob(f"{PREFIX}*.json"):
            if f.stem not in keep:
                f.unlink()
        used = {x["file"].split("/")[-1] for r in rows for x in r["scans"]["pages"]}
        for f in SCAN_DIR.glob("*.jpg"):
            if f.name not in used:
                f.unlink()

    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX, "label": "Elephantine Papyri",
            "group": "Levant & Israel", "date_sort": -410,
            "author_name": "Jewish garrison of Elephantine (5th century BCE)",
            "source_url": SACHAU_URL,
            "critical_edition": "A. E. Cowley, Aramaic Papyri of the Fifth Century B.C. (1923)",
            "translator_name": "A. E. Cowley (1923)",
            "original_lang_label": "Aramaic · square script (Cowley 1923)",
            "original_lang_code": "arc",
            "edition_label": "",
            "search_terms": "elephantine papyri yeb syene aswan jewish garrison passover letter hananiah yedoniah bagohi "
                            "bigvai temple of yhw yaho sanballat johanan ahiqar ahikar behistun bisitun darius arsames "
                            "mibtahiah marriage contract cowley sachau aramaic",
            "description": "Aramaic papyri of the Jewish garrison on the island of Elephantine in Egypt, 5th century BCE: "
                           "the Passover letter, the petition to the governor of Judah for the rebuilding of the temple "
                           "of YHW with its answer, a marriage contract, the Words of Ahiqar and the Aramaic copy of "
                           "Darius's Behistun inscription, each on photographs of the papyrus with A. E. Cowley's "
                           "Aramaic text and English translation of 1923.",
        },
        "texts": rows,
        "authors": [{
            "id": "elephantine-garrison",
            "name": "Jewish garrison of Elephantine",
            "dates": "5th century BCE",
            "century": -5,
            "era": "Second Temple",
            "tradition": "jewish",
            "language": "Aramaic",
            "bio": "The community of Judean soldiers in Persian service, with their families and their temple of YHW, "
                   "on the island of Elephantine (Yeb) at Aswan in Egypt, whose Aramaic papyri were found from 1893 to 1908.",
        }],
    }
    COLL.parent.mkdir(parents=True, exist_ok=True)
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    for tid, ns, ni in built:
        print(f"wrote {tid}: {ns} sections, {ni} images")
    n_img = len({p for r in rows for pg in [r["scans"]["pages"]] for p in [x["file"] for x in pg]})
    print(f"{len(built)} entries, {sum(b[1] for b in built)} sections, {n_img} image files"
          + (f"; NOT built (not transcribed): {missing}" if missing else ""))


if __name__ == "__main__":
    main()
