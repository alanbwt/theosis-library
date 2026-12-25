# aeschylus-eumenides: Aeschylus, Eumenides (complete, 1-1047)

Importer: `scripts/import_aeschylus-eumenides.py` (re-runnable, `--probe` for text checks only, `--force` to remake images). Sources in `data/sources/aeschylus-eumenides/`, images in `site/assets/scans/aeschylus-eumenides/` (20 files).
Shelf: Greece. Author id `aeschylus` (already in `data/authors.json`). Not listed in `data/collections_ready.txt`.

## Contents

| order | entry | sections (one per manuscript page) | pages |
|---|---|---|---|
| 1 | `verified-aeschylus-eumenides-1-298-delphi-and-the-flight-to-athens` | 6 (1-48, 49-96, 97-146, 147-202, 203-249, 250-298) | fol. 159v-162r |
| 2 | `verified-aeschylus-eumenides-299-596-the-binding-song-and-the-trial` | 5 (299-359, 360-420, 421-467, 468-538, 539-596) | fol. 162v-164v |
| 3 | `verified-aeschylus-eumenides-597-787-the-verdict` | 4 (597-643, 644-690, 691-737, 738-787) | fol. 165r-166v |
| 4 | `verified-aeschylus-eumenides-788-1047-the-furies-become-kindly` | 5 (788-847, 848-897, 898-955, 956-1025, 1026-1047) | fol. 167r-169r |

## Sources

- Photographs: Florence, Biblioteca Medicea Laurenziana, Plut. 32.9 (Medicean manuscript, Aeschylus M, 10th century), fol. 159v-169r. IIIF manifest saved at `data/sources/aeschylus-prometheus/laur32-9-manifest.json`. Terms: access “Pubblico”; by concession of the Ministero della Cultura; reproduced for non-commercial study with credit (Italian Code of Cultural Heritage, art. 108 c. 3-bis), as for the other BML collections.
- The library’s image server refused automated requests (403) from December 2026, after these pages had been fetched. The importer therefore never downloads: it reads `data/sources/aeschylus-eumenides/photos/<folio>.jpg` (not in git) and checks each file’s proportions against the manifest.
- Greek: Smyth, Aeschylus II (Loeb 1926), Perseus `tlg0085.tlg007.perseus-grc2` (digital text CC BY-SA 4.0).
- English: Smyth, Aeschylus II (Loeb 1926), pp. 273-371, public domain in the United States; Wikisource transcription (CC BY-SA 4.0), saved in `smyth-wikisource-pages.json`. The Perseus English was modernised in 1988 and is used only to number the speeches; none of it is shown.

## Mapping method

- First and last verse of every page read by eye on enlarged, contrast-enhanced crops and identified in Smyth’s Greek; each page’s last verse checked against the next page’s first. Words read are in `PAGES` and in every scan_note. The verses of every page were then compared with the edition for verses left out, moved or written in the margin.
- Smyth’s English has no line numbers. It is cut at the clause nearest each page break (`CUTS`); the words at each cut are quoted in the scan_note.

## Notes and gaps

- “put in front place of, honour the piety” (545) has a doubtful comma and “detestible” (191) a doubtful spelling; both left as transcribed, not checked on the printed page.
- Words that the manuscript does not have and that Smyth prints as a whole line are left out of both columns and marked [not in Laur. 32.9] (the shelfmark of this manuscript).
- The refrains 354-359 and 372-376 stand once in the manuscript; Smyth prints each a second time after the answering stanza. The second printing is not shown here.
- fol. 162v/163r: the scribe divides a verse between the pages (‹σπευδόμεναι δ᾽ ἀφελεῖν› at the foot of 162v); the section lists both photographs.
- fol. 159v: The play begins at the top of this page; its title, hypothesis and list of characters stand at the end of fol. 159r, after Prometheus Bound.
- fol. 160v: Verse 122 is written at the right of verse 121.
- fol. 162v: Verse 353 is lost: Smyth marks it with metrical signs only, and the English has dots at the same place.
- fol. 169r: The play ends in the upper part of the page with a subscription naming the Eumenides; the Seven Against Thebes begins below.

## Proposed atlas block (for `data/atlas.json`, not added)

```json
{
 "aeschylus-eumenides": {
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
