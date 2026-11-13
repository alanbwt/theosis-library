#!/usr/bin/env python3
"""
import_yijing.py - Classic of Changes (Zhouyi / Yijing): the 64 hexagram texts on the Ming print of 1596.

One entry per hexagram (64 entries). Each entry gives the hexagram statement (卦辭, Legge's "Thwan") and the six line
statements (爻辭; seven for hexagrams 1 and 2). Each section is the statements that begin on one page of the print, and
lists every page its text runs across.

Chain of evidence:
  1. SCAN     National Diet Library, [五經白文] (call no. WA35-19), a Nanjing print of the Five Classics with the main text
              only, postface by Li Deng 李登 dated Wanli 24 (1596); vol. 1 = 周易 (info:ndljp/pid/2545401, parent item
              2606385). IIIF https://dl.ndl.go.jp/api/iiif/2545401/manifest.json (140 canvases, each a two-page opening).
              The volume pid was found with the NDL branch API (https://dl.ndl.go.jp/api/item/branch?pid=...2606385).
              Each page is cut from its opening with an IIIF region request (boxes in data/sources/yijing/page-crops.json:
              the fold of the opening was located on the image and each page taken from the fold outward).
              Access restriction: PDM (public domain mark).
  2. MAPPING  The opening characters of every column on canvases 8-128 were read on the images and recorded in
              data/sources/yijing/column-heads.tsv (hexagram-figure columns marked T:乾下乾上 etc.). For each hexagram the
              readings are aligned to the received text in the order the print gives it (statement, Tuan 彖, Great Image
              大象, then each line statement followed by its Small Image 小象; hexagram 1 prints all line statements
              before the commentaries, hexagrams 1 and 2 add the Wenyan 文言) by a beam search over longest-common-
              subsequence scores. Every hexagram and line statement opens a column on the print (asserted). A statement
              belongs to the page where it begins; a section lists every page its statements run across.
  3. TEXT     Wikisource (zh) 周易/<hexagram> pages (revision ids in data/sources/yijing/wikisource-revisions.json), the
              blue "易經" block (statement and line statements). Where a page offers an alternative reading
              ({{另|a|b}}), the reading translated by Legge and printed in this Ming text is chosen (VARIANT). CC BY-SA 4.0.
  4. ENGLISH  James Legge, The Yî King, Sacred Books of the East vol. 16 (Oxford, 1882), "The Text".
              Hexagrams 1-32: the proofread Wikisource Page transcription (Page:Sacred Books of the East - Volume 16.djvu
              /91-160). Hexagrams 33-64: the text layer of the Commons scan of the same volume
              (File:Sacred Books of the East - Volume 16.djvu, pages 161-245), with every paragraph read against page
              images of the same edition (archive.org mlbd.sacredbooksofeas0000fmax.vol.16) and corrected
              (data/sources/yijing/legge-hex33-64-corrections.tsv). Legge's notes are left out. Public domain.

The Great Treatise (繫辭傳, Legge's Appendix III) follows on canvases 106-128 of the same volume and is built as 24 further
entries (orders 65-88), one per chapter in Zhu Xi's division:
  MAPPING  column openings on canvases 106L-128L (column-heads.tsv, checked again on the images 2026-11-12) aligned to the
           Wikisource text of 易傳/繫辭上 and 繫辭下 (beam search, then each position moved by up to two characters where the
           reading matches better). Legge's paragraphs are located in the Chinese by their opening words
           (data/sources/yijing/xici-paragraphs.tsv). A section is the paragraphs that begin on one page.
  TEXT     Wikisource (zh) 易傳/繫辭上, 易傳/繫辭下; two readings restored to the received text as printed (XICI_READINGS).
  ENGLISH  Legge, SBE 16, Appendix III, pp. 348-407: data/sources/yijing/legge-xici.txt, checked word by word against the
           Commons page images (File:Sacred Books of the East - Volume 16.djvu, pages 382-441).

Usage:
    python3 scripts/import_yijing.py
"""

import html
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT_P = Path(__file__).resolve().parent.parent
SRC = ROOT_P / "data" / "sources" / "yijing"
SCAN_DIR = ROOT_P / "site" / "assets" / "scans" / "yijing"
PUB_DIR = ROOT_P / "translations" / "published"
COLL = ROOT_P / "data" / "collections" / "yijing.json"
KEY = "yijing"
PREFIX = f"verified-{KEY}-"
TODAY = date.today().isoformat()
UA = "TheosisLibraryResearch/1.0 (non-commercial reference library)"
NDL_ITEM = "https://dl.ndl.go.jp/pid/2545401"
NDL_PARENT = "https://dl.ndl.go.jp/pid/2606385"
NDL_MANIFEST = "https://dl.ndl.go.jp/api/iiif/2545401/manifest.json"
WS_ZH = "https://zh.wikisource.org/wiki/%E5%91%A8%E6%98%93"
WS_EN = "https://en.wikisource.org/wiki/Index:Sacred_Books_of_the_East_-_Volume_16.djvu"
COMMONS = "https://commons.wikimedia.org/wiki/File:Sacred_Books_of_the_East_-_Volume_16.djvu"
IA_SBE = "https://archive.org/details/mlbd.sacredbooksofeas0000fmax.vol.16"
CJK = re.compile(r"[㐀-鿿豈-﫿\U00020000-\U0002ffff]")

# (name, pinyin, Unicode hexagram)
HEX = [
    ("乾", "Qian"), ("坤", "Kun"), ("屯", "Zhun"), ("蒙", "Meng"), ("需", "Xu"), ("訟", "Song"), ("師", "Shi"),
    ("比", "Bi"), ("小畜", "Xiaoxu"), ("履", "Lü"), ("泰", "Tai"), ("否", "Pi"), ("同人", "Tongren"), ("大有", "Dayou"),
    ("謙", "Qian"), ("豫", "Yu"), ("隨", "Sui"), ("蠱", "Gu"), ("臨", "Lin"), ("觀", "Guan"), ("噬嗑", "Shihe"),
    ("賁", "Bi"), ("剝", "Bo"), ("復", "Fu"), ("无妄", "Wuwang"), ("大畜", "Daxu"), ("頤", "Yi"), ("大過", "Daguo"),
    ("坎", "Kan"), ("離", "Li"), ("咸", "Xian"), ("恒", "Heng"), ("遯", "Dun"), ("大壯", "Dazhuang"), ("晉", "Jin"),
    ("明夷", "Mingyi"), ("家人", "Jiaren"), ("睽", "Kui"), ("蹇", "Jian"), ("解", "Xie"), ("損", "Sun"), ("益", "Yi"),
    ("夬", "Guai"), ("姤", "Gou"), ("萃", "Cui"), ("升", "Sheng"), ("困", "Kun"), ("井", "Jing"), ("革", "Ge"),
    ("鼎", "Ding"), ("震", "Zhen"), ("艮", "Gen"), ("漸", "Jian"), ("歸妹", "Guimei"), ("豐", "Feng"), ("旅", "Lü"),
    ("巽", "Xun"), ("兌", "Dui"), ("渙", "Huan"), ("節", "Jie"), ("中孚", "Zhongfu"), ("小過", "Xiaoguo"),
    ("既濟", "Jiji"), ("未濟", "Weiji"),
]
TRIGRAM_PY = {"乾": "Qian", "坤": "Kun", "震": "Zhen", "巽": "Xun", "坎": "Kan", "離": "Li", "艮": "Gen", "兌": "Dui"}
TRIGRAM_EN = {"乾": "heaven", "坤": "earth", "震": "thunder", "巽": "wind", "坎": "water", "離": "fire", "艮": "mountain",
              "兌": "lake"}

# Wikisource {{另|main|alternative}}: 0 = main reading (default), 1 = alternative, or a literal string.
# The choice follows the reading Legge translates and the Ming print shows.
VARIANT = {
    ("中孚", "既"): "幾", ("剝", "德車"): 1, ("升", "享"): 1, ("同人", "庸"): 1, ("否", "包"): 1, ("噬嗑", "昔"): "腊",
    ("困", "蔾"): 1, ("困", "荼荼"): 1, ("困", "轝"): 1, ("坎", "尊酒簋，貳用缶。内約自牖"): 1, ("坎", "禔"): 1,
    ("大壯", "轝"): 1, ("大壯", "腹"): 1, ("大有", "轝"): 1, ("大有", "尫"): 1, ("大有", "佑"): "祐", ("大畜", "告"): 1,
    ("小畜", "車"): 1, ("小畜", "輹"): 1, ("小畜", "得"): 1, ("恒", "震"): 1, ("損", "祀"): 1, ("旅", "僮"): 1,
    ("晉", "矢"): 1, ("比", "敺"): 1, ("睽", "𧤊"): 1, ("艮", "裂"): 1, ("艮", "閽"): 1, ("艮", "孚"): 1, ("萃", "資"): 1,
    ("解", "惟"): 1, ("豫", "戠"): 1, ("離", "差"): 1, ("鼎", "刑"): 1,
}
# character pairs treated as the same in the alignment of column readings
EQUIV = [set(s) for s in ["于於", "愼慎", "為爲", "恒恆", "无無", "卽即", "羣群", "牀床", "說悅", "游遊",
                          "腊昔", "眞真", "禦御", "茲兹", "晝昼", "惡悪", "繫系", "號号", "衆眾", "鄰隣", "敎教",
                          "措錯", "盪荡", "揜掩", "僞偽", "慙慚"]]


def eq(a, b):
    return a == b or any(a in s and b in s for s in EQUIV)


def cjk(s):
    return [c for c in s if CJK.match(c)]


# ---------------------------------------------------------------- Chinese (Wikisource)

def clean_zh(name, s):
    s = re.sub(r"-\{([^{}]*)\}-", r"\1", s)

    def rep(m):
        a, b = m.group(1), m.group(2)
        ch = VARIANT.get((name, a), 0)
        return a if ch == 0 else (b if ch == 1 else ch)
    s = re.sub(r"\{\{另\|([^|{}]*)\|([^{}]*)\}\}", rep, s)
    s = re.sub(r"\{\{\*\|[^{}]*\}\}", "", s)
    s = re.sub(r"<[^>]+>", "", s).replace("'''", "").replace("{{gap}}", "")
    assert "{{" not in s and "}" not in s, (name, s)
    return s.strip()


def parse_hex(name):
    """Return dict: trig, judg (str), lines [str], tuan [str], xda (str), xxiao [str], wenyan [str]."""
    t = (SRC / "wikisource-zh" / f"{name}.wiki").read_text(encoding="utf-8")
    t = re.sub(r"-\{T\|[^}]*\}-", "", t)
    m = re.search(r"\]\]\s*(\S+下\S+上)", t)
    out = {"trig": clean_zh(name, m.group(1)), "judg": [], "lines": [], "tuan": [], "xda": None, "xxiao": [], "wenyan": []}
    state = None
    for line in t.splitlines():
        if "易經：" in line:
            state = "jing"
            continue
        if line.startswith("*'''彖曰"):
            state = "tuan"
            continue
        if line.startswith("*'''象曰"):
            state = "xiang"
            continue
        if line.startswith("*'''文言曰"):
            state = "wenyan"
            continue
        if not line.startswith("*") or state is None:
            continue
        body = clean_zh(name, re.sub(r"^\*[*#:]*", "", line))
        if not body:
            continue
        if state == "jing":
            (out["lines"] if line.startswith("*#") else out["judg"]).append(body)
        elif state == "tuan":
            out["tuan"].append(body)
        elif state == "xiang":
            if line.startswith("*#"):
                out["xxiao"].append(body)
            else:
                assert out["xda"] is None, (name, line)
                out["xda"] = body
        else:
            out["wenyan"].append(body)
    out["judg"] = "".join(out["judg"])
    if name == "艮":                     # the name is the first word of the statement; drop Wikisource's label
        out["judg"] = out["judg"].replace("艮：艮其背", "艮其背")
    exp = 7 if name in ("乾", "坤") else 6
    assert len(out["lines"]) == exp and len(out["xxiao"]) == exp, name
    return out


def print_blocks(name, h):
    """Blocks in the order the Ming print gives them: (kind, n, text)."""
    B = [("judg", 0, h["judg"])]
    tuan = ("tuan", 0, "彖曰" + "".join(h["tuan"]))
    xda = ("xda", 0, "象曰" + h["xda"])
    if name == "乾":
        B += [("line", k, l) for k, l in enumerate(h["lines"], 1)]
        B += [tuan, xda] + [("xxiao", k, x) for k, x in enumerate(h["xxiao"], 1)]
    else:
        B += [tuan, xda]
        for k, (l, x) in enumerate(zip(h["lines"], h["xxiao"]), 1):
            B += [("line", k, l), ("xxiao", k, "象曰" + x)]
    if name in ("乾", "坤"):
        B += [("wy", k, ("文言曰" if k == 0 else "") + w) for k, w in enumerate(h["wenyan"])]
    return B


# ---------------------------------------------------------------- English (Legge, SBE 16)

def ws_page(n):
    t = (SRC / "sbe16" / "wikisource" / f"page-{n:03d}.wiki").read_text(encoding="utf-8")
    t = re.sub(r"<noinclude>.*?</noinclude>", "", t, flags=re.S)
    if "<section" not in t:
        return t
    return "\n".join(re.findall(r'<section begin="text"\s*/>(.*?)<section end="text"\s*/>', t, re.S))


def ws_detemplate(x):
    x = re.sub(r"\{\{anchor\|tuan\}\}", "\u0001TUAN ", x)
    x = re.sub(r"\{\{anchor\+\|par(\d+)\|\d+\.\}\}", lambda m: f"\u0001PAR{m.group(1)} ", x)
    x = re.sub(r"\{\{dhr[^{}]*(\{\{[^{}]*\}\}[^{}]*)*\}\}", "\n\n", x)
    x = x.replace("{{nop}}", "")
    for _ in range(5):
        x = re.sub(r"\{\{tooltip\|((?:[^{}|]|\{\{[^{}]*\}\})*)\|[^{}]*\}\}", r"\1", x)
        x = re.sub(r"\{\{sp\|([^{}|]*)\|([^{}|]*)\}\}", r"\1\2", x)
        x = re.sub(r"\{\{(?:sc|asc|smaller|larger|x-larger|nowrap|c|center)\|([^{}]*)\}\}", r"\1", x)
        x = re.sub(r"\{\{font-(?:size|stretch)\|[^{}|]*\|([^{}]*)\}\}", r"\1", x)
        x = re.sub(r"\{\{SIC\|([^{}|]*)\|[^{}]*\}\}", r"\1", x)
        x = re.sub(r"\{\{lang\|[^{}|]*\|([^{}]*)\}\}", r"\1", x)
    x = re.sub(r"\{\{rule[^{}]*\}\}", "", x)
    x = re.sub(r"\{\{hws\|[^{}|]*\|([^{}|]*)\}\}\s*\{\{hwe\|[^{}|]*\|[^{}|]*\}\}", r"\1", x)
    x = re.sub(r"\{\{(?:spw|lsp)\|([^{}|]*)\|([^{}|]*)\}\}", r"\1\2", x)
    x = re.sub(r"\{\{(?:spw|lsp)\|([^{}|]*)\}\}", r"\1", x)
    x = re.sub(r"\{\{lsp\|[^{}|]*\|([^{}|]*)\|([^{}|]*)\}\}", r"\1\2", x)
    x = x.replace("{{div end}}", "")
    for _ in range(3):
        x = re.sub(r"\{\{main other\|[^{}]*\}\}", "", x)
    x = re.sub(r"</?div>", "", x)
    x = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", x)
    x = re.sub(r"\[\[([^\]]*)\]\]", r"\1", x)
    x = re.sub(r"''([^']+)''", r"<em>\1</em>", x)
    left = re.findall(r"\{\{[^{}]*\}\}", x)
    assert not left, left[:5]
    return x


ROM = {"I": 1, "V": 5, "X": 10, "L": 50}


def roman(s):
    return sum(ROM[c] * (-1 if i + 1 < len(s) and ROM[c] < ROM[s[i + 1]] else 1) for i, c in enumerate(s))


def legge_1_32():
    x = ws_detemplate("\n".join(ws_page(n) for n in range(91, 161)))
    heads = list(re.finditer(r"^\s*([IVXL]+)\. The (.*?) Hexagram\.\s*$", x, re.M))
    out = {}
    for k, m in enumerate(heads):
        n = roman(m.group(1))
        if n > 32:
            break
        body = x[m.end():heads[k + 1].start() if k + 1 < len(heads) else len(x)]
        d = {"name": m.group(2).strip()}
        for s in body.split("\u0001")[1:]:
            mm = re.match(r"(TUAN|PAR(\d+)) ", s)
            txt = re.split(r"\n\s*(?:TEXT\. SECTION|Explanation of)", s[mm.end():])[0]
            txt = re.sub(r"\s+", " ", txt).replace("&amp;", "&").strip()
            d["judg" if mm.group(1) == "TUAN" else int(mm.group(2))] = txt
        # two paragraph anchors are missing in the transcription (hexagram 28, lines 1-2): split on "1. ", "2. "
        for key in ["judg"] + list(range(1, 8)):
            if key in d:
                parts = re.split(r"\s(\d)\.\s(?=The |In |\()", d[key])
                if len(parts) > 1:
                    d[key] = parts[0].strip()
                    for num, txt in zip(parts[1::2], parts[2::2]):
                        assert int(num) not in d, (n, num)
                        d[int(num)] = txt.strip()
        d["pages"] = None
        out[n] = d
    # printed page numbers: Wikisource Page n = printed page n - 34
    for n in range(1, 33):
        w = (SRC / "sbe16" / "wikisource" / f"hexagram-{n:02d}.wiki").read_text(encoding="utf-8")
        m = re.search(r'from=(\d+) to=(\d+) (?:onlysection|tosection)="text"', w)
        m1 = re.search(r'include=(\d+) onlysection="text"', w)
        if m:
            out[n]["pages"] = (int(m.group(1)) - 34, int(m.group(2)) - 34)
        elif m1:
            out[n]["pages"] = (int(m1.group(1)) - 34, int(m1.group(1)) - 34)
        else:                     # hexagram 32 has no transcluding page yet; its text is on Page 159-160 (proofread)
            assert n == 32
            out[n]["pages"] = (159 - 34, 160 - 34)
    return out


def djvu_main_lines(P, n):
    ls = [l.strip() for l in P[str(n)].splitlines() if l.strip()]
    if ls and re.search(r"(SECT|KING|APPENDIX|CHAP|HEXAGRAM)", ls[0].upper()):
        ls = ls[1:]
    ls = [l for l in ls if l not in ("TEXT.", "TEXT", "TEXT*") and not re.match(r"^\d+\s+THE\s+Y", l)]
    out = []
    for i, l in enumerate(ls):
        nxt = ls[i + 1] if i + 1 < len(ls) else ""
        if len(l) > 58 and len(nxt) > 58:          # Legge's notes are set in small type: long lines
            break
        out.append(l)
    while out and len(out[-1]) > 58:
        out.pop()
    return out


def legge_33_64():
    P = json.loads((SRC / "sbe16" / "commons-djvu-text.json").read_text(encoding="utf-8"))
    hexs, cur, para = [], None, None
    for n in range(161, 246):
        for l in djvu_main_lines(P, n):
            m = re.match(r"^([XLVI1l ]+)\.\s*The (.+?) Hexagram\.?$", l)
            if m:
                cur = {"name": m.group(2), "pages": [n], "paras": []}
                hexs.append(cur)
                para = None
                continue
            if cur is None:
                continue
            if n not in cur["pages"]:
                cur["pages"].append(n)
            mm = re.match(r"^([1-7il])\.\s+(.*)$", l)
            if mm or para is None:
                key = {"i": "1", "l": "1"}.get(mm.group(1), mm.group(1)) if mm else "J"
                para = [key, mm.group(2) if mm else l]
                cur["paras"].append(para)
            else:
                para[1] = para[1][:-1] + l if para[1].endswith("-") else para[1] + " " + l
    assert len(hexs) == 32, len(hexs)
    out = {}
    for k, h in enumerate(hexs):
        d = {"name": h["name"], "pages": (h["pages"][0] - 34, h["pages"][-1] - 34)}
        for key, t in h["paras"]:
            d["judg" if key == "J" else int(key)] = t
        out[33 + k] = d
    for line in (SRC / "legge-hex33-64-corrections.tsv").read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        n, p, a, b = line.split("\t")
        n = int(n)
        key = {"N": "name", "J": "judg"}.get(p) or int(p)
        s = out[n][key]
        assert a in s, (n, p, a)
        out[n][key] = s[:s.index(a)] if b == "<CUT>" else s.replace(a, b, 1)
    for n, d in out.items():
        for k, v in list(d.items()):
            if k == "pages":
                continue
            v = re.sub(r" ([;:?!])", r"\1", v)       # the OCR sets the printed thin space before ; : ? as a space
            v = v.replace("— ", "—").replace(" —", "—")
            d[k] = re.sub(r"\s+", " ", v).strip()
        assert all(k in d for k in ["judg", 1, 2, 3, 4, 5, 6]), (n, list(d))
    return out


# ---------------------------------------------------------------- column readings and alignment

def load_layout():
    pages = []
    for line in (SRC / "column-heads.tsv").read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        canvas, side, heads = line.split("\t")
        cols = []
        for i, h in enumerate(heads.split(), 1):
            kind = {"T:": "title", "X:": "other"}.get(h[:2], "blank" if h == "-" else "text")
            cols.append((i, kind, h[2:] if kind in ("title", "other") else h))
        pages.append(((int(canvas), side), cols))
    return pages


def lcs(h, seg):
    n, m = len(h), len(seg)
    L = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n):
        for j in range(m):
            L[i + 1][j + 1] = L[i][j] + 1 if eq(h[i], seg[j]) else max(L[i][j + 1], L[i + 1][j])
    return L[n][m] + (0.5 if seg and eq(h[0], seg[0]) else 0)


def beam_align(heads, chars, starts, K=40):
    """Positions of the column readings in chars. Continuation columns hold 11-15 characters; a column may end early
    only where a new block (statement or commentary) starts."""
    beams = [(0.0, [])]
    for h in heads:
        nb = []
        for sc, path in beams:
            prev = path[-1] if path else None
            cands = [0] if prev is None else range(prev + 1, min(len(chars), prev + 18))
            for p in cands:
                s = 2 * lcs(h, chars[p:p + len(h) + 1])
                if prev is not None:
                    gap = p - prev
                    s -= 0.5 * max(0, gap - 15) if p in starts else 0.6 * max(0, 11 - gap) + 0.6 * max(0, gap - 15)
                nb.append((sc + s, path + [p]))
        nb.sort(key=lambda x: -x[0])
        seen, beams = set(), []
        for sc, path in nb:
            if path[-1] not in seen:
                seen.add(path[-1])
                beams.append((sc, path))
            if len(beams) >= K:
                break
    return beams[0][1]


def hexagram_segments():
    """Split the column layout (canvases up to 105) into 64 hexagram segments at the figure columns."""
    segs = []
    for page, cols in load_layout():
        if page[0] > 105:
            break
        for i, kind, h in cols:
            if kind == "title" and re.match(r".+下.+上$", h):
                segs.append({"trig": h, "fig": (page, i), "cols": []})
            elif kind == "text" and segs:
                segs[-1]["cols"].append((page, i, h))
    assert len(segs) == 64, len(segs)
    return segs


# ---------------------------------------------------------------- scans

def side_name(side):
    return "right-hand" if side == "R" else "left-hand"


def page_label(page):
    return f"canvas {page[0]}, {side_name(page[1])} page"


def scan_file(page):
    return f"{KEY}/ndl-wa35-19-1-{page[0]:03d}{page[1].lower()}.jpg"


def ensure_scans(pages):
    boxes = json.loads((SRC / "page-crops.json").read_text(encoding="utf-8"))
    svc = {}
    for line in (SRC / "iiif-canvases.tsv").read_text(encoding="utf-8").splitlines():
        n, _, url = line.split("\t")
        svc[int(n)] = url
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    from io import BytesIO
    from PIL import Image
    for page in pages:
        dst = ROOT_P / "site" / "assets" / "scans" / scan_file(page)
        if dst.exists() and dst.stat().st_size > 10_000:
            continue
        x1, y1, x2, y2 = boxes[f"{page[0]}{page[1]}"]["box"]
        url = f"{svc[page[0]]}/{x1},{y1},{x2 - x1},{y2 - y1}/,2200/0/default.jpg"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        for attempt in range(4):
            try:
                data = urllib.request.urlopen(req, timeout=180).read()
                break
            except Exception:
                time.sleep(10 * (attempt + 1))
        im = Image.open(BytesIO(data)).convert("RGB")
        im.save(dst, "JPEG", quality=82, optimize=True)
        time.sleep(1)


# ---------------------------------------------------------------- the Great Treatise (繫辭傳)

XICI = [(1, "繫辭上", "上"), (2, "繫辭下", "下")]
# Readings of the Wikisource page replaced by the received reading that the Ming print carries and Legge translates.
XICI_READINGS = {
    2: [("柔之為道，不利近者", "柔之為道，不利遠者"),          # print 126L col 7 遠者其要; Legge "not good to be far"
        ("三與五同功而異位，其遇不同：", "三與五同功而異位，")],  # not in the print (126L col 8) nor in Legge
}


def xici_text(part, name):
    """Wikisource 易傳/繫辭上|下 as one string (punctuation kept, wiki markup removed)."""
    t = (SRC / "wikisource-zh" / f"{name}.wiki").read_text(encoding="utf-8")
    t = re.sub(r"\{\{(?:NoteTA|Header)[^{}]*\}\}", "", t)
    t = t.replace("{{gap}}", "").replace("''''''", "")
    t = re.sub(r"==[^=\n]+==", "", t)
    t = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[\[周易/([^\]|]*)\]\]", r"\1", t)
    t = re.sub(r"^:", "", t, flags=re.M)
    assert "{{" not in t and "[[" not in t and "<" not in t, name
    t = re.sub(r"\s+", "", t)
    for a, b in XICI_READINGS.get(part, []):
        assert t.count(a) == 1, (name, a)
        t = t.replace(a, b)
    return t


def xici_paragraphs(part, name):
    """Split the Chinese at the openings of Legge's paragraphs (data/sources/yijing/xici-paragraphs.tsv).
    Returns (cjk chars, [{ch, n, zh, start, end}]) with start/end as indices into the CJK characters."""
    txt = xici_text(part, name)
    idx = [k for k, c in enumerate(txt) if CJK.match(c)]
    cj = "".join(txt[k] for k in idx)
    rows = [l.split("\t") for l in (SRC / "xici-paragraphs.tsv").read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")]
    out, pos = [], 0
    for p, ch, n, op in rows:
        if int(p) != part:
            continue
        j = cj.find("".join(cjk(op)), pos)
        assert j >= 0, (part, n, op)
        out.append({"ch": int(ch), "n": int(n), "start": j})
        pos = j + 1
    assert out[0]["start"] == 0
    for k, u in enumerate(out):
        u["end"] = out[k + 1]["start"] if k + 1 < len(out) else len(cj)
        a = idx[u["start"]]
        while a > 0 and txt[a - 1] in "「『":
            a -= 1
        b = len(txt)
        if k + 1 < len(out):
            b = idx[out[k + 1]["start"]]
            while txt[b - 1] in "「『":
                b -= 1
        u["zh"] = txt[a:b]
        assert len(cjk(u["zh"])) == u["end"] - u["start"]
    return cj, out


def legge_xici():
    """Legge, SBE 16, Appendix III: {(part, n): {"ch": chapter, "paras": [printed paragraphs]}}."""
    out, part, ch, cur = {}, 0, 0, None
    for line in (SRC / "legge-xici.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        if line.startswith("=== SECTION"):
            part = int(line.split()[-1])
            continue
        if line.startswith("== CHAPTER"):
            ch = int(line.split()[-1])
            continue
        m = re.match(r"^(\d+)\. (.*)$", line)
        if m:
            cur = {"ch": ch, "paras": [m.group(2).strip()]}
            out[(part, int(m.group(1)))] = cur
        else:
            assert line.startswith("+ "), line[:40]
            cur["paras"].append(line[2:].strip())
    return out


def xici_columns():
    """Text columns of the print for each part of the Great Treatise, from the column readings."""
    segs, cur = {1: [], 2: []}, None
    for page, cols in load_layout():
        if page[0] < 106:
            continue
        for i, kind, h in cols:
            if kind == "title" and h in ("繫辭上傳", "繫辭下傳"):
                cur = 1 if h == "繫辭上傳" else 2
            elif kind == "other" and h == "說卦傳":
                cur = None
            elif kind == "text" and cur:
                segs[cur].append((page, i, h))
    return segs


def refine(heads, chars, path):
    """Move a column position by up to two characters where the reading then matches the text exactly or better."""
    out = []
    for h, p in zip(heads, path):
        def score(q):
            seg = chars[q:q + len(h)]
            return sum(1 for a, b in zip(h, seg) if eq(a, b)) + (0.5 if seg and eq(h[0], seg[0]) else 0)
        cands = [q for q in (p - 2, p - 1, p + 1, p + 2) if 0 <= q < len(chars) and eq(h[0], chars[q])]
        best = max([p] + cands, key=lambda q: (score(q), q == p))
        out.append(best)
    assert all(b > a for a, b in zip(out, out[1:]))
    return out


def build_xici(order0):
    en = legge_xici()
    layout = dict(load_layout())
    revs = json.loads((SRC / "wikisource-revisions.json").read_text(encoding="utf-8"))
    segs = xici_columns()
    rows, all_pages, report = [], [], []
    order = order0
    for part, name, half in XICI:
        chars, paras = xici_paragraphs(part, name)
        chars = list(chars)
        assert [u["n"] for u in paras] == sorted(n for (p, n) in en if p == part)
        starts = {u["start"] for u in paras}
        txt = xici_text(part, name)
        k = 0
        for c in txt:                      # sentence openings: the print may start a new column there
            if CJK.match(c):
                k += 1
            elif c in "。！？；」":
                starts.add(k)
        heads = [h for _, _, h in segs[part]]
        path = refine(heads, chars, beam_align(heads, chars, starts))
        cols = list(zip(segs[part], path))
        for (page, i, hd), p in cols:
            assert lcs(hd, chars[p:p + len(hd) + 1]) >= len(hd) - 0.5, (name, page, i, hd)
        colstart = {p: (page, i, hd) for (page, i, hd), p in cols}

        def col_at(o):
            return [c for c in cols if c[1] <= o][-1]

        page_order = []
        for c, _ in cols:
            if c[0] not in page_order:
                page_order.append(c[0])
        for chap in sorted({u["ch"] for u in paras}):
            us = [u for u in paras if u["ch"] == chap]
            for u in us:
                u["col"] = col_at(u["start"])
                u["p0"] = u["col"][0][0]
                u["p1"] = col_at(u["end"] - 1)[0][0]
                e = en[(part, u["n"])]
                assert e["ch"] == chap, (part, u["n"], e["ch"], chap)
                u["en"] = e["paras"]
            groups = {}
            for u in us:
                groups.setdefault(u["p0"], []).append(u)
            sections, files_all = [], []
            for pg in [p for p in page_order if p in groups]:
                gu = groups[pg]
                last_page = max((u["p1"] for u in gu), key=page_order.index)
                span = page_order[page_order.index(pg):page_order.index(last_page) + 1]
                files = [scan_file(p) for p in span]
                for f in files:
                    if f not in files_all:
                        files_all.append(f)
                lay = layout[pg]
                ncols = sum(1 for c in lay if c[1] != "blank")
                note = [f"National Diet Library WA35-19 [五經白文], vol. 1 (周易), IIIF {page_label(pg)}: {ncols} columns, main text "
                        "with punctuation circles and small sound glosses."]
                titles = [f"column {c[0]} carries the heading {c[2]}" for c in lay if c[1] == "title"]
                if titles:
                    note.append("On this page " + "; ".join(titles) + ".")
                labs = []
                for u in gu:
                    (cpage, ci, chd), cp = u["col"]
                    if cp == u["start"]:
                        labs.append(f"paragraph {u['n']} opens column {ci} ‹{chd}›")
                    else:
                        labs.append(f"paragraph {u['n']} begins within column {ci}, which opens ‹{chd}›")
                note.append("Checked on the image (column openings aligned to the text): " + "; ".join(labs) + ".")
                for u in gu:
                    if u["p1"] != pg:
                        nxt = [c for c, p in cols if c[0] == u["p1"]][0]
                        note.append(f"Paragraph {u['n']} runs on to {page_label(u['p1'])} (first column ‹{nxt[2]}›).")
                sec_cols = [(c, p) for c, p in cols if any(u["start"] <= p < u["end"] for u in gu)]
                var = column_variants(sec_cols, chars)
                if var:
                    note.append("Column openings that differ from the received text: " + "; ".join(var) + ".")
                note.append("The Chinese shown is the received text from Wikisource, not a transcription of this print.")
                zh_html = "".join(f"<p><sup>{u['n']}</sup>{esc(u['zh'])}</p>" for u in gu)
                en_html = "".join(f"<p><sup>{u['n']}</sup>{u['en'][0]}</p>" + "".join(f"<p>{x}</p>" for x in u["en"][1:])
                                  for u in gu)
                rng = (f"paragraphs {gu[0]['n']}-{gu[-1]['n']}" if len(gu) > 1 else f"paragraph {gu[0]['n']}")
                sections.append({
                    "section": f"c{pg[0]}{pg[1].lower()}",
                    "original_ref": f"Great Treatise (繫辭{half}), chapter {chap}; Legge Section {'I' * part}, {rng}; "
                                    f"NDL WA35-19 vol. 1, {page_label(pg)}",
                    "original_text": zh_html,
                    "text": en_html,
                    "scan_pages": files,
                    "scan_note": " ".join(note),
                })
                report.append((part, chap, pg, var))
            for f in files_all:
                if f not in all_pages:
                    all_pages.append(f)
            pa, pb = us[0]["n"], us[-1]["n"]
            pages_here = [p for p in page_order if scan_file(p) in files_all]
            tid = f"{PREFIX}xici-{part}-{chap:02d}"
            roman_part = "I" * part
            title = f"Classic of Changes, Great Treatise, Part {part}, Chapter {chap} (Ming print of 1596)"
            desc = (f"Chapter {chap} of part {part} of the Great Treatise (繫辭傳 Xici zhuan) on the Classic of Changes, page by "
                    "page on a Ming print of the Five Classics (1596), with the Chinese text and James Legge's English.")
            intro = (
                "<p>The Great Treatise (繫辭傳 <em>Xici zhuan</em>, \"Commentary on the Appended Statements\"; Legge's \"Great "
                "Appendix\") is the longest of the Ten Wings, the commentaries attached to the Classic of Changes. It is an "
                "essay in two parts on how the hexagrams were made, how the yarrow stalks are counted, and how the book "
                "reflects the workings of heaven and earth. Tradition ascribed it to Confucius; it is now generally dated to "
                "the late Warring States period (4th to 3rd century BCE), and part of it is preserved on the Mawangdui silk "
                f"manuscript of 168 BCE. This is chapter {chap} of part {part} ({half}), in the chapter division of Zhu Xi "
                f"(1130-1200), which Legge follows; Legge numbers his paragraphs straight through each part (here {pa}"
                + (f"-{pb}" if pb != pa else "") + ").</p>"
                "<p>The photographs are of the first volume of a Five Classics printed in Nanjing with the main text only and "
                "punctuation circles, with a postface by Li Deng dated Wanli 24 (1596); the National Diet Library, Tokyo, "
                "holds the only known copy of these five volumes (call no. WA35-19). The Great Treatise follows the 64 "
                "hexagrams in this volume, from canvas 106 to canvas 128, and its passages stand in the order of Zhu Xi's "
                f"edition. In this copy the chapter runs from {page_label(pages_here[0])} to {page_label(pages_here[-1])}. "
                "Each section gathers the paragraphs that begin on one page and links to that page and to any page the last "
                "paragraph runs onto; the page boundaries were found by reading the first characters of every column on the "
                "photographs and aligning them to the text.</p>"
                "<p>The Chinese is the received text from Wikisource. The English is James Legge's translation in Sacred Books "
                f"of the East, volume 16 (1882), Appendix III, Section {roman_part}, Chapter {chap}; his notes are not "
                "reproduced. Legge adds words in parentheses to make the sense plain; they are his.</p>"
            )
            entry = {
                "id": tid, "slug": tid, "title": title,
                "language": "Classical Chinese / English",
                "source": "National Diet Library WA35-19 (Ming Five Classics print with postface of 1596, vol. 1, Zhouyi) + "
                          "Wikisource received text + James Legge, Sacred Books of the East 16 (1882), Appendix III",
                "description": desc,
                "introduction": intro,
                "translator_notes": [
                    f"English: James Legge, The Yî King, Sacred Books of the East vol. 16 (1882), Appendix III (The Great "
                    f"Appendix), Section {roman_part}, Chapter {chap}, paragraphs {pa}" + (f"-{pb}" if pb != pa else "") + ".",
                    "Legge's notes after each chapter are left out. Where one numbered paragraph is printed as several "
                    "paragraphs, they are kept as printed.",
                ],
                "translation": sections,
                "verification": {
                    "scan_source": "National Diet Library Digital Collections, [五經白文] vol. 1 (周易), " + NDL_ITEM
                                   + " (parent item " + NDL_PARENT + "); IIIF manifest " + NDL_MANIFEST,
                    "scan_license": "Public domain (NDL access restriction PDM, public domain mark); each page is cut from its two-page opening",
                    "scan_manuscript": "National Diet Library, call no. WA35-19, [五經白文] 10 vols, Nanjing woodblock print, postface by "
                                       "Li Deng dated Wanli 24 (1596), main text only with punctuation; vol. 1 = 周易, with the "
                                       "Great Treatise on canvases 106-128",
                    "scan_mapping": "The opening characters of every column on canvases 106-128 were read on the images "
                                    "(data/sources/yijing/column-heads.tsv) and aligned to the received text; Legge's paragraphs "
                                    "were located in the Chinese by their opening words (data/sources/yijing/xici-paragraphs.tsv). "
                                    "A section starts on the page where its first paragraph begins and lists every page its text "
                                    "runs across.",
                    "scan_mapping_urls": [NDL_ITEM, NDL_MANIFEST],
                    "scan_local_paths": files_all,
                    "original_text_source": f"Wikisource (zh) 易傳/{name} https://zh.wikisource.org/wiki/"
                                            + urllib.parse.quote(f"易傳/{name}") + f" (revision {revs.get('易傳/' + name, '')})"
                                            + ("; two readings restored to the received text as printed: 不利遠者, and 其遇不同 "
                                               "left out (chapter 9)" if part == 2 else ""),
                    "original_text_license": "Ancient text public domain; Wikisource transcription CC BY-SA 4.0",
                    "translation_source": "James Legge, The Yî King, Sacred Books of the East vol. 16 (Oxford, 1882), Appendix III, "
                                          "pp. 348-407; transcription (data/sources/yijing/legge-xici.txt) checked word by word "
                                          "against the page images of " + COMMONS + " (pages 382-441)",
                    "translation_license": "Public domain (published 1882; Legge died 1897)",
                    "translator": "James Legge (1882)",
                    "verified_date": TODAY,
                },
            }
            (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            rows.append({
                "id": tid, "slug": tid, "order": order,
                "title": title, "author_id": "yizhuan-authors", "language": "Classical Chinese",
                "era": "Axial Age", "tradition": "confucian", "category": "philosophy",
                "date_approx": "Warring States (4th-3rd c. BCE); print with postface of 1596",
                "century": -3,
                "source": entry["source"], "description": desc,
                "themes": ["yijing", "xici", "great-treatise", "ten-wings", "classic-of-changes", "confucian", "chinese",
                           "verified"],
                "is_first_translation": False, "status": "published",
                "scans": {"pages": [{"file": f, "caption": f"NDL WA35-19 vol. 1, canvas {int(f[-8:-5])}, {side_name(f[-5].upper())} page"}
                                    for f in files_all]},
            })
            order += 1
            print(f"  {tid}: {len(sections)} sections, {len(files_all)} pages")
    return rows, all_pages, report


# ---------------------------------------------------------------- build

def column_variants(cols_in_section, chars):
    out = []
    for (page, i, h), p in cols_in_section:
        seg = chars[p:p + len(h)]
        if len(seg) == len(h) and all(eq(a, b) for a, b in zip(h, seg)):
            continue
        out.append(f"{page_label(page)}, column {i} reads ‹{h}› where the received text has ‹{''.join(seg)}›")
    return out


def esc(s):
    return html.escape(s, quote=False)


def build():
    en = {**legge_1_32(), **legge_33_64()}
    assert sorted(en) == list(range(1, 65))
    segs = hexagram_segments()
    layout = dict(load_layout())
    revs = json.loads((SRC / "wikisource-revisions.json").read_text(encoding="utf-8"))
    rows, all_pages, report = [], [], []
    for num, ((name, py), seg) in enumerate(zip(HEX, segs), 1):
        h = parse_hex(name)
        assert seg["trig"] == h["trig"], (name, seg["trig"], h["trig"])
        blocks = print_blocks(name, h)
        chars, starts, bstart = [], set(), []
        for kind, k, txt in blocks:
            starts.add(len(chars))
            bstart.append(len(chars))
            chars += cjk(txt)
        heads = [c[2] for c in seg["cols"]]
        path = beam_align(heads, chars, starts)
        cols = list(zip(seg["cols"], path))
        for (page, i, hd), p in cols:
            assert lcs(hd, chars[p:p + len(hd) + 1]) >= len(hd) - 0.5, (name, page, i, hd)
        colstart = {p: (page, i, hd) for (page, i, hd), p in cols}

        def page_at(o):
            return [c for c in cols if c[1] <= o][-1][0][0]

        exp = 7 if name in ("乾", "坤") else 6
        e = en[num]
        units = []
        for bi, (kind, k, txt) in enumerate(blocks):
            if kind not in ("judg", "line"):
                continue
            st = bstart[bi]
            end = bstart[bi + 1] if bi + 1 < len(blocks) else len(chars)
            assert st in colstart, (name, kind, k)              # every statement opens a column on the print
            units.append({"kind": kind, "n": k, "zh": txt, "en": e["judg" if kind == "judg" else k],
                          "start": st, "end": end, "p0": page_at(st), "p1": page_at(end - 1), "col": colstart[st]})
        assert len(units) == exp + 1
        fig_page, fig_col = seg["fig"]
        fig_before = units[0]["p0"] != fig_page          # figure in the last column of the previous page (頤)
        if fig_before:
            assert seg["fig"][1] == 8, (name, units[0]["p0"], fig_page)
        # page order of this hexagram
        order = []
        for c, _ in cols:
            if c[0] not in order:
                order.append(c[0])
        groups = {}
        for u in units:
            groups.setdefault(u["p0"], []).append(u)
        sections, files_all = [], []
        for pg in [p for p in order if p in groups]:
            us = groups[pg]
            last_page = max((u["p1"] for u in us), key=order.index)
            span = order[order.index(pg):order.index(last_page) + 1]
            if fig_before and pg == units[0]["p0"]:
                span = [fig_page] + span
            files = [scan_file(p) for p in span]
            for f in files:
                if f not in files_all:
                    files_all.append(f)
            lay = layout[pg]
            ncols = sum(1 for c in lay if c[1] != "blank")
            note = [f"National Diet Library WA35-19 [五經白文], vol. 1 (周易), IIIF {page_label(pg)}: {ncols} columns, main text "
                    "with punctuation circles and small sound glosses."]
            if pg == fig_page:
                note.append(f"Column {fig_col} carries the hexagram figure with the trigram names {seg['trig']}.")
            elif fig_before and pg == units[0]["p0"]:
                note.append(f"The hexagram figure with the trigram names {seg['trig']} stands in the last column (column {fig_col}) "
                            f"of the facing {page_label(fig_page)}, which is listed first.")
            labels = []
            for u in us:
                lab = "the hexagram statement" if u["kind"] == "judg" else f"line statement {u['n']}"
                labels.append(f"{lab} opens column {u['col'][1]} ‹{u['col'][2]}›")
            note.append("Checked on the image: " + "; ".join(labels) + ".")
            note.append("Between the statements the print gives the commentaries of the Ten Wings (彖曰, 象曰"
                        + (", 文言曰" if name in ("乾", "坤") else "") + "), which are not part of this section.")
            runs = [u for u in us if u["p1"] != pg]
            for u in runs:
                lab = "The hexagram statement" if u["kind"] == "judg" else f"Line statement {u['n']}"
                nxt = [c for c, p in cols if c[0] == u["p1"]][0]
                note.append(f"{lab} runs on to {page_label(u['p1'])} (first column ‹{nxt[2]}›).")
            sec_cols = [(c, p) for c, p in cols if any(u["start"] <= p < u["end"] for u in us)]
            var = column_variants(sec_cols, chars)
            if var:
                note.append("Column openings that differ from the received text: " + "; ".join(var) + ".")
            note.append("The Chinese shown is the received text from Wikisource, not a transcription of this print.")
            zh_html, en_html = [], []
            for u in us:
                sup = "" if u["kind"] == "judg" else f"<sup>{u['n']}</sup>"
                zh_html.append(f"<p>{sup}{esc(u['zh'])}</p>")
                en_html.append(f"<p>{sup}{u['en']}</p>")
            first, last = us[0], us[-1]
            rng = ("statement" if first["kind"] == "judg" else f"line {first['n']}")
            if last is not first:
                rng += f" to line {last['n']}"
            sections.append({
                "section": f"c{pg[0]}{pg[1].lower()}",
                "original_ref": f"Zhouyi, hexagram {num} {name}, {rng}; NDL WA35-19 vol. 1, {page_label(pg)}",
                "original_text": "".join(zh_html),
                "text": "".join(en_html),
                "scan_pages": files,
                "scan_note": " ".join(note),
            })
            report.append((num, name, pg, var))
        for f in files_all:
            if f not in all_pages:
                all_pages.append(f)
        lower, upper = h["trig"][0], h["trig"][2]
        tid = f"{PREFIX}{num:02d}-{py.lower().replace('ü', 'u')}"
        title = f"Classic of Changes, Hexagram {num}: {py} {name} (Ming print of 1596)"
        legge_name = re.sub(r"<[^>]+>", "", e["name"])
        p_a, p_b = e["pages"]
        desc = (f"Hexagram {num} of the Classic of Changes, {py} {name}, with its hexagram statement and line statements, "
                "page by page on a Ming print of the Five Classics (1596), with the Chinese text and James Legge's English.")
        intro = (
            f"<p>{py} {name} is hexagram {num} in the received order of the Classic of Changes (周易 <em>Zhouyi</em>, "
            f"also called 易經 <em>Yijing</em>). Its figure joins the trigram {lower} {TRIGRAM_PY[lower]} ({TRIGRAM_EN[lower]}) "
            f"below and {upper} {TRIGRAM_PY[upper]} ({TRIGRAM_EN[upper]}) above. The text of each hexagram has two layers: "
            "a short statement on the hexagram as a whole (卦辭, which Legge calls the Thwan and ascribes to King Wen) and "
            "one statement for each of its six lines (爻辭, ascribed to the Duke of Zhou"
            + (", with an extra statement for the use of the number " + ("nine" if name == "乾" else "six") if exp == 7 else "")
            + "). The statements were used for divination and are generally dated to the Western Zhou period "
            "(roughly the 9th century BCE or earlier); the commentaries known as the Ten Wings were added later.</p>"
            "<p>The photographs are of the first volume of a Five Classics printed in Nanjing with the main text only and "
            "punctuation circles, with a postface by Li Deng dated Wanli 24 (1596); the National Diet Library, Tokyo, holds the "
            "only known copy of these five volumes (call no. WA35-19). It follows the arrangement of Wang Bi's edition: after "
            "each hexagram figure come the statement, the commentaries on it (彖 Tuan and 大象 Great Image), and each line "
            "statement followed by its Small Image (小象)"
            + ("; in this hexagram all the line statements come first, then the commentaries, then the Wenyan (文言)" if name == "乾"
               else ("; this hexagram ends with the Wenyan (文言)" if name == "坤" else ""))
            + ". Those commentaries are not given here. "
            f"In this copy the hexagram runs from {page_label(order[0])} to {page_label(order[-1])}. Each section gathers the "
            "statements that begin on one page and links to that page and to any page the last statement runs onto; the page "
            "boundaries were found by reading the first characters of every column on the photographs.</p>"
            "<p>The Chinese is the received text from Wikisource. The English is James Legge's translation in Sacred Books of "
            f"the East, volume 16 (1882), The Text, hexagram {num} ({legge_name}), pages {p_a}-{p_b}; his notes are not "
            "reproduced. Legge adds words in parentheses to make the sense plain; they are his.</p>"
        )
        en_src = ("Wikisource Page transcription (proofread) of SBE 16, " + WS_EN) if num <= 32 else (
            "text layer of the Commons scan of SBE 16 (" + COMMONS + "), corrected paragraph by paragraph against page images "
            "of the same edition (" + IA_SBE + "); corrections in data/sources/yijing/legge-hex33-64-corrections.tsv")
        entry = {
            "id": tid, "slug": tid, "title": title,
            "language": "Classical Chinese / English",
            "source": "National Diet Library WA35-19 (Ming Five Classics print with postface of 1596, vol. 1, Zhouyi) + "
                      "Wikisource received text + James Legge, Sacred Books of the East 16 (1882)",
            "description": desc,
            "introduction": intro,
            "translator_notes": [
                f"English: James Legge, The Yî King, Sacred Books of the East vol. 16 (1882), The Text, hexagram {num} ({legge_name}). "
                "The hexagram statement is unnumbered; the line statements are numbered from the bottom line up, as in Legge.",
                "Legge's footnotes and his notes under each hexagram are left out.",
            ],
            "translation": sections,
            "verification": {
                "scan_source": "National Diet Library Digital Collections, [五經白文] vol. 1 (周易), " + NDL_ITEM
                               + " (parent item " + NDL_PARENT + "); IIIF manifest " + NDL_MANIFEST,
                "scan_license": "Public domain (NDL access restriction PDM, public domain mark); each page is cut from its two-page opening",
                "scan_manuscript": "National Diet Library, call no. WA35-19, [五經白文] 10 vols, Nanjing woodblock print, postface by "
                                   "Li Deng dated Wanli 24 (1596), main text only with punctuation; vol. 1 = 周易",
                "scan_mapping": "The opening characters of every column on the pages used were read on the images "
                                "(data/sources/yijing/column-heads.tsv) and aligned to the received text in the print's order "
                                "(statements interleaved with the Tuan and Xiang commentaries); every statement opens a column. "
                                "A section starts on the page where its first statement begins and lists every page its text runs across.",
                "scan_mapping_urls": [NDL_ITEM, NDL_MANIFEST],
                "scan_local_paths": files_all,
                "original_text_source": f"Wikisource (zh) 周易/{name} " + WS_ZH + "/" + urllib.parse.quote(name)
                                        + f" (revision {revs.get('周易/' + name, '')})",
                "original_text_license": "Ancient text public domain; Wikisource transcription CC BY-SA 4.0",
                "translation_source": "James Legge, The Yî King, Sacred Books of the East vol. 16 (Oxford, 1882), The Text; " + en_src,
                "translation_license": "Public domain (published 1882; Legge died 1897)"
                                       + ("; Wikisource transcription CC BY-SA 4.0" if num <= 32 else ""),
                "translator": "James Legge (1882)",
                "verified_date": TODAY,
            },
        }
        (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        rows.append({
            "id": tid, "slug": tid, "order": num,
            "title": title, "author_id": "zhouyi-compilers", "language": "Classical Chinese",
            "era": "Axial Age", "tradition": "confucian", "category": "sacred-text",
            "date_approx": "Western Zhou (c. 9th c. BCE or earlier); print with postface of 1596",
            "century": -9,
            "source": entry["source"], "description": desc,
            "themes": ["yijing", "zhouyi", "classic-of-changes", "divination", "confucian", "chinese", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": f, "caption": f"NDL WA35-19 vol. 1, canvas {int(f[-8:-5])}, {side_name(f[-5].upper())} page"}
                                for f in files_all]},
        })
        print(f"  {tid}: {len(sections)} sections, {len(files_all)} pages")

    xrows, xpages, xreport = build_xici(len(rows) + 1)
    rows += xrows
    all_pages += [f for f in xpages if f not in all_pages]
    pages = []
    for f in all_pages:
        m = re.search(r"-(\d{3})([rl])\.jpg$", f)
        pages.append((int(m.group(1)), m.group(2).upper()))
    ensure_scans(pages)
    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX,
            "label": "Classic of Changes (Ming print of 1596)",
            "group": "China",
            "date_sort": -850,
            "author_name": "Zhouyi (Western Zhou diviners; ascribed to King Wen and the Duke of Zhou)",
            "source_url": NDL_ITEM,
            "critical_edition": "Received text (Wikisource)",
            "translator_name": "James Legge (1882)",
            "original_lang_label": "Classical Chinese · received text",
            "original_lang_code": "lzh",
            "edition_label": "",
            "search_terms": "yijing i ching yi king zhouyi chou i book of changes classic of changes hexagram trigram divination legge "
                            "xici great treatise great appendix ten wings",
            "description": "The 64 hexagrams of the Classic of Changes, each with its hexagram statement and line statements, and "
                           "the Great Treatise (Xici zhuan) in its 24 chapters, page by page on a Nanjing print of the Five "
                           "Classics (postface 1596) in the National Diet Library, with the received Chinese text and James "
                           "Legge's English (1882).",
        },
        "texts": rows,
        "authors": [{"id": "zhouyi-compilers", "name": "Compilers of the Zhouyi", "dates": "Western Zhou (c. 9th c. BCE)",
                     "century": -9, "era": "Axial Age", "tradition": "confucian", "language": "Chinese",
                     "bio": "The Zhou diviners who composed the hexagram and line statements of the Classic of Changes, "
                            "traditionally ascribed to King Wen and the Duke of Zhou."},
                    {"id": "yizhuan-authors", "name": "Authors of the Ten Wings (Yizhuan)", "dates": "Warring States (c. 4th-3rd c. BCE)",
                     "century": -3, "era": "Axial Age", "tradition": "confucian", "language": "Chinese",
                     "bio": "The anonymous scholars who wrote the commentaries on the Classic of Changes known as the Ten Wings, "
                            "among them the Great Treatise; tradition ascribed them to Confucius."}],
    }
    COLL.write_text(json.dumps(coll, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(rows)} entries, {sum(len(json.loads((PUB_DIR / (r['id'] + '.json')).read_text())['translation']) for r in rows)} "
          f"sections, {len(all_pages)} page images")
    report = report + [(f"xici{p}.{c}", "", pg, v) for p, c, pg, v in xreport]
    nvar = sum(len(v) for *_, v in report)
    print(f"column openings differing from the received text: {nvar}")
    for num, name, pg, var in report:
        for v in var:
            print("   ", num, name, v)


if __name__ == "__main__":
    build()
