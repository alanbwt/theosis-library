# Gospel of Mary (Berlin Codex, P. 8502): `gospel-of-mary`

Importer: `scripts/import_gospel_of_mary.py` (re-runnable; `--force` re-downloads sources and scans). It imports
the Marcion decoder and the Mattison splitter from `scripts/import_gospel_of_philip.py`.

## Contents

1 entry (`pages-17-19`), 3 sections: codex pages 17, 18 and 19 (the end of Mary's vision, the objections of
Andrew and Peter, Mary's reply, Levi's defence of her, and the closing title at 19.3-5). **Partial**: the work
survives on pages 7-10 and 15-19; pages 7-10 and 15-16 are not included.

## Sources

- **Photographs**: Staatliche Museen zu Berlin, Agyptisches Museum und Papyrussammlung, scans by Sandra Steiss
  (SMB-digital objects 1388776 and 3555461), on Wikimedia Commons under CC BY-SA 4.0: "Papyrus Berlin
  8502-130-17.jpg" (right half = page 17), "Papyrus Berlin 8502-18-129.jpg" (left half = page 18), "Papyrus Berlin
  8502 (page 19).tif" (3840 px rendering). Cropped to the single page. Page 19 is broken into a left and a
  right fragment; the crop (x 0.43-0.95 of the Commons image, corrected after QC wave 2) keeps both, so the first
  word of 19.2 ('ⲃⲱⲕ', on the left fragment) and the first letter of 'ⲙⲁⲣⲓϩⲁⲙⲙ' (19.5) are on the image.
- **Coptic**: Marcion 1.8 (Milan Konvicka), `CodexAkhmim.msql`, book 820 "Gospel of Mary", GPL v2 project;
  printed edition not named (same open question as for `gospel-of-philip`).
- **English**: Mark M. Mattison, *The Gospel of Mary* (gospels.net/mary), public domain by the translator's
  statement, translated from the Berlin Codex; split at his page numbers.

## Mapping method

Page and line numbers from the Marcion records; each photograph identified by the page numbers in the museum's
file names and by the page numbers ⲓⲍ (17) and ⲓⲏ (18) written on the papyrus. First and last line of each page
read on the photograph (`PAGE_CHECKS`; words in each `scan_note`).

Not reproduced from the source: a code before 17.10 (on the photograph a long paragraph stroke runs below line 9
into the left margin there; the source does not explain its code) and the restoration inside the gap at 19.1, which the source gives in an unreadable symbol
coding; the gap is shown as `[ ]` (Mattison restores "[Levi said these things]").

## Gaps and why

- **Pages 7-10 and 15-16**: no photograph online. BerlPap (berlpap.smb.museum/17878) shows only pages 75 and 78;
  SMB-digital and Commons have only pages 17, 18, 19 and the binding.
- **Greek fragments** (P. Oxy. 3525, P. Rylands 463): not included. Mattison's public domain English covers the
  Coptic only, and no other public domain or open English of the Greek was found. Their Greek text sits in DCLP
  (papyri.info), which is behind a bot check (not bypassed, spec rule 8). Images exist (Manchester for P. Ryl. 463;
  a Commons copy of P. Oxy. 3525), so a Greek entry is possible later if an open English of the fragments turns up.

## Check

`python3 scripts/check_collection.py gospel-of-mary` → 1 entry, 3 sections, 0 hard failures, 0 warnings.
