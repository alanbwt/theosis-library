# aeschylus-persians: Aeschylus, Persians (complete, 1-1076)

Importer: `scripts/import_aeschylus-persians.py` (re-runnable, `--probe` for text checks only, `--force` to remake images). Sources in `data/sources/aeschylus-persians/`, images in `site/assets/scans/aeschylus-persians/` (25 files).
Shelf: Greece. Author id `aeschylus` (already in `data/authors.json`). Not listed in `data/collections_ready.txt`.

## Contents

| order | entry | sections (one per manuscript page) | pages |
|---|---|---|---|
| 1 | `verified-aeschylus-persians-1-252-the-elders-and-the-queens-dream` | 6 (1-30, 31-77, 78-121, 122-166, 167-208, 209-252) | fol. 119r-121v |
| 2 | `verified-aeschylus-persians-253-571-the-battle-of-salamis` | 7 (253-296, 297-340, 341-384, 385-429, 430-473, 474-517, 518-571) | fol. 122r-125r |
| 3 | `verified-aeschylus-persians-572-875-the-ghost-of-darius` | 7 (572-615, 616-659, 660-705, 706-748, 749-791, 792-834, 835-875) | fol. 125v-128v |
| 4 | `verified-aeschylus-persians-876-1076-the-return-of-xerxes` | 5 (876-920, 921-964, 965-1006, 1007-1052, 1053-1076) | fol. 129r-131r |

## Sources

- Photographs: Florence, Biblioteca Medicea Laurenziana, Plut. 32.9 (Medicean manuscript, Aeschylus M, 10th century), fol. 119r-131r. IIIF manifest saved at `data/sources/aeschylus-prometheus/laur32-9-manifest.json`. Terms: access “Pubblico”; by concession of the Ministero della Cultura; reproduced for non-commercial study with credit (Italian Code of Cultural Heritage, art. 108 c. 3-bis), as for the other BML collections.
- The library’s image server refused automated requests (403) from December 2026, after these pages had been fetched. The importer therefore never downloads: it reads `data/sources/aeschylus-persians/photos/<folio>.jpg` (not in git) and checks each file’s proportions against the manifest.
- Greek: Smyth, Aeschylus I (Loeb 1922, 1927 printing), Perseus `tlg0085.tlg002.perseus-grc2` (digital text CC BY-SA 4.0).
- English: Smyth, Aeschylus I (Loeb 1922, 1927 printing), pp. 109-205, public domain in the United States; Wikisource transcription (CC BY-SA 4.0), saved in `smyth-wikisource-pages.json`. The Perseus English was modernised in 1988 and is used only to number the speeches; none of it is shown.

## Mapping method

- First and last verse of every page read by eye on enlarged, contrast-enhanced crops and identified in Smyth’s Greek; each page’s last verse checked against the next page’s first. Words read are in `PAGES` and in every scan_note. The verses of every page were then compared with the edition for verses left out, moved or written in the margin.
- Smyth’s English has no line numbers. It is cut at the clause nearest each page break (`CUTS`); the words at each cut are quoted in the scan_note.

## Notes and gaps

- In 961-966 the English order is the reverse of the Greek across the break 129v/130r; stated in both notes.
- Words that the manuscript does not have and that Smyth prints as a whole line are left out of both columns and marked [not in Laur. 32.9] (the shelfmark of this manuscript).
- The queen is called Atossa in Smyth's edition and translation; the name is not in the text of the play.
- One slip of the Wikisource transcription is corrected in the English: “the shivered” is printed “they shivered” (415-416).
- fol. 119r/119v: the scribe divides a verse between the pages (‹ἐσθλὸς ἰμαῖος› at the foot of 119r); the section lists both photographs.
- fol. 125r/125v: the scribe divides a verse between the pages (‹δακνάζου› at the foot of 125r); the section lists both photographs.
- fol. 126r/126v: the scribe divides a verse between the pages (‹κροκόβαπτον› at the foot of 126r); the section lists both photographs.
- fol. 128v/129r: the scribe divides a verse between the pages (‹εὐχόμεναι› at the foot of 128v); the section lists both photographs.
- fol. 120r: The manuscript has verses 107-114 before 93-106; Smyth prints 93-106 first.
- fol. 125r: Verses 552-561 are written in the right margin in a smaller hand.
- fol. 129v: In verses 961-966 the order of the English is not that of the Greek: “I left them, cast forth in death from a Tyrian ship” (961-964) is printed after “dashing against its rugged strand” (965-966).
- fol. 130r: In verses 961-966 the order of the English is not that of the Greek: “I left them, cast forth in death from a Tyrian ship” (961-964) is printed after “dashing against its rugged strand” (965-966).
- fol. 131r: The play ends in the upper part of the page; the Agamemnon begins below.

## Proposed atlas block (for `data/atlas.json`, not added)

```json
{
 "aeschylus-persians": {
  "region": "greece",
  "place": "athens",
  "note": "Staged in Athens",
  "composed": [
   -472,
   -472
  ],
  "copy": [
   950,
   1000
  ],
  "medium": "codex"
 }
}
```
