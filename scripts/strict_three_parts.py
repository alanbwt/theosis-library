#!/usr/bin/env python3
"""Enforce the owner's rule of 2026-12-24 on the published entries: nothing is shown without all three
parts (photograph, original, English).

What it does, every time it runs (it is idempotent and is a step of build_all.sh, so no importer re-run
can bring the old state back):

1. A verse that the manuscript does not contain used to show a bracketed marker in the original column
   and the King James text in the English column. The English of such a verse is now the same marker.
2. A section made only of such verses (for example Mark 16:9-20 in Codex Vaticanus) is removed as a
   section. What the photograph shows about the missing verses is kept as a note on the neighbouring
   section ("Where on the image") and in the entry's notes, so the evidence stays one tap away.

It never touches a verse that has original-language text, and it never invents text.

Usage:
  python3 scripts/strict_three_parts.py            # apply
  python3 scripts/strict_three_parts.py --check    # report only, exit 1 if anything would change
"""
import json, re, sys, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "translations" / "published"

SUP = re.compile(r"(<sup>[^<]{1,12}</sup>)")
TAG = re.compile(r"<[^>]+>")
# a verse body that is nothing but a bracketed editorial marker saying the verse is not there
MARKER = re.compile(
    r"^\s*\[(?P<m>[^\[\]]*?\b(not in|not present|is lost|are lost|lost with|lost in|missing|absent)\b[^\[\]]*)\]\s*$",
    re.I | re.S)
REF_TAIL = re.compile(r"\s*(The (English|KJV text) is shown for reference[^\]]*|; see the folio[^\]]*)", re.I)


def plain(s):
    return html.unescape(TAG.sub(" ", s or "")).strip()


def split_verses(s):
    """-> (lead, [(sup_html, label, body), ...]). lead is any text before the first verse number."""
    parts = SUP.split(s or "")
    lead = parts[0]
    out = []
    for i in range(1, len(parts), 2):
        label = plain(parts[i])
        out.append([parts[i], label, parts[i + 1] if i + 1 < len(parts) else ""])
    return lead, out


def join_verses(lead, vs):
    return lead + "".join(a + c for a, _, c in vs)


def marker_of(body):
    m = MARKER.match(plain(body))
    if not m:
        return None
    t = REF_TAIL.sub("", m.group("m")).strip().rstrip(".")
    return t[0].lower() + t[1:] if t else None


LAC = re.compile(r'<span class="lacuna">.*?</span>', re.S)
BROKEN_LINE = "this line is broken away on the photographed tablet"


def signs(body):
    """Count signs that survive on the object: tokens outside [ ], not counting x (unreadable)."""
    b = html.unescape(TAG.sub(" ", body))
    b = re.sub(r"\[[^\]]*\]", " ", b)
    b = re.sub(r"[\[\]]", " ", b)
    toks = [t for t in re.split(r"[\s\-\.\{\}:]+", b) if t]
    return len([t for t in toks if not re.fullmatch(r"[xX…\.\?\!#\*\(\)⸢⸣<>|/0-9]+", t)])


def preserved_fraction(o):
    """Share of the section's letters that are on the object (outside [ ] and lacuna spans)."""
    o2 = LAC.sub(lambda m: "[" + TAG.sub("", m.group(0)) + "]", o or "")
    t = html.unescape(TAG.sub(" ", SUP.sub(" ", o2)))

    def letters(x):
        return sum(1 for ch in re.sub(r"\b[xX]\b", "", x) if ch.isalpha())
    tot = letters(re.sub(r"[\[\]]", "", t)) + t.count("□")
    inside = sum(letters(m) for m in re.findall(r"\[([^\]]*)\]", t)) + t.count("□")
    dots = sum(6 for _ in re.findall(r"\[[^\]]*?(?:\.\.\.|…)[^\]]*?\]", t))
    tot += dots
    inside += dots
    return ((1 - inside / tot) if tot else 1.0), tot


# Collections where square brackets and lacuna spans mean "lost on the photographed object".
def bracket_means_lost(slug, code):
    return code in ("akk", "sux") or slug.startswith("verified-daodejing-")


# Sections removed or trimmed by hand, each with its reason (owner's rule 12: the English must translate
# what the photograph shows).
REMOVE = {
    ("verified-ashoka-edicts-dhauli", "I"):
        "Rock Edict I at Dhauli: only scattered words survive on the rock and the only English is of the "
        "Jaugada version, so the passage is not shown.",
    # The English of these passages says far more than survives on the photographed object (over three
    # times the collection's usual English-to-original length; found by audit_three_parts.py, 2026-12-24).
    ("verified-ashoka-edicts-jaugada", "V"):
        "Rock Edict V at Jaugada: only a few words of eight lines survive on the rock, so the passage is not shown.",
    ("verified-ashoka-edicts-delhi-mirath", "I"):
        "Pillar Edict I on the Delhi-Mirath pillar: only two broken phrases survive, so the passage is not shown.",
    ("verified-inanas-descent-ob", "102-107"):
        "Lines 102-107: only the first sign or two of each line survive on the photographed tablet, so the passage is not shown.",
    ("verified-inanas-descent-ob", "195-203"):
        "Lines 195-203: only scattered signs of these lines survive on the photographed tablet, so the passage is not shown.",
    ("verified-inanas-descent-ob", "204-208"):
        "Lines 204-208: only the first signs of each line survive on the photographed tablet, so the passage is not shown.",
    ("verified-cuthaean-legend-standard-babylonian", "175-180"):
        "Lines 175-180: only the last sign or two of each line survive on the photographed tablet, so the passage is not shown.",
    ("verified-enuma-elish-tablet-vii", "79-83"):
        "Lines 79-83: only the first sign or two of each line survive on the photographed tablet, so the passage is not shown.",
    ("verified-gilgamesh-tablet-ii", "290-296"):
        "Lines 290-296: only the last sign or two of each line survive on the photographed tablet, so the passage is not shown.",
    ("verified-gilgamesh-tablet-vi", "95-101"):
        "Lines 95-101: only the first sign or two of each line survive on the photographed tablet, so the passage is not shown.",
    ("verified-inanas-descent-ob", "254-262"):
        "Lines 254-262: only scattered signs of five of these lines survive on the photographed tablet, so the passage is not shown.",
}
TRIM_ENGLISH = {
    # (slug, section): (text to cut from the English, replacement note for scan_note)
    ("verified-berossus-tower", "2"): (
        " The place in which they built the tower is now called Babylon, on account of the confusion of the "
        "tongues; for confusion is by the Hebrews called Babel.",
        "Cory's English goes on with one more sentence, which translates the longer text of the same fragment "
        "in Eusebius, Praeparatio evangelica 9.14; that sentence is not on this page and is not shown."),
}

_LANG = None


def lang_code(slug):
    global _LANG
    if _LANG is None:
        _LANG = {}
        for f in (ROOT / "data" / "collections").glob("*.json"):
            c = json.loads(f.read_text())["collection"]
            _LANG[c["prefix"]] = c.get("original_lang_code")
    best = ""
    for p in _LANG:
        if slug.startswith(p) and len(p) > len(best):
            best = p
    return _LANG.get(best)


def fix_entry(d):
    """Returns list of change descriptions (empty if nothing to do). Mutates d."""
    changes = []
    secs = d.get("translation") or []
    keep = []
    removed = []          # (index in keep where it would have gone, section dict, marker text)
    slug = d.get("slug") or d.get("id") or ""
    lost = bracket_means_lost(slug, lang_code(slug))
    for s in secs:
        key = (slug, str(s.get("section")))
        if key in REMOVE:
            removed.append((len(keep), s, REMOVE[key].rstrip(".")))
            changes.append(f"§{s.get('section')}: section removed ({REMOVE[key][:60]}...)")
            continue
        if key in TRIM_ENGLISH:
            cut, note = TRIM_ENGLISH[key]
            if cut.strip() in (s.get("text") or ""):
                s["text"] = s["text"].replace(cut, "").replace(cut.strip(), "").rstrip()
                old = "The last sentence of Cory's English"
                sn = s.get("scan_note") or ""
                if old in sn:
                    a = sn.index(old)
                    b = sn.index("Checked on the image", a) if "Checked on the image" in sn[a:] else len(sn)
                    sn = sn[:a] + note + " " + sn[b:]
                elif note not in sn:
                    sn = (sn + " " + note).strip()
                s["scan_note"] = sn
                changes.append(f"§{s.get('section')}: English trimmed to what the page carries")
        if lost:
            fr, tot = preserved_fraction(s.get("original_text"))
            _, lines = split_verses(s.get("original_text"))
            if lines and sum(signs(b) for _, _, b in lines) <= 1:
                removed.append((len(keep), s, "nothing of this passage survives on the photographed object, "
                                "so it is not shown"))
                changes.append(f"§{s.get('section')}: section removed (no sign of it survives on the object)")
                continue
            if tot >= 10 and fr < 0.15 and not slug.startswith("verified-proto-cuneiform-"):
                removed.append((len(keep), s, "almost nothing of this passage survives on the photographed "
                                "object (under 15 percent of its text), so it is not shown"))
                changes.append(f"§{s.get('section')}: section removed ({fr:.0%} of the text survives on the object)")
                continue
        o_lead, o_vs = split_verses(s.get("original_text"))
        e_lead, e_vs = split_verses(s.get("text"))
        whole = marker_of(s.get("original_text") or "") if not o_vs else None
        if o_vs and all(marker_of(b) for _, _, b in o_vs) and not plain(o_lead):
            whole = marker_of(o_vs[0][2])
        if whole:
            removed.append((len(keep), s, whole))
            changes.append(f"§{s.get('section')}: section removed (no verse of it is in the manuscript)")
            continue
        if o_vs and e_vs:
            absent = {lab: marker_of(b) for _, lab, b in o_vs if marker_of(b)}
            if absent or lost:
                touched = []
                for v in e_vs:
                    mk = absent.get(v[1])
                    if mk and not marker_of(v[2]):
                        v[2] = f"<em>[{mk}]</em> "
                        touched.append(v[1])
                if lost:
                    olines = {lab: b for _, lab, b in o_vs}
                    for v in e_vs:
                        ob = olines.get(v[1])
                        if ob is not None and plain(ob) and signs(ob) == 0 and not marker_of(v[2]) \
                                and re.search(r"[A-Za-z]", re.sub(r"\[[^\]]*\]", "", plain(v[2]))):
                            tail = "<br>" if v[2].rstrip().endswith("<br>") else " "
                            v[2] = f"<em>[{BROKEN_LINE}]</em>{tail}"
                            touched.append(v[1])
                if touched:
                    had_tail = s["text"] != s["text"].rstrip()
                    new = join_verses(e_lead, e_vs)
                    s["text"] = new if had_tail else new.rstrip()
                    changes.append(f"§{s.get('section')}: English of verse(s) {', '.join(touched)} replaced by the marker")
        keep.append(s)
    if removed:
        notes = d.setdefault("translator_notes", [])
        for pos, s, mk in removed:
            ref = s.get("original_ref") or f"§{s.get('section')}"
            evid = plain(s.get("scan_note"))
            line = f"{ref}: {mk[0].upper() + mk[1:]}." + (f" {evid}" if evid else "")
            if line not in notes:
                notes.append(line)
            # keep the evidence beside the photograph of the neighbouring section
            nb = keep[pos - 1] if pos > 0 else (keep[0] if keep else None)
            if nb is not None:
                add = f" {ref}: {mk}." + (f" {evid}" if evid else "")
                if add.strip() not in (nb.get("scan_note") or ""):
                    nb["scan_note"] = ((nb.get("scan_note") or "").rstrip() + add).strip()
        v = d.setdefault("verification", {})
        prev = v.get("sections_removed_not_in_manuscript") or []
        for _, s, mk in removed:
            ref = s.get("original_ref") or str(s.get("section"))
            if ref not in prev:
                prev.append(ref)
        v["sections_removed_not_in_manuscript"] = prev
        d["translation"] = keep
    return changes


def main():
    check = "--check" in sys.argv
    n_entries = n_changes = 0
    for f in sorted(PUB.glob("verified-*.json")):
        raw = f.read_text()
        if "[" not in raw:
            continue
        d = json.loads(raw)
        ch = fix_entry(d)
        if ch:
            n_entries += 1
            n_changes += len(ch)
            if check or "-v" in sys.argv:
                for c in ch:
                    print(f"{f.stem}  {c}")
            if not check:
                f.write_text(json.dumps(d, ensure_ascii=False, indent=2))
    print(f"strict_three_parts: {n_changes} change(s) in {n_entries} entr{'y' if n_entries == 1 else 'ies'}"
          + (" (check only)" if check else ""))
    sys.exit(1 if (check and n_changes) else 0)


if __name__ == "__main__":
    main()
