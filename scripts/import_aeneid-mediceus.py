#!/usr/bin/env python3
"""
import_aeneid-mediceus.py: Virgil, Aeneid 1, 2, 4 and 6 on the Codex Mediceus,
Florence, Biblioteca Medicea Laurenziana, Plut. 39.1 (5th century, rustic capitals).

Four entries, one per book; every section lists the page or pages that carry its lines.

Why a new collection and not more rows in "virgil": that collection shows two short passages on two
Vatican manuscripts, and scripts/import_virgil.py deletes every published file that starts with
"verified-virgil-" and is not its own. This key and prefix therefore do not begin with "virgil".
Aeneid 6.724-751 is also in that collection, on another manuscript; the introduction to Book 6 says so.

Chain of evidence
  1. MANUSCRIPT  BML Plut. 39.1, Teca digitale (CONTENTdm IIIF), manifest saved in
     data/sources/virgil-aeneid/laur39-1-manifest.json; page photographs in
     data/sources/virgil-aeneid/photos/<folio>.jpg. On 2026-12-24 the host answered a request for its
     robots.txt with a bot check, so this script fetches nothing: it works only from the files on disk.
  2. MAPPING  The first two and last two written lines of every page used (111 pages) were read on the
     photographs and found in the Latin text; the line numbers are in PAGES. The written lines of every
     page were counted (29 to a full page; ROWS lists the exceptions) and the count must agree with
     the line numbers, or this script stops. That is how the lines the copyist skipped were found:
     supplied by a corrector on the same page (SUPPLIED) or missing (ABSENT, left out of both columns).
  3. LATIN  J. B. Greenough (Ginn), Perseus phi0690.phi003.perseus-lat2.
  4. ENGLISH  Theodore C. Williams (Houghton Mifflin), Perseus phi0690.phi003.perseus-eng2, whose header
     gives the 1910 printing. Compared word by word with the OCR of the first printing (copyright 1908,
     published November 1908), archive.org item neidofvirgil00virg_0, title page and copyright page read
     in the OCR. Scanning slips in the Perseus file are corrected from that printing (PRINTED).
     Section breaks: Perseus' own paragraph breaks, which give the Latin line where each English paragraph
     begins; each was checked by reading the two texts side by side, moved or divided where needed.

Usage: python3 scripts/import_aeneid-mediceus.py
"""
import html as H
import json
import re
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

KEY = "aeneid-mediceus"
PREFIX = f"verified-{KEY}-"
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / "virgil-aeneid"
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
TEI = "{http://www.tei-c.org/ns/1.0}"
MANIFEST = "https://cdm21059.contentdm.oclc.org/iiif/plutei:669574/manifest.json"
PERSEUS = "https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/master/data/phi0690/phi003/phi0690.phi003.perseus-{}.xml"
PRINT_URL = "https://archive.org/details/neidofvirgil00virg_0"

# (first folio side, first Latin line of each page in order). Each page ends where the next begins.
PAGES = {
    1: ("48r", [1, 30, 59, 88, 117, 146, 176, 205, 234, 263, 292, 321, 350, 379, 408, 437, 466, 495, 524, 553,
                582, 610, 639, 668, 697, 726, 755], 756),
    2: ("61v", [1, 31, 60, 90, 119, 148, 177, 206, 235, 264, 293, 322, 351, 380, 409, 439, 468, 497, 526, 555,
                606, 635, 665, 694, 723, 752, 781], 804),
    4: ("87v", [1, 30, 59, 88, 117, 146, 175, 204, 233, 263, 293, 322, 351, 380, 409, 438, 467, 496, 525, 555,
                584, 613, 642, 671, 700], 705),
    6: ("116r", [1, 30, 59, 88, 117, 146, 175, 204, 233, 263, 292, 321, 350, 379, 408, 437, 466, 495, 524, 553,
                 582, 611, 640, 669, 698, 727, 756, 785, 814, 843, 872, 901], 901),
}
ROWS = {"61r": 2, "74v": 24, "91v": 30, "99v": 6, "131v": 1}      # written verse lines; all others 29
EXTRA_ROWS = {"58r": 1}                                          # 1.588 written twice, first copy erased
ABSENT = {2: set(range(567, 589)), 4: {273, 528}, 6: {242}}       # not (legibly) on the page
SUPPLIED = {   # skipped by the copyist, added on the same page by a corrector
    (1, 170): "Line 170, skipped by the copyist, is written in small letters at the foot of the page.",
    (2, 8): "Line 8, skipped by the copyist, is written in small letters between lines 7 and 9.",
    (2, 76): "Line 76 is not in the column; a later hand added it in red at the foot of the page.",
    (2, 418): "Line 418, skipped by the copyist, was added at the foot of the page; the ink there is very faint.",
    (2, 644): "Line 644, skipped by the copyist, is written in small letters at the foot of the page; the parchment is dark there.",
}
PAGE_REMARKS = {   # folio: (book, first line concerned, last line concerned, remark)
    "50v": (1, 168, 169, "The page has line 169 before line 168; letters in the margin mark the right order."),
    "52r": (1, 234, 234, "The first line of the page is rubbed; its opening word, certe, is written again above it."),
    "58r": (1, 588, 588, "Line 588 was written twice and the second copy rubbed out."),
    "73r": (2, 694, 696, "A hole at the top left of the page takes away a few letters of its first lines."),
}
GAPS = {   # (book, after line): marker shown in both columns
    (2, 566): "[lines 567-588 are not on this page]",
    (4, 272): "[line 273 is not in the text of this page]",
    (4, 527): "[line 528 is not in the text of this page]",
    (6, 241): "[line 242 is not on this page]",
}
GAP_NOTES = {
    (2, 566): "The edition prints lines 567-588 (Aeneas sees Helen) in brackets; the page goes from 566 straight to 589, so they are left out in both languages, with the words of the English that open the next sentence (so I raved ...).",
    (4, 272): "The edition prints line 273 in brackets; the page goes from 272 to 274. A line added at the foot of the page is too faint to read, so line 273 is left out in both languages.",
    (4, 527): "The edition prints line 528 in brackets; the page goes from 527 to 529. A line added at the foot of the page is too faint to read, so line 528 is left out in both languages.",
    (6, 241): "The edition prints line 242 in brackets; the page goes from 241 to 243, so it is left out in both languages.",
}

# Section starts: {Latin line: English line, or (English line, words of that line that belong to the section before)}
STARTS = {
    1: {1: 1, 8: 12, 12: 17, 34: 50, 50: 71, 65: 90, 76: 104, 81: 111, 102: 136, 124: 165,
        132: (176, "he voiced this word:"), 142: 190, 157: 211, 180: 230, 198: 266, 208: 279, 223: 299, 254: 346,
        272: 370, 297: 405, 305: 417, 325: 448, 335: 461, 372: 516, 387: 541, 402: 561, 418: 582, 441: 616,
        464: 648, 494: 690, 520: 728, 544: 760, 561: 787, 579: 813, 613: 863, 643: 906, 657: 925, 695: 979,
        723: 1019},
    2: {1: 1, 13: 18, 21: (27, "with arms and soldiery."), 40: 54, 57: 77, 77: 102, 105: 139, 145: 201, 162: 226,
        195: 271, 234: (320, "in general acclaim."), 250: 343, 268: 369, 298: 407, 318: 431, 347: 468, 370: 498,
        402: 536, 438: (586, "to Priam's palace,"), 453: 606, 469: 626, 506: 678, 526: 706, 559: 751, 589: 792,
        624: 834, 634: 848, 650: 870, 671: 903, 679: 914, 692: 932, 721: 972, 752: 1014, 771: 1037, 795: 1067},
    4: {1: 1, 31: 44, 54: 75, 90: 131, 105: 152, 129: (184, "and laughed such guile to see."), 160: 227, 173: 246,
        198: 282, 219: 314, 238: 341, 265: (378, "her gift of love;"), 279: 398, 296: 419, 331: 466, 362: 508,
        393: 552, 416: (584, "each hope of living:"), 437: 614, 450: 632, 474: (661, "avenging horrors wait."),
        504: 700, 522: 725, 553: (769, "made at Sichaeus' grave.”"), 571: 794, 584: 813, 607: 846, 630: 881,
        659: (921, "upon my kingdom's bound!”"), 693: (972, "which when she saw, she groaned.")},
    6: {1: 1, 14: 20, 42: 57, 77: (104, "So ceased his voice;"), 98: 133, 124: 168, 156: 212, 183: 247, 212: 280,
        236: 310, 264: 348, 268: 355, 282: 371, 295: 386, 317: 410, 337: 437, 363: (471, "Toss me along the coast."),
        384: 499, 417: 541, 426: 553, 456: 590, 477: 616, 494: 639, 513: 665, 535: 693, 548: 708, 576: 744,
        601: 773, 628: 809, 637: 820, 656: 847, 679: (877, "They left the height they trod;"), 703: 912, 724: 942,
        752: 978, 756: 983, 777: 1011, 801: 1042, 836: 1092, 854: 1119, 893: 1168},
}
# English that renders lines the page does not carry: {book: [(first line, last line, words cut or None = whole lines, gap)]}
ENG_CUTS = {
    2: [(762, 791, None, (2, 566))],
    4: [(390, 391, ["if all the arduous toil", "to thine own honor speak not,"], (4, 272)),
        (733, 734, ["the stings of care", "ceased troubling, and no heart its burden knew."], (4, 527))],
    6: [(318, 318, None, (6, 241))],
}

# Slips of the Perseus file, corrected from the 1908 printing: {(book, English line): (Perseus, printed)}
PRINTED = {
    (1, 531): ("Phryglan", "Phrygian"), (2, 87): ("clout", "flout"), (2, 517): ("Cormbus", "Coroebus"),
    (2, 781): ("cloth our", "doth our"), (2, 1009): ("tried me", "hied me"), (2, 1030): ("messy", "massy"),
    (2, 1047): ("or hath", "nor hath"), (2, 1052): ("benignant Bow", "benignant flow"), (4, 63): ("I bow", "I trow"),
    (4, 110): ("frembling", "trembling"), (4, 369): ("merge", "marge"), (4, 480): ("of foil", "of toil"),
    (4, 543): ("bring me never", "bring me news"), (4, 688): ("palalce", "palace"), (4, 699): ("tried her", "hied her"),
    (4, 731): ("merge", "marge"), (4, 763): ("thee,—my own", "thee,—by my own"), (4, 773): ("slumher", "slumber"),
    (4, 856): ("Iove's", "Jove's"), (6, 106): ("stove", "strove"), (6, 107): ("To fing", "To fling"),
    (6, 111): ("adoors", "doors"), (6, 262): ("lie stayed", "he stayed"), (6, 444): ("o'crwhelming", "o'erwhelming"),
    (6, 480): ("you Stygian", "yon Stygian"), (6, 604): ("Aaeneas", "Aeneas"), (6, 1046): ("Baechus", "Bacchus"),
    (6, 1133): ("Tests", "rests"), (6, 1148): ("woe' is", "woe is"),
}
IL = re.compile(r"\bI(?=(?:ong|onger|ost|oved|ove|ook|ooked|ooming|ord|oud|ofty|ow|ying|yre)\b)")   # capital I for l

BOOKS = {
    1: {"slug": "book-1", "roman": "I", "title": "Virgil, Aeneid 1: the storm and the arrival at Carthage",
        "desc": "The first book of the Aeneid: Juno's anger, the storm that scatters the Trojan ships, Jupiter's promise of Rome, and Aeneas' welcome by Dido at Carthage. Shown on the Codex Mediceus (5th century).",
        "sum": "<p>The poem opens with its subject, <em>arma virumque cano</em>, 'arms and the man'. Juno has the winds let loose on the Trojan fleet; Neptune calms the sea and Aeneas lands in Africa with seven ships. Jupiter tells Venus what lies ahead: Lavinium, Alba Longa, Rome and an empire without end. Venus, dressed as a huntress, sends her son on to Carthage, where he sees the Trojan War painted in Juno's temple and Queen Dido takes the Trojans in. At the feast Cupid, in the shape of Aeneas' son, makes her fall in love, and she asks to hear the story of Troy.</p>",
        "themes": ["juno", "dido", "carthage", "rome", "arma-virumque-cano"],
        "note": "The whole book, 756 lines, is on these pages."},
    2: {"slug": "book-2", "roman": "II", "title": "Virgil, Aeneid 2: the wooden horse and the fall of Troy",
        "desc": "The second book of the Aeneid: Aeneas tells Dido of the wooden horse, Laocoon and the serpents, the death of Priam, and his escape from burning Troy with his father on his shoulders. Shown on the Codex Mediceus (5th century).",
        "sum": "<p>Aeneas tells the story of Troy's last night. The Greeks leave a wooden horse and pretend to sail away; Sinon's lies and the death of Laocoon persuade the Trojans to bring it inside. In the night the city is taken, Priam is killed at his own altar, and Venus shows her son the gods themselves pulling Troy down. Aeneas carries his father Anchises out on his shoulders with the household gods, leading his small son by the hand. His wife Creusa is lost on the way, and her ghost tells him of the land he will reach in the west.</p>",
        "themes": ["troy", "trojan-horse", "laocoon", "priam", "anchises"],
        "note": "The pages hold the whole book except lines 567-588, the passage in which Aeneas sees Helen and thinks of killing her. The edition prints those lines in brackets; this manuscript does not have them, so they are not shown here in either language."},
    4: {"slug": "book-4", "roman": "IV", "title": "Virgil, Aeneid 4: Dido",
        "desc": "The fourth book of the Aeneid: Dido's love for Aeneas, the hunt and the storm, Mercury's order to leave, her curse on the Trojans and her death on the pyre. Shown on the Codex Mediceus (5th century).",
        "sum": "<p>Dido is in love and her sister Anna urges her on. Juno and Venus arrange a storm during a hunt, and Dido and Aeneas shelter in the same cave; Dido calls it marriage. Rumour carries the news to King Iarbas, his prayer reaches Jupiter, and Mercury is sent to order Aeneas to sail for Italy. He obeys. Dido pleads, rages, and has a pyre built; as the ships leave she curses the Trojans, calls for an avenger to rise from her bones, and dies on Aeneas' sword.</p>",
        "themes": ["dido", "carthage", "mercury", "fama", "hannibal"],
        "note": "The pages hold the whole book except two lines the edition prints in brackets, 273 and 528. The copyist did not write them; a line added at the foot of fol. 92r and another at the foot of fol. 96v are too faint to read, so both are left out here in both languages."},
    6: {"slug": "book-6", "roman": "VI", "title": "Virgil, Aeneid 6: the descent to the underworld",
        "desc": "The sixth book of the Aeneid: the Sibyl of Cumae, the golden bough, the rivers and judges of the dead, Tartarus and Elysium, and Anchises' account of the return of souls and the future of Rome. Shown on the Codex Mediceus (5th century).",
        "sum": "<p>Aeneas lands at Cumae and asks the Sibyl to take him to his dead father. She sends him for the golden bough, and they go down past the monsters at the gate to Charon's boat and the river Styx. He meets his unburied helmsman Palinurus, Dido, who will not speak to him, and Deiphobus; the Sibyl describes Tartarus and its punishments. In Elysium Anchises explains how one mind moves the world, how souls are cleansed and return to bodies, and shows him the Romans still to be born, down to Augustus and the young Marcellus. Aeneas leaves by the ivory gate.</p>",
        "themes": ["underworld", "sibyl", "golden-bough", "charon", "tartarus", "elysium", "anchises", "world-soul", "reincarnation", "theosis"],
        "note": "The pages hold the whole book except line 242, a line explaining the name Aornos that the edition prints in brackets and this manuscript does not have; it is left out here in both languages. Lines 724-751 (Anchises on the world-soul) are also shown separately in this library on another manuscript, the Vergilius Vaticanus."},
}


def words(e):
    if e.tag == TEI + "note":
        return ""
    if e.tag == TEI + "choice":
        return words(e.find(TEI + "reg"))
    return (e.text or "") + "".join(words(c) + (c.tail or "") for c in e)


def book_lines(ed, book):
    root = ET.parse(SRC / f"phi0690.phi003.perseus-{ed}.xml").getroot()
    div = [d for d in root.iter(TEI + "div") if d.get("subtype") == "book" and d.get("n") == str(book)][0]
    out = {int(l.get("n")): re.sub(r"\s+", " ", words(l)).strip() for l in div.iter(TEI + "l")}
    assert sorted(out) == list(range(1, len(out) + 1)), (ed, book)
    return out


def fixed_english(book):
    eng = book_lines("eng2", book)
    for (b, n), (old, new) in PRINTED.items():
        if b == book:
            assert eng[n].count(old) == 1, (b, n, eng[n])
            eng[n] = eng[n].replace(old, new)
    for n, t in eng.items():
        t = IL.sub("l", t)
        eng[n] = re.sub(r"(?<![\d\w])0(?!\d)", "O", t) if book == 6 else t
        assert not re.search(r"\d", eng[n]), (book, n, eng[n])
    return eng


def pages(book):
    first, starts, last = PAGES[book]
    n, side = int(first[:-1]), first[-1]
    out = []
    for a, b in zip(starts, starts[1:] + [last + 1]):
        fol = f"{n}{side}"
        lines = [x for x in range(a, b) if x not in ABSENT.get(book, ())]
        column = [x for x in lines if (book, x) not in SUPPLIED]
        assert len(column) + EXTRA_ROWS.get(fol, 0) == ROWS.get(fol, 29), (fol, len(column))
        out.append({"fol": fol, "a": lines[0], "b": lines[-1], "rows": ROWS.get(fol, 29)})
        n, side = (n, "v") if side == "r" else (n + 1, "r")
    return out


def esc(t):
    return H.escape(t, quote=False)


def opening(t, k=4):
    return re.sub(r"[^\w\s]", "", " ".join(re.sub(r"—", " ", t).split()[:k])).strip()


def scan(fol):
    from PIL import Image
    path = SCAN_DIR / f"plut39-1-f{fol}.jpg"
    if not path.exists():
        im = Image.open(SRC / "photos" / f"{fol}.jpg").convert("RGB")
        im.thumbnail((2000, 2000), Image.LANCZOS)
        im.save(path, quality=82)
    return f"{KEY}/{path.name}"


def gap_html(g):
    return f'<span class="lacuna">{GAPS[g]}</span>'


def english(book, eng, start, end):
    """HTML lines from the English break `start` up to the break `end`."""
    n0, cut0 = start if isinstance(start, tuple) else (start, "")
    n1, cut1 = end if isinstance(end, tuple) else (end, "")
    out = []
    for n in range(n0, n1 + 1):
        t = eng.get(n, "")
        if n == n1:
            if not cut1:
                break
            assert t.startswith(cut1), (book, n, t)
            t = cut1
        elif n == n0 and cut0:
            assert t.startswith(cut0), (book, n, t)
            t = t[len(cut0):].strip()
        t = esc(t)
        for a, b, cuts, g in ENG_CUTS.get(book, ()):
            if a <= n <= b:
                mark = gap_html(g) if n == a else ""
                if cuts is None:
                    t = mark
                else:
                    assert cuts[n - a] in t, (book, n, t)
                    t = re.sub(r"\s+", " ", t.replace(cuts[n - a], mark)).strip()
        if t:
            out.append(t)
    return out


def build(book, order):
    B = BOOKS[book]
    lat, eng, pgs = book_lines("lat2", book), fixed_english(book), pages(book)
    starts = list(STARTS[book].items())
    secs = []
    seen_l, last = [], max(lat)
    for (a, e0), nxt in zip(starts, starts[1:] + [(last + 1, max(eng) + 1)]):
        b = nxt[0] - 1
        nums = [n for n in range(a, b + 1) if n not in ABSENT.get(book, ())]
        rng = f"{a}-{nums[-1]}"
        rows, gaps = [], []
        for n in nums:
            rows.append(f"<sup>{n}</sup>{esc(lat[n])}")
            if (book, n) in GAPS:
                rows.append(gap_html((book, n)))
                gaps.append((book, n))
        seen_l += nums
        on = [p for p in pgs if p["a"] <= nums[-1] and p["b"] >= a]
        note = []
        for p in on:
            x, y = max(p["a"], a), min(p["b"], nums[-1])
            what = f"Lines {x}-{y} are" if x != y else f"Line {x} is"
            note.append(f"{what} on fol. {p['fol']}, which begins with line {p['a']} ({opening(lat[p['a']])})"
                        + (f" and ends with line {p['b']} ({opening(lat[p['b']])})." if p["a"] != p["b"] else "."))
        note.append("Checked on the image: the first and last lines of the page were read and its written lines counted."
                    if len(on) == 1 else
                    "Checked on the images: the first and last lines of each page were read and its written lines counted.")
        note += [SUPPLIED[(book, n)] for n in nums if (book, n) in SUPPLIED]
        note += [r[3] for r in PAGE_REMARKS.values() if r[0] == book and r[1] <= nums[-1] and r[2] >= a]
        note += [GAP_NOTES[g] for g in gaps]
        note.append("The Latin is the edition's text; the manuscript's spelling and some of its words differ.")
        if book == 6 and a == 724:
            note.append("These lines are also shown in this library on the Vergilius Vaticanus (Vat. lat. 3225).")
        en = english(book, eng, e0, nxt[1])
        assert en
        secs.append({
            "section": rng,
            "original_ref": f"Virgil, Aeneid {book}.{rng}; Plut. 39.1 fol. " + ", ".join(p["fol"] for p in on),
            "original_text": "<p>" + "<br>\n".join(rows) + "</p>",
            "text": f"<p><sup>{a}</sup>" + "<br>\n".join(en) + "</p>",
            "scan_pages": [scan(p["fol"]) for p in on],
            "scan_note": " ".join(note),
        })
    assert seen_l == [n for n in range(1, last + 1) if n not in ABSENT.get(book, ())]
    f0, f1 = pgs[0]["fol"], pgs[-1]["fol"]
    tid = PREFIX + B["slug"]
    src = f"Florence, BML, Plut. 39.1 (Codex Mediceus) fol. {f0}-{f1} (Teca digitale) + Greenough Latin (Perseus) + Theodore C. Williams English (Perseus)"
    intro = B["sum"] + (
        "\n\n<p>The pages are from Florence, Biblioteca Medicea Laurenziana, Plut. 39.1, the Codex Mediceus of Virgil, a parchment book "
        "that the library dates to the 5th century. It holds part of the Eclogues, the four books of the Georgics and all twelve books of the Aeneid, "
        f"written in rustic capitals, 29 lines to a full page, without spaces between the words. Book {book} runs from fol. {f0} to fol. {f1}. "
        "Each section below is a group of lines and shows the page or pages that carry it. "
        f"{B['note']} Where the copyist skipped a line and a corrector added it on the same page, the note to that section says so.</p>\n\n"
        "<p>The Latin is J. B. Greenough's edition, not a transcription of the manuscript, so its spelling and some of its words differ from what the page shows. "
        "The English is Theodore C. Williams' verse translation, which has more lines than the Latin; the small number at the head of each English section "
        "is the Latin line where it begins. Books 1, 2, 4 and 6 are shown in this collection; books 3, 5 and 7 to 12 are not.</p>")
    scans = [scan(p["fol"]) for p in pgs]
    entry = {
        "id": tid, "slug": tid, "title": B["title"], "language": "Latin / English", "source": src,
        "description": B["desc"], "introduction": intro,
        "translator_notes": [
            "Latin: J. B. Greenough, The Bucolics, Aeneid, and Georgics of Virgil (Boston: Ginn), Perseus digital text. Lines the edition prints in brackets are shown when the manuscript has them.",
            "English: Theodore C. Williams, The Aeneid of Virgil (Boston: Houghton Mifflin, 1910; first published 1908), Perseus digital text. Scanning slips in that text (such as 'Iong' for 'long' and 'frembling' for 'trembling') are corrected from the 1908 printing; where the two printings use different words, the Perseus text is kept.",
        ],
        "translation": secs,
        "verification": {
            "scan_source": f"Biblioteca Medicea Laurenziana, Teca digitale, Plut. 39.1, IIIF manifest {MANIFEST} (fol. {f0}-{f1})",
            "scan_license": "Biblioteca Medicea Laurenziana, Florence; the library's record marks access 'Pubblico' and states no reuse licence; reproduced for non-commercial scholarly use with credit",
            "scan_manuscript": "Florence, Biblioteca Medicea Laurenziana, Plut. 39.1 (Codex Mediceus, Virgil siglum M), parchment, 5th century (library dating 401-500), rustic capitals, 29 lines a page; part of the Eclogues, Georgics 1-4, Aeneid 1-12",
            "scan_mapping": "Own visual check: the first two and last two written lines of every page were read on the photographs and identified in Greenough's text, and the written lines of every page were counted against the edition's line numbers",
            "scan_mapping_urls": [MANIFEST],
            "scan_local_paths": scans,
            "original_text_source": f"J. B. Greenough, The Bucolics, Aeneid, and Georgics of Virgil (Boston: Ginn and Company), Perseus canonical-latinLit phi0690.phi003.perseus-lat2 ({PERSEUS.format('lat2')})",
            "original_text_license": "edition public domain; Perseus digital text CC BY-SA 4.0",
            "translation_source": f"Theodore C. Williams, The Aeneid of Virgil (Boston: Houghton Mifflin, 1910), Perseus canonical-latinLit phi0690.phi003.perseus-eng2 ({PERSEUS.format('eng2')}); compared with the first printing, 1908 ({PRINT_URL})",
            "translation_license": "public domain in the US (first published November 1908; Perseus' printing 1910); Perseus digital text CC BY-SA 4.0",
            "translator": "Theodore C. Williams (1910)",
            "verified_date": TODAY,
        },
    }
    (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {tid}: {len(secs)} sections, {len(seen_l)} lines, {len(pgs)} pages")
    return {
        "id": tid, "slug": tid, "order": order, "title": B["title"], "author_id": "virgil", "language": "Latin",
        "era": "Imperial", "tradition": "roman", "category": "literature",
        "date_approx": "29-19 BCE (composition); manuscript 5th century", "century": -1, "source": src,
        "description": B["desc"], "themes": ["virgil", "aeneid", f"aeneid-{book}", "aeneas", *B["themes"], "latin", "verified"],
        "is_first_translation": False, "status": "published",
        "scans": {"pages": [{"file": s, "caption": f"Codex Mediceus, Plut. 39.1 fol. {p['fol']}"} for s, p in zip(scans, pgs)]},
    }


def main():
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    rows = [build(b, i) for i, b in enumerate(BOOKS, 1)]
    COLL.write_text(json.dumps({
        "collection": {
            "key": KEY, "prefix": PREFIX, "label": "Virgil, Aeneid (Codex Mediceus)", "group": "Rome", "date_sort": -19,
            "author_name": "Virgil (70-19 BCE); Codex Mediceus (5th century)",
            "source_url": MANIFEST,
            "critical_edition": "Greenough, Virgil (Ginn), via Perseus",
            "translator_name": "Theodore C. Williams (1910)",
            "original_lang_label": "Latin · Greenough", "original_lang_code": "la", "edition_label": "",
            "search_terms": "virgil vergil aeneid aeneas dido troy trojan horse laocoon priam carthage sibyl underworld golden bough anchises codex mediceus laurenziana arma virumque cano",
            "description": "Books 1, 2, 4 and 6 of Virgil's Aeneid (the storm and Carthage, the fall of Troy, Dido, and the descent to the underworld) on the Codex Mediceus, a 5th-century copy in rustic capitals kept in Florence.",
        },
        "texts": rows,
    }, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
