#!/usr/bin/env python3
"""
import_euripides-medea.py: Euripides, Medea, on Florence, Laur. Plut. 31.10 (14th century), fol. 46r-64v.

Four entries, 38 sections, one section per manuscript page, one photograph per page.

Chain of evidence
  1. MANUSCRIPT  Florence, Biblioteca Medicea Laurenziana, Plut. 31.10 (Euripides and Sophocles, paper,
     library dating 1301-1400). Teca digitale BML; manifest cached in
     data/sources/euripides-medea/laur31-10-manifest.json (548 canvases labelled by leaf). The full-size
     photographs are cached in data/sources/euripides-medea/photos/. This importer never goes online.
  2. MAPPING  Every page from 46r to 64v was read by eye on enlarged, contrast-enhanced crops: the first and the
     last verse of the page, and the opening words of every written line in between, against the opening words
     of the edition's lines. The words read (abbreviations resolved, accents normalised) are in PAGES and quoted in each scan_note; the importer
     asserts that most of them are words of the edition's first and last verse (the page has variants). No page was placed by counting.
  3. GREEK  Gilbert Murray, Euripidis Fabulae I (Oxford 1902), Perseus tlg0006.tlg003.perseus-grc2 (CC BY-SA 4.0).
  4. ENGLISH  E. P. Coleridge, The Plays of Euripides I (London: George Bell, 1906), Perseus
     tlg0006.tlg003.perseus-eng2 (CC BY-SA 4.0; the 1906 wording, not modernised), compared word by word with the
     archive.org OCR of the same printing (playseuripides02colegoog); slips of the Perseus text are in ENG_FIX.

What the manuscript does not have (left out of both columns or marked):
  1121 (no such line on fol. 60v), Murray's supplement in 144, his supplement at the end of 752 and the cry
  he adds after 1270. Verses 1271-1274 are printed in the order of the page (1271, 1272, 1273, 1274), which is
  also the order of Coleridge's printed book; Murray and Perseus move 1273-1274 up.

Usage: python3 scripts/import_euripides-medea.py [--force]
"""
import argparse
import html
import json
import re
import unicodedata
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image

KEY = "euripides-medea"
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
PREFIX = f"verified-{KEY}-"
VERIFIED = "2026-12-24"
TEI = "{http://www.tei-c.org/ns/1.0}"
VIEW = "https://tecabml.contentdm.oclc.org/digital/collection/plutei/id/"
MANIFEST = "https://cdm21059.contentdm.oclc.org/iiif/plutei:1416831/manifest.json"
GRC_URL = "https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0006/tlg003/tlg0006.tlg003.perseus-grc2.xml"
ENG_URL = "https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0006/tlg003/tlg0006.tlg003.perseus-eng2.xml"
COL_URL = "https://archive.org/details/playseuripides02colegoog"
MISSING = "not in this manuscript"

# folio, first verse, last verse, words read in the first written line, words read in the last written line, extra
PAGES = [
    ("46r", "1", "22", "Εἴθ’ ὤφελ’ Ἀργοῦς μὴ διαπτάσθαι σκάφος", "πίστιν μεγίστην, καὶ θεοὺς μαρτύρεται",
     "The upper part of the page holds the end of the ancient summary and the list of characters, which are not transcribed here; "
     "the play begins at the large initial below them."),
    ("46v", "23", "60", "οἵας ἀμοιβῆς ἐξ Ἰάσονος κυρεῖ", "ζηλῶ σ’· ἐν ἀρχῇ πῆμα κοὐδέπω μεσοῖ", ""),
    ("47r", "61", "95", "ὦ μῶρος εἰ χρὴ δεσπότας εἰπεῖν τόδε", "ἐχθρούς γε μέντοι, μὴ φίλους, δράσειέ τι",
     "The ink has spread on this page, but the lines can be followed."),
    ("47v", "96", "157", "ἰὼ δύστανος ἐγὼ μελέα τε πόνων", "κείνῳ τόδε μὴ χαράσσου",
     "In the anapaests and the song the scribe writes two verses on a line. In 144 the edition adds ‹ὦ Ζεῦ καὶ Γᾶ καὶ Φῶς›; "
     "the page has only the cry, so the added words are left out."),
    ("48r", "158", "200", "Ζεύς σοι τάδε συνδικάσει", "μολπαῖσι βροτούς· ἵνα δ’ εὔδειπνοι",
     "Verse 160 has the words ‹καὶ πότνι’ Ἄρτεμι› on the page; Coleridge's ‹husband of Themis› renders a modern conjecture there."),
    ("48v", "201", "235", "δαῖτες, τί μάτην τείνουσι βοήν", "κἀν τῷδ’ ἀγὼν μέγιστος, ἢ κακὸν λαβεῖν", ""),
    ("49r", "236", "270", "ἢ χρηστόν. οὐ γὰρ εὐκλεεῖς ἀπαλλαγαὶ", "στείχοντα, καινῶν ἄγγελον βουλευμάτων", ""),
    ("49v", "271", "305", "σὲ τὴν σκυθρωπὸν καὶ πόσει θυμουμένην", "τοῖς δ’ αὖ προσάντης· εἰμὶ δ’ οὐκ ἄγαν σοφή", ""),
    ("50r", "306", "337", "σὺ δ’ οὖν φοβῇ με, μὴ τί πλημμελὲς πάθῃς", "ὄχλον παρέξεις, ὡς ἔοικας, ὦ γύναι", ""),
    ("50v", "338", "372", "φευξούμεθ’· οὐ τοῦθ’ ἱκέτευσα σοῦ τυχεῖν", "ὥστ’ ἐξὸν αὐτῷ τἄμ’ ἑλεῖν βουλεύματα", ""),
    ("51r", "373", "405", "γῆς ἐκβαλόντι, τήνδ’ ἀφῆκεν ἡμέραν", "τοῖς Σισυφείοις τοῖς τ’ Ἰάσονος γάμοις", ""),
    ("51v", "406", "451", "γεγῶσαν ἐσθλοῦ πατρὸς Ἡλίου τ’ ἄπο", "κἀμοὶ μὲν οὐδὲν πρᾶγμα· μὴ παύσῃ ποτὲ", ""),
    ("52r", "452", "486", "λέγουσ’ Ἰάσων ὡς κάκιστός ἐστ’ ἀνήρ", "Πελίαν τ’ ἀπέκτειν’, ὥσπερ ἄλγιστον θανεῖν",
     "Verse 459 is written small, to the right of verse 458 on the same line."),
    ("52v", "487", "520", "παίδων ὑπ’ αὐτοῦ, πάντα τ’ ἐξεῖλον φόβον", "δεινή τις ὀργὴ καὶ δυσίατος πέλει", ""),
    ("53r", "521", "555", "ὅταν φίλοι φίλοισι συμβάλωσ’ ἔριν", "οὐχ, ᾗ σὺ κνίζῃ, σὸν μὲν ἐχθαίρων λέχος", ""),
    ("53v", "556", "590", "καινῆς δὲ νύμφης ἱμέρῳ πεπληγμένος", "τολμᾷς μεθεῖναι καρδίας μέγαν χόλον", ""),
    ("54r", "591", "625", "οὐ τοῦτό σ’ εἶχεν, ἀλλὰ βάρβαρον λέχος", "νύμφευ’· ἴσως γάρ—σὺν θεῷ δ’ εἰρήσεται", ""),
    ("54v", "626", "675", "γαμεῖς τοιοῦτον ὥστε σ’ ἀρνεῖσθαι γάμον", "σοφώτερ’ ἢ κατ’ ἄνδρα συμβαλεῖν ἔπη", ""),
    ("55r", "676", "709", "θέμις μὲν ἡμᾶς χρησμὸν εἰδέναι θεοῦ", "ἀλλ’ ἄντομαί σε τῆσδε πρὸς γενειάδος", ""),
    ("55v", "710", "743", "γονάτων τε τῶν σῶν ἱκεσία τε γίνομαι", "ἐμοί τε γὰρ τάδ’ ἐστὶν ἀσφαλέστατα", ""),
    ("56r", "744", "778", "σκῆψίν τιν’ ἐχθροῖς σοῖς ἔχοντα δεικνύναι", "γάμους τυράννων οὓς προδοὺς ἡμᾶς ἔχει",
     "In 752 the edition replaces the end of the line with a conjecture, ‹Ἡλίου θ’ ἁγνὸν σέβας›, which is left out here; the page has other words "
     "for the light of the sun in that place (‹λαμπρὸν ἡλίου› and one more short word), and Coleridge's ‹by the sun-god's holy beam› is kept."),
    ("56v", "779", "813", "καὶ ξύμφορ’ εἶναι καὶ καλῶς ἐγνωσμένα", "ξυλλαμβάνουσα, δρᾶν σ’ ἀπεννέπω τάδε", ""),
    ("57r", "814", "872", "οὐκ ἔστιν ἄλλως· σοὶ δὲ συγγνώμη λέγειν", "ἐγὼ δ’ ἐμαυτῇ διὰ λόγων ἀφικόμην",
     "From 824 to 865 the scribe writes two or more verses of the song on a line. An old repair in the paper covers some letters of 856-860."),
    ("57v", "873", "908", "κἀλοιδόρησα· Σχετλία, τί μαίνομαι", "αἰνῶ, γύναι, τάδ’, οὐδ’ ἐκεῖνα μέμφομαι",
     "An old repair in the paper covers some letters near the beginning of 895-901."),
    ("58r", "909", "944", "εἰκὸς γὰρ ὀργὰς θῆλυ ποιεῖσθαι γένος", "μάλιστα, καὶ πείσειν γε δοξάζω σφ’ ἐγώ", ""),
    ("58v", "945", "982", "εἴπερ γυναικῶν ἐστι τῶν ἄλλων μία", "κόσμον χεροῖν λαβοῦσα", ""),
    ("59r", "983", "1025", "πείσει χάρις ἀμβρόσιος αὐγὰ πέπλων", "πρὶν σφῷν ὀνάσθαι κἀπιδεῖν εὐδαίμονας", ""),
    ("59v", "1026", "1060", "πρὶν λέκτρα καὶ γυναῖκα καὶ γαμηλίους", "οὔτοι ποτ’ ἔσται τοῦθ’ ὅπως ἐχθροῖς ἐγὼ", ""),
    ("60r", "1061", "1108", "παῖδας παρήσω τοὺς ἐμοὺς καθυβρίσαι", "σῶμά τ’ ἐς ἥβην ἤλυθε τέκνων",
     "From 1081 the scribe writes two verses of the anapaests on a line."),
    ("60v", "1109", "1146", "χρηστοί τ’ ἐγένοντ’· εἰ δὲ κυρήσαι", "πρόθυμον εἶχ’ ὀφθαλμὸν εἰς Ἰάσονα",
     "Verse 1121 (‹ὦ δεινὸν ἔργον› …) is not on the page: 1120 is followed at once by ‹φεῦγε φεῦγε, μήτε ναΐαν› (1122), with Medea's name written in "
     "the left margin. The verse is marked as missing and Coleridge's words for it are left out."),
    ("61r", "1147", "1182", "ἔπειτα μέντοι προὐκαλύψατ’ ὄμματα", "ταχὺς βαδιστὴς τερμόνων ἀνθήπτετο",
     "The small writing below the last verse and in the margins is commentary."),
    ("61v", "1183", "1218", "ἡ δ’ ἐξ ἀναύδου καὶ μύσαντος ὄμματος", "χρόνῳ δ’ ἀπέστη καὶ μεθῆχ’ ὁ δύσμορος", ""),
    ("62r", "1219", "1254", "ψυχήν· κακοῦ γὰρ οὐκέτ’ ἦν ὑπέρτερος", "τέκνοις προσβαλεῖν χέρ’ αὐτοκτόνον", ""),
    ("62v", "1255", "1297", "σᾶς γὰρ ἀπὸ χρυσέας γονᾶς ἔβλαστε", "ἢ πτηνὸν ἆραι σῶμ’ ἐς αἰθέρος βάθος",
     "The page has the cries of the boys (1271, 1272) before the words of the chorus (1273, 1274), and both columns keep that order; the Greek edition puts "
     "1273-1274 first. The cry ‹αἰαῖ› that the edition adds after 1270 is not on the page and is left out."),
    ("63r", "1298", "1331", "εἰ μὴ τυράννων δώμασιν δώσει δίκην", "Ἕλλην’ ἐς οἶκον ἠγόμην, κακὸν μέγα", ""),
    ("63v", "1332", "1365", "πατρός τε καὶ γῆς προδότιν ἥ σ’ ἐθρέψατο", "οὔτοι νυν ἡμὴ δεξιά σφ’ ἀπώλεσεν", ""),
    ("64r", "1366", "1402", "ἀλλ’ ὕβρις, οἵ τε σοὶ νεοδμῆτες γάμοι", "τότ’ ἀπωσάμενος",
     "Verse 1388 is written small, to the right of verse 1387 on the same line."),
    ("64v", "1402b", "1419", "δός μοι πρὸς θεῶν μαλακοῦ χρωτὸς ψαῦσαι τέκνων", "τοῖον δ’ ἀπέβη τόδε πρᾶγμα",
     "The end title of the Medea follows the last verse; the rest of the page is the summary and list of characters of the Phoenician Women, not transcribed here."),
]

# where Coleridge's English is cut when a page ends inside one of his numbered portions (chosen by reading Greek and English at the break)
CUTS = {
    "23": "what requital she is finding", "158": "Zeus will judge", "201": "but why tune they",
    "236": "For divorce is discreditable", "306": "Be that as it may", "373": "by banishing me from the land",
    "406": "sprung, as thou art", "452": "Cease not to call Jason", "487": "even by his own children’s hand",
    "521": "when quarrels arise", "556": "’tis not because I am smitten", "626": "thou shalt have such a marriage",
    "744": "if I have some pretext", "779": "and add ", "873": "and railed upon me thus",
    "909": "for it is but natural", "1026": "or ever I have graced", "1061": "hand my children over",
    "1109": "and walk in virtue’s path", "1147": "but then she veiled her eyes", "1183": "when she with one awful shriek",
    "1219": "and breathed forth his soul", "1298": "if she would avoid", "1332": "traitress to thy sire",
}
# slips of the Perseus transcription, corrected from the 1906 printing (portion, wrong, right)
ENG_FIX = [
    ("45", "no inend to sorrow", "no friend to sorrow"), ("82", "a veiy traitor", "a very traitor"),
    ("305", "Creon, ray position", "Creon, my position"), ("450", "naught to roe", "naught to me"),
    ("555", "desire fot a new", "desire for a new"), ("870", "poor heart 1 why", "poor heart! why"),
]
ABSENT_ENGLISH = ("1121", " who hast wrought an awful deed, transgressing every law;")

ENTRIES = [
    ("1-270-the-nurse-and-the-women-of-corinth", "1", "49r", "Euripides, Medea 1-270: the Nurse, the cries within, and Medea before the women of Corinth",
     "The opening of the Medea: the Nurse tells how Jason has left Medea for the king's daughter, Medea is heard crying in the house, and she comes out to speak to the women of Corinth about the lot of wives.",
     ["nurse", "jason", "corinth", "marriage", "women-of-corinth", "exile"]),
    ("271-625-creon-and-jason", "271", "54r", "Euripides, Medea 271-625: Creon's sentence, the one day's grace, and the quarrel with Jason",
     "Creon banishes Medea but grants her one day; she decides on revenge, the chorus sings that the rivers run backward, and Jason and Medea meet face to face for the first time.",
     ["creon", "jason", "banishment", "revenge", "golden-fleece", "oaths"]),
    ("626-1025-aegeus-and-the-gifts", "626", "59r", "Euripides, Medea 626-1025: Aegeus, the plan, and the poisoned gifts",
     "Aegeus of Athens promises Medea shelter, she lays out her plan, pretends to make peace with Jason, and sends the children to the princess with the robe and the crown.",
     ["aegeus", "athens", "jason", "poisoned-robe", "children", "oaths"]),
    ("1026-1419-the-children-and-the-chariot", "1026", "64v", "Euripides, Medea 1026-1419: the children, the messenger, and the chariot of the Sun",
     "Medea wavers over her children, a messenger tells how the princess and Creon died, the children are killed inside the house, and Medea escapes in the chariot of the Sun.",
     ["children", "messenger", "infanticide", "chariot-of-the-sun", "jason", "creon"]),
]


def num(n):
    return int(re.match(r"\d+", n).group())


def key(n):
    m = re.match(r"(\d+)([a-z]?)", n)
    return (int(m.group(1)), m.group(2))


def letters(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c)).replace("ς", "σ")
    return re.findall(r"[α-ω]{2,}", t)


def esc(t):
    return html.escape(t, quote=False)


def squeeze(t):
    return re.sub(r"\s+", " ", t).strip()


def greek_rows():
    """[(verse, speaker, html, speech index)] in the order of the manuscript."""
    root = ET.parse(SRC / "tlg0006.tlg003.perseus-grc2.xml").getroot()
    rows, dropped = [], []

    def walk(e):
        out = esc(e.text or "")
        for c in e:
            tag = c.tag.replace(TEI, "")
            if tag == "add":                       # words supplied by the editor, not on the page
                dropped.append((e.get("n"), "".join(c.itertext())))
            elif tag == "del":                     # words the editor brackets; they are on the page
                out += "[" + walk(c) + "]"
            elif tag == "sic":
                out += "†" + walk(c) + "†"
            elif tag == "note":
                pass
            else:
                out += walk(c)
            out += esc(c.tail or "")
        return out
    for si, sp in enumerate(root.iter(TEI + "sp")):
        s = sp.find(TEI + "speaker")
        who = squeeze("".join(s.itertext())).rstrip(".") if s is not None else ""
        for l in sp.iter(TEI + "l"):
            n, t = l.get("n"), squeeze(walk(l))
            if not t:
                assert n == "1270a", (n, t)
                continue
            rows.append([n, who, t, si])
    assert [d[0] for d in dropped] == ["144", "752", "1270a"], dropped
    i = [r[0] for r in rows].index("1273")
    assert [r[0] for r in rows[i:i + 4]] == ["1273", "1274", "1271", "1272"]
    rows[i:i + 4] = rows[i + 2:i + 4] + rows[i:i + 2]
    assert [r[0] for r in rows] == sorted((r[0] for r in rows), key=key)
    for r in rows:
        if r[0] == "1121":
            r[2] = f"<em>[{MISSING}]</em>"
    return rows


def english_items():
    """list of ("sp", who) / ("stage", text) / ("l", n, text) in the order of the manuscript."""
    root = ET.parse(SRC / "tlg0006.tlg003.perseus-eng2.xml").getroot()

    def walk(e):
        out = esc(e.text or "")
        for c in e:
            tag = c.tag.replace(TEI, "")
            if tag in ("note", "add"):             # translator's footnotes; words Perseus added to the book
                pass
            elif tag == "del":
                out += "[" + walk(c) + "]"
            elif tag == "q":
                out += ("" if c.get("rend") == "merge" else "“") + walk(c) + "”"
            elif tag == "stage":
                out += "<em>" + walk(c) + "</em>"
            elif tag == "title":
                out += "<em>" + walk(c) + "</em>"
            else:
                out += walk(c)
            out += esc(c.tail or "")
        return out
    items = []

    def go(e):
        for c in e:
            tag = c.tag.replace(TEI, "")
            if tag == "sp":
                s = c.find(TEI + "speaker")
                items.append(["sp", squeeze("".join(s.itertext())) if s is not None else ""])
                go(c)
            elif tag == "l":
                t = squeeze(walk(c))
                if t:
                    items.append(["l", c.get("n"), t])
            elif tag == "stage":
                t = squeeze(walk(c))
                if t:
                    items.append(["stage", t])
            elif tag == "div":
                go(c)
    go(root.find(f".//{TEI}body"))
    # a quotation carried over to the next portion: no closing mark before it
    raw = (SRC / "tlg0006.tlg003.perseus-eng2.xml").read_text()
    merged = re.findall(r'n="(\w+)">\s*<q type="\w+" rend="merge">', raw)
    ls = [i for i, x in enumerate(items) if x[0] == "l"]
    for a, b in zip(ls, ls[1:]):
        if items[b][1] in merged:
            assert items[a][2].endswith("”"), items[a]
            items[a][2] = items[a][2][:-1]
    for n, bad, good in ENG_FIX:
        hit = [x for x in items if x[0] == "l" and x[1] == n and bad in x[2]]
        assert len(hit) == 1, (n, bad)
        hit[0][2] = hit[0][2].replace(bad, good)
    for x in items:                                # Greek capital omicron typed for O
        if x[0] == "l":
            x[2] = x[2].replace("Ο", "O")
            assert not re.search(r"[\u0370-\u03ff]| 1 ", x[2]), x
    n, phrase = ABSENT_ENGLISH
    hit = [x for x in items if x[0] == "l" and x[1] == n]
    assert len(hit) == 1 and hit[0][2].count(phrase) == 1, hit
    hit[0][2] = f"<em>[{MISSING}]</em> <sup>1122</sup>" + hit[0][2].replace(phrase, "")
    # 1271-1274 back to the order of the book and of the page
    out, block = [], []
    i = 0
    sps = [j for j, x in enumerate(items) if x[0] == "sp"] + [len(items)]
    speeches = [items[a:b] for a, b in zip(sps, sps[1:])]
    first = {next((y[1] for y in s if y[0] == "l"), None): s for s in speeches}
    out = items[:sps[0]]
    for s in speeches:
        n = next((y[1] for y in s if y[0] == "l"), None)
        if n is None:
            assert all(y[0] == "sp" for y in s), s
            continue
        if n == "1273":
            continue
        out += s
        if n == "1272":
            out += first["1273"]
    return out


def pages_english(items):
    starts = [p[1] for p in PAGES]
    res = {s: [] for s in starts}
    who = None
    note = {}
    pi = 0
    pend = []

    def put(page, w, n, t):
        lst = res[page]
        for s in pend:
            lst.append(["stage", s])
        pend.clear()
        if not lst or lst[-1][0] != "sp" or lst[-1][1] != w or fresh[0]:
            lst.append(["sp", w, []])
        fresh[0] = False
        lst[-1][2].append((n, t))
    fresh = [True]
    for it in items:
        if it[0] == "sp":
            who, fresh[0] = it[1], True
        elif it[0] == "stage":
            if it[1].startswith("<"):
                pend.append(it[1])
            else:
                pend.append(f"<em>{it[1]}</em>")
        else:
            n, t = it[1], it[2]
            if t.startswith("<em>") and t.endswith("</em>"):
                pend.append(t)
                continue
            while pi + 1 < len(starts) and key(n) >= key(starts[pi + 1]):
                assert starts[pi + 1] not in CUTS or starts[pi + 1] in used, starts[pi + 1]
                pi += 1
            nxt = next((x[1] for x in items[items.index(it) + 1:] if x[0] == "l"), None)
            while True:
                b = starts[pi + 1] if pi + 1 < len(starts) else None
                if b and key(n) < key(b) and (nxt is None or key(nxt) > key(b)):
                    ph = CUTS[b]
                    assert t.count(ph) == 1, (b, ph, t)
                    k = t.index(ph)
                    put(starts[pi], who, n, t[:k].strip())
                    note[b] = ph
                    used.add(b)
                    n, t = b, t[k:]
                    pi += 1
                    fresh[0] = True
                    continue
                break
            put(starts[pi], who, n, t)
    assert not pend and used == set(CUTS), (pend, set(CUTS) ^ used)
    return res


used = set()


def scan(folio, force):
    dst = SCAN_DIR / f"laur31-10-f{folio}.jpg"
    if force or not dst.exists():
        im = Image.open(SRC / "photos" / f"{folio}.jpg").convert("RGB")
        w, h = im.size
        box = (0, int(.06 * h), int(.86 * w), h) if folio.endswith("r") else (int(.14 * w), int(.06 * h), w, h)
        im = im.crop(box)
        if max(im.size) > 2000:
            im.thumbnail((2000, 2000), Image.LANCZOS)
        im.save(dst, quality=82, optimize=True)
    return f"{KEY}/{dst.name}"


def folio_ids():
    m = json.loads((SRC / "laur31-10-manifest.json").read_text())
    return {c["label"].replace("Carta: ", ""): re.search(r"plutei:(\d+)", c["@id"]).group(1) for c in m["sequences"][0]["canvases"]}


def build(force):
    rows = greek_rows()
    idx = {r[0]: i for i, r in enumerate(rows)}
    items = english_items()
    eng = pages_english(items)
    ids = folio_ids()
    secs, plain = [], []
    for pi, (f, a, b, fw, lw, extra) in enumerate(PAGES):
        start = "96" if a == "96" else a
        i0 = idx[start]
        i1 = idx[PAGES[pi + 1][1]] - 1 if pi + 1 < len(PAGES) else len(rows) - 1
        assert key(rows[i1][0]) <= key(b) and (b == "982" or rows[i1][0] == b), (f, b, rows[i1][0])
        for wds, k in ((fw, i0), (lw, i1)):
            have = set(w for j in range(max(0, k - 1), min(len(rows), k + 2)) for w in letters(re.sub("<[^>]+>", "", rows[j][2])))
            got = letters(wds)
            hit = sum(w in have for w in got)
            assert hit >= .6 * len(got), (f, wds, rows[k])
        blocks, prev = [], None
        for r in rows[i0:i1 + 1]:
            if r[3] != prev:
                blocks.append(([f"<em>{esc(r[1])}</em>"] if r[1] else []))
                prev = r[3]
            blocks[-1].append(f"<sup>{r[0]}</sup>{r[2]}")
        greek = "\n".join("<p>" + "<br>\n".join(x) + "</p>" for x in blocks)
        eh = []
        for e in eng[a]:
            if e[0] == "stage":
                eh.append(f"<p>{e[1]}</p>")
            else:
                body = " ".join(f"<sup>{n}</sup>{t}" for n, t in e[2])
                eh.append("<p>" + (f"<strong>{esc(e[1])}.</strong> " if e[1] else "") + body + "</p>")
        eh = "\n".join(eh)
        plain.append(f"[fol. {f}: {a}-{b}]\n" + re.sub("<[^>]+>", "", eh))
        note = (f"Laur. Plut. 31.10 fol. {f}: Medea {a}-{b}, from ‹{fw}› in the first verse line of the page to ‹{lw}› in the last. "
                "Checked on enlarged crops of the photograph: the first and last verses, and the opening words of every written line between them; the words are quoted as the page has them, with abbreviations written out.")
        if extra:
            note += " " + extra
        if a in CUTS:
            note += f" The page begins inside one of Coleridge's sentences or paragraphs; his English is cut at the clause nearest the break and begins at ‹{CUTS[a].strip()}›."
        secs.append({"section": f"{a}-{b}", "original_ref": f"Euripides, Medea {a}-{b}; Laur. Plut. 31.10, fol. {f}",
                     "original_text": greek, "text": eh, "scan_pages": [scan(f, force)], "scan_note": note, "_f": f, "_a": a})
    (SRC / "coleridge1906-medea-cut.txt").write_text("\n\n".join(plain))
    texts = []
    for ei, (suf, a, lastf, title, desc, themes) in enumerate(ENTRIES):
        i0 = [s["_a"] for s in secs].index(a)
        i1 = [s["_f"] for s in secs].index(lastf)
        part = secs[i0:i1 + 1]
        f0, f1 = part[0]["_f"], part[-1]["_f"]
        slug = PREFIX + suf
        source = (f"Florence, Laur. Plut. 31.10 fol. {f0}-{f1} (Teca digitale BML) + Murray's Greek (Oxford 1902, Perseus) + "
                  "Coleridge's English (Bell 1906, Perseus)")
        intro = (f"<p>{esc(desc)}</p>"
                 "<p>Euripides put the Medea on in Athens in 431 BCE. It is shown here whole, lines 1-1419, in four parts, on a paper manuscript of the 14th century, "
                 "Plut. 31.10 in the Laurentian Library in Florence, which holds plays of Euripides and Sophocles. The Medea fills fol. 46r-64v. "
                 f"This part is on fol. {f0}-{f1}.</p>"
                 "<p>Each section is one page of the manuscript and has the photograph of that page. The scribe writes with many abbreviations and, in the songs, often "
                 "puts two verses on one line. The Greek printed beside the page is Gilbert Murray's edition, not a transcription: the words of the manuscript sometimes differ. "
                 "Square brackets mark verses Murray thought were not by Euripides; they are on the page. Daggers mark words he thought corrupt.</p>"
                 "<p>One verse, 1121, is not in this manuscript and is marked as missing in both columns. A few words that Murray added by conjecture (in 144 and 752, and a cry after 1270) "
                 "are not on the pages and are left out.</p>")
        pages = [s["scan_pages"][0] for s in part]
        entry = {
            "id": slug, "slug": slug, "title": title, "language": "Greek / English", "source": source,
            "description": f"{desc} Page by page on the 14th-century manuscript Laur. Plut. 31.10, fol. {f0}-{f1}.",
            "introduction": intro,
            "translator_notes": [
                "Coleridge's English is prose. The small numbers in it are the verse numbers of the Perseus text; each marks the verse where a portion of the prose begins. Where a page of the manuscript ends inside a portion, the English is cut at the nearest clause and numbered with the first verse of the new page.",
                "Coleridge translated a slightly different Greek text from Murray's, so a few phrases render other readings.",
                "His footnotes are left out. Square brackets in the English are his.",
                "Six printing slips of the digital English text were corrected from the 1906 book.",
            ],
            "translation": [{k: v for k, v in s.items() if not k.startswith("_")} for s in part],
            "verification": {
                "scan_source": "Biblioteca Medicea Laurenziana, Teca digitale, Plut. 31.10: " + ", ".join(f"fol. {s['_f']} {VIEW}{ids[s['_f']]}" for s in part),
                "scan_license": ("Biblioteca Medicea Laurenziana, Teca digitale (record: 'Diritti di accesso: Pubblico'; no reuse licence is stated); su concessione del Ministero della Cultura; "
                                 "reproduced for non-commercial study with credit"),
                "scan_manuscript": "Florence, Biblioteca Medicea Laurenziana, Plut. 31.10; paper, 265 leaves, 14th century (library dating 1301-1400); Euripides and Sophocles",
                "scan_mapping": ("Direct visual check of every page: first and last verse and the opening words of each written line, read on enlarged crops of the photographs and compared with the "
                                 "edition; leaf numbers from the labels of the library's IIIF manifest and the pencil numbers on the pages"),
                "scan_mapping_urls": [MANIFEST],
                "scan_local_paths": pages,
                "original_text_source": f"Gilbert Murray, Euripidis Fabulae, vol. I (Oxford: Clarendon Press, 1902), Perseus Digital Library tlg0006.tlg003.perseus-grc2, {GRC_URL}",
                "original_text_license": "edition public domain (1902); Perseus digital text CC BY-SA 4.0",
                "translation_source": (f"Edward P. Coleridge, The Plays of Euripides, vol. I (London: George Bell and Sons, 1906), pp. 33-72; Perseus Digital Library tlg0006.tlg003.perseus-eng2, {ENG_URL}; "
                                       f"compared with the archive.org scan of the 1906 printing, {COL_URL}"),
                "translation_license": "public domain in the US (published 1906); Perseus digital text CC BY-SA 4.0",
                "translator": "Edward P. Coleridge (1906)", "verified_date": VERIFIED,
            },
        }
        (PUB / f"{slug}.json").write_text(json.dumps(entry, ensure_ascii=False, indent=2))
        texts.append({
            "id": slug, "slug": slug, "order": ei + 1, "title": title, "author_id": "euripides", "language": "Greek", "era": "Classical",
            "tradition": "greek", "category": "literature", "date_approx": "431 BCE (first performance); manuscript 14th century", "century": -5,
            "source": source, "description": entry["description"], "themes": ["euripides", "medea"] + themes + ["tragedy", "greek", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": p, "caption": f"Laur. Plut. 31.10 fol. {s['_f']}"} for p, s in zip(pages, part)]}})
        print(slug, len(part), "sections")
    assert sum(len(json.loads((PUB / f"{t['slug']}.json").read_text())["translation"]) for t in texts) == len(PAGES)
    COLL.write_text(json.dumps({"collection": {
        "key": KEY, "prefix": PREFIX, "label": "Euripides: Medea", "group": "Greece", "date_sort": -431,
        "author_name": "Euripides (c. 480-406 BCE); Laurentian manuscript of the 14th century",
        "source_url": VIEW + "1416831", "critical_edition": "Murray, Euripidis Fabulae I (Oxford 1902), via Perseus",
        "translator_name": "E. P. Coleridge (Bell, 1906)", "original_lang_label": "Greek · Murray", "original_lang_code": "grc", "edition_label": "",
        "search_terms": "euripides medea jason creon corinth aegeus golden fleece argo colchis nurse princess glauce children infanticide revenge chariot sun helios tragedy laurentianus laurentian murray coleridge",
        "description": "Euripides' Medea (lines 1-1419) in four parts, page by page on a 14th-century manuscript in the Laurentian Library, with Murray's Greek and Coleridge's English prose."},
        "texts": texts}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="re-make the page images")
    a = ap.parse_args()
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    build(a.force)
