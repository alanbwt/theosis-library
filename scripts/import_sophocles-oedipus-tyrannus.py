#!/usr/bin/env python3
"""
import_sophocles-oedipus-tyrannus.py: Sophocles, Oedipus Tyrannus (Oedipus the King), complete
(lines 1-1530), page by page on the oldest manuscript of Sophocles, Florence, Biblioteca Medicea
Laurenziana, Plut. 32.9 (10th century; Sophocles siglum L).

Four entries; 32 sections, one per manuscript page (fol. 33v-49r), each holding exactly the verses
that stand on that page.

Chain of evidence
  1. MANUSCRIPT  Florence, Biblioteca Medicea Laurenziana, Plut. 32.9, parchment, library dating
     901-1000: Sophocles (fol. 1r-118v), Aeschylus, Apollonius Rhodius, with scholia. Teca digitale
     BML (CONTENTdm IIIF), manifest https://cdm21059.contentdm.oclc.org/iiif/2/plutei:711140/manifest.json.
     Fol. 33r carries the end of the Electra and the hypotheses of this play; the play begins on
     fol. 33v under the title ΟΙΔΙΠΟΥΣ ΤΥΡΑΝΝΟΣ and ends on fol. 49r with the subscription
     σοφοκλέους οἰδίπους τύραννος. One column of about 48 verse lines per page, scholia in the margins.
  2. MAPPING  The first and the last verse line of every one of the 32 pages were read on enlarged,
     contrast-enhanced crops of the full-size IIIF images and identified in the Greek text; each
     page's last verse was checked against the next page's first. The words read are stored in
     PAGES and quoted in every scan_note. On the pages written wholly in iambic trimeters the
     written lines of the column were also counted against the edition's verse count; that count
     found the verses the scribe left out of the column and a corrector added (62, 141, 579, 800:
     see PAGES). No page was placed by counting or by text length. Where the scribe's division of
     a lyric line puts its first words at the foot of one page and the rest at the head of the
     next, the line is printed with the second page and that section shows both photographs
     (STRADDLE).
  3. GREEK  Francis Storr, Sophocles I (Loeb Classical Library; London: Heinemann / New York:
     Macmillan, 1912), Perseus canonical-greekLit tlg0011.tlg004.perseus-grc2 (CC BY-SA 4.0;
     edition public domain). Variant notes inside lines are left out. After 625 Storr marks a lost
     verse (Perseus line "625a", an empty line): the manuscript has no such verse, so nothing is
     printed there. Perseus numbers the ten verses 1280-1289 as "1279a, 1280 ... 1288"; they are
     shown with the usual numbers (NUMBER_FIX).
  4. ENGLISH  Sir Richard C. Jebb, The Tragedies of Sophocles translated into English prose
     (Cambridge University Press, 1904; printing of 1917), pp. 3-58, public domain (published 1904;
     Jebb died 1905). Text: the proofread Wikisource transcription of that printing ("Tragedies of
     Sophocles (Jebb 1917)", Page: 15-70), fetched through the MediaWiki API with revision ids and
     cached in data/sources/sophocles-oedipus-tyrannus/jebb1917-wikisource-pages.json. The Perseus English
     file (perseus-eng2) is labelled "Modernized by Perseus" and was not used. The transcription
     was compared word by word with the archive.org OCR of the same printing (item
     tragediesofsoph00soph); the differences were OCR errors. Three slips of the transcription were
     corrected after reading the page images of that scan (JEBB_FIX, SIDENOTE_FIX). Jebb's bracketed supplement
     for the verse he assumes lost after 625 is left out, since it translates nothing on the page
     (JEBB_DROP).
     Jebb's prose keeps the speeches of the Greek one for one (441 speeches; checked by the script
     against the speakers and against his marginal line numbers), so every English speech is
     numbered with the first verse of its Greek speech. Where a page ends inside a speech the
     English is cut at the clause nearest the break (CUTS) and the section says so.

Usage:
    python3 scripts/import_sophocles-oedipus-tyrannus.py           # build
    python3 scripts/import_sophocles-oedipus-tyrannus.py --force   # re-make the page images
"""

import argparse
import html as H
import io
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

KEY = "sophocles-oedipus-tyrannus"
PLAY = "Oedipus Tyrannus"
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
PREFIX = f"verified-{KEY}-"
TODAY = date.today().isoformat()
TEI = "{http://www.tei-c.org/ns/1.0}"
UA = "TheosisLibrary/1.0 (non-commercial research; +https://theosislibrary.com)"

GREEK_FILE = "tlg0011.tlg004.perseus-grc2.xml"
GREEK_URL = "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0011/tlg004/" + GREEK_FILE
WS_API = "https://en.wikisource.org/w/api.php"
WS_TITLE = "Page:Tragedies of Sophocles (Jebb 1917).djvu/%d"
WS_INDEX = "https://en.wikisource.org/wiki/Index:Tragedies_of_Sophocles_(Jebb_1917).djvu"
WS_PAGES = (15, 70)                      # Wikisource Page: numbers = printed pp. 3-58
WS_CACHE = "jebb1917-wikisource-pages.json"
JEBB_ITEM = "https://archive.org/details/tragediesofsoph00soph"
JEBB_TXT = "jebb1917_oedipus-the-king.txt"

BML_SVC = "https://cdm21059.contentdm.oclc.org/iiif/2/plutei:"
BML_VIEW = "https://tecabml.contentdm.oclc.org/digital/collection/plutei/id/"
MANIFEST = "https://cdm21059.contentdm.oclc.org/iiif/2/plutei:711140/manifest.json"
BML_LICENSE = ("Biblioteca Medicea Laurenziana, Teca digitale (access 'Pubblico'); su concessione del Ministero della Cultura; "
               "reproduced for non-commercial study with credit (Italian Code of Cultural Heritage, art. 108 c. 3-bis)")

# Perseus numbers these ten verses one behind the usual count (1279, 1279a, 1280 ... 1288, 1290).
NUMBER_FIX = {"1279a": "1280", "1280": "1281", "1281": "1282", "1282": "1283", "1283": "1284", "1284": "1285",
              "1285": "1286", "1286": "1287", "1287": "1288", "1288": "1289"}
LAST_VERSE = 1530
# Page edges where the words read on the manuscript are not the words of Storr's line (a reading of the manuscript,
# or the scribe's own division of a lyric line): (folio, "first" or "last").
READINGS = set()
# Greek lines that are not printed: the empty line by which the edition marks a verse lost after 625.
GREEK_DROP = {"625a"}
# Verses that the manuscript does not have (none in this play): number -> marker shown in both columns.
ABSENT = {}

# folio, IIIF id, first verse, last verse (numbers as shown), words read on the first and on the last verse
# line of the page, what else was seen on the page.
PAGES = [
    ("33v", "710670", "1", "44", "ὦ τέκνα κάδμου τοῦ πάλαι νέα τροφή", "ὡς τοῖσιν ἐμπείροισι καὶ τὰς ξυμφορὰς",
     "The play begins under the title ΟΙΔΙΠΟΥΣ ΤΥΡΑΝΝΟΣ, written in small capitals, with scholia above and beside it; the recto of the same leaf (fol. 33r) has the end of the Electra (τέλος ἠλέκτρας) and the hypotheses of this play."),
    ("34r", "710671", "45", "93", "ζώσας ὁρῶ μάλιστα τῶν βουλευμάτων", "ἐς πάντας αὔδα· τῶνδε γὰρ πλέον φέρω",
     "The column has 48 lines for 49 verses: 62 (τὸ μὲν γὰρ ὑμῶν ἄλγος εἰς ἕν᾽ ἔρχεται) is added in a smaller script on the same line after 61."),
    ("34v", "710672", "94", "142", "τὸ πένθος ἢ καὶ τῆς ἐμῆς ψυχῆς πέρι", "ἀλλ᾽ ὡς τάχιστα παῖδες ὑμεῖς μὲν βάθρων",
     "The column has 48 lines for 49 verses: 141 (κείνῳ προσαρκῶν οὖν ἐμαυτὸν ὠφελῶ) is written in the right margin beside 140."),
    ("35r", "710673", "143", "180", "ἵστασθε· τούσδ᾽ ἄραντες ἱκτῆρας κλάδους", "κεῖται ἀνοίκτως· ἐν δ᾽ ἄλοχοι",
     "The entrance song of the chorus begins at 151 (ὦ διὸς ἁδυεπὲς φάτι). The last written line ends with ἐν δ᾽ ἄλοχοι, the first words of 181, which is printed with the next page."),
    ("35v", "710674", "181", "231", "πολιαί τ᾽ ἐπὶ ματέρες", "τὸν αὐτόχειρα μὴ σιωπάτω· τὸ γὰρ",
     "Oedipus' proclamation begins at 216."),
    ("36r", "710675", "232", "279", "κέρδος τελῶ ᾽γὼ χἠ χάρις προσκείσεται", "φοίβου τόδ᾽ εἰπεῖν ὅστις εἴργασταί ποτε", ""),
    ("36v", "710676", "280", "327", "δίκαι᾽ ἔλεξας· ἀλλ᾽ ἀναγκάσαι θεοὺς", "πάντες σε προσκυνοῦμεν οἵδ᾽ ἱκτήριοι",
     "Teiresias is addressed from 300."),
    ("37r", "710677", "328", "375", "πάντες γὰρ οὐ φρονεῖτ᾽· ἐγὼ δ᾽ οὐ μή ποτε", "μήτ᾽ ἄλλον ὅστις φῶς ὁρᾷ βλάψαι ποτ᾽ ἄν", ""),
    ("37v", "710678", "376", "423", "οὐ γάρ με μοῖρα πρός γε σοῦ πεσεῖν· ἐπεὶ", "ἄνορμον εἰσέπλευσας εὐπλοίας τυχών",
     "In 376 the manuscript has με μοῖρα πρός γε σοῦ where Storr prints σε μοῖρα πρός γ᾽ ἐμοῦ."),
    ("38r", "710679", "424", "470", "ἄλλων δὲ πλῆθος οὐκ ἐπαισθάνῃ κακῶν", "ὁ διὸς γενέτας· δειναὶ",
     "The first stasimon begins at 463 (τίς ὅντιν᾽ ἁ θεσπιέπεια). The last written line ends with δειναὶ, the first word of 471, which is printed with the next page."),
    ("38v", "710680", "471", "521", "δ᾽ ἅμ᾽ ἕπονται κῆρες ἀναπλάκητοι", "ἀλλ᾽ ἐς μέγιστον· εἰ κακὸς μὲν ἐν πόλει",
     "Creon enters at 513 (ἄνδρες πολῖται)."),
    ("39r", "710681", "522", "569", "κακὸς δὲ πρὸς σοῦ καὶ φίλων κεκλήσομαι", "οὐκ οἶδ᾽· ἐφ᾽ οἷς γὰρ μὴ φρονῶ σιγᾶν φιλῶ", ""),
    ("39v", "710682", "570", "618", "τὸ σὸν δέ γ᾽ οἶσθα καὶ λέγοις ἂν εὖ φρονῶν", "ὅταν ταχύς τις οὑπιβουλεύων λάθρᾳ",
     "The column has 48 lines for 49 verses: 579 (ἄρχεις δ᾽ ἐκείνῃ ταὐτὰ γῆς ἴσον νέμων), with the speaker's mark κρέ, is added in the right margin beside 578."),
    ("40r", "710683", "619", "660", "χωρεῖ· ταχὺν δεῖ κἀμὲ βουλεύειν πάλιν", "ἅλιον· ἐπεὶ ἄθεος ἄφιλος",
     "In the manuscript 624 (which begins ὅταν) carries the speaker's mark of Creon and 625 that of Oedipus; Storr gives 624 to Oedipus and 625 to Creon and marks a verse as lost after 625. The manuscript has no gap there, so nothing is printed for it, and Jebb's bracketed English supplement for that verse is left out. Verse 626 with its second half is written as one line. Iocasta enters at 634. The last written line, ἅλιον· ἐπεὶ ἄθεος ἄφιλος, is the first part of 661, which is printed with the next page."),
    ("40v", "710684", "661", "708", "ὅ τι πύματον ὀλοίμαν", "ἐμοῦ ᾽πάκουσον· καὶ μάθ᾽ οὕνεκ᾽ ἐστί σοι", ""),
    ("41r", "710685", "709", "756", "βρότειον οὐδὲν μαντικῆς ἔχον τέχνης", "οἰκεύς τις ὅσπερ ἵκετ᾽ ἐκσωθεὶς μόνος", ""),
    ("41v", "710686", "757", "805", "ἦ κἀν δόμοισι τυγχάνει τανῦν παρών", "αὐτός θ᾽ ὁ πρέσβυς πρὸς βίαν ἠλαυνέτην",
     "The column has 48 lines for 49 verses: 799 is followed directly by 801, and 800 (καί σοι γύναι τἀληθὲς ἐξερῶ· τριπλῆς) is added in the right margin beside 799 in a later, abbreviated hand."),
    ("42r", "710687", "806", "853", "κἀγὼ τὸν ἐκτρέποντα τὸν τροχηλάτην", "φανεῖ δικαίως ὀρθὸν ὅν γε λοξίας", ""),
    ("42v", "710688", "854", "900", "διεῖπε χρῆναι παιδὸς ἐξ ἐμοῦ θανεῖν", "οὐδὲ τὰν ὀλυμπίαν· εἰ μὴ τάδε",
     "The second stasimon begins at 863 (εἴ μοι ξυνείη φέροντι). In 896 the manuscript has τί δεῖ με χορεύειν followed by the words πονεῖν ἢ τοῖς θεοῖς, which Storr's text leaves out. The last written line ends with εἰ μὴ τάδε, the first words of 901, which is printed with the next page."),
    ("43r", "710689", "901", "949", "χειρόδεικτα πᾶσιν ἁρμόσει βροτοῖς", "πρὸς τῆς τύχης ὄλωλεν οὐδὲ τοῦδ᾽ ὕπο",
     "Iocasta's prayer begins at 911; the messenger from Corinth arrives at 924. At 943-944 the manuscript's wording differs from Storr's text (it reads πόλυβος; εἰ δὲ μὴ / λέγω γ᾽ ἐγὼ τἀληθές, ἀξιῶ θανεῖν)."),
    ("43v", "710690", "950", "997", "ὦ φίλτατον γυναικὸς ἰοκάστης κάρα", "ὧν οὕνεχ᾽ ἡ κόρινθος ἐξ ἐμοῦ πάλαι", ""),
    ("44r", "710691", "998", "1045", "μακρὰν ἀπῳκεῖτ᾽· εὐτυχῶς μὲν ἀλλ᾽ ὅμως", "ἦ κἄστ᾽ ἔτι ζῶν οὗτος ὥστ᾽ ἰδεῖν ἐμέ", ""),
    ("44v", "710692", "1046", "1094", "ὑμεῖς γ᾽ ἄριστ᾽ εἰδεῖτ᾽ ἂν οὑπιχώριοι", "μητέρ᾽ αὔξειν· καὶ χορεύεσθαι",
     "The third stasimon begins at 1086 (εἴπερ ἐγὼ μάντις εἰμί). The last written line ends with καὶ χορεύεσθαι, the first words of 1095, which is printed with the next page."),
    ("45r", "710693", "1095", "1144", "πρὸς ἡμῶν· ὡς ἐπὶ ἦρα", "τί δ᾽ ἔστι· πρὸς τί τοῦτο τοὔπος ἱστορεῖς",
     "The herdsman is brought in at 1110."),
    ("45v", "710694", "1145", "1191", "ὅδ᾽ ἐστὶν ὦ τᾶν κεῖνος ὃς τότ᾽ ἦν νέος", "ἢ τοσοῦτον ὅσον δοκεῖν",
     "The fourth stasimon begins at 1186 (ἰὼ γενεαὶ βροτῶν)."),
    ("46r", "710695", "1192", "1239", "καὶ δόξαντ᾽ ἀποκλῖναι", "ὅμως δ᾽ ὅσον γε κἀν ἐμοὶ μνήμης ἔνι",
     "The second messenger begins at 1223 (ὦ γῆς μέγιστα τῆσδ᾽ ἀεὶ τιμώμενοι)."),
    ("46v", "710696", "1240", "1287", "πεύσῃ τὰ κείνης ἀθλίας παθήματα", "βοᾷ διοίγειν κλῇθρα καὶ δηλοῦν τινα", ""),
    ("47r", "710697", "1288", "1338", "τοῖς πᾶσι καδμείοισι τὸν πατροκτόνον", "τί δῆτ᾽ ἐμοὶ βλεπτὸν ἢ στερκτὸν ἢ προσήγορον",
     "Oedipus comes out, blinded, at 1297; the lyric dialogue begins at 1313."),
    ("47v", "710698", "1339", "1394", "ἔτ᾽ ἔστ᾽ ἀκούειν ἡδονᾷ φίλοι", "ὦ πόλυβε καὶ κόρινθε καὶ τὰ πάτρια", ""),
    ("48r", "710699", "1395", "1442", "λόγῳ παλαιὰ δώμαθ᾽· οἷον ἆρά με", "οὕτως ἐλέχθη ταῦθ᾽· ὅμως δ᾽ ἵν᾽ ἕσταμεν",
     "Creon enters at 1422."),
    ("48v", "710700", "1443", "1490", "χρείας ἄμεινον ἐκμαθεῖν τί δραστέον", "ποίας δ᾽ ἑορτὰς ἔνθεν οὐ κεκλαυμέναι", ""),
    ("49r", "710701", "1491", "1530", "πρὸς οἶκον ἵξεσθ᾽ ἀντὶ τῆς θεωρίας", "τέρμα τοῦ βίου περάσῃ μηδὲν ἀλγεινὸν παθών",
     "The play ends on this page; below the last verse stand an ornamental rule and the subscription σοφοκλέους οἰδίπους τύραννος. The half-lines 1516-1522 are written one below the other."),
]

# page -> (previous page, the words of this page's first verse that stand at the foot of the previous page)
STRADDLE = {
    "35v": ("35r", "ἐν δ᾽ ἄλοχοι"),
    "38v": ("38r", "δειναὶ"),
    "40v": ("40r", "ἅλιον· ἐπεὶ ἄθεος ἄφιλος"),
    "43r": ("42v", "εἰ μὴ τάδε"),
    "45r": ("44v", "καὶ χορεύεσθαι"),
}

# Where a page begins inside a speech: the words with which Jebb's English for that page begins.
CUTS = {
    "34r": "of their counsels, too, most often have effect.",
    "34v": "than for mine own life.",
    "35r": "and lift these suppliant boughs;",
    "35v": "and meanwhile young wives,",
    "36r": "I will pay his guerdon,",
    "38r": "And a throng of other ills",
    "38v": "and with him come the dread,",
    "39r": "a traitor too by thee and by my friends.",
    "40r": "I, too, must be quick with my counterplot.",
    "40v": "no, by the Sun!",
    "41r": "nought of mortal birth",
    "42r": "Then, in anger, I struck",
    "42v": "plainly said that he must die",
    "43r": "if these oracles fit not the issue,",
    "44r": "with happy event, indeed,",
    "45r": "and that thou art celebrated in our dance and song,",
    "46r": "and, after the semblance, a falling away?",
    "46v": "ye shall learn that unhappy woman's fate.",
    "47r": "to all the Cadmeans his father's slayer,",
    "47v": "can touch mine ear with joy?",
    "48r": "and thou that wast called",
    "48v": "'tis better to learn clearly what should be done.",
    "49r": "instead of sharing in the holiday?",
}

# Slips of the Wikisource transcription, corrected after reading the page images of the 1917 printing
# (archive.org tragediesofsoph00soph): (Wikisource page, as transcribed, as printed).
JEBB_FIX = [
    (39, "by him who stands m the front", "by him who stands in the front"),       # printed p. 27
    (41, "science of the seer, I will give", "science of the seer. I will give"),   # printed p. 29
]
# The marginal number on printed p. 43 (Wikisource Page: 55) is transcribed as 1020; the print has 1120.
SIDENOTE_FIX = {55: ("1020", "1120", 1)}        # Wikisource page: (as transcribed, as printed, which occurrence on that page)
# Jebb's own supplement for the verse he assumes lost after 625 (printed in smaller type, in brackets): left out.
JEBB_DROP = "No; for thou persuadest me not that thou art worthy of belief.]"

SPEAKERS = {  # Jebb's abbreviations and headings -> name shown
    "Oe": "Oedipus", "Cr": "Creon", "Ch": "Chorus", "Io": "Iocasta", "Me": "Messenger", "Te": "Teiresias", "He": "Herdsman",
    "2 Me": "Second Messenger", "Pr": "Priest of Zeus",
    "Oedipus": "Oedipus", "Creon": "Creon", "Teiresias": "Teiresias", "Chorus": "Chorus", "Priest of Zeus": "Priest of Zeus",
    "Iocasta": "Iocasta", "Messenger": "Messenger", "Herdsman": "Herdsman", "Second Messenger": "Second Messenger",
}
GREEK_SPEAKERS = {"Οἰδίπους": "Oedipus", "Ἱερεύς": "Priest of Zeus", "Κρέων": "Creon", "Χορός": "Chorus", "Τειρεσίας": "Teiresias",
                  "Ἰοκάστη": "Iocasta", "Ἄγγελος": "Messenger", "Θεράπων": "Herdsman", "Ἐξάγγελος": "Second Messenger"}
# Speeches that the Greek edition and Jebb give to different speakers: first verse -> note (none in this play).
SPEAKER_DIFF = {}

# suffix, title, first folio, last folio, description, summary paragraph, themes
ENTRIES = [
    ("1-470-the-plague-and-the-seer",
     "Sophocles, Oedipus Tyrannus 1-470: the plague at Thebes, the oracle, and Teiresias",
     "33v", "38r",
     "The opening of Oedipus the King: Thebes is dying of plague, Creon brings Apollo's command to find the killer of Laius, "
     "Oedipus curses the unknown murderer, and the blind seer Teiresias names Oedipus himself. Page by page on the "
     "10th-century Laurentian manuscript, Laur. Plut. 32.9, fol. 33v-38r.",
     "The priest of Zeus and the children of Thebes sit as suppliants before the palace; the city is wasting under a plague, "
     "and they ask Oedipus, who once freed them from the Sphinx, to save them again (1-57). Oedipus has already sent Creon to "
     "Delphi; Creon returns with the god's answer, that the murderer of the former king Laius lives in the land and must be driven "
     "out (58-150). The chorus of Theban elders prays to Athena, Artemis, Apollo and Zeus (151-215). Oedipus proclaims a curse on "
     "the murderer and on any who shelter him (216-275) and sends for the seer Teiresias, who will not speak; pressed and "
     "accused, he tells Oedipus that he is the man he seeks, and foretells his blindness and exile (300-462). The chorus begins "
     "its song on the unknown fugitive (463-470).",
     ["plague", "delphi", "oracle", "laius", "curse", "teiresias", "sphinx", "prophecy"]),
    ("471-900-creon-and-iocasta",
     "Sophocles, Oedipus Tyrannus 471-900: Creon accused, Iocasta, and the place where three roads meet",
     "38v", "42v",
     "Oedipus accuses Creon of plotting with the seer; Iocasta, to calm him, tells how Laius was killed where three roads meet, "
     "and Oedipus begins to fear the truth and tells his own story. Page by page on the 10th-century Laurentian manuscript, "
     "Laur. Plut. 32.9, fol. 38v-42v.",
     "The chorus will not believe the seer without proof (471-512). Creon comes to answer the charge that he suborned Teiresias; "
     "Oedipus condemns him, and Creon argues that he has no wish to be king (513-630). Iocasta and the chorus persuade Oedipus to "
     "let Creon go (631-696). To show that prophecy is worthless, Iocasta tells of the oracle that Laius would die by his son's "
     "hand: yet the child was exposed, and Laius was killed by robbers at a place where three roads meet (697-725). The detail "
     "shakes Oedipus; he tells how he left Corinth after being told he was no son of Polybus, heard at Delphi that he would kill "
     "his father and marry his mother, and killed an old man in a carriage at just such a place (726-833). All now hangs on the "
     "one survivor, the herdsman, who is sent for (834-862). The chorus sings of the laws that walk on high and of pride that "
     "breeds the tyrant (863-900).",
     ["creon", "iocasta", "jocasta", "laius", "three-roads", "corinth", "polybus", "delphi", "prophecy", "hubris"]),
    ("901-1191-the-messenger-and-the-herdsman",
     "Sophocles, Oedipus Tyrannus 901-1191: the messenger from Corinth and the herdsman; the truth comes out",
     "43r", "45v",
     "A messenger from Corinth announces the death of Polybus and reveals that Oedipus was a foundling; the old herdsman of "
     "Laius is forced to say whose child he gave away, and Oedipus sees who he is. Page by page on the 10th-century Laurentian "
     "manuscript, Laur. Plut. 32.9, fol. 43r-45v.",
     "The chorus ends its song: the old oracles about Laius are fading and reverence is passing away (901-910). Iocasta brings "
     "offerings to Apollo; a messenger from Corinth reports that Polybus is dead and that the Corinthians wish to make Oedipus "
     "king (911-963). Oedipus rejoices that the oracle has failed but still fears his mother; the messenger, to free him from "
     "that fear, tells him he was not the son of Polybus and Merope: the messenger himself received him as a baby with pierced "
     "ankles from a herdsman of Laius on Mount Cithaeron (964-1053). Iocasta understands, begs Oedipus to ask no more and rushes "
     "into the palace (1054-1085). The chorus imagines a divine birth for him (1086-1109). The herdsman is brought and, under "
     "threat, admits that the child was the son of Laius, given to him by Iocasta to be destroyed (1110-1181). Oedipus cries out "
     "that all has come true and goes in (1182-1185); the chorus begins its lament for the generations of men (1186-1191).",
     ["messenger", "herdsman", "corinth", "polybus", "merope", "cithaeron", "iocasta", "jocasta", "recognition", "foundling"]),
    ("1192-1530-the-fall-of-oedipus",
     "Sophocles, Oedipus Tyrannus 1192-1530: the death of Iocasta, the blinding and the farewell of Oedipus",
     "46r", "49r",
     "The end of Oedipus the King: a messenger tells how Iocasta hanged herself and Oedipus put out his eyes; Oedipus comes out "
     "blind, laments with the chorus, takes leave of his daughters and is led in. Page by page on the 10th-century Laurentian "
     "manuscript, Laur. Plut. 32.9, fol. 46r-49r, where the play ends.",
     "The chorus holds up Oedipus as the pattern of human fortune (1192-1222). A second messenger comes from the house: Iocasta "
     "has hanged herself, and Oedipus, finding her, struck his eyes with the brooches from her dress (1223-1296). Oedipus is "
     "led out, blind; in a lyric exchange with the chorus he names Apollo as the author of his sufferings and himself as the hand "
     "that struck (1297-1368), and defends the blinding in a long speech (1369-1415). Creon, now ruler, comes; Oedipus asks to "
     "be cast out of the land, asks burial for Iocasta, and is allowed to embrace his daughters Antigone and Ismene, to whom he "
     "speaks of the life that awaits them (1416-1514). Creon leads him in, and the chorus closes: count no mortal happy until he "
     "has passed the end of life without pain (1515-1530).",
     ["iocasta", "jocasta", "blinding", "antigone", "ismene", "creon", "exile", "fate", "count-no-man-happy"]),
]


# ------------------------------------------------------------------------------------------------ fetching
_last = [0.0]


def fetch(url, tries=6):
    """GET with the project User-Agent; at least 1.2 s between requests; retries on 5xx and timeouts."""
    err = None
    for k in range(tries):
        wait = 1.2 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=240) as r:
                data = r.read()
            _last[0] = time.time()
            if len(data) > 200:
                return data
            err = f"short answer ({len(data)} bytes)"
        except Exception as e:                      # noqa: BLE001 (library site answers 502/503 now and then)
            err = e
            _last[0] = time.time()
        time.sleep(4 * (k + 1))
    raise RuntimeError(f"could not fetch {url}: {err}")


def cached(name, url):
    p = SRC / name
    if not p.exists() or p.stat().st_size < 1000:
        SRC.mkdir(parents=True, exist_ok=True)
        p.write_bytes(fetch(url))
    return p


def get_scan(folio, sid, force):
    """One JPEG per page, long side 2,000 px, quality 82. A full-size download kept in data/sources/<key>/photos/
    (not in git) is used if it is there; otherwise the IIIF server scales the image."""
    from PIL import Image
    path = SCAN_DIR / f"laur32-9-f{folio}.jpg"
    if path.exists() and path.stat().st_size > 20_000 and not force:
        return path
    full = SRC / "photos" / f"{folio}.jpg"
    if full.exists() and full.stat().st_size > 100_000:
        im = Image.open(full).convert("RGB")
    else:
        im = Image.open(io.BytesIO(fetch(f"{BML_SVC}{sid}/full/,2000/0/default.jpg"))).convert("RGB")
    if max(im.size) > 2000:
        s = 2000 / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im.save(path, quality=82)
    return path


def check_manifest():
    """The IIIF ids in PAGES must be the canvases the library's manifest labels with those folio numbers."""
    m = json.loads(cached("laur32-9-manifest.json", MANIFEST).read_text(encoding="utf-8"))
    ids = {}
    for c in m["sequences"][0]["canvases"]:
        lab = c.get("label", "")
        mm = re.search(r"plutei:(\d+)", json.dumps(c))
        if mm:
            ids[lab.replace("Carta:", "").strip()] = mm.group(1)
    for p in PAGES:
        assert ids.get(p[0]) == p[1], (p[0], p[1], ids.get(p[0]))


def wikisource_pages():
    """Wikitext of the Wikisource pages, with revision id, date and proofreading status; cached."""
    p = SRC / WS_CACHE
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    out = {}
    nums = list(range(WS_PAGES[0], WS_PAGES[1] + 1))
    for i in range(0, len(nums), 20):
        q = urllib.parse.urlencode({
            "action": "query", "prop": "revisions|proofread", "rvprop": "ids|timestamp|content", "rvslots": "main",
            "titles": "|".join(WS_TITLE % n for n in nums[i:i + 20]), "format": "json", "formatversion": "2"})
        d = json.loads(fetch(f"{WS_API}?{q}"))
        for pg in d["query"]["pages"]:
            r = pg["revisions"][0]
            n = pg["title"].rsplit("/", 1)[1]
            out[n] = {"title": pg["title"], "quality": (pg.get("proofread") or {}).get("quality_text", ""),
                      "revid": r["revid"], "ts": r["timestamp"], "text": r["slots"]["main"]["content"]}
    assert len(out) == len(nums), (len(out), len(nums))
    SRC.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    return out


# ------------------------------------------------------------------------------------------------ Greek
def esc(t):
    return H.escape(t, quote=False)


def greek_rows():
    """-> rows in document order: dict(n=number shown, who=speaker, text, turn). A turn is a run of lines of one
    speaker; turns are counted before GREEK_DROP so that they stay parallel to Jebb's speeches."""
    root = ET.parse(cached(GREEK_FILE, GREEK_URL)).getroot()
    body = root.find(f".//{TEI}body")

    def walk(e):
        s = e.text or ""
        for c in e:
            tag = c.tag.replace(TEI, "")
            if tag == "note":
                pass                                   # variant readings recorded by Perseus inside the line
            elif tag == "add":
                s += "⟨" + walk(c) + "⟩"               # a word the editor supplies
            elif tag == "del":
                s += "[" + walk(c) + "]"               # a word the editor deletes
            else:
                s += walk(c)
            s += c.tail or ""
        return s

    rows, turn, prev = [], -1, None
    for sp in body.iter(f"{TEI}sp"):
        who = sp.find(f"{TEI}speaker")
        who = "".join(who.itertext()).strip() if who is not None else ""
        for l in sp.iter(f"{TEI}l"):
            if who != prev:
                turn += 1
                prev = who
            raw = l.get("n")
            text = re.sub(r"\s+", " ", walk(l)).strip()
            rows.append({"raw": raw, "n": NUMBER_FIX.get(raw, raw), "who": who, "text": text, "turn": turn})
    seen = [r["n"] for r in rows]
    assert len(seen) == len(set(seen)), "line numbers repeat"
    for r in rows:
        if r["raw"] in GREEK_DROP:
            assert not r["text"], r
        else:
            assert r["text"], r
    return rows


# ------------------------------------------------------------------------------------------------ English
def _tmpl(name, text, fn):
    """Replace {{name|...}} (balanced braces) by fn(list of parameters)."""
    pat = "{{" + name
    i, res = 0, ""
    while True:
        j = text.find(pat, i)
        if j < 0:
            return res + text[i:]
        if len(text) > j + len(pat) and text[j + len(pat)] not in "|}":
            res += text[i:j + len(pat)]
            i = j + len(pat)
            continue
        depth, k = 0, j
        while k < len(text):
            if text.startswith("{{", k):
                depth += 1
                k += 2
            elif text.startswith("}}", k):
                depth -= 1
                k += 2
                if depth == 0:
                    break
            else:
                k += 1
        inner = text[j + 2:k - 2]
        params, d, cur, p = [], 0, "", 0
        while p < len(inner):
            if inner.startswith("{{", p):
                d += 1
                cur += "{{"
                p += 2
            elif inner.startswith("}}", p):
                d -= 1
                cur += "}}"
                p += 2
            elif inner[p] == "|" and d == 0:
                params.append(cur)
                cur = ""
                p += 1
            else:
                cur += inner[p]
                p += 1
        params.append(cur)
        res += text[i:j] + fn(params[1:])
        i = k


def jebb_text(pages):
    """Wikisource pages -> one text. Marginal line numbers become ⟦n⟧, stanza labels ‹st›..‹/st›, small capitals
    ‹sc›..‹/sc›, centred lines ‹c›..‹/c›, right-aligned lines ‹right›..‹/right›; paragraphs stay separated by blank lines."""
    out = ""
    for n in range(WS_PAGES[0], WS_PAGES[1] + 1):
        t = pages[str(n)]["text"]
        if n in SIDENOTE_FIX:
            old, new, which = SIDENOTE_FIX[n]
            marks = [m for m in re.finditer(r"\{\{Right sidenote\|%s\}\}" % old, t)]
            assert len(marks) >= which, (n, old, len(marks))
            m = marks[which - 1]
            t = t[:m.start()] + "{{Right sidenote|%s}}" % new + t[m.end():]
        for pg, old, new in JEBB_FIX:
            if pg == n:
                assert t.count(old) == 1, (pg, old, t.count(old))
                t = t.replace(old, new)
        t = re.sub(r"<noinclude>.*?</noinclude>", "", t, flags=re.S)
        endnop = bool(re.search(r"\{\{nop\}\}\s*$", t))        # {{nop}} at a page end = the paragraph ends with the page
        t = re.sub(r"\{\{nop\}\}", "", t)
        out += t.strip("\n") + ("\n\n" if endnop else " ")
    t = out.replace("&#160;", " ").replace("&nbsp;", " ")
    t = re.sub(r"<br\s*/?>|</br>", " ", t)
    t = re.sub(r"<div style=\"text-align:right[^>]*>\s*(.*?)\s*</div>", lambda m: "{{right|" + m.group(1) + "}}", t, flags=re.S)
    t = _tmpl("hws", t, lambda p: "")                          # first half of a word divided between two pages
    t = _tmpl("hwe", t, lambda p: p[1])                        # second half: the whole word
    t = _tmpl("Right sidenote", t, lambda p: "⟦%s⟧" % p[0].strip())
    t = _tmpl("sic", t, lambda p: "")
    t = _tmpl("smaller", t, lambda p: p[0])
    t = _tmpl("xx-larger", t, lambda p: p[0])
    t = _tmpl("sc", t, lambda p: "‹sc›" + p[0] + "‹/sc›")
    t = _tmpl("fqm", t, lambda p: "‹st›" + p[0].strip() + "‹/st›")
    t = _tmpl("right", t, lambda p: "\n\n‹right›" + p[0].strip() + "‹/right›\n\n")
    t = _tmpl("c", t, lambda p: "\n\n‹c›" + p[0].strip() + "‹/c›\n\n")
    t = _tmpl("dhr", t, lambda p: "\n\n")
    t = _tmpl("rule", t, lambda p: "\n\n")
    t = H.unescape(t)
    left = re.findall(r"\{\{[^|{}]+|<[a-z/][^>]*>|&[#\w]+;", t)
    assert not left, left[:5]
    return t


def jebb_items(text):
    """-> items in order: speeches {'kind','who','paras':[{'st','text'}]} and stage directions {'kind','pos','text'}."""
    items, pending, cur = [], None, None
    for para in re.split(r"\n\s*\n", text):
        p = re.sub(r"\s+", " ", para).strip()
        if not p:
            continue
        m = re.fullmatch(r"‹c›(.*)‹/c›", p)
        if m:
            inner = m.group(1).strip()
            m2 = re.fullmatch(r"‹sc›([^‹]+)‹/sc›\.?", inner)
            if m2:                                             # a speaker's name printed as a centred heading
                pending, cur = m2.group(1).strip(), None
                continue
            if re.fullmatch(r"[A-Z ]+\.", inner):              # the play's title
                continue
            items.append({"kind": "stage", "pos": "c", "text": inner})
            continue
        m = re.fullmatch(r"‹right›(.*)‹/right›", p)
        if m:
            items.append({"kind": "stage", "pos": "right", "text": m.group(1).strip()})
            continue
        st = None
        m = re.match(r"‹st›(.*?)‹/st›\s*", p)
        if m:
            st, p = m.group(1), p[m.end():]
        # one printed paragraph can hold several speeches (a verse divided between speakers)
        labs = [mm for mm in re.finditer(r"‹sc›([^‹]{1,12})‹/sc›\.\s+", p) if mm.group(1).strip() in SPEAKERS]
        segs = []
        if not labs or labs[0].start() > 0:
            segs.append((None, p[:labs[0].start()] if labs else p))
        for k, mm in enumerate(labs):
            segs.append((mm.group(1).strip(), p[mm.end():labs[k + 1].start() if k + 1 < len(labs) else len(p)]))
        for k, (lab, body) in enumerate(segs):
            body = body.strip()
            who = SPEAKERS[lab] if lab is not None else (SPEAKERS.get(pending, pending) if pending is not None else None)
            pending = None
            para_ = {"st": st if k == 0 else None, "text": body}
            if who is not None:
                cur = {"kind": "speech", "who": who, "paras": [para_]}
                items.append(cur)
            else:
                assert cur is not None, body[:80]
                moved = []
                while items[-1]["kind"] == "stage":            # a direction printed inside a speech stays inside it
                    moved.insert(0, {"st": None, "text": items.pop()["text"], "stage": True})
                assert items[-1] is cur, body[:80]
                cur["paras"].extend(moved)
                cur["paras"].append(para_)
    return items


def drop_supplement(items):
    """Remove Jebb's bracketed supplement (JEBB_DROP): the speech itself is kept as an empty place holder so that the
    speeches stay parallel to the Greek turns; the opening bracket, which the parser attached to the speech before, goes."""
    if not JEBB_DROP:
        return
    hits = [i for i, it in enumerate(items) if it["kind"] == "speech" and it["paras"][0]["text"] == JEBB_DROP]
    assert len(hits) == 1, hits
    i = hits[0]
    items[i]["paras"] = []
    prev = items[i - 1]
    assert prev["kind"] == "speech" and prev["paras"][-1]["text"] == "[", prev["paras"][-1]
    prev["paras"].pop()


def num(n):
    return int(re.match(r"\d+", n).group())


def letters(t):
    """Greek words of a line, lower case, without accents, breathings or punctuation; final sigma as sigma."""
    import unicodedata
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c)).replace("ς", "σ")
    return re.findall(r"[α-ω]+", t)


def align(rows, items):
    """Pair Jebb's speeches with the Greek turns, one for one; check the speakers and Jebb's marginal numbers."""
    turns = {}
    for r in rows:
        turns.setdefault(r["turn"], []).append(r)
    speeches = [it for it in items if it["kind"] == "speech"]
    assert len(speeches) == len(turns), (len(speeches), len(turns))
    for t, sp in enumerate(speeches):
        g = turns[t]
        sp["turn"] = t
        want = GREEK_SPEAKERS[g[0]["who"]]
        if want != sp["who"]:
            assert g[0]["n"] in SPEAKER_DIFF, (g[0]["n"], want, sp["who"])
        a, b = num(g[0]["n"]), num(g[-1]["n"])
        for mk in re.findall(r"⟦(\d+)⟧", " ".join(p["text"] for p in sp["paras"])):
            assert a - 2 <= int(mk) <= b + 2, ("marginal number outside its speech", mk, a, b)
    return turns, speeches


FLAT_P = "\u2029"


def flat(sp):
    return FLAT_P.join(("‹dir›" if p.get("stage") else "") + (f"‹st›{p['st']}‹/st›" if p["st"] else "") + p["text"]
                       for p in sp["paras"])


def unflat(s):
    out = []
    for part in s.split(FLAT_P):
        part = part.strip()
        if not part:
            continue
        if part.startswith("‹dir›"):
            out.append({"st": None, "text": part[len("‹dir›"):], "stage": True})
            continue
        st = None
        m = re.match(r"‹st›(.*?)‹/st›", part)
        if m:
            st, part = m.group(1), part[m.end():].strip()
        out.append({"st": st, "text": part})
    return out


def inline(t):
    """Jebb's text -> HTML: italics, no small capitals (the first word of a play is set in them), marginal numbers."""
    t = re.sub(r"‹/?sc›", "", t)
    t = re.sub(r"\s+([;:?!])", r"\1", t)              # the print's space before ; : ? ! is not kept
    t = esc(t)
    t = re.sub(r"''(.+?)''", r"<em>\1</em>", t)
    return t


def stage_html(text):
    t = re.sub(r"‹/?sc›", "", text).replace("''", "")
    return f"<p><em>{esc(t)}</em></p>"


def english_part(who, label_n, paras, used, cont=False):
    """One speech, or the part of it that stands on this page, as HTML. cont: the speaker's name is not repeated."""
    out = []
    for i, p in enumerate(paras):
        if p.get("stage"):
            assert i > 0
            out.append(stage_html(p["text"]))
            continue
        body = inline(p["text"])

        def mark(m):
            n = m.group(1)
            if n in used:
                return ""
            used.add(n)
            return f"<sup>{n}</sup>"
        head = num_ = ""
        if i == 0:
            used.add(label_n)
            head = "" if cont else f"<em>{esc(who)}</em><br>\n"
            num_ = f"<sup>{label_n}</sup>"
        st = f"<em>{esc(p['st'].replace(chr(39) * 2, ''))}</em> " if p["st"] else ""
        body = re.sub(r"\s*⟦\d+⟧\s*$", "", body)          # a marginal number at the very end of a paragraph is left out
        body = re.sub(r"⟦(\d+)⟧", mark, body)
        body = re.sub(r"\s{2,}", " ", body).strip()
        for n_, marker in ABSENT.items():                 # a verse that is not in the manuscript: the marker only
            body = body.replace(f"⟪{n_}⟫", f"<sup>{n_}</sup><em>[{marker}]</em> ")
        out.append(f"<p>{head}{st}{num_}{body}</p>")
    return "\n".join(out)


def words(t, k, tail=False):
    t = re.sub(r"‹dir›[^%s]*" % FLAT_P, " ", t)
    w = re.sub(r"⟦\d+⟧|‹[^›]*›|''|⟪\d+⟫|%s" % FLAT_P, " ", t).split()
    return " ".join(w[-k:] if tail else w[:k])


# ------------------------------------------------------------------------------------------------ build
def build(force):
    check_manifest()
    rows = greek_rows()
    pages_ws = wikisource_pages()
    text = jebb_text(pages_ws)
    items = jebb_items(text)
    drop_supplement(items)
    turns, speeches = align(rows, items)
    files = {p[0]: get_scan(p[0], p[1], force) for p in PAGES}

    # which page holds which Greek row
    # A page holds the rows from its first verse up to the row before the next page's first verse. The last
    # number in PAGES is the usual verse number of the page's last verse: in the songs the edition prints
    # several short verses as one line under the number of the first, so that number need not head a line.
    idx = {r["n"]: i for i, r in enumerate(rows)}
    page_of, span = {}, {}
    for pi, (f, sid, a, b, fw, lw, extra) in enumerate(PAGES):
        ia = idx[a]
        ib = idx[PAGES[pi + 1][2]] - 1 if pi + 1 < len(PAGES) else len(rows) - 1
        assert ia <= ib, (f, a, b)
        assert num(rows[ib]["n"]) <= int(b), (f, b, rows[ib]["n"])
        if pi + 1 < len(PAGES):
            assert int(b) == num(PAGES[pi + 1][2]) - 1, (f, b, PAGES[pi + 1][2])
        else:
            assert int(b) == LAST_VERSE, (f, b)
        span[f] = (ia, ib)
        for i in range(ia, ib + 1):
            page_of[i] = f
        # the words read on the page must be words of that verse in the edition (letters only, accents ignored);
        # a page that opens or closes with a verse whose wording differs in the manuscript is listed in READINGS
        for what, wds, k in (("first", fw, ia), ("last", lw, ib)):
            # in the songs a written line can run over two of the edition's lines, so the neighbours count too
            got = letters(wds)
            have = [w for j in (k - 1, k, k + 1) if 0 <= j < len(rows) for w in letters(rows[j]["text"])]
            here = letters(rows[k]["text"])
            split_next = what == "last" and any(v[0] == f for v in STRADDLE.values())   # the last written line belongs to the next verse
            assert split_next or any(w in here for w in got), (f, what, wds, rows[k]["n"], rows[k]["text"])
            hit = sum(1 for w in got if w in have)
            assert hit * 3 >= len(got) * 2 or (f, what) in READINGS, (f, what, wds, rows[k]["n"], rows[k]["text"])
    assert idx[PAGES[0][2]] == 0
    order = [p[0] for p in PAGES]

    # English: cut every speech at the page breaks inside it
    eng = {f: [] for f in order}                 # page -> list of ("speech", who, label, paras) / ("stage", html)
    cut_note = {f: {} for f in order}
    last_page = None
    pending_stage = []
    joined = False
    for it in items:
        if it["kind"] == "stage":
            # a direction set at the right ("[Exit.") closes the speech before it; an entrance opens the next speech
            if it["pos"] == "right" and last_page is not None and not re.match(r"\[?Enter\b", it["text"].replace("''", "")):
                eng[last_page].append(("stage", stage_html(it["text"])))
            else:
                pending_stage.append(stage_html(it["text"]))
            continue
        g = turns[it["turn"]]
        gi = [idx[r["n"]] for r in g]
        pgs = []
        for i in gi:
            if not pgs or pgs[-1] != page_of[i]:
                pgs.append(page_of[i])
        for h in pending_stage:
            eng[pgs[0]].append(("stage", h))
        pending_stage = []
        if not it["paras"]:                      # Jebb's supplement, dropped; its Greek turn has no printed line
            assert all(r["raw"] in GREEK_DROP for r in g)
            joined = True                        # the speeches before and after it now follow each other directly
            continue
        s = flat(it)
        parts, start = [], 0
        for f in pgs[1:]:
            phrase = CUTS[f]
            assert s.count(phrase) == 1, (f, phrase, s.count(phrase))
            k = s.index(phrase)
            assert k > start, (f, phrase)
            j = k
            while True:                           # a stanza label or paragraph break just before the phrase goes with it
                m = re.search(r"(‹st›[^‹]*‹/st›|%s|\s)$" % FLAT_P, s[start:j])
                if not m:
                    break
                j = start + m.start()
            parts.append(s[start:j])
            start = j
        parts.append(s[start:])
        assert len(parts) == len(pgs)
        for f, part in zip(pgs, parts):
            first = next(r["n"] for r in g if page_of[idx[r["n"]]] == f)
            cont = joined and f == pgs[0] and bool(eng[f]) and eng[f][-1][0] == "speech" and eng[f][-1][1] == it["who"]
            eng[f].append(("speech", it["who"], first, unflat(part), cont))
            joined = False
        for k, f in enumerate(pgs):
            if k > 0:
                cut_note[f]["start"] = (it["who"], words(parts[k], 5))
            if k < len(pgs) - 1:
                cut_note[f]["end"] = (it["who"], words(parts[k], 5, tail=True))
        last_page = pgs[-1]
    assert not pending_stage
    used_cuts = {f for f in order if "start" in cut_note[f]}
    assert used_cuts == set(CUTS), (sorted(set(CUTS) - used_cuts), sorted(used_cuts - set(CUTS)))

    # sections, one per page
    sections = {}
    plain = []
    for pi, (f, sid, a, b, fw, lw, extra) in enumerate(PAGES):
        out, prev_who = [], None
        for i in range(span[f][0], span[f][1] + 1):
            r = rows[i]
            if r["raw"] in GREEK_DROP:
                continue
            body = f"<em>[{ABSENT[r['n']]}]</em>" if r["n"] in ABSENT else esc(r["text"])
            line = f"<sup>{r['n']}</sup>{body}"
            if r["who"] != prev_who:              # (two turns of one speaker meet only where a line of GREEK_DROP stood)
                out.append([f"<em>{esc(r['who'])}</em>"])
                prev_who = r["who"]
            out[-1].append(line)
        greek = "\n".join("<p>" + "<br>\n".join(block) + "</p>" for block in out)
        used = set()
        ehtml = []
        for e in eng[f]:
            if e[0] == "stage":
                ehtml.append(e[1])
            else:
                ehtml.append(english_part(e[1], e[2], e[3], used, e[4]))
        ehtml = "\n".join(ehtml)
        plain.append(f"[fol. {f}: {a}-{b}]\n" + re.sub(r"<[^>]+>", "", ehtml.replace("</p>", "\n").replace("<br>", " ")))
        nxt = PAGES[pi + 1] if pi + 1 < len(PAGES) else None
        scans = [f"{KEY}/{files[f].name}"]
        note = (f"Laur. Plut. 32.9 fol. {f}: {PLAY} {a}-{b}, from ‹{fw}› on the first verse line of the page to ‹{lw}› on the last; "
                "read on enlarged crops of the page image"
                + (", and the last verse checked against the first verse of the next page." if nxt else "."))
        if f in STRADDLE:
            pf, wds = STRADDLE[f]
            scans = [f"{KEY}/{files[pf].name}"] + scans
            note += (f" The scribe divides verse {a} between two pages: its first words, ‹{wds}›, close fol. {pf} and the rest opens "
                     f"fol. {f}; the verse is printed here whole, and both photographs are given (fol. {pf} first).")
        if extra:
            note += " " + extra
        cn = cut_note[f]
        if "start" in cn and "end" in cn:
            note += (f" The page begins and ends inside a speech: Jebb's English is cut at the clause nearest each break, "
                     f"beginning at ‹{cn['start'][1]}› and ending at ‹{cn['end'][1]}›.")
        elif "start" in cn:
            note += (f" The page begins inside a speech of {cn['start'][0]}: Jebb's English is cut at the clause nearest the break "
                     f"and begins at ‹{cn['start'][1]}›.")
        elif "end" in cn:
            note += (f" The page ends inside a speech of {cn['end'][0]}: Jebb's English is cut at the clause nearest the break "
                     f"and ends at ‹{cn['end'][1]}›.")
        for n_, why in SPEAKER_DIFF.items():
            if span[f][0] <= idx[n_] <= span[f][1]:
                note += " " + why
        note += (" The Greek shown is Storr's edited text; the manuscript's spelling, accents, line division in the songs and "
                 f"some readings differ from it. Viewer: {BML_VIEW}{sid}")
        sections[f] = {
            "section": f"{a}-{b}",
            "original_ref": f"Sophocles, {PLAY} {a}-{b}; Laur. Plut. 32.9 fol. {f}"
                            + (f" (with the foot of fol. {STRADDLE[f][0]})" if f in STRADDLE else ""),
            "original_text": greek, "text": ehtml, "scan_pages": scans, "scan_note": note,
        }
    (SRC / JEBB_TXT).write_text("\n\n".join(plain) + "\n", encoding="utf-8")

    quality = {}
    for n in range(WS_PAGES[0], WS_PAGES[1] + 1):
        q = pages_ws[str(n)]["quality"]
        quality[q] = quality.get(q, 0) + 1
    qtxt = ", ".join(f"{v} {k.lower()}" for k, v in sorted(quality.items()))
    newest = max(pages_ws[str(n)]["ts"] for n in range(WS_PAGES[0], WS_PAGES[1] + 1))[:10]

    texts = []
    for order_no, (suffix, title, fa, fb, desc, summary, themes) in enumerate(ENTRIES, 1):
        ia, ib = order.index(fa), order.index(fb)
        pp = PAGES[ia:ib + 1]
        secs = [sections[p[0]] for p in pp]
        la, lb = pp[0][2], pp[-1][3]
        tid = PREFIX + suffix
        assert suffix.startswith(f"{la}-{lb}-"), (suffix, la, lb)
        intro = (
            f"<p><em>Oedipus Tyrannus</em> (Oedipus the King) was written by Sophocles (c. 496-406 BCE) and first staged at Athens, "
            f"probably in the 420s BCE. This entry holds lines {la}-{lb}. {summary}</p>\n\n"
            "<p>The photographs are of Florence, Biblioteca Medicea Laurenziana, Plut. 32.9, written in the 10th century: the oldest "
            "manuscript of the seven plays of Sophocles (siglum L), which also holds the Medicean Aeschylus and Apollonius Rhodius. "
            "The play begins on fol. 33v and ends on fol. 49r. Each section below is one page of the manuscript, a single column of "
            "about 48 verses with ancient commentary (scholia) in the margins, and holds the verses that stand on that page; the first "
            "and last verse of every page were read on the images, and the words read are quoted under each photograph. "
            "The Greek is Storr's edition (Loeb, 1912), not a transcription of the manuscript: spelling, accents and a number of "
            "readings differ, and in the songs the scribe divides the lines differently, so that the verse numbers there do not run "
            "one to a line. The English is Jebb's prose translation (Cambridge, 1904). Jebb keeps the speeches of the Greek one for "
            "one, so every English speech carries the number of its first Greek verse; the other numbers in the English are Jebb's "
            "own marginal numbers, which he prints beside the line of his prose that holds every tenth verse, so they mark the "
            "neighbourhood of that verse and not its exact first word. Where a page ends in the middle of a speech, the English is "
            "cut at the clause nearest the break.</p>"
        )
        entry = {
            "id": tid, "slug": tid, "title": title,
            "language": "Greek (Storr) / English (R. C. Jebb, 1904)",
            "source": (f"Florence, Laur. Plut. 32.9 (Laurentian Sophocles, L) fol. {fa}-{fb} via Teca digitale BML + Storr Greek (Perseus) "
                       "+ Jebb English (Cambridge 1904, printing of 1917; Wikisource transcription)"),
            "description": desc, "introduction": intro,
            "translator_notes": [
                "Greek: Francis Storr, Sophocles I (Loeb Classical Library, 1912), Perseus digital text; speaker names as in Perseus. "
                "Variant readings that Perseus records inside a line are left out. After 625 the edition marks a verse as lost; the "
                "manuscript has nothing there, so nothing is printed (and Jebb's bracketed supplement for it is left out of the English). "
                "Perseus counts the ten verses 1280-1289 as 1279a, 1280 ... 1288; they are shown with the usual numbers. In the lyric "
                "dialogue 649-659 Perseus' numbers run one or two behind the usual count; they are left as they are.",
                "English: Sir Richard C. Jebb, The Tragedies of Sophocles translated into English prose (Cambridge University Press, "
                "1904; printing of 1917), pp. 3-58, from the proofread Wikisource transcription, compared word by word with the "
                "archive.org OCR of the same printing. Three slips of the transcription were corrected from the page images: 'stands m "
                "the front' to 'stands in the front' (p. 27), 'the science of the seer, I will give' to 'the science of the seer. I "
                "will give' (p. 29) and the marginal number 1020 to 1120 (p. 43). Jebb abbreviates the "
                "speakers' names after their first appearance (Oe., Cr., Ch., Io., Te., Me., He., Pr., 2 Me.); they are written out "
                "here. His stanza marks (str., ant.) and stage directions are kept as printed (the directions open with a bracket "
                "that he does not close). His marginal verse numbers are kept inside the text where the transcription sets them; "
                "one that would stand at the very end of a paragraph, or that repeats the number at the head of a speech, is left "
                "out. Where a speech runs over a page break the speaker's name is repeated at the head of the next section in "
                "both columns.",
                "The scribe left four verses out of the column and a corrector added them: 62 on the line of 61, 141 and 579 in the "
                "right margin, 800 in the right margin in a later hand. All four can be read on the photographs.",
            ],
            "translation": secs,
            "verification": {
                "scan_source": f"Biblioteca Medicea Laurenziana, Teca digitale (CONTENTdm), Plut. 32.9, IIIF manifest {MANIFEST} (fol. {fa}-{fb})",
                "scan_license": BML_LICENSE,
                "scan_manuscript": ("Florence, Biblioteca Medicea Laurenziana, Plut. 32.9 (Sophocles siglum L), parchment, library dating "
                                    "901-1000; Sophocles, Aeschylus and Apollonius Rhodius with scholia; Oedipus Tyrannus on fol. 33v-49r"),
                "scan_mapping": ("Own visual check: the first and last verse line of every page from fol. 33v to 49r read on enlarged, "
                                 "contrast-enhanced crops of the full-size IIIF images and identified in Storr's Greek, each page's last "
                                 "verse checked against the next page's first (words recorded in each scan_note); on pages written "
                                 "wholly in trimeters the written lines were counted against the verse count, which showed the verses "
                                 "added beside the column (62, 141, 579, 800)"),
                "scan_mapping_urls": [MANIFEST, "https://tecabml.contentdm.oclc.org/digital/collection/plutei/id/711140"]
                                     + [BML_VIEW + p[1] for p in pp],
                "scan_local_paths": sorted({s for sec in secs for s in sec["scan_pages"]},
                                           key=lambda x: [files[o].name for o in order].index(x.split("/")[1])),
                "original_text_source": ("Francis Storr, Sophocles I: Oedipus the King, Oedipus at Colonus, Antigone (Loeb Classical Library; "
                                         f"London: Heinemann / New York: Macmillan, 1912), Perseus canonical-greekLit tlg0011.tlg004.perseus-grc2 ({GREEK_URL})"),
                "original_text_license": "edition public domain; Perseus digital text CC BY-SA 4.0",
                "translation_source": ("Sir Richard C. Jebb, The Tragedies of Sophocles translated into English prose (Cambridge University "
                                       f"Press, 1904; printing of 1917), pp. 3-58; Wikisource transcription {WS_INDEX} (Page: {WS_PAGES[0]}-{WS_PAGES[1]}; "
                                       f"{qtxt}; latest revision {newest}), scan {JEBB_ITEM}; "
                                       f"plain text data/sources/{KEY}/{JEBB_TXT}"),
                "translation_license": "public domain (published 1904; the translator died in 1905); Wikisource transcription CC BY-SA 4.0",
                "translator": "R. C. Jebb (1904)",
                "verified_date": TODAY,
            },
        }
        PUB_DIR.mkdir(parents=True, exist_ok=True)
        (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
        texts.append({
            "id": tid, "slug": tid, "order": order_no, "title": title, "author_id": "sophocles",
            "language": "Greek", "era": "Classical", "tradition": "greek", "category": "literature",
            "date_approx": "5th century BCE (composition); manuscript 10th century", "century": -5,
            "source": entry["source"], "description": desc,
            "themes": ["sophocles", "oedipus", "oedipus-the-king", "oedipus-tyrannus", "thebes"] + themes + ["tragedy", "greek", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": s, "caption": "Laur. Plut. 32.9 fol. " + s.split("-f")[-1][:-4]} for s in entry["verification"]["scan_local_paths"]]},
        })
        print(f"wrote {tid} ({len(secs)} sections)")

    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX,
            "label": "Sophocles: Oedipus the King",
            "group": "Greece",
            "date_sort": -429,
            "author_name": "Sophocles (c. 496-406 BCE); Laurentian manuscript of the 10th century",
            "source_url": "https://tecabml.contentdm.oclc.org/digital/collection/plutei/id/711140",
            "critical_edition": "Storr, Sophocles I (Loeb 1912), via Perseus",
            "translator_name": "R. C. Jebb (Cambridge, 1904)",
            "original_lang_label": "Greek · Storr",
            "original_lang_code": "grc",
            "edition_label": "",
            "search_terms": ("sophocles oedipus the king oedipus tyrannus oedipus rex thebes iocasta jocasta creon teiresias tiresias laius "
                             "sphinx delphi oracle plague polybus merope corinth cithaeron herdsman three roads blinding antigone ismene "
                             "tragedy laurentianus laurentian jebb"),
            "description": ("Sophocles' Oedipus the King complete (lines 1-1530) in four parts, page by page on the 10th-century "
                            "Laurentian manuscript, the oldest of Sophocles, with Storr's Greek and Jebb's English prose."),
        },
        "texts": texts,
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(texts)} entries, {sum(len(json.loads((PUB_DIR / (t['id'] + '.json')).read_text())['translation']) for t in texts)} sections, "
          f"{len(files)} page images")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="re-make the page images")
    args = ap.parse_args()
    SRC.mkdir(parents=True, exist_ok=True)
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    build(args.force)


if __name__ == "__main__":
    main()
