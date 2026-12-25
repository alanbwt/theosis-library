# ben-sira-hebrew: Ben Sira in Hebrew, Genizah manuscript B, chapters 49:12-51:30 (partial)

Built 2026-12-24 by `scripts/import_ben_sira_hebrew.py`. Shelf: Dead Sea Scrolls & Second Temple.

## Contents

| Entry | Manuscript pages | Sections | Images |
|---|---|---|---|
| `verified-ben-sira-hebrew-ms-b-49-51` | MS B, folios B 5 recto to B 7 verso (Schechter and Taylor's numbering; B XIX-XXI at bensira.org) = Cambridge University Library T-S 16.314 and T-S 16.315 | 6 (one per page: 18, 18, 18, 18, 17, 15 lines) | 6 |

1 entry, 6 sections, 104 lines, 6 image files (2.5 MB; every file 2,000 px on its long side or less).
One complete block: the last three leaves of manuscript B, from 49:12 to the end of the book (the close of the
Praise of the Fathers, Simon the high priest, the thanksgiving, the litany "O give thanks", the poem on wisdom,
the subscriptions). Every section has the photograph of that page, the Hebrew of that page line by line, and
Taylor's English of the same lines with the same line numbers. The rest of the Hebrew Ben Sira is not built;
see Gaps.

## Sources

- **Photographs**: Cambridge University Library, Cambridge Digital Library, Cairo Genizah collection:
  T-S 16.314 (https://cudl.lib.cam.ac.uk/view/MS-TS-00016-00314, one leaf, canvases 1r and 1v) and T-S 16.315
  (https://cudl.lib.cam.ac.uk/view/MS-TS-00016-00315, a bifolium, canvases 1r and 1v, each showing two pages).
  IIIF manifests cached in `data/sources/ben-sira-hebrew/cudl/`. One region request per image to the library's
  IIIF image service with a plain HTTP client that names itself; no access control was met. The server's JPEG is
  kept as sent (382-433 KB). Regions and pixel sizes: `data/sources/ben-sira-hebrew/cudl/crops.json`.
- **Photograph terms** (quoted in `scan_license`; the same statement as for `damascus-document`): "... This image
  may be used in accord with fair use and fair dealing provisions, including teaching and research. If you wish to
  reproduce it within publications or on the public web, please contact genizah@lib.cam.ac.uk. ..." Restrictive
  terms; used with credit under spec rule 9. See Open questions.
- **Hebrew**: S. Schechter's text in S. Schechter and C. Taylor, *The Wisdom of Ben Sira: Portions of the Book of
  Ecclesiasticus from Hebrew Manuscripts in the Cairo Genizah Collection presented to the University of Cambridge
  by the Editors* (Cambridge: University Press, 1899), part III, text pages (19)-(24). Internet Archive item
  `wisdomofbensirap00scheuoft` (open, "NOT_IN_COPYRIGHT"), leaves 173 down to 168 (the Hebrew part runs from the
  back of the volume). Public domain: 1899; Schechter died 1915. The scan's OCR holds no Hebrew letters, so the
  six pages were transcribed by hand from the page images (kept in
  `data/sources/ben-sira-hebrew/schechter-taylor1899/pages/`) into `schechter1899_hebrew_B5-B7.txt` (conventions
  in its header). Control: `compare_hebrew_control.py` sets the 752 words against the Hebrew of David Kahana's
  edition as served by Sefaria (from Hebrew Wikisource, CC-BY-SA): 57 differences, each looked up again in the
  page images; all are Kahana's verse letters, corrections or additions. Kahana's text is an edited one and is not
  used in the library.
- **English**: C. Taylor's translation in the same volume, part I, pp. xlv-liii (leaves 52-60 of the scan).
  Public domain: 1899; Taylor died 1908. Transcribed from the page images into
  `taylor1899_translation_B5-B7.txt`. `compare_english.py` sets its 1,649 words against the scan's OCR (5
  differences, all OCR debris: folio marks, a verse number, the Syriac sign) and against Sefaria's digitisation of
  the same edition ("The Wisdom of Ben Sira, Cambridge University Press, 1899", Public Domain): 0 differences.
- **Not usable as text**:
  - bensira.org shows every leaf with a transcription and a translation. Its introduction says these are
    M. Abegg's transcriptions and Abegg and B. H. Parker's translations, "originally produced for Accordance" and
    used by permission of Accordance Software; no open licence is stated. Neither was used. The site was used only
    for its leaf labels (`bensira-org/leaf_labels_B_37-42.json`) and its introduction is kept as the record of its
    terms.
  - Sefaria's Hebrew version of the 1899 edition holds two verses only (3:30-31); its other Hebrew is Kahana's
    edited text.
  - The KJV Apocrypha was not used: it renders the Greek.

## Mapping method

- **Documentary**: Schechter's Hebrew text prints each page of the manuscript as one printed page, line for
  line, with the signature of the page at the foot (B 5r, B 5v, B 6r, B 6v, B 7r, B 7v) and the verses in the
  running head (49.12-50.10; 50.11a-22a; 50.22c-51.5b; 51.6-12c; 51.12c-20d; 51.21-30). Taylor's translation
  follows the Hebrew line for line (two printed lines for the two halves of a manuscript line) and marks the
  folios in the margin. The library catalogue gives the same contents for the shelfmarks (T-S 16.314: Ben Sira
  49:12-50:22; T-S 16.315: 50:22-51:30) and bensira.org lists the same six pages as B XIX recto to B XXI verso.
- **Line numbers** are the lines of the page, counted 1-18 (they are countable on the photograph); both
  transcription files carry them and the importer asserts the Hebrew and English of every page have the same
  number of lines (18, 18, 18, 18, 17, 15). The chapter and verse of every line, as numbered in Schechter's text,
  are listed in each section's `scan_note`.
- **By eye**: all six images were opened and read: first and last lines, line count, and visible features (shelf
  marks, the fold, holes and tears, the marginal letter beside the litany, the blank line on B 7 recto, the lines
  written without a space). What was read is in each section's `scan_note`. Findings:
  - The library's canvas labels do not follow Schechter and Taylor's recto and verso. T-S 16.314 "1v" shows
    B 5 recto (49:12-50:10, with the quire mark at the top) and "1r" shows B 5 verso. T-S 16.315 "1r" shows the
    inner side of the open bifolium (B 6 verso on the right, B 7 recto on the left); "1v" shows the outer side
    (B 7 verso on the right, B 6 recto on the left).
  - Taylor's marginal mark "Fol. B 7 recto" stands one line low; the Hebrew text and the photograph begin that
    page with line (8) of the litany. The lines are divided as in the Hebrew text and on the photograph.
- **Crops**: T-S 16.314, the leaf with a narrow border. T-S 16.315, one page of the open bifolium per image, cut
  at the fold with 40 px of the facing page (regions in the importer's `IMAGES` table).

## Gaps

- **Only folios B 5-7 are built.** The same 1899 volume also gives Hebrew and English for the other Cambridge
  leaves it publishes: manuscript A, folios A 1-4 (T-S 12.863 and T-S 12.864: 3:6-7:29 and 11:34-16:26, eight
  pages of 28-29 long lines) and manuscript B, folios B 1-4 (T-S 16.312 and T-S 16.313: 30:11-33:3 and
  35:11-38:27, eight pages, with marginal readings). The photographs are in the Cambridge Digital Library under
  the same terms (manifests checked) and Taylor's English for all of them is at Sefaria as public domain. They
  were left out because their Hebrew exists only as page images of the 1899 print and has to be transcribed and
  checked by hand; that was done for the closing block only. Adding them would bring the key to 22 images.
- **The Oxford leaves of manuscript B** (Bodleian MS Heb. e. 62, with Cambridge Or. 1102; 39:15-49:11, which
  holds most of the Praise of the Fathers, chapters 44-49) are not built. A. E. Cowley and A. Neubauer, *The
  Original Hebrew of a Portion of Ecclesiasticus* (Oxford, 1897) gives Hebrew and English for them; neither the
  Bodleian photographs nor that edition were fetched or checked in this build.
- Manuscripts C, D, E and F, the Masada scroll and the Qumran fragments are not included.
- Taylor's footnotes and Schechter's notes on the text are not reproduced.
- Not reproduced in the Hebrew: the small marks Schechter prints over letters at three places and the letter פ
  he prints in the margin of B 6 verso (named in the entry notes; the paper is holed at the three places and the
  letter stands in the margin of the manuscript).

## Open questions

- **Photograph terms**: Cambridge University Library asks to be contacted (genizah@lib.cam.ac.uk) about
  reproduction "on the public web". Recorded verbatim, images credited (spec rule 9); whether to write to the
  library before release is the owner's decision.
- **The Hebrew is a hand transcription of a printed edition**, not a digital edition. It was checked against a
  control text and against the photographs, but a second reader has not gone over it. One reading to look at
  again: B 6 recto line 17, where Schechter prints `לאמ[י] .` (the letter inside the brackets is small in the
  print and was read as yod).
- **Schechter's text and the manuscript**: the Hebrew shown is what Schechter printed in 1899 (for example
  `כהניך` at 49:14 and `בכלי` at 50:9), not a new reading of the photographs.
- **Marginal readings**: the library catalogue describes T-S 16.314 as having "interlinear and marginal
  corrections and alternative readings". Schechter's text of these two pages prints none, and none were made out
  on the photographs at the size used here.
- **Date**: "10th century" is the library catalogue's date for both shelfmarks and is quoted as such; it was not
  checked against other literature.
- **Presentation choices**: line numbers of the page rather than verse numbers as the small numbers; the blank
  between half-lines shown as a wide space; `׃` for the two dots at the end of a line; `ייי` kept for the divine
  name; Taylor's black-letter signs shown as (H), (S), (G S).
- **Author row**: a new author id `ben-sira` is defined in the collection file.

## Check results (2026-12-24)

```
$ python3 scripts/check_collection.py ben-sira-hebrew
ben-sira-hebrew: 1 entries, 6 sections, 0 hard failures, 0 warnings

$ python3 scripts/audit_three_parts.py --only ben-sira-hebrew
entries 1  sections 6  collections 1
HARD FAILURES 0   warnings 0   sections whose note admits a missing part 0
```

## Proposed atlas block (`data/atlas.json`, for the integrator)

New place (the same one proposed for `damascus-document`; add once):

```json
"fustat": {"name": "Fustat (Old Cairo)", "lat": 30.006, "lon": 31.231}
```

Collection block:

```json
"ben-sira-hebrew": {"region": "egypt", "place": "fustat",
  "note": "Written in Jerusalem; these leaves come from the Cairo Genizah, the store-room of the Ben Ezra synagogue at Fustat (Old Cairo)",
  "composed": [-200, -175], "copy": [900, 1000], "medium": "codex",
  "cover": "ben-sira-hebrew/bs-b5-recto.jpg", "fit": "cover", "focus": [0.5, 0.4]}
```

If the map should place the work where it was written, the alternative is `"region": "levant"` with the place
used for Jerusalem in `data/atlas.json`, keeping the same note.
