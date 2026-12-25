#!/usr/bin/env python3
"""
import_epictetus-enchiridion.py: Epictetus, Enchiridion (Handbook), complete, page by page on
Munich, Bayerische Staatsbibliothek, Cod. graec. 567.

Five entries (chapters 1-11, 12-22, 23-30, 31-39, 40-53), one section per chapter; the long chapters
1, 24, 29 and 33 are divided so that no section runs over more than a few pages.

Chain of evidence
  1. SCAN     Munich, BSB, Cod.graec. 567 (paper, 16th century), fol. 1r-32v, IIIF manifest
              https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00109259/manifest , licence given
              there: Public Domain Mark 1.0. Images kept as served (1,228 x 1,814 px).
  2. MAPPING  Own visual check of all 64 pages, whole text of each page read against Schenkl's Greek.
              PAGES stores the last words of each page and the first words of the next in Schenkl's
              spelling. build() finds each pair once in the Greek (after the omissions below are taken out)
              and stops if a pair is missing, not unique or out of order.
  3. GREEK    H. Schenkl, Epicteti Dissertationes ... (Teubner, 1916), Perseus canonical-greekLit
              tlg0557.tlg002.perseus-grc2 (CC BY-SA 4.0).
  4. ENGLISH  George Long (died 1879), The Discourses of Epictetus, with the Encheiridion and Fragments
              (George Bell), Perseus tlg0557.tlg002.perseus-eng3; public domain. Long's footnotes left out.
  5. OMISSIONS Clauses the copyist left out (CUTS) are taken out of both columns and replaced by the same bracket.

Run:  python3 scripts/import_epictetus-enchiridion.py
"""
import html
import json
import re
import time
import unicodedata
import urllib.request
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
KEY = "epictetus-enchiridion"
SRC = ROOT / "data" / "sources" / KEY
PUB_DIR = ROOT / "translations" / "published"
SCANS = ROOT / "site" / "assets" / "scans" / KEY
TEI = "{http://www.tei-c.org/ns/1.0}"
UA = "TheosisLibrary/1.0 (non-commercial research)"
VERIFIED = "2026-12-24"

MANIFEST = "https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00109259/manifest"
IMAGE = "https://api.digitale-sammlungen.de/iiif/image/v2/bsb00109259_{n:05d}/full/full/0/default.jpg"
VIEW = "https://www.digitale-sammlungen.de/en/view/bsb00109259?page={n}"
PERSEUS = "https://github.com/PerseusDL/canonical-greekLit/tree/master/data/tlg0557/tlg002"
LONG_URL = "https://archive.org/details/dscrsesepictetus00epiciala"
MARK = "[words found in other copies are not in this one]"

FOLIOS = [f"{n}{s}" for n in range(1, 33) for s in "rv"]


def image_no(folio):
    return 9 + 2 * (int(folio[:-1]) - 1) + (folio[-1] == "v")


# (last words of the page, first words of the next page); the first pair closes fol. 1r and opens fol. 1v.
PAGES = """
τὰ δὲ οὐκ | ἐφʼ ἡμῖν ἀσθενῆ
οὐ δεῖ μετρίως κε | κινημένον ἅπτεσθαι
μάλιστα πότερον | περὶ τὰ ἐφʼ ἡμῖν
ἀπὸ πάντων τῶν | οὐκ ἐφʼ ἡμῖν
ὅτι | χύτραν στέργω
τηρῆσαι καὶ | ὡσαύτως
ἀλλʼ ἑαυτούς | τοῦτʼ ἔστι τὰ ἑαυτῶν δόγματα
χρήσει φαντασιῶν | κατὰ φύσιν σχῇς
ἐὰν δὲ ὁ κυβερνήτης κα | λέσῃ τρέχε
ἐφʼ ἑκάστου | τῶν προσπιπτόντων
αἱ φαντασίαι | μηδέποτε ἐπὶ μηδενὸς
πονηρὸς ἔσται κρεῖσ | σον
τὸ σὲ | μὴ ταραχθῆναι
τὰ γὰρ μὴ | ἐπὶ σοὶ
ὡς ἐν συμποσίῳ | σε δεῖ ἀναστρέφεσθαι
θεῖοί τε ἦσαν καὶ ἐ | λέγοντο
ἔσωθεν στενάξῃς | μέμνησο
ἐπισημαίνεται ἀλλʼ | ἢ τῷ σωματίῳ
οὔτε φθόνος οὔτε | ζηλοτυπία
κρατήσεις σεαυτοῦ | θάνατος
οὕτως ἔχου | ὡς ὑπὸ τοῦ θεοῦ
βιώσομαι καὶ | οὐδεὶς οὐδαμοῦ
ἔργα τίς | δὲ δοῦναι δύναται
φησίν ἀβοή | θητος ἔσται
τί ὄφελος | ἂν αὐτῇ γένοιο
ὁ μὴ παραπέμπων τῷ | παραπέμποντι
καλοῦντι ὅσου πωλεῖ | τὸ δεῖπνον
ὅτι τῶν γινομένων | ἐστίν
ἠγανάκτεις | ἄν ὅτι δὲ σὺ
οὕτως ἅπτου | τοῦ ἔργου
νῦν δὲ μονομάχους | νῦν δὲ σαλπίζει
αὐτοὶ φιλοσοφεῖν | ἄνθρωπε πρῶτον
θέλεις ἀντικαταλλάξασθαι | τούτων ἀπάθειαν
ἀνέχεσθαι | λοιδοροῦντος
εὐσεβείας ἴσθι | ὅτι τὸ κυριώτατον
οἷς μὴ θέ | λεις μέμψασθαι
διὰ τοῦτο | ὁ ναύτης
τι τῶν οὐκ | ἐφʼ ἡμῖν
οὔτε ἐκ τέχνης | τινὸς ἄλλης
ἀναιρουμένῳ τῷ φίλῳ | τάξον
μετάγαγε τοῖς σοῖς | λόγοις
συμμολύνεσθαι | ἀνάγκη
ὅτι ὁ δεῖνά | σε κακῶς λέγει
τῶν γεγενημένων δια | λέγου
ἐμπεσόντι | ὅταν φοιτᾷς
μεμνῆσθαι οὕτω | καὶ τοῖς ἄλλοις
συναρπασθῇς ὑπʼ αὐτῆς | ἀλλʼ ἐκδεξάσθω
νενικηκότι | ὅταν τι διαγνοὺς
ὁρᾶν ἀλλὰ | καὶ τὴν πρὸς τὸν ἑστιάτορα
ἐπὶ τού | του στῇς
ἵνα αἴσθωνται | διότι ἐπʼ οὐδενὶ
ἀλλὰ τῷ ἑαυτῷ | ὥστε εἰ κακῶς
φορητόν | οὗτοι οἱ λόγοι
ἄλλων μὲν | φαντασίας καταληπτικὰς
σιώπα τὸ πολύ | μέγας γὰρ ὁ κίνδυνος
καὶ μὴ τοῖς | ἔξω
ἢ κωλυθῇ | ἑαυτῷ ἐγκαλεῖ
Χρυσίππου βιβλία | σεμνύνηται
ἀπετελέσθην ἀντὶ | φιλοσόφου
τὰ θεωρήματα | οἷς ἔδει
κἂν ἐπί | πονόν τι
μὴ ψεύ | δεσθαι
τοιγαροῦν | ψευδόμεθα μέν
""".strip().splitlines()

# Clauses the page does not carry: chapter -> [(Greek pieces, English pieces)]. The English piece is a text of
# Long's, or ("after", phrase) where Long's own version has no words for the Greek and only the bracket is set.
CUTS = {
    1: [(["ἡμέτερα ἔργα· οὐκ ἐφʼ ἡμῖν δὲ τὸ σῶμα, ἡ κτῆσις, δόξαι, ἀρχαὶ καὶ ἑνὶ λόγῳ ὅσα"],
         ["are our own acts: not in our power are the body, property, reputation, offices (magisterial power), and in a word, whatever"]),
        (["κἂν περί τι τῶν οὐκ ἐφʼ ἡμῖν ᾖ,"], ["and if it relates to any thing which is not in our power,"])],
    5: [(["ἐκεῖνο τὸ δεινόν ἐστιν"], ["is the terrible thing"])],
    6: [(["ἐπάρθητι· τότε γὰρ ἐπὶ σῷ τινι ἀγαθῷ"], ["be elated, for then", "at something good which is your own"])],
    11: [(["ἡ γυνὴ ἀπέθανεν; ἀπεδόθη."], ["Is your wife dead? She has been restored."])],
    14: [(["οὕτω κἂν τὸν παῖδα θέλῃς μὴ ἁμαρτάνειν,"], ["So if you would have your slave to be free from faults,"])],
    24: [(["τὰ ἐμαυτοῦ ἀπολέσαι, ἵνα ὑμεῖς τὰ μὴ ἀγαθὰ"],
          ["lose the things which are good and my own, in order that you may", "not<<good, see>>"])],
    29: [(["ὁμοίως ὀρέγεσθαι,"], [("after", "drink in the same manner,")]),
         (["ὑπὸ τῶν ἀπαντώντων καταγελασθῆναι,"], [("after", "be despised by a slave,")])],
    31: [(["καὶ ἀκολουθεῖν ἑκόντα ὡς ὑπὸ τῆς ἀρίστης γνώμης ἐπιτελουμένοις"],
          ["and voluntarily to follow it as being accomplished by the wisest intelligence"]),
         (["πολεμίους ἀλλήλοις"], ["enemies"]),
         (["καὶ ὁ γεωργὸς λοιδορεῖ τοὺς θεούς, διὰ τοῦτο"], ["It is for this reason that the cultivator of the earth reviles the Gods,"]),
         (["διὰ τοῦτο ὁ ἔμπορος, διὰ τοῦτο οἱ τὰς γυναῖκας καὶ τὰ τέκνα ἀπολλύντες"],
          ["and the merchant, and for this reason those who lose their wives and their children"])],
    32: [(["ἔρχου τοὺς θεούς· καὶ λοιπόν, ὅταν τί σοι συμβουλευθῇ, μέμνησο τίνας συμβούλους"],
          ["to the Gods", "And then when any advice shall have been given, remember"])],
    36: [(["συμπεπλεγμένον ἀπαξίαν, οὕτω καὶ τὸ τὴν μείζω μερίδα ἐκλέξασθαι πρὸς μὲν τὸ σῶμα ἐχέτω ἀξίαν, πρὸς δὲ τὸ"],
          ["the conjunctive is of no value, so in a symposium (entertainment) to select the larger share is of great value for the body, but for"])],
    42: [(["ἄν τις ὑπολάβῃ ψεῦδος, οὐ τὸ συμπεπλεγμένον"],
          ["if a man shall suppose", "to be false, it is not the conjunction which"])],
    46: [(["ἀλλὰ ποίει τὸ ἀπὸ τῶν θεωρημάτων"], [": but do that which follows from them"]),
         (["τοῖς ποιμέσιν ἐπιδεικνύει πόσον, ἔφαγεν, ἀλλὰ τὴν νομὴν ἔσω πέψαντα"],
          ["and show to the shepherds how much they have eaten; but when they have internally digested the pasture,"])],
}

# Wording of the page that differs from the edition (and so from the English), read on the photographs.
VARIANTS = {
    1: "In 1.3 the page has ‹ἐλεύθερα› before ‹δοῦλα›.",
    8: "The page words the end differently: ‹ὡς τὰ γινόμενα γίνεσθαι καὶ εὖ ποιήσεις›.",
    15: "The page leaves out ‹ἦσαν› near the end.",
    24: "In 24.4 the page has the smith and the shoemaker the other way round.",
    29: "In 29.4 the page names Socrates (‹ὡς εὖ Σωκράτης λέγει›) where the edition and the English name Euphrates.",
    33: "The page leaves out the small word ‹ἐλθὼν› in 33.13.",
    49: "The page leaves out ‹τούτων› and writes ‹μὴ δύνωμαι› unclearly.",
    53: "In 53.3 the page has ‹ἀλλʼ ὡς κρεῖττον› where the edition has ‹ὦ Κρίτων› and the English ‘O Crito’.",
}

# Long chapters divided: chapter -> [(first section number, English opening words)]
SPLITS = {1: [(1, None), (4, "If then you desire")],
          24: [(1, None), (3, "If I can acquire money"), (4, "But my country, you say")],
          29: [(1, None), (4, "Thus some who have seen")],
          31: [(1, None), (3, "for every animal is formed")],
          33: [(1, None), (7, "Take (apply) the things"), (12, "When you are going to meet with")]}

ENTRIES = [
    (1, 11, "what-is-in-our-power", "What is in our power",
     "The opening of the Handbook: what is and is not in our power, how to meet every impression, desire and aversion, the loved jug, the ship waiting in harbour, and giving back what was lent.",
     ["freedom", "judgment", "loss"]),
    (12, 22, "the-price-of-tranquillity", "The price of tranquillity",
     "On paying for calm with small losses, being thought foolish, life as a banquet and as a play with a part given by another, omens, insult, death kept before the eyes, and the beginner in philosophy who is laughed at.",
     ["tranquillity", "providence", "death"]),
    (23, 30, "honour-duties-and-counting-the-cost", "Honour, duties and counting the cost",
     "On the wish to please, on being nobody and helping friends and country, the price of a dinner, the mark set up not to be missed, the Olympic games as a lesson in counting the cost, and duties measured by relations.",
     ["duty", "friendship", "honour"]),
    (31, 39, "the-gods-divination-and-conduct", "The gods, divination and conduct",
     "On piety and right opinions about the gods, how to use divination, rules for speech, laughter, oaths, dinners, the theatre and visits to great men, resisting pleasure, and the body as the measure of possessions.",
     ["piety", "divination", "conduct"]),
    (40, 53, "the-two-handles-and-the-marks-of-progress", "The two handles and the marks of progress",
     "On the two handles of everything, judging others, eating the food and not displaying it, the marks of one making progress, Chrysippus and his interpreters, the choice made today, and the closing lines of Cleanthes, Euripides and Plato.",
     ["progress", "chrysippus", "socrates"]),
]


# Slips of the digital transcription, checked against the scan of the printed book (LONG_URL).
SLIPS = {"ill- instructed": "ill-instructed", "asso- siates": "associates", "so. called": "so called", "not. lament": "not lament",
         "add this. reflection": "add this reflection", "when a. child": "when a child", "child. or wife": "child or wife", "about. it": "about it"}


def letters(s):
    out = []
    for ch in unicodedata.normalize("NFD", s.lower()):
        if ch == "ς":
            ch = "σ"
        if "α" <= ch <= "ω":
            out.append(ch)
    return "".join(out)


def tidy(s):
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s+([,.;·:)])", r"\1", s)
    return s.strip()


def flat(el, english=False):
    """Text of a TEI element: notes, heads and <sic> skipped, page breaks joined, verse lines marked with ¦."""
    out = []

    def walk(e):
        tag = e.tag.replace(TEI, "")
        if tag not in ("note", "head", "sic", "bibl", "pb"):
            if tag in ("l", "lb"):
                out.append("¦")
            if tag == "p":
                out.append("¶")
            out.append({"del": "[", "add": "⟨"}.get(tag, "") if not english else "")
            out.append(e.text or "")
            for c in e:
                walk(c)
            out.append({"del": "]", "add": "⟩"}.get(tag, "") if not english else "")
            if tag in ("lg", "quote"):
                out.append("¦")
        if tag == "pb" and out and re.search(r"-\s*$", out[-1]):       # a word divided over two pages
            out[-1] = re.sub(r"-\s*$", "", out[-1])
            out.append((e.tail or "").lstrip())
        else:
            out.append(e.tail or "")
    walk(el)
    s = "".join(out)
    for a, b in SLIPS.items():
        s = s.replace(a, b)
    return s


def to_html(s):
    paras = []
    for p in s.split("¶"):
        p = tidy(p)
        p = re.sub(r"\s*(¦\s*)+", "<br>", html.escape(p, quote=False))
        p = re.sub(r"^(<br>)+|(<br>)+$", "", p)
        if p:
            paras.append(f"<p>{p}</p>")
    return "\n".join(paras)


def chapters(name):
    body = ET.parse(SRC / name).getroot().find(f".//{TEI}body")
    return {int(d.get("n")): d for d in body.iter(TEI + "div") if d.get("subtype") == "chapter"}


def take_out(text, piece, where):
    """Replace one clause by the bracket. 'word<<context>>' means: word directly before this context."""
    m = re.fullmatch(r"(.*)<<(.*)>>", piece)
    pat = r"\s+".join(re.escape(w) for w in (m.group(1) if m else piece).split())
    if m:
        pat += r"(?=\s+" + re.escape(m.group(2)) + ")"
    hits = list(re.finditer(pat, text))
    assert len(hits) == 1, f"{where}: {piece!r} found {len(hits)} times"
    a, b = hits[0].span()
    return text[:a] + (" " if a and not text[a - 1].isspace() else "") + MARK + text[b:]


def units():
    """[(label, chapter, greek, english)] in order, omissions replaced by the bracket."""
    grc, eng = chapters("tlg0557.tlg002.perseus-grc2.xml"), chapters("tlg0557.tlg002.perseus-eng3.xml")
    assert sorted(grc) == sorted(eng) == list(range(1, 54))
    out = []
    for n in range(1, 54):
        secs = {int(d.get("n")): flat(d) for d in grc[n].iter(TEI + "div") if d.get("subtype") == "section"}
        g = "".join(f"‖{k}‖{v} " for k, v in secs.items())
        g = re.sub(r"\s*‖5‖\s*¶?\s*\),", "), ‖5‖ ", g)      # Perseus divides 29.4 | 29.5 before the bracket
        e = flat(eng[n], english=True)
        if n == 1:
            e = e.replace("OF things", "Of things")
        for gs, es in CUTS.get(n, []):
            for p in gs:
                g = take_out(g, p, f"ch. {n} Greek")
            for p in es:
                if isinstance(p, tuple):
                    assert e.count(p[1]) == 1, p
                    e = e.replace(p[1], p[1] + " " + MARK)
                else:
                    e = take_out(e, p, f"ch. {n} English")
        parts = SPLITS.get(n, [(1, None)])
        last = max(secs)
        gcuts = [0] + [g.index(f"‖{k}‖") for k, _ in parts[1:]] + [len(g)]
        ecuts = [0] + [e.index(t) for _, t in parts[1:]] + [len(e)]
        for i, (k, _) in enumerate(parts):
            end = parts[i + 1][0] - 1 if i + 1 < len(parts) else last
            label = str(n) if len(parts) == 1 else (f"{n}.{k}-{end}" if end != k else f"{n}.{k}")
            out.append((label, n, re.sub(r"‖\d+‖", " ", g[gcuts[i]:gcuts[i + 1]]), e[ecuts[i]:ecuts[i + 1]]))
    return out


def page_map(us):
    """{label: [folio, ...]} from PAGES; also {folio: (first words, last words)}."""
    whole, spans = "", []
    for label, _, g, _ in us:
        a = len(whole)
        whole += letters(g.replace(MARK, " "))
        spans.append((label, a, len(whole)))
    cuts, words = [0], {}
    assert len(PAGES) == len(FOLIOS) - 1
    first = "τῶν ὄντων τὰ μέν ἐστιν ἐφʼ ἡμῖν"
    for folio, line in zip(FOLIOS, PAGES):
        last, nxt = (x.strip() for x in line.split("|"))
        s = letters(last) + letters(nxt)
        hits = [m.start() for m in re.finditer(f"(?={s})", whole)]
        assert len(hits) == 1, f"end of fol. {folio}: {line!r} found {len(hits)} times"
        cuts.append(hits[0] + len(letters(last)))
        assert cuts[-1] > cuts[-2], folio
        words[folio] = (first, last)
        first = nxt
    words["32v"] = (first, "βλάψαι δὲ οὔ")
    cuts.append(len(whole))
    assert letters("βλάψαι δὲ οὔ") == whole[-10:], whole[-12:]
    sizes = [b - a for a, b in zip(cuts, cuts[1:])]
    print(f"  letters per page: {min(sizes)}-{max(sizes)}")
    return {label: [f for f, c, d in zip(FOLIOS, cuts, cuts[1:]) if c < b and d > a] for label, a, b in spans}, words


def get_scan(folio):
    SCANS.mkdir(parents=True, exist_ok=True)
    p = SCANS / f"bsb-gr567-f{int(folio[:-1]):02d}{folio[-1]}.jpg"
    if not p.exists():
        req = urllib.request.Request(IMAGE.format(n=image_no(folio)), headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            p.write_bytes(r.read())
        time.sleep(1.5)
    return f"{KEY}/{p.name}"


def fol(fs):
    return f"fol. {fs[0]}" if len(fs) == 1 else f"fol. {fs[0]}-{fs[-1]}"


def note(label, n, g, folios, words):
    s = f"Cod. graec. 567 {fol(folios)}. "
    s += "; ".join(f"fol. {f} runs from ‹{words[f][0]}› to ‹{words[f][1]}›" for f in folios)
    s += " (Schenkl's spelling; a word may be divided between two pages). The copy has no chapter numbers and the space for the coloured initial letters was left blank."
    k = g.count(MARK)
    if k:
        # name the omissions that fall in this part of the chapter
        start = sum(u[2].count(MARK) for u in ALL if u[1] == n and u[0] != label and ALL.index(u) < [x[0] for x in ALL].index(label))
        named = [p for gs, _ in CUTS[n] for p in gs][start:start + k]
        s += " The copyist left out " + "; ".join(f"‹{p.rstrip(',.')}›" for p in named) + "; the bracket stands there in both columns."
        if n == 32:
            s += " The page therefore reads ‹ὡς ἐπὶ συμβούλους παρέλαβες›, without ‘come’."
        if n == 29:
            s += " Long's English has no words of its own for these two clauses."
    v = VARIANTS.get(n)
    if v and (label == str(n) or (n, label) in ((1, "1.1-3"), (24, "24.4-5"), (29, "29.4-7"), (33, "33.12-16"))):
        s += " " + v
    return s + f" Viewer: {VIEW.format(n=image_no(folios[0]))}"


ALL = []


def main():
    global ALL
    ALL = units()
    pmap, words = page_map(ALL)
    author = json.loads((ROOT / "data" / "authors.json").read_text(encoding="utf-8"))
    assert any(a["id"] == "epictetus" for a in (author if isinstance(author, list) else author["authors"]))
    rows = []
    source = ("Munich, BSB, Cod. graec. 567 {f} via Münchener DigitalisierungsZentrum + Schenkl Greek (Teubner 1916, Perseus)"
              " + George Long English")
    for order, (a, b, slug, name, desc, themes) in enumerate(ENTRIES, 1):
        us = [u for u in ALL if a <= u[1] <= b]
        folios = sorted({f for u in us for f in pmap[u[0]]}, key=FOLIOS.index)
        tid = f"verified-{KEY}-{a:02d}-{b:02d}-{slug}"
        title = f"Epictetus, Handbook (Enchiridion) {a}-{b}: {name}"
        files = {f: get_scan(f) for f in folios}
        cuts = sorted({u[1] for u in us if MARK in u[2]})
        intro = (
            "<p>The <em>Enchiridion</em>, or Handbook, is a short selection of the teaching of Epictetus (about 50 to 135 CE), "
            "a freed slave who taught Stoic philosophy at Nicopolis in Greece. He wrote nothing himself; his pupil Arrian took "
            f"down his talks and made this handbook from them. It has 53 chapters. This entry gives chapters {a} to {b}. {desc}</p>\n\n"
            "<p>The pages shown are from a small paper manuscript of the 16th century in Munich, Bayerische Staatsbibliothek, "
            f"Cod. graec. 567, which holds the whole Handbook on fol. 1r-32v; this entry uses {fol(folios)}. Every page was read "
            "in full against the printed Greek. The Greek shown is Schenkl's edition (1916), not a transcription of the manuscript, "
            "whose spelling and small words sometimes differ. The English is by George Long (died 1879); words in round brackets are his.</p>")
        if cuts:
            intro += ("\n\n<p>The copyist skipped a clause here and there"
                      f" (in this entry in chapter{'s' if len(cuts) > 1 else ''} {', '.join(map(str, cuts))}). Those words are taken out of the Greek and the "
                      "English, and the same bracket marks the place in both.</p>")
        entry = {
            "id": tid, "slug": tid, "title": title,
            "language": "Greek (Schenkl) / English (George Long)",
            "source": source.format(f=fol(folios)),
            "description": f"{desc} Page by page on a 16th-century manuscript in Munich, Cod. graec. 567, {fol(folios)}.",
            "introduction": intro,
            "translator_notes": [
                "Greek: Heinrich Schenkl, Epicteti Dissertationes ab Arriano digestae (Teubner, 1916), Perseus digital text. Words the editor deletes stand in [ ].",
                "English: George Long, The Discourses of Epictetus, with the Encheiridion and Fragments (London: George Bell), Perseus digital text; his footnotes are left out.",
            ],
            "translation": [{
                "section": label,
                "original_ref": f"Epictetus, Enchiridion {label}; Munich, Cod. graec. 567 {fol(pmap[label])}",
                "original_text": to_html(g), "text": to_html(e),
                "scan_pages": [files[f] for f in pmap[label]],
                "scan_note": note(label, n, g, pmap[label], words),
            } for label, n, g, e in us],
            "verification": {
                "scan_source": f"Bayerische Staatsbibliothek, Münchener DigitalisierungsZentrum, Cod.graec. 567, IIIF manifest {MANIFEST} ({fol(folios)})",
                "scan_license": "Public Domain Mark 1.0 (stated in the IIIF manifest); München, Bayerische Staatsbibliothek",
                "scan_manuscript": "Munich, Bayerische Staatsbibliothek, Cod. graec. 567 (Diktyon 45015), paper, 16th century, Epictetus' Enchiridion on fol. 1r-32v",
                "scan_mapping": "Own visual check: all 64 pages fol. 1r-32v read in full on the photographs against Schenkl's Greek; the last words of every page and the first words of the next were found next to each other in the text (they are given in each scan_note), and clauses missing on the page were listed",
                "scan_mapping_urls": [MANIFEST, "https://mdz-nbn-resolving.de/details:bsb00109259"],
                "scan_local_paths": [files[f] for f in folios],
                "original_text_source": f"Schenkl, Teubner 1916, Perseus canonical-greekLit tlg0557.tlg002.perseus-grc2 ({PERSEUS})",
                "original_text_license": "Edition public domain; Perseus digital text CC BY-SA 4.0",
                "translation_source": f"George Long, The Discourses of Epictetus, with the Encheiridion and Fragments (London: George Bell), Perseus tlg0557.tlg002.perseus-eng3; printed edition: {LONG_URL}",
                "translation_license": "Public domain (translator died 1879; 19th-century edition)",
                "translator": "George Long",
                "verified_date": VERIFIED,
            },
        }
        (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        rows.append({
            "id": tid, "slug": tid, "order": order, "title": title, "author_id": "epictetus", "language": "Greek",
            "era": "Roman Empire", "tradition": "greek", "category": "philosophy",
            "date_approx": "early 2nd century CE (composition); manuscript 16th century", "century": 2,
            "source": entry["source"], "description": entry["description"],
            "themes": ["epictetus", "stoicism", "enchiridion", "handbook", "arrian"] + themes + ["greek", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": files[f], "caption": f"Munich, Cod. graec. 567 fol. {f}"} for f in folios]},
        })
        print(f"  {tid}: {len(us)} sections, {fol(folios)}")
    coll = {"collection": {
        "key": KEY, "prefix": f"verified-{KEY}-", "label": "Epictetus: Handbook (Enchiridion)", "group": "Greece", "date_sort": 125,
        "author_name": "Epictetus, written down by Arrian (early 2nd century CE); Munich manuscript of the 16th century",
        "source_url": "https://mdz-nbn-resolving.de/details:bsb00109259",
        "critical_edition": "Schenkl (Teubner, 1916), via Perseus", "translator_name": "George Long (19th century)",
        "original_lang_label": "Greek · Schenkl", "original_lang_code": "grc", "edition_label": "",
        "search_terms": "epictetus enchiridion encheiridion handbook manual arrian stoic stoicism philosophy in our power desire aversion socrates chrysippus zeno cleanthes munich",
        "description": "The Handbook of Epictetus complete, all 53 chapters, on a 16th-century manuscript in Munich (Cod. graec. 567), with Schenkl's Greek and George Long's English."},
        "texts": rows, "authors": []}
    (ROOT / "data" / "collections" / f"{KEY}.json").write_text(json.dumps(coll, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
