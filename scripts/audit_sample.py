#!/usr/bin/env python3
"""Print a fixed sample of passages from one collection for a reader to check the English against the original.

For each sampled passage: the entry, the section, the reference, how long each column is, and the first and
last words of the original and of the English. Pairing mistakes show at the edges of a passage (English that
starts or stops somewhere else than the original), so the edges are what is printed.

    python3 scripts/audit_sample.py <collection key> [--n 9] [--chars 260] [--entry <id>] [--section <name>]
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "translations" / "published"
TAG = re.compile(r"<[^>]+>")
SUP = re.compile(r"<sup>\s*([^<]{1,12})\s*</sup>")


def plain(t):
    t = SUP.sub(lambda m: f" ({m.group(1)}) ", t or "")
    return re.sub(r"\s+", " ", TAG.sub("", t)).strip()


def keys():
    atlas = json.loads((ROOT / "data" / "atlas.json").read_text(encoding="utf-8"))["collections"]
    files = [p.stem for p in (ROOT / "data" / "collections").glob("*.json")]
    return sorted(set(atlas) | set(files), key=len, reverse=True)


def entries(key):
    allk = keys()
    out = []
    for p in sorted(PUB.glob(f"verified-{key}*.json")):
        stem = p.stem[len("verified-"):]
        own = next((k for k in allk if stem == k or stem.startswith(k + "-")), None)
        if own == key:
            out.append(p)
    return out


def spread(items, n):
    if len(items) <= n:
        return list(items)
    if n <= 1:
        return [items[len(items) // 2]]
    step = (len(items) - 1) / (n - 1)
    return [items[round(i * step)] for i in range(n)]


def edges(t, chars):
    if len(t) <= 2 * chars + 20:
        return t
    return t[:chars] + "  [...]  " + t[-chars:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("key")
    ap.add_argument("--n", type=int, default=9)
    ap.add_argument("--chars", type=int, default=260)
    ap.add_argument("--entry")
    ap.add_argument("--section")
    a = ap.parse_args()
    files = entries(a.key)
    if a.entry:
        files = [p for p in files if p.stem == a.entry or p.stem == "verified-" + a.entry]
    if not files:
        raise SystemExit(f"no published entries for {a.key}")
    per_entry = 3 if not a.section else 10 ** 6
    chosen = spread(files, max(1, -(-a.n // per_entry))) if not a.entry else files
    print(f"{a.key}: {len(files)} entries; sampling {len(chosen)}")
    shown = 0
    for p in chosen:
        doc = json.loads(p.read_text(encoding="utf-8"))
        secs = doc.get("translation", [])
        if a.section:
            secs = [s for s in secs if s.get("section") == a.section]
        else:
            secs = spread(secs, per_entry)
        for s in secs:
            o, e = plain(s.get("original_text")), plain(s.get("text"))
            print(f"\n== {doc['id']} | section {s.get('section')} | {s.get('original_ref') or ''}")
            print(f"   original {len(o)} chars, English {len(e)} chars; photographs: {', '.join((s.get('scan_pages') or [])[:3])}")
            print("   ORIGINAL: " + edges(o, a.chars))
            print("   ENGLISH:  " + edges(e, a.chars))
            shown += 1
    print(f"\n{shown} passages shown")


if __name__ == "__main__":
    main()
