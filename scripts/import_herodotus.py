#!/usr/bin/env python3
"""
import_herodotus.py - Herodotus, Histories, page by page on the oldest manuscript of the complete work,
Florence, Biblioteca Medicea Laurenziana, Plut. 70.3 (codex A, 10th century, 374 fols., 31 lines a page).

One entry per group of about 10-20 chapters (GROUPS); one section per manuscript page (or the part of a page
inside the group). Only books listed in page_map.json "complete_books" are built (books 1-3 so far; the page map
already holds verified readings for book 4 from fol. 147r to 175v and partial readings beyond).

Chain of evidence
  1. SCAN     BML Teca Digitale IIIF, record https://cdm21059.contentdm.oclc.org/digital/collection/plutei/id/1358114
              (manifest cached in data/sources/herodotus/), access "Pubblico". Pages saved 1500 px wide.
  2. MAPPING  data/sources/herodotus/page_map.json: for every page the first words ("b") and last words ("e") were
              read on the photograph and are located here in the Greek by edit distance (align); every page must
              begin exactly where the previous page ends (locate_pages asserts it; the few differences at a break
              are explained in "join" notes). Breaks for fol. 78v-92v come from import_herodotus_egypt.py (read on
              the same images there). Never interpolated by text length.
  3. GREEK    Perseus canonical-greekLit tlg0016.tlg001.perseus-grc2 = the Greek printed in A. D. Godley's Loeb
              (1920-1925), CC BY-SA 4.0; <del> in square brackets, <gap> as [...]; GREEK_FIXES corrects a Perseus
              digitisation error against the printed page. Cut at the page breaks at word level.
  4. ENGLISH  A. D. Godley's translation as printed (Loeb 1920-1925, public domain), from the Wikisource
              transcriptions of Books I-IX (EN_FIXES: two Wikisource typos). Section numbers placed by aligning
              each chapter with the Perseus version of Godley (perseus-eng2, which has sections) and snapping to a
              sentence end within 60 characters. Each English section goes with the page holding most of its Greek;
              a section starting inside one of Godley's sentences stays with that sentence's page.

Usage:
    python3 scripts/import_herodotus.py [--cache DIR]   (DIR: page images already fetched from the same IIIF, NNNNr.jpg)
"""

import argparse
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
KEY = "herodotus"
PREFIX = f"verified-{KEY}-book-"  # not "verified-herodotus-", which would also match the herodotus-egypt files
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
TEI = "{http://www.tei-c.org/ns/1.0}"
ROMAN = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII", 8: "VIII", 9: "IX"}


# ---------------------------------------------------------------- Greek (Godley's Loeb text, Perseus)

def tei_text(el):
    """Text of a TEI section: notes/bibl omitted, <del> in square brackets, <gap> as a lacuna mark,
    <choice> as its <corr>, verse lines (<l>) on separate lines (marked with a pilcrow here)."""
    out = []

    def walk(e, top=False):
        tag = e.tag.replace(TEI, "")
        if tag in ("note", "bibl", "sic"):
            if not top:
                out.append(e.tail or "")
            return
        if tag == "gap":
            out.append(" ⁂ ")  # placeholder, rendered as a lacuna span
            if not top:
                out.append(e.tail or "")
            return
        if tag == "del":
            out.append("[")
        if tag == "l":
            out.append("¶")
        out.append(e.text or "")
        for c in e:
            walk(c)
        if tag == "del":
            out.append("]")
        if tag == "quote":
            out.append("¶")
        if not top:
            out.append(e.tail or "")

    walk(el, top=True)
    return "".join(out)


# Digitisation errors in the Perseus file, corrected to Godley's printed Greek (checked on the 1920-1925
# printings): (book, chapter, section, wrong, right)
GREEK_FIXES = [
    (1, "153", "1", "ἐν μέσῃ ἑωυτῷ προαγορεύουσι· τῇ πόλι", "ἐν μέσῃ τῇ πόλι"),  # dittography; vol. 1 p. 192
]


def greek_sections():
    """[(book, chapter, section, text)] for the whole work, in order."""
    root = ET.parse(SRC / "tlg0016.tlg001.perseus-grc2.xml").getroot()
    out = []
    for b in root.iter(f"{TEI}div"):
        if b.get("subtype") != "book":
            continue
        book = int(b.get("n"))
        for c in b:
            if c.get("subtype") != "chapter":
                continue
            for s in c:
                if s.get("subtype") != "section":
                    continue
                t = re.sub(r"\s+", " ", tei_text(s))
                t = re.sub(r" ,(?=\S)", ", ", t)
                t = re.sub(r"\s+([,.·;])", r"\1", t)
                t = "\n".join(x.strip() for x in t.split("¶") if x.strip())
                for fb, fc, fs, wrong, right in GREEK_FIXES:
                    if (fb, fc, fs) == (book, c.get("n"), s.get("n")):
                        assert t.count(wrong) == 1, (fb, fc, fs, wrong)
                        t = t.replace(wrong, right)
                out.append((book, c.get("n"), s.get("n"), t))
    return out


def strip_char(ch):
    d = unicodedata.normalize("NFD", ch.lower())
    b = d[0] if d else ""
    if b == "ς":
        b = "σ"
    return b if "α" <= b <= "ω" else ""


def linear(secs):
    """Accent-free letters of the whole text, with an index back to (section index, char offset)."""
    S, idx = [], []
    for i, (_, _, _, t) in enumerate(secs):
        for j, ch in enumerate(t):
            k = strip_char(ch)
            if k:
                S.append(k)
                idx.append((i, j))
    return "".join(S), idx


def norm_query(q):
    return "".join(strip_char(c) for c in q)


def align(q, S, lo, hi):
    """Semi-global edit-distance alignment of q inside S[lo:hi]. Returns (cost, start, end) in S."""
    T = S[lo:hi]
    n = len(T)
    prev_cost = [0] * (n + 1)
    prev_start = list(range(n + 1))
    for i, qc in enumerate(q, 1):
        cost = [i] + [0] * n
        start = [0] + [0] * n
        for j in range(1, n + 1):
            sub = prev_cost[j - 1] + (0 if T[j - 1] == qc else 1)
            dl = prev_cost[j] + 1
            ins = cost[j - 1] + 1
            if sub <= dl and sub <= ins:
                cost[j], start[j] = sub, prev_start[j - 1]
            elif dl <= ins:
                cost[j], start[j] = dl, prev_start[j]
            else:
                cost[j], start[j] = ins, start[j - 1]
        prev_cost, prev_start = cost, start
    best = min(range(n + 1), key=lambda j: (prev_cost[j], j))
    return prev_cost[best], lo + prev_start[best], lo + best




def chapter_num(c):
    return int(re.match(r"\d+", c).group())


# ---------------------------------------------------------------- English (Godley 1920-1925, Wikisource)

# Godley's subdivisions of 2.121 (the Rhampsinitus story) are separate chapters (121A-F) in the Greek;
# the English is divided where they begin (as in import_herodotus_egypt.py).
EN_121 = [("121A", "This king (they told me) had great wealth"), ("121B", "When the king opened the building"),
          ("121C", "When it was morning the king came"), ("121D", "So when she bitterly reproached him"),
          ("121E", "When the king was told of the stealing"), ("121F", "When this also came to the king")]
# Wikisource typos, corrected to the 1920-1925 printing: (book, wrong, right)
EN_FIXES = [(2, "Sal ting-places", "Salting-places"), (2, "called Any sis,", "called Anysis,")]


def wiki_clean(t):
    t = re.sub(r"<ref[^>]*/>", "", t)
    t = re.sub(r"<ref[^>]*>.*?</ref>", "", t, flags=re.S)
    t = re.sub(r"\{\{smallrefs[^}]*\}\}", "", t)
    for _ in range(3):
        t = re.sub(r"\{\{(?:Greek|sm|smaller|lang\|[a-z]+|polytonic)\|([^{}]*)\}\}", r"\1", t)
    t = re.sub(r"\{\{ppoem\|(?:[a-z]+=[^|]*\|)*(.*?)\}\}",
               lambda m: "\n\n" + m.group(1).strip().replace("\n", " ¶ ") + "\n\n", t, flags=re.S)
    t = re.sub(r"\[\[[^|\]]*\|([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[\[([^\]]*)\]\]", r"\1", t)
    t = t.replace("'''", "").replace("''", "")
    t = re.sub(r"<br\s*/?>", " ¶ ", t)
    t = re.sub(r"<[^>]+>", "", t)
    import html
    return html.unescape(t)


def english_book(book):
    """{chapter: text} from the Wikisource transcription of Godley's book."""
    w = json.loads((SRC / f"wikisource_godley_book_{ROMAN[book]}.json").read_text(encoding="utf-8"))["parse"]["wikitext"]
    w = w[w.index("\n}}") + 3:]
    for bk, a, b in EN_FIXES:
        if bk == book:
            assert w.count(a) == 1, a
            w = w.replace(a, b)
    w = re.sub(r"\{\{chapter\|chapter=(\w+)[^}]*\}\}", r"\n@@\1@@ ", w)
    w = re.sub(r"\{\{anchor\+?\|(\w+)\}\}\.?", r"\n@@\1@@ ", w)
    w = re.sub(r"(?m)^(\d+[a-z]?)\.\s", r"\n@@\1@@ ", w)
    w = wiki_clean(w)
    parts = re.split(r"@@(\w+)@@", w)
    out = {}
    for c, t in zip(parts[1::2], parts[2::2]):
        paras = [re.sub(r"\s+", " ", x).strip() for x in t.strip().split("\n\n") if x.strip()]
        txt = " ".join(paras)
        txt = re.sub(r"\s*¶\s*", "\n", txt).strip()
        assert c not in out, (book, c)
        out[c.upper()] = txt
    if book == 2:
        t = out.pop("121")
        marks = [t.index(m) for _, m in EN_121]
        cuts = [0] + marks + [len(t)]
        for lab, a, b in zip(["121"] + [k for k, _ in EN_121], cuts, cuts[1:]):
            out[lab] = t[a:b].strip()
    return out


def perseus_english():
    """{(book, chapter): [(section, text)]} from Perseus eng2 (used only to place Godley's section numbers)."""
    root = ET.parse(SRC / "tlg0016.tlg001.perseus-eng2.xml").getroot()

    def text(el):
        out = []

        def walk(e, top=False):
            tag = e.tag.replace(TEI, "")
            if tag in ("note", "reg", "bibl"):
                if not top:
                    out.append(e.tail or "")
                return
            out.append(e.text or "")
            for c in e:
                walk(c)
            if not top:
                out.append(e.tail or "")
        walk(el, True)
        return re.sub(r"\s+", " ", "".join(out)).strip()

    res = {}
    for b in root.iter(f"{TEI}div"):
        if (b.get("subtype") or "").lower() != "book":
            continue
        book = int(b.get("n"))
        for c in b:
            if (c.get("subtype") or "").lower() != "chapter":
                continue
            secs = []
            for s in c:
                if (s.get("subtype") or "").lower() == "section":
                    n = s.get("n")
                    secs.append(("0" if n == "pr" else n, text(s)))
            res[(book, c.get("n").upper())] = secs
    return res


SENT_END = re.compile(r"[.?!][”’\"')\]]*\s+")


def align_sections(ptexts, wtext):
    """Place Perseus section starts in Godley's chapter text. Returns [(section, start, at_sentence_start)]."""
    import difflib
    pw, starts = [], []
    for sec, t in ptexts:
        starts.append((sec, len(pw)))
        pw += [m.group(0).lower() for m in re.finditer(r"[A-Za-z]+", t)]
    wt = [(m.group(0).lower(), m.start()) for m in re.finditer(r"[A-Za-z]+", wtext)]
    ww = [x for x, _ in wt]
    blocks = difflib.SequenceMatcher(None, pw, ww, autojunk=False).get_matching_blocks()
    ends = [m.end() for m in SENT_END.finditer(wtext)]
    out = []
    prev = 0
    for k, (sec, i) in enumerate(starts):
        if k == 0:
            out.append((sec, 0, True))
            continue
        j = None
        for a, b, size in blocks:
            if a <= i < a + size:
                j = b + i - a
                break
        if j is None:
            nxt = [(a, b) for a, b, size in blocks if a > i and size]
            j = max(0, nxt[0][1] - (nxt[0][0] - i)) if nxt else len(ww) - 1
        j = min(j, len(wt) - 1)
        pos = wt[j][1]
        near = [e for e in ends if abs(e - pos) <= 60 and e > prev]
        if near:
            pos = min(near, key=lambda e: abs(e - pos))
            ok = True
        else:
            ok = False
        if pos <= prev:
            continue
        out.append((sec, pos, ok))
        prev = pos
    return out


def english_sections(books):
    """{(book, chapter): [(section, text, starts_a_sentence)]} for Godley's English."""
    pers = perseus_english()
    gsecs = greek_sections()
    res = {}
    for book in books:
        chs = english_book(book)
        # Greek chapters that Godley does not print as chapters of their own (5.92A-G, 6.86A-D, 7.8A-D,
        # 7.9A-C, 7.10A-H, 7.16A-C, 8.9, 8.60A-C, 8.68A-C, 8.140A-B, 9.7A-B) are covered by his chapter of
        # the same number, or else by the preceding one; their sections are placed by the same alignment.
        cover, cur = {}, None
        for g in dict.fromkeys(c for b, c, s, t in gsecs if b == book):
            base = re.match(r"\d+", g).group()
            if g in chs:
                cur = g
            elif base in chs:
                cur = base
            cover.setdefault(cur, []).append(g)
        for c, t in chs.items():
            gl = cover.get(c, [c])
            if gl != [c]:
                ptexts = [(f"{g}|{s}", x) for g in gl for s, x in pers.get((book, g), [])]
                al = align_sections(ptexts, t)
                for k, (lab, pos, ok) in enumerate(al):
                    end = al[k + 1][1] if k + 1 < len(al) else len(t)
                    g, sec = lab.split("|")
                    res.setdefault((book, g), []).append((sec, t[pos:end].strip(), ok))
                continue
            p = pers.get((book, c))
            if not p:
                res[(book, c)] = [("1", t, True)]
                continue
            al = align_sections(p, t)
            for k, (sec, pos, ok) in enumerate(al):
                end = al[k + 1][1] if k + 1 < len(al) else len(t)
                res.setdefault((book, c), []).append((sec, t[pos:end].strip(), ok))
    return res


# ---------------------------------------------------------------- page map

FOLIOS = [f"{n}{s}" for n in range(1, 377) for s in "rv"]


SECS_CACHE, IDX_CACHE = [], []


def locate_pages(S):
    """Locate every page's first and last words (as read on the image, page_map.json) in the Greek.
    Returns (pm, {folio: (begin, end)}) with positions in the accent-free letter string S."""
    pm = json.loads((SRC / "page_map.json").read_text(encoding="utf-8"))
    pages = pm["pages"]
    stop = pm.get("verified_through")  # pages after this one hold readings still being checked
    out, prev_end, prev_f = {}, None, None
    for f in FOLIOS:
        if stop and FOLIOS.index(f) > FOLIOS.index(stop):
            break
        if f not in pages or not pages[f].get("b"):
            continue
        p = pages[f]
        q = norm_query(p["b"])
        if prev_end is not None:
            lo, hi = prev_end - 400, prev_end + 400 + len(q)
        elif p.get("near"):  # no end read on the previous page: search near a given chapter.section
            b_, c_, s_ = p["near"].split(".")
            si = next(i for i, x in enumerate(SECS_CACHE) if (str(x[0]), x[1], x[2]) == (b_, c_, s_))
            sp = next(k for k, (i, j) in enumerate(IDX_CACHE) if i == si)
            lo, hi = sp - 600, sp + 2500
        else:
            lo, hi = int(p.get("lo", 0)), int(p.get("hi", len(S)))
        cb, b0, _ = align(q, S, max(0, lo), min(len(S), hi))
        assert cb <= max(2, 0.3 * len(q)), (f, "begin", cb, len(q))
        if prev_end is not None:
            gap = b0 - prev_end
            assert gap == 0 or pages[f].get("gapok") == "1" or abs(gap) <= 0, (f, "gap", gap)
            assert abs(gap) <= 60, (f, "gap", gap)
        e = None
        if p.get("e"):
            q = norm_query(p["e"])
            ce, _, e = align(q, S, b0 + int(p.get("emin", 50)), min(len(S), b0 + 2600))
            assert ce <= max(2, 0.3 * len(q)), (f, "end", ce, len(q))
        out[f] = (b0, e)
        prev_end, prev_f = e, f
    return pm, out


# ---------------------------------------------------------------- entries (chapter groups)

GROUPS = {
    1: [
        (1, 14, "causes-of-the-war-gyges", "The causes of the war; Candaules and Gyges",
         "Herodotus' opening: the Persian and Phoenician accounts of the carrying off of Io, Europa, Medea and Helen, and the story of Candaules, his wife and Gyges, who took the throne of Lydia."),
        (15, 25, "ardys-to-alyattes-arion", "Ardys, Sadyattes and Alyattes; Arion and the dolphin",
         "The Lydian kings after Gyges, the war of Alyattes with Miletus, and the story of Arion of Methymna carried to land by a dolphin."),
        (26, 45, "croesus-solon-atys", "Croesus, Solon, and the death of Atys",
         "Croesus subdues the Greeks of Asia, hears from Solon that no man may be called happy before his death, and loses his son Atys to the exile Adrastus."),
        (46, 56, "croesus-tests-the-oracles", "Croesus tests the oracles",
         "Croesus tests the oracles of Greece and Libya, sends his offerings to Delphi, and is told that if he attacks the Persians he will destroy a great empire."),
        (57, 70, "athens-and-sparta", "The Pelasgians; Athens under Peisistratus; Sparta",
         "The Pelasgians and the Hellenes, the three tyrannies of Peisistratus at Athens, Lycurgus and the war of Sparta with Tegea, and the alliance of Croesus with Sparta."),
        (71, 85, "the-fall-of-sardis", "Croesus' war with Cyrus and the fall of Sardis",
         "Croesus crosses the Halys, fights Cyrus in Cappadocia and before Sardis, and loses his city."),
        (86, 94, "croesus-on-the-pyre-lydia", "Croesus on the pyre; the Lydians",
         "Croesus on the pyre and his rescue, his reproach to Delphi, the monuments and customs of Lydia, and the Lydian migration to Etruria."),
        (95, 106, "the-medes", "The Medes from Deioces to Cyaxares",
         "The rise of the Medes: Deioces the judge and king, the building of Ecbatana, Phraortes, Cyaxares, and the rule of the Scythians over Asia."),
        (107, 122, "astyages-and-the-birth-of-cyrus", "Astyages and the birth of Cyrus",
         "The dreams of Astyages, the exposure of the infant Cyrus, his upbringing by the herdsman and his wife, and his recognition."),
        (123, 130, "harpagus-and-the-persian-revolt", "Harpagus and the revolt of the Persians",
         "Harpagus' revenge for the feast of his son, the revolt of the Persians under Cyrus, and the end of Median rule."),
        (131, 140, "persian-customs", "Persian customs",
         "The religion, sacrifices, manners, education and burial customs of the Persians, and the Magi."),
        (141, 151, "the-ionians-and-aeolians", "The Ionians and Aeolians",
         "The Ionian and Aeolian Greeks send to Sparta for help; Herodotus describes the twelve Ionian cities, the Dorians and the Aeolians."),
        (152, 161, "sparta-warns-cyrus-pactyes", "Sparta's warning to Cyrus; the revolt of Pactyes",
         "The Spartan herald's warning to Cyrus, the revolt of Pactyes at Sardis, Croesus' advice on the Lydians, and the oracle at Branchidae."),
        (162, 177, "harpagus-conquers-ionia", "Harpagus conquers Ionia, Caria and Lycia",
         "Harpagus takes the Ionian cities: the Phocaeans sail to Corsica and Elea and the Teians to Abdera; the Carians, Caunians and Lycians are subdued."),
        (178, 187, "babylon-and-its-queens", "Babylon and its queens",
         "The city of Babylon, its walls and the temple of Bel, and the works of the queens Semiramis and Nitocris."),
        (188, 200, "the-capture-of-babylon-customs", "The capture of Babylon; Babylonian customs",
         "Cyrus punishes the river Gyndes and takes Babylon by turning the Euphrates; the land, the bride auction, medicine and other customs of Babylon."),
        (201, 216, "cyrus-and-the-massagetae", "Cyrus against the Massagetae; the death of Cyrus",
         "Cyrus marches against the Massagetae and their queen Tomyris and falls in battle; the customs of the Massagetae."),
    ],
    2: [
        (1, 18, "psammetichus-and-the-land-of-egypt", "Psammetichus' experiment; the land of Egypt",
         "Cambyses' accession, Psammetichus' test of the oldest people, and Herodotus' account of the land of Egypt and the Delta."),
        (19, 34, "the-nile", "The Nile, its flooding and its course",
         "Theories of the Nile flood, Herodotus' own explanation, and what he learned of the river's course above Egypt."),
        (35, 53, "egyptian-customs-and-gods", "Egyptian customs and the Egyptian origin of Greek gods",
         "The customs of the Egyptians, their priests and sacrifices, Heracles, Pan and Dionysus, and the names of the gods brought from Egypt to Greece."),
        (54, 64, "oracles-and-festivals", "Oracles and festivals",
         "The oracles of Dodona and Ammon, and the festivals of the Egyptians at Bubastis, Busiris, Sais, Heliopolis, Buto and Papremis."),
        (65, 76, "sacred-animals", "Sacred animals",
         "The animals held sacred in Egypt: cats, dogs, crocodiles, the hippopotamus, otters, the phoenix, sacred snakes and the ibis."),
        (77, 90, "diet-medicine-and-embalming", "Egyptian diet, medicine and embalming",
         "The diet and health of the Egyptians, the Linus song, their dress, divination and medicine, mourning, and the three methods of embalming."),
        (91, 98, "chemmis-and-the-marsh-dwellers", "Chemmis, the marsh-dwellers and the Nile boats",
         "Perseus at Chemmis, the life of the marsh-dwellers, their food, nets and oil, and the boats of the Nile."),
        (99, 110, "min-to-sesostris", "Min, Nitocris, Moeris and Sesostris",
         "The first kings of Egypt as the priests told them: Min, the 330 kings, Nitocris, Moeris, and the conquests of Sesostris."),
        (111, 123, "pheros-proteus-rhampsinitus", "Pheros, Proteus and Helen; Rhampsinitus",
         "Pheros the blind king, Proteus and the story of Helen in Egypt, and Rhampsinitus with the tale of the treasure-thief."),
        (124, 136, "the-pyramid-builders", "The pyramid builders",
         "Cheops, Chephren and Mycerinus and their pyramids, the courtesan Rhodopis, and Asychis."),
        (137, 150, "sabacos-to-the-labyrinth", "Sabacos, Sethos, the priests' chronology and the labyrinth",
         "Anysis and the Ethiopian Sabacos, Sethos and Sennacherib, the priests' reckoning of 341 generations, the twelve kings, the labyrinth and lake Moeris."),
        (151, 169, "psammetichus-to-apries", "Psammetichus, Necos, Psammis and Apries",
         "Psammetichus' rise with the bronze men from the sea, the canal of Necos, the classes of Egypt, and the fall of Apries."),
        (170, 182, "amasis", "Amasis",
         "The reign of Amasis: his manner of life, his buildings, his law, his friendship with the Greeks and with Cyrene, and his offerings."),
    ],
    3: [
        (1, 16, "cambyses-conquers-egypt", "Cambyses conquers Egypt",
         "Why Cambyses invaded Egypt, the march through the desert with the help of the Arabians, the battle at Pelusium, Psammenitus' grief, and the outrage on the body of Amasis."),
        (17, 29, "ethiopians-ammon-apis", "The long-lived Ethiopians, Ammon and the Apis",
         "Cambyses' spies among the long-lived Ethiopians, the failed expeditions against Ethiopia and Ammon, and his killing of the Apis calf."),
        (30, 38, "the-madness-of-cambyses", "The madness of Cambyses",
         "Cambyses kills his brother Smerdis and his sister, abuses Prexaspes and Croesus, and mocks Egyptian rites; Herodotus on custom as king of all."),
        (39, 49, "polycrates-and-the-ring", "Polycrates and his ring",
         "The good fortune of Polycrates of Samos, Amasis' advice and the ring found in the fish, and the Spartan and Corinthian expedition against Samos."),
        (50, 60, "periander-lycophron-samos", "Periander and Lycophron; the Samians",
         "Periander of Corinth and his son Lycophron, the Spartan siege of Samos, the Samian exiles at Siphnos, and the three great works of Samos."),
        (61, 79, "the-magi-and-the-seven", "The Magi and the seven conspirators",
         "The rising of the Magus Smerdis, the death of Cambyses, the discovery made by Otanes, the conspiracy of the seven Persians, and the killing of the Magi."),
        (80, 88, "the-debate-on-government", "The debate on government; Darius becomes king",
         "Otanes, Megabyzus and Darius argue for rule by the people, by the few and by one man, and Darius wins the kingship through his groom Oebares."),
        (89, 105, "tribute-and-indian-gold", "The tribute of the provinces; the Indians and their gold",
         "Darius' twenty provinces and their tribute, the peoples of India, and the gold-digging ants of the desert."),
        (106, 117, "the-ends-of-the-earth", "The ends of the earth",
         "The farthest lands: Arabia and its spices, Ethiopia, the far west and north, and the river Aces."),
        (118, 138, "intaphrenes-oroetes-democedes", "Intaphrenes, Oroetes and Democedes",
         "The death of Intaphrenes and his wife's choice, Oroetes and the end of Polycrates, the punishment of Oroetes, and the physician Democedes of Croton."),
        (139, 149, "syloson-and-samos", "Syloson and the taking of Samos",
         "Syloson's cloak, Maeandrius' offer of a free Samos, and the Persian capture of the island."),
        (150, 160, "babylon-and-zopyrus", "The revolt of Babylon and Zopyrus",
         "The revolt of Babylon, the mule's foal, and Zopyrus, who maimed himself to open the city to Darius."),
    ],
    4: [
        (1, 15, "scythian-origins", "The origins of the Scythians",
         "Darius' reasons for the Scythian expedition, the Scythians' war with their slaves, and the stories of Scythian origins: Targitaus, Heracles and the snake-woman, and Aristeas of Proconnesus."),
        (16, 36, "north-of-scythia-hyperboreans", "The peoples north of Scythia; the Hyperboreans",
         "The peoples beyond the Scythians as far as the Issedones and the one-eyed Arimaspians, the cold of Scythia, and what the Delians tell of the Hyperboreans."),
        (37, 45, "the-shape-of-the-world", "The shape of the world: Asia, Libya and Europe",
         "Herodotus' account of the continents: Asia, the voyage around Libya under Necos, the explorations of Scylax, and the names of Europe."),
        (46, 58, "the-rivers-of-scythia", "The rivers of Scythia",
         "The nomad way of life that made the Scythians hard to conquer, and the great rivers of Scythia from the Ister to the Tanais."),
        (59, 75, "scythian-gods-and-customs", "Scythian gods, war customs and burials",
         "The gods and sacrifices of the Scythians, their customs in war, their diviners and oaths, the burial of their kings, and their vapour baths."),
        (76, 82, "anacharsis-and-scyles", "Anacharsis, Scyles and the size of Scythia",
         "The Scythians' hatred of foreign customs shown in the deaths of Anacharsis and of king Scyles, and the bronze vessel of Ariantas."),
        (83, 98, "darius-crosses-into-europe", "Darius crosses into Europe",
         "Darius' bridge over the Bosporus, the measurement of the Pontus, the march through Thrace, the Getae and Salmoxis, and the bridge over the Ister."),
        (99, 117, "neighbours-of-scythia-amazons", "The Tauri and the neighbours of Scythia; the Amazons",
         "The shape of Scythia, the Tauri and the peoples around Scythia, the Budini and Geloni, and the story of the Amazons and the Sauromatae."),
        (118, 131, "darius-pursues-the-scythians", "Darius pursues the Scythians",
         "The Scythians' neighbours refuse alliance, the Scythians retreat before Darius, Idanthyrsus answers his challenge, and the Scythian king sends the gifts of a bird, a mouse, a frog and arrows."),
        (132, 142, "the-ister-bridge-and-retreat", "The Ionians at the Ister bridge; Darius' retreat",
         "The meaning of the Scythian gifts, the trick of the asses and the fires, the debate of the Ionians at the bridge, and Darius' escape across the Ister."),
        (143, 158, "minyae-thera-cyrene", "The Minyae, Thera and the founding of Cyrene",
         "Megabazus in Europe, the story of the Minyae, Theras and the settlement of Thera, and Battus' founding of Cyrene."),
        (159, 167, "the-kings-of-cyrene", "The kings of Cyrene",
         "The later Battiads, the reforms of Demonax, the exile and death of Arcesilaus, and Pheretime's appeal to Aryandes."),
        (168, 185, "the-peoples-of-libya", "The peoples of Libya",
         "The Libyan peoples from Egypt westward, the Nasamones, Psylli, Garamantes and Lotus-eaters, and the line of salt-hills with the Atarantes and Atlantes."),
        (186, 199, "libyan-customs-animals-trade", "Libyan customs, animals and trade",
         "The customs of the Libyan nomads, the farming Libyans, the animals of Libya, the silent trade of the Carthaginians, and the fertility of the land."),
        (200, 205, "the-siege-of-barca", "The siege of Barca and the death of Pheretime",
         "The Persian siege and capture of Barca, the march to Euesperides and back, and the end of Pheretime."),
    ],
    5: [
        (1, 16, "megabazus-in-thrace-paeonians", "Megabazus in Thrace; the Paeonians",
         "Megabazus subdues Perinthus and the Thracians; the customs of the Thracians, and the Paeonians carried off to Asia after Darius sees a Paeonian woman at Sardis."),
        (17, 27, "alexander-and-the-persian-envoys", "Alexander of Macedon and the Persian envoys",
         "The Persian envoys killed at the court of Amyntas by his son Alexander, Alexander at Olympia, the recall of Histiaeus to Susa, and the conquests of Otanes."),
        (28, 38, "naxos-and-the-ionian-revolt", "The expedition to Naxos and the beginning of the Ionian revolt",
         "The failed attack of Aristagoras and Megabates on Naxos, the message tattooed on a slave's head, and the revolt of Miletus and the Ionian cities."),
        (39, 48, "cleomenes-and-dorieus", "Cleomenes and Dorieus",
         "The birth of Cleomenes and his brothers, and the wanderings and death of Dorieus in Libya and Sicily."),
        (49, 61, "aristagoras-at-sparta-royal-road", "Aristagoras at Sparta; the Royal Road; the Cadmean letters",
         "Aristagoras shows Cleomenes his map and is sent away by the king's daughter Gorgo; the stations of the Royal Road to Susa; the Gephyraei and the letters brought to Greece by Cadmus."),
        (62, 78, "the-freeing-of-athens", "The freeing of Athens; Cleisthenes; Athens against her neighbours",
         "The Alcmaeonidae and Sparta drive out Hippias, Cleisthenes makes ten tribes, Cleomenes fails to restore Isagoras, and the Athenians defeat the Boeotians and the Chalcidians."),
        (79, 96, "aegina-and-the-speech-of-socles", "Thebes and Aegina; the speech of Socles",
         "The Thebans call on the Aeginetans, the old feud of Athens and Aegina, the Spartan plan to restore Hippias, and Socles of Corinth on the tyrants Cypselus and Periander."),
        (97, 113, "the-burning-of-sardis-cyprus", "The burning of Sardis; the revolt of Cyprus",
         "Aristagoras wins over the Athenians, the Ionians and Athenians burn Sardis, Darius vows revenge, and the Cypriots under Onesilus revolt and are defeated."),
        (114, 126, "the-carians-and-the-end-of-aristagoras", "The Carians and the end of Aristagoras",
         "The Persians retake Cyprus and the cities of the Hellespont, fight the Carians at the Marsyas, and Aristagoras leaves Miletus and dies in Thrace."),
    ],
    6: [
        (1, 17, "histiaeus-and-the-battle-of-lade", "Histiaeus; the battle of Lade",
         "Histiaeus flees from Sardis and turns pirate at Byzantium; the Ionian fleet gathers at Lade under Dionysius of Phocaea, the Samians desert, and the Ionians are defeated."),
        (18, 33, "the-fall-of-miletus", "The fall of Miletus and the end of the Ionian revolt",
         "Miletus is taken and its people carried off, Phrynichus is fined for his play, the Samians sail to Zancle, Histiaeus is captured and killed, and the Persians subdue the islands and the Hellespont."),
        (34, 47, "miltiades-in-the-chersonese-mardonius", "Miltiades in the Chersonese; the expedition of Mardonius",
         "How the elder Miltiades became lord of the Chersonese and how the younger Miltiades escaped to Athens; Mardonius' fleet wrecked off Athos; Thasos and its mines."),
        (48, 60, "earth-and-water-the-spartan-kings", "Earth and water; the kings of Sparta",
         "Darius demands earth and water, Aegina submits and Cleomenes acts against it; the double kingship of Sparta and the honours of its kings."),
        (61, 72, "demaratus-and-leotychides", "Demaratus and Leotychides",
         "The birth of Demaratus, his deposition through Cleomenes and the Delphic oracle, his mother's story, his flight to Darius, and the fate of Leotychides."),
        (73, 84, "cleomenes-at-argos-and-his-death", "Cleomenes at Aegina and Argos; his madness and death",
         "Cleomenes takes hostages from Aegina, burns the Argives in the sacred grove, goes mad and dies by his own hand, and the reasons given for his madness."),
        (85, 94, "glaucus-athens-and-aegina", "Glaucus; Athens and Aegina",
         "The Aeginetans demand their hostages, Leotychides tells the story of Glaucus who asked the oracle about a deposit, and the war of Athens and Aegina."),
        (95, 110, "eretria-and-the-march-to-marathon", "Naxos, Delos and Eretria; before Marathon",
         "Datis and Artaphrenes sail through the islands, spare Delos and take Eretria, land at Marathon, and the Athenians send Phidippides to Sparta and debate whether to fight."),
        (111, 124, "the-battle-of-marathon", "The battle of Marathon",
         "The battle of Marathon, the race back to Athens, the Spartans who came too late, and Herodotus' defence of the Alcmaeonidae against the charge of the shield signal."),
        (125, 140, "agariste-paros-and-lemnos", "The wooing of Agariste; Miltiades at Paros and Lemnos",
         "The wealth of the Alcmaeonidae, the suitors of Agariste at Sicyon and Hippocleides who danced away his marriage, and Miltiades' failure at Paros, his trial and death, and his capture of Lemnos."),
    ],
}

BOOK_INTRO = {
    1: "Book 1 tells how the conflict between Greeks and barbarians began, the history of Lydia from Gyges to Croesus, the rise of the Medes and of Cyrus the Persian, the conquest of the Greeks of Asia, the capture of Babylon and the death of Cyrus.",
    2: "Book 2 is Herodotus' account of Egypt, written as background to Cambyses' invasion: the land and the Nile, the customs and religion of the Egyptians, and the history of their kings as the priests told it, down to Amasis.",
    4: "Book 4 tells of Darius' expedition against the Scythians, with Herodotus' account of Scythia, its peoples, rivers and customs, and of the shape of the world, and of the Persian expedition against Barca, with the history of Cyrene and a description of the peoples of Libya.",
    3: "Book 3 tells of Cambyses' conquest of Egypt and his madness, Polycrates of Samos, the rising of the Magi and the seven Persians who overthrew them, the accession of Darius and his provinces, and the revolt and recapture of Babylon.",
    5: "Book 5 tells of the Persian advance in Thrace and Macedonia, the outbreak of the Ionian revolt under Aristagoras of Miletus, his appeals to Sparta and Athens, with Herodotus' accounts of Sparta and of Athens after the tyrants, and the burning of Sardis and the first years of the revolt.",
    6: "Book 6 tells of the end of the Ionian revolt at Lade and Miletus, the first Persian expeditions against Greece under Mardonius and under Datis and Artaphrenes, the quarrels of Sparta, Athens and Aegina, and the battle of Marathon.",
}


# ---------------------------------------------------------------- build

RECORD = "https://cdm21059.contentdm.oclc.org/digital/collection/plutei/id/1358114"
MANIFEST = "https://tecabml.contentdm.oclc.org/iiif/info/plutei/1358114/manifest.json"
PERSEUS_GRC = "https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0016/tlg001/tlg0016.tlg001.perseus-grc2.xml"
PERSEUS_ENG = "https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0016/tlg001/tlg0016.tlg001.perseus-eng2.xml"
WIKISOURCE = "https://en.wikisource.org/wiki/Herodotus_The_Persian_Wars_(Godley)/Book_{}"
MS = "Laur. Plut. 70.3"
MS_LONG = ("Florence, Biblioteca Medicea Laurenziana, Plut. 70.3 (parchment, 10th century, 374 folios, 31 lines a page), "
           "Herodotus, Histories (codex A of the editors)")
GODLEY_VOLS = {1: "vol. 1 (1920)", 2: "vol. 1 (1920)", 3: "vol. 2 (1921)", 4: "vol. 2 (1921)", 5: "vol. 3 (1922)",
               6: "vol. 3 (1922)", 7: "vol. 3 (1922)", 8: "vol. 4 (1925)", 9: "vol. 4 (1925)"}
LACUNA = "⁂"


def fetch(url, tries=5):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "TheosisLibrary/1.0 (non-commercial research)"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            if len(data) > 20000:
                return data
        except Exception:
            pass
        time.sleep(4 + 4 * i)
    raise RuntimeError(f"download failed: {url}")


def services():
    m = json.loads((SRC / "laur-plut70.3-manifest.json").read_text(encoding="utf-8"))
    out = {}
    for c in m["sequences"][0]["canvases"]:
        if c["label"].startswith("Carta: "):
            out[c["label"][7:]] = c["images"][0]["resource"]["service"]["@id"]
    return out


def scan_name(f):
    return f"laur-plut-70-3-f{f.zfill(4)}.jpg"


def get_scan(f, svc, cache=None):
    from PIL import Image
    path = SCAN_DIR / scan_name(f)
    if path.exists():
        return path
    src = Path(cache) / f"{f.zfill(4)}.jpg" if cache else None
    if src and src.exists():
        im = Image.open(src).convert("RGB")
    else:
        im = Image.open(io.BytesIO(fetch(f"{svc[f]}/full/1500,/0/default.jpg"))).convert("RGB")
    if im.width > 1500:
        im = im.resize((1500, round(im.height * 1500 / im.width)), Image.LANCZOS)
    im.save(path, quality=82)
    return path


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def html_greek(t):
    return esc(t).replace("\n", "<br>").replace(LACUNA, '<span class="lacuna">[…]</span>')


def label(b, c, s=None):
    c = c[:-1] + c[-1].lower() if c[-1].isalpha() else c
    return f"{b}.{c}" + (f".{s}" if s is not None else "")


def build(books, cache=None):
    secs = greek_sections()
    S, idx = linear(secs)
    SECS_CACHE[:], IDX_CACHE[:] = secs, idx
    pm, loc = locate_pages(S)
    meta = pm["pages"]
    starts, pos = [], 0
    for *_, t in secs:
        starts.append(pos)
        pos += len(t)
    total = pos
    GT = "".join(t for *_, t in secs)

    def gpos(p):
        i, j = idx[p]
        return starts[i] + j

    def sec_at(gp):
        lo, hi = 0, len(starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if starts[mid] <= gp:
                lo = mid
            else:
                hi = mid - 1
        return lo

    def ref_g(gp):
        b, c, s, _ = secs[sec_at(gp)]
        return label(b, c, s)

    def is_letter(ch):
        return bool(strip_char(ch))

    order = [f for f in FOLIOS if f in loc]
    cut, split = {}, {}
    for f in order:
        gp = gpos(loc[f][0])
        i = sec_at(gp)
        t, j = secs[i][3], gp - starts[i]
        if j > 0 and is_letter(t[j - 1]):
            k = j
            while k < len(t) and not t[k].isspace():
                k += 1
            word = t[t.rfind(" ", 0, j) + 1:k].strip()
            while k < len(t) and t[k].isspace():
                k += 1
            split[f] = word
            cut[f] = starts[i] + k
        else:
            k = j
            while k > 0 and not t[k - 1].isspace() and not is_letter(t[k - 1]):
                k -= 1
            cut[f] = starts[i] + k
    rng = {f: (cut[f], cut[order[n + 1]] if n + 1 < len(order) else total) for n, f in enumerate(order)}

    def words_from(gp, n=4):
        txt = GT[gp:gp + 120].replace("\n", " ").replace(LACUNA, "…")
        w = txt.split()
        return " ".join(w[:n])

    def words_to(gp, n=4):
        txt = GT[max(0, gp - 120):gp].replace("\n", " ").replace(LACUNA, "…")
        w = txt.split()
        return " ".join(w[-n:])

    def begin_quote(f):
        gp = gpos(loc[f][0])
        i = sec_at(gp)
        j = gp - starts[i]
        mid = j > 0 and is_letter(secs[i][3][j - 1])
        return ("-" if mid else "") + words_from(gp), ref_g(gp)

    def end_quote(f):
        e = loc[f][1]
        gp = gpos(e - 1) + 1
        nxt = GT[gp] if gp < total else " "
        mid = is_letter(nxt) and sec_at(gp) == sec_at(gp - 1)
        return words_to(gp) + ("-" if mid else ""), ref_g(gp - 1)

    eng = english_sections(books)
    gindex = {(b, c, s): i for i, (b, c, s, _) in enumerate(secs)}
    svc = services()
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    n_order = 0
    for book in books:
        chapters = list(dict.fromkeys(c for b, c, s, t in secs if b == book))
        bsecs = [i for i, x in enumerate(secs) if x[0] == book]
        book_end = starts[bsecs[-1]] + len(secs[bsecs[-1]][3])
        for (c0, c1, slug, title, desc) in GROUPS[book]:
            chs = [c for c in chapters if c0 <= chapter_num(c) <= c1]
            si = [i for i in bsecs if secs[i][1] in chs]
            G0 = starts[si[0]]
            G1 = starts[si[-1]] + len(secs[si[-1]][3])
            parts = []
            for f in order:
                a, b = max(rng[f][0], G0), min(rng[f][1], G1)
                if a < b and GT[a:b].strip():
                    parts.append([[f], a, b])
            # English: each section goes with the page part holding most of its Greek letters
            ens = []
            for c in chs:
                for s, t, ok in eng.get((book, c), []):
                    ens.append((c, s, t, ok))
            assign = []
            prevk = 0
            for n, (c, s, t, ok) in enumerate(ens):
                gi = gindex.get((book, c, s))
                if gi is None or (not ok and n > 0 and s != "1" and s != "0"):
                    k = prevk
                else:
                    a, b = starts[gi], starts[gi] + len(secs[gi][3])
                    counts = []
                    for k2, (fs, pa, pb) in enumerate(parts):
                        lo, hi = max(a, pa), min(b, pb)
                        counts.append(sum(1 for ch in GT[lo:hi] if is_letter(ch)) if lo < hi else 0)
                    k = max(range(len(parts)), key=lambda x: (counts[x], -x))
                    k = max(k, prevk)
                assign.append(k)
                prevk = k
            eparts = {k: [] for k in range(len(parts))}
            for n, k in enumerate(assign):
                eparts[k].append(ens[n])
            # parts with no English are joined to a neighbour (the page break falls inside one of Godley's sentences)
            merged = []
            for k, part in enumerate(parts):
                if merged and not eparts[k]:
                    merged[-1][0][0] += part[0]
                    merged[-1][0][2] = part[2]
                    merged[-1][2].append(part[0][0])
                elif merged and not merged[-1][1]:
                    merged[-1][0][0] += part[0]
                    merged[-1][0][2] = part[2]
                    merged[-1][1] += eparts[k]
                    merged[-1][2].append(part[0][0])
                else:
                    merged.append([[list(part[0]), part[1], part[2]], list(eparts[k]), []])
            sections = []
            for (fs, a, b), elist, joined in merged:
                assert elist, (book, slug, fs)
                # Greek
                pieces = []
                gi = sec_at(a)
                while gi < len(secs) and starts[gi] < b:
                    s0 = starts[gi]
                    t = secs[gi][3]
                    sub = t[max(a, s0) - s0:min(b, s0 + len(t)) - s0].strip()
                    if sub:
                        pieces.append(f"<sup>{label(*secs[gi][:3])}</sup>{html_greek(sub)}")
                    gi += 1
                greek = " ".join(pieces)
                english = "<p>" + " ".join(f"<sup>{label(book, c, s)}</sup>{esc(t).replace(chr(10), '<br>')}"
                                           for c, s, t, ok in elist) + "</p>"
                g_first, g_last = ref_g(a), ref_g(b - 1)
                e_first, e_last = label(book, elist[0][0], elist[0][1]), label(book, elist[-1][0], elist[-1][1])
                notes = []
                for f in fs:
                    bq, br = begin_quote(f)
                    eq, er = end_quote(f)
                    m = meta[f]
                    n = f"fol. {f} begins ‹{bq}› ({br}), ends ‹{eq}› ({er})"
                    if m.get("src") == "herodotus-egypt":
                        n += " (page breaks read on the image for the Herodotus on Egypt collection)"
                    notes.append(n + ".")
                    k = order.index(f)
                    if f in split:
                        notes.append(f"The word ‹{split[f]}› is divided between fol. {order[k - 1]} and fol. {f}; it is given with fol. {order[k - 1]}.")
                    if m.get("join"):
                        notes.append(m["join"])
                    if k + 1 < len(order) and meta[order[k + 1]].get("join"):
                        notes.append(meta[order[k + 1]]["join"])
                    for key in ("note", "bnote"):
                        if m.get(key):
                            notes.append(m[key])
                head = (f"{MS}, fol. {', '.join(fs)}: Greek here {g_first}" + (f" to {g_last}" if g_last != g_first else "")
                        + ". Checked on the image (first and last words read and located in the Greek; each break checked "
                        "against the neighbouring page): " + " ".join(notes))
                if len(fs) > 1:
                    head += (f" This section joins the text of fol. {' and '.join(fs)} that belongs to these chapters, because the part "
                             "on one of the pages is too short to carry any of Godley's sentences on its own.")
                head += (f" English here: {e_first}" + (f" to {e_last}" if e_last != e_first else "")
                         + " (Godley's sentences for the sections whose Greek lies mostly on this page).")
                sec_label = f"fol. {fs[0]}" if len(fs) == 1 else f"fol. {fs[0]}-{fs[-1]}"
                sections.append({
                    "section": sec_label,
                    "original_ref": f"Herodotus, Histories {g_first}" + (f"-{g_last}" if g_last != g_first else "") + f"; {MS}, {sec_label}",
                    "original_text": greek,
                    "text": english,
                    "scan_pages": [f"{KEY}/{scan_name(f)}" for f in fs],
                    "scan_note": head,
                })
                for f in fs:
                    get_scan(f, svc, cache)
            n_order += 1
            fols = [f for s in sections for f in s["section"].replace("fol. ", "").split("-")]
            all_f = list(dict.fromkeys(f for sct in sections for f in [x.split("-f")[-1][:-4].lstrip("0") for x in sct["scan_pages"]]))
            tid = f"{PREFIX}{book}-{c0}-{c1}-{slug}"
            full_title = f"Herodotus, Histories {book}.{c0}-{c1}: {title}"
            intro = (
                "<p>Herodotus of Halicarnassus wrote the <em>Histories</em> in the third quarter of the 5th century BCE, an inquiry "
                "into the deeds of Greeks and barbarians and the causes of the wars between them, later divided into nine books. "
                + esc(BOOK_INTRO.get(book, "")) + "</p>"
                f"<p>The photographs are of {esc(MS_LONG)}, the oldest surviving manuscript of the complete <em>Histories</em>, from the "
                "Teca Digitale of the Biblioteca Medicea Laurenziana. Each section below is the text of one page, or of the part of a page "
                "that falls within these chapters. The first and last words of every page were read on the photograph and located in the "
                "Greek, and every page break was checked against the next page; the notes quote these words. Readers' notes in the margins "
                "are not part of the text and are mentioned where they occur.</p>"
                "<p>The Greek is the text printed in A. D. Godley's Loeb edition (1920-1925), from Perseus; it is the edited text, not a "
                "transcription of the manuscript, whose wording differs in places. The English is Godley's translation as printed, from "
                "Wikisource. Godley's English carries only chapter numbers; the section numbers shown in it were placed by comparison "
                "with the Perseus version of his translation. Each page's English is cut at the end of one of Godley's sentences, so it "
                "can begin or end a few lines away from the Greek of the page; each note gives the exact ranges.</p>"
                f"<p>This entry covers chapters {book}.{c0}-{c1}, on fol. {all_f[0]}" + (f" to {all_f[-1]}" if len(all_f) > 1 else "") + ".</p>"
            )
            entry = {
                "id": tid, "slug": tid, "title": full_title,
                "language": "Greek (Godley's Loeb text) / English (Godley)",
                "source": f"Florence, {MS} (10th c.) via BML Teca Digitale + Greek of Godley's Loeb (Perseus) + English of A. D. Godley (Loeb, Wikisource)",
                "description": desc,
                "introduction": intro,
                "translator_notes": [
                    "Greek: the text printed in A. D. Godley's Loeb edition, via Perseus (tlg0016.tlg001.perseus-grc2). Square brackets mark words the editor considers later additions; [...] marks a gap the editor indicates. Perseus note markers are omitted.",
                    f"English: A. D. Godley, Herodotus {GODLEY_VOLS[book]} (Loeb Classical Library), as transcribed on Wikisource. Godley's footnotes are omitted.",
                    "Section numbers in the English were placed by comparing Godley's text with the Perseus version of his translation; where a section begins inside one of Godley's sentences, the English is kept with the page that holds the start of that sentence.",
                ],
                "translation": sections,
                "verification": {
                    "scan_source": f"Biblioteca Medicea Laurenziana, Teca Digitale (IIIF), {MS}, fol. {all_f[0]}-{all_f[-1]}; record {RECORD}",
                    "scan_license": "Teca Digitale access 'Pubblico'; reproduced for non-commercial study with credit 'Biblioteca Medicea Laurenziana, Plut. 70.3, su concessione del MiC'",
                    "scan_manuscript": MS_LONG,
                    "scan_mapping": ("Checked on the images: the first and last words of every page were read on the photograph and located in the "
                                     "Greek, and every page break was checked for continuity with the next page (data/sources/herodotus/page_map.json; "
                                     "the words are quoted in each section's scan_note)."),
                    "scan_mapping_urls": [RECORD, MANIFEST],
                    "scan_local_paths": list(dict.fromkeys(x for s in sections for x in s["scan_pages"])),
                    "original_text_source": f"Herodotus, ed. and tr. A. D. Godley (Loeb, 1920-1925), Greek text via Perseus canonical-greekLit tlg0016.tlg001.perseus-grc2 ({PERSEUS_GRC})",
                    "original_text_license": "edition public domain (1920-1925); Perseus digital text CC BY-SA 4.0",
                    "translation_source": f"A. D. Godley, Herodotus {GODLEY_VOLS[book]} (London: Heinemann; New York: Putnam), Book {ROMAN[book]}; transcription {WIKISOURCE.format(ROMAN[book])}; section numbers placed by comparison with {PERSEUS_ENG}",
                    "translation_license": "public domain (published 1920-1925; US copyright not renewed)",
                    "translator": "A. D. Godley (1920-1925)",
                    "verified_date": TODAY,
                },
            }
            (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
            rows.append({
                "id": tid, "slug": tid, "order": n_order, "title": full_title, "author_id": "herodotus",
                "language": "Greek", "era": "Classical", "tradition": "greek", "category": "history",
                "date_approx": "c. 430 BCE (composition); 10th c. (Laur. Plut. 70.3)", "century": -5,
                "source": entry["source"], "description": desc,
                "themes": ["herodotus", "histories", f"histories-book-{book}", "greek", "manuscript", "verified"],
                "is_first_translation": False, "status": "published",
                "scans": {"pages": [{"file": x, "caption": f"{MS}, fol. {x.split('-f')[-1][:-4].lstrip('0')}"}
                                    for x in entry["verification"]["scan_local_paths"]]},
            })
            print(f"  {tid}: {len(sections)} sections, fol. {all_f[0]}-{all_f[-1]}")
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX, "label": "Herodotus, Histories (Florence manuscript)",
            "group": "Greece", "date_sort": -430,
            "author_name": "Herodotus (c. 430 BCE; Florence manuscript, 10th c.)",
            "source_url": RECORD,
            "critical_edition": "Greek of A. D. Godley's Loeb edition (1920-1925), via Perseus",
            "translator_name": "A. D. Godley (1920-1925)",
            "original_lang_label": "Greek · Godley (Loeb)",
            "original_lang_code": "grc", "edition_label": "",
            "search_terms": "herodotus histories persian wars croesus cyrus solon lydia medes persia babylon egypt nile pyramids cambyses polycrates darius scythia",
            "description": ("Herodotus' Histories page by page on the oldest manuscript of the work, Florence, Laur. Plut. 70.3 (10th century), "
                            "with Godley's Greek text and his English translation. Books " + ", ".join(str(b) for b in books) + " are complete."),
        },
        "texts": rows,
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {COLL.relative_to(ROOT)} ({len(rows)} entries)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", help="folder of page images already downloaded from the same IIIF service (NNNNr.jpg)")
    args = ap.parse_args()
    pmap = json.loads((SRC / "page_map.json").read_text(encoding="utf-8"))
    build(pmap.get("complete_books", [1, 2, 3]), args.cache)
