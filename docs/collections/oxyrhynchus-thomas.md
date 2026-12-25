# oxyrhynchus-thomas: the Greek papyri of the Gospel of Thomas (P.Oxy. 1, 654, 655)

Built by `scripts/import_oxyrhynchus-thomas.py` (re-runnable; `--force` downloads the four images again).
Shelf: Early Christian. Language code `grc`. The Coptic Nag Hammadi text is a separate collection (`gospel-of-thomas`).

## Contents

Three entries, four sections, four image files.

| Entry | Section | Lines | Thomas | Image |
|---|---|---|---|---|
| `verified-oxyrhynchus-thomas-p-oxy-1` | verso | 1-22 (page number ΙΑ) | sayings 26-28 | oxyrhynchus-thomas/poxy1-verso.jpg |
| | recto | 1-22 | sayings 29 (end), 30 with 77, 31-33 | oxyrhynchus-thomas/poxy1-recto.jpg |
| `verified-oxyrhynchus-thomas-p-oxy-654` | column | 1-42 | opening, sayings 1-7 | oxyrhynchus-thomas/poxy654.jpg |
| `verified-oxyrhynchus-thomas-p-oxy-655` | column-i | 1-23 (fragments a, b) | sayings 36-37 | oxyrhynchus-thomas/poxy655.jpg |

## Sources

- **Photographs**
  - P.Oxy. 1: Bodleian Libraries, Digital Bodleian, MS. Gr. th. e. 7 (P), object
    `3c1b64e8-991a-449c-86d4-bc48b80280e1`. IIIF images `e8f88f09-...` (labelled verso) and `8abf8afa-...`
    (labelled recto), region `713,648,4666,6610` (the papyrus in its mount, without ruler and colour chart), 2,000 px
    high. Manifest statement: "Photo: © Bodleian Libraries, University of Oxford. Terms of use: CC BY-NC 4.0".
  - P.Oxy. 654: British Library Papyrus 1531 verso, the British Library's own photograph as uploaded to Wikimedia
    Commons (`File:Preface and Sayings of Jesus - Gospel of Thomas (3rd C), verso - BL Papyrus 1531.jpg`, CC0),
    842 x 2485 px, scaled to 678 x 2000 for the 2,000 px limit.
  - P.Oxy. 655: Harvard, Houghton Library, MS Gr SM4367, IIIF manifest
    `https://nrs.lib.harvard.edu/URN-3:FHCL.HOUGH:1180790:MANIFEST:2`, image `drs:7456518` (written side), region
    `2280,60,2340,3080` (fragments a, b, c), 2,000 px high. Manifest statement: "Provided by Harvard University under
    these terms: https://nrs.lib.harvard.edu/urn-3:hul.ois:hlviewerterms". Recorded in `scan_license`; shown with credit.
- **Greek**: Grenfell and Hunt's uncial transcripts, typed by hand from the Internet Archive page images and
  proofread against enlarged crops: The Oxyrhynchus Papyri I (1898) p. 3 (`oxyrhynchuspapyr01grenuoft`, leaf n26) for
  no. 1; IV (1904) p. 3 (`oxyrhynchuspapyr04gren`, leaf n18) for 654 and pp. 23-24 (leaves n38-n39) for 655. Files in
  `data/sources/oxyrhynchus-thomas/` (`*-dipl.txt`; format in `README.txt`). The counts of dots inside brackets were
  checked by counting the printed dots on the page images.
- **Restored text** (`edition_text`, 654 and 655 only): Grenfell and Hunt's reading text from the same pages
  (IV pp. 3-7 and p. 24), `*-ed.txt`.
- **English**: Grenfell and Hunt's translations on the same pages (I p. 3; IV pp. 4-7 and p. 25), `*-en.txt`.
  Public domain (1898, 1904).

## Mapping method

One photograph per side or column, so the mapping is by reading. Bodleian's "verso" image carries the page number ΙΑ
and opens ΚΑΙ ΤΟΤΕ ΔΙΑΒΛΕΨΕΙϹ (Grenfell and Hunt's Verso 1); the "recto" image opens ΗΝ ΠΤΩΧΙΑ (their Recto 1). The
654 photograph was followed from line 1 to line 42. On the Harvard image the fragments were matched to the editors'
letters by their text: (b) the large piece with two columns, (a) the piece above it, (c) the strip at the upper right.
Lines read on each image are listed in the `scan_note`.

## Rendering

- `original_text`: the editors' transcript in Greek capitals with lunate sigma (Ϲ), one papyrus line per row with
  the edition's line number. `[ ]` letters gone from the papyrus, `.` one missing letter, dot below (U+0323) a
  doubtful letter, bar above (U+0305) as the scribe wrote it, `\ /` letters added above the line, `7` the line-filling
  stroke of P.Oxy. 1 (as printed), `›–` the sign that ends a saying in 654, `‖` the join of fragments (a) and (b) in 655.
- `edition_text` (label "Restored text · Grenfell and Hunt 1904"): lower case with accents, restorations in `[ ]`.
  For 654 it is printed saying by saying as in the edition, so lines 5, 9, 21 and 27 appear twice.
- `text`: one paragraph per passage with the line range as `<sup>` and the editors' heading in italics.

## Gaps and notes

- **P.Oxy. 655 column ii (lines 29-50) and fragments (d)-(h): not published.** Only the first one to five letters of
  each line survive. Grenfell and Hunt translate lines 41-46 alone and that English is almost wholly their restoration
  from Luke 11:52 (19 letters on the papyrus out of about 75), so it fails rule 12. The transcript is kept in
  `data/sources/oxyrhynchus-thomas/poxy655-col2-not-published.txt` in case the integrator rules otherwise. Fragments
  (f) and (h) are no longer at Harvard (library record).
- **P.Oxy. 654 is published although half of every line is restoration.** The left half of all 42 lines is on the
  photograph; the editors' English translates their restored text and marks doubtful supplements with round brackets,
  question marks and dots. This is said in the section's `scan_note`, the introduction and the notes (rules 7 and 12:
  a translation that covers a damaged witness line by line, source brackets kept). Several of the 1904 restorations
  were superseded after the Coptic text was found; no public-domain English of the corrected text exists.
- P.Oxy. 1: text and English are from the 1898 volume, not the first edition of 1897 (which has older readings on the
  recto). The row of dots the edition prints under line 22 of each side is described in the notes, not reproduced.
- The 654 photograph is 842 px wide at source (678 px after scaling to 2,000 px high). It is legible at full size;
  the collotype in Oxyrhynchus Papyri IV, Plate I, is the alternative if a sharper image is wanted.
- Checked but not used: Commons `File:P. Oxy. 654.jpg` (same papyrus, no stated source) and `File:P. Oxy. 655.jpg`
  (no stated source); a second Digital Bodleian object for P.Oxy. 1 (`4faa79a7-...`, a single 35 mm slide image).

## Checks (2026-12-24)

- `python3 scripts/check_collection.py oxyrhynchus-thomas`: 3 entries, 4 sections, 0 hard failures, 0 warnings.
- `python3 scripts/audit_three_parts.py --only oxyrhynchus-thomas`: HARD FAILURES 0, warnings 0.

## Proposed atlas block (for the integrator)

New place:

```json
"oxyrhynchus": {"name": "Oxyrhynchus", "lat": 28.536, "lon": 30.656}
```

Collection:

```json
"oxyrhynchus-thomas": {
  "region": "egypt",
  "place": "oxyrhynchus",
  "note": "Found by Grenfell and Hunt in the rubbish mounds of Oxyrhynchus (el-Bahnasa) in 1897 and 1903",
  "composed": [60, 140],
  "copy": [200, 300],
  "medium": "papyrus",
  "cover": "oxyrhynchus-thomas/poxy1-verso.jpg",
  "fit": "cover",
  "focus": [0.5, 0.3]
}
```
