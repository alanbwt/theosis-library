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

**Greek.** F. G. Kenyon, *Aristotelis Atheniensium Respublica* (Oxford Classical Texts, 1920), digital text of the Perseus Digital Library, `tlg0086.tlg003.perseus-grc2` (CC BY-SA 4.0). The importer cleans the encoding slips of the digital file and nothing else: parentheses and quotation marks written as stray signs, a question mark standing for the dot under a doubtful letter, and Kenyon's column marks, which came into the file as a stray iota. Angle brackets are words Kenyon adds; square brackets words he would delete. The fragments printed after chapter 69 are not on the papyrus and are not used.

**English.** Sir Frederic G. Kenyon's translation as revised for *The Works of Aristotle translated into English*, ed. W. D. Ross, vol. X (Oxford: Clarendon Press, 1920). Public domain (1920; first edition 1891). The text is the Project Gutenberg transcription (ebook 26095). It was compared word by word, by program, with the OCR of the scanned Oxford volume (archive.org `worksofaristotle0000wdro_f0a6`). The transcription drops or misprints a word in a number of places; 31 corrections are applied by the importer (`PG_FIXES`), each one checked against the print: for example "All loans [were] secured", "the Eleven, and [the Exchequer] Clerks", "Athenion" for "Anthemion", "Athens" for "Athena" in the story of Phye, "pubic" for "public", "for [ten?] years", "the [ninth] prytany". One sentence that the transcription places in chapter 69 ("Each juror receives two ballots ...") is a footnote in the print and is removed. Kenyon's footnotes are omitted. Square brackets in the English are Kenyon's.

## How the columns were mapped

1. The column breaks come from Kenyon's Berlin edition of 1903 (*Supplementum Aristotelicum* III.2, archive.org `p2respublicaathe03aris`), which prints a bar in the text and "p. N" in the margin where each column of the papyrus begins. The first words of every column were read from the page images of that edition.
2. The Oxford text carries its own column marks for columns 2 to 30. The importer recovers them from the digital file and checks that each falls at the same word as the Berlin mark. All 29 agree (the importer prints the list).
3. The British Library has set a small numbered disc above each column. The numbers read on the photographs (3 to 7, 14 to 23, 25 to 29, 35, 36) are the Berlin column numbers.
4. Each column's first line, and its last line where the ink allows, was read on the photograph and matched to the Greek. What was read is written out in every section's note ("Checked on the image: ..."). For 31 of 33 columns the opening words were read; for columns 2 and 22, written in a small quick hand, only a few words of the first line were made out, and the mapping rests on points 1 to 3 and on the neighbouring columns.
5. The English is cut at the phrase nearest each column break. Where Kenyon's word order differs from the Greek, a few words at a break belong to the neighbouring column; each such place is named in the section note.

Column 10 holds only 25 lines of the Aristotle: the lower half of that stretch of papyrus carries part of a commentary on Demosthenes written the other way up, and the picture is cut to the Aristotle.

## Gaps and why

- **Columns 32 to 34 (chapter 64.5 end to 68.2) are not built.** On column 32 the ink is too faded for me to read its first and last lines on the photograph, so the mapping could not be confirmed by eye. Columns 33 and 34 survive as strips; a large share of Kenyon's text there is restoration (part of it from the lexicographers), the Oxford Greek marks 20 gaps in chapter 67, and the English passes over the broken part of that chapter. Rule 12 applies.
- **The last word and a half of chapter 64** (-του εἰληχός) stand at the head of column 32. The Greek of column 31 stops at ἑκάσ-; the English gives the closing sentence whole. This is the one section whose note the audit lists as admitting a missing part.
- **Columns 31 and 35** are on the damaged fourth roll: the papyrus is in pieces with small breaks. The Oxford text prints the letters Kenyon supplies in those breaks without brackets (the Berlin edition marks each). The section notes say so. If the integrator prefers a stricter line, these two sections and column 36 can be dropped by removing the `roll-4` entry from `ROLLS` in the importer; columns 1 to 30 (chapters 1 to 63) stand on their own.
- The opening of the work was already missing when the papyrus was written; column 1 begins in mid-sentence.

## Open questions

- The comparison of the Gutenberg English with the Oxford print was done against OCR. It finds dropped and changed words well, but a slip that falls where the OCR is itself damaged (page breaks, footnote marks) could remain.
- Numerals in the Greek stand as bare letters (ι for ten), as in the digital file.
- The digital Greek has a misprint in chapter 1 (Ἐπμενίδης); it is left as the source has it.

## Checks

- `python3 scripts/check_collection.py aristotle-athenian-constitution`: `aristotle-athenian-constitution: 4 entries, 33 sections, 0 hard failures, 0 warnings`
- `python3 scripts/audit_three_parts.py --only aristotle-athenian-constitution`: `HARD FAILURES 0   warnings 0   sections whose note admits a missing part 1`

## Proposed atlas block (for the integrator)

```json
"aristotle-athenian-constitution": {"region": "greece", "place": "athens", "note": "Written in Aristotle's school at Athens; the papyrus was copied in Egypt",
          "composed": [-330, -322], "copy": [78, 100], "medium": "papyrus",
          "cover": "aristotle-athenian-constitution/col-14.jpg", "fit": "cover", "focus": [0.5, 0.12]}
```

`athens` is already in `"places"`. `copy` is the date range of the British Library's record. The cover is column 14, a narrow column in a clear upright hand, with the Library's disc (14) above it; the focus is set on the first lines.
