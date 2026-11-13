# Gospel of Philip (Nag Hammadi Codex II): `gospel-of-philip`

Importer: `scripts/import_gospel_of_philip.py` (re-runnable; `--force` re-downloads sources and scans;
`--compare` runs the Marcion vs Coptic SCRIPTORIUM line check on the Gospel of Thomas). The same file holds
the shared helpers used by `import_gospel_of_truth.py` and `import_gospel_of_mary.py`.

## Contents

6 entries of six codex pages each, 36 sections (one per codex page, 51 to 86). The whole text is covered:
51.29 (directly after the title of the Gospel of Thomas) to the closing title at 86.18-19.

| Entry | Pages |
|---|---|
| pages-51-56 | 51.29-56.34 |
| pages-57-62 | 57-62 (the theosis passage "you saw the Spirit, you became spirit ..." is 61.29-35) |
| pages-63-68 | 63-68 |
| pages-69-74 | 69-74 |
| pages-75-80 | 75-80 |
| pages-81-86 | 81-86.19 (title 86.18-19) |

## Sources

- **Photographs**: Claremont Colleges Digital Library, Nag Hammadi Archive, IIIF. A-Series negatives (one page
  each), published in *The Facsimile Edition of the Nag Hammadi Codices: Codex II* (Brill 1974), pp. 63-98 per the
  CCDL records (saved in `data/sources/gospel-of-philip/ccdl_item_metadata.json`). Rights: "Physical rights are
  retained by the institution. Copyright is retained in accordance with U. S. Copyright laws." Used with credit
  (spec rule 9).
- **Coptic**: Marcion 1.8 (Milan Konvicka), text package `NagHammadi.msql`, book 108, from SourceForge. The
  project's stated licence is GNU GPL v2. **Marcion does not name the printed edition its Nag Hammadi text was
  keyed from**; its restorations look like those of a standard critical edition, so the underlying edition may be
  in copyright. No openly licensed Coptic text of Philip was found: Coptic SCRIPTORIUM has only Thomas from the Nag
  Hammadi codices; T. P. Brown's Metalogos uses a Latin-font coding with no licence; a Hugging Face repackaging
  is gated behind a contact-details form (not used, spec rule 8). The integrator should decide whether this
  source is acceptable.
- **English**: Mark M. Mattison, *The Gospel of Philip* (gospels.net/philip), dedicated by the translator to the
  public domain. Split at Mattison's own bold page numbers; his headings kept in italics.

## Mapping method

Marcion gives one record per codex line (page, line, text). Its line division was tested on the Gospel of Thomas
in the same codex: all 670 Thomas lines (32.10-51.28) have the same page.line numbers as the Coptic SCRIPTORIUM
edition, and 99.6% of letters agree (most differences are restorations in gaps). Every Philip page photograph
was then read: the first and last line of Philip on each page match the Marcion lines of the same number
(`PAGE_CHECKS` in the importer; the words read are in each section's `scan_note` and each entry's introduction).

Decoding of the ASCII font coding (letter table in `LETTERS`): `\X` = supralinear stroke, `<..>` = overline
(nomina sacra), `/` = the scribe's small stroke or point after a letter (rendered ⳿), `?` = dot under,
`+` = trema, `x` = staurogram ⳨. Bracket codes were identified on the photographs: `[4..]4` = ⟦ ⟧ letters struck
through by the scribe (61.20, 62.15), `[2..]2` = ⟨ ⟩ editor's addition (56.2: the letter is absent on the
photograph), `[1..]1` = ( ) resolution of an abbreviation (72.34: abbreviation stroke after ⲇⲓⲕ),
`[3..]3` = { } editor's deletion, `[12..]12` = \ / letters above the line, `=` = circumflex (55.23, 55.26, 59.3).
Not reproduced: `%14` (paragraph code; no mark on the photographs), `%` (21 places; nothing visible at 55.22,
61.18, 62.15), `%82` (58.14, 83.4; a small mark after the word on the photograph), `@10` (layout code).

Correction from the photograph: Marcion gives the closing title as lines 19 and 20 of page 86; on the
photograph ⲡⲉⲩⲁⲅⲅⲉⲗⲓⲟⲛ stands at the end of line 18 after the last words of the text, and ⲡⲕⲁⲧⲁ ⲫⲓⲗⲓⲡⲡⲟⲥ
is line 19 (`LINE_FIX`).

## Known issues and open questions

- Licence and provenance of the Coptic text (above). This is the main open question.
- The English page sections follow Mattison's page marks, which sit where the translation allows; a sentence
  that crosses a page is split where he marks it.
- `⳿` stands for both the scribe's raised point and his small stroke, which the source does not distinguish.
- A hyphen at a line end is the transcription's convention.
- Many leaves have lost part of their lower half (often at the left); the gaps in the Coptic follow the papyrus.

## Check

`python3 scripts/check_collection.py gospel-of-philip` → 6 entries, 36 sections, 0 hard failures, 0 warnings.
