#!/bin/zsh
# Full site build chain. Run from the repo root after any data change.
set -e
cd "$(dirname "$0")/.."
python3 scripts/integrate_collections.py
python3 scripts/import_sinaiticus_ot_rest.py --no-fetch && python3 scripts/sinaiticus_lxx_english.py   # Sinaiticus Old Testament: English made from the Greek
python3 scripts/sync_legacy_rows.py
python3 scripts/fix_sinaiticus_apostolic.py  # Hermas + Barnabas in Sinaiticus: English cut to the Greek on the page
python3 scripts/fix_brenton_paragraphs.py    # Brenton text after a paragraph break inside a verse
python3 scripts/fix_verse_boundaries.py      # clauses the King James prints in the next verse, moved beside their original
python3 scripts/strict_three_parts.py  # owner's rule: nothing shown without photograph + original + English
python3 scripts/build_reading_order.py
python3 scripts/build_compare.py
python3 scripts/render_verified.py
python3 scripts/build_atlas.py        # covers, map, atlas + timeline pages, site/data/atlas.json
python3 scripts/build_og.py           # share image
python3 scripts/build_index.py        # library shelves + collection pages
python3 scripts/build_home.py
[ -f data/paths.json ] && python3 scripts/build_paths.py
python3 scripts/build_search.py
python3 scripts/build_quotes.py
python3 scripts/build_coverage.py     # /coverage/: every important ancient text, in or not, and why (data/canon.json)
python3 scripts/build_sitemap.py
python3 scripts/apply_chrome.py       # one header and footer on every page
python3 scripts/check_collection.py --all
python3 scripts/validate_strict.py
python3 scripts/audit_three_parts.py   # every section: photograph, original, English
python3 scripts/audit_sections.py
python3 scripts/check_links.py
echo "build ok: $(find site -type f | wc -l) files, $(du -sh site | cut -f1)"
