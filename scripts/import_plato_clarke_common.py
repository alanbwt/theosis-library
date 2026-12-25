#!/usr/bin/env python3
"""
import_plato_clarke_common.py: shared builder for the complete dialogues of Plato's first
tetralogy (Euthyphro, Apology, Crito, Phaedo) on the Clarke Plato.

Used by scripts/import_plato-apology.py, import_plato-crito.py, import_plato-phaedo.py and
import_plato-euthyphro.py. Each of those holds only its own data (the page table read on the
images, the titles and the introductions) and calls build() here. This module writes nothing
by itself and holds no page data.

Chain of evidence
  1. SCAN     Oxford, Bodleian Library, MS. E. D. Clarke 39 (Plato 'B'), parchment, copied in 895
              by John the Calligrapher for Arethas of Patrae. Digital Bodleian IIIF manifest
              https://iiif.bodleian.ox.ac.uk/iiif/manifest/f57d074b-cff1-4172-8236-797c7b8f0403.json
              (CC BY-NC 4.0). One JPEG per manuscript page, long side 2,000 px, quality 82.
              Pinakes (diktyon 47776) lists the dialogues and their folios (Euthyphro 1-8,
              Apology 8-20v, Crito 20v-26, Phaedo 26-58); the exact first and last page of each
              was read on the images: Euthyphro 1r-7v, Apology 8r-20r, Crito 20v-26r (22 lines),
              Phaedo 26r (last 6 lines)-58r (first 8 lines).
  2. MAPPING  Own visual check, no interpolation. For every manuscript page the words of its
              first line and of its last line were read on the Bodleian photograph (crops at
              3,400 px page height) and found in Burnet's text. Each importer's PAGES table
              stores those words in Burnet's spelling (the copyist's spelling, accents and a few
              readings differ). build() finds every opening and closing in Burnet's text and
              stops if the close of one page is not followed at once by the opening of the next,
              so every letter of the dialogue is assigned to a page. A Stephanus section is
              linked to each page that carries part of it.
  3. GREEK    John Burnet, Platonis Opera I (Oxford, 1900; Perseus digitises the 1905 printing),
              Perseus canonical-greekLit tlg0059.tlg00N.perseus-grc2 (Euthyphro: perseus-grc1),
              CC BY-SA 4.0. Burnet's deletions <del> are shown in [ ], his additions <add> in < >.
              A speaker label repeated by Perseus where it splits one speech at a Stephanus page
              is shown once. A slip of the digital file that is not in the printed edition is
              corrected only through an importer's "source_fixes" table, which names it.
  4. ENGLISH  Harold North Fowler, Plato I: Euthyphro, Apology, Crito, Phaedo, Phaedrus (Loeb
              Classical Library, 1914), Perseus tlg0059.tlg00N.perseus-eng2. Published 1914, so
              public domain in the United States; Perseus digital text CC BY-SA 4.0. Fowler's
              footnotes are not reproduced. His Stephanus markers set the English section breaks.
"""
import html
import io
import json
import re
import time
import unicodedata
import urllib.request
from datetime import date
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
PERSEUS = "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0059/{w}/tlg0059.{w}.{ed}.xml"
PERSEUS_GH = "https://github.com/PerseusDL/canonical-greekLit/tree/master/data/tlg0059"
MANIFEST_URL = "https://iiif.bodleian.ox.ac.uk/iiif/manifest/f57d074b-cff1-4172-8236-797c7b8f0403.json"
OBJECT_URL = "https://digital.bodleian.ox.ac.uk/objects/f57d074b-cff1-4172-8236-797c7b8f0403/"
VIEWER = OBJECT_URL + "surfaces/{uuid}/"
PINAKES = "https://pinakes.irht.cnrs.fr/notices/cote/47776/"
LONG_SIDE = 2000
JPEG_QUALITY = 82
MS_SHORT = "Clarke 39"
MS_DESC = ("Oxford, Bodleian Library, MS. E. D. Clarke 39 (Plato 'B'), parchment, 34 lines to the page, copied in "
           "Constantinople in 895 by John the Calligrapher for Arethas of Patrae; brought from the monastery of "
           "St John on Patmos by E. D. Clarke in 1801. First tetralogy as read on the images: Euthyphro fol. 1r-7v, "
           "Apology fol. 8r-20r, Crito fol. 20v-26r, Phaedo fol. 26r-58r (contents also listed in Pinakes, diktyon 47776)")
MS_LICENSE = ("Photo: (c) Bodleian Libraries, University of Oxford. Terms of use: CC BY-NC 4.0 "
              "(https://digital.bodleian.ox.ac.uk/terms/)")
MS_PARAGRAPH = (
    "<p>The manuscript is Oxford, Bodleian Library, <strong>MS. E. D. Clarke 39</strong>, the <strong>Clarke Plato</strong>, "
    "known to editors as <strong>B</strong>. John the Calligrapher finished it in November 895 for Arethas of Patrae, later "
    "archbishop of Caesarea, who paid 21 gold pieces for it and wrote notes in its margins. It holds the first six "
    "tetralogies of Plato's works and is the oldest surviving manuscript of them. Edward Daniel Clarke bought it at the "
    "monastery of St John on Patmos in 1801. Each page has one column of 34 lines.</p>"
)

_last_request = [0.0]


def fetch(url, timeout=180):
    """GET with the library's User-Agent, at least 1.2 s after the previous request."""
    wait = 1.2 - (time.time() - _last_request[0])
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    finally:
        _last_request[0] = time.time()


def source_xml(key, tlg, ed):
    path = SRC_ROOT / key / f"tlg0059.{tlg}.{ed}.xml"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(fetch(PERSEUS.format(w=tlg, ed=ed)))
    return path


def manifest(key):
    """{folio: (IIIF image service, canvas uuid)} from the Digital Bodleian manifest (cached per key)."""
    path = SRC_ROOT / key / "iiif" / "clarke39-manifest.json"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(fetch(MANIFEST_URL))
    man = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for c in man["sequences"][0]["canvases"]:
        lab = c["label"]
        if lab.startswith("fol. "):
            out[lab[5:]] = (c["images"][0]["resource"]["service"]["@id"],
                            c["@id"].rsplit("/", 1)[1].replace(".json", ""))
    return out


def get_scan(key, folio, canvases, force=False):
    """One JPEG per manuscript page: long side 2,000 px, quality 82. Returns the path relative to scans/."""
    from PIL import Image
    out_dir = SCANS / key
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"clarke39-f{folio}.jpg"
    if not (path.exists() and path.stat().st_size > 50_000 and not force):
        svc, _ = canvases[folio]
        img = Image.open(io.BytesIO(fetch(f"{svc}/full/!{LONG_SIDE},{LONG_SIDE}/0/default.jpg"))).convert("RGB")
        assert max(img.size) <= LONG_SIDE, img.size
        img.save(path, quality=JPEG_QUALITY, optimize=True)
    return f"{key}/{path.name}"


# ---------------------------------------------------------------- text
# Perseus splits a long speech into several <said rend="merge"> (and quoted speech into several
# <q rend="merge">) at its Stephanus page divisions, repeating the speaker label each time. A merged
# <q> continues the quotation, so it gets no new opening mark, and the <q> it continues gets no
# closing mark. Repeated labels become "label_dup" in sections() and are not shown.
def _mark_continued_quotes(body):
    """ids of <q> elements whose quotation is continued by a later <q rend="merge"> at the same depth."""
    continued, events, counter = set(), [], [0]

    def walk(el, depth):
        tag = el.tag.replace(TEI, "")
        is_q = tag in ("q", "quote") and el.get("type") not in ("emph", "foreign", "mentioned")
        start = counter[0]
        counter[0] += 1
        for ch in el:
            walk(ch, depth + (1 if is_q else 0))
        if is_q:
            events.append((start, counter[0], depth, el))
        counter[0] += 1
    walk(body, 0)
    events.sort(key=lambda e: e[0])
    for i, (s, e, d, el) in enumerate(events):
        later = [x for x in events[i + 1:] if x[0] > e]
        nxt = next((x for x in later if x[2] == d), None)
        if not nxt or nxt[3].get("rend") != "merge":
            continue
        if all(x[3].get("rend") == "merge" for x in later if x[0] < nxt[0] and x[2] < d):
            continued.add(id(el))
    return continued


def _tokens(el, out, continued, qdepth=0):
    tag = el.tag.replace(TEI, "")
    if tag in ("note", "teiHeader", "head", "bibl"):
        if el.tail:
            out.append(("t", el.tail))
        return
    if tag == "milestone":
        if el.get("unit") == "section":
            out.append(("ms", el.get("n")))
        elif el.get("unit") == "para":
            out.append(("para", None))
    elif tag == "label":
        out.append(("label", "".join(el.itertext()).strip()))
    else:
        if tag == "p":
            out.append(("para", None))
        if tag == "l":
            out.append(("br", None))
        wrap = None
        if tag in ("q", "quote"):
            if el.get("type") in ("emph", "foreign", "mentioned"):
                wrap = ("em", "em")
            else:
                # outer quotation “ ”, a quotation inside it ‘ ’
                o, c = ("“", "”") if qdepth % 2 == 0 else ("‘", "’")
                wrap = ("" if el.get("rend") == "merge" else o, "" if id(el) in continued else c)
        elif tag in ("emph", "title"):
            wrap = ("em", "em")
        elif tag == "del":
            wrap = ("[", "]")
        elif tag == "add":
            wrap = ("<", ">")
        if wrap == ("em", "em"):
            out.append(("open", "em"))
        elif wrap and wrap[0]:
            out.append(("t", wrap[0]))
        if el.text:
            out.append(("t", el.text))
        for ch in el:
            _tokens(ch, out, continued,
                    qdepth + (1 if tag in ("q", "quote") and wrap != ("em", "em") else 0))
        if wrap == ("em", "em"):
            out.append(("close", "em"))
        elif wrap and wrap[1]:
            out.append(("t", wrap[1]))
    if el.tail:
        out.append(("t", el.tail))


def sections(path, fixes=()):
    """Return (ordered section ids, {id: [tokens]}) split at Stephanus section milestones.

    fixes: (old, new, n) triples applied to the XML in memory before parsing, for a slip in the
    digital file that is not in the printed edition. Each old string must occur exactly n times;
    the downloaded file stays as it came."""
    xml = Path(path).read_text(encoding="utf-8")
    for old, new, n in fixes:
        assert xml.count(old) == n, f"source fix expected {n} times, found {xml.count(old)}: {old!r}"
        xml = xml.replace(old, new)
    body = ET.fromstring(xml.encode("utf-8")).find(f".//{TEI}body")
    continued = _mark_continued_quotes(body)
    toks = []
    _tokens(body, toks, continued)
    last = None
    for i, (kind, v) in enumerate(toks):
        if kind == "label":
            who = v.rstrip(".").strip().lower()
            if who == last:
                toks[i] = ("label_dup", v)
            last = who
    order, secs, cur = [], {}, None
    pending = []
    for kind, v in toks:
        if kind == "ms":
            cur = v
            order.append(v)
            secs[v] = pending
            pending = []
        elif cur is None:
            # a speaker label or paragraph start that Perseus puts just before the first milestone
            if kind in ("label", "para"):
                pending.append((kind, v))
        else:
            secs[cur].append((kind, v))
    # A paragraph start, speaker label or opening quotation mark that stands just before a
    # milestone belongs to the section that follows; a closing mark just after one belongs
    # to the section before.
    def leads(tok):
        kind, v = tok
        return kind in ("para", "label", "label_dup") or (kind == "t" and not v.strip("“‘ \n\t\r"))

    def has_text(toks):
        return any(k == "t" and v.strip() for k, v in toks)

    for i, s in enumerate(order[:-1]):
        toks, nxt = secs[s], secs[order[i + 1]]
        k = len(toks)
        while k > 0 and leads(toks[k - 1]):
            k -= 1
        moved = toks[k:]
        if any(kind != "t" or v.strip() for kind, v in moved) and has_text(toks[:k]):
            secs[s] = toks[:k]
            secs[order[i + 1]] = moved + nxt
        nxt = secs[order[i + 1]]
        k = 0
        while k < len(nxt) and nxt[k][0] == "t" and not nxt[k][1].strip("”’ \n\t\r"):
            k += 1
        if any(v.strip() for _, v in nxt[:k]):
            secs[s] = secs[s] + nxt[:k]
            secs[order[i + 1]] = nxt[k:]
    return order, secs


def plain(items):
    """Plain text of a section without speaker labels: the words that stand in the manuscript."""
    parts = []
    for kind, v in items:
        if kind == "t":
            parts.append(v)
        elif kind in ("para", "br", "label", "label_dup"):
            parts.append(" ")
    return re.sub(r"\s+", " ", "".join(parts)).strip()


def to_html(items):
    """Section HTML: one <p> per speech or paragraph, speaker label at its head, <em> and verse breaks kept."""
    paras, cur, only_label = [], [], False
    open_em = 0

    def flush():
        txt = re.sub(r"\s+", " ", "".join(cur)).strip()
        txt = re.sub(r"^(<br>\s*)+", "", txt)
        if txt:
            paras.append(txt + "</em>" * open_em)

    for kind, v in items:
        if kind == "label":
            flush()
            cur = ["<em>" * open_em, html.escape(v, quote=False) + " "]
            only_label = True
        elif kind == "para":
            if not only_label:
                flush()
                cur = ["<em>" * open_em]
        elif kind == "br":
            if re.sub(r"<[^>]+>", "", "".join(cur)).strip():
                cur.append("<br>")
        elif kind == "open":
            cur.append("<em>")
            open_em += 1
        elif kind == "close":
            if open_em:
                cur.append("</em>")
                open_em -= 1
        elif kind == "label_dup":
            continue
        else:
            if v.strip():
                only_label = False
            cur.append(html.escape(v, quote=False))
    flush()
    out = []
    for p in paras:
        p = re.sub(r"<em>\s*</em>", "", p).strip()
        p = re.sub(r"\s+([,.;·:?!])", r"\1", p)
        p = re.sub(r"([“‘])\s+", r"\1", p)
        p = re.sub(r"\s+([”’])", r"\1", p)
        # a quotation that opens a verse line: the mark belongs at the head of the line, after the break
        p = re.sub(r"([“‘]+)(?:<br>\s*)+", r"<br>\1", p)
        p = re.sub(r"^(<br>\s*)+", "", p)
        # Perseus sometimes has no space between the end of a quotation and the next word
        p = re.sub(r"”(?=\w)", "” ", p)
        if re.sub(r"<[^>]+>", "", p).strip():
            out.append(f"<p>{p}</p>")
    return "\n".join(out)


def norm_letters(s):
    out = []
    for ch in s:
        base = "".join(c for c in unicodedata.normalize("NFD", ch) if not unicodedata.combining(c)).lower()
        base = base.replace("ς", "σ")
        if len(base) == 1 and "α" <= base <= "ω":
            out.append(base)
    return "".join(out)


def _outside(s):
    """Letters of a page opening / closing as recorded, without the bracketed part of a divided word
    (the part that stands on the neighbouring page)."""
    return norm_letters(re.sub(r"\([^)]*\)", "", s))


def full_text(order, g_secs):
    """Normalised letters of the whole dialogue and the offset at which each section starts."""
    sec_start, parts, pos = {}, [], 0
    for s in order:
        sec_start[s] = pos
        n = norm_letters(plain(g_secs[s]))
        parts.append(n)
        pos += len(n)
    return "".join(parts), sec_start


def locate_pages(full, pages, slack=0):
    """Letter span (start, end) of every page, from the words read on its first and last lines.

    The opening of each page must follow the close of the page before it with no letters between
    (pages[i].get('gap') letters allowed where the copyist's text is shorter or longer than Burnet's
    at the break; say why in the page's 'extra')."""
    spans, prev_end = [], None
    for i, p in enumerate(pages):
        q = _outside(p["first"])
        assert len(q) >= 12, f"opening too short to place: fol. {p['folio']}"
        lo = 0 if prev_end is None else max(0, prev_end - 400)
        at = full.find(q, lo)
        assert at >= 0, f"opening of fol. {p['folio']} not found in Burnet's text: {p['first']}"
        if prev_end is None:
            assert p.get("opens_dialogue") and at == 0, f"fol. {p['folio']}: first page must open the dialogue (found at {at})"
        else:
            gap = at - prev_end
            assert gap == p.get("gap", 0), f"fol. {p['folio']} opens {gap} letters after the close of fol. {pages[i - 1]['folio']}"
        z = _outside(p["last"])
        assert len(z) >= 12, f"closing too short to place: fol. {p['folio']}"
        zat = full.find(z, at)
        assert zat >= 0, f"closing of fol. {p['folio']} not found after its opening: {p['last']}"
        end = zat + len(z)
        assert 0 < end - at < 2600, f"fol. {p['folio']}: {end - at} letters between opening and closing (a page holds about 1,600)"
        spans.append((at, end))
        prev_end = end
    assert prev_end == len(full), f"last page closes at {prev_end}, dialogue has {len(full)} letters"
    return spans


def section_of(pos, order, sec_start):
    cur = order[0]
    for s in order:
        if sec_start[s] <= pos:
            cur = s
        else:
            break
    return cur


def folio_range(folios):
    return folios[0] if len(folios) == 1 else f"{folios[0]}-{folios[-1]}"


def scan_file(work, folio):
    """Scan path relative to site/assets/scans/. A page already held by another collection
    (work['shared_scans']: {folio: path}) is pointed at, not copied."""
    return work.get("shared_scans", {}).get(folio) or f"{work['key']}/clarke39-f{folio}.jpg"


def page_evidence(work, p, a_sec, z_sec):
    """One sentence per page: the words read on its first and last lines of the dialogue's text."""
    abbr = work["abbr"]
    s = f"fol. {p['folio']} begins ‹{p['first']}› ({abbr} {a_sec}) and ends ‹{p['last']}› ({abbr} {z_sec})"
    if p.get("extra"):
        s += "; " + p["extra"]
    return s


# ---------------------------------------------------------------- build
def build(work, force=False):
    key, name, abbr, tlg = work["key"], work["name"], work["abbr"], work["tlg"]
    greek_ed = work.get("greek_ed", "perseus-grc2")
    g_order, g_secs = sections(source_xml(key, tlg, greek_ed), [f[:3] for f in work.get("source_fixes", ())])
    e_order, e_secs = sections(source_xml(key, tlg, "perseus-eng2"))
    assert g_order == e_order, "Greek and English Stephanus sections differ"
    assert g_order[0] == work["range"][0] and g_order[-1] == work["range"][1], (g_order[0], g_order[-1])
    full, sec_start = full_text(g_order, g_secs)
    pages = work["pages"]
    spans = locate_pages(full, pages)

    canvases = manifest(key)
    files = {}
    for p in pages:
        f = p["folio"]
        if f in work.get("shared_scans", {}):
            files[f] = work["shared_scans"][f]
            assert (SCANS / files[f]).exists(), files[f]
        else:
            files[f] = get_scan(key, f, canvases, force)
    wanted = {Path(v).name for f, v in files.items() if f not in work.get("shared_scans", {})}
    for old in (SCANS / key).glob("*.jpg"):
        if old.name not in wanted:
            old.unlink()

    # Section -> pages that carry part of it
    sec_pages = {}
    for i, s in enumerate(g_order):
        a = sec_start[s]
        b = sec_start[g_order[i + 1]] if i + 1 < len(g_order) else len(full)
        sec_pages[s] = [j for j, (c, d) in enumerate(spans) if a < d and c < b]
        assert sec_pages[s], s
        assert len(sec_pages[s]) <= 2, (s, sec_pages[s])
    page_secs = [(section_of(c, g_order, sec_start), section_of(d - 1, g_order, sec_start)) for c, d in spans]
    evidence = [page_evidence(work, p, page_secs[j][0], page_secs[j][1]) for j, p in enumerate(pages)]

    steph = {}
    for s in g_order:
        steph.setdefault(int(re.match(r"\d+", s).group()), []).append(s)
    assert set(steph) == set(work["topics"]), sorted(set(steph) ^ set(work["topics"]))

    rows, n_sec = [], 0
    for order_n, (page, secs) in enumerate(sorted(steph.items()), 1):
        tid = f"verified-{key}-{page}"
        rng = f"{secs[0]}-{secs[-1]}" if len(secs) > 1 else secs[0]
        idx = sorted({j for s in secs for j in sec_pages[s]})
        folios = [pages[j]["folio"] for j in idx]
        topic = work["topics"][page]
        f_rng = folio_range(folios)

        translation = []
        for s in secs:
            js = sec_pages[s]
            fl = [pages[j]["folio"] for j in js]
            if len(js) == 1:
                where = f"{abbr} {s} stands on {MS_SHORT} fol. {fl[0]}."
            else:
                where = (f"{abbr} {s} starts on {MS_SHORT} fol. {fl[0]} and continues on fol. {fl[1]} "
                         f"(the page ends inside this section).")
            note = (f"{where} Checked on the image (words of the first and last line of each page read on the Bodleian "
                    f"photograph and found in Burnet's text, quoted in Burnet's spelling): "
                    + "; ".join(evidence[j] for j in js) + ". "
                    + " ".join(f"Fol. {pages[j]['folio']}: " + VIEWER.format(uuid=canvases[pages[j]['folio']][1]) for j in js))
            g_html, e_html = to_html(g_secs[s]), to_html(e_secs[s])
            assert g_html and e_html, (key, s)
            translation.append({
                "section": s,
                "original_ref": f"Plato, {name} {s}; {MS_SHORT} fol. {', '.join(fl)}",
                "original_text": g_html,
                "text": e_html,
                "scan_pages": [files[f] for f in fl],
                "scan_note": note,
            })
        n_sec += len(translation)

        page_list = "; ".join(html.escape(evidence[j], quote=False) for j in idx)
        intro = [f"<p>Stephanus page {page} of Plato's <em>{work['title_name']}</em> ({rng}): {html.escape(topic, quote=False)}.</p>"]
        intro.append(work["about"])
        intro.append(MS_PARAGRAPH)
        intro.append(
            f"<p>In the manuscript the <em>{work['title_name']}</em> fills fol. {work['folios']}. This page of text stands on "
            f"fol. {f_rng}. Each section below is linked to the manuscript page or pages that carry it. The mapping comes from "
            f"reading the first and last line of every page on the photographs and finding the words in Burnet's text: {page_list}.</p>")
        intro.append("<p>The Greek is John Burnet's critical text (Oxford, 1900), not a transcription of this manuscript; the "
                     "copyist's spelling, accents and occasional readings differ from it, and where a reading that differs was "
                     "seen at the top or foot of a page it is recorded with that page. The English is Harold North Fowler's "
                     "Loeb translation (1914).</p>")
        source = (f"Oxford, Bodleian Library, MS. E. D. Clarke 39 (Plato B, 895 AD) fol. {f_rng} via Digital Bodleian IIIF + "
                  f"Burnet's Greek (Perseus) + H. N. Fowler's English (Loeb 1914, Perseus)")
        description = (f"Plato, {name} {rng} ({topic}), shown on the Clarke Plato of 895 AD, fol. {f_rng}, "
                       f"with Burnet's Greek and H. N. Fowler's English.")
        entry = {
            "id": tid, "slug": tid,
            "title": f"Plato, {name} {rng}: {topic}",
            "language": "Greek (Burnet 1900) / English (H. N. Fowler 1914)",
            "source": source,
            "description": description,
            "introduction": "\n\n".join(intro),
            "translator_notes": [
                "Greek: John Burnet, Platonis Opera I (Oxford, 1900), via Perseus canonical-greekLit. It is a critical edition, so its wording can differ from the manuscript shown. Square brackets mark words Burnet deletes, angle brackets words he adds.",
            ] + [f[3] for f in work.get("source_fixes", ()) if f[3]] + [
                "English: Harold North Fowler, Plato I (Loeb Classical Library, 1914), via Perseus. Fowler's footnotes are not reproduced. Quotation marks stand where Perseus marks quoted speech.",
                "Stephanus sections (a-e) are those of the 1578 Stephanus edition as given by Burnet and Fowler; Fowler's section breaks can fall a few words away from Burnet's because English word order differs.",
            ],
            "translation": translation,
            "verification": {
                "scan_source": f"Bodleian Libraries, University of Oxford, Digital Bodleian (IIIF): {OBJECT_URL} (fol. {f_rng})",
                "scan_license": MS_LICENSE,
                "scan_manuscript": MS_DESC,
                "scan_mapping": ("Own visual check on the images: the words of the first and last line of every page of the dialogue "
                                 "were read on the Bodleian photographs and located in Burnet's text; the close of each page is "
                                 "followed at once by the opening of the next. Each Stephanus section is linked to the page or "
                                 "pages that contain it. The words read are quoted in each section's scan_note. Pinakes "
                                 "(diktyon 47776) lists the dialogue and its folios; its first and last page were read on the images."),
                "scan_mapping_urls": [PINAKES, MANIFEST_URL] + [VIEWER.format(uuid=canvases[f][1]) for f in folios],
                "scan_local_paths": [files[f] for f in folios],
                "original_text_source": f"John Burnet, Platonis Opera I (Oxford, 1900; Perseus digitises the 1905 printing), Perseus canonical-greekLit tlg0059.{tlg}.{greek_ed} ({PERSEUS_GH}/{tlg})",
                "original_text_license": "edition public domain; Perseus digital text CC BY-SA 4.0",
                "translation_source": f"Harold North Fowler, Plato I: Euthyphro, Apology, Crito, Phaedo, Phaedrus (Loeb Classical Library, Harvard University Press / Heinemann, 1914), Perseus tlg0059.{tlg}.perseus-eng2 ({PERSEUS_GH}/{tlg})",
                "translation_license": "public domain in the US (first published 1914, before 1931); Perseus digital text CC BY-SA 4.0",
                "translator": "H. N. Fowler (1914)",
                "verified_date": TODAY,
            },
        }
        (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
        rows.append({
            "id": tid, "slug": tid, "order": order_n, "title": entry["title"], "author_id": "plato",
            "language": "Greek", "era": "Classical", "tradition": "greek", "category": "philosophy",
            "date_approx": work["date_approx"], "century": -4,
            "source": source, "description": description, "themes": work["themes"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": files[f], "caption": f"{MS_SHORT} fol. {f}"} for f in folios]},
        })
    for f in PUB_DIR.glob(f"verified-{key}-*.json"):
        if f.stem not in {r["id"] for r in rows}:
            f.unlink()
    coll = {"collection": work["collection"], "texts": rows}
    (COLL_DIR / f"{key}.json").write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    own = len([f for f in files if f not in work.get("shared_scans", {})])
    print(f"{key}: {len(rows)} entries, {n_sec} sections, {len(pages)} manuscript pages "
          f"({own} image files in site/assets/scans/{key}/, {len(pages) - own} shared)")
    return rows
