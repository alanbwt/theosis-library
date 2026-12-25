# lucretius: Lucretius, De rerum natura, Books I-V (Codex Quadratus)

Importer: `scripts/import_lucretius.py` (re-runnable, offline; sources cached in `data/sources/lucretius/`, scans in `site/assets/scans/lucretius/`).
Shelf: Rome. Language code la. Author id `lucretius` (already in `data/authors.json`; no author row added).
Built 2026-12-24.

## Contents

11 entries, 123 sections, 114 image files (one per manuscript page).

| order | entry | sections | manuscript pages |
|---|---|---|---|
| 1 | `verified-lucretius-book-1-lines-1-651-nothing-from-nothing` | 12 | fol. 1r to 6v |
| 2 | `verified-lucretius-book-1-lines-652-1117-the-infinite-universe` | 10 | fol. 7r to 10v, 69r |
| 3 | `verified-lucretius-book-2-lines-1-574-the-motion-of-atoms` | 12 | fol. 10v to 15r, 69v |
| 4 | `verified-lucretius-book-2-lines-575-1174-many-worlds` | 14 | fol. 15v to 20v, 68r, 68v |
| 5 | `verified-lucretius-book-3-lines-1-421-mind-and-soul` | 8 | fol. 20v to 24r |
| 6 | `verified-lucretius-book-3-lines-422-1094-death-is-nothing-to-us` | 13 | fol. 24v to 30v |
| 7 | `verified-lucretius-book-4-lines-1-600-images-and-the-senses` | 12 | fol. 30v to 36r |
| 8 | `verified-lucretius-book-4-lines-601-1287-dreams-and-desire` | 13 | fol. 36v to 42v |
| 9 | `verified-lucretius-book-5-lines-1-424-the-world-had-a-beginning` | 8 | fol. 43r to 46v |
| 10 | `verified-lucretius-book-5-lines-425-927-sky-and-first-life` | 10 | fol. 47r to 51v |
| 11 | `verified-lucretius-book-5-lines-928-1457-the-first-human-beings` | 11 | fol. 51v to 55v, 68v, 69r |

## Sources

- Scans: Leiden University Libraries, VLQ 94 (Codex Quadratus; north-eastern France, 9th century). Photographs and manifest were already in `data/sources/lucretius/` when this build began; nothing was fetched from Leiden. The manifest states Public Domain Mark 1.0.
- Latin: Perseus `phi0550.phi001.perseus-lat1` (CC BY-SA 4.0). Its header does not name the printed source. Compared by script with OCR of five editions it matches Munro's recension (1886): four lines in five identical, the others mostly OCR errors.
- English: W. E. Leonard, Of the Nature of Things (Dutton, 1916; public domain by date), Perseus `phi0550.phi001.perseus-eng1`. Compared line by line with OCR of two archive.org scans of the 1916 book (`ofnatureofthings00lucrrich`, `naturethingsame00leongoog`). Slips on which both scans agree are corrected in `ENG_FIX`.

## Mapping method

- All 114 pages (1r-55v, 68r-69v) were read on enlarged, contrast-enhanced crops: first and last written lines, and the opening words of every line between. The words read are in `PAGES_TEXT`; the importer checks them against the edition.
- Displaced leaves: the scribe left out II.757-806, V.928-979, I.734-785 and II.253-304 and wrote them after Book VI on 68r-69v. Each is shown in its place in the poem with the photograph of the later leaf. The library's description in the manifest records the same four passages.
- Fol. 33v-34r have IV.299-347 in a different order from the edition; the Latin follows the page.
- English cuts: `CUTS`. Leonard's book moves five passages (`MOVED`); they are put back beside their Latin.

## Gaps and notes

- Not in this manuscript, marked in both columns: I.890-891, 1068-1075, 1094-1101; II.42-43, 507-509; III.615, 759, 805, 905, 949, and the words between "gravis atque" and "atque revisit" in III.1066-1067; V.209.
- Words the editor added inside a line are in square brackets in the Latin. Each was looked for on the photograph and is absent (a few were added above the line by a later corrector). They are listed in each scan_note.
- Lines the editor struck out as repetitions are on the page and are in curly brackets. Leonard leaves out most of them; the English says so at the place.
- 33r repeats IV.223-228 and 32v repeats IV.222; printed once.
- 69r-69v have a hole that damages I.782-783 and II.276-278.
- The Latin column is Munro's edition, not a transcription.
- Book VI (fol. 56r-68r) is not built. It would add about 24 images and pass the limit of 120 for a collection; it could be a second collection. Its pages have not been read.

## Limits of the check

Inside each page the opening words of the lines were read, not every word.

## Checker results (2026-12-24)

- `python3 scripts/check_collection.py lucretius`: 11 entries, 123 sections, 0 hard failures, 0 warnings.
- `python3 scripts/audit_three_parts.py --only lucretius`: HARD FAILURES 0, warnings 0, sections whose note admits a missing part 68 (notes on absent lines and on words the editor added).
- `strict_three_parts.fix_entry` run on the eleven entries only, without writing: 0 changes.

## Proposed atlas block (for the integrator)

```json
"lucretius": {"region": "rome", "place": "rome", "note": "Written in Latin in the 50s BCE; this copy was made in north-eastern France",
          "composed": [-55, -55], "copy": [801, 900], "medium": "codex",
          "cover": "lucretius/vlq94-f20v.jpg", "fit": "cover", "focus": [0.5, 0.4]}
```
