#!/usr/bin/env python3
"""
import_ignatius.py -- The seven letters of Ignatius of Antioch (middle recension) on the
pages of their oldest Greek manuscripts: six letters in Florence, Biblioteca Medicea
Laurenziana, Plut. 57.7 (11th c.), and the Letter to the Romans in Paris, BnF, grec 1451
(11th c.), where it is embedded in the Martyrdom of Ignatius (Martyrium Colbertinum).

Chain of evidence
-----------------
1. SCAN (G)  Laur. Plut. 57.7, BML digital library (CONTENTdm IIIF), manifest
             https://cdm21059.contentdm.oclc.org/iiif/2/plutei:867884/manifest.json
             ("Diritti di accesso: Pubblico"). Lightfoot, Apostolic Fathers II.1 (1889)
             p. 73: "The Ignatian Epistles occupy from fol. 242a-252b", in the order
             Smyrnaeans, Polycarp, Ephesians, Magnesians, Philadelphians, Trallians, then
             spurious letters. Fols. 242r-250v are used (the six genuine letters).
2. SCAN (Rom) Paris, BnF, grec 1451, BnF IIIF (openapi.bnf.fr), ark:/12148/btv1b100840657
             (digitised from microfilm). Catalogue: "(109) Martyrium S. Ignatii Theophori".
             Image n shows fol. (n-3)v | fol. (n-2)r up to image 114; image 115 repeats
             image 114, so from image 116 the offset is one more (folio numbers 110-115
             read on the rectos of images 112-118). The Letter to the Romans runs from
             fol. 111r col. a to fol. 113v col. a.
3. MAPPING   Read on the images (2026-11-12): the first and last words of every page
             (G) and of every column (Paris) were read and located in the Greek; the
             tables LAUR_PAGES and PARIS_PAGES give the span of each page. A chapter
             section links to every page whose span overlaps it.
4. GREEK     Kirsopp Lake, The Apostolic Fathers I (Loeb, 1912), First1KGreek
             tlg1443.tlg001.1st1K-grc1 (CC BY-SA 4.0). Proofread against Lake's printed
             pages (archive.org theapostolicfath00unknuoft, leaves 184-288): two OCR passes
             aligned with the digital text; every word on which both OCR passes agreed on a
             different reading, and every form that cannot be right, was looked up on the
             page image (PRINT_FIXES). Section numbers that leaked into the digital text
             ("2,") are turned into section markers.
5. ENGLISH   J. B. Lightfoot, The Apostolic Fathers (1891), earlychristianwritings.com
             transcriptions (public domain).

Usage: python3 scripts/import_ignatius.py [--force]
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
from xml.etree import ElementTree as ET

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEY = "ignatius"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
CACHE = Path(os.environ.get("THEOSIS_CACHE", Path.home() / ".cache")) / f"theosis-{KEY}"
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (non-commercial research)"
TEI = "{http://www.tei-c.org/ns/1.0}"

BML_MANIFEST = "https://cdm21059.contentdm.oclc.org/iiif/2/plutei:867884/manifest.json"
BML_VIEW = "https://tecabml.contentdm.oclc.org/digital/collection/plutei/id/867884"
BML_IIIF = "https://cdm21059.contentdm.oclc.org/iiif/2/plutei:{id}/full/1900,/0/default.jpg"
BNF_ARK = "btv1b100840657"
BNF_MANIFEST = f"https://openapi.bnf.fr/iiif/presentation/v3/ark:/12148/{BNF_ARK}/manifest.json"
BNF_IIIF = "https://openapi.bnf.fr/iiif/image/v3/ark:/12148/" + BNF_ARK + "/f{n}/full/3600,/0/default.jpg"
GALLICA = f"https://gallica.bnf.fr/ark:/12148/{BNF_ARK}"
BNF_CAT = "http://archivesetmanuscrits.bnf.fr/ark:/12148/cc21551m"
GREEK_FILE = SRC / "tlg1443.tlg001.1st1K-grc1.xml"
GREEK_URL = "https://github.com/OpenGreekAndLatin/First1KGreek/tree/master/data/tlg1443/tlg001"
LAKE_PRINT = "https://archive.org/details/theapostolicfath00unknuoft"
LIGHTFOOT_DESC = "https://archive.org/details/apostolicfathep2v1clemuoft"
ECW = "http://www.earlychristianwritings.com/text/ignatius-{slug}-lightfoot.html"

# Lake's epistle numbers -> slug, title, short name
LETTERS = {
    1: ("ephesians", "To the Ephesians", "Eph."), 2: ("magnesians", "To the Magnesians", "Magn."),
    3: ("trallians", "To the Trallians", "Trall."), 4: ("romans", "To the Romans", "Rom."),
    5: ("philadelphians", "To the Philadelphians", "Phld."), 6: ("smyrnaeans", "To the Smyrnaeans", "Smyrn."),
    7: ("polycarp", "To Polycarp", "Pol."),
}
# Laur. Plut. 57.7: folio -> (CONTENTdm id, [(letter, (ch, sec) first, (ch, sec) last)], first words, last words)
# read on the images 2026-11-12; chapter 0 = the letter's opening address.
LAUR_PAGES = {
    "242r": (867852, [(6, (0, 1), (3, 3))], "heading του αγιου ιγνατιου επιστολη σμυρναιοις (mid-page, marginal α', after the end of the preceding text)", "μετὰ δὲ τὴν ἀνάστασιν (Smyrn. 3.3)"),
    "242v": (867853, [(6, (3, 3), (8, 1))], "συνέφαγεν αὐτοῖς καὶ συνέπιεν ὡς σαρκικός (Smyrn. 3.3)", "τοὺς δὲ διακόνους (Smyrn. 8.1)"),
    "243r": (867854, [(6, (8, 1), (12, 2))], "ἐντρέπεσθε ὡς θεοῦ ἐντολήν (Smyrn. 8.1)", "ἐν ἑνότητι θεοῦ καὶ ὑμῶν (Smyrn. 12.2)"),
    "243v": (867855, [(6, (12, 2), (13, 2)), (7, (0, 1), (4, 1))], "χάρις ὑμῖν, ἔλεος, εἰρήνη (Smyrn. 12.2)", "χῆραι μὴ ἀμελείσθωσαν (Pol. 4.1)"),
    "244r": (867856, [(7, (4, 1), (8, 1))], "μετὰ τὸν κύριον σὺ αὐτῶν φροντιστὴς ἔσο (Pol. 4.1)", "γράψεις ταῖς ἔμπροσθεν ἐκκλησίαις, ὡς θεοῦ (Pol. 8.1)"),
    "244v": (867857, [(7, (8, 1), (8, 3)), (1, (0, 1), (2, 2))], "γνώμην κεκτημένος (Pol. 8.1)", "ὑποτασσόμενοι τῷ ἐπισκόπῳ καὶ τῷ πρεσβυτερίῳ, κατὰ πάντα (Eph. 2.2)"),
    "245r": (867858, [(1, (2, 2), (7, 2))], "ἦτε ἡγιασμένοι. οὐ διατάσσομαι (Eph. 2.2-3.1)", "ἐν θανάτῳ ζωὴ ἀληθινή (Eph. 7.2)"),
    "245v": (867859, [(1, (7, 2), (12, 1))], "καὶ ἐκ Μαρίας καὶ ἐκ θεοῦ (Eph. 7.2)", "οἶδα τίς εἰμι καὶ τίσιν γράφω (Eph. 12.1)"),
    "246r": (867860, [(1, (12, 1), (18, 2))], "ἐγὼ κατάκριτος, ὑμεῖς ἠλεημένοι (Eph. 12.1)", "ἐκυοφορήθη ὑπὸ Μαρίας κατ' οἰκονομίαν θεοῦ (Eph. 18.2)"),
    "246v": (867861, [(1, (18, 2), (21, 2)), (2, (0, 1), (1, 3))], "ἐκ σπέρματος μὲν Δαυείδ (Eph. 18.2)", "τὴν πᾶσαν ἐπήρειαν τοῦ ἄρχοντος (Magn. 1.3)"),
    "247r": (867862, [(2, (1, 3), (7, 2))], "τοῦ αἰῶνος τούτου καὶ διαφυγόντες (Magn. 1.3)", "ὡς εἰς ἕνα ναὸν συντρέχετε θεοῦ (Magn. 7.2)"),
    "247v": (867863, [(2, (7, 2), (13, 1))], "ὡς ἐπὶ ἓν θυσιαστήριον (Magn. 7.2)", "ἐν τοῖς δόγμασιν τοῦ κυρίου καὶ τῶν (Magn. 13.1)"),
    "248r": (867864, [(2, (13, 1), (15, 1)), (5, (0, 1), (3, 2))], "ἀποστόλων, ἵνα πάντα ὅσα ποιῆτε (Magn. 13.1)", "ὅσοι γὰρ θεοῦ εἰσιν καὶ Ἰησοῦ Χριστοῦ (Phld. 3.2)"),
    "248v": (867865, [(5, (3, 2), (8, 1))], "οὗτοι μετὰ τοῦ ἐπισκόπου εἰσίν (Phld. 3.2)", "οὗ δὲ μερισμός ἐστιν καὶ ὀργή, θεὸς οὐ κα- (Phld. 8.1)"),
    "249r": (867866, [(5, (8, 1), (11, 2)), (3, (0, 1), (1, 1))], "-τοικεῖ. πᾶσιν οὖν μετανοοῦσιν (Phld. 8.1)", "πλεῖστα χαίρειν. ἄμωμον διά- (Trall. 1.1)"),
    "249v": (867867, [(3, (1, 1), (6, 2))], "-νοιαν καὶ ἀδιάκριτον ἐν ὑπομονῇ (Trall. 1.1)", "ὥσπερ θανάσιμον φάρμακον διδόντες μετὰ (Trall. 6.2)"),
    "250r": (867868, [(3, (6, 2), (13, 1))], "οἰνομέλιτος (Trall. 6.2)", "ἀσπάζεται ὑμᾶς ἡ ἀγάπη Σμυρναίων καὶ Ἐφεσίων (Trall. 13.1)"),
    "250v": (867869, [(3, (13, 1), (13, 3))], "μνημονεύετε ἐν ταῖς προσευχαῖς ὑμῶν (Trall. 13.1)", "(after Trallians the page goes on with the spurious letter of Mary of Cassobola)"),
}
# Paris gr. 1451, Letter to the Romans: folio -> (BnF image, side, [(letter, first, last)], first words, last words)
PARIS_PAGES = {
    "111r": (113, "R", [(4, (0, 1), (1, 2))], "col. a: the Martyrdom's narrative, then the address Ἰγνάτιος ὁ καὶ Θεοφόρος ...; col. b opens ...προκάθηται ἐν τόπῳ χωρίου Ῥωμαίων, ἀξιόθεος (Rom. inscr.)", "col. b ends ἡ μὲν γὰρ ἀρχὴ εὐοικονόμητός ἐστιν (Rom. 1.2)"),
    "111v": (114, "L", [(4, (1, 2), (4, 1))], "col. a opens ... χάριτος ... τὸν κλῆρόν μου (Rom. 1.2)", "col. b ends καὶ ἐντέλλομαι πᾶσιν ὅτι ἐγὼ ἑκὼν ὑπὲρ (Rom. 4.1)"),
    "112r": (114, "R", [(4, (4, 1), (5, 3))], "col. a opens [ἀπο]θνήσκω, ἐὰν ὑμεῖς μὴ κωλύσητε (Rom. 4.1)", "col. b ends πῦρ καὶ σταυρὸς θηρίων τε συστάσεις (Rom. 5.3)"),
    "112v": (116, "L", [(4, (5, 3), (7, 3))], "col. a opens ... ἀνατομαί, διαιρέσεις, σκορπισμοὶ ὀστέων (Rom. 5.3)", "col. b ends ἄρτον θεοῦ θέλω, ἄρτον οὐράνιον, ἄρτον ζωῆς (Rom. 7.3)"),
    "113r": (116, "R", [(4, (7, 3), (10, 3))], "col. a opens Ἰησοῦ Χριστοῦ τοῦ υἱοῦ τοῦ θεοῦ (Rom. 7.3)", "col. b ends γράφω δὲ ὑμῖν ταῦτα πρὸ ἐννέα (Rom. 10.3)"),
    "113v": (117, "L", [(4, (10, 3), (10, 3))], "col. a opens καλανδῶν Σεπτεμβρίων (Rom. 10.3); the Martyrdom then continues", "(rest of the page: the Martyrdom)"),
}
# (letter:chapter.section, digital text, printed text): checked on Lake's printed page
PRINT_FIXES = [
    ('1:1.1', 'ὀνομα,', 'ὄνομα,'),
    ('1:1.3', 'ὄν', 'ὃν'),
    ('1:2.1', 'ὦν', 'ὧν'),
    ('1:2.2', 'οὗν', 'οὖν'),
    ('1:4.1', 'ᾅδεται.', 'ᾄδεται.'),
    ('1:4.2', 'ᾅδητε', 'ᾄδητε'),
    ('1:4.2', 'ὦν', 'ὧν'),
    ('1:5.2', 'ἑὰν', 'ἐὰν'),
    ('1:7.1', 'οὕς δεῖ', 'οὓς δεῖ'),
    ('1:9.2', 'οἶς καὶ', 'οἷς καὶ'),
    ('1:9.2', 'ὦν', 'ὧν'),
    ('1:10.2', 'μῆ', 'μὴ'),
    ('1:11.1', 'ἦ γὰρ', 'ἢ γὰρ'),
    ('1:11.1', 'φοβηθῶμεν, ἦ', 'φοβηθῶμεν, ἢ'),
    ('1:11.1', 'ἒν', 'ἓν'),
    ('1:11.2', 'τῆ', 'τῇ'),
    ('1:11.2', 'ἦς', 'ἧς'),
    ('1:12.2', 'οὖ', 'οὗ'),
    ('1:15.1', 'ἦ', 'ἢ'),
    ('1:15.1', 'εἶς', 'εἷς'),
    ('1:15.2', 'δι’ ὦν λαλεῖ', 'δι’ ὧν λαλεῖ'),
    ('1:15.2', 'δι’ ὦν σιγᾷ', 'δι’ ὧν σιγᾷ'),
    ('1:15.3', 'ὦν', 'ὧν'),
    ('1:20.1', 'ἦς', 'ἧς'),
    ('2:0.1', 'καῖ', 'καὶ'),
    ('2:1.2', 'ἡς', 'ἧς'),
    ('2:2.1', 'ἀξϊων', 'ἀξίων'),
    ('2:4.1', 'Χρις τιανούς', 'Χριστιανούς'),
    ('2:5.1', 'πρώγματα', 'πράγματα'),
    ('2:6.1', 'δς πρὸ', 'ὃς πρὸ'),
    ('2:7.1', 'οὖ', 'οὗ'),
    ('2:8.1', 'Ἰουδαῖσμὸν', 'Ἰουδαϊσμὸν'),
    ('2:8.2', 'εἶς', 'εἷς'),
    ('2:8.2', 'ἁπὸ', 'ἀπὸ'),
    ('2:12.1', 'ὀ', 'ὁ'),
    ('2:15.1', 'οἲ', 'οἳ'),
    ('3:2.2', 'ᾦ', 'ᾧ'),
    ('3:3.2', 'οὖ', 'οὗ'),
    ('3:3.3', 'ὤν', 'ὢν'),
    ('3:11.1', 'προσκαλεῖταν', 'προσκαλεῖται'),
    ('3:12.3', 'εἶς', 'εἰς'),
    ('3:12.3', 'οὖ', 'οὗ'),
    ('4:2.1', 'ἕσομαι', 'ἔσομαι'),
    ('4:4.1', 'ὦν', 'ὧν'),
    ('4:5.1', 'ἧμερας,', 'ἡμέρας,'),
    ('4:5.1', 'οἲ', 'οἳ'),
    ('4:9.2', 'ὣν', 'ὢν'),
    ('4:10.2', 'οὕς πρέπον', 'οὓς πρέπον'),
    ('5:3.1', 'ὰποδιῡλισμόν.', 'ἀποδιϋλισμόν.'),
    ('5:5.2', 'ᾦ', 'ᾧ'),
    ('5:6.1', 'ἰουδαῖσμόν.', 'ἰουδαϊσμόν.'),
    ('5:8.2', 'οἶς', 'οἷς'),
    ('6:1.2', 'οὖ', 'οὗ'),
    ('6:7.1', 'πρυσευχῆς', 'προσευχῆς'),
    ('6:7.1', 'δε', 'δὲ'),
    ('6:8.1', 'ἄν', 'ἂν'),
    ('6:12.2', 'ἕλεος,', 'ἔλεος,'),
    ('7:6.2', 'οὖ', 'οὗ'),
]
PRINT_NOTES = ("Kept as Lake prints them (worn or missing accents): Eph. 8.2 οὐδε, Phld. 5.2 ἀξιαγαπητοι, Smyrn. 2.1 το; "
               "Lake's quotation marks in Pol. 8.1 are shown as ‘ ’.")


def fetch(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=240) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise
            time.sleep(3 * (k + 1))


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


def laur_scan(folio, force=False):
    dest = SCAN_DIR / f"laur57-7-f{folio}.jpg"
    if force or not (dest.exists() and dest.stat().st_size > 10_000):
        save(cached(f"laur_{folio}.jpg", BML_IIIF.format(id=LAUR_PAGES[folio][0])), dest)
    return f"{KEY}/{dest.name}"


def paris_scan(folio, force=False):
    dest = SCAN_DIR / f"paris-gr1451-f{folio}.jpg"
    if force or not (dest.exists() and dest.stat().st_size > 10_000):
        n, side = PARIS_PAGES[folio][0], PARIS_PAGES[folio][1]
        im = cached(f"bnf_{n:03d}.jpg", BNF_IIIF.format(n=n))
        cols = json.loads((SRC / "grec1451-columns.json").read_text())[str(n)]
        cs = cols[:2] if side == "L" else cols[2:]
        x0 = max(0, min(c[0] for c in cs) - 140); x1 = min(im.width, max(c[1] for c in cs) + 140)
        y0 = max(0, min(c[2] for c in cs) - 200); y1 = min(im.height, max(c[3] for c in cs) + 120)
        save(im.crop((x0, y0, x1, y1)), dest)
    return f"{KEY}/{dest.name}"


# ---------------------------------------------------------------------------------------------
def _text(el):
    out = []

    def walk(e):
        if e.tag in (TEI + "note", TEI + "bibl"):
            if e.tail:
                out.append(e.tail)
            return
        if e.tag == TEI + "del":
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


def normalize_elision(t):
    t = re.sub(r"([βγδζθκλμνξπρστφχψ])̓(?=[\s,.;·:]|$)", "\\1’", t)
    t = re.sub(r"(?<!\w)παῤ(?=\s)", "παρ’", t)
    t = re.sub(r"(?<!\w)([Δδ])ἰ(?=\s)", "\\1ι’", t)
    return t


def greek():
    body = ET.parse(GREEK_FILE).getroot().find(f".//{TEI}body")
    edition = next(d for d in body if d.tag == TEI + "div")
    secs = {}
    for ep in edition:
        if ep.tag != TEI + "div":
            continue
        n = int(ep.get("n"))
        for ch in ep:
            if ch.tag != TEI + "div":
                continue
            c = 0 if ch.get("n") == "praef" else int(ch.get("n"))
            for s in ch:
                if s.tag == TEI + "div" and s.get("subtype") == "section":
                    secs[f"{n}:{c}.{s.get('n')}"] = normalize_elision(_text(s)).replace(":", "·")
    for ref, wrong, right in PRINT_FIXES:          # whole-word matches only
        pat = r"(?<!\S)" + re.escape(wrong) + r"(?=[\s,.;·]|$)"
        assert len(re.findall(pat, secs[ref])) == 1, (ref, wrong)
        secs[ref] = re.sub(pat, right, secs[ref])
    out = {}
    for ref, t in secs.items():
        n, cs = ref.split(":")
        c, s = (int(x) for x in cs.split("."))
        t = t.replace("ʽ", "‘").replace("ʼ", "’")
        t = re.sub(r"^\d, ", "", t)
        t = re.sub(r"(?<=\s)(\d), ", r"<sup>\1</sup>", t)    # section numbers left inside the digital text
        assert not re.search(r"[A-Za-z?]", re.sub(r"<[^>]+>", "", t)), (ref, t)
        out.setdefault(int(n), {}).setdefault(c, []).append((s, t))
    return out


def english(slug):
    t = (SRC / f"ignatius-{slug}-lightfoot.html").read_text(encoding="latin-1")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S | re.I)
    t = re.sub(r"<I>(.*?)</I>", r"<em>\1</em>", t, flags=re.S | re.I)
    t = re.sub(r"<br\s*/?>", " ", t, flags=re.I)
    t = re.sub(r"<(?!/?em>)[^>]+>", " ", t)
    t = html.unescape(re.sub(r"\s+", " ", t))
    start = t.index("CHAPTER 0")
    t = t[start:]
    end = re.search(r"\s(Go to the Chronological List|Return to|Copyright|Early Christian Writings)\b", t)
    t = t[:end.start()] if end else t
    out = {}
    for m in re.finditer(r"CHAPTER (\d+)\s(.*?)(?=CHAPTER \d+\s|$)", t, re.S):
        c = int(m.group(1))
        parts = re.split(r"(?:^|\s)(\d+):(\d+)\s", " " + m.group(2))
        vs = []
        for i in range(1, len(parts) - 1, 3):
            body = re.sub(r"\s+([,;:.?!])", r"\1", parts[i + 2].strip())
            body = re.sub(r"\s*\{[^}]*\}\s*", " ", body).strip()
            # The transcription marks Lightfoot's italics with underscores (_..._); the site shows <em>.
            # (QC wave 2, 2026-11-12: the underscores had reached the published English.)
            body = re.sub(r"(?<![\w])_([^_<>]+?)_(?![\w])", r"<em>\1</em>", body)
            assert "_" not in body, (slug, c, body[:80])
            vs.append((int(parts[i + 1]), body))
        out[c] = vs
    return out


def pages_for(letter, chapter, last_sec):
    lo, hi = (chapter, 1), (chapter, last_sec)
    res = []
    for folio, (cid, spans, _f, _l) in LAUR_PAGES.items():
        for (L, a, b) in spans:
            if L == letter and not (b < lo or a > hi):
                res.append(("G", folio))
    for folio, (n, side, spans, _f, _l) in PARIS_PAGES.items():
        for (L, a, b) in spans:
            if L == letter and not (b < lo or a > hi):
                res.append(("P", folio))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    PUB.mkdir(parents=True, exist_ok=True)
    grc = greek()
    rows = []
    for n, (slug, title, short) in LETTERS.items():
        eng = english(slug)
        chapters = sorted(grc[n])
        assert sorted(eng) == chapters, (slug, sorted(eng), chapters)
        sections, scan_paths = [], []
        for c in chapters:
            last = grc[n][c][-1][0]
            pages = pages_for(n, c, last)
            assert pages, (slug, c)
            files, notes = [], []
            for wit, f in pages:
                if wit == "G":
                    p = laur_scan(f, args.force)
                    _cid, _sp, first, lastw = LAUR_PAGES[f]
                    notes.append(f"Laur. Plut. 57.7 fol. {f}: the page begins ‹{first}› and ends ‹{lastw}›")
                else:
                    p = paris_scan(f, args.force)
                    _n, _s, _sp, first, lastw = PARIS_PAGES[f]
                    notes.append(f"Paris gr. 1451 fol. {f}: {first}; {lastw}")
                files.append(p)
                if p not in scan_paths:
                    scan_paths.append(p)
            label = "address" if c == 0 else str(c)
            g = " ".join((f"<sup>{s}</sup>{t}" if c else t) for s, t in grc[n][c])
            e = " ".join((f"<sup>{v}</sup>{t}" if c else t) for v, t in eng[c])
            wit = "Laur. Plut. 57.7 fol. " if pages[0][0] == "G" else "Paris gr. 1451 fol. "
            sections.append({
                "section": label,
                "original_ref": f"Ignatius, {short} {label if c else 'address'}; " + wit + ", ".join(f for _w, f in pages),
                "original_text": f"<p>{g}</p>",
                "text": f"<p>{e}</p>",
                "scan_pages": files,
                "scan_note": "Checked on the images: " + "; ".join(notes) + ". The span of each page was found by reading its first and last words and locating them in the Greek. "
                             + ("The Greek shown is Lake's edited text (1912), not a transcription of the page; " +
                                ("the Paris manuscript gives the letter inside the Martyrdom of Ignatius and its wording differs from Lake's text in places." if n == 4 else "the scribe's spellings and abbreviations differ in small details.")),
            })
        tid = f"{PREFIX}{slug}"
        wit_desc = ("Paris, BnF, grec 1451 (11th century), fol. 111r-113v, where the letter is copied inside the account of Ignatius' martyrdom (the 'Martyrium Colbertinum')"
                    if n == 4 else "Florence, Biblioteca Medicea Laurenziana, Plut. 57.7 (11th century), the only Greek manuscript of the six other letters in this form")
        intro = (
            f"<p>Ignatius, bishop of Antioch, wrote seven letters while he was being taken under guard to Rome to be put to death, probably in the reign of Trajan (about 110 AD). "
            f"This is his letter <strong>{title[0].lower() + title[1:]}</strong>. Together the letters are among the earliest witnesses to the Christian bishop, presbyters and deacons, "
            f"to the eucharist as the flesh of Christ, and to faith in Christ as God and man, written against teachers who said that Christ only seemed to suffer.</p>"
            f"<p><strong>The manuscript.</strong> The letter is shown on {wit_desc}. "
            + ("Laur. Plut. 57.7 carries the letters on fol. 242r-252v in the order Smyrnaeans, Polycarp, Ephesians, Magnesians, Philadelphians, Trallians, followed by spurious letters; "
               "the scribe numbers them in the margin. The Letter to the Romans is not in it, and is shown from the Paris manuscript. "
               if n != 4 else "The six other letters are shown from Laur. Plut. 57.7, which lacks this one. ")
            + "Each section is one chapter, linked to the page or pages that carry it; the first and last words of every page were read on the images.</p>"
            "<p><strong>Texts.</strong> The Greek is Kirsopp Lake's edition (1912), proofread here against his printed pages; the English is J. B. Lightfoot's translation (1891). "
            "Both follow the middle (seven-letter) recension. They are edited texts, so the wording on the page differs from them in places.</p>")
        notes = [
            "Greek: Kirsopp Lake, The Apostolic Fathers I (Loeb Classical Library, 1912), digital text of the First1KGreek project (tlg1443.tlg001, CC BY-SA 4.0); Lake's footnotes are not shown. "
            "Elided words are written with an apostrophe and the digital text's colon is shown as the raised dot.",
            "Proofreading: the Greek pages of Lake (archive.org theapostolicfath00unknuoft, leaves 184-288) were read by OCR twice and aligned with the digital text; every word on which both OCR "
            "readings agreed against the digital text, and every form that cannot be right, was looked up on the page image. Corrections in this letter: "
            + ("; ".join(f"{r.split(':')[1]} '{w}' to '{c}'" for r, w, c in PRINT_FIXES if int(r.split(':')[0]) == n) or "none") + ". " + PRINT_NOTES,
            "English: J. B. Lightfoot, The Apostolic Fathers (1891, Lightfoot and Harmer), as transcribed at earlychristianwritings.com; Lightfoot's italics are kept.",
        ]
        entry = {
            "id": tid, "slug": tid,
            "title": f"Ignatius of Antioch, {title}" + (" (Paris gr. 1451)" if n == 4 else " (Laur. Plut. 57.7)"),
            "language": "Greek (Lake 1912) / English (Lightfoot 1891)",
            "source": ("Paris, BnF, grec 1451 (BnF IIIF)" if n == 4 else "Laur. Plut. 57.7 (BML IIIF)") + " + Lake 1912 Greek (First1KGreek, CC BY-SA 4.0) + Lightfoot 1891 English (public domain)",
            "description": f"Ignatius of Antioch's letter {title.lower()} (about 110 AD), chapter by chapter on the pages of its oldest Greek manuscript.",
            "introduction": intro,
            "translator_notes": notes,
            "translation": sections,
            "verification": {
                "scan_source": (f"BnF, grec 1451, IIIF {BNF_MANIFEST} (images 113-117; Gallica {GALLICA})" if n == 4
                                else f"Biblioteca Medicea Laurenziana, Plut. 57.7, IIIF {BML_MANIFEST} ({BML_VIEW})"),
                "scan_license": ("Bibliothèque nationale de France, Gallica: free non-commercial reuse with credit 'Source gallica.bnf.fr / BnF'" if n == 4
                                 else "Biblioteca Medicea Laurenziana, Teca digitale: 'Diritti di accesso: Pubblico'; reproduced for non-commercial study with credit to the Biblioteca Medicea Laurenziana (owner's instruction, rule 9)"),
                "scan_manuscript": ("Paris, Bibliothèque nationale de France, grec 1451, parchment, 185 fol., 11th century; Martyrium S. Ignatii from fol. 109 (catalogue); Letter to the Romans fol. 111r-113v"
                                    if n == 4 else "Florence, Biblioteca Medicea Laurenziana, Plut. 57.7, parchment, 11th century; Ignatian letters fol. 242r-252v (Lightfoot 1889, II.1 p. 73)"),
                "scan_mapping": "Read on the images: first and last words of every page (and of every column in Paris gr. 1451) located in the Greek text; tables LAUR_PAGES and PARIS_PAGES in scripts/import_ignatius.py",
                "scan_mapping_urls": [BNF_MANIFEST, BNF_CAT] if n == 4 else [BML_MANIFEST, LIGHTFOOT_DESC],
                "scan_local_paths": scan_paths,
                "original_text_source": f"Kirsopp Lake, The Apostolic Fathers I (1912), First1KGreek tlg1443.tlg001.1st1K-grc1 ({GREEK_URL}); corrections checked on {LAKE_PRINT}",
                "original_text_license": "edition public domain; digital text CC BY-SA 4.0 (Open Greek and Latin, First1KGreek)",
                "translation_source": f"J. B. Lightfoot, The Apostolic Fathers (1891), transcription at {ECW.format(slug=slug)}",
                "translation_license": "public domain (published 1891)",
                "translator": "J. B. Lightfoot (1891)",
                "verified_date": TODAY,
            },
        }
        (PUB / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
        rows.append({
            "id": tid, "slug": tid, "order": n, "title": entry["title"], "author_id": "ignatius-of-antioch", "language": "Greek",
            "era": "Apostolic", "tradition": "christian", "category": "sacred-text",
            "date_approx": "c. 110 AD (composition); 11th c. (manuscript)", "century": 2,
            "source": entry["source"], "description": entry["description"],
            "themes": ["ignatius", "apostolic-fathers", "early-church", "bishops", "martyrdom", slug, "greek", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": p, "caption": ("Paris gr. 1451 fol. " + p.split("-f")[-1][:-4]) if "paris" in p
                                 else ("Laur. Plut. 57.7 fol. " + p.split("-f")[-1][:-4])} for p in scan_paths]},
        })
        print(f"wrote {tid}: {len(sections)} sections, {len(scan_paths)} images")
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX,
            "label": "Ignatius of Antioch, Seven Letters",
            "group": "Early Christian",
            "date_sort": 110,
            "author_name": "Ignatius of Antioch (c. 110 AD); Laur. Plut. 57.7 and Paris gr. 1451 (11th c.)",
            "source_url": BML_VIEW,
            "critical_edition": "Kirsopp Lake, The Apostolic Fathers I (1912), via First1KGreek",
            "translator_name": "J. B. Lightfoot (1891)",
            "original_lang_label": "Greek · Lake 1912",
            "original_lang_code": "grc",
            "edition_label": "",
            "search_terms": "ignatius of antioch theophorus letters ephesians magnesians trallians romans philadelphians smyrnaeans polycarp bishop eucharist martyrdom",
            "description": "The seven letters of Ignatius of Antioch (middle recension), chapter by chapter on their oldest Greek manuscripts: Laur. Plut. 57.7 for six letters and Paris gr. 1451 for Romans.",
        },
        "texts": rows,
        "authors": [{
            "id": "ignatius-of-antioch", "name": "Ignatius of Antioch", "dates": "died c. 110 AD", "century": 2, "era": "Apostolic",
            "tradition": "christian", "language": "Greek",
            "bio": "Bishop of Antioch, who wrote seven letters on his way to martyrdom in Rome in the early second century.",
        }],
    }
    COLL.parent.mkdir(parents=True, exist_ok=True)
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
