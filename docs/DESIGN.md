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
English italic (map lettering). Vault pages serve them from the site (`site/assets/fonts/`, `site/css/fonts.css`),
copied from Google Fonts by `scripts/fetch_fonts.py`, with the headline and label faces preloaded. Script samples
on the home page are Noto subsets cut with a `text=` parameter (`site/css/fonts-scripts.css`, loaded without
blocking); the hero and column letters are in `site/css/fonts-glyph.css`. Reading pages still link Google Fonts. Tokens are the `--v-*` custom properties at the top of `vault.css`; each region has one
colour (in `data/atlas.json`) used for pins, lanes, card rules and chips.

## Rules
- Every tile, card and pin that stands for a collection shows that collection's own document image.
- No figure on a page is typed by hand: counts, dates and places come from the catalog and `data/atlas.json`.
- No em dashes, plain copy, no claims the holdings cannot back ("every" only where it is literally true).

## Speed and access (2026-12-09, branch webby-prep)
- Covers: every `covers/<key>.jpg` has WebP copies at 400, 200 and 100 px (`<key>.webp`, `-s.webp`, `-t.webp`),
  written by `build_atlas.webp_covers()`. Generators emit them through `build_atlas.cover_img(src, sizes, alt)`;
  the JavaScript-built tiles use the same `srcset` (`cov()` in `atlas.js` and `timeline.js`). The JPEG stays as `src`.
- Home hero (`particle-hero.js`): its data, fonts and first plate are requested at once; the letters are laid after
  the first paint in slices of a few milliseconds (`buildSliced`). The look is unchanged. `vault.js` no longer
  animates the old lamp when its layers are not on the page.
- Home atlas and timeline start when the reader is within a screen of them, or after four idle seconds (`whenNeeded`).
- Home search runs in a worker (`search-worker.js`, `search-core.js`): English index first, original languages
  merged in after; ranking is identical to the old single index. The index starts loading when the box is touched.
  MiniSearch is served from `site/js/vendor/`.
- Every page starts with a skip link (`site_chrome.SKIP`, target `<main id="main">`), styled in `style.css`.
- File budget: Cloudflare Pages allows 20,000 files; the site is at about 18,500. WebP twins of scan thumbnails
  are made only for the pages that ask (`build_library.thumb_webp`).
