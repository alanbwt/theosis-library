#!/usr/bin/env python3
"""
import_plato-euthyphro.py: Plato, Euthyphro, complete (Stephanus 2a-16a), on the Clarke Plato of 895 AD.

One entry per Stephanus page (verified-plato-euthyphro-<page>), one section per Stephanus subsection
(2a ... 16a). Each section is linked to the manuscript page or pages that carry it.

Chain of evidence (details in scripts/import_plato_clarke_common.py, which does the work):
  1. SCAN     Oxford, Bodleian Library, MS. E. D. Clarke 39 (895 AD), fol. 1r-7v; Digital Bodleian IIIF,
              CC BY-NC 4.0. One JPEG per page, long side 2,000 px.
  2. MAPPING  PAGES below: for every manuscript page, the words of its first and last line of this
              dialogue, read on the Bodleian photograph and written here in Burnet's spelling. A word
              divided between two pages has the part that stands on the neighbouring page in ( ).
              build() stops unless the close of each page is followed at once by the opening of
              the next, and the last page closes at the last letter of the dialogue. "extra" records
              what else was seen on the page (titles, subscriptions, damage, readings that differ).
  3. GREEK    Burnet, Platonis Opera I, Perseus tlg0059.tlg001.perseus-grc1 (CC BY-SA 4.0), with the
              SOURCE_FIXES below (stray letters in the digital file).
  4. ENGLISH  H. N. Fowler, Plato I (Loeb, 1914), Perseus tlg0059.tlg001.perseus-eng2; public domain in the US.

Run:  python3 scripts/import_plato-euthyphro.py [--force]      (--force downloads the page images again)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_plato_clarke_common as C  # noqa: E402

# Read on the images (crops of the IIIF pages at 3,400 px page height), page by page.
PAGES = [
    {"folio": "1r",
     "opens_dialogue": True,
     "first": "τί νεώτερον, ὦ Σώκρατες, γέγονεν, ὅτι σὺ τὰς ἐν Λυκείῳ καταλι(πὼν)",
     "last": "(διαβα)λῶν δὴ ἔρχεται εἰς τὸ δικαστήριον, εἰδὼς ὅτι εὐδιάβολα τὰ τοιαῦτα",
     "extra": "the text opens under the faded titles ΠΛΑΤΩΝΟΣ and ΕΥΘΥΦΡΩΝ Η ΠΕΡΙ ΟΣΙΟΥ· ΠΕΙΡΑΣΤΙΚΟΣ"},
    {"folio": "1v",
     "first": "πρὸς τοὺς πολλούς. καὶ ἐμοῦ γάρ τοι, ὅταν τι λέγω ἐν τῇ ἐκκλησίᾳ",
     "last": "εἴτε μή, καὶ εἰ μὲν ἐν δίκῃ, ἐᾶν, εἰ δὲ μή, ἐπεξιέναι, ἐάνπερ ὁ κτεί(νας)"},
    {"folio": "2r",
     "first": "(κτεί)νας συνέστιός σοι καὶ ὁμοτράπεζος ᾖ· ἴσον γὰρ τὸ μίασμα γί(γνεται)",
     "last": "(διαφθεί)ροντι ἐμέ τε καὶ τὸν αὑτοῦ πατέρα, ἐμὲ μὲν διδάσκοντι, ἐκεῖνον",
     "extra": "the middle of the last two lines is damaged and repaired; a later hand has rewritten the damaged words under the line and in the margin"},
    {"folio": "2v",
     "first": "δὲ νουθετοῦντί τε καὶ κολάζοντι —καὶ ἂν μή μοι πείθηται μηδὲ ἀφί(ῃ)",
     "last": "καὶ ἡμῖν συγχωρεῖν. τί γὰρ καὶ φήσομεν, οἵ γε καὶ αὐτοὶ ὁμολογοῦμεν",
     "extra": "the left part of the last two lines is damaged and repaired; a later hand has rewritten ξυγχωρεῖν under the last line"},
    {"folio": "3r",
     "first": "περὶ αὐτῶν μηδὲν εἰδέναι; ἀλλά μοι εἰπὲ πρὸς Φιλίου, σὺ ὡς ἀληθῶς",
     "last": "ὦ Σώκρατες. [εἴρηται γάρ.] οὐκοῦν καὶ ὅτι στασιάζουσιν οἱ θεοί, ὦ Εὐ(θύφρων)",
     "extra": "the beginning of the first line is stained and repaired"},
    {"folio": "3v",
     "first": "(Εὐ)θύφρων, καὶ διαφέρονται ἀλλήλοις καὶ ἔχθρα ἐστὶν ἐν αὐτοῖς πρὸς",
     "last": "(κολά)ζων, οὐδὲν θαυμαστὸν εἰ τοῦτο δρῶν τῷ μὲν Διὶ προσφιλὲς ποιεῖς"},
    {"folio": "4r",
     "first": "τῷ δὲ Κρόνῳ καὶ τῷ Οὐρανῷ ἐχθρόν, καὶ τῷ μὲν Ἡφαίστῳ φίλον",
     "last": "(μᾶλ)λον πάντες θεοὶ ἡγοῦνται ὀρθῶς ἔχειν ταύτην τὴν πρᾶξιν· κἄν"},
    {"folio": "4v",
     "first": "μοι ἱκανῶς ἐνδείξῃ, ἐγκωμιάζων σε ἐπὶ σοφίᾳ οὐδέποτε παύ(σομαι)",
     "last": "(πότε)ρον τὸ φερόμενον διότι φέρεται φερόμενόν ἐστιν, ἢ διʼ ἄλλο τι; οὔκ",
     "extra": "the beginning of the first two lines has been gone over by a later hand"},
    {"folio": "5r",
     "first": "ἀλλὰ διὰ τοῦτο. καὶ τὸ ἀγόμενον δὴ διότι ἄγεται, καὶ τὸ ὁρώμενον",
     "last": "φίλον, μή με ἀποκρύψῃ ἀλλὰ πάλιν εἰπὲ ἐξ ἀρχῆς τί ποτε ὂν",
     "extra": "the second half of the first two lines has been gone over by a later hand"},
    {"folio": "5v",
     "first": "τὸ ὅσιον εἴτε φιλεῖται ὑπὸ θεῶν εἴτε ὁτιδὴ πάσχει—οὐ γὰρ περὶ τού(του)",
     "last": "καὶ ἄλλα πολλὰ τοιαῦτα δεδιότες δεδιέναι μέν, αἰδεῖσθαι δὲ",
     "extra": "in the second line from the foot the copyist passed from the first ἔνθα καὶ αἰδώς straight to πολλοὶ γάρ; the words between (ἐγὼ οὖν τούτῳ διαφέρομαι τῷ ποιητῇ. εἴπω σοι ὅπῃ; πάνυ γε. οὐ δοκεῖ μοι εἶναι ἵνα δέος ἔνθα καὶ αἰδώς) are added in the margin beside it"},
    {"folio": "6r",
     "first": "μηδὲν ταῦτα ἃ δεδίασιν· οὐ καὶ σοὶ δοκεῖ; πάνυ γε. ἀλλʼ ἵνα γε αἰδὼς ἔν(θα)",
     "last": "(διαπράτ)τεται; οἷον τοιόνδε· ἐπʼ ἀγαθῷ τινί ἐστι καὶ ὠφελίᾳ τοῦ θεραπευο(μένου)"},
    {"folio": "6v",
     "first": "(θεραπευο)μένου, ὥσπερ ὁρᾷς δὴ ὅτι οἱ ἵπποι ὑπὸ τῆς ἱππικῆς θεραπευ(όμενοι)",
     "last": "(εὐχόμε)νός τε καὶ θύων, ταῦτʼ ἔστι τὰ ὅσια, καὶ σῴζει τὰ τοιαῦτα τούς τε",
     "extra": "the beginning of the first two lines has been gone over by a later hand"},
    {"folio": "7r",
     "first": "ἰδίους οἴκους καὶ τὰ κοινὰ τῶν πόλεων· τὰ δʼ ἐναντία τῶν κεχαρι(σμένων)",
     "last": "πάντων γε μάλιστα φίλον. τοῦτο ἄρʼ ἐστὶν αὖ, ὡς ἔοικε, τὸ ὅσιον, τὸ τοῖς",
     "extra": "the ends of the first two lines and of the last line have been gone over by a later hand"},
    {"folio": "7v",
     "short": True,
     "first": "θεοῖς φίλον. μάλιστά γε. θαυμάσῃ οὖν ταῦτα λέγων ἐάν σοι οἱ λό(γοι)",
     "last": "τὸν ἄλλον βίον ὅτι ἄμεινον βιωσοίμην",
     "extra": "the Euthyphro ends in this line, followed on the same line by the subscription ΠΛΑΤΩΝΟΣ ΕΥΘΥΦΡΩΝ Η ΠΕΡΙ ΟΣΙΟΥ and by an ornamental rule; the rest of the page is blank"},
]

# One line per Stephanus page: what the page is about (editorial heading, not source text).
TOPICS = {
    2: "Euthyphro meets Socrates at the King's Porch; Meletus has indicted him",
    3: "The charge of making new gods; Euthyphro too is laughed at for his prophecies",
    4: "Euthyphro is prosecuting his own father for the death of a hired man",
    5: "Socrates asks to become his pupil: what is the holy? First answer: what I am doing now",
    6: "The quarrels of the gods in the old stories; Socrates wants the one form that makes holy things holy",
    7: "Second answer: what is dear to the gods; but the gods disagree about the just and the unjust",
    8: "The same things would be holy and unholy; no one denies that the wrongdoer must pay",
    9: "What proof that all the gods approve the prosecution? The amended answer: what all the gods love",
    10: "Is the holy loved because it is holy, or holy because it is loved?",
    11: "The god-loved and the holy are not the same; the arguments walk off like the statues of Daedalus",
    12: "Is all that is just holy? Fear and reverence; holiness as a part of justice",
    13: "Holiness as care of the gods: what kind of care, and what does this service produce?",
    14: "Holiness as a knowledge of sacrifice and prayer: asking from the gods and giving to them",
    15: "A trade between gods and men; the argument has come round to what is dear to the gods; Euthyphro must go",
    16: "Socrates' last words: his hope of learning what is holy is gone",
}

# Slips of the Perseus file that are not in Burnet's printed text: (old, new, times it occurs, note).
# Applied in memory; the downloaded file is left as it came.
SOURCE_FIXES = [
    ("</del>γ</said>", "</del></said>", 1,
     "The Perseus file of the Euthyphro has a stray letter γ after the last word of nine speeches (in 7b, 7e, 9d, 10b, 10d, 10e, 14a, 15a and 15b); it is not in Burnet's printed text and is left out here."),
    (";γ</said>", ";</said>", 8, ""),
]

WORK = {
    "key": "plato-euthyphro",
    "name": "Euthyphro",
    "title_name": "Euthyphro",
    "abbr": "Euthphr.",
    "tlg": "tlg001",
    "greek_ed": "perseus-grc1",
    "source_fixes": SOURCE_FIXES,
    "range": ("2a", "16a"),
    "folios": "1r-7v",
    "pages": PAGES,
    "topics": TOPICS,
    "date_approx": "c. 399-390 BCE (composition); 895 AD (Clarke Plato)",
    "themes": ["plato", "euthyphro", "socrates", "piety", "greek", "philosophy", "clarke-plato", "verified"],
    "about": "<p>The <em>Euthyphro</em> is set at the King's Porch in Athens in 399 BCE, where Socrates has come to answer the indictment of Meletus. He meets the seer Euthyphro, who is prosecuting his own father for the death of a hired man and is sure that piety demands it. Socrates asks him what the holy is. Each answer fails in turn, among them the question whether the holy is loved by the gods because it is holy, or holy because it is loved, and the dialogue ends without a definition. It is the first work in the manuscript, which opens with it.</p>",
    "collection": {
        "key": "plato-euthyphro",
        "prefix": "verified-plato-euthyphro-",
        "label": "Plato, Euthyphro (Clarke Plato)",
        "group": "Greece",
        "date_sort": -396,
        "author_name": "Plato (c. 428-348 BCE); Clarke Plato manuscript of 895 AD",
        "source_url": C.OBJECT_URL,
        "critical_edition": "Burnet, Platonis Opera I (1900), via Perseus",
        "translator_name": "H. N. Fowler (Loeb, 1914)",
        "original_lang_label": "Greek · Burnet",
        "original_lang_code": "grc",
        "edition_label": "",
        "search_terms": "plato euthyphro on holiness piety socrates meletus king's porch euthyphro dilemma loved by the gods clarke plato 895 bodleian",
        "description": "The complete Euthyphro: on his way to answer the indictment, Socrates asks a seer what the holy is. Every Stephanus section is shown on the page of the Clarke Plato (895 AD) that carries it, the first pages of the oldest manuscript of Plato, with Burnet's Greek and H. N. Fowler's English.",
    },
}

if __name__ == "__main__":
    C.build(WORK, force="--force" in sys.argv)
