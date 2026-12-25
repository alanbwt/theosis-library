#!/usr/bin/env python3
"""Mencius (孟子) on a Ming bare-text print of 1612, with the received Chinese text and James Legge's English.

Chain of evidence
-----------------
Photographs   National Diet Library (Tokyo), call no. 838-5, 國子監校正四書正文 6卷 (cover title 官板文魁四書正文),
              pid 2538647, public domain (PDM), IIIF. A woodblock print of the bare text (正文) of the Four
              Books in Zhu Xi's arrangement; colophon on the last page: 萬曆壬子歲石馬陳弼廷繡梓 (Wanli renzi,
              1612). Nine columns of eighteen character cells to the page; a ring ○ opens each chapter and
              a small 節 stands between paragraphs; sound glosses sit in the upper margin and in the free
              end of some chapter-final columns. Each IIIF frame is a two-page opening; every page used
              here is cut from its opening (data/sources/mencius/page-crops.json): in Books 1, 6 and 7 as its own
              JPEG, in Books 2 to 5 (openings=True) both pages of an opening together on one JPEG.
Chinese       zh.wikisource 四書章句集註 (維基文庫點校本), 孟子集注 卷一 to 十四: the main text between
              the commentary blocks. Each block of main text is one of Zhu Xi's paragraphs (節), which are
              also the 節 marks of the print and Legge's numbered paragraphs. The transcription slips found
              are corrected against the photograph (ZH_FIX). Revisions: data/sources/mencius/wikisource-zh/revisions.json.
English       James Legge, The Works of Mencius (The Chinese Classics vol. 2, 2nd ed., Oxford 1895), from the
              e-text at nothingistic.org (ed. S. R. McIntyre, 2009), which keeps Legge's chapter and paragraph
              numbers. It was compared word for word with the copy on en.wikisource (which follows the
              Chinese Text Project and writes proper names in pinyin): apart from the spelling of names the
              two agree except for the slips of the e-text corrected here (EN_FIX) after checking each
              against the OCR of the 1895 print at archive.org (chineseclassics02legg).
Mapping       data/sources/mencius/column-heads.tsv records what each column of each page opens with, read
              on the photographs. This script lays the text out in the print's grid and stops unless every
              column opening agrees with that record. A section is the paragraphs that begin on one photograph
              (a page, or an opening in Books 2 to 5); it lists every photograph those paragraphs run onto.

Built: all fourteen parts. Books 1, 6 and 7: 107 single-page images; Books 2 to 5: 68 two-page openings.

Usage
  python3 scripts/import_mencius.py                 # build entries; download any page image not yet present
  python3 scripts/import_mencius.py --no-download   # build entries only (fails if a page image is absent)
  python3 scripts/import_mencius.py --detect-crops DIR   # re-measure the page boxes from 1800 px openings in DIR
"""
import html
import io
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY = "mencius"
SRC = ROOT / "data" / "sources" / KEY
SCANS = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"

PID = "2538647"
NDL_ITEM = f"https://dl.ndl.go.jp/pid/{PID}"
NDL_MANIFEST = f"https://dl.ndl.go.jp/api/iiif/{PID}/manifest.json"
UA = "TheosisLibraryResearch/1.0 (non-commercial reference library)"
CANVAS_W, CANVAS_H = 5508, 5310
COLS, CELLS = 9, 18
LONG_SIDE, QUALITY = 2000, 82
FILE_BUDGET = 187          # 107 single pages, and at most 80 openings
VERIFIED = "2026-12-24"

CJK = re.compile(r"[㐀-鿿豈-﫿\U00020000-\U0002ffff]")

# ---------------------------------------------------------------------------------------------------------
# The fourteen parts. start = (frame, side, columns of the page already taken when this part's first
# column comes); pre = title columns standing before the first chapter on that page.
# nomark  (chapter, paragraph): the print has no 節 mark before this paragraph
# gloss   (chapter, characters, n): n cells of small-character gloss stand before these characters
# omit    (chapter, context, k): the print does not have the k-th character (0-based) of this context
# wide    (chapter, k): the k-th column (0-based) of this chapter holds nineteen characters
# merge   chapter numbers of the Wikisource file to join to the chapter before (a stray blank line)
# openings  one photograph = a two-page opening (a section is what begins on the opening)
# join    (chapter, paragraph): the Wikisource block to join to the block before (no paragraph in Legge)
# ---------------------------------------------------------------------------------------------------------
PARTS = [
    dict(id="1a", ref="1A", book=1, zh="梁惠王章句上", zh_short="梁惠王上", en="King Hui of Liang, Part 1",
         legge_title="Book I, Part I: King Hûi of Liang", chapters=7, jizhu="01", juan="卷一", html=range(1, 5),
         start=(94, "L", 0), pre=("孟子五卷", "梁惠王章句上")),
    dict(id="1b", ref="1B", book=1, zh="梁惠王章句下", zh_short="梁惠王下", en="King Hui of Liang, Part 2",
         legge_title="Book I, Part II: King Hûi of Liang", chapters=16, jizhu="02", juan="卷二", html=range(5, 9),
         start=(102, "L", 0), pre=("梁惠王章句下",), nomark={(4, 9)}),
    dict(id="2a", ref="2A", book=2, zh="公孫丑章句上", zh_short="公孫丑上", en="Gongsun Chou, Part 1",
         legge_title="Book II, Part I: Kung-sun Ch'âu", chapters=9, jizhu="03", juan="卷三", html=range(9, 13),
         start=(112, "R", 5), pre=("公孫丑章句上",), openings=True),
    dict(id="2b", ref="2B", book=2, zh="公孫丑章句下", zh_short="公孫丑下", en="Gongsun Chou, Part 2",
         legge_title="Book II, Part II: Kung-sun Ch'âu", chapters=14, jizhu="04", juan="卷四", html=range(13, 17),
         start=(121, "R", 2), pre=("公孫丑章句下",), openings=True, gloss={(7, "君子不以天下", 1)}),
    dict(id="3a", ref="3A", book=3, zh="滕文公章句上", zh_short="滕文公上", en="Duke Wen of Teng, Part 1",
         legge_title="Book III, Part I: T'ăng Wăn Kung", chapters=5, jizhu="05", juan="卷五", html=range(17, 21),
         start=(129, "R", 5), pre=("滕文公章句上",), openings=True, nomark={(3, 11)}),
    dict(id="3b", ref="3B", book=3, zh="滕文公章句下", zh_short="滕文公下", en="Duke Wen of Teng, Part 2",
         legge_title="Book III, Part II: T'ăng Wăn Kung", chapters=10, jizhu="06", juan="卷六", html=range(21, 25),
         start=(137, "R", 7), pre=("滕文公章句下",), openings=True, nomark={(9, 2)}, omit={(4, "否曰然則", 1)}),
    dict(id="4a", ref="4A", book=4, zh="離婁章句上", zh_short="離婁上", en="Li Lou, Part 1",
         legge_title="Book IV, Part I: Lî Lâu", chapters=28, jizhu="07", juan="卷七", html=range(25, 29),
         start=(146, "L", 0), pre=("孟子卷之六", "離婁章句上"), openings=True),
    dict(id="4b", ref="4B", book=4, zh="離婁章句下", zh_short="離婁下", en="Li Lou, Part 2",
         legge_title="Book IV, Part II: Lî Lâu", chapters=33, jizhu="08", juan="卷八", html=range(29, 33),
         start=(154, "L", 8), pre=("離婁章句下",), openings=True),
    dict(id="5a", ref="5A", book=5, zh="萬章章句上", zh_short="萬章上", en="Wan Zhang, Part 1",
         legge_title="Book V, Part I: Wan Chang", chapters=9, jizhu="09", juan="卷九", html=range(33, 37),
         start=(163, "R", 5), pre=("萬章章句上",), openings=True),
    dict(id="5b", ref="5B", book=5, zh="萬章章句下", zh_short="萬章下", en="Wan Zhang, Part 2",
         legge_title="Book V, Part II: Wan Chang", chapters=9, jizhu="10", juan="卷十", html=range(37, 41),
         start=(172, "R", 0), pre=("萬章章句下",), openings=True),
    dict(id="6a", ref="6A", book=6, zh="告子章句上", zh_short="告子上", en="Gaozi, Part 1",
         legge_title="Book VI, Part I: Kâo Tsze", chapters=20, jizhu="11", juan="卷十一", html=range(41, 45),
         start=(180, "R", 0), pre=()),
    dict(id="6b", ref="6B", book=6, zh="告子章句下", zh_short="告子下", en="Gaozi, Part 2",
         legge_title="Book VI, Part II: Kâo Tsze", chapters=16, jizhu="12", juan="卷十二", html=range(45, 49),
         start=(189, "R", 0), pre=("告子章句下",), gloss={(2, "食粟而已", 1)}, wide={(10, 4), (10, 7)}),
    dict(id="7a", ref="7A", book=7, zh="盡心章句上", zh_short="盡心上", en="Jin Xin, Part 1",
         legge_title="Book VII, Part I: Tsin Sin", chapters=46, jizhu="13", juan="卷十三", html=range(49, 53),
         start=(197, "L", 4), pre=("盡心章句上",), merge=(42,), join={(36, 3)},
         gloss={(36, "王子宮室", 4)}, omit={(41, "似不可及", 2)}),
    dict(id="7b", ref="7B", book=7, zh="盡心章句下", zh_short="盡心下", en="Jin Xin, Part 2",
         legge_title="Book VII, Part II: Tsin Sin", chapters=38, jizhu="14", juan="卷十四", html=range(53, 57),
         start=(206, "L", 5), pre=("盡心章句下",), nomark={(4, 3)},
         gloss={(21, "介然", 1), (21, "為閒不用", 1)}),
]

# Transcription slips in the Wikisource files, each corrected to what the photograph shows.
# The two places in 05 and 06 and the one in 08 where Zhu Xi's commentary stands outside its template are wrapped
# again, so that it is not taken for text of the Mencius.
ZH_FIX = {
    "03": [("禍褔無", "禍福無", "2A4.5: frame 118, right-hand page, column 4"),
           ("自求多褔", "自求多福", "2A4.6: frame 118, right-hand page, column 5")],
    "04": [("於东郭氏", "於東郭氏", "2B2.2: frame 121, left-hand page, column 8"),
           ("公孙丑曰:", "公孫丑曰：", "2B2.2: frame 121, left-hand page, column 8"),
           ("君士語人", "尹士語人", "2B12.1: frame 127, left-hand page, column 9")],
    "05": [("』陽虎，陽貨，", "』{{annotate|陽虎，陽貨，", "3A3.5: commentary, not in the print"),
           ("相反而已矣。夏-{后}-氏", "相反而已矣。}}夏-{后}-氏", "3A3.6: the text resumes here"),
           ("}}余夫", "}}餘夫", "3A3.17: frame 132, left-hand page, column 1"),
           ("井地不鈞，谷祿不平", "井地不均，穀祿不平", "3A3.13: frame 132, right-hand page, column 5"),
           ("末聞下喬木", "未聞下喬木", "3A4.15: frame 135, left-hand page, column 7")],
    "06": [("哉？」羨，延面反", "哉？」{{annotate|羨，延面反", "3B4.3: commentary, not in the print"),
           ("車工也。曰：「梓匠輪輿", "車工也。}}曰：「梓匠輪輿", "3B4.4: the text resumes here"),
           ("丈失生", "丈夫生", "3B3.6: frame 139, right-hand page, column 8")],
    "08": [("甚者。」已，猶太也。楊氏曰：", "甚者。」{{annotate|已，猶太也。楊氏曰：", "4B10: commentary, not in the print"),
           ("不能以是稱之。」\n", "不能以是稱之。」}}\n", "4B10: end of that commentary"),
           ("禽於獸者", "禽獸者", "4B19.1: frame 157, left-hand page, column 4"),
           ("如急去", "如伋去", "4B31.2: frame 162, right-hand page, column 7")],
    "09": [("}}孔子悅於", "}}孔子不悅於", "5A8.3: frame 171, right-hand page, column 2"),
           ("末聞以割烹", "未聞以割烹", "5A7.8: frame 170, left-hand page, column 3"),
           ("周余黎民", "周餘黎民", "5A4.2: frame 166, left-hand page, column 9"),
           ("象憂亦憂，像喜亦喜。」{", "象憂亦憂，象喜亦喜。」{", "5A2.3: frame 164, left-hand page, column 9")],
    "10": [("公養之仕也。於季", "公養之仕。於季", "5B4.7: frame 176, left-hand page, column 1")],
    "11": [("袂諸西方", "決諸西方", "6A2.1: frame 180, right-hand page, column 7 ends 決諸 and column 8 opens 西方則西流")],
    "12": [("征於色", "徵於色", "6B15.3: frame 197, right-hand page, column 9 opens 作徵於色")],
    "14": [("旱干水溢", "旱乾水溢", "7B14.4: frame 208, left-hand page, column 8 reads 然而旱乾水溢")],
}

# Slips of the e-text of Legge, each corrected to the reading of the 1895 print (archive.org OCR,
# chineseclassics02legg) and of the en.wikisource copy.
EN_FIX = {
    "1a": [("The kind said,", "The king said,"), ("hundred mâ,", "hundred mâu,"), ("neither from hunder nor", "neither from hunger nor"),
           ("educatlon", "education")],
    "2a": [("in th government", "in the government"), ("w1th rain", "with rain"), ("ofthe T", "of the T")],
    "2b": [("Ch'i, I had", "Ch'î, I had"), ("only ?", "only?")],
    "3a": [("T'Ang", "T'ang"), ("Hwâ'i", "Hwâi"), ("Chung-nE", "Chung-nî")],
    "4a": [("be cannot preserve the throne", "he cannot preserve the throne"),
           ("be cannot preserve his four", "he cannot preserve his four"), ("plince", "prince"), ("benevolent ?", "benevolent?"),
           ("Châ'u", "Châu"), ("Tsing Hsî", "Tsang Hsî"), ("Tsing-tsze", "Tsang-tsze"), ("greatest ?", "greatest?")],
    "4b": [("playiDg", "playing")],
    "5a": [("threee", "three"), ("Shun ?", "Shun?")],
    "5b": [("Liü-hsiâ", "Liû-hsiâ"), ("fiftylî", "fifty lî")],
    "6b": [("a second time, be was", "a second time, he was"), ("principalily", "principality"), ("sayinq", "saying")],
    "7a": [("giin", "gain")],
}
EN_DROP = ["[Editor's Note: This chapter continues next page.]"]

# Things seen on the print that a reader comparing the photograph with the text should know.
# (part, chapter, paragraph) -> sentence added to the note of the section holding that paragraph.
OBSERVED = {
    ("1b", 4, 9): "The print has no 節 mark before paragraph 4.9 (惟君所行也); the division there follows Zhu Xi and Legge.",
    ("2b", 7, 2): "In paragraph 7.2 the print has one character more than the text shown: 吾聞之也君子 for 吾聞之君子.",
    ("3a", 3, 11): "The print has no 節 mark before paragraph 3.11 (有王者起); the division there follows Zhu Xi and Legge.",
    ("3b", 4, 5): "In paragraph 4.5 the print does not have the 曰 of the text shown before 然則子非食志也.",
    ("3b", 9, 2): "The print has no 節 mark before paragraph 9.2 (天下之生久矣); the division there follows Zhu Xi and Legge.",
    ("6b", 2, 2): "In paragraph 2.2 a small 句 (pause) mark takes one cell before 食粟而已.",
    ("6b", 10, 4): "On frame 195, left-hand page, columns 4 and 7 each hold nineteen characters (二十 is cut small in column 4; column 7 is cut close so that the chapter ends with the column).",
    ("6a", 1, 1): "The heading 告子章句上 is the last column of frame 179, left-hand page, which is not among the images here.",
    ("7a", 36, 2): "In paragraph 36.2 a small-character note of seven characters (張鄒皆云羨文也) follows 孟子曰 and takes four cells; the print has no 節 mark there.",
    ("7a", 41, 1): "In paragraph 41.1 the print reads 似不及也, without the 可 of the text shown (似不可及也).",
    ("7b", 4, 3): "The print has no 節 mark before paragraph 4.3 (南面而征); the division there follows Zhu Xi and Legge.",
    ("7b", 21, 1): "In chapter 21 small 句 (pause) marks take one cell each after 蹊閒 and after 成路.",
    ("7b", 37, 10): "In paragraph 37.10 the print reads 萬章曰 where the text shown has 萬子曰 (frame 214, right-hand page, column 4).",
}


LOST_NOTE = "The characters in square brackets are lost on this copy and are supplied from the received text."

# What was seen on a page as a whole: (paragraph it touches, sentence). Added to the section of that page and to
# the section that holds the paragraph. 〓 in the print_form field of
# column-heads.tsv = a cell that cannot be read on the photograph.
PAGE_OBSERVED = {
    (204, "L"): ((35, 6), "On frame 204, left-hand page, column 1, the two cells after 負而 are blank in this copy (written 〓〓 in these notes); the received text has 逃遵 there, in paragraph 35.6. " + LOST_NOTE),
    (207, "L"): ((6, 1), "On frame 207, left-hand page, column 6, a paper repair covers the two characters after ○孟子 (written 〓〓 in these notes; 曰舜 in the received text of paragraph 6). " + LOST_NOTE),
}
# The same for the parts shown as openings: (part, frame) -> [(paragraph it touches or None, sentence)].
OPENING_OBSERVED = {
    ("2a", 112): [((1, 2), "On the right-hand page, the first two cells of column 9 are not printed in this copy, only the pale offset of "
                           "another page shows there (written 〓〓 in these notes); the received text has 而已 there, in paragraph 1.2. " + LOST_NOTE)],
    ("3b", 145): [(None, "On the left-hand page columns 5 to 8 are empty and column 9 carries the end title 上孟五卷終.")],
    ("4a", 146): [(None, "The right-hand page has no text of its own, only the mirror offset of the page before it.")],
    ("4b", 155): [(None, "The title 離婁章句下 is the last column of frame 154, left-hand page."),
                  ((1, 3), "On the right-hand page, column 3, a solid black block is printed after 千有餘 where the received text of "
                           "paragraph 1.3 has 里. " + LOST_NOTE)],
    ("5b", 174): [(None, "On the left-hand page a black block fills the last cell of column 8, where the 節 mark before the next paragraph belongs.")],
    ("5b", 179): [(None, "Column 9 of the left-hand page carries the heading of the next part, 告子章句上.")],
}
# The characters named there, bracketed in the Chinese: part -> [(page, column, characters)].
LOST = {
    "2a": [((112, "R"), 9, "而已")],
    "4b": [((155, "R"), 3, "里")],
    "7a": [((204, "L"), 1, "逃遵")],
    "7b": [((207, "L"), 6, "曰舜")],
}


def cj(s):
    return "".join(CJK.findall(s))


def esc(s):
    return html.escape(s, quote=False)


def lost_marks(cols, lost, pars, key):
    """lost = [((frame, side), column, characters)], read on the photographs -> {id(par): set of character indexes}.
    The characters
    must close that column of the layout or stand in it once. key(par) gives the (chapter, blocks) of a paragraph."""
    count, where = {}, {}
    for ci, c in enumerate(cols):
        for i, (ch, u, k) in enumerate(c.get("cells", ())):
            if CJK.fullmatch(ch) and ch != "節":
                p = next(p for p in pars if key(p)[0] == u and k in key(p)[1])
                where[(ci, i)] = (p, count.get(id(p), 0))
                count[id(p)] = count.get(id(p), 0) + 1
    out = {}
    for page, col, run in lost:
        ci = next(i for i, c in enumerate(cols) if c["page"] == page and c["col"] == col)
        s = "".join(c[0] for c in cols[ci]["cells"])
        if not s.endswith(run) and s.count(run) != 1:
            sys.exit(f"lost characters {run!r}: found {s.count(run)} times in frame {page} column {col}")
        for i in range(s.rindex(run), s.rindex(run) + len(run)):
            p, n = where[(ci, i)]
            if cj(p["zh"])[n] != s[i]:
                sys.exit(f"lost characters {run!r}: layout and text disagree")
            out.setdefault(id(p), set()).add(n)
    return out


def bracketed(zh, marks):
    """The paragraph with each run of lost characters in square brackets; the modern punctuation stays outside them."""
    out, n, is_open = [], 0, False
    for ch in zh:
        lost = False
        if CJK.fullmatch(ch):
            lost = n in marks
            n += 1
        if lost != is_open:
            out.append("[" if lost else "]")
            is_open = lost
        out.append(ch)
    return "".join(out) + ("]" if is_open else "")


# ---------------------------------------------------------------------------------------------------------
# Chinese: main text of the punctuated 集注 on Wikisource, split into chapters and paragraphs
# ---------------------------------------------------------------------------------------------------------
def split_annotate(s, name="annotate"):
    """-> list of main-text segments standing between {{annotate|...}} blocks (brace-matched)."""
    segs, i, n, buf = [], 0, len(s), []
    opener = "{{" + name + "|"
    while i < n:
        if s.startswith(opener, i):
            segs.append("".join(buf)); buf = []
            depth, i = 1, i + 2
            while i < n and depth:
                if s.startswith("{{", i): depth += 1; i += 2
                elif s.startswith("}}", i): depth -= 1; i += 2
                else: i += 1
        else:
            buf.append(s[i]); i += 1
    segs.append("".join(buf))
    return segs


def clean_zh(x):
    x = re.sub(r"\{\{gap[^{}]*\}\}", "", x)
    x = re.sub(r"-\{(.*?)\}-", r"\1", x)
    x = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", x)
    x = re.sub(r"\[\[([^\]]*)\]\]", r"\1", x)
    x = re.sub(r"\{\{[^{}]*\}\}", "", x)
    x = re.sub(r"<[^>]+>", "", x)
    x = x.replace("'''", "").replace("''", "")
    x = re.sub(r"〔[一二三四五六七八九十]+〕", "", x)      # collation-note markers of the Wikisource edition
    return re.sub(r"[\s　]+", "", x)


def zh_chapters(part, base=None):
    """-> list (one per chapter) of lists of paragraph strings, punctuated."""
    path = (base or SRC) / "wikisource-zh" / f"jizhu-{part['jizhu']}.wiki"
    s = path.read_text(encoding="utf-8")
    for old, new, _why in ZH_FIX.get(part["jizhu"], []):
        if s.count(old) != 1:
            sys.exit(f"ZH_FIX: {old!r} occurs {s.count(old)} times in {path.name}")
        s = s.replace(old, new)
    body = s[s.index("}}\n") + 3:]
    chapters = []
    for para in re.split(r"\n\s*\n", body):
        para = "\n".join(l for l in para.split("\n") if not re.match(r"\s*=+.*=+\s*$", l))
        jies = [clean_zh(x) for x in split_annotate(para)]
        jies = [j for j in jies if CJK.search(j)]
        if jies:
            chapters.append(jies)
    for m in sorted(part.get("merge", ()), reverse=True):
        chapters[m - 2] = chapters[m - 2] + chapters[m - 1]
        del chapters[m - 1]
    if len(chapters) != part["chapters"]:
        sys.exit(f"{part['ref']}: {len(chapters)} chapters in the Chinese, expected {part['chapters']}")
    return chapters


# ---------------------------------------------------------------------------------------------------------
# English: Legge 1895 from the nothingistic.org e-text
# ---------------------------------------------------------------------------------------------------------
def roman(s):
    v = {"I": 1, "V": 5, "X": 10, "L": 50}
    t = p = 0
    for ch in reversed(s):
        x = v[ch]
        t += x if x >= p else -x
        p = max(p, x)
    return t


def legge_chapters(part, base=None, prefix="mencius", fixes=None):
    """-> {chapter: {"summary": str, "pars": [[number, [(kind, body)...]], ...]}}; kind is prose or verse."""
    chs, cur = {}, None
    fixes = EN_FIX.get(part["id"], []) if fixes is None else fixes
    used = {old: 0 for old, _ in fixes}
    for n in part["html"]:
        s = ((base or SRC) / "legge-nothingistic" / f"{prefix}{n:02d}.html").read_text(encoding="latin-1")
        c = s[s.index('<div id="content">'):s.index('<div id="navigation">')]
        for m in re.finditer(r"<h3[^>]*>\s*Chapter\s+([IVXL]+|\d+)\.?\s*</h3>|<h4>(.*?)</h4>|<p([^>]*)>(.*?)</p>", c, re.S):
            if m.group(1):
                cur = int(m.group(1)) if m.group(1).isdigit() else roman(m.group(1))
                chs.setdefault(cur, {"summary": "", "pars": []})
                continue
            if m.group(2) is not None:
                chs[cur]["summary"] = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", m.group(2)))).strip()
                continue
            verse = "noindent" in m.group(3)
            raw = m.group(4)
            if verse:
                lines = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip()
                         for x in re.split(r"<br\s*/?>", raw)]
                for old, new in fixes:
                    used[old] += sum(l.count(old) for l in lines)
                    lines = [l.replace(old, new) for l in lines]
                blk = ("verse", [l for l in lines if l])
            else:
                t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", raw))).strip()
                for d in EN_DROP:
                    t = t.replace(d, "").strip()
                for old, new in fixes:
                    if old in t:
                        used[old] += t.count(old)
                        t = t.replace(old, new)
                if not t:
                    continue
                blk = ("prose", t)
            pars = chs[cur]["pars"]
            if not verse:
                mm = re.match(r"(\d+)\.?\s+(?=\S)(.*)$", blk[1], re.S)
                if mm and int(mm.group(1)) == len(pars) + 1:
                    pars.append([int(mm.group(1)), [("prose", mm.group(2))]])
                    continue
            if not pars:
                pars.append([1, [blk]])
            else:
                pars[-1][1].append(blk)
    for old, n in used.items():
        if n != 1:
            sys.exit(f"EN_FIX: {old!r} applied {n} times in part {part['id']}")
    return chs


def en_par_html(blocks):
    out = []
    for kind, b in blocks:
        out.append(esc(b) if kind == "prose" else "<br>".join(esc(l) for l in b))
    return "<br>".join(out)


# ---------------------------------------------------------------------------------------------------------
# Layout: the text set out in the print's grid, checked against the column openings read on the photographs
# ---------------------------------------------------------------------------------------------------------
def load_heads(base=None):
    heads = {}
    for line in ((base or SRC) / "column-heads.tsv").read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#") or line.startswith("frame\t"):
            continue
        f = line.split("\t")
        heads[(int(f[0]), f[1], int(f[2]))] = {"part": f[3], "head": f[4], "print": f[5] if len(f) > 5 else ""}
    return heads


def next_page(frame, side):
    return (frame + 1, "R") if side == "L" else (frame, "L")


def layout(part, zh):
    """-> columns: list of dict(page=(frame, side), col=1..9, cells=[(char, chapter, paragraph)])."""
    cols = []
    for t in part["pre"]:
        cols.append([(t if t.startswith("N:") else "T:" + t, 0, 0)])
    nomark = set(part.get("nomark", ())) | set(part.get("join", ()))
    for ci, jies in enumerate(zh, 1):
        cells = [("○", ci, 0)]
        for k, j in enumerate(jies, 1):
            if k > 1 and (ci, k) not in nomark:
                cells.append(("節", ci, k))
            cells.extend((ch, ci, k) for ch in CJK.findall(j))
        s = "".join(c[0] for c in cells)
        for (c, chars, n) in part.get("gloss", ()):
            if c == ci:
                i = s.index(chars)
                cells[i:i] = [("□", ci, cells[i][2])] * n
                s = "".join(x[0] for x in cells)
        for (c, ctx, k) in part.get("omit", ()):
            if c == ci:
                i = s.index(ctx) + k
                del cells[i]
                s = "".join(x[0] for x in cells)
        i = k = 0
        while i < len(cells):
            n = CELLS + (1 if (ci, k) in part.get("wide", ()) else 0)
            cols.append(cells[i:i + n])
            i += n
            k += 1
        for t in part.get("notes_after", {}).get(ci, ()):      # indented columns of Zhu Xi's remarks (Great Learning, Mean)
            cols.append([("N:" + t, 0, 0)])
    out = []
    frame, side, taken = part["start"]
    for c in cols:
        if taken == COLS:
            frame, side = next_page(frame, side)
            taken = 0
        taken += 1
        out.append({"page": (frame, side), "col": taken, "cells": c})
    return out


def head_of(col):
    return "".join(c[0] for c in col["cells"][:5])


def check_layout(part, cols, heads):
    seen = 0
    for c in cols:
        k = (c["page"][0], c["page"][1], c["col"])
        rec = heads.get(k)
        if rec is None or rec["part"] != part["ref"]:
            sys.exit(f"{part['ref']}: no column-heads record for frame {k[0]} {k[1]} column {k[2]}")
        if rec["head"] != head_of(c):
            sys.exit(f"{part['ref']}: frame {k[0]} {k[1]} column {k[2]}: text gives {head_of(c)!r}, "
                     f"the photograph was read as {rec['head']!r}")
        seen += 1
    want = sum(1 for r in heads.values() if r["part"] == part["ref"])
    if seen != want:
        sys.exit(f"{part['ref']}: {seen} columns laid out, {want} recorded")


# ---------------------------------------------------------------------------------------------------------
# Page images
# ---------------------------------------------------------------------------------------------------------
def side_word(side):
    return "right-hand" if side == "R" else "left-hand"


def scan_rel(page):
    return f"{KEY}/ndl{PID}-{page[0]:03d}{page[1].lower()}.jpg"


def page_label(page):
    if not page[1]:                                       # a two-page opening
        return f"frame {page[0]} (two-page opening)"
    return f"frame {page[0]}, {side_word(page[1])} page"


def detect_crops(openings_dir, frames, out_path):
    """Measure the paper edges and the fold on 1800 px openings (c094.jpg ...) and write the page boxes."""
    import numpy as np
    from PIL import Image
    boxes = {}
    for n in frames:
        im = Image.open(Path(openings_dir) / f"c{n:03d}.jpg").convert("RGB")
        W, H = im.size
        a = np.asarray(im).astype(float)
        paper = (a[:, :, 0] > 150) & (a[:, :, 0] - a[:, :, 2] > 20)
        xs = np.where(paper.mean(axis=0) > 0.5)[0]
        ys = np.where(paper.mean(axis=1) > 0.5)[0]
        x0, x1, y0, y1 = xs.min() / W, xs.max() / W, ys.min() / H, ys.max() / H
        fold = (x0 + x1) / 2 - 0.001          # the two leaves are equally wide; the fold is the middle of the paper
        ya, yb = max(0.0, y0 - 0.006), min(1.0, y1 + 0.006)
        boxes[f"{n}R"] = {"box": [round((fold - 0.004) * CANVAS_W), round(ya * CANVAS_H),
                                  round(min(1.0, x1 + 0.006) * CANVAS_W), round(yb * CANVAS_H)],
                          "fold": round(fold * CANVAS_W)}
        boxes[f"{n}L"] = {"box": [round(max(0.0, x0 - 0.006) * CANVAS_W), round(ya * CANVAS_H),
                                  round((fold + 0.004) * CANVAS_W), round(yb * CANVAS_H)],
                          "fold": round(fold * CANVAS_W)}
    Path(out_path).write_text(json.dumps(boxes, indent=1, sort_keys=True) + "\n")
    return boxes


def with_openings(crops):
    """The page boxes plus, under the bare frame number, the box that takes both pages of an opening."""
    out = dict(crops)
    for k in crops:
        if k.endswith("R") and k[:-1] + "L" in crops:
            r, l = crops[k]["box"], crops[k[:-1] + "L"]["box"]
            out[k[:-1]] = {"box": [l[0], min(l[1], r[1]), r[2], max(l[3], r[3])]}
    return out


def ensure_scans(pages, crops, scans_dir=None, pid=PID, download=True):
    from PIL import Image
    scans_dir = scans_dir or SCANS
    scans_dir.mkdir(parents=True, exist_ok=True)
    for page in pages:
        dest = ROOT / "site" / "assets" / "scans" / scan_rel_for(scans_dir, pid, page)
        if dest.exists() and dest.stat().st_size > 10_000:
            continue
        if not download:
            sys.exit(f"page image absent: {dest}")
        x1, y1, x2, y2 = crops[f"{page[0]}{page[1]}"]["box"]
        w, h = x2 - x1, y2 - y1
        size = f",{LONG_SIDE + 200}" if h >= w else f"{LONG_SIDE + 200},"
        url = f"https://dl.ndl.go.jp/api/iiif/{pid}/R{page[0]:07d}/{x1},{y1},{w},{h}/{size}/0/default.jpg"
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                data = urllib.request.urlopen(req, timeout=180).read()
                break
            except Exception as e:                      # the library asks clients to slow down now and then
                wait = 20 * (attempt + 1)
                print(f"  {page}: {e}; waiting {wait}s", flush=True)
                time.sleep(wait)
        else:
            sys.exit(f"could not fetch {url}")
        im = Image.open(io.BytesIO(data)).convert("RGB")
        if max(im.size) > LONG_SIDE:
            r = LONG_SIDE / max(im.size)
            im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
        im.save(dest, "JPEG", quality=QUALITY, optimize=True)
        print(f"  saved {dest.name} {im.size}", flush=True)
        time.sleep(1.5)


def scan_rel_for(scans_dir, pid, page):
    return f"{Path(scans_dir).name}/ndl{pid}-{page[0]:03d}{page[1].lower()}.jpg"


# ---------------------------------------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------------------------------------
def label(ch, par, npars):
    return f"{ch}" if npars == 1 else f"{ch}.{par}"


def variants_on(page, heads, part_ref):
    out = []
    for col in range(1, COLS + 1):
        r = heads.get((page[0], page[1], col))
        if r and r["part"] == part_ref and r["print"]:
            diffs = [(a, b) for a, b in zip(r["print"], r["head"]) if a != b and a != "〓"]
            for a, b in diffs:
                out.append(f"‹{a}› for ‹{b}› (column {col})")
    return out


def build_part(part, heads, crops):
    zh = zh_chapters(part)
    en = legge_chapters(part)
    cols = layout(part, zh)
    check_layout(part, cols, heads)

    # paragraphs as shown: the Wikisource blocks, with the joins that Legge's numbering needs
    pars = []                                    # dict(ch, par, n, zh, en, first=(page, col, kind), last=page)
    join = part.get("join", set())
    for ci, jies in enumerate(zh, 1):
        shown = []
        for k, j in enumerate(jies, 1):
            if (ci, k) in join:
                shown[-1]["zh"] += j
                shown[-1]["blocks"].append(k)
            else:
                shown.append({"zh": j, "blocks": [k]})
        lp = en[ci]["pars"]
        if len(lp) != len(shown):
            sys.exit(f"{part['ref']} chapter {ci}: {len(shown)} Chinese paragraphs, {len(lp)} in Legge")
        for i, sh in enumerate(shown, 1):
            if lp[i - 1][0] != i:
                sys.exit(f"{part['ref']} chapter {ci}: Legge's paragraph numbers do not run 1..n")
            pars.append({"ch": ci, "par": i, "n": len(shown), "zh": sh["zh"], "blocks": set(sh["blocks"]),
                         "en": en_par_html(lp[i - 1][1])})
    # where each paragraph begins and ends on the print
    for p in pars:
        first = last = None
        for c in cols:
            for idx, (chv, ci, k) in enumerate(c["cells"]):
                if ci == p["ch"] and k in p["blocks"] and CJK.fullmatch(chv):
                    if first is None:
                        first = (c["page"], c["col"], idx)
                    last = c["page"]
        if first is None:
            sys.exit(f"{part['ref']} {p['ch']}.{p['par']}: not found in the layout")
        p["first"], p["last"] = first, last

    marks = lost_marks(cols, LOST.get(part["id"], ()), pars, lambda p: (p["ch"], p["blocks"]))

    if part.get("openings"):
        return opening_sections(part, heads, cols, pars, marks, zh, en)

    page_cols = {}
    for c in cols:
        page_cols.setdefault(c["page"], []).append(c)
    pages = list(page_cols)                      # reading order
    order = {pg: i for i, pg in enumerate(pages)}

    sections = []
    for pg in pages:
        mine = [p for p in pars if p["first"][0] == pg]
        if not mine:
            continue
        end = max(order[p["last"]] for p in mine)
        span = pages[order[pg]:end + 1]
        refs = [f"{part['ref']}{label(p['ch'], p['par'], p['n'])}" for p in mine]
        ref = refs[0] if len(refs) == 1 else f"{refs[0]} to {refs[-1]}"
        pc = page_cols[pg]
        r1 = heads[(pg[0], pg[1], pc[0]["col"])]
        r9 = heads[(pg[0], pg[1], pc[-1]["col"])]
        h1 = (r1["print"] or r1["head"]).replace("T:", "")
        h9 = (r9["print"] or r9["head"]).replace("T:", "")
        note = [f"NDL 838-5 (print of 1612), {page_label(pg)}: nine columns of eighteen character cells, the bare text with a ring ○ "
                f"before each chapter and a small 節 between paragraphs; sound glosses in the upper margin."]
        if pc[0]["col"] == 1 and pc[-1]["col"] == COLS:
            note.append(f"Checked on the image: column 1 opens ‹{h1}›, column 9 opens ‹{h9}›.")
        else:
            note.append(f"Checked on the image: this part's text fills columns {pc[0]['col']} to {pc[-1]['col']}; "
                        f"column {pc[0]['col']} opens ‹{h1}›, column {pc[-1]['col']} opens ‹{h9}›.")
        titles = [c for c in pc if c["cells"][0][0].startswith("T:")]
        for c in titles:
            note.append(f"Column {c['col']} carries the title {c['cells'][0][0][2:]}.")
        other = sorted({heads[(pg[0], pg[1], k)]["part"] for k in range(1, COLS + 1)
                        if (pg[0], pg[1], k) in heads and heads[(pg[0], pg[1], k)]["part"] != part["ref"]})
        for o in other:
            ks = [k for k in range(1, COLS + 1) if (pg[0], pg[1], k) in heads and heads[(pg[0], pg[1], k)]["part"] == o]
            if o == "colophon":
                note.append("The rest of the page is the printer's colophon in a cartouche: 萬曆壬子歲石馬陳弼廷繡梓 (Wanli renzi year, 1612).")
            else:
                what = {"2A": "the title and opening of the next part, 公孫丑章句上"}.get(o, f"part {o} of the Mencius")
                note.append(f"Columns {ks[0]} to {ks[-1]} carry {what}.")
        f = mine[0]["first"]
        fcol = next(c for c in pc if c["col"] == f[1])
        lab = label(mine[0]["ch"], mine[0]["par"], mine[0]["n"])
        if f[2] == 1 and fcol["cells"][0][0] == "○":
            note.append(f"Paragraph {lab} begins at the ring ○ that opens column {f[1]}.")
        elif f[2] == 0:
            note.append(f"Paragraph {lab} begins at the top of column {f[1]}.")
        else:
            mark = fcol["cells"][f[2] - 1][0]
            where = "after the 節 mark" if mark == "節" else ("after the ring ○" if mark == "○" else "part-way down")
            note.append(f"Paragraph {lab} begins {where} in column {f[1]}, which opens ‹{(heads[(pg[0], pg[1], f[1])]['print'] or head_of(fcol))}›.")
        before = [p for p in pars if order[p["first"][0]] < order[pg] and order[p["last"]] >= order[pg]]
        if before:
            b = before[-1]
            note.append(f"The page opens with the end of paragraph {label(b['ch'], b['par'], b['n'])}, which is given under {page_label(b['first'][0])}.")
        if len(span) > 1:
            lastp = [p for p in mine if p["last"] != pg][-1]
            note.append(f"Paragraph {label(lastp['ch'], lastp['par'], lastp['n'])} runs on to " + " and ".join(page_label(x) for x in span[1:]) + ".")
        va = variants_on(pg, heads, part["ref"])
        if va:
            note.append("At column openings the print writes " + ", ".join(va) + ".")
        for p in mine:
            ob = OBSERVED.get((part["id"], p["ch"], p["par"]))
            if ob:
                note.append(ob)
        for x in span:
            if x in PAGE_OBSERVED:
                par, text = PAGE_OBSERVED[x]
                if x == pg or any((p["ch"], p["par"]) == par for p in mine):
                    note.append(text)
        sections.append({
            "section": f"c{pg[0]}{pg[1].lower()}",
            "original_ref": f"Mencius {ref}; NDL 838-5 {page_label(pg)}",
            "original_text": "".join(f"<p><sup>{label(p['ch'], p['par'], p['n'])}</sup>{esc(bracketed(p['zh'], marks.get(id(p), ())))}</p>" for p in mine),
            "text": "".join(f"<p><sup>{label(p['ch'], p['par'], p['n'])}</sup>{p['en']}</p>" for p in mine),
            "scan_pages": [scan_rel(x) for x in span],
            "scan_note": " ".join(note),
        })
    for k in OBSERVED:
        if k[0] == part["id"] and not any(p["ch"] == k[1] and p["par"] == k[2] for p in pars):
            sys.exit(f"OBSERVED {k}: no such paragraph")
    return {"part": part, "pages": pages, "sections": sections, "pars": pars, "zh": zh, "en": en}


def opening_sections(part, heads, cols, pars, marks, zh, en):
    """Parts shown as two-page openings: a section is the paragraphs that begin on one opening."""
    page_cols = {}
    for c in cols:
        page_cols.setdefault(c["page"], []).append(c)
    frames = sorted({pg[0] for pg in page_cols})
    sections = []
    for n in frames:
        mine = [p for p in pars if p["first"][0][0] == n]
        if not mine:                                      # only the title of part 4B, at the foot of the opening before
            if any(c["cells"][0][2] for s in "RL" for c in page_cols.get((n, s), ())):
                sys.exit(f"{part['ref']}: no paragraph begins on frame {n}")
            continue
        end = max(p["last"][0] for p in mine)
        if end > n + 1:
            sys.exit(f"{part['ref']}: a paragraph of frame {n} runs over more than two openings")
        span = [(x, "") for x in range(n, end + 1)]
        refs = [f"{part['ref']}{label(p['ch'], p['par'], p['n'])}" for p in mine]
        ref = refs[0] if len(refs) == 1 else f"{refs[0]} to {refs[-1]}"
        note = [f"NDL 838-5 (print of 1612), {page_label((n, ''))}; the right-hand page is read first. Nine columns of eighteen character cells "
                "to the page, the bare text with a ring ○ before each chapter and a small 節 between paragraphs; sound glosses in the upper margin."]
        for side in "RL":
            pc = page_cols.get((n, side))
            if not pc:
                continue
            opens = []
            for c in (pc[0], pc[-1]):
                r = heads[(n, side, c["col"])]
                opens.append(f"column {c['col']} opens ‹{(r['print'] or r['head']).replace('T:', '')}›")
            fills = "" if (pc[0]["col"], pc[-1]["col"]) == (1, COLS) else f"this part fills columns {pc[0]['col']} to {pc[-1]['col']}; "
            note.append(f"Checked on the image, {side_word(side)} page: {fills}{', '.join(opens) if len(pc) > 1 else opens[0]}.")
            for c in pc:
                if c["cells"][0][0].startswith("T:"):
                    note.append(f"Column {c['col']} of the {side_word(side)} page carries the title {c['cells'][0][0][2:]}.")
        for side in "RL":
            others = {}
            for k in range(1, COLS + 1):
                r = heads.get((n, side, k))
                if r and r["part"] != part["ref"] and re.fullmatch(r"\d[AB]", r["part"]):
                    others.setdefault(r["part"], []).append(k)
            for o, ks in others.items():
                h = heads[(n, side, ks[0])]["head"]
                what = f"carries the title of part {o}, {h[2:]}" if h.startswith("T:") else f"carries part {o} of the Mencius"
                note.append(f"On the {side_word(side)} page, " + (f"column {ks[0]} {what}." if len(ks) == 1 else
                            f"columns {ks[0]} to {ks[-1]} carry part {o} of the Mencius."))
        pg, col, idx = mine[0]["first"]
        fcol = next(c for c in page_cols[pg] if c["col"] == col)
        rec = heads[(pg[0], pg[1], col)]
        mark = fcol["cells"][idx - 1][0] if idx else ""
        lab = label(mine[0]["ch"], mine[0]["par"], mine[0]["n"])
        at = f"column {col} of the {side_word(pg[1])} page"
        if not idx:
            note.append(f"Paragraph {lab} begins at the top of {at}.")
        elif idx == 1 and mark == "○":
            note.append(f"Paragraph {lab} begins at the ring ○ that opens {at}.")
        else:
            where = {"節": "after the 節 mark", "○": "after the ring ○"}.get(mark, "part-way down")
            note.append(f"Paragraph {lab} begins {where} in {at}, which opens ‹{rec['print'] or rec['head']}›.")
        before = [p for p in pars if p["first"][0][0] < n <= p["last"][0]]
        if before:
            b = before[-1]
            note.append(f"The photograph opens with the end of paragraph {label(b['ch'], b['par'], b['n'])}, which is given under frame {b['first'][0][0]}.")
        if len(span) > 1:
            q = [p for p in mine if p["last"][0] != n][-1]
            note.append(f"Paragraph {label(q['ch'], q['par'], q['n'])} runs on to frame {end}, {side_word(q['last'][1])} page.")
        va = [f"{side_word(side)} page: {', '.join(v)}" for side in "RL" for v in [variants_on((n, side), heads, part["ref"])] if v]
        if va:
            note.append("At column openings the print writes, " + "; ".join(va) + ".")
        note.extend(OBSERVED[k] for p in mine for k in [(part["id"], p["ch"], p["par"])] if k in OBSERVED)
        for x in range(n, end + 1):
            for par, text in OPENING_OBSERVED.get((part["id"], x), ()):
                if x == n:
                    note.append(text)
                elif any((p["ch"], p["par"]) == par for p in mine):
                    note.append(f"On frame {x}: {text[0].lower()}{text[1:]}")
        sections.append({
            "section": f"c{n}",
            "original_ref": f"Mencius {ref}; NDL 838-5 {page_label((n, ''))}",
            "original_text": "".join(f"<p><sup>{label(p['ch'], p['par'], p['n'])}</sup>{esc(bracketed(p['zh'], marks.get(id(p), ())))}</p>" for p in mine),
            "text": "".join(f"<p><sup>{label(p['ch'], p['par'], p['n'])}</sup>{p['en']}</p>" for p in mine),
            "scan_pages": [scan_rel(x) for x in span],
            "scan_note": " ".join(note),
        })
    for k in OBSERVED:
        if k[0] == part["id"] and not any((p["ch"], p["par"]) == k[1:] for p in pars):
            sys.exit(f"OBSERVED {k}: no such paragraph")
    return {"part": part, "pages": [(int(s["section"][1:]), "") for s in sections], "ends": (cols[0]["page"], cols[-1]["page"]),
            "sections": sections, "pars": pars, "zh": zh, "en": en}


SOURCE_LINE = ("National Diet Library 838-5 (國子監校正四書正文, bare-text print of the Four Books, 1612) + Wikisource "
               "received text (四書章句集註) + James Legge's English (1895)")


def entry_json(b):
    part = b["part"]
    eid = f"verified-{KEY}-{part['id']}"
    npar = len(b["pars"])
    nchar = sum(len(cj(p["zh"])) for p in b["pars"])
    first, last = b.get("ends") or (b["pages"][0], b["pages"][-1])
    opening = bool(part.get("openings"))
    title = f"Mencius, Book {part['ref']}: {part['en']} 孟子·{part['zh_short']} (Ming print of 1612)"
    desc = (f"Book {part['ref']} of the Mencius ({part['zh_short']}, {part['chapters']} chapters) {'opening by opening' if opening else 'page by page'} on a bare-text "
            f"print of the Four Books dated 1612 in the National Diet Library, Tokyo, with the received Chinese text and James Legge's English.")
    intro = (
        f"<p>Book {part['ref']} of the <em>Mencius</em> (孟子), {part['zh']}: {part['chapters']} chapters, {npar} paragraphs, "
        f"{nchar:,} characters. Legge's title is “{esc(part['legge_title'])}”.</p>"
        "<p>It is shown on a woodblock print of the bare text (正文) of the Four Books in Zhu Xi's arrangement, "
        "國子監校正四書正文 (cover title 官板文魁四書正文), National Diet Library, Tokyo, call no. 838-5. The colophon on the "
        "last page reads 萬曆壬子歲石馬陳弼廷繡梓, the renzi year of Wanli, 1612. Each page has nine columns of eighteen "
        "large characters. A ring ○ opens each chapter and a small 節 marks each paragraph; these are Zhu Xi's "
        "paragraphs, which Legge numbers. Small sound glosses stand in the upper margin and at the foot of some chapters.</p>"
        f"<p>This part runs from {page_label(first)} to {page_label(last)}. Every column opening on every page was read "
        "on the photograph and matched to the text, so each passage sits beside "
        + ("the photograph it begins on. Each photograph shows a two-page opening; the right-hand page is read first.</p>"
           if opening else "the page it begins on.</p>"))
    notes = [
        "English: James Legge, The Works of Mencius, The Chinese Classics vol. 2 (2nd ed., Oxford 1895), from the e-text at "
        "nothingistic.org, which keeps Legge's own spelling of names and his chapter and paragraph numbers (shown as "
        "superscripts, chapter.paragraph). Legge's chapter headings and footnotes are not included.",
        "The e-text was compared word for word with the copy on en.wikisource; its few slips are corrected from the 1895 "
        "print (list in scripts/import_mencius.py). It does not reproduce Legge's breve, so his Wăn and Tsăng appear as Wan and Tsang.",
        "Chinese: the main text of the punctuated 四書章句集註 on zh.wikisource. The print's own character forms differ here and "
        "there (脩 for 修, 飢 for 饑, 于 for 於 in some quotations, and the like); those met at column openings are named in "
        "the note under each photograph. Legge translated the received text shown.",
    ]
    files = [scan_rel(p) for p in b["pages"]]
    return {
        "id": eid, "slug": eid, "title": title,
        "language": "Classical Chinese (received text) / English",
        "source": SOURCE_LINE,
        "description": desc,
        "introduction": intro,
        "translator_notes": notes,
        "translation": b["sections"],
        "verification": {
            "scan_source": f"National Diet Library Digital Collections, 國子監校正四書正文 6卷, {NDL_ITEM} (DOI 10.11501/{PID}); IIIF manifest {NDL_MANIFEST}",
            "scan_license": ("Public domain: the National Diet Library marks the item PDM (copyright term expired, free to reuse); ")
                            + ("each photograph is a two-page opening, trimmed to the paper" if opening
                               else "each page is cut from its two-page opening"),
            "scan_manuscript": "National Diet Library, Tokyo, call no. 838-5: 國子監校正四書正文 6卷 (cover title 官板文魁四書正文 國子監校正), "
                               "bare text of the Four Books; woodblock print, colophon 萬曆壬子歲石馬陳弼廷繡梓 (1612); "
                               "nine columns of eighteen characters to the page",
            "scan_mapping": ("The opening characters of every column on every page were read on the images "
                            f"(data/sources/{KEY}/column-heads.tsv). The importer sets the received text out in the print's grid and "
                            "requires every column opening to agree with that record; a section is the paragraphs that begin on ")
                            + ("one opening and lists every opening they run onto." if opening
                               else "one page and lists every page they run onto."),
            "scan_mapping_urls": [NDL_ITEM, NDL_MANIFEST],
            "scan_local_paths": files,
            "original_text_source": f"Wikisource (zh) 四書章句集註 (維基文庫點校本), 孟子集注{part['juan']}, main text between the commentary blocks "
                                    f"(revision in data/sources/{KEY}/wikisource-zh/revisions.json), "
                                    "https://zh.wikisource.org/wiki/四書章句集註_(維基文庫點校本)",
            "original_text_license": "Ancient text public domain; Wikisource transcription CC BY-SA 4.0",
            "translation_source": "James Legge, The Works of Mencius, The Chinese Classics vol. 2 (1861; 2nd ed. Oxford: Clarendon Press, 1895), "
                                  "e-text http://nothingistic.org/library/mencius/ ; print checked at https://archive.org/details/chineseclassics02legg",
            "translation_license": "Public domain (published 1861 and 1895)",
            "translator": "James Legge (1861/1895)",
            "verified_date": VERIFIED,
        },
    }


def collection_json(built):
    texts = []
    for i, b in enumerate(built, 1):
        e = entry_json(b)
        part = b["part"]
        texts.append({
            "id": e["id"], "slug": e["slug"], "order": i, "title": e["title"], "author_id": "mencius",
            "language": "Classical Chinese", "era": "Axial Age", "tradition": "confucian", "category": "philosophy",
            "date_approx": "c. 300 BCE (composition); print dated 1612 CE (Ming, Wanli 40)", "century": -3,
            "source": SOURCE_LINE, "description": e["description"],
            "themes": ["mencius", "mengzi", "confucian", "four-books", "print", "chinese", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": scan_rel(p), "caption": f"NDL 838-5, {page_label(p)}"} for p in b["pages"]]},
        })
    return {
        "collection": {
            "key": KEY, "prefix": f"verified-{KEY}-",
            "label": "Mencius (Ming bare-text print, 1612)",
            "group": "China", "date_sort": -300,
            "author_name": "Mencius and his disciples (print of 1612, National Diet Library)",
            "source_url": NDL_ITEM,
            "critical_edition": "Received text (Wikisource 四書章句集註) in Zhu Xi's paragraphs, which Legge numbers",
            "translator_name": "James Legge (1861/1895)",
            "original_lang_label": "Classical Chinese · received text",
            "original_lang_code": "lzh", "edition_label": "",
            "search_terms": "mencius mengzi meng tzu 孟子 four books sishu king hui of liang gongsun chou duke wen of teng li lou wan zhang gaozi jin xin human nature legge ming print",
            "description": "The Mencius, all seven books in their fourteen parts, on a bare-text print of the Four Books "
                           "dated 1612 in the National Diet Library, Tokyo, with the received Chinese text and James Legge's English.",
        },
        "texts": texts,
    }


def main():
    args = sys.argv[1:]
    heads = load_heads()
    frames = sorted({k[0] for k in heads})
    crops_path = SRC / "page-crops.json"
    if "--detect-crops" in args:
        d = args[args.index("--detect-crops") + 1]
        detect_crops(d, frames, crops_path)
        print(f"page boxes measured for {len(frames)} openings -> {crops_path}")
    crops = json.loads(crops_path.read_text())
    (SRC / "iiif-canvases.tsv").write_text("".join(
        f"{n}\t{n}\thttps://dl.ndl.go.jp/api/iiif/{PID}/R{n:07d}\n" for n in frames))

    built = [build_part(p, heads, crops) for p in PARTS]
    pages = []
    for b in built:
        for pg in b["pages"]:
            if pg not in pages:
                pages.append(pg)
    if len(pages) > FILE_BUDGET:
        sys.exit(f"{len(pages)} page images, over the budget of {FILE_BUDGET}")
    ensure_scans(pages, with_openings(crops), download="--no-download" not in args)

    PUB.mkdir(parents=True, exist_ok=True)
    keep = set()
    for b in built:
        e = entry_json(b)
        (PUB / f"{e['id']}.json").write_text(json.dumps(e, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        keep.add(f"{e['id']}.json")
    for old in PUB.glob(f"verified-{KEY}-*.json"):
        if old.name not in keep:
            old.unlink()
    COLL.write_text(json.dumps(collection_json(built), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for b in built:
        zc = sum(len(cj(p["zh"])) for p in b["pars"])
        ec = sum(len(re.sub(r"<[^>]+>", "", p["en"])) for p in b["pars"])
        odd = [f"{p['ch']}.{p['par']}" for p in b["pars"]
               if len(cj(p["zh"])) >= 12 and not 2.0 <= len(re.sub(r"<[^>]+>", "", p["en"])) / len(cj(p["zh"])) <= 11]
        print(f"{b['part']['ref']}: chapters {len(b['zh'])}, paragraphs {len(b['pars'])}, sections {len(b['sections'])}, "
              f"pages {len(b['pages'])}, zh chars {zc}, en chars {ec}, length outliers {odd}")
    print(f"entries {len(built)}, images {len(pages)}")


if __name__ == "__main__":
    main()
