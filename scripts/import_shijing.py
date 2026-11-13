#!/usr/bin/env python3
"""
import_shijing.py - Book of Odes (Shijing): Airs of the States (all 160 odes) and the Major Odes (Daya) on the founding of Zhou,
on a Keicho-era print.

Eight odes of the Daya that tell the rise of the Zhou house (Mao 235 文王, 236 大明, 237 緜, 240 思齊, 241 皇矣,
243 下武, 244 文王有聲, 245 生民). One entry per ode; each section is the stanzas that begin on one page of the
print, and lists every page its text runs across.

Chain of evidence:
  1. SCAN     National Diet Library, 詩經 2卷, [慶長年間] 活字印 (movable-type print of the Keicho era, 1596-1615),
              call no. WA7-183, vol. [2] (info:ndljp/pid/2544552), main text only, 7 columns of 17 characters a page,
              with Japanese reading marks. IIIF https://dl.ndl.go.jp/api/iiif/2544552/manifest.json. Each page is cut
              from its two-page opening with an IIIF region request (boxes in data/sources/shijing/page-crops.json).
              Access restriction: PDM (public domain mark).
  2. MAPPING  The opening characters of every column on the pages used were read on the images and recorded in
              data/sources/shijing/column-heads.tsv (ode tails "N章章N句" and headings marked). Each reading is aligned
              to the ode text; a stanza belongs to the page where it begins.
  3. TEXT     Wikisource (zh) 詩經/<ode> pages (Mao text), stanza by stanza. CC BY-SA 4.0.
  4. ENGLISH  James Legge, The Shih King, Sacred Books of the East vol. 3 (Oxford, 1879), from the validated
              Wikisource transcription (Page:Sacred Books of the East - Volume 3.djvu/411-433); footnotes and the
              editors' reconstructions (text supplied from another edition) are left out. Public domain.

Airs of the States (國風), all 15 books (Mao 1-160), one entry per ode, orders 1-160:
  1. SCAN     the same print, vol. [1] (info:ndljp/pid/2544551), canvases 17L-86L; page boxes in
              data/sources/shijing/ndl-vol1/page-crops.json (fold from the scanner's centre strip).
  2. MAPPING  every stanza opens a column; the column openings were read on the images
              (data/sources/shijing/ndl-vol1/column-heads.tsv) and are matched to the stanzas one by one (asserted).
  3. TEXT     Wikisource (zh) 詩經/<ode>, Mao text; {{另|main|variant}} gives the main reading.
  4. ENGLISH  James Legge, The She King, Chinese Classics IV.1 (1871), transcribed from the page images of archive.org
              chineseclassics41legg_0 (two OCRs compared, every other line read on the image):
              data/sources/shijing/legge1871/guofeng-en.txt, provenance per line in guofeng-en-provenance.tsv.

Usage:
    python3 scripts/import_shijing.py
"""

import html
import json
import re
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT_P = Path(__file__).resolve().parent.parent
SRC = str(ROOT_P) + "/data/sources/shijing/"
SCAN_DIR = ROOT_P / "site" / "assets" / "scans" / "shijing"
PUB_DIR = ROOT_P / "translations" / "published"
COLL = ROOT_P / "data" / "collections" / "shijing.json"
KEY = "shijing"
PREFIX = f"verified-{KEY}-"
TODAY = date.today().isoformat()
UA = "TheosisLibraryResearch/1.0 (non-commercial reference library)"
NDL_ITEM = "https://dl.ndl.go.jp/pid/2544552"
NDL_MANIFEST = "https://dl.ndl.go.jp/api/iiif/2544552/manifest.json"
WS_ZH = "https://zh.wikisource.org/wiki/%E8%A9%A9%E7%B6%93"
WS_EN = "https://en.wikisource.org/wiki/Sacred_Books_of_the_East/Volume_3/The_Shih/The_Major_Odes_of_the_Kingdom"
CJK = re.compile(r"[㐀-鿿豈-﫿\U00020000-\U0002ffff]")

# (key, Mao number, pinyin, Legge's SBE title, decade/ode in Legge, summary)
ODES = [
    ("文王", 235, "Wen wang", "The Wan Wang", "Decade i, Ode 1", "King Wen in heaven and the transfer of Heaven's appointment from Shang to Zhou"),
    ("大明", 236, "Da ming", "The Ta Ming", "Decade i, Ode 2", "the mothers of King Wen and King Wu and the victory over Shang at Muye"),
    ("緜", 237, "Mian", "The Mien", "Decade i, Ode 3", "the ancient duke Danfu (Tai Wang) leading the Zhou people to the plain below Mount Qi and building there"),
    ("思齊", 240, "Si qi", "The Sze Kai", "Decade i, Ode 6", "Tai Ren, mother of King Wen, and the virtue of King Wen"),
    ("皇矣", 241, "Huang yi", "The Hwang I", "Decade i, Ode 7", "God choosing the Zhou house: Tai Wang, Wang Ji and King Wen's campaigns against Mi and Chong"),
    ("下武", 243, "Xia wu", "The Hsia Wu", "Decade i, Ode 9", "King Wu as heir of the virtue of his predecessors"),
    ("文王有聲", 244, "Wen wang you sheng", "The Wan Wang Yu Shang", "Decade i, Ode 10", "King Wen's city at Feng and King Wu's capital at Hao"),
    ("生民", 245, "Sheng min", "The Shang Min", "Decade ii, Ode 1", "the miraculous birth of Hou Ji, ancestor of the Zhou, and the origin of agriculture and sacrifice"),
]
# Wikisource gives 遐 with the variant 瑕 in 思齊 stanza 4; Legge translates 瑕 ("without stain"), so 瑕 is used.
READINGS = {"思齊": [("{{另|遐|瑕}}", "瑕")]}
EQUIV = [set(s) for s in ["于於", "為爲", "緜綿", "廱雝", "淢洫", "隕殞", "暨及", "迺廼", "兌兑", "恆恒"]]


# ---------------------------------------------------------------- English (Legge, SBE 3, Wikisource Page namespace)


EN_SRC = SRC + "wikisource-en/"

# ode key -> (first page, first section, last page, last section or None = whole page)
ODE_PAGES = {
    "文王": (411, "ode1", 414, "ode1"),
    "大明": (414, "ode2", 416, "ode2"),
    "緜": (416, "ode3", 419, None),
    "思齊": (421, "ode6", 422, None),
    "皇矣": (423, None, 427, "ode7"),
    "下武": (427, "ode9", 428, "ode9"),
    "文王有聲": (428, "ode10", 430, "ode10"),
    "生民": (430, "ode1", 433, "ode1"),
}
PAGE_OTHER = "\u0001"   # marks a line end that is a real verse-line end


def page_body(n, section):
    t = open(f"{EN_SRC}page-{n}.wiki", encoding="utf-8").read()
    t = re.sub(r"<noinclude>.*?</noinclude>", "", t, flags=re.S)
    if section is None:
        return re.sub(r'<section (?:begin|end)="[^"]*"\s*/>', "", t)
    m = re.search(rf'<section begin="{section}"\s*/>(.*?)<section end="{section}"\s*/>', t, re.S)
    assert m, (n, section)
    return m.group(1)


def strip_templates(x):
    x = x.replace("{{nop}}", "\u0002")
    x = re.sub(r"<ref[^>/]*/>", "", x)
    x = re.sub(r"<ref[^>]*>.*?</ref>", "", x, flags=re.S)
    x = x.replace("{{page other|{{wsp|0.5em}}|{{br}}}}", PAGE_OTHER)
    # remove editorial reconstructions (text supplied from another edition, not printed in SBE 3)
    for _ in range(3):
        x = re.sub(r"\{\{reconstruct\|(?:[^{}]|\{\{[^{}]*\}\})*\}\}", "", x)
    x = re.sub(r"\{\{smaller block/s\}\}.*?\{\{smaller block/e\}\}", "", x, flags=re.S)
    x = x.replace("{{lb}}", PAGE_OTHER + "\n")
    x = re.sub(r"\{\{(?:anchor\+?)\|[^{}]*\}\}", "", x)
    x = re.sub(r"\{\{main other\|[^{}]*(?:\{\{[^{}]*\}\}[^{}]*)*\}\}", "", x)
    x = re.sub(r"\{\{SIC\|([^{}|]*)\|[^{}]*\}\}", r"\1", x)
    x = re.sub(r"\{\{bl/il\|([^{}|]*)\}\}", r"\1", x)
    x = re.sub(r"\{\{(?:gap|BC)\}\}", "", x)
    for _ in range(4):
        x = re.sub(r"\{\{(?:tooltip|nowrap|sc|asc|lang\|[^|{}]*|bl|c|center|smaller|larger)\|([^{}|]*)(?:\|[^{}]*)?\}\}", r"\1", x)
        x = re.sub(r"\{\{sp\|([^{}|]*)\|([^{}|]*)\}\}", r"\1\2", x)
    x = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", x)
    x = re.sub(r"\[\[([^\]]*)\]\]", r"\1", x)
    x = re.sub(r"\{\{(?:dhr|rule|center block/s|center block/e|hanging indent/s|hanging indent/e|nop)[^{}]*\}\}", "", x)
    x = x.replace("''", "")
    return x


def ode_english(key):
    p1, s1, p2, s2 = ODE_PAGES[key]
    chunks = []
    for n in range(p1, p2 + 1):
        sec = s1 if n == p1 else (s2 if n == p2 else None)
        chunks.append(strip_templates(page_body(n, sec)))
    # drop heading text before the poem on the first page: everything up to the end of the ode title line
    text = ""
    for ch in chunks:
        ch = ch.strip("\n ")
        if not text:
            text = ch
        elif text.endswith("\u0002") or ch.startswith("\u0002"):
            text = text.rstrip("\u0002 \n") + "\n\n" + ch.lstrip("\u0002 \n")
        elif text.endswith(PAGE_OTHER):
            text = text + "\n" + ch
        else:
            text = text.rstrip() + " " + ch.lstrip()
    text = text.replace("\u0002", "\n\n")
    leftover = re.findall(r"\{\{[^{}]*\}\}", text)
    assert not leftover, (key, leftover[:5])
    stanzas = []
    for para in re.split(r"\n[ \t]*\n", text):
        para = para.strip()
        if not para:
            continue
        flat = re.sub(r"\s*\n\s*", " ", para)
        lines = [l.strip() for l in flat.split(PAGE_OTHER) if l.strip()]
        stanzas.append(lines)
    # drop heading stanzas (decade/ode titles) that precede the poem
    while stanzas and re.match(r"^(The (First|Second|Third) Decade|Ode \d+)", stanzas[0][0]):
        stanzas = stanzas[1:]
    return stanzas




# ---------------------------------------------------------------- Chinese (Wikisource)

def ode_chinese(key, expect):
    """Stanzas of the ode from Wikisource. Some pages put one stanza per line, others separate stanzas by blank
    lines; whichever layout gives the stanza count of Legge's translation is used (asserted)."""
    t = open(SRC + f"wikisource-zh/{key}.wiki", encoding="utf-8").read()
    t = re.sub(r"<ref[^>]*>.*?</ref>", "", t, flags=re.S)
    t = re.sub(r"-\{(.*?)\}-", r"\1", t)
    t = re.sub(r"<[^>]+>", "", t)
    for a, r in READINGS.get(key, []):
        assert t.count(a) == 1, (key, a)
        t = t.replace(a, r)
    t = re.sub(r"\{\{另\|([^|{}]*)\|[^{}]*\}\}", r"\1", t)     # {{另|main|variant}}: the main reading
    body = t[t.index("===" + key + "==="):].split("===註解===")[0]
    assert "{{" not in body, (key, body[:200])
    groups, cur, lines = [], [], []
    for line in body.splitlines():
        if line.startswith(":"):
            s = line[1:].strip()
            if re.match(r"^《.*》，.*章", s):
                continue
            cur.append(s)
            lines.append([s])
        elif not line.strip() and cur:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    if len(groups) == expect:
        return groups
    assert len(lines) == expect, (key, len(groups), len(lines), expect)
    return lines


def cjk(s):
    return [c for c in s if CJK.search(c)]


# ---------------------------------------------------------------- column readings and alignment

def eq(a, b):
    return a == b or any(a in s and b in s for s in EQUIV)


def lcs_score(head, seg):
    n, m = len(head), len(seg)
    L = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n):
        for j in range(m):
            L[i + 1][j + 1] = L[i][j] + 1 if eq(head[i], seg[j]) else max(L[i][j + 1], L[i + 1][j])
    return L[n][m] + (0.5 if seg and eq(head[0], seg[0]) else 0)


def load_layout():
    pages = []
    for line in open(SRC + "column-heads.tsv", encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        canvas, side, heads = line.rstrip("\n").split("\t")[:3]
        cols = []
        for i, h in enumerate(heads.split(), 1):
            kind = {"T:": "title", "E:": "tail", "X:": "other"}.get(h[:2], "blank" if h == "-" else "text")
            cols.append((i, kind, h[2:] if kind in ("title", "tail", "other") else h))
        pages.append(((int(canvas), side), cols))
    return pages


def align(texts):
    """texts: {ode: list of CJK chars}. Returns columns [(ode, pos, page, col, head, score)]."""
    order = [o[0] for o in ODES]
    k, prev, out, started = 0, None, [], False
    for page, cols in load_layout():
        for i, kind, h in cols:
            if kind == "tail":
                if started:
                    k, prev, started = k + 1, None, False
                continue
            if kind != "text":
                continue
            ode = order[k]
            text = texts[ode]
            lo = 0 if prev is None else prev + 1
            hi = 1 if prev is None else min(len(text), prev + 19)
            best = max(range(lo, max(lo + 1, hi)), key=lambda p: (lcs_score(h, text[p:p + len(h) + 1]) - 0.01 * abs(p - (lo + 16)), -p))
            sc = lcs_score(h, text[best:best + len(h) + 1])
            out.append((ode, best, page, i, h, sc))
            prev, started = best, True
    assert k == len(order), (k, "odes found")
    return out


# ---------------------------------------------------------------- scans

def side_name(side):
    return "right-hand" if side == "R" else "left-hand"


def page_label(page):
    return f"canvas {page[0]}, {side_name(page[1])} page"


def scan_file(page):
    return f"{KEY}/ndl-wa7-183-2-{page[0]:03d}{page[1].lower()}.jpg"


def ensure_scans(pages):
    boxes = json.load(open(SRC + "page-crops.json", encoding="utf-8"))
    svc = {}
    for line in open(SRC + "iiif-canvases.tsv", encoding="utf-8"):
        n, _, url = line.rstrip("\n").split("\t")
        svc[int(n)] = url
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    for page in pages:
        dst = ROOT_P / "site" / "assets" / "scans" / scan_file(page)
        if dst.exists() and dst.stat().st_size > 10_000:
            continue
        x1, y1, x2, y2 = boxes[f"{page[0]}{page[1]}"]["box"]
        url = f"{svc[page[0]]}/{x1},{y1},{x2 - x1},{y2 - y1}/,2400/0/default.jpg"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        dst.write_bytes(urllib.request.urlopen(req, timeout=180).read())
        time.sleep(1)


# ---------------------------------------------------------------- Airs of the States (國風), vol. [1]

NDL1_ITEM = "https://dl.ndl.go.jp/pid/2544551"
NDL1_MANIFEST = "https://dl.ndl.go.jp/api/iiif/2544551/manifest.json"
SRC1 = SRC + "ndl-vol1/"
EN1871 = SRC + "legge1871/guofeng-en.txt"
IA_1871 = "https://archive.org/details/chineseclassics41legg_0"
GF_BOOKS = {1: ("周南", "Zhou nan", "the South of Zhou"), 2: ("召南", "Shao nan", "the South of Shao"),
            3: ("邶風", "Bei feng", "the Airs of Bei"), 4: ("鄘風", "Yong feng", "the Airs of Yong"), 5: ("衛風", "Wei feng", "the Airs of Wei"), 6: ("王風", "Wang feng", "the Airs of the Royal Domain"), 7: ("鄭風", "Zheng feng", "the Airs of Zheng"), 8: ("齊風", "Qi feng", "the Airs of Qi"), 9: ("魏風", "Wei feng", "the Airs of Wei (the northern state)"), 10: ("唐風", "Tang feng", "the Airs of Tang"), 11: ("秦風", "Qin feng", "the Airs of Qin"), 12: ("陳風", "Chen feng", "the Airs of Chen"), 13: ("檜風", "Kuai feng", "the Airs of Kuai"), 14: ("曹風", "Cao feng", "the Airs of Cao"), 15: ("豳風", "Bin feng", "the Airs of Bin")}
# Mao number -> pinyin of the title
GF_PINYIN = {
    1: "Guan ju", 2: "Ge tan", 3: "Juan er", 4: "Jiu mu", 5: "Zhong si", 6: "Tao yao", 7: "Tu ju", 8: "Fu yi",
    9: "Han guang", 10: "Ru fen", 11: "Lin zhi zhi", 12: "Que chao", 13: "Cai fan", 14: "Cao chong", 15: "Cai pin",
    16: "Gan tang", 17: "Xing lu", 18: "Gao yang", 19: "Yin qi lei", 20: "Biao you mei", 21: "Xiao xing",
    22: "Jiang you si", 23: "Ye you si jun", 24: "He bi nong yi", 25: "Zou yu",
    26: "Bo zhou", 27: "Lü yi", 28: "Yan yan", 29: "Ri yue", 30: "Zhong feng", 31: "Ji gu", 32: "Kai feng", 33: "Xiong zhi",
    34: "Pao you ku ye", 35: "Gu feng", 36: "Shi wei", 37: "Mao qiu", 38: "Jian xi", 39: "Quan shui", 40: "Bei men",
    41: "Bei feng", 42: "Jing nü", 43: "Xin tai", 44: "Er zi cheng zhou",
    45: "Bo zhou", 46: "Qiang you ci", 47: "Junzi xie lao", 48: "Sang zhong", 49: "Chun zhi ben ben", 50: "Ding zhi fang zhong",
    51: "Di dong", 52: "Xiang shu", 53: "Gan mao", 54: "Zai chi",
    55: "Qi yu", 56: "Kao pan", 57: "Shuo ren", 58: "Meng", 59: "Zhu gan", 60: "Wan lan", 61: "He guang", 62: "Bo xi", 63: "You hu", 64: "Mu gua",
    65: "Shu li", 66: "Junzi yu yi", 67: "Junzi yang yang", 68: "Yang zhi shui", 69: "Zhong gu you tui", 70: "Tu yuan", 71: "Ge lei", 72: "Cai ge", 73: "Da ju", 74: "Qiu zhong you ma",
    75: "Zi yi", 76: "Qiang zhongzi", 77: "Shu yu tian", 78: "Da shu yu tian", 79: "Qing ren", 80: "Gao qiu", 81: "Zun da lu", 82: "Nü yue ji ming", 83: "You nü tong ju", 84: "Shan you fu su", 85: "Tuo xi", 86: "Jiao tong", 87: "Qian chang", 88: "Feng", 89: "Dong men zhi shan", 90: "Feng yu", 91: "Zi jin", 92: "Yang zhi shui", 93: "Chu qi dong men", 94: "Ye you man cao", 95: "Zhen wei",
    96: "Ji ming", 97: "Xuan", 98: "Zhu", 99: "Dong fang zhi ri", 100: "Dong fang wei ming", 101: "Nan shan", 102: "Fu tian", 103: "Lu ling", 104: "Bi gou", 105: "Zai qu", 106: "Yi jie",
    107: "Ge ju", 108: "Fen ju ru", 109: "Yuan you tao", 110: "Zhi hu", 111: "Shi mu zhi jian", 112: "Fa tan", 113: "Shuo shu",
    114: "Xi shuai", 115: "Shan you shu", 116: "Yang zhi shui", 117: "Jiao liao", 118: "Chou mou", 119: "Di du", 120: "Gao qiu", 121: "Bao yu", 122: "Wu yi", 123: "You di zhi du", 124: "Ge sheng", 125: "Cai ling",
    126: "Ju lin", 127: "Si tie", 128: "Xiao rong", 129: "Jian jia", 130: "Zhong nan", 131: "Huang niao", 132: "Chen feng", 133: "Wu yi", 134: "Wei yang", 135: "Quan yu",
    136: "Wan qiu", 137: "Dong men zhi fen", 138: "Heng men", 139: "Dong men zhi chi", 140: "Dong men zhi yang", 141: "Mu men", 142: "Fang you que chao", 143: "Yue chu", 144: "Zhu lin", 145: "Ze bei",
    146: "Gao qiu", 147: "Su guan", 148: "Xi you chang chu", 149: "Fei feng",
    150: "Fu you", 151: "Hou ren", 152: "Shi jiu", 153: "Xia quan",
    154: "Qi yue", 155: "Chi xiao", 156: "Dong shan", 157: "Po fu", 158: "Fa ke", 159: "Jiu yu", 160: "Lang ba",
}
EQUIV += [set(s) for s in ["穠襛", "汙污"]]
# Wikisource readings replaced by the received reading that the print shows (checked on the image)
GF_READINGS = {
    "大叔于田": [("大叔于田，", "叔于田，", 3)],     # print 51R col 4, 51L cols 3, 6: 叔于田乘 (the received Mao text has no 大)
}
GF_REVS = json.load(open(SRC + "wikisource-zh/revisions.json", encoding="utf-8"))


def gf_english():
    """Legge 1871 (data/sources/shijing/legge1871/guofeng-en.txt): [{mao, book, roman, title, key, pages, stanzas}]."""
    odes, book = [], None
    for line in open(EN1871, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        if line.startswith("== BOOK"):
            book = int(line.split("|")[0].split()[-1])
        elif line.startswith("=== "):
            mao, roman, title, key, pages = [x.strip() for x in line[4:].split("|")]
            odes.append({"mao": int(mao), "book": book, "roman": roman, "title": title, "key": key, "pages": pages, "stanzas": []})
        else:
            m = re.match(r"^(\d+)\. (.*)$", line)
            assert m and int(m.group(1)) == len(odes[-1]["stanzas"]) + 1, line[:30]
            odes[-1]["stanzas"].append(m.group(2).split("<br>"))
    return odes


def gf_chinese(key):
    """Stanzas of a Guofeng ode from Wikisource (Mao text); {{另|main|variant}} gives the main reading."""
    t = open(SRC + f"wikisource-zh/{key}.wiki", encoding="utf-8").read()
    m = re.search(r"<poem>(.*?)</poem>", t, re.S)
    if m:
        b = m.group(1)
    else:
        out, on = [], False
        for l in t.split("\n"):
            if not on and l.startswith(":") and any(c in l for c in "，、？。") and not l.lstrip(":").startswith("《"):
                on = True
            if on:
                if l.lstrip(":").startswith("《") or l.startswith("=") or l.startswith("*"):
                    break
                out.append(l)
        b = "\n".join(out)
        if not b.strip():          # a page that sets the stanzas in a table, phrases separated by full-width spaces (鳲鳩)
            ls = [l.strip() for l in t.split("\n") if "　" in l and CJK.match(l.strip()[:1] or " ")]
            b = "\n".join(":" + l for l in ls)
        if not b.strip():          # pages without ':' lines: plain paragraphs, one stanza each
            ls = [l for l in t.split("\n") if "，" in l and not l.startswith(("=", "*", "{", "|", "[")) and "毛詩序" not in l
                  and "《" not in l]
            b = "\n".join(":" + l for l in ls)
    b = re.sub(r"-\{zh-hans:[^;]*;\s*zh-hant:([^}]*)\}-", r"\1", b)
    b = re.sub(r"-\{([^{}]*)\}-", r"\1", b)
    b = re.sub(r"<ref[^>]*/>", "", b)
    b = re.sub(r"<ref[^>]*>.*?</ref>", "", b, flags=re.S)
    b = re.sub(r"\{\{另\|([^|{}]*)\|[^{}]*\}\}", r"\1", b)
    b = re.sub(r"<[^>]+>", "", b)
    b = re.sub(r"【[^】]*】", "", b)            # editors' rhyme notes (【韻：…】), not part of the text
    for x, y, cnt in GF_READINGS.get(key, []):
        assert b.count(x) == cnt, (key, x)
        b = b.replace(x, y)
    assert "{{" not in b and "[[" not in b, key
    blocks = []
    for blk in re.split(r"\n\s*\n", b.strip()):
        ls = [re.sub(r"^[:\s]+", "", l).strip() for l in blk.splitlines()]
        ls = [l for l in ls if CJK.search(l or "")]
        if ls:
            blocks.append(ls)
    if len(blocks) > 1 and any(len(x) > 1 for x in blocks):
        return blocks
    return [[l] for x in blocks for l in x]


def gf_layout():
    pages = []
    for line in open(SRC1 + "column-heads.tsv", encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        canvas, side, heads = line.rstrip("\n").split("\t")[:3]
        cols = []
        for i, h in enumerate(heads.split(), 1):
            kind = {"T:": "title", "E:": "tail", "X:": "other"}.get(h[:2], "blank" if h == "-" else "text")
            cols.append(((int(canvas), side), i, kind, h[2:] if kind in ("title", "tail", "other") else h))
        pages.append(((int(canvas), side), cols))
    return pages


def gf_scan_file(page):
    return f"{KEY}/ndl-wa7-183-1-{page[0]:03d}{page[1].lower()}.jpg"


def gf_ensure_scans(pages):
    boxes = json.load(open(SRC1 + "page-crops.json", encoding="utf-8"))
    svc = {}
    for line in open(SRC1 + "iiif-canvases.tsv", encoding="utf-8"):
        n, _, url = line.rstrip("\n").split("\t")[:3]
        svc[int(n)] = url
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    for page in pages:
        dst = ROOT_P / "site" / "assets" / "scans" / gf_scan_file(page)
        if dst.exists() and dst.stat().st_size > 10_000:
            continue
        x1, y1, x2, y2 = boxes[f"{page[0]}{page[1]}"]["box"]
        url = f"{svc[page[0]]}/{x1},{y1},{x2 - x1},{y2 - y1}/,2400/0/default.jpg"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        dst.write_bytes(urllib.request.urlopen(req, timeout=180).read())
        time.sleep(1)


def build_guofeng(order0):
    """One entry per ode of the Airs of the States that is in guofeng-en.txt. Each stanza of the print opens a column;
    the columns are matched one by one to the stanzas (asserted) and a stanza belongs to the page where it begins."""
    en = gf_english()
    cols = [c for _, cs in gf_layout() for c in cs]
    layout = dict(gf_layout())
    page_order = [p for p, _ in gf_layout()]
    ci = 0
    rows, all_pages, report, variants = [], [], [], {}
    for order, o in enumerate(en, order0):
        key, mao = o["key"], o["mao"]
        name = re.sub(r"[_ ]?\(.*\)$", "", key)          # Wikisource page 柏舟_(邶風) -> 柏舟
        zh = gf_chinese(key)
        # Legge's stanzas: the Wikisource stanzas, or (where Legge, with Zhu Xi, divides the ode differently) the verses
        # regrouped by his line counts. The print divides the odes as Legge does: every stanza opens a column (asserted).
        if len(zh) == len(o["stanzas"]):
            zl = zh
        else:
            verses = re.findall(r"[^，。？！；：]+[，。？！；：」』]*", "".join("".join(z) for z in zh))
            assert len(verses) == sum(len(e) for e in o["stanzas"]), (key, len(verses))
            zl, k = [], 0
            for est in o["stanzas"]:
                zl.append(["".join(verses[k:k + len(est)])])
                k += len(est)
        units = []
        for n, (zst, est) in enumerate(zip(zl, o["stanzas"]), 1):
            chars = cjk("".join(zst))
            ucols = []
            for j in range(0, len(chars), 17):
                while cols[ci][2] != "text":
                    ci += 1
                page, i, kind, h = cols[ci]
                seg = chars[j:j + len(h) + 1]
                assert lcs_score(h, seg) >= len(h) - 0.5, (key, n, page, i, h, "".join(seg))
                if any(not eq(a, b) for a, b in zip(h, chars[j:j + len(h)])):
                    report.append(f"{page_label(page)}, column {i} reads ‹{h}› where the Wikisource text has ‹{''.join(chars[j:j + len(h)])}›")
                    variants[(page, i)] = f"column {i} reads ‹{h}› where the Wikisource text has ‹{''.join(chars[j:j + len(h)])}›"
                ucols.append(cols[ci])
                ci += 1
            units.append({"n": n, "zh": zst, "en": est, "cols": ucols, "p0": ucols[0][0], "p1": ucols[-1][0], "opens": True})
        o["regrouped"] = len(zh) != len(o["stanzas"])
        o["mao_stanzas"] = len(zh)
        while cols[ci][2] != "tail":
            assert cols[ci][2] != "text", (key, cols[ci])
            ci += 1
        tail = cols[ci]
        assert tail[3].startswith(name[:2]), (key, tail)
        ci += 1
        groups = {}
        for u in units:
            groups.setdefault(u["p0"], []).append(u)
        opages = []
        for u in units:
            for c in u["cols"]:
                if c[0] not in opages:
                    opages.append(c[0])
        if tail[0] not in opages:
            opages.append(tail[0])
        sections, files_all = [], []
        for pg in [p for p in page_order if p in groups]:
            us = groups[pg]
            last = max((u["p1"] for u in us), key=page_order.index)
            span = page_order[page_order.index(pg):page_order.index(last) + 1]
            files = [gf_scan_file(p) for p in span]
            for f in files:
                if f not in files_all:
                    files_all.append(f)
            lay = layout[pg]
            note = [f"National Diet Library WA7-183, vol. [1], IIIF {page_label(pg)}: {sum(1 for c in lay if c[2] != 'blank')} "
                    "columns of up to 17 characters, main text only, with Japanese reading marks."]
            note.append("Checked on the image: " + "; ".join(
                (f"stanza {u['n']} opens column {u['cols'][0][1]} ‹{u['cols'][0][3]}›" if u["opens"] else
                 f"stanza {u['n']} begins within column {u['cols'][0][1]}, which opens ‹{u['cols'][0][3]}›") for u in us) + ".")
            heads = [c for c in lay if c[2] in ("title", "tail")]
            if heads:
                def head_desc(c):
                    if c[2] == "title":
                        return f"column {c[1]} is the heading {c[3]}"
                    if "之國" in c[3]:
                        return f"column {c[1]} begins the count of odes, stanzas and lines of the book ‹{c[3]}›"
                    if c[3] in ("句", "九句"):
                        return f"column {c[1]} ‹{c[3]}› ends the preceding count line"
                    return f"column {c[1]} is the count line of {c[3]} (stanzas and lines)"
                note.append("Other columns on this page: " + "; ".join(head_desc(c) for c in heads) + ".")
            for u in us:
                if u["p1"] != pg:
                    nxt = [c for c in u["cols"] if c[0] == u["p1"]][0]
                    note.append(f"Stanza {u['n']} runs on to {page_label(u['p1'])} (first column ‹{nxt[3]}›).")
            var = [variants[(c[0], c[1])] for u in us for c in u["cols"] if (c[0], c[1]) in variants]
            if var:
                note.append("Column openings that differ from the received text: " + "; ".join(var) + ".")
            note.append("The Chinese shown is the Wikisource Mao text, not a transcription of this print; Legge's English "
                        "translates the same text.")
            zh_html = "".join(f"<p><sup>{u['n']}</sup>" + "<br>".join(html.escape(l, quote=False) for l in u["zh"]) + "</p>" for u in us)
            en_html = "".join(f"<p><sup>{u['n']}</sup>" + "<br>".join(u["en"]) + "</p>" for u in us)
            first, lastu = us[0], us[-1]
            sections.append({
                "section": f"c{pg[0]}{pg[1].lower()}",
                "original_ref": f"Shijing, Mao {mao} {key}, stanza {first['n']}" + (f"-{lastu['n']}" if lastu is not first else "")
                                + f"; NDL WA7-183 vol. [1] {page_label(pg)}",
                "original_text": zh_html,
                "text": en_html,
                "scan_pages": files,
                "scan_note": " ".join(note),
            })
        for f in files_all:
            if f not in all_pages:
                all_pages.append(f)
        bz, bpy, ben = GF_BOOKS[o["book"]]
        py = GF_PINYIN[mao]
        slug = re.sub(r"[^a-z]+", "-", py.lower().replace("ü", "u")).strip("-")
        tid = f"{PREFIX}{mao}-{slug}"
        wiki_key, key = key, name
        title = f"Book of Odes, Mao {mao}: {py} {key} (Keicho-era print)"
        desc = (f"The ode {key} ({py}) from the Airs of the States, Book {o['book']} ({bz} {bpy}), of the Book of Odes, page by page "
                "on a Keicho-era Japanese movable-type print, with the Chinese text and James Legge's English of 1871.")
        intro = (
            f"<p>{key} ({py}, Mao {mao}) is ode {o['roman']} of {bz} <em>{bpy}</em> (\"{ben}\"), the "
            + {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth", 7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth", 11: "eleventh", 12: "twelfth", 13: "thirteenth", 14: "fourteenth", 15: "fifteenth"}[o["book"]] + " book of the Airs of the States (國風 <em>Guofeng</em>), the 160 "
            "songs of the regional states that open the Book of Odes (詩經 <em>Shijing</em>). The Airs are generally dated to "
            "the Western and early Eastern Zhou (about the 10th to 7th century BCE). It has "
            f"{len(units)} stanzas"
            + (f", as Legge, Zhu Xi and this print divide it (the Wikisource text, following the Mao division, has "
               f"{o['mao_stanzas']}; its verses are regrouped here to match)" if o["regrouped"] else "") + ".</p>"
            "<p>The photographs are of a copy of the Book of Odes in the National Diet Library, Tokyo (call no. WA7-183), printed "
            "with movable type in Japan in the Keicho era (1596-1615): main text only, seven columns of seventeen characters to "
            "the page, with Japanese reading marks added by hand. Each stanza begins a new column, and a line giving the count of "
            "stanzas and lines follows each ode. "
            f"In this copy the ode runs from {page_label(opages[0])} to {page_label(opages[-1])} of the first volume. Each section "
            "gathers the stanzas that begin on one page and links to that page and to any page the last stanza runs onto; the "
            "page boundaries were found by reading the first characters of every column on the photographs.</p>"
            "<p>The Chinese is the Mao text from Wikisource. The English is James Legge's prose translation in The Chinese "
            f"Classics, volume IV, part I (1871), Part I, Book {o['book']}, ode {o['roman']} ({o['title']}), page "
            f"{o['pages']}; his notes are not reproduced. Words in square brackets are Legge's own additions.</p>"
        )
        entry = {
            "id": tid, "slug": tid, "title": title,
            "language": "Classical Chinese / English",
            "source": "National Diet Library WA7-183 (Keicho-era movable-type print of the Shijing, vol. 1) + Wikisource Mao text + "
                      "James Legge, The She King (Chinese Classics IV, 1871)",
            "description": desc,
            "introduction": intro,
            "translator_notes": [
                f"English: James Legge, The She King, The Chinese Classics vol. IV part I (1871), Part I, Lessons from the States, "
                f"Book {o['book']}, ode {o['roman']} ({o['title']}). Stanzas are numbered as in Legge and the Mao text.",
                "Transcribed for this library from the page images: lines read alike by two OCR programs were kept, and every "
                "other line was read on the image (data/sources/shijing/legge1871/). Legge's notes are left out.",
            ],
            "translation": sections,
            "verification": {
                "scan_source": "National Diet Library Digital Collections, 詩經 2卷 [慶長年間] 活字印, vol. [1], " + NDL1_ITEM
                               + "; IIIF manifest " + NDL1_MANIFEST,
                "scan_license": "Public domain (NDL access restriction PDM, public domain mark); each page is cut from its two-page opening",
                "scan_manuscript": "National Diet Library, call no. WA7-183, 詩經 2 vols, movable-type print, Keicho era (1596-1615), "
                                   "main text only; vol. [1] = 國風 and 小雅",
                "scan_mapping": "The opening characters of every column on the pages used were read on the images "
                                "(data/sources/shijing/ndl-vol1/column-heads.tsv) and matched one by one to the stanzas, each of "
                                "which opens a column; a section starts on the page where its first stanza begins and lists every "
                                "page its text runs across.",
                "scan_mapping_urls": [NDL1_ITEM, NDL1_MANIFEST],
                "scan_local_paths": files_all,
                "original_text_source": f"Wikisource (zh) 詩經/{wiki_key} " + WS_ZH + "/" + urllib.request.quote(wiki_key)
                                        + f" (revision {GF_REVS.get('詩經/' + wiki_key, '')})",
                "original_text_license": "Ancient text public domain; Wikisource transcription CC BY-SA 4.0",
                "translation_source": "James Legge, The Chinese Classics, vol. IV part I: The She King (Hongkong and London, 1871), "
                                      f"pp. {o['pages']}; page images " + IA_1871 + "; transcription data/sources/shijing/legge1871/guofeng-en.txt",
                "translation_license": "Public domain (published 1871; Legge died 1897)",
                "translator": "James Legge (1871)",
                "verified_date": TODAY,
            },
        }
        (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        rows.append({
            "id": tid, "slug": tid, "order": order,
            "title": title, "author_id": "shijing-poets", "language": "Classical Chinese",
            "era": "Axial Age", "tradition": "confucian", "category": "sacred-text",
            "date_approx": "c. 10th-7th c. BCE (Airs of the States); print Keicho era (1596-1615)",
            "century": -8,
            "source": entry["source"], "description": desc,
            "themes": ["shijing", "book-of-odes", "guofeng", "airs-of-the-states", bpy.lower().replace(" ", "-"), "confucian",
                       "chinese", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": f, "caption": f"NDL WA7-183 vol. 1, canvas {int(f[-8:-5])}, {side_name(f[-5].upper())} page"}
                                for f in files_all]},
        })
        print(f"  {tid}: {len(sections)} sections, {len(files_all)} pages, {len(units)} stanzas")
    gf_ensure_scans([(int(f[-8:-5]), f[-5].upper()) for f in all_pages])
    return rows, all_pages, report


# ---------------------------------------------------------------- build

def build():
    gf_rows, gf_pages, gf_report = build_guofeng(1)
    en = {o[0]: ode_english(o[0]) for o in ODES}
    zh = {o[0]: ode_chinese(o[0], len(en[o[0]])) for o in ODES}
    texts = {}
    for key, *_ in ODES:
        assert len(zh[key]) == len(en[key]), (key, len(zh[key]), len(en[key]))
        texts[key] = [c for st in zh[key] for line in st for c in cjk(line)]
    cols = align(texts)
    low = [c for c in cols if c[5] < len(c[4]) - 1]
    layout = dict(load_layout())

    rows, all_pages = [], []
    for order, (key, mao, py, sbe_title, sbe_ref, summary) in enumerate(ODES, len(gf_rows) + 1):
        oc = [c for c in cols if c[0] == key]
        pages = []
        for c in oc:
            if not pages or pages[-1]["page"] != c[2]:
                pages.append({"page": c[2], "start": c[1], "cols": []})
            pages[-1]["cols"].append(c)
        assert pages[0]["start"] == 0, (key, pages[0])
        units, off = [], 0
        for n, (zst, est) in enumerate(zip(zh[key], en[key]), 1):
            ln = len([c for line in zst for c in cjk(line)])
            units.append({"n": n, "zh": zst, "en": est, "start": off, "end": off + ln})
            off += ln

        def page_at(o):
            return max(i for i, p in enumerate(pages) if p["start"] <= o)

        groups = {}
        for u in units:
            u["p0"], u["p1"] = page_at(u["start"]), page_at(u["end"] - 1)
            groups.setdefault(u["p0"], []).append(u)
        sections, files_all = [], []
        for k in sorted(groups):
            us = groups[k]
            pg = pages[k]
            span = list(range(k, max(u["p1"] for u in us) + 1))
            files = [scan_file(pages[j]["page"]) for j in span]
            for f in files:
                if f not in files_all:
                    files_all.append(f)
            first, last = us[0], us[-1]
            lay = layout[pg["page"]]
            note = [f"National Diet Library WA7-183, vol. [2], IIIF {page_label(pg['page'])}: "
                    f"{sum(1 for c in lay if c[1] != 'blank')} columns of up to 17 characters, main text only, with Japanese reading marks."]
            chk = f"Checked on the image: the first column of this ode on this page begins ‹{pg['cols'][0][4]}›"
            if len(pg["cols"]) > 1:
                chk += f", the last begins ‹{pg['cols'][-1][4]}›"
            note.append(chk + ".")
            fc = [c for c in pg["cols"] if c[1] <= first["start"]][-1]
            if fc[1] == first["start"]:
                note.append(f"Stanza {first['n']} opens column {fc[3]}.")
            else:
                note.append(f"Stanza {first['n']} begins inside column {fc[3]} (the column opens ‹{fc[4]}›), "
                            f"{first['start'] - fc[1]} characters down.")
            heads = [c for c in lay if c[1] in ("title", "tail")]
            for i, kind, h in heads:
                note.append(f"Column {i} reads {h}" + (" (the ode's stanza and line count)." if kind == "tail" else " (heading)."))
            prev_units = [u for u in units if u["end"] > pg["start"] and u["start"] < first["start"]]
            if prev_units:
                note.append(f"Above it the page finishes stanza {prev_units[0]['n']}, shown in the previous section.")
            if len(span) == 1:
                note.append("The section ends on this page.")
            else:
                cont = [f"{page_label(pages[j]['page'])} (first column ‹{pages[j]['cols'][0][4]}›)" for j in span[1:]]
                note.append(f"Stanza {last['n']} runs on to " + " and ".join(cont) + ", where the section ends.")
            note.append("The Chinese shown is the Wikisource Mao text, not a transcription of this print; Legge's English translates the same text.")
            zh_html = "".join(f"<p><sup>{u['n']}</sup>" + "<br>".join(html.escape(l, quote=False) for l in u["zh"]) + "</p>" for u in us)
            en_html = "".join(f"<p><sup>{u['n']}</sup>" + "<br>".join(html.escape(l, quote=False) for l in u["en"]) + "</p>" for u in us)
            sections.append({
                "section": f"c{pg['page'][0]}{pg['page'][1].lower()}",
                "original_ref": f"Shijing, Mao {mao} {key}, stanza {first['n']}" + (f"-{last['n']}" if last is not first else "")
                                + f"; NDL WA7-183 vol. [2] {page_label(pg['page'])}",
                "original_text": zh_html,
                "text": en_html,
                "scan_pages": files,
                "scan_note": " ".join(note),
            })
        for p in pages:
            if p["page"] not in all_pages:
                all_pages.append(p["page"])
        slug = re.sub(r"[^a-z]+", "-", py.lower()).strip("-")
        tid = f"{PREFIX}{mao}-{slug}"
        title = f"Book of Odes, Mao {mao}: {py} {key} (Keicho-era print)"
        desc = (f"The ode {key} ({py}), on {summary}, from the Major Odes of the Book of Odes, page by page on a Keicho-era "
                "Japanese movable-type print, with the Chinese text and James Legge's English.")
        intro = (
            f"<p>{key} ({py}, Mao {mao}) is one of the Major Odes of the Kingdom (大雅 <em>Daya</em>) in the Book of Odes "
            f"(詩經 <em>Shijing</em>); its subject is {summary}. With the other odes in this group it forms the Zhou court's account of "
            "how the house of Zhou rose to rule, and it was sung at the Zhou court; it is usually dated to the early Western Zhou "
            "(11th-10th century BCE).</p>"
            "<p>The photographs are of a copy of the Book of Odes in the National Diet Library, Tokyo (call no. WA7-183), printed "
            "with movable type in Japan in the Keicho era (1596-1615): main text only, seven columns of seventeen characters to the page, "
            "with Japanese reading marks added by hand, and the count of stanzas and lines after each ode. "
            f"In this copy the ode runs from {page_label(pages[0]['page'])} to {page_label(pages[-1]['page'])} of the second volume. "
            "Each section gathers the stanzas that begin on one page and links to that page and to any page the last stanza runs onto; "
            "the page boundaries were found by reading the first characters of every column on the photographs. "
            "The Chinese is the Mao text from Wikisource. The English is James Legge's translation in Sacred Books of the East, "
            f"volume 3 (1879), where this ode is The Major Odes of the Kingdom, {sbe_ref}; his footnotes are not reproduced.</p>"
        )
        entry = {
            "id": tid, "slug": tid, "title": title,
            "language": "Classical Chinese / English",
            "source": "National Diet Library WA7-183 (Keicho-era movable-type print of the Shijing, vol. 2) + Wikisource Mao text + "
                      "James Legge, Sacred Books of the East 3 (1879), via Wikisource",
            "description": desc,
            "introduction": intro,
            "translator_notes": [
                f"English: James Legge, The Shih King, Sacred Books of the East vol. 3 (1879), The Major Odes of the Kingdom, {sbe_ref} ({sbe_title}). Stanzas are numbered as in the Chinese.",
                "Text is taken from the validated Wikisource transcription; footnotes and lines the Wikisource editors supplied from Legge's 1871 edition are left out.",
            ],
            "translation": sections,
            "verification": {
                "scan_source": "National Diet Library Digital Collections, 詩經 2卷 [慶長年間] 活字印, vol. [2], " + NDL_ITEM + "; IIIF manifest " + NDL_MANIFEST,
                "scan_license": "Public domain (NDL access restriction PDM, public domain mark); each page is cut from its two-page opening",
                "scan_manuscript": "National Diet Library, call no. WA7-183, 詩經 2 vols, movable-type print, Keicho era (1596-1615), main text only",
                "scan_mapping": "The opening characters of every column on the pages used were read on the images (data/sources/shijing/column-heads.tsv) "
                                "and aligned to the ode text; a section starts on the page where its first stanza begins and lists every page its text runs across.",
                "scan_mapping_urls": [NDL_ITEM, NDL_MANIFEST],
                "scan_local_paths": files_all,
                "original_text_source": f"Wikisource (zh) 詩經/{key} " + WS_ZH + "/" + urllib.request.quote(key),
                "original_text_license": "Ancient text public domain; Wikisource transcription CC BY-SA 4.0",
                "translation_source": "James Legge, The Shih King, Sacred Books of the East vol. 3 (Oxford, 1879), validated Wikisource transcription " + WS_EN,
                "translation_license": "Public domain (published 1879); Wikisource transcription CC BY-SA 4.0",
                "translator": "James Legge (1879)",
                "verified_date": TODAY,
            },
        }
        (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        rows.append({
            "id": tid, "slug": tid, "order": order,
            "title": title, "author_id": "shijing-poets", "language": "Classical Chinese",
            "era": "Axial Age", "tradition": "confucian", "category": "sacred-text",
            "date_approx": "c. 11th-10th c. BCE (Western Zhou court odes); print Keicho era (1596-1615)",
            "century": -10,
            "source": entry["source"], "description": desc,
            "themes": ["shijing", "book-of-odes", "daya", "zhou", "confucian", "chinese", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": f, "caption": f"NDL WA7-183 vol. 2, canvas {int(f[-8:-5])}, {side_name(f[-5].upper())} page"} for f in files_all]},
        })
        print(f"  {tid}: {len(sections)} sections, {len(files_all)} pages, {len(units)} stanzas")

    ensure_scans(all_pages)
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX,
            "label": "Book of Odes (Keicho-era print)",
            "group": "China",
            "date_sort": -1000,
            "author_name": "Poets of the Book of Odes (Zhou dynasty)",
            "source_url": NDL_ITEM,
            "critical_edition": "Mao text (Wikisource)",
            "translator_name": "James Legge (1871, 1879)",
            "original_lang_label": "Classical Chinese · Mao text",
            "original_lang_code": "lzh",
            "edition_label": "",
            "search_terms": "shijing shi jing book of odes book of songs classic of poetry guofeng airs of the states zhou nan "
                            "shao nan bei feng yong feng guan ju daya major odes zhou king wen hou ji legge",
            "description": "The 160 Airs of the States (Guofeng) and eight Major Odes "
                           "that tell the rise of the Zhou house, page by page on a Japanese movable-type print of the Keicho era, "
                           "with the Mao text and James Legge's English (1871 for the Airs, 1879 for the Major Odes).",
        },
        "texts": gf_rows + rows,
        "authors": [{"id": "shijing-poets", "name": "Poets of the Book of Odes", "dates": "c. 11th-6th c. BCE", "century": -10,
                     "era": "Axial Age", "tradition": "confucian", "language": "Chinese",
                     "bio": "The anonymous court and local poets whose songs were gathered in the Book of Odes (Shijing)."}],
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(gf_rows) + len(rows)} entries, {len(gf_pages) + len(all_pages)} page images")
    print(f"Airs of the States: column openings differing from the Wikisource text: {len(gf_report)}")
    for r in gf_report:
        print("   ", r)
    for c in low:
        print("  low-score column reading:", c)


if __name__ == "__main__":
    build()
