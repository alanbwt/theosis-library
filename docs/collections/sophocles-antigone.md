# sophocles-antigone: Sophocles, Antigone (complete, 1-1353; verse 1167 is not in the manuscript)

Importer: `scripts/import_sophocles-antigone.py` (re-runnable; sources cached in `data/sources/sophocles-antigone/`, scans in `site/assets/scans/sophocles-antigone/`).
Shelf: Greece. Language code grc. Era Classical, tradition greek, category literature. Author id `sophocles` (already in `data/authors.json`; no author row added).
Built 2026-12-24.

## Contents

4 entries, 29 sections, 29 image files. One section per manuscript page; each holds exactly the verses that stand on that page.

| order | entry | sections | manuscript pages |
|---|---|---|---|
| 1 | `verified-sophocles-antigone-1-364-the-edict-and-the-burial` | 8 (1-43, 44-90, 91-131, 132-174, 175-219, 220-267, 268-315, 316-364) | Laur. Plut. 32.9 fol. 50r-53v |
| 2 | `verified-sophocles-antigone-365-653-the-unwritten-laws` | 6 (365-413, 414-461, 462-509, 510-557, 558-606, 607-653) | fol. 54r-56v |
| 3 | `verified-sophocles-antigone-654-987-haemon-and-the-last-journey` | 7 (654-701, 702-749, 750-800, 801-849, 850-895, 896-943, 944-987) | fol. 57r-60r |
| 4 | `verified-sophocles-antigone-988-1353-teiresias-and-the-fall-of-creon` | 8 (988-1034, 1035-1082, 1083-1130, 1131-1179, 1180-1227, 1228-1273, 1274-1324, 1325-1353) | fol. 60v-64r |

Every line of the Greek edition (1-1353) is in exactly one section. One verse, 1167, is not written in the manuscript and is shown as a marker only (see Gaps).

## Sources

- Scans: Florence, Biblioteca Medicea Laurenziana, Plut. 32.9 (Sophocles siglum L; 10th century, library dating 901-1000), Teca digitale BML (CONTENTdm IIIF), manifest `https://cdm21059.contentdm.oclc.org/iiif/2/plutei:711140/manifest.json`. Fol. 50r = id 710703 ... fol. 64r = id 710731 (the importer checks every id against the manifest's "Carta" labels). One JPEG per page, height 2,000 px, quality 82, about 0.5 MB each (13.9 MB in all). Terms as recorded for the other BML collections.
- Greek: Francis Storr, Sophocles I (Loeb Classical Library, 1912), Perseus `tlg0011.tlg002.perseus-grc2` (CC BY-SA 4.0; edition public domain). Speaker names from the Perseus `<sp>` markup. Variant notes inside lines are dropped.
- English: Sir Richard C. Jebb, The Tragedies of Sophocles translated into English prose (Cambridge University Press, 1904; printing of 1917), pp. 127-172. Public domain (published 1904, Jebb d. 1905). Text taken from the proofread Wikisource transcription of that printing (Index "Tragedies of Sophocles (Jebb 1917).djvu", Page: 139-184; all 46 pages proofread), fetched through the MediaWiki API with revision ids and cached in `jebb1917-wikisource-pages.json`. The page scan is archive.org `tragediesofsoph00soph`.
- Not used: the Perseus English (`perseus-eng2`), whose header says "Modernized by Perseus". It is in the source folder for reference only.

Checks on the English: the Wikisource text was compared word by word with the archive.org OCR of the same printing; every difference was an OCR error, and no correction was needed for this play. A punctuation slip shared by the transcription and the OCR would not be caught this way (one such was found in the Oedipus; a search for the same pattern here found none).

## Mapping method

- The first and the last verse line of every page from fol. 50r to 64r were read on enlarged, contrast-enhanced crops of the full-size IIIF images and identified in Storr's Greek. Each page's last verse was checked against the next page's first. The words read are stored in `PAGES` and quoted in every scan_note. The importer asserts that the words read occur in the edition's first and last line of the section.
- On pages written wholly or mainly in trimeters the written lines of the column were counted (nearly every page has 48) and compared with the number of verses the mapping gives the page. Every mismatch was looked at on an enlarged crop. That is how verses 68 and 69 (left out of the column, added by a corrector in a small script, fol. 50v) and the missing verse 1167 (fol. 62r) were found.
- Where the scribe's division of a lyric line puts its first words at the foot of one page and the rest at the head of the next, the line is printed with the second page, and that section lists both photographs. Two places: 607 (fol. 56r/56v) and 1131 (fol. 61v/62r).
- No page was placed by counting or by text length.
- English: Jebb's prose keeps the speeches of the Greek one for one (274 speeches; the importer asserts the count, the speaker of every speech, and that each of Jebb's marginal numbers falls inside its speech). Every English speech is numbered with the first verse of its Greek speech. Where a page ends inside a speech (18 page breaks), the English is cut at the clause nearest the break; the cut phrases are in `CUTS`, each chosen by reading the Greek and the English at that break, and each scan_note quotes where the English begins and ends. Because English word order differs from the Greek, a cut can sit a few words off the verse division.

## Gaps and notes

- Verse 1167 (ζῆν τοῦτον, ἀλλ᾽ ἔμψυχον ἡγοῦμαι νεκρόν) is not in this manuscript: on fol. 62r verse 1166 is followed directly by 1168 (read on an enlarged crop; nothing is added in the margin except a scholion on the words οὐ τίθημ᾽ ἐγώ). The editions take the verse from a quotation by Athenaeus. Under rule 11 it has no Greek and no English here: both columns show the marker "[not in this manuscript]" under the number 1167, and Jebb's words for it ("as living,—I hold him but a breathing corpse.") are cut out by an exact-phrase rule in the importer (`ABSENT_ENGLISH`). His sentence therefore breaks off at "I count him not", as the Greek on the page does.
- Two words that Storr adds by conjecture to fill the metre are not in the manuscript and are left out of the Greek (`ADD_DROP`): ἄρχων in 156 (the page reads κρέων ὁ μενοικέως νεοχμὸς, fol. 51v) and ἄξενος in 967 (the page reads ἠδ᾽ ὁ θρηίκων σαλμυδησσός, fol. 60r). Both places were read on the images. Jebb's English has no word for ἄξενος; for 156 his "our new ruler" does have a word for the supplement, and the scan_note says so.
- Speakers: at 935-936 Storr gives the lines to the chorus, Jebb to Creon; the manuscript has Creon's mark (κρέ) before 935 (read on fol. 59v). Each column keeps its own speaker and the scan_note says so. Jebb heads the speeches of both messengers "Messenger"; the Greek edition calls the second one Ἐξάγγελος (five speeches, 1278-1316). The importer lists these six differences in `SPEAKER_DIFF` and fails on any other.
- Readings: where the manuscript's wording differs from Storr's at a page edge or at a place that was read for another reason, the scan_note says so (267 μήτ᾽; 414 ἀφειδήσοι; 606 ὁ παντογήρως; 607 οὔτ᾽ ἀκάματοι θεῶν). At 414 and 606 Storr prints a conjecture, and Jebb's English translates the conjecture, not the manuscript's word; both notes say this. The Greek column is Storr's edition throughout, not a transcription.
- Numbering: Storr's text numbers the first lines of two songs one higher than the usual count (333 for 332, 583 for 582); the notes give both. In the songs the edition prints several short verses as one line under the number of the first, so section labels use the usual verse range of the page (for example 801-849, 1274-1324) even where the last numbered line in the Greek column is lower (847, 1321). Cries outside the metre keep Perseus' lettered numbers (161b, 323a, 1048a, 1261a, 1284a).
- Jebb's marginal verse numbers (every tenth verse) are kept inside the English where the transcription sets them. They mark the neighbourhood of the verse, not its first word. One that would stand at the very end of a paragraph, or that repeats a speech's own number, is left out.
- Fol. 49v, between the two plays, has no verse of either (an oracle given to Laius, the riddle of the Sphinx, the list of persons of the Antigone) and is not included. The prose hypothesis that follows the last verse on fol. 64r is on the photograph but is not transcribed or translated.

## Limits of the check

- On pages that are wholly or partly lyric or anapaestic (fol. 51r, 51v, 53v, 54r, 56r, 56v, 58r, 58v, 59r, 59v, 60r, 61v, 62r, 63r, 63v, 64r) the scribe's line division differs from the edition's, so the line count cannot confirm every verse. There only the first and last verses of the page were read, plus the places named above. A verse left out by the scribe inside a song on those pages would not have been caught by this method.
- Inside the trimeter pages the count shows that the number of lines is right; individual lines in the middle of a page were not each read.

## Checker results (2026-12-24)

- `python3 scripts/check_collection.py sophocles-antigone`: 4 entries, 29 sections, 0 hard failures, 0 warnings.
- `python3 scripts/audit_three_parts.py --only sophocles-antigone`: HARD FAILURES 0, warnings 0, sections whose note admits a missing part 0.

## Proposed atlas block (for the integrator)

```json
"sophocles-antigone": {"region": "greece", "place": "athens", "note": "First staged in Athens, at the festival of Dionysus",
          "composed": [-443, -440], "copy": [950, 1000], "medium": "codex",
          "cover": "sophocles-antigone/laur32-9-f50r.jpg", "fit": "cover", "focus": [0.5, 0.3]}
```

`athens` is already in `"places"`. `copy` follows the block already used for `aeschylus-prometheus`, which is the same codex. The cover is the page on which the play begins (title σοφοκλέους ἀντιγόνη above the first verse). The date of the first performance is not recorded; about 442 BCE is the usual placing.
