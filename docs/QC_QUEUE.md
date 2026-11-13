# Final QC queue (items to fix before release)

- clement: Greek (Lake 1912) not proofread against print; expect ~1 error per page. Proofread all 86 sections.
- didache: Greek accents not checked mark by mark.
- qumran-1qphab: Brownlee 1948 English hand-transcribed; line numbers 1-2 off from the Hebrew in columns I-II.
- akhmim-codex: Lods Greek hand-transcribed from print; spot-proofread.
- authors.json: tacitus and suetonius carry placeholder bios.
- gilgamesh: old 19 entries deleted in commit 4b0586df pending the eBL rebuild; restore from bb3d99ad if the rebuild fails.
- DONE 2026-11-12 venetus: Iliad Book 1 English is now A. T. Murray 1924 (transcribed from the 1928 reprint scan, checked on the page images), replacing Butler.
- sinaiticus: Shepherd of Hermas 28-31 have Greek in the CSP XML but no entries; add them.
- DONE 2026-11-12 odyssey: Book 24.104-548 added from a second manuscript, Laur. Plut. 32.4 (15th c.), entry verified-odyssey-book-24-104-548.
- DONE 2026-11-12 quran: all folio breaks where the Corpus Coranicum word positions left words unassigned were checked on the images (13, not 9: 25r/v 6:76, 40r/v 8:13, 44r/v 9:121, 47r/v 10:44, 49r/v 12:100, 63r/v 45:7, 64r/v 45:32, 65r/v 61:2, 66r/v 62:11, 67r/v 65:11, 68r/v 67:7, 69r/v 69:36, 69v/70r 70:28). Headings (original_ref) corrected and each scan_note says what the image shows; most missing words stood in damaged or stained line ends, 44r/v divides احسن between the pages. Edited in the JSON directly; re-running scripts/import_quran.py would undo it.
- DONE 2026-11-12 edda: the Old Norse of all eleven poems is now the Wimmer & Jonsson 1891 diplomatic text of Codex Regius (PD), W&J pages 1-39 transcribed by hand from the archive.org page images, proofread line by line and checked against the archive.org OCR (data/sources/qc-legacy/edda/wj1891_diplomatic.json, conventions in the file; {poem n} markers give the stanza starts). scripts/qc_edda_pages.py builds original_text from it, keeps Gudni Jonsson's normalized text as edition_text and Thorpe unchanged. Stanzas not in Codex Regius flagged: Voluspa 34, 54, 65; partial or editor-supplied lines noted for Volundarkvida 4, 16, 26; manuscript order noted for Voluspa 47-64, Havamal 62-63, Grimnismal 23-24.
- NOTE: re-running scripts/qc_swap_ntvmr_transcriptions.py --force undoes the qc3 fixes; re-run scripts/qc3_*.py after it.
- DONE: clement: Greek proofread in full against Lake 1912 (75 printed pages; OCR alignment, every difference checked on the page image); 108 corrections in import_clement.py PRINT_FIXES (2026-11-12).
- DONE: didache: accents, breathings and punctuation checked mark by mark against Lake 1912; 17 further corrections in import_didache.py PRINT_FIXES (2026-11-12).
- DONE: akhmim-codex: Apocalypse of Peter (pages 19-13, 34 sections, Lods transcription + M. R. James 1924) and Greek 1 Enoch 1-32 (pages 21-66, 31 sections, Swete 1905 proofread with 137 corrections + Charles 1917) added (2026-11-12). Open: Enoch doublet 19.3-21.9 (pages 21-23) wording not given separately.
- DONE: ignatius: new key, seven letters (98 sections) on Laur. Plut. 57.7 fol. 242r-250v and Paris gr. 1451 fol. 111r-113v (Romans); Lake 1912 Greek with 58 print corrections, Lightfoot 1891 English (2026-11-12). Open: ~100 OCR-disputed words not individually checked; Rom. inscr. Ἰγνατιος accent unchecked.
- ignatius: ~100 words where two OCR passes of Lake 1912 disagreed were not looked up one by one; check their accents against the printed pages.
- odes-of-solomon: Syriac is Charlesworth's text as an uncorrected Digital Syriac Corpus file; proofread against Harris's printed Syriac (1911) and the facsimile; verify the 33 Ode openings not yet checked on the facsimile images (mapping follows the 1916 facsimile captions).
