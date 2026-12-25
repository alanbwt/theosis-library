#!/usr/bin/env python3
"""Control for the hand transcription schechter1899_hebrew_B5-B7.txt: compare its words with the Hebrew of
David Kahana's edition as served by Sefaria (../sefaria/kahana_ch49.json, _ch50, _ch51; "Ben Sira, David Kahana
ed. -- Wikisource", CC-BY-SA).   python3 -I compare_hebrew_control.py

Kahana's is an edited text (it corrects and fills out the manuscript), so differences are expected; the list is
used only to find slips of transcription. On 2026-12-24: 752 words against 778, 57 differences, each looked up
again in the page images of Schechter's text; all are Kahana's verse letters, corrections or additions, none a
slip. The control text itself is not used in the library.
"""
import difflib, json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent

def hw(t):
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"[\u0591-\u05c7]", "", t)
    return re.findall(r"[\u05d0-\u05ea]+", t)

kah = []
for c, lo in ((49, 12), (50, 1), (51, 1)):
    v = json.loads((HERE.parent / "sefaria" / f"kahana_ch{c}.json").read_text(encoding="utf-8"))["versions"][0]
    for x in v["text"][lo - 1:]:
        kah += hw(x if isinstance(x, str) else " ".join(x))
mine, where, page = [], [], None
for ln in (HERE / "schechter1899_hebrew_B5-B7.txt").read_text(encoding="utf-8").splitlines():
    if ln.startswith("## "):
        page = ln[3:].split("|")[0].strip()
        continue
    if ln.startswith("#") or not ln.strip():
        continue
    n, _lab, txt = ln.split("\t")
    for w in hw(txt.replace("[", "").replace("]", "")):
        mine.append(w)
        where.append(f"{page}:{n}")
A = [w.replace("ייי", "יהוה") for w in mine]
B = ["יהוה" if w in ("יי", "ייי") else w for w in kah]
n = 0
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
    if tag == "equal":
        continue
    n += 1
    print(f"{where[min(i1, len(where) - 1)]} {tag}: mine >{' '.join(mine[i1:i2])}< control >{' '.join(kah[j1:j2])[:60]}<")
print(len(mine), "words mine;", len(kah), "control;", n, "differences")
