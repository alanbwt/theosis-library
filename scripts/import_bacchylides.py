#!/usr/bin/env python3
"""Bacchylides, odes read column by column on the London papyrus (collection key: bacchylides).

Chain of evidence
-----------------
Photograph   British Library, Papyrus 733: the Library's own photographs of the roll, served through
             its IIIF image service (manifest and catalogue record below; usage terms "Public Domain").
             The roll is mounted in four glazed frames; one image shows one frame. Each section's
             picture is one column, or the part of a column that holds the ode, cut from that image.
Greek        R. C. Jebb, Bacchylides: The Poems and Fragments (Cambridge, 1905), as encoded by the
             Perseus Digital Library (tlg0199.tlg001 and tlg0199.tlg002, perseus-grc2; CC BY-SA 4.0).
             Jebb's square brackets (restored letters) are kept as he prints them.
English      Jebb's own prose translation, printed facing his text in the same volume (1905, public
             domain). It is transcribed from the scan at archive.org (bacchylidespoems00bacciala):
             the OCR lines of the translation were taken from the scan's word boxes, every line was
             then read against the page images, and the slips of the OCR are corrected by the table
             FIXES below. Jebb's square brackets in the English are kept.
Mapping      Jebb's edition prints the papyrus column numbers beside the Greek, and the Perseus file
             carries them as notes ("Column 7"). The importer reads the verse at which each column
             begins from those notes. The numbers are the same as the numbers on the discs the
             Library has set above the columns. The first and last lines of every column, or part of
             a column, were then read on the photograph; what was read is in READ below and under
             each picture.

Re-runnable. Downloads are cached in data/sources/bacchylides/iiif/.
"""
import io
import json
import re
import time
import urllib.request
from pathlib import Path

from PIL import Image

KEY = "bacchylides"
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
UA = "TheosisLibrary/1.0 (non-commercial research; +https://theosislibrary.com)"
VERIFIED = "2026-12-24"

MANIFEST = "https://bl.digirati.io/iiif/ark:/81055/vdc_100059353531.0x000001"
RECORD = "https://searcharchives.bl.uk/catalog/040-002105120"
SVC = "https://bl.digirati.io/images/ark:/81055/vdc_100059353533.0x00000"
PERSEUS = {
    "tlg001": "https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0199/tlg001/tlg0199.tlg001.perseus-grc2.xml",
    "tlg002": "https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0199/tlg002/tlg0199.tlg002.perseus-grc2.xml",
}
JEBB = "https://archive.org/details/bacchylidespoems00bacciala"

# ---------------------------------------------------------------------------------------------------------
# 1. Sections. One row is one column, or the part of a column that holds the ode:
#    ode, column, part, first verse, last verse, frame, box on a 4000-pixel-wide overview of the frame.
# ---------------------------------------------------------------------------------------------------------
FRAME_W = {1: 15988, 2: 15910, 3: 15944, 4: 14915}
FRAME_COLS = {1: "columns 1 to 12", 2: "columns 13 to 22", 3: "columns 23 to 29", 4: "columns 30 to 39"}
SECTIONS = [
    (3, 2, "foot", 1, 10, 1, (450, 735, 850, 935)),
    (3, 3, "whole", 11, 44, 1, (815, 400, 1130, 960)),
    (3, 4, "whole", 45, 77, 1, (1120, 400, 1436, 960)),
    (3, 5, "top", 78, 98, 1, (1430, 425, 1750, 718)),
    (5, 6, "lower", 1, 25, 1, (1725, 549, 2025, 885)),
    (5, 7, "whole", 26, 58, 1, (2010, 400, 2320, 960)),
    (5, 8, "whole", 59, 91, 1, (2310, 400, 2630, 960)),
    (5, 9, "whole", 92, 123, 1, (2620, 400, 2910, 960)),
    (5, 10, "whole", 124, 155, 1, (2885, 400, 3225, 960)),
    (5, 11, "whole", 156, 187, 1, (3215, 400, 3530, 960)),
    (5, 12, "top", 188, 200, 1, (3520, 405, 3790, 596)),
    (17, 32, "foot", 1, 7, 4, (1055, 980, 1450, 1135)),
    (17, 33, "whole", 8, 41, 4, (1440, 480, 1760, 1160)),
    (17, 34, "whole", 42, 77, 4, (1745, 480, 2090, 1160)),
    (17, 35, "whole", 78, 113, 4, (2090, 480, 2430, 1160)),
    (17, 36, "top", 114, 132, 4, (2420, 515, 2785, 842)),
]
PART_WORDS = {"whole": "", "foot": ", foot of the column", "top": ", top of the column",
              "lower": ", lower part of the column", "middle": ", middle of the column"}


def sid(ode, col):
    return f"ode-{ode:02d}-col-{col:02d}"


def fetch_jpeg(url, tries=6):
    """The image server sometimes sends a cut-off file: accept only a JPEG that starts FFD8, ends FFD9
    and decodes fully."""
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            data = urllib.request.urlopen(req, timeout=180).read()
            if data[:2] == b"\xff\xd8" and data.rstrip(b"\x00")[-2:] == b"\xff\xd9":
                Image.open(io.BytesIO(data)).load()
                return data
            last = "cut-off JPEG"
        except Exception as e:  # noqa
            last = str(e)
        time.sleep(2 + 2 * i)
    raise RuntimeError(f"could not fetch {url}: {last}")


def make_images():
    cache = SRC / "iiif"
    cache.mkdir(parents=True, exist_ok=True)
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    urls = {}
    for ode, col, part, a, b, frame, (x0, y0, x1, y1) in SECTIONS:
        s = FRAME_W[frame] / 4000.0
        x, y, w, h = int(x0 * s), int(y0 * s), int((x1 - x0) * s), int((y1 - y0) * s)
        url = f"{SVC}{frame}/{x},{y},{w},{h}/!2000,2000/0/default.jpg"
        name = sid(ode, col)
        urls[name] = url
        raw = cache / f"{name}_{x}_{y}_{w}_{h}.jpg"
        if not raw.exists():
            raw.write_bytes(fetch_jpeg(url))
            time.sleep(0.4)
        im = Image.open(raw).convert("RGB")
        if max(im.size) > 2000:
            im.thumbnail((2000, 2000), Image.LANCZOS)
        im.save(SCAN_DIR / f"{name}.jpg", "JPEG", quality=82, optimize=True)
    keep = {f"{sid(r[0], r[1])}.jpg" for r in SECTIONS}
    for old in SCAN_DIR.glob("*.jpg"):
        if old.name not in keep:
            old.unlink()
    return urls


# ---------------------------------------------------------------------------------------------------------
# 2. Greek (Perseus TEI of Jebb 1905)
# ---------------------------------------------------------------------------------------------------------
ALLOWED_TAGS = {"l", "seg", "add", "milestone", "note", "head", "title", "persName", "div"}
# Jebb's tie under two vowels that are sung as one (Perseus: <seg type="sling">) is dropped and the word
# written whole. In these two verses the tied vowels end a word, so a space follows them.
SEG_ENDS_WORD = {(3, 22), (5, 196)}
# A slip of the digital file: verse 89 of Ode 3 is numbered 889.
N_FIX = {(3, 889): 89}
# Two slips of the digital file, corrected against the printed page (Jebb 1905, pp. 254 and 388):
# 3.11 ὃς (file: ὃ) and 17.126 θυμίᾳ (file: θυμία).
G_FIXES = {(3, 11): ("ὃ παρὰ", "ὃς παρὰ"), (17, 126): ("θυμία ", "θυμίᾳ ")}


def poem_xml(ode):
    f = "tlg0199.tlg001.perseus-grc2.xml" if ode <= 14 else "tlg0199.tlg002.perseus-grc2.xml"
    x = (SRC / f).read_text(encoding="utf-8")
    m = re.search(rf'<div [^>]*subtype="poem"[^>]*\bn="{ode}"[^>]*>', x) or \
        re.search(rf'<div [^>]*\bn="{ode}"[^>]*subtype="poem"[^>]*>', x)
    assert m, f"poem {ode} not found"
    start = m.end()
    nxt = re.search(r'<div [^>]*subtype="poem"', x[start:])
    return x[start: start + nxt.start()] if nxt else x[start:]


def clean_verse(ode, n, t):
    t = re.sub(r"<note[^>]*>.*?</note>", " ", t, flags=re.S)
    t = re.sub(r"\s*<seg[^>]*>\s*", "", t)
    t = re.sub(r"\s*</seg>\s*", " " if (ode, n) in SEG_ENDS_WORD else "", t)
    t = re.sub(r"<add>\s*", "⟨", t)
    t = re.sub(r"\s*</add>", "⟩", t)
    assert "<" not in re.sub(r"<milestone[^>]*/>", "", t), (ode, n, t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\s+([;,.·])", r"\1", t)
    assert t and not re.search(r"\d", t), (ode, n, t)
    if (ode, n) in G_FIXES:
        old, new = G_FIXES[(ode, n)]
        assert t.count(old) == 1, (ode, n, t)
        t = t.replace(old, new)
    # Jebb prints the digamma he adds in round brackets; the digital file drops the brackets.
    t = t.replace("ϝ", "(ϝ)")
    return t


def greek(ode):
    """-> ({verse number: text}, {column number: first verse of that column, from Jebb's marks})."""
    seg = poem_xml(ode)
    tags = set(re.findall(r"</?([A-Za-z]+)", seg))
    assert tags <= ALLOWED_TAGS, (ode, tags - ALLOWED_TAGS)
    verses, marks = {}, {}
    pos = 0
    last = 0
    for m in re.finditer(r'<l\b([^>]*)>(.*?)</l>|<note[^>]*type="Papyr"[^>]*>\s*Column (\d+)\s*</note>', seg, re.S):
        if m.group(3):
            marks[int(m.group(3))] = last + 1
        else:
            n = int(re.search(r'\bn="(\d+)"', m.group(1)).group(1))
            n = N_FIX.get((ode, n), n)
            assert n == last + 1, (ode, n, last)
            verses[n] = clean_verse(ode, n, m.group(2))
            last = n
        pos = m.end()
    return verses, marks


# ---------------------------------------------------------------------------------------------------------
# 3. English (Jebb's facing translation, transcribed from the scan)
# ---------------------------------------------------------------------------------------------------------
# The OCR's slips, found by reading every line of the translation against the page images. Each old
# string must occur exactly once in the ode. A hyphen at a line end is kept when lines are joined, so
# words divided by the printer appear here with the hyphen and are closed up.
FIXES = {
    3: [
        ("on decreed by Zeus", "doom decreed by Zeus"),
        ("the Persian ost.", "the Persian host."),
        ("gods, Then Delos-born", "gods. Then Delos-born"),
        ("[Ὁ But, as oft", "[? But, as oft"),
        ("son of Pheres :-—", "son of Pheres:—"),
        ("se praise also", "shall praise also"),
    ],
    5: [
        ("not in-glorious", "not inglorious"),
        ("unapproach-able", "unapproachable"),
        ("Porthaon. -", "Porthaon."),
        ("every mortal ; that crossed", "every mortal that crossed"),
        ("slew 1,", "slew I,"),
        ("destruc-tion", "destruction"),
        ("Daipylus", "Daïpylus"),
        ("*Tis said", "’Tis said"),
        ("born, : and never", "born, and never"),
        ("queenly bride’", "queenly bride.’"),
        ("Deianeira", "Deïaneira"),
    ],
    17: [
        ("“Ὁ son of peerless", "‘O son of peerless"),
        ("and said :-—", "and said:—"),
        ("“Ὁ Zeus, my sire", "‘O Zeus, my sire"),
        ("lord of thunder,’", "lord of thunder.’"),
    ],
}
LABEL = re.compile(r"\s+(?:[Ss]tr\.|[Aa]nt\.|epode)\s*\S{1,2}$")   # Jebb's strophe labels in the margin
ENGLISH_OK = re.compile(r"^[A-Za-zïë ,.;:!?‘’—\-\[\]\n]+$")


def english(ode):
    """-> the ode's translation as one string, paragraphs separated by a blank line."""
    paras = []
    for row in (SRC / "jebb-1905-ocr-lines.tsv").read_text(encoding="utf-8").splitlines():
        o, leaf, flag, text = row.split("\t")
        if int(o) != ode:
            continue
        text = LABEL.sub("", text).strip()
        if flag == "1" or not paras:
            paras.append(text)
        elif paras[-1].endswith("-"):
            paras[-1] += text
        else:
            paras[-1] += " " + text
    t = "\n\n".join(paras)
    for old, new in FIXES[ode]:
        assert t.count(old) == 1, (ode, old, t.count(old))
        t = t.replace(old, new)
    t = re.sub(r"[ \t]+([;:!?])", r"\1", t)
    t = re.sub(r"[ \t]+", " ", t)
    assert ENGLISH_OK.match(t), (ode, sorted(set(re.sub(r"[A-Za-zïë ,.;:!?‘’—\-\[\]\n]", "", t))))
    return t


# The phrase at which the English of each column begins (the first column of an ode begins at its start).
E_START = {
    (3, 3): "honoured by Zeus with the widest rule",
    (3, 4): "women are ruthlessly led captive",
    (3, 5): "‘As a mortal, thou must nourish",
    (5, 7): "he plies his wing",
    (5, 8): "descended of old to the house of Persephone",
    (5, 9): "but golden-haired Pallas",
    (5, 10): "and we fought strenuously for the beast’s tawny hide",
    (5, 11): "’Tis said that then",
    (5, 12): "We must give praise",
    (17, 33): "And the heart of Minos",
    (17, 34): "for I should not care to look",
    (17, 35): "and the son of Cronus, king Poseidon",
    (17, 36): "a choice wreath, dark with roses",
}


def split_english(ode, cols):
    t = english(ode)
    cuts = [0]
    for c in cols[1:]:
        ph = E_START[(ode, c)]
        assert t.count(ph) == 1, (ode, c, ph, t.count(ph))
        cuts.append(t.index(ph))
    assert cuts == sorted(cuts), (ode, cuts)
    cuts.append(len(t))
    out = {}
    for i, c in enumerate(cols):
        part = t[cuts[i]:cuts[i + 1]].strip()
        out[c] = "".join(f"<p>{p.strip()}</p>" for p in part.split("\n\n") if p.strip())
    return out


# ---------------------------------------------------------------------------------------------------------
# 4. What was read on each photograph, and notes on words that fall on the other side of a break
# ---------------------------------------------------------------------------------------------------------
READ = {
    (3, 2): "the ode begins eight lines from the foot of the column, with its title in a small hand in the left "
            "margin; its first line reads ‹αριστοκαρπου σικελιας κρεουσαν› and its second ‹δαματρα ιοστεφανον τε "
            "κουραν›; the left ends of verses 8 to 10 stand on a separate piece below, which reads ‹..βιον›, "
            "‹θροησε δε λ› and ‹α τρισευδαιμ›",
    (3, 3): "line 1 reads ‹ος παρα ζηνος λαχων› and line 2 ‹πλεισταρχον ελλανων γερας›; at the foot, on smaller "
            "pieces, stand the verse ends ‹ν αστυ› (verse 43) and ‹δινας› (verse 44)",
    (3, 4): "line 1 reads ‹πακτωλος αεικελιως γυναικες› and line 2 ‹εξ ευκτιτων μεγαρων αγονται›; the last line "
            "ends ‹ος ειπε φερη›",
    (3, 5): "line 1 reads ‹θνατον ευντα χρη διδυμους αεξειν›; the ode ends at line 21 of the column, which reads "
            "‹κηιας αηδονος›, below ‹και μελιγλωσσου τις υμνησει χαριν›",
    (5, 6): "the ode begins at line 9 of the column, under the last verse of Ode 4; its first line, broken by a "
            "hole, shows ‹ευ.οιρε› and the middle of ‹συρακοσιων›, its second reads ‹ιπποδινητων στρατα..› and its "
            "third begins ‹γνωσηι μεν›; the last two lines of the column read ‹ου νιν κορυφαι μεγαλας ισχουσι "
            "γαιας› and ‹ουδ αλος ακαματας›",
    (5, 7): "line 1 reads ‹δυσπαιπαλα κυματα νωμα›; the last line ends ‹αργικεραυ›",
    (5, 8): "line 1 reads ‹νου δωματα φερσεφονας τανισφυρου›; the last line reads ‹πεμψει κεφαλαι τα δε που›",
    (5, 9): "line 1 reads ‹παλλαδι ξανθαι μελει›; the last line ends ‹χολον αγροτερα›",
    (5, 10): "line 1 reads ‹λατους θυγατηρ περι δ αιθωνος δορας›; the last line reads ‹φασιν αδεισιβοαν›",
    (5, 11): "line 1 reads ‹αμφιτρυωνος παιδα μουνον δη τοτε›; the last line reads ‹χρη δ αλαθειας χαριν›",
    (5, 12): "line 1 begins ‹αινειν φθονον αμφ›; the ode ends at line 13 of the column, which begins ‹ζευς "
             "ακινητους εν ειρην›; the right edge of the column is broken, and Jebb prints the ends of six of "
             "these verses in square brackets",
    (17, 32): "the ode begins seven lines from the foot of the column, with its title in a small hand in the left "
              "margin; its first line reads ‹κυανοπρωρα μεν ναυς μενεκτυ..›, its fourth ‹κρητικον ταμνε πελαγος› "
              "and its last ‹κλυτας εκατι π.λεμαιγιδος αθαν..›",
    (17, 33): "line 1 reads ‹κνισεν τε μινω κεαρ›; the last line reads ‹ερυκεν υβριν ου γαρ αν θελοι›",
    (17, 34): "line 1 begins ‹μ αμβροτοι εραννον αο..›; the last line reads ‹ρυβρομον πελαγος κρονι..›",
    (17, 35): "line 1 reads ‹δε τοι πατηρ αναξ τελει›; the last line reads ‹κομαισι τ επεθηκεν ουλαις›",
    (17, 36): "line 1 reads ‹αμεμφεα πλοκον›; the ode ends at line 19 of the column, which reads ‹οπαζε θεοπομπον "
              "εσθλων τυχαν›",
}
STRADDLE = {
    (3, 4): "Jebb's ‘the gold-fraught tide of Pactolus runs red with blood’ closes the English of column 3; the "
            "river's name (Πακτωλός) is the first word of this column.",
    (5, 7): "Jebb's ‘nor the rough, steep waves of the unwearied sea’ closes the English of column 6; the words "
            "for ‘rough, steep waves’ (δυσπαίπαλα κύματα) are the first words of this column.",
    (5, 8): "The word ἀργικεραύνου is divided between the two columns, and δῦναι (‘descended’) stands in the last "
            "line of column 7.",
    (5, 9): "The words τὰ δέ που (‘but ... that, I ween’) stand at the end of column 8.",
    (5, 10): "Jebb's ‘Leto’s daughter’, in the English of column 9, renders this column's first two words "
             "(Λατοῦς θυγάτηρ).",
    (5, 11): "The words φασὶν ἀδεισιβόαν (‘’Tis said’ and ‘intrepid’) are the last line of column 10.",
    (5, 12): "The words χρὴ δʼ ἀλαθείας χάριν (‘We must’ and ‘for truth’s sake’) are the last line of column 11.",
    (17, 34): "The word θέλοιμʼ is divided between the two columns: οὐ γὰρ ἂν θέλοι- (‘for I should not care’) "
              "ends column 33.",
    (17, 35): "The word Κρονίδας (‘the son of Cronus’) is the last word of column 34.",
}

ODES = [
    {"n": 3, "slug": "ode-3", "file": "tlg001",
     "title": "Bacchylides, Ode 3: For Hieron of Syracuse, Chariot Victory at Olympia (468 BCE)",
     "jebb": "III", "heading": "For Hieron of Syracuse, victor in the four-horse chariot-race at Olympia. (468 B.C.)",
     "what": "a victory ode for Hieron, ruler of Syracuse, whose chariot won at Olympia in 468 BCE. Its centre is "
             "the story of Croesus on the pyre, saved by Apollo",
     "date": "468 BCE (composition); papyrus 2nd century CE", "themes": ["hieron", "croesus", "olympia", "victory ode"]},
    {"n": 5, "slug": "ode-5", "file": "tlg001",
     "title": "Bacchylides, Ode 5: For Hieron of Syracuse, Horse-Race Victory at Olympia (476 BCE)",
     "jebb": "V", "heading": "To Hieron, victor in the horse-race at Olympia. (476 B.C.)",
     "what": "a victory ode for Hieron of Syracuse, whose horse Pherenicus won at Olympia in 476 BCE. Its centre is "
             "the meeting of Heracles and the shade of Meleager in the house of Hades",
     "date": "476 BCE (composition); papyrus 2nd century CE", "themes": ["hieron", "heracles", "meleager", "olympia", "victory ode"]},
    {"n": 17, "slug": "ode-17", "file": "tlg002",
     "title": "Bacchylides, Ode 17: Theseus, or the Athenian Youths and Maidens",
     "jebb": "XVI (XVII in Kenyon's numbering, which is used here)", "heading": "Theseus, or the Athenian Youths and Maidens.",
     "what": "a song for a chorus of Ceans at Delos. On the ship that carries the Athenian youths and maidens to "
             "Crete, Theseus defies Minos and leaps into the sea to the house of his father Poseidon",
     "date": "5th century BCE (composition); papyrus 2nd century CE", "themes": ["theseus", "minos", "poseidon", "delos", "dithyramb"]},
]
NOT_BUILT = ("The papyrus holds fourteen victory odes and six dithyrambs in 39 columns. Three odes are given here "
             "(3, 5 and 17). The others are left for a later round: each needs Jebb's English read against the page "
             "images and cut by hand at every column break.")


def build():
    urls = make_images()
    PUB_DIR.mkdir(parents=True, exist_ok=True)
    for old in PUB_DIR.glob(f"verified-{KEY}-*.json"):
        old.unlink()
    source_line = ("British Library Papyrus 733 (the Library's photographs, IIIF) + Jebb's Greek (Cambridge 1905, Perseus) "
                   "+ Jebb's English (Cambridge 1905)")
    texts, report = [], []
    for order, od in enumerate(ODES, 1):
        n = od["n"]
        rows = [r for r in SECTIONS if r[0] == n]
        cols = [r[1] for r in rows]
        verses, marks = greek(n)
        assert rows[0][3] == 1 and rows[-1][4] == max(verses), (n, rows[0][3], rows[-1][4], max(verses))
        E = split_english(n, cols)
        sections = []
        for i, (ode, col, part, a, b, frame, box) in enumerate(rows):
            if i:
                assert a == rows[i - 1][4] + 1, (n, col)
                assert marks.get(col) == a, (n, col, marks.get(col), a)      # Jebb's column mark
            name = sid(ode, col)
            g = "<br>".join(f"<sup>{k}</sup>{verses[k]}" for k in range(a, b + 1))
            eng_plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", E[col])).strip()
            note = [f"British Library, Papyrus 733, column {col}{PART_WORDS[part]}, cut from the Library's photograph "
                    f"of frame {frame} ({FRAME_COLS[frame]})."]
            if i:
                note.append(f"Jebb's edition marks column {col} as beginning at verse {a} of the ode "
                            f"(‹{verses[a]}›); this section is verses {a} to {b}.")
            else:
                note.append(f"The ode begins in this column; this section is verses {a} to {b}, and Jebb marks the "
                            f"next column at verse {b + 1}.")
            note.append(f"Checked on the image: {READ[(ode, col)]}.")
            if i:
                note.append(f"The English is cut at the phrase nearest the column break and begins "
                            f"‹{' '.join(eng_plain.split()[:6])}›.")
            if (ode, col) in STRADDLE:
                note.append(STRADDLE[(ode, col)])
            sections.append({
                "section": f"Column {col}",
                "original_ref": f"Bacchylides {n}.{a}-{b}",
                "original_text": g,
                "text": E[col],
                "scan_pages": [f"{KEY}/{name}.jpg"],
                "scan_note": " ".join(note),
            })
            gw = re.sub(r"<[^>]+>", " ", g).split()
            report.append(f"  ode {n} col {col} v.{a}-{b}: grc {len(gw)} words [{' '.join(gw[1:4])} ... {' '.join(gw[-2:])}] "
                          f"eng {len(eng_plain.split())} words [{' '.join(eng_plain.split()[:4])} ... {' '.join(eng_plain.split()[-3:])}]")
            assert len(eng_plain) > 60, (n, col)
        eid = f"verified-{KEY}-{od['slug']}"
        intro = (
            "<p>Bacchylides of Iulis on the island of Ceos, nephew of the poet Simonides, wrote songs for choirs in "
            "the first half of the 5th century BCE, in the same years and for some of the same patrons as Pindar. "
            "For centuries his work was known only from short quotations. In 1896 a papyrus roll with twenty of his "
            "poems reached the British Museum from Egypt; Frederic Kenyon published it in 1897.</p>"
            "<p>The roll (now British Library, Papyrus 733) is written in a clear book hand, one verse to a line, "
            "with the titles of the poems in the left margin. The Library's record dates it to the 2nd century CE. "
            "It holds fourteen victory odes and six dithyrambs in 39 columns.</p>"
            f"<p><strong>This poem:</strong> {od['what']}. It stands in columns {cols[0]} to {cols[-1]}. Each section "
            "is one column, or the part of a column that holds the poem, shown with the Library's photograph, the "
            "Greek of those verses, and Jebb's English of the same verses.</p>"
        )
        entry = {
            "id": eid, "slug": eid, "title": od["title"],
            "language": "Ancient Greek / English",
            "source": source_line,
            "description": f"Bacchylides, Ode {n} ({len(verses)} verses), column by column on the papyrus roll that "
                           "preserves it (British Library Papyrus 733, 2nd century CE), with Greek and English.",
            "introduction": intro,
            "translator_notes": [
                "Greek: R. C. Jebb, Bacchylides: The Poems and Fragments (Cambridge, 1905), via the Perseus Digital "
                "Library. It is an edited text: accents and word division are the editor's, and the verses are divided "
                "as he divides them, which is not always where the scribe ends a line. Square brackets enclose letters "
                "the papyrus has not kept and Jebb restores; a closing bracket with no opening bracket means the verse "
                "is restored from its beginning up to that point. Where he offers no restoration he prints the metre "
                "of the missing syllables instead. Angle brackets ⟨ ⟩ enclose words he adds. Small numbers are verses.",
                f"English: Jebb's prose translation, printed facing his Greek in the same volume (his number "
                f"{od['jebb']}; his heading: ‘{od['heading']}’). It was transcribed for this page from the scanned "
                "volume and every line read against the page images. Square brackets in the English are Jebb's own: "
                "they mark sentences that translate a restoration. His notes are omitted.",
                "The English is cut at the phrase nearest each column break; where Jebb's word order differs from the "
                "Greek, a few words at a break belong to the neighbouring column, and the note under the picture says so.",
                NOT_BUILT,
            ],
            "translation": sections,
            "verification": {
                "scan_source": f"British Library, digitised manuscripts (IIIF): manifest {MANIFEST} ; catalogue record {RECORD}",
                "scan_license": "Public Domain, as stated in the British Library's IIIF manifest (\"Usage terms: Public Domain\"); "
                                "photographs by the British Library",
                "scan_manuscript": "London, British Library, Papyrus 733 (P.Lond.Lit. 46; a papyrus roll of 39 columns in "
                                   "four frames, 2nd century CE; from Egypt, acquired by the British Museum in 1896 and "
                                   "first published by F. G. Kenyon in 1897)",
                "scan_mapping": "One section is one column of the papyrus, or the part of a column that holds the ode. The "
                                "verse at which each column begins is taken from the column numbers that Jebb's edition "
                                "of 1905 prints beside the Greek (carried in the Perseus file as notes); the same numbers "
                                "stand on the discs the Library has set above the columns. The first and last lines of "
                                "each column or part of a column were then read on the photograph and matched to the "
                                "Greek; what was read is recorded under each picture.",
                "scan_mapping_urls": [MANIFEST, RECORD, JEBB] + [urls[sid(n, c)] for c in cols],
                "scan_local_paths": [f"{KEY}/{sid(n, c)}.jpg" for c in cols],
                "original_text_source": "R. C. Jebb, Bacchylides: The Poems and Fragments (Cambridge University Press, 1905), "
                                        f"Perseus Digital Library tlg0199.{od['file']}.perseus-grc2 ({PERSEUS[od['file']]})",
                "original_text_license": "edition public domain; Perseus digital text CC BY-SA 4.0",
                "translation_source": "R. C. Jebb, Bacchylides: The Poems and Fragments (Cambridge University Press, 1905), "
                                      f"the prose translation facing the text; transcribed from the scanned volume ({JEBB})",
                "translation_license": "public domain (published 1905)",
                "translator": "Sir Richard C. Jebb (1905)",
                "verified_date": VERIFIED,
            },
        }
        (PUB_DIR / f"{eid}.json").write_text(json.dumps(entry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        texts.append({
            "id": eid, "slug": eid, "order": order, "title": od["title"], "author_id": "bacchylides",
            "language": "Ancient Greek", "era": "Classical", "tradition": "greek", "category": "literature",
            "date_approx": od["date"], "century": -5,
            "source": source_line, "description": entry["description"],
            "themes": ["bacchylides", "lyric poetry"] + od["themes"] + ["papyrus", "greek", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": f"{KEY}/{sid(n, c)}.jpg",
                                 "caption": f"British Library, Papyrus 733, column {c}{PART_WORDS[p]}"}
                                for (_, c, p, *_rest) in rows]},
        })
        # a clean copy of the transcription, for the record
        (SRC / f"jebb-1905-translation-ode-{n}.txt").write_text(english(n) + "\n", encoding="utf-8")
    coll = {
        "collection": {
            "key": KEY, "prefix": f"verified-{KEY}-", "label": "Bacchylides: Odes on the London Papyrus",
            "group": "Greece", "date_sort": -470,
            "author_name": "Bacchylides of Ceos (5th century BCE; London papyrus, 2nd century CE)",
            "source_url": RECORD,
            "critical_edition": "Jebb, Cambridge 1905, via Perseus",
            "translator_name": "Sir Richard C. Jebb (1905)",
            "original_lang_label": "Ancient Greek · Jebb", "original_lang_code": "grc", "edition_label": "",
            "search_terms": "bacchylides ode odes epinician victory ode dithyramb hieron syracuse croesus heracles "
                            "meleager theseus minos ceos keos lyric papyrus jebb kenyon pindar simonides",
            "description": "Three poems of Bacchylides read column by column on the papyrus roll that gave him back "
                           "to the world in 1897 (British Library Papyrus 733, 2nd century CE): Ode 3 and Ode 5 for "
                           "Hieron of Syracuse, and Ode 17, Theseus and the Athenian youths and maidens.",
        },
        "texts": texts,
        "authors": [{
            "id": "bacchylides", "name": "Bacchylides", "dates": "5th century BCE", "century": -5,
            "era": "Classical", "tradition": "greek", "language": "Greek", "name_latin": "",
            "bio": "Lyric poet of Iulis on Ceos, nephew of Simonides and contemporary of Pindar. His victory odes and "
                   "dithyrambs were known only from quotations until a papyrus roll of his poems was published in 1897.",
        }],
    }
    COLL.write_text(json.dumps(coll, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{KEY}: {len(ODES)} entries, {len(SECTIONS)} sections, {len(list(SCAN_DIR.glob('*.jpg')))} images")
    for line in report:
        print(line)


if __name__ == "__main__":
    build()
