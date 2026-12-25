# aeschylus-agamemnon: Aeschylus, Agamemnon (1-310 and 1067-1159)

Importer: `scripts/import_aeschylus-agamemnon.py` (re-runnable, `--probe` for text checks only, `--force` to remake images). Sources in `data/sources/aeschylus-agamemnon/`, images in `site/assets/scans/aeschylus-agamemnon/` (10 files).
Shelf: Greece. Author id `aeschylus` (already in `data/authors.json`). Not listed in `data/collections_ready.txt`.

## Contents

| order | entry | sections (one per manuscript page) | pages |
|---|---|---|---|
| 1 | `verified-aeschylus-agamemnon-1-310-the-beacon-and-the-sacrifice-at-aulis` | 8 (1-16, 17-59, 60-103, 104-143, 144-182, 183-226, 227-267, 268-310) | fol. 131r-134v |
| 2 | `verified-aeschylus-agamemnon-1067-1159-cassandra` | 2 (1067-1111, 1112-1159) | fol. 135r-135v |

## Sources

- Photographs: Florence, Biblioteca Medicea Laurenziana, Plut. 32.9 (Medicean manuscript, Aeschylus M, 10th century), fol. 131r-135v. IIIF manifest saved at `data/sources/aeschylus-prometheus/laur32-9-manifest.json`. Terms: access “Pubblico”; by concession of the Ministero della Cultura; reproduced for non-commercial study with credit (Italian Code of Cultural Heritage, art. 108 c. 3-bis), as for the other BML collections.
- The library’s image server refused automated requests (403) from December 2026, after these pages had been fetched. The importer therefore never downloads: it reads `data/sources/aeschylus-agamemnon/photos/<folio>.jpg` (not in git) and checks each file’s proportions against the manifest.
- Greek: Smyth, Aeschylus II (Loeb 1926), Perseus `tlg0085.tlg005.perseus-grc2` (digital text CC BY-SA 4.0).
- English: Smyth, Aeschylus II (Loeb 1926), pp. 7-151, public domain in the United States; Wikisource transcription (CC BY-SA 4.0), saved in `smyth-wikisource-pages.json`. The Perseus English was modernised in 1988 and is used only to number the speeches; none of it is shown.

## Mapping method

- First and last verse of every page read by eye on enlarged, contrast-enhanced crops and identified in Smyth’s Greek; each page’s last verse checked against the next page’s first. Words read are in `PAGES` and in every scan_note. The verses of every page were then compared with the edition for verses left out, moved or written in the margin.
- Smyth’s English has no line numbers. It is cut at the clause nearest each page break (`CUTS`); the words at each cut are quoted in the scan_note.

## Notes and gaps

- Lost leaves: 311-1066 (between fol. 134v and 135r) and 1160-1673 (after 135v). No photograph in this manuscript, so not shown; nothing is filled in from other manuscripts.
- “unhappy that am?” (1138) is left as transcribed.
- Words that the manuscript does not have and that Smyth prints as a whole line are left out of both columns and marked [not in Laur. 32.9] (the shelfmark of this manuscript).
- Lines 311-1066 and 1160-1673 are not shown: the leaves of the Medicean manuscript that held them are lost.
- Slips of the Wikisource transcription are corrected in the English: “ja thousand” (45), a stray quotation mark before “shivered” (64), “whoeoe’er” (160), “Artemis. as” (201), a missing full stop after “audacity” (221), “hardened his δα” for “hardened his heart” (223).
- fol. 131r: The Persians ends above; the Agamemnon begins on the same page.
- fol. 134v: The page ends with verse 310. A later hand has noted in the margin that much is missing (λείπει πολλά): the leaves with verses 311-1066 are lost.
- fol. 135v: The page ends with verse 1159. The following leaves, with verses 1160-1673 and the beginning of the Libation Bearers, are lost.

## Proposed atlas block (for `data/atlas.json`, not added)

```json
{
 "aeschylus-agamemnon": {
  "region": "greece",
  "place": "athens",
  "note": "Staged in Athens",
  "composed": [
   -458,
   -458
  ],
  "copy": [
   950,
   1000
  ],
  "medium": "codex"
 }
}
```
