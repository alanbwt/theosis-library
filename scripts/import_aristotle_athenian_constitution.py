#!/usr/bin/env python3
"""Aristotle, Constitution of the Athenians, on the papyrus that carries it (British Library Papyrus 131).

Chain of evidence
-----------------
PHOTOGRAPH  British Library, Papyrus 131 verso (the Athenaion Politeia; the recto holds farm accounts).
            The Library's own colour photographs, served by its IIIF image service; the manifest
            (data/sources/aristotle-athenian-constitution/bl-papyrus-131-manifest.json) states
            "Usage terms: Public Domain". One JPEG per papyrus column, cut from the frame that holds it.
            The Library has set a small numbered disc above each column; the numbers are the column
            numbers of Kenyon's Berlin edition of 1903 (36 columns).
ORIGINAL    F. G. Kenyon, Aristotelis Atheniensium Respublica (Oxford Classical Texts, 1920), digital text
            of the Perseus Digital Library (canonical-greekLit tlg0086.tlg003.perseus-grc2, CC BY-SA).
ENGLISH     Sir Frederic G. Kenyon's translation as revised for The Works of Aristotle translated into
            English, vol. X (Oxford: Clarendon Press, 1920): the Project Gutenberg transcription (ebook
            26095), compared word by word with the scanned Oxford volume
            (archive.org worksofaristotle0000wdro_f0a6); the slips found are corrected below (PG_FIXES).
MAPPING     A section is one papyrus column. The words at which each column begins are the column marks
            ("|" with "p. N" in the margin) of F. G. Kenyon, Aristotelis Res Publica Atheniensium
            (Supplementum Aristotelicum III.2, Berlin 1903), read on the page images of
            archive.org p2respublicaathe03aris, and then read on the photograph itself (READ below).

Built: columns 1 to 31, 35 and 36 (chapters 1 to 64 and 68.2 to 69). Columns 32 to 34 are left out; see
docs/collections/aristotle-athenian-constitution.md.

Re-runnable: python3 scripts/import_aristotle_athenian_constitution.py
(downloads are cached under data/sources/aristotle-athenian-constitution/iiif/)
"""
import io, json, re, sys, time, unicodedata, urllib.request
from pathlib import Path
from PIL import Image

KEY = "aristotle-athenian-constitution"
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
UA = "TheosisLibrary/1.0 (non-commercial research; +https://theosislibrary.com)"
VERIFIED = "2026-12-24"

MANIFEST = "https://bl.digirati.io/iiif/ark:/81055/vdc_100058765650.0x000001"
RECORD = "https://searcharchives.bl.uk/catalog/040-002104511"
SVC = "https://bl.digirati.io/images/ark:/81055/vdc_100058765652.0x00000"
PERSEUS = "https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0086/tlg003/tlg0086.tlg003.perseus-grc2.xml"
GUTENBERG = "https://www.gutenberg.org/ebooks/26095"
OXFORD = "https://archive.org/details/worksofaristotle0000wdro_f0a6"
BERLIN = "https://archive.org/details/p2respublicaathe03aris"

# ---------------------------------------------------------------------------------------------------------
# 1. Photographs: one box per column. Frames 6, 7, 8 and a are given on a 4000-pixel-wide overview of the
#    frame and scaled to the full image; frame 9 is given in full-image pixels.
# ---------------------------------------------------------------------------------------------------------
FRAME_W = {"6": 15909, "7": 14889, "8": 15988, "9": 4000, "a": 14282}
FRAME_LABEL = {"6": "frame 1 (columns 1 to 7)", "7": "frame 2 (columns 8 to 11)", "8": "frame 3 (columns 12 to 24)",
               "9": "frame 4 (columns 25 to 30)", "a": "frame 5 (the pieces of the fourth roll)"}
BOX = {
    1: ("6", 690, 345, 1112, 1125), 2: ("6", 1108, 345, 1558, 1125), 3: ("6", 1554, 345, 1998, 1125),
    4: ("6", 1994, 345, 2392, 1125), 5: ("6", 2386, 345, 2872, 1125), 6: ("6", 2866, 345, 3304, 1125),
    7: ("6", 3298, 345, 3765, 1125),
    8: ("7", 190, 285, 852, 1390), 9: ("7", 846, 285, 1714, 1345), 10: ("7", 1710, 285, 2216, 875),
    11: ("7", 2570, 285, 3770, 1330),
    12: ("8", 255, 320, 628, 935), 13: ("8", 622, 320, 836, 935), 14: ("8", 830, 320, 1076, 935),
    15: ("8", 1070, 320, 1338, 935), 16: ("8", 1332, 320, 1610, 935), 17: ("8", 1604, 320, 1864, 935),
    18: ("8", 1858, 320, 2102, 935), 19: ("8", 2096, 320, 2380, 935), 20: ("8", 2372, 320, 2646, 935),
    21: ("8", 2638, 320, 2924, 935), 22: ("8", 2918, 320, 3188, 935), 23: ("8", 3182, 320, 3462, 935),
    24: ("8", 3456, 320, 3770, 935),
    25: ("9", 1560, 2100, 3360, 6230), 26: ("9", 3360, 2100, 5510, 6230), 27: ("9", 5500, 2100, 7830, 6230),
    28: ("9", 7830, 2100, 9950, 6230), 29: ("9", 9950, 2100, 12064, 6230), 30: ("9", 12064, 2100, 14300, 6230),
    31: ("a", 315, 540, 850, 1580), 35: ("a", 2490, 540, 2945, 1580), 36: ("a", 2930, 540, 3585, 1130),
}
COLUMNS = sorted(BOX)


def full_box(n):
    f, x0, y0, x1, y1 = BOX[n]
    s = FRAME_W[f] / 4000.0
    return f, int(x0 * s), int(y0 * s), int((x1 - x0) * s), int((y1 - y0) * s)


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
    for n in COLUMNS:
        f, x, y, w, h = full_box(n)
        url = f"{SVC}{f}/{x},{y},{w},{h}/!2000,2000/0/default.jpg"
        urls[n] = url
        raw = cache / f"col-{n:02d}_{x}_{y}_{w}_{h}.jpg"
        if not raw.exists():
            raw.write_bytes(fetch_jpeg(url))
            time.sleep(0.4)
        im = Image.open(raw).convert("RGB")
        if max(im.size) > 2000:
            im.thumbnail((2000, 2000), Image.LANCZOS)
        im.save(SCAN_DIR / f"col-{n:02d}.jpg", "JPEG", quality=82, optimize=True)
    for old in SCAN_DIR.glob("*.jpg"):
        if old.name not in {f"col-{n:02d}.jpg" for n in COLUMNS}:
            old.unlink()
    return urls


# ---------------------------------------------------------------------------------------------------------
# 2. Greek (Perseus TEI of Kenyon's Oxford text)
# ---------------------------------------------------------------------------------------------------------
def greek_units():
    x = (SRC / "tlg0086.tlg003.perseus-grc2.xml").read_text(encoding="utf-8")
    body = x[x.index('<div n="urn:cts'):]
    chs = list(re.finditer(r'<div type="textpart" subtype="section"[^>]*n="([^"]+)">', body))
    out = []
    for i, m in enumerate(chs):
        if not m.group(1).isdigit():
            break  # the fragments printed after chapter 69 are not on the papyrus
        seg = body[m.end(): chs[i + 1].start() if i + 1 < len(chs) else len(body)]
        subs = list(re.finditer(r'<div type="textpart" subtype="subsection"[^>]*n="([^"]+)">', seg))
        for j, s in enumerate(subs):
            out.append((int(m.group(1)), s.group(1), seg[s.end(): subs[j + 1].start() if j + 1 < len(subs) else len(seg)]))
    assert out[0][:2] == (1, "1") and out[-1][:2] == (69, "2") and len(out) == 299, (out[0][:2], out[-1][:2], len(out))
    return out


def clean_greek(t):
    t = re.sub(r"<note.*?</note>", " ", t, flags=re.S)                 # Perseus's own source notes
    t = re.sub(r'<gap[^>]*rend="([^"]*)"[^>]*/>', lambda m: " " + m.group(1).strip() + " ", t)
    t = re.sub(r"<add>(.*?)</add>", r"⟨\1⟩", t, flags=re.S)             # words the editor adds
    t = re.sub(r"<num[^>]*>(.*?)</num>", "\ue000\\1\ue001", t, flags=re.S)   # numerals, protected for now
    t = re.sub(r"<lg[^>]*>", "<br>", t)
    t = re.sub(r"</l>", "<br>", t)
    t = re.sub(r"<(?!br>)[^>]+>", " ", t)
    t = unicodedata.normalize("NFC", t)
    # quotation marks, written in the file as "3 ... "3
    parts = re.split(r'"\s?3?', t)
    if len(parts) > 1:
        assert len(parts) % 2 == 1, "unbalanced quotation marks"
        t = "".join(p + ("“" if i % 2 == 0 else "”") if i < len(parts) - 1 else p for i, p in enumerate(parts))
    t = t.replace("σ”", "ς”")
    # parentheses, written in the file as a rough-breathing sign and a smooth-breathing sign
    t = t.replace("\u02bd", "(")
    t = t.replace("\u0313", ")")

    def end_paren(m):
        w = m.group(0)
        d = unicodedata.normalize("NFD", w[-1])
        if len([c for c in w if c.isalpha()]) >= 3 and "\u0313" in d:
            return w[:-1] + unicodedata.normalize("NFC", d.replace("\u0313", "")) + ")"
        return w
    t = re.sub(r"[^\s.,·;()\[\]“”⟨⟩<>]+", end_paren, t)
    t = re.sub(r"(?<=\w)\?", "\u0323", t)                             # a doubtful letter: dot below
    # Kenyon's column marks ("|") came into the digital file as a stray iota between words, or as an iota
    # subscript inside a word. They are turned into the sign ‖ here, used below to check the column breaks,
    # and then removed. Numerals (inside <num>) are not touched.
    t = re.sub(r"(?<=[β-ω])\u0345(?=[α-ω])", "‖", t)
    t = re.sub(r"(?<![\w\ue000⟨\u0300-\u036f])ι(?![\w\u0300-\u036f\ue001⟩])", "‖", t)
    t = t.replace("\ue000", "").replace("\ue001", "")
    t = t.replace("..‖", ".‖")
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s+([,.·;)”⟩])", r"\1", t)
    t = re.sub(r"([(“⟨])\s+", r"\1", t)
    t = re.sub(r"\s*<br>\s*", "<br>", t)
    return unicodedata.normalize("NFC", t.strip())


def greek_stream():
    S = ""
    prev = None
    for ch, sec, t in greek_units():
        if ch != prev:
            S += "¶"
            prev = ch
        S += f"<sup>{ch}.{sec}</sup>{clean_greek(t)} "
    assert S.count("(") == S.count(")"), (S.count("("), S.count(")"))
    for a, b in (("‖ ινικήσας δὲ", "‖νικήσας δὲ"), ("‖ ιἦν δὲ τὸ ψήφισμα", "‖ἦν δὲ τὸ ψήφισμα"),
                 ("δοκῷσιν ἐπιτήδειοι", "δοκῶ‖σιν ἐπιτήδειοι")):
        assert S.count(a) == 1, (a, S.count(a))
        S = S.replace(a, b)
    assert not re.search(r"[0-9?\"]", re.sub(r"<sup>[^<]*</sup>|<[^>]+>", "", S)), "stray digits or marks left in the Greek"
    return S


def letters_index(S):
    """Greek letters of S outside tags, without accents, with their positions."""
    out, pos, intag = [], [], False
    for i, c in enumerate(S):
        if c == "<":
            intag = True
        elif c == ">":
            intag = False
        elif not intag and c.isalpha():
            b = unicodedata.normalize("NFD", c)[0].lower().replace("ς", "σ")
            out.append(b)
            pos.append(i)
    return "".join(out), pos


def nrm(s):
    return "".join(unicodedata.normalize("NFD", c)[0].lower().replace("ς", "σ") for c in s if c.isalpha())


# The words with which each column begins (Kenyon, Berlin 1903, column marks). "mid" = the column begins
# inside a word.
G_START = {
    2: "τὰς ἐλάττους ἐκ τῶν ὅπλα παρεχομένων", 3: "ἄρχειν ἐκ πεντακοσιομεδίμνων",
    4: "ἦν δʼ ὁ ἀρχαῖος χαρακτὴρ δίδραχμον", 5: "ἐγὼ δὲ τούτων ὥσπερ ἐν μεταιχμίῳ",
    6: "νικήσας δὲ τὴν ἐπὶ Παλληνίδι μάχην", 7: "ἐρώμενον εἶναι Πεισίστρατον Σόλωνος",
    8: "ἔν τε γὰρ τοῖς ἄλλοις οἷς ἔπραττον", 9: "πρὸς τοὺς ἐξετάζειν τὰ γένη",
    10: "ὥστε τὸν αὐτὸν ἐχθρὸν εἶναι καὶ φίλον", 11: "δοκῶν καὶ ἀδωροδόκητος",
    12: "ἦν δὲ τὸ ψήφισμα τὸ Πυθοδώρου", 13: "ταύτην μὲν οὖν εἰς τὸν μέλλοντα χρόνον",
    14: "δὲ ταύτης τῆς πολιτείας οἱ μὲν πεντακισχίλιοι", 15: "οὐχ ὑπήκουσεν ἐξαπατηθέντες",
    16: "τὸν περὶ τοῦ δοῦναι τὰ ἑαυτοῦ", 17: "ἐπιχειροτονεῖν ὧν ὁ μὲν", 18: "γενέσθαι καὶ κατελθεῖν τὸν δῆμον",
    19: "δίκας τοῦ φόνου εἶναι", 20: "χώραν ἀνάδαστον", 21: "κύρωσιν τῆς χειροτονίας",
    22: "τὰ περὶ τὰς τάξεις καὶ λαβόντες", 23: "καὶ ἰδίων καὶ δημοσίων διαλέξεται",
    24: "τὰς ἀρχὰς ἡ βουλὴ τὰς πλείστας", 25: "ποιεῖται δὲ τὰς τριήρεις",
    26: "σιν ἐπιτήδειοι προδρομεύειν", 27: "μέχρι δέκα δραχμῶν αὐτοτελεῖς",
    28: "σοι πατὴρ καὶ πόθεν τῶν δήμων", 29: "πουσιν ὅ τε βασιλεὺς καὶ οἱ ἐπιμεληταί",
    30: "κτημένος ἀποτίνει", 31: "τὰ δὲ κιβώτια τὰ δέκα κεῖται",
    32: "του εἰληχός αὐτὸς δὲ δείξας",          # not built: only marks where column 31 stops
    35: "μετὰ τὸν γ ἀποδιδοὺς γὰρ γ λαμβάνει", 36: "λιν τιμῶσι ἂν δέῃ τιμῆσαι",
}


def split_greek():
    S = greek_stream()
    # letters standing before each of Kenyon's own column marks in the Oxford text
    oct_marks, k = set(), 0
    intag = False
    for c in S:
        if c == "<":
            intag = True
        elif c == ">":
            intag = False
        elif c == "‖":
            oct_marks.add(k)
        elif not intag and c.isalpha():
            k += 1
    S = re.sub(r" {2,}", " ", S.replace("‖", ""))
    S = re.sub(r"\s+([,.·;)”⟩])", r"\1", S)
    L, P = letters_index(S)
    marked = {}
    cuts = {1: 0}
    for n, a in G_START.items():
        k = nrm(a)
        assert L.count(k) == 1, f"column {n}: anchor found {L.count(k)} times"
        p = P[L.index(k)]
        marked[n] = L.index(k) in oct_marks
        # step back over an opening bracket, a section number or a chapter break that belongs with the word
        while True:
            left = S[:p]
            m = re.search(r"(<sup>[^<]+</sup>|[⟨(“¶]|\s)$", left)
            if not m:
                break
            p -= len(m.group(0))
        cuts[n] = p
    marks = [(m.start(), m.group(1)) for m in re.finditer(r"<sup>([^<]+)</sup>", S)]

    def ref_at(p):
        r = marks[0][1]
        for q, lab in marks:
            if q <= p:
                r = lab
            else:
                break
        return r
    order = sorted(cuts)
    out = {}
    for i, n in enumerate(order):
        a = cuts[n]
        b = cuts[order[i + 1]] if i + 1 < len(order) else len(S)
        piece = S[a:b]
        nxt_mid = b < len(S) and S[b - 1].isalpha() and S[b].isalpha()
        this_mid = a > 0 and S[a - 1].isalpha() and S[a].isalpha()
        first = ref_at(a + (len(re.match(r"[¶\s]*(<sup>[^<]+</sup>)?", piece).group(0))))
        last = ref_at(b - 1)
        piece = piece.strip().strip("¶").strip()
        piece = re.sub(r"^(<br>)+|(<br>)+$", "", piece)
        piece = piece.replace("¶", "<br><br>")
        piece = re.sub(r"\s*(<br>){3,}", "<br><br>", piece)
        piece = re.sub(r"\s+<br>", "<br>", piece)
        if nxt_mid:
            piece += "-"
        out[n] = {"greek": piece, "first": first, "last": last, "mid_start": this_mid, "mid_end": nxt_mid,
                  "oct_mark": marked.get(n, False)}
    return out


# ---------------------------------------------------------------------------------------------------------
# 3. English (Kenyon, Oxford 1920; Project Gutenberg transcription corrected against the print)
# ---------------------------------------------------------------------------------------------------------
# (chapter, text in the Gutenberg file, reading of the Oxford print)
PG_FIXES = [
    (2, "All loans secured", "All loans were secured"),
    (3, "Whichever way it may be", "Whichever way it be"),
    (3, "The Thesmothetae were many years", "The Thesmothetae were appointed many years"),
    (3, "Boculium", "Bucolium"),
    (6, "desperate condition the country", "desperate condition of the country"),
    (7, "the Eleven, and Clerks (Colacretae)", "the Eleven, and the Exchequer Clerks (Colacretae)"),
    (7, "To who ranked", "To those who ranked"),
    (7, "Athenion hight", "Anthemion hight"),
    (8, "in a time [Transcriber's note: of?] civil", "in a time of civil"),
    (12, "had sold<br>For from his god-built", "had sold<br>Far from his god-built"),
    (12, "Til he had", "Till he had"),
    (14, "rumour that Athens was", "rumour that Athena was"),
    (20, "suppposed", "supposed"),
    (20, "tyrants; when there came", "tyrants; whence there came"),
    (23, "Aristides, of Lysimachus", "Aristides, son of Lysimachus"),
    (26, "thirty 'local justices', as they as they were called", "the thirty 'local justices', as they were called"),
    (26, "Antidotus, consequence", "Antidotus, in consequence"),
    (28, "did not transgress laws", "did not transgress the laws"),
    (29, "pubic prosecutions", "public prosecutions"),
    (30, "the Phylarch,", "the Phylarchs,"),
    (37, "ambassadors to Lacedaemonian", "ambassadors to Lacedaemon"),
    (38, "envoys to Lacedaemonian", "envoys to Lacedaemon"),
    (38, "later from Lacedaemonian", "later from Lacedaemon"),
    (47, "co-operates with other magistrates", "co-operates with the other magistrates"),
    (47, "special agreements years", "special agreements for [ten?] years"),
    (47, "paid in the prytany", "paid in the [ninth] prytany"),
    (50, "stradia", "stadia"),
    (57, "willful", "wilful"),
    (63, "court as imposed", "court has imposed"),
    # in the Oxford print this sentence is a footnote to chapter 68, not part of chapter 69
    (69, " Each juror receives two ballots, and uses one to record his vote, and throws the other away.", ""),
]
PG_FIXES_ALL = [(42, "enrollment", "enrolment")]  # every occurrence in the chapter


def english_chapters():
    t = (SRC / "pg26095.txt").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    t = t[:t.index("THE END")]
    hs = list(re.finditer(r"^Part (\d+)\s*$", t, re.M))
    assert len(hs) == 69
    out = {}
    for i, m in enumerate(hs):
        seg = t[m.end(): hs[i + 1].start() if i + 1 < len(hs) else len(t)]
        paras = []
        for para in re.split(r"\n\s*\n", seg.strip("\n")):
            lines = [l for l in para.split("\n") if l.strip()]
            if not lines:
                continue
            if all(l.startswith("  ") for l in lines):
                paras.append("<br>".join(l.strip() for l in lines))      # verse
            else:
                paras.append(" ".join(l.strip() for l in lines))
        out[int(m.group(1))] = "¦".join(paras)
    for ch, a, b in PG_FIXES:
        assert out[ch].count(a) == 1, f"English fix not found once: ch {ch} {a!r} ({out[ch].count(a)})"
        out[ch] = out[ch].replace(a, b)
    for ch, a, b in PG_FIXES_ALL:
        assert a in out[ch]
        out[ch] = out[ch].replace(a, b)
    return out


# The English phrase at which each column's translation begins (None = at the start of the chapter).
E_START = {
    2: (4, "from those who could furnish themselves"), 3: (7, "The various magistracies"),
    4: (10, "The standard coin in earlier times"), 5: (12, "But I stood forth a landmark"),
    6: (15, "After his victory in the battle at Pallene"), 7: (17, "that Pisistratus was the youthful favourite"),
    8: (19, "Among their other failures"), 9: (21, "addressed to those who wished"),
    10: (23, "on which occasion they cast"), 11: (25, "a man with a reputation for incorruptibility"),
    12: (29, "The motion of Pythodorus was to the following effect"), 13: (31, None),
    14: (32, "When, however, this constitution had been established"), 15: (34, "refused to listen to them"),
    16: (35, "by making the testator free"), 17: (37, "the first of them gave the Thirty"),
    18: (38, "and the populace returned"), 19: (39, "Trials for homicide"),
    20: (40, "redistribution of the land"), 21: (41, "ratify the votes"),
    22: (42, "they receive a shield and spear"), 23: (43, "public or private"),
    24: (45, "The Council passes judgement on nearly all magistrates"), 25: (46, "For the building of the triremes"),
    26: (49, "and any one whom it rejects is deprived"), 27: (53, "They have full powers to decide"),
    28: (55, "Who is your father"), 29: (57, "by the King and the Superintendents"),
    30: (60, "the procedure has lapsed"), 31: (64, None),
    32: (65, None),                                # not built: only marks where column 31 stops
    35: (68, "marked with the numeral 3"), 36: (69, "Then, if damages"),
}


def split_english():
    chs = english_chapters()
    E = ""
    start = {}
    for ch in sorted(chs):
        start[ch] = len(E)
        E += f"¶<sup>{ch}</sup>{chs[ch]}"
    cuts = {1: 0}
    for n, (ch, a) in E_START.items():
        if a is None:
            cuts[n] = start[ch]
            continue
        lo, hi = start[ch], start.get(ch + 1, len(E))
        assert E[lo:hi].count(a) == 1, f"column {n}: English anchor found {E[lo:hi].count(a)} times"
        p = lo + E[lo:hi].index(a)
        if E[p - 1] in "'‘“(" and E[p - 2] == " ":
            p -= 1
        cuts[n] = p
    order = sorted(cuts)
    out = {}
    for i, n in enumerate(order):
        a = cuts[n]
        b = cuts[order[i + 1]] if i + 1 < len(order) else len(E)
        piece = E[a:b].strip()
        paras = []
        for chunk in piece.split("¶"):
            for para in chunk.split("¦"):
                para = re.sub(r"^(<br>)+|(<br>)+$", "", para.strip())
                if re.sub(r"<[^>]+>", "", para).strip():
                    paras.append(f"<p>{para}</p>")
        out[n] = "".join(paras)
    return out


# ---------------------------------------------------------------------------------------------------------
# 4. What was read on the photographs (2026-12-24), column by column. Unaccented, as the letters stand.
# ---------------------------------------------------------------------------------------------------------
DISC_READ = {3, 4, 5, 6, 7, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 25, 26, 27, 28, 29, 35, 36}
READ = {
    1: "line 1 reads ‹...ρωνος καθ ιερων ομοσαντες αριστινδην καταγνωσθεντος›; the last line, which is faint, was read as ending ‹τας δ αλλας αρχας›",
    2: "line 1, in a small quick hand, begins ‹ελαττους εκ τ...›; the column is followed without a break by column 3, whose first words continue the sentence",
    3: "line 1 reads ‹αρχειν εκ πεντακοσιομεδιμνων›; the last line ends ‹ανεπληρωθη ταις εκατον›",
    4: "line 1 reads ‹ην δ ο αρχαιος χαρακτηρ διδραχμον›; the last line begins ‹ουκ αν κατεσχε›",
    5: "line 1 holds ‹ορος κατεστην›; the last line ends ‹εν ερετρια την πολιτειαν›",
    6: "line 1 begins ‹νικησας δε την› and goes on to ‹παρελομενος του δημου›; the last line ends ‹φανερως ληρουσι φασκοντες›",
    7: "line 1 reads ‹... ειναι πισιστρατον σολωνος και στρατηγειν εν τω προς μεγαρεας πολεμω›; the last line ends ‹καθοδον αλλ αιει προσεπταιον›",
    8: "line 1 reads ‹εν τε γαρ τοις αλλοις οις επραττον διεσφαλλοντο›; the last line ends ‹οθεν ελεχθη και το μη φυλοκρινειν›",
    9: "line 1 reads ‹προς τους εξεταζειν τα γενη βουλομενους›; the last line ends ‹ορκους ωμοσεν τοις ιωσιν›",
    10: "line 1 reads ‹ωστε τον αυτον εχθρον ειναι και φιλον εφ οις και τους μυδρους›; the last line of the column (the 25th) ends ‹εφιαλτης ο σοφωνιδου›. Below it on the papyrus, upside down to this text, stands part of a commentary on Demosthenes; that part is outside this picture",
    11: "line 1 reads ‹... και αδωροδοκητος ειναι και δικαιος προς την πολιτειαν επεθετο τη βουλη›; the first words of column 12 continue the text",
    12: "line 1 has ‹ην δε› written above a cancelled word, then ‹ψηφισμα› and ‹τον δημον ελεσθαι μετα των προυπαρχοντων›; the column ends with a short line",
    13: "line 1 reads ‹ταυτην μεν ουν εις τον μελλοντα χρονον ανεγραψαν την πολιτειαν›",
    14: "line 1 reads ‹δε ταυτης της πολιτειας οι μεν πεντακι›, line 2 ‹σχιλιοι λογω μονον ηρεθησαν›; the last two lines read ‹εφ οις εχουσιν ειρηνην εκατεροι αγειν› and ‹ενιοι μεν εσπουδαζον το δε πληθος›",
    15: "line 1 reads ‹ουχ υπηκουσεν εξαπατηθεντες›; the last line ends ‹την πατριον πολιτειαν οιον›",
    16: "line 1 reads ‹περι του δουναι τα εαυτου ω αν εθελη›; the last line ends ‹δυο κελευοντες›",
    17: "line 1 reads ‹...τονειν ων ο μεν εις αυτοκρατορας›; the last line ends ‹και τας διαλυσεις›",
    18: "line 1 holds ‹και κατελθειν τον δημον›; the last two lines read ‹λευσινι κατοικουντα πριν αν απογραψη› and ‹... παλιν εν ... κατοικειν τας δε›",
    19: "line 1 begins ‹δικας του› and holds ‹κατα τα πατρια›; the last line ends ‹αλλα και την›",
    20: "line 1 reads ‹χωραν αναδαστον ποιουσιν διελυθησαν δε και προς›; the last line ends ‹το πληθος προς την επι›",
    21: "line 1 reads ‹κυρωσιν της χειροτονιας πρωτον μεν αγυρριος›, line 2 ‹οβολον επορισεν›; the lower lines are in a quick sloping hand and the column ends with a short line",
    22: "the column is in a quick sloping hand; line 1 holds ‹και λαβοντες ασπιδα και δορυ›",
    23: "line 1 ends ‹προς τον δημον›",
    24: "line 1 reads ‹τας αρχας η βουλη τας πλειστας›, line 3 ‹δικαστηριον εξεστι δε και τοις ιδιωταις›; the writing stops after a few lines and the rest of the column is blank",
    25: "line 1 reads ‹ποιειται δε τας τριηρεις δεκα ανδ...›; the last line begins ‹αδοκιμος δοκιμαζει δε και του...› and ends ‹δοκω›",
    26: "line 1 reads ‹σιν επιτηδειοι προδρομευειν ειναι καν τιν αποχειροτονηση καταβεβηκεν ου›; the last line holds ‹περιιοντες εδικαζον› and ends ‹και τα μεν›",
    27: "line 1 reads ‹μεχρι δεκα δραχμων αυτοτελεις›; the last line ends ‹πρωτον μεν τις›",
    28: "line 1 reads ‹σοι πατηρ και ποθεν των δημων και τις πατρος πατηρ›; the last line ends ‹κοινη πεμ›",
    29: "line 1 reads ‹πουσιν ο τε βασιλευς και οι επιμεληται τον δε αγωνα διατιθησιν›; the last line ends ‹ο το χωριον κε›",
    30: "line 1 holds ‹αποτινει ο μεν νομος› and ‹η δε κρισις καταλελυται›; the column ends with a short line, ‹το λαχον›",
    31: "the top line is broken; lines 2 to 5 read ‹της εισοδου καθ εκαστην την›, ‹...πται δε επ αυτων τα στοι›, ‹χεια μεχρι ...› and ‹... εις το κιβωτι...›; the last three lines hold ‹βωτια οσαπερ ... δικαστηρια›, ‹πληρωθησεσθαι› and ‹...τηριου›",
    35: "line 1 begins ‹μετα›, a short word and the numeral ‹γ›; the last four lines hold ‹των ψηφων›, ‹τας τετρυπημενας›, ‹πληρεις οποτερω› and ‹νικα›",
    36: "line 1 reads ‹λιν τιμωσι αν δεη τιμησαι τον αυτον›, line 2 ‹τροπον ψηφιζομενοι›, line 4 ‹η δε τιμησις εστιν προς ημιχουν›, line 5 ‹υδατος εκατερω επειδαν δε αυτοις η δε›; the column has eight lines, the last of them ‹ελαχον εκαστοι›, and the work ends here. The line ends at the left edge of the picture belong to column 35",
}
# Where Kenyon's English word order puts a few words on the other side of a column break.
STRADDLE = {
    2: "Kenyon's ‘the less important officials’, at the end of the English of column 1, renders words on both sides of the break (τὰς δʼ ἄλλας ἀρχὰς at the foot of column 1, τὰς ἐλάττους at the head of this one).",
    3: "The sentence ‘The various magistracies ... he assigned’ is given whole here; its first Greek words (τὰς μὲν ἄλλας ἀρχὰς ἀπένειμεν) stand at the foot of column 2.",
    10: "‘of offensive and defensive alliance’, at the end of the English of column 9, renders this column's first clause.",
    11: "‘who had become the leader of the people’ renders words at the foot of column 10.",
    14: "The first word of the sentence (γενομένης) stands at the foot of column 13.",
    17: "‘which they commanded it to pass’, at the end of the English of column 16, renders κελεύοντες at the foot of that column and ἐπιχειροτονεῖν, this column's first word.",
    21: "The column begins inside the word ἐπικύρωσιν (‘ratify’).",
    22: "‘after giving a public display of their military evolutions’, in the English of column 21, renders words on both sides of the break (τὰ περὶ τὰς τάξεις is this column's first phrase).",
    23: "‘to speak to the people’, at the end of the English of column 22, renders διαλέξεται πρὸς τὸν δῆμον in this column's first line.",
    24: "The verb of the sentence (κρίνει δὲ) stands at the foot of column 23.",
    26: "The column begins inside the word δοκῶσιν; ‘fit for service as scouts’, at the end of the English of column 25, renders this column's first words.",
    28: "The first word of the question (τίς) stands at the foot of column 27.",
    29: "The column begins inside the word πέμπουσιν; ‘The procession is ordered’ stands with column 28.",
    30: "The column begins inside the word κεκτημένος; ‘has been paid’, at the end of the English of column 29, renders ἀποτίνει in this column's first line.",
    31: "The last word and a half of chapter 64 (-του εἰληχός) stand at the head of column 32, which is not shown; the English gives the closing sentence of the chapter whole.",
    36: "The column begins inside the word πάλιν; ἔπειτα πά- stands at the foot of column 35.",
}
ROLL4_NOTE = ("This column is on the damaged fourth roll: the papyrus is in pieces with small breaks between them. "
              "Kenyon's Oxford text, shown here, prints the letters he supplies in those breaks without brackets "
              "(his Berlin edition of 1903 marks each one); a dot under a letter marks a doubtful reading.")

ROLLS = [
    {"slug": "roll-1", "n": 1, "cols": list(range(1, 12)), "chapters": "1-29",
     "title": "Aristotle, Constitution of the Athenians: Roll 1 (Columns 1-11, Chapters 1-29)",
     "what": "from the trial of the Alcmeonidae, Draco and Solon, through Peisistratus and his sons, Cleisthenes, "
             "the Persian Wars and Pericles, to the eve of the revolution of the Four Hundred"},
    {"slug": "roll-2", "n": 2, "cols": list(range(12, 25)), "chapters": "29-46",
     "title": "Aristotle, Constitution of the Athenians: Roll 2 (Columns 12-24, Chapters 29-46)",
     "what": "the Four Hundred, the Five Thousand, the Thirty, the restoration of the democracy, the summary of the "
             "eleven changes of constitution, and the opening of the account of the constitution of Aristotle's own "
             "day (citizenship, the training of the young men, the Council and the Assembly)"},
    {"slug": "roll-3", "n": 3, "cols": list(range(25, 31)), "chapters": "46-63",
     "title": "Aristotle, Constitution of the Athenians: Roll 3 (Columns 25-30, Chapters 46-63)",
     "what": "the duties of the Council, the magistrates chosen by lot and by vote, the nine Archons, the "
             "Commissioners of Games, the military officers, pay, and the first chapter on the law-courts"},
    {"slug": "roll-4", "n": 4, "cols": [31, 35, 36], "chapters": "64 and 68-69",
     "title": "Aristotle, Constitution of the Athenians: Roll 4 (Columns 31, 35 and 36, Chapters 64 and 68-69)",
     "what": "the allotment of jurors to the courts (chapter 64) and the voting and the award of damages with which "
             "the work ends (chapters 68.2 to 69)"},
]
GAP_TEXT = ("Columns 32 to 34 (chapter 64.5 to chapter 68.2, on how cases are allotted to courts, the water-clock "
            "and the ballots) are not shown. On column 32 the ink is too faded for its first and last lines to be "
            "read on the photograph, and columns 33 and 34 survive only as strips: much of the text printed for "
            "them is the editor's restoration, and the English passes over the broken part of chapter 67.")


def build():
    urls = make_images()
    G = split_greek()
    E = split_english()
    sections = {}
    for n in COLUMNS:
        g = G[n]
        f = BOX[n][0]
        plain = re.sub(r"<[^>]+>", " ", g["greek"])
        plain = re.sub(r"[⟨⟩\[\]()“”]", "", plain)
        words = plain.split()
        first_w = " ".join(words[:5])
        last_w = " ".join(words[-5:])
        eng_plain = re.sub(r"\s+", " ", re.sub(r"<sup>[^<]*</sup>|<[^>]+>", " ", E[n])).strip()
        note = [f"British Library, Papyrus 131 verso, column {n}, cut from the Library's photograph of {FRAME_LABEL[f]}."]
        if n in DISC_READ:
            note.append(f"The numbered disc the Library has set above the column reads {n}.")
        note.append(f"Kenyon's Berlin edition of 1903 marks this column as running from ‹{first_w}› to ‹{last_w}› "
                    f"(chapters {g['first']} to {g['last']}).")
        if g["oct_mark"]:
            note.append("His Oxford text of 1920 sets its own column mark at the same word.")
        note.append(f"Checked on the image: {READ[n]}.")
        note.append(f"The English is cut at the phrase nearest the column break and begins ‹{' '.join(eng_plain.split()[:6])}›.")
        if n in STRADDLE:
            note.append(STRADDLE[n])
        if n in (31, 35):
            note.append(ROLL4_NOTE)
        ref = g["first"] if g["first"] == g["last"] else f"{g['first']}-{g['last']}"
        sections[n] = {
            "section": f"Column {n}",
            "original_ref": f"Ath. Pol. {ref}",
            "original_text": g["greek"],
            "text": E[n],
            "scan_pages": [f"{KEY}/col-{n:02d}.jpg"],
            "scan_note": " ".join(note),
        }
        assert len(plain) > 200 and len(eng_plain) > 200, n

    PUB_DIR.mkdir(parents=True, exist_ok=True)
    for old in PUB_DIR.glob(f"verified-{KEY}-*.json"):
        old.unlink()
    texts = []
    source_line = ("British Library Papyrus 131 (the Library's photographs, IIIF) + Kenyon's Greek (Oxford 1920, Perseus) "
                   "+ Kenyon's English (Oxford 1920, Project Gutenberg)")
    for order, r in enumerate(ROLLS, 1):
        eid = f"verified-{KEY}-{r['slug']}"
        cols = r["cols"]
        intro = (
            "<p>The <em>Constitution of the Athenians</em> (<em>Athenaion Politeia</em>), written in Aristotle's school "
            "between about 330 and 322 BCE, is the one survivor of the 158 constitutions the school collected. Its "
            "first part tells how the Athenian state changed from the earliest times to the restoration of the "
            "democracy in 403 BCE; its second part describes how the state worked in the author's own day. Apart "
            "from quotations in later writers and two small leaves in Berlin, the work was unknown until this "
            "papyrus reached the British Museum; Frederic Kenyon published it in January 1891.</p>"
            "<p>The papyrus (now British Library, Papyrus 131) is four rolls. Their fronts carry the accounts of a "
            "farm in Egypt; the Aristotle was copied on the backs by four different hands. The Library's record "
            "dates the copy between 78 and about 100 CE.</p>"
            f"<p><strong>This part:</strong> roll {r['n']}, columns {cols[0]} to {cols[-1]}"
            f"{'' if r['n'] != 4 else ' with a gap'}: {r['what']}. Each section is one column of the papyrus, shown "
            "with the Library's photograph of that column, the Greek of the column, and Kenyon's English of the "
            "same words.</p>"
            + (f"<p><strong>Not shown:</strong> {GAP_TEXT}</p>" if r["n"] == 4 else "")
            + ("<p>The opening chapters of the work are not on the papyrus: its first column begins in the "
               "middle of a sentence, at the trial that followed the killing of Cylon's followers.</p>"
               if r["n"] == 1 else "")
        )
        entry = {
            "id": eid, "slug": eid, "title": r["title"],
            "language": "Ancient Greek / English",
            "source": source_line,
            "description": f"Aristotle's Constitution of the Athenians, chapters {r['chapters']}, column by column "
                           f"on roll {r['n']} of the papyrus that preserves it (British Library Papyrus 131, about 100 CE), "
                           "with Greek and English.",
            "introduction": intro,
            "translator_notes": [
                "Greek: F. G. Kenyon, Aristotelis Atheniensium Respublica (Oxford Classical Texts, 1920), via the Perseus "
                "Digital Library. It is an edited text: spelling and accents are the editor's, and the papyrus itself is "
                "written without word division or accents. Angle brackets ⟨ ⟩ enclose words Kenyon adds, square brackets "
                "words he would delete, and a dot under a letter marks a doubtful reading. Small numbers are chapter and "
                "section.",
                "English: Sir Frederic G. Kenyon's translation as revised for The Works of Aristotle translated into "
                "English, vol. X (Oxford, 1920), from the Project Gutenberg transcription, corrected in "
                f"{len(PG_FIXES) + len(PG_FIXES_ALL)} places against the scanned Oxford volume (dropped words and misprints of the "
                "transcription; the list is in the importer). Square brackets in the English are Kenyon's own: they mark "
                "words he supplies or a Greek term; his footnotes are omitted. Small numbers are chapters.",
                "Each section is one column. The English is cut at the phrase nearest each column break; where Kenyon's "
                "word order differs from the Greek, a few words at a break belong to the neighbouring column, and the "
                "note under the picture says so.",
            ] + ([GAP_TEXT] if r["n"] == 4 else []),
            "translation": [sections[n] for n in cols],
            "verification": {
                "scan_source": f"British Library, digitised manuscripts (IIIF): manifest {MANIFEST} ; catalogue record {RECORD}",
                "scan_license": "Public Domain, as stated in the British Library's IIIF manifest (\"Usage terms: Public Domain\"); "
                                "photographs by the British Library",
                "scan_manuscript": "London, British Library, Papyrus 131 verso (P.Lond.Lit. 108; four papyrus rolls, copied "
                                   "between 78 and about 100 CE; found in Egypt, acquired by the British Museum and first "
                                   "published by F. G. Kenyon in 1891)",
                "scan_mapping": "One section is one column of the papyrus. The words at which each column begins are the column "
                                "marks of Kenyon's Berlin edition of 1903 (Supplementum Aristotelicum III.2), whose column "
                                "numbers are also the numbers on the discs the Library has set above the columns. Each "
                                "column's opening words, and its closing words where the ink allows, were then read on the "
                                "photograph and matched to the Greek; what was read is recorded under each picture.",
                "scan_mapping_urls": [MANIFEST, RECORD, BERLIN] + [urls[n] for n in cols],
                "scan_local_paths": [f"{KEY}/col-{n:02d}.jpg" for n in cols],
                "original_text_source": "F. G. Kenyon, Aristotelis Atheniensium Respublica (Oxford Classical Texts, 1920), "
                                        f"Perseus Digital Library tlg0086.tlg003.perseus-grc2 ({PERSEUS})",
                "original_text_license": "edition public domain; Perseus digital text CC BY-SA 4.0",
                "translation_source": "Sir Frederic G. Kenyon, Atheniensium Respublica, in The Works of Aristotle translated into "
                                      f"English, ed. W. D. Ross, vol. X (Oxford: Clarendon Press, 1920): Project Gutenberg ebook 26095 "
                                      f"({GUTENBERG}), corrected against the scanned volume ({OXFORD})",
                "translation_license": "public domain (published 1920; first edition 1891)",
                "translator": "Sir Frederic G. Kenyon (1920)",
                "verified_date": VERIFIED,
            },
        }
        (PUB_DIR / f"{eid}.json").write_text(json.dumps(entry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        texts.append({
            "id": eid, "slug": eid, "order": order, "title": r["title"], "author_id": "aristotle",
            "language": "Ancient Greek", "era": "Classical", "tradition": "greek", "category": "history",
            "date_approx": "c. 330-322 BCE (composition); papyrus c. 100 CE", "century": -4,
            "source": source_line, "description": entry["description"],
            "themes": ["aristotle", "athens", "constitution", "democracy", "solon", "papyrus", "greek", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": f"{KEY}/col-{n:02d}.jpg",
                                 "caption": f"British Library, Papyrus 131 verso, column {n}"} for n in cols]},
        })
    coll = {
        "collection": {
            "key": KEY, "prefix": f"verified-{KEY}-", "label": "Aristotle, Constitution of the Athenians",
            "group": "Greece", "date_sort": -325,
            "author_name": "Aristotle and his school (c. 330-322 BCE; London papyrus, c. 100 CE)",
            "source_url": RECORD,
            "critical_edition": "Kenyon, Oxford Classical Texts 1920, via Perseus",
            "translator_name": "Sir Frederic G. Kenyon (1920)",
            "original_lang_label": "Ancient Greek · Kenyon", "original_lang_code": "grc", "edition_label": "",
            "search_terms": "aristotle athenian constitution athenaion politeia athens solon draco peisistratus "
                            "cleisthenes pericles four hundred thirty tyrants archons council assembly jurors papyrus kenyon",
            "description": "Aristotle's account of how Athens was governed, from Solon to his own day, read column by "
                           "column on the papyrus rolls that brought it back to light in 1891 (British Library "
                           "Papyrus 131, copied about 100 CE). Chapters 1 to 64 and the close of the work; three "
                           "damaged columns of the last roll are left out.",
        },
        "texts": texts,
    }
    COLL.write_text(json.dumps(coll, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    nsec = sum(len(r["cols"]) for r in ROLLS)
    print("  Oxford column mark at the same word: columns", [n for n in sorted(G) if G[n]["oct_mark"]])
    print("  no Oxford mark found at: columns", [n for n in sorted(G) if n > 1 and not G[n]["oct_mark"]])
    print(f"{KEY}: {len(ROLLS)} entries, {nsec} sections, {len(list(SCAN_DIR.glob('*.jpg')))} images")
    for n in (1, 2, 21, 31, 35, 36):
        s = sections[n]
        gp = re.sub(r"<[^>]+>", " ", s["original_text"]).split()
        ep = re.sub(r"<[^>]+>", " ", s["text"]).split()
        print(f"  col {n} {s['original_ref']}: grc {len(gp)} words [{' '.join(gp[:3])} ... {' '.join(gp[-3:])}] "
              f"eng {len(ep)} words [{' '.join(ep[:4])} ... {' '.join(ep[-4:])}]")


if __name__ == "__main__":
    build()
