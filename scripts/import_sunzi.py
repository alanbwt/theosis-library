#!/usr/bin/env python3
"""Build the `sunzi` collection: Sunzi, The Art of War, all 13 chapters.

Three parts for every section:
  1. photograph: one printed page of National Diet Library 2532203 (孫子 3卷, Keichō-era movable-type
     print), cut from its two-page opening on the library's IIIF image service (public domain, PDM)
  2. Chinese: the received text from Chinese Wikisource (孫子兵法), divided into Giles's paragraphs and
     collated with the print column by column (table PRINT below): characters the print does not have stand
     in square brackets, other differences of wording are listed in the scan note of the section
  3. English: Lionel Giles, Sun Tzŭ on the Art of War (1910), Project Gutenberg #17405, without his notes

A section is the run of Giles's numbered paragraphs that begin on one page.

Inputs, all under data/sources/sunzi/:
  wikisource/zh-sunzi-main.json   MediaWiki API response with the wikitext of 孫子兵法
  giles-pg17405.txt               Project Gutenberg #17405
  paragraph-starts.json           where each Giles paragraph begins in the Chinese text (reviewed by hand)
  page-readings.tsv               first and last column of every page, read on the images
  pages/regions.json              pixel region of every page inside its opening image
  pages/<name>.jpg                the page images as fetched

Run from the repo root:
  python3 scripts/import_sunzi.py            build from the saved files
  python3 scripts/import_sunzi.py --fetch    also fetch any page image that is missing (2 s apart)
"""
import difflib
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEY = "sunzi"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
RAW = SRC / "pages"
SCANS = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
UA = "theosis-library-builder/1.0 (static reference library; one request every 2 s)"
VERIFIED = "2026-12-24"
MAX_SIDE = 2000
QUALITY = 82

PID = "2532203"
NDL_ITEM = "https://dl.ndl.go.jp/pid/2532203"
NDL_MANIFEST = "https://dl.ndl.go.jp/api/iiif/2532203/manifest.json"
NDL_IIIF = "https://dl.ndl.go.jp/api/iiif/2532203/R%07d/%d,%d,%d,%d/%d,/0/default.jpg"
WS_URL = "https://zh.wikisource.org/wiki/%E5%AD%AB%E5%AD%90%E5%85%B5%E6%B3%95"
GUT_URL = "https://www.gutenberg.org/ebooks/17405"

HAN = re.compile(r"[\u3400-\u9fff]")
OPENERS = "「『《〈（["

# Giles's chapter titles as they stand in the Gutenberg text, and the titles printed in the book.
CHAPTERS = [
    ("Laying Plans", "始計", "Shi ji"), ("Waging War", "作戰", "Zuo zhan"),
    ("Attack by Stratagem", "謀攻", "Mou gong"), ("Tactical Dispositions", "軍形", "Jun xing"),
    ("Energy", "兵勢", "Bing shi"), ("Weak Points and Strong", "虛實", "Xu shi"),
    ("Manœuvering", "軍爭", "Jun zheng"), ("Variation of Tactics", "九變", "Jiu bian"),
    ("The Army on the March", "行軍", "Xing jun"), ("Terrain", "地形", "Di xing"),
    ("The Nine Situations", "九地", "Jiu di"), ("The Attack by Fire", "火攻", "Huo gong"),
    ("The Use of Spies", "用間", "Yong jian"),
]
ORD = "一二三四五六七八九十"


def zh_ordinal(n):
    return ORD[n - 1] if n <= 10 else "十" + ORD[n - 11]


# ---------------------------------------------------------------- Chinese text

def zh_chapters():
    d = json.loads((SRC / "wikisource" / "zh-sunzi-main.json").read_text(encoding="utf-8"))
    page = next(iter(d["query"]["pages"].values()))
    rev = page["revisions"][0]
    wikitext = rev["slots"]["main"]["*"]
    parts = re.split(r"^==\s*([^=\n]+?)\s*==\s*$", wikitext, flags=re.M)
    out = []
    for i in range(1, len(parts), 2):
        body = parts[i + 1]
        body = re.sub(r"\[\[Category:[^\]]*\]\]", "", body)
        body = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", body)
        body = re.sub(r"\{\{[^{}]*\}\}", "", body)
        body = re.sub(r"<[^>]+>", "", body)
        out.append((parts[i], re.sub(r"\s+", "", body)))
    out = out[:13]
    for n, (title, _) in enumerate(out, 1):
        assert title == CHAPTERS[n - 1][1] + "第" + zh_ordinal(n), title
    return out, rev["revid"], rev["timestamp"][:10]


def split_at(text, starts):
    """Cut a punctuated chapter at the given indexes, which count Chinese characters only."""
    pos = [i for i, ch in enumerate(text) if HAN.match(ch)]
    cuts = []
    for s in starts:
        i = pos[s]
        while i > 0 and text[i - 1] in OPENERS:
            i -= 1
        cuts.append(i)
    cuts.append(len(text))
    return [text[a:b] for a, b in zip(cuts, cuts[1:])]


# ---------------------------------------------------------------- Giles

def giles_chapters():
    g = (SRC / "giles-pg17405.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
    end = g.find("*** END OF THE PROJECT GUTENBERG")
    toc = g.find("CHAPTER XIII. THE USE OF SPIES")
    heads = [(m.start(), m.group(1), m.group(2)) for m in re.finditer(r"^([IVX]+)\. ([A-ZŒ ]+)$", g, flags=re.M)
             if m.start() > toc]
    assert len(heads) == 13
    out = []
    for i, (pos, _, title) in enumerate(heads):
        assert title == CHAPTERS[i][0].upper(), title
        body = g[pos:(heads[i + 1][0] if i + 1 < 13 else end)].split("\n", 1)[1]
        paras = []
        for p in re.split(r"\n\s*\n", body):
            p = re.sub(r"\s+", " ", p).strip()
            if not p:
                continue
            m = re.match(r"^(\d+(?:\s*,\s*\d+)*)\.\s+(.*)$", p)
            assert m, p[:40]
            paras.append((m.group(1).replace(" ", ""), m.group(2)))
        nums = [int(x) for lab, _ in paras for x in lab.split(",")]
        assert nums == list(range(1, nums[-1] + 1))
        out.append(paras)
    return out


def en_html(s):
    s = html.escape(s, quote=False)
    return re.sub(r"_([^_]+)_", r"<em>\1</em>", s)


# Three glosses that the Gutenberg text sets in round brackets inside a sentence. In the 1910 book they are notes in
# small type below the line (checked in the Internet Archive copy artofwaroldestmi00suntuoft), so they are left out.
EN_NOTES = {
    (5, "8"): " (blue, yellow, red, white, and black)",
    (5, "9"): " (sour, acrid, salt, sweet, bitter)",
    (6, "34"): " (water, fire, wood, metal, earth)",
}
# English words that translate characters the print does not have; bracketed like the Chinese.
EN_ABSENT = {
    (2, "17"): ("Therefore in chariot", "[Therefore] in chariot"),
    (7, "29"): ("general, therefore, avoids", "general[, therefore,] avoids"),
    (9, "18"): ("When the enemy is close", "When [the enemy] is close"),
    (11, "30"): ("Asked if an army can", "Asked if [an army] can"),
}


def giles_clean(c, lab, s):
    if (c, lab) in EN_NOTES:
        assert s.count(EN_NOTES[c, lab]) == 1, (c, lab)
        s = s.replace(EN_NOTES[c, lab], "")
    if (c, lab) in EN_ABSENT:
        a, b = EN_ABSENT[c, lab]
        assert s.count(a) == 1, (c, lab, s[:80])
        s = s.replace(a, b)
    return s


# ---------------------------------------------------------------- the print against the received text

# Collation of all 49 pages, read column by column on the images (2026-12-24). In each phrase of the received text
# {x|y} means: the received text has x where the print has y. {x|} = the print does not have x (shown in square
# brackets); {|y} = the print adds y. A third part is a remark. Forms of the same character (筭/算, 隄/堤, 粮/糧,
# 谿/溪, 姦/奸, 飢/饑, 於/于, 唯/惟 and the like) are not listed.
PRINT = {
    1: ["校之以{七||added by hand beside the column}計而索其情曰", "地者{高下|}遠近", "吾{以|於}此觀之"],
    2: ["饋糧{則|}內外", "其用戰也{貴|}勝", "矢{弩|弓}戟", "楯{蔽|矛|a small printed note gives 蔽}櫓", "{故|}車戰得車"],
    3: ["距{闉|堙}", "殺士{|卒}三分之一", "少則能{守|逃}之", "是{為|謂}縻軍", "知可以{戰與不可以戰|與戰不可以與戰}者勝",
        "每戰必{殆|敗|a small printed note gives 殆}"],
    4: ["其所措{必|}勝", "勝者之戰{民也|}若決"],
    5: ["死而{復|更}生", "以{卒|本|a small printed note gives 卒}待之"],
    6: ["能使敵{|人}自至", "能使敵{|人}不得至", "則我衆{而|}敵寡", "以衆擊寡{者|}則", "則吾{之|}所與戰者寡矣", "不知戰{之|}地",
        "不知戰{之|}日", "亦奚益於勝{敗|}哉", "水之{行|形}避高", "兵之{勝|形}避實", "水因地而制{行|流}",
        "兵無{成|常}勢", "{無恒形|水無常形}"],
    7: ["軍爭為利{軍|衆}爭為危", "則擒三{軍將|將軍}", "則蹶上{軍將|將軍}", "故為{|之}金鼓", "故為{|之}旌旗", "所以一{民|人}之耳目也",
        "{民|人}既專一", "多{金|火}鼓", "{故|}善用兵者避", "{無|勿}擊堂堂"],
    8: ["將不通{於|}九變", "雖知{地|五}利", "必死可殺{也|}", "必生可虜{也|}", "忿速可侮{也|}", "廉潔可辱{也|}", "愛民可煩{也|}"],
    9: ["令半{濟|渡}而擊之", "平陸處易{而|}右背高", "凡{此|}四軍之利", "養生{而|}處實", "絕澗{遇|}天井",
        "{葭葦|蒹葭}", "奸之所{處|}也", "{敵||added by hand beside the column}近而靜者",
        "{粟馬肉食軍無懸缻而不返其舍者|殺馬肉食者軍無粮也懸缻不返其舍者|a small printed note gives 粟馬肉食軍無懸缻}",
        "必謹察之{故|}兵非貴", "兵非貴{|益多}惟無武進"],
    10: ["孫子曰{凡|}地形", "非天{|地}之災", "{是|}故進不求名", "而利{合|}於主", "故可{以|}與之赴深溪",
         "{厚而不能使愛而不能令|愛而不能令厚而不能使}", "譬{若|如}驕子"],
    11: ["孫子曰{凡|}用兵之法", "則聽矣{故|}兵之情", "{深入|入深}則拘", "{淚交|涕卒|交 is added by hand}頤", "敢問{兵|}可使", "未足{恃|情|恃 is added by hand}也",
         "齊勇{如|若}一", "{帥與|師興}之期", "此{謂|}將軍之事也", "四{達|通}者", "固其{結|心結|in small characters}", "知{一|}非霸王",
         "四五者{不|一不}知", "{則|故}其城可拔", "在{於佯|詳佯|in small characters, after 順}順", "能成事{者也|}是故"],
    12: ["{則|即}早應", "必知{有|}五火"],
    13: ["有{鄉|因}間", "{鄉|因}間者因其鄉人", "必{索|素}知之"],
}
MARK = re.compile(r"\{([^{}|]*)\|([^{}|]*)(?:\|([^{}]*))?\}")


def collate(c, text):
    """Mark in `text` the characters the print lacks; return the marked text and the notes with their positions."""
    han = "".join(HAN.findall(text))
    pos = [i for i, ch in enumerate(text) if HAN.match(ch)]
    opens, closes, notes = set(), set(), []
    for phrase in PRINT[c]:
        m = MARK.search(phrase)
        a, b, remark = m.group(1), m.group(2), m.group(3)
        plain = phrase[:m.start()] + a + phrase[m.end():]
        assert han.count(plain) == 1, (c, plain, han.count(plain))
        at = han.index(plain) + m.start()
        tail = f" ({remark})" if remark else ""
        if a and not b:
            opens.add(pos[at])
            closes.add(pos[at + len(a) - 1])
            notes.append((at, f"no {a} in {plain}{tail}"))
        elif b and not a:
            notes.append((at, f"adds {b}: {phrase[:m.start()] + b + phrase[m.end():]}{tail}"))
        else:
            notes.append((at, f"{b} for {a}{tail}"))
    out = "".join(("[" if i in opens else "") + ch + ("]" if i in closes else "") for i, ch in enumerate(text))
    return out, sorted(notes)


# ---------------------------------------------------------------- pages

# Characters the print and the Wikisource text write differently; used only to find a column in the text.
EQUIV = ["筭算", "衆眾", "鬪鬥鬭", "強强", "内內", "於于", "陳陣", "糧粮", "彍張", "併并", "掛挂", "塗途", "霑沾",
         "飢饑", "脫脱", "絕絶", "為爲", "禦御", "衝沖", "隘阨", "缻缶", "煙烟"]
CANON = {c: g[0] for g in EQUIV for c in g}


def norm(s):
    return "".join(CANON.get(c, c) for c in HAN.findall(s))


def locate(reading, text):
    """Index in `text` (Chinese characters only) where the column `reading` begins, and how much of it matched."""
    s = norm(reading)
    best = (-1, 0, 0)
    for i in range(max(1, len(text) - 3)):
        sm = difflib.SequenceMatcher(None, s, text[i:i + len(s) + 4], autojunk=False)
        blocks = [b for b in sm.get_matching_blocks() if b.size]
        if not blocks:
            continue
        score = sum(b.size for b in blocks)
        shift = -abs(blocks[0].b - blocks[0].a)
        if (score, shift) > (best[0], best[2]):
            best = (score, i + blocks[0].b - blocks[0].a, shift)
    return best[1], best[0], len(s)


# Page breaks checked by eye where the print and the received text differ at the break:
#   canvas 14 right opens 之旌旗: the 之 is not in the received text, whose 旌 is character 289 of chapter 7.
#   canvas 21 left opens 古之善用兵者 under a small note that supplies 所謂; the received text has 所謂 at 204-205
#     of chapter 11, so paragraph 15 (所謂古之善用兵者) begins on this page.
OFFSET_FIX = {(14, "R", 7): 289, (21, "L", 11): 204}


def load_pages(chap_han):
    rows = [l.rstrip("\n").split("\t") for l in (SRC / "page-readings.tsv").read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")]
    pages, cur = [], 0
    for r in rows:
        r += [""] * (9 - len(r))
        canvas, side, vol, leaf, first, last, newch, newfirst, note = r[:9]
        p = {"canvas": int(canvas), "side": side, "vol": vol, "leaf": leaf, "first": first, "last": last,
             "note": note, "parts": []}
        newch = int(newch) if newch else None
        if newch and not newfirst:           # the page's first text column opens the new chapter
            assert newch == cur + 1
            cur = newch
            off, score, n = locate(first, chap_han[cur - 1])
            assert off == 0 and score == n, (canvas, side)
            p["parts"].append({"chapter": cur, "offset": 0, "head": first})
        else:
            off, score, n = locate(first, chap_han[cur - 1])
            assert score >= n - 2, (canvas, side, score, n)
            off = OFFSET_FIX.get((p["canvas"], side, cur), off)
            p["parts"].append({"chapter": cur, "offset": off, "head": first})
            if newch:
                assert newch == cur + 1
                cur = newch
                off2, score2, n2 = locate(newfirst, chap_han[cur - 1])
                assert off2 == 0 and score2 == n2, (canvas, side)
                p["parts"].append({"chapter": cur, "offset": 0, "head": newfirst})
        pages.append(p)
    assert cur == 13
    return pages


def side_name(side):
    return "right-hand" if side == "R" else "left-hand"


def file_name(p):
    return f"ndl-{PID}-{p['canvas']:03d}{p['side'].lower()}.jpg"


def page_label(p):
    return f"canvas {p['canvas']}, {side_name(p['side'])} page"


def ensure_images(pages, fetch):
    regions = json.loads((RAW / "regions.json").read_text(encoding="utf-8"))["pages"]
    SCANS.mkdir(parents=True, exist_ok=True)
    for p in pages:
        name = file_name(p)
        raw = RAW / name
        if not raw.exists():
            if not fetch:
                sys.exit(f"missing {raw}; run with --fetch")
            x, y, w, h = regions[f"{p['canvas']:03d}{p['side'].lower()}"]
            wout = int(w * MAX_SIDE / h) if h >= w else MAX_SIDE
            url = NDL_IIIF % (p["canvas"], x, y, w, h, wout)
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=180) as r:
                raw.write_bytes(r.read())
            time.sleep(2)
        im = Image.open(raw).convert("RGB")
        if max(im.size) > MAX_SIDE:
            im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
        im.save(SCANS / name, "JPEG", quality=QUALITY, optimize=True)


# ---------------------------------------------------------------- build

def main():
    fetch = "--fetch" in sys.argv
    zh, revid, revdate = zh_chapters()
    giles = giles_chapters()
    starts = json.loads((SRC / "paragraph-starts.json").read_text(encoding="utf-8"))["chapters"]
    chap_han = [norm(t) for _, t in zh]
    pages = load_pages(chap_han)
    ensure_images(pages, fetch)

    # every (page, chapter) part in reading order, with the index of the page in `pages`
    parts = [(pi, part) for pi, p in enumerate(pages) for part in p["parts"]]

    entries, rows, maplines = [], [], ["entry\tsection\tparagraphs\tpage\tfile\trun-on pages"]
    for c in range(1, 14):
        en_title, zh_title, pinyin = CHAPTERS[c - 1]
        text = zh[c - 1][1]
        han_raw = "".join(HAN.findall(text))
        text, variants = collate(c, text)
        rowsp = starts[str(c)]
        labels = [lab for lab, _ in giles[c - 1]]
        assert [r[0] for r in rowsp] == labels, c
        for lab, st, opening in rowsp:
            assert han_raw[st:st + len(opening)] == opening, (c, lab)
        st_list = [r[1] for r in rowsp]
        zh_paras = split_at(text, st_list)
        ends = st_list[1:] + [len(han_raw)]          # index just after each paragraph's last character
        cparts = [(pi, part) for pi, part in parts if part["chapter"] == c]
        offs = [part["offset"] for _, part in cparts]
        assert offs[0] == 0 and offs == sorted(offs), (c, offs)

        def part_of(idx):
            k = 0
            for j, o in enumerate(offs):
                if o <= idx:
                    k = j
            return k

        sections, used = [], []
        for k, (pi, part) in enumerate(cparts):
            ids = [j for j, s in enumerate(st_list) if part_of(s) == k]
            if not ids:
                continue
            p = pages[pi]
            last_part = part_of(ends[ids[-1]] - 1)
            run = [cparts[j][0] for j in range(k + 1, last_part + 1)]
            files = [f"{KEY}/{file_name(p)}"] + [f"{KEY}/{file_name(pages[q])}" for q in run]
            for f in files:
                if f not in used:
                    used.append(f)
            first_lab, last_lab = labels[ids[0]].replace(",", ", "), labels[ids[-1]].replace(",", ", ")
            span = f"{c}.{first_lab}" if len(ids) == 1 else f"{c}.{first_lab} to {c}.{last_lab}"
            note = [f"National Diet Library {PID}, IIIF {page_label(p)} (volume {p['vol']}, leaf {p['leaf']}): "
                    f"movable-type print, 8 columns of 17 large characters, with Japanese reading marks added by hand. "
                    f"Read on the image: the first column of text begins ‹{p['first'][:4]}›, "
                    f"the last column ends ‹{p['last'][-4:]}›."]
            if p["note"]:
                note.append(p["note"])
            if len(p["parts"]) == 2 and part is p["parts"][1]:
                note.append(f"The first column of this chapter on the page begins ‹{part['head'][:4]}›.")
            elif st_list[ids[0]] > part["offset"]:
                before = labels[ids[0] - 1].replace(",", ", ")
                note.append(f"The page opens with the end of paragraph {before}, which begins on the page before.")
            n_here = "Paragraph " + first_lab + " begins" if len(ids) == 1 else f"Paragraphs {first_lab} to {last_lab} begin"
            note.append(f"{n_here} on this page.")
            if run:
                heads = "; ".join(f"{page_label(pages[q])} (first column ‹{pages[q]['first'][:4]}›)" for q in run)
                note.append(f"Paragraph {last_lab} runs on to {heads}, where the section ends.")
            here = [f"{labels[j].replace(',', ', ')}: {t}" for j in ids for at, t in variants if st_list[j] <= at < ends[j]]
            if here:
                note.append("The Chinese shown is the received text (Wikisource), compared with the print column by column. "
                            "Characters the print does not have stand in square brackets. The print differs in these "
                            "paragraphs: " + "; ".join(here) + ".")
            else:
                note.append("The Chinese shown is the received text (Wikisource), compared with the print column by column; "
                            "no difference of wording was found in these paragraphs.")
            sec = f"c{p['canvas']}{p['side'].lower()}"
            sections.append({
                "section": sec,
                "original_ref": f"Sunzi {span}; NDL {PID} {page_label(p)}",
                "original_text": "".join(f"<p><sup>{labels[j].replace(',', ', ')}</sup>{html.escape(zh_paras[j], quote=False)}</p>"
                                         for j in ids),
                "text": "".join(f"<p><sup>{labels[j].replace(',', ', ')}</sup>{en_html(giles_clean(c, labels[j], giles[c - 1][j][1]))}</p>" for j in ids),
                "scan_pages": files,
                "scan_note": " ".join(note),
            })
            maplines.append("\t".join([f"{PREFIX}{c:02d}", sec, span, page_label(p), file_name(p),
                                       ", ".join(file_name(pages[q]) for q in run)]))
        assert sum(s["original_text"].count("<p>") for s in sections) == len(labels)

        slug = f"{PREFIX}{c:02d}"
        title = f"The Art of War, Chapter {c}: {en_title} {zh_title} (Keichō movable-type print)"
        source = (f"National Diet Library {PID} (孫子 3卷, movable-type print of the Keichō era) + Wikisource received text "
                  f"+ Lionel Giles's English (Project Gutenberg)")
        desc = (f"Chapter {c} of Sunzi's Art of War ({zh_title}第{zh_ordinal(c)}, \"{en_title}\", {len(labels)} paragraphs in Giles's "
                f"numbering) page by page on a Japanese movable-type print of the Keichō era in the National Diet Library, "
                f"with the received Chinese text and Lionel Giles's English of 1910.")
        intro = (f"<p>Chapter {c} of the <em>Art of War</em> (孫子兵法 <em>Sunzi bingfa</em>), headed {zh_title}第{zh_ordinal(c)} "
                 f"({pinyin}) in the print and \"{en_title}\" by Giles, who divides it into {nums_of(labels)} numbered paragraphs. "
                 f"It is shown on a copy of the <em>Sunzi</em> in the National Diet Library, Tokyo (call number WA7-235): "
                 f"one volume of 26 leaves printed from movable type, eight columns of seventeen characters to the page, "
                 f"with Japanese reading marks added by hand in black and red. The library describes it as a reprint of the "
                 f"edition of the Seven Military Classics (七書) printed at Fushimi, Kyoto, in 1606; it has no colophon, and "
                 f"the library dates it from the style of its type to between 1606 and about 1614. A note inside the cover "
                 f"records that the set of seven volumes was bought in 1715.</p>"
                 f"<p>Each section below is one printed page with the paragraphs that begin on it. The Chinese is the received "
                 f"text, compared with this print column by column. The print belongs to the Seven Military Classics line of the "
                 f"text and its wording differs in places: characters it does not have are set in square brackets, and its "
                 f"other readings are listed in the note of each section.</p>")
        notes = [
            "English: Lionel Giles, Sun Tzŭ on the Art of War: The Oldest Military Treatise in the World (London: Luzac & Co., "
            "1910), from the Project Gutenberg text of the translation without Giles's commentary. Giles's paragraph numbers "
            "are kept as superscripts, and his notes are left out; where he joins two numbers (5, 6 in chapter 1; 13, 14 in chapter 2) they are kept joined.",
            "Chinese: the received text from Chinese Wikisource, divided here into Giles's paragraphs by comparing his English "
            "with the Chinese sentence by sentence (data/sources/sunzi/paragraph-starts.json). Giles translated the Chinese "
            "text of his own edition, so here and there his English and the Chinese shown do not match word for word.",
            "Square brackets in the Chinese mark characters of the received text that the print does not have. Four words "
            "or phrases of the English that translate such characters are bracketed too (2.17, 7.29, 9.18, 11.30); these "
            "brackets are not Giles's. Different forms of the same character (筭 for 算, 隄 for 堤) are not listed.",
        ]
        entry = {
            "id": slug, "slug": slug, "title": title,
            "language": "Classical Chinese (received text) / English",
            "source": source, "description": desc, "introduction": intro, "translator_notes": notes,
            "translation": sections,
            "verification": {
                "scan_source": f"National Diet Library Digital Collections, 孫子 3卷 (info:ndljp/pid/{PID}), {NDL_ITEM}; "
                               f"IIIF manifest {NDL_MANIFEST}",
                "scan_license": "Public domain: the library marks the item PDM (Public Domain Mark) in its record and in "
                                "the IIIF manifest. Credit: National Diet Library Digital Collections. Each page is cut "
                                "here from the photograph of its two-page opening.",
                "scan_manuscript": "National Diet Library, Tokyo, call number WA7-235: 孫子 3卷, 1 volume, 28.3 cm, 26 leaves "
                                   "(preface page 七書序, then 7, 8 and 10 leaves), old movable-type print (古活字版), a reprint "
                                   "of the Fushimi edition of the Seven Military Classics (七書, 1606), no colophon, dated by "
                                   "the library to between Keichō 11 and about Keichō 19 (1606-1614); frame 21.1 × 15.5 cm, "
                                   "8 columns of 17 characters",
                "scan_mapping": "The first and the last column of every page were read on the images "
                                "(data/sources/sunzi/page-readings.tsv) and found in the received text; a section holds the "
                                "paragraphs of Giles's numbering that begin on one page and lists every page its text runs across. "
                                "All 49 pages were then compared with the received text column by column, and the "
                                "differences are recorded in the scan notes.",
                "scan_mapping_urls": [NDL_ITEM, NDL_MANIFEST],
                "scan_local_paths": used,
                "original_text_source": f"Wikisource (zh) 孫子兵法, chapter {zh_title}第{zh_ordinal(c)}, revision {revid} of {revdate} "
                                        f"(saved in data/sources/sunzi/wikisource/), {WS_URL}; paragraph division after Giles",
                "original_text_license": "Ancient text public domain; Wikisource transcription CC BY-SA 4.0",
                "translation_source": f"Lionel Giles, Sun Tzŭ on the Art of War (London: Luzac & Co., 1910), Project Gutenberg "
                                      f"#17405 {GUT_URL}",
                "translation_license": "Public domain in the United States (published 1910). Giles died in 1958.",
                "translator": "Lionel Giles (1910)",
                "verified_date": VERIFIED,
            },
        }
        (PUB / f"{slug}.json").write_text(json.dumps(entry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        entries.append(entry)
        caption = {f"{KEY}/{file_name(p)}": f"NDL {PID}, {page_label(p)}" for p in pages}
        rows.append({
            "id": slug, "slug": slug, "order": c, "title": title, "author_id": "sunzi",
            "language": "Classical Chinese", "era": "Axial Age", "tradition": "chinese", "category": "philosophy",
            "date_approx": "5th-4th c. BCE (composition); print of the Keichō era, 1606 to about 1614",
            "century": -5, "source": source, "description": desc,
            "themes": ["sunzi", "art-of-war", "strategy", "military", "chinese", "print", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": f, "caption": caption[f]} for f in used]},
        })

    coll = {
        "collection": {
            "key": KEY, "prefix": PREFIX, "label": "Sunzi, The Art of War (Keichō movable-type print)",
            "group": "China", "date_sort": -450,
            "author_name": "Sunzi (Sun Wu), by attribution",
            "source_url": NDL_ITEM,
            "critical_edition": "Received text (Wikisource) in Giles's paragraph division",
            "translator_name": "Lionel Giles (1910)",
            "original_lang_label": "Classical Chinese · received text",
            "original_lang_code": "lzh", "edition_label": "",
            "search_terms": "sunzi sun tzu sun-tzu sun wu art of war bingfa sunzi bingfa giles keicho fushimi seven military classics strategy",
            "description": "Sunzi's Art of War, all thirteen chapters, page by page on a Japanese movable-type print of the "
                           "Keichō era (1606 to about 1614) in the National Diet Library, Tokyo, with the received Chinese "
                           "text and Lionel Giles's English of 1910.",
        },
        "texts": rows,
    }
    COLL.write_text(json.dumps(coll, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (SRC / "mapping.tsv").write_text("\n".join(maplines) + "\n", encoding="utf-8")
    files = sorted(f.name for f in SCANS.glob("*.jpg"))
    print(f"{len(entries)} entries, {sum(len(e['translation']) for e in entries)} sections, "
          f"{sum(e['translation'][i]['original_text'].count('<p>') for e in entries for i in range(len(e['translation'])))} "
          f"paragraphs, {len(files)} image files")


def nums_of(labels):
    return str(int(labels[-1].split(",")[-1]))


if __name__ == "__main__":
    main()
