# aeschylus-suppliants: Aeschylus, Suppliants (complete, 1-1073)

Importer: `scripts/import_aeschylus-suppliants.py` (re-runnable, `--probe` for text checks only, `--force` to remake images). Sources in `data/sources/aeschylus-suppliants/`, images in `site/assets/scans/aeschylus-suppliants/` (19 files).
Shelf: Greece. Author id `aeschylus` (already in `data/authors.json`). Not listed in `data/collections_ready.txt`.

## Contents

| order | entry | sections (one per manuscript page) | pages |
|---|---|---|---|
| 1 | `verified-aeschylus-suppliants-1-285-the-daughters-of-danaus-at-argos` | 5 (1-35, 36-115, 116-189, 190-237, 238-285) | fol. 179r-181r |
| 2 | `verified-aeschylus-suppliants-286-489-the-king-must-choose` | 4 (286-337, 338-386, 387-441, 442-489) | fol. 181v-183r |
| 3 | `verified-aeschylus-suppliants-490-724-the-vote-of-argos` | 4 (490-539, 540-590, 591-641, 642-724) | fol. 183v-185r |
| 4 | `verified-aeschylus-suppliants-725-1073-the-egyptian-herald` | 6 (725-774, 775-853, 854-921, 922-971, 972-1026, 1027-1073) | fol. 185v-188r |

## Sources

- Photographs: Florence, Biblioteca Medicea Laurenziana, Plut. 32.9 (Medicean manuscript, Aeschylus M, 10th century), fol. 179r-188r. IIIF manifest saved at `data/sources/aeschylus-prometheus/laur32-9-manifest.json`. Terms: access “Pubblico”; by concession of the Ministero della Cultura; reproduced for non-commercial study with credit (Italian Code of Cultural Heritage, art. 108 c. 3-bis), as for the other BML collections.
- The library’s image server refused automated requests (403) from December 2026, after these pages had been fetched. The importer therefore never downloads: it reads `data/sources/aeschylus-suppliants/photos/<folio>.jpg` (not in git) and checks each file’s proportions against the manifest.
- Greek: Smyth, Aeschylus I (Loeb 1922, 1927 printing), Perseus `tlg0085.tlg001.perseus-grc2` (digital text CC BY-SA 4.0).
- English: Smyth, Aeschylus I (Loeb 1922, 1927 printing), pp. 3-103, public domain in the United States; Wikisource transcription (CC BY-SA 4.0), saved in `smyth-wikisource-pages.json`. The Perseus English was modernised in 1988 and is used only to number the speeches; none of it is shown.

## Mapping method

- First and last verse of every page read by eye on enlarged, contrast-enhanced crops and identified in Smyth’s Greek; each page’s last verse checked against the next page’s first. Words read are in `PAGES` and in every scan_note. The verses of every page were then compared with the edition for verses left out, moved or written in the margin.
- Smyth’s English has no line numbers. It is cut at the clause nearest each page break (`CUTS`); the words at each cut are quoted in the scan_note.

## Notes and gaps

- 315b, 317b, 317c: Smyth translates verses he supposes lost; there is no Greek, so a marker stands in both columns.
- Verse 774: lost verse marked by Smyth, English sense in brackets kept.
- Words that the manuscript does not have and that Smyth prints as a whole line are left out of both columns and marked [not in Laur. 32.9] (the shelfmark of this manuscript).
- The refrain 162-167 stands once in the manuscript; Smyth prints it a second time after 175. The second printing is not shown here.
- Between 315 and 318 Smyth supposes three lost verses (315b, 317b, 317c) and supplies their sense in the English; there is no Greek for them, so they are not shown.
- The text of the herald's scene (825-910) is badly damaged in the manuscript; editors differ, and Smyth's English there rests on his own reconstruction.
- fol. 179r: The end of the Seven Against Thebes stands above on the same page.
- fol. 186r: Smyth marks one verse as lost at 774 and supplies its sense in brackets in the English.
- fol. 188r: The play ends on this page; below it the scribe wrote τέλος δεδωκὼς Χριστὲ σοὶ χάριν φέρω, “having brought the end, Christ, I give you thanks”.

## Proposed atlas block (for `data/atlas.json`, not added)

```json
{
 "aeschylus-suppliants": {
  "region": "greece",
  "place": "athens",
  "note": "Staged in Athens",
  "composed": [
   -470,
   -459
  ],
  "copy": [
   950,
   1000
  ],
  "medium": "codex"
 }
}
```
