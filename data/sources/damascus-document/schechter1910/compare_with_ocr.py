#!/usr/bin/env python3
"""Compare the hand transcription of Schechter's English with the two OCR texts kept beside it.

  python3 -I compare_with_ocr.py

1. Forward: every word of schechter1910_translation.txt is looked for, in order, in (a) the OCR text of
   documentsofjewis01scheuoft, (b) the OCR text of SchechterFragmentsOfAZadokiteWork1910 and (c) the OCR
   words of pages xl-xliii of the first item split into their two printed columns (Text A left, Text B
   right; from the word coordinates in the _djvu.xml). Words found in none of them are listed.
2. Reverse: short runs of OCR words (1-4) that stand between two matched stretches and are absent from
   the transcription are listed (a dropped word would show here).

Result on 2026-12-24: forward, 9 runs, all OCR noise at the column gutter of pp. xl-xliii ("wrathu" for
"wrath", "ofjavan" for "of Javan", ...); reverse, only "Page" marks, paragraph numerals and footnote
debris. Each was looked at on the page image.
"""
import difflib
import re
import xml.etree.ElementTree as ET
from pathlib import Path

SRC = Path(__file__).resolve().parent


def norm_words(t):
    t = t.lower().replace("’", "'").replace("‘", "'")
    t = re.sub(r"\.{2,}", " ", t)
    t = re.sub(r"[^a-z\s\-—]", "", t).replace("—", " ")
    return [w.strip("-") for w in t.split() if w.strip("-")]


def my_words():
    pages, cur = {}, None
    for ln in (SRC / "schechter1910_translation.txt").read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "):
            cur = ln[3:].strip()
            pages.setdefault(cur, [])
            continue
        if ln.startswith("#") or cur is None:
            continue
        pages[cur].append(ln)
    out = []
    for k, lines in pages.items():
        t = re.sub(r"\{\d+\}", " ", " ".join(lines)).replace("¶", " ").replace("_", "")
        out += [(k, w) for w in norm_words(t)]
    return out


def ocr_sequences():
    seqs = {}
    full = (SRC / "documentsofjewis01scheuoft_djvu.txt").read_text(encoding="utf-8")
    a = full.index("TEXT  A.")
    b = full.index("CORRECTIONS", a)
    seqs["ocr1"] = norm_words(re.sub(r"-\s*\n\s*(\d+\s+)?", "", full[a:b]))
    full2 = (SRC / "Schechter-Fragments-of-a-Zadokite-work-1910_djvu.txt").read_text(encoding="utf-8")
    a = re.search(r"TEXT\s+A\.?", full2).start()
    m2 = re.search(r"CORRECTIONS\s+TO\s+THE\s+HEBREW", full2[a:])
    seqs["ocr2"] = norm_words(re.sub(r"-\s*\n\s*(\d+\s+)?", "", full2[a:a + (m2.start() if m2 else len(full2))]))
    objs = ET.parse(SRC / "documentsofjewis01scheuoft_djvu.xml").getroot().findall(".//OBJECT")
    left, right = [], []
    for leaf in range(46, 54):
        o = objs[leaf]
        width = int(o.get("width"))
        lines, allw = [], []
        for ln in o.iter("LINE"):
            ws = [(list(map(int, w.get("coords").split(",")[:4])), w.text or "") for w in ln.findall("WORD")]
            if ws:
                lines.append(ws)
                allw += ws
        cov = [0] * width
        for c, _ in allw:
            for x in range(max(0, c[0]), min(width, c[2])):
                cov[x] += 1
        gutter = min(range(int(0.44 * width), int(0.60 * width)), key=lambda x: (cov[x], abs(x - 0.52 * width)))
        lines.sort(key=lambda ws: min(c[3] for c, _ in ws))
        lcol = "\n".join(" ".join(t for c, t in ws if c[0] < gutter) for ws in lines)
        rcol = "\n".join(" ".join(t for c, t in ws if c[0] >= gutter) for ws in lines)
        left += norm_words(re.sub(r"-\s*\n\s*", "", lcol))
        right += norm_words(re.sub(r"-\s*\n\s*", "", rcol))
    seqs["left column"] = left
    seqs["right column"] = right
    return seqs


def main():
    mw = my_words()
    mine = [w for _, w in mw]
    seqs = ocr_sequences()
    matched = [False] * len(mw)
    for name, ow in seqs.items():
        sm = difflib.SequenceMatcher(None, mine, ow, autojunk=False)
        for tag, i1, i2, _j1, _j2 in sm.get_opcodes():
            if tag == "equal":
                for i in range(i1, i2):
                    matched[i] = True
    print("FORWARD: words of the transcription found in no OCR")
    i = n = 0
    while i < len(mw):
        if matched[i]:
            i += 1
            continue
        j = i
        while j < len(mw) and not matched[j]:
            j += 1
        print(f"  [{mw[i][0]}] …{' '.join(mine[max(0, i - 4):i])} >>> {' '.join(mine[i:j])[:120]} <<< "
              f"{' '.join(mine[j:j + 3])}")
        n += 1
        i = j
    print(f"  {len(mw)} words, {n} unmatched runs")
    print("REVERSE: short OCR runs absent from the transcription")
    ow = seqs["ocr1"]
    ops = difflib.SequenceMatcher(None, mine, ow, autojunk=False).get_opcodes()
    n = 0
    for idx, (tag, i1, _i2, j1, j2) in enumerate(ops):
        if tag == "insert" and (j2 - j1) <= 4 and 0 < idx < len(ops) - 1:
            p, nx = ops[idx - 1], ops[idx + 1]
            if p[0] == "equal" and nx[0] == "equal" and (p[2] - p[1]) >= 4 and (nx[2] - nx[1]) >= 4:
                ins = " ".join(ow[j1:j2])
                if re.fullmatch(r"(heb|cf|see|ibid|p|l|i|v|x|[ivxl]+|\w{1,2})( \w{1,2})*", ins):
                    continue
                print(f"  [{mw[min(i1, len(mw) - 1)][0]}] …{' '.join(mine[max(0, i1 - 4):i1])} +++ {ins} +++ "
                      f"{' '.join(mine[i1:i1 + 3])}")
                n += 1
    print(f"  {n} short inserts")


if __name__ == "__main__":
    main()
