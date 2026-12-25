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

JER_40 = ("Therefore, behold, the days come, saith the Lord, when they shall no more say, The Lord lives, who brought up"
          " the house of Israel out of the land of Egypt; but The Lord lives, who has gathered the whole seed of Israel"
          " from the north land, and from all the countries whither he had driven them out, and has restored them into"
          " their own land.")
BEL = ("<sup>41</sup>Who if they shall see one dumb that cannot speak, they bring him, and intreat Bel that he may speak,"
       " as though he were able to understand.")
SIMON = ("<sup>2:1</sup>Now was it that the high priest Simon bowed his knees over against the holy place, and spread out"
         " his hands in reverent form, and uttered the following supplication:")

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

    # ---- Septuagint in Codex Alexandrinus (Brenton's English)
    # Isaiah 64:1 in the Greek is the second half of Brenton's 63:19.
    ("verified-lxx-alexandrinus-isaiah-64", "64.1-8", "replace",
     ("text", "<sup>1</sup>as wax melts before the fire;",
      "<sup>63:19</sup>If thou wouldest open the heaven, trembling will take hold upon the mountains from thee, and they"
      " shall melt, <sup>1</sup>as wax melts before the fire;")),
    # Jeremiah 23:7-8 stands after verse 6 in this codex; Brenton prints it after verse 40.
    ("verified-lxx-alexandrinus-jeremiah-23", "23.36-40", "replace",
     ("text", "which shall not be forgotten. " + JER_40, "which shall not be forgotten.")),
    ("verified-lxx-alexandrinus-jeremiah-23", "23.1-9", "replace",
     ("text", "Josedec among the prophets. <sup>9</sup>", "Josedec among the prophets. <sup>7-8</sup>" + JER_40 + " <sup>9</sup>")),
    # Epistle of Jeremiah: the sentence on Bel ends verse 40 in the Greek and opens verse 41 in the English.
    ("verified-lxx-alexandrinus-epistle-of-jeremiah-1", "1.41-48", "replace", ("text", BEL + " <sup>42</sup>", "<sup>42</sup>")),
    ("verified-lxx-alexandrinus-epistle-of-jeremiah-1", "1.33-40", "append", ("text", " " + BEL)),
    # 3 Maccabees 2:1 (Simon kneels) is not in the Greek shown.
    ("verified-lxx-alexandrinus-3maccabees-1", "1.25-29", "replace",
     ("text", "to see the place defiled. " + SIMON, "to see the place defiled.")),
    ("verified-lxx-alexandrinus-3maccabees-1", "1.25-29", "note",
     (" Brenton's 2:1 (Simon the high priest kneels to pray) has no Greek in the text shown and is left out.",)),
    # 1 Esdras 3: "and said" closes verse 8 and "and he said thus" closes verse 16 in the Greek.
    ("verified-lxx-alexandrinus-1esdras-3", "3.1-8", "replace",
     ("text", "under the pillow of king Darius;", "under the pillow of king Darius; and said that,")),
    ("verified-lxx-alexandrinus-1esdras-3", "3.9-16", "replace",
     ("text", "<sup>9</sup>and said that, when the king", "<sup>9</sup>when the king")),
    ("verified-lxx-alexandrinus-1esdras-3", "3.9-16", "append", ("text", " <sup>18</sup>and he said thus,")),
    ("verified-lxx-alexandrinus-1esdras-3", "3.17-23", "replace",
     ("text", "<sup>18</sup>and he said thus, O ye men,", "<sup>18</sup>O ye men,")),
    # Nehemiah 4:8: the last clause of the English has no Greek in the text shown.
    ("verified-lxx-alexandrinus-nehemiah-4", "4.1-8", "replace",
     ("text", "to fight against Jerusalem, and to destroy it utterly.", "to fight against Jerusalem.")),
]


def apply(sec, op, args):
    """Return True if the section changed, False if it already held the fix; raise if it fits neither."""
    if op == "replace":
        field, old, new = args
        cur = sec.get(field) or ""
        if old in cur and not (old in new and new in cur):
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
