#!/usr/bin/env python3
"""Glyph portrait frames for the home hero (js/particle-hero.js).

Each public-domain artwork is cropped to the plate's shape, tone-mapped and sharpened, then sampled into a
character-density grid (one ramp character per cell, dark -> light). The browser draws each cell as a gold
Greek uncial whose weight and colour follow that density.

Round 4 (Matt 12/6: "higher res ... more accurate to the original piece"): 230 x 127 cells on desktop
(was 140 x 77, ~2.7x the glyphs) and 132 x 73 on phones (was 90 x 49), with local-contrast tone mapping
so faces and folds read at a glance.
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "site" / "assets"
OUT = ROOT / "site" / "data" / "ascii-frames.json"
RAMP = '$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,"^`\'. '   # dark -> light
IMAGES = ["moses-tablets.jpg", "gilgamesh-statue.jpg", "socrates-death.jpg", "rembrandt-paul.jpg",   # open on the clearest face
          "christ-bloch.jpg", "augustine-botticelli.jpg", "dore-leviathan.png"]
# vertical focus of the crop for tall artworks (0 = top, 1 = bottom): centre each crop on the face
FOCUS = {"gilgamesh-statue.jpg": 0.02, "moses-tablets.jpg": 0.12, "socrates-death.jpg": 0.45, "rembrandt-paul.jpg": 0.25,
         "christ-bloch.jpg": 0.18, "augustine-botticelli.jpg": 0.4, "dore-leviathan.png": 0.4}
ROW_RATIO = 0.55      # rows per column; with glyph cells 1.62x taller than wide this draws a near-square plate
CELL_H = 1.62
SIZES = {"desktop": 230, "mobile": 132}


def grid(path, cols, focus=0.35):
    rows = round(cols * ROW_RATIO)
    im = ImageOps.exif_transpose(Image.open(path)).convert("L")
    aspect = cols / (rows * CELL_H)                       # pixel aspect of the plate
    w, h = im.size
    if w / h > aspect:
        nw = int(h * aspect); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w / aspect); top = int((h - nh) * focus)
        im = im.crop((0, top, w, top + nh))
    # supersample, sharpen detail at the target scale, then area-average down to one value per cell
    big = im.resize((cols * 4, rows * 4), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=3, percent=140, threshold=2))
    a = np.asarray(big.resize((cols, rows), Image.BOX), dtype=np.float32) / 255.0
    # local contrast: blend in a high-pass so shapes hold inside dark paintings
    blur = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=max(2, cols / 40))), dtype=np.float32) / 255.0
    a = np.clip(a + 0.55 * (a - blur), 0, 1)
    lo, hi = np.percentile(a, 1.5), np.percentile(a, 99.3)
    a = np.clip((a - lo) / max(hi - lo, 1e-3), 0, 1) ** 1.22   # deep blacks: glyphs glow out of the dark
    n = len(RAMP)
    idx = np.clip(np.round(a * (n - 1)).astype(int), 0, n - 1)   # positive image: light areas glow, shadows fall to black
    return ["".join(RAMP[i] for i in row) for row in idx]


frames = []
for name in IMAGES:
    p = ASSETS / name
    if not p.exists():
        print("skip", name); continue
    f = {"name": name}
    for k, cols in SIZES.items():
        lines = grid(p, cols, FOCUS.get(name, 0.35))
        f[k] = lines; f[f"cols_{k}"] = cols; f[f"rows_{k}"] = len(lines)
    frames.append(f)
# one file per device so phones only fetch their own grid
for k in SIZES:
    out = ROOT / "site" / "data" / f"glyph-frames-{k}.json"
    out.write_text(json.dumps({"cols": SIZES[k], "rows": frames[0][f"rows_{k}"], "frames": [{"name": f["name"], "lines": f[k]} for f in frames]},
                              ensure_ascii=False, separators=(",", ":")))
    print(f"{k}: {len(frames)} frames, {SIZES[k]}x{frames[0][f'rows_{k}']}, {out.stat().st_size:,} bytes")
