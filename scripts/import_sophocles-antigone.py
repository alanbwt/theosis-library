#!/usr/bin/env python3
"""
import_sophocles-antigone.py: Sophocles, Antigone, complete (lines 1-1353), page by page on the oldest
manuscript of Sophocles, Florence, Biblioteca Medicea Laurenziana, Plut. 32.9 (10th century;
Sophocles siglum L).

Four entries; 29 sections, one per manuscript page (fol. 50r-64r), each holding exactly the verses
that stand on that page.

Chain of evidence
  1. MANUSCRIPT  Florence, Biblioteca Medicea Laurenziana, Plut. 32.9, parchment, library dating
     901-1000: Sophocles (fol. 1r-118v), Aeschylus, Apollonius Rhodius, with scholia. Teca digitale
     BML (CONTENTdm IIIF), manifest https://cdm21059.contentdm.oclc.org/iiif/2/plutei:711140/manifest.json.
     Fol. 49v has no verse (an oracle, the riddle of the Sphinx, the persons of this play); the play
     begins on fol. 50r under the title σοφοκλέους ἀντιγόνη and ends on fol. 64r, where a rule and
     a prose hypothesis follow the last verse. One column of about 48 verse lines per page, scholia
     in the margins.
  2. MAPPING  The first and the last verse line of every one of the 29 pages were read on enlarged,
     contrast-enhanced crops of the full-size IIIF images and identified in the Greek text; each
     page's last verse was checked against the next page's first. The words read are stored in
     PAGES and quoted in every scan_note. On the pages written wholly in iambic trimeters the
     written lines of the column were also counted against the edition's verse count; that count
     found the two verses the scribe left out and a corrector added (68, 69) and the one verse the
     manuscript does not have at all (1167: see ABSENT). No page was placed by counting or by text
     length. Where the scribe's division of a lyric line puts its first words at the foot of one
     page and the rest at the head of the next, the line is printed with the second page and that
     section shows both photographs (STRADDLE).
  3. GREEK  Francis Storr, Sophocles I (Loeb Classical Library; London: Heinemann / New York:
     Macmillan, 1912), Perseus canonical-greekLit tlg0011.tlg002.perseus-grc2 (CC BY-SA 4.0;
     edition public domain). Variant notes inside lines are left out. Two words that the edition
     adds by conjecture (ἄρχων in 156, ἄξενος in 967) are not on the pages (both places were read
     on the images) and are left out (ADD_DROP). Verse 1167, which the manuscript does not have, is
     shown as a bracketed marker in both columns.
  4. ENGLISH  Sir Richard C. Jebb, The Tragedies of Sophocles translated into English prose
     (Cambridge University Press, 1904; printing of 1917), pp. 127-172, public domain (published
     1904; Jebb died 1905). Text: the proofread Wikisource transcription of that printing
     ("Tragedies of Sophocles (Jebb 1917)", Page: 139-184), fetched through the MediaWiki API with
     revision ids and cached in data/sources/sophocles-antigone/jebb1917-wikisource-pages.json. The
     Perseus English file (perseus-eng2) is labelled "Modernized by Perseus" and was not used. The
     transcription was compared word by word with the archive.org OCR of the same printing (item
     tragediesofsoph00soph); the differences were OCR errors, and nothing had to be corrected.
     Jebb's prose keeps the speeches of the Greek one for one (274 speeches; checked by the script
     against the speakers and against his marginal line numbers; the six places where his speaker
     differs from the edition's are listed in SPEAKER_DIFF), so every English speech is numbered
     with the first verse of its Greek speech. Where a page ends inside a speech the English is cut
     at the clause nearest the break (CUTS) and the section says so. Jebb's words for verse 1167
     are replaced by the same marker as in the Greek (ABSENT_ENGLISH).

Usage:
    python3 scripts/import_sophocles-antigone.py           # build
    python3 scripts/import_sophocles-antigone.py --force   # re-make the page images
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

KEY = "sophocles-antigone"
PLAY = "Antigone"
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
PREFIX = f"verified-{KEY}-"
TODAY = date.today().isoformat()
TEI = "{http://www.tei-c.org/ns/1.0}"
UA = "TheosisLibrary/1.0 (non-commercial research; +https://theosislibrary.com)"

GREEK_FILE = "tlg0011.tlg002.perseus-grc2.xml"
GREEK_URL = "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0011/tlg002/" + GREEK_FILE
WS_API = "https://en.wikisource.org/w/api.php"
WS_TITLE = "Page:Tragedies of Sophocles (Jebb 1917).djvu/%d"
WS_INDEX = "https://en.wikisource.org/wiki/Index:Tragedies_of_Sophocles_(Jebb_1917).djvu"
WS_PAGES = (139, 184)                    # Wikisource Page: numbers = printed pp. 127-172
WS_CACHE = "jebb1917-wikisource-pages.json"
JEBB_ITEM = "https://archive.org/details/tragediesofsoph00soph"
JEBB_TXT = "jebb1917_antigone.txt"

BML_SVC = "https://cdm21059.contentdm.oclc.org/iiif/2/plutei:"
BML_VIEW = "https://tecabml.contentdm.oclc.org/digital/collection/plutei/id/"
MANIFEST = "https://cdm21059.contentdm.oclc.org/iiif/2/plutei:711140/manifest.json"
BML_LICENSE = ("Biblioteca Medicea Laurenziana, Teca digitale (access 'Pubblico'); su concessione del Ministero della Cultura; "
               "reproduced for non-commercial study with credit (Italian Code of Cultural Heritage, art. 108 c. 3-bis)")

NUMBER_FIX = {}                          # Perseus line number -> number shown (nothing to correct in this play)
LAST_VERSE = 1353
# Page edges where the words read on the manuscript are not the words of Storr's line (a reading of the manuscript,
# or the scribe's own division of a lyric line): (folio, "first" or "last").
READINGS = {("56r", "last")}             # οὔτ᾽ ἀκάματοι θεῶν; Storr prints οὔτε θεῶν ἄκματοι
# Greek lines that are not printed (none in this play).
GREEK_DROP = set()
# Words that the edition adds by conjecture (TEI <add>) and the manuscript does not have: line -> word, left out.
# Both places were read on the page images (fol. 51v and 60r; see PAGES).
ADD_DROP = {"156": "ἄρχων", "967": "ἄξενος"}
# Verses that the manuscript does not have: number -> marker shown in both columns.
ABSENT = {"1167": "not in this manuscript"}
# Jebb's words for such a verse, replaced by the marker: number -> (his words, the number of the verse that follows).
ABSENT_ENGLISH = {"1167": ("as living,—I hold him but a breathing corpse.", "1168")}

# folio, IIIF id, first verse, last verse (usual numbers), words read on the first and on the last verse
# line of the page, what else was seen on the page.
PAGES = [
    ("50r", "710703", "1", "43", "ὦ κοινὸν αὐτάδελφον ἰσμήνης κάρα", "εἰ τὸν νεκρὸν ξὺν τῇδε κουφιεῖς χερί",
     "The play begins under the title σοφοκλέους ἀντιγόνη. The verso before it (fol. 49v) has no verse of either play: it holds the oracle given to Laius (χρησμὸς ὁ δοθεὶς λαΐῳ τῷ θηβαίῳ), the riddle of the Sphinx (τὸ αἴνιγμα τῆς σφιγγός) and the list of persons of this play."),
    ("50v", "710704", "44", "90", "ἦ γὰρ νοεῖς θάπτειν σφ᾽ ἀπόρρητον πόλει", "εἰ καὶ δυνήσῃ γ᾽· ἀλλ᾽ ἀμηχάνων ἐρᾷς",
     "The scribe left two verses out of the column and a corrector added them: 68 (περισσὰ πράσσειν οὐκ ἔχει νοῦν οὐδένα) in a small script on the line of 67, and 69 (οὔτ᾽ ἂν κελεύσαιμ᾽ οὔτ᾽ ἂν εἰ θέλοις ἔτι) in a small script between the lines."),
    ("51r", "710705", "91", "131", "οὐκοῦν ὅταν δὴ μὴ σθένω πεπαύσομαι", "παλτῷ ῥιπτεῖ πυρὶ βαλβίδων",
     "The entrance song of the chorus begins at 100 (ἀκτὶς ἀελίου)."),
    ("51v", "710706", "132", "174", "ἐπ᾽ ἄκρων ἤδη", "γένους κατ᾽ ἀγχιστεῖα τῶν ὀλωλότων",
     "Creon's first speech begins at 162. In 156 the page reads κρέων ὁ μενοικέως νεοχμὸς; the word ἄρχων, which Storr adds after Μενοικέως to fill the metre, is left out of the Greek here (Jebb's 'our new ruler' has a word for it)."),
    ("52r", "710707", "175", "219", "ἀμήχανον δὲ παντὸς ἀνδρὸς ἐκμαθεῖν", "τὸ μὴ ᾽πιχωρεῖν τοῖς ἀπιστοῦσιν τάδε", ""),
    ("52v", "710708", "220", "267", "οὐκ ἔστιν οὕτω μῶρος ὃς θανεῖν ἐρᾷ", "τὸ πρᾶγμα βουλεύσαντι μήτ᾽ εἰργασμένῳ",
     "The guard enters at 223. In 267 the manuscript has μήτ᾽ where Storr prints μηδ᾽."),
    ("53r", "710709", "268", "315", "τέλος δ᾽ ὅτ᾽ οὐδὲν ἦν ἐρευνῶσιν πλέον", "εἰπεῖν τι δώσεις ἢ στραφεὶς οὕτως ἴω", ""),
    ("53v", "710710", "316", "364", "οὐκ οἶσθα καὶ νῦν ὡς ἀνιαρῶς λέγεις", "νόσων δ᾽ ἀμηχάνων φυγὰς ξυμπέφρασται",
     "The first stasimon begins at 332 (πολλὰ τὰ δεινά; numbered 333 in Storr's text). The last verse is written on two lines, the second holding only ξυμπέφρασται."),
    ("54r", "710711", "365", "413", "σοφόν τι τὸ μηχανόεν τέχνας ὑπὲρ ἐλπίδ᾽ ἔχων", "ἐγερτὶ κινῶν ἄνδρ᾽ ἀνὴρ ἐπιρρόθοις",
     "The first verse is written on two lines (σοφόν τι τὸ μηχανόεν τέ- / χνας ὑπὲρ ἐλπίδ᾽ ἔχων). The guard brings Antigone in at 376."),
    ("54v", "710712", "414", "461", "κακοῖσιν εἴ τις τοῦδ᾽ ἀφειδήσοι πόνου", "κεἰ μὴ σὺ προὐκήρυξας· εἰ δὲ τοῦ χρόνου",
     "In 414 the manuscript has ἀφειδήσοι where Storr prints the conjecture ἀκηδήσοι, which Jebb's 'careless' translates. Antigone's answer to Creon begins at 450."),
    ("55r", "710713", "462", "509", "πρόσθεν θανοῦμαι κέρδος αὔτ᾽ ἐγὼ λέγω", "ὁρῶσι χοὖτοι· σοὶ δ᾽ ὑπίλλουσι στόμα", ""),
    ("55v", "710714", "510", "557", "σὺ δ᾽ οὐκ ἐπαιδῇ τῶνδε χωρὶς εἰ φρονεῖς", "καλῶς σὺ μέν τοι· τοῖς δ᾽ ἐγὼ ᾽δόκουν φρονεῖν",
     "Ismene is brought in at 526."),
    ("56r", "710715", "558", "606", "καὶ μὴν ἴση νῷν ἐστιν ἡ ᾽ξαμαρτία", "οὔτ᾽ ἀκάματοι θεῶν",
     "The second stasimon begins at 582 (εὐδαίμονες οἷσι κακῶν; numbered 583 in Storr's text). In 606 the manuscript has ὁ παντογήρως where Storr prints the conjecture πάντ᾽ ἀγρεύων, which Jebb's 'the all-ensnaring' translates. The last written line, οὔτ᾽ ἀκάματοι θεῶν, is the first part of 607 (Storr: οὔτε θεῶν ἄκματοι), which is printed with the next page."),
    ("56v", "710716", "607", "653", "μῆνες· ἀγήρῳ δὲ χρόνῳ δυνάστας", "ἀλλὰ πτύσας ὡσεί τε δυσμενῆ μέθες",
     "Haemon enters at 631."),
    ("57r", "710717", "654", "701", "τὴν παῖδ᾽ ἐν ἅιδου τήνδε νυμφεύειν τινί", "ἐμοὶ δὲ σοῦ πράσσοντος εὐτυχῶς πάτερ",
     "Haemon's speech begins at 683."),
    ("57v", "710718", "702", "749", "οὐκ ἔστιν οὐδὲν κτῆμα τιμιώτερον", "καὶ σοῦ γε κἀμοῦ καὶ θεῶν τῶν νερτέρων", ""),
    ("58r", "710719", "750", "800", "ταύτην ποτ᾽ οὐκ ἔσθ᾽ ὡς ἔτι ζῶσαν γαμεῖς", "θεσμῶν· ἄμαχος γὰρ ἐμπαίζει θεὸς ἀφροδίτα",
     "The third stasimon begins at 781 (ἔρως ἀνίκατε μάχαν). The last verse is written on two lines (θεσμῶν· ἄμαχος γὰρ ἐμ- / παίζει θεὸς ἀφροδίτα)."),
    ("58v", "710720", "801", "849", "νῦν δ᾽ ἤδη ᾽γὼ καὐτὸς θεσμῶν", "πρὸς ἕργμα τυμβόχωστον ἔρχομαι τάφου ποταινίου",
     "Antigone's lament with the chorus begins at 806. The last verse is written on two lines (πρὸς ἕργμα τυμβόχωστον ἔρ- / χομαι τάφου ποταινίου)."),
    ("59r", "710721", "850", "895", "ἰὼ δύστανος", "ὧν λοισθία ᾽γὼ καὶ κάκιστα δὴ μακρῷ",
     "Creon speaks from 883; Antigone's last speech begins at 891."),
    ("59v", "710722", "896", "943", "κάτειμι πρίν μοι μοῖραν ἐξήκειν βίου", "τὴν εὐσεβίαν σεβίσασα",
     "At 935 the manuscript sets the speaker's mark of Creon (κρέ) before θαρσεῖν οὐδὲν παραμυθοῦμαι. Storr gives 935-936 to the chorus and Jebb gives them to Creon; each column keeps its own speaker."),
    ("60r", "710723", "944", "987", "ἔτλα καὶ δανάας οὐράνιον φῶς", "μοῖραι μακραίωνες ἔσχον ὦ παῖ",
     "The whole page is the fourth stasimon. In 967 the page reads ἠδ᾽ ὁ θρηίκων σαλμυδησσός; the word ἄξενος, which Storr adds to fill the metre, is left out of the Greek here."),
    ("60v", "710724", "988", "1034", "θήβης ἄνακτες ἥκομεν κοινὴν ὁδὸν", "τοξεύετ᾽ ἀνδρὸς τοῦδε κοὐδὲ μαντικῆς",
     "Teiresias enters at 988."),
    ("61r", "710725", "1035", "1082", "ἄπρακτος ὑμῖν εἰμι· τῶν δ᾽ ὑπαὶ γένους", "ἢ θῆρες ἤ τις πτηνὸς οἰωνὸς φέρων", ""),
    ("61v", "710726", "1083", "1130", "ἀνόσιον ὀσμὴν ἑστιοῦχον ἐς πόλιν", "κασταλίας τε νᾶμα· καί",
     "The song to Dionysus begins at 1115 (πολυώνυμε). The last written line ends with καί, the first word of 1131, which is printed with the next page."),
    ("62r", "710727", "1131", "1179", "σε νυσαίων ὀρέων", "ὡς ὧδ᾽ ἐχόντων τἄλλα βουλεύειν πάρα",
     "The messenger begins at 1155. Verse 1167 (ζῆν τοῦτον, ἀλλ᾽ ἔμψυχον ἡγοῦμαι νεκρόν in the editions, which take it from a quotation by Athenaeus) is not written on the page: 1166, ὅταν προδῶσιν ἄνδρες οὐ τίθημ᾽ ἐγώ, is followed directly by 1168, πλούτει τε γὰρ κατ᾽ οἶκον εἰ βούλει μέγα. A scholion in the right margin explains the words οὐ τίθημ᾽ ἐγώ. The verse is shown as a bracketed marker in both columns, and Jebb's English for it ('as living,—I hold him but a breathing corpse.') is left out."),
    ("62v", "710728", "1180", "1227", "καὶ μὴν ὁρῶ τάλαιναν εὐρυδίκην ὁμοῦ", "χωρεῖ πρὸς αὐτὸν κἀνακωκύσας καλεῖ",
     "Eurydice speaks from 1183; the messenger's account begins at 1192."),
    ("63r", "710729", "1228", "1273", "ὦ τλῆμον οἷον ἔργον εἴργασαι· τίνα", "θεὸς τότ᾽ ἄρα τότε μέγα βάρος μ᾽ ἔχων",
     "Creon's lament begins at 1261."),
    ("63v", "710730", "1274", "1324", "ἔπαισεν ἐν δ᾽ ἔσεισεν ἀγρίαις ὁδοῖς", "ἄγετέ μ᾽ ὅτι τάχος ἄγετέ μ᾽ ἐκποδών", ""),
    ("64r", "710731", "1325", "1353", "τὸν οὐκ ὄντα μᾶλλον ἢ μηδένα", "γήρᾳ τὸ φρονεῖν ἐδίδαξαν",
     "The play ends on this page with 1353; below the last verse stand an ornamental rule, the heading ὑπόθεσις ἀντιγόνης and a prose hypothesis that fills the rest of the page."),
]

# page -> (previous page, the words of this page's first verse that stand at the foot of the previous page)
STRADDLE = {
    "56v": ("56r", "οὔτ᾽ ἀκάματοι θεῶν"),
    "62r": ("61v", "καί"),
}

# Where a page begins inside a speech: the words with which Jebb's English for that page begins.
CUTS = {
    "51v": "one who was now hasting to shout victory",
    "52r": "No man can be fully known,",
    "53r": "At last, when all our searching was fruitless,",
    "54r": "Cunning beyond fancy's dream",
    "54v": "if any one should be careless of this task.",
    "55r": "But if I am to die before my time,",
    "56v": "nor the untiring months of the gods can master;",
    "57r": "let this girl go to find a husband",
    "57v": "no treasure is so precious",
    "58v": "But now I also am carried beyond",
    "59r": "ah me unhappy!",
    "59v": "before the term of my life is spent.",
    "61r": "aye, the seer-tribe hath long trafficked in me,",
    "61v": "a polluting breath to each city",
    "62r": "Thou comest from the ivy-mantled slopes",
    "63r": "'Unhappy, what a deed hast thou done!",
    "63v": "and hurled me into ways of cruelty,",
    "64r": "whose life is but as death!",
}

# Slips of the Wikisource transcription corrected from the page images of the 1917 printing: none were found in this play.
JEBB_FIX = []
SIDENOTE_FIX = {}
JEBB_DROP = None

SPEAKERS = {  # Jebb's abbreviations and headings -> name shown
    "Cr": "Creon", "An": "Antigone", "Ch": "Chorus", "Is": "Ismene", "Hae": "Haemon", "Gu": "Guard", "Te": "Teiresias",
    "Me": "Messenger", "Eu": "Eurydice",
    "Antigone": "Antigone", "Ismene": "Ismene", "Creon": "Creon", "Haemon": "Haemon", "Messenger": "Messenger",
    "Eurydicè": "Eurydice", "Chorus": "Chorus", "Guard": "Guard", "Teiresias": "Teiresias",
}
GREEK_SPEAKERS = {"Κρέων": "Creon", "Χορός": "Chorus", "Ἀντιγόνη": "Antigone", "Φύλαξ": "Guard", "Ἄγγελος": "Messenger",
                  "Τειρεσίας": "Teiresias", "Αἵμων": "Haemon", "Ἰσμήνη": "Ismene", "Ἐξάγγελος": "Second Messenger",
                  "Εὐρυδίκη": "Eurydice"}
# Speeches that the Greek edition and Jebb give to different speakers: first verse -> note for the scan_note ("" = none;
# the five speeches of the second messenger, Ἐξάγγελος in the edition, which Jebb heads "Messenger" like the first, are
# explained once in the translator's notes).
SPEAKER_DIFF = {
    "935": "",        # explained in the PAGES note for fol. 59v
    "1278": "", "1282": "", "1301": "", "1312": "", "1315": "",
}

# suffix, title, first folio, last folio, description, summary paragraph, themes
ENTRIES = [
    ("1-364-the-edict-and-the-burial",
     "Sophocles, Antigone 1-364: Antigone and Ismene, Creon's edict, and the burial of Polyneices",
     "50r", "53v",
     "The opening of the Antigone: Antigone tells Ismene she will bury their brother against Creon's order, Creon proclaims "
     "the edict, a guard reports that the body has been buried, and the chorus begins its song on the wonders of man. Page by "
     "page on the 10th-century Laurentian manuscript, Laur. Plut. 32.9, fol. 50r-53v.",
     "Before dawn, outside the palace of Thebes, Antigone tells her sister Ismene that Creon has given burial to their brother "
     "Eteocles and forbidden it to Polyneices, who fell attacking the city; she will bury him, though the penalty is death. "
     "Ismene will not help, and they part (1-99). The chorus of Theban elders sings of the defeat of the Argive army (100-161). "
     "Creon sets out his rule of government and repeats the edict (162-222). A guard, afraid for his life, reports that someone "
     "has sprinkled dust on the body and performed the rites; Creon suspects bribery and threatens the guards (223-331). The "
     "chorus sings that there are many wonders and none more wonderful than man, who has mastered sea, earth, beasts, speech "
     "and thought, and only from death has found no escape (332-364).",
     ["ismene", "creon", "polyneices", "eteocles", "burial", "edict", "guard", "ode-to-man"]),
    ("365-653-the-unwritten-laws",
     "Sophocles, Antigone 365-653: Antigone before Creon and the unwritten laws",
     "54r", "56v",
     "Antigone is caught at the grave and brought before Creon; she appeals to the unwritten and unfailing laws of the gods, "
     "Ismene asks to share her fate, and the chorus sings of the ruin of the house of Labdacus. Page by page on the "
     "10th-century Laurentian manuscript, Laur. Plut. 32.9, fol. 54r-56v.",
     "The chorus ends its song on the skill of man, which brings him now to evil, now to good (365-375). The guard leads in "
     "Antigone and tells how the watchers swept the dust from the body, how a storm of dust rose at noon, and how they then "
     "saw her wailing over the corpse and pouring the libations (376-440). Antigone admits the deed and answers Creon that his "
     "edict could not override the unwritten and unfailing laws of the gods (441-470). Creon condemns her and sends for "
     "Ismene, who claims a share in the deed; Antigone refuses her (471-581). The chorus sings of the troubles that pass from "
     "generation to generation in the house of Labdacus, and of the power of Zeus that neither sleep nor the months can "
     "master (582-625). Haemon, Creon's son and Antigone's betrothed, comes in, and Creon begins to lecture him on obedience "
     "(626-653).",
     ["creon", "ismene", "haemon", "guard", "unwritten-laws", "divine-law", "labdacus", "burial"]),
    ("654-987-haemon-and-the-last-journey",
     "Sophocles, Antigone 654-987: Creon and Haemon, the ode to Love, and Antigone's last journey",
     "57r", "60r",
     "Haemon pleads for Antigone and breaks with his father; the chorus sings of Love unconquered; Antigone laments with the "
     "chorus, speaks her last speech and is led away to the rock tomb. Page by page on the 10th-century Laurentian manuscript, "
     "Laur. Plut. 32.9, fol. 57r-60r.",
     "Creon holds that disobedience is the worst of evils (654-680). Haemon tells him what the city is saying in secret, that "
     "the girl deserves honour, and begs him to yield; the quarrel grows, and Haemon leaves with a threat that her death will "
     "destroy another (681-765). Creon orders Antigone to be walled up alive in a rock chamber (766-780). The chorus sings of "
     "Eros, whom neither gods nor men escape (781-800). Antigone is led out and laments that she goes unwed to Acheron; the "
     "chorus answers her (801-882). Creon orders her away; in her last speech she greets the tomb as her bridal chamber and "
     "asks what law of the gods she has broken (883-943). The chorus recalls others who were shut away: Danae, Lycurgus, the "
     "sons of Phineus (944-987).",
     ["creon", "haemon", "eros", "ode-to-love", "lament", "tomb", "danae", "acheron"]),
    ("988-1353-teiresias-and-the-fall-of-creon",
     "Sophocles, Antigone 988-1353: Teiresias, the deaths of Antigone, Haemon and Eurydice, and the fall of Creon",
     "60v", "64r",
     "The end of the Antigone: the seer Teiresias warns Creon, who yields too late; a messenger tells of the deaths of Antigone "
     "and Haemon, Eurydice kills herself, and Creon is left broken. Page by page on the 10th-century Laurentian manuscript, "
     "Laur. Plut. 32.9, fol. 60v-64r, where the play ends.",
     "The blind seer Teiresias reports that the birds and the altars reject the city's offerings because the body of "
     "Polyneices lies unburied; Creon accuses him of taking bribes, and Teiresias foretells that Creon will pay with a corpse "
     "of his own blood (988-1090). Creon, shaken, goes to bury the dead and free the girl (1091-1114). The chorus calls on "
     "Dionysus to come with healing to Thebes (1115-1154). A messenger tells the chorus and Eurydice, Creon's wife, what "
     "happened: Antigone had hanged herself in the tomb, and Haemon, after lunging at his father, drove his sword into his "
     "own side (1155-1243). Eurydice goes in without a word. Creon returns carrying his son's body; a second messenger "
     "reports that Eurydice has killed herself at the altar, cursing him (1244-1346). The chorus closes: wisdom is the chief "
     "part of happiness, and the great words of the proud teach wisdom in old age (1347-1353).",
     ["teiresias", "creon", "haemon", "eurydice", "dionysus", "messenger", "hubris", "wisdom"]),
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

    added = []

    def walk(e):
        s = e.text or ""
        for c in e:
            tag = c.tag.replace(TEI, "")
            if tag == "note":
                pass                                   # variant readings recorded by Perseus inside the line
            elif tag == "add":
                added.append(walk(c))                  # a word the editor supplies: left out, checked against ADD_DROP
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
            added = []
            text = re.sub(r"\s+", " ", walk(l)).strip()
            if added:
                assert [ADD_DROP.pop(raw)] == added, (raw, added)
            rows.append({"raw": raw, "n": NUMBER_FIX.get(raw, raw), "who": who, "text": text, "turn": turn})
    assert not ADD_DROP, ADD_DROP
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
            if f"⟪{n_}⟫" in body:
                nxt = ABSENT_ENGLISH[n_][1]
                assert n_ not in used and nxt not in used, (n_, nxt)
                used.update((n_, nxt))
                body = re.sub(r"\s*⟪%s⟫\s*" % n_, f" <sup>{n_}</sup><em>[{marker}]</em> <sup>{nxt}</sup>", body)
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
        for n_, (phrase, nxt) in ABSENT_ENGLISH.items():      # Jebb's words for a verse the manuscript does not have
            if any(r["n"] == n_ for r in g):
                assert s.count(phrase) == 1, (n_, phrase, s.count(phrase))
                assert rows[idx[n_] + 1]["n"] == nxt and rows[idx[n_] + 1]["turn"] == it["turn"], (n_, nxt)
                s = s.replace(phrase, f"⟪{n_}⟫")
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
            note += (f" The scribe divides verse {a} between two pages: ‹{wds}› stands at the foot of fol. {pf} and the rest opens "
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
            f"<p>The <em>Antigone</em> was written by Sophocles (c. 496-406 BCE) and first staged at Athens, probably about "
            f"442 BCE. This entry holds lines {la}-{lb}. {summary}</p>\n\n"
            "<p>The photographs are of Florence, Biblioteca Medicea Laurenziana, Plut. 32.9, written in the 10th century: the oldest "
            "manuscript of the seven plays of Sophocles (siglum L), which also holds the Medicean Aeschylus and Apollonius Rhodius. "
            "The play begins on fol. 50r and ends on fol. 64r. Each section below is one page of the manuscript, a single column of "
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
                "Variant readings that Perseus records inside a line are left out. Two words that Storr adds by conjecture to fill "
                "the metre, and that the manuscript does not have, are left out: ἄρχων in 156 (Jebb's 'our new ruler' has a word for "
                "it) and ἄξενος in 967 (Jebb has none). Verse 1167 is not "
                "in this manuscript (the editions take it from a quotation by Athenaeus); it is shown as a bracketed marker in "
                "both columns, and Jebb's words for it are left out. Short cries that stand outside the metre keep Perseus' "
                "lettered numbers (161b, 323a, 1048a, 1261a, 1284a).",
                "English: Sir Richard C. Jebb, The Tragedies of Sophocles translated into English prose (Cambridge University Press, "
                "1904; printing of 1917), pp. 127-172, from the proofread Wikisource transcription, compared word by word with the "
                "archive.org OCR of the same printing; nothing had to be corrected. Jebb abbreviates the speakers' names after "
                "their first appearance (An., Is., Ch., Cr., Gu., Hae., Te., Me., Eu.); they are written out here. He heads the "
                "speeches of both messengers 'Messenger', where the Greek edition calls the second one Ἐξάγγελος; and he gives "
                "935-936 to Creon, as the manuscript does, where Storr gives them to the chorus. Each column keeps its own "
                "speaker. His stanza marks (str., ant.) and stage directions are kept as printed (the directions open with a "
                "bracket that he does not close). His marginal verse numbers are kept inside the text where the transcription "
                "sets them; one that would stand at the very end of a paragraph, or that repeats the number at the head of a "
                "speech, is left out. Where a speech runs over a page break the speaker's name is repeated at the head of the "
                "next section in both columns.",
                "The scribe left two verses out of the column and a corrector added them in a small script: 68 on the line of 67 "
                "and 69 between the lines (fol. 50v). Both can be read on the photograph.",
            ],
            "translation": secs,
            "verification": {
                "scan_source": f"Biblioteca Medicea Laurenziana, Teca digitale (CONTENTdm), Plut. 32.9, IIIF manifest {MANIFEST} (fol. {fa}-{fb})",
                "scan_license": BML_LICENSE,
                "scan_manuscript": ("Florence, Biblioteca Medicea Laurenziana, Plut. 32.9 (Sophocles siglum L), parchment, library dating "
                                    "901-1000; Sophocles, Aeschylus and Apollonius Rhodius with scholia; Antigone on fol. 50r-64r"),
                "scan_mapping": ("Own visual check: the first and last verse line of every page from fol. 50r to 64r read on enlarged, "
                                 "contrast-enhanced crops of the full-size IIIF images and identified in Storr's Greek, each page's last "
                                 "verse checked against the next page's first (words recorded in each scan_note); on pages written "
                                 "wholly in trimeters the written lines were counted against the verse count, which showed the two verses "
                                 "added by a corrector (68, 69) and the one verse the manuscript lacks (1167)"),
                "scan_mapping_urls": [MANIFEST, "https://tecabml.contentdm.oclc.org/digital/collection/plutei/id/711140"]
                                     + [BML_VIEW + p[1] for p in pp],
                "scan_local_paths": sorted({s for sec in secs for s in sec["scan_pages"]},
                                           key=lambda x: [files[o].name for o in order].index(x.split("/")[1])),
                "original_text_source": ("Francis Storr, Sophocles I: Oedipus the King, Oedipus at Colonus, Antigone (Loeb Classical Library; "
                                         f"London: Heinemann / New York: Macmillan, 1912), Perseus canonical-greekLit tlg0011.tlg002.perseus-grc2 ({GREEK_URL})"),
                "original_text_license": "edition public domain; Perseus digital text CC BY-SA 4.0",
                "translation_source": ("Sir Richard C. Jebb, The Tragedies of Sophocles translated into English prose (Cambridge University "
                                       f"Press, 1904; printing of 1917), pp. 127-172; Wikisource transcription {WS_INDEX} (Page: {WS_PAGES[0]}-{WS_PAGES[1]}; "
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
            "themes": ["sophocles", "antigone", "thebes"] + themes + ["tragedy", "greek", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": s, "caption": "Laur. Plut. 32.9 fol. " + s.split("-f")[-1][:-4]} for s in entry["verification"]["scan_local_paths"]]},
        })
        print(f"wrote {tid} ({len(secs)} sections)")

    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX,
            "label": "Sophocles: Antigone",
            "group": "Greece",
            "date_sort": -442,
            "author_name": "Sophocles (c. 496-406 BCE); Laurentian manuscript of the 10th century",
            "source_url": "https://tecabml.contentdm.oclc.org/digital/collection/plutei/id/711140",
            "critical_edition": "Storr, Sophocles I (Loeb 1912), via Perseus",
            "translator_name": "R. C. Jebb (Cambridge, 1904)",
            "original_lang_label": "Greek · Storr",
            "original_lang_code": "grc",
            "edition_label": "",
            "search_terms": ("sophocles antigone thebes creon ismene haemon eurydice teiresias tiresias polyneices eteocles oedipus "
                             "burial unwritten laws ode to man wonders are many eros dionysus tragedy laurentianus laurentian jebb"),
            "description": ("Sophocles' Antigone complete (lines 1-1353) in four parts, page by page on the 10th-century "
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
