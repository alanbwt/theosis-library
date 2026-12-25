#!/usr/bin/env python3
"""Verse boundaries where the English Bible divides the text differently from the manuscript's own edition.

The English beside a passage must be the English of the words shown, so a clause that the King James
Version prints in the next verse or chapter is moved to the passage whose original carries it. Every
English word is kept; only the place changes. The fixes are a table, applied on every build, and the
script changes nothing when the files already hold them.

    python3 scripts/fix_verse_boundaries.py           apply
    python3 scripts/fix_verse_boundaries.py --check    report only; exit 1 if anything would change
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "translations" / "published"

HE_STOOD = (" Verse 18 here is the opening clause of 13:1 in the King James Version, which follows later copies"
            " that read 'I stood'; this codex reads 'he stood', of the dragon.")

# (entry id, section, operation, arguments)
#   replace: text field, exact old string -> new string
#   append:  text field, string added at the end
#   note:    scan_note, sentence added at the end
FIXES = [
    # Revelation 12:18 ("and he stood on the sand of the sea") is the first clause of King James 13:1.
    ("verified-alexandrinus-rev-12", "12.12-18", "append", ("text", " <sup>13:1</sup>And I stood upon the sand of the sea,")),
    ("verified-alexandrinus-rev-12", "12.12-18", "note", (HE_STOOD,)),
    ("verified-alexandrinus-rev-13", "13.1-4", "replace",
     ("text", "<sup>1</sup>And I stood upon the sand of the sea, and saw a beast", "<sup>1</sup>and saw a beast")),
    ("verified-sinaiticus-rev-12", "12.16-18", "append", ("text", " <sup>13:1</sup>And I stood upon the sand of the sea,")),
    ("verified-sinaiticus-rev-12", "12.16-18", "note", (HE_STOOD,)),
    ("verified-sinaiticus-rev-13", "13.1-5", "replace",
     ("text", "<sup>1</sup>And I stood upon the sand of the sea, and saw a beast", "<sup>1</sup>and saw a beast")),
]


def apply(sec, op, args):
    """Return True if the section changed, False if it already held the fix; raise if it fits neither."""
    if op == "replace":
        field, old, new = args
        cur = sec.get(field) or ""
        if old in cur:
            sec[field] = cur.replace(old, new, 1)
            return True
        if new in cur:
            return False
        raise SystemExit(f"fix_verse_boundaries: neither the old nor the new wording found ({old[:50]!r})")
    if op == "append":
        field, add = args
        cur = sec.get(field) or ""
        if cur.rstrip().endswith(add.strip()):
            return False
        sec[field] = cur.rstrip() + add
        return True
    if op == "note":
        (add,) = args
        cur = sec.get("scan_note") or ""
        if add.strip() in cur:
            return False
        sec["scan_note"] = cur.rstrip() + add
        return True
    raise SystemExit(f"fix_verse_boundaries: unknown operation {op}")


def main():
    check = "--check" in sys.argv
    changed = 0
    by_entry = {}
    for eid, section, op, args in FIXES:
        by_entry.setdefault(eid, []).append((section, op, args))
    for eid, fixes in by_entry.items():
        path = PUB / f"{eid}.json"
        if not path.exists():
            raise SystemExit(f"fix_verse_boundaries: {eid} is not published")
        doc = json.loads(path.read_text(encoding="utf-8"))
        touched = 0
        for section, op, args in fixes:
            secs = [s for s in doc["translation"] if s.get("section") == section]
            if len(secs) != 1:
                raise SystemExit(f"fix_verse_boundaries: {eid} has {len(secs)} sections named {section}")
            if apply(secs[0], op, args):
                touched += 1
        if touched and not check:
            path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
        changed += touched
    print(f"fix_verse_boundaries: {changed} change(s) {'needed' if check else 'made'} in {len(by_entry)} entries")
    if check and changed:
        sys.exit(1)


if __name__ == "__main__":
    main()
