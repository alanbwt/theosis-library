# euripides-medea: Euripides, Medea (complete, 1-1419; verse 1121 is not in the manuscript)

Importer: `scripts/import_euripides-medea.py` (re-runnable, offline; sources cached in `data/sources/euripides-medea/`, scans in `site/assets/scans/euripides-medea/`).
Shelf: Greece. Language code grc. Author id `euripides` (already in `data/authors.json`; no author row added).
Built 2026-12-24.

## Contents

4 entries, 38 sections, 38 image files. One section per manuscript page.

| order | entry | sections | manuscript pages |
|---|---|---|---|
| 1 | `verified-euripides-medea-1-270-the-nurse-and-the-women-of-corinth` | 7 | Laur. Plut. 31.10 fol. 46r-49r |
| 2 | `verified-euripides-medea-271-625-creon-and-jason` | 10 | fol. 49v-54r |
| 3 | `verified-euripides-medea-626-1025-aegeus-and-the-gifts` | 10 | fol. 54v-59r |
| 4 | `verified-euripides-medea-1026-1419-the-children-and-the-chariot` | 11 | fol. 59v-64v |

## Sources

- Scans: Florence, Biblioteca Medicea Laurenziana, Plut. 31.10 (paper, library dating 1301-1400, Euripides and Sophocles), Teca digitale BML. The full-size photographs were already in `data/sources/euripides-medea/photos/` (gitignored) when this build began; the importer uses only those. On 2026-12-24 the CONTENTdm host answered requests for robots.txt with a 403 or a bot check, so nothing further was fetched from it. Terms: the record says "Diritti di accesso: Pubblico" and states no reuse licence; no terms page was found. Credit line as for the other BML collections.
- Greek: Gilbert Murray, Euripidis Fabulae I (Oxford 1902), Perseus `tlg0006.tlg003.perseus-grc2` (CC BY-SA 4.0; edition public domain).
- English: E. P. Coleridge, The Plays of Euripides I (George Bell, 1906), Perseus `tlg0006.tlg003.perseus-eng2` (CC BY-SA 4.0; public domain by date, not modernised). Compared by script with the archive.org OCR of the same printing (`playseuripides02colegoog`). Six slips of the Perseus text are corrected in `ENG_FIX`; "friend" (p. 34) was checked on the page image, the other five rest on the OCR and the sense. "o'erthrow" (p. 38) and "Whate'er" (p. 54) were checked on the page images and stand.

## Mapping method

- Every page from fol. 46r to 64v was read on enlarged, contrast-enhanced crops: the first and last verse, and the opening words of each written line between them, against Murray's Greek. The first and last verse of every page were then read a second time, and the words are stored in `PAGES` (abbreviations written out) and quoted in each scan_note.
- 46r begins with the end of the hypothesis and the cast list; the play ends on 64v, followed by its end title and the hypothesis of the Phoenissae.
- English: where a page ends inside one of the Perseus portions of Coleridge's prose, it is cut at the clause nearest the break (`CUTS`).

## Gaps and notes

- 1121 is not on fol. 60v: 1120 is followed at once by 1122. Both columns show "[not in this manuscript]" and Coleridge's words for it are left out (`ABSENT_ENGLISH`).
- Murray's supplements in 144 and 752 and the cry after 1270 are not on the pages and are left out. For 752 Coleridge's "by the sun-god's holy beam" is kept, since the page has other words for the sun's light there; the scan_note says so.
- 1271-1274 are printed in the order of the page, which is also Coleridge's order. Murray moves 1273-1274 up.
- 459 and 1388 are written small beside the line before them.
- An old repair covers some letters of 856-860 (fol. 57r) and 895-901 (fol. 57v).
- The Greek column is Murray's edition, not a transcription; the manuscript often differs (for example 487 φόβον, 1182 ἀνθήπτετο, 1255 σᾶς).

## Limits of the check

Only the opening words of the lines inside each page were read, not every word.

## Checker results (2026-12-24)

- `python3 scripts/check_collection.py euripides-medea`: 4 entries, 38 sections, 0 hard failures, 0 warnings.
- `python3 scripts/audit_three_parts.py --only euripides-medea`: HARD FAILURES 0, warnings 0, sections whose note admits a missing part 2 (the 1121 note, fol. 60v, and the note on 1271-1274, fol. 62v).
- `strict_three_parts.fix_entry` run on the four entries only, without writing: 0 changes.

## Proposed atlas block (for the integrator)

```json
"euripides-medea": {"region": "greece", "place": "athens", "note": "First staged in Athens in 431 BCE",
          "composed": [-431, -431], "copy": [1301, 1400], "medium": "codex",
          "cover": "euripides-medea/laur31-10-f46r.jpg", "fit": "cover", "focus": [0.5, 0.4]}
```
