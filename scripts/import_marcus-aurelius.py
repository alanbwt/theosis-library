#!/usr/bin/env python3
"""
import_marcus-aurelius.py: Marcus Aurelius, Meditations (To Himself), on Vat. gr. 1950, the only
complete manuscript of the work.

One entry per book (verified-marcus-aurelius-book-NN), one section per chapter. Each chapter is
linked to the manuscript page or pages that carry it.

Chain of evidence
  1. SCAN     Vatican City, Biblioteca Apostolica Vaticana, Vat. gr. 1950 (paper, first half of the
              14th century; "A" of the editors), second part of the volume (fol. 280-548). DigiVatLib
              IIIF manifest https://digi.vatlib.it/iiif/MSS_Vat.gr.1950.pt.2/manifest.json , served
              openly; images (c) Biblioteca Apostolica Vaticana. One JPEG per manuscript page: the
              library's full image (1,575 x 2,326 px) fetched once and reduced to a long side of
              2,000 px, quality 82. The Meditations fill fol. 341r-392v (read on the images: 341r opens
              with 1.1, 392v carries the end of 12.36, a closing epigram and then the title and
              opening of Epictetus' Handbook).
  2. MAPPING  Own visual check, no interpolation. For every manuscript page the first and last
              written lines were read on the photograph (the library's full-size image, enlarged)
              and found in Leopold's text. PAGES below stores, for each page, the words of its
              first and last line in Leopold's spelling and the number of written lines counted on
              the image. build() finds every opening and closing in Leopold's text and stops unless
              the close of each page is followed at once by the opening of the next, so every letter
              of every book built is assigned to a page. A chapter is linked to each page that
              carries part of it.
  3. GREEK    J. H. Leopold, M. Antoninus Imperator Ad Se Ipsum (1908), Perseus canonical-greekLit
              tlg0562.tlg001.perseus-grc2 (CC BY-SA 4.0). Leopold's deletions <del> are shown in
              [ ]; they are written in the manuscript. His own supplements <add> are shown in
              ⟨ ⟩; they are not written in the manuscript. Passages that Leopold's apparatus reports
              as left out by the copyist of this manuscript ("om. A") are handled by NOT_ON_PAGE:
              the words are taken out of the Greek and the English and the same short bracket stands
              in both (rule 21 of the collection spec).
  4. ENGLISH  C. R. Haines, The Communings with Himself of Marcus Aurelius Antoninus (Loeb Classical
              Library, 1916), from the proofread transcription at English Wikisource
              (Marcus Aurelius (Haines 1916)/Book N, fetched through the MediaWiki API and cached in
              data/sources/marcus-aurelius/haines/). First published 1916, so public domain in the
              United States. Haines' footnotes are not reproduced.

Run:  python3 scripts/import_marcus-aurelius.py [--force]     (--force downloads the page images again)
"""
import html
import io
import json
import re
import sys
import time
import unicodedata
import urllib.request
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = ROOT / "data" / "sources"
PUB_DIR = ROOT / "translations" / "published"
COLL_DIR = ROOT / "data" / "collections"
SCANS = ROOT / "site" / "assets" / "scans"
TODAY = date.today().isoformat()
TEI = "{http://www.tei-c.org/ns/1.0}"
UA = "TheosisLibrary/1.0 (non-commercial research)"

KEY = "marcus-aurelius"
MS_PART = "MSS_Vat.gr.1950.pt.2"
MANIFEST_URL = f"https://digi.vatlib.it/iiif/{MS_PART}/manifest.json"
VIEW_URL = f"https://digi.vatlib.it/view/{MS_PART}"
VIEWER = VIEW_URL + "/{n:04d}"
PERSEUS_GREEK = ("https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/"
                 "tlg0562/tlg001/tlg0562.tlg001.perseus-grc2.xml")
PERSEUS_GH = "https://github.com/PerseusDL/canonical-greekLit/tree/master/data/tlg0562/tlg001"
WS_PAGE = "Marcus_Aurelius_(Haines_1916)/Book_{n}"
WS_API = ("https://en.wikisource.org/w/api.php?action=parse&page=" + WS_PAGE +
          "&prop=text|revid&format=json&formatversion=2")
WS_URL = "https://en.wikisource.org/wiki/" + WS_PAGE
LONG_SIDE = 2000
JPEG_QUALITY = 82
MS_SHORT = "Vat. gr. 1950"
MS_LICENSE = ("Images copyright Biblioteca Apostolica Vaticana (stated in the DigiVatLib IIIF manifest and printed on "
              "each image); served openly by DigiVatLib for study. Used with credit in a non-commercial library.")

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
def folio_label(folio):
    """'389bis-r' -> the manifest's label '389r.[02.fn.0000]' (a second leaf numbered 389)."""
    m = re.fullmatch(r"(\d+)bis-([rv])", folio)
    return f"{m.group(1)}{m.group(2)}.[02.fn.0000]" if m else folio


def manifest(key=KEY):
    """{manifest label: (IIIF image service, image number in the viewer)} for Vat. gr. 1950 pt. 2 (cached per key)."""
    path = SRC_ROOT / key / "iiif" / "vatgr1950-pt2-manifest.json"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(fetch(MANIFEST_URL))
    man = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for c in man["sequences"][0]["canvases"]:
        out[c["label"]] = (c["images"][0]["resource"]["service"]["@id"],
                           int(c["@id"].rsplit("/p", 1)[1]))
    return out


def scan_name(folio):
    return f"vatgr1950-f{folio}.jpg"


def get_scan(key, folio, canvases, force=False):
    """One JPEG per manuscript page: the full image, reduced to a long side of 2,000 px, quality 82."""
    from PIL import Image
    out_dir = SCANS / key
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / scan_name(folio)
    if not (path.exists() and path.stat().st_size > 50_000 and not force):
        svc, _ = canvases[folio_label(folio)]
        img = Image.open(io.BytesIO(fetch(f"{svc}/full/full/0/default.jpg"))).convert("RGB")
        if max(img.size) > LONG_SIDE:
            f = LONG_SIDE / max(img.size)
            img = img.resize((round(img.width * f), round(img.height * f)), Image.LANCZOS)
        img.save(path, quality=JPEG_QUALITY, optimize=True)
    return f"{key}/{path.name}"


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


SUPPLEMENT_RE = re.compile(r"⟨[^⟨⟩]*⟩")


def page_letters(plain):
    """Normalised letters of the words the manuscript page carries: the editor's own supplements ⟨ ⟩
    and bracketed notes about words left out by the copyist are not counted; words the editor
    deletes [ ] are (they are written on the page)."""
    s = SUPPLEMENT_RE.sub(" ", plain)
    s = re.sub(r"\[[^\[\]]*[A-Za-z][^\[\]]*\]", " ", s)       # an English note in brackets
    return norm_letters(s)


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
        if tag == "p":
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
        if tag == "p" and self.cur is not None:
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
