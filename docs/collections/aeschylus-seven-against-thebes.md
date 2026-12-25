# aeschylus-seven-against-thebes: Aeschylus, Seven Against Thebes (1-1084 without 195)

Importer: `scripts/import_aeschylus-seven-against-thebes.py` (re-runnable, `--probe` for text checks only, `--force` to remake images). Sources in `data/sources/aeschylus-seven-against-thebes/`, images in `site/assets/scans/aeschylus-seven-against-thebes/` (21 files).
Shelf: Greece. Author id `aeschylus` (already in `data/authors.json`). Not listed in `data/collections_ready.txt`.

## Contents

| order | entry | sections (one per manuscript page) | pages |
|---|---|---|---|
| 1 | `verified-aeschylus-seven-against-thebes-1-288-the-city-under-siege` | 6 (1-20, 21-66, 67-116, 117-195, 196-242, 243-288) | fol. 169r-171v |
| 2 | `verified-aeschylus-seven-against-thebes-289-500-the-first-four-gates` | 4 (289-359, 360-408, 409-453, 454-500) | fol. 172r-173v |
| 3 | `verified-aeschylus-seven-against-thebes-501-684-the-last-gates-and-the-two-brothers` | 4 (501-546, 547-592, 593-638, 639-684) | fol. 174r-175v |
| 4 | `verified-aeschylus-seven-against-thebes-685-855-the-curse-fulfilled` | 3 (685-730, 731-796, 797-855) | fol. 176r-177r |
| 5 | `verified-aeschylus-seven-against-thebes-856-1084-the-lament-and-the-burial` | 4 (856-917, 918-1005, 1006-1055, 1056-1084) | fol. 177v-179r |

## Sources

- Photographs: Florence, Biblioteca Medicea Laurenziana, Plut. 32.9 (Medicean manuscript, Aeschylus M, 10th century), fol. 169r-179r. IIIF manifest saved at `data/sources/aeschylus-prometheus/laur32-9-manifest.json`. Terms: access “Pubblico”; by concession of the Ministero della Cultura; reproduced for non-commercial study with credit (Italian Code of Cultural Heritage, art. 108 c. 3-bis), as for the other BML collections.
- The library’s image server refused automated requests (403) from December 2026, after these pages had been fetched. The importer therefore never downloads: it reads `data/sources/aeschylus-seven-against-thebes/photos/<folio>.jpg` (not in git) and checks each file’s proportions against the manifest.
- Greek: Smyth, Aeschylus I (Loeb 1922, 1927 printing), Perseus `tlg0085.tlg004.perseus-grc2` (digital text CC BY-SA 4.0).
- English: Smyth, Aeschylus I (Loeb 1922, 1927 printing), pp. 321-417, public domain in the United States; Wikisource transcription (CC BY-SA 4.0), saved in `smyth-wikisource-pages.json`. The Perseus English was modernised in 1988 and is used only to number the speeches; none of it is shown.

## Mapping method

- First and last verse of every page read by eye on enlarged, contrast-enhanced crops and identified in Smyth’s Greek; each page’s last verse checked against the next page’s first. Words read are in `PAGES` and in every scan_note. The verses of every page were then compared with the edition for verses left out, moved or written in the margin.
- Smyth’s English has no line numbers. It is cut at the clause nearest each page break (`CUTS`); the words at each cut are quoted in the scan_note.

## Notes and gaps

- Verse 195 is on neither 170v nor 171r; replaced by a marker in both columns.
- “own-will” (1059) is left as transcribed.
- Verses 812-821: Chorus in the Perseus Greek, Messenger in Smyth’s English; stated in the note.
- Words that the manuscript does not have and that Smyth prints as a whole line are left out of both columns and marked [not in Laur. 32.9] (the shelfmark of this manuscript).
- Verse 195 is not in this manuscript and is not shown.
- The English of 1059 is left as transcribed (“follow thine own-will”).
- fol. 170r/170v: the scribe divides a verse between the pages (‹πάντως› at the foot of 170r); the section lists both photographs.
- fol. 173r/173v: the scribe divides a verse between the pages (‹πρὶν ἐμὸν ἐσθορεῖν δόμον› at the foot of 173r); the section lists both photographs.
- fol. 169r: The end of the Eumenides stands at the top of the page; the title and list of characters of this play come before the first verse, and an ancient summary (hypothesis) is written below.
- fol. 177r: The manuscript has verse 810 directly after 804; Smyth moves it.
- fol. 178r: The manuscript writes ὀλοὰ λέγειν and ὀλοὰ δ᾽ ὁρᾶν here and again before verse 991.
- fol. 179r: The play ends on this page; the Suppliants begins below.

## Proposed atlas block (for `data/atlas.json`, not added)

```json
{
 "aeschylus-seven-against-thebes": {
  "region": "greece",
  "place": "athens",
  "note": "Staged in Athens",
  "composed": [
   -467,
   -467
  ],
  "copy": [
   950,
   1000
  ],
  "medium": "codex"
 }
}
```
