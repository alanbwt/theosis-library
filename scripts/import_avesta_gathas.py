#!/usr/bin/env python3
"""
import_avesta_gathas.py - the Gathas of Zarathustra (Yasna 28-34 and 43-46) on a Yasna manuscript with
Neryosangh's Sanskrit translation (Columbia University X892.5 Av3 N22).

Chain of evidence
  1. SCANS    Columbia University, Rare Book & Manuscript Library, X892.5 Av3 N22, "Yasna, with the Sanskrit
              translation of Neryosangh", 160 leaves (fol. 1-3 and 30-31 lost), Geldner's manuscript S1. Each
              Avestan phrase is followed by Neryosangh's Sanskrit rendering in Devanagari. Images on OPenn
              (https://openn.library.upenn.edu/Data/0032/html/X892_5_Av3_N22.html), Creative Commons Public
              Domain Mark (stated in the TEI, cached in data/sources/avesta-gathas/columbia_n22/tei.xml). The
              scans are the OPenn web JPEGs (1800 px), re-encoded, not rotated.
              Layout: in the photographs the Avestan and the Devanagari folio numbers stand upright; the Sanskrit
              is written upside down relative to them, so that it too advances from right to left along the line.
              To read the Sanskrit the photograph has to be turned through 180 degrees; the lines then follow
              each other from the bottom of the page to the top.
  2. MAPPING  Chapter level. Every chapter opening and close was read on the images (Sanskrit read on the
              photographs turned through 180 degrees, master TIFFs for doubtful words) and compared with
              Neryosangh's text as edited by L. H. Mills, A Study of the Five Zarathushtrian Gathas (1894),
              archive.org in.ernet.dli.2015.217500 (OCR cached in data/sources/avesta-gathas/mills1894/). The
              readings are listed in OPENINGS below and in data/sources/avesta-gathas/columbia_n22/mapping_log.json.
              Verses were not placed on single pages; each chapter is one section listing all its pages.
              The manuscript breaks off in Y 46.19 after "azi" (fol. 160v, as Geldner also reports); Yasna
              47-51 and 53 are not in it and are not published here.
  3. AVESTAN  Geldner's text (Avesta, 1886-1896) in the avesta.org transliteration by Joseph H. Peterson
              (https://www.avesta.org/yasna/y28to34.htm, y43to46.htm), no license stated. The rubrics "(zot,)" and
              "(zot u raspi,)" and the closing formula that avesta.org prints after each chapter are left out.
  4. ENGLISH  L. H. Mills, The Zend-Avesta Part III (Sacred Books of the East 31, Oxford 1887), public domain.
              Text from the sacred-texts.com transcription (cached), compared word by word with the OCR of the
              archive.org scan zendavesta03darm (data/sources/avesta-gathas/sbe31/sbe31_lines.json); every
              disagreement that was not OCR noise was read on the page image. Corrections in ERRATA. Footnotes and
              Mills's chapter summaries are omitted; his speaker headings are kept in italics.

Usage:  python3 scripts/import_avesta_gathas.py
"""

import html
import json
import re
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / "avesta-gathas"
N22 = SRC / "columbia_n22"
SCAN_DIR = ROOT / "site" / "assets" / "scans" / "avesta-gathas"
PUB_DIR = ROOT / "translations" / "published"
COLL_FILE = ROOT / "data" / "collections" / "avesta-gathas.json"
TODAY = date.today().isoformat()
KEY = "avesta-gathas"
PREFIX = "verified-avesta-gathas-"
OPENN = "https://openn.library.upenn.edu/Data/0032/X892_5_Av3_N22"
OPENN_HTML = "https://openn.library.upenn.edu/Data/0032/html/X892_5_Av3_N22.html"
SHELF = "Columbia University, Rare Book & Manuscript Library, X892.5 Av3 N22"
ARCHIVE_SBE31 = "https://archive.org/details/zendavesta03darm"
MILLS1894 = "https://archive.org/details/in.ernet.dli.2015.217500"

ST_FILES = {29: "sbe31006.htm", 28: "sbe31007.htm", 30: "sbe31008.htm", 31: "sbe31009.htm", 32: "sbe31010.htm",
            33: "sbe31011.htm", 34: "sbe31012.htm", 43: "sbe31013.htm", 44: "sbe31014.htm", 45: "sbe31015.htm",
            46: "sbe31016.htm"}

# Each chapter: first and last page, position of the opening (pages as published, Avestan upright), and what was
# read there. 'ner' quotes Mills's edition of Neryosangh (1894) for comparison.
OPENINGS = {
    28: dict(first="89v", last="93v",
             open=("fol. 89v, last two lines of the page: the Avestan of the opening formula (yanim mano ...) and "
                   "Neryosangh's Sanskrit 'sobhanamanah sobhanava-' (written 'sobhana' with s), continued at the head "
                   "of fol. 90r '...karma babhuva punyatma jarathustrah || manasah vacasah karmanah'; on fol. 90r follow "
                   "'namo yusmabhyam he gathah punyatmanyah' and, for 28.1, 'asya samihe namaskaranena || asya iti "
                   "hormijdasya svadhinam prasadam samihe || kila yacnam svamini uttame karomi' and 'uttanahastah "
                   "pramodena adrsyasya mahajnaninah'"),
             ner="Sobhanamanah sobhanavacah sobhanakarma babhuva punyatma Jarathustrah ... Asya samihe namaskaranena [asya, iti, Hormijdasya svaminah prasadam samihe ...] uttanahastah pramodena adrsyasya Mahajnaninah",
             close=("fol. 93v, a little above the middle of the page: the end of 28.11 '... me bruhi ||', the rubric "
                    "'dvivaram vacya' (to be recited twice) and 'aradhanavak', followed by Yasna 29")),
    29: dict(first="93v", last="97r",
             open=("fol. 93v, a little above the middle of the page, after the close of Yasna 28: 'yusmasu gopasunam "
                   "atma akra[ndati]' (29.1), then 'kasmai ghatitah'"),
             ner="Yusmasu gopasunam atma krandati",
             close="fol. 97r, the middle of the page: the rubrics 'dvivaram vacya' and 'aradhanavak', then a row of ornaments"),
    30: dict(first="97r", last="100r",
             open=("fol. 97r, below the row of ornaments in the middle of the page: 'evam te vaco 'bhilasukah' (30.1), "
                   "'mahajnanina datta || avistavani vyakhyanam ca', 'yasca vakta || kila jnata tasya adhyayanam karyam'"),
             ner="Evam te [tau] vacau abhilasukah [-kau] ye [yau] Mahajnani adatte, [Avistavanim vyakhyanam ca], yasca vetta [kila, jnata",
             close="fol. 100r, lower part of the page: the end of 30.11 '... asti sukrtatarah ||', then a row of three ornaments"),
    31: dict(first="100r", last="107r",
             open=("fol. 100r, below the three ornaments in the lower part of the page: '[tau] ca prasiddhau manyamahe || "
                   "kila janimah avistavani artham ca', '... asmoganam vacasa siksapayamah || antah samsayatve trin varan' (31.1)"),
             ner="Tau ca prasiddhau manyamahe, [kila, janimah Avistavanim artham ca] asrotrinam [Asmoganam] vacasa siksapayamah [antah samsayatve trin varan",
             close="fol. 107r, lower part of the page: 'dvivaram vacya', 'aradhanavak', then a row of ornaments"),
    32: dict(first="107r", last="112v",
             open=("fol. 107r, below the ornaments in the lower part of the page: 'asya svadhinataya abhi-' and "
                   "'svaminah svadhinasya prasadasya ||' (32.1)"),
             ner="Asya svadhinataya abhilasukesu [asya iti svaminah svadhinasya prasadasya]",
             close=("fol. 112v, above the middle of the page: the end of 32.16, 'dvivaram vacya', 'aradhanavak', then a "
                    "row of ornaments (32.15-16 read on fol. 112r: 'anagamanatvat ... adarsakah', 'sarvam tat "
                    "utkrstataram yat prthulacaitanyena siksapanam uttamanam')")),
    33: dict(first="112v", last="117r",
             open=("fol. 112v, below the ornaments: 'tat suniriksyam evam vidhatavyam yat dattam bhuvane purvam || kila "
                   "susthutaram niriksya' (33.1)"),
             ner="Tat suniriksya evam vidhatavyam yat dattam bhuvane purvam, [kila, su-",
             close="fol. 117r, lower part of the page: 'dvivaram vacya', 'aradhanavak', then a row of ornaments with a large star"),
    34: dict(first="117r", last="122r",
             open=("fol. 117r, below the ornaments, last lines of the page: 'yan me karma yan me vacah ya me ijisnih amr-' (34.1)"),
             ner="Yan me karma, yan me vacah, ya me ijisnih, amrtyupravrttau",
             close=("fol. 122r, lower part of the page: the end of 34.15 '... bhuvanah ||', 'dvivaram vacya', a closing "
                    "formula that names 'ahunavati gatha punyatmani', 'aradhanavak' and two rows of ornaments; below "
                    "them Yasna 35 begins 'svaminam mahajnaninam punyatmanam' (a modern pencil note in the margin reads "
                    "'35,1', another lower down '34,15 b')")),
    43: dict(first="133v", last="140r",
             open=("fol. 133v, below the row of three ornaments in the middle of the page: 'namo yusmabhyam he gathah "
                   "punyatmanyah || ... pratyuttaravak hormijdasya || prakrstavak jarathustrasya', then for 43.1 "
                   "'sundarah sa yasya subham kebhyascit || kila kebhyascit manusyebhyah subhat yasya subham || asti "
                   "kascit evam brute yat subham dinitah || dinitah sarvasya kasyacit subham', 'asya svecchaya rajyam maha-'"),
             ner="Namo yusmabhyam, he Gathah punyatmanyah! pratyuttaravak Hormijdasya; prakrsta vak Jarathustrasya. Sundarah sa yasya subham kebhyascit ... Dinitah sarvasya kasyacit subham ... Asya svecchaya rajyam Mahajnani dadati",
             close=("fol. 140r, lower part of the page: the end of 43.16 'dharmakarmibhyah uttamam dadati manah', "
                    "'dvivaram vacya', 'aradhanavak || ... prasnah jarathustrasya || pratyuttaravak hormijdasya ||', then "
                    "a row of five ornaments")),
    44: dict(first="140r", last="148v",
             open=("fol. 140r, last line of the page, below the ornaments: the Avestan of 44.1a (tat thwa peresa eresh moi "
                   "vaoca ahura), compared letter by letter with the expected words; its Sanskrit is the first line of "
                   "fol. 140v: 'tat tvattah prcchami satyam me bruhi svamin kila aham satyam prcchami'"),
             ner="Tat tvattah prcchami satyam me bruhi, Svamin, [kila 'ham satyam prcchami]",
             close=("fol. 148v, top of the page: the end of the gloss on 44.20e '[di]yate tena kimcid api sadvyaparitaram "
                    "karoti ||' (begun on fol. 148r: 'na te prasadesu punyakaryam pradadante || kila yah prasadah tebhyo di-'), "
                    "then 'dvivaram vacya' and the closing rubrics, and a row of five ornaments")),
    45: dict(first="148v", last="153r",
             open=("fol. 148v, below the ornaments, a little above the middle of the page: 'evam prakrstam bravimi kila "
                   "karnabhyam sruyate komalikriyate || karya udiraniya ca', 'yatha asannat yasca durat samihate' (45.1)"),
             ner="Evam prakrstam bravimi: nanu karnabhyam sruyate [komalikriyate udiraniya ca], (b) yatha asannat, yasca durat samihate",
             close=("fol. 153r: the end of 45.11 '... mitro bhrata pita va hormijdasya', 'dvivaram vacya', "
                    "'aradhanavak' and a row of ornaments")),
    46: dict(first="153r", last="160v",
             open=("fol. 153r, lower third of the page, after the ornaments: 'kam namaskaromi jagatim hormijda || "
                   "sisyaih ||', 'kasmin ca namaskrtya pracarami || kila kayacit yacanaya' (46.1)"),
             ner="Kam namaskaromi jagatim, Hormijda, sisyaih kasmimsca [-yam ca] namaskrtya pracarami? [kila, kayacit yacanaya]?",
             close=("fol. 160v, the last page of the manuscript: 46.18 and 46.19 'yo me punyam prakatam tasmat samacarati' "
                    "(Mills: 'Yo me punyam prakatam tasmat samacarati'); the last line ends '... prasade va go aji namni || "
                    "ya mahyam kimcit dadati', that is, the Sanskrit of 'gavo azi'. The rest of 46.19 is not on the "
                    "page (a modern pencil note at the head of fol. 160v reads 'Y. 46,18+')")),
}

# Corrections to the sacred-texts transcription, read on the printed page (SBE 31, archive.org zendavesta03darm).
ERRATA = [
    (29, 3, "a chieftain who war capable", "a chieftain who was capable", "p. 7"),
]

CHAPTER_TITLES = {
    28: "Yasna 28: prayer for the blessings of the Good Mind and of Righteousness",
    29: "Yasna 29: the lament of the Soul of the Kine and the call of Zarathustra",
    30: "Yasna 30: the two primal spirits and the choice between them",
    31: "Yasna 31: the progress and struggles of the cause",
    32: "Yasna 32: the Daevas and their followers",
    33: "Yasna 33: prayers, hopes and self-consecration",
    34: "Yasna 34: offering of deeds and words, and the close of the Ahunavaiti Gatha",
    43: "Yasna 43: the Ushtavaiti Gatha begins",
    44: "Yasna 44: 'This I ask Thee, tell me truly, O Ahura'",
    45: "Yasna 45: 'Now I will proclaim'",
    46: "Yasna 46: 'To what land shall I go?'",
}
GATHA = {28: "Ahunavaiti", 29: "Ahunavaiti", 30: "Ahunavaiti", 31: "Ahunavaiti", 32: "Ahunavaiti", 33: "Ahunavaiti",
         34: "Ahunavaiti", 43: "Ushtavaiti", 44: "Ushtavaiti", 45: "Ushtavaiti", 46: "Ushtavaiti"}


# ----------------------------------------------------------------------------- folios and scans

def folio_seq(first, last):
    def key(f):
        return int(f[:-1]) * 2 + (0 if f[-1] == "r" else 1)
    out = []
    for k in range(key(first), key(last) + 1):
        out.append(f"{k // 2}{'r' if k % 2 == 0 else 'v'}")
    return out


def tei_index():
    s = (N22 / "tei.xml").read_text(encoding="utf-8")
    out = {}
    for n, body in re.findall(r'<surface n="([^"]*)">(.*?)</surface>', s, re.S):
        web = re.findall(r'url="web/([^"]+)"', body)
        if web:
            out[n.strip()] = web[0]
    return out


def scan(folio, idx):
    web = idx[folio]
    name = f"n22-f{int(folio[:-1]):03d}{folio[-1]}.jpg"
    out = SCAN_DIR / name
    if not out.exists():
        SCAN_DIR.mkdir(parents=True, exist_ok=True)
        Image.open(N22 / "web" / web).convert("RGB").save(out, quality=85)
    return f"{KEY}/{name}", web


# ----------------------------------------------------------------------------- Avestan (avesta.org)

def avestan_all():
    res = {}
    for f in ["y28to34.htm", "y43to46.htm", "y47to50.htm", "y51.htm", "y53.htm"]:
        s = (SRC / "avesta_org" / f).read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r'<H3>(?:YASNA - )?Chapter (\d+)\.</H3>(.*?)(?=<H3>(?:YASNA - )?Chapter|\Z)', s, re.S):
            ch = int(m.group(1))
            items = []
            for dt, dd in re.findall(r'<DT>(.*?)\n?(?:<DD>(.*?))?(?=<DT>|</DL>)', m.group(2), re.S):
                dt = html.unescape(re.sub("<[^>]+>", "", dt)).strip()
                dd = re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", "", dd or ""))).strip()
                if re.fullmatch(r"\d+", dt) and dd:
                    items.append((int(dt), dd))
            # the last numbered item is the closing formula of the chapter (repetition of the first verse etc.)
            assert "ýazamaide" in items[-1][1] and "(2)" in items[-1][1], (ch, items[-1][1][:60])
            verses = []
            for n, t in items[:-1]:
                t = re.sub(r"\((?:zôt|zot)[^)]*\)\s*", "", t).strip()
                verses.append((n, t))
            res[ch] = verses
    return res


# ----------------------------------------------------------------------------- English (Mills, sacred-texts)

FILE_CH = {"sbe31006.htm": 29, "sbe31007.htm": 28, "sbe31008.htm": 30, "sbe31009.htm": 31, "sbe31010.htm": 32,
           "sbe31011.htm": 33, "sbe31012.htm": 34, "sbe31013.htm": 43, "sbe31014.htm": 44, "sbe31015.htm": 45,
           "sbe31016.htm": 46, "sbe31017.htm": 47, "sbe31018.htm": 48, "sbe31019.htm": 49, "sbe31020.htm": 49,
           "sbe31021.htm": 51, "sbe31022.htm": 53}
CH_FILES = {}
for _f, _c in FILE_CH.items():
    CH_FILES.setdefault(_c, []).append(_f)
CH_FILES[50] = ["sbe31020.htm"]          # Y 49.12 and Y 50 share one page of sacred-texts


def english(ch):
    verses = []
    for fname in CH_FILES[ch]:
        verses += english_file(fname, ch)
    assert verses, ch
    return verses


def english_file(fname, want):
    s = (SRC / "sacred_texts_sbe31" / fname).read_text(encoding="utf-8", errors="replace")
    ti = s.find(">Translation.<")
    pm = re.findall(r'NAME="page_(\d+)"', s[:ti])
    start = int(pm[-1])
    s = s[ti:]
    s = s[s.find("</p>") + 4:]
    end = s.find("<h3>Footnotes")
    s = s[:end if end > 0 else s.find("Footnotes")]
    s = re.sub(r'(?:&nbsp;)?<A NAME="fr_\d+"></A><A HREF="#fn_\d+"><FONT SIZE="1">\d+</FONT></A>', "", s)
    s = re.sub(r'<p><A NAME="page_(\d+)"><FONT SIZE=1 COLOR=GREEN>p\. \d+</FONT></A></p>', r"@@PAGE\1@@", s)
    s = re.sub(r'<span class="contnote">.*?</span>', "@@CONT@@", s)
    out = []
    for center, body, page in re.findall(r'<p( align="center")?>(.*?)</p>|(@@PAGE\d+@@)', s, re.S):
        if page:
            out.append(("page", int(page.strip("@").replace("PAGE", ""))))
            continue
        t = html.unescape(re.sub(r"<[^>]+>", "", body)).strip()   # italics of single letters in names dropped
        t = re.sub(r"\s+", " ", t)
        if t and not re.fullmatch(r"_+", t):      # rules drawn as underscores (Y 48)
            out.append(("center" if center else "p", t))
    verses, pend, pre, curpage = [], [], "", start
    cur_ch = FILE_CH[fname]
    for kind, t in out:
        if kind == "page":
            curpage = t
            continue
        if kind == "center":
            pend.append(t)
            continue
        cont = t.startswith("@@CONT@@")
        t = t.replace("@@CONT@@", "").strip()
        # 'Y. XLIX, 12.' and 'Y. L, 1.' open the verses of sbe31020.htm; the transcription has '11.' for 47.1 and
        # '7,' for 49.7 (printed pp. 147 and 165: '1.' and '7.')
        mch = re.match(r"^Y\. (XLIX|L), (\d+\. .*)$", t)
        if mch:
            cur_ch = {"XLIX": 49, "L": 50}[mch.group(1)]
            t = mch.group(2)
        if fname == "sbe31017.htm" and t.startswith("11. And to this"):
            t = t[1:]
        m = re.match(r"^(\d+)[.,]\s+(.*)$", t)
        if m and not cont:
            verses.append({"n": int(m.group(1)), "ch": cur_ch, "segs": [("speaker", x) for x in pend] + [("text", m.group(2))],
                           "pages": [curpage]})
            pend = []
            continue
        if not verses:
            if re.search(r"\s1\.\s+", t):        # Yasna 32: Mills's bracketed preface runs into verse 1
                verses.append({"n": 1, "ch": cur_ch, "segs": [("speaker", x) for x in pend] + [("text", (pre + " " + t).strip())],
                               "pages": [curpage]})
                pend = []
            else:
                pre = (pre + " " + t).strip()
            continue
        v = verses[-1]
        if pend:      # an unnumbered paragraph after a heading belongs to the verse before it (29.9)
            v["segs"] += [("speaker", x) for x in pend] + [("text", t)]
            pend = []
        elif v["segs"][-1][0] == "text":
            v["segs"][-1] = ("text", v["segs"][-1][1] + " " + t)
        else:
            v["segs"].append(("text", t))
        if curpage not in v["pages"]:
            v["pages"].append(curpage)
    assert not pend, (fname, pend)
    verses = [v for v in verses if v["ch"] == want]
    ch = want
    # 43.10-11: the transcription runs 11 into 10 and reads 'II.' for '11.' (printed p. 103: '11. Yea, I conceived')
    if ch == 43:
        for i, v in enumerate(verses):
            if v["n"] == 10:
                a, b = v["segs"][-1][1].split(" II. ", 1)
                v["segs"][-1] = ("text", a)
                verses.insert(i + 1, {"n": 11, "ch": 43, "segs": [("text", b)], "pages": [103]})
                break
    for chn, n, wrong, right, where in ERRATA:
        if chn != ch:
            continue
        v = [x for x in verses if x["n"] == n][0]
        hit = [k for k, (kind, t) in enumerate(v["segs"]) if wrong in t]
        assert hit, (ch, n, wrong)
        k = hit[0]
        v["segs"][k] = (v["segs"][k][0], v["segs"][k][1].replace(wrong, right))
    return verses


def render_en(v, num):
    parts = []
    for kind, t in v["segs"]:
        t = html.escape(t, quote=False)
        parts.append(f"<em>{t}</em>" if kind == "speaker" else t)
    return f"<sup>{num}</sup>" + " ".join(parts)


# ----------------------------------------------------------------------------- build

def build():
    idx = tei_index()
    av_all = avestan_all()
    entries, rows, log = [], [], {}
    order = 0
    for ch in [28, 29, 30, 31, 32, 33, 34, 43, 44, 45, 46]:
        order += 1
        op = OPENINGS[ch]
        av = av_all[ch]
        en = english(ch)
        if ch == 28:   # Mills numbers 1-12 what Geldner numbers 0-11
            en_nums = [v["n"] - 1 for v in en]
        else:
            en_nums = [v["n"] for v in en]
        assert [n for n, _ in av] == en_nums, (ch, [n for n, _ in av], en_nums)
        folios = folio_seq(op["first"], op["last"])
        scans = [scan(f, idx) for f in folios]
        scan_pages = [p for p, _ in scans]
        orig = "<br>".join(f"<sup>{n}</sup>{html.escape(t, quote=False)}" for n, t in av)
        eng = "<br>".join(render_en(v, num) for v, num in zip(en, en_nums))
        first_n, last_n = av[0][0], av[-1][0]
        note = (f"{SHELF}, fol. {op['first']}-{op['last']} ({len(scan_pages)} pages, in order; OPenn images "
                f"{scans[0][1]} to {scans[-1][1]}). In these photographs the Avestan stands upright and the Sanskrit "
                "translation is written upside down; turn the image through 180 degrees to read the Sanskrit. Positions below "
                "(above, below, top, foot) refer to the photograph as shown, with the Avestan upright. "
                f"Checked on the images: opening, {op['open']}. Neryosangh's text as edited by Mills (1894) reads here: "
                f"'{op['ner']}'. Close: {op['close']}. The verses of the chapter run in order across these pages; they "
                "were not placed on single pages. Besides the Avestan, the pages carry Neryosangh's Sanskrit after "
                "every phrase, the rubrics of the recitation and the closing formula of the chapter, none of which "
                "is shown in the text columns.")
        if ch == 46:
            note += (" The manuscript breaks off in 46.19 after 'azi' (gavo azi); the remainder of 46.19 in the Avestan "
                     "and English columns is not on any page of this manuscript.")
        if ch == 28:
            note += (" Verse 0 is the heading formula (yanim mano ...) that Mills prints as his verse 1; the manuscript "
                     "has it, with its Sanskrit, at the foot of fol. 89v and the head of fol. 90r.")
        tid = f"{PREFIX}yasna-{ch}"
        section = {
            "section": f"y{ch}",
            "original_ref": f"Y {ch}.{first_n}-{last_n} (Geldner); {SHELF} fol. {op['first']}-{op['last']}",
            "original_text": orig,
            "text": eng,
            "scan_pages": scan_pages,
            "scan_note": note,
        }
        log[str(ch)] = {"pages": folios, "opening": op["open"], "neryosangh_mills_1894": op["ner"], "close": op["close"]}
        notes = [
            "Avestan: Geldner's text in the avesta.org transliteration; the recitation rubrics '(zot,)' and '(zot u raspi,)' "
            "and the closing formula printed after the chapter are left out. '(2)' after a verse marks that it is recited twice.",
            "English: L. H. Mills, Sacred Books of the East 31 (1887), without his footnotes and chapter summaries; his "
            "headings naming the speakers are printed in italics. Mills prints some letters of Avestan names in italic "
            "type (as in Zarathustra); they are given here in roman type.",
        ]
        if ch == 28:
            notes.append("Mills numbers the verses of Yasna 28 from 1 to 12; here they carry Geldner's numbers 0 to 11, so "
                         "Mills's verse 1 is verse 0.")
        if ch == 29:
            notes.append("Mills places Yasna 29 before Yasna 28 and begins it with the heading '(Homage to you, O Sacred Gathas!)', "
                         "which is kept at verse 1.")
        if ch == 32:
            notes.append("Mills begins Yasna 32 with a bracketed sentence of his own that 'supplies the sense of lost verses'; "
                         "it is kept before verse 1 as printed.")
        if ch == 43:
            notes.append("The transcription used ran verse 11 into verse 10 and read 'II.' for '11.'; the verse is separated "
                         "as printed (p. 103).")
        notes += [f"Corrected against the printed page ({w}): '{a}' to '{b}'." for c, n, a, b, w in ERRATA if c == ch]
        if ch in (28, 34):
            intro_g = ("<p>The Gathas are the five groups of hymns in Old Avestan that Zoroastrian tradition ascribes to "
                       "Zarathustra himself. They stand in the middle of the Yasna, the liturgy of the Zoroastrian "
                       "sacrifice, and are named after the opening words or metre of their first chapter: the "
                       "Ahunavaiti Gatha (Yasna 28-34), the Ushtavaiti (43-46), the Spenta Mainyu (47-50), the "
                       "Vohu Khshathra (51) and the Vahishta Ishti (53). Their date is disputed; most scholars place "
                       "them between about 1500 and 1000 BCE.</p>")
        else:
            intro_g = ""
        intro = (
            intro_g
            + f"<p>{CHAPTER_TITLES[ch].split(': ', 1)[0]} belongs to the {GATHA[ch]} Gatha. "
            + {
                28: "It opens the Gathas with a heading in praise of the thought, word and deed of Zarathustra, and the "
                    "prayer of the worshipper who stretches out his hands to Mazda for the gifts of Righteousness and the Good Mind.",
                29: "The Soul of the Kine complains to the divine beings of the violence done to her and asks for a "
                    "protector; Ahura Mazda names Zarathustra, whom she at first finds too weak.",
                30: "It sets out the doctrine of the two primal spirits, the better and the evil, and the choice that "
                    "each person must make between them.",
                31: "The longest chapter of the Ahunavaiti, it speaks of the teaching to be proclaimed to those who "
                    "have not heard it and of the reward and punishment of the righteous and the wicked.",
                32: "It condemns the Daevas, the gods of the rival cult, and those who follow them.",
                33: "It describes the judgement of the righteous and the wicked and ends with Zarathustra offering his "
                    "own life and body to Mazda.",
                34: "It offers deeds, words and worship to Ahura Mazda and closes the Ahunavaiti Gatha.",
                43: "It opens the second Gatha with the blessing 'Well-being to him through whom well-being comes to "
                    "anyone', and tells how Zarathustra came to know Mazda as bountiful.",
                44: "Almost every verse opens with the question 'This I ask Thee, tell me truly, O Ahura', on the "
                    "creation of the world, the nature of the good religion and the fate of the followers of the Lie.",
                45: "Each verse opens with 'Now I will proclaim', addressing those who have come from near and far.",
                46: "Zarathustra asks to what land he shall flee, since he is driven out by kin and rulers, and names "
                    "the patrons who stand by him.",
            }[ch] + "</p>"
            + f"<p>The manuscript shown is {SHELF}, a Yasna in which every Avestan phrase is followed by the Sanskrit "
              "translation of Neryosangh (Nairyosangha, about the 12th century), written in Devanagari. Geldner, who used "
              "it for his edition as S1, called it an excellent old manuscript; Columbia dates it between 1700 and 1896. "
              "It came to Columbia in 1902 as a gift of Mobed Mancherji Barzoji Pavri to A. V. Williams Jackson. "
              "Its scribe wrote the Sanskrit upside down relative to the Avestan, so that both run from right to "
              "left along the line. "
              + f"This chapter fills fol. {op['first']}-{op['last']}; its opening and close were read on the "
              "photographs, and the whole chapter forms one section listing all its pages.</p>"
            + "<p>The Avestan is Geldner's edition in the avesta.org transliteration; the English is L. H. Mills's "
              "translation in the Sacred Books of the East (1887), without his footnotes.</p>"
        )
        entry = {
            "id": tid, "slug": tid, "title": f"Gathas, {CHAPTER_TITLES[ch]}",
            "language": "Avestan (transliteration) / English",
            "source": (f"{SHELF} (Yasna with Neryosangh's Sanskrit; OPenn, Public Domain Mark) + Geldner's Avestan text "
                       "(avesta.org) + L. H. Mills's English (SBE 31, 1887)"),
            "description": (f"Yasna {ch} of the Gathas of Zarathustra in Avestan and English, shown on the pages of a "
                            "Yasna manuscript with Neryosangh's Sanskrit translation (Columbia University X892.5 Av3 N22)."),
            "introduction": intro,
            "translator_notes": notes,
            "translation": [section],
            "verification": {
                "scan_source": f"Columbia University Rare Book & Manuscript Library via OPenn: {OPENN_HTML}",
                "scan_license": "Creative Commons Public Domain Mark 1.0 (as stated by Columbia University on OPenn)",
                "scan_manuscript": (f"{SHELF}, Yasna with the Sanskrit translation of Neryosangh, 160 leaves (fol. 1-3 and "
                                    "30-31 lost), undated (catalogued 'between 1700 and 1896?'), Geldner's S1; gift of "
                                    "Mobed Mancherji Barzoji Pavri, 1902"),
                "scan_mapping": ("Chapter opening and close read on the images (Neryosangh's Sanskrit, compared with Mills's "
                                 "1894 edition of it; for Yasna 44 also the Avestan); all pages between them listed in "
                                 "order. Log: data/sources/avesta-gathas/columbia_n22/mapping_log.json."),
                "scan_mapping_urls": [OPENN_HTML, f"{OPENN}/data/X892_5_Av3_N22_TEI.xml", MILLS1894],
                "scan_local_paths": scan_pages,
                "original_text_source": ("K. F. Geldner, Avesta: the sacred books of the Parsis (Stuttgart 1886-1896), Yasna; "
                                         "transliteration by Joseph H. Peterson, avesta.org: "
                                         + ("https://www.avesta.org/yasna/y28to34.htm" if ch < 43 else "https://www.avesta.org/yasna/y43to46.htm")),
                "original_text_license": "edition public domain; avesta.org digital transliteration, no license stated",
                "translation_source": ("L. H. Mills, The Zend-Avesta Part III, Sacred Books of the East 31 (Oxford 1887), "
                                       f"pp. {en[0]['pages'][0]}-{en[-1]['pages'][-1]}; transcription from "
                                       f"https://sacred-texts.com/zor/sbe31/{ST_FILES[ch]}, checked word by word against "
                                       f"the page images and OCR of {ARCHIVE_SBE31}"),
                "translation_license": "public domain (1887)",
                "translator": "L. H. Mills (1887)",
                "verified_date": TODAY,
            },
        }
        (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
        rows.append({
            "id": tid, "slug": tid, "order": order, "title": entry["title"], "author_id": "zarathustra",
            "language": "Avestan", "era": "Vedic", "tradition": "zoroastrian", "category": "sacred-text",
            "date_approx": "Old Avestan, c. 1500-1000 BCE (date disputed); manuscript undated (catalogued 1700-1896)",
            "century": -12,
            "source": entry["source"], "description": entry["description"],
            "themes": ["avesta", "gathas", "zoroastrian", "zarathustra", GATHA[ch].lower(), "persia", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": p, "caption": f"X892.5 Av3 N22, fol. {f}"} for p, f in zip(scan_pages, folios)]},
        })
        entries.append(entry)
    (N22 / "mapping_log.json").write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX, "label": "Gathas of Zarathustra (Yasna 28-34, 43-46)",
            "group": "Persia", "date_sort": -1200,
            "author_name": "Zarathustra (Zoroaster), Gathas (Old Avestan)",
            "source_url": OPENN_HTML,
            "critical_edition": "Geldner, Avesta (1886-1896), avesta.org transliteration",
            "translator_name": "L. H. Mills (1887)",
            "original_lang_label": "Avestan · Geldner (transliteration)",
            "original_lang_code": "ae",
            "edition_label": "",
            "search_terms": "gathas gatha zarathustra zoroaster avesta yasna ahunavaiti ushtavaiti ahura mazda neryosangh",
            "description": ("The Ahunavaiti and Ushtavaiti Gathas (Yasna 28-34 and 43-46), the oldest Zoroastrian hymns, "
                            "in Avestan and English, shown on a Yasna manuscript in which every phrase is followed by "
                            "Neryosangh's Sanskrit translation (Columbia University X892.5 Av3 N22)."),
        },
        "texts": rows,
    }
    COLL_FILE.write_text(json.dumps(coll, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {len(entries)} entries")


if __name__ == "__main__":
    build()
