#!/usr/bin/env python3
"""Compare taylor1899_translation_B5-B7.txt with (1) the OCR verse lines of the scan (leaves 52-60) and
(2) the Sefaria digitisation of the same edition (../sefaria/st1899_en.json).   python3 -I compare_english.py
Prints only the places where the words differ."""
import difflib, json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent

def words(t):
    t = re.sub(r"<[^>]+>", " ", t).replace("_", "")
    t = re.sub(r"\((H|S|G S|\?)\)", " ", t)
    return [w for w in re.sub(r"[^a-z\s-]", " ", t.lower()).replace("-", " ").split() if w]

mine = []
for ln in (HERE / "taylor1899_translation_B5-B7.txt").read_text(encoding="utf-8").splitlines():
    if ln.startswith("#") or not ln.strip():
        continue
    mine += words(ln.split("\t", 1)[1])

ocr = json.loads((HERE / "ocr_verse_lines_leaves52-60.json").read_text(encoding="utf-8"))
def strip_label(line):
    """Drop the verse number that begins a printed line (it holds a digit or a sign) and the folio marks."""
    line = re.sub(r"(Fol|FoL|Pol)\.?\s*B\s*\S*\s*(recto|verso|veno)", " ", line)
    toks = line.split()
    while toks and not re.fullmatch(r"[A-Za-z][A-Za-z,;:.!?'-]*", toks[0]):
        toks = toks[1:]
    return " ".join(toks)


otext = " ".join(strip_label(o["text"]) for o in ocr)
ow = words(otext)
a = next(i for i in range(len(ow)) if ow[i:i + 4] == ["and", "they", "erected", "the"])
ow = ow[a:]

sef = json.loads((HERE.parent / "sefaria" / "st1899_en.json").read_text(encoding="utf-8"))["text"]
st = []
for ch, lo in ((49, 12), (50, 1), (51, 1)):
    for v in sef[ch - 1][lo - 1:]:
        st.append(v or "")
sw = words(" ".join(st))

def report(name, other):
    sm = difflib.SequenceMatcher(None, mine, other, autojunk=False)
    n = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        n += 1
        print(f"  {name} {tag}: mine […{' '.join(mine[max(0, i1 - 3):i1])}] >{' '.join(mine[i1:i2])}< | other >{' '.join(other[j1:j2])[:80]}<")
    print(f"{name}: {len(mine)} words of mine, {len(other)} of the other, {n} differences")

report("OCR", ow)
report("Sefaria", sw)
