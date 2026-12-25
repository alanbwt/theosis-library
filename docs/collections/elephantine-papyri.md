# Elephantine Papyri (Aramaic, 5th century BCE)

Key `elephantine-papyri`, prefix `verified-elephantine-papyri-`, shelf "Levant & Israel" (date_sort -410, after
`ketef-hinnom`), importer `scripts/import_elephantine_papyri.py`. Built 2026-12-24.

Shelf: "Levant & Israel" was kept. That shelf holds the documents and inscriptions of Israel and its neighbours in
date order (Gezer, Mesha, Tel Dan, Siloam, Ketef Hinnom), and these papyri are the next documents in that line; the
"Dead Sea Scrolls & Second Temple" shelf begins about 250 BCE with literary texts.

## Contents (8 entries, 34 sections, 34 image files, 404 lines of Aramaic)

| Entry | Text in Cowley 1923 | Lines | Sections | Images | Plates |
|---|---|---|---|---|---|
| `passover-letter` | no. 21, 419 BCE | 11 | 2 | 2 | Sachau Tafel 6 (front, back) |
| `temple-petition` | no. 30, 407 BCE | 30 | 4 | 4 | Sachau Tafeln 1-2 |
| `temple-petition-second-copy` | no. 31 | 29 | 5 | 5 | Sachau Tafel 3 |
| `memorandum-of-bagohi-and-delaiah` | no. 32 | 11 | 1 | 1 | Sachau Tafel 4, left half |
| `mibtahiah-marriage-contract` | no. 15, about 441 BCE | 39 | 4 | 4 | Sayce-Cowley 1906, papyrus G, 4 plates |
| `ahiqar-story` | Ahikar, columns i-v | 78 | 5 | 5 | Sachau Tafeln 40-43 |
| `ahiqar-sayings` | Ahikar, columns vi-xiv | 143 | 9 | 9 | Sachau Tafeln 44-50 |
| `behistun-aramaic` | Behistun, columns i-iv | 63 | 4 | 4 | Sachau Tafeln 52, 54, 55 |

All five things the brief asked for are built, the marriage contract included. Each section has one image, the part
of the plate that holds its lines. Both columns carry Cowley's line numbers.

## Sources

**Photographs.** Collotype plates, that is photographs of the papyri printed in the first editions.

- E. Sachau, *Aramäische Papyrus und Ostraka aus einer jüdischen Militär-Kolonie zu Elephantine* (Leipzig:
  J. C. Hinrichs, 1911), plates volume. archive.org item `aramaischepapyru02sach` (Princeton Theological Seminary
  Library copy; fold-out plates scanned open, in colour). The item has no rights statement; the plates are public
  domain by age. Full-size page scans come from the item's jp2 archive (file number = Tafel + 4) and are cached in
  `data/sources/elephantine-papyri/sachau1911/`. The Toronto copy (`aramischepapyr02sachuoft`) was looked at and
  not used: its fold-outs were scanned folded.
- A. H. Sayce and A. E. Cowley, *Aramaic Papyri Discovered at Assuan* (London: A. Moring, 1906), plates of
  papyrus G. archive.org item `233-urn-nbn-de-hebis-30-1-173784` (Universitätsbibliothek Johann Christian
  Senckenberg, Frankfurt am Main; marked Public Domain Mark 1.0). Page scans 0095-0098, cached in
  `saycecowley1906/`. The plates are bound sideways and are turned 90 degrees clockwise.

No modern museum photograph is used. Open photographs from Berlin or Cairo were not looked for, because the plates
of the first editions cover every text and are public domain.

**Aramaic and English.** A. E. Cowley, *Aramaic Papyri of the Fifth Century B.C.* (Oxford: Clarendon Press, 1923),
public domain (Cowley died 1931). archive.org item `aramaicpapyrioff00ahikuoft` (University of Toronto copy; leaf =
printed page + 35), page images cached in `cowley1923/`. A reader has marked that copy in pencil and blue ink, so
two other open scans of the same edition were used to settle doubtful marks: `gtu_A32400007918240B` (Graduate
Theological Union, cached as `gtu_n<leaf>.jpg`) and `aramaicpapyrioff0000acow` (cached as `princeton_n<leaf>.jpg`).

## Transcription

No clean digital text of Cowley's edition was found, and the archive.org OCR of his square script is unusable. Both
columns were therefore typed from the page images: a tesseract (Hebrew model) pass as a base for the Aramaic and
the archive.org OCR as a base for the English, every line corrected by eye on enlarged crops, then a second,
separate pass over every line. The files are `data/sources/elephantine-papyri/cowley_<group>_aramaic.txt` and
`cowley_<group>_english.txt`; each header records the pages, the method and the corrections of the second pass.

| Group | Texts | Second-pass corrections, Aramaic | English |
|---|---|---|---|
| `c21` | no. 21 | 2 | 4 |
| `c30-32` | nos. 30, 31, 32 | 1 | 2 |
| `c15` | no. 15 | 4 | 1 |
| `ahiqar-a` | Ahikar i-vii | 4 | 1 |
| `ahiqar-b` | Ahikar viii-xiv | 15 | 3 |
| `behistun` | Behistun i-iv | 16 | 1 |

The six groups were typed in parallel by separate worker sessions under one set of conventions
(`TRANSCRIPTION_CONVENTIONS.txt`). After delivery these samples were read again against the page images and agree:
no. 21 all lines; no. 30 lines 4-13; no. 15 lines 1-8; Ahikar lines 37-48 and 202-211; Behistun English lines 9-20
with every italic boundary. An OCR cross-check script was run on nos. 21 and 15 (flags only at numerals and words
above the line). It was not run on the other groups: the machine was too loaded.

Conventions (also in the translator notes of each entry):

- Square brackets are Cowley's restorations; he often prints no bracket at the edge of a line. A line over a letter
  (U+0305) is his mark for a doubtful reading. A row of dots is given as one `…`.
- Numeral signs have no font on the site, so they are written with stand-ins: `/` unit stroke, `\` the thicker
  stroke that closes a group (or stands alone for 1), `¬` 10, `Ʒ` 20, `%` 100 (Behistun only).
- `⟨ ⟩` words written above the line; `+` the dividing mark between sayings in Ahikar; `‖` a wide blank inside a
  line; capitals A to H in Ahikar column xiv are Cowley's piece labels; round brackets in no. 15 line 36 are his.
- English: `<em>` is Cowley's italic (restored words); his footnote marks are left out.

## Mapping

Cowley heads every text with the plate of the first edition. Every section was then found on the plate itself:
printed plate label, Sachau's margin line numbers, first and last legible words, line count. What was read is in
`sections_<group>.json` (`checked`) and is printed in each `scan_note`. Crops are in pixels of the full-size scan
(x0, y0, x1, y1); for no. 15 after turning the page.

| Entry | Section | Lines | Plate | jp2 | Crop | Image |
|---|---|---|---|---|---|---|
| `passover-letter` | 1-7 | 1-7 | Tafel 6 | `0010.jp2` | 120, 280, 2600, 1700 | `c21-passover-letter-front.jpg` |
| `passover-letter` | 8-11 | 8-11 | Tafel 6 | `0010.jp2` | 120, 1930, 2600, 3330 | `c21-passover-letter-back.jpg` |
| `temple-petition` | 1-8 | 1-8 | Tafel 1 | `0005.jp2` | 700, 300, 4660, 1880 | `c30-lines-1-8.jpg` |
| `temple-petition` | 9-17 | 9-17 | Tafel 1 | `0005.jp2` | 700, 1830, 4660, 3330 | `c30-lines-9-17.jpg` |
| `temple-petition` | 18-22 | 18-22 | Tafel 2 | `0006.jp2` | 700, 280, 4600, 1600 | `c30-lines-18-22.jpg` |
| `temple-petition` | 23-30 | 23-30 | Tafel 2 | `0006.jp2` | 700, 1565, 4600, 3350 | `c30-lines-23-30.jpg` |
| `temple-petition-second-copy` | 1-7 | 1-7 | Tafel 3 | `0007.jp2` | 180, 240, 2600, 1765 | `c31-lines-1-7.jpg` |
| `temple-petition-second-copy` | 8-15 | 8-15 | Tafel 3 | `0007.jp2` | 180, 1740, 2600, 3440 | `c31-lines-8-15.jpg` |
| `temple-petition-second-copy` | 16-21 | 16-21 | Tafel 3 | `0007.jp2` | 2760, 190, 5200, 1625 | `c31-lines-16-21.jpg` |
| `temple-petition-second-copy` | 22-26 | 22-26 | Tafel 3 | `0007.jp2` | 2760, 1600, 5200, 2775 | `c31-lines-22-26.jpg` |
| `temple-petition-second-copy` | 27-29 | 27-29 | Tafel 3 | `0007.jp2` | 2760, 2780, 5200, 3540 | `c31-lines-27-29.jpg` |
| `memorandum-of-bagohi-and-delaiah` | 1-11 | 1-11 | Tafel 4 | `0008.jp2` | 265, 70, 1820, 2540 | `c32.jpg` |
| `mibtahiah-marriage-contract` | 1-11 | 1-11 | Sayce-Cowley "PAPYRUS G, 1-11. No. 37110 in the Cairo Museum." | `0095.jp2` | 1760, 980, 5100, 3370 | `c15-lines-1-11.jpg` |
| `mibtahiah-marriage-contract` | 12-20 | 12-20 | Sayce-Cowley "PAPYRUS G, 11-20." | `0096.jp2` | 1740, 1160, 5080, 3310 | `c15-lines-12-20.jpg` |
| `mibtahiah-marriage-contract` | 21-31 | 21-31 | Sayce-Cowley "PAPYRUS G, 21-31" | `0097.jp2` | 1730, 920, 5070, 3450 | `c15-lines-21-31.jpg` |
| `mibtahiah-marriage-contract` | 32-39 | 32-39 | Sayce-Cowley "PAPYRUS G, 29-39" | `0098.jp2` | 1830, 920, 5210, 3520 | `c15-lines-32-39.jpg` |
| `ahiqar-story` | col-1 | 1-16 | Tafel 40 | `0044.jp2` | 1100, 60, 4220, 3720 | `ahiqar-col-01.jpg` |
| `ahiqar-story` | col-2 | 17-31 | Tafel 41 | `0045.jp2` | 300, 170, 2330, 3520 | `ahiqar-col-02.jpg` |
| `ahiqar-story` | col-3 | 32-48 | Tafel 42 | `0046.jp2` | 190, 170, 2420, 3560 | `ahiqar-col-03.jpg` |
| `ahiqar-story` | col-4 | 49-63 | Tafel 43 | `0047.jp2` | 1440, 150, 4800, 3560 | `ahiqar-col-04.jpg` |
| `ahiqar-story` | col-5 | 64-78 | Tafel 43 | `0047.jp2` | 330, 150, 1560, 3560 | `ahiqar-col-05.jpg` |
| `ahiqar-sayings` | col-6 | 79-94 | Tafel 44 | `0048.jp2` | 620, 180, 4260, 3520 | `ahiqar-col-06.jpg` |
| `ahiqar-sayings` | col-7 | 95-110 | Tafel 45 | `0049.jp2` | 460, 140, 4640, 3540 | `ahiqar-col-07.jpg` |
| `ahiqar-sayings` | col-8 | 111-125 | Tafel 46 | `0050.jp2` | 945, 0, 4360, 3860 | `ahiqar-col-08.jpg` |
| `ahiqar-sayings` | col-9 | 126-141 | Tafel 47 | `0051.jp2` | 1578, 207, 4890, 3544 | `ahiqar-col-09.jpg` |
| `ahiqar-sayings` | col-10 | 142-158 | Tafel 47 | `0051.jp2` | 233, 207, 1733, 3544 | `ahiqar-col-10.jpg` |
| `ahiqar-sayings` | col-11 | 159-172 | Tafel 48 | `0052.jp2` | 1577, 0, 5047, 3759 | `ahiqar-col-11.jpg` |
| `ahiqar-sayings` | col-12 | 173-190 | Tafel 48 | `0052.jp2` | 158, 0, 2234, 3470 | `ahiqar-col-12.jpg` |
| `ahiqar-sayings` | col-13 | 191-207 | Tafel 49 | `0053.jp2` | 712, 152, 4016, 3507 | `ahiqar-col-13.jpg` |
| `ahiqar-sayings` | col-14 | 208-223 | Tafel 50 | `0054.jp2` | 778, 130, 4280, 3580 | `ahiqar-col-14.jpg` |
| `behistun-aramaic` | 1-15 | 1-15 | Tafel 52 | `0056.jp2` | 650, 40, 4010, 3640 | `behistun-col-1.jpg` |
| `behistun-aramaic` | 16-32 | 16-32 | Tafel 54 | `0058.jp2` | 2235, 70, 3960, 3520 | `behistun-col-2.jpg` |
| `behistun-aramaic` | 33-49 | 33-49 | Tafel 54 | `0058.jp2` | 1040, 70, 2235, 3350 | `behistun-col-3.jpg` |
| `behistun-aramaic` | 50-63 | 50-63 | Tafel 55 | `0059.jp2` | 2200, 70, 3900, 3480 | `behistun-col-4.jpg` |

Plate labels read: Tafel 1 "P. 1 Vorderseite (1-17)", Tafel 2 "P. 1 Rückseite (18-30)", Tafel 3 "P. 2 Vorderseite"
and "Rückseite", Tafel 4 "P. 3" (the right half, "P. 5", is another papyrus and is outside the crop), Tafel 6 "P. 6
Vorderseite" and "Rückseite", Tafeln 40-50 "P. 49" to "P. 59", Tafel 52 "P. 61 Vorderseite", Tafel 54 "P. 62
Vorderseite" (Kol I, Kol II), Tafel 55 "P. 62 Rückseite" (Kol I). Line numbers: in nos. 30, 31, 32 and Behistun
column i Sachau's margin numbers equal Cowley's; in no. 21 Cowley's are one higher; in Ahikar and Behistun ii-iv
Sachau numbers each column from 1 and Cowley numbers straight through (the offset is in each note).

All 34 crops were opened and looked at after the build (labels, margin numbers, line counts). The four thin strips
first cut for the front of no. 30 were merged into two sections (lines 1-8, 9-17) so that no image is under 500 px
on its short side.

## Gaps and things left out

- **Ahikar column xiii, pieces c and d.** Cowley prints six short rows for them (197* to 200* and two unnumbered)
  with no translation. Left out (no English). Piece c's letters also stand in his lines 197-200, which are kept.
- **Behistun, second copy and loose fragments.** Cowley prints, without translation, plate 56 (3) lines 18* to 28*,
  Sachau p. 203 no. 7, and plate 56 (8); plates 56 and 57 are otherwise only discussed in his notes. Left out
  (no English). Tafel 55 Kol II is Cowley no. 61, a different text, and is not part of this entry.
- **Lines with no translatable text.** Where Cowley translates a line only as dots (Ahikar 179-183, 195, 212, 220;
  Behistun 55, 63) both columns are given as he prints them.
- **Restorations.** 30 of the 34 section notes say that bracketed letters are not on the photograph. They are
  heaviest in Behistun (columns ii and iii: about 62% and 70% of the Aramaic letters are restored from the
  Babylonian version), in no. 31 (the lost end of every line, restored from no. 30) and in no. 21 (the right part
  of most lines; the word Passover itself is in a restoration). The introductions say so.
- **Not attempted:** the rest of Cowley's 87 numbers, the ostraca, and the Brooklyn papyri (Kraeling 1953, not
  public domain). Cowley's commentary is not reproduced.

## Open points

- **Behistun column iv** (Tafel 55): the plate is very dark. Matched on it: plate label, margin numbers, 14 lines
  with the blank after the ninth, the words מן כדבן in line 51 and letters of line 63. No word of line 50 could
  be matched. Cowley himself mostly follows Ungnad's reading for this column. The mapping to the plate is certain;
  the legibility is poor. Drop this one section if the rule is read to require a legible photograph.
- Behistun column iii lines 47-49, Ahikar column xi line 1 (last word), column xii (lower block) and column xiv
  lines 15-16: found on the plate by position and partial reading, not letter by letter (said in the notes).
- Ahikar column xii: Sachau's margin numbers leave two lost lines where Cowley counts three (181-183).
- Cowley's lines 16 and 31 of Ahikar, line 1 of no. 15 and line 1 of no. 21 are traces only on the plates.
- No. 30 line 30 (last words, on a crack) and no. 31 line 21 (last words, rubbed) could not be read on the plate.
- No. 31: the papyrus is named by Sachau's number and the Berlin inventory number of 1911 (P. 13496); its present
  home was not checked.
- Cowley's text is of 1923; Porten and Yardeni (TAD) read some passages differently. Said in the translator notes.
- Each group was typed by one reader in two passes; no second person has proofread it.
- The pages were not built or viewed in a browser. The numeral stand-ins sit inside right-to-left lines; `Ʒ` is a
  Latin letter, so the display of numeral groups should be looked at once on the built page.

## Checks (2026-12-24)

- `python3 scripts/check_collection.py elephantine-papyri`: `elephantine-papyri: 8 entries, 34 sections, 0 hard failures, 0 warnings`
- `python3 scripts/audit_three_parts.py --only elephantine-papyri`: `HARD FAILURES 0   warnings 0   sections whose note admits a missing part 30`

## Proposed atlas block (for the integrator)

`egypt` is a region and `papyrus` a medium in `data/atlas.json`. There is no place for Elephantine yet; one is
proposed (the island at Aswan).

```json
"places":      "elephantine": {"name": "Elephantine", "lat": 24.085, "lon": 32.886}

"collections": "elephantine-papyri": {"region": "egypt", "place": "elephantine",
                 "note": "Papers of the Jewish garrison on the island of Elephantine at Aswan, found there between 1893 and 1908",
                 "composed": [-441, -400], "copy": [-441, -400], "medium": "papyrus",
                 "cover": "elephantine-papyri/c32.jpg", "fit": "contain", "focus": [0.5, 0.5]}
```

`composed` is the span of the dated papers built here (no. 15 about 441 BCE, no. 30 in 407 BCE). Ahikar and the
Behistun text are older works; these copies are of the 5th century BCE. `c32.jpg` is the one papyrus shown whole
with its four edges. For a wide cover, `elephantine-papyri/c30-lines-1-8.jpg` with `"fit": "cover"` shows the
opening of the petition.
