# Akhmim Codex (Gospel of Peter): `akhmim-codex`

Importer: `scripts/import_akhmim-codex.py` (re-runnable; `--force` re-cuts the page images; plates are cached in
`$THEOSIS_CACHE` or `~/.cache/theosis-akhmim`).

## Contents

3 entries, 79 sections, 62 page images (codex pages 1-19 and 21-66; page 20 carries no text).

| Entry | Sections | Codex pages |
|---|---|---|
| `verified-akhmim-codex-gospel-of-peter` | 14 (Robinson's chapters 1-14) | 2-10 |
| `verified-akhmim-codex-apocalypse-of-peter` | 34 (M. R. James's verses 1-34) | 19, 18, 17, 16, 15, 14, 13 (reading order) |
| `verified-akhmim-codex-enoch-1-32` | 31 (chapters 1-3, 5-32; the manuscript has no chapter 4) | 21-66 |

### Gospel of Peter

The whole surviving Gospel of Peter (Akhmim codex pages 2-10) in
14 sections, one per chapter of J. Armitage Robinson's division. Each section shows Lods's lines for that chapter
(numbered page.line, part-lines where a chapter begins or ends mid-line) and points at the page(s) carrying them.

| Chapter | Codex lines | Chapter | Codex lines |
|---|---|---|---|
| 1 | 2.1-2.5 | 8 | 5.9-6.13 |
| 2 | 2.5-2.12 | 9 | 6.14-7.5 |
| 3 | 2.13-3.4 | 10 | 7.5-7.16 |
| 4 | 3.4-3.15 | 11 | 7.16-8.15 |
| 5 | 3.15-4.8 | 12 | 8.15-9.14 |
| 6 | 4.9-4.17 | 13 | 9.14-10.6 |
| 7 | 4.17-5.9 | 14 | 10.6-10.14 |

## Sources

- **Images**: A. Lods, *Mémoires publiés par les membres de la Mission archéologique française au Caire* IX.3
  (Paris 1893), heliogravure plates made from photographs of the manuscript taken at the Gizeh Museum
  (photographic facsimile; public domain). Internet Archive item `MMAF9.3`, images 0027-0031 = plates II-VI.
  Each plate prints two codex pages sideways with Lods's page number under each; the pages are cut out and turned
  upright (`site/assets/scans/akhmim-codex/akhmim-p01.jpg` ... `p10.jpg`; page 1, the cross, is in the catalogue row
  only).
- **Greek**: Lods's diplomatic transcription (same volume, pp. 219-224), with his page and line numbers, transcribed
  line by line from the printed pages into `data/sources/akhmim-codex/lods1893_gospel_of_peter.txt` and checked
  word by word against a Tesseract OCR of the same pages (all differences traced to OCR errors). Lacuna dots were
  counted on the full-resolution page images. Bars over nomina sacra and over a final letter standing for nu are
  combining overlines.
- **English**: J. Armitage Robinson, "The Gospel according to Peter", *Ante-Nicene Fathers* IX (1896), Wikisource
  transcription (`anf9_gospel_of_peter.wiki`), public domain. Robinson revised it against the photographic facsimile.

## Mapping method

Page and line numbers are printed by Lods for every line. Plate and page identification: Lods's page numbers under
each plate page, plus the first line of each page read on the plate (recorded per section). Chapter openings were
located in Lods's lines by their Greek words (table `CHAPTERS` in the importer) and checked against the beginning
and end of each of Robinson's English chapters.

## Apocalypse of Peter (added 2026-11-12)

- **Images**: Lods plates VII-X (IA images 0032-0035), pages 19/20, 17/18, 15/16, 13/14; page numbers read under each plate page.
  The text runs backwards through the page numbers (19, 18, 17, 16, 15, 14, 13); pages 19 and 14 have a cross above line 1.
- **Greek**: Lods's diplomatic transcription, pp. 224-228 (IA images 0011-0015), transcribed line by line into
  `data/sources/akhmim-codex/lods1893_apocalypse_of_peter.txt` from the page images, with a Tesseract OCR as a helper
  (every OCR difference traced to an OCR error). Lacuna dots were counted on the full-resolution images by
  connected-component counting and by eye (e.g. 19.17 and 19.18: 13 dots; 15.8: 15; 16.7-16.8 as printed).
  Lods's spellings are kept (19.4 πινωντας, 17.11 τοπως, 17.14 σχολαζον, 16.9 ελευσεθαι).
- **English**: M. R. James, The Apocryphal New Testament (1924), "The Akhmim Fragment" 1-34, earlychristianwritings.com
  transcription (`ecw/apocalypsepeter-mrjames.html`); James's comment on Job at v. 30 is moved to the notes.
  Public domain in the US (published 1924).
- **Mapping**: each verse opening was located in Lods's lines by its Greek words (table `APOC_VERSES`); page and line
  numbers are Lods's; the first line of each page was compared on the plate (`APOC_PAGE_CHECK`).

## Greek 1 Enoch 1-32 (added 2026-11-12)

- **Images**: Lods plates of pages 21-66 (IA images 0036-0058), cut and turned upright like the others; all 46 page numbers
  read under the plate pages.
- **Greek**: Swete, The Old Testament in Greek III (1905), First1KGreek `tlg1463.tlg001.1st1K-grc1` (CC BY-SA 4.0).
  Proofread against Swete's printed pages (archive.org `theoldtestamenti03swetuoft`, leaves 813-832): two OCR passes aligned
  with the digital text, and every word neither OCR confirmed (about 390) looked up on the page image. 137 digitisation
  errors corrected (`ENOCH_FIXES`), e.g. 1.5 ἄκουσιν -> ᾄσουσιν, 2.2/2.3/3.1 ἕτε/δετε -> ἴδετε, 6.7 names (Χωχαριήλ,
  Ταμιήλ, Θωνιήλ, Τουριήλ), 9.1 Γότε παρζακύψαντες -> Τότε παρ[α]κύψαντες, 18.16 μυρίαον -> μυρίων, and the
  missing words of 20.4 (ὁ εἷς ... φωστήρων). The Greek is Swete's edited text of the Akhmim manuscript, not a diplomatic
  transcription. Swete's apparatus and his parallel Syncellus texts are left out.
- **English**: R. H. Charles, The Book of Enoch (1917), from `data/sources/enoch-ethiopic/charles_1917_chapters.json`
  (prepared by the enoch-ethiopic importer). Charles translates the Ethiopic, so the English does not always match the
  Greek. Only for some verses of chapters 22, 27 and 32 does he print a separate translation of the Akhmim Greek (22: vv.
  2, 5, 6, 8-14; 27: vv. 2-3; 32: vv. 1 and 3); those are used, and each of these sections now says which verses are from
  the Greek and which from the Ethiopic (corrected after QC wave 2: the note had said the whole chapter was from the Greek).
- **Enoch 32.6**: the manuscript stops on the last written line of p. 66 with ‹φρονησεως εξ ου εφαγεν ο πατηρ σου›; the
  rest of the page is blank. Charles's English for verse 6 goes on with the Ethiopic ("old (in years) and thy aged
  mother ... driven out of the garden"); the section note and the introduction say these words are not on the page
  (rule 7). The English was kept whole rather than cut, because Charles's word order ("of which thy father old (in
  years) and thy aged mother ... have eaten") has no clean break at the Greek's last word.
- **Mapping**: one section per chapter. The first words of every page were read on the plates (`ENOCH_PAGES`, with
  whether the page opens mid-verse) and checked against Lods's list of page, line, chapter and verse (1893, pp. 230-232;
  e.g. 23,8-9 = 1.1; 33,13 = 8.1; 51,13-16 = 15.1; 57,3-4 = 19.1; 65,26-66,1 = 31.3). A chapter lists every page from
  the one where it begins to the one where it ends.
- **Doublet**: pages 21-23 (to line 8) carry a second copy of 19.3-21.9 that the scribe wrote before beginning the book
  in 23, line 8 (line 8 reads '[θη] μοι και ειπεν λογος ευλογιας ε-', and 1.1 begins at λογος; line 9 'νωχ καθως
  ευλογησεν εκλε-'; corrected after QC wave 2, the note had put line 9's words on line 8) (Lods's list: 21,5 = 20.3; 21,19 = 21.1; 22,2 = 21.3; 23,7 = 21.9). Those pages are linked from
  chapters 19-21 with a note; the Greek shown is the main copy (pages 57-59), not the doublet's wording.

## Gaps and open questions

- The doublet's own wording (19.3-21.9 on pages 21-23) is not given as a separate text; Swete prints it in his lower
  register and it could be added as `edition_text` later.
- Enoch chapter 4 and the first words of 5.1 are not in the manuscript (the copyist skipped from 3.1 to 5.1).
- The top lines of several Enoch pages (21-26, 30, 37) are damaged on the photographs; their page spans rest on the
  first legible line and on Lods's list.
- At 7.7 of the Gospel of Peter Lods prints the bracketed restoration as `[αν οι]` (editions read αυτοι); kept as printed.
- Dates proposed for the codex vary from the 6th to the 9th century; the introductions say so.
