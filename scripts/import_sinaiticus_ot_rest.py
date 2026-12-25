#!/usr/bin/env python3
"""
import_sinaiticus_ot_rest.py - the Old Testament chapters of Codex Sinaiticus that the library did not
have yet, each with all three parts: the photograph of the folio, the Codex Sinaiticus Project (CSP)
transcription of the Greek, and Brenton's English of the same Septuagint verses.

What it adds
------------
Every chapter of the books in TARGETS for which the CSP transcription has text in the first hand and
the library has no entry: Genesis 21-24, Numbers 5-7, 16-20, 23-26, 1 Chronicles 9-19, 2 Esdras 9-23,
Esther, Jeremiah 11-52, Lamentations 1-2, Joel 4, Jonah 2, Zechariah 2, the psalms not yet in the
library, Proverbs 31 and Job 17, 40, 41. A verse that an existing entry already shows (Jonah 2:1 stands
at the end of the Jonah 1 entry, Zechariah 2:1-4 at the end of Zechariah 1) is not repeated.

Where each part comes from
--------------------------
Greek: the first-hand text of each verse in the CSP transcription, TEI XML v1.95, through the index
that scripts/qc2_sinaiticus_folios.py builds (data/sources/qc-sinaiticus-venetus/). Verses stand in the
order of the codex. A verse that the codex has only in a corrector's hand is not shown.

Photographs: one file per folio side in site/assets/scans/sinaiticus-folios/. A folio side that already
has a file is reused. For one that has none the script asks codexsinaiticus.org first (the tile handler
of scripts/import_verified.py, as the earlier pipeline does). If that site does not answer, it takes the
same CSP photograph from the public copy at github.com/0x53616D75656C/Codex-Sinaiticus
(images/uncompressed/NNN.jpg), the fallback scripts/qc2_sinaiticus_folios.py already uses. That copy is
numbered in the page order of the transcription, starting at 000. The script does not rely on the number
alone: before it takes a file it downloads the copy's file for the nearest folio side before and after
that the library already holds, and compares each with the library's own image of that side. Only if
both are the same photograph (correlation of the reduced images 0.985 or more; a neighbouring leaf gives
0.96 or less) are the files between them taken, in order. At the front of the codex, where no earlier
side is held, the fixed start of the numbering takes the place of the first comparison. Every file,
the copy's file name and the comparison figures are written to data/sources/sinaiticus-ot/image_log.json.
Files are saved as JPEG, long side at most 2,000 px, quality 82. Requests are spaced by a pause; a
refusal (HTTP 401, 403, 429) stops the run at once; when the host says it is busy (HTTP 5xx) the script
waits and tries again, three times at most, then stops. A stopped run can simply be started again.
The copy is an ordinary public git repository, so its files can also be had with one request instead of
many: a shallow clone without blobs and a sparse checkout of images/uncompressed (git clone --depth 1
--filter=blob:none --no-checkout, then git sparse-checkout). --copy-dir DIR tells the script to read the
copy's files (NNN.jpg) from such a directory and not to go to the network at all; the comparison with
the library's own images is made in the same way. No more than MAX_NEW_IMAGES files are ever created.

Image ids (the Q.._.._X000 part of a file name) of folio sides not yet in the library are derived from
the ids already known, by the place of the side among the sides of the same holding (British Library B,
Leipzig L, St Petersburg P, Sinai C); two known ids must agree, or one where only one exists. Leipzig
numbers its leaves, so both sides of a leaf carry one number. The derived ids are listed in
data/sources/sinaiticus-ot/folio_ids.json.

English: scripts/sinaiticus_lxx_english.py pairs and writes it (rebuild), so the rules are the same as
for every other Sinaiticus Old Testament entry and that script's --check covers these entries too.

An entry is written only when every folio side it needs has a photograph. Entries made here carry
verification.imported_by; the script rewrites only those and never touches an entry it did not make.

Where it runs in the build chain: before scripts/sinaiticus_lxx_english.py (which then finds nothing to
change), that is before sync_legacy_rows.py and strict_three_parts.py. The new entries need catalogue
rows: data/sources/sinaiticus-ot/new_entries.json lists them (see docs/collections/sinaiticus-ot.md).

Usage (from the repo root):
  python3 scripts/import_sinaiticus_ot_rest.py             # fetch what is missing, write the entries
  python3 scripts/import_sinaiticus_ot_rest.py --check     # report only; exit 1 if anything would change
  python3 scripts/import_sinaiticus_ot_rest.py --no-fetch  # write only entries whose photographs exist
  python3 scripts/import_sinaiticus_ot_rest.py --copy-dir DIR   # take the copy's files from a local checkout
  python3 scripts/import_sinaiticus_ot_rest.py jer lam     # only these books
Re-runnable and idempotent.
"""
import collections
import importlib.util
import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sinaiticus_lxx_english as S  # noqa: E402


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


Q = _load("qc2_sinaiticus_folios")
Q.BOOK_NAMES.update({1: "Genesis", 2: "Leviticus", 3: "Numbers", 4: "Deuteronomy", 5: "Joshua", 6: "Judges",
                     7: "1 Chronicles", 70: "1 Chronicles", 8: "2 Esdras", 9: "Esther", 16: "Lamentations"})

ME = "scripts/import_sinaiticus_ot_rest.py"
DATE = "2026-12-24"
FOLIOS = S.ROOT / "site" / "assets" / "scans" / "sinaiticus-folios"
LOG = S.WORK / "image_log.json"
IDS_OUT = S.WORK / "folio_ids.json"
ROWS_OUT = S.WORK / "new_entries.json"
MAX_NEW_IMAGES = 200
UA = "TheosisLibrary/1.0 (non-commercial research; +https://theosislibrary.com)"
PAUSE = 3.0
SAME_PHOTO = 0.985

# book -> verses per section (the size the existing entries of the book, or of its kind, mostly use)
TARGETS = collections.OrderedDict([
    ("gen", 8), ("num", 8), ("1chr", 8), ("2esd", 8), ("esth", 8), ("jer", 8), ("lam", 8), ("joel", 8),
    ("jonah", 5), ("zech", 8), ("ps", 5), ("prov", 8), ("job", 8)])
REF_NAME = {"2esd": "2 Esdras"}
# Verses of the codex that no public-domain English at hand renders: Brenton follows a Greek text without them.
# Nothing is shown without all three parts, so both columns carry the same bracketed marker.
NO_ENGLISH = {("2esd", 17, "68"): "horses and mules", ("2esd", 17, "69a"): "camels"}
HOLDING = {"B": "BL", "L": "LUL", "P": "NLR", "C": "SC"}
SURVIVAL = {"gen", "num", "1chr", "2esd", "lam"}

LINE_FILLERS = ("<p><strong>Line fillers:</strong> the sign &gt; in the Greek is a mark the Codex Sinaiticus Project "
                "transcribes as a diple: a small wedge the scribe wrote at the end of a line, usually to fill out a "
                "short line. It is not part of the text. Line breaks are not shown here, so where a word runs over a "
                "line end the mark can stand inside the word (for example ζητει&gt;τε, where the line ends after "
                "ζητει).</p>")
IMAGE_NOTE = ("Folio photographs by the Codex Sinaiticus Project. Files for folio sides that the library did not "
              "hold were taken from the copy of the Project's photographs at "
              "github.com/0x53616D75656C/Codex-Sinaiticus (images/uncompressed), because codexsinaiticus.org did "
              "not answer; each was identified by its place in the page order of the transcription, and that "
              "order was checked by comparing the copy with folio sides the library already held "
              "(data/sources/sinaiticus-ot/image_log.json).")


# --------------------------------------------------------------------------------------------------
# Folio sides, image ids, files
# --------------------------------------------------------------------------------------------------
class Folios:
    def __init__(self, idx, copy_dir=None):
        self.idx = idx
        self.copy_dir = Path(copy_dir) if copy_dir else None
        self.pages = [p["id"] for p in idx["pages"]]
        self.order = {p: i for i, p in enumerate(self.pages)}
        self.src = {p["id"]: p["source"] for p in idx["pages"]}
        self.fnum = {p["id"]: p["folionum"].strip().rstrip("b") for p in idx["pages"]}
        self.ids, self.cache = Q.known_csp_ids()
        self.ids.update({k: v for k, v in Q.EXTRA_IDS.items() if k not in self.ids})
        self.known = dict(self.ids)
        self.log = json.loads(LOG.read_text()) if LOG.exists() else {"files": {}, "anchors": {}}
        self.files = {}
        for fid, names in Q.files_by_fid().items():
            mine = [n for n in names if n in self.log["files"]]
            self.files[Q.pid_of(fid)] = sorted(names, key=lambda n: (n in mine, n))[0]
        self.derived = {}
        self.planned = {}

    def _holding(self, letter):
        tag = HOLDING[letter]
        return [p for p in self.pages if tag in self.src[p]]

    def fid(self, pid):
        """CSP image id of a folio side: known, or derived from the known ids of the same holding."""
        if pid in self.ids:
            return self.ids[pid]
        q, rest = pid[1:].split("-")
        src = self.src[pid]
        letter = next((L for L, tag in HOLDING.items() if tag in src), None)
        if letter is None:
            return None
        plist = self._holding(letter)
        pos = plist.index(pid)
        if letter == "L":
            n = pos // 2 + 1
            for p in plist:                               # every known Leipzig id must fit the leaf count
                if p in self.known:
                    m = re.match(r".*_L(\d+)$", self.known[p])
                    if m and int(m.group(1)) != plist.index(p) // 2 + 1:
                        return None
            how = "Leipzig leaf number = place of the leaf among the Leipzig leaves; agrees with every known Leipzig id"
        else:
            cands, used = set(), []
            for rng in (range(pos - 1, -1, -1), range(pos + 1, len(plist))):
                for k in rng:
                    m = re.match(rf".*_{letter}(\d+)$", self.known.get(plist[k], ""))
                    if m:
                        cands.add(int(m.group(1)) + pos - k)
                        used.append(self.known[plist[k]])
                        break
            if len(cands) != 1 or min(cands) < 1:
                return None
            n = cands.pop()
            how = f"place among the {HOLDING[letter]} folio sides, counted from {' and '.join(used)}"
            fn = self.fnum.get(pid, "")
            if letter == "B" and fn.isdigit():        # British Library: image number = 2 x folio + 7 (recto)
                if n != 2 * int(fn) + 7 + (rest[-1] == "v"):
                    return None
                how += f"; agrees with the folio number ({fn}{rest[-1]})"
        fid = f"Q{q}_{rest}_{letter}{n:03d}"
        self.ids[pid] = fid
        self.derived[pid] = {"id": fid, "how": how}
        return fid

    def file(self, pid, book, ch):
        """File name for a folio side: the one on disk, or the name a new file will get."""
        if pid in self.files:
            return self.files[pid]
        if pid not in self.planned:
            fid = self.fid(pid)
            if not fid:
                return None
            self.planned[pid] = f"{book}-{ch}-{fid}.jpg"
        return self.planned[pid]

    # ---- fetching
    def _get(self, url):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = r.read()
                time.sleep(PAUSE)
                return data
            except urllib.error.HTTPError as e:
                if e.code in (401, 403, 429):
                    raise SystemExit(f"the image host refuses automated access (HTTP {e.code}): stopping")
                if e.code < 500 or attempt == 3:
                    raise SystemExit(f"the image host answered HTTP {e.code} for {url.rsplit('/', 1)[-1]}: stopping")
                time.sleep(45 * (attempt + 1))        # the host is busy (5xx): wait longer, then one more try
            except (urllib.error.URLError, TimeoutError) as e:
                if attempt == 3:
                    raise SystemExit(f"the image host did not answer ({e}): stopping")
                time.sleep(45 * (attempt + 1))

    @staticmethod
    def _sig(im, n=48):
        from PIL import Image
        px = list(im.convert("L").resize((n, n), Image.BILINEAR).tobytes())
        m = sum(px) / len(px)
        sd = (sum((p - m) ** 2 for p in px) / len(px)) ** 0.5 or 1.0
        return [(p - m) / sd for p in px]

    def _copy(self, k):
        """The copy's file for page number k: from the local checkout if one was given, else from the host."""
        if self.copy_dir:
            f = self.copy_dir / f"{k:03d}.jpg"
            if not f.exists():
                raise SystemExit(f"{f} is not in the local checkout of the copy")
            return f.read_bytes()
        return self._get(Q.MIRROR_URL.format(f"{k:03d}.jpg"))

    def _anchor_ok(self, pid):
        """Is the copy's file with this side's page number the same photograph as the library's image?"""
        from PIL import Image
        k = str(self.order[pid])
        if k not in self.log["anchors"]:
            raw = self._copy(int(k))
            a, b = self._sig(Image.open(FOLIOS / self.files[pid])), self._sig(Image.open(io.BytesIO(raw)))
            c = sum(x * y for x, y in zip(a, b)) / len(a)
            self.log["anchors"][k] = {"page": pid, "library_file": self.files[pid], "copy_file": f"{int(k):03d}.jpg",
                                      "correlation": round(c, 4)}
            self._save_log()
        return self.log["anchors"][k]["correlation"] >= SAME_PHOTO

    def _save_log(self):
        S.WORK.mkdir(parents=True, exist_ok=True)
        LOG.write_text(json.dumps(self.log, indent=1, ensure_ascii=False))

    def fetch(self, pid):
        """Make the planned file for one folio side. -> True if the file exists afterwards."""
        from PIL import Image
        name = self.planned[pid]
        dest = FOLIOS / name
        if dest.exists():
            self.files[pid] = name
            return True
        if len(self.log["files"]) >= MAX_NEW_IMAGES:
            print(f"  image budget of {MAX_NEW_IMAGES} files used up: {name} not fetched")
            return False
        k = self.order[pid]
        held = [p for p in self.pages if p in self.files and self.files[p] not in self.log["files"]]
        before = max((p for p in held if self.order[p] < k), key=self.order.get, default=None)
        after = min((p for p in held if self.order[p] > k), key=self.order.get, default=None)
        im, src = None, None
        if not self.copy_dir and self._csp_up():
            iv = _load("import_verified")
            tmp = S.WORK / "tmp-folio.jpg"
            iv.csp_download_folio(self.ids[pid], zoom=4, dest_path=tmp)
            im, src = Image.open(tmp).convert("RGB"), "codexsinaiticus.org tiles, zoom 4"
            im.load()
            tmp.unlink()
            time.sleep(PAUSE)
        else:
            if after is None or not self._anchor_ok(after) or (before is not None and not self._anchor_ok(before)):
                print(f"  {name}: the page order of the copy could not be confirmed here; not fetched")
                return False
            im = Image.open(io.BytesIO(self._copy(k))).convert("RGB")
            src = f"copy of the CSP photograph, images/uncompressed/{k:03d}.jpg"
        if max(im.size) > 2000:
            im.thumbnail((2000, 2000), Image.LANCZOS)
        im.save(dest, "JPEG", quality=82, optimize=True)
        self.log["files"][name] = {"page": pid, "id": self.ids[pid], "from": src, "size": list(im.size),
                                   "checked_against": [p for p in (before, after) if p], "date": DATE}
        self._save_log()
        self.files[pid] = name
        return True

    _up = None

    def _csp_up(self):
        if Folios._up is None:
            Folios._up = Q.csp_reachable()
            print("  codexsinaiticus.org " + ("answers: using it" if Folios._up else "does not answer: using the copy"))
        return Folios._up


# --------------------------------------------------------------------------------------------------
# Chapters to add
# --------------------------------------------------------------------------------------------------
def shown_numbers(book):
    """{(chapter, number)} of the Greek verses that entries not made here already show."""
    out = set()
    for p in S.entry_files(book):
        d = json.loads(p.read_text(encoding="utf-8"))
        if d.get("verification", {}).get("imported_by") == ME:
            continue
        ch = int(p.stem.rsplit("-", 1)[1])
        for sec in d["translation"]:
            for lab, c, n, suf, body in S.greek_verses(sec, ch):
                if S.plain(body):
                    out.add((c, n))
    return out


def new_chapters(book, idx):
    """{chapter: [(label, text)]} in the order of the codex: first-hand verses no entry shows yet."""
    csp = S.BOOKS[book][0]
    have = shown_numbers(book)
    foreign = {int(p.stem.rsplit("-", 1)[1]) for p in S.entry_files(book)
               if json.loads(p.read_text(encoding="utf-8")).get("verification", {}).get("imported_by") != ME}
    out = collections.OrderedDict()
    for k, v in idx["verses"].items():
        b, c, lab = k.split("|")
        if int(b) != csp or not v["text"].strip():
            continue
        c = int(c)
        if (c, S._num(lab)) in have or c in foreign:
            continue
        out.setdefault(c, []).append((lab, v["text"].strip()))
    return collections.OrderedDict(sorted(out.items()))


def chunks(verses, size):
    """Sections of `size` verses in codex order; a new section starts where the numbers step back."""
    runs, run = [], []
    for item in verses:
        if run and S._num(item[0]) < S._num(run[-1][0]):
            runs.append(run)
            run = []
        run.append(item)
    if run:
        runs.append(run)
    out = []
    for run in runs:
        parts = [run[i:i + size] for i in range(0, len(run), size)]
        if len(parts) > 1 and len(parts[-1]) <= 2:
            parts[-2:] = [parts[-2] + parts[-1]]
        out += [(p, i == 0 and run is not runs[0]) for i, p in enumerate(parts)]
    return out


def survival(book, idx):
    csp = S.BOOKS[book][0]
    keys = [(int(k.split("|")[1]), k.split("|")[2]) for k, v in idx["verses"].items()
            if int(k.split("|")[0]) == csp and v["text"].strip()]
    chs = sorted({c for c, _ in keys})
    first, last = keys[0], keys[-1]
    title = REF_NAME.get(book, S.BOOKS[book][1])
    t = (f"Of {title}, Codex Sinaiticus as it survives has text only in chapter{'s' if len(chs) > 1 else ''} "
         f"{S.fmt_runs(chs)}, from {first[0]}:{first[1]} to {last[0]}:{last[1]}.")
    if book == "1chr":
        t += (" It stands in the codex inside 2 Esdras: the scribe wrote 1 Chronicles 9:27-19:17 and went "
              "straight on with 2 Esdras 9:9.")
    if book == "2esd":
        t += " In the codex it follows 1 Chronicles 19:17 without a break."
    return f"<p><strong>Survival:</strong> {t}</p>"


def build(book, ch, verses, F, idx):
    """-> (entry dict, [folio sides it needs]) or (None, reason)."""
    csp, title, kind, _ = S.BOOKS[book]
    ref = REF_NAME.get(book, title)
    secs, all_pids, greek_has_filler = [], [], False
    for part, stepped_back in chunks(verses, TARGETS[book]):
        labs = [l for l, _ in part]
        name = f"{ch}.{labs[0]}-{labs[-1]}" if len(labs) > 1 else f"{ch}.{labs[0]}"
        vs = [(csp, ch, l) for l in labs]
        pids, absent = Q.pages_for(idx, vs)
        if not pids or absent:
            return None, f"no page data for {name}"
        files, spans = [], []
        for pid in pids:
            f = F.file(pid, book, ch)
            if not f:
                return None, f"no image id for {pid}"
            files.append(f"sinaiticus-folios/{f}")
            spans.append(Q.page_span_note(idx, pid, F.ids.get(pid) or Q.FID_RE.search(f).group(1), vs,
                                          with_verses=len(pids) > 1))
            if pid not in all_pids:
                all_pids.append(pid)
        note = "; ".join(spans) + f". Page, column and line from the {Q.XML_NOTE_MARK}."
        if stepped_back:
            prev = secs[-1]["_last"]
            note += (f" Order: in the codex verse{'s' if len(labs) > 1 else ''} {S.label_runs(labs)} "
                     f"follow{'' if len(labs) > 1 else 's'} verse {prev}.")
        part = [(l, f"[verse {l}, the count of the {NO_ENGLISH[(book, ch, l)]}, is in the codex but not in Brenton's "
                    f"English, and is not shown]" if (book, ch, l) in NO_ENGLISH else t) for l, t in part]
        text = " ".join(f"<sup>{l}</sup>{t}" for l, t in part)
        greek_has_filler = greek_has_filler or ">" in text
        secs.append({"section": name, "original_ref": f"{ref} {ch}:{name.split('.', 1)[1]}", "original_text": text,
                     "text": "", "scan_pages": files, "scan_note": note, "_last": labs[-1]})
    for s in secs:
        del s["_last"]
    all_pids.sort(key=F.order.get)
    fids = [F.ids.get(p) or Q.FID_RE.search(F.file(p, book, ch)).group(1) for p in all_pids]
    paths = [f"sinaiticus-folios/{F.file(p, book, ch)}" for p in all_pids]
    labels = ", ".join(Q.folio_label(idx, p) for p in all_pids)
    tid = f"verified-sinaiticus-{book}-{ch}"
    if book == "ps":
        _, pretty = S.hebrew_psalm(ch)
        head = f"Psalm {ch} in the Septuagint numbering" + (f" ({pretty} in the Hebrew numbering)." if pretty else ".")
        ttl = f"Psalm {ch}"
    elif book == "2esd":
        own = f"Ezra {ch}" if ch <= 10 else f"Nehemiah {ch - 10}"
        head, ttl = f"2 Esdras chapter {ch} ({own}).", f"2 Esdras, Chapter {ch} ({own})"
    else:
        head, ttl = f"{title} chapter {ch}.", f"{title}, Chapter {ch}"
    desc = (f"{head} Both the manuscript page scan AND the Greek text are taken directly from Codex Sinaiticus "
            f"(4th century AD) via the Codex Sinaiticus Project (codexsinaiticus.org). The Greek transcription "
            f"preserves the actual uncial forms, lunate sigma, nomina sacra abbreviations, and lectional marks of "
            f"the manuscript. Folio sides: {labels}. {S.BRENTON_FIELDS['desc']}")
    intro = ("<p>This entry meets the strict three-criteria standard of the Theosis Library, with the manuscript "
             "text drawn directly from the same source as the scan:</p><ol><li><strong>Manuscript scan:</strong> "
             "The actual folio of Codex Sinaiticus containing this passage, photographed by the Codex Sinaiticus "
             f"Project (codexsinaiticus.org). Folio sides: {labels}.</li><li><strong>Original text:</strong> The "
             "verbatim transcription of the Sinaiticus manuscript from the Codex Sinaiticus Project, preserving "
             "uncial forms, lunate sigma, nomina sacra as the scribe contracted them (e.g. θϲ = θεός, κϲ = "
             "κύριος; the overline is not reproduced), and scribal marks. Only what the first hand wrote is "
             "given; a verse added by a later corrector is left out.</li>"
             + S.BRENTON_FIELDS["li"] + "</ol>" + (LINE_FILLERS if greek_has_filler else "")
             + (survival(book, idx) if book in SURVIVAL else ""))
    ver = collections.OrderedDict([
        ("scan_source", "Codex Sinaiticus Project (codexsinaiticus.org)"),
        ("scan_license", "CC BY-NC-SA 3.0 (academic/scholarly use)"),
        ("scan_folio_id", fids[0]), ("scan_local_path", paths[0]),
        ("csp_book_number", csp),
        ("original_text_source", "Codex Sinaiticus Project transcription, TEI XML v1.95 (codexsinaiticus.org; "
                                 "github.com/itsee-birmingham/codex-sinaiticus)"),
        ("original_text_license", "CC BY-NC-SA 3.0"), ("primary_greek", "csp_transcription"),
        ("translation_source", "L. C. L. Brenton, The Septuagint Version of the Old Testament (1844; 1851 edition), "
                               "eBible.org eng-Brenton USFM, https://ebible.org/details.php?id=eng-Brenton"),
        ("translation_license", "public domain (published 1851)"),
        ("verified_date", DATE), ("scan_local_paths", paths), ("scan_folio_ids", fids),
        ("scan_folio_ranges", [f"{fid} ({Q.folio_label(idx, p)}): {Q.page_range_text(idx, p)}"
                               for fid, p in zip(fids, all_pids)]),
        ("section_folios_verified", True), ("section_folios_source", "csp_xml_v1.95"),
        ("section_folios_note", Q.MAPPING_NOTE), ("section_folios_checked_date", DATE),
        ("versification_fixed", True)])
    if book == "ps":
        ver["lxx_psalm_numbering_fixed"] = True
    ver["imported_by"] = ME
    if any(F.log["files"].get(F.file(p, book, ch), {}).get("from", "copy").startswith("copy") for p in all_pids
           if F.file(p, book, ch) in F.log["files"] or p in F.planned):
        ver["scan_image_note"] = IMAGE_NOTE
    d = collections.OrderedDict([
        ("id", tid), ("title", ttl), ("slug", tid), ("language", S.BRENTON_FIELDS["language"]),
        ("source", S.BRENTON_FIELDS["source"]), ("description", desc), ("introduction", intro),
        ("translation", secs), ("translator_notes", []), ("verification", ver)])
    return d, all_pids


# --------------------------------------------------------------------------------------------------
def main():
    args = sys.argv[1:]
    check, no_fetch = "--check" in args, "--no-fetch" in args
    copy_dir = args[args.index("--copy-dir") + 1] if "--copy-dir" in args else None
    books = [a for a in args if not a.startswith("--") and a != copy_dir] or list(TARGETS)
    idx = S.xml_index()
    F = Folios(idx, copy_dir)
    todo, rows, totals = 0, [], collections.Counter()
    skipped = []
    for book in books:
        st = collections.Counter()
        for ch, verses in new_chapters(book, idx).items():
            d, pids = build(book, ch, verses, F, idx)
            if d is None:
                skipped.append(f"{book} {ch}: {pids}")
                continue
            try:
                new, stats = S.rebuild(book, ch, json.loads(json.dumps(d, ensure_ascii=False)))
            except SystemExit as e:
                skipped.append(f"{book} {ch}: pairing stopped: {e}")
                st["chapters stopped by the pairing"] += 1
                todo += 1
                continue
            if any(not S.plain(s["text"]) for s in new["translation"]):
                skipped.append(f"{book} {ch}: a section would have no English")
                st["chapters stopped by the pairing"] += 1
                todo += 1
                continue
            need = [p for p in pids if p not in F.files]
            if need and not check and not no_fetch:
                for p in need:
                    F.fetch(p)
                need = [p for p in pids if p not in F.files]
            if need:
                st["chapters waiting for a photograph"] += 1
                st["markers (waiting)"] += stats["markers"]
                skipped.append(f"{book} {ch}: no photograph yet of {', '.join(need)}")
                if check:
                    todo += 1
                continue
            path = S.PUB / f"{new['id']}.json"
            out = S.dump(new)
            if not path.exists() or path.read_text(encoding="utf-8") != out:
                st["entries written" if not check else "entries that would be written"] += 1
                todo += 1
                if not check:
                    path.write_text(out, encoding="utf-8")
            st["chapters"] += 1
            st["sections"] += len(new["translation"])
            st["verses"] += len(verses)
            st["markers"] += stats["markers"]
            st["left out"] += stats["omitted"]
            st["renumbered"] += stats["renumbered"]
            rows.append({"id": new["id"], "title": new["title"], "book": book, "chapter": ch,
                         "language": new["language"], "source": new["source"], "description": new["description"],
                         "slug": new["id"], "scans": {"pages": [
                             {"file": p, "caption": f"Codex Sinaiticus {Q.folio_label(idx, Q.pid_of(Q.FID_RE.search(p).group(1)))}"}
                             for p in new["verification"]["scan_local_paths"]]}})
        totals.update(st)
        print(f"{book:6} " + "  ".join(f"{k} {v}" for k, v in st.items() if v))
    planned_missing = [n for p, n in F.planned.items() if p not in F.files]
    if not check:
        S.WORK.mkdir(parents=True, exist_ok=True)
        if set(books) == set(TARGETS):
            ROWS_OUT.write_text(json.dumps(rows, indent=1, ensure_ascii=False))
        if F.derived:
            old = json.loads(IDS_OUT.read_text()) if IDS_OUT.exists() else {}
            old.update(F.derived)
            IDS_OUT.write_text(json.dumps(old, indent=1, ensure_ascii=False))
    if not check:
        (S.WORK / "import_skipped.txt").write_text("\n".join(skipped) + ("\n" if skipped else ""))
    else:
        for line in skipped:
            if "no photograph yet" not in line:
                print("  " + line[:300])
    print(f"import_sinaiticus_ot_rest: {totals['chapters']} chapters, {totals['sections']} sections, "
          f"{totals['verses']} Greek verses; new image files made by this script so far: {len(F.log['files'])}; "
          f"not added: {len(skipped)} (data/sources/sinaiticus-ot/import_skipped.txt); "
          f"{todo} change(s) {'would be made (check only)' if check else 'made'}")
    if check and todo:
        sys.exit(1)


if __name__ == "__main__":
    main()
