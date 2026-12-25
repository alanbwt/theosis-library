#!/usr/bin/env python3
"""
sinaiticus_lxx_english.py - the English beside the Septuagint pages of Codex Sinaiticus.

Rule (COLLECTION_SPEC addendum of 2026-12-24, rules 11 and 12): the English must translate what the
photographed page carries, verse by verse.

What this script does, every time it runs (it is idempotent):

A. Old Testament books whose Greek is the Septuagint and whose English was the King James Version (a
   translation of the Hebrew): Psalms, Proverbs, Ecclesiastes, Song of Songs, Job, Isaiah, Jeremiah,
   Lamentations, the Twelve Prophets, and the fragments of Genesis, Numbers, 1 Chronicles, 2 Esdras and
   Esther. The English column is rebuilt from L. C. L. Brenton, The Septuagint Version of the Old
   Testament (1844; 1851 edition, public domain), eBible.org eng-Brenton USFM
   (data/sources/ebible-eng-Brenton/), a translation of the Greek Septuagint.

B. Tobit. Codex Sinaiticus carries the longer Greek form of the book; the King James Apocrypha, which stood here
   before, translates the shorter form. The English is now D. C. Simpson's translation of the Sinaiticus text (in
   R. H. Charles, The Apocrypha and Pseudepigrapha of the Old Testament, vol. 1, Oxford 1913, public domain),
   transcribed from the page images: data/sources/sinaiticus-ot/tobit-simpson-1913.txt, one line per Greek verse.

C. The other books of the Septuagint that have no Hebrew counterpart in the King James Bible: Judith, Wisdom,
   Sirach and 1 Maccabees (English: King James Version Apocrypha, eBible.org eng-kjv USFM) and 4 Maccabees
   (English as printed with Brenton's Septuagint, eBible.org eng-Brenton USFM). The named translation stays; the
   column is rebuilt so that it holds only verses the codex carries, each beside the Greek verse it renders.

In every entry the sections, the Greek, the photographs and the page notes are left as they are. Only the
English column, the fields that name the translation, the numbering notes, and one sentence at the end of
a section's scan_note ("English column: ...") are written.

How verses are paired
---------------------
The Greek of every entry is numbered as in the Codex Sinaiticus Project transcription (checked against the
project's TEI XML, version 1.95, data/sources/qc-sinaiticus-venetus/sinaiticus_xml_index.json). The
eBible.org text of Brenton is numbered by the Septuagint as well (psalm titles are verse 1, Jeremiah
follows the Greek order, Joel has four chapters, Malachi three), so most verses pair by chapter and verse
number. Sub-verses that eBible letters (Prov. 6:8a-8c, Job 2:9a-9e, Job 42:17a-17e) belong to the verse
whose number they carry and are printed after it with their own labels. Every place where the two
numberings differ is written out below, each with the reason:
  RULES   the translation's verse c:n renders Greek verse c':n' (or a run of Greek verses, or none)
  BEADS   hand pairings for places a rule cannot express
  CUTS    the few verses of the translation that are divided between two Greek verses which stand in
          different sections; the words are the translation's own, in its own order within each part
Three books need a word more. 2 Esdras: Brenton prints its 23 chapters as Ezra (1-10) and Nehemiah (1-13);
the two files are read as one book and Brenton's Nehemiah numbers are shown where they differ. Esther:
both sides letter the verses of the additions alike (EXACT_LABELS), so those pair by the whole label.
Lamentations: the preface, which the transcription numbers 1:0, is Brenton's bracketed preface.

The differences were found by comparing the verse lists of every chapter, by aligning the King James
Apocrypha with the Septuagint-numbered eBible text of the same words, and by the content check below.

Content check (--audit): for every paired verse the script measures how well the English words fit the
Greek words, from the co-occurrence of word stems over all the other paired verses (leave-one-out), and
scores the same Greek verse against the three English verses before and after. A verse whose own English
fits badly, or worse than a neighbour's, is listed in data/sources/sinaiticus-ot/pairing_audit.json. All
listed verses were read; where the pairing was wrong a rule was added, and what remains is explained in
docs/collections/sinaiticus-ot.md.

One-to-one rule: a section never shows an English verse without Greek. A verse of the translation that the
codex does not have as first written is left out and named in the section's scan_note; a verse of the
codex that the translation does not render keeps its Greek and gets a short bracketed marker in the
English column. A Greek verse number under which the first hand wrote nothing (the verse was added by a
later corrector) gets no English. The note gives the reason for a verse left out, read from the
transcription: it stands only in a corrector's hand; or it falls in a gap in the surviving leaves (the
next verse does not begin where the last one ends, or the book begins or breaks off there); or the text
of the codex runs on without it.

Where the translation's own verse number differs from the Greek verse number the English keeps the
translation's number (as scripts/import_lxx_alexandrinus.py does) and the entry's introduction lists the
equivalences under "Numbering".

Where in the build chain: after any importer or fix script that writes verified-sinaiticus-*.json and
before sync_legacy_rows.py and strict_three_parts.py (in build_all.sh: straight after
integrate_collections.py).

Usage (from the repo root):
  python3 scripts/sinaiticus_lxx_english.py            # apply
  python3 scripts/sinaiticus_lxx_english.py --check    # report only; exit 1 if anything would change
  python3 scripts/sinaiticus_lxx_english.py --audit    # write the content check (changes nothing)
  python3 scripts/sinaiticus_lxx_english.py --review   # write side-by-side files for reading (changes nothing)
Book keys may follow to limit a run (for example: --check ps prov).
"""
from __future__ import annotations

import collections
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "translations" / "published"
SRC = ROOT / "data" / "sources"
WORK = SRC / "sinaiticus-ot"
INDEX = SRC / "qc-sinaiticus-venetus" / "sinaiticus_xml_index.json"
BRENTON_URL = "https://ebible.org/details.php?id=eng-Brenton"

# --------------------------------------------------------------------------------------------------
# Books: key -> CSP book number, title, translation, USFM file
# --------------------------------------------------------------------------------------------------
BR, KJ = "ebible-eng-Brenton", "ebible-eng-kjv"
BOOKS = {
    # A. Septuagint with a Hebrew counterpart: Brenton
    "gen": (1, "Genesis", "brenton", f"{BR}/02-GENeng-Brenton.usfm"),
    "num": (3, "Numbers", "brenton", f"{BR}/05-NUMeng-Brenton.usfm"),
    "1chr": (7, "1 Chronicles", "brenton", f"{BR}/14-1CHeng-Brenton.usfm"),
    "2esd": (8, "2 Esdras (Ezra-Nehemiah)", "brenton", f"{BR}/16-EZReng-Brenton.usfm|{BR}/17-NEHeng-Brenton.usfm+10"),
    "esth": (9, "Esther", "brenton", f"{BR}/43-ESGeng-Brenton.usfm"),
    "isa": (14, "Isaiah", "brenton", f"{BR}/24-ISAeng-Brenton.usfm"),
    "jer": (15, "Jeremiah", "brenton", f"{BR}/25-JEReng-Brenton.usfm"),
    "lam": (16, "Lamentations", "brenton", f"{BR}/26-LAMeng-Brenton.usfm"),
    "joel": (17, "Joel", "brenton", f"{BR}/30-JOLeng-Brenton.usfm"),
    "obad": (18, "Obadiah", "brenton", f"{BR}/32-OBAeng-Brenton.usfm"),
    "jonah": (19, "Jonah", "brenton", f"{BR}/33-JONeng-Brenton.usfm"),
    "nahum": (20, "Nahum", "brenton", f"{BR}/35-NAMeng-Brenton.usfm"),
    "hab": (21, "Habakkuk", "brenton", f"{BR}/36-HABeng-Brenton.usfm"),
    "zeph": (22, "Zephaniah", "brenton", f"{BR}/37-ZEPeng-Brenton.usfm"),
    "hag": (23, "Haggai", "brenton", f"{BR}/38-HAGeng-Brenton.usfm"),
    "zech": (24, "Zechariah", "brenton", f"{BR}/39-ZECeng-Brenton.usfm"),
    "mal": (25, "Malachi", "brenton", f"{BR}/40-MALeng-Brenton.usfm"),
    "ps": (26, "Psalms", "brenton", f"{BR}/20-PSAeng-Brenton.usfm"),
    "prov": (27, "Proverbs", "brenton", f"{BR}/21-PROeng-Brenton.usfm"),
    "eccl": (28, "Ecclesiastes", "brenton", f"{BR}/22-ECCeng-Brenton.usfm"),
    "song": (29, "Song of Songs", "brenton", f"{BR}/23-SNGeng-Brenton.usfm"),
    "job": (32, "Job", "brenton", f"{BR}/19-JOBeng-Brenton.usfm"),
    # B. Tobit: Simpson; C. the other Septuagint books outside the Hebrew canon: the named translation stays
    "tobit": (10, "Tobit", "simpson", "sinaiticus-ot/tobit-simpson-1913.txt"),
    "judith": (11, "Judith", "kjva", f"{KJ}/42-JDTeng-kjv.usfm"),
    "1macc": (12, "1 Maccabees", "kjva", f"{KJ}/52-1MAeng-kjv.usfm"),
    "4macc": (13, "4 Maccabees", "brenton4", f"{BR}/59-4MAeng-Brenton.usfm"),
    "wisdom": (30, "Wisdom of Solomon", "kjva", f"{KJ}/45-WISeng-kjv.usfm"),
    "sirach": (31, "Sirach", "kjva", f"{KJ}/46-SIReng-kjv.usfm"),
}
SHORT = {"brenton": "Brenton", "simpson": "Simpson", "kjva": "the King James Apocrypha", "brenton4": "Brenton's Septuagint"}
NO_RENDER = {"brenton": "Brenton's English has no rendering of this verse",
             "simpson": "Simpson's English has no rendering of this verse",
             "kjva": "The King James Apocrypha has no rendering of this verse",
             "brenton4": "Brenton's Septuagint has no rendering of this verse"}

BRENTON_FIELDS = {
    "language": "Greek (Codex Sinaiticus) / English (Brenton)",
    "source": "Codex Sinaiticus folio + transcription (codexsinaiticus.org) + Brenton's English translation of the Septuagint (1851)",
    "translation_source": ("L. C. L. Brenton, The Septuagint Version of the Old Testament (1844; 1851 edition), "
                           f"eBible.org eng-Brenton USFM, {BRENTON_URL}"),
    "translation_license": "public domain (published 1851)",
    "translator": "L. C. L. Brenton (1851)",
    "li": ("<li><strong>English translation:</strong> Sir Lancelot C. L. Brenton, The Septuagint Version of the Old "
           "Testament (1844; 1851 edition), a translation of the Greek Septuagint, public domain, from the "
           "eBible.org text. Each Greek verse stands beside Brenton's English of the same Septuagint verse.</li>"),
    "desc": "English: L. C. L. Brenton's translation of the Septuagint (1851, public domain), from the eBible.org text.",
}

# --------------------------------------------------------------------------------------------------
# Numbering rules: where the translation's own chapter:verse is not the Greek chapter:verse
# --------------------------------------------------------------------------------------------------
# RULES[book] is a list of (own chapter, own label or (first, last) number range, target) where target is
#   (Greek chapter, Greek verse)            the translation's verse renders that Greek verse
#   (Greek chapter, "+k" / "-k")            own verse n renders Greek verse n+k / n-k of that chapter
#   (Greek chapter, (first, last))          the translation's verse renders that run of Greek verses
#   None                                    the translation's verse has no Greek in the codex
# Labels are the translation's own (eBible) labels. Anything not listed pairs by its own chapter and number.
# Books in which the transcription and the translation letter the verses of the additions the same way
# (Esther 1:1a-1s, 3:13a-g ...): there a verse pairs with the verse of exactly the same label.
EXACT_LABELS = {"esth"}
# Books whose surviving text breaks off because the leaves that followed are gone.
BREAKS_OFF = {"gen", "num", "lam"}
_PROV30 = "fghiklmnopqrst"   # eBible letters Rahlfs' Prov. 30:1-14 as Brenton 24:22f-22t (no j)
RULES = {
    "prov": (
        # The Greek order of Proverbs is 24:1-22e, 30:1-14, 24:23-34, 30:15-33, 31:1-9, 25-29, 31:10-31.
        # eBible prints Brenton's chapter 24 in that order and numbers it 24:1-22, 22a-22t, 23-62.
        [(24, f"22{l}", (30, i + 1)) for i, l in enumerate(_PROV30)]
        + [(24, (35, 53), (30, "-20")), (24, (54, 62), (31, "-53"))]
        # Septuagint 20:9a-9c are the Hebrew's 20:20-22, which the transcription numbers 20:20-22
        + [(15, "6", None)]
        + [(20, "9a", (20, 20)), (20, "9b", (20, 21)), (20, "9c", (20, 22))]
    ),
    # Brenton 115:4a is the Septuagint's 115:5 ("I will pay my vows ... all his people"), a verse the codex omits
    "ps": [(115, "4a", (115, 5))],
    # 1 Chronicles 16:23a is Brenton's supplied verse 24, which the codex does not have.
    "1chr": [(16, "23a", None)],
    # 2 Esdras 11-23 is Brenton's Nehemiah 1-13 (read here as chapters 11-23). Brenton's Nehemiah 4:1-5 is
    # Greek 13:33-37 and 4:7-23 is Greek 14:1-17; Nehemiah 9:38 is Greek 20:1 and 10:1-39 is Greek 20:2-40.
    "2esd": [(14, (1, 5), (13, "+32")), (14, (7, 23), (14, "-6")),
             (19, "38", (20, 1)), (20, (1, 39), (20, "+1"))],
    "jer": [
        # Brenton divides the Septuagint's 7:28 in two (7:27 "Therefore thou shalt speak this word to them;")
        (7, "27", (7, 28)),
        # the Septuagint has the Hebrew's 23:7-8 after 23:40; eBible letters them 23:40a-40b
        (23, "40a", (23, 7)), (23, "40b", (23, 8)),
    ],
    # ---- 4 Maccabees (English printed with Brenton's Septuagint)
    "4macc": [
        # the transcription begins chapter 8 two verses earlier than the English (Rahlfs 8:1-2)
        (7, "24", (8, 1)), (7, "25", (8, 2)), (8, "1", (8, 2)), (8, (2, 3), (8, "+1")),
        (8, "4", (8, 5)), (8, "5", (8, (5, 6))), (8, (6, 26), (8, "+1")), (8, "27", (8, (28, 29))),
        # the English joins and divides verses differently in 2:12-14 and 5:6-10
        (2, "12", (2, (12, 13))), (2, "13", (2, 14)),
        (5, "6", (5, (6, 7))), (5, "7", (5, 8)), (5, "8", (5, 9)), (5, "9", (5, 10)),
        # Rahlfs 10:4 and 11:7-8 (eBible 10:3a, 11:6a-6b) are not in the codex
        (10, "3a", None), (11, "6a", None), (11, "6b", None),
        (12, "3", (12, 2)), (12, "4", (12, (3, 4))), (12, "15", (12, 14)), (12, (16, 20), (12, "-1")),
        (18, "6", (18, 5)), (18, "7", (18, (6, 7))),
    ],
    # ---- King James Apocrypha
    "judith": [
        # KJV 16:1 is the Greek 15:14; KJV 16:2-7 are Greek 16:1-6; KJV 16:8 is Greek 16:7-8
        (16, "1", (15, 14)), (16, (2, 7), (16, "-1")), (16, "8", (16, (7, 8))),
    ],
    "wisdom": [
        # KJV 17:9-10 are Greek 17:9; from there KJV runs one ahead to the end of the chapter (KJV 21 = Greek 20)
        (17, "10", (17, 9)), (17, (11, 21), (17, "-1")),
    ],
    "sirach": [
        (6, "1", (5, 15)),                               # KJV 6:1 is the second half of Greek 5:15
        (20, "2", (20, (2, 3))), (20, "3", None),        # KJV 20:3 is a verse of the longer Greek text only
        (22, "7", (22, 9)), (22, "8", (22, 10)), (22, "9", None), (22, "10", None),
        (29, "17", (29, 16)), (29, "18", (29, (17, 18))),
        (33, "16", (33, (16, 17))), (33, (17, 30), (33, "+1")), (33, "31", (33, (32, 33))),
        (35, "5", (35, 4)), (35, (6, 11), (35, "-1")), (35, "12", (35, (11, 12))), (35, "17", (35, (17, 18))),
        (35, "18", (35, (19, 21))), (35, "19", (35, (22, 23))), (35, "20", (35, 24)),
        (36, "2", (36, 1)), (36, (3, 10), (36, "-1")), (36, "11", (36, 10)), (36, (12, 16), (36, "-1")),
        (36, "17", (36, (16, 17))), (36, "26", (36, (26, 27))),
    ],
}

# --------------------------------------------------------------------------------------------------
# Verses of the translation divided between two Greek verses that stand in different sections:
# (book, own chapter, own label) -> the closing words of the first part (the rest is the second part).
# A verse is divided only at a stop in the translation's own punctuation; no word is changed or moved.
# --------------------------------------------------------------------------------------------------
CUTS = {
    ("judith", 10, "8"): "to the exaltation of Jerusalem.",
    ("prov", 15, "5"): "is more prudent.",
    ("prov", 31, "24"): "to the Chananites:",
    ("2esd", 18, "1"): "were settled in their cities;",
    ("jer", 33, "9"): "Thou shalt surely die,",
    ("jer", 13, "8"): "came to me, saying,",
    ("jonah", 2, "7"): "to the clefts of the mountains;",
    ("ps", 64, "6"): "Thou art wonderful in righteousness.",
    ("ps", 9, "30"): "when he draws him after him:",
    ("ps", 18, "6"): "In the sun he has set his tabernacle;",
    ("ps", 48, "11"): "When he shall see wise men dying,",
    ("ps", 87, "6"): "free among the dead,",
    ("isa", 3, "9"): "has been brought low,",
    ("jer", 10, "5"): "that they may not move;",
    ("ps", 52, "5"): "they have not called upon God.",
    ("ps", 91, "15"): "and they shall be prosperous;",
    ("prov", 2, "16"): "from a righteous purpose.",
    ("prov", 8, "32"): "Now then, my son, hear me:",
    ("prov", 25, "9"): "shall reproach thee,",
    ("eccl", 7, "29"): "sought out many devices.",
    ("eccl", 8, "17"): "he shall not be able to find it:",
    ("song", 5, "1"): "his choice berries.",
    ("job", 33, "8"): "the voice of thy words;)",
    ("job", 36, "17"): "full of fatness.",
    ("4macc", 18, "8"): "my chaste virginity;",
    ("wisdom", 14, "16"): "was kept as a law,",
    ("sirach", 20, "16"): "for all my good deeds,",
    ("sirach", 23, "16"): "the third will bring wrath:",
    ("sirach", 39, "17"): "they shall all be sought out:",
    ("sirach", 41, "22"): "and come not near her bed;",
}

# --------------------------------------------------------------------------------------------------
# Hand pairings: (book, Greek chapter) -> list of ([Greek labels], [own (chapter, label[, part]), ...]).
# They replace the automatic pairing for the Greek verses they name; part 1 / 2 is a part of a CUTS verse.
# The Greek verses of one pairing must stand in one section.
# --------------------------------------------------------------------------------------------------
BEADS = {
    # ---- a clause that the translation prints with the neighbouring verse, across a section boundary
    ("judith", 10): [(["8"], [(10, "8", 1)]), (["9"], [(10, "8", 2), (10, "9")])],
    # Brenton's 15:5 ends with the Septuagint's second form of 15:6, the only form the codex has
    ("prov", 15): [(["5"], [(15, "5", 1)]), (["6"], [(15, "5", 2)])],
    # Numbers 6:27 stands in the codex directly after 6:23
    ("num", 6): [(["23"], [(6, "23"), (6, "27")])],
    ("isa", 3): [(["8"], [(3, "8"), (3, "9", 1)]), (["9"], [(3, "9", 2)])],
    ("ps", 52): [(["5"], [(52, "5", 1)]), (["6"], [(52, "5", 2), (52, "6")])],
    ("ps", 91): [(["15"], [(91, "15", 1)]), (["16"], [(91, "15", 2), (91, "16")])],
    ("prov", 2): [(["16"], [(2, "16", 1)]), (["17"], [(2, "16", 2), (2, "17")])],
    ("prov", 25): [(["8"], [(25, "8"), (25, "9", 1)]), (["9"], [(25, "9", 2)])],
    ("eccl", 7): [(["29"], [(7, "29", 1)])],
    ("eccl", 8): [(["1"], [(7, "29", 2), (8, "1")]), (["17"], [(8, "17", 1)])],
    ("eccl", 9): [(["1"], [(8, "17", 2), (9, "1")])],
    ("song", 4): [(["16"], [(4, "16"), (5, "1", 1)])],
    ("song", 5): [(["1"], [(5, "1", 2)])],
    ("job", 33): [(["8"], [(33, "8", 1)]), (["9"], [(33, "8", 2), (33, "9")])],
    ("job", 36): [(["16"], [(36, "16"), (36, "17", 1)]), (["17"], [(36, "17", 2)])],
    ("4macc", 18): [(["8"], [(18, "8", 1)]), (["9"], [(18, "8", 2), (18, "9")])],
    ("wisdom", 14): [(["16"], [(14, "16", 1)]), (["17"], [(14, "16", 2), (14, "17")])],
    ("sirach", 20): [(["16"], [(20, "16", 1)]), (["17"], [(20, "16", 2), (20, "17")])],
    ("sirach", 23): [(["16"], [(23, "16", 1)]), (["17"], [(23, "16", 2), (23, "17")])],
    ("sirach", 39): [(["16"], [(39, "16"), (39, "17", 1)]), (["17"], [(39, "17", 2)])],
    # ---- other hand pairings
    # In the codex the verses stand 1-4, 9, 5, 11 (the Hebrew's 6-8 and 10 are not in the Septuagint).
    # Brenton follows that order and numbers it 4, 5, 9, 9a: his 5 is the end of Greek 4 and the start of
    # Greek 9, his 9a is Greek 5.
    ("jer", 10): [(["4"], [(10, "4"), (10, "5", 1)]), (["5"], [(10, "9a")]), (["9"], [(10, "5", 2), (10, "9")])],
    # Brenton's 7:6 covers Greek 7:6-7, his 7 is Greek 8, his 8-9 are Greek 9
    ("prov", 7): [(["6", "7"], [(7, "6")]), (["8"], [(7, "7")]), (["9"], [(7, "8"), (7, "9")])],
    # Brenton's 8:32 runs on into the first half of Greek 8:34 (the Septuagint has no 8:33)
    ("prov", 8): [(["32"], [(8, "32", 1)]), (["34"], [(8, "32", 2), (8, "34")])],
    # Brenton's verse 2 is the end of Greek verse 1; his verse 3 is Greek verses 2 and 3
    # Lamentations: nothing by hand (the preface is verse 0 on both sides).
    # Esther: the eBible text labels 1:1a as 1; the transcription labels 5:1e as 1r.
    ("esth", 1): [(["1a"], [(1, "1")])],
    ("esth", 5): [(["1r"], [(5, "1e")])],
    # 2 Esdras 17:68-69: the codex has horses and mules (68), asses (69b) and camels (69a), in the order
    # 69b, 68, 69a. Brenton has the asses only (his verse 69).
    # 17:73 ends in the codex with the words that open Brenton's Nehemiah 8:1.
    ("2esd", 17): [(["69b"], [(17, "69")]), (["69a"], []), (["73"], [(17, "73"), (18, "1", 1)])],
    ("2esd", 18): [(["1"], [(18, "1", 2)])],
    # Jeremiah 33:8 ends in the codex with the words that open Brenton's verse 9.
    ("jer", 33): [(["8"], [(33, "8"), (33, "9", 1)]), (["9"], [(33, "9", 2)])],
    # Psalms: the codex ends 9:31's line, 18:5, 48:10 and 87:5 one clause away from Brenton's division.
    ("ps", 9): [(["30"], [(9, "30", 1)]), (["31"], [(9, "30", 2), (9, "31")])],
    ("ps", 18): [(["5"], [(18, "5"), (18, "6", 1)]), (["6"], [(18, "6", 2)])],
    ("ps", 48): [(["10"], [(48, "10"), (48, "11", 1)]), (["11"], [(48, "11", 2)])],
    ("ps", 87): [(["5"], [(87, "5"), (87, "6", 1)]), (["6"], [(87, "6", 2)])],
    ("ps", 64): [(["5"], [(64, "5"), (64, "6", 1)]), (["6"], [(64, "6", 2)])],
    # Jeremiah 13:9 opens in the codex with "Thus saith the Lord", which closes Brenton's verse 8.
    ("jer", 13): [(["8"], [(13, "8", 1)]), (["9"], [(13, "8", 2), (13, "9")])],
    # Jonah 2:6 ends in the codex with the clefts of the mountains, which open Brenton's verse 7.
    ("jonah", 2): [(["6"], [(2, "6"), (2, "7", 1)]), (["7"], [(2, "7", 2)])],
    # Proverbs 31:24-28: Brenton's verse 24 also renders Greek 25; his 25 and 26 are Greek 26 and 27; his 27
    # and 28 together are Greek 28.
    ("prov", 31): [(["24"], [(31, "24", 1)]), (["25"], [(31, "24", 2)]), (["26"], [(31, "25")]),
                   (["27"], [(31, "26")]), (["28"], [(31, "27"), (31, "28")])],
    ("obad", 1): [(["1"], [(1, "1"), (1, "2")]), (["2", "3"], [(1, "3")])],
    # KJV 41:18-22 divide the list of things to be ashamed of differently from the Greek 41:18-25
    ("sirach", 41): [(["18", "19", "20", "21", "22", "23"], [(41, "18"), (41, "19"), (41, "20"), (41, "21")]),
                     (["24"], [(41, "22", 1)]), (["25"], [(41, "22", 2)]),
                     (["26"], [(41, "23")]), (["27"], [(41, "24")])],
}

# --------------------------------------------------------------------------------------------------
# Places where the two columns divide neighbouring verses at a slightly different point (words stand at
# the end of one verse in one column and at the start of the next in the other) and nothing is moved:
# either both verses stand in one section, or the words are a phrase inside a clause of the translation,
# which is not divided. The entry says so. (book, chapter) -> [Greek verse run, ...]
# --------------------------------------------------------------------------------------------------
STRADDLE = {
    ("isa", 19): ["24-25"],
    ("isa", 24): ["15-16"],
    ("isa", 34): ["10-11"],
    ("isa", 37): ["2-3"],
    ("isa", 44): ["8-9"],
    ("isa", 53): ["10-11"],
    ("hab", 3): ["3-4", "5-6", "6-7"],
    ("zeph", 3): ["12-13"],
    ("mal", 3): ["6-7", "9-10"],
    ("job", 19): ["2-3"],
    ("jer", 34): ["18-19"],
    ("jer", 39): ["13-14"],
    ("ps", 48): ["9-10"],
    ("ps", 39): ["10-11"],
    ("4macc", 16): ["11-12"],
    ("wisdom", 17): ["17-18"],
    ("sirach", 38): ["7-8", "33-34"],
    ("sirach", 46): ["5-6"],
    ("sirach", 51): ["10-12"],
    ("gen", 22): ["21-23"],
    ("1macc", 9): ["66-67"],
    ("2esd", 10): ["3-4"],
    ("4macc", 17): ["21-22"],
    ("4macc", 18): ["18-19"],
    ("isa", 10): ["22-23"],
    ("job", 3): ["1-2"],
    ("job", 12): ["5-6"],
    ("job", 18): ["11-12", "19-20"],
    ("job", 38): ["26-27"],
    ("jer", 49): ["15-16"],
    ("prov", 3): ["3-4"],
    ("prov", 5): ["2-3"],
    ("prov", 16): ["26-27"],
    ("prov", 22): ["17-18"],
    ("prov", 23): ["7-8", "30-31"],
    ("prov", 31): ["3-4"],
    ("ps", 16): ["3-4", "7-8"],
    ("ps", 33): ["17-18"],
    ("ps", 43): ["21-22"],
    ("ps", 58): ["13-14"],
    ("ps", 70): ["18-19"],
    ("ps", 89): ["11-12", "14-15"],
    ("ps", 94): ["7-8"],
    ("ps", 101): ["7-8"],
    ("ps", 105): ["28-29"],
    ("ps", 138): ["4-5"],
    ("ps", 145): ["7-9"],
    ("song", 6): ["6-7"],
    ("wisdom", 2): ["14-15"],
    ("wisdom", 3): ["12-13", "17-18"],
    ("wisdom", 4): ["14-15", "18-19"],
    ("wisdom", 5): ["3-4"],
    ("wisdom", 12): ["3-6"],
    ("wisdom", 18): ["15-16"],
    ("judith", 6): ["2-3"],
    ("1macc", 11): ["69-70"],
    ("1macc", 14): ["14-15", "26-27"],
    ("sirach", 40): ["4-5"],
    ("sirach", 41): ["3-4"],
    ("sirach", 43): ["17-18"],
    ("sirach", 47): ["23-24"],
    ("sirach", 48): ["15-16"],
    ("gen", 24): ["18-19"],
    ("prov", 24): ["9-10"],
    ("wisdom", 10): ["19-20"],
}

# --------------------------------------------------------------------------------------------------
# Greek verses where the codex has words that the translation does not render (a repeated clause, a
# doublet, a heading for a speaker in the Song). The library writes no English of its own, so the Greek
# stands alone and the entry says so. (book, chapter) -> [Greek verse, ...]
# --------------------------------------------------------------------------------------------------
GREEK_MORE = {
    ("1chr", 11): ["8"], ("1chr", 12): ["4"], ("2esd", 17): ["33"], ("esth", 9): ["19"], ("isa", 17): ["8"],
    ("jer", 16): ["17"], ("jer", 28): ["42"], ("jer", 36): ["11"], ("job", 9): ["7"], ("judith", 1): ["7"],
    ("judith", 9): ["10"], ("ps", 15): ["9"], ("ps", 69): ["2"], ("ps", 138): ["23"], ("sirach", 30): ["16"],
    ("sirach", 44): ["13"], ("wisdom", 3): ["18"], ("wisdom", 10): ["19"],
}

# --------------------------------------------------------------------------------------------------
# Sections whose Greek and English could not be paired with confidence: (entry id, section) -> reason.
# The English of such a section is a marker, not a translation. (None.)
# --------------------------------------------------------------------------------------------------
UNPAIRED = {}
UNPAIRED_MARKER = "The English for these verses could not be matched to the Greek and is not shown"

# --------------------------------------------------------------------------------------------------
# Tobit: D. C. Simpson's English of the codex's own (longer) form
# --------------------------------------------------------------------------------------------------
SIMPSON_URL = "https://archive.org/details/apocryphapseudep01charuoft"
SIMPSON_FIELDS = {
    "language": "Greek (Codex Sinaiticus) / English (Simpson)",
    "source": "Codex Sinaiticus folio + transcription (codexsinaiticus.org) + D. C. Simpson's English translation of the Sinaiticus text of Tobit (1913)",
    "translation_source": ("D. C. Simpson, The Book of Tobit, in R. H. Charles (ed.), The Apocrypha and Pseudepigrapha of the "
                           f"Old Testament in English, vol. 1 (Oxford, 1913), pp. 202-241; transcribed from the page images at {SIMPSON_URL}"),
    "translation_license": "public domain (published 1913)",
    "translator": "D. C. Simpson (1913)",
    "li": ("<li><strong>English translation:</strong> D. C. Simpson, The Book of Tobit, in R. H. Charles (ed.), The "
           "Apocrypha and Pseudepigrapha of the Old Testament in English, vol. 1 (Oxford, 1913), pp. 202-241, public "
           "domain. Simpson translates the text of Codex Sinaiticus itself. Transcribed from the page images of the "
           "book.</li>"),
    "desc": "English: D. C. Simpson's translation of the Sinaiticus text of Tobit (Oxford, 1913, public domain).",
    "recension": ("<p><strong>Recension:</strong> Tobit survives in two Greek forms. Codex Sinaiticus is the main Greek "
                  "witness to the <em>longer</em> form (GII); Codex Vaticanus and Codex Alexandrinus have the "
                  "<em>shorter</em> form (GI), which the King James Apocrypha translates. The English here is Simpson's "
                  "translation of the longer form.</p>"
                  "<p><strong>Signs in the English:</strong> Words between ‹ › are not in the codex: Simpson added them "
                  "from other witnesses. Words in heavy type are places where he corrected the codex. Words in italics "
                  "are supplied for the sense. Empty square brackets show where he left out words that the codex has. "
                  "The notes to each section give the reading of the codex where the difference matters.</p>"),
}
SIMPSON_NUMBERING = ("The verse numbers in both columns are those of the Codex Sinaiticus Project transcription. Simpson's "
                     "own numbers differ from them in places; his words are unchanged and are divided where the Greek "
                     "verses divide.")
# (chapter, section) -> what a reader of that section must know. One sentence each, no full stop inside.
SIMPSON_NOTES = {
    (2, "2.11-14"): "for the words in heavy type in verse 12 the codex has a phrase that Simpson takes to be corrupt",
    (4, "4.1-8"): ("the codex passes from verse 7 straight to the middle of verse 19, so verses 8-18 are on neither side; "
                   "for verses 6-7 Simpson follows Codex Vaticanus, and the codex itself speaks in the plural, of those who do the truth and "
                   "prosper in their works"),
    (4, "4.17-21"): ("the codex has nothing of verses 17-18 or of the first part of verse 19; in verse 19 the codex reads "
                     "simply that the Lord will give them good counsel, and Simpson has fitted the words to the text of Codex "
                     "Vaticanus"),
    (5, "5.1-8"): ("in verse 6 the codex says that Gabael lives in Ecbatana, where Simpson corrects to Rages, and the end of "
                   "the verse, from the second mention of Rages, was written by a scribe of the codex over earlier "
                   "writing that can no longer be read"),
    (6, "6.11-15"): "in verse 13, where Simpson first has Rages, the codex has the name Raguel",
    (11, "11.1-5"): "in verse 4 the codex has the Lord where Simpson corrects to the dog",
    (11, "11.11-15"): ("the empty brackets in verse 14 stand for two phrases of the codex that Simpson leaves out, upon us and "
                       "and blessed are all the angels"),
    (11, "11.16-19"): "in verse 19 the codex has the plural, his cousins, and the brackets mark Simpson's change",
    (13, "13.1-5"): ("the clause after the dots in verse 5 stands in Simpson's verse 6, between When ye turn unto him and With "
                     "your whole heart, and is printed here because the Greek has it in verse 5"),
    (13, "13.6-10"): ("the dots in verse 6 mark the clause printed with verse 5; the codex passes from verse 7 straight to verse "
                      "11, so verses 8-10 are on neither side"),
    (13, "13.11-15"): "in verse 11 the codex reads and again thy tabernacle shall be builded",
    (13, "13.16-18"): "in verse 17 the codex has a word for the city where Simpson reads again",
    (14, "14.1-5"): "in verse 4 the codex says of the brethren that they will all be reckoned, where Simpson corrects to a sentence about God",
    (14, "14.6-10"): ("the empty brackets in verse 9 stand for the words righteousness and, which the codex has; the numbering "
                      "of the transcription has no verse 8, whose words stand in verse 9"),
    (14, "14.11-15"): "in verse 15 the codex names Ahikar as king of Media, where Simpson corrects to Nebuchadnezzar",
}
# Tobit 5:6: the first hand is erased and scribe S1 wrote the end of the verse; the entry's Greek broke off in the
# middle of S1's words. They are completed from the transcription.
TOBIT_5_6 = ("κεινται γαρ εν τω", "κεινται γαρ εν τω ορει εκβατανα εν μεϲω τω πεδιω")


SUP = re.compile(r"<sup>([^<]+)</sup>")
TAG = re.compile(r"<[^>]+>")
NOTE_LEAD = " English column: "
NOTE_RE = re.compile(r" English column: [^.]*\.")
# An older sentence in two scan notes (Tobit 4, 4 Maccabees 7) that named verses "not present" by the
# translation's number. The English column sentence now says what is left out, by content; the older
# sentence is taken out so that a note does not give two different verse ranges.
OLD_ABSENT_RE = re.compile(r" (?:Tobit|4 Maccabees) [\d:,\- ]+: not present in Codex Sinaiticus as transcribed by the "
                           r"Codex Sinaiticus Project\. These verses are not in the Codex Sinaiticus Project "
                           r"transcription\. The page shown, [^;]*; positions from the Codex Sinaiticus Project XML "
                           r"transcription \(v1\.95\)\.")


# --------------------------------------------------------------------------------------------------
# Sources
# --------------------------------------------------------------------------------------------------
_usfm = {}


def usfm(rel):
    """{chapter: {label: text}} in file order. Labels are the file's own ('8', '8a'). Text on paragraph
    lines that follow a verse without a new verse marker belongs to that verse. Footnotes and cross
    references are dropped; the markers of supplied words (\\add) and small capitals are removed and the
    words kept. 'a|b+10' reads file a and then file b with 10 added to its chapter numbers (2 Esdras:
    Brenton prints chapters 11-23 as Nehemiah 1-13)."""
    if rel in _usfm:
        return _usfm[rel]
    if "|" in rel:
        out = collections.OrderedDict()
        for part in rel.split("|"):
            name, _, add = part.partition("+")
            for c, vs in usfm(name).items():
                out[c + int(add or 0)] = vs
        _usfm[rel] = out
        return out
    out, ch, cur = collections.OrderedDict(), 0, None
    if rel.endswith(".txt"):                  # Simpson: one line per Greek verse, "c:v words"
        for line in (SRC / rel).read_text(encoding="utf-8").splitlines():
            m = re.match(r"(\d+):(\d+) (.+)$", line)
            if m:
                t = re.sub(r"_([^_]+)_", r"<em>\1</em>", m.group(3).strip())
                t = re.sub(r"\*([^*]+)\*", r"<strong>\1</strong>", t)
                out.setdefault(int(m.group(1)), collections.OrderedDict())[m.group(2)] = t
        _usfm[rel] = out
        return out
    for line in (SRC / rel).read_text(encoding="utf-8").splitlines():
        m = re.match(r"\\c (\d+)", line)
        if m:
            ch, cur = int(m.group(1)), None
            out.setdefault(ch, collections.OrderedDict())
            continue
        if re.match(r"\\(id|ide|h|toc\d|mt\d?|ms\d?|s\d?|cl|r|rem)\b", line):
            continue
        parts = re.split(r"\\v (\d+[a-z]?)\s*", line)
        segs = [(None, parts[0])] + [(parts[i], parts[i + 1]) for i in range(1, len(parts), 2)]
        for lab, t in segs:
            t = re.sub(r"\\f\s.*?\\f\*", "", t)
            t = re.sub(r"\\x\s.*?\\x\*", "", t)
            t = re.sub(r"\\\+?[a-z]+\d?\*?\s?", " ", t)
            t = re.sub(r"\s+", " ", t).strip()
            t = re.sub(r"\s+([,.;:!?])", r"\1", t)
            if lab is not None:
                cur = lab
                out[ch].setdefault(cur, "")
            elif cur is None and t and ch and rel.split("/")[-1].startswith("26-LAM") and line.startswith("\\p"):
                cur = "0"                 # the preface of Lamentations, which the transcription numbers 1:0
                out[ch].setdefault(cur, "")
            if t and cur is not None and ch:
                out[ch][cur] = (out[ch][cur] + " " + t).strip()
    _usfm[rel] = out
    return out


_idx = None


def xml_index():
    global _idx
    if _idx is None:
        _idx = json.loads(INDEX.read_text(encoding="utf-8"))
    return _idx


_xml_has = {}


def codex_has(csp, c, n):
    """'text' if the transcription has first-hand letters for verse c:n (any sub-verse), 'corr' if the
    verse is there only in a later hand, '' if the transcription has no such verse."""
    if csp not in _xml_has:
        d = {}
        for k, v in xml_index()["verses"].items():
            b, cc, vv = k.split("|")
            if int(b) != csp:
                continue
            key = (int(cc), int(re.match(r"\d+", vv).group(0)))
            has = "text" if re.search(r"[Ͱ-Ͽἀ-῿]", v["text"]) else "corr"
            if d.get(key) != "text":
                d[key] = has
        _xml_has[csp] = d
    return _xml_has[csp].get((c, n), "")


_pos = {}


def _positions(csp):
    """{(chapter, verse): (start, end)} of the first-hand text of every verse of a book, each a tuple
    (page order, column, line), from the transcription's page-column-line references."""
    if csp not in _pos:
        order = {pg["id"]: i for i, pg in enumerate(xml_index()["pages"])}
        d = {}
        for k, v in xml_index()["verses"].items():
            b, cc, vv = k.split("|")
            if int(b) != csp or not v["text"].strip():
                continue
            key = (int(cc), int(re.match(r"\d+", vv).group(0)))
            for a, z in v["pos"].values():
                pa, pz = a.rsplit("-", 2), z.rsplit("-", 2)
                A, Z = (order[pa[0]], int(pa[1]), int(pa[2])), (order[pz[0]], int(pz[1]), int(pz[2]))
                st, en = d.get(key, (A, Z))
                d[key] = (min(st, A), max(en, Z))
        _pos[csp] = d
    return _pos[csp]


def _adjacent(end, start):
    """Does a verse that starts at `start` follow straight on a verse that ends at `end`? Positions are
    (page order, column, line). Same or next line; or the top of the next column; or the top of the next
    page, if that page is the next side of the same leaf or the first side of the next leaf."""
    (p1, c1, l1), (p2, c2, l2) = end, start
    if p1 == p2 and c1 == c2:
        return 0 <= l2 - l1 <= 1
    if p1 == p2 and c2 == c1 + 1:
        return l2 == 1 and l1 >= 46
    if p2 == p1 + 1 and c2 == 1 and l2 == 1 and l1 >= 46 and c1 in (2, 4):
        ids = [pg["id"] for pg in xml_index()["pages"]]
        m1, m2 = (re.match(r"Q(\d+)-(\d+)([rv])$", ids[x]) for x in (p1, p2))
        if not (m1 and m2):
            return True
        (q1, f1, s1), (q2, f2, s2) = ((int(m.group(1)), int(m.group(2)), m.group(3)) for m in (m1, m2))
        return ((q1, f1) == (q2, f2) and (s1, s2) == ("r", "v")) or \
               (s1, s2) == ("v", "r") and ((q1 == q2 and f2 == f1 + 1) or (q2 == q1 + 1 and f2 == 1 and f1 == 8))
    return False


def gap_in_leaves(csp, c, upto, book=None):
    """True if text is lost where the translation's verse c:upto would stand: the verse that follows in the
    codex does not begin where the verse before it ends (the leaf is damaged or gone). Also true before the
    first surviving verse of a book, and after the last one of a book in BREAKS_OFF. Where the chapter has
    no verse before the place, the question is whether anything in the book ends just before the next
    surviving verse."""
    pos = _positions(csp)
    if not any(k <= (c, upto) for k in pos):
        return bool(pos)
    here = sorted(k for k in pos if k[0] == c and k[1] <= upto)
    after = sorted(k for k in pos if k > (c, upto))
    if not after:
        return book in BREAKS_OFF
    start = pos[after[0]][0]
    if not here:
        return not any(_adjacent(pos[k][1], start) for k in pos if k != after[0])
    return not _adjacent(pos[here[-1]][1], start)


def _num(label):
    return int(re.match(r"\d+", label).group(0))


def _rule_target(book, c, lab):
    """(Greek chapter, first Greek verse, last Greek verse) for the translation's own verse c:lab,
    None if a rule says the codex has no such verse, 'default' if no rule names it."""
    n = _num(lab)
    for rc, rl, tgt in RULES.get(book, ()):
        if rc != c:
            continue
        hit = (rl == lab) if isinstance(rl, str) else (lab.isdigit() and rl[0] <= n <= rl[1])
        if not hit:
            continue
        if tgt is None:
            return None
        gc, gv = tgt
        if isinstance(gv, str):
            return (gc, n + int(gv), n + int(gv))
        if isinstance(gv, tuple):
            return (gc, gv[0], gv[1])
        return (gc, gv, gv)
    return "default"


TRIMS_FILE = WORK / "english-trims.txt"
TRIM_SIGN = "[…]"
_trims = None


def trims():
    """{(book, own chapter, own label): ('D' | 'K', [span, ...])} from data/sources/sinaiticus-ot/english-trims.txt."""
    global _trims
    if _trims is None:
        _trims = {}
        for line in TRIMS_FILE.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            m = re.match(r"(\S+) (\d+):(\w+) ([DK]) (.+)$", line)
            if not m or (m.group(1), int(m.group(2)), m.group(3)) in _trims:
                raise SystemExit(f"{TRIMS_FILE.name}: cannot read, or a second line for the same verse: {line}")
            _trims[(m.group(1), int(m.group(2)), m.group(3))] = (m.group(4), m.group(5).split(" / "))
    return _trims


def trimmed(book, c, lab, text):
    """The verse without the words that have no Greek on the page: D names the words left out, K the words
    kept. A span is quoted from the verse, or given as 'first words .. last words'. Nothing is reworded; every
    place where words are left out carries the sign […]."""
    if (book, c, lab) not in trims():
        return text
    how, spans = trims()[(book, c, lab)]
    runs, at = [], 0
    for sp in spans:
        a, _, z = sp.partition(" .. ")
        i = text.find(a, at)
        j = text.find(z, i + len(a)) + len(z) if z else i + len(a)
        if i < 0 or j < i + len(a):
            raise SystemExit(f"{TRIMS_FILE.name}: {book} {c}:{lab}: these words are not in the verse: {sp}")
        runs.append((i, j))
        at = j
    if how == "D":
        keep, at = [], 0
        for i, j in runs:
            keep.append((at, i))
            at = j
        keep.append((at, len(text)))
    else:
        keep = runs
    out, at = "", 0
    for i, j in keep:
        piece = text[i:j].strip()
        if not re.search(r"\w", piece):
            continue
        if re.search(r"\w", text[at:i]):
            out += f" {TRIM_SIGN}"
        out += (" " if out else "") + piece
        at = j
    if re.search(r"\w", text[at:]):
        out += f" {TRIM_SIGN}"
    return out.strip()


_tr = {}
_by_label = {}
_BOOK = [None]          # the book being rebuilt (own_label needs it for 2 Esdras)


def translation(book):
    """-> (verses, by_greek, covered).
    verses: dicts {c, lab, text, g, drop} in file order; g = Greek (chapter, verse) the verse is printed
    beside, None when a rule drops it. by_greek: {(chapter, verse): [verses in file order]}.
    covered: {(chapter, verse): (own chapter, own label)} for the further Greek verses a verse renders."""
    if book in _tr:
        return _tr[book]
    rel = BOOKS[book][3]
    verses, by, covered = [], collections.defaultdict(list), {}
    _by_label[book] = {}
    for c, vs in usfm(rel).items():
        for lab, text in vs.items():
            if not text:
                continue
            text = trimmed(book, c, lab, text)
            tgt = _rule_target(book, c, lab)
            v = {"c": c, "lab": lab, "text": text, "g": None, "drop": False}
            if tgt is None:
                v["drop"] = True
            else:
                gc, first, last = (c, _num(lab), _num(lab)) if tgt == "default" else tgt
                v["g"] = (gc, first)
                by[(gc, first)].append(v)
                if tgt == "default":
                    _by_label[book][(c, lab)] = v
                for k in range(first + 1, last + 1):
                    covered[(gc, k)] = (c, lab)
            verses.append(v)
    _tr[book] = (verses, by, covered)
    return _tr[book]


def verse_part(book, c, lab, part=0):
    """One verse of the translation, or part 1 / 2 of a verse named in CUTS."""
    text = trimmed(book, c, lab, usfm(BOOKS[book][3])[c][lab])
    if part:
        cut = CUTS[(book, c, lab)]
        at = text.find(cut) + len(cut)
        if text.count(cut) != 1 or at >= len(text):
            raise SystemExit(f"CUTS {book} {c}:{lab}: the words given must stand once in the verse, before its end")
        text = text[:at].strip() if part == 1 else text[at:].strip()
    return {"c": c, "lab": lab, "text": text, "part": part}


# --------------------------------------------------------------------------------------------------
# Entries
# --------------------------------------------------------------------------------------------------
def entry_files(book):
    fs = [p for p in PUB.glob(f"verified-sinaiticus-{book}-*.json") if re.fullmatch(rf"verified-sinaiticus-{book}-\d+", p.stem)]
    return sorted(fs, key=lambda p: int(p.stem.rsplit("-", 1)[1]))


def greek_verses(sec, ch):
    """[(label, chapter, number, suffix, body)] of the Greek verses of one section."""
    parts = SUP.split(sec.get("original_text") or "")
    out = []
    for i in range(1, len(parts), 2):
        lab = parts[i]
        c, v = (int(lab.split(":")[0]), lab.split(":")[1]) if ":" in lab else (ch, lab)
        m = re.match(r"(\d+)([a-z]*)$", v)
        out.append((lab, c, int(m.group(1)), m.group(2), parts[i + 1]))
    return out


def plain(s):
    return re.sub(r"\s+", " ", TAG.sub(" ", s or "")).strip()


def is_marker(body):
    b = plain(body)
    return b.startswith("[") and b.endswith("]") and b.count("[") == 1


def own_label(v, ch):
    """The translation's own label of a verse, as printed in the entry of Greek chapter ch. In 2 Esdras the
    translation's chapters 11-23 are Brenton's Nehemiah 1-13 and are named by Brenton's number."""
    if v["c"] == ch:
        return v["lab"]
    c = v["c"] - 10 if _BOOK[0] == "2esd" and v["c"] > 10 else v["c"]
    return f"{c}:{v['lab']}"


def pair_entry(book, ch, d):
    """Pair every Greek verse of the entry with the translation.
    -> (sections, used). sections: per section a list of pairings {"g": [(label, chapter, number), ...],
    "e": [verse dicts], "mk": None | "NORENDER" | marker text}. used: {(own chapter, own label, part):
    section index} for every verse of the translation that is printed."""
    _, by, covered = translation(book)
    _BOOK[0] = book
    hand = {}
    for (b, c), beads in BEADS.items():
        if b == book:
            for gl, el in beads:
                for lab in gl:
                    hand[(c, lab)] = (tuple(gl), el)
    used, out, hand_done = {}, [], {}
    for si, sec in enumerate(d["translation"]):
        beads, by_own, by_num = [], {}, {}
        for lab, c, n, suf, body in greek_verses(sec, ch):
            vlab, g = f"{n}{suf}", (lab, c, n)
            if not plain(body):
                continue                      # a verse number under which the first hand wrote nothing
            if is_marker(body):
                beads.append({"g": [g], "e": [], "mk": plain(body)})
                continue
            if (c, vlab) in hand:
                gl, el = hand[(c, vlab)]
                if (c, gl) in hand_done:
                    psi, pb = hand_done[(c, gl)]
                    if psi != si:
                        raise SystemExit(f"{d['id']}: the hand pairing of Greek {c}:{'+'.join(gl)} crosses a section")
                    pb["g"].append(g)
                    continue
                evs = []
                for item in el:
                    part = item[2] if len(item) > 2 else 0
                    evs.append(verse_part(book, item[0], item[1], part))
                    used[(item[0], item[1], part)] = si
                bead = {"g": [g], "e": evs, "mk": None if evs else "NORENDER"}
                hand_done[(c, gl)] = (si, bead)
                beads.append(bead)
                continue
            mine = by.get((c, n), [])
            if book in EXACT_LABELS:
                mine = [_by_label[book][(c, vlab)]] if (c, vlab) in _by_label[book] else []
            evs = [v for v in mine if not any((v["c"], v["lab"], pt) in used for pt in (0, 1, 2))]
            if evs:
                bead = {"g": [g], "e": [dict(v, part=0) for v in evs], "mk": None}
                for v in evs:
                    used[(v["c"], v["lab"], 0)] = si
                    by_own[(v["c"], v["lab"])] = bead
                by_num[(c, n)] = bead
                beads.append(bead)
                continue
            if (c, n) in by_num and book not in EXACT_LABELS:   # second part of a verse the transcription divides (16a, 16b)
                by_num[(c, n)]["g"].append(g)
                continue
            cov = covered.get((c, n))
            if cov and cov in by_own:         # rendered by a verse of the translation printed just before
                by_own[cov]["g"].append(g)
                continue
            if (cov and (cov[0], cov[1], 0) in used) or mine:
                raise SystemExit(f"{d['id']} section {sec.get('section')}: the English of Greek {c}:{vlab} "
                                 f"is printed in an earlier section; divide the verse (CUTS) or pair by hand")
            beads.append({"g": [g], "e": [], "mk": "NORENDER"})
        out.append(beads)
    present = {(c, f"{n}{suf}") for sec in d["translation"] for _, c, n, suf, body in greek_verses(sec, ch) if plain(body)}
    for (c, vlab) in hand:
        if (c, vlab) not in present:
            continue
        for v in by.get((c, _num(vlab)), []):
            if book in EXACT_LABELS:
                continue
            if not any((v["c"], v["lab"], pt) in used for pt in (0, 1, 2)):
                raise SystemExit(f"{d['id']}: {v['c']}:{v['lab']} of the translation belongs to hand-paired "
                                 f"Greek {c}:{vlab} and is not placed")
    return out, used


def fmt_runs(nums):
    """[6, 7, 8, 10] -> '6-8 and 10'"""
    runs = []
    for n in nums:
        if runs and n == runs[-1][1] + 1:
            runs[-1][1] = n
        else:
            runs.append([n, n])
    parts = [f"{a}" if a == b else f"{a}-{b}" for a, b in runs]
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def label_runs(labels):
    """['1', '2', '3', '5a'] -> '1-3 and 5a' (labels in order)."""
    runs = []
    for l in labels:
        if l.isdigit() and runs and runs[-1][1].isdigit() and int(l) == int(runs[-1][1]) + 1:
            runs[-1][1] = l
        else:
            runs.append([l, l])
    parts = [a if a == b else f"{a}-{b}" for a, b in runs]
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


# Psalms: Septuagint number -> Hebrew number(s)
def hebrew_psalm(lxx):
    if lxx <= 8 or 148 <= lxx <= 150:
        return str(lxx), None
    if lxx == 9:
        return "9-10", "Psalms 9 and 10"
    if 10 <= lxx <= 112:
        return str(lxx + 1), f"Psalm {lxx + 1}"
    if lxx == 113:
        return "114-115", "Psalms 114 and 115"
    if lxx == 114:
        return "116:1-9", "Psalm 116:1-9"
    if lxx == 115:
        return "116:10-19", "Psalm 116:10-19"
    if 116 <= lxx <= 145:
        return str(lxx + 1), f"Psalm {lxx + 1}"
    if lxx == 146:
        return "147:1-11", "Psalm 147:1-11"
    if lxx == 147:
        return "147:12-20", "Psalm 147:12-20"
    return "", ""        # 151: not in the Hebrew Psalter


def left_out(book, ch, used, d):
    """Verses of the translation that belong to this chapter and have no Greek in the codex as first
    written: [(own chapter, own label, kind, section index)]. kind: 'corr' the verse stands in the codex in
    a later corrector's hand; 'lost' it falls in a gap in the surviving leaves; 'none' the codex runs on
    without it. A 'corr' verse is noted on the section that holds its (empty) verse number; any other on
    the section that holds the verse of the translation printed before it (the first if none)."""
    empty_at = {}
    for si, sec in enumerate(d["translation"]):
        for lab, c, n, suf, body in greek_verses(sec, ch):
            if not plain(body):
                empty_at[(c, n)] = si
    csp = BOOKS[book][0]
    verses, _, _ = translation(book)
    sec_of = {}
    for (c, lab, part), si in used.items():
        sec_of[(c, lab)] = max(si, sec_of.get((c, lab), 0))
    out, pending, last = [], [], None
    for v in verses:
        key = (v["c"], v["lab"])
        if key in sec_of:
            last = sec_of[key]
            out += [it + (last,) for it in pending]
            pending = []
            continue
        if v["drop"]:
            if v["c"] != ch:
                continue
            kind = "lost" if gap_in_leaves(csp, ch, _num(v["lab"]), book) else "none"
        else:
            gc, gn = v["g"]
            if gc != ch:
                continue
            has = codex_has(csp, gc, gn)
            if has == "text":
                continue         # the codex has it: it belongs to another entry or is not in the library yet
            kind = "corr" if has == "corr" else ("lost" if gap_in_leaves(csp, gc, gn, book) else "none")
            if (gc, gn) in empty_at:
                out.append((v["c"], v["lab"], kind, empty_at[(gc, gn)]))
                continue
        item = (v["c"], v["lab"], kind)
        if last is None:
            pending.append(item)
        else:
            out.append(item + (last,))
    return out + [it + (0,) for it in pending]


def _letter_runs(labs):
    """['22f', '22g', '22h', '35', '36'] -> '22f-22h and 35-36'."""
    out, i = [], 0
    while i < len(labs):
        j = i
        if labs[i].isdigit():
            while j + 1 < len(labs) and labs[j + 1].isdigit() and int(labs[j + 1]) == int(labs[j]) + 1:
                j += 1
        else:
            while j + 1 < len(labs) and not labs[j + 1].isdigit() and _num(labs[j + 1]) == _num(labs[i]):
                j += 1
        out.append(labs[i] if j == i else f"{labs[i]}-{labs[j]}")
        i = j + 1
    return out[0] if len(out) == 1 else ", ".join(out[:-1]) + " and " + out[-1]


def ref_runs(labels, ch):
    """['11', '12', '11:1'] in chapter 10 -> '10:11-12 and 11:1' (each chapter named once)."""
    groups = []
    for l in labels:
        c, v = (int(l.split(":")[0]), l.split(":")[1]) if ":" in l else (ch, l)
        if groups and groups[-1][0] == c:
            if groups[-1][1][-1] != v:
                groups[-1][1].append(v)
        else:
            groups.append((c, [v]))
    parts = [f"{c}:{label_runs(vs)}" for c, vs in groups]
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def _shown(v, ch):
    return own_label(v, ch) + ({1: " (first part)", 2: " (second part)"}.get(v.get("part"), ""))


def rebuild(book, ch, d):
    """New entry dict for one published entry (the input is not modified)."""
    d = json.loads(json.dumps(d, ensure_ascii=False))
    _BOOK[0] = book
    csp, title, kind, rel = BOOKS[book]
    short = SHORT[kind]
    secs = d["translation"]
    if book == "tobit" and ch == 5:
        for sec in secs:
            if TOBIT_5_6[1] not in sec["original_text"]:
                sec["original_text"] = sec["original_text"].replace(*TOBIT_5_6)
    paired, used = pair_entry(book, ch, d)
    has_greek = any(b["g"] for beads in paired for b in beads)
    omitted = left_out(book, ch, used, d) if has_greek else []
    sec_omit = collections.defaultdict(list)
    for oc, olab, okind, si in omitted:
        sec_omit[si].append((oc, olab, okind))
    renum, markers, norender, table = [], 0, [], []
    for si, (sec, beads) in enumerate(zip(secs, paired)):
        sec_renum = False
        shown = []
        if (d["id"], str(sec.get("section"))) in UNPAIRED:
            sec["text"] = f"<em>[{UNPAIRED_MARKER}.]</em>"
        else:
            parts = []
            for b in beads:
                glab = b["g"][0][0]
                if b["mk"] == "NORENDER":
                    parts.append(f"<sup>{glab}</sup><em>[{NO_RENDER[kind]}.]</em>")
                    markers += 1
                    norender.append(glab)
                elif b["mk"]:
                    parts.append(f"<sup>{glab}</sup><em>{b['mk']}</em>")
                else:
                    for v in b["e"]:
                        parts.append(f"<sup>{own_label(v, ch)}</sup>{v['text']}")
                        shown.append(own_label(v, ch))
                    gnums = {(c, n) for _, c, n in b["g"]}
                    enums = {(v["c"], _num(v["lab"])) for v in b["e"]}
                    if not (len(gnums) == 1 and gnums == enums and not any(v.get("part") for v in b["e"])):
                        renum.append(([g[0] for g in b["g"]], [_shown(v, ch) for v in b["e"]]))
                        table.append({"section": str(sec.get("section")), "greek": [g[0] for g in b["g"]],
                                      "english": [_shown(v, ch) for v in b["e"]]})
                        sec_renum = True
            sec["text"] = " ".join(parts)
        note = OLD_ABSENT_RE.sub("", NOTE_RE.sub("", sec.get("scan_note") or ""))
        om = sec_omit.get(si)
        if om:
            labs = label_runs([own_label({"c": oc, "lab": ol}, ch) for oc, ol, _ in om])
            many = len(om) > 1
            if all(k == "corr" for _, _, k in om):
                why = (f"{'stand' if many else 'stands'} in the codex only in a later corrector's hand, not as first "
                       f"written, and {'are' if many else 'is'} left out")
            elif all(k == "lost" for _, _, k in om):
                why = (f"{'fall' if many else 'falls'} in a gap in the surviving leaves; no Greek survives for "
                       f"{'them' if many else 'it'} and {'they are' if many else 'it is'} left out")
            else:
                why = f"{'have' if many else 'has'} no Greek in the codex as first written and {'are' if many else 'is'} left out"
            note = note.rstrip() + f"{NOTE_LEAD}verse{'s' if many else ''} {labs} of {short} {why}."
        if kind == "simpson" and (ch, str(sec["section"])) in SIMPSON_NOTES:
            note = note.rstrip() + f"{NOTE_LEAD}{SIMPSON_NOTES[(ch, str(sec['section']))]}."
        sec["scan_note"] = note
        if kind == "simpson":
            labs = [l for l, _, _, _, body in greek_verses(sec, ch) if plain(body)]
            sec["original_ref"] = f"Tobit {ch}:{label_runs(labs)}"
        if kind == "kjva" and sec.get("original_ref"):
            ref = re.sub(r"\s*\(KJV [^)]*\)", "", sec["original_ref"])
            if sec_renum and shown:
                ref += f" (KJV {ref_runs(shown, ch)})"
            sec["original_ref"] = ref
    # ---- entry-level fields
    v = d["verification"]
    intro = d.get("introduction", "")
    intro = re.sub(r"<p><strong>(?:Numbering|Words without Greek):</strong>.*?</p>", "", intro, flags=re.S)
    notes = []
    if book == "ps":
        heb, heb_pretty = hebrew_psalm(ch)
        if heb_pretty is None:
            d["title"] = f"Psalm {ch}"
            t = (f"Codex Sinaiticus and Brenton's English both follow the Septuagint Psalter. Psalm {ch} has the "
                 f"same number in the Hebrew Psalter.")
        elif heb_pretty == "":
            d["title"] = f"Psalm {ch} (Septuagint)"
            t = (f"Codex Sinaiticus and Brenton's English both follow the Septuagint Psalter. Psalm {ch} stands "
                 f"outside the 150 psalms and is not in the Hebrew Psalter.")
        else:
            d["title"] = f"Psalm {ch} (Septuagint) = {heb_pretty} (Hebrew numbering)"
            t = (f"Codex Sinaiticus and Brenton's English both follow the Septuagint Psalter, in which this is "
                 f"Psalm {ch}. In the Hebrew Psalter, which most English Bibles follow, it is {heb_pretty}.")
        t += (" Verse numbers are those of the Septuagint in both columns: where the psalm has a title, the "
              "title is verse 1 (or verses 1 and 2).")
        notes.append(t)
        v.pop("kjv_psalm", None)
        v.pop("lxx_title_verse_offset", None)
        if heb:
            v["hebrew_psalm"] = heb
        d["description"] = re.sub(r"^Psalm \d+ in the Septuagint numbering \([^)]*\)\.",
                                  f"Psalm {ch} in the Septuagint numbering" + (f" ({heb_pretty} in the Hebrew numbering)." if heb_pretty else "."),
                                  d.get("description", ""))
        for sec in secs:
            rng = str(sec["section"]).split(".", 1)[1]
            sec["original_ref"] = (f"Psalm {ch}:{rng}" if not heb_pretty else
                                   f"Psalm {ch} (LXX) : {rng}  =  {heb_pretty} (Hebrew numbering)")
    if book == "2esd":
        own = f"Ezra, chapter {ch}" if ch <= 10 else f"Nehemiah, chapter {ch - 10}"
        notes.append(f"The Septuagint counts Ezra and Nehemiah as one book, 2 Esdras, in 23 chapters, and the "
                     f"Greek keeps that numbering. Brenton prints the same text as two books: this chapter is "
                     f"his {own}.")
    if renum:
        pairs = "; ".join(f"Greek {g} = {short} {o}" for g, o in compress_renum(renum))
        notes.append(f"The Greek keeps the verse numbers of the Codex Sinaiticus Project transcription and the "
                     f"English keeps the numbers of {short}. They differ here: {pairs}. Each Greek verse stands "
                     f"beside the English that renders it.")
    moved = collections.OrderedDict()
    for tv in translation(book)[0]:
        if tv["c"] == ch and not tv["drop"] and tv["g"][0] != ch:
            moved.setdefault(tv["g"][0], []).append(tv)
    for gc, tvs in moved.items():
        one = len(tvs) == 1
        gnums = sorted({tv["g"][1] for tv in tvs} | {n for (c2, n), own in translation(book)[2].items()
                                                      if c2 == gc and own in {(tv["c"], tv["lab"]) for tv in tvs}})
        notes.append(f"Verse{'' if one else 's'} {_letter_runs([tv['lab'] for tv in tvs])} of {short} "
                     f"render{'s' if one else ''} Greek {gc}:{fmt_runs(gnums)} and "
                     f"{'is' if one else 'are'} shown with that chapter.")
    for run in STRADDLE.get((book, ch), ()):
        notes.append(f"At Greek verses {run} the two columns divide the verses at a slightly different point: "
                     f"words that end one verse in one column begin the next verse in the other.")
    more = GREEK_MORE.get((book, ch), [])
    if more:
        notes.append(f"In Greek verse{'s' if len(more) > 1 else ''} {label_runs(more)} the codex has words that {short} "
                     f"does not render; they stand in the Greek column only.")
    if book == "song":
        if re.search(r"νυμφ|νεανιδεϲ", " ".join(x.get("original_text") or "" for x in d["translation"])):
            notes.append("The codex has headings among the verses that name or describe the speakers (the bride, the "
                         "bridegroom, the maidens); Brenton does not have them, and they stand in the Greek column only.")
        # the first importer wrote that only the end of the book survives; all eight chapters are in the codex
        intro = re.sub(r"<p><strong>Survival:</strong> Only the end of Song of Songs.*?</p>", "", intro, flags=re.S)
    if norender:
        notes.append(f"{short[0].upper() + short[1:]} has no rendering of Greek verse{'s' if len(norender) > 1 else ''} "
                     f"{label_runs(norender)}; the Greek is shown and the English column says so.")
    for kind, why in (("lost", "fall{s} in a gap in the surviving leaves, so no Greek survives for {them}, and"),
                      ("corr", "stand{s} in the codex only in a later corrector's hand, not as first written, and"),
                      ("none", "{have} no Greek in the codex as first written and")):
        om = [(oc, ol) for oc, ol, k, _ in omitted if k == kind]
        if om:
            many = len(om) > 1
            why = why.format(s="" if many else "s", them="them" if many else "it", have="have" if many else "has")
            notes.append(f"Verse{'s' if many else ''} {label_runs([own_label({'c': oc, 'lab': ol}, ch) for oc, ol in om])} "
                         f"of {short} {why} {'are' if many else 'is'} left out of the English column.")
    if kind == "simpson":
        F = SIMPSON_FIELDS
        notes.append(SIMPSON_NUMBERING)
        intro = re.sub(r"<li><strong>English translation:</strong>.*?</li>", lambda m: F["li"], intro, flags=re.S)
        intro = re.sub(r"<p><strong>Signs in the English:</strong>.*?</p>", "", intro, flags=re.S)
        intro = re.sub(r"<p><strong>Recension:</strong>.*?</p>", lambda m: F["recension"], intro, flags=re.S)
        d["language"], d["source"] = F["language"], F["source"]
        d["description"] = re.sub(r"with the Project's verbatim transcription of the Greek and the English of King James "
                                  r"Version Apocrypha \(1611; 1769 text\)\.",
                                  lambda m: "with the Project's verbatim transcription of the Greek. " + F["desc"],
                                  d.get("description", ""))
        v["translation_source"], v["translation_license"], v["translator"] = (
            F["translation_source"], F["translation_license"], F["translator"])
    cut_here = [own_label(e, ch) for beads in paired for b in beads for e in b["e"] if TRIM_SIGN in e["text"]]
    if cut_here:
        many = len(set(cut_here)) > 1
        # its own label: "Numbering:" keeps a chapter out of the Compare tables, and this is not about numbers
        intro += (f"<p><strong>Words without Greek:</strong> The sign {TRIM_SIGN} in the English of verse{'s' if many else ''} "
                     f"{label_runs(list(dict.fromkeys(cut_here)))} marks words of {short} that have no Greek here: the codex as "
                     f"first written does not have them, or the leaf is damaged and they are lost.</p>")
    if notes:
        intro = re.sub(r"<p><strong>Numbering:</strong>.*?</p>", "", intro, flags=re.S)
        intro += "<p><strong>Numbering:</strong> " + " ".join(notes) + "</p>"
    if kind == "brenton":
        F = BRENTON_FIELDS
        intro = re.sub(r"<li><strong>English translation:</strong>.*?</li>", lambda m: F["li"], intro, flags=re.S)
        d["language"], d["source"] = F["language"], F["source"]
        desc = d.get("description", "")
        desc = re.sub(r"English translation verbatim from the King James Version \(1611, public domain\) via bible-api\.com\.",
                      F["desc"], desc)
        desc = re.sub(r"with the Project's verbatim transcription of the Greek and the English of King James Version \(1611\)\.",
                      "with the Project's verbatim transcription of the Greek. " + F["desc"], desc)
        d["description"] = desc
        v["translation_source"], v["translation_license"], v["translator"] = (
            F["translation_source"], F["translation_license"], F["translator"])
        v.pop("versification_note", None)
    d["introduction"] = intro
    for k in ("english_renumbering", "english_left_out", "english_words_left_out", "english_pairing"):
        v.pop(k, None)
    if table:
        v["english_renumbering"] = table
    if omitted:
        v["english_left_out"] = [{"verse": own_label({"c": oc, "lab": ol}, ch),
                                  "why": {"corr": "in the codex only in a later corrector's hand",
                                          "lost": "falls in a gap in the surviving leaves",
                                          "none": "not in the codex as first written"}[k]} for oc, ol, k, _ in omitted]
    if cut_here:
        v["english_words_left_out"] = list(dict.fromkeys(cut_here))
    v["english_pairing"] = ("scripts/sinaiticus_lxx_english.py: each Greek verse beside the verse(s) of the named "
                            "translation that render it; verses of the translation without Greek in the codex left out")
    stats = {"markers": markers, "omitted": len(omitted), "renumbered": len(renum),
             "kjv_left": int((kind == "brenton" and bool(re.search(r"King James|KJV", dump(d))))
                             or (kind == "simpson" and bool(re.search(r"KJV|King James (Version|translat)", dump(d)))))}
    return d, stats


def compress_renum(renum):
    """[([Greek labels], [own labels])] -> [(Greek text, own text)]. Runs of one-to-one pairings with a
    constant step are merged ('1-14', '24:22f-22t'); every other pairing is listed on its own."""
    groups = []          # [simple?, [Greek labels], [own labels]]
    for gl, own in renum:
        simple = len(gl) == 1 and len(own) == 1 and " " not in own[0]
        if simple and groups and groups[-1][0] and _next_label(groups[-1][1][-1]) == gl[0] \
                and _next_label(groups[-1][2][-1]) == own[0]:
            groups[-1][1].append(gl[0])
            groups[-1][2].append(own[0])
        else:
            groups.append([simple, list(gl), list(own)])
    res = []
    for simple, gs, owns in groups:
        if simple and len(gs) > 1:
            res.append((f"{gs[0]}-{gs[-1].split(':')[-1]}", f"{owns[0]}-{owns[-1].split(':')[-1]}"))
        else:
            res.append((_join(gs), _join(owns)))
    return res


def _join(labels):
    if all(re.fullmatch(r"(\d+:)?\d+[a-z]?", l) for l in labels):
        return label_runs(labels)
    return labels[0] if len(labels) == 1 else ", ".join(labels[:-1]) + " and " + labels[-1]


def _next_label(l):
    m = re.match(r"(?:(\d+):)?(\d+)([a-z]?)$", l)
    if not m:
        return None
    c, n, s = m.group(1), int(m.group(2)), m.group(3)
    if s:
        nxt = chr(ord(s) + 1)
        if nxt == "j":
            nxt = "k"
        return (f"{c}:" if c else "") + f"{n}{nxt}"
    return (f"{c}:" if c else "") + str(n + 1)


def dump(d):
    return json.dumps(d, ensure_ascii=False, indent=2)


# --------------------------------------------------------------------------------------------------
# Content check
# --------------------------------------------------------------------------------------------------
def g_tokens(s):
    s = TAG.sub(" ", s or "")
    s = "".join(ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn").lower()
    s = s.replace("ϲ", "σ").replace("ς", "σ").replace("κ(αι)", "και").replace("ει", "ι")
    return [w[:5] for w in re.findall(r"[α-ω]+", s) if len(w) > 2]


def e_tokens(s):
    return [w[:5] for w in re.findall(r"[a-z]+", TAG.sub(" ", s or "").lower()) if len(w) > 2]


def collect_pairs(books):
    """{book: [(entry id, section, Greek label, Greek text, English text, [own labels])]} for every pairing."""
    out = {}
    for book in books:
        rows = []
        for p in entry_files(book):
            ch = int(p.stem.rsplit("-", 1)[1])
            d = json.loads(p.read_text(encoding="utf-8"))
            paired, _ = pair_entry(book, ch, d)
            for sec, beads in zip(d["translation"], paired):
                gb = {lab: body for lab, c, n, suf, body in greek_verses(sec, ch)}
                for b in beads:
                    rows.append((d["id"], str(sec["section"]), "+".join(g[0] for g in b["g"]),
                                 " ".join(gb.get(g[0], "") for g in b["g"]),
                                 " ".join(v["text"] for v in b["e"]), [_shown(v, ch) for v in b["e"]]))
        out[book] = rows
    return out


def audit(books):
    """Leave-one-out content check. For every paired verse: how much better the English words fit the
    Greek words than chance, from verse-level co-occurrence counts over all pairs except the one tested.
    Lists verses whose own English fits badly or fits worse than a neighbouring English verse."""
    data = collect_pairs(books)
    rows = [r for b in data for r in data[b]]
    G = [set(g_tokens(r[3])) for r in rows]
    E = [set(e_tokens(r[4])) for r in rows]
    n = len(rows)
    cg, ce, cge = collections.Counter(), collections.Counter(), collections.Counter()
    for g, e in zip(G, E):
        if g and e:
            cg.update(g)
            ce.update(e)
            for x in g:
                for y in e:
                    cge[(x, y)] += 1

    def score(i, j):
        """fit of English verse j to Greek verse i; the pair's own counts are left out when i == j"""
        loo = 1 if i == j else 0
        gs = [x for x in G[i] if cg[x] >= 4]
        es = [y for y in E[j] if ce[y] >= 3 and ce[y] / n < 0.2]
        if not gs or not es:
            return None
        s = 0.0
        for y in es:
            best = 0.0
            for x in gs:
                c, m = cge.get((x, y), 0) - loo, cg[x] - loo
                if c > 0 and m > 0:
                    best = max(best, c / m)
            s += math.log((0.02 + best) / (0.02 + ce[y] / n))
        return s / len(es)

    flagged, summary, pos = [], {}, 0
    for book in data:
        k = len(data[book])
        bad = 0
        for i in range(pos, pos + k):
            r = rows[i]
            if not G[i]:
                continue
            own = score(i, i) if E[i] else None
            best, bj = None, None
            for j in range(max(pos, i - 3), min(pos + k, i + 4)):
                if j != i and E[j]:
                    s = score(i, j)
                    if s is not None and (best is None or s > best):
                        best, bj = s, j
            kind = None
            if not E[i]:
                kind = "no_english"
            elif own is None:
                continue
            elif own < 0.6:
                kind = "weak"
            elif best is not None and best > own + 0.4:
                kind = "neighbour_fits_better"
            if kind:
                bad += 1
                flagged.append({"kind": kind, "id": r[0], "section": r[1], "greek": r[2], "english": r[5],
                                "score": None if own is None else round(own, 2),
                                "best_neighbour": None if best is None else round(best, 2),
                                "neighbour": None if bj is None else f"{rows[bj][0].rsplit('-', 1)[1]}:{rows[bj][2]}",
                                "greek_text": plain(r[3])[:150], "english_text": r[4][:170],
                                "neighbour_english": None if bj is None else rows[bj][4][:120]})
        summary[book] = {"verses": k, "listed": bad}
        pos += k
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "pairing_audit.json").write_text(json.dumps({"summary": summary, "listed": flagged}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("audit:", " ".join(f"{b} {s['listed']}/{s['verses']}" for b, s in summary.items() if s["verses"]))
    print(f"audit: {len(flagged)} verses listed -> {(WORK / 'pairing_audit.json').relative_to(ROOT)}")


def review(books):
    """Side-by-side text files, one per book, for reading (data/sources/sinaiticus-ot/review/)."""
    out = WORK / "review"
    out.mkdir(parents=True, exist_ok=True)
    data = collect_pairs(books)
    for book, rows in data.items():
        lines = []
        for tid, sec, glab, gbody, eng, own in rows:
            lines.append(f"{tid.rsplit('-', 2)[1]} {tid.rsplit('-', 1)[1]} §{sec} v{glab} | {plain(gbody)}\n      EN {','.join(own) or '-'} | {eng}")
        (out / f"{book}.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"review: {len(data)} files -> {out.relative_to(ROOT)}")


# --------------------------------------------------------------------------------------------------
def main():
    args = sys.argv[1:]
    only = [a for a in args if not a.startswith("--")]
    books = [b for b in BOOKS if not only or b in only]
    if "--audit" in args:
        return audit(books)
    if "--review" in args:
        return review(books)
    check = "--check" in args
    changed, total = 0, 0
    stats = collections.defaultdict(collections.Counter)
    for book in books:
        for p in entry_files(book):
            ch = int(p.stem.rsplit("-", 1)[1])
            raw = p.read_text(encoding="utf-8")
            d = json.loads(raw)
            new, st = rebuild(book, ch, d)
            total += 1
            stats[book].update(st)
            stats[book]["entries"] += 1
            out = dump(new)
            if out != raw:
                changed += 1
                stats[book]["changed"] += 1
                if check:
                    print(f"would change: {p.stem}")
                else:
                    p.write_text(out, encoding="utf-8")
    for book in books:
        s = stats[book]
        if s["entries"]:
            print(f"{book:7} entries {s['entries']:3}  changed {s['changed']:3}  markers {s['markers']:3}  "
                  f"verses of the translation left out {s['omitted']:3}  renumbered {s['renumbered']:3}")
    left = sum(stats[b]["kjv_left"] for b in books)
    if left:
        print(f"ERROR: {left} entries switched to Brenton or Simpson still name the King James Version somewhere")
    print(f"sinaiticus_lxx_english: {changed} of {total} entries {'would change' if check else 'changed'}"
          + (" (check only)" if check else ""))
    sys.exit(2 if left else (1 if (check and changed) else 0))


if __name__ == "__main__":
    main()
