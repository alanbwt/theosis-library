# Aristotle, Constitution of the Athenians (`aristotle-athenian-constitution`)

Built 2026-12-24. Shelf: Greece. Importer: `scripts/import_aristotle_athenian_constitution.py` (re-runnable; image downloads are cached under `data/sources/aristotle-athenian-constitution/iiif/`).

## What is in it

4 entries, 33 sections, 33 image files. One section is one column of the papyrus.

| Entry | Columns | Chapters | Sections |
|---|---|---|---|
| `verified-aristotle-athenian-constitution-roll-1` | 1 to 11 | 1.1 to 29.1 | 11 |
| `verified-aristotle-athenian-constitution-roll-2` | 12 to 24 | 29.2 to 46.1 | 13 |
| `verified-aristotle-athenian-constitution-roll-3` | 25 to 30 | 46.1 to 63.5 | 6 |
| `verified-aristotle-athenian-constitution-roll-4` | 31, 35, 36 | 64.1 to 64.5, 68.2 to 69.2 (end) | 3 |

Status: partial. Chapters 1 to 64 are complete (the last word and a half of chapter 64 excepted, see below), and the close of the work (68.2 to 69) is there. Chapter 64.5 end to chapter 68.2, which is columns 32 to 34, is left out.

## The three parts

**Photograph.** British Library, Papyrus 131 verso (P.Lond.Lit. 108). The Library's own colour photographs, taken from its IIIF image service. Manifest: `https://bl.digirati.io/iiif/ark:/81055/vdc_100058765650.0x000001` (saved as `data/sources/aristotle-athenian-constitution/bl-papyrus-131-manifest.json`); it states "Usage terms: Public Domain". Catalogue record: `https://searcharchives.bl.uk/catalog/040-002104511`. The verso is photographed in five frames (canvases f.6v to f.10v). Each column is cut from its frame as one JPEG, long side 2,000 px, quality 82 (33 files, 19 MB in all, largest 1.2 MB). The image server sometimes returns a cut-off file, so the importer accepts only a JPEG that ends properly and decodes in full.

The 1891 autotype facsimile (22 plates) was also found (archive.org `athnainpoliteiaa00aris`, second edition, June 1891). It was not used: the Library's photographs are in colour, sharper, and public domain by the Library's own statement. The facsimile numbers 37 columns where the Berlin edition and the Library's discs number 36 (its columns 33 to 35 are Berlin 33 and 34).

**Greek.** F. G. Kenyon, *Aristotelis Atheniensium Respublica* (Oxford Classical Texts, 1920), digital text of the Perseus Digital Library, `tlg0086.tlg003.perseus-grc2` (CC BY-SA 4.0). The importer cleans the encoding slips of the digital file and nothing else: parentheses and quotation marks written as stray signs, a question mark standing for the dot under a doubtful letter, and Kenyon's column marks, which came into the file as a stray iota. One line-end hyphen left in the file (48.1, δη- μοσίῳ) is also closed. Angle brackets are words Kenyon adds; double brackets ⟦ ⟧ (two places, 16.10 and 18.2) words he would delete; single square brackets are letters lost on the papyrus (see the next section). The fragments printed after chapter 69 are not on the papyrus and are not used.

**English.** Sir Frederic G. Kenyon's translation as revised for *The Works of Aristotle translated into English*, ed. W. D. Ross, vol. X (Oxford: Clarendon Press, 1920). Public domain (1920; first edition 1891). The text is the Project Gutenberg transcription (ebook 26095). It was compared word by word, by program, with the OCR of the scanned Oxford volume (archive.org `worksofaristotle0000wdro_f0a6`). The transcription drops or misprints a word in a number of places; 31 corrections are applied by the importer (`PG_FIXES`), each one checked against the print: for example "All loans [were] secured", "the Eleven, and [the Exchequer] Clerks", "Athenion" for "Anthemion", "Athens" for "Athena" in the story of Phye, "pubic" for "public", "for [ten?] years", "the [ninth] prytany". One sentence that the transcription places in chapter 69 ("Each juror receives two ballots ...") is a footnote in the print and is removed. Kenyon's footnotes are omitted. Seven square brackets in the English are Kenyon's own ([They were tried], [Strategi], [Hipparchi], [= removal of burdens], [=Thirds], [ten?], [ninth]); all others mark lost words.

## What the papyrus has lost

The Oxford text prints restored letters without any mark. Kenyon's Berlin edition of 1903 encloses them in square brackets, and shows that whole words are gone in columns 1 to 6, 11, 20, 22 and 25 to 31, and in column 35. The first draft disclosed this only for columns 31 and 35.

- **Greek.** The Berlin brackets were read on the page images of that edition (images n17 to n96 of `p2respublicaathe03aris`) and are set on the same letters of the Oxford text (`BERLIN_MARKS` in the importer, which stops if a passage is not found and checks that only brackets are added). Every word found to have lost more than half its letters is marked, and most smaller gaps. For columns 7 to 19, 23 and 24, where gaps are few, not every Berlin page was opened: a program compared the Berlin OCR with the Oxford text and the places it raised were then looked at. A gap whose brackets the OCR missed could remain unmarked there.
- **English.** Where a word that has lost more than half its letters has an English word of its own, that English is in square brackets (`ENGLISH_MARKS`). Lost articles and particles with no English word are listed in `NO_ENGLISH`. The importer stops if any lost word is in neither list. These brackets are this library's; no word of Kenyon's English is changed.
- **Notes.** Each section note names the words of which more than half is lost.
- **Where the two editions fill a gap differently** (48.4, 48.5, 55.1, 63.2, 64.3) the Oxford words stand and the note says what the Berlin edition prints.

## How the columns were mapped

1. The column breaks come from Kenyon's Berlin edition of 1903 (*Supplementum Aristotelicum* III.2, archive.org `p2respublicaathe03aris`), which prints a bar in the text and "p. N" in the margin where each column of the papyrus begins. The first words of every column were read from the page images of that edition.
2. The Oxford text carries its own column marks for columns 2 to 30. The importer recovers them from the digital file and checks that each falls at the same word as the Berlin mark. All 29 agree (the importer prints the list).
3. The British Library has set a small numbered disc above each column. The numbers read on the photographs (3 to 7, 14 to 23, 25 to 29, 35, 36) are the Berlin column numbers.
4. Each column's first line, and its last line where the ink allows, was read on the photograph and matched to the Greek. What was read is written out in every section's note ("Checked on the image: ..."). For 31 of 33 columns the opening words were read; for columns 2 and 22, written in a small quick hand, only a few words of the first line were made out, and the mapping rests on points 1 to 3 and on the neighbouring columns.
5. The English is cut at the phrase nearest each column break. Where Kenyon's word order differs from the Greek, a few words at a break belong to the neighbouring column; each such place is named in the section note.

Column 10 holds only 25 lines of the Aristotle: the lower half of that stretch of papyrus carries part of a commentary on Demosthenes written the other way up, and the picture is cut to the Aristotle.

## Gaps and why

- **Columns 32 to 34 (chapter 64.5 end to 68.2) are not built.** On column 32 the ink is too faded for me to read its first and last lines on the photograph, so the mapping could not be confirmed by eye. Columns 33 and 34 survive as strips; a large share of Kenyon's text there is restoration (part of it from the lexicographers), the Oxford Greek marks 20 gaps in chapter 67, and the English passes over the broken part of that chapter. Rule 12 applies.
- **The last word and a half of chapter 64** (-του εἰληχός) stand at the head of column 32. The Greek of column 31 stops at ἑκάσ-; the English gives the closing sentence whole, with "on which the lot has fallen" in brackets.
- **Columns 31 and 35** are on the damaged fourth roll, with a break running down through most of the lines. 34 of about 250 words in each are lost or mostly lost; those words are bracketed in both columns. If a stricter line is wanted, the `roll-4` entry can be removed from `ROLLS` and its columns from `BOX`; columns 1 to 30 stand on their own.
- The opening of the work was already missing when the papyrus was written; column 1 begins in mid-sentence.

## Open questions

- The comparison of the Gutenberg English with the Oxford print was done against OCR. It finds dropped and changed words well, but a slip that falls where the OCR is itself damaged (page breaks, footnote marks) could remain.
- Numerals in the Greek stand as bare letters (ι for ten), as in the digital file.
- The digital Greek has a misprint in chapter 1 (Ἐπμενίδης); it is left as the source has it.

## Checks

- Second reader, 2026-12-24: 19 of the 33 pictures (columns 1, 3, 5, 8, 10, 12, 14, 16, 19, 20, 22, 24, 25, 27, 28, 30, 31, 35, 36) were looked at again and the legible first and last lines matched to the Greek. No column was misplaced. The picture of column 35 cut off its line ends; it is now wider and shows them.

- `python3 scripts/check_collection.py aristotle-athenian-constitution`: `aristotle-athenian-constitution: 4 entries, 33 sections, 0 hard failures, 0 warnings`
- `python3 scripts/audit_three_parts.py --only aristotle-athenian-constitution`: `HARD FAILURES 0   warnings 0   sections whose note admits a missing part 19` (the count is of notes, not failures: 19 section notes say that letters are lost in breaks, and that of column 31 also says that it stops a word and a half before the end of chapter 64)

## Proposed atlas block (for the integrator)

```json
"aristotle-athenian-constitution": {"region": "greece", "place": "athens", "note": "Written in Aristotle's school at Athens; the papyrus was copied in Egypt",
          "composed": [-330, -322], "copy": [78, 100], "medium": "papyrus",
          "cover": "aristotle-athenian-constitution/col-14.jpg", "fit": "cover", "focus": [0.5, 0.12]}
```

`athens` is already in `"places"`. `copy` is the date range of the British Library's record. The cover is column 14, a narrow column in a clear upright hand, with the Library's disc (14) above it; the focus is set on the first lines.
