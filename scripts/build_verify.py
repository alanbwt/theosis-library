#!/usr/bin/env python3
"""Timeline verify index: one small file per collection (site/data/verify/<key>.json) listing its texts in reading
order and the passage to open first. The timeline's verify panel loads this on click, then reads the passage itself
(photograph, original, English) straight from the text's library page, so every one of the 5,350 texts is one click away.
"""
import json, re, html
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
atlas = json.loads((SITE / "data/atlas.json").read_text())
featured = json.loads((ROOT / "data/featured.json").read_text())["featured"]
FEAT = {f["id"]: f.get("section") for f in featured}
# the passage each collection opens on, where a famous one beats the first in reading order
PREFER = {"sinaiticus": "verified-sinaiticus-john-1", "leningrad": "verified-leningrad-genesis-1",
          "vaticanus": "verified-vaticanus-john-1", "alexandrinus": "verified-alexandrinus-john-1"}
out_dir = SITE / "data/verify"; out_dir.mkdir(parents=True, exist_ok=True)
n = 0
for c in atlas["colls"]:
    k = c["k"]; page = SITE / (c["u"].lstrip("/") + ".html")
    if not page.exists(): page = SITE / c["u"].lstrip("/") / "index.html"
    h = page.read_text(encoding="utf-8")
    seen, texts = set(), []
    for m in re.finditer(r'<a[^>]+href="/library/([^"#?]+)"[^>]*>(.*?)</a>', h, re.S):
        slug, inner = m.group(1), m.group(2)
        t = re.search(r'class="vcard-t">(.*?)</div>', inner, re.S)
        title = html.unescape(re.sub(r"<[^>]+>", "", t.group(1) if t else inner)).strip()
        if slug in seen or not title or title.lower().startswith("start reading"): continue
        if not (SITE / "library" / f"{slug}.html").exists(): continue
        seen.add(slug); texts.append([slug, re.sub(r"\s+", " ", title)])
    if not texts: print("no texts", k); continue
    slugs = [s for s, _ in texts]
    start = PREFER.get(k) if PREFER.get(k) in slugs else next((s for s in slugs if s in FEAT), slugs[0])
    (out_dir / f"{k}.json").write_text(json.dumps({"k": k, "start": start, "sec": FEAT.get(start), "texts": texts}, ensure_ascii=False, separators=(",", ":")))
    n += 1
print(f"verify index: {n} collections")

# reading paths as passage sequences for the panel (tap a path card: step 1 opens at once, Next walks the path)
paths = json.loads((ROOT / "data/paths.json").read_text())["paths"]
slim = {p["slug"]: {"t": p["title"], "steps": [[st["id"], st.get("section"), st.get("heading", ""), st.get("meta", "")] for st in p["steps"]
        if (SITE / "library" / f"{st['id']}.html").exists()]} for p in paths}
(out_dir / "_paths.json").write_text(json.dumps(slim, ensure_ascii=False, separators=(",", ":")))
print(f"paths: {len(slim)} sequences, {sum(len(v['steps']) for v in slim.values())} steps")
