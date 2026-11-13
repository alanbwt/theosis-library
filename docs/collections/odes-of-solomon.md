# Odes of Solomon (key `odes-of-solomon`)

Built 2026-11-12 by `scripts/import_odes_of_solomon.py`.

## Contents

One entry, `verified-odes-of-solomon-odes-3-42`, 40 sections (Odes 3 to 42, one section per Ode), 62 page
images (Rylands Syriac MS 9, fol. 1a-31b, from the 1916 photographic facsimile; 33 MB).

## Sources

| Layer | Source | Terms |
|---|---|---|
| Photographs | Manchester, John Rylands Library, Syriac MS 9 (Harris's codex H, 15th-16th c.), every page reproduced in photographic facsimile in J. R. Harris and A. Mingana, The Odes and Psalms of Solomon I (Manchester 1916), archive.org `odespsalmsofsolo01harruoft` leaves 68-129 | public domain (1916); credit the John Rylands Library |
| Syriac | Digital Syriac Corpus files 146-185 (syriaccorpus.org), text of J. H. Charlesworth, The Odes of Solomon: The Syriac Texts (1973) | "The Syriac base text is in the public domain"; TEI by James E. Walters, CC BY 4.0 |
| English | J. Rendel Harris, The Odes and Psalms of Solomon, 2nd ed. (Cambridge 1911), pp. 89-136, archive.org `odespsalmsofsolo00harruoft` | public domain |

The Rylands manuscript is not digitised (Manchester Digital Collections lists it among Syriac manuscripts not yet
online), so the 1916 collotype plates are used (rule 5: photographic facsimile plates of the object).

## Mapping method

- Documented: each plate carries a printed caption with its Ode and verse range (e.g. leaf 110 "Odes of Solomon,
  xii. 11-xiv. 1"); all 62 captions were read by OCR from the plates and are in the table `PLATES`. An Ode links to
  every plate whose caption range includes it.
- Checked on the images: the manuscript's folio numbers written in pencil on the plates (1a, 1b, 2a ... ; e.g. leaf
  129 = 1a, leaf 110 = 10b) agree with the plate order, and the opening words of Odes 7, 14, 23, 29, 38, 39 and 42
  were read on the plates (`SPOT_CHECKS`). Odes 23, 29 and 38 open on the first line of a page (fol. 17b, 22b,
  27a). Odes 7, 14, 39 and 42 open at the foot of a page, after a faded rubric: 7 on the last line of fol. 3b,
  14 on the second-to-last line of 10b, 39 on the second-to-last line of 28a, 42 on the last line of 30a; each
  runs on to the next page (4a, 11a, 28b, 30b). This matches the captions, which end those pages at verse 1 of
  the Ode ("vi.9-vii.1", "xii.11-xiv.1", "xxxviii.15-xxxix.1", "xli.8-xlii.1"). Corrected after QC wave 2
  (2026-11-12): an earlier version said these four Odes open at the top of the following page. The page lists
  were already right, because every plate whose caption range includes an Ode is linked.
- Not checked individually: the other 33 Ode openings. Their placement rests on the facsimile captions. Reading the
  15th-century Serto hand at plate resolution was slow and uncertain, so a full page-by-page reading was not done.

## Text notes

- Syriac: the corpus files are marked "uncorrected transcription". The text is given as in the corpus, with
  Charlesworth's vowel signs, punctuation, parentheses and verse numbers; Ode 8 verse 5 has no Syriac in the corpus
  and is shown as a gap; the bracketed words at the start of Ode 3 are an editorial restoration (noted in the section).
- The caller's brief asked for Harris's own Syriac. It was read by OCR (Tesseract syr) from Harris 1911 (archive.org leaves 224-253) and
  aligned with the corpus text: 3,529 of 4,347 words (81%) agree letter for letter, and the differences sampled were
  mostly OCR errors (split words, superscript verse numbers read as letters). Proofreading Harris's printed Syriac word
  by word to the library's standard was not possible in this session, so the corpus text is used and attributed to
  Charlesworth. The manuscript itself is unvocalised.
- English: transcribed in this session from the 1911 page images. Two OCR readings (Tesseract and the archive.org
  ABBYY text) were aligned, and then every Ode was read against its page image line by line, with Harris's verse
  numbers taken from the print (`data/sources/odes-of-solomon/harris1911-english.txt`; JSON form in
  `harris1911-english.json`). Harris's footnote numbers are omitted; his brackets and half brackets (⌜ ⌝, words added
  in translation) are kept. Spacing before colons and semicolons is normalised. Ode 3 begins with Harris's row of dots.
- Harris's verse numbers and Charlesworth's differ in 32 of the 40 Odes (e.g. Ode 42 has 20 verses in Charlesworth and 26 in Harris); each column keeps its own numbering.

## Gaps

- Ode 1 (preserved only in Coptic, in the Pistis Sophia) and Ode 2 (lost) are not included; Ode 3 lacks its opening
  in the manuscript.
- British Library Add. 14538 (10th c.; begins in Ode 17 at verse 7 and runs to the end of Ode 42) is not shown: no images were found (the 1916 volume gives only a
  specimen of it).
- Harris's own Syriac text is not used (see above).
