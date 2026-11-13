#!/usr/bin/env python3
"""
import_amenemope.py -- the Instruction of Amenemope, British Museum EA 10474 (recto):
pages 11-14 of the papyrus, the only part of the roll with an openly reachable photograph.

Collection key: amenemope   (entry verified-amenemope-pages-11-14)

Chain of evidence
-----------------
1. OBJECT   Papyrus British Museum EA 10474, recto: the Instruction of Amenemope, son of
            Kanakht, 27 pages of hieratic (551 lines, 30 numbered chapters). Bought by
            the British Museum in 1888; said by Budge to come from western Thebes. The TLA
            dates the hand to the reign of Psamtik I (664-610 BCE, after U. Verhoeven); the
            British Museum gives the Third Intermediate Period.
2. SCAN     One photograph: Wikimedia Commons, File:Papyrus_with_the_Instruction_of_
            Amenemope.jpg (2196 x 1068 px), a British Museum photograph (BM image
            1613226425) of one glazed frame of the roll, marked "4" at the top. The British
            Museum publishes its collection images under CC BY-NC-SA 4.0; Commons tags the
            file public domain. Used with credit under the owner's rule 9.
            Mapping: the frame holds four pages. They were identified by eye on the
            photograph from their line counts and the red chapter headings, compared with the
            TLA page,line numbers: rightmost page 20 lines with the red heading on line 12
            (TLA page 11: 20 lines, "chapter 9" at 11,12); next page 19 lines (page 12: 19
            lines, no chapter heading; the photograph shows one line in red ink, line 11);
            next page 19 lines, red heading on line 10 (page 13: "chapter 10" at 13,10);
            leftmost page 19 lines, red heading on line 4 (page 14: "chapter 11" at 14,4).
            No other run of four pages of the roll has this pattern.
3. ORIGINAL Thesaurus Linguae Aegyptiae, "Die Lehre des Amenemope", pBM EA 10474 recto,
            edition by Peter Dils; TLA database extract of January 2018
            (urn:nbn:de:kobv:b4-opus4-29190) as converted to TEI by S. D. Schweitzer, AED-TEI
            (github.com/simondschweitzer/aed-tei, commit 462c722e, files/
            5JO44VJZERAB3HQUHMFSMNXH6I.xml), CC BY-SA 4.0. Transliteration only (the AED-TEI
            hieroglyph file of this text is empty).
4. ENGLISH  E. A. Wallis Budge, The Teaching of Amen-em-apt, Son of Kanekht (London: Martin
            Hopkinson, 1924), pp. 155-160, Internet Archive item teachingofamenem0000eawa.
            Public domain (published 1924; Budge died 1934). Budge numbers the 551 lines of
            the papyrus straight through; his line n is the n-th TLA line (checked: his
            "46. He speaks the First Chapter" is TLA 3,8; "243. Tenth Chapter" is TLA 13,10;
            his "(Col. XII)" stands at line 215 = TLA 12,1). Lines 195-271 = TLA 11,1-14,19.
            The English below was typed from the page images (leaves n188-n193) and
            proofread line by line against them; the OCR text was used only as a guide.
            Budge's own stanza numerals (XXXV, XXXVI ...) and footnote markers are left out;
            his column markers "(Col. XI)" etc. are kept.

Usage:  python3 scripts/import_amenemope.py
"""

import json
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY = "amenemope"
PREFIX = f"verified-{KEY}-"
EID = PREFIX + "pages-11-14"
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
TODAY = date.today().isoformat()

T = "{http://www.tei-c.org/ns/1.0}"
AED_COMMIT = "462c722e0323e05641aea2eee8cdf1e27303d939"
TLA_ID = "5JO44VJZERAB3HQUHMFSMNXH6I"
AED_RAW = f"https://raw.githubusercontent.com/simondschweitzer/aed-tei/{AED_COMMIT}/files/"
COMMONS_FILE = "Papyrus_with_the_Instruction_of_Amenemope.jpg"
COMMONS = "https://commons.wikimedia.org/w/index.php?title=Special:Redirect/file/"
COMMONS_PAGE = "https://commons.wikimedia.org/wiki/File:" + COMMONS_FILE
BM_URL = "https://www.britishmuseum.org/collection/object/Y_EA10474-2"
IA = "https://archive.org/details/teachingofamenem0000eawa"
UA = "TheosisLibrary/1.0 (https://theosislibrary.com; non-commercial research)"
SCAN = f"{KEY}/bm-ea10474-frame4-pages-11-14.jpg"

# lines per page of the papyrus (TLA), used to turn Budge's running line numbers into page,line
PAGE_LINES = {1: 19, 2: 19, 3: 18, 4: 19, 5: 20, 6: 19, 7: 19, 8: 20, 9: 20, 10: 21, 11: 20, 12: 19, 13: 19, 14: 19}

# what was checked on the photograph, page by page (pages read right to left)
PAGES = {
    11: ("the rightmost page of the frame",
         "20 lines; the red chapter heading ('chapter 9', 11,12) is the 12th line; the 19th line runs out to the left "
         "into the margin, as the long line 11,19 of the TLA text does"),
    12: ("the second page from the right (under the number 4 written on the frame)",
         "19 lines; the 11th line is written in red ink (not a chapter heading in the TLA text)"),
    13: ("the second page from the left",
         "19 lines; the short red chapter heading ('chapter 10', 13,10) is the 10th line and the 11th line is long, "
         "running into the margin"),
    14: ("the leftmost page of the frame",
         "19 lines; the short red chapter heading ('chapter 11', 14,4) is the 4th line"),
}

# Budge 1924, lines 195-271, typed from the page images (pp. 155-160)
BUDGE = {
    195: "(Col. XI). Show thou kindness (or, affection) to people of humble condition.",
    196: "Find thou thy seat in the sanctuary of the house of the god,",
    197: "The gifts made by thee shall be the cake-offerings of thy Lord.",
    198: "Make thyself to be [as if] thou wast one of the blessed dead, [and as if] thou wast a swathed [mummy] in thy coffin.",
    199: "Be thou strong for the Divine Souls (<em>i.e.</em>, Will) of God (to do His Will ?).",
    200: "Make not an invocation to bring a detestable thing upon people.",
    201: "Hide [thou] the affairs (or, plans) of the fugitive (slave ?)",
    202: "Whether thou hearest the thing that is good or the thing that is evil,",
    203: "Treat it as a matter that is outside thy interest; hearken not to it.",
    204: "I beseech thee to spread with thy tongue only the report of that which is good upon the earth,",
    205: "Whilst as far as reports of evil are concerned, hide them in thy belly.",
    206: "Ninth Chapter.",
    207: "Make not to be a friend of thine the hasty, hot-headed man,",
    208: "Even though thou hast to go to his house frequently to have speech with him.",
    209: "Keep well thy tongue in making an answer to him that is thy chief,",
    210: "At the same time guarding thyself against reviling him.",
    211: "Never permit his speech to fall on thee like a lasso",
    212: "So that thou must uncoil it by means of thy answer.",
    213: "Put questions to him (or, consult with him), answering like a subordinate in thy agitation.",
    214: "At the same time taking good heed not to oppose (?) him.",
    215: "(Col. XII). The word that is uttered by a man with malicious (?) intent is swifter to hurt",
    216: "Than the wind that precedes the storm (?).",
    217: "This man casts to the ground, this man builds up with his tongue,",
    218: "He gives utterance to strings of words that carry destruction in them.",
    219: "This man makes an answer that merits a beating (?).",
    220: "[For] the burden (<em>i.e.</em>, object) thereof is to do harm.",
    221: "He trafficks by means of a boat after the manner of other folk.",
    222: "He loads the boat with the discourse of iniquity,",
    223: "He makes himself the ferryman of him that catches [men] in a net of words.",
    224: "[Whether] he is going away [or whether] he is coming back, he continues to chatter (or, gossip).",
    225: "Whether he is eating or whether he is drinking, even in his own house,",
    226: "His conversation returns to matters that are outside (or, that have-nothing to do with him).",
    227: "The Day itself stands up and makes an accusation against his abominable deeds,",
    228: "His sons and daughter cry out \u201cWoe\u201d to themselves.",
    229: "The god Khnem-R\u0101 makes a process (or, brings a case) against him.",
    230: "He is of the potter\u2019s wheel of (<em>i.e.</em>, worked by) the devil Tar,",
    231: "He mixes together and kneads [material] to destroy the hearts (or, minds of men) therewith.",
    232: "He is like a whelp of [one of] the dogs (literally, wolves) of the stable (or, farm-yard)",
    233: "With his eye fixed jealously on [the movements of] his companions.",
    234: "(Col. XIII). He causes men and women to become enemies by his scandal-mongering.",
    235: "He goes before every wind like the blast that goes before the <em>hab\u00fbb</em> (<em>i.e.</em>, the sand-storm or whirlwind of the desert).",
    236: "He destroys the hair (or, skin) of Shu.",
    237: "He gathers his tail (<em>i.e.</em>, bends it round) about him like the young crocodile,",
    238: "Bringing it close to him ready for the deadly sweep.",
    239: "His lips are date-syrup, his tongue is a deadly dagger.",
    240: "A consuming fire blazes within his belly.",
    241: "Make no flights (<em>i.e.</em>, attempts) to fill (<em>i.e.</em>, please) that fellow,",
    242: "Lest thou bring calamity upon thyself.",
    243: "Tenth Chapter.",
    244: "Allow not thyself to be greeted as a friend among thy [neighbours] by the hasty, hot-headed man who is thy opponent;",
    245: "[If thou dost] thou wilt thyself damage thy heart (or, mind).",
    246: "Make not thyself to say to him, \u201cThou art praised,\u201d with evil intent,",
    247: "There being terror in thy body.",
    248: "Hold not converse in the company of men of iniquity,",
    249: "For that is an abominable thing [to do] before the God.",
    250: "Make not thy mind to be divided for the sake of thy tongue.",
    251: "Let all thy plans and behaviour have a sound foundation.",
    252: "Be weighty (<em>i.e.</em>, dignified) in the presence of people of lowly condition.",
    253: "(Col. XIV). Put thou thyself for safe keeping in the hand of the God.",
    254: "God hates the man who utters frivolous, lying speech.",
    255: "The greatest abomination to Him is the man who [nourishes] enmity [in his] belly.",
    256: "Eleventh Chapter.",
    257: "Hanker not greedily after the things of the man whose food is dainty and spiced,",
    258: "Though thou art hungry for his bread.",
    259: "Now the food that is dainty and spiced is as a storm in the gullet (or, turns the stomach),",
    260: "[And] it makes the bowels to eject it.",
    261: "It turns the man who is a counsellor into a man of iniquity,",
    262: "And his sense turns itself away from his body.",
    263: "Inasmuch as the evil nature (or, base appetite) corrupts [his] disposition for well-doing,",
    264: "The evil [in him] destroys what is good.",
    265: "Be thou a creature of nought in the presence of thy chief (<em>i.e.</em>, superior officer).",
    266: "Thou shalt acclaim him humbly in thy speech (<em>i.e.</em>, conversation).",
    267: "Thy adulatory remarks, they shall meet and turn aside his cursings.",
    268: "Thy homage when smelling the earth [shall disarm his] violence.",
    269: "When thou hast swallowed the mouthful of bread of a great man thou shalt vomit it,",
    270: "[And] thou shalt be empty of thy good thing (or, dainty ?).",
    271: "Make thyself to understand (or, see) the foresight (?) of the glutton.",
}
BUDGE_PAGES = {195: 155, 206: 156, 223: 157, 230: 158, 245: 159, 259: 160}


def fetch(url, binary=False):
    out = subprocess.run(["curl", "-sL", "--compressed", "-m", "300", "-A", UA, url], capture_output=True, check=True).stdout
    if not out:
        raise RuntimeError(f"empty download {url}")
    return out if binary else out.decode("utf-8")


def source(name, url):
    p = SRC / name
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(fetch(url, binary=True))
        time.sleep(0.3)
    return p


def running(page, line):
    return sum(PAGE_LINES[p] for p in range(1, page)) + line


def budge_page(n):
    return max(v for k, v in BUDGE_PAGES.items() if k <= n)


# ---------------------------- TLA TEI -------------------------------------
def render_word(el):
    def walk(e):
        tag = e.tag.replace(T, "")
        if tag == "fs":
            return e.tail or ""
        inner = (e.text or "") + "".join(walk(c) for c in e)
        if tag == "supplied":
            inner = f"[{inner}]" if e.get("reason") == "lost" else f"\u3008{inner}\u3009"
        elif tag == "surplus":
            inner = "{" + inner + "}"
        elif tag in ("damage", "unclear"):
            inner = f"\u2e22{inner}\u2e23"
        elif tag == "add":
            inner = f"\\{inner}/"
        elif tag == "gap":
            inner = "[\u2026]"
        return inner + (e.tail or "") if tag != "w" else inner
    return re.sub(r"\s+", "", walk(el))


def tla_lines():
    raw = source(f"aedtei/{TLA_ID}.xml", AED_RAW + f"{TLA_ID}.xml").read_text(encoding="utf-8")
    raw = re.sub(r"&(?![a-zA-Z#][a-zA-Z0-9]*;)", "&amp;", raw)
    root = ET.fromstring(raw)
    ab = root.find(f".//{T}body/{T}ab")
    lines, cur = {}, None

    def walk(e):
        nonlocal cur
        tag = e.tag.replace(T, "")
        if tag == "lb":
            m = re.fullmatch(r"\[(\d+)\.(\d+)\]", e.get("n"))
            cur = (int(m.group(1)), int(m.group(2)))
            lines[cur] = []
        elif tag == "w":
            lines[cur].append(render_word(e))
        elif tag == "gap":
            lines[cur].append('<span class="lacuna">[\u2026]</span>')
        else:
            for c in e:
                walk(c)

    for c in ab:
        walk(c)
    return lines


def build_scan():
    dest = ROOT / "site" / "assets" / "scans" / SCAN
    if dest.exists():
        return dest
    raw = source(f"photos/{COMMONS_FILE}", COMMONS + COMMONS_FILE)
    data = raw.read_bytes()
    assert data[:3] == b"\xff\xd8\xff"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)          # 2196 x 1068 JPEG as published on Commons, kept unchanged
    return dest


def main():
    build_scan()
    tla = tla_lines()
    for p, n in PAGE_LINES.items():
        assert sum(1 for k in tla if k[0] == p) == n, (p, n)
    assert running(3, 8) == 46 and running(13, 10) == 243 and running(12, 1) == 215

    secs = []
    for page in (11, 12, 13, 14):
        nlines = PAGE_LINES[page]
        egy, eng = [], []
        for ln in range(1, nlines + 1):
            lab = f"{page},{ln}"
            egy.append(f"<sup>{lab}</sup>" + " ".join(tla[(page, ln)]))
            eng.append(f"<sup>{lab}</sup>" + BUDGE[running(page, ln)])
        a, b = running(page, 1), running(page, nlines)
        bp = sorted({budge_page(n) for n in range(a, b + 1)})
        where, check = PAGES[page]
        secs.append({
            "section": str(page),
            "original_ref": f"pBM EA 10474, page {page}, lines {page},1-{page},{nlines}; Budge 1924 lines {a}-{b} "
                            f"(pp. {bp[0]}{'-' + str(bp[-1]) if len(bp) > 1 else ''})",
            "original_text": "<br>".join(egy),
            "text": "<br>".join(eng),
            "scan_pages": [SCAN],
            "scan_note": f"Page {page} is {where} on the photograph of frame 4. Checked on the image: {check}; this "
                         f"matches the {nlines} lines of TLA page {page}. Budge's line {a} is TLA {page},1 (Budge numbers "
                         "the lines of the papyrus straight through).",
        })

    intro = (
        "<p>The Instruction of Amenemope is an Egyptian book of advice on honest and modest conduct, written as the "
        "teaching of the scribe Amenemope, son of Kanakht, to his son, in thirty numbered chapters. It is best known "
        "for its close parallels with Proverbs 22:17-24:22. The only complete copy is the papyrus British Museum "
        "EA 10474, a roll of 27 pages of hieratic (551 lines) bought by the Museum in 1888; Budge reported that it came "
        "from western Thebes. The Thesaurus Linguae Aegyptiae dates the hand to the reign of Psamtik I (664-610 BCE); "
        "the British Museum gives the Third Intermediate Period. The work itself was composed earlier, in the late "
        "New Kingdom.</p>"
        "<p>This entry gives pages 11-14 of the papyrus, the four pages held in the glazed frame marked 4, which is "
        "the only part of the roll with an openly reachable photograph. They contain the end of chapter 8, chapters 9 "
        "and 10, and the beginning of chapter 11. Chapter 9 (\"Make not to be a friend of thine the hasty, "
        "hot-headed man\") answers Proverbs 22:24-25, and chapter 11 (14,5-14,18, the bread of the glutton that is "
        "vomited) answers Proverbs 23:6-8. Pages 1-10 and 15-27 are not given here.</p>"
        "<p>Each section is one page of the papyrus. The Egyptian is the transliteration of the Thesaurus Linguae "
        "Aegyptiae (edition by Peter Dils), with page and line numbers; signs restored by the editor are in square "
        "brackets, signs the scribe left out in angle brackets, signs the scribe wrote in error in braces, damaged "
        "signs in half brackets. The English is E. A. Wallis Budge's line-by-line translation of 1924 with the same "
        "line numbers; Budge's own running line numbers are given in each section heading. The photograph shows the "
        "four pages read from right to left: page 11 at the right, page 14 at the left.</p>")

    e = {
        "id": EID,
        "slug": EID,
        "title": "Instruction of Amenemope: pages 11-14 (chapters 9-11)",
        "language": "Egyptian (transliteration) / English",
        "source": "Papyrus British Museum EA 10474, frame 4 (British Museum photograph via Wikimedia Commons) + TLA "
                  "transliteration (AED-TEI, CC BY-SA 4.0) + E. A. W. Budge, The Teaching of Amen-em-apt (1924)",
        "description": "Pages 11-14 of the British Museum papyrus of the Instruction of Amenemope, chapters 9-11, on a "
                       "photograph of the papyrus, with the TLA transliteration and Budge's 1924 line-by-line English.",
        "introduction": intro,
        "translator_notes": [
            "Budge's stanza numerals (XXXV-LII) and his footnotes are left out; his column markers such as (Col. XII) "
            "are kept and fall on the first line of each page.",
            "Budge translated from his own copy of the papyrus (Facsimiles, Second Series, 1923); where his reading "
            "differs from the TLA transliteration the English follows Budge.",
        ],
        "translation": secs,
        "verification": {
            "scan_source": f"Wikimedia Commons, File:{COMMONS_FILE} ({COMMONS_PAGE}), British Museum photograph, "
                           "BM image 1613226425 (https://www.britishmuseum.org/collection/image/1613226425)",
            "scan_license": "British Museum collection images: CC BY-NC-SA 4.0 (credit: The Trustees of the British "
                            "Museum); the Commons file is tagged public domain. Used with credit (owner's rule 9).",
            "scan_manuscript": "London, British Museum EA 10474 recto (Instruction of Amenemope), pages 11-14 in the "
                               "frame marked 4; hieratic, Third Intermediate Period or early Saite Period; Thebes (Budge)",
            "scan_mapping": "Pages identified by eye on the photograph: line counts of the four pages (20, 19, 19, 19) "
                            "and the positions of the red chapter headings (line 12 of the rightmost page, line 10 of the "
                            "third, line 4 of the leftmost) match TLA pages 11-14 and no other four pages of the roll.",
            "scan_mapping_urls": [COMMONS_PAGE, BM_URL,
                                  f"https://github.com/simondschweitzer/aed-tei/blob/{AED_COMMIT}/files/{TLA_ID}.xml"],
            "scan_local_paths": [SCAN],
            "original_text_source": "Thesaurus Linguae Aegyptiae, Die Lehre des Amenemope, pBM EA 10474 recto, ed. "
                                    "Peter Dils; TLA database extract January 2018 (urn:nbn:de:kobv:b4-opus4-29190) via "
                                    f"AED-TEI (S. D. Schweitzer), commit {AED_COMMIT[:8]}, files/{TLA_ID}.xml: "
                                    f"https://github.com/simondschweitzer/aed-tei/blob/{AED_COMMIT}/files/{TLA_ID}.xml",
            "original_text_license": "CC BY-SA 4.0 (BBAW / SAW Leipzig, Thesaurus Linguae Aegyptiae; AED-TEI)",
            "translation_source": "E. A. Wallis Budge, The Teaching of Amen-em-apt, Son of Kanekht (London: Martin "
                                  f"Hopkinson, 1924), pp. 155-160, lines 195-271, typed from the page images of {IA}",
            "translation_license": "public domain (published 1924; author died 1934)",
            "translator": "E. A. Wallis Budge (1924)",
            "verified_date": TODAY,
        },
    }
    PUB.mkdir(parents=True, exist_ok=True)
    (PUB / f"{EID}.json").write_text(json.dumps(e, indent=2, ensure_ascii=False), encoding="utf-8")

    coll = {
        "collection": {
            "key": KEY,
            "prefix": PREFIX,
            "label": "Instruction of Amenemope",
            "group": "Egypt",
            "date_sort": -650,
            "author_name": "Amenemope son of Kanakht (papyrus BM EA 10474)",
            "source_url": BM_URL,
            "critical_edition": "Thesaurus Linguae Aegyptiae, ed. Peter Dils (2018 data, AED-TEI)",
            "translator_name": "E. A. Wallis Budge (1924)",
            "original_lang_label": "Egyptian \u00b7 TLA transliteration",
            "original_lang_code": "egy",
            "edition_label": "",
            "search_terms": "amenemope amenemopet amenophis instruction teaching wisdom proverbs british museum 10474 "
                            "kanakht hot-headed man glutton",
            "description": "The Instruction of Amenemope, the Egyptian wisdom book with close parallels in Proverbs: "
                           "pages 11-14 (chapters 9-11) of the British Museum papyrus, on the photograph of the "
                           "papyrus, with the TLA transliteration and Budge's 1924 English.",
        },
        "texts": [{
            "id": EID, "slug": EID, "order": 1,
            "title": e["title"],
            "author_id": "amenemope-son-of-kanakht",
            "language": "Egyptian",
            "era": "Ancient Near East",
            "tradition": "egyptian",
            "category": "literature",
            "date_approx": "copy c. 650 BCE (papyrus BM EA 10474); composed in the late New Kingdom",
            "century": -7,
            "source": e["source"],
            "description": e["description"],
            "themes": ["amenemope", "wisdom", "instruction", "proverbs", "egypt", "papyrus", "verified"],
            "is_first_translation": False,
            "status": "published",
            "scans": {"pages": [{"file": SCAN, "caption": "BM EA 10474, frame 4: pages 14, 13, 12, 11 (left to right)"}]},
        }],
        "authors": [{
            "id": "amenemope-son-of-kanakht",
            "name": "Amenemope son of Kanakht",
            "dates": "late New Kingdom (named author of the Instruction)",
            "century": -12,
            "era": "Ancient Near East",
            "tradition": "egyptian",
            "language": "Egyptian",
            "bio": "Egyptian scribe and official of Akhmim (Panopolis), named as the author of the Instruction of Amenemope.",
        }],
    }
    COLL.parent.mkdir(parents=True, exist_ok=True)
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {EID}: {len(secs)} sections; {COLL.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
