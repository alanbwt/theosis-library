#!/usr/bin/env python3
"""
import_polycarp.py -- Polycarp of Smyrna, Letter to the Philippians, and the Martyrdom of Polycarp,
each section linked to the manuscript page that carries it.

Chain of evidence
-----------------
1. SCAN (Phil., Greek)  Vatican, BAV, Vat. gr. 859, DigiVatLib IIIF
             https://digi.vatlib.it/iiif/MSS_Vat.gr.859/manifest.json ("Images Copyright Biblioteca
             Apostolica Vaticana"). Pinakes (diktyon 67490): Polycarp, Ep. ad Philippenses, fol. 195-198,
             end of the 12th century (before 1197). Every Greek manuscript of the letter breaks off at 9.2
             and runs on into the Letter of Barnabas (5.7); in this copy the break is at fol. 198r col. a
             line 17. Images 198-202: image 198 = fol. 194v | 195r, 199 = fol. 195v alone, 200 = fol. 196r
             alone, 201 = 196v | 197r, 202 = 197v | 198r (folio numbers 196, 197, 198 read on the rectos).
2. SCAN (Phil. 9 and 13, Greek in Eusebius)  Paris, BnF, grec 1431 (Eusebius, Historia ecclesiastica,
             11th c.), BnF IIIF ark:/12148/btv1b10722126s, image 83 = fol. 78v | 79r. Fol. 78v carries
             HE 3.36.13-15, which quotes Phil. 9.1-2 and 13.1-2 (diplai in the margin).
3. SCAN (Phil. 10-14, Latin)  Vatican, BAV, Reg. lat. 81 (9th c.), DigiVatLib IIIF, fol. 93r-95r
             (canvas labels give the folios; folio numbers 93, 94, 95 read on the rectos).
4. SCAN (Martyrdom)  Paris, BnF, grec 1452 (10th c.), BnF IIIF ark:/12148/btv1b11000020q (found through
             the Biblissima IIIF collections search). Catalogue: "(192 v°) Martyrium S. Polycarpi,
             Smyrnensis episcopi; (196 v°) Narratio de inventione capitis S. Joannis Baptistae". Image n
             shows fol. (n-6)v | (n-5)r (folio numbers 193-196 read on the rectos of images 198-201).
5. MAPPING   Read on the images (2026-11-12): the first and last words of every page were read and
             located in the text (tables V_PAGES, E_PAGES, L_PAGES, P_PAGES). A chapter section links to
             every page whose span overlaps it.
6. GREEK     Kirsopp Lake, The Apostolic Fathers I (1912; Philippians) and II (1913; Martyrdom),
             First1KGreek tlg1622.tlg001.1st1K-grc1 and tlg1484.tlg001.1st1K-grc1 (CC BY-SA 4.0).
             Proofread against Lake's printed pages (archive.org theapostolicfath00unknuoft leaves
             293-311, leaf = page + 11; apostolicfathers02lakeuoft leaves 321-353, leaf = page + 9): two
             Tesseract passes (grc) aligned word by word with the digital text; every word on which both
             passes agreed on a different reading, and every suspicious form (relative pronouns with a
             smooth breathing, words without accent), was looked up on the page image (PRINT_FIXES).
7. LATIN     Phil. 10-12, 13.2 (end) and 14 survive only in Latin. The digital text has the Latin in
             garbled Greek letters, so the Latin was transcribed from Lake's printed pages 294-300 and
             read against the page images (LATIN).
8. ENGLISH   J. B. Lightfoot, The Apostolic Fathers (1891, ed. J. R. Harmer), pp. 177-181 and 203-211.
             Base: the earlychristianwritings.com transcription (verse numbers, italics), which
             modernises Lightfoot's spelling and drops some punctuation. It was aligned with three OCR
             readings of the 1891 print (archive.org apostolicfathers00lighuoft and cu31924024254744);
             each difference was looked up on the page images and Lightfoot's printed wording restored
             (EN_FIXES), e.g. Savior -> Saviour, honor -> honour, Caesar -> Cæsar.

Usage: python3 scripts/import_polycarp.py [--force]
"""
import argparse
import html
import io
import json
import os
import re
import time
import urllib.request
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEY = "polycarp"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
CACHE = Path(os.environ.get("THEOSIS_CACHE", Path.home() / ".cache")) / f"theosis-{KEY}"
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (non-commercial research)"
TEI = "{http://www.tei-c.org/ns/1.0}"

VAT_MANIFEST = "https://digi.vatlib.it/iiif/MSS_Vat.gr.859/manifest.json"
VAT_VIEW = "https://digi.vatlib.it/view/MSS_Vat.gr.859"
VAT_IIIF = "https://digi.vatlib.it/iiifimage/MSS_Vat.gr.859/Vat.gr.859_{n:04d}.jp2/full/full/0/default.jpg"
PINAKES_859 = "https://pinakes.irht.cnrs.fr/notices/cote/67490/"
REG_MANIFEST = "https://digi.vatlib.it/iiif/MSS_Reg.lat.81/manifest.json"
REG_VIEW = "https://digi.vatlib.it/view/MSS_Reg.lat.81"
B1431 = "btv1b10722126s"
B1452 = "btv1b11000020q"
BNF_MANIFEST = "https://openapi.bnf.fr/iiif/presentation/v3/ark:/12148/{ark}/manifest.json"
BNF_IIIF = "https://openapi.bnf.fr/iiif/image/v3/ark:/12148/{ark}/f{n}/full/{w},/0/default.jpg"
GALLICA = "https://gallica.bnf.fr/ark:/12148/{ark}"
BNF_CAT_1452 = "http://archivesetmanuscrits.bnf.fr/ark:/12148/cc21552v"
BNF_CAT_1431 = "http://archivesetmanuscrits.bnf.fr/ark:/12148/cc21529x"
HELSINKI = "https://libraryguides.helsinki.fi/hulce_epistula_polycarpi/manuscripts"
GREEK = {"phil": SRC / "tlg1622.tlg001.1st1K-grc1.xml", "mart": SRC / "tlg1484.tlg001.1st1K-grc1.xml"}
GREEK_URL = {"phil": "https://github.com/OpenGreekAndLatin/First1KGreek/tree/master/data/tlg1622/tlg001",
             "mart": "https://github.com/OpenGreekAndLatin/First1KGreek/tree/master/data/tlg1484/tlg001"}
LAKE_PRINT = {"phil": "https://archive.org/details/theapostolicfath00unknuoft",
              "mart": "https://archive.org/details/apostolicfathers02lakeuoft"}
ECW = {"phil": "http://www.earlychristianwritings.com/text/polycarp-lightfoot.html",
       "mart": "http://www.earlychristianwritings.com/text/martyrdompolycarp-lightfoot.html"}
ECW_FILE = {"phil": SRC / "polycarp-lightfoot.html", "mart": SRC / "martyrdompolycarp-lightfoot.html"}
LF_PRINT = "https://archive.org/details/cu31924024254744"

# --- page tables: folio -> (image, side, (first chapter, last chapter), first words, last words) --------------
# chapter 0 = the address / inscription. Read on the images 2026-11-12.
V_PAGES = {   # Vat. gr. 859
    "195r": (198, "R", (0, 1), "col. a: end of Ignatius to the Romans; col. b: heading τοῦ ἁγίου Πολυκάρπου ἐπισκόπου Σμύρνης καὶ ἱερομάρτυρος πρὸς Φιλιππησίους ἐπιστολή, then Πολύκαρπος καὶ οἱ σὺν αὐτῷ πρεσβύτεροι (address)",
             "καὶ ὅτι ἡ βεβαία τῆς πίστεως ὑμῶν ῥίζα ἐξ ἀρχαίων (1.2)"),
    "195v": (199, "L", (1, 2), "καταγγελλομένη χρόνων, μέχρι νῦν διαμένει (1.2)", "μνημονεύοντες δὲ ὧν εἶπεν ὁ κύριος διδάσκων (2.3)"),
    "196r": (200, "R", (2, 4), "μὴ κρίνετε ἵνα μὴ κριθῆτε (2.3)", "ἐν τῇ δοθείσῃ αὐταῖς πίστει καὶ ἀγάπῃ (4.2)"),
    "196v": (201, "L", (4, 5), "καὶ ἁγνείᾳ, στεργούσας τοὺς ἑαυτῶν ἄνδρας (4.2)", "καλὸν γὰρ τὸ ἀνακόπτεσθαι ἀπὸ τῶν ἐπιθυ- (5.3)"),
    "197r": (201, "R", (5, 6), "-μιῶν τῶν ἐν τῷ κόσμῳ, ὅτι πᾶσα ἐπιθυμία κατὰ τοῦ πνεύματος στρατεύεται (5.3)", "καὶ τῶν ἐν ὑποκρίσει φερόντων τὸ ὄνομα (6.3)"),
    "197v": (202, "L", (6, 9), "τοῦ κυρίου, οἵτινες ἀποπλανῶσι κενοὺς ἀνθρώπους (6.3)", "ἐν τοῖς μακαρίοις Ἰγνατίῳ καὶ Ζωσίμῳ καὶ (9.1)"),
    "198r": (202, "R", (9, 9), "Ῥούφῳ, ἀλλὰ καὶ ἐν ἄλλοις τοῖς ἐξ ὑμῶν (9.1)",
             "col. a line 17 ἀλλὰ τὸν ὑπὲρ ἡμῶν ἀποθανόντα καὶ δι’ ἡμᾶς (9.2), after which the copy runs on without a break into the Letter of Barnabas 5.7 (τὸν λαὸν τὸν καινὸν ἑτοιμάζων)"),
}
E_PAGES = {   # Paris gr. 1431 (Eusebius, HE 3.36.13-15)
    "78v": (83, "L", (9, 13), "Καὶ ὁ Πολύκαρπος δὲ τούτων αὐτῶν μέμνηται ἐν τῇ φερομένῃ αὐτοῦ πρὸς Φιλιππησίους ἐπιστολῇ ... παρακαλῶ οὖν πάντας ὑμᾶς (Phil. 9.1)",
            "πᾶσαν οἰκοδομὴν τὴν εἰς τὸν κύριον ἡμῶν ἀνήκουσαν (Phil. 13.2), followed by Καὶ τὰ μὲν περὶ τὸν Ἰγνάτιον τοιαῦτα (end of the quotation, which is marked with diplai in the margin)"),
}
L_PAGES = {   # Reg. lat. 81
    "93r": ((9, 10), "vidistis non solum in beatissimis illis Ignatio scilicet et Zosimo et Rufo (9.1)", "Vae autem per quem nomen domini blasphe- (10.3)"),
    "93v": ((10, 11), "-matur. Sobrietatem ergo docete omnes (10.3)", "Sobrii ergo estote et (11.4)"),
    "94r": ((11, 12), "vos in hoc, et non sicut inimicos tales existimetis (11.4)", "qui resuscitavit eum a mortuis. Pro omnibus (12.2-3)"),
    "94v": ((12, 14), "sanctis orate. Orate etiam pro regibus (12.3)", "Conversatus est enim nobiscum inculpabiliter (14)"),
    "95r": ((14, 14), "credo quia et vobiscum similiter (14)", "cum omnibus vestris. Amen (14), then the red explicit of the letter and Jerome's notice on Polycarp (De viris illustribus 17), Polycarpus Iohannis apostoli discipulus"),
}
P_PAGES = {   # Paris gr. 1452
    "192v": (198, "L", (0, 2), "col. a: end of the Life of Polycarp, then the title in a frame Ἄθλησις τοῦ ὁσίου πατρὸς ἡμῶν Πολυκάρπου ἐπισκόπου γενομένου Σμύρνης τῆς κατὰ τὴν Ἀσίαν κειμένης, then Ἡ ἐκκλησία τοῦ θεοῦ ἡ παροικοῦσα Σμύρναν (inscription)",
             "col. b ends in 2.3 (τηρούμενα τοῖς ...)"),
    "193r": (198, "R", (2, 6), "...ἀγαθά, ἃ οὔτε οὖς ἤκουσεν οὔτε ὀφθαλμὸς εἶδεν (2.3)", "καὶ εὐθέως ἐπέστησαν οἱ ζητοῦντες αὐτὸν καὶ μὴ εὑρόν- (6.1)"),
    "193v": (199, "L", (6, 8), "-τες συνέλαβον παιδάρια δύο (6.1)", "ὁ δὲ τὰ μὲν πρῶτα οὐκ ἀπεκρίνατο αὐτοῖς· ἐπιμενόντων δὲ (8.2)"),
    "194r": (199, "R", (8, 11), "αὐτῶν ἔφη· οὐ μέλλω ποιεῖν ὃ συμβουλεύετέ μοι (8.2)", "ὁ δὲ εἶπεν· κάλει· ἀμετάθετος γὰρ ἡμῖν ἡ ἀπὸ τῶν (11.1)"),
    "194v": (200, "L", (11, 13), "κρειττόνων ἐπὶ τὰ χείρω μετάνοια (11.1)", "μελλόντων δὲ αὐτῶν καὶ προσηλοῦν, εἶπεν· ἄ- (13.3)"),
    "195r": (200, "R", (13, 16), "-φετέ με οὕτως· ὁ γὰρ δοὺς ὑπομεῖναι τὸ πῦρ (13.3)", "ὁ θαυμασιώτατος μάρτυς Πολύκαρπος, ἐν τοῖς καθ’ ἡμᾶς χρόνοις (16.2)"),
    "195v": (201, "L", (16, 19), "διδάσκαλος ἀποστολικὸς καὶ προφητικὸς γενόμενος (16.2)", "οὐ μόνον διδάσκαλος ἐπί- (19.1)"),
    "196r": (201, "R", (19, 22), "-σημος, ἀλλὰ καὶ μάρτυς ἔξοχος (19.1)", "ἵνα κἀμὲ συναγάγῃ ὁ κύριος Ἰησοῦς Χριστὸς μετὰ τῶν ἐκλεκτῶν αὐτοῦ εἰς τὴν ἐπουράνιον βασι- (22.3)"),
    "196v": (202, "L", (22, 22), "-λείαν αὐτοῦ· ᾧ ἡ δόξα σὺν τῷ πατρὶ καὶ ἁγίῳ πνεύματι εἰς τοὺς αἰῶνας τῶν αἰώνων. ἀμήν (22.3)",
             "after these three lines a framed title begins the next text (the finding of the head of John the Baptist)"),
}

# (work, chapter.section, digital text, printed text): checked on Lake's printed page
PRINT_FIXES = [
    ("phil", "2.1", "οὖ", "οὗ"),
    ("phil", "2.3", "αὑτῶν", "αὐτῶν"),
    ("phil", "13.1", "ὄν", "ὃν"),
    ("mart", "0.1", "ἐλεος,", "ἔλεος,"),
    ("mart", "14.2", "οἶς", "οἷς"),
]
PRINT_NOTES = {
    "phil": "Phil. 1.2: Lake's print has ἀμαρτιῶν with a smooth breathing; the digital text's ἁμαρτιῶν is kept.",
    "mart": "Inscription: Lake prints Ἰησου without an accent; kept as printed.",
}
# Lake's Latin (printed pp. 294-300), read against the page images
LATIN = {
    10: [("1", "In his ergo state et domini exemplar sequimini, firmi in fide et immutabiles, fraternitatis amatores, diligentes invicem, in veritate sociati, mansuetudine domini alterutri praestolantes, nullum despicientes."),
         ("2", "Cum possitis benefacere, nolite differre, quia eleëmosyna de morte liberat. Omnes vobis invicem subiecti estote, conversationem vestram irreprensibilem habentes in gentibus, ut ex bonis operibus vestris et vos laudem accipiatis et dominus in vobis non blasphemetur."),
         ("3", "Vae autem, per quem nomen domini blasphematur. Sobrietatem ergo docete omnes, in qua et vos conversamini.")],
    11: [("1", "Nimis contristatus sum pro Valente, qui presbyter factus est aliquando apud vos, quod sic ignoret is locum qui datus est ei. Moneo itaque ut abstineatis vos ab avaritia et sitis casti veraces. Abstinete vos ab omni malo."),
         ("2", "Qui autem non potest se in his gubernare, quomodo alii pronuntiat hoc? Si quis non se abstinuerit ab avaritia, ab idololatria coinquinabitur et tamquam inter gentes iudicabitur, qui ignorant iudicium domini. Aut nescimus, quia sancti mundum iudicabunt? sicut Paulus docet."),
         ("3", "Ego autem nihil tale sensi in vobis vel audivi, in quibus laboravit beatus Paulus, qui estis in principio epistulae eius. De vobis etenim gloriatur in omnibus ecclesiis, quae dominum solae tunc cognoverant; nos autem nondum cognoveramus."),
         ("4", "Valde ergo, fratres, contristor pro illo et pro coniuge eius, quibus det dominus paenitentiam veram. Sobrii ergo estote et vos in hoc; et non sicut inimicos tales existimetis, sed sicut passibilia membra et errantia eos revocate, ut omnium vestrum corpus salvetis. Hoc enim agentes vos ipsos aedificatis.")],
    12: [("1", "Confido enim vos bene exercitatos esse in sacris literis et nihil vos latet; mihi autem non est concessum. Modo, ut his scripturis dictum est, irascimini et nolite peccare, et sol non occidat super iracundiam vestram. Beatus, qui meminerit; quod ego credo esse in vobis."),
         ("2", "Deus autem et pater domini nostri Iesu Christi, et ipse sempiternus pontifex, dei filius Iesus Christus, aedificet vos in fide et veritate et in omni mansuetudine et sine iracundia et in patientia et in longanimitate et tolerantia et castitate; et det vobis sortem et partem inter sanctos suos et nobis vobiscum et omnibus, qui sunt sub caelo, qui credituri sunt in dominum nostrum et deum Iesum Christum et in ipsius patrem, qui resuscitavit eum a mortuis."),
         ("3", "Pro omnibus sanctis orate. Orate etiam pro regibus et potestatibus et principibus atque pro persequentibus et odientibus vos et pro inimicis crucis, ut fructus vester manifestus sit in omnibus, ut sitis in illo perfecti.")],
    14: [("1", "Haec vobis scripsi per Crescentem, quem in praesenti commendavi vobis et nunc commendo. Conversatus est enim nobiscum inculpabiliter; credo quia et vobiscum similiter. Sororem autem eius habebitis commendatam, cum venerit ad vos. Incolumes estote in domino Iesu Christo in gratia cum omnibus vestris. Amen.")],
}
LATIN_13_TAIL = "Et de ipso Ignatio et de his, qui cum eo sunt, quod certius agnoveritis, significate."

# (work, ECW verse, ECW text, Lightfoot 1891 printed text): each checked on the 1891 page images
EN_FIXES = [
    ("phil", "prologue:1", "our Savior", "our Saviour"),
    ("phil", "1:2", "the steadfast root", "the stedfast root"),
    ("phil", "2:1", "gave unto him glory", "gave unto Him glory"),
    ("phil", "4:1", "the armor of", "the armour of"),
    ("phil", "4:3", "God's altar", "God’s altar"),
    ("phil", "6:3", "from offenses", "from offences"),
    ("phil", "7:1", "the firstborn of", "the first-born of"),
    ("phil", "7:2", "The Spirit is", "The spirit is"),
    ("phil", "8:2", "His name's sake", "His name’s sake"),
    ("phil", "9:1", "to practice all", "to practise all"),
    ("phil", "10:2", "unblamable", "unblameable"),
    ("phil", "10:2", "the gentiles, that your good", "the Gentiles, that from your good"),
    ("phil", "10:3", "the Lord be blasphemed", "the Lord is blasphemed"),
    ("phil", "11:2", "the judgment of the Lord, Nay", "the judgment of the Lord. Nay"),
    ("phil", "11:4", "such as enemies\x02 but", "such as enemies,\x02 but"),
    ("phil", "12:2", "High-priest Himself the [Son of God", "High-priest Himself, the [Son of] God"),
    ("phil", "12:2", "that raised him from", "that raised Him from"),
    ("phil", "12:3", "and princes and \x01for them", "and princes, and \x01for them"),
    ("phil", "12:3", "and hate \x01you\x02 and for", "and hate \x01you\x02, and for"),
    ("mart", "1:1", "what befell those", "what befel those"),
    ("mart", "1:1", "conformable to the Gospel", "conformable to the Gospel."),
    ("mart", "1:2", "our neighbors", "our neighbours"),
    ("mart", "6:2", "might fulfill his", "might fulfil his"),
    ("mart", "8:1", "a high Sabbath", "a high sabbath"),
    ("mart", "10:2", "such honor as", "such honour as"),
    ("mart", "11:1", "except thou repent'", "except thou repent.'"),
    ("mart", "11:1", "to righteousness'", "to righteousness.'"),
    ("mart", "13:2", "with all honor", "with all honour"),
    ("mart", "15:2", "wafted odor", "wafted odour"),
    ("mart", "19:1", "it befell the", "it befel the"),
    ("mart", "20:2", "glory, honor, power", "glory, honour, power"),
    ("mart", "21:1", "great Sabbath", "great sabbath"),
    ("mart", "21:1", "glory, honor, greatness", "glory, honour, greatness"),
]
EN_GLOBAL = {"mart": [("Caesar", "Cæsar"), ("Irenaeus", "Irenæus")]}


def fetch(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=240) as r:
                return r.read()
        except Exception:  # noqa: BLE001
            if k == tries - 1:
                raise
            time.sleep(5 * (k + 1))


def cached(name, url):
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / name
    if not (p.exists() and p.stat().st_size > 50_000):
        data = fetch(url)
        Image.open(io.BytesIO(data)).verify()
        p.write_bytes(data)
    return Image.open(p).convert("RGB")


def save(img, dest):
    if max(img.size) > 2400:
        img.thumbnail((2400, 2400))
    img.save(dest, "JPEG", quality=85, optimize=True)


def spine(img, lo, hi):
    """x of the darkest column between lo and hi (the gutter of an opening)."""
    g = img.convert("L")
    h = g.height
    band = g.crop((lo, int(h * 0.2), hi, int(h * 0.8))).resize((hi - lo, 60))
    px = band.load()
    cols = [sum(px[x, y] for y in range(60)) for x in range(hi - lo)]
    return lo + cols.index(min(cols))


def half(img, side, lo, hi, pad):
    x = spine(img, lo, hi)
    return img.crop((0, 0, min(img.width, x + pad), img.height)) if side == "L" else img.crop((max(0, x - pad), 0, img.width, img.height))


def scan(wit, folio, force=False):
    dest = SCAN_DIR / {"V": f"vat-gr-859-f{folio}.jpg", "E": f"paris-gr-1431-f{folio}.jpg",
                       "L": f"reg-lat-81-f{folio}.jpg", "P": f"paris-gr-1452-f{folio}.jpg"}[wit]
    if force or not (dest.exists() and dest.stat().st_size > 10_000):
        if wit == "V":
            n, side = V_PAGES[folio][:2]
            im = cached(f"vat_{n:04d}.jpg", VAT_IIIF.format(n=n))
            save(half(im, side, 900, 1600, 15), dest)
        elif wit == "E":
            n, side = E_PAGES[folio][:2]
            im = cached(f"bnf1431_{n}.jpg", BNF_IIIF.format(ark=B1431, n=n, w=3000))
            save(half(im, side, 1300, 1800, 25), dest)
        elif wit == "P":
            n, side = P_PAGES[folio][:2]
            im = cached(f"bnf_{n}.jpg", BNF_IIIF.format(ark=B1452, n=n, w=3600))
            save(half(im, side, 1500, 2100, 25), dest)
        else:
            man = json.loads((SRC / "reglat81-manifest.json").read_text())
            cv = next(c for c in man["sequences"][0]["canvases"] if c["label"] == folio)
            url = cv["images"][0]["resource"]["service"]["@id"] + "/full/full/0/default.jpg"
            save(cached(f"reg_{folio}.jpg", url), dest)
    return f"{KEY}/{dest.name}"


# ---------------------------------------------------------------------------------------------
def _text(el):
    out = []

    def walk(e):
        if e.tag in (TEI + "note", TEI + "bibl"):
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


def normalize(t):
    t = t.replace("᾽", "’").replace("ʼ", "’").replace("ʽ", "‘")
    t = re.sub(r"([βγδζθκλμνξπρστφχψ])̓(?=[\s,.;·:]|$)", "\\1’", t)
    t = re.sub(r"(?<!\w)παῤ(?=\s)", "παρ’", t)
    t = re.sub(r"(?<!\w)([Δδ])ἰ(?=\s)", "\\1ι’", t)
    t = t.replace(":", "·")
    t = re.sub(r",(?=\S)", ", ", t)
    return t


def greek(work):
    body = ET.parse(GREEK[work]).getroot().find(f".//{TEI}body")
    edition = next(d for d in body if d.tag == TEI + "div")
    secs = {}
    for ch in edition:
        if ch.tag != TEI + "div" or ch.get("n") == "epilogus_alius":
            continue
        c = 0 if ch.get("n") == "praef" else int(ch.get("n"))
        subs = [s for s in ch if s.tag == TEI + "div" and s.get("subtype") == "section"]
        if not subs:
            secs[f"{c}.1"] = normalize(_text(ch))
        for i, s in enumerate(subs):
            secs[f"{c}.{i + 1 if c == 0 else s.get('n')}"] = normalize(_text(s))
    for w, ref, wrong, right in PRINT_FIXES:
        if w != work:
            continue
        pat = r"(?<!\S)" + re.escape(wrong) + r"(?=[\s,.;·]|$)"
        assert len(re.findall(pat, secs[ref])) == 1, (ref, wrong)
        secs[ref] = re.sub(pat, right, secs[ref])
    out = {}
    for ref, t in secs.items():
        c, s = (int(x) for x in ref.split("."))
        out.setdefault(c, []).append((str(s), t))
    if work == "phil":
        for c, rows in LATIN.items():
            out[c] = rows
        s, t = out[13][1]
        i = t.index(" ετ δε ιπσο")
        out[13][1] = (s, t[:i] + " " + LATIN_13_TAIL)
    for c, rows in out.items():
        for s, t in rows:
            g = t.replace(LATIN_13_TAIL, "")
            if not (work == "phil" and c in LATIN):
                assert not re.search(r"[A-Za-z?]", g), (work, c, s, g[:80])
                assert re.search(r"[Ͱ-Ͽἀ-῿]", g)
    return out


def english(work):
    t = ECW_FILE[work].read_text(encoding="latin-1")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S | re.I)
    t = re.sub(r"<I>(.*?)</I>", lambda m: "\x01" + m.group(1) + "\x02", t, flags=re.S | re.I)
    t = re.sub(r"<br\s*/?>", " ", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(re.sub(r"\s+", " ", t))
    t = t[t.index("Polycarp prologue"):]
    if "{2***" in t:                      # the Moscow manuscript's epilogue follows; not used
        t = t[:t.index("{2***")]
    end = re.search(r"\s(Go to the|Return to|Early Christian Writings|Online Text|Home >)", t)
    t = t[:end.start()] if end else t
    verses = {}
    parts = re.split(r"Polycarp (prologue(?::1)?|\d+:\d+)\s", t)
    for i in range(1, len(parts) - 1, 2):
        ref = "prologue:1" if parts[i].startswith("prologue") else parts[i]
        body = re.sub(r"\s*\{[^}]*\}\s*", " ", parts[i + 1]).strip()
        body = body.replace("--", "—")
        body = re.sub(r"\s+([,;:.?!])", r"\1", body)
        verses.setdefault(ref, body)
    for w, ref, old, new in EN_FIXES:
        if w == work:
            assert verses[ref].count(old) == 1, (ref, old)
            verses[ref] = verses[ref].replace(old, new)
    for old, new in EN_GLOBAL.get(work, []):
        for ref in verses:
            verses[ref] = verses[ref].replace(old, new)
    out = {}
    for ref, body in verses.items():
        body = re.sub(r"(?<![A-Za-z0-9])'(?=[A-Za-z])", "‘", body).replace("'", "’")
        body = body.replace("\x01", "<em>").replace("\x02", "</em>")
        opens, closes = body.count("<em>"), body.count("</em>")
        if body.find("</em>") != -1 and (body.find("<em>") == -1 or body.find("</em>") < body.find("<em>")):
            body = "<em>" + body
        if body.rfind("<em>") > body.rfind("</em>"):
            body += "</em>"
        body = re.sub(r"<em>\s*</em>", "", body).replace("<em> ", " <em>").replace(" </em>", "</em> ")
        body = re.sub(r"\s+", " ", body).strip()
        c, v = ref.split(":")
        out.setdefault(0 if c == "prologue" else int(c), []).append((v, body))
    return out


def spans_overlap(span, c):
    return span[0] <= c <= span[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    PUB.mkdir(parents=True, exist_ok=True)
    rows = []
    for order, work in enumerate(("phil", "mart"), 1):
        grc, eng = greek(work), english(work)
        assert sorted(grc) == sorted(eng), (work, sorted(grc), sorted(eng))
        sections, scan_paths = [], []
        for c in sorted(grc):
            pages = []
            if work == "phil":
                pages += [("V", f) for f, v in V_PAGES.items() if spans_overlap(v[2], c)]
                pages += [("E", f) for f, v in E_PAGES.items() if c in v[2]]
                if c >= 10:
                    pages += [("L", f) for f, v in L_PAGES.items() if spans_overlap(v[0], c) and not (c == 13 and f == "94r")]
            else:
                pages += [("P", f) for f, v in P_PAGES.items() if spans_overlap(v[2], c)]
            if work == "phil" and c == 13:
                pages = [p for p in pages if p[0] == "E"] + [("L", "94v")]
            assert pages, (work, c)
            files, notes = [], []
            for wit, f in pages:
                p = scan(wit, f, args.force)
                if wit == "V":
                    first, last = V_PAGES[f][3:]
                    notes.append(f"Vat. gr. 859 fol. {f}: the page begins ‹{first}› and ends ‹{last}›")
                elif wit == "E":
                    first, last = E_PAGES[f][3:]
                    notes.append(f"Paris gr. 1431 fol. {f} (Eusebius, Church History 3.36.13-15): ‹{first}› ... ‹{last}›")
                elif wit == "L":
                    first, last = L_PAGES[f][1:]
                    notes.append(f"Reg. lat. 81 fol. {f}: the page begins ‹{first}› and ends ‹{last}›")
                else:
                    first, last = P_PAGES[f][3:]
                    notes.append(f"Paris gr. 1452 fol. {f}: the page begins ‹{first}› and ends ‹{last}›")
                files.append(p)
                if p not in scan_paths:
                    scan_paths.append(p)
            if work == "phil":
                label = "address" if c == 0 else str(c)
                short = "Phil."
            else:
                label = "inscription" if c == 0 else str(c)
                short = "Mart. Pol."
            g = " ".join((f"<sup>{s}</sup>{t}" if c else t) for s, t in grc[c])
            e = " ".join((f"<sup>{v}</sup>{t}" if c else t) for v, t in eng[c])
            wit_names = {"V": "Vat. gr. 859 fol. ", "E": "Paris gr. 1431 fol. ", "L": "Reg. lat. 81 fol. ", "P": "Paris gr. 1452 fol. "}
            refs = "; ".join(wit_names[w] + ", ".join(f for ww, f in pages if ww == w) for w in dict.fromkeys(w for w, _ in pages))
            if work == "phil" and c in LATIN:
                tail = ("No Greek manuscript or quotation preserves this chapter; the text shown is the ancient Latin version as edited by Lake (1912), "
                        "and the Latin manuscript's spelling and wording differ from it in small details.")
            elif work == "phil" and c == 13:
                tail = ("The Greek of 13.1-2 (to ἀνήκουσαν) is known only from Eusebius' quotation, shown here on Paris gr. 1431; the last sentence survives only in Latin "
                        "and is shown on Reg. lat. 81 fol. 94v, where the whole chapter stands in the Latin version. The text is Lake's edition (1912).")
            elif work == "phil" and c == 9:
                tail = ("Vat. gr. 859, like every Greek manuscript of the letter, breaks off in 9.2 after καὶ δι’ ἡμᾶς; the rest of the sentence (ὑπὸ τοῦ θεοῦ ἀναστάντα) "
                        "comes from Eusebius, whose quotation of the whole chapter is shown on Paris gr. 1431. The Greek shown is Lake's edited text (1912).")
            elif work == "phil":
                tail = "The Greek shown is Lake's edited text (1912), not a transcription of the page; the scribe's spellings and abbreviations differ in small details."
            else:
                tail = ("The Greek shown is Lake's edited text (1913), not a transcription of the page; Paris gr. 1452 differs from it in places "
                        + ("(its inscription names the church ἐν Φιλαδελφίᾳ, where Lake prints ἐν Φιλομηλίῳ)." if c == 0 else "in wording and spelling."))
            sections.append({
                "section": label,
                "original_ref": f"{short} {label}; " + refs,
                "original_text": f"<p>{g}</p>",
                "text": f"<p>{e}</p>",
                "scan_pages": files,
                "scan_note": "Checked on the images: " + "; ".join(notes) + ". The span of each page was found by reading its first and last words and locating them in the text. " + tail,
            })
        if work == "phil":
            entry, row = phil_entry(sections, scan_paths)
        else:
            entry, row = mart_entry(sections, scan_paths)
        tid = entry["id"]
        (PUB / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
        row.update({"id": tid, "slug": tid, "order": order, "title": entry["title"], "source": entry["source"],
                    "description": entry["description"], "era": "Apostolic", "tradition": "christian", "category": "sacred-text",
                    "is_first_translation": False, "status": "published",
                    "scans": {"pages": [{"file": p, "caption": caption(p)} for p in scan_paths]}})
        rows.append(row)
        print(f"wrote {tid}: {len(sections)} sections, {len(scan_paths)} images")
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX,
            "label": "Polycarp of Smyrna: Letter to the Philippians and Martyrdom",
            "group": "Early Christian",
            "date_sort": 120,
            "author_name": "Polycarp of Smyrna (c. 110-140 AD) and the church of Smyrna (c. 156 AD)",
            "source_url": VAT_VIEW,
            "critical_edition": "Kirsopp Lake, The Apostolic Fathers I-II (1912-1913), via First1KGreek",
            "translator_name": "J. B. Lightfoot (1891)",
            "original_lang_label": "Greek · Lake 1912-1913 (Latin where the Greek is lost)",
            "original_lang_code": "grc",
            "edition_label": "",
            "search_terms": "polycarp smyrna philippians martyrdom martyr apostolic fathers eusebius irenaeus pionius stadium proconsul",
            "description": "Polycarp's Letter to the Philippians and the account of his martyrdom sent by the church of Smyrna, chapter by chapter on their manuscripts: Vat. gr. 859 with Eusebius (Paris gr. 1431) and the Latin version (Reg. lat. 81) for the letter, Paris gr. 1452 for the Martyrdom.",
        },
        "texts": rows,
        "authors": [{
            "id": "church-of-smyrna", "name": "The church of Smyrna", "dates": "letter written c. 156 AD", "century": 2, "era": "Apostolic",
            "tradition": "christian", "language": "Greek",
            "bio": "The Christian community of Smyrna in Asia Minor, which wrote the account of its bishop Polycarp's death to the church at Philomelium.",
        }],
    }
    COLL.parent.mkdir(parents=True, exist_ok=True)
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")


def caption(p):
    f = p.split("-f")[-1][:-4]
    return {"vat": "Vat. gr. 859 fol. ", "par": "Paris gr. 14" + ("31" if "1431" in p else "52") + " fol. ", "reg": "Reg. lat. 81 fol. "}[p.split("/")[1][:3]] + f


def notes_common(work):
    if work == "phil":
        g = ("Greek: Kirsopp Lake, The Apostolic Fathers I (Loeb Classical Library, 1912), digital text of the First1KGreek project (tlg1622.tlg001, CC BY-SA 4.0); "
             "Lake's footnotes are not shown. Elided words are written with an apostrophe and the digital text's colon is shown as the raised dot. "
             "Chapters 10-12, 14 and the last sentence of 13 are Lake's Latin, transcribed from his printed pages 294-300 (the digital file has them in garbled Greek letters).")
        pr = "archive.org theapostolicfath00unknuoft, leaves 293-311"
    else:
        g = ("Greek: Kirsopp Lake, The Apostolic Fathers II (Loeb Classical Library, 1913), digital text of the First1KGreek project (tlg1484.tlg001, CC BY-SA 4.0); "
             "Lake's footnotes and his title are not shown. Lake's alternative epilogue from the Moscow manuscript is not included, since Paris gr. 1452 does not have it.")
        pr = "archive.org apostolicfathers02lakeuoft, leaves 321-353"
    fixes = "; ".join(f"{r} '{w}' to '{c}'" for ww, r, w, c in PRINT_FIXES if ww == work) or "none"
    p = (f"Proofreading: Lake's Greek pages ({pr}) were read by OCR twice and aligned with the digital text; every word on which both OCR readings "
         f"disagreed with the digital text, and every suspicious form, was looked up on the page image. Corrections: {fixes}. " + PRINT_NOTES[work])
    efix = "; ".join(f"{r} '{o}' to '{n}'" for ww, r, o, n in EN_FIXES if ww == work).replace("\x01", "").replace("\x02", "")
    if work == "mart":
        efix += "; Caesar to Cæsar and Irenaeus to Irenæus throughout"
    e = ("English: J. B. Lightfoot, The Apostolic Fathers (1891, ed. J. R. Harmer), "
         + ("pp. 177-181" if work == "phil" else "pp. 203-211")
         + ". The earlychristianwritings.com transcription was compared with the printed pages (archive.org apostolicfathers00lighuoft and cu31924024254744) and Lightfoot's "
         f"spelling and punctuation were restored where it differs: {efix}. "
         + ("Lightfoot's italics (quotations from Scripture) are kept." if work == "phil" else "Lightfoot's italics for quotations from Scripture are not reproduced.")
         + " Lightfoot's verse division follows the transcription and differs from Lake's in places.")
    return [g, p, e]


def phil_entry(sections, scan_paths):
    tid = f"{PREFIX}philippians"
    intro = (
        "<p>Polycarp, bishop of Smyrna, wrote this letter to the church at Philippi in Macedonia, probably soon after Ignatius of Antioch passed through Smyrna "
        "on his way to death in Rome (about 110 AD); some scholars date part of it later. The Philippians had asked him to send them the letters of Ignatius. "
        "Polycarp writes about righteousness, the duties of wives, widows, deacons, young men and presbyters, a presbyter named Valens who had fallen into "
        "greed, and the Christ who came in the flesh. He was martyred at Smyrna about 156 AD.</p>"
        "<p><strong>The manuscripts.</strong> The Greek manuscripts of the letter all come from one damaged copy: each breaks off in 9.2 and runs on, "
        "without a break, into the Letter of Barnabas. The oldest of them is shown here, Vatican, Biblioteca Apostolica Vaticana, Vat. gr. 859 "
        "(end of the 12th century), fol. 195r-198r. Chapters 9 and 13 are quoted in Greek by Eusebius in his Church History (3.36), shown on Paris, "
        "BnF, grec 1431 (11th century), fol. 78v. Chapters 10-14 survive complete only in an ancient Latin version, shown on its oldest manuscript, "
        "Vatican, Reg. lat. 81 (9th century), fol. 93r-95r. Each section is one chapter, linked to the page or pages that carry it; the first and last "
        "words of every page were read on the images.</p>"
        "<p><strong>Texts.</strong> The Greek and Latin are Kirsopp Lake's edition (1912), proofread here against his printed pages; the English is "
        "J. B. Lightfoot's translation (1891), checked against the printed book. They are edited texts, so the wording on the pages differs from them in places.</p>")
    entry = {
        "id": tid, "slug": tid,
        "title": "Polycarp of Smyrna, Letter to the Philippians (Vat. gr. 859)",
        "language": "Greek and Latin (Lake 1912) / English (Lightfoot 1891)",
        "source": "Vat. gr. 859, Paris gr. 1431 and Reg. lat. 81 (IIIF) + Lake 1912 Greek and Latin (First1KGreek, CC BY-SA 4.0) + Lightfoot 1891 English (public domain)",
        "description": "Polycarp of Smyrna's letter to the Philippians (early 2nd century), chapter by chapter on its oldest Greek manuscript, Eusebius' quotation and the Latin version.",
        "introduction": intro,
        "translator_notes": notes_common("phil"),
        "translation": sections,
        "verification": {
            "scan_source": (f"Biblioteca Apostolica Vaticana, Vat. gr. 859, IIIF {VAT_MANIFEST} (images 198-202); Reg. lat. 81, IIIF {REG_MANIFEST} (fol. 93r-95r); "
                            f"BnF, grec 1431, IIIF {BNF_MANIFEST.format(ark=B1431)} (image 83; Gallica {GALLICA.format(ark=B1431)})"),
            "scan_license": ("Biblioteca Apostolica Vaticana: 'Images Copyright Biblioteca Apostolica Vaticana', reproduced for non-commercial study with credit (owner's instruction, rule 9); "
                             "Bibliothèque nationale de France, Gallica: free non-commercial reuse with credit 'Source gallica.bnf.fr / BnF'"),
            "scan_manuscript": ("Vatican, BAV, Vat. gr. 859, parchment, end of the 12th century (Pinakes), Polycarp fol. 195r-198r; Paris, BnF, grec 1431, 11th century, copied by the monk Sergius, "
                                "Eusebius' Church History, fol. 78v (digitised from microfilm); Vatican, BAV, Reg. lat. 81, 9th century, Latin Polycarp fol. 89r-95r"),
            "scan_mapping": "Read on the images: first and last words of every page located in the text; tables V_PAGES, E_PAGES and L_PAGES in scripts/import_polycarp.py",
            "scan_mapping_urls": [VAT_MANIFEST, PINAKES_859, HELSINKI, REG_MANIFEST, BNF_CAT_1431],
            "scan_local_paths": scan_paths,
            "original_text_source": f"Kirsopp Lake, The Apostolic Fathers I (1912), First1KGreek tlg1622.tlg001.1st1K-grc1 ({GREEK_URL['phil']}); corrections and the Latin checked on {LAKE_PRINT['phil']}",
            "original_text_license": "edition public domain; digital text CC BY-SA 4.0 (Open Greek and Latin, First1KGreek)",
            "translation_source": f"J. B. Lightfoot, The Apostolic Fathers (1891), transcription at {ECW['phil']}, checked against {LF_PRINT}",
            "translation_license": "public domain (published 1891)",
            "translator": "J. B. Lightfoot (1891)",
            "verified_date": TODAY,
        },
    }
    row = {"author_id": "polycarp", "language": "Greek", "date_approx": "c. 110-140 AD (composition); 12th c. (Greek manuscript)", "century": 2,
           "themes": ["polycarp", "apostolic-fathers", "early-church", "philippians", "ignatius", "greek", "latin", "verified"]}
    return entry, row


def mart_entry(sections, scan_paths):
    tid = f"{PREFIX}martyrdom"
    intro = (
        "<p>The Martyrdom of Polycarp is a letter from the church of Smyrna to the church at Philomelium in Phrygia, telling how its bishop Polycarp, "
        "then 86 years a Christian, was arrested, tried before the proconsul in the stadium and burned, probably on 23 February 155 or 156 AD. "
        "It is the oldest account of a Christian martyrdom outside the New Testament. The closing notes say the text was copied by Gaius from the "
        "papers of Irenaeus, by Socrates in Corinth, and by Pionius.</p>"
        "<p><strong>The manuscript.</strong> The letter is shown on Paris, Bibliothèque nationale de France, grec 1452 (10th century), a collection of "
        "saints' lives for February, fol. 192v-196v, where it follows a Life of Polycarp under the title Ἄθλησις τοῦ ὁσίου πατρὸς ἡμῶν Πολυκάρπου. "
        "Each section is one chapter, linked to the page or pages that carry it; the first and last words of every page were read on the images.</p>"
        "<p><strong>Texts.</strong> The Greek is Kirsopp Lake's edition (1913), proofread here against his printed pages; the English is J. B. Lightfoot's "
        "translation (1891), checked against the printed book. They are edited texts, so the wording on the pages differs from them in places. "
        "Lake also prints a different ending found in a Moscow manuscript; it is not on this manuscript and is not included.</p>")
    entry = {
        "id": tid, "slug": tid,
        "title": "The Martyrdom of Polycarp (Paris gr. 1452)",
        "language": "Greek (Lake 1913) / English (Lightfoot 1891)",
        "source": "Paris, BnF, grec 1452 (BnF IIIF) + Lake 1913 Greek (First1KGreek, CC BY-SA 4.0) + Lightfoot 1891 English (public domain)",
        "description": "The church of Smyrna's account of the death of its bishop Polycarp (mid 2nd century), chapter by chapter on a 10th-century Greek manuscript.",
        "introduction": intro,
        "translator_notes": notes_common("mart"),
        "translation": sections,
        "verification": {
            "scan_source": f"BnF, grec 1452, IIIF {BNF_MANIFEST.format(ark=B1452)} (images 198-202; Gallica {GALLICA.format(ark=B1452)})",
            "scan_license": "Bibliothèque nationale de France, Gallica: free non-commercial reuse with credit 'Source gallica.bnf.fr / BnF' (rights statement NoC-NC)",
            "scan_manuscript": "Paris, Bibliothèque nationale de France, grec 1452, parchment, 227 fol., 10th century; Martyrium S. Polycarpi fol. 192v-196v (catalogue)",
            "scan_mapping": "Read on the images: first and last words of every page located in the Greek; table P_PAGES in scripts/import_polycarp.py",
            "scan_mapping_urls": [BNF_MANIFEST.format(ark=B1452), BNF_CAT_1452],
            "scan_local_paths": scan_paths,
            "original_text_source": f"Kirsopp Lake, The Apostolic Fathers II (1913), First1KGreek tlg1484.tlg001.1st1K-grc1 ({GREEK_URL['mart']}); corrections checked on {LAKE_PRINT['mart']}",
            "original_text_license": "edition public domain; digital text CC BY-SA 4.0 (Open Greek and Latin, First1KGreek)",
            "translation_source": f"J. B. Lightfoot, The Apostolic Fathers (1891), transcription at {ECW['mart']}, checked against {LF_PRINT}",
            "translation_license": "public domain (published 1891)",
            "translator": "J. B. Lightfoot (1891)",
            "verified_date": TODAY,
        },
    }
    row = {"author_id": "church-of-smyrna", "language": "Greek", "date_approx": "c. 156 AD (composition); 10th c. (manuscript)", "century": 2,
           "themes": ["polycarp", "apostolic-fathers", "early-church", "martyrdom", "smyrna", "greek", "verified"]}
    return entry, row


if __name__ == "__main__":
    main()
