# Sennacherib's Annals (Chicago Prism) - `sennacherib-prism`

Status: built 2026-12-24, complete. 10 entries, 46 sections, 28 image files. Not released (the integrator adds the atlas
block and the key to `data/collections_ready.txt`).

Rebuild: `python3 scripts/import_sennacherib_prism.py` (re-runnable; fetches a source only if its file is missing).

## Contents

The Oriental Institute (Chicago) Prism of Sennacherib, Chicago, ISAC Museum A 2793: six-sided clay prism, Nineveh, dated in
the eponymy of Gahilu (689 BCE). All six columns, 500 lines (i 82, ii 83, iii 81, iv 81, v 88, vi 83 and two date lines).
The ten entries follow the ruled lines that the scribe drew across the columns.

| # | Entry (slug after `verified-sennacherib-prism-`) | Lines | Sections |
|---|---|---|---|
| 1 | `01-titles-of-sennacherib` | i 1-19 | 2 |
| 2 | `02-first-campaign-babylonia` | i 20-64 | 4 |
| 3 | `03-second-campaign-kassites-and-ellipi` | i 65-ii 36 | 5 |
| 4 | `04-third-campaign-hezekiah-of-judah` | ii 37-iii 49 | 9 |
| 5 | `05-fourth-campaign-bit-yakin` | iii 50-74 | 2 |
| 6 | `06-fifth-campaign-mount-nipur-and-ukku` | iii 75-iv 31 | 4 |
| 7 | `07-sixth-campaign-across-the-sea` | iv 32-53 | 3 |
| 8 | `08-seventh-campaign-elam` | iv 54-v 16 | 3 |
| 9 | `09-eighth-campaign-battle-of-halule` | v 17-vi 35 | 9 |
| 10 | `10-armory-at-nineveh-and-date` | vi 36-85 | 5 |

The Hezekiah passage ("like a bird in a cage") is entry 4, sections `iii-18-34` and `iii-35-49`.

## Sources

- **Akkadian**: ORACC RINAP 3, Sennacherib 22 (Q003496; A. K. Grayson and J. Novotny), CC BY-SA 3.0 (page credits; the
  ORACC JSON metadata says CC0). The text printed is the **exemplar 1 row of the RINAP score** (exemplar 1 = A 02793, this
  prism): `https://oracc.museum.upenn.edu/rinap/scores/Q003496/score`. The importer checks it against the master text: the
  two are the same in 499 of 500 lines. In ii 31 the prism lacks the word-sign ŠU.II; the Akkadian follows the prism and
  the section's note says that RINAP's "under the authority of" renders the fuller wording. The exemplar 1 rows have no
  restoration brackets.
- **English**: the RINAP translation of the same text (Grayson and Novotny), CC BY-SA 3.0. RINAP's line markers are kept
  as superscripts in both columns. Sections begin only where RINAP has a marker at a line start, so no clause is moved.
- **Photographs** (two kinds, 28 files):
  1. 22 pieces of the two halftone plates in D. D. Luckenbill, *The Annals of Sennacherib* (OIP 2, Chicago 1924, public
     domain), "Detail of columns I-III / IV-VI of the Oriental Institute Prism of Sennacherib", from the Internet Archive
     scan of the University of Illinois copy (`annalsofsennache00senn`, page images n206 and n208, 400 ppi). Cut at the
     plate's own resolution (about 37 px to a line of writing), nothing enlarged, turned or drawn on. Long sides are
     733 to 1,355 px, below the spec's 1,600 px guide, because nothing is upscaled.
  2. 6 colour photographs of the prism in its case, one per face (Daderot, 2015, Wikimedia Commons, "Six-sided clay prism,
     side 1 ... side 6"), cut to the prism and reduced to 2,000 px. These were already in `data/sources/sennacherib-prism/photos/`
     from an earlier attempt; their SHA-1 values match the Commons files (`commons/allimages.json`).

## Mapping method

1. Luckenbill's plates name the columns (Col. I to Col. VI).
2. The lines of each plate column were counted (row-profile count on the scan after straightening the slope of the lines,
   then checked by eye strip by strip): i 82, ii 83, iii 81, iv 81, v 88, vi 83 plus two date lines in larger writing.
   Ruled lines stand after i 19, i 64, ii 36, iii 49, iii 74, iv 31, iv 53, v 16, vi 35 and vi 83.
3. RINAP gives the same line totals for exemplar 1 and records rulings at exactly those ten places, so RINAP's column and
   line numbers can be read off the plate by counting from the top of a column, a ruled line or the foot of a column.
4. Each plate piece begins and ends at such a landmark or at a counted line. All 22 final pieces were opened and checked
   against the count: first and last line, ruled lines inside and at the edges, the neighbouring line in the upper left
   and lower right corners (the lines climb to the right, so a level cut takes in the starts of the lines just before
   and the ends of the lines just after).
5. Colour photographs: on each, the lines from the top of the face turned to the camera down to its first ruled line
   were counted: 19, 36, 49, 31, 16, 35 on sides 1 to 6, the places of the first rulings of columns i to vi. Side 6 also
   has the ruled line and two date lines at its foot. So side 1 ... side 6 = column i ... vi. (This settles the blocker
   of the earlier attempt.) The colour photographs show a whole face at about 20 px to a line; they place the lines on
   the prism, and the plate piece is the picture to read them on.
6. Every section lists the plate piece that holds its lines, then the colour photograph of that face. The three sections
   that run over a column end list two plate pieces and two colour photographs.

## Gaps

- None on this prism: all 500 lines are published.
- Not included: the Taylor Prism (BM 91032) and the other exemplars. RINAP's lines vi 84B-85B (the Taylor Prism's date,
  691 BCE) are not on this object and are left out.

## Open questions and things to know

- **Daderot licence not re-read.** The earlier note for this key recorded CC0. On 2026-12-24 the Commons API answered
  "too many requests" (shared address), so the file pages were not read again; one listing call did return the file names,
  sizes and SHA-1 values. `scan_license` says "CC0 1.0, as recorded from Wikimedia Commons when the files were downloaded".
  Worth one look at a file page before release.
- **Spelling not collated sign by sign.** The line counts and rulings were checked on the photographs; the wording of each
  line rests on RINAP's exemplar 1 row.
- **Section breaks inside a sentence.** RINAP has no line marker at iv 1, v 1 and vi 1, so three sections run from the foot
  of one column to the top of the next (iii 81-iv 4, iv 60-v 5, v 80-vi 1). The breaks at ii 1 and vi 55 fall inside a
  sentence. Three sections are long (v 35-59, iv 60-v 5, vi 55-83) because RINAP has no marker at a line start and
  sentence start inside them.
- **Audit warnings (2, not failures):** "English may not be English" on `i-43-53` (a list of Aramean tribe names) and
  `vi-84-85` (the date: month, eponym, city). Both are the RINAP English as it stands.
- The RINAP English contains seven long dashes; they are RINAP's and are kept.
- The ISAC PDF of OIP 2 was not used for images (150 ppi plates, and the file is flagged against copying); the Internet
  Archive scan of the printed book was used instead.
- Colour photographs: side 4 is hazy through the glass and side 5 has a shadow across the face.

## Checker results (2026-12-24)

```
python3 scripts/check_collection.py sennacherib-prism
sennacherib-prism: 10 entries, 46 sections, 0 hard failures, 0 warnings

python3 scripts/audit_three_parts.py --only sennacherib-prism
entries 10  sections 46  collections 1
HARD FAILURES 0   warnings 2   sections whose note admits a missing part 0
```

## Proposed atlas block (for the integrator)

`nineveh` is already in `"places"` (lat 36.359, lon 43.153); `mesopotamia` and `clay` exist.

```json
"sennacherib-prism": {"region": "mesopotamia", "place": "nineveh",
  "note": "Written at Nineveh for Sennacherib, king of Assyria; the prism is now in Chicago",
  "composed": [-691, -689], "copy": [-689, -689], "medium": "clay",
  "cover": "sennacherib-prism/a2793-side-3-col-iii-colour.jpg", "fit": "contain", "focus": [0.5, 0.5]}
```

The cover is the colour photograph with column iii (the Hezekiah column) turned to the camera; it is a tall image
(967 x 2,000 px), so `contain` suits it. Check it on a contact sheet before release.
