# sophocles-oedipus-tyrannus: Sophocles, Oedipus the King (complete, 1-1530)

Importer: `scripts/import_sophocles-oedipus-tyrannus.py` (re-runnable; sources cached in `data/sources/sophocles-oedipus-tyrannus/`, scans in `site/assets/scans/sophocles-oedipus-tyrannus/`).
Shelf: Greece. Language code grc. Era Classical, tradition greek, category literature. Author id `sophocles` (already in `data/authors.json`; no author row added).
Built 2026-12-24.

## Contents

4 entries, 32 sections, 32 image files. One section per manuscript page; each holds exactly the verses that stand on that page.

| order | entry | sections | manuscript pages |
|---|---|---|---|
| 1 | `verified-sophocles-oedipus-tyrannus-1-470-the-plague-and-the-seer` | 10 (1-44, 45-93, 94-142, 143-180, 181-231, 232-279, 280-327, 328-375, 376-423, 424-470) | Laur. Plut. 32.9 fol. 33v-38r |
| 2 | `verified-sophocles-oedipus-tyrannus-471-900-creon-and-iocasta` | 9 (471-521, 522-569, 570-618, 619-660, 661-708, 709-756, 757-805, 806-853, 854-900) | fol. 38v-42v (section 471-521 also shows the foot of 38r) |
| 3 | `verified-sophocles-oedipus-tyrannus-901-1191-the-messenger-and-the-herdsman` | 6 (901-949, 950-997, 998-1045, 1046-1094, 1095-1144, 1145-1191) | fol. 43r-45v (section 901-949 also shows the foot of 42v) |
| 4 | `verified-sophocles-oedipus-tyrannus-1192-1530-the-fall-of-oedipus` | 7 (1192-1239, 1240-1287, 1288-1338, 1339-1394, 1395-1442, 1443-1490, 1491-1530) | fol. 46r-49r |

The play is complete: every line of the Greek edition (1-1530) is in exactly one section.

## Sources

- Scans: Florence, Biblioteca Medicea Laurenziana, Plut. 32.9 (Sophocles siglum L; 10th century, library dating 901-1000), Teca digitale BML (CONTENTdm IIIF), manifest `https://cdm21059.contentdm.oclc.org/iiif/2/plutei:711140/manifest.json`. Fol. 33v = id 710670 ... fol. 49r = id 710701 (the importer checks every id against the manifest's "Carta" labels). One JPEG per page, height 2,000 px, quality 82, about 0.5 MB each (16.4 MB in all). Terms as recorded for the other BML collections (Aeschylus, same codex).
- Greek: Francis Storr, Sophocles I (Loeb Classical Library, 1912), Perseus `tlg0011.tlg004.perseus-grc2` (CC BY-SA 4.0; edition public domain). Speaker names from the Perseus `<sp>` markup. Variant notes inside lines are dropped.
- English: Sir Richard C. Jebb, The Tragedies of Sophocles translated into English prose (Cambridge University Press, 1904; printing of 1917), pp. 3-58. Public domain (published 1904, Jebb d. 1905). Text taken from the proofread Wikisource transcription of that printing (Index "Tragedies of Sophocles (Jebb 1917).djvu", Page: 15-70; 55 pages proofread, 1 validated), fetched through the MediaWiki API with revision ids and cached in `jebb1917-wikisource-pages.json`. The page scan is archive.org `tragediesofsoph00soph`.
- Not used: the Perseus English (`perseus-eng2`). Its header says "Modernized by Perseus", so it is not Jebb's printed text. It is in the source folder for reference only.

Checks on the English: the Wikisource text was compared word by word with the archive.org OCR of the same printing; every difference was an OCR error. Three slips of the transcription were found and corrected in the importer after reading the page images of the print: "stands m the front" for "stands in the front" (p. 27), "the science of the seer, I will give" for "the science of the seer. I will give" (p. 29), and the marginal number 1020 for 1120 (p. 43). Punctuation was also compared; the differences were OCR noise. Punctuation slips shared by the transcription and the OCR would not be caught this way; one such was found by a separate search (the p. 29 case) and no other turned up.

## Mapping method

- The first and the last verse line of every page from fol. 33v to 49r were read on enlarged, contrast-enhanced crops of the full-size IIIF images and identified in Storr's Greek. Each page's last verse was checked against the next page's first. The words read are stored in `PAGES` and quoted in every scan_note. The importer asserts that the words read occur in the edition's first and last line of the section.
- On pages written wholly or mainly in trimeters the written lines of the column were counted (nearly every page has 48) and compared with the number of verses the mapping gives the page. Every mismatch was looked at on an enlarged crop. That is how the verses outside the column were found: 62 (written small on the line of 61, fol. 34r), 141 (right margin beside 140, fol. 34v), 579 (right margin beside 578, fol. 39v), 800 (left out of the column, added in the right margin beside 799 in a later hand, fol. 41v). All four are on the photographs and are named in the scan_notes.
- Where the scribe's division of a lyric line puts its first words at the foot of one page and the rest at the head of the next, the line is printed with the second page, and that section lists both photographs. Five places: 181 (fol. 35r/35v), 471 (38r/38v), 661 (40r/40v), 901 (42v/43r), 1095 (44v/45r).
- No page was placed by counting or by text length.
- English: Jebb's prose keeps the speeches of the Greek one for one (441 speeches; the importer asserts the count, the speaker of every speech, and that each of Jebb's marginal numbers falls inside its speech). Every English speech is numbered with the first verse of its Greek speech. Where a page ends inside a speech (23 page breaks), the English is cut at the clause nearest the break; the cut phrases are in `CUTS`, each chosen by reading the Greek and the English at that break, and each scan_note quotes where the English begins and ends. Because English word order differs from the Greek, a cut can sit a few words off the verse division.

## Notes and gaps

- No verse of the play is missing from the manuscript, so there is no gap in this key.
- Line 625a: Storr marks a verse as lost after 625 (an empty line in Perseus), and Jebb prints an English supplement for it in brackets and smaller type. The manuscript has nothing there. Both are left out, and the scan_note for fol. 40r says so. That note also records what the page shows: 624 carries the speaker's mark of Creon and 625 that of Oedipus (the edition gives them the other way round), and 624 begins ὅταν.
- Numbering: Perseus numbers verses 1280-1289 as "1279a, 1280 ... 1288"; the importer shows the usual numbers (`NUMBER_FIX`). In the lyric dialogue 649-659 Perseus' numbers run one or two behind the usual count; left as they are and said in the translator's notes. Half-lines of divided verses keep Perseus' letters (626a, 1173a, 1516a and so on).
- In the songs the edition prints several short verses as one line under the number of the first, so section labels use the usual verse range of the page (for example 1046-1094) even where the last numbered line in the Greek column is lower (1092).
- Manuscript readings that differ from Storr's text are noted where they sit on a page edge or were seen during the count (376, 624, 896, 943-944). The Greek column is Storr's edition throughout, not a transcription.
- Jebb's marginal verse numbers (every tenth verse) are kept inside the English where the transcription sets them. They mark the neighbourhood of the verse, not its first word. One that would stand at the very end of a paragraph, or that repeats a speech's own number, is left out.
- Stage directions and stanza marks are Jebb's, kept as printed.

## Limits of the check

- On pages that are wholly or partly lyric (fol. 35r, 35v, 38r, 38v, 40r, 40v, 42v, 43r, 44v, 45r, 45v, 46r, 47r, 47v) the scribe's line division differs from the edition's, so the line count cannot confirm every verse. There only the first and last verses of the page were read. A verse left out by the scribe inside a song on those pages would not have been caught by this method.
- Inside the trimeter pages the count shows that the number of lines is right; individual lines in the middle of a page were not each read.

## Checker results (2026-12-24)

- `python3 scripts/check_collection.py sophocles-oedipus-tyrannus`: 4 entries, 32 sections, 0 hard failures, 0 warnings.
- `python3 scripts/audit_three_parts.py --only sophocles-oedipus-tyrannus`: HARD FAILURES 0, warnings 0, sections whose note admits a missing part 0.

## Proposed atlas block (for the integrator)

```json
"sophocles-oedipus-tyrannus": {"region": "greece", "place": "athens", "note": "First staged in Athens, at the festival of Dionysus",
          "composed": [-435, -425], "copy": [950, 1000], "medium": "codex",
          "cover": "sophocles-oedipus-tyrannus/laur32-9-f33v.jpg", "fit": "cover", "focus": [0.5, 0.3]}
```

`athens` is already in `"places"`. `copy` follows the block already used for `aeschylus-prometheus`, which is the same codex. The cover is the page on which the play begins (title ΟΙΔΙΠΟΥΣ ΤΥΡΑΝΝΟΣ above the first verse). The date of the first performance is not recorded; the 420s BCE is the usual placing.
