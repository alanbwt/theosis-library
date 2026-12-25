# aeschylus-libation-bearers: Aeschylus, Libation Bearers (10-1076)

Importer: `scripts/import_aeschylus-libation-bearers.py` (re-runnable, `--probe` for text checks only, `--force` to remake images). Sources in `data/sources/aeschylus-libation-bearers/`, images in `site/assets/scans/aeschylus-libation-bearers/` (24 files).
Shelf: Greece. Author id `aeschylus` (already in `data/authors.json`). Not listed in `data/collections_ready.txt`.

## Contents

| order | entry | sections (one per manuscript page) | pages |
|---|---|---|---|
| 1 | `verified-aeschylus-libation-bearers-10-282-the-tomb-and-the-lock-of-hair` | 6 (10-58, 59-103, 104-148, 149-193, 194-237, 238-282) | fol. 136r-138v |
| 2 | `verified-aeschylus-libation-bearers-283-552-the-lament-and-the-dream` | 6 (283-327, 328-372, 373-416, 417-462, 463-507, 508-552) | fol. 139r-141v |
| 3 | `verified-aeschylus-libation-bearers-553-781-the-plan-and-the-stranger-at-the-door` | 5 (553-596, 597-641, 642-688, 689-736, 737-781) | fol. 142r-144r |
| 4 | `verified-aeschylus-libation-bearers-782-1076-the-killings-and-the-furies` | 7 (782-826, 827-870, 871-915, 916-961, 962-1007, 1008-1052, 1053-1076) | fol. 144v-147v |

## Sources

- Photographs: Florence, Biblioteca Medicea Laurenziana, Plut. 32.9 (Medicean manuscript, Aeschylus M, 10th century), fol. 136r-147v. IIIF manifest saved at `data/sources/aeschylus-prometheus/laur32-9-manifest.json`. Terms: access “Pubblico”; by concession of the Ministero della Cultura; reproduced for non-commercial study with credit (Italian Code of Cultural Heritage, art. 108 c. 3-bis), as for the other BML collections.
- The library’s image server refused automated requests (403) from December 2026, after these pages had been fetched. The importer therefore never downloads: it reads `data/sources/aeschylus-libation-bearers/photos/<folio>.jpg` (not in git) and checks each file’s proportions against the manifest.
- Greek: Smyth, Aeschylus II (Loeb 1926), Perseus `tlg0085.tlg006.perseus-grc2` (digital text CC BY-SA 4.0).
- English: Smyth, Aeschylus II (Loeb 1926), pp. 159-265, public domain in the United States; Wikisource transcription (CC BY-SA 4.0), saved in `smyth-wikisource-pages.json`. The Perseus English was modernised in 1988 and is used only to number the speeches; none of it is shown.

## Mapping method

- First and last verse of every page read by eye on enlarged, contrast-enhanced crops and identified in Smyth’s Greek; each page’s last verse checked against the next page’s first. Words read are in `PAGES` and in every scan_note. The verses of every page were then compared with the edition for verses left out, moved or written in the margin.
- Smyth’s English has no line numbers. It is cut at the clause nearest each page break (`CUTS`); the words at each cut are quoted in the scan_note.

## Notes and gaps

- Lost at the start: 1-9 (editors print them from quotations). Not shown.
- Verse 124 stands on fol. 137v after 164, not on 137r; section 104-148 lists both photographs.
- Words that the manuscript does not have and that Smyth prints as a whole line are left out of both columns and marked [not in Laur. 32.9] (the shelfmark of this manuscript).
- Lines 1-9 are not shown: the leaf that held them is lost, and the editions print them from quotations by other writers.
- The refrains 942-945 and 962-964 stand once in the manuscript; Smyth prints each a second time after the answering stanza. The second printing is not shown here.
- Slips of the Wikisource transcription are corrected in the English: “tales pells” (691), “to. escape” (482), “1 hear” (657), “utter. woe” (875) and “1 still” (1026).
- fol. 142r/142v: the scribe divides a verse between the pages (‹παντόλμους› at the foot of 142r); the section lists both photographs.
- fol. 142v/143r: the scribe divides a verse between the pages (‹λὰξ πέδοι πατουμένας› at the foot of 142v); the section lists both photographs.
- fol. 146r/146v: the scribe divides a verse between the pages (‹μέγα τ᾽ ἀφῃρέθην› at the foot of 146r); the section lists both photographs.
- fol. 136r: The page begins with verse 10: the leaves before it, with the end of the Agamemnon and the beginning of this play, are lost. Its last word, φοβεῖται, is the edition's φοβεῖ- (58) and ται (59).
- fol. 143v: Verses 712-714 (ἄγ᾽ αὐτὸν εἰς ἀνδρῶνας, ὀπισθόπους δὲ τούσδε, κἀκεῖ κυρούντων) are written in the right margin in a smaller hand, beside verses 711-715.
- fol. 147v: The play ends in the upper half of the page with a subscription naming the Choephori; the title, hypothesis and first lines of Prometheus Bound follow.

## Proposed atlas block (for `data/atlas.json`, not added)

```json
{
 "aeschylus-libation-bearers": {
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
