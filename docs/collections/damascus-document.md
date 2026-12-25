# damascus-document: The Damascus Document in its two Cairo Genizah manuscripts (complete)

Built 2026-12-24 by `scripts/import_damascus_document.py`. Shelf: Dead Sea Scrolls & Second Temple.

## Contents

| Entry | Manuscript pages | Sections | Images |
|---|---|---|---|
| `verified-damascus-document-ms-a-admonition` | MS A (T-S 10K6), pages 1-8, 21 lines each | 8 (one per page) | 8 |
| `verified-damascus-document-ms-a-laws` | MS A (T-S 10K6), pages 9-16 (23, 23, 23, 23, 22, 22, 18, 19 lines shown) | 8 (one per page) | 8 |
| `verified-damascus-document-ms-b` | MS B (T-S 16.311), page 19 (35 lines) and page 20 (34 lines) | 4 (half pages: 19:1-18, 19:19-35, 20:1-17, 20:18-34) | 4 |

3 entries, 20 sections, 20 image files (9.2 MB; every file 2,000 px on its long side or less).
Every section has the photograph of that page, the Hebrew of that page line by line, and Schechter's
English of the same lines with the same line numbers. Both manuscripts are covered from first page to last.

## Sources

- **Photographs**: Cambridge University Library, Cambridge Digital Library, Cairo Genizah collection.
  T-S 10K6 (https://cudl.lib.cam.ac.uk/view/MS-TS-00010-K-00006, 27 canvases, of which 1r-8v are the 16 pages;
  the remaining canvases, labelled a1r and so on, are further views and are not used) and T-S 16.311
  (https://cudl.lib.cam.ac.uk/view/MS-TS-00016-00311, canvases 1r and 1v). IIIF manifests cached in
  `data/sources/damascus-document/cudl/`. Images come from the library's IIIF image service
  (`images.lib.cam.ac.uk/iiif/<id>.jp2/<region>/<size>/0/default.jpg`), one region request per image with a plain
  HTTP client that names itself; no access control was met. The server's JPEG is kept as sent (it was not
  re-encoded; files are 344-521 KB). Regions and pixel sizes are recorded in
  `data/sources/damascus-document/cudl/crops.json`.
- **Photograph terms** (quoted in `scan_license`): "Provided by Cambridge University Library. ... This image may be
  used in accord with fair use and fair dealing provisions, including teaching and research. If you wish to
  reproduce it within publications or on the public web, please contact genizah@lib.cam.ac.uk. ..." These are
  restrictive terms; the photographs are used with credit under spec rule 9. See Open questions.
- **Hebrew**: ETCBC `dss` Text-Fabric dataset tf/2.0, the commit pinned by the Qumran importers (Abegg, Bowley,
  Cook; CC BY-NC 4.0). The dataset holds the Cairo manuscripts as scroll `CD`: 6,113 words in "fragments"
  1-16, 19 and 20, each word with its page and line. The words of CD are cached in
  `data/sources/damascus-document/etcbc_cd_words.json`; if the cache is absent the importer downloads the feature
  files into `data/sources/damascus-document/etcbc/` and rebuilds it. Rendering as in the Qumran collections
  (`{x}` removed by the editors, `<y>` corrected by the editors, `{{ }}` cancelled by the scribe, `⟨ ⟩` above
  the line, `[ ]` restored, dot below = doubtful), plus `( a )` shown as `(a)` (alternative reading).
  Tried first and not usable: Sefaria (no Damascus Document: the index API answers "No book named") and Hebrew
  Wikisource (the page under מגילות ים המלח does not exist).
- **English**: S. Schechter, *Documents of Jewish Sectaries*, vol. 1: *Fragments of a Zadokite Work* (Cambridge:
  University Press, 1910), translation pp. xxxi-lvi. Internet Archive item `documentsofjewis01scheuoft` (open, not
  a lending copy; "NOT_IN_COPYRIGHT"). Public domain: published 1910, Schechter died 1915. Transcribed by hand
  from the page images into `data/sources/damascus-document/schechter1910/schechter1910_translation.txt`
  (conventions in its header), then compared word by word, both ways, with two independent OCR texts kept in the
  same folder (`compare_with_ocr.py` repeats the comparison): 7,822 words; the only words not matched are nine
  runs of OCR noise at the gutter of the parallel-column pages xl-xliii, and the only OCR words absent from the
  transcription are page marks, paragraph numerals and footnote debris.
- R. H. Charles's translation (1912, and in *Apocrypha and Pseudepigrapha* 1913) is also public domain but was
  not needed: Schechter's is the one keyed line by line to these leaves.

## Mapping method

- **Documentary**: Schechter's edition numbers the pages of the manuscripts themselves. Introduction, pp. ix-x:
  "TEXT A extending from page 1 to 16 (inclusive) consists of eight leaves, or sixteen pages ... The first four
  leaves, or eight pages, count 21 lines on each page ... pp. 9-12 having 23 lines"; "TEXT B, covering pages 19
  and 20, consists of one leaf, or two pages". His English marks every manuscript line with a bar and prints the
  line numbers in the margin, and marks each new page ("Page n"). The ETCBC transcription is keyed to the same
  pages and lines. So page n = the n-th photograph of T-S 10K6 (folio (n+1)/2, recto for odd n), and pages 19
  and 20 = T-S 16.311 1r and 1v.
- **Line numbers**: the transcription file carries `{n}` at each of Schechter's bars. The importer asserts that
  on every page the English line numbers and the Hebrew line numbers are the same list (apart from the four
  lines named under Gaps). A drift check (share of the page's English words against share of its Hebrew words,
  line by line) stays within one line on pages 1-12, 19 and 20; on pages 13-16 the Hebrew carries long
  bracketed restorations that Schechter did not have.
- **By eye**: all 20 images were opened and read. For each, the first and last words of the page (or half
  page), the line count and visible features (folio numbers, stamps, blank spaces, indented lines, torn areas,
  struck-through words) were set against the Hebrew; what was read is in each section's `scan_note`.
  For page 20 line 18 (faint) a close-up at higher resolution was fetched to read the line's first and last
  words (אל רעהו ... ויקשב).
- **Crops**: each image is the library's photograph of one side of a leaf, cut to the leaf with a narrow border
  (regions in the importer's `IMAGES` table, found with a mask of the blue background and checked on a contact
  sheet). The tall leaf of MS B is given as two images a side, cut in the space between two lines (after line
  18 on page 19, after line 17 on page 20); the halves share a strip under 80 px of the full-size photograph,
  so the tails or tops of the neighbouring line's letters show at the cut edge. The text of those two pages is
  divided at the same lines.

## Gaps

- Both manuscripts are shown complete, page by page. The work itself is not complete in them: manuscript A may
  have lost leaves at its beginning, breaks off after page 8 line 21 and again at the foot of page 16; there
  are no pages 17 and 18 (Schechter numbered the leaf of B 19-20).
- **Four Hebrew lines are left out** because Schechter has no English for them (table `OMITTED` in the
  importer; each is named in the scan note of its page): 13:23 (wholly inside square brackets in the
  transcription), 14:23 (a single letter between gaps), 15:19 (a gap, no letter read), 16:20 (two doubtful
  letters, then a restoration). Schechter's notes say of each that the line or lines are "entirely missing".
- The Qumran copies (4Q266-273, 5Q12, 6Q15) are not included: no photographs with a public-domain or open
  English keyed to them were looked for under this key.

## Open questions

- **Photograph terms**: Cambridge University Library asks to be contacted (genizah@lib.cam.ac.uk) about
  reproduction "on the public web". The terms are recorded verbatim and the images are credited, as spec rule 9
  allows; whether to write to the library before release is the owner's decision.
- **Restorations without English** on pages 13-16: where the leaves are torn, the modern transcription fills
  gaps in square brackets (largely from the Qumran copies) while Schechter printed rows of dots. Brackets are
  kept (spec rule 7) and the difference is stated in the entry's introduction and notes. Schechter also read
  some damaged words differently from the modern transcription (for example 14:22, where he translates
  "against Moses").
- **Half-page sections for MS B**: chosen so that the 35-line leaf can be read on a 2,000 px image. The
  alternative is one section per page with one smaller-scale image each.
- **Library catalogue against the photographs**: the catalogue of T-S 16.311 speaks of "two columns labelled 18
  and 19" and gives "34 lines (recto); 35 lines (verso)"; on the photographs the side labelled 1r has 35 lines
  (Schechter's page 19) and 1v has 34 (page 20). The catalogue gives no date for T-S 16.311; the entry quotes
  Schechter's "perhaps the 11th or 12th century".
- **Order of pages**: editors since the Qumran finds place pages 15-16 before page 9. The entries keep the
  order of the leaves as numbered by Schechter and say so in the introduction.
- **Author row**: a new author id `damascus-covenant-community` is defined in the collection file rather than
  reusing `qumran-community`.
- Schechter's "Additions and Corrections to Translation and Notes" (p. lix) are not worked into the English;
  the two that touch the translation (2:10 and 6:2) are quoted in the entry notes.

## Check results (2026-12-24)

```
$ python3 scripts/check_collection.py damascus-document
damascus-document: 3 entries, 20 sections, 0 hard failures, 0 warnings

$ python3 scripts/audit_three_parts.py --only damascus-document
entries 3  sections 20  collections 1
HARD FAILURES 0   warnings 0   sections whose note admits a missing part 0
```

## Proposed atlas block (`data/atlas.json`, for the integrator)

New place (not yet in `"places"`):

```json
"fustat": {"name": "Fustat (Old Cairo)", "lat": 30.006, "lon": 31.231}
```

Collection block:

```json
"damascus-document": {"region": "egypt", "place": "fustat",
  "note": "Both manuscripts come from the Cairo Genizah, the store-room of the Ben Ezra synagogue at Fustat (Old Cairo)",
  "composed": [-150, -50], "copy": [900, 1200], "medium": "codex",
  "cover": "damascus-document/cd-a-p01.jpg", "fit": "cover", "focus": [0.5, 0.4]}
```

If the map should keep the work beside the other scrolls of its shelf instead, the alternative is
`"region": "levant", "place": "qumran"` with the note "Older copies of the same work were found in Qumran Caves
4, 5 and 6; the manuscripts shown come from the Cairo Genizah".
