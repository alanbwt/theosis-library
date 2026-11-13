#!/usr/bin/env python3
"""
import_odyssey.py: Homer, Odyssey, on Florence, Biblioteca Medicea Laurenziana, Plut. 32.24
(10th century, parchment, 234 folios), the oldest Odyssey manuscript with published images.

One entry per book; one section per manuscript page. Only books whose every page has been
verified (data/sources/odyssey/page_map.json, "complete_books") are built. A book in
"partial_books" (book 24: the codex ends at 24.103) is built for the lines the manuscript holds.

Chain of evidence
  1. SCAN     BML Teca Digitale (CONTENTdm IIIF), manifest
              https://cdm21059.contentdm.oclc.org/iiif/plutei:735325/manifest.json
              ("Homeri Odyssea", 901-1000; rights CC BY-NC-SA). Folio labels are taken from the
              manifest; images are requested at 1800 px wide.
  2. MAPPING  data/sources/odyssey/page_map.json: for every page the first and last verse were
              read on the image (strips of the top and bottom lines, zoomed crops where the
              edge is curled or stained) and matched to the Greek; consecutive pages were checked
              for continuity. Most pages carry 24-28 lines.
  3. GREEK    A. T. Murray, Homer: The Odyssey (Loeb, 1919), Perseus canonical-greekLit
              tlg0012.tlg002.perseus-grc2 (CC BY-SA 4.0).
  4. ENGLISH  A. T. Murray (Loeb, 1919; public domain in the US), Perseus
              tlg0012.tlg002.perseus-eng3, which marks every fifth line; the prose is cut at
              those marks and each five-line block is placed with the page holding its middle line,
              except at the page breaks in ENGLISH_CUTS, where it is cut at Murray's sentence ends
              (QC fix 2026-11-12) and the scan_note gives the exact English line range.

Book 24.104-548 (added 2026-11-12): Laur. Plut. 32.24 ends at 24.103, so the rest of book 24 is a second
entry (verified-odyssey-book-24-104-548) on Florence, BML, Plut. 32.4 (parchment, 15th century; Iliad,
Odyssey, Batrachomyomachia, Hymns), manifest https://cdm21059.contentdm.oclc.org/iiif/2/plutei:1417798/manifest.json.
Each page there has 36 lines; the first and last line of fol. 439v-445v were read on the images and the lines
counted (B24B_PAGES); 24.533 is not on fol. 445v. The English (Murray 1919, Perseus) is cut at the sentence end,
or the start of the speech, nearest each page break (B24B_CUTS); every section states its exact English range.

Usage:  python3 scripts/import_odyssey.py [--force]   (--force re-downloads scans)
"""
import argparse
import io
import json
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

from PIL import Image

KEY = "odyssey"
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / KEY
PUB = ROOT / "translations" / "published"
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
TEI = "{http://www.tei-c.org/ns/1.0}"
GREEK_XML = SRC / "tlg0012.tlg002.perseus-grc2.xml"
ENGLISH_XML = SRC / "tlg0012.tlg002.perseus-eng3.xml"
GITHUB = "https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0012/tlg002/"
MANIFEST = "https://cdm21059.contentdm.oclc.org/iiif/plutei:735325/manifest.json"
RECORD = "https://cdm21059.contentdm.oclc.org/digital/collection/plutei/id/735325"
MS = "Laur. Plut. 32.24"
MS_LONG = ("Florence, Biblioteca Medicea Laurenziana, Plut. 32.24 (parchment, 10th century, 234 folios; "
           "the oldest manuscript of the Odyssey with published images)")
BOOK_TITLES = {
    1: "Athena visits Telemachus", 2: "The assembly in Ithaca", 3: "Telemachus at Pylos",
    4: "Telemachus at Sparta", 5: "Calypso and the raft", 6: "Nausicaa", 7: "The palace of Alcinous",
    8: "The games of the Phaeacians", 9: "The Cyclops", 10: "Aeolus, the Laestrygonians and Circe",
    11: "The land of the dead", 12: "The Sirens, Scylla and Charybdis, the cattle of the Sun",
    13: "Odysseus reaches Ithaca", 14: "In the hut of Eumaeus", 15: "Telemachus returns",
    16: "Father and son", 17: "Odysseus in his own hall as a beggar", 18: "The beggar Irus",
    19: "Penelope and the beggar; the scar", 20: "Portents for the suitors", 21: "The bow",
    22: "The slaying of the suitors", 23: "Penelope and Odysseus", 24: "The suitors in Hades; Laertes; peace",
}


def fetch(url, tries=6):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "TheosisLibrary/1.0 (non-commercial research)"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            if len(data) > 20000:
                return data
        except Exception:
            pass
        time.sleep(3 + 4 * i)
    raise RuntimeError(f"download failed: {url}")


def services():
    cache = SRC / "laur-32-24-manifest.json"
    if not cache.exists():
        cache.write_bytes(fetch(MANIFEST))
    d = json.loads(cache.read_text(encoding="utf-8"))
    out = {}
    for c in d["sequences"][0]["canvases"]:
        m = re.search(r"Carta(?: bianca)?: (\d+[rv])$", c["label"])
        if m:
            out[m.group(1)] = c["images"][0]["resource"]["service"]["@id"]
    return out


def scan_name(folio):
    return f"laur-32-24-f{folio}.jpg"


def get_scan(folio, svc, force=False):
    path = SCAN_DIR / scan_name(folio)
    if path.exists() and not force:
        return path
    img = Image.open(io.BytesIO(fetch(f"{svc[folio]}/full/1800,/0/default.jpg"))).convert("RGB")
    img.save(path, quality=85)
    return path


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# English cut at Murray's sentence ends instead of his five-line marks (QC 2026-11-12). Key: (book,
# folio of the page whose English begins at the cut). Value: (opening words of the sentence that begins
# the page's English, which occurrence in the book (from 0), the line that sentence begins in, the last
# line rendered by the previous page's English, note for both pages' scan_notes).
ENGLISH_CUTS = {
    (3, "19v"): ("Now when they had tasted the inner parts", 0, 9, 8,
                 "At the break between fol. 19r (Greek to 3.8) and fol. 19v (Greek from 3.9) the English is cut where "
                 "Murray's sentence for 3.9 begins (Now when they had tasted ...), so both pages' English ends and begins "
                 "with the same line as the Greek."),
    (13, "129v"): ("But now I know not where to bestow", 0, 207, 206,
                   "At the break between fol. 129r (Greek to 13.206) and fol. 129v (Greek from 13.207) the English is cut "
                   "where Murray's sentence for 13.207 begins (But now I know not where ...), the same line as the Greek."),
    (13, "130r"): ("And tell me this also truly", 0, 232, 231,
                   "At the break between fol. 129v (Greek to 13.231) and fol. 130r (Greek from 13.232) the English is cut "
                   "where Murray's sentence for 13.232 begins (And tell me this also truly ...), the same line as the Greek."),
    (13, "134r"): ("So when the two had thus taken counsel", 0, 439, 438,
                   "Murray's sentence for 13.436-438 (And about him she cast ... slung by a twisted cord.) runs across the "
                   "break between fol. 133v (Greek to 13.437) and fol. 134r (Greek from 13.438); it is given whole with "
                   "fol. 133v, so the English of fol. 133v ends with 13.438 and that of fol. 134r begins with 13.439."),
    (21, "214r"): ("“Telemachus, the stranger", 0, 424, 423,
                   "At the break between fol. 213v (Greek to 21.423) and fol. 214r (Greek from 21.424) the English is cut "
                   "where Odysseus' speech begins (“Telemachus, the stranger ...), the same line as the Greek."),
    (22, "221r"): ("And as he pondered this seemed to him the better course", 0, 338, 337,
                   "Murray's sentence for 22.332-337 (He stood with the clear-toned lyre ... clasp the knees of Odysseus in "
                   "prayer.) runs across the break between fol. 220v (Greek to 22.336) and fol. 221r (Greek from 22.337); it "
                   "is given whole with fol. 220v, so the English of fol. 220v ends with 22.337 and that of fol. 221r begins "
                   "with 22.338."),
    (22, "221v"): ("So he spoke, and Medon, wise of heart", 0, 361, 360,
                   "Murray's sentence for 22.361-363 (So he spoke, and Medon ... black fate.) runs across the break between "
                   "fol. 221r (Greek to 22.361) and fol. 221v (Greek from 22.362); it is given whole with fol. 221v, so the "
                   "English of fol. 221r ends with 22.360 and that of fol. 221v begins with 22.361."),
    (24, "232r"): ("He held in his hands his wand", 0, 2, 2,
                   "Line 24.2 holds the end of one sentence and the start of the next (ἀνδρῶν μνηστήρων· | ἔχε δὲ ῥάβδον); "
                   "Murray's sentence for 24.2-5 (He held in his hands his wand ... they followed gibbering.) runs across "
                   "the break between fol. 231v (Greek 24.1-2) and fol. 232r (Greek from 24.3) and is given whole with "
                   "fol. 232r, so the English of fol. 231v is 24.1 and the first words of 24.2 (... the spirits of the "
                   "wooers.) and that of fol. 232r begins in 24.2."),
}


def english_note(book, f, eb, cut_info):
    """scan_note sentence on the English of a page: its exact line range and how it was cut."""
    a, b = eb[0][0], eb[-1][1]
    notes = [c[1] for c in (cut_info.get(f), cut_info.get(("end", f))) if c]
    if not notes:
        return f" English blocks here: {', '.join(f'{x}-{y}' for x, y, t in eb)}."
    out = f" English here: {book}.{a}-{b}. " + " ".join(dict.fromkeys(notes))
    if len(notes) == 1:
        out += (" At the page's other break the English follows Murray's five-line marks (a block that crosses "
                "the break goes with the page holding its middle line).")
    return out


def greek_book(book):
    root = ET.parse(GREEK_XML).getroot()
    for d in root.iter(f"{TEI}div"):
        if d.get("subtype") == "book" and d.get("n") == str(book):
            out = {}
            for l in d.iter(f"{TEI}l"):
                n = l.get("n")
                if n and n.isdigit():
                    txt = "".join(t for e in [l] for t in e.itertext())
                    out[int(n)] = re.sub(r"\s+", " ", txt).strip()
            return out
    raise KeyError(book)


def english_book(book):
    """[(start_line, text)] blocks cut at Murray's line milestones and card (paragraph) starts."""
    root = ET.parse(ENGLISH_XML).getroot()
    bdiv = next(d for d in root.iter(f"{TEI}div") if d.get("subtype") == "book" and d.get("n") == str(book))
    blocks = [[1, ""]]

    def walk(e):
        for c in e:
            tag = c.tag.replace(TEI, "")
            if tag == "milestone" and c.get("unit") == "line":
                n = int(c.get("n"))
                if blocks[-1][1].strip():
                    blocks.append([n, ""])
                else:
                    blocks[-1][0] = n
            elif tag == "div" and c.get("subtype") == "card":
                n = int(c.get("n"))
                if blocks[-1][1].strip():
                    blocks.append([n, ""])
                else:
                    blocks[-1][0] = n
                walk(c)
            elif tag == "note":
                pass
            else:
                blocks[-1][1] += c.text or ""
                walk(c)
            blocks[-1][1] += c.tail or ""
    walk(bdiv)
    out = []
    for n, t in blocks:
        t = re.sub(r"\s+", " ", t).strip()
        if not t:
            continue
        if out and out[-1][0] == n:
            out[-1] = (n, out[-1][1] + " " + t)
        else:
            out.append((n, t))
    return out


def build(force=False):
    pm = json.loads((SRC / "page_map.json").read_text(encoding="utf-8"))
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    svc = services()
    partial = {int(k): v for k, v in pm.get("partial_books", {}).items()}
    rows, books = [], list(pm["complete_books"]) + sorted(partial)
    pages = pm["pages"]
    for book in books:
        G = greek_book(book)
        full_len = len(G)
        E = english_book(book)
        cut = partial.get(book)
        if cut:
            # the manuscript breaks off: only lines 1..cut["last"] are on its pages
            G = {k: v for k, v in G.items() if k <= cut["last"]}
            E = [(a, t) for a, t in E if a <= cut["last"]]
        bpages = [p for p in pages if any(s["book"] == book for s in p["segments"])]
        main = [p for p in bpages if not p.get("replacement")]
        # every edition line of the book is on exactly one (original) page
        where = {}
        for p in main:
            for s in p["segments"]:
                if s["book"] == book:
                    for k in range(s["first"], s["last"] + 1):
                        assert k not in where, (book, k)
                        where[k] = p["folio"]
        missing = sorted(set(G) - set(where))
        assert not missing, (book, missing[:10])
        for p in bpages:
            get_scan(p["folio"], svc, force)
        # English blocks -> page by middle line
        flat = []
        for i, (a, t) in enumerate(E):
            b = (E[i + 1][0] - 1) if i + 1 < len(E) else (cut["english_last"] if cut else max(G))
            b = max(a, b)
            mid = (a + b) // 2
            f = where.get(mid) or where.get(a)
            flat.append([f, a, b, t])
        # sentence cuts (ENGLISH_CUTS): the page's English begins with the sentence opening with the phrase
        order = [p["folio"] for p in main]
        cut_info = {}
        for (bk, fol), (phrase, occ, start, prev_end, cnote) in ENGLISH_CUTS.items():
            if bk != book:
                continue
            hits = [i for i, x in enumerate(flat) if phrase in x[3]]
            i = hits[occ]
            f0, a0, b0, t0 = flat[i]
            k = t0.index(phrase)
            if t0[:k].strip():
                flat[i:i + 1] = [[f0, a0, prev_end, t0[:k].strip()], [fol, start, b0, t0[k:]]]
                j = i + 1
            else:
                flat[i] = [fol, start, b0, t0]
                j = i
            fi = order.index(fol)
            prev = order[fi - 1]
            for x in range(len(flat)):
                if x < j and flat[x][0] == fol:
                    flat[x][0] = prev
                elif x >= j and flat[x][0] == prev:
                    flat[x][0] = fol
            cut_info[fol] = (start, cnote)
            cut_info.setdefault(("end", prev), (prev_end, cnote))
        eng_at = {}
        for f, a, b, t in flat:
            eng_at.setdefault(f, []).append((a, b, t))
        sections = []
        for idx, p in enumerate(main):
            f = p["folio"]
            seg = next(s for s in p["segments"] if s["book"] == book)
            ks = [k for k in range(seg["first"], seg["last"] + 1) if k in G]
            gtxt = "<br>".join(f"<sup>{k}</sup>{esc(G[k])}" for k in ks)
            eb = eng_at.get(f, [])
            etxt = "<p>" + " ".join(f"<sup>{a}</sup>{esc(t)}" for a, b, t in eb) + "</p>" if eb else \
                "<p><em>The English for these lines is given with the neighbouring page (Murray's prose is divided every five lines).</em></p>"
            scans = [f"{KEY}/{scan_name(f)}"]
            extra = ""
            rep = [r for r in bpages if r.get("replacement") and any(s["book"] == book and s["first"] <= seg["first"] <= s["last"] for s in r["segments"])]
            for r in rep:
                scans.append(f"{KEY}/{scan_name(r['folio'])}")
                extra += f" The same lines are also on fol. {r['folio']}, shown second: {r['note']}"
            others = [f"{s['book']}.{s['first']}-{s['last']}" for s in p["segments"]]
            # "begins"/"ends" in page_map name the first/last verse actually written on the page
            # when an edition line at the page edge is omitted by the scribe (it stays in the range)
            fw = " ".join(G[p.get("begins", seg["first"])].split()[:4])
            lw = " ".join(G[p.get("ends", seg["last"])].split()[-4:])
            prev_p = main[idx - 1] if idx > 0 else None
            next_p = main[idx + 1] if idx + 1 < len(main) else None
            cont = ""
            if prev_p:
                ps = prev_p["segments"][-1]
                cont += f" Fol. {prev_p['folio']} ends with {ps['book']}.{ps['last']}."
            if next_p:
                ns = next_p["segments"][0]
                cont += f" Fol. {next_p['folio']} begins with {ns['book']}.{ns['first']}."
            onpage = f" The page holds {', '.join(others)}." if len(p["segments"]) > 1 else ""
            note = (f"{MS}, fol. {f}: Odyssey {book}.{seg['first']}-{seg['last']}, begins ‹{fw}›, ends ‹{lw}›"
                    + (f" (the first line written on the page is {book}.{p['begins']})" if "begins" in p else "")
                    + (f" (the last line written on the page is {book}.{p['ends']})" if "ends" in p else "") + ". "
                    f"Checked on the image: first and last lines read and matched to the Greek.{cont}{onpage}"
                    + (f" {p['note']}" if p.get("note") else "") + extra
                    + (english_note(book, f, eb, cut_info) if eb else "")
                    + (f" {cut['english_note']}" if cut and eb and eb[-1][1] > cut["last"] else ""))
            sections.append({
                "section": f"fol. {f}",
                "original_ref": f"Odyssey {book}.{seg['first']}-{seg['last']}; {MS}, fol. {f}",
                "original_text": gtxt, "text": etxt,
                "scan_pages": scans, "scan_note": note,
            })
        tid = f"verified-{KEY}-book-{book}"
        span = f", lines 1-{cut['last']}, where the manuscript ends" if cut else ""
        title = f"Homer, Odyssey, Book {book}: {BOOK_TITLES[book]}" + (f" (lines 1-{cut['last']})" if cut else "")
        fols = [s["section"].replace("fol. ", "") for s in sections]
        intro = (
            f"<p>The <em>Odyssey</em>, composed around 700 BCE and attributed to Homer, tells of Odysseus' ten-year journey home from Troy and his return to Ithaca. "
            f"<strong>Book {book}</strong> ({full_len} lines): {esc(BOOK_TITLES[book])}.</p>"
            + (f"<p>{esc(cut['intro'])}</p>" if cut else "")
            + f"<p>The page photographs are from {esc(MS_LONG)}, in the Biblioteca Medicea Laurenziana's Teca Digitale. "
            f"This book is on fol. {fols[0]}-{fols[-1]}; each section below is one page, with its first and last line as read on the photograph. "
            "Many pages carry interlinear glosses and a few marginal notes in later hands.</p>"
            "<p>The Greek is A. T. Murray's Loeb text (1919) via Perseus, not a transcription of this manuscript, whose wording differs in places. "
            "The English is Murray's prose translation (1919), divided every five lines; at a page break a five-line block goes with the page holding most of it, "
            "except at the page breaks where a section's note says the English is cut at the end of Murray's sentence. Each section's note gives its English line range.</p>"
            "<p>Where the scribe left out a line, wrote one in the margin, changed the order or added a line not in Murray's text, the section's note on the photograph says so; the Greek and English shown are Murray's full text for the page's range.</p>"
        )
        pub = {
            "id": tid, "slug": tid, "title": title,
            "language": "Ancient Greek / English",
            "source": f"{MS} (BML Teca Digitale IIIF) + Murray Greek (Loeb 1919, Perseus) + Murray English (Loeb 1919, Perseus)",
            "description": f"Book {book} of Homer's Odyssey ({BOOK_TITLES[book]}{span}), page by page on the 10th-century Florence manuscript Laur. Plut. 32.24, with Greek and English.",
            "introduction": intro,
            "translator_notes": [
                "Greek: A. T. Murray, Homer: The Odyssey (Loeb Classical Library, 1919), via Perseus.",
                "English: A. T. Murray's translation in the same edition; his footnotes are omitted.",
            ],
            "translation": sections,
            "verification": {
                "scan_source": f"Biblioteca Medicea Laurenziana, Teca Digitale (IIIF): {RECORD} ; manifest {MANIFEST}",
                "scan_license": "CC BY-NC-SA, as stated in the Teca Digitale record; images © Biblioteca Medicea Laurenziana, Florence",
                "scan_manuscript": MS_LONG,
                "scan_mapping": "First and last line of every page read on the page image and matched to the Greek, with continuity checked between consecutive pages (data/sources/odyssey/page_map.json; details in each section's scan_note).",
                "scan_mapping_urls": [RECORD, MANIFEST],
                "scan_local_paths": list(dict.fromkeys(x for s in sections for x in s["scan_pages"])),
                "original_text_source": f"A. T. Murray, Homer: The Odyssey (Loeb, 1919), Perseus canonical-greekLit tlg0012.tlg002.perseus-grc2 ({GITHUB}tlg0012.tlg002.perseus-grc2.xml)",
                "original_text_license": "edition public domain; Perseus digital text CC BY-SA 4.0",
                "translation_source": f"A. T. Murray, Homer: The Odyssey (Loeb, 1919), Perseus tlg0012.tlg002.perseus-eng3 ({GITHUB}tlg0012.tlg002.perseus-eng3.xml)",
                "translation_license": "public domain in the US (published 1919); Perseus digital text CC BY-SA 4.0",
                "translator": "A. T. Murray (1919)",
                "verified_date": TODAY,
            },
        }
        (PUB / f"{tid}.json").write_text(json.dumps(pub, indent=2, ensure_ascii=False), encoding="utf-8")
        rows.append({
            "id": tid, "slug": tid, "order": book, "title": title, "author_id": "homer",
            "language": "Ancient Greek", "era": "Classical", "tradition": "greek", "category": "literature",
            "date_approx": "c. 700 BCE (composition); manuscript 10th c.", "century": -8,
            "source": pub["source"], "description": pub["description"],
            "themes": ["homer", "odyssey", "odysseus", "epic", "greek", "manuscript", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": x, "caption": f"{MS}, fol. {x.split('-f')[-1][:-4]}"} for x in pub["verification"]["scan_local_paths"]]},
        })
        print(f"wrote {tid}: {len(sections)} sections")
    rows.append(build_24b(force))
    coll = {
        "collection": {
            "key": KEY, "prefix": f"verified-{KEY}-", "label": "Homer, Odyssey (Florence manuscript)",
            "group": "Greece", "date_sort": -700,
            "author_name": "Homer (c. 700 BCE; Florence manuscript, 10th c.)",
            "source_url": RECORD,
            "critical_edition": "Murray, Loeb 1919, via Perseus",
            "translator_name": "A. T. Murray (1919)",
            "original_lang_label": "Ancient Greek · Murray",
            "original_lang_code": "grc", "edition_label": "",
            "search_terms": "homer odyssey odysseus telemachus penelope athena ithaca epic",
            "description": "Homer's Odyssey page by page on the oldest Odyssey manuscript with published images, Florence, Laur. Plut. 32.24 (10th century), with Murray's Greek and English. That codex ends at book 24, line 103; the rest of book 24 (lines 104-548) is given from a second Florence manuscript, Laur. Plut. 32.4 (15th century).",
        },
        "texts": rows,
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {COLL.relative_to(ROOT)} ({len(rows)} entries)")


# ---------------------------------------------------------------------------------------------------------------
# Book 24.104-548 on Laur. Plut. 32.4 (Laur. Plut. 32.24 ends at 24.103)
B24B_MS = "Laur. Plut. 32.4"
B24B_MS_LONG = ("Florence, Biblioteca Medicea Laurenziana, Plut. 32.4 (parchment, 15th century, 476 folios; Iliad, Odyssey, "
                "Batrachomyomachia and Homeric Hymns)")
B24B_MANIFEST = "https://cdm21059.contentdm.oclc.org/iiif/2/plutei:1417798/manifest.json"
B24B_RECORD = "https://tecabml.contentdm.oclc.org/digital/collection/plutei/id/1417798"
# folio -> (IIIF service id, first line, last line, first words read, last words read, page note)
B24B_PAGES = [
    ("439v", 1417715, 104, 120, "ξεῖνος γάρ οἱ ἔην ἰθάκῃ ἔνι οἰκία ναίων", "τὸν δ' αὖτε ψυχὴ προσεφώνεεν ἀμφιμέδοντος",
     "The page has 36 lines, 24.85-120: it begins ‹μήτηρ δ' αἰτήσασα θεοὺς περικαλλέ' ἄεθλα› (24.85); 24.104 is its 20th line. "
     "Lines 24.85-103 are given in the preceding entry from Laur. Plut. 32.24 and are not repeated here."),
    ("440r", 1417716, 121, 156, "ἀτρεΐδη κύδιστε ἄναξ ἀνδρῶν ἀγάμεμνον", "τὸν δὲ συβώτης ἦγε κακὰ χροῒ εἵματ' ἔχοντα", ""),
    ("440v", 1417717, 157, 192, "πτωχῷ λευγαλέῳ ἐναλίγκιον ἠδὲ γέροντι", "ὄλβιε λαέρταο παῖ πολυμήχαν' ὀδυσσεῦ", ""),
    ("441r", 1417718, 193, 228, "ἦ ἄρα σὺν μεγάλῃ ἀρετῇ ἐκτήσω ἄκοιτιν", "ῥαπτὸν ἀεικέλιον· περὶ δὲ κνήμῃσι βοείας", ""),
    ("441v", 1417719, 229, 264, "κνημῖδας ῥαπτὰς δέδετο γραπτῦς ἀλεείνων", "ἦ ἤδη τέθνηκε καὶ εἰν ἀΐδαο δόμοισιν", ""),
    ("442r", 1417720, 265, 300, "ἐκ γάρ τοι ἐρέω· σὺ δὲ σύνθεο καί μευ ἄκουσον", "ἀντιθέους θ' ἑτάρους· ἦ ἔμπορος εἰλήλουθας", ""),
    ("442v", 1417721, 301, 336, "νηὸς ἐπ' ἀλλοτρίης· οἱ δ' ἐκβήσαντες ἔβησαν", "εἰ δ' ἄγε τοι καὶ δένδρε' ἐϋκτιμένην κατ' ἀλωὴν", ""),
    ("443r", 1417722, 337, 372, "εἴπω ἅ μοί ποτ' ἔδωκας· ἐγὼ δ' ᾔτεόν σε ἕκαστα", "καί μιν φωνήσας ἔπεα πτερόεντα προσηύδα", ""),
    ("443v", 1417723, 373, 408, "ὦ πάτερ ἦ μάλα τίς σε θεῶν αἰειγενετάων", "ὣς φάθ' ὁ δ' αὖτις ἄρ' ἕζετ' ἐϋξέστου ἐπὶ δίφρου", ""),
    ("444r", 1417724, 409, 444, "ὣς δ' αὔτως παῖδες δολίου κλυτὸν ἀμφ' ὀδυσῆα", "ἀθανάτων ἀέκητι θεῶν τάδ' ἐμήσατο ἔργα", ""),
    ("444v", 1417725, 445, 480, "αὐτὸς ἐγὼν εἶδον θεὸν ἄμβροτον ὅς ῥ' ὀδυσῆϊ", "ὡς ἦ τοι κείνους ὀδυσεὺς ἀποτίσεται ἐλθών;", ""),
    ("445r", 1417726, 481, 516, "ἔρξον ὅπως ἐθέλεις· ἐρέω δέ τοι ὡς ἐπέοικεν", "τὸν δὲ παρισταμένη προσέφη γλαυκῶπις ἀθήνη", ""),
    ("445v", 1417727, 517, 548, "ὦ ἀρκεισιάδη πάντων πολὺ φίλταθ' ἑταίρων", "μέντορι εἰδομένη ἠμὲν δέμας ἠδὲ καὶ αὐδήν",
     "The Odyssey ends here, 31 lines down the page, with a red sign after the last word; 24.533 (ὣς φάτ' Ἀθηναίη, τοὺς δὲ χλωρὸν "
     "δέος εἷλεν) is not on the page: ‹ὥς κεν ἀναιμωτί γε διακρινθῆτε τάχιστα› (24.532) is followed directly by ‹τῶν δ' ἄρα "
     "δεισάντων ἐκ χειρῶν ἔπτατο τεύχεα› (24.534). It stays in the Greek and English shown, which are Murray's full text. "
     "Fol. 446r begins the next work under an illuminated border."),
]
# English cuts: (folio, opening words of the page's English, first line rendered, note on the cut)
B24B_CUTS = [
    ("439v", "And the spirit of Agamemnon, son of Atreus, recognized", 102,
     "the English begins with Murray's sentence for 24.102-104 (And the spirit of Agamemnon ... dwelling in Ithaca.), whose last "
     "line, 24.104, is the first line given here; 24.102-103 are also rendered in the preceding entry."),
    ("440r", "“Most glorious son of Atreus, king of men", 121, "cut where Amphimedon's speech begins (24.121), the same line as the Greek"),
    ("440v", "Now the swineherd brought his master", 156,
     "Murray's sentence for 24.156-158 (Now the swineherd brought his master ... about his body;) begins one line before the page "
     "break and is given with this page"),
    ("441r", "“Happy son of Laertes", 192,
     "Agamemnon's speech begins in 24.192, the last line of the page before; it is given whole with this page"),
    ("441v", "Now when the much-enduring, goodly Odysseus saw him", 232,
     "Murray's sentence for 24.226-231 (But he found his father ... nursed his sorrow.) runs three lines on each side of the page break "
     "and is given whole with the page before; the English here begins with 24.232"),
    ("442r", "For I will tell thee, and do thou give heed", 265, "cut at the sentence that begins with 24.265, the same line as the Greek"),
    ("442v", "Or didst thou come as a passenger", 300,
     "Laertes' question in 24.300-301 (Or didst thou come as a passenger ... set thee on shore?) begins in the middle of 24.300, the "
     "last line of the page before, and is given with this page; the first half of 24.300 (with thy godlike comrades?) ends the "
     "English of the page before"),
    ("443r", "And come, I will tell thee also the trees", 336,
     "Murray's sentence for 24.336-338 (And come, I will tell thee also the trees ... this and that.) begins one line before the page "
     "break and is given with this page"),
    ("443v", "“Father, surely some one of the gods", 373, "cut where Odysseus' speech begins (24.373), the same line as the Greek"),
    ("444r", "And even in like manner the sons of Dolius", 409, "cut at the sentence that begins with 24.409, the same line as the Greek"),
    ("444v", "Nay, I myself saw an immortal god", 445, "cut at the sentence that begins with 24.445, the same line as the Greek"),
    ("445r", "Do as thou wilt", 481, "cut at the sentence that begins with 24.481, the same line as the Greek"),
    ("445v", "“Son of Arceisius", 517, "cut where Athena's speech begins (24.517), the same line as the Greek"),
]


def b24b_scan(folio, sid, force=False):
    path = SCAN_DIR / f"laur-32-4-f{folio}.jpg"
    if not path.exists() or force:
        img = Image.open(io.BytesIO(fetch(f"https://cdm21059.contentdm.oclc.org/iiif/2/plutei:{sid}/full/1800,/0/default.jpg"))).convert("RGB")
        img.save(path, quality=85)
    return f"{KEY}/{path.name}"


def build_24b(force=False):
    G = greek_book(24)
    E = english_book(24)
    # Murray's English of book 24 as one string with block marks
    flat = "".join(f"\x00{a}\x01{t} " for a, t in E)
    pos = []
    for f, phrase, start, _n in B24B_CUTS:
        assert flat.count(phrase) == 1, phrase
        pos.append(flat.index(phrase))
    assert pos == sorted(pos)
    pos.append(len(flat))
    sections, english_ranges = [], []
    for i, (f, sid, a, b, fw, lw, pnote) in enumerate(B24B_PAGES):
        cf, phrase, estart, cnote = B24B_CUTS[i]
        assert cf == f
        chunk = flat[pos[i]:pos[i + 1]]
        eend = (B24B_CUTS[i + 1][2] - 1) if i + 1 < len(B24B_CUTS) else 548
        if f == "442r":
            eend = 300          # Murray's sentence ends in the middle of 24.300 (... with thy godlike comrades?)
        body = re.sub(r"\x00(\d+)\x01", lambda m: f"<sup>{m.group(1)}</sup>", esc(chunk))
        body = re.sub(r"\s+", " ", body).strip()
        etxt = f"<p><sup>{estart}</sup>{body}</p>"
        etxt = re.sub(r"\s*<sup>(\d+)</sup>\s*</p>$", "</p>", etxt)
        english_ranges.append((estart, eend))
        ks = [k for k in range(a, b + 1)]
        gtxt = "<br>".join(f"<sup>{k}</sup>{esc(G[k])}" for k in ks)
        scan = b24b_scan(f, sid, force)
        prev_f = B24B_PAGES[i - 1][0] if i else None
        nxt = B24B_PAGES[i + 1] if i + 1 < len(B24B_PAGES) else None
        cont = (f" Fol. {prev_f} ends with 24.{B24B_PAGES[i - 1][3]}." if prev_f else "") + \
               (f" Fol. {nxt[0]} begins with 24.{nxt[2]}." if nxt else "")
        rng = f"24.{a}-{b}"
        note = (f"{B24B_MS}, fol. {f}: Odyssey {rng}, begins ‹{fw}›, ends ‹{lw}›. Checked on the image: first and last lines "
                f"read and matched to the Greek, and the {31 if f == '445v' else 36} lines of the page counted.{cont}"
                + (f" {pnote}" if pnote else "")
                + f" English here: 24.{estart}-{eend}" + (" (to the middle of the line)" if f == "442r" else "") + f"; {cnote}"
                + ("." if not cnote.endswith(".") else ""))
        sections.append({"section": f"fol. {f}", "original_ref": f"Odyssey {rng}; {B24B_MS}, fol. {f}; English (Murray) 24.{estart}-{eend}",
                         "original_text": gtxt, "text": etxt, "scan_pages": [scan], "scan_note": note})
    tid = f"verified-{KEY}-book-24-104-548"
    title = "Homer, Odyssey, Book 24, lines 104-548: Laertes and the peace (second manuscript)"
    intro = (
        "<p>The <em>Odyssey</em>, composed around 700 BCE and attributed to Homer, tells of Odysseus' ten-year journey home from Troy "
        "and his return to Ithaca. <strong>Book 24</strong> (548 lines): the spirits of the suitors go down to Hades, where Amphimedon "
        "tells Agamemnon how they died; Odysseus finds his father Laertes in his orchard and makes himself known; the suitors' kin take "
        "up arms, and Athena stops the fighting and makes peace.</p>"
        "<p>The 10th-century manuscript used for the rest of this collection, Laur. Plut. 32.24, breaks off at 24.103. This entry gives "
        "lines 104-548 from a second manuscript in the same library: "
        + esc(B24B_MS_LONG) + ", a fine Florentine copy of the 15th century written in one column of 36 lines. The Odyssey ends on "
        "fol. 445v. Each section below is one page, with its first and last line as read on the photograph; the first section begins "
        "at 24.104, the 20th line of fol. 439v.</p>"
        "<p>The Greek is A. T. Murray's Loeb text (1919) via Perseus, not a transcription of this manuscript. The English is Murray's "
        "prose translation (1919), cut at the end of the sentence, or the start of the speech, nearest each page break; each section's "
        "note gives its exact English line range. 24.533 is not written in this manuscript (see the note on fol. 445v).</p>")
    pub = {
        "id": tid, "slug": tid, "title": title, "language": "Ancient Greek / English",
        "source": f"{B24B_MS} (BML Teca Digitale IIIF) + Murray Greek (Loeb 1919, Perseus) + Murray English (Loeb 1919, Perseus)",
        "description": ("The end of Homer's Odyssey (Book 24, lines 104-548: Amphimedon in Hades, Odysseus and Laertes, the peace), page "
                        "by page on the 15th-century Florence manuscript Laur. Plut. 32.4, with Greek and English."),
        "introduction": intro,
        "translator_notes": [
            "Greek: A. T. Murray, Homer: The Odyssey (Loeb Classical Library, 1919), via Perseus.",
            "English: A. T. Murray's translation in the same edition; his footnotes are omitted.",
        ],
        "translation": sections,
        "verification": {
            "scan_source": f"Biblioteca Medicea Laurenziana, Teca Digitale (IIIF): {B24B_RECORD} ; manifest {B24B_MANIFEST}",
            "scan_license": "CC BY-NC-SA, as stated in the Teca Digitale record (Plut. 32.4, part II, Odyssea); images © Biblioteca Medicea Laurenziana, Florence",
            "scan_manuscript": B24B_MS_LONG,
            "scan_mapping": ("First and last line of every page read on the page image and matched to the Greek; the 36 lines of each page "
                             "counted (line detection, confirmed by eye on fol. 445v, which has 31 lines because 24.533 is not written). "
                             "Details in each section's scan_note."),
            "scan_mapping_urls": [B24B_RECORD, B24B_MANIFEST],
            "scan_local_paths": [s["scan_pages"][0] for s in sections],
            "original_text_source": f"A. T. Murray, Homer: The Odyssey (Loeb, 1919), Perseus canonical-greekLit tlg0012.tlg002.perseus-grc2 ({GITHUB}tlg0012.tlg002.perseus-grc2.xml)",
            "original_text_license": "edition public domain; Perseus digital text CC BY-SA 4.0",
            "translation_source": f"A. T. Murray, Homer: The Odyssey (Loeb, 1919), Perseus tlg0012.tlg002.perseus-eng3 ({GITHUB}tlg0012.tlg002.perseus-eng3.xml)",
            "translation_license": "public domain in the US (published 1919); Perseus digital text CC BY-SA 4.0",
            "translator": "A. T. Murray (1919)",
            "english_division": "At the sentence end or speech start nearest each page break; exact range per section.",
            "verified_date": TODAY,
        },
    }
    (PUB / f"{tid}.json").write_text(json.dumps(pub, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {tid}: {len(sections)} sections; English {english_ranges}")
    return {
        "id": tid, "slug": tid, "order": 25, "title": title, "author_id": "homer",
        "language": "Ancient Greek", "era": "Classical", "tradition": "greek", "category": "literature",
        "date_approx": "c. 700 BCE (composition); manuscript 15th c.", "century": -8,
        "source": pub["source"], "description": pub["description"],
        "themes": ["homer", "odyssey", "odysseus", "laertes", "epic", "greek", "manuscript", "verified"],
        "is_first_translation": False, "status": "published",
        "scans": {"pages": [{"file": x, "caption": f"{B24B_MS}, fol. {x.split('-f')[-1][:-4]}"} for x in pub["verification"]["scan_local_paths"]]},
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    build(ap.parse_args().force)
