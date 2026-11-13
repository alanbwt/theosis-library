# QC fixes wave 2 (b): Aeschylus, Pausanias 5.7, Edda

Fixes for the rows in docs/qc/review-wave2-a.md. Every fix is in the re-runnable script that builds the entries
(scripts/import_aeschylus-prometheus.py, scripts/import_hyperborea.py, scripts/qc_edda_pages.py); the entries were rebuilt
by running those scripts.

## Fixed

- **Aeschylus (3 entries):**
  - Fol. 147v opens with the end of the Choephori (1053-1054 to the closing anapaests and subscription), not the Persians. Corrected in the note and the doc after reading the image.
  - Smyth's signs are kept: [ ] deletions, ⟨ ⟩ supplements, daggers (420; [† ... †] at 425-430), metrical signs at 409, 541 and 550, and dots for the lost line 792. All were read on the 1922 page images. A Perseus semicolon in 428 that the print lacks was removed.
  - Found in passing: the 14 lines Perseus numbers with a letter (e.g. 600a, 795a, 980a) had been dropped. They are restored.
  - Line 1048 straddles 158v/159r, so its section now lists both pages.
- **Pausanias 5.7.6-9:**
  - Spiro's brackets are kept.
  - Translator note rewritten: the manuscript has the words he deletes and lacks δὲ and the second γὰρ (read at zoom).
  - 5.7.8 ends at 134r line 5, with δῆλ and an abbreviation stroke.
- **Edda (all 11 poems):**
  - Manuscript line breaks restored: 73 stanza starts, the review's 68 plus 5 lines that begin with a margin note, and 8 more after prose.
  - The prose is restored: 27 passages and speaker notes, marked "prose", with Thorpe's prose paragraphs beside them. Grímnismál 1-4 and Skírnismál 11-28 each gain a page.
  - Seven transcription slips corrected, including męttac (DIPL_FIXES). All 35 letters with a dot below were checked on the page images.
  - Folio slips fixed (pp. 35/36 = 18r/18v, p. 16 = 8v).
  - The prose lines were checked against the 1891 pages and against the manuscript photos of fol. 9r, 11r, 15r and 18r.

## Not fixed

- Pindar, Pythian 10.29 has ⟨κεν⟩ flattened in the same way. The entry is outside this task's files; the one-line fix is brackets=True in that builder.
- Edda p. 27 line 2, 'mẹ̈tṭı': the dots could not be assigned with certainty, so the word is flagged, not changed.
- validate_strict reports NO_HTML_PAGE for pages that have not been rendered (no build was run) and MISSING_PUB_FILE for lxx-alexandrinus-judges. Both predate this work.
- check_collection: 0 hard failures. audit_sections: all sections pass.
