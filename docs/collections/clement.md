# 1 and 2 Clement (key `clement`)

Built 2026-11-12 by `scripts/import_clement.py`.

## Contents

| Entry | Sections | Witnesses |
|---|---|---|
| `verified-clement-1-clement` | 66 (salutation + chapters 1-65) | Codex Alexandrinus fol. 159r-168r; chapters 57 (from 57.7) to 63 on Hierosolymitanus 54 fol. 68r-69v |
| `verified-clement-2-clement` | 20 (chapters 1-20) | Codex Alexandrinus fol. 168r-169v (to 12.5); 12.5-20.5 on Hierosolymitanus 54 fol. 73v-76r |

Both works are complete. 33 images (22 Alexandrinus plates, 10 Hierosolymitanus pages, 23 MB).

## Sources

| Layer | Source | License |
|---|---|---|
| Photograph (A) | The Codex Alexandrinus in reduced photographic facsimile: New Testament and Clementine Epistles (British Museum 1909, ed. Kenyon), archive.org `codexalexandrinu01unse`, scan leaves 281-302 | public domain |
| Photograph (H) | Library of Congress Microfilm 5017, Panagios Taphos 54 (dated 1056), https://www.loc.gov/item/00279389694-jo/ , frames 70-72, 76-78 | LoC: public domain |
| Greek | Kirsopp Lake, The Apostolic Fathers I (1912), First1KGreek `tlg1271.tlg001` / `tlg002` `.1st1K-grc1` | edition PD; digital text CC BY-SA 4.0 |
| English | J. B. Lightfoot, The Apostolic Fathers (1891), earlychristianwritings.com transcription | public domain |

## Mapping method

- Alexandrinus: the 1909 facsimile prints the chapter range beneath every plate. All 22 captions
  were read on the scans (leaf 281 "1 Clem. i. 1-iii. 4" ... leaf 299 "1 Clem. lxiv. 1-2 Clem. ii. 2",
  leaf 302 "2 Clem. ix. 4-xii. 5"; full table `A_PAGES`). A chapter links to every plate whose range
  includes it. Folios follow NTVMR (GA 02: Revelation ends fol. 158v, then 22 pages = fol. 159r-169v);
  the numbers 159, 161, 162, 163, 165, 168 written on the plates agree. Spot checks on the images:
  159r opens with the salutation, 167v ends at 57.6, 168r opens with 64.1 ([λοι]πὸν ὁ παντεπόπτης
  θεός), 168v opens in 2 Clem 2.3 (ἔρημος δοκεῖ εἶναι).
- Hierosolymitanus 54: opening words of each page read on the images (table `H_PAGES`): 68r 57.5,
  68v 59.2, 69r 60.2, 69v 62.1, 70r 64.1; 73v 12.2, 74r 13.4 (marginal ιδ' at 14.1), 74v 15.1,
  75r 17.2, 75v 18.2, 76r 20.4. Chapters lost in A link to the H pages that carry them; 1 Clem 57
  and 2 Clem 12 link to both witnesses, and the scan note says which verses are on which.

## Text notes

- Greek digital text: corrupted tokens with non-Greek characters corrected from Lake's print
  (1 Clem 4.11 ʼΛαρὼν -> Ἀαρὼν, 32.4 ʽ??ʼ -> ὁ); elision encodings (δἰ, παῤ, καθ̓) written with an
  apostrophe; colon shown as ·.
- Full proofreading against the print (2026-11-12): all 75 Greek pages of Lake (archive.org
  `theapostolicfath00unknuoft` leaves 20-132 and 140-174, leaf = page + 12) were OCR'd twice with
  Tesseract (grc) and aligned word by word with the digital text; every disagreement (about 600) was
  looked up on the page image, and forms that cannot be right were searched for across the whole text
  (smooth breathing on relative pronouns, ὦν/ἦς/οὖ/οἶς, unaccented words, a grave inside a word,
  Λ for Α). 108 corrections are in `PRINT_FIXES` (listed in the translator notes), for example
  4.10 and 17.5 Λἰγύπτιον/Λἴγυπτον -> Αἰ-, 15.5 χείηλ -> χείλη, 37.1 προστώγμασιν -> προστάγμασιν,
  44.2 μπταξὺ -> μεταξὺ, 44.3 συνενδοκησάσης -> συνευδοκησάσης, 46.3 ἀθῷον -> ἀθῴου, 33.1 πᾶς ἔργον
  -> πᾶν ἔργον, 2 Clem 7.1 καταπλέουσα -> καταπλέουσιν, 2 Clem 2.3 δ -> ὃ, about 25 relative pronouns
  with the wrong breathing (ὦν -> ὧν, οὖ -> οὗ, ἦς -> ἧς), and 30 punctuation marks (a period where Lake
  prints a comma, and the reverse). That is about 1.4 errors per printed page.
- Kept as printed (worn type in Lake, accent missing): 1 Clem 23.1 διανοιᾳ, 35.5 ἐστηριγμενη,
  36.6 ἀντιτασσομενοι, 42.2 Χριστος, 44.2 δεδωκασιν, 48.1 Ἐξαρωμεν, 50.1 μεγα, ἀγαπητοι, 51.1 δια,
  61.1 δεσποτα; 2 Clem 7.1 ἀδελφοι. At 2 Clem 12.1 Lake prints ὧραν; ὥραν is given.
- English: Lightfoot's italics kept as <em>. One alternative rendering the transcription gives in
  braces (1 Clem 4:5) is moved to the translator notes. Lightfoot's verse numbers differ from Lake's
  in 1 Clem 5, 8, 15, 18, 44, 50; each of those sections says how in its heading, and the 1 Clement
  introduction has a Numbering paragraph (`CLEMENT_NUM` in the importer).
- English proofread against the print (QC wave 2, 2026-11-12). The earlychristianwritings.com
  transcription had dropped clauses: 1 Clem 57.4 "or when anguish and beleaguerment come upon you. For
  it shall be," 59.3 "who scatterest the imaginings of nations", 17.4 "is clean"; 2 Clem 13.1 "repent
  with our whole soul and be saved. And let us", 13.4 "them that hate us, but not even them that love
  us", 17.3 "are admonished by the presbyters; but likewise when we", 20.2 "We are contending in the
  lists of a living God; and", 4.2 a second "Lord". It also had misspellings (here/hear, head/heed,
  councils/counsels, barest/bearest, "Such and one", stray "&gt;" in 2 Clem 14.4 and 16.4, "worlds" for
  works, "preach" for praise ...), raw verse markers "1Clem 52:4" and "1Clem 53:3" inside the text, and
  American spellings for Lightfoot's British ones. The whole English of both works was aligned word by
  word with three OCR readings: the 1891 first printing (archive.org apostolicfathers00lighuoft) and
  the 1907 reprint (archive.org cu31924024254744, its djvu text and a Tesseract reading of its page
  images, pp. 57-94). Every difference on which the readings agreed against the transcription was
  looked up on the page images; 111 corrections (19 of them capital letters) are in `EN_FIXES` and the spelling rules in
  `EN_SPELLING`, all applied by the importer (so a re-run keeps them), and listed in the translator
  notes. The 1907 reprint changes a few words (1 Clem 1.1 "have befallen us", 2 Clem 1.6 "blinded");
  the 1891 wording ("are befalling us", "maimed") is kept. A capital-letter check found 19 more
  differences (He/he, Me/me and the like), also restored (included in the 111). Not restored: punctuation the transcription
  drops and the hyphens of some compounds (e.g. "dearly beloved", "High priest"). The OCR texts used
  are saved in `data/sources/clement/lightfoot1891-*` and `lightfoot1907-*`.
- Lesson: the qc3_fix_entries.py corrections for 1 Clement (raw markers, numbering notes) were lost
  when this importer was re-run; they now live in the importer.
- The Greek is Lake's edited text, not a transcription of either manuscript.

## Gaps and open questions

- Codex Alexandrinus lacks 1 Clem 57.7-63.4 (a lost leaf between fol. 167v and 168r) and everything
  after 2 Clem 12.5; both gaps are filled from Hierosolymitanus 54, so no text is unillustrated.
- The Syriac witness and the Latin/Coptic versions are not included.
