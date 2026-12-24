#!/usr/bin/env python3
"""build_coverage.py: the public coverage page, /coverage/.

data/canon.json lists the important texts of the ancient world from the first writing to the New Testament
and its first readers. For every one the page says plainly whether it is in the library, in part, being
added, not built yet, or cannot be shown under the three-part rule, and why.

A work counts as "in" only when the collection keys it names are released (present in the built catalogue),
so the page cannot claim more than the library holds. Run after build_index.py (it reads data/texts.json and
the collection registry); part of scripts/build_all.sh.
"""
import json
import sys
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from collections_lib import load_all  # noqa: E402

CANON = ROOT / "data" / "canon.json"
OUT = ROOT / "site" / "coverage" / "index.html"

LEGACY = {  # collections that predate the registry: key -> (entry-id prefix, page)
    "sinaiticus": "verified-sinaiticus-", "vaticanus": "verified-vaticanus-", "alexandrinus": "verified-alexandrinus-",
    "bezae": "verified-bezae-", "washingtonianus": "verified-washingtonianus-", "leningrad": "verified-leningrad-",
    "1qisaa": "verified-1qisaa-", "venetus": "verified-venetus-", "edda": "verified-edda-",
    "parisino-petropolitanus": "verified-parisino-petropolitanus-",
}

LABEL = {
    "in": ("In the library", "All three parts for every passage."),
    "part": ("In part", "What is here has all three parts; the note says what is missing."),
    "building": ("Being added", "Under construction now; it appears when every passage has all three parts."),
    "todo": ("Not built yet", "The three parts exist or probably exist; the work is in the queue."),
    "gap": ("Cannot be shown", "One of the three parts cannot be had: the note says which."),
}
ORDER = ["in", "part", "building", "todo", "gap"]


def released():
    """{collection key: number of published entries}, each entry counted under its longest matching prefix."""
    texts = json.loads((ROOT / "data" / "texts.json").read_text(encoding="utf-8"))["texts"]
    ids = [t["id"] for t in texts if t.get("status") == "published"]
    prefixes = {}
    for key, c in load_all().items():
        col = c.get("collection", c)
        prefixes[col.get("prefix") or f"verified-{key}-"] = key
    for key, prefix in LEGACY.items():
        prefixes.setdefault(prefix, key)
    out = {}
    for i in ids:
        best = max((p for p in prefixes if i.startswith(p)), key=len, default=None)
        if best:
            out[prefixes[best]] = out.get(prefixes[best], 0) + 1
    return out


def status_of(item, rel):
    keys = item.get("k") or []
    have = [k for k in keys if k in rel]
    if keys and len(have) == len(keys):
        return "part" if item.get("part") else "in"
    if have:
        return "part"
    if item.get("gap"):
        return "gap"
    if item.get("building"):
        return "building"
    return "todo"


def main():
    canon = json.loads(CANON.read_text(encoding="utf-8"))
    rel = released()
    unknown = sorted({k for sh in canon["shelves"] for it in sh["items"] for k in (it.get("k") or [])
                      if k not in rel and not (ROOT / "data" / "collections" / f"{k}.json").exists() and not it.get("building")})
    if unknown:
        print("coverage: canon.json names collection keys that do not exist: " + ", ".join(unknown))
        sys.exit(1)
    counts = dict.fromkeys(ORDER, 0)
    blocks = []
    for sh in canon["shelves"]:
        rows = []
        for it in sh["items"]:
            st = status_of(it, rel)
            counts[st] += 1
            keys = [k for k in (it.get("k") or []) if k in rel]
            title = e(it["t"])
            if keys:
                title = f'<a href="/collections/{e(keys[0])}">{title}</a>'
            more = "".join(f' <a class="cov-more" href="/collections/{e(k)}">+</a>' for k in keys[1:])
            n = sum(rel[k] for k in keys)
            held = f'<span class="cov-n">{n:,} {"entry" if n == 1 else "entries"}</span>' if n else ""
            note = {"in": it.get("part"), "part": it.get("part") or it.get("todo"), "building": it.get("todo"),
                    "todo": it.get("todo"), "gap": it.get("gap")}[st] or ""
            rows.append(
                f'<tr class="cov-{st}"><td class="cov-t">{title}{more}<span class="cov-d">{e(it.get("d", ""))}</span></td>'
                f'<td class="cov-s"><span class="cov-pill cov-pill--{st}">{LABEL[st][0]}</span>{held}</td>'
                f'<td class="cov-note">{e(note)}</td></tr>')
        blocks.append(f'<section class="cov-shelf" id="{e(sh["id"])}"><h2>{e(sh["shelf"])}</h2>'
                      + (f'<p class="cov-blurb">{e(sh["blurb"])}</p>' if sh.get("blurb") else "")
                      + '<div class="cov-scroll"><table class="cov-table"><thead><tr><th>Work</th><th>Status</th><th>What is here, or why not</th></tr></thead><tbody>'
                      + "\n".join(rows) + "</tbody></table></div></section>")
    total = sum(counts.values())
    key = "".join(f'<li><span class="cov-pill cov-pill--{s}">{LABEL[s][0]}</span> <strong>{counts[s]}</strong> {e(LABEL[s][1])}</li>' for s in ORDER)
    jump = " · ".join(f'<a href="#{e(sh["id"])}">{e(sh["shelf"])}</a>' for sh in canon["shelves"])
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Coverage: what is in the library and what is not | Theosis Library</title>
  <meta name="description" content="{total} important texts of the ancient world, from the first writing to the New Testament: which are in the library with photograph, original and English, which are not, and why.">
  <link rel="canonical" href="https://theosislibrary.com/coverage/">
  <link rel="stylesheet" href="/css/style.css">
</head>
<body>
  <header class="site-header">
    <div class="container--wide">
      <div class="site-title"><a href="/">Theosis Library</a></div>
      <nav class="site-nav"><a href="/">Home</a><a href="/library/">Library</a></nav>
    </div>
  </header>
  <main id="main">
    <div class="container container--compare">
      <nav class="reading-breadcrumb" aria-label="Breadcrumb"><a href="/library/">Library</a><span class="reading-breadcrumb-sep">›</span><span class="reading-breadcrumb-current">Coverage</span></nav>
      <h1>Coverage</h1>
      <p class="coll-desc">{e(canon["intro"])}</p>
      <ul class="cov-key">{key}</ul>
      <p class="cov-jump">{jump}</p>
      {"".join(blocks)}
      <p class="cov-foot">{e(canon["foot"])} Write to <a href="mailto:contact@theosislibrary.com">contact@theosislibrary.com</a>.</p>
    </div>
  </main>
  <footer class="site-footer"><div class="container"></div></footer>
</body>
</html>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    print(f"coverage: {total} works: " + ", ".join(f"{counts[s]} {LABEL[s][0].lower()}" for s in ORDER))


if __name__ == "__main__":
    main()
