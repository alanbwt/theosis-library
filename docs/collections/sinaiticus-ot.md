# Codex Sinaiticus, Old Testament: the English beside the Greek

Scope: `translations/published/verified-sinaiticus-<book>-<chapter>.json` for the Old Testament books and the books of the Septuagint outside the Hebrew canon. New Testament entries, Barnabas and Hermas were not touched.

Two scripts, both re-runnable and idempotent, both with `--check` (exit 1 if anything would change):

- `scripts/sinaiticus_lxx_english.py` writes the English column of every entry in scope and the fields that name the translation.
- `scripts/import_sinaiticus_ot_rest.py` adds the chapters the library did not have, then hands each to the first script for its English.

## 1. What changed in the entries that already existed

382 chapter entries (1402 sections) were rewritten.

**Sixteen books switched from the King James Version to Brenton** (Isaiah, Jeremiah 1-10, Joel, Obadiah, Jonah, Nahum, Habakkuk, Zephaniah, Haggai, Zechariah, Malachi, 50 psalms, Proverbs, Ecclesiastes, Song of Songs, Job): 248 chapters, 852 sections. The Greek is the Septuagint, so the English is now L. C. L. Brenton's translation of the Septuagint (1851, public domain; eBible.org USFM in `data/sources/ebible-eng-Brenton/`). Section division, Greek, photographs and the page, column and line part of every scan note are unchanged. Changed: the English text and its verse markers; `language`, `source`, the sentence in `description` that names the translation, the English translation item and the Numbering paragraph of `introduction`; `verification.translation_source`, `translation_license`, `translator` (`L. C. L. Brenton (1851)`); psalm titles and `original_ref` (now "Psalm N (Septuagint) = Psalm M (Hebrew numbering)"); `verification.kjv_psalm`, `lxx_title_verse_offset` and `versification_note` are removed and `hebrew_psalm` added. No entry in these books names the King James Version any more (the script exits 2 if one does).

**Tobit switched from the King James Apocrypha to D. C. Simpson** (in Charles, 1913), who translates the text of Codex Sinaiticus itself: 14 chapters (section 5).

**Five books keep their translation** (Judith, 1 Maccabees, Wisdom, Sirach: King James Apocrypha; 4 Maccabees: Brenton's Septuagint), but their English is now trimmed and paired verse by verse the same way: 120 chapters.

**In every section, no English verse is shown that has no Greek in that section.** Where the translation has a verse the codex lacks (as first written), the verse is left out and the section's scan note says so (it ends with a sentence that begins "English column:"); the introduction's Numbering paragraph repeats it for the chapter, and `verification.english_left_out` lists each verse with the reason. Where the codex has a verse the translation lacks, the Greek stays and the English shows the Greek verse number with a bracketed marker ("Brenton's English has no rendering of this verse"). Where the two number a verse differently, the English keeps the translation's own number, the Numbering paragraph lists every such pairing, and `verification.english_renumbering` holds them as data.

Counts per book, entries that existed before. "Before" = English verse numbers that stood in a section with no Greek verse of that number (the integrator's measure, taken from the entries as they were; snapshot in `data/sources/sinaiticus-ot/before_labels.json`, full copies in `backup-before/`). Part of these were numbering offsets and are now paired with their Greek; the rest were verses the codex does not have. "Left out" = verses of the named translation now left out because the codex has no first-hand Greek for them. After the change the first figure is 0 in every book by construction: an English verse is printed only inside a pairing with Greek of the same section.

| Book | Chapters | Before: English verses without Greek in their section | Verses of the translation left out | Markers added | Pairings whose numbers differ |
|---|---|---|---|---|---|
| Isaiah | 66 | 8 | 0 | 0 | 2 |
| Jeremiah | 10 | 14 | 2 | 0 | 4 |
| Joel | 2 | 5 | 0 | 0 | 0 |
| Obadiah | 1 | 0 | 0 | 0 | 2 |
| Jonah | 3 | 1 | 0 | 0 | 0 |
| Nahum | 3 | 4 | 0 | 0 | 0 |
| Habakkuk | 3 | 0 | 0 | 0 | 0 |
| Zephaniah | 3 | 0 | 0 | 0 | 0 |
| Haggai | 2 | 0 | 0 | 0 | 0 |
| Zechariah | 13 | 4 | 0 | 0 | 0 |
| Malachi | 3 | 6 | 0 | 0 | 0 |
| Psalms | 50 | 43 | 0 | 0 | 4 |
| Proverbs | 30 | 23 | 1 | 0 | 45 |
| Ecclesiastes | 12 | 6 | 1 | 0 | 4 |
| Song of Songs | 8 | 1 | 0 | 0 | 2 |
| Job | 39 | 6 | 4 | 0 | 4 |
| Tobit (now Simpson) | 14 | 9 | 0 | 0 | 0 |
| Judith | 16 | 13 | 13 | 0 | 8 |
| 1 Maccabees | 16 | 0 | 0 | 0 | 0 |
| 4 Maccabees | 18 | 3 | 4 | 0 | 45 |
| Wisdom of Solomon | 19 | 1 | 0 | 0 | 14 |
| Sirach | 51 | 44 | 40 | 0 | 62 |
| Total | 382 | 191 | 65 | 0 | 196 |

Sections that could not be paired: none. No section carries the "could not be matched" marker.

## 2. How verses are paired

1. The Greek verse numbers are those of the Codex Sinaiticus Project transcription. The eBible Brenton text is versified by the Septuagint, so by default a Greek verse pairs with the translation's verse of the same chapter and number. That covers the psalm titles (verse 1, or 1 and 2), Joel 2:28-32 = 3:1-5, Malachi 4 = 3:19-24, Nahum 1:15 = 2:1, Jonah 1:17 = 2:1, Zechariah 1:18-21 = 2:1-4, Ecclesiastes 5:1 = 4:17 and Jeremiah 10 (no verses 6-8 and 10 in the Septuagint) without any rule. A check of every chapter compared the two sets of verse numbers.
2. Where the translation's own number is not the Greek number, a rule in `RULES` says which Greek verse it renders (list below). A rule can also say that a verse has no Greek in the codex.
3. Where one verse of the translation covers two Greek verses, or the other way round, the pairing joins them: the Greek verses stand together beside the English that renders them (`BEADS`).
4. Where the translation ends a verse at a different point from the Greek and the two verses fall in different sections, the verse of the translation is divided at a stop in its own text (`CUTS`: the closing words of the first part) and each part is printed with its Greek. Nothing is reworded; both parts carry the verse's number.
5. A Greek verse number under which the first hand wrote nothing (the verse is a later corrector's addition) has no English. The raw XML was checked: every such Old Testament verse is in a corrector's hand.
6. Continuation paragraphs in the USFM (a paragraph without a new verse marker) belong to the verse before; they are kept. Footnotes and cross references are dropped; supplied words are kept.
7. The reason a verse is left out is worked out from the transcription: "in a later corrector's hand" (the XML has it only in a correction), "falls in a gap in the surviving leaves" (the next verse does not begin on the same or following line: Judith 11:14-18, 12:4, 12:17, 13:3-8, and the lost leaves around the fragments of Genesis, Numbers, 1 Chronicles, 2 Esdras and Lamentations), or "not in the codex as first written" (the text runs on without it).

## 3. Every place where the pairing needed a decision

### Numbering rules (translation's own number = Greek number)

- **Proverbs**: 24:22f = Greek 30:1; 24:22g = Greek 30:2; 24:22h = Greek 30:3; 24:22i = Greek 30:4; 24:22k = Greek 30:5; 24:22l = Greek 30:6; 24:22m = Greek 30:7; 24:22n = Greek 30:8; 24:22o = Greek 30:9; 24:22p = Greek 30:10; 24:22q = Greek 30:11; 24:22r = Greek 30:12; 24:22s = Greek 30:13; 24:22t = Greek 30:14; 24:35-53 = Greek 30:15-33; 24:54-62 = Greek 31:1-9; 20:9a = Greek 20:20; 20:9b = Greek 20:21; 20:9c = Greek 20:22.
- **Psalms**: 115:4a = Greek 115:5.
- **1 Chronicles**: 16:23a: no Greek in the codex; left out.
- **2 Esdras (Ezra-Nehemiah)**: 4:1-5 = Greek 13:33-37; 4:7-23 = Greek 14:1-17; 9:38 = Greek 20:1; 10:1-39 = Greek 20:2-40.
- **Jeremiah**: 7:27 = Greek 7:28; 23:40a = Greek 23:7; 23:40b = Greek 23:8.
- **4 Maccabees**: 7:24 = Greek 8:1; 7:25 = Greek 8:2; 8:1 = Greek 8:2; 8:2-3 = Greek 8:3-4; 8:4 = Greek 8:5; 8:5 = Greek 8:5-6; 8:6-26 = Greek 8:7-27; 8:27 = Greek 8:28-29; 2:12 = Greek 2:12-13; 2:13 = Greek 2:14; 5:6 = Greek 5:6-7; 5:7 = Greek 5:8; 5:8 = Greek 5:9; 5:9 = Greek 5:10; 10:3a: no Greek in the codex; left out; 11:6a: no Greek in the codex; left out; 11:6b: no Greek in the codex; left out; 12:3 = Greek 12:2; 12:4 = Greek 12:3-4; 12:15 = Greek 12:14; 12:16-20 = Greek 12:15-19; 18:6 = Greek 18:5; 18:7 = Greek 18:6-7.
- **Judith**: 16:1 = Greek 15:14; 16:2-7 = Greek 16:1-6; 16:8 = Greek 16:7-8.
- **Wisdom of Solomon**: 17:10 = Greek 17:9; 17:11-21 = Greek 17:10-20.
- **Sirach**: 6:1 = Greek 5:15; 20:2 = Greek 20:2-3; 20:3: no Greek in the codex; left out; 22:7 = Greek 22:9; 22:8 = Greek 22:10; 22:9: no Greek in the codex; left out; 22:10: no Greek in the codex; left out; 29:17 = Greek 29:16; 29:18 = Greek 29:17-18; 33:16 = Greek 33:16-17; 33:17-30 = Greek 33:18-31; 33:31 = Greek 33:32-33; 35:5 = Greek 35:4; 35:6-11 = Greek 35:5-10; 35:12 = Greek 35:11-12; 35:17 = Greek 35:17-18; 35:18 = Greek 35:19-21; 35:19 = Greek 35:22-23; 35:20 = Greek 35:24; 36:2 = Greek 36:1; 36:3-10 = Greek 36:2-9; 36:11 = Greek 36:10; 36:12-16 = Greek 36:11-15; 36:17 = Greek 36:16-17; 36:26 = Greek 36:26-27.

In 2 Esdras the translation's numbers are Brenton's Ezra (chapters 1-10) and Nehemiah (chapters 11-23 = Nehemiah 1-13). In Esther the additions are lettered the same way on both sides (1:1a-1s, 3:13a-g, 4:17a-z, 5:1a-f, 5:2a-b, 8:12a-x, 10:3a-l) and pair by exact label. In the lists below, a 2 Esdras reference to the translation in chapters 11-23 uses the Greek chapter count (18:1 is Brenton's Nehemiah 8:1); the entries themselves show Brenton's own number.

### Verses joined or paired by hand

- **Isaiah 3**: Greek 8 = 8 + 9 (first part); Greek 9 = 9 (second part).
- **Psalms 52**: Greek 5 = 5 (first part); Greek 6 = 5 (second part) + 6.
- **Psalms 91**: Greek 15 = 15 (first part); Greek 16 = 15 (second part) + 16.
- **Proverbs 2**: Greek 16 = 16 (first part); Greek 17 = 16 (second part) + 17.
- **Proverbs 25**: Greek 8 = 8 + 9 (first part); Greek 9 = 9 (second part).
- **Ecclesiastes 7**: Greek 29 = 29 (first part).
- **Ecclesiastes 8**: Greek 1 = 7:29 (second part) + 1; Greek 17 = 17 (first part).
- **Ecclesiastes 9**: Greek 1 = 8:17 (second part) + 1.
- **Song of Songs 4**: Greek 16 = 16 + 5:1 (first part).
- **Song of Songs 5**: Greek 1 = 1 (second part).
- **Job 33**: Greek 8 = 8 (first part); Greek 9 = 8 (second part) + 9.
- **Job 36**: Greek 16 = 16 + 17 (first part); Greek 17 = 17 (second part).
- **4 Maccabees 18**: Greek 8 = 8 (first part); Greek 9 = 8 (second part) + 9.
- **Wisdom of Solomon 14**: Greek 16 = 16 (first part); Greek 17 = 16 (second part) + 17.
- **Sirach 20**: Greek 16 = 16 (first part); Greek 17 = 16 (second part) + 17.
- **Sirach 23**: Greek 16 = 16 (first part); Greek 17 = 16 (second part) + 17.
- **Sirach 39**: Greek 16 = 16 + 17 (first part); Greek 17 = 17 (second part).
- **Jeremiah 10**: Greek 4 = 4 + 5 (first part); Greek 5 = 9a; Greek 9 = 5 (second part) + 9.
- **Proverbs 7**: Greek 6+7 = 6; Greek 8 = 7; Greek 9 = 8 + 9.
- **Proverbs 8**: Greek 32 = 32 (first part); Greek 34 = 32 (second part) + 34.
- **Esther 1**: Greek 1a = 1.
- **Esther 5**: Greek 1r = 1e.
- **2 Esdras (Ezra-Nehemiah) 17**: Greek 69b = 69; Greek 69a = no rendering in the translation (marker); Greek 73 = 73 + 18:1 (first part).
- **2 Esdras (Ezra-Nehemiah) 18**: Greek 1 = 1 (second part).
- **Jeremiah 33**: Greek 8 = 8 + 9 (first part); Greek 9 = 9 (second part).
- **Psalms 9**: Greek 30 = 30 (first part); Greek 31 = 30 (second part) + 31.
- **Psalms 18**: Greek 5 = 5 + 6 (first part); Greek 6 = 6 (second part).
- **Psalms 48**: Greek 10 = 10 + 11 (first part); Greek 11 = 11 (second part).
- **Psalms 87**: Greek 5 = 5 + 6 (first part); Greek 6 = 6 (second part).
- **Psalms 64**: Greek 5 = 5 + 6 (first part); Greek 6 = 6 (second part).
- **Jeremiah 13**: Greek 8 = 8 (first part); Greek 9 = 8 (second part) + 9.
- **Jonah 2**: Greek 6 = 6 + 7 (first part); Greek 7 = 7 (second part).
- **Proverbs 31**: Greek 24 = 24 (first part); Greek 25 = 24 (second part); Greek 26 = 25; Greek 27 = 26; Greek 28 = 27 + 28.
- **Obadiah 1**: Greek 1 = 1 + 2; Greek 2+3 = 3.
- **Sirach 41**: Greek 18+19+20+21+22+23 = 18 + 19 + 20 + 21; Greek 24 = 22 (first part); Greek 25 = 22 (second part); Greek 26 = 23; Greek 27 = 24.

### Verses of the translation divided between two Greek verses

The first part ends with the words quoted; the second part is the rest of the verse.

- Proverbs 31:24: "to the Chananites:"
- 2 Esdras (Ezra-Nehemiah) 18:1: "were settled in their cities;"
- Jeremiah 33:9: "Thou shalt surely die,"
- Jeremiah 13:8: "came to me, saying,"
- Jonah 2:7: "to the clefts of the mountains;"
- Psalms 64:6: "Thou art wonderful in righteousness."
- Psalms 9:30: "when he draws him after him:"
- Psalms 18:6: "In the sun he has set his tabernacle;"
- Psalms 48:11: "When he shall see wise men dying,"
- Psalms 87:6: "free among the dead,"
- Isaiah 3:9: "has been brought low,"
- Jeremiah 10:5: "that they may not move;"
- Psalms 52:5: "they have not called upon God."
- Psalms 91:15: "and they shall be prosperous;"
- Proverbs 2:16: "from a righteous purpose."
- Proverbs 8:32: "Now then, my son, hear me:"
- Proverbs 25:9: "shall reproach thee,"
- Ecclesiastes 7:29: "sought out many devices."
- Ecclesiastes 8:17: "he shall not be able to find it:"
- Song of Songs 5:1: "his choice berries."
- Job 33:8: "the voice of thy words;)"
- Job 36:17: "full of fatness."
- 4 Maccabees 18:8: "my chaste virginity;"
- Wisdom of Solomon 14:16: "was kept as a law,"
- Sirach 20:16: "for all my good deeds,"
- Sirach 23:16: "the third will bring wrath:"
- Sirach 39:17: "they shall all be sought out:"
- Sirach 41:22: "and come not near her bed;"

### Verse divisions that differ by a phrase (not cut; noted in the entry)

Isaiah 19:24-25; Isaiah 24:15-16; Isaiah 34:10-11; Isaiah 37:2-3; Isaiah 44:8-9; Isaiah 53:10-11; Habakkuk 3:3-4, 5-6, 6-7; Zephaniah 3:12-13; Malachi 3:6-7, 9-10; Job 19:2-3; Jeremiah 34:18-19; Jeremiah 39:13-14; Psalms 48:9-10; Psalms 39:10-11; 4 Maccabees 16:11-12; Wisdom of Solomon 17:17-18; Sirach 38:7-8, 33-34; Sirach 46:5-6; Sirach 51:10-12. About fifty more runs were added in the last pass; the full list is `STRADDLE` in the first script.

### Verses of the translation left out, by chapter

- **Genesis** 21: 1-25 and 29-32 (falls in a gap in the surviving leaves); 22: 3-4, 9-11, 13 and 18-20 (falls in a gap in the surviving leaves); 23: 5-7, 12 and 17-18 (falls in a gap in the surviving leaves); 24: 15, 21-22, 28-29, 34-35 and 47-67 (falls in a gap in the surviving leaves).
- **Numbers** 5: 1-25 and 31 (falls in a gap in the surviving leaves); 6: 1-4, 7-10, 13-16, 19-21 and 24-27 (falls in a gap in the surviving leaves); 7: 1-3, 6-11, 14 and 21-89 (falls in a gap in the surviving leaves); 16: 1-6 (falls in a gap in the surviving leaves); 20: 29 (falls in a gap in the surviving leaves); 23: 1-21 (falls in a gap in the surviving leaves); 26: 3-65 (falls in a gap in the surviving leaves).
- **1 Chronicles** 9: 1-26 (falls in a gap in the surviving leaves); 16: 23a (not in the codex as first written); 19: 18-19 (not in the codex as first written).
- **2 Esdras (Ezra-Nehemiah)** 9: 1-8 (falls in a gap in the surviving leaves); 13: 7 (not in the codex as first written); 22: 15-21 (in the codex only in a later corrector's hand).
- **Jeremiah** 1: 12-13 (in the codex only in a later corrector's hand); 39: 2-3 (in the codex only in a later corrector's hand).
- **Lamentations** 2: 21-22 (falls in a gap in the surviving leaves).
- **Psalms** 48: 18 (in the codex only in a later corrector's hand); 115: 4a (not in the codex as first written); 117: 4 (not in the codex as first written); 118: 51 (not in the codex as first written); 135: 23 (in the codex only in a later corrector's hand).
- **Ecclesiastes** 4: 3 (in the codex only in a later corrector's hand).
- **Job** 16: 19-22 (in the codex only in a later corrector's hand); 17: 1-12 (in the codex only in a later corrector's hand).
- **Judith** 11: 14-18 (falls in a gap in the surviving leaves); 12: 4 and 17 (falls in a gap in the surviving leaves); 13: 3-8 (falls in a gap in the surviving leaves).
- **4 Maccabees** 10: 3a (not in the codex as first written); 11: 6a and 6b (not in the codex as first written); 15: 27 (in the codex only in a later corrector's hand).
- **Sirach** 1: 5, 7 and 21 (not in the codex as first written); 3: 19 and 25 (not in the codex as first written); 5: 2 (in the codex only in a later corrector's hand); 6: 9-10 (in the codex only in a later corrector's hand); 10: 21 (not in the codex as first written); 11: 15-16 (not in the codex as first written); 13: 14 (not in the codex as first written); 16: 15-16 (not in the codex as first written); 17: 5, 9, 16, 18 and 21 (not in the codex as first written); 18: 3 (not in the codex as first written); 19: 18-19 and 21 (not in the codex as first written); 20: 3 and 32 (not in the codex as first written); 22: 9-10 (not in the codex as first written); 23: 28 (not in the codex as first written); 24: 18 and 24 (not in the codex as first written); 25: 12 (not in the codex as first written); 26: 19-27 (not in the codex as first written).

### Other things a reader of the entries should know

- Brenton (who follows Codex Vaticanus) has no Job 35:3 and no Proverbs 1:16; the codex has both only in a corrector's hand, so nothing is missing on either side.
- Song of Songs in Sinaiticus carries speaker rubrics (for example at 4:16, 5:1, 6:1, 6:11, 7:1) that Brenton does not translate. They stay in the Greek; the English beside them is the verse itself.
- Psalm 143:1: the title in the codex is shorter than the title Brenton translates (manuscripts differ here).
- Jeremiah 23:7-8 stand after verse 40 in the Septuagint; Brenton numbers them 23:40a and 40b. In the Jeremiah 23 entry they are the last section, in the order of the codex.
- 2 Esdras 17:68-69: the codex has horses and mules (68), asses (69b) and camels (69a). Brenton has only the asses (his 7:69). Both columns carry the same bracketed words at 68 and 69a ([horses and mules], [camels]) in place of the Greek, so nothing stands on one side only.
- 1 Chronicles 16:23a in the eBible text is the verse Brenton supplies in brackets (verse 24 elsewhere); the codex does not have it and it is left out.
- Lamentations opens with a preface that the transcription numbers 1:0; Brenton prints it in brackets before verse 1. It is paired as verse 0.

### Words of the English that have no Greek on the page

A verse can be paired rightly and still say more than the page: the leaf breaks off in the middle of a verse, the first scribe skipped a clause (usually between two like endings), or the King James Apocrypha renders the longer text of Sirach. Such words are now taken out of the English and the place is marked with the sign […]. Nothing is reworded. The list is `data/sources/sinaiticus-ot/english-trims.txt` (356 verses in 194 entries, one line each); each entry names its verses in the Numbering paragraph and in `verification.english_words_left_out`. The Greek column is the first hand, so words a corrector later added in the margin count as absent.

How they were found: the Greek of every chapter was compared word by word with Swete's edition (`data/sources/lxx-alexandrinus/`), and the length of the English of each verse with the length of its Greek. The first list gave every place where Swete has a run of words of about 18 letters or more that the codex lacks (395 places) and was read in full against the English. The second gave 248 verses with long English and 75 with long Greek, all read. **Limit:** shorter omissions (one to three short words) were not listed one by one, so the English can still have a stray "and it shall be" or a name more than the Greek. Single words were not marked in either direction.

The reverse case, Greek words that the translation does not render (a clause written twice, a doublet), is noted in 18 entries (`GREEK_MORE` in the first script) and, for the speaker headings, in all eight chapters of the Song. The library writes no English of its own, so there the Greek stands alone.

Three verses were re-paired in the same pass: Judith 10:8-9 (a clause moved over a section boundary), Proverbs 15:5-6 (the codex has only the second of the Septuagint's two forms of 15:6) and Numbers 6:23, after which the codex writes 6:27.

## 4. How the pairing was checked

- Reading sample: 42 sections drawn at random (seed 20261224) across all sixteen Brenton books, list in `data/sources/sinaiticus-ot/reading_sample.txt`. For each, the opening words of every Greek verse and of the English beside it were read side by side. All matched; no alignment had to be changed because of the sample.
- Every chapter named in section 3 was read in full in the rebuilt form.
- `python3 scripts/sinaiticus_lxx_english.py --audit` scores each pairing by how often the Greek word stems of a verse occur with the English words beside it elsewhere in the same book (the verse itself left out of the count) and lists weak pairings and pairings where a neighbouring verse fits better (`data/sources/sinaiticus-ot/pairing_audit.json`). Every listed verse was read. This found the shifts in 4 Maccabees 2 and 5, Sirach 38, Tobit 7 and 11 and Malachi 3.
- Section boundaries: the first and last words of the Greek of every section were compared with the English of the sections before and after. Every item was read; this found the verses that are now divided (CUTS).
- `--review` writes a side-by-side reading file per book to `data/sources/sinaiticus-ot/review/`.
- The added chapters (section 6) went through the same checks. Verse numbers of the transcription and of Brenton were compared for every chapter before import. After import: every section with a renumbering, a marker, a divided verse or left-out verses was read; 37 further sections drawn at random were read side by side (`data/sources/sinaiticus-ot/reading_sample_new_chapters.txt`), all matching; the content check listed 148 verses in the new chapters, all read, and found the shift in Proverbs 31:24-28; the section-boundary check found the ten verses of the new chapters that are now divided (2 Esdras 18:1, Jeremiah 13:8 and 33:9, Jonah 2:7, Psalms 9:30, 18:6, 48:11, 64:6, 87:6, Proverbs 31:24).

## 5. Tobit, and the other books outside the Hebrew canon

**Tobit.** Sinaiticus has the long form of Tobit; the King James Apocrypha translates the short form. The English is now D. C. Simpson's translation of the long form, in R. H. Charles, *The Apocrypha and Pseudepigrapha of the Old Testament*, vol. 1 (Oxford, 1913), pp. 202-241, public domain. It is kept verse-keyed in `data/sources/sinaiticus-ot/tobit-simpson-1913.txt`: taken from the OCR text of archive.org item `apocryphapseudep01charuoft` and corrected against all 40 page images. It is divided by the Greek verse numbers of the transcription, so both columns have the same markers; his words are unchanged except that the clause of 13:5-6 stands where the Greek has it. Words he supplies from Codex Vaticanus where Sinaiticus has a gap (4:7-19a, 13:6b-10a) are left out. Where he corrects the codex (heavy type, ‹ ›) the section's scan note says what the codex reads. The entry's Greek of 5:6 broke off in the middle of the scribe's correction and was completed from the transcription.

**Judith, Wisdom, Sirach, 1 Maccabees, 4 Maccabees.** The translation renders the same text as the codex. 1 Maccabees needed nothing. The others needed numbering rules and the trimming above: Judith 16 (one verse offset), Wisdom 17 (one verse offset), 4 Maccabees 2, 5, 8, 12, 18 (offsets), Sirach 20, 22, 29, 33, 35, 36, 41 (offsets) and the verses of the longer Greek text that the King James has and the codex does not (Sirach, 40 verses). **Sirach 30-36:** the entries are numbered by the logical chapter (the King James order), and each entry's Greek and English are the same passage; the transposition in the manuscript affects where the text stands in the codex (the photographs and scan notes follow that), not which English stands beside which Greek. Only verse offsets inside chapters 33, 35 and 36 had to be corrected.

## 6. Chapters added

| Book | Chapters added | Sections | Greek verses | Verses of Brenton left out | Markers | Pairings whose numbers differ |
|---|---|---|---|---|---|---|
| Genesis | 4: 21-24 | 10 | 73 | 72 | 0 | 0 |
| Numbers | 12: 5-7, 16-20 and 23-26 | 29 | 216 | 215 | 0 | 0 |
| 1 Chronicles | 11: 9-19 | 36 | 283 | 29 | 0 | 0 |
| 2 Esdras (Ezra-Nehemiah) | 15: 9-23 | 59 | 434 | 16 | 2 | 64 |
| Esther | 10: 1-10 | 33 | 252 | 0 | 0 | 0 |
| Jeremiah | 42: 11-52 | 137 | 1024 | 2 | 0 | 6 |
| Lamentations | 2: 1-2 | 6 | 43 | 2 | 0 | 0 |
| Joel | 1: 4 | 3 | 21 | 0 | 0 | 0 |
| Jonah | 1: 2 | 2 | 10 | 0 | 0 | 2 |
| Zechariah | 1: 2 | 2 | 13 | 0 | 0 | 0 |
| Psalms | 101: 6, 9-10, 14-15, 17-22, 24-25, 27-28, 30-32, 34-40, 42-48, 51, 54-55, 58-61, 64-67, 69-70, 72-79, 81-83, 85-89, 92-94, 97, 99-104, 107-109, 113, 115-119, 122-127, 130-132, 134-136, 138-140, 142, 144-147 and 151 | 375 | 1858 | 5 | 0 | 10 |
| Proverbs | 1: 31 | 4 | 31 | 0 | 0 | 14 |
| Job | 3: 17 and 40-41 | 8 | 62 | 12 | 0 | 0 |
| Total | 204 | 704 | 4320 | 353 | 2 | 96 |

Each new entry has the three parts: the folio photograph(s), the first-hand Greek of the transcription in the order of the codex, and Brenton's English paired by the rules above. Verses that an existing entry already shows are not repeated: Jonah 2 begins at 2:2 (2:1 ends the Jonah 1 entry), Zechariah 2 at 2:5, and there is no Joel 3 entry because Joel 3:1-5 ends the Joel 2 entry. Job 17 holds verses 13-16 only (1-12 are in a corrector's hand). Entries made by the importer carry `verification.imported_by`.

**Photographs.** New image files: 136 (limit 200), all in `site/assets/scans/sinaiticus-folios/`, JPEG, long side at most 2,000 px, quality 82 (75 MB in all). Folio sides that already had a file reuse it. codexsinaiticus.org did not answer (three attempts on 2026-12-24, each a timeout, not a refusal), so the files come from the public copy of the Project's photographs at github.com/0x53616D75656C/Codex-Sinaiticus, the fallback the earlier pipeline (`qc2_sinaiticus_folios.py`) already used. The copy numbers its files in the page order of the transcription. That order was not taken on trust: 32 of the copy's files were compared with the library's own image of the same folio side (the nearest held side before and after each run of new sides); the lowest correlation was 0.994 (same photograph: 0.985 or more; a neighbouring leaf: 0.96 or less). Each file, its source file and the sides it was checked against are in `data/sources/sinaiticus-ot/image_log.json`. The image ids in the file names were derived from known ids (`folio_ids.json` gives the reasoning for each); British Library ids were also checked against the folio number (image number = 2 x folio + 7 for a recto, which holds for all 358 known Old Testament sides). The first 81 files were fetched one at a time from raw.githubusercontent.com with pauses; that host then kept answering that it was busy (HTTP 503), so the remaining 55 files and the comparison files were taken with one shallow, blob-less clone and sparse checkout of the same public repository and read with `--copy-dir`. The repository holds 823 files, one for each of the 823 pages of the transcription. Four of the new files were also looked at (a Leipzig leaf with the library stamp, a British Library leaf, the Sinai and St Petersburg fragments of Genesis): each is the kind of leaf its place in the order says it should be.

**Why these chapters were missing.** No import log survives; this is what the code shows. `scripts/import_verified.py` lists the Old Testament books it imports (`CSP_BOOKS_OT`) and says: "Genesis through 2 Chronicles is mostly lost; we exclude those entirely". 2 Esdras, Esther and Lamentations are not in the list at all. For the books in the list it went through the King James chapters one by one and asked the Project's website for a folio whose "first verse - last verse" summary contained that chapter; a chapter with no hit was skipped ("no surviving Sinaiticus folio"). That lookup fails where the Septuagint numbers a psalm or chapter differently from the King James Version (most psalms, Jeremiah 25-51, Job 40-41, Proverbs 31, Jonah 2, Zechariah 2, Joel 4) and where the website gave no summary (Jeremiah from 10:25 on stands on the Leipzig leaves). Job 17 was left out because verses 1-12 are in a corrector's hand and the earlier text fetch found the chapter empty.

## 7. Still missing, and why

- **Leviticus 20-22, Deuteronomy 3-4 and 28-30, Joshua 12-14, Judges 2 and 4-11, and a second fragment of 1 Chronicles 17-18** (transcription book 70): not attempted. They were not in the list for this pass. They are fragments at St Catherine's Monastery (22 folio sides without a photograph in the library). Judges needs a check first: the Septuagint has two text forms of Judges and Brenton translates the Vaticanus form, so the English may not render the Sinaiticus text closely (the Tobit problem). The importer can take the others by adding them to `BOOKS` in the first script and `TARGETS` in the second.
- **The prologue of Sirach** (transcription chapter 0): no entry. The King James prologue would have to be paired by hand.
- **Verses in a corrector's hand** are not shown anywhere (the rule is the first hand): for example Job 17:1-12, Jeremiah 39:2-3, 2 Esdras 21:16, 20-21, 28-29, 32-35 and 22:4-6, 15-21, 38, 40-41, Psalm 48:18, 135:23.
- Books of which the transcription has no text at all (among them Hosea, Amos, Micah, Ezekiel and Daniel, and everything else between Genesis and 1 Chronicles apart from the fragments named above) cannot be added.

## 8. What the integrator must do

1. **Build chain.** Run `python3 scripts/import_sinaiticus_ot_rest.py --no-fetch` and then `python3 scripts/sinaiticus_lxx_english.py` after any importer or fix script that writes `verified-sinaiticus-*.json` and before `sync_legacy_rows.py` and `strict_three_parts.py` (in `build_all.sh`: straight after `integrate_collections.py`). Both are no-ops when nothing has changed. `--no-fetch` keeps the build from going to the network; without it the importer fetches any photograph that is missing.
2. **Catalogue rows** for the new entries: `data/sources/sinaiticus-ot/new_entries.json` has one row per new entry (id, title, book, chapter, language, source, description, slug, scans.pages with captions). Fields the existing rows also carry and that are a catalogue decision are not in it: author_id, era, tradition, category, date_approx, century, themes, status. `data/texts.json` was not edited.
3. **Reading order.** `scripts/build_reading_order.py` `OT_ORDER` has none of the new book keys: gen, num, 1chr, 2esd, esth, lam. Suggested order: gen, num, 1chr, 2esd, esth, tobit, judith, 1macc, 4macc, isa, jer, lam, joel, obad, jonah, nahum, hab, zeph, hag, zech, mal, ps, prov, eccl, song, wisdom, sirach, job (the order of the codex).
4. **Compare page.** `scripts/build_compare.py` takes the English of every non-Alexandrinus entry as its "King James Version" column. The Sinaiticus Old Testament entries are now Brenton and must be left out of that column (or labelled Brenton).
5. **Collection label.** `scripts/collections_lib.py` LEGACY `translator_name` for Sinaiticus says "King James Version (1611); Brenton; Lightfoot". The Old Testament is now Brenton, with Simpson for Tobit; the King James Apocrypha remains for Judith, Wisdom, Sirach and 1 Maccabees.
6. **Older fix scripts.** The King James renumbering scripts are held off by `verification.lxx_psalm_numbering_fixed` and `versification_fixed`; both flags are kept (and set on the new entries). They must not be run with the flags removed.
7. **Loaders that drop text.** `brenton()` in `scripts/import_lxx_alexandrinus.py` and `load_usfm()` in `scripts/import_sinaiticus_extra.py` drop USFM paragraphs that continue a verse without a new verse marker, so some Alexandrinus verses and 4 Maccabees verses were short. The first script reads the USFM itself and keeps them; the Alexandrinus collection still has the gap.
8. **Label-based measurements.** An English verse label now differs from the Greek label on purpose wherever `verification.english_renumbering` says so. A check that compares labels must read that table.
10. **`validate_strict.py`** reads `data/texts.json`, so it does not see the new entries until they have rows. Run directly on the 204 new entries, its `validate_entry` reports one thing only: NO_HTML_PAGE (the page is built by the build chain). Every other rule passes.
9. **`qc2_sinaiticus_folios.py fix`**, if it is run again, leaves the new entries' pages as they are but would write book numbers in place of names in `scan_folio_ranges` for Genesis, Numbers, 1 Chronicles, 2 Esdras, Esther and Lamentations: add those to its `BOOK_NAMES` first.

## 9. Checks at hand-over

- `python3 scripts/sinaiticus_lxx_english.py --check`, last line:

```
sinaiticus_lxx_english: 0 of 586 entries would change (check only)
```
- `python3 scripts/import_sinaiticus_ot_rest.py --check`, last line:

```
import_sinaiticus_ot_rest: 204 chapters, 704 sections, 4320 Greek verses; new image files made by this script so far: 136; not added: 0 (data/sources/sinaiticus-ot/import_skipped.txt); 0 change(s) would be made (check only)
```
- `python3 scripts/audit_three_parts.py --only sinaiticus`, last lines:

```
entries 903  sections 3320  collections 1
HARD FAILURES 0   warnings 1   sections whose note admits a missing part 4
collection                     ent    sec   no_scan   no_orig    no_eng wrong_scr orig_engl small_sca    coarse     dense eng_lowst len_ratio note_abse
sinaiticus                     903   3320         0         0         0         0         0         0         0         0         1         0         4
```
- `validate_strict.py` was not run over the whole library in the last pass; its `validate_entry` was run on the 586 entries here and reports only NO_HTML_PAGE, for the entries whose page is not built yet.
- `python3 scripts/strict_three_parts.py --check`, last line:

```
strict_three_parts: 0 change(s) in 0 entries (check only)
```

Last pass, by eye: 36 photographs of the added chapters were opened at the column and line their scan note gives (four sheets of crops); the opening words of the Greek stand there in all 36. All 40 pages of Simpson's Tobit were read. All 356 trimmed verses were read in their final form.
