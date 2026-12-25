#!/usr/bin/env python3
"""Deep audit of the three-part rule, section by section.

Every section of every published entry must show:
  1. a photograph of the original document (file on disk, large enough to read),
  2. the original-language text in its own script or transliteration (not English),
  3. the English translation (really English, not empty, not a stub).

This goes further than validate_strict.py and audit_sections.py:
  - checks EVERY section, not the first three;
  - opens every scan file and measures it;
  - tests the script of the original against the collection's language;
  - tests that the English is English and that the original is not;
  - reports sections whose own notes say the text is not on the photograph;
  - reports coarse mappings (many pages for one section, or far too much text for one image).

Usage:
  python3 scripts/audit_three_parts.py            # summary + hard failures, exit 1 on any hard failure
  python3 scripts/audit_three_parts.py --json out.json   # full findings for review
  python3 scripts/audit_three_parts.py --only <collection-key>
"""
import json, re, sys, os, glob, html, collections, unicodedata, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
PUB = ROOT / "translations" / "published"
SCANS = ROOT / "site" / "assets" / "scans"

try:
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
except Exception:                                    # pragma: no cover
    Image = None

TAG = re.compile(r"<[^>]+>")
WORD = re.compile(r"[A-Za-z']+")
VERSE = re.compile(r"<sup>([^<]{1,12})</sup>(.*?)(?=<sup>[^<]{1,12}</sup>|$)", re.S)

EN_STOP = set("""the of and to in a that is was he for it with as his on be at by i this had not are but from or
have an they which one you were her all she there would their we him been has when who will more no if out so said
what up its about into than them can only other new some could time these two may then do first any my now such like
our over man me even most made after also did many before must through back years where much your way well down
should because each just those people how too little state good very make world still own see men work long get
here between both life being under never day same another know while last might us great old year off come since
against go came right used take three shall unto thee thou thy ye hath upon thus lord god king son sons""".split())
EN_STOP = {w for w in EN_STOP if len(w) >= 3}
EDITORIAL = re.compile(r"\[[^\[\]]*\b(not in|not present|is lost|are lost|lost with|lost in|missing|absent|for reference|not shown|image not)\b[^\[\]]*\]", re.I)

# Unicode ranges per script.
RANGES = {
    "greek": [(0x0370, 0x03FF), (0x1F00, 0x1FFF)],
    "hebrew": [(0x0590, 0x05FF), (0xFB1D, 0xFB4F)],
    "arabic": [(0x0600, 0x06FF), (0x0750, 0x077F), (0xFB50, 0xFDFF), (0xFE70, 0xFEFF)],
    "syriac": [(0x0700, 0x074F)],
    "coptic": [(0x2C80, 0x2CFF), (0x03E2, 0x03EF)],
    "ethiopic": [(0x1200, 0x139F), (0x2D80, 0x2DDF)],
    "devanagari": [(0x0900, 0x097F), (0xA8E0, 0xA8FF), (0x1CD0, 0x1CFF)],
    "cjk": [(0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0xF900, 0xFAFF), (0x20000, 0x2FA1F)],
    "cuneiform": [(0x12000, 0x1247F)],
    "hieroglyph": [(0x13000, 0x1342F)],
    "brahmi": [(0x11000, 0x1107F)],
    "avestan": [(0x10B00, 0x10B3F)],
    "oldpersian": [(0x103A0, 0x103DF)],
    "phoenician": [(0x10900, 0x1091F)],
    "runic": [(0x16A0, 0x16FF)],
}

# What scripts an original may be written in, per language code. "latin" means a Latin-letter
# transliteration or a Latin-alphabet language; those are then tested for not being English.
LANG_SCRIPTS = {
    "grc": ["greek"], "el": ["greek"],
    "hbo": ["hebrew"], "he": ["hebrew"], "arc": ["hebrew", "syriac", "latin"],
    "phn": ["hebrew", "phoenician", "latin"], "obm": ["hebrew", "phoenician", "latin"],
    "uga": ["latin"], "hit": ["latin"],
    "ar": ["arabic"], "syr": ["syriac"], "syc": ["syriac"],
    "cop": ["coptic", "greek"],
    "gez": ["ethiopic"],
    "sa": ["devanagari", "latin"], "pi": ["devanagari", "latin"], "pra": ["devanagari", "latin", "brahmi"],
    "pgd": ["latin"],
    "lzh": ["cjk"], "zh": ["cjk"], "och": ["cjk"],
    "akk": ["latin", "cuneiform"], "sux": ["latin", "cuneiform"],
    "egy": ["latin", "hieroglyph"],
    "peo": ["latin", "oldpersian"], "ae": ["latin", "avestan"], "pal": ["latin"],
    "la": ["latin"], "non": ["latin"], "xcl": ["latin"],
}

ABSENT_WORDS = re.compile(
    r"\b(not on (the|this) (photograph|image|scan|page|tablet|witness)|no (photograph|image|scan) "
    r"|not (shown|photographed|pictured|visible|preserved)|absent from|lost in|is lost|are lost"
    r"|does not (show|carry|contain|preserve)|not in the (codex|manuscript|scroll|papyrus)"
    r"|supplied from|restored from|composite text|from another (witness|manuscript|tablet|copy))", re.I)


def strip(s):
    return html.unescape(TAG.sub(" ", s or "")).strip()


def script_share(text):
    """Return ({script: share of letters}, letters). Latin = basic + extended Latin letters."""
    counts = collections.Counter()
    letters = 0
    for ch in text:
        cp = ord(ch)
        if not ch.isalpha() and not (0x12000 <= cp <= 0x1342F):
            continue
        letters += 1
        hit = None
        for name, rs in RANGES.items():
            if any(a <= cp <= b for a, b in rs):
                hit = name
                break
        if hit is None:
            hit = "latin" if (cp < 0x0250 or 0x1E00 <= cp <= 0x1EFF or 0x2C60 <= cp <= 0x2C7F
                              or 0xA720 <= cp <= 0xA7FF or 0x0300 <= cp <= 0x036F) else "other"
        counts[hit] += 1
    return ({k: v / letters for k, v in counts.items()} if letters else {}), letters


def english_ratio(text):
    words = [w.lower() for w in WORD.findall(text)]
    if not words:
        return 0.0, 0
    return sum(1 for w in words if w in EN_STOP) / len(words), len(words)


def load_collections():
    """slug prefix -> collection dict (registry files + legacy manuscripts via catalog_meta)."""
    out = {}
    for f in sorted((ROOT / "data" / "collections").glob("*.json")):
        c = json.load(open(f))["collection"]
        out[c["prefix"]] = c
    return out


LEGACY_LANG = {
    "verified-sinaiticus-": "grc", "verified-vaticanus-": "grc", "verified-bezae-": "grc",
    "verified-alexandrinus-": "grc", "verified-washingtonianus-": "grc", "verified-venetus-": "grc",
    "verified-josephus-": "grc", "verified-leningrad-": "hbo", "verified-1qisaa-": "hbo",
    "verified-dss-": "hbo", "verified-edda-": "non", "verified-parisino-petropolitanus-": "ar",
}


def lang_for(slug, colls):
    best = None
    for p, c in colls.items():
        if slug.startswith(p) and (best is None or len(p) > len(best[0])):
            best = (p, c.get("original_lang_code"), c["key"])
    if best:
        return best[1], best[2]
    for p, code in LEGACY_LANG.items():
        if slug.startswith(p):
            return code, p[len("verified-"):-1]
    return None, slug.split("-")[1] if "-" in slug else slug


_img_cache = {}


def image_info(rel):
    if rel in _img_cache:
        return _img_cache[rel]
    p = SCANS / rel
    info = {"exists": p.exists(), "bytes": 0, "w": 0, "h": 0}
    if info["exists"]:
        info["bytes"] = p.stat().st_size
        if Image is not None:
            try:
                with Image.open(p) as im:
                    info["w"], info["h"] = im.size
            except Exception as e:
                info["error"] = str(e)[:80]
    _img_cache[rel] = info
    return info


def unreleased_keys():
    ready = set((ROOT / "data" / "collections_ready.txt").read_text().split())
    return {f.stem for f in (ROOT / "data" / "collections").glob("*.json")} - ready


UNRELEASED = unreleased_keys()


def audit(only=None):
    colls = load_collections()
    hard, warn, notes = [], [], []
    per = collections.defaultdict(lambda: collections.Counter())
    for f in sorted(PUB.glob("verified-*.json")):
        d = json.load(open(f))
        slug = d.get("slug") or f.stem
        code, key = lang_for(slug, colls)
        if only and key != only:
            continue
        # a collection still being built (registry file present, not yet in collections_ready.txt) is
        # audited only when asked for by name: a builder's half-written entries must not fail the site build
        if not only and key in UNRELEASED:
            continue
        P = per[key]
        P["entries"] += 1
        secs = d.get("translation") or []
        if not secs:
            hard.append((key, slug, "", "entry has no sections"))
        seen = set()
        entry_scans = collections.Counter()
        entry_chars = 0
        for s in secs:
            sid = str(s.get("section", ""))
            P["sections"] += 1
            where = (key, slug, sid)
            if sid in seen:
                hard.append(where + ("duplicate section id",))
            seen.add(sid)

            # 1. photograph
            pages = s.get("scan_pages") or []
            if not pages:
                hard.append(where + ("NO PHOTOGRAPH: scan_pages empty",))
                P["no_scan"] += 1
            for rel in pages:
                info = image_info(rel)
                entry_scans[rel] += 1
                if not info["exists"]:
                    hard.append(where + (f"NO PHOTOGRAPH: file missing {rel}",))
                    P["no_scan"] += 1
                    continue
                if info.get("error"):
                    hard.append(where + (f"photograph will not open: {rel} ({info['error']})",))
                elif info["bytes"] < 10_000:
                    hard.append(where + (f"photograph under 10 KB: {rel}",))
                elif Image is not None and max(info["w"], info["h"]) < 700:
                    warn.append(where + (f"photograph small ({info['w']}x{info['h']}): {rel}",))
                    P["small_scan"] += 1
            if len(pages) > 4:
                warn.append(where + (f"one section spread over {len(pages)} photographs (coarse mapping)",))
                P["coarse"] += 1

            # 2. original
            o = strip(s.get("original_text"))
            t = strip(s.get("text"))
            entry_chars += len(o)
            if len(o) < 2:
                hard.append(where + ("NO ORIGINAL TEXT",))
                P["no_orig"] += 1
            if len(t) < 2:
                hard.append(where + ("NO ENGLISH",))
                P["no_eng"] += 1
            if o and t and o == t:
                hard.append(where + ("original text is identical to the English",))
            if o:
                core = EDITORIAL.sub(" ", o)
                share, letters = script_share(core)
                if letters < 4:
                    hard.append(where + ("NO ORIGINAL TEXT: only an editorial marker",))
                    P["no_orig"] += 1
                want = LANG_SCRIPTS.get(code or "", None)
                if want and letters >= 8:
                    ok = sum(share.get(w, 0) for w in want)
                    if ok < 0.4:
                        top = max(share, key=share.get) if share else "?"
                        warn.append(where + (f"original is {ok:.0%} {'/'.join(want)} letters (mostly {top}); collection language {code}",))
                        P["wrong_script"] += 1
                if share.get("latin", 0) > 0.6:
                    r, n = english_ratio(core)
                    if n >= 15 and r > 0.30:
                        hard.append(where + (f"original reads as English ({r:.0%} common English words in {n})",))
                        P["orig_english"] += 1
            # 3. English
            if t:
                share, letters = script_share(t)
                r, n = english_ratio(t)
                if letters >= 8 and share.get("latin", 0) < 0.8:
                    warn.append(where + (f"English is only {share.get('latin', 0):.0%} Latin letters",))
                    P["eng_script"] += 1
                elif n >= 12 and r < 0.18:
                    warn.append(where + (f"English may not be English ({r:.0%} common words in {n})",))
                    P["eng_lowstop"] += 1
                if len(o) >= 200 and len(t) >= 1:
                    ratio = len(t) / len(o)
                    cjk = (code in ("lzh", "zh", "och"))
                    lo, hi = (0.8, 14) if cjk else (0.3, 4.5)
                    if ratio < lo or ratio > hi:
                        warn.append(where + (f"English is {ratio:.2f}x the original's length (possible misalignment)",))
                        P["len_ratio"] += 1
            # for the collection-wide check below: English length against the letters that survive
            surv = len(re.sub(r"[\s\.\[\]…\d#?!x]", "", o))
            elen = len(BRACKET.sub("", t))          # editorial brackets are not translation
            if surv > 0 and elen > 0:
                RATIOS[key].append((elen / surv, elen, where))
            # a verse marked as not in the manuscript must not carry English
            ov = dict(VERSE.findall(s.get("original_text") or ""))
            ev = dict(VERSE.findall(s.get("text") or ""))
            for lab, body in ov.items():
                b = strip(body)
                if EDITORIAL.fullmatch(b) or (b.startswith("[") and b.endswith("]") and EDITORIAL.search(b) and b.count("[") == 1):
                    eb = strip(ev.get(lab, ""))
                    if eb and not (eb.startswith("[") and eb.endswith("]")):
                        hard.append(where + (f"verse {lab} is marked as not in the manuscript but shows English",))
                        P["no_orig"] += 1
            # notes that admit a missing part
            note = strip(s.get("scan_note"))
            if note and ABSENT_WORDS.search(note):
                notes.append(where + (note[:260],))
                P["note_absent"] += 1
        # entry-level: too much text for the photographs given
        nscan = max(1, len(entry_scans))
        if entry_chars / nscan > 14000 and code not in ("lzh",):
            warn.append((key, slug, "", f"{entry_chars} characters of original across {nscan} photograph(s) ({entry_chars // nscan} per image)"))
            P["dense"] += 1
        # the strict rule must already be applied (scripts/strict_three_parts.py changes nothing)
        try:
            import copy, strict_three_parts as STP
            for c in STP.fix_entry(copy.deepcopy(d)):
                hard.append((key, slug, "", "strict rule not applied: " + c))
        except ImportError:
            pass
        v = d.get("verification") or {}
        for k in ("verses_not_shown_no_image", "verses_lost_in_manuscript", "verses_not_shown_no_owner_image",
                  "verses_not_shown_index_gap", "lines_not_published", "verses_not_in_manuscript",
                  "verses_absent_from_manuscript", "verses_absent_from_codex", "absent_in_manuscript"):
            if v.get(k):
                P["v_" + k] += 1
    return per, hard, warn, notes


BRACKET = re.compile(r"\[[^\[\]]{0,200}\]")
RATIOS = collections.defaultdict(list)   # collection -> [(English chars per surviving original char, English chars, where)]


def overrun_failures():
    """A passage whose English is over three times its collection's usual length against the surviving
    original says more than the photograph shows (a broken tablet beside the English of the whole)."""
    out = []
    for key, rows in RATIOS.items():
        if len(rows) < 3:
            continue
        med = statistics.median(r[0] for r in rows)
        for ratio, elen, where in rows:
            if elen >= 250 and ratio > 3.0 * med:
                out.append(where + (f"English runs {ratio / med:.1f}x past what survives of the original "
                                    f"(collection norm {med:.2f}): trim it or do not show the passage",))
    return out


def main():
    only = None
    out = None
    a = sys.argv[1:]
    if "--only" in a:
        only = a[a.index("--only") + 1]
    if "--json" in a:
        out = a[a.index("--json") + 1]
    per, hard, warn, notes = audit(only)
    hard += overrun_failures()
    tot = collections.Counter()
    for k, c in per.items():
        tot.update(c)
    print(f"entries {tot['entries']}  sections {tot['sections']}  collections {len(per)}")
    print(f"HARD FAILURES {len(hard)}   warnings {len(warn)}   sections whose note admits a missing part {len(notes)}")
    cols = ["no_scan", "no_orig", "no_eng", "wrong_script", "orig_english", "small_scan", "coarse", "dense",
            "eng_lowstop", "len_ratio", "note_absent"]
    print(f"{'collection':28}{'ent':>6}{'sec':>7}" + "".join(f"{c[:9]:>10}" for c in cols))
    for k in sorted(per):
        c = per[k]
        if any(c[x] for x in cols) or only:
            print(f"{k[:27]:28}{c['entries']:>6}{c['sections']:>7}" + "".join(f"{c[x]:>10}" for x in cols))
    if hard:
        print("\nHARD FAILURES (first 60):")
        for h in hard[:60]:
            print("  ", " | ".join(str(x) for x in h))
    if out:
        json.dump({"per": {k: dict(v) for k, v in per.items()}, "hard": hard, "warn": warn, "notes": notes},
                  open(out, "w"), ensure_ascii=False, indent=1)
        print("wrote", out)
    sys.exit(1 if hard else 0)


if __name__ == "__main__":
    main()
