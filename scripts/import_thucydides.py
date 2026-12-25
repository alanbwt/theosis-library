#!/usr/bin/env python3
"""
import_thucydides.py - Thucydides, History of the Peloponnesian War, page by page on the oldest manuscript of
the complete work: Florence, Biblioteca Medicea Laurenziana, Plut. 69.2 (codex C of the editors, 10th century,
27 lines a page in the main hand).

One entry per group of chapters (GROUPS). One section per chapter; where a page turns inside a chapter the
chapter is divided there, between two of its numbered sections, and each part is linked to the page or pages
that carry it. Only the units listed in page_map.json "complete_units" are built, and each of them must be
covered page by page or the importer stops.

Chain of evidence
  1. SCAN     Biblioteca Medicea Laurenziana, Teca digitale, IIIF manifest
              https://cdm21059.contentdm.oclc.org/iiif/2/plutei:1364710/manifest.json (Segnatura Plut.69.2,
              access "Pubblico"; cached in data/sources/thucydides/). The record was found through the
              library's open IIIF collection listing (https://cdm21059.contentdm.oclc.org/iiif/plutei/manifest.json);
              the library's web pages and query service answer automated requests with a bot check and were
              not used. One JPEG per page, long side 2,000 px, quality 82.
  2. MAPPING  data/sources/thucydides/page_map.json. For every page the words at the head ("b") and at the
              foot ("e") of the written column were read on the photograph (strips of the first and last two
              lines cut from the page image at 3,200 px height) and are located here in the Greek by edit
              distance (align). Every page must begin exactly where the page before it ends (locate_pages
              stops otherwise), so each letter of a unit is assigned to a page. "marks" record where a unit
              begins or ends inside a page (line number and words, read on the image). Never placed by text
              length.
  3. GREEK    Henry Stuart Jones, Thucydidis Historiae (Oxford Classical Texts, first published 1900-1901),
              Perseus canonical-greekLit tlg0003.tlg001.perseus-grc2 (CC BY-SA 4.0). The file's header names
              the Oxford edition with the dates 1910 and 1942 (reprint) and links to the archive.org scans
              historiaerecogno01thucuoft / historiaerecogno02thucuoft (printing dated [1910?-11?], not in
              copyright). Square brackets are Jones's: words he deletes, which the manuscripts carry. Angle
              brackets (his supplements) and words seen to be absent from the page are taken out of both
              columns (ABSENT, SUPPLEMENTS) and named in the scan notes (spec rule 21).
  4. ENGLISH  Richard Crawley, The History of the Peloponnesian War (London, 1874), in the Everyman's Library
              printing (J. M. Dent, 1910; Perseus cites the 1914 reprint, archive.org pelocrawleyr00thucuoft),
              Perseus tlg0003.tlg001.perseus-eng6 (CC BY-SA 4.0), which divides it by book, chapter and section
              like the Greek. Public domain (first published 1874). Compared word by word with the OCR of
              the Dent printing (data/sources/thucydides/crawley_dent_djvu.txt, 40,718 words): the file differs
              only in American spelling and in a few slips of the pen; the printed spelling and wording are put
              back here (SPELLING, PRINTED). Crawley's footnotes are left out. In the Melian dialogue the speaker
              names Crawley prints (Athenians, Melians) are shown where the Greek edition prints its own.

Usage:
    python3 scripts/import_thucydides.py [--cache DIR]
        DIR: page images already fetched from the same IIIF service, named <folio>.jpg (e.g. 97r.jpg)
"""

import argparse
import html
import io
import json
import re
import statistics
import time
import unicodedata
import urllib.request
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
KEY = "thucydides"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()
TEI = "{http://www.tei-c.org/ns/1.0}"
UA = "TheosisLibrary/1.0 (non-commercial research; +https://theosislibrary.com)"

GREEK_FILE = "tlg0003.tlg001.perseus-grc2.xml"
ENG_FILE = "tlg0003.tlg001.perseus-eng6.xml"
PERSEUS_RAW = "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0003/tlg001/"
PERSEUS_GRC = "https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0003/tlg001/" + GREEK_FILE
PERSEUS_ENG = "https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0003/tlg001/" + ENG_FILE
MANIFEST = "https://cdm21059.contentdm.oclc.org/iiif/2/plutei:1364710/manifest.json"
MANIFEST_FILE = "laur-plut69.2-manifest.json"
IIIF_LIST = "https://cdm21059.contentdm.oclc.org/iiif/plutei/manifest.json"
RECORD = "https://tecabml.contentdm.oclc.org/digital/collection/plutei/id/1364710"
JONES_SCANS = "https://archive.org/details/historiaerecogno01thucuoft, https://archive.org/details/historiaerecogno02thucuoft"
CRAWLEY_SCAN = "https://archive.org/details/pelocrawleyr00thucuoft"
MS = "Laur. Plut. 69.2"
MS_LONG = ("Florence, Biblioteca Medicea Laurenziana, Plut. 69.2 (parchment, 260 x 330 mm, 512 leaves numbered 2-513, "
           "library dating 901-1000), Thucydides, History of the Peloponnesian War (codex C of the editors)")
BML_LICENSE = ("Biblioteca Medicea Laurenziana, Teca digitale (access 'Pubblico'); su concessione del Ministero della "
               "Cultura; reproduced for non-commercial study with credit")
FOLIOS = [f"{n}{s}" for n in range(2, 514) for s in "rv"]
LONG_SIDE = 2000
JPEG_QUALITY = 82


# ---------------------------------------------------------------- entries (chapter groups), in the work's order

GROUPS = [
    # unit, book, first chapter, last chapter, slug, title, description
    ("book-1", 1, 1, 11, "early-greece-to-the-trojan-war", "The opening; early Greece down to the Trojan War",
     "Thucydides names his subject and says why this war was greater than any before it, then looks back at early Greece: the migrations, the name of the Hellenes, Minos and the first navy, piracy, and the scale of Agamemnon's expedition against Troy."),
    ("book-1", 1, 12, 19, "after-troy-tyrants-navies-sparta-and-athens", "After Troy: colonies, tyrants, navies, Sparta and Athens",
     "The unsettled years after the Trojan War, the colonies, the first tyrants and the first fleets, why the early powers stayed small, how Sparta put down the tyrants, and how Greece came to be divided between Sparta and Athens after the Persian wars."),
    ("book-1", 1, 20, 23, "his-method-and-the-causes-of-the-war", "His method; the greatness and the causes of the war",
     "How carelessly people accept what they hear, how Thucydides wrote the speeches and established the events, his claim to have written a possession for all time, the sufferings this war brought, and what he holds to be its truest cause: the growth of Athenian power and the fear it raised at Sparta."),
    ("book-1", 1, 24, 31, "epidamnus-corcyra-and-corinth", "Epidamnus: the quarrel of Corcyra and Corinth",
     "Civil strife at Epidamnus draws in Corinth and Corcyra; Corcyra wins the first sea battle and takes Epidamnus, Corinth spends two years building a fleet, and both sides send envoys to Athens."),
    ("book-1", 1, 32, 43, "the-corcyraeans-and-corinthians-speak-at-athens", "The Corcyraeans and the Corinthians speak at Athens",
     "The two speeches before the Athenian assembly: the Corcyraeans ask for an alliance and offer their fleet; the Corinthians answer that Athens has no right to receive them and should remember what Corinth has done for her."),
    ("book-1", 1, 44, 55, "the-alliance-with-corcyra-and-the-battle-of-sybota", "The alliance with Corcyra and the battle of Sybota",
     "Athens makes a defensive alliance with Corcyra and sends ten ships; the sea battle off Sybota between Corinth and Corcyra, the arrival of twenty more Athenian ships, and the first ground of complaint Corinth had against Athens."),
    ("book-1", 1, 56, 66, "the-revolt-of-potidaea", "The revolt of Potidaea",
     "Athens orders Potidaea, a Corinthian colony and her own tributary, to pull down its wall; Potidaea revolts with Perdiccas and the Chalcidians, Corinth sends Aristeus, and the Athenians win a battle and wall the city in."),
    ("book-1", 1, 67, 78, "the-congress-at-sparta-corinthians-and-athenians", "The congress at Sparta: the Corinthians and the Athenians speak",
     "The allies bring their complaints to Sparta. The Corinthians contrast Athenian restlessness with Spartan slowness; Athenian envoys who happen to be present defend their empire as won through fear, honour and interest."),
    ("book-1", 1, 79, 88, "archidamus-sthenelaidas-and-the-vote", "Archidamus and Sthenelaidas; Sparta votes that the treaty is broken",
     "King Archidamus advises delay and preparation, the ephor Sthenelaidas calls for war in a few blunt words, and the Spartan assembly votes that the Athenians have broken the treaty, out of fear, Thucydides says, of the growth of Athenian power."),
    ("book-1", 1, 89, 96, "the-fifty-years-the-walls-and-the-delian-league", "The Fifty Years (1): the walls of Athens and the Delian League",
     "How Athens grew after the Persian wars: Themistocles and the rebuilding of the walls, the Piraeus, the recall of Pausanias, and the allies' turn to Athens, with the first assessment of tribute and the treasury at Delos."),
    ("book-1", 1, 97, 108, "the-fifty-years-league-to-empire", "The Fifty Years (2): from league to empire; Egypt, Tanagra and Oenophyta",
     "Naxos, the Eurymedon, the revolt of Thasos, the earthquake at Sparta and the helots on Ithome, the breach with Sparta, the Egyptian expedition, the war with Corinth and Aegina, the Long Walls, and the battles of Tanagra and Oenophyta."),
    ("book-1", 1, 109, 118, "the-fifty-years-egypt-the-peace-and-samos", "The Fifty Years (3): the disaster in Egypt, the Thirty Years' Peace and Samos",
     "The destruction of the Athenian force in Egypt, the five years' truce, Cimon's last campaign, Coronea, the revolt of Euboea and Megara, the Thirty Years' Peace, the revolt of Samos, and the Spartans' question to Delphi."),
    ("book-1", 1, 119, 125, "the-allies-vote-for-war", "The allies vote for war: the second speech of the Corinthians",
     "At a second congress the Corinthians urge the Peloponnesian allies to vote for war and say how it can be won; the majority votes for war and preparations begin."),
    ("book-1", 1, 126, 138, "cylon-pausanias-and-themistocles", "Demands and counter-demands: Cylon, Pausanias and Themistocles",
     "Each side tells the other to drive out a curse. Thucydides tells the stories behind them: Cylon's attempt on the Acropolis, the treason and death of the Spartan regent Pausanias, and the flight of Themistocles to the Persian king."),
    ("book-1", 1, 139, 146, "the-last-embassies-and-pericles-first-speech", "The last embassies and the first speech of Pericles",
     "The final Spartan demands, among them the repeal of the Megarian decree, and the speech in which Pericles advises the Athenians to yield nothing and sets out how the war should be fought."),
    ("funeral-oration-and-plague", 2, 34, 46, "the-funeral-oration-of-pericles", "The Funeral Oration of Pericles",
     "At the public burial of the first Athenians killed in the war, Pericles praises the city they died for: its constitution, its openness, its love of beauty and of wisdom, Athens as the school of Greece."),
    ("funeral-oration-and-plague", 2, 47, 54, "the-plague-at-athens", "The plague at Athens",
     "In the second summer of the war a plague breaks out in Athens. Thucydides, who had the disease himself, describes its symptoms, the despair and the lawlessness it caused, and the oracle people then remembered."),
    ("melian-dialogue", 5, 84, 116, "the-melian-dialogue", "The Melian Dialogue and the fall of Melos",
     "In 416 BCE the Athenians land on neutral Melos. Their envoys and the Melian councillors argue over justice, advantage and hope; the Melians refuse to submit, and after a siege the men are put to death and the women and children enslaved."),
]

UNIT_LABEL = {
    "book-1": "Book 1 (the opening, the method, and the causes of the war)",
    "funeral-oration-and-plague": "Book 2, chapters 34-54 (the Funeral Oration of Pericles and the plague)",
    "melian-dialogue": "Book 5, chapters 84-116 (the Melian Dialogue)",
}

BOOK_INTRO = {
    1: "Book 1 opens with Thucydides' account of early Greece and of his own method, then tells how the war came about: the quarrels over Epidamnus, Corcyra and Potidaea, the debates at Sparta, the growth of Athenian power in the fifty years after the Persian wars, and the last exchanges of demands before the fighting began.",
    2: "Book 2 covers the first three years of the war (431-428 BCE): the Theban attack on Plataea, the Peloponnesian invasions of Attica, the funeral speech of Pericles, the plague, the death of Pericles, the siege of Plataea and Phormio's victories at sea.",
    5: "Book 5 runs from the deaths of Cleon and Brasidas at Amphipolis and the Peace of Nicias (421 BCE) through the uneasy years of alliances and the battle of Mantinea to the Athenian expedition against Melos in 416 BCE, with which the book ends.",
}

# Words the photographed page does not have although the edition prints them (spec rule 21), each read on the
# image: (book, chapter, section, Greek as printed, Greek shown, English as printed, English shown, note).
ABSENT = [
    (2, "47", "2", "ὁ Ζευξιδάμου Λακεδαιμονίων", "ὁ Λακεδαιμονίων",
     "Archidamus, son of Zeuxidamus, king", "Archidamus, king",
     "In 2.47.2 the manuscript has ἀρχίδαμος ὁ λακεδαιμονίων βασιλεύς (last two lines of fol. 104r, read on the image), "
     "without the word Ζευξιδάμου that the edition prints after ὁ; that word and Crawley's \"son of Zeuxidamus,\" are left out here."),
    (1, "1", "1", "ξυνιστάμενον πρὸς ἑκατέρους,", "ξυνιστάμενον,",
     "taking sides in the quarrel;", "taking sides;",
     "In 1.1.1 the manuscript has συνιστάμενον τὸ μὲν εὐθύς (line 8 of fol. 2r, read on the image), without the words πρὸς ἑκατέρους "
     "that the edition prints between them; they and Crawley's \"in the quarrel\" are left out here."),
    (1, "9", "2", "ἔτι μείζω ξυνενεχθῆναι", "ἔτι […] ξυνενεχθῆναι",
     "fortune saw fit materially to increase in the hands", "fortune saw fit […] in the hands",
     "In 1.9.2 the manuscript has τοῖς ἐκγόνοις ἔτι ξυνενεχθῆναι (line 5 of fol. 5r, read on the image), without the word μείζω that the "
     "edition prints; it and Crawley's \"materially to increase\" are replaced by […] here."),
    (1, "76", "2", "ὑπὸ τῶν μεγίστων", "ὑπὸ τῶν μεγίστων",
     "three of the strongest motives", "the strongest motives",
     "Crawley's \"three of\" translates that supplement and is left out too."),
    (1, "126", "6", "ἀλλ’ θύματα", "ἀλλὰ θύματα", None, None,
     "The manuscript writes ἀλλὰ θύματα in full (line 1 of fol. 65r), and so does the Greek here."),
    (1, "100", "1", "ἐν Παμφυλίᾳ", "ἐν Παμφυλίᾳ", None, None,
     "The words \"in Pamphylia\" are in the Perseus file of Crawley but not in the Dent printing; they are kept, since the Greek has them."),
    (2, "51", "5", "ὑπὸ τοῦ πολλοῦ κακοῦ νικώμενοι.", "ὑπὸ τοῦ πολλοῦ […].",
     "by the moans of the dying, and succumbed to the force of the disaster.", "by the moans of the dying […].",
     "In 2.51.5 the manuscript has ἐξέκαμνον ὑπὸ τοῦ πολλοῦ and goes on with ἐπὶ πλέον δ’ ὅμως (fol. 107r, read on the image), without the "
     "words κακοῦ νικώμενοι that the edition prints; they and Crawley's \"and succumbed to the force of the disaster\" are replaced by […] here."),
    (5, "84", "2", "δῃοῦντες τὴν γῆν, ἐς πόλεμον φανερὸν κατέστησαν.", "δῃοῦντες τὴν γῆν […].",
     "plundering their territory, assumed an attitude of open hostility.", "plundering their territory […].",
     "The scribe passed from the first τὴν γῆν to the second: line 7 of fol. 331v has δηοῦντες τὴν γῆν τῇ παρασκευῇ ταύτῃ (read on the "
     "image), without the words ἐς πόλεμον φανερὸν κατέστησαν. στρατοπεδευσάμενοι οὖν ἐς τὴν γῆν αὐτῶν that the edition prints in 5.84.2-3; "
     "they and Crawley's words for them (on the open hostility and on \"encamping in their territory\") are replaced by […] here."),
    (5, "84", "3", "στρατοπεδευσάμενοι οὖν ἐς τὴν γῆν αὐτῶν τῇ παρασκευῇ", "[…] τῇ παρασκευῇ",
     "the generals, encamping in their territory with", "the generals, […] with", None),
    (5, "111", "5", "τε καὶ μὴ κατορθώσασαν", "τε καὶ […] κατορθώσασαν",
     "depends its prosperity or ruin.", "depends its prosperity […].",
     "In 5.111.5 the manuscript has τυχοῦσάν τε καὶ κατορθώσασαν (lines 11-12 of fol. 336v, read on the image), without the word μὴ that the "
     "edition prints; it and Crawley's \"or ruin\" are replaced by […] here."),
]

# Small words the edition prints and the page does not have, seen on the image; the English does not show them.
# (book, chapter, section, Greek as printed, Greek shown, the word, fol.)
SMALL = [
    (1, "12", "3", "τὴν νῦν μὲν Βοιωτίαν", "τὴν νῦν Βοιωτίαν", "μὲν", "6v"),
    (1, "39", "1", "τά τε ἔργα", "τὰ ἔργα", "τε", "21r"),
    (1, "48", "2", "τὰς τῶν Κερκυραίων", "τὰς Κερκυραίων", "τῶν", "24v"),
    (1, "49", "6", "ταύτῃ μὲν οὖν οἱ", "ταύτῃ μὲν οἱ", "οὖν", "25r"),
    (1, "57", "2", "φανερῶς ἤδη διάφοροι", "φανερῶς διάφοροι", "ἤδη", "28v"),
    (1, "58", "1", "πέμψαντες μὲν καὶ", "πέμψαντες καὶ", "μὲν", "29v"),
    (1, "63", "1", "ὡς ἐς ἐλάχιστον", "ὡς ἐλάχιστον", "ἐς", "31v"),
    (1, "73", "4", "ἀδυνάτων ἂν ὄντων", "ἀδυνάτων ὄντων", "ἂν", "37v"),
    (1, "87", "6", "ἐν τῷ τετάρτῳ", "ἐν τετάρτῳ", "τῷ", "45r"),
    (1, "93", "1", "τρόπῳ οἱ Ἀθηναῖοι", "τρόπῳ Ἀθηναῖοι", "οἱ", "47v"),
    (5, "84", "1", "Χίαις δὲ ἕξ", "Χίαις ἕξ", "δὲ", "331r"),
]

# The Perseus file of Crawley respells him in the American way; the Dent printing it was made from does not.
SPELLING = [(re.compile(a), b) for a, b in [
    (r"\b([Hh]on|[Dd]ishon|[Nn]eighb|[Vv]al|[Ee]ndeav|[Hh]arb|[Ff]av|[Uu]nfav|[Aa]rd|[Bb]ehavi|[Vv]ig|[Ll]ab|[Rr]um|[Cc]ol)or"
     r"(?=(?:s|ed|ing|able|ably|hood|ite|ites)?\b)", r"\1our"),
    (r"(?i)(aggrand|natural|colon|patron|character|recogn|revolution|ostrac|critic|real)iz(?=e|i)", r"\1is"),
    (r"\bcenter\b", "centre"), (r"\b([Ww])illful", r"\1ilful"), (r"\bconnections\b", "connexions"), (r"\bforever\b", "for ever"),
]]

# Slips of the Perseus file, put right from the Dent printing: (book, chapter, section, file, printed)
PRINTED = [
    (1, "23", "2", "strife of action", "strife of faction"),
    (1, "33", "3", "imagine that the war", "imagine that that war"),
    (1, "45", "2", "Porteas", "Proteas"),
    (1, "144", "2", "that we allow Megara", "that we will allow Megara"),
    (1, "144", "2", "Lacedaemonian interest,", "Lacedaemonian interests,"),
    (1, "146", "1", "the changes and differences", "the charges and differences"),
    (2, "34", "5", "the most beautiful suburb", "the Beautiful suburb"),
    (2, "41", "5", "well may well every", "well may every"),
    (2, "43", "1", "unaltering", "unfaltering"),
    (2, "43", "2", "shall fall for", "shall call for"),
    (2, "46", "1", "in words, at least", "in word, at least"),
    (2, "46", "1", "and I for the rest", "and for the rest"),
]

# Speaker names in the Melian dialogue. The Greek edition prints ΑΘ. / ΜΗΛ. before each speech of 5.87-111;
# Crawley's printed text has "Athenians." / "Melians." at the same places (Perseus keeps them only as the
# attribute said/@who). The manuscript marks each change of speaker with a double point in the line and writes
# ἀθηναῖοι / μήλιοι in the margin (read on fol. 333r).
SPEAKER_EN = {"Athenian envoys": "Athenians.", "Melian commissioners": "Melians."}


# ---------------------------------------------------------------- sources

_last = [0.0]


def fetch(url, tries=5, minimum=200):
    """GET with the project User-Agent, at least 1.3 s between requests. A 403 or 429 is not retried."""
    err = None
    for k in range(tries):
        wait = 1.3 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=240) as r:
                data = r.read()
            _last[0] = time.time()
            if len(data) >= minimum:
                return data
            err = f"short answer ({len(data)} bytes)"
        except urllib.error.HTTPError as e:
            _last[0] = time.time()
            if e.code in (401, 403, 429):
                raise RuntimeError(f"{url}: HTTP {e.code}; not retried (spec rule 19)") from e
            err = e
        except Exception as e:  # noqa: BLE001 (the library's server answers 502/503 now and then)
            _last[0] = time.time()
            err = e
        time.sleep(5 * (k + 1))
    raise RuntimeError(f"could not fetch {url}: {err}")


def cached(name, url):
    p = SRC / name
    if not p.exists() or p.stat().st_size < 1000:
        SRC.mkdir(parents=True, exist_ok=True)
        p.write_bytes(fetch(url, minimum=1000))
    return p


def tei_text(el):
    """Text of a TEI section. Notes, bibliographic references and speaker names are left out; verse lines
    (<l>) are set off by line breaks (marked with a pilcrow here)."""
    out = []

    def walk(e, top=False):
        tag = e.tag.replace(TEI, "")
        if tag in ("note", "bibl", "speaker", "head"):
            if not top:
                out.append(e.tail or "")
            return
        if tag == "l":
            out.append("¶")
        out.append(e.text or "")
        for c in e:
            walk(c)
        if tag == "l":
            out.append("¶")
        if not top:
            out.append(e.tail or "")

    walk(el, True)
    t = re.sub(r"\s+", " ", "".join(out))
    t = re.sub(r"\s+([,.;:·?!])", r"\1", t)
    t = re.sub(r"\s*¶[\s¶]*", "¶", t).strip("¶ ")
    return t.replace("¶", "\n")


def read_sections(fname):
    """[(book, chapter, section, text, extra)] in order; extra = speaker name (Greek) or said/@who (English)."""
    root = ET.parse(cached(fname, PERSEUS_RAW + fname)).getroot()
    out = []
    for b in root.iter(f"{TEI}div"):
        if (b.get("subtype") or "").lower() != "book":
            continue
        book = int(b.get("n"))
        for c in b.iter(f"{TEI}div"):
            if (c.get("subtype") or "").lower() != "chapter":
                continue
            for s in c.iter(f"{TEI}div"):
                if (s.get("subtype") or "").lower() != "section":
                    continue
                sp = s.find(f".//{TEI}speaker")
                said = s.find(f".//{TEI}said")
                extra = (sp.text or "").strip() if sp is not None else (said.get("who") if said is not None else None)
                out.append((book, c.get("n"), s.get("n"), tei_text(s), extra))
    return out


SUPPLEMENT = re.compile(r"\s*〈[^〈〉]*〉")


def greek_sections():
    """Jones's text with the rule-21 changes applied. Returns (sections, notes): notes[(book, ch, sec)] lists
    what was taken out of that section and why."""
    secs, notes = [], {}
    for book, ch, sec, t, label in read_sections(GREEK_FILE):
        for m in SUPPLEMENT.finditer(t):
            tail = "" if any(a[:3] == (book, ch, sec) and a[5] for a in ABSENT) else " (Crawley's English, made from an older text, is unchanged)"
            notes.setdefault((book, ch, sec), []).append(
                f"In {book}.{ch}.{sec} the edition adds {m.group(0).strip()} in angle brackets, a supplement of the editor's "
                f"that the manuscripts lack; it is left out of the Greek here{tail}.")
        t = SUPPLEMENT.sub("", t)
        for ab, ac, as_, g_old, g_new, _, _, note in ABSENT:
            if (ab, ac, as_) == (book, ch, sec):
                assert t.count(g_old) == 1, (book, ch, sec, g_old)
                t = t.replace(g_old, g_new)
                if note:
                    notes.setdefault((book, ch, sec), []).append(note)
        for ab, ac, as_, g_old, g_new, word, fol in SMALL:
            if (ab, ac, as_) == (book, ch, sec):
                assert t.count(g_old) == 1, (book, ch, sec, g_old)
                t = t.replace(g_old, g_new)
                notes.setdefault((book, ch, sec), []).append(
                    f"In {book}.{ch}.{sec} the edition prints {word} where the manuscript (fol. {fol}, read on the image) does not have it; "
                    f"it is left out of the Greek here, and Crawley's English does not show it.")
        secs.append((book, ch, sec, t, label))
    return secs, notes


def english_sections():
    out = {}
    for book, ch, sec, t, who in read_sections(ENG_FILE):
        for ab, ac, as_, _, _, e_old, e_new, _ in ABSENT:
            if (ab, ac, as_) == (book, ch, sec) and e_old:
                assert t.count(e_old) == 1, (book, ch, sec, e_old)
                t = t.replace(e_old, e_new)
        for ab, ac, as_, e_old, e_new in PRINTED:
            if (ab, ac, as_) == (book, ch, sec):
                assert t.count(e_old) == 1, (book, ch, sec, e_old)
                t = t.replace(e_old, e_new)
        for pat, rep in SPELLING:
            t = pat.sub(rep, t)
        out[(book, ch, sec)] = (t, who)
    return out


# ---------------------------------------------------------------- letters and alignment

def strip_char(ch):
    d = unicodedata.normalize("NFD", ch.lower())
    b = d[0] if d else ""
    if b == "ς":
        b = "σ"
    return b if "α" <= b <= "ω" else ""


def linear(secs):
    """Accent-free letters of the whole text, with an index back to (section index, char offset)."""
    S, idx = [], []
    for i, sec in enumerate(secs):
        for j, ch in enumerate(sec[3]):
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


def locate_pages(pm, secs, S, first):
    """Place the words read at the head and foot of every page (page_map.json) in the Greek.
    Returns {folio: (begin, end)} in letter positions; the end of a page is the begin of the next one."""
    pages = pm["pages"]
    key = {(str(b), c, s): i for i, (b, c, s, *_) in enumerate(secs)}
    raw, prev_end, prev_f = {}, None, None
    for f in FOLIOS:
        if f not in pages:
            prev_end = None
            continue
        p = pages[f]
        q = norm_query(p["b"])
        assert len(q) >= 20, (f, "head reading too short")
        follows = prev_end is not None and FOLIOS.index(f) == FOLIOS.index(prev_f) + 1
        if follows:
            lo, hi = prev_end - 300, prev_end + 300 + len(q)
        else:
            assert p.get("near"), f"fol. {f} starts a run of pages and needs 'near'"
            sp = first[key[tuple(p["near"].split("."))]]
            lo, hi = sp - 2500, sp + 4000
        cb, b0, _ = align(q, S, max(0, lo), min(len(S), hi))
        b0 += int(p.get("shift", 0))      # the page opens with words that the edition prints in another order
        assert cb <= max(2, 0.2 * len(q), p.get("head_cost", 0)), (f, "head of page not found in the Greek", cb, len(q))
        if follows:
            assert b0 - prev_end == int(p.get("gap", 0)), (f, "does not begin where the page before it ends", b0 - prev_end)
        q2 = norm_query(p["e"])
        assert len(q2) >= 20, (f, "foot reading too short")
        ce, _, e = align(q2, S, b0 + 150, min(len(S), b0 + 1500))
        assert ce <= max(2, 0.2 * len(q2), p.get("foot_cost", 0)), (f, "foot of page not found in the Greek", ce, len(q2))
        raw[f] = (b0, e)
        prev_end, prev_f = e, f
    return raw


# ---------------------------------------------------------------- images

def services():
    m = json.loads(cached(MANIFEST_FILE, MANIFEST).read_text(encoding="utf-8"))
    out = {}
    for c in m["sequences"][0]["canvases"]:
        if c["label"].startswith("Carta: "):
            out[c["label"][7:]] = c["images"][0]["resource"]["service"]["@id"]
    return out


def scan_name(f):
    return f"laur-plut-69-2-f{f.zfill(4)}.jpg"


def get_scan(f, svc, cache=None):
    """One JPEG per page: long side 2,000 px, quality 82, never enlarged."""
    from PIL import Image
    path = SCAN_DIR / scan_name(f)
    if path.exists() and path.stat().st_size > 50_000:
        return path
    src = Path(cache) / f"{f}.jpg" if cache else None
    if src and src.exists():
        im = Image.open(src).convert("RGB")
    else:
        im = Image.open(io.BytesIO(fetch(f"{svc[f]}/full/!{LONG_SIDE},{LONG_SIDE}/0/default.jpg", minimum=50_000))).convert("RGB")
    if max(im.size) > LONG_SIDE:
        s = LONG_SIDE / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    im.save(path, quality=JPEG_QUALITY, optimize=True)
    return path


# ---------------------------------------------------------------- build

def esc(s):
    return html.escape(s, quote=False)


def clean_quote(words):
    return " ".join(words).strip("‘’“”()[],.·;: ")


def build(cache=None):
    pm = json.loads((SRC / "page_map.json").read_text(encoding="utf-8"))
    units = pm["complete_units"]
    secs, absent_notes = greek_sections()
    eng = english_sections()
    S, idx = linear(secs)
    first = {}
    for k, (i, _) in enumerate(idx):
        first.setdefault(i, k)
    nsec = len(secs)
    L0 = [first[i] for i in range(nsec)]
    L1 = L0[1:] + [len(S)]
    key = {(b, c, s): i for i, (b, c, s, *_) in enumerate(secs)}
    raw = locate_pages(pm, secs, S, first)
    order = [f for f in FOLIOS if f in raw]
    span = {}
    for n, f in enumerate(order):
        nxt = order[n + 1] if n + 1 < len(order) else None
        if nxt and FOLIOS.index(nxt) == FOLIOS.index(f) + 1:
            assert raw[nxt][0] - raw[f][1] == int(pm["pages"][nxt].get("gap", 0))
            span[f] = (raw[f][0], raw[nxt][0])
        else:
            span[f] = raw[f]

    # running text with offsets, for quoting the edition's words at a page break
    starts, pos, parts_txt = [], 0, []
    for sec in secs:
        starts.append(pos)
        t = sec[3].replace("\n", " ")
        parts_txt.append(t + " ")
        pos += len(t) + 1
    GT = "".join(parts_txt)

    def gpos(k):
        i, j = idx[k]
        return starts[i] + j

    def ref(k):
        b, c, s, *_ = secs[idx[min(k, len(idx) - 1)][0]]
        return f"{b}.{c}.{s}"

    def is_letter(ch):
        return bool(strip_char(ch))

    def head_quote(k, n=4):
        """Edition's words from letter k on; a leading hyphen marks a word divided before k."""
        gp = gpos(k)
        mid = gp > 0 and is_letter(GT[gp - 1])
        return ("-" if mid else "") + clean_quote(GT[gp:gp + 160].split()[:n])

    def foot_quote(k, n=4):
        """Edition's words up to (not including) letter position k; a trailing hyphen marks a divided word."""
        gp = gpos(k - 1) + 1
        mid = gp < len(GT) and is_letter(GT[gp])
        return clean_quote(GT[max(0, gp - 160):gp].split()[-n:]) + ("-" if mid else "")

    def pages_of(i):
        return [f for f in order if span[f][0] < L1[i] and L0[i] < span[f][1]]

    # marks: where a unit begins or ends inside a page
    marks = {}
    for m in pm.get("marks", []):
        i = key[tuple([int(m["ref"].split(".")[0])] + m["ref"].split(".")[1:])]
        q = norm_query(m["words"])
        a, b = span[m["folio"]]
        cost, s0, s1 = align(q, S, a, b)
        assert cost <= max(1, 0.15 * len(q)), ("mark", m, cost)
        if m["what"] == "begins":
            assert s0 == L0[i], ("mark does not stand at the start of", m["ref"], s0 - L0[i])
            shown = head_quote(L0[i], 4)
        else:
            assert s1 == L1[i], ("mark does not stand at the end of", m["ref"], s1 - L1[i])
            shown = foot_quote(L1[i], 4)
        marks.setdefault(m["folio"], []).append(dict(m, shown=shown))

    def page_evidence(f):
        a, b = span[f]
        p = pm["pages"][f]
        t = f"fol. {f} begins ‹{head_quote(a)}› ({ref(a)}) and ends ‹{foot_quote(b)}› ({ref(b - 1)})"
        if p.get("lines"):
            t += f", {p['lines']} written lines"
        t += "."
        for m in marks.get(f, []):
            verb = "begins" if m["what"] == "begins" else "ends"
            t += (f" Chapter {m['ref'].rsplit('.', 1)[0]} {verb} in line {m['line']} of the page with the words "
                  f"‹{m['shown']}›.")
        if p.get("note"):
            t += " " + p["note"]
        if f in pm["read_in_full"]:
            t += f" The whole of fol. {f} was read against the edition."
        return t

    svc = services()
    used, rows, stats = [], [], []
    n_sections = 0
    for order_n, (unit, book, c0, c1, slug, title, desc) in enumerate([g for g in GROUPS if g[0] in units], 1):
        chapters = [c for c in dict.fromkeys(c for b, c, *_ in secs if b == book) if c0 <= int(c) <= c1]
        sections, entry_pages = [], []
        for ch in chapters:
            si = [i for i, sec in enumerate(secs) if sec[0] == book and sec[1] == ch]
            parts = []
            for i in si:
                P = pages_of(i)
                assert P, f"{book}.{ch}.{secs[i][2]} is not covered by the page map"
                assert all(FOLIOS.index(b_) == FOLIOS.index(a_) + 1 for a_, b_ in zip(P, P[1:])), (book, ch, P)
                last = parts[-1] if parts else None
                if len(P) == 1:
                    if last and not last["closed"] and last["pages"][-1] == P[0]:
                        last["secs"].append(i)
                    else:
                        parts.append({"secs": [i], "pages": list(P), "closed": False})
                else:
                    on_first = span[P[0]][1] - L0[i]
                    mostly_first = on_first >= (L1[i] - L0[i]) / 2
                    if mostly_first and last and not last["closed"] and last["pages"] == [P[0]]:
                        last["secs"].append(i)
                        last["pages"] = list(P)
                        last["closed"] = True
                    else:
                        parts.append({"secs": [i], "pages": list(P), "closed": mostly_first})
            for part in parts:
                ii, P = part["secs"], part["pages"]
                s_first, s_last = secs[ii[0]][2], secs[ii[-1]][2]
                whole = len(parts) == 1
                sec_id = ch if whole else (f"{ch}.{s_first}" if s_first == s_last else f"{ch}.{s_first}-{s_last}")
                rng = f"{book}.{ch}" if whole else (f"{book}.{ch}.{s_first}" if s_first == s_last else f"{book}.{ch}.{s_first}-{s_last}")
                g_parts, e_parts = [], []
                in_dialogue = False
                for i in ii:
                    b, c, s, t, label = secs[i]
                    et, who = eng[(b, c, s)]
                    assert t.strip() and et.strip(), (b, c, s)
                    lab = f"<sup>{b}.{c}.{s}</sup>"
                    g_label = e_label = ""
                    if label and s == secs[si[0]][2]:      # the edition repeats the name before every section of a speech
                        in_dialogue = True
                        g_label = esc(label) + " "
                        assert who in SPEAKER_EN, (b, c, s, who)
                        e_label = f"<em>{SPEAKER_EN[who]}</em> "
                    g_parts.append(lab + g_label + esc(t).replace("\n", "<br>"))
                    e_parts.append(lab + e_label + esc(et).replace("\n", "<br>"))
                # where the passage stands
                if len(P) == 1:
                    where = f"{MS}, fol. {P[0]}: Thucydides {rng} stands on this page."
                else:
                    i_str = next(i for i in ii if len(pages_of(i)) > 1)
                    b, c, s, *_ = secs[i_str]
                    turn = span[P[0]][1]
                    where = (f"{MS}, fol. {' and '.join(P)}: Thucydides {rng}. Section {b}.{c}.{s} begins on fol. {P[0]} and runs over "
                             f"to fol. {P[1]}; the page turns after ‹{foot_quote(turn, 3)}›, and fol. {P[1]} goes on with "
                             f"‹{head_quote(turn, 3)}›.")
                    if len(P) > 2:
                        where += f" It ends on fol. {P[-1]}."
                    others = [secs[i][2] for i in ii if i != i_str]
                    if others:
                        side = P[0] if ii.index(i_str) > 0 else P[-1]
                        where += f" The other section{'s' if len(others) > 1 else ''} of this part ({', '.join(f'{book}.{ch}.{x}' for x in others)}) stand{'' if len(others) > 1 else 's'} on fol. {side}."
                note = (where + " Checked on the image (the words at the head and foot of each page were read on the photograph "
                        "and found in the Greek; each page begins where the page before it ends): "
                        + " ".join(page_evidence(f) for f in P))
                for i in ii:
                    for extra in absent_notes.get(secs[i][:3], []):
                        note += " " + extra
                if in_dialogue:
                    note += (" The speaker's name before the speech is the edition's (ΑΘ. = Athenians, ΜΗΛ. = Melians) and, in the English, "
                             "Crawley's; the manuscript marks each change of speaker with a double point in the line and writes "
                             "ἀθηναῖοι or μήλιοι beside it in the margin (read on fol. 333r).")
                sections.append({
                    "section": sec_id,
                    "original_ref": f"Thucydides {rng}; {MS}, fol. {', '.join(P)}",
                    "original_text": "<p>" + " ".join(g_parts) + "</p>",
                    "text": "<p>" + " ".join(e_parts) + "</p>",
                    "scan_pages": [f"{KEY}/{scan_name(f)}" for f in P],
                    "scan_note": note,
                })
                for f in P:
                    if f not in entry_pages:
                        entry_pages.append(f)
        entry_pages.sort(key=FOLIOS.index)
        for f in entry_pages:
            get_scan(f, svc, cache)
            if f not in used:
                used.append(f)
        n_sections += len(sections)
        tid = f"{PREFIX}{book}-{c0}-{c1}-{slug}"
        full_title = f"Thucydides {book}.{c0}-{c1}: {title}"
        fa, fb = entry_pages[0], entry_pages[-1]
        n_full = sum(f in pm["read_in_full"] for f in entry_pages)
        full_p = (f"All {len(entry_pages)} pages of this entry were also read through against the edition." if n_full == len(entry_pages) else
                  f"{n_full} of the {len(entry_pages)} pages of this entry were also read through against the edition; on the others the letters "
                  "of the edition's text were counted and compared with the neighbouring pages, which should show a lost line but cannot show a lost word.")
        later = [f for f in entry_pages if pm["pages"][f].get("hand") == "later"]
        hand_p = ""
        if later:
            hand_p = ("<p>" + esc(pm["later_hand_note"]) + (f" In this entry that is fol. {later[0]} to {later[-1]}." if len(later) > 1
                                                           else f" In this entry that is fol. {later[0]}.") + "</p>")
        intro = (
            "<p>Thucydides of Athens (c. 460-c. 400 BCE) wrote the history of the war between the Peloponnesians and the Athenians "
            "(431-404 BCE). He lived through it, held a command in it, and spent twenty years in exile after losing Amphipolis. His "
            "account breaks off in the year 411; later readers divided it into eight books. " + esc(BOOK_INTRO[book]) + "</p>"
            f"<p>This entry holds chapters {book}.{c0}-{c1}: {esc(desc)}</p>"
            f"<p>The photographs are of {esc(MS_LONG)}, the oldest manuscript that has the whole work, from the Teca digitale of the "
            "Biblioteca Medicea Laurenziana. The main hand writes one column of 27 lines to the page. Each section below is a chapter, "
            "or the part of a chapter that stands on one page: where a page turns inside a chapter, the chapter is divided between "
            "two of its numbered sections, and the numbered section in which the page turns is shown with both pages. The words at the "
            "head and at the foot of every page were read on the photograph and found in the Greek, and every page was checked to begin "
            "where the page before it ends; the notes quote those words in the edition's spelling. Readers' notes in the margins are "
            "not part of the text and are not transcribed. " + full_p + "</p>" + hand_p +
            "<p>The Greek is the Oxford text of H. Stuart Jones, from Perseus. It is an edited text, not a transcription of this "
            "manuscript, whose spelling, punctuation and occasional wording differ from it; where the page was seen to lack words that the "
            "edition prints, the note says so. The English is Richard Crawley's translation of 1874, from Perseus, with its section "
            "numbers. Crawley's sentences do not always end where the Greek chapters do, so a clause can stand one chapter before or "
            f"after its Greek.</p><p>These chapters stand on fol. {fa}" + (f" to {fb}" if fb != fa else "") + " of the manuscript.</p>"
        )
        source = (f"Florence, {MS} (10th c.), fol. {fa}-{fb}, via BML Teca digitale (IIIF) + Greek of H. Stuart Jones's Oxford text "
                  "(Perseus) + English of Richard Crawley, 1874 (Perseus)")
        entry = {
            "id": tid, "slug": tid, "title": full_title,
            "language": "Greek (Jones, Oxford text) / English (Crawley 1874)",
            "source": source,
            "description": desc,
            "introduction": intro,
            "translator_notes": [
                "Greek: H. Stuart Jones, Thucydidis Historiae (Oxford Classical Texts), via Perseus (tlg0003.tlg001.perseus-grc2). Square brackets mark words the editor deletes; the manuscripts have them. Words he adds in angle brackets are left out, and each place is named in its note.",
                "English: Richard Crawley, The History of the Peloponnesian War (1874), in the Everyman's Library printing digitised by Perseus (tlg0003.tlg001.perseus-eng6). Crawley's footnotes are left out. The section numbers are those of the Perseus file.",
                "The Perseus file spells Crawley in the American way and has a few slips; the spelling and the words of the printed book (Dent) are put back here.",
                "Where the page lacks words that the edition prints, they are left out of both columns or replaced by […] in both, and the note names them.",
                "Crawley translated an older printed text, so here and there his English follows a reading that differs from Jones's Greek.",
            ],
            "translation": sections,
            "verification": {
                "scan_source": f"Biblioteca Medicea Laurenziana, Teca digitale (CONTENTdm IIIF), {MS}, fol. {fa}-{fb}; manifest {MANIFEST}",
                "scan_license": BML_LICENSE,
                "scan_manuscript": MS_LONG,
                "scan_mapping": ("Checked on the images: the words at the head and at the foot of the written column of every page were read on "
                                 "the photograph and located in the Greek, and every page begins where the page before it ends "
                                 "(data/sources/thucydides/page_map.json; the words are quoted in each section's scan_note in the edition's "
                                 "spelling). Each numbered section is linked to the page or pages that carry it. " + full_p),
                "scan_mapping_urls": [MANIFEST, IIIF_LIST],
                "scan_local_paths": [f"{KEY}/{scan_name(f)}" for f in entry_pages],
                "original_text_source": (f"H. Stuart Jones, Thucydidis Historiae (Oxford: Clarendon Press; first published 1900-1901), Perseus "
                                         f"canonical-greekLit tlg0003.tlg001.perseus-grc2 ({PERSEUS_GRC}); the file names the printings of 1910 "
                                         f"and 1942 and links to the scans {JONES_SCANS}"),
                "original_text_license": "edition public domain (first published 1900-1901; H. Stuart Jones died 1939); Perseus digital text CC BY-SA 4.0",
                "translation_source": (f"Richard Crawley, The History of the Peloponnesian War (London: Longmans, Green, 1874), as reprinted in "
                                       f"Everyman's Library (London: J. M. Dent, 1910; printing of 1914, {CRAWLEY_SCAN}), Perseus "
                                       f"tlg0003.tlg001.perseus-eng6 ({PERSEUS_ENG})"),
                "translation_license": "public domain (first published 1874; Crawley died 1893); Perseus digital text CC BY-SA 4.0",
                "translator": "Richard Crawley (1874)",
                "verified_date": TODAY,
            },
        }
        (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
        rows.append({
            "id": tid, "slug": tid, "order": order_n, "title": full_title, "author_id": "thucydides",
            "language": "Greek", "era": "Classical", "tradition": "greek", "category": "history",
            "date_approx": f"c. 431-400 BCE (composition); 10th c. ({MS})", "century": -5,
            "source": source, "description": desc,
            "themes": ["thucydides", "peloponnesian-war", f"thucydides-book-{book}", "greek", "history", "manuscript", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": f"{KEY}/{scan_name(f)}", "caption": f"{MS}, fol. {f}"} for f in entry_pages]},
        })
        stats.append((tid, len(sections), fa, fb, len(entry_pages)))

    # remove what an earlier run left behind
    keep = {r["id"] for r in rows}
    for f in PUB_DIR.glob(f"{PREFIX}*.json"):
        if f.stem not in keep:
            f.unlink()
    wanted = {scan_name(f) for f in used}
    for f in SCAN_DIR.glob("*.jpg"):
        if f.name not in wanted:
            f.unlink()

    built = [UNIT_LABEL[u] for u in UNIT_LABEL if u in units]
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX, "label": "Thucydides, History of the Peloponnesian War (Florence manuscript)",
            "group": "Greece", "date_sort": -410,
            "author_name": "Thucydides (c. 460-c. 400 BCE); Florence manuscript, 10th century",
            "source_url": MANIFEST,
            "critical_edition": "H. Stuart Jones, Thucydidis Historiae (Oxford text), via Perseus",
            "translator_name": "Richard Crawley (1874)",
            "original_lang_label": "Greek · Jones (Oxford)",
            "original_lang_code": "grc", "edition_label": "",
            "search_terms": ("thucydides history of the peloponnesian war pericles funeral oration plague of athens melian dialogue melos "
                             "archaeology possession for all time corcyra potidaea sparta athens archidamus themistocles pausanias "
                             "laurentianus 69.2"),
            "description": ("Thucydides' History of the Peloponnesian War on the oldest manuscript of the whole work, Florence, Laur. Plut. 69.2 "
                            "(10th century), chapter by chapter and page by page, with the Oxford Greek text of H. Stuart Jones and Richard "
                            "Crawley's English. Built so far: " + "; ".join(built) + "."),
        },
        "texts": rows,
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")

    # ---- self-checks, short output
    for u in units:
        gs = [g for g in GROUPS if g[0] == u]
        assert gs, u
    per_page = [span[f][1] - span[f][0] for f in used]
    full = [n for f, n in zip(used, per_page) if not marks.get(f) and f != order[-1]]
    for tid, n, fa, fb, npg in stats:
        print(f"  {tid}: {n} sections, fol. {fa}-{fb} ({npg} pages)")
    if full:
        print(f"letters per page: median {statistics.median(full):.0f}, min {min(per_page)}, max {max(per_page)}")
    print(f"{KEY}: {len(rows)} entries, {n_sections} sections, {len(used)} image files in site/assets/scans/{KEY}/")
    print(f"wrote {COLL.relative_to(ROOT)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", help="folder of page images already fetched from the same IIIF service (<folio>.jpg)")
    build(ap.parse_args().cache)
