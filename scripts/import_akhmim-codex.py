#!/usr/bin/env python3
"""
import_akhmim-codex.py -- The Gospel of Peter on the pages of the Akhmim codex
(Cairo, Egyptian Museum, P. Cair. 10759; parchment, 6th-9th c.), one section per
chapter of J. A. Robinson's division (1-14), each linked to the codex page(s) carrying it.

Chain of evidence
-----------------
1. SCAN     A. Lods, "L'Evangile et l'Apocalypse de Pierre ... avec le texte grec du
            livre d'Henoch", Memoires publies par les membres de la Mission archeologique
            francaise au Caire IX.3 (Paris: Leroux 1893): heliogravure plates made from
            photographs of the manuscript taken at the Gizeh Museum.  Internet Archive item
            MMAF9.3 (scan of the Bibliotheque de l'Universite Bordeaux Montaigne copy),
            public domain (1893).  Each plate shows two codex pages, printed sideways, with
            Lods's page number under each page: pl. II = pp. 1-2, III = 3-4, IV = 5-6,
            V = 7-8, VI = 9-10 (IA images 0027-0031).  Each page is cut out of its plate
            and turned upright; the first line of every page was compared with Lods's
            transcription on the image.
2. GREEK    Lods's diplomatic transcription of the same pages (pp. 219-224 of the 1893
            volume), with his page and line numbers, transcribed line by line from the
            printed pages for this library (data/sources/akhmim-codex/
            lods1893_gospel_of_peter.txt; checked against an OCR of the same pages).
            Lods prints the manuscript text without accents or word division other than his
            own spacing; [ ] = letters taken from Bouriant's first copy and not verifiable on
            the photographs; dots = lost letters; bars over nomina sacra and over a final
            letter standing for nu are given as combining overlines.
3. MAPPING  Page and line numbers are Lods's.  The chapter openings of Robinson's division
            are located in Lods's lines by their Greek words (CHAPTERS below), so each
            section shows exactly the lines (or part-lines) of its chapter and points at the
            page(s) that carry them.
4. ENGLISH  J. Armitage Robinson, "The Gospel according to Peter", in Ante-Nicene Fathers
            vol. IX (ed. A. Menzies, 1896), revised by Robinson "in accordance with the
            photographic facsimile"; Wikisource transcription, public domain.

Apocalypse of Peter (entry 2, added 2026-11-12)
    SCAN     Lods plates VII-X (IA images 0032-0035): pages 19/20, 17/18, 15/16, 13/14.
    GREEK    Lods's diplomatic transcription pp. 224-228, transcribed line by line into
             data/sources/akhmim-codex/lods1893_apocalypse_of_peter.txt (dots counted on the images).
    MAPPING  verse openings of M. R. James's division located in Lods's lines (APOC_VERSES);
             first line of every page compared on the plates (APOC_PAGE_CHECK).
    ENGLISH  M. R. James, The Apocryphal New Testament (1924), "The Akhmim Fragment" 1-34.

Greek 1 Enoch 1-32 (entry 3, added 2026-11-12)
    SCAN     Lods plates of pages 21-66 (IA images 0036-0058).
    GREEK    H. B. Swete, The Old Testament in Greek III (1905), First1KGreek tlg1463.tlg001
             (CC BY-SA 4.0), proofread against the printed pages (archive.org
             theoldtestamenti03swetuoft leaves 813-832); corrections in ENOCH_FIXES.
    MAPPING  first words of every page read on the plates (ENOCH_PAGES), checked against Lods's
             page/line/chapter/verse list (pp. 230-232); pages 21-23 carry a second copy of
             19.3-21.9 (ENOCH_DOUBLET).
    ENGLISH  R. H. Charles, The Book of Enoch (1917), via data/sources/enoch-ethiopic/
             charles_1917_chapters.json (written by import_enoch-ethiopic.py).

Usage:  python3 scripts/import_akhmim-codex.py [--force]
"""
import argparse
import html
import io
import json
import os
import re
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
KEY = "akhmim-codex"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
CACHE = Path(os.environ.get("THEOSIS_CACHE", Path.home() / ".cache" / "theosis-akhmim"))
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (non-commercial research)"

IA_ITEM = "MMAF9.3"
IA_DETAILS = "https://archive.org/details/MMAF9.3"
IA_IMG = ("https://archive.org/download/MMAF9.3/MMAF%209.3%20Lods%20%281893%29%20LR_jp2.zip/"
          "MMAF%209.3%20Lods%20%281893%29%20LR_jp2%2FMMAF%209.3%20Lods%20%281893%29%20LR_{n:04d}.jp2&ext=jpg")
ANF_URL = ("https://en.wikisource.org/w/index.php?title=Ante-Nicene_Fathers/Volume_IX/"
           "The_Gospel_of_Peter/The_Gospel_According_to_Peter&action=raw")
ANF_PAGE = "https://en.wikisource.org/wiki/Ante-Nicene_Fathers/Volume_IX/The_Gospel_of_Peter/The_Gospel_According_to_Peter"

# IA image number, rotation that makes the plate upright, plate number, codex pages (left, right)
PLATES = [(27, 90, "II", (1, 2)), (28, 270, "III", (3, 4)), (29, 90, "IV", (5, 6)),
          (30, 270, "V", (7, 8)), (31, 90, "VI", (9, 10))]
# Apocalypse of Peter: plates VII-X (IA images 0032-0035); page numbers as printed under each
# plate page (checked 2026-11-12). Page 20 (plate VII, a dark page) carries no text of the work.
APOC_PLATES = [(32, 270, "VII", (19, 20)), (33, 90, "VIII", (17, 18)), (34, 270, "IX", (15, 16)),
               (35, 90, "X", (13, 14))]
APOC_PAGES = [19, 18, 17, 16, 15, 14, 13]   # reading order of the text in the codex
APOC_PAGE_CHECK = {
    19: "a cross above the text; line 1 πολλοι εξ αυτων εσονται ψευδοπροφηται και οδους και; line 3 ends ελευσεται ο̅θ̅ς̅",
    18: "αυτων ους ιδοντες εθαμβωθημεν τα μεν γαρ",
    17: "και την γην αυτην ανθουσαν αμαραντοις ανθεσι",
    16: "βορβορου φλεγομενου εν ω ησαν α̅ν̅ο̅ι̅ τινες αποστρε",
    15: "τεθλιμμ.νον εν ο ιχωρ και η δυσωδια των κολα",
    14: "a cross above the text; line 1 της δικαιοσυνης και καταντικρυ τουτων αλλοι",
    13: "επι του κρημνου και κατεστρεφοντο εκειθεν; the text ends with οδον του θεου in larger letters",
}
# Section openings of M. R. James's verse division (1924) in Lods's lines: (verse, page, line, anchor);
# "|" marks where the verse begins inside the anchor text.
APOC_VERSES = [
    (1, 19, 1, "|πολλοι εξ αυτων"), (2, 19, 2, "|εκοινοι δε"), (3, 19, 3, "|και τοτε ελευσεται"),
    (4, 19, 6, "ανομιας |και"), (5, 19, 8, "|απερχομενοι δε"), (6, 19, 13, "|και ευχομενων"),
    (7, 19, 15, "αντιβλεψαι |εξηρ"), (8, 18, 1, "αυτων |ους ιδοντες"), (9, 18, 3, "ροδου |συνεκεκρατο"),
    (10, 18, 5, "αυτων |η τε γαρ"), (11, 18, 9, "ευπρεπεια |ιδο"), (12, 18, 11, "εφανησαν |και προσελθων"),
    (13, 18, 12, "ουτοι |λεγει μοι"), (14, 18, 14, "ιδειν |καγω εφην"), (15, 18, 16, "δοξαν |και"),
    (16, 17, 4, "των |τοσουτον"), (17, 17, 5, "φερεσθαι |οι δε"), (18, 17, 8, "|αγγελοι δε"),
    (19, 17, 8, "εκεισε |ϊση"), (20, 17, 11, "|λεγει ημιν"), (21, 17, 12, "|ειδον δε"),
    (22, 17, 16, "τοπου |και τινες"), (23, 17, 20, "|και λιμνη"), (24, 16, 3, "βασανισται |ησαν δε"),
    (25, 16, 10, "τοπον |και τους φονεις"), (26, 16, 18, "κρισις |πλησιον"), (27, 15, 8, "εκτρωσασαι |και ετεροι"),
    (28, 15, 14, "αυτους |και πλησιον"), (29, 14, 1, "δικαιοσυνης |και καταντικρυ"), (30, 14, 4, "ψευδομαρτυρες |και εν"),
    (31, 14, 11, "|εν δε ετερα"), (32, 14, 15, "τοκων |αλλοι"), (33, 13, 6, "γυναικα |και παρα"),
    (34, 13, 13, "|και ετεροι παλιν"),
]

# ---------------------------------------------------------------------------------------------
# Greek 1 Enoch 1-32 (codex pages 21-66). Plates XI-XXXIII = IA images 0036-0058; each plate
# prints two codex pages; Lods's page number is printed under each page (all 46 read 2026-11-12).
ENOCH_IMAGES = list(range(36, 59))
SWETE_FILE = "first1k/tlg1463.tlg001.1st1K-grc1.xml"
SWETE_PRINT = "https://archive.org/details/theoldtestamenti03swetuoft"
CHARLES_FILE = ROOT / "data" / "sources" / "enoch-ethiopic" / "charles_1917_chapters.json"
CHARLES_URL = "https://www.gutenberg.org/ebooks/77935"
# What each codex page carries, read on the plates (2026-11-12): (chapter, verse) in progress at
# the top of the page, whether the page opens in the middle of that verse, and the first words read.
# Pages 21-23 (to the start of line 8) carry a second copy of 19.3-21.9; the book begins at 23, line 8 (Lods's
# list of corrections: "23, 8-9; 1, 1"). Lods's page/line/chapter/verse list (pp. 230-232)
# confirms many of these spans (e.g. 26,10-11 = 2.1; 33,13 = 8.1; 51,13-16 = 15.1; 57,3-4 = 19.1).
ENOCH_PAGES = {
    # QC wave 2 (2026-11-12): line 8 is '[θη] μοι και ειπεν λογος ευλογιας ε-' (1.1 begins at λογος); the earlier
    # note put 'νωχ καθως ευλογησεν', which is line 9, on line 8.
    23: (1, 1, False, "line 8: [θη] μοι και ειπεν λογος ευλογιας ε- (1.1 begins at λογος, after the end of the second copy of "
                      "21.7-21.9 in lines 1-8); line 9: νωχ καθως ευλογησεν εκλε-"),
    24: (1, 2, True, "ουσαν εγω λαλω και περι των εκλεκτων νυν λεγω"),
    25: (1, 6, True, "[τ]ακησονται ως κηρος απο προσωπου πυρος"),
    26: (1, 9, True, "ων ησεβησαν και σκληρων ων ελαλησαν λογων"),
    27: (3, 1, True, "δενδρα πως τα φυλλα χλωρα εν αυτοις (the text runs from 3.1 straight into 5.1)"),
    28: (5, 4, True, "[στο]ματι ακαθαρσιας υμων κατα της μεγαλοσυνης"),
    29: (5, 6, True, "αμαρτιων και παν ελεος και ειρηνη και επιεικεια"),
    30: (5, 8, True, "(top damaged) ... ουδε μη πλημμελησουσιν ... μη αποθανωσιν"),
    31: (6, 2, True, "γεννησομεν εαυτοις τεκνα και ειπεν σεμιαζας"),
    32: (6, 7, True, "βατριηλ σαθιηλ ατριηλ ταμιηλ βαρακιηλ"),
    33: (7, 4, True, "[αυ]τους και κατεσθιοσαν τους ανους"),
    34: (8, 3, False, "σεμιαζας εδιδαξεν επαοιδας και ριζοτομιας"),
    35: (9, 4, True, "της δοξης σου εις πασας τας γενεας του αιωνος"),
    36: (9, 9, True, "αιματος και αδικιας ... αι ψυχαι των τετελευτηκοτων"),
    37: (10, 2, True, "[κατα]κλυσμος μελλει απολλυσθαι πασης της γης"),
    38: (10, 7, True, "... εν τω μυστηριω ολω ω επαταξαν οι εγρηγοροι"),
    39: (10, 10, True, "ετη πεντακοσια και ειπεν μιχαηλ πορευου"),
    40: (10, 15, True, "[τους] ανους και απολεσον την αδικιαν πασαν"),
    41: (10, 19, True, "[υπ ορ]ους σε και συ καθαρισον την γην"),
    42: (12, 1, True, "των λογων ελημφθη ενωχ και ουδεις των ανων"),
    43: (12, 4, True, "και αυτοι ποιουσιν και ελαβον εαυτοις γυναικας"),
    44: (13, 3, True, "[αυ]τοι παντες εφοβηθησαν και ελαβεν αυτους τρομος"),
    45: (13, 7, True, "των υδατων δαν εν γη δαν ητις εστιν"),
    46: (13, 10, True, "ελεγχων τους εγρηγορους του ουρανου βιβλος λογων"),
    47: (14, 5, True, "της γης ερρεθη ... εις πασας τας γενεας του αιωνος"),
    48: (14, 9, False, "και επηραν με και ανω και εισηνεγκαν με εις τον ουρανον"),
    49: (14, 13, True, "[εν]εκεινον θερμον ως πυρ και ψυχρον ως χιων"),
    50: (14, 18, True, "[θρο]νον υψηλον και το ειδος αυτου ωσει κρυσταλλινον"),
    51: (14, 22, True, "ενωπιον αυτου ... (second hand, smaller script)"),
    52: (15, 3, True, "και ελαβετε εαυτοις γυναικας ωσπερ οι υιοι της γης"),
    53: (15, 9, True, "και εκ των αγιων εγρηγορων η αρχη της κτισεως αυτων"),
    54: (16, 3, True, "ανεκαλυφθη υμιν και μυστηριον το εκ του θεου γεγενημενον"),
    55: (17, 7, True, "... επι τους ανεμους ... ιδον τους θησαυρους των ανεμων"),
    56: (18, 8, True, "θρονου θεου ... απο λιθου σαπφειρου"),
    57: (18, 16, True, "... ειπεν μοι ουριηλ ενθαδε οι μιγεντες αγγελοι"),
    58: (21, 1, False, "και εφωδευσα εως της ακατασκευαστου"),
    59: (21, 9, True, "μοι ενωχ δια τι εφοβηθης ουτως"),
    60: (22, 6, True, "των αγγελων ος μετ εμου ην και ειπα αυτω"),
    61: (22, 12, True, "φονευθεντες εν ταις ημεραις των αμαρτωλων"),
    62: (24, 3, True, "[ε]γγιζουσαι και τω ορει εβδομον ορος"),
    63: (25, 4, True, "της μεγαλης κρισεως εν η εκδικησις παντων"),
    64: (26, 3, True, "πορευεται υποκατω του ορους ... φαραγγα βαθειαν"),
    65: (28, 1, False, "και εκειθεν επορευθην εις το μεσον [μαν]δοβαρα"),
    66: (31, 3, True, "(Lods: 65,26-66,1 = 31.3) ... των ορεων τουτων"),
}
# second copy of 19.3-21.9 on pages 21-23 (Lods's list: 21,5 = 20.3; 21,19 = 21.1; 22,2 = 21.3;
# 23,3 = 21.7; 23,7 = 21.9)
ENOCH_DOUBLET = {19: [21], 20: [21], 21: [21, 22, 23]}
ENOCH_EXTRA = {31: [66]}   # Swete prints 31.3 inside his verse 2; Lods places 31.3 at 65,26-66,1
ENOCH_FIXES = [
    ('1.1', 'οἶτινες', 'οἵτινες'),
    ('1.2', 'πόρραυ', 'πόρρω'),
    ('1.2', 'οὗσαν', 'οὖσαν'),
    ('1.3', 'ὁ ἄγιός', 'ὁ ἅγιός'),
    ('1.5', 'ἄκουσιν', 'ᾄσουσιν'),
    ('1.7', 'όαγῶδες', 'ῥαγῶδες'),
    ('1.9', 'σκληρῶν ὡν', 'σκληρῶν ὧν'),
    ('2.2', 'ἕτε τὴν', 'ἴδετε τὴν'),
    ('2.2', 'ἀλλοιοῦντα,', 'ἀλλοιοῦνται,'),
    ('2.3', 'δετε τὴν', 'ἴδετε τὴν'),
    ('3.1', 'καὶ δετε', 'καὶ ἴδετε'),
    ('5.1', 'τά φύλλα χλωρά', 'τὰ φύλλα χλωρὰ'),
    ('5.2', 'τἀ ἔργα', 'τὰ ἔργα'),
    ('5.2', 'ὁὡσπερεὶ κατά', 'ὡσπερεὶ κατὰ'),
    ('5.4', 'κατὰ τάς', 'κατὰ τὰς'),
    ('5.4', 'ὑμίν.', 'ὑμῖν.'),
    ('5.6', 'ἁμαρταωλοὶ', 'ἁμαρτωλοὶ'),
    ('5.6', 'ἐυ ὑμῖν', 'ἐν ὑμῖν'),
    ('5.6', 'ὑπαάρξει', 'ὑπάρξει'),
    ('5.6', 'σατηρία', 'σωτηρία'),
    ('5.8', 'τοῖς ἐκλεκτο σοφία', 'τοῖς ἐκλεκτοῖς σοφία'),
    ('5.8', 'ἔτ οὐ', 'ἔτι οὐ'),
    ('5.8', 'ἀλήθειαν οὕτε', 'ἀλήθειαν οὔτε'),
    ('5.8', 'ἐν ἀνθρώπ πεφωτισμένῳ', 'ἐν ἀνθρώπῳ πεφωτισμένῳ'),
    ('5.8', 'οὐ μ πλημμελήσουσιν', 'οὐ μὴ πλημμελήσουσιν'),
    ('5.9', 'ἐν ἀργῇ', 'ἐν ὀργῇ'),
    ('6.1', 'ἐγένετο οδ ἂν', 'ἐγένετο οὗ ἂν'),
    ('6.1', 'ἐκεί ναις', 'ἐκείναις'),
    ('6.3', 'πρδγμα', 'πρᾶγμα'),
    ('6.3', 'μυνος', 'μόνος'),
    ('6.4', 'οὕν αὐτῷ', 'οὖν αὐτῷ'),
    ('6.4', 'μόσωμεν', 'Ὀμόσωμεν'),
    ('6.4', 'ταὺτην, μέχρις οὐ ἂν τελέσσομεν', 'ταύτην, μέχρις οὗ ἂν τελέσωμεν'),
    ('6.7', 'Κωχαριήλ, Ἐζεκιήλ,', 'Χωχαριήλ, Ἑζεκιήλ,'),
    ('6.7', 'Γαμιήλ,', 'Ταμιήλ,'),
    ('6.7', 'Ἀρεαρώς. Σεμιήλ', 'Ἀρεαρώς, Σεμιήλ'),
    ('6.7', 'ᵇωνιήλ, Ῥαμιήλ. Ασεάλ, Ῥακειήλ, Γουριήλ.', 'Θωνιήλ, Ῥαμιήλ, Ἀσεάλ, Ῥακειήλ, Τουριήλ.'),
    ('6.8', 'οδτοί', 'οὗτοί'),
    ('7.1', 'καὶ ὀιζοτομίας,', 'καὶ ῥιζοτομίας,'),
    ('7.2', 'πηχίῶν', 'πηχῶν'),
    ('7.2', 'AI δὲ', 'Αἱ δὲ'),
    ('7.3', 'ἳτινες', 'οἵτινες'),
    ('8.3', 'καὶ ὸιζοτομίας·', 'καὶ ῥιζοτομίας·'),
    ('8.3', 'Κωχιὴλ', 'Χωχιὴλ'),
    ('8.3', 'ἅστεροσκοπίαν·', 'ἀστεροσκοπίαν·'),
    ('8.4', 'τῶν οὗν', 'τῶν οὖν'),
    ('9.1', 'Γότε παρζακύψαντες', 'Τότε παρ[α]κύψαντες'),
    ('9.1', 'Οὐζριὴλ', 'Οὐ[ρι]ὴλ'),
    ('9.1', 'Γαβριήζλ],', 'Γαβριή[λ],'),
    ('9.1', 'ἐθεάσ|αντο', 'ἐθεάσ[αν]το'),
    ('9.4', 'κυρίῳ Σύ εἶ', 'κυρίῳ Σὺ εἶ'),
    ('9.6', 'σὺ ὁρῖς', 'σὺ ὁρᾷς'),
    ('9.6', 'Ἀζαήλ, ὸς', 'Ἀζαήλ, ὃς'),
    ('9.9', 'αἵθματος', 'αἵματος'),
    ('10.1', 'Ὕψστος', 'Ὕψιστος'),
    ('10.8', 'ἀφανισθεῖτα', 'ἀφανισθεῖσα'),
    ('10.9', 'ἐγρηγρόων', 'ἐγρηγόρων'),
    ('10.13', 'δεσμωτήριρν', 'δεσμωτήριον'),
    ('10.13', 'συνκλείσεως', 'συγκλείσεως'),
    ('10.16', 'μετά χαρᾶς', 'μετὰ χαρᾶς'),
    ('10.18', 'θένδρον', 'δένδρον'),
    ('10.19', 'πρόχους', 'προχοῦς'),
    ('11.2', 'ἡμέρας τὸν αἰῶνος', 'ἡμέρας τοῦ αἰῶνος'),
    ('11.2', 'τὰς γενεάς', 'τὰς γενεὰς'),
    ('12.2', 'καὶ τά ἔργα', 'καὶ τὰ ἔργα'),
    ('12.2', 'αὐτοῦ μετά τῶν', 'αὐτοῦ μετὰ τῶν'),
    ('12.3', 'ἑστὼς ἢμην', 'ἑστὼς ἤμην'),
    ('12.4', 'καὶ εἰπέ τοῖς', 'καὶ εἰπὲ τοῖς'),
    ('12.4', 'αἰῶνος, μετά τῶν', 'αἰῶνος, μετὰ τῶν'),
    ('12.5', 'περὶ ὦν χαίρουσιν', 'περὶ ὧν χαίρουσιν'),
    ('13.1', 'εἶπεν ορεύου·', 'εἶπεν Πορεύου·'),
    ('13.4', 'ὅπαως', 'ὅπως'),
    ('13.5', 'περὶ ὦν ἡμαρτήκεισαν', 'περὶ ὧν ἡμαρτήκεισαν'),
    ('14.2', 'Ἐγὰλ εἶδον', 'Ἐγὼ εἶδον'),
    ('14.5', 'ἴνα μηκέτι', 'ἵνα μηκέτι'),
    ('14.7', 'μὴρλαλοῦντες', 'μὴ λαλοῦντες'),
    ('14.10', 'τὰς γλώσσας', 'τὰς γλῶσσας'),
    ('14.16', 'καί ὅλος', 'καὶ ὅλος'),
    ('15.2', 'καὶ εἰπέ τοῖς', 'καὶ εἰπὲ τοῖς'),
    ('15.4', 'οἵτιυες', 'οἵτινες'),
    ('15.7', 'αὐ τῶν', 'αὐτῶν'),
    ('15.11', 'καὶ μηδέν', 'καὶ μηδὲν'),
    ('16.1', 'ἀφʼ ὦν', 'ἀφʼ ὧν'),
    ('16.1', 'μέ χρις', 'μέχρις'),
    ('16.1', 'ἐν ἦ ὁ', 'ἐν ᾗ ὁ'),
    ('16.2', 'οἵτινετῖ', 'οἵτινες'),
    ('16.3', 'ἤτε,', 'ἦτε,'),
    ('16.4', 'εἰπὸν οὗν', 'εἰπὸν οὖν'),
    ('18.7', 'τὰ μέν πρὸς', 'τὰ μὲν πρὸς'),
    ('18.7', 'δὲ ἦυ ἀπὸ', 'δὲ ἦν ἀπὸ'),
    ('18.12', 'ἐπάνω, οὕτε γῆ', 'ἐπάνω, οὔτε γῆ'),
    ('18.12', 'τεθεμελιαωμένη', 'τεθεμελιωμένη'),
    ('18.12', 'ὕδωρ ὖν ὑπὸ', 'ὕδωρ ἦν ὑπὸ'),
    ('18.16', 'μυρίαον.', 'μυρίων.'),
    ('19.1', 'ἐν ᾖ κριθήσονται', 'ἐν ᾗ κριθήσονται'),
    ('19.3', 'οὐδὲ εἰς ἀνθρώπων', 'οὐδὲ εἷς ἀνθρώπων'),
    ('20.2', 'ὁ εἰς τῶν', 'ὁ εἷς τῶν'),
    ('20.3', 'Ραφαήλ, ὁ εἶς', 'Ῥαφαήλ, ὁ εἷς'),
    ('20.4', 'Ῥαγουήλ, ὁ', 'Ῥαγουήλ, ὁ εἷς τῶν ἁγίων ἀγγέλων ὁ ἐκδικῶν τὸν κόσμον τῶν φωστήρων.'),
    ('20.5', 'Μιχαὴλ, ὁ εἰς', 'Μιχαήλ, ὁ εἷς'),
    ('20.6', 'οἵτιυες', 'οἵτινες'),
    ('20.7', 'ὀνόρατα', 'ὀνόματα'),
    ('20.7', 'Γαβριὴλ, ὁ εἶς', 'Γαβριήλ, ὁ εἷς'),
    ('21.2', 'ἑώρακα οὕτε', 'ἑώρακα οὔτε'),
    ('21.2', 'ἐπάνω, οὕτε γῆν', 'ἐπάνω, οὔτε γῆν'),
    ('21.5', 'ἐρωτᾶς', 'ἐρωτᾷς'),
    ('21.5', 'ἐμοῖ ἧν', 'ἐμοῦ ἦν'),
    ('21.7', 'πυρὸς μεγάλου', 'πυρὸς μεγάλων'),
    ('21.8', 'εἶπον Ὠς', 'εἶπον Ὡς'),
    ('21.9', 'ὁ εἶς τῶν', 'ὁ εἷς τῶν'),
    ('21.9', 'ἀγγέλων ὂς μετʼ', 'ἀγγέλων ὃς μετʼ'),
    ('22.3', 'ἐμοῦ ἧν, καὶ', 'ἐμοῦ ἦν, καὶ'),
    ('22.3', 'ἐπισυνάγαονται', 'ἐπισυνάγωνται'),
    ('22.5', 'Τε θέομαι', 'Τεθέαμαι'),
    ('22.8', 'ἔν ἀπὸ', 'ἓν ἀπὸ'),
    ('22.11', 'ὦδῆ', 'ὧδε'),
    ('22.11', 'κατηραμέναων· μέ χρι', 'κατηραμένων· μέχρι'),
    ('22.12', 'ἐχαωρίσθη', 'ἐχωρίσθη'),
    ('22.13', 'οὐδέ μὴ μετεγρθῶσιν', 'οὐδὲ μὴ μετεγερθῶσιν'),
    ('23.4', 'ἐμοῦ ἶν', 'ἐμοῦ ἦν'),
    ('24.3', 'ὄμὅιον', 'ὅμοιον'),
    ('24.4', 'καὶ ἧν ἐν', 'καὶ ἦν ἐν'),
    ('24.6', 'μοι Μιχαὴλ,', 'μοι Μιχαήλ,'),
    ('25.2', 'ΙΙερὶ', 'Περὶ'),
    ('26.2', 'δύσν εἰχεν', 'δύσιν εἶχεν'),
    ('26.4', 'τριῶν ὁρέων.', 'τριῶν ὀρέων.'),
    ('26.5', 'ἐπʼ αὐτας.', 'ἐπʼ αὐτάς.'),
    ('27.2', 'καὶ ὦδε ἔσται', 'καὶ ὧδε ἔσται'),
    ('27.3', 'ἐυ ταῖς', 'ἐν ταῖς'),
    ('29.1', 'πρὸς ἀνατολὸς', 'πρὸς ἀνατολὰς'),
    ('29.2', 'τὰ δἐνδρα', 'τὰ δένδρα'),
    ('31.2', 'εὐωδέστερον ὑπέρ πᾶν', 'εὐωδέστερον ὑπὲρ πᾶν'),
    ('32.1', 'πιπέρεαρς.', 'πιπέρεως.'),
    ('32.3', 'δύω μέν ἐκεῖ', 'δύω μὲν ἐκεῖ'),
    ('32.4', 'ὄμοια,', 'ὅμοια,'),
    ('32.6', 'ἐμοῦ ὤν', 'ἐμοῦ ὢν'),
    ('32.6', 'ἐξ οἶ', 'ἐξ οὗ'),
]
JAMES_FILE = "ecw/apocalypsepeter-mrjames.html"
JAMES_URL = "http://www.earlychristianwritings.com/text/apocalypsepeter-mrjames.html"

# Robinson's chapter openings in Lods's lines: (chapter, page, line, first words on that line)
CHAPTERS = [
    (1, 2, 1, "τ . . δε"),
    (2, 2, 5, "ιστηκει δε"),
    (3, 2, 13, "και παρεδωκεν"),
    (4, 3, 4, "και η[νεγκον]"),
    (5, 3, 15, "ην δε μεσημβρια"),
    (6, 4, 9, "και τοτε απεσπασαν"),
    (7, 4, 17, "τοτε οι ιουδαιοι"),
    (8, 5, 9, "συναχθεντες δε"),
    (9, 6, 14, "τη δε νυκτι"),
    (10, 7, 5, "ιδ[οντες]"),
    (11, 7, 16, "συνε"),
    (12, 8, 15, "ορθου δε"),
    (13, 9, 14, "και απελθουσαι"),
    (14, 10, 6, "ην δε τελευταια"),
]

# first words of each codex page as read on the plates (checked against Lods's lines)
PAGE_CHECK = {
    2: "small cross above the text; line 1 ...δε ιουδαιων ουδεις ενιψατο τας χειρας",
    3: "lines 1-2 badly rubbed, as Lods's brackets show; the last line reads ηλιον μη δυναι επι πεφωνευμενω και τις αυτων",
    4: "ειπεν ποτισατε αυτον χολην μετα οξους και κερα",
    5: "[κακον εα]υτοις εποιησαν ηρξαντο κοπτεσθαι",
    6: "οι μαθηται αυτου κλεψωσιν αυτον και υπολαβη",
    7: "κατελθοντας εκειθε πολυ φεγγος εχοντας",
    8: "και ενφανισαι ταυτα τω πειλατω και ετι διανοουμε",
    9: "υπο της οργης ουκ εποιησεν επι τω μνηματι",
    10: "στολην λαμπροτατην οστις εφη αυται οτι ηλθα; the page ends with a braided band",
}


def fetch(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except Exception as e:  # noqa
            if k == tries - 1:
                raise
            print(f"  retry {url}: {e}", file=sys.stderr)
            time.sleep(3 * (k + 1))


def plate(n):
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / f"lods1893_{n:04d}.jpg"
    if not p.exists():
        p.write_bytes(fetch(IA_IMG.format(n=n)))
    return Image.open(p).convert("RGB")


def split_plate(im, rot):
    """Turn the plate upright and return the two page boxes (left, right)."""
    im = im.rotate(rot, expand=True, fillcolor=(255, 255, 255))
    a = np.asarray(im.convert("L")).astype(float)
    H, W = a.shape
    nonpaper = a < 215
    colp = nonpaper[int(H * 0.2):int(H * 0.8)].mean(axis=0)
    sm = np.convolve(colp, np.ones(61) / 61, mode="same")
    lo = int(W * 0.35)
    gap = int(np.argmin(sm[lo:int(W * 0.65)])) + lo

    def bbox(x0, x1):
        sub = nonpaper[:, x0:x1]
        cp = np.convolve(sub[int(H * 0.2):int(H * 0.8)].mean(axis=0), np.ones(31) / 31, mode="same")
        xs = np.where(cp > 0.3)[0]
        rp = np.convolve(sub[:, xs.min():xs.max()].mean(axis=1), np.ones(31) / 31, mode="same")
        y_lo, y_hi = int(H * 0.06), int(H * 0.94)
        ys = np.where(rp[y_lo:y_hi] > 0.5)[0] + y_lo
        return (int(x0 + xs.min() - 60), int(max(0, ys.min() - 60)),
                int(x0 + xs.max() + 60), int(min(H, ys.max() + 60)))
    boxes = [bbox(0, gap), bbox(gap, W)]
    y0 = min(b[1] for b in boxes)
    y1 = max(b[3] for b in boxes)
    return im, [(b[0], y0, b[2], y1) for b in boxes]


def scan_name(p):
    return f"akhmim-p{p:02d}.jpg"


def make_scans(force=False):
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    for n, rot, _pl, pages in PLATES + APOC_PLATES:
        if not force and all((SCAN_DIR / scan_name(p)).exists() for p in pages if p != 20):
            continue
        im, boxes = split_plate(plate(n), rot)
        for p, b in zip(pages, boxes):
            if p == 20:
                continue
            c = im.crop(b)
            s = 2400 / max(c.size)
            if s < 1:
                c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
            c.save(SCAN_DIR / scan_name(p), quality=85)
            print(f"  {scan_name(p)} {c.size}")


def lods_lines(fname="lods1893_gospel_of_peter.txt"):
    pages, cur = {}, None
    for line in (SRC / fname).read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        if line.startswith("PAGE "):
            cur = int(line.split()[1])
            pages[cur] = []
            continue
        n, text = line.split("\t", 1)
        assert int(n) == len(pages[cur]) + 1, (cur, n)
        pages[cur].append(text)
    return pages


def anf_sections():
    p = SRC / "anf9_gospel_of_peter.wiki"
    if not p.exists():
        p.write_bytes(fetch(ANF_URL))
    t = p.read_text(encoding="utf-8")
    t = re.sub(r"<ref>.*?</ref>", "", t, flags=re.S)
    t = re.sub(r"\{\{header.*?\}\}", "", t, flags=re.S)
    t = re.sub(r"==Footnotes==.*", "", t, flags=re.S)
    t = html.unescape(t).replace("\xa0", " ")
    parts = re.split(r"\n\s*(\d{1,2})\s{1,3}(?=[A-Z\[])", t)
    out = {}
    for i in range(1, len(parts), 2):
        body = re.sub(r"\s+", " ", parts[i + 1]).strip()
        body = re.sub(r"''(.+?)''", r"<em>\1</em>", body)
        out[int(parts[i])] = body
    assert sorted(out) == list(range(1, 15)), sorted(out)
    return out


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def chapter_greek(pages):
    """Return {chapter: (html, [pages], first(page,line), last(page,line))}."""
    flat = [(p, i + 1, t) for p in sorted(pages) for i, t in enumerate(pages[p])]
    starts = []
    for ch, p, ln, words in CHAPTERS:
        text = pages[p][ln - 1]
        k = text.find(words)
        assert k >= 0 and (k == 0 or text[k - 1] == " "), (ch, p, ln, words, text)
        starts.append((ch, p, ln, k))
    res = {}
    for j, (ch, p, ln, k) in enumerate(starts):
        nxt = starts[j + 1] if j + 1 < len(starts) else None
        rows, used = [], []
        for (pp, ll, t) in flat:
            if (pp, ll) < (p, ln):
                continue
            if nxt and (pp, ll) > (nxt[1], nxt[2]):
                break
            seg = t
            if (pp, ll) == (p, ln):
                seg = seg[k:]
            if nxt and (pp, ll) == (nxt[1], nxt[2]):
                seg = t[:nxt[3]].rstrip() if (pp, ll) != (p, ln) else t[k:nxt[3]].rstrip()
                if not seg:
                    break
            rows.append(f"<sup>{pp}.{ll}</sup> {esc(seg)}")
            if pp not in used:
                used.append(pp)
            last = (pp, ll)
        res[ch] = ("<p>" + "<br>".join(rows) + "</p>", used, (p, ln), last)
    return res


def james_sections():
    """M. R. James, The Apocryphal New Testament (1924), 'The Akhmim Fragment', verses 1-34,
    from the earlychristianwritings.com transcription. James's bracketed comment in verse 30
    (on the LXX of Job) is returned separately as a note."""
    t = (SRC / JAMES_FILE).read_text(encoding="latin-1")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S | re.I)
    t = re.sub(r"<I>(.*?)</I>", r"\1", t, flags=re.S | re.I)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = t[t.index("THE AKHMIM FRAGMENT"):t.index("THE BODLEIAN LEAF")]
    t = re.sub(r"\s+", " ", t)
    t = t[t.index(" 1 Many of them"):]
    note = re.search(r"\[This is suggested.*?\]", t).group(0)
    t = t.replace(note, " ")
    parts = re.split(r"\s(\d{1,2})\s+(?=[A-Z(])", " " + t)
    out = {}
    for i in range(1, len(parts), 2):
        out[int(parts[i])] = re.sub(r"\s+([,.;:?!])", r"\1", parts[i + 1]).strip()
    assert sorted(out) == list(range(1, 35)), sorted(out)
    return out, note.strip("[] ")


def segment(pages, order, anchors):
    """Cut Lods's lines (pages in reading order) into sections at the anchors.
    Returns {n: (html, [pages used], (page, line) first, (page, line) last)}."""
    flat = [(p, i + 1, t) for p in order for i, t in enumerate(pages[p])]
    pos = {(p, l): k for k, (p, l, _t) in enumerate(flat)}
    starts = []
    for n, p, ln, anc in anchors:
        text = pages[p][ln - 1]
        pre, post = anc.split("|")
        k = text.find(pre + post)
        assert k >= 0 and text.count(pre + post) == 1, (n, p, ln, anc, text)
        starts.append((n, pos[(p, ln)], k + len(pre)))
    res = {}
    for j, (n, fk, off) in enumerate(starts):
        nk, noff = (starts[j + 1][1], starts[j + 1][2]) if j + 1 < len(starts) else (len(flat), 0)
        rows, used = [], []
        for k in range(fk, min(nk, len(flat) - 1) + 1):
            if k == nk and noff == 0:
                break
            p, l, t = flat[k]
            a = off if k == fk else 0
            b = noff if k == nk else len(t)
            seg = t[a:b]
            if not seg.strip():
                continue
            rows.append(f"<sup>{p}.{l}</sup> {esc(seg.strip())}")
            if p not in used:
                used.append(p)
            last = (p, l)
        res[n] = ("<p>" + "<br>".join(rows) + "</p>", used, (flat[fk][0], flat[fk][1]), last)
    return res


def build_apocalypse():
    pages = lods_lines("lods1893_apocalypse_of_peter.txt")
    assert sorted(pages) == list(range(13, 20))
    greek = segment(pages, APOC_PAGES, APOC_VERSES)
    eng, james_note = james_sections()
    sections, used_all = [], []
    for v in range(1, 35):
        g, used, first, last = greek[v]
        files = [f"{KEY}/{scan_name(p)}" for p in used]
        used_all += [f for f in files if f not in used_all]
        span = f"p. {first[0]}, line {first[1]} to p. {last[0]}, line {last[1]}" if first != last else f"p. {first[0]}, line {first[1]}"
        checks = "; ".join(f"p. {p} begins ‹{APOC_PAGE_CHECK[p]}›" for p in used)
        anc = APOC_VERSES[v - 1][3].replace("|", "")
        sections.append({
            "section": str(v),
            "original_ref": f"Apocalypse of Peter {v} (James 1924); Akhmim codex {span} (Lods 1893)",
            "original_text": g,
            "text": f"<p><sup>{v}</sup> {esc(eng[v])}</p>",
            "scan_pages": files,
            "scan_note": (f"Akhmim codex {span}, page and line numbers as printed by Lods (1893), whose heliogravure "
                          f"plates are shown; the codex pages carry the text in the order 19, 18, 17, 16, 15, 14, 13. "
                          f"Checked on the plates: {checks}. The verse opening was located in Lods's lines by its Greek words (‹{anc}›)."),
        })
    tid = PREFIX + "apocalypse-of-peter"
    entry = {
        "id": tid, "slug": tid,
        "title": "Apocalypse of Peter (Akhmim codex, pages 19-13)",
        "language": "Greek (Lods 1893 transcription) / English (M. R. James 1924)",
        "source": "Akhmim codex (P. Cair. 10759) pages 19-13 in A. Lods's heliogravure plates (1893, Internet Archive) + Lods's diplomatic transcription + English of M. R. James, The Apocryphal New Testament (1924, public domain)",
        "description": "The Greek fragment of the Apocalypse of Peter from the Akhmim codex: a vision of the righteous in a bright land and of sinners punished, "
                       "each verse linked to the photographed codex page that carries it.",
        "introduction": (
            "<p>The <strong>Apocalypse of Peter</strong> is an early Christian revelation, probably of the first half of the 2nd century, in which "
            "Christ shows Peter the glory of the righteous and the punishments of sinners. It was read in some churches in the 2nd and 3rd centuries "
            "(the Muratorian fragment names it, with reservations, beside the Apocalypse of John). The fuller form survives only in an Ethiopic version; "
            "the Greek fragment shown here was found in 1886-87 in the Akhmim codex, in the same small parchment book as the Gospel of Peter.</p>"
            "<p><strong>The manuscript.</strong> In the Akhmim codex (Cairo, Egyptian Museum, P. Cair. 10759) the fragment fills pages 19 to 13: "
            "the leaves were bound so that the text runs backwards through Lods's page numbers, 19, 18, 17, 16, 15, 14, 13. Pages 19 and 14 have a small cross "
            "above the first line. The text begins and ends in mid-discourse. The pages shown are A. Lods's heliogravure plates VII-X (1893), made from "
            "photographs of the manuscript, cut out of the plates and turned upright.</p>"
            "<p><strong>Texts and mapping.</strong> The Greek is Lods's line-by-line diplomatic transcription, with his page and line numbers (page.line); "
            "dots are letters Lods could not read (one dot per letter), brackets are letters he took from Bouriant's first copy or that were already lost "
            "when the text was copied. Each section is one verse of M. R. James's translation (1924), whose openings were located in Lods's lines by their Greek words. "
            "James translated a critical text, so where the manuscript is damaged his English gives the restored sense.</p>"
        ),
        "translator_notes": [
            "Lods's signs: dots = lost or illegible letters (one per letter); [ ] = letters not legible on the photographs, given from Bouriant's copy, "
            "or (18.18-19, 17.19-20, 15.15, 14.11 in his notes) gaps that were already in the exemplar. Bars over nomina sacra (ο̅θ̅ς̅, ο̅κ̅ς̅, κ̅ω̅, α̅ν̅ο̅υ̅ς̅) "
            "and over a final letter for a dropped nu are combining overlines, placed over every letter Lods's bar covers.",
            "Lods prints the manuscript's spelling (e.g. 19.4 πινωντας, 17.11 τοπως, 17.14 σχολαζον, 16.9 ελευσεθαι, 14.17 καγω) and almost no accents; "
            "the transcription follows his print.",
            "English: M. R. James, The Apocryphal New Testament (Oxford 1924), 'The Akhmim Fragment', verses 1-34, as transcribed at earlychristianwritings.com. "
            "James's alternative renderings in parentheses are kept. His comment at verse 30 is moved here: " + james_note,
        ],
        "translation": sections,
        "verification": {
            "scan_source": f"A. Lods, Memoires publies par les membres de la Mission archeologique francaise au Caire IX.3 (Paris 1893), plates VII-X; Internet Archive {IA_DETAILS} (images 0032-0035)",
            "scan_license": "Public domain (published 1893); scan by the Internet Archive from the Bibliotheque de l'Universite Bordeaux Montaigne copy",
            "scan_manuscript": "Cairo, Egyptian Museum, P. Cair. 10759 (Akhmim codex), parchment, dated by scholars between the 6th and 9th centuries; Apocalypse of Peter on pages 19-13. Images: heliogravure plates from photographs of the manuscript (Lods 1893).",
            "scan_mapping": "Page and line numbers from Lods's transcription (1893); page numbers as printed under each plate page; first line of every page compared with the transcription on the plate; verse openings located in the transcription by their Greek words.",
            "scan_mapping_urls": [IA_DETAILS],
            "scan_local_paths": used_all,
            "original_text_source": "A. Lods, transcription of the Apocalypse of Peter in Memoires ... Mission archeologique francaise au Caire IX.3 (1893) pp. 224-228, transcribed from the printed pages (Internet Archive MMAF9.3, images 0011-0015)",
            "original_text_license": "public domain (published 1893)",
            "translation_source": f"M. R. James, The Apocryphal New Testament (Oxford: Clarendon Press, 1924), transcription at {JAMES_URL}",
            "translation_license": "public domain (published 1924; US term expired; James died 1936)",
            "translator": "M. R. James (1924)",
            "verified_date": TODAY,
        },
    }
    (PUB / f"{tid}.json").write_text(json.dumps(entry, ensure_ascii=False, indent=2), encoding="utf-8")
    row = {
        "id": tid, "slug": tid, "order": 2, "title": entry["title"],
        "author_id": "apocalypse-of-peter", "language": "Greek",
        "era": "Apostolic", "tradition": "christian", "category": "sacred-text",
        "date_approx": "early 2nd century AD (composition); Akhmim codex 6th-9th century",
        "century": 2, "source": entry["source"], "description": entry["description"],
        "themes": ["apocalypse-of-peter", "akhmim", "apocalypse", "heaven", "hell", "apocrypha", "greek", "verified"],
        "is_first_translation": False, "status": "published",
        "scans": {"pages": [{"file": f, "caption": f"Akhmim codex, page {int(f[-6:-4])} (Lods 1893)"} for f in used_all]},
    }
    print(f"wrote {tid}: {len(sections)} sections, {len(used_all)} pages")
    return row


def enoch_scans(force=False):
    for n in ENOCH_IMAGES:
        pages = (21 + 2 * (n - 36), 22 + 2 * (n - 36))
        if not force and all((SCAN_DIR / scan_name(p)).exists() for p in pages):
            continue
        im = plate(n)
        rot = 0 if im.width > im.height else (270 if n % 2 == 0 else 90)
        im, boxes = split_plate(im, rot)
        for p, b in zip(pages, boxes):
            c = im.crop(b)
            s = 2400 / max(c.size)
            if s < 1:
                c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
            c.save(SCAN_DIR / scan_name(p), quality=85)
            print(f"  {scan_name(p)} {c.size}")


def swete_greek():
    """Swete's Greek 1 Enoch 1-32 (First1KGreek tlg1463.tlg001.1st1K-grc1), with the digitisation
    errors listed in ENOCH_FIXES corrected to Swete's printed page. Returns {chapter: [(verse, text)]}."""
    from xml.etree import ElementTree as ET
    T = "{http://www.tei-c.org/ns/1.0}"
    body = ET.parse(SRC / SWETE_FILE).getroot().find(f".//{T}body")

    def txt(el):
        out = []

        def walk(e):
            if e.tag == T + "note":
                if e.tail:
                    out.append(e.tail)
                return
            if e.tag == T + "gap":
                out.append(" … ")
            if e.tag == T + "del":          # Swete's square brackets
                out.append("[" + "".join(e.itertext()) + "]")
                if e.tail:
                    out.append(e.tail)
                return
            if e.text:
                out.append(e.text)
            for c in e:
                walk(c)
            if e.tail:
                out.append(e.tail)
        if el.text:
            out.append(el.text)
        for c in el:
            walk(c)
        return re.sub(r"\s+", " ", "".join(out)).strip()

    d = {}
    for ch in body.iter(T + "div"):
        if ch.get("subtype") != "chapter" or int(ch.get("n")) > 32:
            continue
        for v in ch:
            if v.get("subtype") == "verse":
                t = re.sub(r"^[\s…]*[⁰¹²³⁴⁵⁶⁷⁸⁹0-9]+\s*", "", txt(v))
                d[f"{ch.get('n')}.{v.get('n')}"] = t
    for ref, wrong, right in ENOCH_FIXES:
        assert d[ref].count(wrong) == 1, (ref, wrong)
        d[ref] = d[ref].replace(wrong, right)
    out = {}
    for ref, t in d.items():
        c, v = (int(x) for x in ref.split("."))
        assert not re.search(r"[A-Za-z0-9|]", t), (ref, t)
        out.setdefault(c, []).append((v, t))
    return out


def enoch_pages_for(c, verses):
    starts = sorted((cv[:2], p) for p, cv in ((p, ENOCH_PAGES[p]) for p in ENOCH_PAGES))

    def page_of(cv):
        return max(p for st, p in starts if st <= cv)
    pages = set()
    for v in verses:
        p = page_of((c, v))
        pages.add(p)
        if ENOCH_PAGES[p][:2] == (c, v) and ENOCH_PAGES[p][2]:
            pages.add(p - 1)                    # the verse begins on the previous page
        for q, (cc, vv, mid, _w) in ENOCH_PAGES.items():
            if (cc, vv) == (c, v) and mid:
                pages.add(q)                    # continues onto the next page
    pages |= set(ENOCH_EXTRA.get(c, []))
    return sorted(pages)


def build_enoch(force=False):
    enoch_scans(force)
    grc = swete_greek()
    charles = json.loads(CHARLES_FILE.read_text(encoding="utf-8"))
    sections, used_all = [], []
    for c in sorted(grc):
        verses = [v for v, _t in grc[c]]
        pages = enoch_pages_for(c, verses)
        dbl = ENOCH_DOUBLET.get(c, [])
        files = [f"{KEY}/{scan_name(p)}" for p in dbl + pages]
        for f in files:
            if f not in used_all:
                used_all.append(f)
        g = " ".join(f"<sup>{v}</sup>{esc(t)}" for v, t in grc[c])
        ch = charles[str(c)]
        e_html, src = (ch["G"], "Gg") if ch.get("G") and ch["G"] != ch["E"] else (ch["E"], "E")
        e_html = "".join(e_html) if isinstance(e_html, list) else e_html
        checks = "; ".join(f"p. {p} begins ‹{ENOCH_PAGES[p][3]}›" for p in pages if p in ENOCH_PAGES)
        note = (f"Akhmim codex page{'s' if len(pages) > 1 else ''} {', '.join(map(str, pages))} (Lods's page numbers, printed under each plate page). "
                f"Checked on the plates: {checks}. Chapter {c} runs from verse {verses[0]} to {verses[-1]} in Swete's numbering; "
                f"page spans follow the first words of each page, read on the plates, and Lods's page/line/chapter/verse list (1893, pp. 230-232).")
        if dbl:
            note += (f" Pages {', '.join(map(str, dbl))} carry a second copy of 19.3-21.9 that the scribe wrote before 1.1 (Lods's list: 21,5 = 20.3; 21,19 = 21.1; "
                     "22,2 = 21.3; 23,7 = 21.9); its wording differs in places from the main copy, whose Greek is shown.")
        if c == 3:
            note += " The manuscript goes straight on from 3.1 to 5.1: chapter 4 and the opening of 5.1 in the Ethiopic are not in this Greek text."
        if src == "Gg":
            # Charles prints a separate translation of the Greek only for some verses of chapters 22, 27 and 32;
            # for the others his one translation is made from the Ethiopic (QC wave 2, 2026-11-12).
            gsplit = re.split(r"<sup>(\d+)</sup>", e_html)
            gver = {gsplit[i]: gsplit[i + 1].strip() for i in range(1, len(gsplit) - 1, 2)}
            esplit = re.split(r"<sup>(\d+)</sup>", "".join(ch["E"]) if isinstance(ch["E"], list) else ch["E"])
            ever = {esplit[i]: esplit[i + 1].strip() for i in range(1, len(esplit) - 1, 2)}
            gv = [v for v in gver if gver[v] != ever.get(v)]
            ev = [v for v in gver if v not in gv]
            note += (f" Charles prints a separate translation of the Akhmim Greek for verse{'s' if len(gv) > 1 else ''} {', '.join(gv)} of this chapter, "
                     f"and that is the English shown there; for verse{'s' if len(ev) > 1 else ''} {', '.join(ev)} he gives one translation, made from the Ethiopic, "
                     "in which ⌜ ⌝ mark words that are in the Greek but not the Ethiopic and 〚 〛 words that are in the Ethiopic but not the Greek.")
            if c == 32:
                note += (" The manuscript's text stops in 32.6 on the last written line of p. 66, ‹φρονησεως εξ ου εφαγεν ο πατηρ σου› "
                         "(“of which thy father ate”), and the rest of the page is blank. The English of verse 6 goes on past that point with "
                         "Charles's translation of the Ethiopic (“old (in years) and thy aged mother, who were before thee, have eaten, and they learnt "
                         "wisdom ... and they were driven out of the garden”); those words are not on the page.")
        else:
            note += " The English is Charles's translation of the Ethiopic version; words he marks ⌜ ⌝ are in the Greek but not the Ethiopic, words in 〚 〛 are in the Ethiopic but not the Greek."
        sections.append({
            "section": str(c),
            "original_ref": f"1 Enoch {c}; Akhmim codex p. {pages[0]}" + (f"-{pages[-1]}" if len(pages) > 1 else ""),
            "original_text": f"<p>{g}</p>",
            "text": e_html,
            "scan_pages": files,
            "scan_note": note,
        })
    tid = PREFIX + "enoch-1-32"
    entry = {
        "id": tid, "slug": tid,
        "title": "1 Enoch 1-32 in Greek (Akhmim codex, pages 21-66)",
        "language": "Greek (Swete 1905) / English (R. H. Charles 1917)",
        "source": "Akhmim codex (P. Cair. 10759) pages 21-66 in A. Lods's heliogravure plates (1893, Internet Archive) + Greek of H. B. Swete, The Old Testament in Greek III (1905; First1KGreek, proofread against the print) + English of R. H. Charles (1917, public domain)",
        "description": "The Book of the Watchers (1 Enoch 1-32) in the Greek of the Akhmim codex, the longest Greek witness to the book, chapter by chapter on the photographed pages.",
        "introduction": (
            "<p>The <strong>Book of the Watchers</strong> (1 Enoch 1-36) tells how the angels called Watchers came down to the daughters of men, "
            "taught forbidden arts and fathered the giants, and how Enoch, taken up before God, carried the sentence against them and was shown the "
            "places of the earth, of punishment and of paradise. It was written in Aramaic in the 3rd century BC; the whole of 1 Enoch survives only in "
            "Ethiopic (shown in this library under 1 Enoch, Ethiopic). The Akhmim codex preserves the Greek translation of chapters 1-32, the longest Greek witness.</p>"
            "<p><strong>The manuscript.</strong> In the Akhmim codex (Cairo, Egyptian Museum, P. Cair. 10759) the Enoch text fills pages 21-66 after the Apocalypse of Peter, "
            "in two hands: a larger sloping uncial on pages 21-50 and a smaller, closer one on pages 51-66. The first scribe began on page 21 with a passage from the "
            "middle of the book (19.3-21.9) and then started the book itself on page 23, line 8; the passage was copied again in its place on pages 57-59. "
            "Chapter 4 and the opening of 5.1 are missing: the copyist went straight on from 3.1 to 5.1. The pages are shown from A. Lods's heliogravure plates of 1893.</p>"
            "<p><strong>Texts and mapping.</strong> The Greek is H. B. Swete's edited text of the Akhmim manuscript (1905), from the First1KGreek digital edition, "
            "proofread here against Swete's printed pages (137 digitisation errors corrected). It is an edited text, not a line-by-line transcription. "
            "Each section is one chapter. The page or pages carrying each chapter were found by reading the first words of every page on the plates and by "
            "Lods's list of page, line, chapter and verse (1893). The English is R. H. Charles's translation (1917), made from the Ethiopic with the Greek compared "
            "(and, for some verses of chapters 22, 27 and 32, his separate translation of the Greek), so it does not always match the Greek word for word. "
            "The manuscript stops in the middle of 32.6; the English of that verse goes on to its end with Charles's translation of the Ethiopic, "
            "which is not on the page.</p>"
        ),
        "translator_notes": [
            "Greek: H. B. Swete, The Old Testament in Greek according to the Septuagint III (Cambridge 1905), Enoch 1-32, digital text of the First1KGreek project "
            "(tlg1463.tlg001.1st1K-grc1, CC BY-SA 4.0). Swete's apparatus and the parallel texts of Syncellus are not shown; his square brackets are kept.",
            "Proofreading: every page of Swete's Greek (archive.org theoldtestamenti03swetuoft, leaves 813-832) was read by OCR twice and aligned with the digital text; "
            "every word that neither OCR reading confirmed was looked up on the page image. These digitisation errors were corrected to Swete's print: "
            + "; ".join(f"{r} '{w}' to '{c}'" for r, w, c in ENOCH_FIXES) + ".",
            "English: R. H. Charles, The Book of Enoch (SPCK, London 1917), Project Gutenberg #77935, as prepared for the 1 Enoch (Ethiopic) entries of this library. "
            "Charles's signs: ⌜ ⌝ words in the Greek but not the Ethiopic; 〚 〛 words in the Ethiopic but not the Greek; [ ] interpolations; ( ) words supplied; † † corrupt text.",
            "Verse numbers in the Greek are Swete's and in the English Charles's; they differ in a few places.",
        ],
        "translation": sections,
        "verification": {
            "scan_source": f"A. Lods, Memoires publies par les membres de la Mission archeologique francaise au Caire IX.3 (Paris 1893), plates of codex pages 21-66; Internet Archive {IA_DETAILS} (images 0036-0058)",
            "scan_license": "Public domain (published 1893); scan by the Internet Archive from the Bibliotheque de l'Universite Bordeaux Montaigne copy",
            "scan_manuscript": "Cairo, Egyptian Museum, P. Cair. 10759 (Akhmim codex), parchment, dated by scholars between the 6th and 9th centuries; 1 Enoch 1.1-32.6 on pages 23-66, a second copy of 19.3-21.9 on pages 21-23. Images: heliogravure plates from photographs of the manuscript (Lods 1893).",
            "scan_mapping": "Page numbers as printed under each plate page; first words of every page read on the plates and located in the Greek; checked against Lods's list of page, line, chapter and verse (1893, pp. 230-232).",
            "scan_mapping_urls": [IA_DETAILS, SWETE_PRINT],
            "scan_local_paths": used_all,
            "original_text_source": f"H. B. Swete, The Old Testament in Greek III (Cambridge 1905), Enoch 1-32; First1KGreek tlg1463.tlg001.1st1K-grc1; corrections checked on {SWETE_PRINT}",
            "original_text_license": "edition public domain (1905); digital text CC BY-SA 4.0 (Open Greek and Latin, First1KGreek)",
            "translation_source": f"R. H. Charles, The Book of Enoch (SPCK, London 1917), Project Gutenberg eBook #77935: {CHARLES_URL}",
            "translation_license": "public domain (published 1917)",
            "translator": "R. H. Charles (1917)",
            "verified_date": TODAY,
        },
    }
    (PUB / f"{tid}.json").write_text(json.dumps(entry, ensure_ascii=False, indent=2), encoding="utf-8")
    row = {
        "id": tid, "slug": tid, "order": 3, "title": entry["title"],
        "author_id": "enoch-greek", "language": "Greek",
        "era": "Second Temple", "tradition": "jewish", "category": "sacred-text",
        "date_approx": "3rd century BC (composition); Greek translation before the 1st century AD; Akhmim codex 6th-9th century",
        "century": -3, "source": entry["source"], "description": entry["description"],
        "themes": ["enoch", "1-enoch", "book-of-the-watchers", "watchers", "akhmim", "apocrypha", "greek", "verified"],
        "is_first_translation": False, "status": "published",
        "scans": {"pages": [{"file": f, "caption": f"Akhmim codex, page {int(f[-6:-4])} (Lods 1893)"} for f in used_all]},
    }
    print(f"wrote {tid}: {len(sections)} sections, {len(used_all)} pages")
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    make_scans(args.force)
    pages = lods_lines()
    assert sorted(pages) == list(range(2, 11))
    greek = chapter_greek(pages)
    eng = anf_sections()

    sections, used_all = [], []
    for ch in range(1, 15):
        g, used, first, last = greek[ch]
        files = [f"{KEY}/{scan_name(p)}" for p in used]
        for f in files:
            if f not in used_all:
                used_all.append(f)
        span = f"p. {first[0]}, line {first[1]} to p. {last[0]}, line {last[1]}"
        checks = "; ".join(f"p. {p} begins ‹{PAGE_CHECK[p]}›" for p in used)
        sections.append({
            "section": str(ch),
            "original_ref": f"Gospel of Peter {ch} (Robinson); Akhmim codex {span} (Lods 1893)",
            "original_text": g,
            "text": f"<p><sup>{ch}</sup> {eng[ch]}</p>",
            "scan_pages": files,
            "scan_note": (f"Akhmim codex {span}, page and line numbers as printed by Lods (1893), whose heliogravure "
                          f"plates are shown. Checked on the plates: {checks}. The chapter opening was located in "
                          f"Lods's lines by its Greek words (‹{CHAPTERS[ch - 1][3]}›)."),
        })

    tid = PREFIX + "gospel-of-peter"
    entry = {
        "id": tid, "slug": tid,
        "title": "Gospel of Peter (Akhmim codex, pages 2-10)",
        "language": "Greek (Lods 1893 transcription) / English (J. A. Robinson)",
        "source": "Akhmim codex (P. Cair. 10759) pages 2-10 in A. Lods's heliogravure plates (1893, Internet Archive) + Lods's diplomatic transcription + English of J. Armitage Robinson (Ante-Nicene Fathers IX, public domain)",
        "description": "The surviving fragment of the Gospel of Peter (trial, crucifixion, burial and resurrection of Jesus), "
                       "in the Greek of the only manuscript, the Akhmim codex, each chapter linked to the photographed page that carries it.",
        "introduction": (
            "<p>The <strong>Gospel of Peter</strong> was known only by name, from Eusebius and from Serapion of Antioch (c. 200 AD), "
            "until a long fragment of it was found in the winter of 1886-87 in a monk's grave at Akhmim (ancient Panopolis) in Upper Egypt. "
            "The fragment tells the story of the passion from Pilate's hand-washing to the resurrection, in the first person of Simon Peter, "
            "and breaks off as Peter, Andrew and Levi go to the sea. It is now generally dated to the 2nd century.</p>"
            "<p><strong>The manuscript.</strong> The Akhmim codex (Cairo, Egyptian Museum, P. Cair. 10759) is a small parchment book of 33 leaves; proposed dates for its hands range from the 6th to the 9th century. "
            "Page 1 carries a cross; the Gospel of Peter fills pages 2-10 and ends with a braided band; the Apocalypse of Peter and the Greek text of 1 Enoch 1-32 follow. "
            "The pages shown are A. Lods's heliogravure plates of 1893, made from photographs taken in the Gizeh Museum: each plate reproduced two pages, "
            "and each page has been cut out of its plate and turned upright here.</p>"
            "<p><strong>Texts and mapping.</strong> The Greek is Lods's line-by-line diplomatic transcription of the same pages, "
            "with his page and line numbers (shown as page.line), so every line can be found on the photograph. "
            "Each section is one chapter of J. Armitage Robinson's division, which is also the division of his English translation; "
            "the chapter openings were located in Lods's lines by their Greek words. Robinson revised his translation against the photographic facsimile.</p>"
        ),
        "translator_notes": [
            "Lods's signs: [ ] letters not legible on the photographs and given from Bouriant's first copy; dots mark lost letters; the manuscript has no accents and almost no punctuation.",
            "A bar over a group of letters (nomina sacra such as κ̅υ̅ for κυριου, θ̅υ̅ for θεου, α̅ν̅ω̅ν̅ for ανθρωπων) or over a final letter standing for a dropped nu is shown with a combining overline.",
            "Lods prints ηι with iota adscript and η̈ with two dots at 6.14, and an apostrophe after ϊωσηφ (2.6) and μαριαμ (8.16), as in the manuscript.",
            "Chapter numbers (1-14) are J. Armitage Robinson's, used in his English translation.",
        ],
        "translation": sections,
        "verification": {
            "scan_source": f"A. Lods, Memoires publies par les membres de la Mission archeologique francaise au Caire IX.3 (Paris 1893), plates II-VI; Internet Archive {IA_DETAILS} (images 0027-0031)",
            "scan_license": "Public domain (published 1893); scan by the Internet Archive from the Bibliotheque de l'Universite Bordeaux Montaigne copy",
            "scan_manuscript": "Cairo, Egyptian Museum, P. Cair. 10759 (Akhmim codex, Codex Panopolitanus), parchment, dated by scholars between the 6th and 9th centuries, found at Akhmim 1886-87; Gospel of Peter on pages 2-10. Images: heliogravure plates from photographs of the manuscript (Lods 1893).",
            "scan_mapping": "Page and line numbers from Lods's transcription (1893), which prints them for every line; plate and page numbers as printed under each plate page; first line of every page checked on the plate; chapter openings located in the transcription by their Greek words.",
            "scan_mapping_urls": [IA_DETAILS],
            "scan_local_paths": used_all,
            "original_text_source": "A. Lods, transcription of the Gospel of Peter in Memoires ... Mission archeologique francaise au Caire IX.3 (1893) pp. 219-224, transcribed from the printed pages (Internet Archive MMAF9.3)",
            "original_text_license": "public domain (published 1893)",
            "translation_source": f"J. Armitage Robinson, The Gospel according to Peter, in Ante-Nicene Fathers vol. IX (ed. A. Menzies, 1896); Wikisource: {ANF_PAGE}",
            "translation_license": "public domain (published 1896)",
            "translator": "J. Armitage Robinson (1896)",
            "verified_date": TODAY,
        },
    }
    (PUB / f"{tid}.json").write_text(json.dumps(entry, ensure_ascii=False, indent=2), encoding="utf-8")
    row = {
        "id": tid, "slug": tid, "order": 1, "title": entry["title"],
        "author_id": "gospel-of-peter", "language": "Greek",
        "era": "Apostolic", "tradition": "christian", "category": "sacred-text",
        "date_approx": "2nd century AD (composition); Akhmim codex 6th-9th century",
        "century": 2, "source": entry["source"], "description": entry["description"],
        "themes": ["gospel-of-peter", "akhmim", "passion-narrative", "resurrection", "apocrypha", "greek", "verified"],
        "is_first_translation": False, "status": "published",
        "scans": {"pages": [{"file": f"{KEY}/{scan_name(1)}", "caption": "Akhmim codex, page 1 (cross)"}]
                  + [{"file": f, "caption": f"Akhmim codex, page {int(f[-6:-4])} (Lods 1893)"} for f in used_all]},
    }
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX,
            "label": "Akhmim Codex (Gospel and Apocalypse of Peter)",
            "group": "Early Christian",
            "date_sort": 150,
            "author_name": "Gospel of Peter and Apocalypse of Peter (2nd c. AD; Akhmim codex, 6th-9th c.)",
            "source_url": IA_DETAILS,
            "critical_edition": "A. Lods, diplomatic transcription and heliogravure facsimile (1893)",
            "translator_name": "J. Armitage Robinson (1896); M. R. James (1924)",
            "original_lang_label": "Greek · Lods 1893 (diplomatic)",
            "original_lang_code": "grc",
            "edition_label": "",
            "search_terms": "gospel of peter apocalypse of peter akhmim panopolis codex panopolitanus apocrypha passion resurrection pilate herod heaven hell punishments",
            "description": "The Gospel of Peter and the Greek fragment of the Apocalypse of Peter from the Akhmim codex, page by page in Lods's 1893 photographic plates with his line-by-line transcription, Robinson's English (Gospel) and James's English (Apocalypse).",
        },
        "texts": [row, build_apocalypse(), build_enoch(args.force)],
        "authors": [{
            "id": "gospel-of-peter", "name": "Gospel of Peter", "dates": "2nd c. AD (composition)", "century": 2,
            "era": "Apostolic", "tradition": "christian", "language": "Greek",
            "bio": "Anonymous gospel written in the name of Simon Peter, known from early church writers and from one fragment found at Akhmim in Egypt in 1886-87.",
        }, {
            "id": "apocalypse-of-peter", "name": "Apocalypse of Peter", "dates": "early 2nd c. AD (composition)", "century": 2,
            "era": "Apostolic", "tradition": "christian", "language": "Greek",
            "bio": "Anonymous early Christian revelation in the name of Simon Peter, describing heaven and the punishments of sinners; known in Greek from the Akhmim codex and in full from an Ethiopic version.",
        }, {
            "id": "enoch-greek", "name": "1 Enoch (Greek translation)", "dates": "3rd c. BC (Book of the Watchers)", "century": -3,
            "era": "Second Temple", "tradition": "jewish", "language": "Greek",
            "bio": "The Greek translation of the Book of the Watchers (1 Enoch 1-36), preserved for chapters 1-32 in the Akhmim codex.",
        }],
    }
    COLL.write_text(json.dumps(coll, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {tid}: {len(sections)} sections, {len(used_all)} pages")


if __name__ == "__main__":
    main()
