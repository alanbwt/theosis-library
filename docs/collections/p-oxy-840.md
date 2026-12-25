# p-oxy-840: P.Oxy. 840, Fragment of an Uncanonical Gospel

Built by `scripts/import_p-oxy-840.py` (re-runnable; `--force` downloads the two images again).
Shelf: Early Christian. Language code `grc`.

## Contents

One entry, `verified-p-oxy-840-uncanonical-gospel`, two sections, two image files. Complete: all 45 lines.

| Section | Lines | Edition heading | Bodleian image label | Image |
|---|---|---|---|---|
| lines-1-22 | 1-22 | Verso | recto | p-oxy-840/poxy840-lines-1-22.jpg |
| lines-23-45 | 23-45 | Recto | verso | p-oxy-840/poxy840-lines-23-45.jpg |

## Sources

- **Photographs**: Bodleian Libraries, Digital Bodleian, MS. Gr. th. g. 11 (P), object
  `b250073b-9368-4d24-a3ae-abfd819fe9e8` (title "Apocryphal Gospel", P. Oxy. V 840, Trismegistos 64601, 4th century (?),
  parchment). IIIF images `84cb4d63-...` (labelled recto) and `d949a81c-...` (labelled verso), region
  `3760,1300,3640,4200` (the leaf in its mount, without ruler and colour chart), 2,000 px high. Manifest statement:
  "Photo: © Bodleian Libraries, University of Oxford. Terms of use: CC BY-NC 4.0".
- **Greek**: Grenfell and Hunt, The Oxyrhynchus Papyri V (1908), no. 840, reading text, pp. 6-7
  (`pt5oxyrhynchuspa00grenuoft`, leaves n17-n18), typed by hand from the page images and proofread on enlarged
  crops. File `data/sources/p-oxy-840/poxy840-text.txt`. The Internet Archive OCR of the Greek is unusable, so
  nothing was taken from it.
- **English**: the editors' translation, pp. 7-8 (leaves n18-n19), from the OCR text checked against the page
  images. File `data/sources/p-oxy-840/poxy840-en.txt`. Public domain (1908).

## Mapping method

One photograph per side, matched to the edition by reading. The Bodleian labels are the reverse of Grenfell and
Hunt's: the image labelled recto opens ΠΡΟΤΕΡΟΝ ΠΡΟ ΑΔΙΚΗϹΑΙ (edition line 1, heading Verso); the image labelled verso
opens with ΕΝΤΑΥΘΑ ΩΝ ΕΝ ΤΩ ΙΕΡΩ ΚΑΘΑ (line 23, heading Recto). Sections and files are therefore named by line range.
Lines 1-9 and 23-31 were read on the enlarged images and are listed in the `scan_note`s, with the red-ringed points
and red initials the editors describe.

## Rendering

- `original_text`: the editors' reading text in lower case with accents, one line of the leaf per row with the
  edition's line number. `[ ]` restorations (an open bracket runs to the torn end of the line), `( )` abbreviations
  filled out, `< >` letters added by the editors, `.` one missing letter.
- `text`: the edition's single paragraph, divided after line 22 (the turn of the leaf), which falls in mid sentence.

## Gaps and notes

- None in the text: both sides, all 45 lines.
- The editors' separate letter-by-letter transcript (pp. 4-6, unaccented, with the scribe's points and interlinear
  additions) is not transcribed; the reading text gives the same lines. It could be added as a second Greek column.
- The ends of lines 12-22 and the beginnings of lines 31-45 are restored (one lower corner of the leaf is torn away);
  the English translates those restorations. Said in each `scan_note` and in the introduction.
- The find date is not stated in the entry because it is not given on the pages used.

## Checks (2026-12-24)

- `python3 scripts/check_collection.py p-oxy-840`: 1 entries, 2 sections, 0 hard failures, 0 warnings.
- `python3 scripts/audit_three_parts.py --only p-oxy-840`: HARD FAILURES 0, warnings 0.

## Proposed atlas block (for the integrator)

Place `oxyrhynchus` is new and is also proposed in `docs/collections/oxyrhynchus-thomas.md`:

```json
"oxyrhynchus": {"name": "Oxyrhynchus", "lat": 28.536, "lon": 30.656}
```

Collection:

```json
"p-oxy-840": {
  "region": "egypt",
  "place": "oxyrhynchus",
  "note": "Found by Grenfell and Hunt at Oxyrhynchus (el-Bahnasa); published 1908",
  "composed": [100, 200],
  "copy": [300, 400],
  "medium": "codex",
  "cover": "p-oxy-840/poxy840-lines-1-22.jpg",
  "fit": "contain"
}
```
