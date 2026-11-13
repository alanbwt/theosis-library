#!/usr/bin/env python3
"""build_og.py — the 1200x630 share image (site/assets/og-home.jpg): a lamp-lit wall of the
library's document covers with the title. Run after build_atlas.py (needs site/assets/covers)."""
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
FONT = "/System/Library/Fonts/Supplemental/Hoefler Text.ttc"


def main():
    if not Path(FONT).exists():
        print("og image: font not found, keeping the existing image")
        return
    d = json.loads((SITE / "data" / "atlas.json").read_text())
    keys = ["enki-and-ninhursag", "daodejing", "rosetta-stone", "p52", "1qisaa", "pyramid-texts-unas", "sumerian-king-list",
            "mesha-stele", "book-of-the-dead", "orphic-gold-tablets", "gilgamesh", "parisino-petropolitanus", "shijing",
            "edda", "bhagavad-gita", "cyrus-cylinder", "papyrus-prisse", "ketef-hinnom", "p46", "analects", "odyssey",
            "kesh-temple-hymn", "akhmim-codex", "black-obelisk", "tel-dan-stele", "gospel-of-mary", "rigveda", "exaltation-of-inana",
            "proto-cuneiform", "yijing", "enoch-ethiopic", "lament-for-ur"]
    covers = {c["k"]: c["cv"].replace("-s.jpg", ".jpg") for c in d["colls"]}
    W, H, tw, th, gap = 1200, 630, 118, 148, 10
    img = Image.new("RGB", (W, H), (9, 7, 5))
    cols, rows = math.ceil(W / (tw + gap)) + 1, math.ceil(H / (th + gap)) + 1
    i = 0
    for r in range(rows):
        for c in range(cols):
            k = keys[i % len(keys)]
            i += 1
            p = SITE / covers[k].lstrip("/")
            with Image.open(p) as t:
                t = t.convert("RGB").resize((tw, th), Image.LANCZOS)
            x = c * (tw + gap) - (r % 2) * 40 - 20
            y = r * (th + gap) - 30
            img.paste(t, (x, y))
    # lamp: dark everywhere except a warm pool behind the title
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for k in range(60):
        f = k / 60
        md.ellipse([W * 0.5 - 520 * (1 - f), H * 0.5 - 300 * (1 - f), W * 0.5 + 520 * (1 - f), H * 0.5 + 300 * (1 - f)], fill=int(255 * f))
    dark = Image.new("RGB", (W, H), (8, 6, 4))
    lit = Image.blend(img, Image.new("RGB", (W, H), (255, 190, 110)), 0.10)
    out = Image.composite(dark, Image.blend(dark, lit, 0.62), mask.filter(ImageFilter.GaussianBlur(40)))
    veil = Image.new("L", (W, H), 0)
    ImageDraw.Draw(veil).rounded_rectangle([200, 190, 1000, 440], 60, fill=200)
    out = Image.composite(Image.new("RGB", (W, H), (8, 6, 4)), out, veil.filter(ImageFilter.GaussianBlur(70)))
    dr = ImageDraw.Draw(out)
    gold, ink = (230, 196, 128), (239, 226, 196)
    f_caps = ImageFont.truetype(FONT, 26, index=0)
    f_big = ImageFont.truetype(FONT, 64, index=0)
    f_it = ImageFont.truetype(FONT, 64, index=2)
    def center(text, font, y, fill, spacing=0):
        if spacing:
            widths = [dr.textlength(ch, font=font) for ch in text]
            total = sum(widths) + spacing * (len(text) - 1)
            x = (W - total) / 2
            for ch, w in zip(text, widths):
                dr.text((x, y), ch, font=font, fill=fill)
                x += w + spacing
        else:
            dr.text(((W - dr.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
    center("THEOSIS LIBRARY", f_caps, 222, gold, spacing=7)
    center("The ancient world,", f_big, 262, ink)
    center("in its own hand.", f_it, 336, gold)
    n = sum(c["n"] for c in d["colls"])
    center(f"{n:,} texts · {len(d['colls'])} collections · every passage beside its original document", ImageFont.truetype(FONT, 22, index=0), 418, (200, 186, 156))
    out.save(SITE / "assets" / "og-home.jpg", "JPEG", quality=86, optimize=True, progressive=True)
    print("og image written")


if __name__ == "__main__":
    main()
