#!/usr/bin/env python3
"""Hero glyph art (Round 5): tone-mapped greyscale plates for js/particle-hero.js.

Each artwork is cropped to its frame (desktop and phone shapes), tone-mapped for glyph rendering (local contrast,
deep blacks, sharpened detail) and saved as a small greyscale WebP. The browser samples it into a grid of tens of
thousands of letters in the artwork's own script. Order is the library's: oldest first.
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "site" / "assets"
OUT = A / "glyph"; OUT.mkdir(exist_ok=True)
# file names in assets/ predate this list and do not all match their paintings; the titles here are the paintings.
ART = [
    {"eq": 0.55, "gamma": 1.45, "id": "gilgamesh", "src": "gilgamesh-statue.jpg", "title": "Gilgamesh", "note": "Relief from the palace of Sargon II, Khorsabad, 8th century BCE",
     "script": "cuneiform", "word": "cuneiform signs", "d": (0.72, 0.5, 0.05), "m": (0.62, 0.5, 0.04)},
    {"eq": 0.6, "gamma": 1.55, "id": "moses", "src": "christ-bloch.jpg", "title": "Moses with the tablets of the Law", "note": "Exodus 34",
     "script": "hebrew", "word": "Hebrew letters", "d": (0.86, 0.5, 0.1), "m": (0.68, 0.5, 0.12)},
    {"eq": 0.35, "gamma": 1.25, "id": "leviathan", "src": "dore-leviathan.png", "title": "The Destruction of Leviathan", "note": "Gustave Doré, 1865, after Isaiah 27",
     "script": "hebrew", "word": "Hebrew letters", "d": (0.9, 0.5, 0.45), "m": (0.66, 0.42, 0.5)},
    {"eq": 0.4, "gamma": 1.35, "id": "socrates", "src": "augustine-botticelli.jpg", "title": "The Death of Socrates", "note": "Jacques-Louis David, 1787, after Plato's Phaedo",
     "script": "greek", "word": "Greek letters", "d": (1.62, 0.5, 0.5), "m": (0.86, 0.62, 0.55)},
    {"eq": 0.15, "gamma": 1.15, "id": "christ", "src": "moses-tablets.jpg", "title": "Christ", "note": "Nineteenth-century portrait, after the Gospels",
     "script": "greek", "word": "Greek uncials", "d": (0.82, 0.5, 0.16), "m": (0.7, 0.5, 0.16)},
    {"eq": 0.5, "gamma": 1.3, "id": "paul", "src": "rembrandt-paul.jpg", "title": "The Apostle Paul", "note": "Rembrandt workshop, 17th century",
     "script": "greek", "word": "Greek uncials", "d": (0.95, 0.5, 0.35), "m": (0.72, 0.4, 0.3)},
    {"eq": 0.45, "gamma": 1.4, "id": "augustine", "src": "socrates-death.jpg", "title": "Saint Augustine in his study", "note": "Sandro Botticelli, c. 1495",
     "script": "latin", "word": "Latin capitals", "d": (0.74, 0.5, 0.45), "m": (0.64, 0.5, 0.5)},
]


def plate(im, aspect, fx, fy, height, eq=0.3, gamma=1.2):
    w, h = im.size
    if w / h > aspect:
        nw = int(h * aspect); left = int((w - nw) * fx); im = im.crop((left, 0, left + nw, h))
    else:
        nh = int(w / aspect); top = int((h - nh) * fy); im = im.crop((0, top, w, top + nh))
    im = im.resize((round(height * aspect), height), Image.LANCZOS)
    sharp = im.filter(ImageFilter.UnsharpMask(radius=2, percent=120, threshold=2))
    a = np.asarray(sharp, dtype=np.float32) / 255
    a = (1 - eq) * a + eq * np.asarray(ImageOps.equalize(sharp), dtype=np.float32) / 255   # lift flat, low-contrast paintings
    blur = np.asarray(im.filter(ImageFilter.GaussianBlur(radius=height / 45)), dtype=np.float32) / 255
    a = np.clip(a + 0.6 * (a - blur), 0, 1)                         # local contrast so forms hold inside dark paintings
    lo, hi = np.percentile(a, 1.2), np.percentile(a, 99.4)
    a = np.clip((a - lo) / max(hi - lo, 1e-3), 0, 1) ** gamma        # deep blacks: glyphs glow out of the dark
    return Image.fromarray((a * 255).astype(np.uint8), "L")


meta = []
for x in ART:
    im = ImageOps.exif_transpose(Image.open(A / x["src"])).convert("L")
    for k, H in (("d", 560), ("m", 400)):
        asp, fx, fy = x[k]
        plate(im, asp, fx, fy, H, x.get("eq", 0.3), x.get("gamma", 1.2)).save(OUT / f"{x['id']}-{k}.webp", "WEBP", quality=72, method=6)
    meta.append({"id": x["id"], "title": x["title"], "note": x["note"], "script": x["script"], "word": x["word"], "ad": x["d"][0], "am": x["m"][0]})
(ROOT / "site" / "data" / "glyph-art.json").write_text(json.dumps(meta, ensure_ascii=False, separators=(",", ":")))
tot = sum(p.stat().st_size for p in OUT.glob("*-d.webp")); totm = sum(p.stat().st_size for p in OUT.glob("*-m.webp"))
print(f"{len(meta)} plates, desktop {tot/1024:.0f} KB, phone {totm/1024:.0f} KB")
