#!/usr/bin/env python3
"""
build_compare.py — verse-by-verse comparison of the same Bible chapter across manuscripts.

For every New Testament chapter (and Isaiah) carried by two or more witnesses in the library
(the papyri, Vaticanus, Sinaiticus, Alexandrinus, Bezae, Washingtonianus; for Isaiah the Great
Isaiah Scroll, Sinaiticus and the Leningrad Codex), writes site/compare/<book>-<chapter>.html:
one row per verse, one column per witness (oldest first), the witness's own text of that verse,
and the KJV in the last column. Verses a witness lacks are marked; verses outside what survives
of a witness are left blank. Also writes site/data/compare-index.json (entry id -> compare page)
for render_verified.py to link from each entry.

Verse numbers come from the <sup> markers in each section ('N' or 'C:N' at a chapter change).
"""
import html
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from collections_lib import ROOT, all_collections  # noqa: E402

PUB = ROOT / "translations" / "published"
SITE = ROOT / "site"
OUT = SITE / "compare"
e = html.escape

BOOKS = [  # key, display name, aliases used in ids/titles
    ("matt", "Matthew", ["matt", "matthew"]), ("mark", "Mark", ["mark"]), ("luke", "Luke", ["luke"]),
    ("john", "John", ["john"]), ("acts", "Acts", ["acts"]), ("romans", "Romans", ["romans", "rom"]),
    ("1cor", "1 Corinthians", ["1cor", "1corinthians"]), ("2cor", "2 Corinthians", ["2cor", "2corinthians"]),
    ("gal", "Galatians", ["gal", "galatians"]), ("eph", "Ephesians", ["eph", "ephesians"]),
    ("phil", "Philippians", ["phil", "philippians"]), ("col", "Colossians", ["col", "colossians"]),
    ("1thess", "1 Thessalonians", ["1thess", "1thessalonians"]), ("2thess", "2 Thessalonians", ["2thess", "2thessalonians"]),
    ("1tim", "1 Timothy", ["1tim", "1timothy"]), ("2tim", "2 Timothy", ["2tim", "2timothy"]),
    ("titus", "Titus", ["titus"]), ("philemon", "Philemon", ["philemon", "phlm"]),
    ("hebrews", "Hebrews", ["hebrews", "heb"]), ("james", "James", ["james"]),
    ("1peter", "1 Peter", ["1peter", "1pet"]), ("2peter", "2 Peter", ["2peter", "2pet"]),
    ("1john", "1 John", ["1john"]), ("2john", "2 John", ["2john"]), ("3john", "3 John", ["3john"]),
    ("jude", "Jude", ["jude"]), ("rev", "Revelation", ["rev", "revelation"]),
    ("isa", "Isaiah", ["isa", "isaiah"]),
    ("gen", "Genesis", ["gen", "genesis"]), ("exod", "Exodus", ["exod", "exodus"]), ("lev", "Leviticus", ["lev", "leviticus"]),
    ("num", "Numbers", ["num", "numbers"]), ("deut", "Deuteronomy", ["deut", "deuteronomy"]), ("josh", "Joshua", ["josh", "joshua"]),
    ("judg", "Judges", ["judg", "judges"]), ("ruth", "Ruth", ["ruth"]),
    ("1sam", "1 Samuel (1 Kingdoms)", ["1sam", "1kingdoms"]), ("2sam", "2 Samuel (2 Kingdoms)", ["2sam", "2kingdoms"]),
    ("1kgs", "1 Kings (3 Kingdoms)", ["1kgs", "3kingdoms"]), ("2kgs", "2 Kings (4 Kingdoms)", ["2kgs", "4kingdoms"]),
    ("1chr", "1 Chronicles", ["1chr", "1chronicles"]), ("2chr", "2 Chronicles", ["2chr", "2chronicles"]),
    ("ezra", "Ezra", ["ezra"]), ("neh", "Nehemiah", ["neh", "nehemiah"]),
    ("ezek", "Ezekiel", ["ezek", "ezekiel"]), ("lam", "Lamentations", ["lam", "lamentations"]),
    ("hos", "Hosea", ["hos", "hosea"]), ("joel", "Joel", ["joel"]), ("amos", "Amos", ["amos"]),
    ("obad", "Obadiah", ["obad", "obadiah"]), ("jonah", "Jonah", ["jonah"]), ("mic", "Micah", ["mic", "micah"]),
    ("nah", "Nahum", ["nah", "nahum"]), ("hab", "Habakkuk", ["hab", "habakkuk"]), ("zeph", "Zephaniah", ["zeph", "zephaniah"]),
    ("hag", "Haggai", ["hag", "haggai"]), ("zech", "Zechariah", ["zech", "zechariah"]), ("mal", "Malachi", ["mal", "malachi"]),
]
# Jeremiah (different chapter order in the Greek), Daniel and Esther (Greek additions) and Psalms
# (different numbering) are left out: comparing them by chapter and verse number would mislead.
ALIAS = {a: k for k, _, al in BOOKS for a in al}
NAME = {k: n for k, n, _ in BOOKS}
ORDER = {k: i for i, (k, _, _) in enumerate(BOOKS)}
# witnesses, with sort date and the language of their text
WITNESS_PREFIXES = [
    ("verified-p52-", "P52", 150), ("verified-p46-", "P46", 200), ("verified-p66-", "P66", 200),
    ("verified-p75-", "P75", 200), ("verified-p72-", "P72", 300), ("verified-1qisaa-", "Great Isaiah Scroll", -125),
    ("verified-vaticanus-", "Codex Vaticanus", 325), ("verified-sinaiticus-", "Codex Sinaiticus", 350),
    ("verified-bezae-", "Codex Bezae", 400), ("verified-washingtonianus-", "Codex Washingtonianus", 410),
    ("verified-alexandrinus-", "Codex Alexandrinus", 420), ("verified-lxx-alexandrinus-", "Codex Alexandrinus (Septuagint)", 420),
    ("verified-leningrad-", "Leningrad Codex", 1008),
]
SUP = re.compile(r"<sup>\s*([0-9]+(?::[0-9]+)?)\s*</sup>")


def plain(h):
    h = re.sub(r"<br\s*/?>|</p>|</div>", " ", h or "")
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", h))).strip()


def split_verses(h, chapter):
    """Return [(chapter, verse, text)] from HTML with <sup> verse markers."""
    out = []
    parts = SUP.split(h or "")
    ch = chapter
    for i in range(1, len(parts), 2):
        m = parts[i]
        if ":" in m:
            c, v = m.split(":")
            ch, v = int(c), int(v)
        else:
            v = int(m)
        txt = plain(parts[i + 1])
        if txt:
            out.append((ch, v, txt))
    return out


def own_text(prefix, d):
    """True when the original column is this manuscript's own text (a transcription of it),
    not a printed critical edition standing in for it."""
    v = d.get("verification", {})
    if prefix in ("verified-vaticanus-", "verified-alexandrinus-", "verified-bezae-", "verified-washingtonianus-"):
        return v.get("primary_greek") in ("ntvmr_transcription", "igntp_transcription", "csp_transcription")
    if prefix == "verified-lxx-alexandrinus-":
        return str(v.get("original_text_note", "")).startswith("Text of Codex Alexandrinus")
    return True  # Sinaiticus (CSP), papyri (NTVMR), Leningrad (UXLC), 1QIsa-a (ETCBC)


def book_chapter_of(tid, title):
    """(book key, first chapter) for an entry, or None."""
    m = re.match(r"verified-.+-([a-z0-9]+)-(\d+)$", tid)
    if m and m.group(1) in ALIAS:
        return ALIAS[m.group(1)], int(m.group(2))
    m = re.search(r"\b(\d?\s?[A-Z][a-z]+)\s(\d+):\d+", title or "")
    if m:
        key = m.group(1).replace(" ", "").lower()
        if key in ALIAS:
            return ALIAS[key], int(m.group(2))
    return None


def main():
    texts = json.loads((ROOT / "data" / "texts.json").read_text(encoding="utf-8"))["texts"]
    published = {t["id"] for t in texts if t.get("status") == "published"}
    data = defaultdict(lambda: defaultdict(dict))  # (book, ch) -> witness -> {verse: (orig, scans)}
    kjv = defaultdict(dict)                         # (book, ch) -> {verse: english}
    entries = defaultdict(lambda: defaultdict(set))  # (book, ch) -> witness -> {entry ids}
    lang = {}
    for prefix, wname, _ in WITNESS_PREFIXES:
        for f in sorted(PUB.glob(f"{prefix}*.json")):
            tid = f.stem
            if tid not in published:
                continue
            d = json.loads(f.read_text(encoding="utf-8"))
            bc = book_chapter_of(tid, d.get("title", ""))
            if not bc:
                continue
            if not own_text(prefix, d):
                continue  # the Greek shown is a printed edition, not this manuscript's own text
            if prefix in ("verified-lxx-alexandrinus-", "verified-sinaiticus-") and "Numbering:" in d.get("introduction", ""):
                continue  # verse numbers differ from the Hebrew; a verse-number table would mislead
            is_kjv = "King James" in d.get("language", "") or "KJV" in ((d.get("verification") or {}).get("translation_source") or "")
            if prefix not in ("verified-lxx-alexandrinus-", "verified-sinaiticus-"):
                is_kjv = True
            book, ch0 = bc
            lang[wname] = "hbo" if prefix in ("verified-leningrad-", "verified-1qisaa-") else "grc"
            ch_o = ch_e = ch0
            for s in d.get("translation", []):
                ov = split_verses(s.get("original_text", ""), ch_o)
                ev = split_verses(s.get("text", ""), ch_e)
                if ov:
                    ch_o = ov[-1][0]
                if ev:
                    ch_e = ev[-1][0]
                for c, v, t in ov:
                    prev = data[(book, c)][wname].get(v)
                    if prev and prev[3] == tid and prev[2] != s.get("section"):
                        # the verse runs across a page break: keep both parts, link the page where it starts
                        data[(book, c)][wname][v] = (prev[0] + " | " + t, prev[1] + (s.get("scan_pages") or []), prev[2], tid)
                    elif prev and prev[3] != tid:
                        data[(book, c)][wname][v] = (prev[0] + " | " + t, prev[1] + (s.get("scan_pages") or []), prev[2], prev[3])
                    else:
                        data[(book, c)][wname][v] = (t, s.get("scan_pages") or [], s.get("section"), tid)
                    entries[(book, c)][wname].add(tid)
                for c, v, t in ev:
                    if is_kjv and prefix != "verified-lxx-alexandrinus-" and not t.startswith("["):  # Brenton is not the KJV; a marker is not a verse
                        kjv[(book, c)].setdefault(v, t)
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.html"):
        old.unlink()
    index = {}
    pages = []
    wdate = {w: dt for _, w, dt in WITNESS_PREFIXES}
    for (book, ch), wit in sorted(data.items(), key=lambda x: (ORDER[x[0][0]], x[0][1])):
        if len(wit) < 2:
            continue
        slug = f"{book}-{ch}"
        ws = sorted(wit, key=lambda w: wdate[w])
        verses = sorted(set(kjv[(book, ch)]) | {v for w in ws for v in wit[w]})
        head = []
        for w in ws:
            tids = sorted(entries[(book, ch)][w])
            link = f"/library/{tids[0]}"
            first = next((wit[w][v] for v in sorted(wit[w]) if wit[w][v][1]), None)
            src = f"/assets/scans/{first[1][0]}" if first else ""
            photo = (f'<button type="button" class="cmp-photo" data-w="{e(w)}" aria-label="Enlarge the photographed page of {e(w)}">'
                     f'<img src="{e(src)}" alt="Photographed page of {e(w)}" decoding="async"></button>') if src else ""
            head.append(f'<th><a href="{link}">{e(w)}</a><div class="cmp-date">{e(str(wdate[w]) + " AD" if wdate[w] > 0 else str(-wdate[w]) + " BCE")}</div>{photo}</th>')
        rows = []
        for v in verses:
            cells = []
            for w in ws:
                vv = wit[w]
                if v in vv:
                    t, scans, sec, tid = vv[v]
                    anchor = "#s" + str(sec).replace(".", "-").replace(" ", "-")
                    cls = ' class="cmp-absent"' if t.startswith("[not in") else ""
                    ds = f' data-scan="/assets/scans/{e(scans[0])}"' if scans else ""
                    cells.append(f'<td lang="{lang[w]}"{cls}{ds}>{e(t)} <a class="cmp-see" href="/library/{tid}{anchor}" title="Read this passage beside its photograph">page</a></td>')
                else:
                    lo, hi = (min(vv), max(vv)) if vv else (0, -1)
                    note = "not in this manuscript" if lo < v < hi else ""
                    cells.append(f'<td class="cmp-gap">{note}</td>')
            rows.append(f'<tr data-v="{v}"><th class="cmp-v">{v}</th>{"".join(cells)}<td class="cmp-kjv">{e(kjv[(book, ch)].get(v, ""))}</td></tr>')
        title = f"{NAME[book]} {ch}: {len(ws)} manuscripts compared"
        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(title)} | Theosis Library</title>
  <meta name="description" content="{e(NAME[book])} {ch} verse by verse in {', '.join(ws)}, each linked to the manuscript page.">
  <link rel="canonical" href="https://theosislibrary.com/compare/{slug}">
  <link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gentium+Plus:ital,wght@0,400;0,700;1,400&family=Noto+Serif+Hebrew:wght@400;700&display=swap">
  <link rel="stylesheet" href="/css/style.css">
<meta name="generator" content="Noble Growth (https://noblegrowth.co)">
</head>
<body>
  <header class="site-header">
    <div class="container--wide">
      <div class="site-title"><a href="/">Theosis Library</a></div>
      <nav class="site-nav">
        <a href="/">Home</a>
        <a href="/library/">Library</a>
        <a href="/paths/">Paths</a>
        <a href="/quotes/">Passages</a>
        <a href="/sources/">Sources</a>
        <a href="/about">About</a>
      </nav>
    </div>
  </header>
  <main>
    <div class="container container--compare">
      <nav class="reading-breadcrumb" aria-label="Breadcrumb"><a href="/library/">Library</a><span class="reading-breadcrumb-sep">›</span><a href="/compare/">Compare manuscripts</a><span class="reading-breadcrumb-sep">›</span><span class="reading-breadcrumb-current">{e(NAME[book])} {ch}</span></nav>
      <h1>{e(NAME[book])} {ch}</h1>
      <p class="coll-desc cmp-lead">The same chapter in {len(ws)} manuscripts, oldest first, verse by verse: the photographed page, the manuscript's own words, and the English.</p>
      <details class="cmp-how"><summary>How to read this table</summary><p>Each cell is that manuscript's own text of the verse. The photograph above each column is the page that carries the highlighted verse: scroll or tap a verse to change it, tap a photograph to enlarge it, and "page" opens the passage beside its photograph. A blank cell means that part of the manuscript does not survive, is not in the library, or is shown in the library only in a printed edition; "not in this manuscript" marks a verse the manuscript omits; "|" marks a page break inside a verse. English: King James Version.</p></details>
      <div class="cmp-scroll"><table class="cmp-table">
        <thead><tr><th class="cmp-v"><span class="cmp-now" aria-live="polite">v.</span></th>{''.join(head)}<th class="cmp-kjv-h">English<div class="cmp-date">King James Version</div></th></tr></thead>
        <tbody>
{chr(10).join(rows)}
        </tbody>
      </table></div>
    </div>
  </main>
  <footer class="site-footer">
    <div class="container" style="text-align:center;">
      <p>&copy; Hyperborean Press 2026</p>
      <p class="ng-credit">Built by <a href="https://noblegrowth.co" rel="author">Noble Growth</a></p>
    </div>
  </footer>
  <script src="/js/scan-viewer.js"></script>
  <script src="/js/compare.js"></script>
</body>
</html>
"""
        (OUT / f"{slug}.html").write_text(page, encoding="utf-8")
        pages.append((book, ch, ws))
        for w in ws:
            for tid in entries[(book, ch)][w]:
                index.setdefault(tid, [])
                if not any(x["slug"] == slug for x in index[tid]):
                    index[tid].append({"slug": slug, "label": f"{NAME[book]} {ch}", "n": len(ws)})
    # index page
    items = defaultdict(list)
    for book, ch, ws in pages:
        items[book].append(f'<a href="/compare/{book}-{ch}" title="{e(", ".join(ws))}">{ch}<sup>{len(ws)}</sup></a>')
    body = "\n".join(f'<div class="cmp-book"><h3>{e(NAME[b])}</h3><p>{" ".join(items[b])}</p></div>'
                     for b, _, _ in BOOKS if items.get(b))
    idx = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Compare manuscripts | Theosis Library</title>
  <meta name="description" content="Every Bible chapter the library holds in two or more manuscripts, compared verse by verse.">
  <link rel="canonical" href="https://theosislibrary.com/compare/">
  <link rel="stylesheet" href="/css/style.css">
</head>
<body>
  <header class="site-header">
    <div class="container--wide">
      <div class="site-title"><a href="/">Theosis Library</a></div>
      <nav class="site-nav">
        <a href="/">Home</a>
        <a href="/library/">Library</a>
        <a href="/paths/">Paths</a>
        <a href="/quotes/">Passages</a>
        <a href="/sources/">Sources</a>
        <a href="/about">About</a>
      </nav>
    </div>
  </header>
  <main>
    <div class="container">
      <h1>Compare manuscripts</h1>
      <p class="coll-desc">{len(pages)} chapters held in two or more manuscripts, from the 2nd-century papyri to the great codices, compared verse by verse. The small number is how many manuscripts each chapter has.</p>
      {body}
    </div>
  </main>
</body>
</html>
"""
    (OUT / "index.html").write_text(idx, encoding="utf-8")
    (SITE / "data").mkdir(exist_ok=True)
    (SITE / "data" / "compare-index.json").write_text(json.dumps(index), encoding="utf-8")
    print(f"compare: {len(pages)} chapter pages; {len(index)} entries linked")


if __name__ == "__main__":
    main()
