# Site design (2026-11-13)

Two rooms. The discovery pages are "the vault", dark and lamp-lit, built to show the breadth of the
holdings and always to show the documents themselves. The reading pages are "the reading desk": the
parchment layout every entry has had since the start, unchanged apart from the shared header and footer.

## Vault pages and their generators
- `/` home: `scripts/build_home.py` writes the whole of `site/index.html`. Sections: hero wall of every
  collection's cover under a moving lamp (`site/js/vault.js`), search (`site/js/home-search.js`), I Atlas,
  II Timeline, III Materials, IV Languages, V Treasures (`data/featured.json`, quotes checked verbatim),
  VI The three layers (live sections, see `DEMOS`), VII Reading paths, closing note.
- `/atlas/`, `/timeline/`, covers, `site/data/atlas.json`, `site/assets/atlas/map.svg`: `scripts/build_atlas.py`.
  Map geometry: `scripts/atlas_geo.py` (Natural Earth 1:50m, public domain, cached in `data/geo/`; Lambert
  conformal conic, the "unrolled cone" sheet). Interaction: `site/js/atlas.js`, `site/js/timeline.js`.
- `/library/` and `/collections/<key>`: `scripts/build_library.py` (facets by land, material, language, age;
  URL parameters `region`, `medium`, `lang`, `era`, `q`).
- `/paths/` and `/paths/<slug>`: `scripts/build_paths.py` (each step shows its document).
- Styles: `site/css/vault.css` on top of `site/css/style.css`; pages carry `<body class="vault">`.

## Shared chrome
`scripts/site_chrome.py` holds the one header and footer; `scripts/apply_chrome.py` stamps them onto every
page in `site/` as the last generating step of `scripts/build_all.sh`. Change navigation there only.

## Type and colour
Cormorant Garamond (display), EB Garamond (text), IM Fell English SC (labels, the wordmark) and IM Fell
English italic (map lettering), from Google Fonts. Script samples on the home page load Noto subsets with a
`text=` parameter. Tokens are the `--v-*` custom properties at the top of `vault.css`; each region has one
colour (in `data/atlas.json`) used for pins, lanes, card rules and chips.

## Rules
- Every tile, card and pin that stands for a collection shows that collection's own document image.
- No figure on a page is typed by hand: counts, dates and places come from the catalog and `data/atlas.json`.
- No em dashes, plain copy, no claims the holdings cannot back ("every" only where it is literally true).
