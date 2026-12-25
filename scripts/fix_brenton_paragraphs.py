#!/usr/bin/env python3
"""Septuagint in Codex Alexandrinus: put back the English that followed a paragraph break inside a verse.

The first import read Brenton's translation line by line and kept only lines carrying a verse number, so
where Brenton starts a new paragraph in the middle of a verse the rest of that verse was lost. This finds
each such verse by its exact earlier wording and completes it from the source file. A second run changes
nothing.

    python3 scripts/fix_brenton_paragraphs.py [--check]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / "ebible-eng-Brenton"
PUB = ROOT / "translations" / "published"
KEY = "lxx-alexandrinus"
SKIP_MARKERS = {"s", "s1", "s2", "r", "d", "sp", "h", "toc1", "toc2", "toc3", "mt", "mt1", "mt2", "mt3",
                "id", "ide", "rem", "ms", "cl", "cp"}


def clean(t):
    t = re.sub(r"\\f\s.*?\\f\*", "", t)
    t = re.sub(r"\\x\s.*?\\x\*", "", t)
    t = re.sub(r"\\[a-z]+\d?\*?\s?", " ", t).strip()
    t = re.sub(r"\s+", " ", t)
    return re.sub(r"\s+([,.;:!?])", r"\1", t)


def lost_pieces(path):
    """[(chapter, verse, verse text as first imported, lost continuation)]"""
    out, ch, v, kept, lost = [], 0, None, "", []

    def close():
        if v and kept and lost:
            out.append((ch, v, kept, " ".join(lost)))
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\\c (\d+)", line)
        if m:
            close()
            ch, v, kept, lost = int(m.group(1)), None, "", []
            continue
        parts = re.split(r"\\v (\d+[a-z]?)\s*", line)
        mk = re.match(r"\\([a-z]+\d?)\b", parts[0])
        if not (mk and mk.group(1) in SKIP_MARKERS):
            head = clean(parts[0])
            if head and v:
                lost.append(head)
        for i in range(1, len(parts), 2):
            close()
            v, kept, lost = parts[i], clean(parts[i + 1]), []
    close()
    return out


# Isaiah 63:19b is Isaiah 64:1 in the Greek beside it: fix_verse_boundaries.py puts it there.
ELSEWHERE = {("ISA", 63, "19")}
SLUG = {"NUM": "numbers", "2SA": "2kingdoms", "2CH": "2chronicles", "JER": "jeremiah", "EZK": "ezekiel",
        "JON": "jonah", "ZEC": "zechariah", "JDT": "judith"}


def main():
    check = "--check" in sys.argv
    docs, where = {}, []
    for p in sorted(PUB.glob(f"verified-{KEY}-*.json")):
        docs[p] = json.loads(p.read_text(encoding="utf-8"))
    done = present = 0
    absent, dirty = [], set()
    for f in sorted(SRC.glob("*.usfm")):
        for ch, v, kept, lost in lost_pieces(f):
            if (f.name[3:6], ch, v) in ELSEWHERE:
                continue
            hits = [(p, s) for p, d in docs.items() for s in d["translation"] if kept in (s.get("text") or "")]
            if len(hits) > 1 and f.name[3:6] in SLUG:      # a short verse that recurs: this chapter, this number
                stem = f"verified-{KEY}-{SLUG[f.name[3:6]]}-{ch}"
                hits = [(p, x) for p, x in hits if p.stem == stem and f"<sup>{v}</sup>{kept}" in x["text"]]
            if len(hits) != 1:
                absent.append((f.name[3:6], ch, v, len(hits)))
                continue
            p, s = hits[0]
            if f"{kept} {lost}" in s["text"]:
                present += 1
                continue
            old = f"<sup>{v}</sup>{kept}" if f"<sup>{v}</sup>{kept}" in s["text"] else kept
            s["text"] = s["text"].replace(old, f"{old} {lost}", 1)
            dirty.add(p)
            done += 1
            where.append(f"{p.stem[len('verified-' + KEY) + 1:]}:{v}")
    if not check:
        for p in dirty:
            p.write_text(json.dumps(docs[p], ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"fix_brenton_paragraphs: {done} verse(s) {'to complete' if check else 'completed'}, {present} already whole, "
          f"{len(absent)} not in this collection or not unique")
    if "--list" in sys.argv:
        print(" ".join(where))
        print(absent)
    if check and done:
        sys.exit(1)


if __name__ == "__main__":
    main()
