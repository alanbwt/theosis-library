# Gospel of Truth (Nag Hammadi Codex I): `gospel-of-truth`

Importer: `scripts/import_gospel_of_truth.py` (re-runnable; `--force` re-downloads sources and scans). It
imports the Marcion decoder and the Mattison splitter from `scripts/import_gospel_of_philip.py`.

## Contents

5 entries, 28 sections (one per codex page, 16 to 43). The whole Codex I text is covered: 16.31-43.24.

| Entry | Pages |
|---|---|
| pages-16-21 | 16.31-21.38 |
| pages-22-27 | 22-27 |
| pages-28-33 | 28-33 |
| pages-34-39 | 34-39 |
| pages-40-43 | 40-43.24 |

Not included: the Codex XII fragments of the work (Mattison translates Codex I only).

## Sources

- **Photographs**: Claremont Colleges Digital Library, Nag Hammadi Archive, IIIF. Pages 17-42: A-Series negatives;
  pages 16 and 43: M-Series negatives (September 1974, with a centimetre scale), the archive having no A-Series
  negative of those two pages. All published in *The Facsimile Edition of the Nag Hammadi Codices: Codex I*
  (Brill 1977), pp. 20-47 per the CCDL records (`data/sources/gospel-of-truth/ccdl_item_metadata.json`). Rights:
  "Physical rights are retained by the institution. Copyright is retained in accordance with U. S. Copyright laws."
- **Coptic**: Marcion 1.8 (Milan Konvicka), `NagHammadi.msql`, book 103, GPL v2 project; printed edition not
  named (same open question as for `gospel-of-philip`). One slip in the source coding corrected: 38.3 `<3EI>3` read
  as `[3EI]3` (editor's deletion); the photograph shows ⲛⲉⲉⲓ there, so the ⲉⲓ is on the papyrus.
- **English**: Mark M. Mattison, *The Gospel of Truth* (gospels.net/truth), public domain by the translator's
  statement; split at his bold page numbers; headings kept in italics.

## Mapping method

Page and line numbers from the Marcion records (continuous on every page). The first and last line of every page
were read on the photograph and match the Marcion lines of the same number (`PAGE_CHECKS`; words read are in each
`scan_note`). Bracket codes as for Philip; confirmed here at 21.38 (\ⲛ/ written above the line), 26.36 (ⲡⲛ̄ⲁ
abbreviated on the papyrus, written out as ⲡⲛ(ⲉⲩⲙ)ⲁ), 33.39 (\ⲧ/), 35.1 and 38.3 (the letters in curly brackets
are on the papyrus).

## Known issues and open questions

- Licence and provenance of the Coptic text (see `gospel-of-philip.md`).
- The source uses a colon (:) very often. It is kept as given. At some places it matches a raised point on the
  photograph (18.1, 36.1), at others no point is visible, and some visible points have no colon (16.37). The
  translator notes say this.
- The scribe's diple (>) before some paragraphs (for example 17.1) is not in the source and is not shown; the
  source's paragraph code and one unexplained code at 20.19 are not reproduced.
- The handwritten modern stickers on the glass of some negatives (for example "34" on page 31) disagree with the
  printed labels; the printed labels, the CCDL titles and the text agree.

## Check

`python3 scripts/check_collection.py gospel-of-truth` → 5 entries, 28 sections, 0 hard failures, 0 warnings.
