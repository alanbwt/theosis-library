# Nash Papyrus (Cambridge University Library MS Or.233)

Key `nash-papyrus`, prefix `verified-nash-papyrus-`, shelf "Dead Sea Scrolls & Second Temple", importer
`scripts/import_nash_papyrus.py`. Built 2026-12-24.

## Contents (1 entry, 5 sections, 6 image files)

`verified-nash-papyrus-decalogue-shema`: the whole sheet, 24 lines and traces of a 25th, in five groups of lines.

| Section | Lines | Contents | First image |
|---|---|---|---|
| 1-7 | 1-7 | I am the LORD thy God; no other gods; no image; a jealous God | `or233-infrared-lines-01-07.jpg` |
| 8-12 | 8-12 | the name in vain; the Sabbath | `or233-infrared-lines-08-12.jpg` |
| 13-18 | 13-18 | why the Sabbath is kept; father and mother; adultery; murder | `or233-infrared-lines-13-18.jpg` |
| 19-21 | 19-21 | stealing; false witness; coveting; blank space | `or233-infrared-lines-19-21.jpg` |
| 22-25 | 22-25 | heading before the Shema; Hear, O Israel | `or233-infrared-lines-22-25.jpg` |

Every section also carries `or233-colour.jpg`, the colour photograph of the whole sheet in its mount.
Both columns carry the same line numbers (`<sup>n</sup>`, one line of the papyrus per line).

## Sources

**Photographs.** Cambridge University Library, Cambridge Digital Library, MS Or.233.
IIIF manifest `https://cudl.lib.cam.ac.uk/iiif/MS-OR-00233` (cached as `data/sources/nash-papyrus/cudl_manifest.json`).
The manifest lists five images: 1r (colour), Infrared 1, Infrared 2, 1r with colour chart, MSI Triple. Two are used:
image 1 (colour, 6090 x 10048 px) and image 2 (Infrared 1, 7760 x 10328 px). Regions were requested from the library's
IIIF image service (`https://images.lib.cam.ac.uk/iiif/MS-OR-00233-000-0000N.jp2/x,y,w,h/size/0/default.jpg`), which
serves at most 2,000 px a side; downloads are cached in `data/sources/nash-papyrus/cudl/`.

Terms as stated in the manifest: "Provided by Cambridge University Library. ... Images made available for download
are licensed under a Creative Commons Attribution-NonCommercial 4.0 Unported License (CC BY-NC 4.0)". The images are
therefore **not public domain**: non-commercial use with credit to Cambridge University Library.

The item's web page (`https://cudl.lib.cam.ac.uk/view/MS-OR-00233`) answered an automated request with HTTP 403.
Nothing was done to get round it; the manifest and the image service answered normally and are the library's open
interfaces. The page address is kept as `source_url` for readers.

**Hebrew and English.** F. C. Burkitt, "The Hebrew Papyrus of the Ten Commandments", Jewish Quarterly Review 15
(April 1903), pp. 392-408: "Hebrew Text" pp. 394-395, "Translation" pp. 395-396. Public domain (published 1903;
Burkitt died 1935). Copy used: archive.org item `jstor-1450625` (JSTOR Early Journal Content), page images
`https://archive.org/download/jstor-1450625/page/n4.jpg`, `n5.jpg`, `n6.jpg`, cached in
`data/sources/nash-papyrus/burkitt1903/`.

Why Burkitt and not Cook: Burkitt prints the Hebrew line for line with the papyrus (numbered 1-25) and an English
translation of the papyrus text itself with the same line numbers and the same brackets, so the two columns and the
photograph line up line by line. S. A. Cook's first edition (Proceedings of the Society of Biblical Archaeology 25,
1903, pp. 34-56) was looked for on archive.org by title and not found in an open copy; it is not used.

Burkitt's own plate (facing p. 392) is not used as a scan: he says (p. 393) that it is a careful drawing of the
letters made on a photograph.

## Transcription

- Hebrew (`data/sources/nash-papyrus/burkitt1903_hebrew.txt`, format `n|text`): tesseract with the Hebrew model on the
  two printed blocks gave a base (`burkitt1903/ocr_hebrew_p394.txt`, `ocr_hebrew_p395.txt`). Every line was then read
  on the page image at full size, and again in a second separate pass on strips enlarged 1.7 times. The two passes
  agree (0 changes). Against the OCR base there are 16 word-level differences, all OCR faults (line numbers read as
  letters, kaf/bet and dalet/resh confusions, spacing at brackets); they are listed in `ocr_differences.txt`.
  Brackets and the dots above letters were entered by eye.
- Burkitt's dot above a letter stands on 15 letters, nearly all beside a break. He does not explain it. It is
  encoded as U+05C4 (Hebrew mark upper dot) after the letter.
- English (`burkitt1903_english.txt`): read from the page images, then compared word for word with the archive.org
  OCR text (6 differences, all OCR faults or running heads; `ocr_differences_english.txt`). The start of line 11
  and line 25 were checked again on enlarged crops.
- Kept as printed, each with a translator note:
  - line 12, Hebrew restoration `ב[חמתך]` (the word meant is בהמתך, "thy cattle"; the letters are inside his brackets);
  - line 18, Hebrew `תאנף`. On the infrared photograph the word is `תנאף` (nun before aleph, checked on an enlarged
    crop), so the printed form is a misprint. The section note says what the photograph has;
  - line 11, English printed without an opening bracket ("a Sabbath for Jahwe] thy God");
  - line 21, `[Blank]` is Burkitt's own word in both columns.

## Mapping

One sheet; Burkitt's line numbers follow the papyrus line for line. The crops are pixel regions of the library's
full-size images (x, y, width, height):

| File | Image | Region |
|---|---|---|
| `or233-colour.jpg` | 1 (colour) | 1950, 2250, 2550, 4200 |
| `or233-infrared-lines-01-07.jpg` | 2 (Infrared 1) | 1650, 1150, 3800, 2850 |
| `or233-infrared-lines-08-12.jpg` | 2 | 1650, 3900, 3800, 1680 |
| `or233-infrared-lines-13-18.jpg` | 2 | 1650, 5430, 5100, 2000 |
| `or233-infrared-lines-19-21.jpg` | 2 | 1650, 7330, 4300, 1150 |
| `or233-infrared-lines-22-25.jpg` | 2 | 1650, 8430, 3800, 1130 |

Each line group was found on the infrared photograph by counting lines from the top and by reading words. All six
JPEGs were opened with the Read tool; extra close-ups (kept in `cudl/`) were used for lines 13-14, the projecting
fragment at lines 15-19, lines 19-21, line 18 and the lower edge. What was read is recorded in each `scan_note`:
the first and last legible words of every line from 1 to 24 (line 23: last words only), the holes, the unwritten
end of line 21, and the traces of line 25. Every word read on the photograph agrees with Burkitt's text except
`תנאף` in line 18 (above).

Things seen on the photograph that a reader may notice:
- lines 15-19 begin on a fragment that projects to the right; line 15 has only traces there;
- line 20 crosses the join of two pieces and steps down to the left of a hole;
- most lines slope down a little to the left.

## Limits and open points

- **Restorations.** The right edge is torn away at lines 1-14 and 19-25 and the left edge at nearly every line, so
  the beginning and end of almost every line are Burkitt's restoration, printed in his square brackets in both
  columns (spec rule 12). The bracketed words are not on the photograph; each section note says so.
- **Line 25** is almost wholly restored: Burkitt reads three letters (lamed three times, two dotted). On the
  photograph only two tips of tall letters are plain on the lower edge. It is kept inside section 22-25 with that
  statement in the note. If the owner's rule is read strictly, line 25 could be dropped from both columns.
- **Licence.** The photographs are CC BY-NC 4.0, not public domain.
- **Misprints kept.** Lines 12 and 18 are printed as in Burkitt (see above). To print `תנאף` instead, change one
  word in `burkitt1903_hebrew.txt` and the two assertions in the importer, and reword the translator note.
- **Cook's edition** was not obtained, so Burkitt's readings were not compared with Cook's.
- **Not used:** Infrared 2, the colour-chart image and the multispectral image (file budget; Infrared 1 is the
  clearest for reading).
- The transcription was made by one reader in two passes with an OCR cross-check; no second person has proofread it.
- The page was not built or viewed in a browser (builders do not run `build_all.sh`). The Hebrew column is `hbo`
  (right to left); the word `[Blank]` in line 21 is Latin inside that column.

## Checks (2026-12-24)

- `python3 scripts/check_collection.py nash-papyrus`: `nash-papyrus: 1 entries, 5 sections, 0 hard failures, 0 warnings`
- `python3 scripts/audit_three_parts.py --only nash-papyrus`: `HARD FAILURES 0   warnings 0   sections whose note admits a missing part 0`

## Proposed atlas block (for the integrator)

`fayum` already exists under `"places"` in `data/atlas.json`; `egypt` is a region; `papyrus` is a medium.

```json
"nash-papyrus": {"region": "egypt", "place": "fayum",
                 "note": "Bought from a dealer in Egypt by W. L. Nash; said to come from the Fayum",
                 "composed": [-150, -150], "copy": [-150, -150], "medium": "papyrus",
                 "cover": "nash-papyrus/or233-colour.jpg", "fit": "contain", "focus": [0.5, 0.5]}
```

`composed` is the date of this sheet (the library's "middle of second century BCE"); the Commandments themselves
are older. If a cropped cover is wanted, `nash-papyrus/or233-infrared-lines-01-07.jpg` with `"fit": "cover"` shows
the opening lines.
