#!/usr/bin/env python3
"""
import_marcus-aurelius.py: Marcus Aurelius, Meditations (To Himself): the extracts from books 1-9 on
Darmstadt, Universitaets- und Landesbibliothek, Hs 2773.

One entry per book, one section per chapter. Only chapters that were read on the photographs are built.

Chain of evidence
  1. SCAN     Darmstadt, ULB, Hs 2773 (Codex miscellaneus graecus, paper, 14th century; siglum D of the
              editors), fol. 348v-358v. IIIF manifest https://iiifserv.ulb.tu-darmstadt.de/iiif/Hs-2773.json ,
              licence given there: CC0 1.0. Each library image shows two facing pages (image n: left fol. (n-2)v,
              right fol. (n-1)r); one JPEG per manuscript page is cut from it, without the library's footer
              band and never enlarged. The modern folio numbers 349, 353, 354, 356 were read on the images.
  2. MAPPING  Own visual check: all 21 pages were read in full against Leopold's Greek. BREAKS gives the words
              that end one page and open the next; build() finds them next to each other in the Greek.
              The omissions of this copy (CUTS) were read on the images and, where A. I. H. Stich (Teubner,
              1903) reports the reading of D, compared with his apparatus.
              Not built: 7.63 and 7.70, which this copy rewords, and everything it does not contain.
  3. GREEK    J. H. Leopold, M. Antoninus Imperator Ad Se Ipsum (1908), Perseus canonical-greekLit
              tlg0562.tlg001.perseus-grc2 (CC BY-SA 4.0). [ ] words the editor deletes, < > (angle brackets)
              words he supplies.
  4. ENGLISH  C. R. Haines, The Communings with Himself of Marcus Aurelius Antoninus (Loeb, 1916), from the
              proofread transcription at English Wikisource (cached in data/sources/marcus-aurelius/haines/).
              Published 1916: public domain in the United States. Footnotes are left out.

The only complete manuscript, Vat. gr. 1950, is not used: the holder's terms do not allow its photographs
to be reproduced without authorisation.

Run:  python3 scripts/import_marcus-aurelius.py [--force]     (--force cuts the page images again)
"""
import html
import io
import json
import re
import sys
import time
import unicodedata
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = ROOT / "data" / "sources"
PUB_DIR = ROOT / "translations" / "published"
COLL_DIR = ROOT / "data" / "collections"
SCANS = ROOT / "site" / "assets" / "scans"
VERIFIED = "2026-12-24"
TEI = "{http://www.tei-c.org/ns/1.0}"
UA = "TheosisLibrary/1.0 (non-commercial research)"

KEY = "marcus-aurelius"
MANIFEST_URL = "https://iiifserv.ulb.tu-darmstadt.de/iiif/Hs-2773.json"
IMAGE_URL = "https://tudigit.ulb.tu-darmstadt.de/image/Hs-2773/3/{n:04d}.jpg"
VIEW_URL = "https://tudigit.ulb.tu-darmstadt.de/show/Hs-2773/{n:04d}"
PERSEUS_GH = "https://github.com/PerseusDL/canonical-greekLit/tree/master/data/tlg0562/tlg001"
WS_PAGE = "Marcus_Aurelius_(Haines_1916)/Book_{n}"
WS_API = ("https://en.wikisource.org/w/api.php?action=parse&page=" + WS_PAGE +
          "&prop=text|revid&format=json&formatversion=2")
WS_URL = "https://en.wikisource.org/wiki/" + WS_PAGE
JPEG_QUALITY = 85
MARK = "[words found in other copies are not in this one]"

_last_request = [0.0]


def fetch(url, timeout=180):
    """GET with the library's User-Agent, at least 1.5 s after the previous request. An HTTP error
    (403, 429, ...) is raised, never retried or worked around."""
    wait = 1.5 - (time.time() - _last_request[0])
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    finally:
        _last_request[0] = time.time()


# ---------------------------------------------------------------- images
def image_no(folio):
    n = int(folio[:-1])
    return n + 2 if folio.endswith("v") else n + 1


_spreads = {}


def get_scan(folio, force=False):
    from PIL import Image
    out_dir = SCANS / KEY
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"darmstadt2773-f{folio}.jpg"
    if force or not path.exists():
        n = image_no(folio)
        if n not in _spreads:
            _spreads[n] = Image.open(io.BytesIO(fetch(IMAGE_URL.format(n=n)))).convert("RGB")
        im = _spreads[n]
        assert im.size == (2384, 1943), (n, im.size)
        box = (0, 0, 1200, 1765) if folio.endswith("v") else (1165, 0, 2384, 1765)
        im.crop(box).save(path, quality=JPEG_QUALITY, optimize=True)
    return f"{KEY}/{path.name}"


# ---------------------------------------------------------------- Greek (Perseus TEI)
def norm_letters(s):
    out = []
    for ch in s:
        base = "".join(c for c in unicodedata.normalize("NFD", ch) if not unicodedata.combining(c)).lower()
        base = base.replace("ς", "σ")
        if len(base) == 1 and "α" <= base <= "ω":
            out.append(base)
    return "".join(out)


def _greek_tokens(el, out):
    """Flatten a TEI element: ('t', text), ('para',), ('br',), and editorial marks as text."""
    tag = el.tag.replace(TEI, "")
    if tag in ("note", "head", "bibl", "sic"):
        if el.tail:
            out.append(("t", el.tail))
        return
    if tag == "p":
        out.append(("para", None))
    if tag in ("lb", "l"):
        out.append(("br", None))
    opener, closer = {"del": ("[", "]"), "add": ("⟨", "⟩")}.get(tag, ("", ""))
    if opener:
        out.append(("t", opener))
    if el.text:
        out.append(("t", el.text))
    for ch in el:
        _greek_tokens(ch, out)
    if closer:
        out.append(("t", closer))
    if el.tail:
        out.append(("t", el.tail))


def tokens_html(toks):
    """One <p> per paragraph; verse lines broken with <br>."""
    paras, cur = [], []
    for kind, v in toks:
        if kind == "para":
            paras.append(cur)
            cur = []
        elif kind == "br":
            if "".join(cur).strip():
                cur.append("<br>")
        else:
            cur.append(html.escape(v, quote=False))
    paras.append(cur)
    out = []
    for p in paras:
        s = re.sub(r"\s+", " ", "".join(p)).strip()
        s = re.sub(r"\s+([,.;·:])", r"\1", s)
        s = re.sub(r"\s*<br>\s*", "<br>", s)
        s = re.sub(r"^(<br>)+|(<br>)+$", "", s)
        if re.sub(r"<[^>]+>", "", s).strip():
            out.append(f"<p>{s}</p>")
    return "\n".join(out)


def tokens_plain(toks):
    return re.sub(r"\s+", " ", "".join(v if k == "t" else " " for k, v in toks)).strip()


def greek_units(path, unit_levels):
    """[(ref, tokens)] in document order. unit_levels: the textpart subtypes that make up a ref,
    e.g. ('book', 'chapter') -> '4.3', ('chapter',) -> '29'."""
    body = ET.parse(path).getroot().find(f".//{TEI}body")
    out = []

    def walk(el, ref):
        for ch in el:
            if ch.tag == TEI + "div" and ch.get("subtype") in unit_levels:
                r = ref + [ch.get("n")]
                if len(r) == len(unit_levels):
                    toks = []
                    _greek_tokens(ch, toks)
                    out.append((".".join(r), toks))
                else:
                    walk(ch, r)
            elif ch.tag == TEI + "div":
                walk(ch, ref)
    walk(body, [])
    return out


# ---------------------------------------------------------------- English (Haines, Wikisource HTML)
class _Haines(HTMLParser):
    """Paragraphs of the translation: footnote marks, page numbers, headers and notes are skipped."""
    SKIP_CLASSES = ("reference", "references", "reflist", "pagenum", "ws-header", "wst-header", "mw-editsection",
                    "wst-center", "mw-heading", "ws-noexport", "wst-dhr")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.paras, self.cur, self.skip, self.stack = [], None, 0, []

    def handle_starttag(self, tag, attrs):
        if tag in ("br", "link", "img", "hr", "meta"):
            if tag == "br" and self.cur is not None and not self.skip:
                self.cur.append("\n")
            return
        cls = dict(attrs).get("class", "") or ""
        skipping = bool(self.skip) or tag in ("style", "ol", "h2", "sup") or any(c in cls for c in self.SKIP_CLASSES)
        self.stack.append((tag, skipping and not self.skip))
        if skipping:
            self.skip += 1 if not self.skip else 0
            return
        if tag == "p" or "tiInherit" in cls:            # the verse quotations stand in a div of their own
            self.cur = []
        elif tag == "i" and self.cur is not None:
            self.cur.append("<em>")

    def handle_endtag(self, tag):
        if tag in ("br", "link", "img", "hr", "meta"):
            return
        while self.stack:
            t, started_skip = self.stack.pop()
            if started_skip:
                self.skip = 0
            if t == tag:
                break
        if self.skip:
            return
        if tag in ("p", "div") and self.cur is not None:
            self.paras.append("".join(self.cur))
            self.cur = None
        elif tag == "i" and self.cur is not None:
            self.cur.append("</em>")

    def handle_data(self, data):
        if not self.skip and self.cur is not None:
            self.cur.append(html.escape(data, quote=False))


def haines_json(n):
    path = SRC_ROOT / KEY / "haines" / f"book-{n:02d}.json"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(fetch(WS_API.format(n=n)))
    return json.loads(path.read_text(encoding="utf-8"))["parse"]


def haines_chapters(n):
    """{chapter number: [paragraph html]} of book n, and the Wikisource revision id."""
    parsed = haines_json(n)
    p = _Haines()
    text = parsed["text"]
    start = text.find('class="prp-pages-output"')          # the transcribed pages; the page header stands before
    assert start > 0, f"Haines book {n}: no transcribed pages in the Wikisource HTML"
    p.feed(text[text.rfind("<div", 0, start):])
    chapters, cur = {}, None
    for raw in p.paras:
        s = re.sub(r"[ \t\r\f\v\u200b\u00a0]+", " ", raw).strip()
        s = re.sub(r"\s*\n\s*", "<br>", s)
        s = re.sub(r"^(<br>)+|(<br>)+$", "", s).strip()
        if not re.sub(r"<[^>]+>", "", s).strip():
            continue
        m = re.match(r"(\d+)\.\s+", s)
        if m and int(m.group(1)) == (cur or 0) + 1:
            cur = int(m.group(1))
            chapters[cur] = [s[m.end():]]
        else:
            assert cur is not None, f"Haines book {n}: text before chapter 1: {s[:60]!r}"
            chapters[cur].append(s)
    return chapters, parsed.get("revid")


# ---------------------------------------------------------------- what stands on which page
FOLIOS = ["348v", "349r", "349v", "350r", "350v", "351r", "351v", "352r", "352v", "353r", "353v", "354r", "354v",
          "355r", "355v", "356r", "356v", "357r", "357v", "358r", "358v"]
# folio: chapters that begin on it, in the order of the page
BEGIN = {
    "348v": "1.7 1.8 1.9 1.10 1.11 1.12", "349r": "1.13 1.14 1.15 1.16", "349v": "2.1 2.2 2.3",
    "350r": "2.4 2.5 2.6 2.7 2.8 2.9 2.10 2.11", "350v": "2.12 2.13 2.14", "351r": "2.15 2.16 2.17 3.1",
    "351v": "3.2 3.3", "352r": "3.4 3.5 3.6", "352v": "4.2 4.3", "353r": "4.4 4.7 4.8 4.19 4.20",
    "353v": "4.21 4.35 4.36 4.43 4.46", "354r": "4.47 4.50 5.1 5.2", "354v": "5.3 5.4 5.5 5.6", "355r": "5.9 5.10",
    "355v": "5.14 5.28 5.31 5.33 6.1", "356r": "6.2 6.3 6.4 6.5 6.6 6.7 6.8 6.9 6.10 6.11 6.12 6.15 6.16",
    "356v": "6.17 6.18 6.19 6.21 6.22", "357r": "7.28 7.29 7.55 7.59 7.60 7.61 7.71 7.74 8.8 8.9 8.10 8.12",
    "357v": "8.36 8.50 8.51", "358r": "8.54 8.55 9.2 9.3 9.4 9.5 9.6 9.7",
    "358v": "9.21 9.22 9.23 9.24 9.25 9.29 9.30 9.31"}
# chapters that run over a page end: chapter -> (last words of the page | first words of the next page)
BREAKS = {
    "1.16": "ὀλίγιστα ἰατρικῆς χρῄζειν | ἢ φαρμάκων καὶ ἐπιθεμάτων", "2.3": "ταῦτά σοι | ἀρκείτω",
    "2.11": "κακῷ γάρ σε οὐκ ἂν | περιβάλοιεν", "2.14": "ὁμοειδῆ καὶ ἀνακυκλούμενα | καὶ οὐδὲν διαφέρει",
    "3.1": "ἀριθμοὺς ἀκριβοῦν | καὶ τὰ προφαινόμενα", "3.6": "δικαιοσύνης, ἀληθείας | σωφροσύνης, ἀνδρείας",
    "4.3": "πνεύματι ἡ διάνοια | ἐπειδὰν ἅπαξ", "4.20": "ἑαυτοῦ τὸν ἔπαινον | οὔτε γοῦν χεῖρον",
    "5.2": "ἀπαλεῖψαι πᾶσαν | φαντασίαν", "5.6": "οὐδὲ οἶδεν ὃ πεποίηκεν | ἀλλὰ ὅμοιός ἐστιν",
    "5.10": "φυσικὴν λύσιν καὶ μὴ | ἀσχάλλειν", "6.16": "ὅμοιον τῷ ἀποκρίνειν | τὰ περιττώματα",
    "8.51": "ἐν τῷ βίῳ ἀσχολεῖσθαι | Κτείνουσι"}

# Words this copy does not carry: chapter -> [(Greek, [English pieces])]. "A … B" = everything from A to B.
# None instead of a list: Haines has no words for it, the bracket is set at the end.
CUTS = {
    "1.7": [("μηδὲ τὰ τοιαῦτα ποιεῖν", [", nor commit any such breach of good taste"]),
            ("οἷον τὸ ὑπʼ … μου γραφέν", [", like his own letter written to my mother from Sinuessa"]),
            ("ἀκριβῶς ἀναγινώσκειν … ὁλοσχερῶς", ["to read with minute care … superficial bird's-eye view;"]),
            ("ὧν οἴκοθεν μετέδωκεν", [", which he supplied me with out of his own library"])],
    "1.9": [("καὶ τὸ παράδειγμα τοῦ οἴκου τοῦ πατρονομουμένου", [", and the example of a household patriarchally governed"])],
    "1.13": [("οἷα τὰ περὶ … ἀπομνημονευόμενα", [", as it is recorded that Domitius did of Athenodotus"])],
    "1.14": [("Θρασέαν, Ἑλβίδιον,", ["Thrasea, Helvidius,"]), ("ἢ τί οὐ θέλει", ["or did not"])],
    "1.15": [("καὶ ὅτι οὔτε ᾠήθη … αὑτὸν ὑπολαβεῖν", ["and that no one could have thought … a better man than he;"])],
    "1.16": [("καὶ ἡ κοινονοημοσύνη … χρείας τινὰς ἀπολειφθέντων", ["And his public spirit, … had kept them away;"]),
             ("ἀλλ’ οὐ τὸ προαπέστη … προχείροις φαντασίαις", ["; nay his never desisting … off-hand impressions"]),
             ("καὶ τὸ μηδὲ ἄν τινα … ἑαυτοῦ καὶ ἄλλων", ["and no one could charge him … affairs and those of others"]),
             ("καὶ διανομαῖς", [", and in congiaria"]),
             ("ἡ ἀπὸ Λωρίου … τῇ νόσῳ τῇ Μαξίμου", ["His robe came up … the illness of Maximus"])],
    "2.2": [("οὐ δέδοται, ἀλλ’ ὡς", [": it is not allowed. But as one"])],
    "2.15": [("δῆλα μὲν γὰρ … δέχηται", ["For obvious indeed … as far as it is true"])],
    "2.17": [("ἡ δὲ οὐσία ῥέουσα, ἡ δὲ αἴσθησις ἀμυδρά,", ["its substance streaming away, its perception dim,"]),
             ("Τὰ ἐν Καρνούντῳ", None)],
    "3.4": [("(ἤτοι γὰρ ἄλλου ἔργου στέρῃ)", ["For verily thou dost hereby cut thyself off from other work, that is,"]),
            ("οἵγε οὐδὲ αὐτοὶ ἑαυτοῖς ἀρέσκονται", [", who in fact cannot even win their own approval"])],
    "4.3": [("εἴωθας δὲ καὶ σὺ τὰ τοιαῦτα μάλιστα ποθεῖν", [", and thou too art wont to long intensely for such things"]),
            ("ἐξόν, ἧς ἂν ὥρας ἐθελήσῃς,", ["when thou canst at a moment's notice"])],
    "4.8": [("τοῦτο οὐδὲ τὸν βίον αὐτοῦ χείρω ποιεῖ", ["cannot make his life worse either,"])],
    "4.36": [("τοῦτο δὲ λίαν ἰδιωτικόν", [", a view beyond measure unphilosophical"])],
    "4.50": [("Ἰδιωτικὸν μέν, ὅμως δὲ ἀνυστικὸν βοήθημα πρὸς", ["An unphilosophical, but none the less an effective, help to"]),
             ("εἶτα ἐξηνέχθησαν … τριγερηνίου", ["were at last carried … are as one"])],
    "5.1": [("σοὶ δὲ αἱ κοινωνικαὶ πράξεις εὐτελέστεραι φαίνονται", ["dost thou deem the acts of a social being of less worth"])],
    "5.5": [("τὸ φερέπονον,", ["endurance of toil,"])],
    "5.9": [("καὶ ἀσμενίζειν … τὴν φιλοσοφίαν ἐπανιέναι", [", and rejoice if on the whole … as to a schoolmaster,"])],
    "5.28": [("Οὔτε τραγῳδὸς οὔτε πόρνη", ["Neither tragedian nor harlot"])],
    "5.31": [("πόσα δὲ ἔνδοξα παρεῖδες", [", forgone what ambitions"])],
    "5.33": [("αὐτὸ δὲ τὸ ψυχάριον … σβέσιν εἴτε μετάστασιν", ["and the poor soul itself … extinction or translation"])],
    "6.15": [("Τὰ μὲν σπεύδει … στῆναι οὐκ ἔξεστιν", ["Some things are hastening … prize so highly"])],
    "7.29": [("ἐννόησον τὴν ἐσχάτην … ἡ ἁμαρτία ὑπέστη", ["Meditate on thy last hour. … him that did the wrong"])],
    "7.60": [("κινήσει μήτε ἐν", ["movement or"])],
    "7.61": [("κατὰ τὸ πρὸς τὰ … καὶ ἀπτὼς ἑστάναι", [", for it requires of us … however unforeseen"])],
    "8.10": [("Ἡ μετάνοιά ἐστιν … καλῷ καὶ ἀγαθῷ ἀνδρί", ["Repentance is a sort of … by the true good man;"])],
    "9.2": [("καὶ τρυφῆς καὶ τύφου γενόμενον ἐξ ἀνθρώπων", ["from mankind", "and luxury and arrogance"]),
            ("καθὸ ζῷά ἐστιν, ἐκείνη δὲ ἀνθρώπων,", ["and affects their life, the former for human beings"])],
    "9.3": [("θᾶττον ἔλθοις,", ["Tarry not,"])],
    "9.4": [("ἑαυτὸν ἀδικεῖ, ἑαυτὸν,", ["is unjust to himself, for he"])],
    "9.6": [("ὑπόληψις καταληπτικὴ καὶ ἡ παροῦσα", ["The present assumption rightly apprehended,"])],
    "9.29": [("Χειμάρρους ἡ τῶν … ἀνθρώπια· μυξῶν μεστά", ["The World-Cause is as … Drivellers all"]),
             ("ὕπαγε νῦν καὶ Ἀλέξανδρον … με κατακέκρικε μιμεῖσθαι", ["Go to now and … condemned me to copy them"])],
    "9.31": [("ἐν τοῖς παρὰ τὴν ἐκ … σοι κατὰ φύσιν ὄν", ["in all that thine own … in accordance with thy nature"])],
}

# Wording of the page that differs from the edition, and so from the English.
VARIANTS = {
    "1.7": "The page opens in words of its own: ‹ὁ Ῥούστικος μὲν Μάρκον πεπαίδευκε› (‘Rusticus taught Marcus’).",
    "1.8": "The page opens ‹ὁ δ’ Ἀπολλώνιος›.", "1.9": "The page opens ‹ὁ δὲ Σέξτος›.",
    "1.10": "The page opens ‹ὁ δὲ γραμματικὸς Ἀλέξανδρος›.", "1.11": "The page adds ‹μεμάθηκε› (‘he learned’) after the name.",
    "1.14": "The page has ‹αὐτοῦ›, ‘his’ brother.",
    "1.16": "After the bracket at the public works the page has ‹τοῖς τοιούτοις ἀνθρώποις› (‘such people’) where the edition has ‹ὅ ἐστιν ἀνθρώπου›.",
    "2.5": "Where the edition has ‹καὶ δικαιότητος› (‘and justice’) the page has ‹μὴ διὰ σκαιότητος›.",
    "2.6": "The page has ‹βραχὺς γὰρ ὁ βίος ἑκάστῳ› (‘short is the life of each’) where the edition has ‹εἷς›.",
    "2.17": "The page has ‹βραχύς› (‘short’) where the edition has ‹στιγμή› (‘a point’).",
    "3.4": "The words ‹τί νῦν διανοῇ› stand in the margin.",
    "4.3": "The page has ‹σὺ δ’ εἰς ἑαυτὸν ἀναχωρεῖν› near the beginning; ‹ὁ κόσμος ἀλλοίωσις› stands in the margin.",
    "4.46": "The page leaves out the one word ‹ἐγκυροῦσι› (‘they encounter’).",
    "5.6": "The words ‹μὴ παρὰ τοῦτο› stand in the margin.",
    "5.33": "The page then runs ‹τί δὲ ἄλλο ἀρκεῖ ἕως ὁ καιρὸς τῆς μεταστάσεως ἐφίσταται ἢ θεοὺς μὲν σέβειν›.",
    "7.59": "The page has the plural ‹τῶν ἀγαθῶν›.",
    "8.55": "The same chapter is also written, without its first words, in a box at the top of fol. 354r.",
    "9.3": "The page has ‹τὰ τοιαῦτα δόγματα› where the edition has ‹τὰ αὐτὰ›.",
    "9.21": "The copyist wrote the words ‹μέτιθι νῦν ἐπὶ ἡλικίαν ... μήτι δεινόν› twice.",
    "9.31": "The page, and the extracts, break off at ‹δικαιότης δὲ›.",
}

# Slips of the Wikisource transcription, corrected after the scan of the printed book (archive.org thecommuningswit00marcuoft).
SLIPS = {(1, 16): ("and his and his habit", "and his habit"), (5, 5): ("art. content", "art content"),
         (8, 51): ("limit from limb", "limb from limb"), (9, 3): (",.yet", ", yet")}

BOOKS = {
    1: ("what-he-learned-from-others", "what he learned from others",
        "What Marcus owed to Rusticus, Apollonius, Sextus, Alexander the Grammarian, Fronto, Alexander the Platonist, Catulus, Severus, Maximus and his adoptive father, the emperor Antoninus Pius.",
        ["gratitude", "epictetus", "antoninus-pius"]),
    2: ("say-to-thyself-at-daybreak", "say to thyself at daybreak",
        "Chapters 1 to 17: meeting difficult people without anger, body, breath and ruling reason, the shortness of life, the present moment as all that can be lost, and philosophy as the one guide.",
        ["death", "providence", "reason"]),
    3: ("while-the-mind-is-still-clear", "while the mind is still clear",
        "Chapters 1 to 6: making haste while the understanding lasts, the beauty of things that ripen and age, great men who died, thoughts one could speak aloud, and choosing the better part.",
        ["old-age", "beauty", "reason"]),
    4: ("the-retreat-within", "the retreat within",
        "Extracts from book 4: the retreat into one's own soul, the universe as one city, fame, the souls of the dead, change in all things, time as a river, and sayings of Heraclitus.",
        ["soul", "change", "heraclitus"]),
    5: ("rising-for-a-man-s-work", "rising for a man's work",
        "Extracts from book 5: getting up in the morning, virtues that need no talent, doing good as the vine bears grapes, returning to philosophy, and waiting for the end with a good grace.",
        ["work", "kindness", "philosophy"]),
    6: ("providence-or-confusion", "providence or confusion",
        "Extracts from book 6: the reason that orders all things, the best way of taking vengeance, providence or a medley of atoms, court and philosophy, life as breath, and what is truly of value.",
        ["providence", "reason", "truth"]),
    7: ("dig-within", "dig within",
        "Extracts from book 7: gathering oneself in, wiping out imagination, following nature, the spring of good within, life as wrestling, and never tiring of being helped by helping.",
        ["nature", "self-control", "kindness"]),
    8: ("a-bitter-cucumber", "a bitter cucumber",
        "Extracts from book 8: what is always in one's power, no complaint about life at court, regret and pleasure, the burden of the present only, brambles in the path, the clear spring, and the harm that wickedness does.",
        ["present", "nature", "evil"]),
    9: ("do-not-despise-death", "do not despise death",
        "Extracts from book 9: the plague of the mind, death as a work of nature, wrong done by leaving undone, the changes of a life, one's part in the community, and the view from above.",
        ["death", "change", "justice"]),
}


def tidy_html(s):
    return re.sub(r"\s+([,.;·:])", r"\1", re.sub(r"[ \t]+", " ", s)).strip()


def take_out(text, piece, where):
    """Replace one passage by the bracket; 'A … B' runs from A to B."""
    def rx(p):
        return r"\s+".join(re.escape(w) for w in p.split())
    pat = r".*?".join(rx(p) for p in piece.split("…"))
    hits = list(re.finditer(pat, text, re.S))
    assert len(hits) == 1, f"{where}: {piece!r} found {len(hits)} times"
    a, b = hits[0].span()
    cut = text[a:b]
    return text[:a] + (" " if a and text[a - 1] not in " >" else "") + MARK + (" " if text[b:b + 1].isalnum() else "") + text[b:], re.sub(r"<[^>]+>", " ", cut)


def fix_paras(s):
    """A passage taken out over several paragraphs leaves the outer <p> ... </p> intact; drop empty ones."""
    s = re.sub(r"<p>\s*</p>\n?", "", s)
    assert s.count("<p>") == s.count("</p>"), s[:200]
    return s


def build_sections():
    greek = dict(greek_units(SRC_ROOT / KEY / "tlg0562.tlg001.perseus-grc2.xml", ("book", "chapter")))
    english = {b: haines_chapters(b)[0] for b in BOOKS}
    out = []
    for fi, folio in enumerate(FOLIOS):
        for ref in BEGIN[folio].split():
            b, c = map(int, ref.split("."))
            g = tokens_html(greek[ref])
            paras = english[b][c]
            if (b, c) in SLIPS:
                old, new = SLIPS[(b, c)]
                assert sum(p.count(old) for p in paras) == 1, (ref, old)
                paras = [p.replace(old, new) for p in paras]
            if ref == "8.51":
                paras = [p.replace("<br>", " ") for p in paras]
            e = "\n".join(f"<p>{p}</p>" for p in paras)
            named = []
            for gp, eps in CUTS.get(ref, []):
                g, cut = take_out(g, gp, ref + " Greek")
                named.append(cut)
                for ep in eps or []:
                    e, _ = take_out(e, ep, ref + " English")
                if eps is None:
                    e = re.sub(r"</p>$", f" {MARK}</p>", e)
            if ref == "2.2":                       # keep the editor's own brackets apart from ours
                g = g.replace(f"σπῶ. {MARK} ἤδη ἀποθνῄσκων]", f"σπῶ.] {MARK} [ἤδη ἀποθνῄσκων]")
                assert f"] {MARK} [" in g
            g, e = fix_paras(tidy_html(g)), fix_paras(tidy_html(e))
            g, e = (re.sub(r"([.;:?!·](?:</p>\s*<p>)?\s*" + re.escape(MARK) + r")[.]", r"\1", x) for x in (g, e))
            pages, turn = [folio], None
            if ref in BREAKS:
                last, nxt = (x.strip() for x in BREAKS[ref].split("|"))
                body = norm_letters(re.sub(r"<[^>]+>", " ", g).replace(MARK, " "))
                assert body.count(norm_letters(last) + norm_letters(nxt)) == 1, (ref, BREAKS[ref])
                pages, turn = [folio, FOLIOS[fi + 1]], (last, nxt)
            out.append(dict(ref=ref, book=b, greek=g, english=e, pages=pages, turn=turn, named=named))
    return out


def fol(fs):
    return f"fol. {fs[0]}" if len(fs) == 1 else f"fol. {fs[0]}-{fs[-1]}"


def short(s, n=5):
    w = re.sub(r"\s+", " ", s).strip(" ,.;·").split()
    return " ".join(w) if len(w) <= 2 * n + 1 else " ".join(w[:n]) + " ... " + " ".join(w[-n:])


def ends(s):
    w = re.sub(r"<[^>]+>|[\[\]⟨⟩†]", " ", s.replace(MARK, " ")).split()
    return " ".join(w[:4]).strip(" ,.;·"), " ".join(w[-4:]).strip(" ,.;·")


def note(s):
    a, z = ends(s["greek"])
    t = f"Hs 2773 {fol(s['pages'])}: chapter {s['ref']}, from ‹{a}› to ‹{z}› (Leopold's spelling)."
    if s["turn"]:
        t += f" The page turns after ‹{s['turn'][0]}›; fol. {s['pages'][1]} opens with ‹{s['turn'][1]}›."
    if s["named"]:
        t += " This copy leaves out " + "; ".join(f"‹{short(x)}›" for x in s["named"]) + "; the bracket stands there in both columns."
    if s["ref"] in VARIANTS:
        t += " " + VARIANTS[s["ref"]]
    return t + " The hand is small and shortens most words. Viewer: " + VIEW_URL.format(n=image_no(s["pages"][0]))


def main():
    force = "--force" in sys.argv
    secs = build_sections()
    order_ok = [tuple(map(int, s["ref"].split("."))) for s in secs]
    assert order_ok == sorted(order_ok)
    rows = []
    for b, (slug, name, desc, themes) in BOOKS.items():
        mine = [s for s in secs if s["book"] == b]
        folios = sorted({f for s in mine for f in s["pages"]}, key=FOLIOS.index)
        files = {f: get_scan(f, force) for f in folios}
        chaps = ", ".join(s["ref"].split(".")[1] for s in mine)
        tid = f"verified-{KEY}-{b:02d}-{slug}"
        title = f"Marcus Aurelius, Meditations, book {b} (extracts): {name}"
        source = (f"Darmstadt, ULB, Hs 2773 {fol(folios)} via Digitale Sammlungen Darmstadt + Leopold Greek (1908, Perseus)"
                  " + C. R. Haines English (Loeb 1916, Wikisource)")
        intro = (
            "<p>Marcus Aurelius was Roman emperor from 161 to 180 CE. He wrote these notes to himself in Greek, partly on campaign "
            f"on the Danube, to keep the teaching of the Stoics before his mind. {desc}</p>\n\n"
            "<p>The pages shown are from Darmstadt, Universitäts- und Landesbibliothek, Hs 2773, a Greek miscellany of the 14th "
            "century. On fol. 348v-358v its scribe copied extracts from books 1 to 9 of the <em>Meditations</em>. This entry gives "
            f"the chapters of book {b} that stand there ({chaps}), on {fol(folios)}; the other chapters of the book are not in this manuscript "
            "or are not shown. Every page was read against the printed Greek. The Greek is Leopold's edition (1908), not a transcription; the scribe "
            "shortens words and sometimes whole sentences. Where he leaves words out, they are taken out of the Greek and the English "
            "and the same bracket marks the place in both. The English is by C. R. Haines (1916).</p>\n\n"
            "<p>The complete work survives in only one manuscript, Vat. gr. 1950 in the Vatican Library, whose photographs may not be "
            "reproduced without permission, so they are not shown here.</p>")
        entry = {
            "id": tid, "slug": tid, "title": title,
            "language": "Greek (Leopold) / English (C. R. Haines, 1916)", "source": source,
            "description": f"{desc} On a 14th-century manuscript in Darmstadt, Hs 2773, {fol(folios)}.",
            "introduction": intro,
            "translator_notes": [
                "Greek: J. H. Leopold, M. Antoninus Imperator Ad Se Ipsum (1908), Perseus digital text. Words the editor deletes stand in [ ]; words he supplies stand in ⟨ ⟩ and are not written in the manuscript; † marks a passage he thinks corrupt.",
                "English: C. R. Haines, The Communings with Himself of Marcus Aurelius Antoninus (Loeb Classical Library, 1916), from the transcription at English Wikisource; his footnotes are left out.",
            ],
            "translation": [{
                "section": s["ref"],
                "original_ref": f"Marcus Aurelius, Meditations {s['ref']}; Darmstadt, Hs 2773 {fol(s['pages'])}",
                "original_text": s["greek"], "text": s["english"],
                "scan_pages": [files[f] for f in s["pages"]], "scan_note": note(s),
            } for s in mine],
            "verification": {
                "scan_source": f"Universitäts- und Landesbibliothek Darmstadt, Digitale Sammlungen, Hs 2773, IIIF manifest {MANIFEST_URL} ({fol(folios)}); one page cut from each image of two facing pages",
                "scan_license": "CC0 1.0 (stated in the IIIF manifest); Universitäts- und Landesbibliothek Darmstadt",
                "scan_manuscript": "Darmstadt, Universitäts- und Landesbibliothek, Hs 2773 (Codex miscellaneus graecus; siglum D of the editors), 14th century; extracts from Marcus Aurelius on fol. 348v-358v",
                "scan_mapping": "Own visual check: all 21 pages fol. 348v-358v read on enlarged crops of the photographs against Leopold's Greek; every chapter was found on the page named, the words on both sides of each page turn are given in the scan_note, and passages missing on the page were listed and compared with the readings of D in Stich's apparatus (Teubner, 1903)",
                "scan_mapping_urls": [MANIFEST_URL, "https://tudigit.ulb.tu-darmstadt.de/show/Hs-2773", "https://archive.org/details/markouantninoua00marc"],
                "scan_local_paths": [files[f] for f in folios],
                "original_text_source": f"Leopold 1908, Perseus canonical-greekLit tlg0562.tlg001.perseus-grc2 ({PERSEUS_GH})",
                "original_text_license": "Edition public domain; Perseus digital text CC BY-SA 4.0",
                "translation_source": f"C. R. Haines, The Communings with Himself of Marcus Aurelius Antoninus (Loeb Classical Library, 1916), {WS_URL.format(n=b)}",
                "translation_license": "Public domain in the United States (published 1916)",
                "translator": "C. R. Haines", "verified_date": VERIFIED,
            },
        }
        (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        rows.append({
            "id": tid, "slug": tid, "order": b, "title": title, "author_id": "marcus-aurelius", "language": "Greek",
            "era": "Roman Empire", "tradition": "greek", "category": "philosophy",
            "date_approx": "c. 170-180 CE (composition); manuscript 14th century", "century": 2,
            "source": source, "description": entry["description"],
            "themes": ["marcus-aurelius", "meditations", "stoicism"] + themes + ["greek", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": files[f], "caption": f"Darmstadt, Hs 2773 fol. {f}"} for f in folios]},
        })
        print(f"  {tid}: {len(mine)} sections, {fol(folios)}")
    coll = {"collection": {
        "key": KEY, "prefix": f"verified-{KEY}-", "label": "Marcus Aurelius: Meditations (extracts)", "group": "Rome", "date_sort": 175,
        "author_name": "Marcus Aurelius (121-180 CE); Darmstadt manuscript of the 14th century",
        "source_url": "https://tudigit.ulb.tu-darmstadt.de/show/Hs-2773",
        "critical_edition": "Leopold (1908), via Perseus", "translator_name": "C. R. Haines (Loeb, 1916)",
        "original_lang_label": "Greek · Leopold", "original_lang_code": "grc", "edition_label": "",
        "search_terms": "marcus aurelius antoninus meditations to himself communings stoic stoicism emperor philosophy rusticus epictetus heraclitus nature providence atoms darmstadt",
        "description": f"Extracts from books 1 to 9 of the Meditations of Marcus Aurelius, {len(secs)} chapters, on a 14th-century Greek manuscript in Darmstadt (Hs 2773), with Leopold's Greek and the 1916 English of C. R. Haines."},
        "texts": rows, "authors": []}
    (COLL_DIR / f"{KEY}.json").write_text(json.dumps(coll, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"  {len(secs)} sections in {len(rows)} entries")


if __name__ == "__main__":
    main()
