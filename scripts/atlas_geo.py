#!/usr/bin/env python3
"""atlas_geo.py — the ancient-world map: Natural Earth 1:50m land, rivers and lakes (public domain,
naturalearthdata.com, cached in data/geo/) on a Lambert conformal conic sheet, as SVG markup.

project(lat, lon) -> (x, y) in the SVG's user units; map_svg() -> the <svg> element (no pins:
pins and labels are drawn by site/js/atlas.js from site/data/atlas.json)."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEO = ROOT / "data" / "geo"

# Sheet: lon/lat window and conic parameters
LON0, LON1, LAT0, LAT1 = -26.0, 126.0, 5.0, 69.0
STD1, STD2, ORIGIN_LAT, CENTER_LON = 14.0, 40.0, 36.0, 50.0
WIDTH = 1600.0

_r = math.radians
_n = math.log(math.cos(_r(STD1)) / math.cos(_r(STD2))) / math.log(
    math.tan(math.pi / 4 + _r(STD2) / 2) / math.tan(math.pi / 4 + _r(STD1) / 2))
_F = math.cos(_r(STD1)) * math.tan(math.pi / 4 + _r(STD1) / 2) ** _n / _n
_rho0 = _F / math.tan(math.pi / 4 + _r(ORIGIN_LAT) / 2) ** _n


def _raw(lat, lon):
    rho = _F / math.tan(math.pi / 4 + _r(lat) / 2) ** _n
    th = _n * _r(lon - CENTER_LON)
    return rho * math.sin(th), _rho0 - rho * math.cos(th)


def _bounds():
    xs, ys = [], []
    for lon in [LON0 + i * (LON1 - LON0) / 80 for i in range(81)]:
        for lat in (LAT0, LAT1):
            x, y = _raw(lat, lon); xs.append(x); ys.append(y)
    for lat in [LAT0 + i * (LAT1 - LAT0) / 40 for i in range(41)]:
        for lon in (LON0, LON1):
            x, y = _raw(lat, lon); xs.append(x); ys.append(y)
    return min(xs), max(xs), min(ys), max(ys)


_X0, _X1, _Y0, _Y1 = _bounds()
PAD = 18.0
_S = (WIDTH - 2 * PAD) / (_X1 - _X0)
HEIGHT = round((_Y1 - _Y0) * _S + 2 * PAD, 1)


def project(lat, lon):
    x, y = _raw(lat, lon)
    return PAD + (x - _X0) * _S, PAD + (_Y1 - y) * _S


# ---------------- geometry helpers ----------------

def _clip(ring, edge, inside, inter):
    out = []
    if not ring:
        return out
    prev = ring[-1]
    for cur in ring:
        if inside(cur):
            if not inside(prev):
                out.append(inter(prev, cur))
            out.append(cur)
        elif inside(prev):
            out.append(inter(prev, cur))
        prev = cur
    return out


def clip_ring(ring, x0=LON0, x1=LON1, y0=LAT0, y1=LAT1):
    def ix(a, b, x):
        t = (x - a[0]) / (b[0] - a[0]); return (x, a[1] + t * (b[1] - a[1]))

    def iy(a, b, y):
        t = (y - a[1]) / (b[1] - a[1]); return (a[0] + t * (b[0] - a[0]), y)
    r = ring
    r = _clip(r, 0, lambda p: p[0] >= x0, lambda a, b: ix(a, b, x0))
    r = _clip(r, 0, lambda p: p[0] <= x1, lambda a, b: ix(a, b, x1))
    r = _clip(r, 0, lambda p: p[1] >= y0, lambda a, b: iy(a, b, y0))
    r = _clip(r, 0, lambda p: p[1] <= y1, lambda a, b: iy(a, b, y1))
    return r


def clip_line(line, x0=LON0, x1=LON1, y0=LAT0, y1=LAT1):
    """Split a polyline into the pieces inside the window (vertices outside are dropped)."""
    parts, cur = [], []
    for p in line:
        if x0 <= p[0] <= x1 and y0 <= p[1] <= y1:
            cur.append(p)
        elif cur:
            parts.append(cur); cur = []
    if cur:
        parts.append(cur)
    return [p for p in parts if len(p) > 1]


def densify(pts, step=0.75, closed=False):
    out = []
    seq = pts + ([pts[0]] if closed else [])
    for a, b in zip(seq, seq[1:]):
        out.append(a)
        d = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        if d > step:
            k = int(d / step)
            for i in range(1, k + 1):
                t = i / (k + 1)
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    if not closed:
        out.append(seq[-1])
    return out


def simplify(pts, tol):
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        ax, ay = pts[i]; bx, by = pts[j]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy) or 1e-9
        best, bi = -1, -1
        for k in range(i + 1, j):
            px, py = pts[k]
            d = abs(dy * px - dx * py + bx * ay - by * ax) / L
            if d > best:
                best, bi = d, k
        if best > tol:
            keep[bi] = True
            stack += [(i, bi), (bi, j)]
    return [p for p, k in zip(pts, keep) if k]


def _fmt(pts, closed):
    s = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return s + ("Z" if closed else "")


def _rings(geom):
    if geom["type"] == "Polygon":
        return geom["coordinates"]
    if geom["type"] == "MultiPolygon":
        return [r for poly in geom["coordinates"] for r in poly]
    return []


def _lines(geom):
    if geom["type"] == "LineString":
        return [geom["coordinates"]]
    if geom["type"] == "MultiLineString":
        return geom["coordinates"]
    return []


RIVERS = {"Nile", "Rosetta Branch", "Damietta Branch", "El Bahr el Abyad", "El Bahr el Azraq", "Atbara",
          "Euphrates", "Al Furat", "Firat", "Tigris", "Dicle", "Shatt al Arab", "Indus", "Ganges", "Yamuna",
          "Sutlej", "Chenab", "Huang", "Yangtze", "Chang Jiang", "Jinsha", "Danube", "Donau", "Jordan",
          "Amu  Darya", "Panj", "Syr Darya", "Volga", "Dnipro", "Dnepre", "Don", "Po", "Rhône", "Rhine", "Rhein",
          "Ebro", "Tejo", "Tajo", "Helmand", "Narmada", "Godävari", "Brahmaputra", "Han", "Xi", "Seine", "Loire",
          "Elbe", "Oder", "Vistula", "Dniester", "Tisza", "Drava", "Kama", "Ural", "Tarim", "Konqi", "Thames"}
LAKES = {"Dead Sea", "Sea of Galilee", "Lake Van", "Lake Urmia", "Lake Tuz", "Lake Sevan", "South Aral Sea",
         "North Aral Sea", "Lake Balkhash", "Issyk-Kul", "Lake Tana", "Lake Ladoga", "Lake Onega", "Vänern",
         "Vättern", "Lake Geneva", "Qinghai Hu", "Poyang Hu", "Tai Hu", "Lake Peipus", "Lake Chad", "Lake Hammar",
         "Bodensee", "Lake Balaton", "Lake Ohrid", "Hongze Hu", "Bosten Hu", "Lake Saimaa", "Päijänne"}


def simplify_closed(pts, tol):
    """Douglas-Peucker for a ring: split at the vertex farthest from the first, simplify both halves."""
    if len(pts) < 4:
        return pts
    x0, y0 = pts[0]
    far = max(range(len(pts)), key=lambda i: (pts[i][0] - x0) ** 2 + (pts[i][1] - y0) ** 2)
    a = simplify(pts[:far + 1], tol)
    b = simplify(pts[far:] + [pts[0]], tol)
    return a[:-1] + b[:-1]


def _proj_ring(ring, closed=True, tol=0.45):
    pts = densify([tuple(p[:2]) for p in ring], closed=closed)
    pts = [project(lat, lon) for lon, lat in pts]
    return simplify_closed(pts, tol)


def land_paths():
    d = json.loads((GEO / "ne_50m_land.geojson").read_text())
    out = []
    for f in d["features"]:
        for ring in _rings(f["geometry"]):
            if not any(LON0 - 5 < x < LON1 + 5 and LAT0 - 5 < y < LAT1 + 5 for x, y in ring):
                continue
            r = clip_ring([tuple(p[:2]) for p in ring])
            if len(r) < 3:
                continue
            pts = _proj_ring(r)
            if len(pts) < 3:
                continue
            area = abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2
            if area < 2.5:
                continue
            out.append(_fmt(pts, True))
    return " ".join(out)


def lake_paths():
    d = json.loads((GEO / "ne_50m_lakes.geojson").read_text())
    out = []
    for f in d["features"]:
        if f["properties"].get("name") not in LAKES:
            continue
        for ring in _rings(f["geometry"]):
            r = clip_ring([tuple(p[:2]) for p in ring])
            if len(r) >= 3:
                pts = _proj_ring(r, tol=0.3)
                if len(pts) >= 3:
                    out.append(_fmt(pts, True))
    return " ".join(out)


def river_paths():
    d = json.loads((GEO / "ne_50m_rivers_lake_centerlines.geojson").read_text())
    major, minor = [], []
    for f in d["features"]:
        p = f["properties"]
        if p.get("name") not in RIVERS:
            continue
        for line in _lines(f["geometry"]):
            for part in clip_line([tuple(q[:2]) for q in line]):
                pts = [project(lat, lon) for lon, lat in densify(part)]
                pts = simplify(pts, 0.5)
                if len(pts) > 1:
                    (major if (p.get("scalerank") or 9) <= 4 else minor).append(_fmt(pts, False))
    return " ".join(major), " ".join(minor)


def sheet_outline():
    pts = [(LAT1, lon) for lon in [LON0 + i * (LON1 - LON0) / 120 for i in range(121)]]
    pts += [(lat, LON1) for lat in [LAT1 - i * (LAT1 - LAT0) / 40 for i in range(1, 41)]]
    pts += [(LAT0, lon) for lon in [LON1 - i * (LON1 - LON0) / 120 for i in range(1, 121)]]
    pts += [(lat, LON0) for lat in [LAT0 + i * (LAT1 - LAT0) / 40 for i in range(1, 40)]]
    return _fmt([project(a, b) for a, b in pts], True)


def graticule():
    lines = []
    for lon in range(-20, 121, 10):
        lines.append(_fmt([project(LAT0 + i * (LAT1 - LAT0) / 40, lon) for i in range(41)], False))
    for lat in range(10, 71, 10):
        lines.append(_fmt([project(lat, LON0 + i * (LON1 - LON0) / 120) for i in range(121)], False))
    return " ".join(lines)


def local_rot(lon):
    """Degrees to rotate text so it runs along the parallel at this longitude."""
    return -math.degrees(_n * _r(lon - CENTER_LON))


def graticule_labels():
    """Degree labels along the bottom (longitude) and left (latitude) edges."""
    out = []
    for lon in range(-20, 121, 20):
        x, y = project(LAT0, lon)
        out.append((x, y + 14, f"{abs(lon)}°{'W' if lon < 0 else ('E' if lon > 0 else '')}", "lon"))
    for lat in range(10, 71, 10):
        x, y = project(lat, LON0)
        out.append((x - 6, y + 4, f"{lat}°N", "lat"))
    return out


SEAS = [  # (label, lat, lon, rotate)
    ("Mediterranean Sea", 34.4, 18.0, 0), ("Black Sea", 43.2, 34.6, 0), ("Caspian Sea", 41.6, 50.6, -70),
    ("Red Sea", 20.6, 38.4, 58), ("Persian Gulf", 27.0, 51.0, 32), ("Arabian Sea", 15.5, 62.0, 0),
    ("Bay of Bengal", 15.0, 88.5, 0), ("Atlantic Ocean", 44.0, -17.0, 0), ("Indian Ocean", 7.0, 72.0, 0),
    ("North Sea", 56.5, 3.5, 0), ("Baltic Sea", 57.0, 19.6, -60), ("Yellow Sea", 35.4, 123.2, 0),
    ("East China Sea", 28.5, 124.5, 0), ("Aegean", 38.8, 25.0, 0),
]


def map_svg(svg_id="atlas-map"):
    land = land_paths()
    lakes = lake_paths()
    rmaj, rmin = river_paths()
    outline = sheet_outline()
    grat = graticule()
    W, H = WIDTH, HEIGHT
    seas = "".join(
        f'<text class="am-sea" transform="translate({project(la, lo)[0]:.1f} {project(la, lo)[1]:.1f}) rotate({rot + local_rot(lo):.1f})">{t}</text>'
        for t, la, lo, rot in SEAS)
    glab = "".join(f'<text class="am-deg am-deg--{k}" x="{x:.1f}" y="{y:.1f}">{t}</text>' for x, y, t, k in graticule_labels())
    # compass rose in the Indian Ocean corner
    cx, cy = project(10.0, 108.0)
    rose = (f'<g class="am-rose" transform="translate({cx:.1f} {cy:.1f})">'
            '<circle r="34" class="am-rose-ring"/><circle r="27" class="am-rose-ring am-rose-ring--in"/>'
            '<path class="am-rose-pt" d="M0 -46 L6 -6 L0 0 Z"/><path class="am-rose-pt am-rose-pt--dk" d="M0 -46 L-6 -6 L0 0 Z"/>'
            '<path class="am-rose-pt am-rose-pt--dk" d="M0 46 L6 6 L0 0 Z"/><path class="am-rose-pt" d="M0 46 L-6 6 L0 0 Z"/>'
            '<path class="am-rose-pt am-rose-pt--dk" d="M46 0 L6 6 L0 0 Z"/><path class="am-rose-pt" d="M46 0 L6 -6 L0 0 Z"/>'
            '<path class="am-rose-pt" d="M-46 0 L-6 6 L0 0 Z"/><path class="am-rose-pt am-rose-pt--dk" d="M-46 0 L-6 -6 L0 0 Z"/>'
            '<text class="am-rose-n" y="-52">N</text></g>')
    return f'''<svg id="{svg_id}" class="atlas-svg" viewBox="0 0 {W:.0f} {H:.0f}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Map of the ancient world from Iceland to China">
<defs>
  <clipPath id="{svg_id}-sheet"><path d="{outline}"/></clipPath>
  <radialGradient id="{svg_id}-sea" cx="45%" cy="48%" r="70%"><stop offset="0" stop-color="#16242a"/><stop offset=".65" stop-color="#0e171b"/><stop offset="1" stop-color="#080d10"/></radialGradient>
  <linearGradient id="{svg_id}-land" x1="0" y1="0" x2="0.3" y2="1"><stop offset="0" stop-color="#e3cfa2"/><stop offset=".55" stop-color="#d2b884"/><stop offset="1" stop-color="#bf9f68"/></linearGradient>
  <filter id="{svg_id}-paper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="7" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 .35  0 0 0 0 .25  0 0 0 0 .12  0 0 0 .55 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>
  <path id="{svg_id}-land-shape" d="{land}"/>
</defs>
<path class="am-sheet-shadow" d="{outline}"/>
<g clip-path="url(#{svg_id}-sheet)">
  <rect x="0" y="0" width="{W:.0f}" height="{H:.0f}" fill="url(#{svg_id}-sea)"/>
  <path class="am-grat" d="{grat}"/>
  <use href="#{svg_id}-land-shape" class="am-wl am-wl4"/><use href="#{svg_id}-land-shape" class="am-wl am-wl3"/>
  <use href="#{svg_id}-land-shape" class="am-wl am-wl2"/><use href="#{svg_id}-land-shape" class="am-wl am-wl1"/>
  <use href="#{svg_id}-land-shape" class="am-land" fill="url(#{svg_id}-land)"/>
  <use href="#{svg_id}-land-shape" class="am-land-grain" filter="url(#{svg_id}-paper)"/>
  <path class="am-lake" d="{lakes}"/>
  <path class="am-river am-river--minor" d="{rmin}"/>
  <path class="am-river" d="{rmaj}"/>
  <use href="#{svg_id}-land-shape" class="am-coast"/>
  <path class="am-grat am-grat--land" d="{grat}"/>
  {seas}
  {rose}
</g>
<path class="am-frame am-frame--out" d="{outline}"/>
<path class="am-frame" d="{outline}"/>
{glab}
</svg>'''


if __name__ == "__main__":
    import sys
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/atlas.svg")
    svg = map_svg()
    out.write_text(svg)
    print(f"{len(svg):,} bytes; {WIDTH:.0f}x{HEIGHT:.0f}; Athens {project(37.97, 23.73)}")
