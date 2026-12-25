#!/usr/bin/env python3
"""build_home.py — the home page (site/index.html, generated whole from the catalog), plus the
holdings on the About page and the per-collection blocks and gaps on the Sources page.

Home: the vault (a wall of the library's documents under a moving lamp) with search and doors;
I Atlas; II Timeline; III Materials; IV Languages; V Treasures (data/featured.json, quotes
checked verbatim); VI The three layers (live sections from the catalog); VII Reading paths."""
import html
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_atlas  # noqa: E402
import build_library  # noqa: E402
from catalog_meta import mid  # noqa: E402
from collections_lib import ROOT, SHELVES, all_collections, load_all  # noqa: E402

PUB = ROOT / "translations" / "published"
e = html.escape


def U(*names):
    return "".join(unicodedata.lookup(n) for n in names)


# One sample word per language, in its own script. (sample, css font stack, reading, meaning)
GLYPHS = {
    "Sumerian": (U("CUNEIFORM SIGN LUGAL"), "'Noto Sans Cuneiform'", "lugal", "king"),
    "Akkadian": (U("CUNEIFORM SIGN E", "CUNEIFORM SIGN NU", "CUNEIFORM SIGN MA", "CUNEIFORM SIGN E", "CUNEIFORM SIGN LISH"), "'Noto Sans Cuneiform'", "enūma eliš", "when on high"),
    "Egyptian": (U("EGYPTIAN HIEROGLYPH S034"), "'Noto Sans Egyptian Hieroglyphs'", "ʿnḫ", "life"),
    "Hebrew": ("בְּרֵאשִׁית", "'Noto Serif Hebrew'", "bərēšīt", "in the beginning"),
    "Moabite": (U("PHOENICIAN LETTER MEM", "PHOENICIAN LETTER SHIN", "PHOENICIAN LETTER AIN"), "'Noto Sans Phoenician'", "mšʿ", "Mesha"),
    "Aramaic": (U("PHOENICIAN LETTER BET", "PHOENICIAN LETTER YOD", "PHOENICIAN LETTER TAU", "PHOENICIAN LETTER DELT", "PHOENICIAN LETTER WAU", "PHOENICIAN LETTER DELT"), "'Noto Sans Phoenician'", "bytdwd", "house of David"),
    "Phoenician": (U("PHOENICIAN LETTER MEM", "PHOENICIAN LETTER LAMD", "PHOENICIAN LETTER KAF"), "'Noto Sans Phoenician'", "mlk", "king"),
    "Greek": ("λόγος", "'Cormorant Garamond'", "logos", "word"),
    "Latin": ("SOMNIVM", "'Cormorant Garamond'", "somnium", "dream"),
    "Old Persian": (U("OLD PERSIAN SIGN DA", "OLD PERSIAN SIGN A", "OLD PERSIAN SIGN RA", "OLD PERSIAN SIGN YA", "OLD PERSIAN SIGN VA", "OLD PERSIAN SIGN U", "OLD PERSIAN SIGN SHA"), "'Noto Sans Old Persian'", "Dārayavauš", "Darius"),
    "Avestan": (U("AVESTAN LETTER A", "AVESTAN LETTER HE", "AVESTAN LETTER U", "AVESTAN LETTER RE", "AVESTAN LETTER A"), "'Noto Sans Avestan'", "ahura", "lord"),
    "Sanskrit": ("ऋग्वेद", "'Noto Serif Devanagari'", "ṛgveda", "knowledge in verse"),
    "Pali": ("ධම්මපද", "'Noto Serif Sinhala'", "dhammapada", "verses of the dhamma"),
    "Prakrit": (U("BRAHMI LETTER DHA", "BRAHMI SIGN ANUSVARA", "BRAHMI LETTER MA"), "'Noto Sans Brahmi'", "dhaṃma", "the moral law"),
    "Classical Chinese": ("道", "'Noto Serif TC'", "dào", "the way"),
    "Coptic": ("ⲡⲉⲩⲁⲅⲅⲉⲗⲓⲟⲛ", "'Noto Sans Coptic'", "peuangelion", "the gospel"),
    "Ge'ez": ("ሄኖክ", "'Noto Serif Ethiopic'", "Henok", "Enoch"),
    "Syriac": ("ܙܡܝܪܬܐ", "'Noto Sans Syriac'", "zmirātā", "odes"),
    "Arabic": ("ٱلْقُرْآن", "'Noto Naskh Arabic'", "al-qurʾān", "the recitation"),
    "Old Norse": ("Vǫluspá", "'Cormorant Garamond'", "Vǫluspá", "the seeress's prophecy"),
}
SCRIPT_FONTS = ["Noto+Sans+Cuneiform", "Noto+Sans+Egyptian+Hieroglyphs", "Noto+Serif+Hebrew", "Noto+Sans+Phoenician",
                "Noto+Sans+Avestan", "Noto+Sans+Old+Persian", "Noto+Serif+Devanagari", "Noto+Serif+Sinhala", "Noto+Sans+Brahmi", "Noto+Serif+TC",
                "Noto+Sans+Coptic", "Noto+Serif+Ethiopic", "Noto+Sans+Syriac", "Noto+Naskh+Arabic"]

# The wall in the hero: document covers, in this order; w2/h2 make a tile two cells wide/tall.
WALL = [("enki-and-ninhursag", "h2"), ("p52", ""), ("daodejing", "h2"), ("rosetta-stone", ""), ("pyramid-texts-unas", "w2"),
        ("sumerian-king-list", "h2"), ("1qisaa", ""), ("mesha-stele", "h2"), ("shijing", ""), ("book-of-the-dead", ""),
        ("orphic-gold-tablets", "w2"), ("gilgamesh", "h2"), ("parisino-petropolitanus", ""), ("p46", "h2"), ("bhagavad-gita", ""),
        ("edda", "h2"), ("kesh-temple-hymn", ""), ("analects", ""), ("tel-dan-stele", ""), ("gospel-of-mary", "h2"),
        ("proto-cuneiform", ""), ("papyrus-prisse", "w2"), ("black-obelisk", "h2"), ("rigveda", ""), ("odyssey", ""),
        ("ketef-hinnom", "h2"), ("cyrus-cylinder", "w2"), ("akhmim-codex", ""), ("yijing", "h2"), ("qumran-1qs", ""),
        ("exaltation-of-inana", ""), ("enoch-ethiopic", "h2"), ("ashoka-edicts", ""), ("gospel-of-thomas", ""), ("p75", ""),
        ("lament-for-ur", "h2"), ("venetus", ""), ("leningrad", ""), ("odes-of-solomon", "h2"), ("dhammapada", "w2"),
        ("siloam-inscription", ""), ("plato-timaeus", ""), ("washingtonianus", "h2"), ("gezer-calendar", ""), ("vendidad", ""),
        ("etana", "h2"), ("amenemope", ""), ("herodotus", ""), ("p66", "h2"), ("avesta-gathas", ""), ("upanishads", ""),
        ("descent-of-ishtar", ""), ("code-of-hammurabi", "w2"), ("qumran-1qphab", "h2"), ("bezae", ""), ("gospel-of-philip", ""),
        ("shipwrecked-sailor", ""), ("homeric-hymns", "h2"), ("sinaiticus", ""), ("instructions-of-shuruppak", ""), ("anzu", ""),
        ("aeschylus-prometheus", ""), ("papyrus-westcar", "h2"), ("clement", ""), ("cicero-dream-of-scipio", ""), ("virgil", "")]

MEDIUM_COVER = {"clay": "enki-and-ninhursag", "stone": "rosetta-stone", "bone": "oracle-bones", "metal": "orphic-gold-tablets", "papyrus": "p46",
                "silk": "daodejing", "scroll": "1qisaa", "codex": "parisino-petropolitanus", "folio": "bhagavad-gita", "print": "shijing"}

DEMOS = [  # (tab label, entry id, section, layer heading for the original)
    ("Akkadian · Gilgamesh XI", "verified-gilgamesh-tablet-xi", "138-166", "Akkadian, transliterated from the tablet"),
    ("Chinese · Daodejing 1", "verified-daodejing-01", "Mawangdui A", "Chinese, transcribed from the silk"),
    ("Sanskrit · Rigveda 10.129", "verified-rigveda-10-129", "1-3", "Vedic Sanskrit, the accented text"),
    ("Greek · John 1", "verified-sinaiticus-john-1", "1.1-10", "Greek, transcribed from the codex"),
]

PATH_COVER = {"earliest-civilizations": "proto-cuneiform", "atlantis": "plato-critias", "creation": "enuma-elish",
              "hyperborea": "hyperborea", "flood": "gilgamesh", "becoming-like-god": "p72", "words-of-jesus": "gospel-of-thomas"}

ORN = '<div class="v-orn"><svg viewBox="0 0 14 14" aria-hidden="true"><path d="M7 0L9 5L14 7L9 9L7 14L5 9L0 7L5 5Z" fill="currentColor"/></svg></div>'
SEARCH_ICON = '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="6" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M13 13l5 5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>'


def plain(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s or "")).strip()


def clip(s, n):
    if len(s) <= n:
        return s
    cut = s[:n].rsplit(" ", 1)[0]
    return cut.rstrip(",;:") + " …"


def short_src(s, n=110):
    s = plain(s)
    s = re.split(r",? https?://", s)[0]
    return clip(s, n)


def scan_img(jpg, alt):
    """A lazy scan thumbnail: the WebP twin where the browser takes it, the JPEG otherwise (same pixels either way)."""
    webp = build_library.thumb_webp(jpg)
    if not webp:
        return f'<img src="{jpg}" alt="{e(alt)}" loading="lazy">'
    return f'<picture><source srcset="{webp}" type="image/webp"><img src="{jpg}" alt="{e(alt)}" loading="lazy"></picture>'


def section_row(tid, sec):
    pub = json.loads((PUB / f"{tid}.json").read_text(encoding="utf-8"))
    for x in pub["translation"]:
        if x["section"] == sec:
            return pub, x
    raise SystemExit(f"home: section {sec} not found in {tid}")


def home(d, n_entries, n_sections, langs):
    C = {c["key"]: c for c in d["colls"]}
    R = d["region_map"]
    n_coll = len(d["colls"])

    # ---- hero wall
    tiles = []
    seen = {k for k, _ in WALL}
    rest = [(c["key"], "h2" if i % 5 == 2 else "") for i, c in enumerate(sorted(d["colls"], key=lambda c: mid(c["composed"]))) if c["key"] not in seen]
    second = [(k, "") for k, _ in WALL[::-1]]  # a second course of tiles so very large screens stay covered
    for i, (k, span) in enumerate(WALL + rest + second):  # every collection on the wall; far tiles load only on big screens
        c = C.get(k)
        if not c or not c["cover"]:
            continue
        src = c["cover"] if span else c["cover_s"]
        lazy = ' loading="lazy"' if i >= 16 else ""  # first 16 cover a phone hero; the rest arrive as they show
        tiles.append(f'<figure class="{span}"><img src="{src}" alt="" decoding="async" fetchpriority="low"{lazy}></figure>')

    # ---- doors and stats
    doors = [("I", "The Atlas", "By place", f"{len(d['regions'])} lands from Iceland to China", "#atlas"),
             ("II", "The Timeline", "By age", "From 3200 BCE to the Middle Ages", "#timeline"),
             ("III", "The Library", "By collection", f"{n_coll} collections on {len({c['group'] for c in d['colls']})} shelves", "/library/"),
             ("IV", "Reading Paths", "Guided", "Atlantis, the Flood, creation and more", "#paths")]
    doors_html = "".join(f'<a class="v-door" href="{h}"><span class="v-door-k">{n} · {k}</span><span class="v-door-t">{t}</span><span class="v-door-s">{s}</span></a>'
                         for n, t, k, s, h in doors)
    stats = [(f"{n_coll}", "collections"), (f"{n_entries:,}", "texts"), (f"{n_sections:,}", "passages"), (f"{len(langs)}", "languages"), ("c. 3200 BCE", "oldest document")]
    stats_html = "".join(f'<div class="v-stat"><b>{a}</b><span>{b}</span></div>' for a, b in stats)

    # ---- materials
    media = []
    for m in d["media"]:
        if not m["n_coll"]:
            continue
        cov = C[MEDIUM_COVER[m["key"]]]["cover"]
        media.append(f'''<a class="v-medium v-reveal" href="/library/?medium={m['key']}">{build_atlas.cover_img(cov, "(max-width: 760px) 46vw, 260px", build_atlas.cover_alt(C[MEDIUM_COVER[m["key"]]]["label"]), ' loading="lazy" width="400" height="500"')}
          <span class="v-medium-in"><span class="v-medium-n">{m['n_coll']} {'collection' if m['n_coll'] == 1 else 'collections'} · {m['n_entries']:,} {'text' if m['n_entries'] == 1 else 'texts'}</span>
          <span class="v-medium-t">{e(m['plural'])}</span><span class="v-medium-d">{e(m['desc'])}</span></span></a>''')

    # ---- languages
    lang_rows = []
    for lg in sorted(langs, key=lambda L: min(mid(c["composed"]) for c in d["colls"] if c["lang"] == L)):
        cs = [c for c in d["colls"] if c["lang"] == lg]
        g = GLYPHS.get(lg, ("", "inherit", "", ""))
        oldest = min(cs, key=lambda c: mid(c["composed"]))
        rtl = ' dir="rtl"' if lg in ("Hebrew", "Moabite", "Aramaic", "Phoenician", "Syriac", "Arabic") else ""
        n_ch = len([ch for ch in g[0] if not unicodedata.combining(ch)])
        fs = "" if n_ch <= 5 else ("font-size:1.95rem;" if n_ch <= 7 else "font-size:1.45rem;")
        lang_rows.append(f'''<a class="v-lang v-reveal" href="/library/?lang={quote(lg)}"><span class="v-lang-g" style="font-family:{g[1]}, serif;{fs}"{rtl} lang="und">{g[0]}</span>
          <span class="v-lang-n">{e(lg)}</span><span class="v-lang-m">{e(g[2])}{', ' if g[2] else ''}“{e(g[3])}”</span>
          <span class="v-lang-c">{len(cs)} {'collection' if len(cs) == 1 else 'collections'} · from {e(oldest['composed_label'])}</span></a>''')
    glyph_text = "".join(sorted({ch for g in GLYPHS.values() for ch in g[0] if ord(ch) > 0x2FF}))
    # the script samples sit far below the first screen: their fonts are served from the site and do not block rendering
    build_atlas.fetch_fonts.local_css("fonts-scripts", "https://fonts.googleapis.com/css2?" + "&".join(f"family={f}" for f in SCRIPT_FONTS)
                                      + "&display=swap&text=" + quote(glyph_text))
    script_link = "/css/fonts-scripts.css"

    # ---- treasures (verbatim-checked)
    feats = json.loads((ROOT / "data" / "featured.json").read_text(encoding="utf-8"))["featured"]
    treasures = []
    for f in feats:
        pub = json.loads((PUB / f"{f['id']}.json").read_text(encoding="utf-8"))
        secs = [x for x in pub["translation"] if f.get("section") in (None, x["section"])]
        sec = secs[0]
        eng = plain(sec.get("text", "") + " " + sec.get("original_text", ""))
        if f["quote"] not in eng:
            raise SystemExit(f"featured quote not verbatim in {f['id']} {f.get('section')}: {f['quote']}")
        thumb = build_library.thumb(sec["scan_pages"][0], width=640)
        anchor = "#s" + str(sec["section"]).replace(".", "-").replace(" ", "-") if f.get("section") else ""
        treasures.append(f'''<a class="v-treasure v-reveal" href="/library/{f['id']}{anchor}"><div class="v-treasure-img">{scan_img(thumb, "Photograph of the document: " + f['meta'])}</div>
          <div class="v-treasure-b"><div class="v-treasure-q">“{e(f['quote'])}”</div><div class="v-treasure-c">{e(f['context'])}</div><div class="v-treasure-m">{e(f['meta'])}</div></div></a>''')

    # ---- the three layers, live from the catalog
    tabs, panes = [], []
    for i, (label, tid, sec, orig_label) in enumerate(DEMOS):
        pub, x = section_row(tid, sec)
        v = pub.get("verification", {})
        img = build_library.thumb(x["scan_pages"][0], width=900)
        orig = clip(plain(x.get("original_text", "")), 300)
        eng = clip(plain(x.get("text", "")), 330)
        anchor = "#s" + str(sec).replace(".", "-").replace(" ", "-")
        lang_attr = {"verified-daodejing-01": ' lang="zh-Hant"', "verified-sinaiticus-john-1": ' lang="grc"'}.get(tid, "")
        tabs.append(f'<button type="button" role="tab" id="vt{i}" aria-controls="vp{i}" aria-selected="{"true" if i == 0 else "false"}">{e(label)}</button>')
        panes.append(f'''<div class="v-layers" role="tabpanel" id="vp{i}" aria-labelledby="vt{i}"{'' if i == 0 else ' hidden'}>
          <div class="v-layer"><div class="v-layer-scan">{scan_img(img, "Photograph of the document: " + label.split(" · ", 1)[-1])}<span class="v-layer-k"><b>1</b>The document</span></div></div>
          <div class="v-layer"><span class="v-layer-k"><b>2</b>{e(orig_label)}</span><div class="v-layer-orig"{lang_attr}>{e(orig)}</div><div class="v-layer-src">{e(short_src(v.get('original_text_source', '')))}</div></div>
          <div class="v-layer"><span class="v-layer-k"><b>3</b>English translation</span><div class="v-layer-en">{e(eng)}</div><div class="v-layer-src">{e(short_src(v.get('translation_source', '')))}</div>
            <a class="v-btn v-layer-cta" href="/library/{tid}{anchor}">Read it on the page <span class="arr">&rarr;</span></a></div>
        </div>''')

    # ---- paths
    paths = json.loads((ROOT / "data" / "paths.json").read_text(encoding="utf-8"))["paths"]
    pcards = []
    for p in paths:
        pc = C.get(PATH_COVER.get(p["slug"], ""), {})
        cov = pc.get("cover_s", "")
        pcards.append(f'''<a class="v-path v-reveal" href="/paths/{p['slug']}">{build_atlas.cover_img(cov, "76px", build_atlas.cover_alt(pc["label"]) if pc else "", ' loading="lazy" width="76" height="96"')}<span><span class="v-path-k">{e(p['card_label'])}</span>
          <span class="v-path-t">{e(p['title'])}</span><span class="v-path-d">{e(p['description'])}</span></span></a>''')
    n_cmp = len(list((ROOT / "site" / "compare").glob("*-*.html")))
    pcards.append(f'''<a class="v-path v-reveal" href="/compare/">{build_atlas.cover_img(C['p66']['cover_s'], "76px", build_atlas.cover_alt(C['p66']['label']), ' loading="lazy" width="76" height="96"')}<span><span class="v-path-k">{n_cmp} chapters · papyri to codices</span>
          <span class="v-path-t">Compare the manuscripts</span><span class="v-path-d">The same Bible chapter in every manuscript the library holds, verse by verse, oldest first, each verse linked to its photographed page.</span></span></a>''')

    body = f'''
    <section class="v-hero v-hero--glyph" aria-label="Theosis Library">
      <div class="v-ascii" id="particle-hero" aria-hidden="true"></div>
      <div class="v-ascii-veil" aria-hidden="true"></div>
      <p class="v-art-cap" aria-live="polite"></p>
      <div class="v-art-dots" role="group" aria-label="Choose a portrait"></div>
      <div class="v-hero-in">
        <h1 class="v-h1 v-h1--min v-reveal">Verify ancient texts.</h1>
        <div class="v-search v-reveal">{SEARCH_ICON}<input type="search" id="v-search" placeholder="Search {n_sections:,} passages" autocomplete="off" aria-label="Search every passage in the library"></div>
        <div class="v-suggest" id="v-suggest" hidden></div>
      </div>
      <div class="v-scroll-cue" aria-hidden="true">Enter</div>
    </section>

    <div id="v-results" class="v-results" hidden></div>

    <section class="v-section" id="atlas">
      <div class="v-wrap">
        <div class="v-head v-reveal"><div class="v-head-text">
          <div class="v-eyebrow"><span class="v-num">I</span>The Atlas</div>
          <h2 class="v-h2">Where the words <em>were written</em></h2>
          <p class="v-lede">{len(d['regions'])} lands and {len(d['places'])} places, from Iceland to the Yellow River. Choose a land or a pin and the panel opens on the documents themselves: tablets, papyri, scrolls, stones and books, each one a photograph you can read line by line.</p>
        </div><a class="v-btn" href="/atlas/">Open the full atlas <span class="arr">&rarr;</span></a></div>
        {build_atlas.atlas_markup(d, "home")}
      </div>
    </section>

    <section class="v-section" id="timeline">
      <div class="v-wrap">
        <div class="v-head v-reveal"><div class="v-head-text">
          <div class="v-eyebrow"><span class="v-num">II</span>The Timeline</div>
          <h2 class="v-h2">Forty-five centuries, <em>oldest first</em></h2>
          <p class="v-lede">From the account tablets of Uruk to the Codex Regius. Switch to see when each surviving copy was made: some texts reach us on the clay or stone they were first written on, others only in copies made two thousand years later.</p>
        </div><a class="v-btn" href="/timeline/">Open the full timeline <span class="arr">&rarr;</span></a></div>
        {build_atlas.timeline_markup(d, "home")}
      </div>
    </section>

    <section class="v-section" id="materials">
      <div class="v-wrap">
        <div class="v-head v-reveal"><div class="v-head-text">
          <div class="v-eyebrow"><span class="v-num">III</span>The Materials</div>
          <h2 class="v-h2">Clay, stone, papyrus, <em>silk and skin</em></h2>
          <p class="v-lede">Every passage in the library is tied to a real object. These are the materials the texts survive on.</p>
        </div></div>
        <div class="v-media">{''.join(media)}</div>
      </div>
    </section>

    <section class="v-section" id="languages">
      <div class="v-wrap">
        <div class="v-head v-reveal"><div class="v-head-text">
          <div class="v-eyebrow"><span class="v-num">IV</span>The Languages</div>
          <h2 class="v-h2">{len(langs)} languages, <em>read in the original</em></h2>
          <p class="v-lede">Each text is given in its own language, from the document or from the standard edition of it, beside a named English translation. Oldest first.</p>
        </div></div>
        <div class="v-langs">{''.join(lang_rows)}</div>
      </div>
    </section>

    <section class="v-section" id="treasures">
      <div class="v-wrap">
        <div class="v-head v-reveal"><div class="v-head-text">
          <div class="v-eyebrow"><span class="v-num">V</span>Treasures</div>
          <h2 class="v-h2">Begin with a <em>famous passage</em></h2>
          <p class="v-lede">Each card opens the passage on its page, with the photograph, the original and the English.</p>
        </div><a class="v-btn" href="/quotes/">More passages <span class="arr">&rarr;</span></a></div>
        <div class="v-treasures">{''.join(treasures)}</div>
      </div>
    </section>

    <section class="v-section" id="rule">
      <div class="v-wrap">
        <div class="v-head v-reveal"><div class="v-head-text">
          <div class="v-eyebrow"><span class="v-num">VI</span>The Rule</div>
          <h2 class="v-h2">Three layers, <em>every passage</em></h2>
          <p class="v-lede">Nothing here is paraphrased or generated. Each section shows the document, its original-language text and a published English translation, so every line can be checked against its source.</p>
        </div></div>
        <div class="v-layers-tabs" role="tablist" aria-label="Examples">{''.join(tabs)}</div>
        {''.join(panes)}
      </div>
    </section>

    <section class="v-section" id="paths">
      <div class="v-wrap">
        <div class="v-head v-reveal"><div class="v-head-text">
          <div class="v-eyebrow"><span class="v-num">VII</span>Reading Paths</div>
          <h2 class="v-h2">Follow a <em>thread</em> through the library</h2>
          <p class="v-lede">Short guided sequences, each step a real passage on its document.</p>
        </div><a class="v-btn" href="/paths/">All reading paths <span class="arr">&rarr;</span></a></div>
        <div class="v-paths">{''.join(pcards)}</div>
      </div>
    </section>

    <section class="v-why">
      <div class="v-wrap v-wrap--narrow">
        {ORN}
        <h2 class="v-h2" style="margin-top:1.4rem">Why this library exists</h2>
        <p>Anyone can now generate a fluent translation of any ancient text in seconds. No one can generate the tablet, the papyrus or the codex. This library puts the evidence first: the photograph of the document, the words it carries, and a translation you can check against them.</p>
        <p class="v-small">Corrections, alternate translations and scholarly correspondence: <a href="mailto:contact@theosislibrary.com">contact@theosislibrary.com</a></p>
      </div>
    </section>
'''
    # Round 2 favourites kept in the vault (Matt 12/6); hero copy kept minimal (Matt 12/6: "no lengthy headlines, sub headlines, text"): the illuminated glyph portrait and the Gibbon columns
    scripts = ('\n  <script src="/js/glyph-engine.js" defer></script>\n  <script src="/js/particle-hero.js" defer></script>\n  <script src="/js/columns.js" defer></script>'
               '\n  <script src="/js/vault.js" defer></script>\n  <script src="/js/atlas.js" defer></script>\n  <script src="/js/verify.js" defer></script>\n  <script src="/js/timeline.js" defer></script>'
               '\n  <script type="module" src="/js/home-search.js"></script>\n  <script>'
               "document.addEventListener('click',function(e){var b=e.target.closest('.v-layers-tabs button');if(!b)return;"
               "[].forEach.call(document.querySelectorAll('.v-layers-tabs button'),function(x){x.setAttribute('aria-selected',x===b?'true':'false')});"
               "[].forEach.call(document.querySelectorAll('.v-layers'),function(p){p.hidden=p.id!==b.getAttribute('aria-controls')});});</script>")
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": "Theosis Library", "url": "https://theosislibrary.com/",
                     "potentialAction": {"@type": "SearchAction", "target": "https://theosislibrary.com/library/?q={search_term_string}", "query-input": "required name=search_term_string"},
                     "creator": {"@type": "Organization", "@id": "https://noblegrowth.co/#organization", "name": "Noble Growth", "url": "https://noblegrowth.co"},
                     "maintainer": {"@type": "Organization", "@id": "https://noblegrowth.co/#organization", "name": "Noble Growth", "url": "https://noblegrowth.co"}})
    extra = (f'\n  <link rel="stylesheet" href="{e(script_link)}" media="print" onload="this.media=\'all\'">'
             f'<noscript><link rel="stylesheet" href="{e(script_link)}"></noscript>'
             f'\n  <script type="application/ld+json">{ld}</script>')
    desc = (f"{n_entries:,} ancient texts in {n_coll} collections, from the first Sumerian writing to the Codex Regius, explored by map and timeline. "
            "Every passage sits beside a photograph of the original document, with the original language and an English translation.")
    page = build_atlas.vault_page("Theosis Library | The ancient world in its own hand", desc, "/", body, active=None,
                                  scripts=scripts, og_image="/assets/og-home.jpg", extra_head=extra)
    page = page.replace('<body class="vault">', '<body class="vault vault--home">', 1)
    (ROOT / "site" / "index.html").write_text(page, encoding="utf-8")


def about_and_sources(colls, n_entries, n_sections):
    # About page: holdings, shelf by shelf, generated from the catalog.
    parts = [f"<!-- ABOUT:HOLDINGS START -->\n        <p>{n_entries:,} entries ({n_sections:,} sections) in {len(colls)} collections. "
             "Every section passes the three-criteria rule.</p>"]
    for shelf in SHELVES:
        cs = [c for c in colls if c["group"] == shelf]
        if not cs:
            continue
        parts.append(f"        <h3>{html.escape(shelf)}</h3>\n        <ul>")
        for c in cs:
            n = len(c["rows"])
            src = "; ".join(x for x in (c.get("critical_edition"), c.get("translator_name") and f"English: {c['translator_name']}") if x)
            parts.append(f'          <li><a href="/collections/{c["key"]}"><strong>{html.escape(c["label"])}</strong></a> '
                         f'({n:,} {"entry" if n == 1 else "entries"}). {html.escape(c.get("description", ""))}'
                         + (f' <span class="holdings-src">{html.escape(src)}.</span>' if src else "") + "</li>")
        parts.append("        </ul>")
    parts.append("<!-- ABOUT:HOLDINGS END -->")
    a = ROOT / "site" / "about.html"
    t = a.read_text(encoding="utf-8")
    t = re.sub(r"<!-- ABOUT:HOLDINGS START -->.*?<!-- ABOUT:HOLDINGS END -->", lambda m: "\n".join(parts), t, flags=re.S)
    a.write_text(t, encoding="utf-8")

    # Sources page: one block per registry collection, from its first entry's verification record.
    reg = load_all()
    blocks = ["<!-- SOURCES:COLLECTIONS START -->", "      <section>", "        <h2>Collections added from 2026-11</h2>"]
    for c in colls:
        if c["key"] not in reg or not c["rows"]:
            continue
        pub = PUB / f"{c['rows'][0]['id']}.json"
        v = json.loads(pub.read_text(encoding="utf-8")).get("verification", {}) if pub.exists() else {}

        def li(label, src, lic):
            if not src:
                return ""
            return f"<li><strong>{label}:</strong> {html.escape(src)}" + (f" <em>({html.escape(lic)})</em>" if lic else "") + "</li>"
        blocks.append(f'        <h3><a href="/collections/{c["key"]}">{html.escape(c["label"])}</a></h3>')
        blocks.append(f"        <p>{html.escape(c.get('description', ''))}</p>")
        blocks.append("        <ul>" + li("Images", v.get("scan_source"), v.get("scan_license"))
                      + li("Mapping", v.get("scan_mapping"), "")
                      + li("Original text", v.get("original_text_source"), v.get("original_text_license"))
                      + li("English", v.get("translation_source"), v.get("translation_license")) + "</ul>")
    blocks += ["      </section>", "<!-- SOURCES:COLLECTIONS END -->"]
    sp = ROOT / "site" / "sources" / "index.html"
    t = sp.read_text(encoding="utf-8")
    t = re.sub(r"<!-- SOURCES:COLLECTIONS START -->.*?<!-- SOURCES:COLLECTIONS END -->", lambda m: "\n".join(blocks), t, flags=re.S)
    # "What's Not Here (Yet)": generated from docs/GAPS.md
    gaps = (ROOT / "docs" / "GAPS.md").read_text(encoding="utf-8")
    parts = []
    for block in re.split(r"\n## ", gaps)[1:]:
        title, *lines = block.strip().split("\n")
        items = [l[2:] for l in lines if l.startswith("- ")]
        parts.append(f"        <h3>{html.escape(title)}</h3>\n        <ul>\n" + "\n".join(f"          <li>{html.escape(i)}</li>" for i in items) + "\n        </ul>")
    gap_html = ("      <section>\n        <h2>What's Not Here (Yet)</h2>\n"
                "        <p>A text enters the library only when every section has a photograph of the original document that carries it, "
                "the verbatim original-language text, and a public-domain or openly licensed English translation of the same passage. "
                "These important texts do not yet meet that bar, and why:</p>\n" + "\n".join(parts) + "\n      </section>")
    a = t.index("<h2>What's Not Here (Yet)</h2>")
    start = t.rfind("<section>", 0, a)
    start = t.rfind("\n", 0, start) + 1
    end = t.index("</section>", a) + len("</section>")
    t = t[:start] + gap_html + t[end:]
    sp.write_text(t, encoding="utf-8")


def main():
    d = build_atlas.load()
    rows = json.loads((ROOT / "data" / "texts.json").read_text(encoding="utf-8"))["texts"]
    colls = all_collections(rows)
    n_entries = sum(c["entries"] for c in d["colls"])
    n_sections = sum(c["sections"] for c in d["colls"])
    langs = sorted({c["lang"] for c in d["colls"]})
    missing = [L for L in langs if L not in GLYPHS]
    if missing:
        raise SystemExit(f"home: no script sample for {missing}; add them to GLYPHS")
    home(d, n_entries, n_sections, langs)
    about_and_sources(colls, n_entries, n_sections)
    print(f"home: {n_entries} entries, {n_sections} sections, {len(d['colls'])} collections, languages: {langs}")


if __name__ == "__main__":
    main()
