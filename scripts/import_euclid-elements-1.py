#!/usr/bin/env python3
"""
import_euclid-elements-1.py: Euclid, Elements, Book 1 complete (definitions,
postulates, common notions, propositions 1-48) on the pages of the oldest dated
manuscript of Euclid, Oxford, Bodleian Library, MS. D'Orville 301 (written 888).

One entry, 51 sections: Definitions, Postulates, Common Notions, then one
section per proposition, each linked to the manuscript page(s) that carry it.

Chain of evidence
  1. MANUSCRIPT
     Oxford, Bodleian Library, MS. D'Orville 301 (Heiberg's B), Elements I-XV,
     written by Stephanos the clerk in 888 and bought by Arethas of Patrae.
     Digital Bodleian IIIF manifest
     https://iiif.bodleian.ox.ac.uk/iiif/manifest/d4a23501-0b98-4aff-acd6-fe06fe9b62e3.json
     (CC BY-NC 4.0). The photographs are two-page openings (10880 x 8160 px,
     canvas labels like "f15v-f16r"); each page is cut out of its opening with
     the IIIF region in REGIONS and saved as one JPEG, 2,000 px high.
     Folios 6-14 are replacement leaves in a later hand; the hand of 888 starts
     on fol. 15r in the middle of Prop. 14. Seen on the images and stated by
     T. L. Heath, The Thirteen Books of Euclid's Elements, vol. 1 (1908),
     Introduction ch. V, pp. 47-48 (after Heiberg): "Leaves 15-118 contain I. 14
     (from about the middle of the proposition) to the end of Book VI ... in one
     and the same elegant hand (9th c.). The leaves preceding leaf 15 seem to
     have been lost at some time, leaves 6 to 14 ... being carelessly written by
     a later hand on thick and common parchment (13th c.)."
  2. MAPPING  Every page from fol. 6r to fol. 32r was read on the image (whole
     page at 2,000 px, faded passages on enlarged, contrast-stretched crops at
     full IIIF resolution). For each page the first and last lines are stored in
     PAGES; for each proposition the page on which it starts, the numeral read
     in the margin (where it could be made out) and the opening words read are
     stored in PROPS. A proposition that runs over a page turn lists every page
     it touches. Nothing was placed by counting or by text length. Book 1 ends on
     fol. 32r (dotted rule under the last line); Book 2 starts on fol. 32v.
     `--check-readings` compares every stored page reading with Heiberg's text of
     the proposition it is assigned to.
  3. GREEK    J. L. Heiberg, Euclidis Opera Omnia vol. 1 (Teubner, 1883), via
     Perseus canonical-greekLit tlg1799.tlg001.perseus-grc2 (CC BY-SA 4.0).
     Heiberg's brackets (<del>) are shown as [ ]. Perseus files Prop. 30 inside
     the div of Prop. 29; it is split out here at its enunciation.
  4. ENGLISH  T. L. Heath, The Thirteen Books of Euclid's Elements (Cambridge,
     1908; public domain), via Perseus tlg1799.tlg001.perseus-eng2 (CC BY-SA 4.0
     digital text). Perseus section labels ("Enunciation", "Proof.") and Heath's
     footnotes are left out. Heath's translation proper has five Common Notions
     (Heiberg's 1, 2, 3, 7, 8). The manuscript page has all nine, so the English
     of Heiberg's 4, 5, 6 and 9 is taken from Heath's own notes in the same
     volume (pp. 223 and 232), checked against the archive.org scan
     thirteenbookseu02heibgoog.
  5. CORRECTION (Addendum rule 11)  The second sentence of Heiberg's Def. 18 (the
     centre of the semicircle) is absent on fol. 6v; it is taken out of both the
     Greek and the English (OMIT below).

Usage:
    python3 scripts/import_euclid-elements-1.py                   # build
    python3 scripts/import_euclid-elements-1.py --force           # re-download scans
    python3 scripts/import_euclid-elements-1.py --check-readings  # compare page readings with Heiberg
"""

import argparse
import difflib
import io
import json
import re
import time
import unicodedata
import urllib.request
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image

KEY = "euclid-elements-1"
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
PREFIX = f"verified-{KEY}-"
SLUG = "book-1"
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (non-commercial research)"
TEI = "{http://www.tei-c.org/ns/1.0}"

OBJECT_ID = "d4a23501-0b98-4aff-acd6-fe06fe9b62e3"
MANIFEST_URL = f"https://iiif.bodleian.ox.ac.uk/iiif/manifest/{OBJECT_ID}.json"
MANIFEST = SRC / "iiif" / "dorville301-manifest.json"
OBJECT = f"https://digital.bodleian.ox.ac.uk/objects/{OBJECT_ID}/"
VIEWER = OBJECT + "surfaces/{uuid}/"
SHELFMARK = "Oxford, Bodleian Library, MS. D'Orville 301"
SHORT = "D'Orville 301"
HOLDER = "Bodleian Libraries, University of Oxford, Digital Bodleian (IIIF)"
LICENSE = ("Photo: (c) Bodleian Libraries, University of Oxford. Terms of use: CC BY-NC 4.0 "
           "(https://digital.bodleian.ox.ac.uk/terms/)")
PERSEUS_GH = "https://github.com/PerseusDL/canonical-greekLit/tree/master/data/tlg1799/tlg001"
PERSEUS_RAW = "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg1799/tlg001/"
PERSEUS_API = "https://api.github.com/repos/PerseusDL/canonical-greekLit/contents/data/tlg1799/tlg001/"
GRC = "tlg1799.tlg001.perseus-grc2.xml"
ENG = "tlg1799.tlg001.perseus-eng2.xml"
HEATH_IA = "thirteenbookseu02heibgoog"
HEATH_TXT = SRC / f"heath1908-{HEATH_IA}-djvu.txt"
HEATH_URL = f"https://archive.org/details/{HEATH_IA}"

MS_DESC = ("Oxford, Bodleian Library, MS. D'Orville 301 (Summary Catalogue 17179; Heiberg's B), parchment, "
           "Euclid's Elements I-XV with scholia, written by Stephanos the clerk in 888 (Constantinople?) and bought by "
           "Arethas of Patrae, later archbishop of Caesarea, who added notes in small uncial. Folios 6-14 (the definitions "
           "to the middle of Prop. 14) are replacement leaves in a later hand, dated to the 13th century by Heiberg and "
           "Heath; the hand of 888 begins on fol. 15r.")

# ---------------------------------------------------------------------------
# IIIF regions (x, y, w, h in pixels of the 10880 x 8160 opening) for each page.
# ---------------------------------------------------------------------------
REGIONS = {
    "6r": ("f5v-f6r", (5417, 956, 4531, 5603)),
    "6v": ("f6v-f7r", (1088, 956, 4422, 5611)),
    "7r": ("f6v-f7r", (5417, 956, 4523, 5611)),
    "7v": ("f7v-f8r", (1088, 956, 4430, 5611)),
    "8r": ("f7v-f8r", (5424, 956, 4515, 5611)),
    "8v": ("f8v-f9r", (1080, 956, 4437, 5611)),
    "9r": ("f8v-f9r", (5424, 956, 4515, 5611)),
    "9v": ("f9v-f10r", (1018, 964, 4352, 5518)),
    "10r": ("f9v-f10r", (5277, 964, 4663, 5518)),
    "10v": ("f10v-f11r", (1003, 964, 4352, 5510)),
    "11r": ("f10v-f11r", (5261, 964, 4678, 5510)),
    "11v": ("f11v-f12r", (979, 956, 4383, 5510)),
    "12r": ("f11v-f12r", (5269, 956, 4663, 5510)),
    "12v": ("f12v-f13r", (964, 956, 4406, 5502)),
    "13r": ("f12v-f13r", (5277, 956, 4655, 5502)),
    "13v": ("f13v-f14r", (933, 956, 4437, 5494)),
    "14r": ("f13v-f14r", (5277, 956, 4647, 5494)),
    "14v": ("f14v-f15r", (1158, 925, 4399, 5580)),
    "15r": ("f14v-f15r", (5463, 925, 4640, 5580)),
    "15v": ("f15v-f16r", (1158, 925, 4414, 5580)),
    "16r": ("f15v-f16r", (5479, 925, 4624, 5580)),
    "16v": ("f16v-f17r", (1158, 925, 4406, 5580)),
    "17r": ("f16v-f17r", (5471, 925, 4632, 5580)),
    "17v": ("f17v-f18r", (1150, 925, 4422, 5580)),
    "18r": ("f17v-f18r", (5479, 925, 4624, 5580)),
    "18v": ("f18v-f19r", (1150, 925, 4422, 5580)),
    "19r": ("f18v-f19r", (5479, 925, 4624, 5580)),
    "19v": ("f19v-f20r", (1142, 925, 4422, 5572)),
    "20r": ("f19v-f20r", (5471, 925, 4632, 5572)),
    "20v": ("f20v-f21r", (1142, 925, 4422, 5572)),
    "21r": ("f20v-f21r", (5471, 925, 4632, 5572)),
    "21v": ("f21v-f22r", (1142, 925, 4430, 5572)),
    "22r": ("f21v-f22r", (5479, 925, 4616, 5572)),
    "22v": ("f22v-f23r", (1135, 925, 4430, 5572)),
    "23r": ("f22v-f23r", (5471, 925, 4624, 5572)),
    "23v": ("f23v-f24r", (1135, 917, 4414, 5580)),
    "24r": ("f23v-f24r", (5456, 917, 4640, 5580)),
    "24v": ("f24v-f25r", (1127, 925, 4430, 5572)),
    "25r": ("f24v-f25r", (5463, 925, 4632, 5572)),
    "25v": ("f25v-f26r", (1127, 925, 4422, 5572)),
    "26r": ("f25v-f26r", (5456, 925, 4640, 5572)),
    "26v": ("f26v-f27r", (1127, 933, 4430, 5564)),
    "27r": ("f26v-f27r", (5463, 933, 4632, 5564)),
    "27v": ("f27v-f28r", (1119, 925, 4414, 5572)),
    "28r": ("f27v-f28r", (5440, 925, 4655, 5572)),
    "28v": ("f28v-f29r", (1119, 948, 4414, 5549)),
    "29r": ("f28v-f29r", (5440, 948, 4655, 5549)),
    "29v": ("f29v-f30r", (1205, 940, 4422, 5564)),
    "30r": ("f29v-f30r", (5533, 940, 4678, 5564)),
    "30v": ("f30v-f31r", (1205, 940, 4430, 5564)),
    "31r": ("f30v-f31r", (5541, 940, 4671, 5564)),
    "31v": ("f31v-f32r", (1205, 940, 4422, 5564)),
    "32r": ("f31v-f32r", (5533, 940, 4678, 5564)),
}
FOLIOS = list(REGIONS)
LATER_HAND = {f for f in FOLIOS if int(f[:-1]) <= 14}

# ---------------------------------------------------------------------------
# Page readings. first / last = words read on the first and last line of the
# main text of the page; a / b = the section in which that line falls
# ("def", "post", "cn" or a proposition number). A leading or trailing hyphen
# marks a word divided by the page turn.
# ---------------------------------------------------------------------------
PAGES = {
    "6r": {"a": "def", "b": "def",
           "first": "σημεῖόν ἐστιν οὗ μέρος οὐθέν. γραμμὴ δὲ μῆκος ἀπλατές",
           "last": "εἰσί. κέντρον δὲ τοῦ κύκλου τὸ σημεῖον καλεῖται",
           "extra": "Above the first line stands the title, read as 'Εὐκλείδου στοιχείων α'."},
    "6v": {"a": "def", "b": "def",
           "first": "διάμετρος δὲ τοῦ κύκλου ἐστὶν εὐθεῖά",
           "last": "τὰ ὑπὸ τεσσάρων, πολύπλευρα δὲ"},
    "7r": {"a": "def", "b": "post",
           "first": "τὰ ὑπὸ πλειόνων ἢ τεσσάρων εὐθειῶν περιεχόμενα",
           "last": "καὶ παντὶ κέντρῳ καὶ"},
    "7v": {"a": "post", "b": 1,
           "first": "διαστήματι κύκλον γράφεσθαι",
           "last": "διαστήματι δὲ τῷ ΒΑ κύκλος γεγράφθω"},
    "8r": {"a": 1, "b": 2,
           "first": "ὁ ΑΓΕ, καὶ ἀπὸ τοῦ Γ σημείου, καθ' ὃ τέμνουσιν ἀλλήλους οἱ κύκλοι",
           "last": "κέντρῳ μὲν τῷ Β διαστήματι δὲ τῷ ΒΓ κύκλος"},
    "8v": {"a": 2, "b": 3,
           "first": "γεγράφθω ὁ ΓΗΘ, καὶ πάλιν κέντρῳ τῷ Δ",
           "last": "κύκλος γεγράφθω ὁ ΔΕΖ· καὶ ἐπεὶ"},
    "9r": {"a": 3, "b": 4,
           "first": "τὸ Α σημεῖον κέντρον ἐστὶ τοῦ ΔΕΖ κύκλου, ἴση ἐστὶν ἡ ΑΕ τῇ ΑΔ",
           "last": "ἴσην. λέγω, ὅτι καὶ βάσις ἡ ΒΓ"},
    "9v": {"a": 4, "b": 4,
           "first": "βάσει τῇ ΕΖ ἴση ἐστίν, καὶ τὸ ΑΒΓ τρίγωνον τῷ ΔΕΖ τριγώνῳ ἴσον ἔσται",
           "last": "ἐφαρμόσει καὶ ἴσον αὐτῷ ἔσται, καὶ αἱ λοιπαὶ γωνίαι"},
    "10r": {"a": 4, "b": 5,
            "first": "ἐπὶ τὰς λοιπὰς γωνίας ἐφαρμόσουσι καὶ ἴσαι αὐταῖς ἔσονται",
            "last": "ἡ δὲ ὑπὸ ΓΒΔ τῇ ὑπὸ ΒΓΕ. εἰλήφθω γὰρ ἐπὶ"},
    "10v": {"a": 5, "b": 5,
            "first": "τῆς ΒΔ τυχὸν σημεῖον τὸ Ζ, καὶ ἀφῃρήσθω ἀπὸ τῆς μείζονος τῆς ΑΕ",
            "last": "λοιπῇ τῇ ὑπὸ ΑΓΒ ἐστιν ἴση· καί εἰσι πρὸς τῇ βάσει τοῦ ΑΒΓ"},
    "11r": {"a": 5, "b": 7,
            "first": "τριγώνου. ἐδείχθη δὲ καὶ ἡ ὑπὸ ΖΒΓ τῇ ὑπὸ ΗΓΒ ἴση",
            "last": "ἐπὶ τῆς αὐτῆς εὐθείας δύο ταῖς αὐταῖς εὐθείαις ἄλλαι δύο εὐθεῖαι ἴσαι"},
    "11v": {"a": 7, "b": 8,
            "first": "ἑκατέρα ἑκατέρᾳ οὐ συσταθήσονται πρὸς ἄλλῳ καὶ ἄλλῳ σημείῳ",
            "last": "ἕξει τὴν ὑπὸ τῶν ἴσων εὐθειῶν περιεχομέ-"},
    "12r": {"a": 8, "b": 8,
            "first": "-νην. ἔστω δύο τρίγωνα τὰ ΑΒΓ, ΔΕΖ τὰς δύο πλευρὰς τὰς ΑΒ, ΑΓ",
            "last": "τὴν ὑπὸ τῶν ἴσων εὐθειῶν περιεχομένην· ὅπερ ἔδει δεῖξαι"},
    "12v": {"a": 9, "b": 10,
            "first": "τὴν δοθεῖσαν γωνίαν εὐθύγραμμον δίχα τεμεῖν",
            "last": "ἑκατέρα ἑκατέρᾳ· καὶ γωνία ἡ ὑπὸ ΑΓΔ γωνί-"},
    "13r": {"a": 10, "b": 11,
            "first": "τῇ ὑπὸ ΒΓΔ ἴση ἐστίν· βάσις ἄρα ἡ ΑΔ βάσει τῇ ΒΔ ἴση ἐστίν",
            "last": "ὀρθὴ ἄρα ἐστὶν ἑκατέρα τῶν ὑπὸ"},
    "13v": {"a": 11, "b": 12,
            "first": "ΔΓΖ, ΖΓΕ. τῇ ἄρα δοθείσῃ εὐθείᾳ τῇ ΑΒ ἀπὸ τοῦ πρὸς αὐτῇ δοθέντος σημείου",
            "last": "ΕΘ, ΘΓ ἴσαι εἰσὶν ἑκατέρα ἑκα-"},
    "14r": {"a": 12, "b": 13,
            "first": "-τέρᾳ· καὶ βάσις ἡ ΓΗ βάσει τῇ ΓΕ ἐστιν ἴση",
            "last": "τρισὶ ταῖς ὑπὸ ΓΒΑ, ΑΒΕ, ΕΒΔ ἴσαι εἰσίν. πά-"},
    "14v": {"a": 13, "b": 14,
            "first": "-λιν, ἐπεὶ ἡ ὑπὸ ΔΒΑ δυσὶ ταῖς ὑπὸ ΔΒΕ, ΕΒΑ ἴση ἐστίν",
            "last": "ἐπεὶ οὖν εὐθεῖα ἡ ΑΒ ἐπ' εὐθεῖαν τὴν ΓΒΕ ἐφέστηκεν, αἱ ἄρα ὑπὸ",
            "extra": "The last four lines are small and heavily abbreviated; they were read on an enlarged crop. This is the last page in the later hand."},
    "15r": {"a": 14, "b": 15,
            "first": "ΑΒΓ, ΑΒΕ γωνίαι δυσὶν ὀρθαῖς ἴσαι εἰσίν",
            "last": "ὑπὸ ΑΕΔ, ΔΕΒ ἴσαι εἰσί. κοι-",
            "extra": "First page in the hand of 888. The ink is faded; the page was read on enlarged, contrast-stretched crops."},
    "15v": {"a": 15, "b": 16,
            "first": "-νὴ ἀφῃρήσθω ἡ ὑπὸ ΑΕΔ· λοιπὴ ἄρα ἡ ὑπὸ ΓΕΑ λοιπῇ τῇ ὑπὸ ΔΕΒ ἴση ἐστίν",
            "last": "ὑπὸ ΕΓΔ τῆς ὑπὸ ΕΓΖ"},
    "16r": {"a": 16, "b": 18,
            "first": "μείζων ἄρα ἡ ὑπὸ ΑΓΔ τῆς ὑπὸ ΒΑΕ. ὁμοίως δὴ τῆς ΒΓ τετμη-",
            "last": "ἔστω γὰρ τρίγωνον τὸ ΑΒΓ μείζονα"},
    "16v": {"a": 18, "b": 19,
            "first": "ἔχον τὴν ΑΓ πλευρὰν τῆς ΑΒ· λέγω, ὅτι καὶ γωνία ἡ ὑπὸ ΑΒΓ",
            "last": "ὅτι οὐδὲ ἴση ἐστί· μείζων ἄρα"},
    "17r": {"a": 19, "b": 21,
            "first": "ἐστὶν ἡ ΑΓ τῆς ΑΒ· παντὸς ἄρα τριγώνου ὑπὸ τὴν μεί-",
            "last": "μείζονα δὲ γωνίαν περιέξουσιν. τριγώνου γὰρ",
            "extra": "The top lines are faded and were read on an enlarged, contrast-stretched crop."},
    "17v": {"a": 21, "b": 21,
            "first": "τοῦ ΑΒΓ ἐπὶ μιᾶς τῶν πλευρῶν τῆς ΒΓ ἀπὸ τῶν περά-",
            "last": "-τὸς συσταθῶσιν, αἱ συστα-"},
    "18r": {"a": 21, "b": 22,
            "first": "-θεῖσαι τῶν λοιπῶν τοῦ τριγώνου δύο πλευρῶν ἐλάττονες",
            "last": "-κλου, ἴση ἐστὶν ἡ ΗΘ τῇ ΗΚ"},
    "18v": {"a": 22, "b": 23,
            "first": "ἀλλὰ ἡ ΗΘ τῇ Γ ἐστιν ἴση· καὶ ἡ ΚΗ ἄρα τῇ Γ ἐστιν ἴση. ἐστὶ δὲ",
            "last": "-μείῳ τῷ Α τῇ δο-",
            "extra": "The page is faded; the top lines were read on an enlarged, contrast-stretched crop."},
    "19r": {"a": 23, "b": 24,
            "first": "-θείσῃ γωνίᾳ εὐθυγράμμῳ τῇ ὑπὸ ΔΓΕ ἴση γωνία εὐθύ-",
            "last": "μείζων ἐστὶν ἡ ὑπὸ ΕΖΗ"},
    "19v": {"a": 24, "b": 25,
            "first": "τῆς ὑπὸ ΕΗΖ. καὶ ἐπεὶ τρίγωνόν ἐστι τὸ ΕΖΗ μείζονα ἔχον",
            "last": "ἡ ὑπὸ ΒΑΓ τῇ ὑπὸ"},
    "20r": {"a": 25, "b": 26,
            "first": "ΕΔΖ· οὐδὲ μὴν ἐλάσσων ἐστὶν ἡ ὑπὸ ΒΑΓ τῆς ὑπὸ ΕΔΖ",
            "last": "πλευραῖς ἴσας ἕξει"},
    "20v": {"a": 26, "b": 26,
            "first": "ἑκατέραν ἑκατέρᾳ, τὴν μὲν ΑΒ τῇ ΔΕ τὴν δὲ ΑΓ τῇ",
            "last": "-νίᾳ τῇ ὑπὸ ΕΔΖ ἴση ἐστίν. εἰ γὰρ ἄνισός ἐστιν ἡ ΒΓ"},
    "21r": {"a": 26, "b": 27,
            "first": "τῇ ΕΖ, μία αὐτῶν μείζων ἐστίν. ἔστω, εἰ δυνατόν, μείζων ἡ",
            "last": "ἐὰν εἰς δύο εὐθείας εὐθεῖα ἐμπίπτουσα τὰς ἐναλλὰξ γω-"},
    "21v": {"a": 27, "b": 28,
            "first": "-νίας ἴσας ἀλλήλαις ποιῇ, παράλληλοι ἔσονται ἀλλήλαις αἱ",
            "last": "δύο εὐθείας τὰς ΑΒ, ΓΔ εὐθεῖα ἐμπίπτουσα ἡ ΕΖ τὴν"},
    "22r": {"a": 28, "b": 29,
            "first": "ἐκτὸς γωνίαν τὴν ὑπὸ ΕΗΒ τῇ ἐντὸς καὶ ἀπεναντίον τῇ",
            "last": "παραλλήλους εὐθείας τὰς ΑΒ, ΓΔ εὐθεῖα ἐμπιπτέτω ἡ ΕΖ"},
    "22v": {"a": 29, "b": 29,
            "first": "λέγω, ὅτι τὰς ἐναλλὰξ γωνίας τὰς ὑπὸ ΑΗΘ, ΗΘΔ ἴσας",
            "last": "τῇ ἐντὸς καὶ ἀπεναντί-",
            "extra": "The page is faded."},
    "23r": {"a": 29, "b": 31,
            "first": "καὶ ἐπὶ τὰ αὐτὰ μέρη ἴσην",
            "last": "τῇ ὑπὸ ΑΔΓ γωνίᾳ ἴση",
            "extra": "The page is rubbed and faded and was read on enlarged, contrast-stretched crops. Only the right half of the first line can be read (the words given); the next two lines end Prop. 29 with 'καὶ ἐπὶ τὰ αὐτὰ μέρη' and 'ὀρθαῖς ἴσας· ὅπερ ἔδει δεῖξαι'. This is the least certain first line in the book."},
    "23v": {"a": 31, "b": 32,
            "first": "ἡ ὑπὸ ΔΑΕ· καὶ ἐκβεβλήσθω ἐπ' εὐθείας τῇ ΕΑ εὐθεῖα ἡ ΑΖ",
            "last": "ὑπὸ ΑΓΔ ἐκτὸς γωνί-"},
    "24r": {"a": 32, "b": 33,
            "first": "-α ἴση ἐστὶ δυσὶ ταῖς ἐντὸς καὶ ἀπεναντίον ταῖς ὑπὸ ΒΑΓ, ΑΒΓ",
            "last": "-τέρᾳ, ὑφ' ἃς αἱ ἴσαι"},
    "24v": {"a": 33, "b": 34,
            "first": "πλευραὶ ὑποτείνουσιν· ἴση ἄρα ἡ ὑπὸ ΑΓΒ γωνία τῇ ὑπὸ",
            "last": "λοιπὰς ἄρα πλευρὰς",
            "extra": "The upper lines are faded."},
    "25r": {"a": 34, "b": 35,
            "first": "ταῖς λοιπαῖς ἴσας ἕξει ἑκατέραν ἑκατέρᾳ καὶ τὴν λοιπὴν",
            "last": "ΑΔ τῇ ΒΓ. διὰ τὰ αὐ-"},
    "25v": {"a": 35, "b": 36,
            "first": "-τὰ δὴ καὶ ἡ ΕΖ τῇ ΒΓ ἐστιν ἴση· ὥστε καὶ ἡ ΑΔ τῇ ΕΖ ἐστιν",
            "last": "ΕΘ ἐστιν ἴση· εἰσὶ δὲ καὶ"},
    "26r": {"a": 36, "b": 37,
            "first": "παράλληλοι· καὶ ἐπιζευγνύουσιν αὐτὰς αἱ ΕΒ, ΘΓ· αἱ δὲ τὰς",
            "last": "ΒΓ, ΕΖ· καί ἐστι τοῦ μὲν ΕΒΓΑ"},
    "26v": {"a": 37, "b": 38,
            "first": "παραλληλογράμμου ἥμισυ τὸ ΑΒΓ τρίγωνον· ἡ γὰρ ΑΒ διά-",
            "last": "παραλληλογράμμου"},
    "27r": {"a": 38, "b": 40,
            "first": "ἥμισυ τὸ ΖΕΔ τρίγωνον· ἡ γὰρ ΖΔ διάμετρος αὐτὸ δίχα",
            "last": "τὰ ἴσα τρίγωνα τὰ ἐπὶ ἴσων βάσεων ὄντα καὶ ἐν ταῖς"},
    "27v": {"a": 40, "b": 41,
            "first": "αὐταῖς παραλλήλοις ἐστίν. ἔστω ἴσα τρίγωνα τὰ ΑΒΓ,",
            "last": "ΑΒΓΔ παραλληλόγραμμον τοῦ ΒΕΓ τριγώνου. ἐπε-"},
    "28r": {"a": 41, "b": 42,
            "first": "-ζεύχθω γὰρ ἡ ΑΓ. ἴσον δή ἐστι",
            "last": "-λος ἤχθω ἡ ΓΗ· παραλλη-"},
    "28v": {"a": 42, "b": 43,
            "first": "-λόγραμμον ἄρα ἐστὶ τὸ ΖΕΓΗ. καὶ ἐπεὶ ἴση ἐστὶν ἡ ΒΕ τῇ ΕΓ",
            "last": "-μόν ἐστι τὸ ΕΘ, διάμετρος δὲ"},
    "29r": {"a": 43, "b": 44,
            "first": "αὐτοῦ ἐστιν ἡ ΑΚ, ἴσον ἐστὶ τὸ ΑΕΚ τρίγωνον τῷ ΑΘΚ τριγώ-",
            "last": "-ζεύχθω ἡ ΘΒ. καὶ ἐπεὶ"},
    "29v": {"a": 44, "b": 45,
            "first": "εἰς παραλλήλους τὰς ΑΘ, ΕΖ εὐθεῖα ἐνέπεσεν ἡ ΘΖ, αἱ",
            "last": "-γώνῳ ἴσον παραλληλόγραμμον τὸ ΖΘ ἐν τῇ ὑπὸ"},
    "30r": {"a": 45, "b": 45,
            "first": "ΘΚΖ γωνίᾳ, ἥ ἐστιν ἴση τῇ Ε· καὶ παραβεβλήσθω παρὰ",
            "last": "εἰσι· παραλληλό-"},
    "30v": {"a": 45, "b": 46,
            "first": "-γραμμον ἄρα ἐστὶ τὸ ΚΖΛΜ",
            "last": "-τίον πλευραί τε καὶ γωνίαι",
            "extra": "The page is badly rubbed; only parts of each line can be read, on an enlarged, contrast-stretched crop."},
    "31r": {"a": 46, "b": 47,
            "first": "ἴσαι ἀλλήλαις εἰσίν· ὀρθὴ ἄρα καὶ ἑκατέρα τῶν ἀπεναντίον",
            "last": "ὅλῃ τῇ ὑπὸ ΖΒΓ ἐστιν",
            "extra": "Later scholia fill the upper, outer and lower margins; the readings given are of the main text."},
    "31v": {"a": 47, "b": 48,
            "first": "ἴση. καὶ ἐπεὶ δύο αἱ ΔΒ, ΒΑ δυσὶ ταῖς ΒΖ, ΒΓ ἴσαι εἰσὶν ἑκατέρα",
            "last": "-πῶν τοῦ τριγώνου δύο πλευρῶν ὀρθή ἐστιν. τριγώνου"},
    "32r": {"a": 48, "b": 48,
            "first": "γὰρ τοῦ ΑΒΓ τὸ ἀπὸ μιᾶς τῆς ΒΓ πλευρᾶς τετράγωνον",
            "last": "-ρῶν ὀρθή ἐστιν· ὅπερ ἔδει δεῖξαι",
            "extra": "Under the last line a dotted rule closes the book, with a faint line of writing below it; Book 2 begins on the verso (fol. 32v), under the title 'Εὐκλείδου στοιχείων δεύτερον'."},
}

# ---------------------------------------------------------------------------
# Propositions: pages touched, numeral read in the margin (None = not made out),
# opening words read at the start, optional remark.
# ---------------------------------------------------------------------------
PROPS = {
    1: (["7v", "8r"], None, "ἐπὶ τῆς δοθείσης εὐθείας πεπερασμένης τρίγωνον ἰσόπλευρον συστήσασθαι", ""),
    2: (["8r", "8v"], "β", "πρὸς τῷ δοθέντι σημείῳ τῇ δοθείσῃ εὐθείᾳ ἴσην εὐθεῖαν θέσθαι", ""),
    3: (["8v", "9r"], "γ", "δύο δοθεισῶν εὐθειῶν ἀνίσων ἀπὸ τῆς μείζονος τῇ ἐλάσσονι ἴσην εὐθεῖαν ἀφελεῖν", ""),
    4: (["9r", "9v", "10r"], "δ", "ἐὰν δύο τρίγωνα τὰς δύο πλευρὰς ταῖς δυσὶ πλευραῖς ἴσας ἔχῃ ἑκατέραν ἑκατέρᾳ", ""),
    5: (["10r", "10v", "11r"], "ε", "τῶν ἰσοσκελῶν τριγώνων αἱ πρὸς τῇ βάσει γωνίαι ἴσαι ἀλλήλαις εἰσίν", ""),
    6: (["11r"], "ς", "ἐὰν τριγώνου αἱ δύο γωνίαι ἴσαι ἀλλήλαις ὦσιν",
        "Here the numeral stands in the right margin. The whole proposition is on this page."),
    7: (["11r", "11v"], "ζ", "ἐπὶ τῆς αὐτῆς εὐθείας δύο ταῖς αὐταῖς εὐθείαις ἄλλαι δύο εὐθεῖαι ἴσαι",
        "It starts on the last line of fol. 11r."),
    8: (["11v", "12r"], "η", "ἐὰν δύο τρίγωνα τὰς δύο πλευρὰς ταῖς δύο πλευραῖς ἴσας ἔχῃ ἑκατέραν ἑκατέρᾳ, ἔχῃ δὲ καὶ τὴν βάσιν τῇ βάσει ἴσην", ""),
    9: (["12v"], "θ", "τὴν δοθεῖσαν γωνίαν εὐθύγραμμον δίχα τεμεῖν",
        "It starts on the first line of the page; the numeral is faint, at the upper left. The whole proposition is on this page."),
    10: (["12v", "13r"], "ι", "τὴν δοθεῖσαν εὐθεῖαν πεπερασμένην δίχα τεμεῖν", ""),
    11: (["13r", "13v"], None, "τῇ δοθείσῃ εὐθείᾳ ἀπὸ τοῦ πρὸς αὐτῇ δοθέντος σημείου πρὸς ὀρθὰς γωνίας εὐθεῖαν γραμμὴν ἀγαγεῖν", ""),
    12: (["13v", "14r"], "ιβ", "ἐπὶ τὴν δοθεῖσαν εὐθεῖαν ἄπειρον ἀπὸ τοῦ δοθέντος σημείου, ὃ μή ἐστιν ἐπ' αὐτῆς", ""),
    13: (["14r", "14v"], "ιγ", "ὡς ἂν εὐθεῖα ἐπ' εὐθεῖαν σταθεῖσα γωνίας ποιῇ",
         "The page opens the enunciation with ὡς ἂν where Heiberg prints ἐὰν."),
    14: (["14v", "15r"], None, "ἐὰν πρός τινι εὐθείᾳ καὶ τῷ πρὸς αὐτῇ σημείῳ δύο εὐθεῖαι μὴ ἐπὶ τὰ αὐτὰ μέρη κείμεναι",
         "The change of hand falls inside this proposition: its beginning, down to 'αἱ ἄρα ὑπὸ', is on the later leaf fol. 14v, and it continues without a gap on fol. 15r, the first page in the hand of 888."),
    15: (["15r", "15v"], None, "ἐὰν δύο εὐθεῖαι τέμνωσιν ἀλλήλας, τὰς κατὰ κορυφὴν γωνίας ἴσας ἀλλήλαις ποιοῦσιν",
         "It starts on line 12 of fol. 15r. The porism that Heiberg prints in brackets after the proof stands on fol. 15v as a note in small uncial in the lower margin ('ἐκ δὴ τούτου φανερὸν ὅτι ἐὰν ὁσαιδηποτοῦν εὐθεῖαι τέμνωσιν ἀλλήλας ...', with ὁσαιδηποτοῦν where Heiberg prints δύο)."),
    16: (["15v", "16r"], "ις", "παντὸς τριγώνου μιᾶς τῶν πλευρῶν προσεκβληθείσης ἡ ἐκτὸς γωνία", ""),
    17: (["16r"], "ιζ", "παντὸς τριγώνου αἱ δύο γωνίαι δύο ὀρθῶν ἐλάσσονές εἰσι πάντῃ μεταλαμβανόμεναι",
         "The whole proposition is on this page."),
    18: (["16r", "16v"], "ιη", "παντὸς τριγώνου ἡ μείζων πλευρὰ τὴν μείζονα γωνίαν ὑποτείνει", ""),
    19: (["16v", "17r"], "ιθ", "παντὸς τριγώνου ὑπὸ τὴν μείζονα γωνίαν ἡ μείζων πλευρὰ ὑποτείνει", ""),
    20: (["17r"], "κ", "παντὸς τριγώνου αἱ δύο πλευραὶ τῆς λοιπῆς μείζονές εἰσι πάντῃ μεταλαμβανόμεναι",
         "It starts on line 3 of the page. The whole proposition is on this page."),
    21: (["17r", "17v", "18r"], "κα", "ἐὰν τριγώνου ἐπὶ μιᾶς τῶν πλευρῶν ἀπὸ τῶν περάτων δύο εὐθεῖαι ἐντὸς συσταθῶσιν", ""),
    22: (["18r", "18v"], "κβ", "ἐκ τριῶν εὐθειῶν, αἵ εἰσιν ἴσαι τρισὶ ταῖς δοθείσαις εὐθείαις, τρίγωνον συστήσασθαι",
         "The page has the clause 'διὰ τὸ καὶ παντὸς τριγώνου τὰς δύο πλευρὰς τῆς λοιπῆς μείζονας εἶναι πάντῃ μεταλαμβανομένας' in the enunciation."),
    23: (["18v", "19r"], "κγ", "πρὸς τῇ δοθείσῃ εὐθείᾳ καὶ τῷ πρὸς αὐτῇ σημείῳ τῇ δοθείσῃ γωνίᾳ εὐθυγράμμῳ ἴσην γωνίαν εὐθύγραμμον συστήσασθαι", ""),
    24: (["19r", "19v"], None, "ἐὰν δύο τρίγωνα τὰς δύο πλευρὰς ταῖς δυσὶ πλευραῖς ἴσας ἔχῃ ἑκατέραν ἑκατέρᾳ, τὴν δὲ γωνίαν τῆς γωνίας μείζονα ἔχῃ",
         "It starts near the top of fol. 19r, after the two lines that end Prop. 23."),
    25: (["19v", "20r"], "κε", "ἐὰν δύο τρίγωνα τὰς δύο πλευρὰς δυσὶ πλευραῖς ἴσας ἔχῃ ἑκατέραν ἑκατέρᾳ, τὴν δὲ βάσιν τῆς βάσεως μείζονα ἔχῃ", ""),
    26: (["20r", "20v", "21r"], "κς", "ἐὰν δύο τρίγωνα τὰς δύο γωνίας δυσὶ γωνίαις ἴσας ἔχῃ ἑκατέραν ἑκατέρᾳ καὶ μίαν πλευρὰν μιᾷ πλευρᾷ ἴσην",
         "On the first line of fol. 21r the page has the word order 'ἔστω, εἰ δυνατόν, μείζων ἡ ΒΓ' where Heiberg prints 'ἔστω μείζων, εἰ δυνατόν, ἡ ΒΓ'."),
    27: (["21r", "21v"], "κζ", "ἐὰν εἰς δύο εὐθείας εὐθεῖα ἐμπίπτουσα τὰς ἐναλλὰξ γωνίας",
         "It starts on the last line of the main text of fol. 21r."),
    28: (["21v", "22r"], "κη", "ἐὰν εἰς δύο εὐθείας εὐθεῖα ἐμπίπτουσα τὴν ἐκτὸς γωνίαν τῇ ἐντὸς καὶ ἀπεναντίον καὶ ἐπὶ τὰ αὐτὰ μέρη ἴσην ποιῇ", ""),
    29: (["22r", "22v", "23r"], "κθ", "ἡ εἰς τὰς παραλλήλους εὐθείας εὐθεῖα ἐμπίπτουσα τάς τε ἐναλλὰξ γωνίας ἴσας ἀλλήλαις ποιεῖ",
         "In the enunciation and again in the conclusion the page reads 'τῇ ἐντὸς καὶ ἀπεναντίον καὶ ἐπὶ τὰ αὐτὰ μέρη ἴσην', with the words καὶ ἐπὶ τὰ αὐτὰ μέρη, where Heiberg prints 'τῇ ἐντὸς καὶ ἀπεναντίον ἴσην'."),
    30: (["23r"], None, "αἱ τῇ αὐτῇ εὐθείᾳ παράλληλοι καὶ ἀλλήλαις εἰσὶ παράλληλοι",
         "It starts near the top of the page, straight after the end of Prop. 29, and its figure of three parallels cut by one line stands beside it. The whole proposition is on this page."),
    31: (["23r", "23v"], None, "διὰ τοῦ δοθέντος σημείου τῇ δοθείσῃ εὐθείᾳ παράλληλον εὐθεῖαν γραμμὴν ἀγαγεῖν", ""),
    32: (["23v", "24r"], "λβ", "παντὸς τριγώνου μιᾶς τῶν πλευρῶν προσεκβληθείσης ἡ ἐκτὸς γωνία δυσὶ ταῖς ἐντὸς καὶ ἀπεναντίον ἴση ἐστίν",
         "At the page turn the page reads 'ὅλη ἄρα ἡ ὑπὸ ΑΓΔ ἐκτὸς γωνία ἴση ἐστὶ', with the word ἐκτὸς, where Heiberg prints 'ὅλη ἄρα ἡ ὑπὸ ΑΓΔ γωνία ἴση ἐστὶ'."),
    33: (["24r", "24v"], "λγ", "αἱ τὰς ἴσας τε καὶ παραλλήλους ἐπὶ τὰ αὐτὰ μέρη ἐπιζευγνύουσαι εὐθεῖαι", ""),
    34: (["24v", "25r"], "λδ", "τῶν παραλληλογράμμων χωρίων αἱ ἀπεναντίον πλευραί τε καὶ γωνίαι ἴσαι ἀλλήλαις εἰσίν", ""),
    35: (["25r", "25v"], "λε", "τὰ παραλληλόγραμμα τὰ ἐπὶ τῆς αὐτῆς βάσεως ὄντα καὶ ἐν ταῖς αὐταῖς παραλλήλοις ἴσα ἀλλήλοις ἐστίν", ""),
    36: (["25v", "26r"], "λς", "τὰ παραλληλόγραμμα τὰ ἐπὶ ἴσων βάσεων ὄντα καὶ ἐν ταῖς αὐταῖς παραλλήλοις ἴσα ἀλλήλοις ἐστίν", ""),
    37: (["26r", "26v"], "λζ", "τὰ τρίγωνα τὰ ἐπὶ τῆς αὐτῆς βάσεως ὄντα καὶ ἐν ταῖς αὐταῖς παραλλήλοις ἴσα ἀλλήλοις ἐστίν", ""),
    38: (["26v", "27r"], "λη", "τὰ τρίγωνα τὰ ἐπὶ ἴσων βάσεων ὄντα καὶ ἐν ταῖς αὐταῖς παραλλήλοις ἴσα ἀλλήλοις ἐστίν", ""),
    39: (["27r"], "λθ", "τὰ ἴσα τρίγωνα τὰ ἐπὶ τῆς αὐτῆς βάσεως ὄντα καὶ ἐν ταῖς αὐταῖς παραλλήλοις ἐστίν",
         "The enunciation was read on the page without the words καὶ ἐπὶ τὰ αὐτὰ μέρη that Heiberg prints. The whole proposition is on this page."),
    40: (["27r", "27v"], "μ", "τὰ ἴσα τρίγωνα τὰ ἐπὶ ἴσων βάσεων ὄντα καὶ ἐν ταῖς αὐταῖς παραλλήλοις ἐστίν",
         "It starts on the last line of fol. 27r. The enunciation was read on the page without the words καὶ ἐπὶ τὰ αὐτὰ μέρη that Heiberg prints."),
    41: (["27v", "28r"], "μα", "ἐὰν παραλληλόγραμμον τριγώνῳ βάσιν τε ἔχῃ τὴν αὐτὴν καὶ ἐν ταῖς αὐταῖς παραλλήλοις ᾖ", ""),
    42: (["28r", "28v"], "μβ", "τῷ δοθέντι τριγώνῳ ἴσον παραλληλόγραμμον συστήσασθαι ἐν τῇ δοθείσῃ γωνίᾳ εὐθυγράμμῳ", ""),
    43: (["28v", "29r"], "μγ", "παντὸς παραλληλογράμμου τῶν περὶ τὴν διάμετρον παραλληλογράμμων τὰ παραπληρώματα ἴσα ἀλλήλοις ἐστίν", ""),
    44: (["29r", "29v"], "μδ", "παρὰ τὴν δοθεῖσαν εὐθεῖαν τῷ δοθέντι τριγώνῳ ἴσον παραλληλόγραμμον παραβαλεῖν ἐν τῇ δοθείσῃ γωνίᾳ εὐθυγράμμῳ", ""),
    45: (["29v", "30r", "30v"], "με", "τῷ δοθέντι εὐθυγράμμῳ ἴσον παραλληλόγραμμον συστήσασθαι ἐν τῇ δοθείσῃ γωνίᾳ εὐθυγράμμῳ", ""),
    46: (["30v", "31r"], "μς", "ἀπὸ τῆς δοθείσης εὐθείας τετράγωνον ἀναγράψαι",
         "Fol. 30v is badly rubbed; of the enunciation 'ἀπὸ τῆς δοθείσης εὐθείας τε[τράγωνον ἀνα]γράψαι' the letters in square brackets could not be read."),
    47: (["31r", "31v"], "μζ", "ἐν τοῖς ὀρθογωνίοις τριγώνοις τὸ ἀπὸ τῆς τὴν ὀρθὴν γωνίαν ὑποτεινούσης πλευρᾶς τετράγωνον ἴσον ἐστὶ τοῖς ἀπὸ τῶν τὴν ὀρθὴν γωνίαν περιεχουσῶν πλευρῶν τετραγώνοις",
         "The figure of the three squares stands beside the text on fol. 31r and again in the outer margin of fol. 31v. At the top of fol. 31v the page reads 'καὶ ἐπεὶ δύο αἱ ΔΒ, ΒΑ δυσὶ ταῖς ΒΖ, ΒΓ ἴσαι εἰσὶν ἑκατέρα ἑκατέρᾳ', shorter than Heiberg's 'καὶ ἐπεὶ ἴση ἐστὶν ἡ μὲν ΔΒ τῇ ΒΓ, ἡ δὲ ΖΒ τῇ ΒΑ, δύο δὴ αἱ ΔΒ, ΒΑ δύο ταῖς ΖΒ, ΒΓ ἴσαι εἰσὶν ἑκατέρα ἑκατέρᾳ'."),
    48: (["31v", "32r"], "μη", "ἐὰν τριγώνου τὸ ἀπὸ μιᾶς τῶν πλευρῶν τετράγωνον ἴσον ᾖ τοῖς ἀπὸ τῶν λοιπῶν τοῦ τριγώνου δύο πλευρῶν τετραγώνοις",
         "Book 1 ends with this proposition on fol. 32r."),
}

# English of the four Common Notions that Heath does not print in his text
# (Heiberg's numbers), from Heath's notes in the same volume (1908).
HEATH_NOTES_CN = {
    "4": ("If equals be added to unequals, the wholes are unequal.", "p. 223"),
    "5": ("Things which are double of the same thing are equal to one another.", "p. 223"),
    "6": ("Things which are halves of the same thing are equal to one another.", "p. 223"),
    "9": ("Two straight lines do not enclose (or contain) a space.", "p. 232"),
}

# Slips of the Perseus digital text, corrected against the printed book.
# (language, kind, number, wrong, right, authority)
FIXES = [
    ("eng", "prop", "15",
     "they will make the angles at the point of section equal to four right angles.",
     "they will make the angles at the point of section equal to four right angles.]",
     "Heath 1908, vol. 1, p. 278, closes the bracket opened at '[Porism.' (checked in the archive.org scan)"),
]

# Addendum rule 11: text of the edition that is absent on the photographed page
# is taken out of both columns. (kind, number, Greek to cut, English to cut)
OMIT = [
    ("def", "18",
     "κέντρον δὲ τοῦ ἡμικυκλίου τὸ αὐτό, ὃ καὶ τοῦ κύκλου ἐστίν.",
     "And the centre of the semicircle is the same as that of the circle."),
]


# ---------------------------------------------------------------------------
# Downloads
# ---------------------------------------------------------------------------
def fetch(url, accept=None, tries=3):
    last = None
    for i in range(tries):
        try:
            headers = {"User-Agent": UA}
            if accept:
                headers["Accept"] = accept
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=180) as r:
                data = r.read()
            time.sleep(1.1)
            return data
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(4 * (i + 1))
    raise last


def ensure_sources():
    (SRC / "iiif").mkdir(parents=True, exist_ok=True)
    if not MANIFEST.exists():
        MANIFEST.write_bytes(fetch(MANIFEST_URL))
    for name in (GRC, ENG):
        p = SRC / name
        if not p.exists():
            try:
                p.write_bytes(fetch(PERSEUS_RAW + name))
            except Exception:  # noqa: BLE001
                p.write_bytes(fetch(PERSEUS_API + name, accept="application/vnd.github.raw"))
    if not HEATH_TXT.exists():
        HEATH_TXT.write_bytes(fetch(f"https://archive.org/download/{HEATH_IA}/{HEATH_IA}_djvu.txt"))


def canvases():
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    out = {}
    for c in m["sequences"][0]["canvases"]:
        out[c["label"]] = {
            "service": c["images"][0]["resource"]["service"]["@id"],
            "uuid": c["@id"].rstrip("/").split("/")[-1].replace(".json", ""),
        }
    return out


def scan_name(fol):
    return f"dorville301-f{int(fol[:-1]):02d}{fol[-1]}.jpg"


def get_scan(fol, cv, force=False):
    out = SCAN_DIR / scan_name(fol)
    if out.exists() and not force:
        return out
    label, (x, y, w, h) = REGIONS[fol]
    url = f"{cv[label]['service']}/{x},{y},{w},{h}/,2000/0/default.jpg"
    im = Image.open(io.BytesIO(fetch(url))).convert("RGB")
    assert max(im.size) <= 2000, im.size
    im.save(out, quality=82, optimize=True)
    return out


# ---------------------------------------------------------------------------
# Perseus TEI
# ---------------------------------------------------------------------------
DROP = {"note", "head", "pb", "figure", "lb", "bibl"}


def render(el, buf):
    tag = el.tag.replace(TEI, "")
    if tag in DROP:
        return
    if tag == "label" and el.get("resp") == "perseus":
        return
    if tag == "del":
        buf.append("[")
    if el.text:
        buf.append(el.text)
    for ch in el:
        render(ch, buf)
        if ch.tail:
            buf.append(ch.tail)
    if tag == "del":
        buf.append("]")


def clean(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.;·:?!\])])", r"\1", s)
    s = re.sub(r"([\[(])\s+", r"\1", s)
    return s


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def paras(div):
    out = []
    for p in div.findall(TEI + "p"):
        buf = []
        render(p, buf)
        t = clean("".join(buf))
        if t:
            out.append(t)
    # Heath brackets the whole of Prop. 40; his opening bracket stands before the
    # heading ("[Proposition 40."), which is not printed here, so it is put back
    # in front of the first paragraph.
    head = div.find(TEI + "head")
    if head is not None and "".join(head.itertext()).strip().startswith("[") and out:
        out[0] = "[" + out[0]
    return out


def book1(fname):
    top = ET.parse(SRC / fname).getroot().find(f".//{TEI}body/{TEI}div")
    b = [d for d in top.findall(TEI + "div") if d.get("subtype") == "book" and d.get("n") == "1"][0]
    out = {}
    for t in b.findall(TEI + "div"):
        out[t.get("n")] = {d.get("n"): paras(d) for d in t.findall(TEI + "div")}
    return out


def load_texts():
    g, e = book1(GRC), book1(ENG)
    # Perseus keeps Prop. 30 inside the Greek div of Prop. 29: split at its enunciation.
    assert "30" not in g["prop"], "Perseus Greek now has a div for Prop. 30; remove the split"
    p29 = g["prop"]["29"]
    cut = [i for i, t in enumerate(p29) if t.startswith("αἱ τῇ αὐτῇ εὐθείᾳ παράλληλοι")]
    assert len(cut) == 1 and cut[0] > 0, cut
    g["prop"]["29"], g["prop"]["30"] = p29[:cut[0]], p29[cut[0]:]
    assert g["prop"]["29"][-1].rstrip(" .").endswith("ὅπερ ἔδει δεῖξαι"), g["prop"]["29"][-1][-40:]
    # slips of the digital text
    for lang, kind, n, wrong, right, _why in FIXES:
        d = e if lang == "eng" else g
        hits = [i for i, t in enumerate(d[kind][n]) if t.endswith(wrong)]
        assert len(hits) == 1, ("FIXES text not found", kind, n)
        d[kind][n][hits[0]] = d[kind][n][hits[0]][:-len(wrong)] + right
    # rule 11 cuts
    for kind, n, gk, en in OMIT:
        gj, ej = " ".join(g[kind][n]), " ".join(e[kind][n])
        assert gk in gj and en in ej, ("OMIT text not found", kind, n)
        g[kind][n] = [clean(gj.replace(gk, ""))]
        e[kind][n] = [clean(ej.replace(en, ""))]
    assert [str(i) for i in range(1, 49)] == sorted(g["prop"], key=int) == sorted(e["prop"], key=int)
    assert len(g["def"]) == len(e["def"]) == 23 and len(g["post"]) == len(e["post"]) == 5
    assert sorted(g["comm_not"], key=int) == [str(i) for i in range(1, 10)]
    assert sorted(e["comm_not"], key=int) == ["1", "2", "3", "7", "8"]
    return g, e


def numbered(items):
    """items: [(number, [paragraphs])] -> '<sup>n</sup> text<br>...'"""
    return "<br>".join(f"<sup>{n}</sup> " + esc(" ".join(ps)) for n, ps in items)


def as_paragraphs(ps):
    return "".join(f"<p>{esc(p)}</p>" for p in ps)


# ---------------------------------------------------------------------------
# Notes
# ---------------------------------------------------------------------------
def hand(fol):
    return "later replacement leaf, 13th c. hand" if fol in LATER_HAND else "hand of 888"


def page_note(fol, cv):
    p = PAGES[fol]
    s = f"Fol. {fol} ({hand(fol)}): first line read as '{p['first']}', last line as '{p['last']}'."
    if p.get("extra"):
        s += " " + p["extra"]
    return s + " Viewer: " + VIEWER.format(uuid=cv[REGIONS[fol][0]]["uuid"])


def sec_key(x):
    order = {"def": -3, "post": -2, "cn": -1}
    return order.get(x, x)


def check_tables():
    """The page table and the proposition table must agree with each other."""
    for n, (pages, _num, _open, _extra) in PROPS.items():
        for f in FOLIOS:
            a, b = sec_key(PAGES[f]["a"]), sec_key(PAGES[f]["b"])
            touches = a <= n <= b
            assert touches == (f in pages), (n, f, "PAGES and PROPS disagree")
        idx = [FOLIOS.index(f) for f in pages]
        assert idx == list(range(idx[0], idx[0] + len(idx))), (n, "pages not consecutive")
    for a, b in zip(FOLIOS, FOLIOS[1:]):
        assert sec_key(PAGES[a]["b"]) <= sec_key(PAGES[b]["a"]) <= sec_key(PAGES[a]["b"]) + 1, (a, b)


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("ς", "σ")
    return re.sub(r"[^α-ω]", "", s)


def check_readings(g):
    """Compare each stored reading with Heiberg's text of the section it is assigned to."""
    def text_of(k):
        if k == "def":
            return " ".join(" ".join(v) for v in g["def"].values())
        if k == "post":
            return " ".join(" ".join(v) for v in g["post"].values())
        if k == "cn":
            return " ".join(" ".join(v) for v in g["comm_not"].values())
        return " ".join(g["prop"][str(k)])

    def score(reading, k):
        r, t = norm(reading), norm(text_of(k))
        if r in t:
            return 1.0
        best = 0.0
        step = max(1, len(r) // 6)
        for i in range(0, max(1, len(t) - len(r) + 1), step):
            best = max(best, difflib.SequenceMatcher(None, r, t[i:i + len(r) + 6], autojunk=False).ratio())
        return best

    low = 0
    for f in FOLIOS:
        p = PAGES[f]
        for which, k in (("first", p["a"]), ("last", p["b"])):
            sc = score(p[which], k)
            if sc < 0.9:
                low += 1
                print(f"  fol. {f} {which} line vs {k}: match {sc:.2f}")
    for n, (pages, _num, opening, _extra) in PROPS.items():
        sc = score(opening, n)
        if sc < 0.9:
            low += 1
            print(f"  Prop. {n} opening words: match {sc:.2f}")
    print(f"readings checked: {2 * len(FOLIOS) + len(PROPS)}; below 0.90: {low}")


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
INTRO = (
    "<p>Book 1 of Euclid's <em>Elements</em>, written at Alexandria about 300 BCE, sets out the foundations of plane geometry: "
    "23 definitions, five postulates (the fifth is the parallel postulate), the common notions, and 48 propositions that run from "
    "the construction of an equilateral triangle (Prop. 1) to the theorem of Pythagoras and its converse (Props. 47 and 48).</p>\n\n"
    "<p>The pages shown are from Oxford, Bodleian Library, MS. D'Orville 301, the oldest manuscript of Euclid that carries a date. "
    "Its scribe, Stephanos the clerk, finished it in the year 888, and it was bought by Arethas of Patrae, later archbishop of Caesarea, "
    "who wrote many of the notes in small capital letters in its margins. Editors cite it as B. Book 1 fills fol. 6r to fol. 32r, "
    "53 pages, all of which are shown here; Book 2 begins on fol. 32v.</p>\n\n"
    "<p><strong>Two hands.</strong> The first leaves of the book were lost in the Middle Ages and replaced. Folios 6 to 14, which carry the "
    "definitions, postulates, common notions and Props. 1 to 13 with the first lines of Prop. 14, are replacement leaves in a larger, "
    "later hand, dated to the 13th century by Heiberg and Heath (Heath 1908, vol. 1, pp. 47-48). The writing of 888 begins on fol. 15r, "
    "in the middle of Prop. 14, and carries the rest of the book. Each section's note says which kind of page it is on.</p>\n\n"
    "<p><strong>How the pages were matched.</strong> Every page was read on the photograph. For each page the first and last lines are recorded, "
    "and for each proposition the Greek numeral in the margin (where it can still be made out) and the opening words. A proposition that "
    "runs over a page turn shows every page it touches. The diagrams on the pages are the manuscript's own.</p>\n\n"
    "<p><strong>Text.</strong> The Greek is Heiberg's critical edition (1883) and the English is Heath's translation of it (1908), so the "
    "manuscript, which has the text as revised by Theon of Alexandria, differs from the printed Greek in small ways. Those seen while "
    "reading the pages are given in the notes: for example the page has all nine common notions (Heath's translation prints five; his English "
    "for the other four comes from his notes), Prop. 13 opens with <em>hos an</em> for <em>ean</em>, and Props. 39 and 40 lack the words "
    "\"and on the same side\". One sentence of Heiberg's Definition 18 (\"And the centre of the semicircle is the same as that of the circle\") "
    "is absent on fol. 6v and is therefore left out of both columns; in its place the page has a definition of a segment of a circle that "
    "Heiberg does not print in Book 1.</p>"
)


def build(force=False):
    ensure_sources()
    cv = canvases()
    check_tables()
    g, e = load_texts()
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    files = {}
    for f in FOLIOS:
        files[f] = get_scan(f, cv, force)
    keep = {p.name for p in files.values()}
    for p in SCAN_DIR.glob("*.jpg"):
        if p.name not in keep:
            p.unlink()
            print(f"removed unused scan {p.name}")

    def pages_block(pages):
        return " ".join(page_note(f, cv) for f in pages)

    tail = (" Read on the images. The Greek shown is Heiberg's critical text and the English is Heath's translation of it; "
            "the copyist's wording differs from the printed Greek in small details.")
    sections = []

    # Definitions
    d_pages = ["6r", "6v", "7r"]
    sections.append({
        "section": "Definitions",
        "original_ref": f"Euclid, Elements 1, Definitions 1-23; {SHORT} fol. 6r, 6v, 7r",
        "original_text": numbered([(n, g["def"][n]) for n in sorted(g["def"], key=int)]),
        "text": numbered([(n, e["def"][n]) for n in sorted(e["def"], key=int)]),
        "scan_pages": [f"{KEY}/{files[f].name}" for f in d_pages],
        "scan_note": (
            "Definitions 1-16 are on fol. 6r, under the title; 17, 18 and the opening of 19 (down to 'πολύπλευρα δὲ') on fol. 6v; "
            "the end of 19 and 20-23 on fol. 7r, above the heading of the postulates. "
            "All three pages are replacement leaves in the later hand. Differences from Heiberg's text read on the pages: "
            "Def. 15 has the words 'ἣ καλεῖται περιφέρεια' and 'πρὸς τὴν τοῦ κύκλου περιφέρειαν', which Heiberg prints in square brackets; "
            "Def. 18 on fol. 6v ends 'ὑπ' αὐτοῦ τοῦ κύκλου περιφερείας' where Heiberg prints 'ὑπ' αὐτῆς περιφερείας'; "
            "after Def. 18 fol. 6v has an extra definition, 'τμῆμα κύκλου ἐστὶ τὸ περιεχόμενον σχῆμα ὑπό τε εὐθείας καὶ κύκλου περιφερείας, ἤτοι μείζονος ἢ ἐλάττονος ἡμικυκλίου' "
            "(a segment of a circle), which is not part of Heiberg's Book 1 and is not printed here; "
            "the second sentence of Heiberg's Def. 18 ('κέντρον δὲ τοῦ ἡμικυκλίου τὸ αὐτό, ὃ καὶ τοῦ κύκλου ἐστίν', Heath: 'And the centre of the semicircle is the same as that of the circle') "
            "is absent on fol. 6v and has been left out of both the Greek and the English; "
            "in Def. 21 on fol. 7r the words 'τὸ ἔχον ἀμβλεῖαν γωνίαν, ὀξυγώνιον δὲ', passed over in the line, are added in the margin. "
            + pages_block(d_pages) + tail),
    })
    # Postulates
    p_pages = ["7r", "7v"]
    sections.append({
        "section": "Postulates",
        "original_ref": f"Euclid, Elements 1, Postulates 1-5; {SHORT} fol. 7r, 7v",
        "original_text": numbered([(n, g["post"][n]) for n in sorted(g["post"], key=int)]),
        "text": numbered([(n, e["post"][n]) for n in sorted(e["post"], key=int)]),
        "scan_pages": [f"{KEY}/{files[f].name}" for f in p_pages],
        "scan_note": (
            "On fol. 7r, below the definitions, the heading 'αἰτήματά ἐστι πέντε' ('the postulates are five') is followed by Postulates 1 and 2 "
            "and the opening of 3, numbered α, β, γ; the page ends 'γ καὶ παντὶ κέντρῳ καὶ'. Fol. 7v opens with the end of Postulate 3 "
            "('διαστήματι κύκλον γράφεσθαι') and has Postulates 4 and 5 (δ, ε) above the heading of the common notions. "
            "Both pages are replacement leaves in the later hand. "
            + pages_block(p_pages) + tail),
    })
    # Common notions
    cn_g = [(n, g["comm_not"][n]) for n in sorted(g["comm_not"], key=int)]
    cn_e = []
    for n in sorted(g["comm_not"], key=int):
        if n in e["comm_not"]:
            cn_e.append((n, e["comm_not"][n]))
        else:
            text = HEATH_NOTES_CN[n][0]
            bracketed = " ".join(g["comm_not"][n]).startswith("[")
            cn_e.append((n, [f"[{text}]" if bracketed else text]))
    sections.append({
        "section": "Common Notions",
        "original_ref": f"Euclid, Elements 1, Common Notions 1-9 (Heiberg's numbering); {SHORT} fol. 7v",
        "original_text": numbered(cn_g),
        "text": numbered(cn_e),
        "scan_pages": [f"{KEY}/{files['7v'].name}"],
        "scan_note": (
            "On fol. 7v, under the heading 'κοιναὶ ἔννοιαι αἵδε', the page has all nine common notions in the order of Heiberg's numbers 1-9, "
            "followed on the same page by the opening of Prop. 1. Heiberg prints 4, 5 and 6 in square brackets as later additions. "
            "Heath's translation prints five common notions (Heiberg's 1, 2, 3, 7 and 8, which Heath numbers 1 to 5); the English of 4, 5, 6 and 9 "
            "is Heath's own, taken from his notes in the same volume (1908, vol. 1, p. 223 for 4-6 and p. 232 for 9). The numbers shown are Heiberg's in both columns. "
            "The page is a replacement leaf in the later hand. "
            + page_note("7v", cv) + tail),
    })
    # Propositions
    for n in range(1, 49):
        pages, num, opening, extra = PROPS[n]
        start = pages[0]
        if num:
            s = f"Prop. {n} starts on fol. {start}: the numeral {num} was read in the margin beside its opening words, read as '{opening}'."
        else:
            s = (f"Prop. {n} starts on fol. {start}: its opening words were read as '{opening}'; "
                 "the numeral in the margin could not be made out.")
        if len(pages) == 2:
            s += f" It runs over the page turn and ends on fol. {pages[1]}."
        elif len(pages) == 3:
            s += f" It runs on through fol. {pages[1]} and ends on fol. {pages[2]}."
        if extra:
            s += " " + extra
        s += " " + pages_block(pages) + tail
        sections.append({
            "section": f"Proposition {n}",
            "original_ref": f"Euclid, Elements 1.{n}; {SHORT} fol. " + ", ".join(pages),
            "original_text": as_paragraphs(g["prop"][str(n)]),
            "text": as_paragraphs(e["prop"][str(n)]),
            "scan_pages": [f"{KEY}/{files[f].name}" for f in pages],
            "scan_note": s,
        })

    for s in sections:
        assert s["original_text"].strip() and s["text"].strip(), s["section"]
    tid = PREFIX + SLUG
    title = "Euclid, Elements, Book 1: definitions, postulates, common notions and Propositions 1-48"
    desc = ("The whole of Book 1 of Euclid's Elements, from the definition of a point to the theorem of Pythagoras and its converse, "
            "shown page by page on the oldest dated manuscript of Euclid (Oxford, Bodleian Library, MS. D'Orville 301, written in 888), "
            "with Heiberg's Greek and Heath's English.")
    source = (f"{SHELFMARK}, fol. 6r-32r ({HOLDER}) + Heiberg Greek (Perseus) + T. L. Heath English, 1908 (Perseus)")
    entry = {
        "id": tid, "slug": tid, "title": title,
        "language": "Greek (Heiberg) / English (T. L. Heath, 1908)",
        "source": source,
        "description": desc,
        "introduction": INTRO,
        "translator_notes": [
            "Greek: J. L. Heiberg, Euclidis Opera Omnia, vol. 1 (Leipzig: Teubner, 1883), Perseus digital text. Square brackets mark words that Heiberg brackets as later additions. The letters that name points and lines are printed as in the edition.",
            "English: Sir Thomas L. Heath, The Thirteen Books of Euclid's Elements, vol. 1 (Cambridge University Press, 1908), Perseus digital text. Square brackets are Heath's own (references to earlier propositions, and words he brackets with Heiberg). Heath's footnotes and the section labels added by Perseus are left out.",
            "Common Notions: the numbers are Heiberg's (1-9). Heath prints 1, 2, 3, 7 and 8 in his text; the English of 4, 5, 6 and 9 is from his notes on pp. 223 and 232 of the same volume.",
            "Definition 18: the sentence on the centre of the semicircle, which the manuscript page lacks, is left out of both columns.",
            "Prop. 15: the bracketed porism stands on the manuscript page as a marginal note in small uncial.",
            "Prop. 40: Heath prints the whole proposition in square brackets, as an early interpolation; Heiberg's edition of 1883 does not bracket it, and the manuscript has it.",
        ],
        "translation": sections,
        "verification": {
            "scan_source": f"{HOLDER}: {OBJECT} (fol. 6r-32r, each page cut from the photograph of its opening)",
            "scan_license": LICENSE,
            "scan_manuscript": MS_DESC,
            "scan_mapping": ("Every page read on the image: first and last line of each page and, for each proposition, the numeral in the margin "
                             "and the opening words (recorded in each scan_note). Folios 6-14 identified as later replacement leaves on the images "
                             "and from Heath 1908, vol. 1, pp. 47-48. No page was placed by counting or by text length."),
            "scan_mapping_urls": [MANIFEST_URL, HEATH_URL] + [VIEWER.format(uuid=cv[lab]["uuid"]) for lab in dict.fromkeys(REGIONS[f][0] for f in FOLIOS)],
            "scan_local_paths": [f"{KEY}/{files[f].name}" for f in FOLIOS],
            "original_text_source": f"J. L. Heiberg, Euclidis Opera Omnia vol. 1 (Teubner, 1883), Perseus canonical-greekLit tlg1799.tlg001.perseus-grc2 ({PERSEUS_GH})",
            "original_text_license": "edition public domain; Perseus digital text CC BY-SA 4.0",
            "translation_source": (f"T. L. Heath, The Thirteen Books of Euclid's Elements, vol. 1 (Cambridge, 1908), Perseus canonical-greekLit "
                                   f"tlg1799.tlg001.perseus-eng2 ({PERSEUS_GH}); Common Notions 4, 5, 6, 9 from Heath's notes, pp. 223 and 232 ({HEATH_URL})"),
            "translation_license": "public domain in the US (published 1908); Perseus digital text CC BY-SA 4.0",
            "translator": "T. L. Heath (1908)",
            "verified_date": TODAY,
        },
    }
    PUB_DIR.mkdir(parents=True, exist_ok=True)
    (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
    row = {
        "id": tid, "slug": tid, "order": 1, "title": title, "author_id": "euclid",
        "language": "Greek", "era": "Hellenistic", "tradition": "greek", "category": "philosophy",
        "date_approx": "c. 300 BCE (composition); manuscript 888 AD, with 13th-century replacement leaves",
        "century": -3, "source": source, "description": desc,
        "themes": ["euclid", "elements", "geometry", "mathematics", "pythagorean-theorem", "parallel-postulate", "greek", "verified"],
        "is_first_translation": False, "status": "published",
        "scans": {"pages": [{"file": f"{KEY}/{files[f].name}",
                             "caption": f"{SHORT} fol. {f}" + (" (later leaf)" if f in LATER_HAND else "")} for f in FOLIOS]},
    }
    coll = {
        "collection": {
            "key": KEY,
            "prefix": PREFIX,
            "label": "Euclid: Elements, Book 1",
            "group": "Greece",
            "date_sort": -300,
            "author_name": "Euclid (fl. c. 300 BCE); Bodleian MS. D'Orville 301, written 888 AD",
            "source_url": OBJECT,
            "critical_edition": "Heiberg, Euclidis Opera Omnia vol. 1 (1883), via Perseus",
            "translator_name": "T. L. Heath (1908)",
            "original_lang_label": "Greek · Heiberg",
            "original_lang_code": "grc",
            "edition_label": "",
            "search_terms": "euclid elements book 1 geometry definitions postulates common notions axioms parallel postulate pythagoras pythagorean theorem pons asinorum d'orville 301 arethas stephanos heath heiberg",
            "description": ("Book 1 of Euclid's Elements complete, the definitions, postulates, common notions and all 48 propositions, "
                            "each shown on the pages of the oldest dated manuscript of Euclid (Bodleian MS. D'Orville 301, 888 AD)."),
        },
        "texts": [row],
        "authors": [
            {"id": "euclid", "name": "Euclid", "dates": "fl. c. 300 BCE", "century": -3, "era": "Hellenistic",
             "tradition": "greek", "language": "Greek",
             "bio": "Greek mathematician who taught at Alexandria under Ptolemy I and wrote the Elements, the thirteen books that shaped the teaching of geometry for more than two thousand years."},
        ],
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    go = sum(len(re.sub(r"<[^>]+>", "", s["original_text"])) for s in sections)
    en = sum(len(re.sub(r"<[^>]+>", "", s["text"])) for s in sections)
    print(f"wrote {tid}: {len(sections)} sections, {len(FOLIOS)} page images, Greek {go} chars, English {en} chars")
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="re-download the page images")
    ap.add_argument("--check-readings", action="store_true", help="compare the stored page readings with Heiberg's text")
    args = ap.parse_args()
    g = build(args.force)
    if args.check_readings:
        check_readings(g)


if __name__ == "__main__":
    main()
