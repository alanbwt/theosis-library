# herodotus

**Entries:** one entry per group of about 10-20 chapters (`verified-herodotus-book-<book>-<first>-<last>-<slug>`),
shelf Greece, era Classical. Each section is the text of one page of the manuscript (or the part of a page that
falls within the entry's chapters). Built by `scripts/import_herodotus.py` from `data/sources/herodotus/page_map.json`.

Status: books 1-4 complete (57 entries, 437 sections, fol. 1r-197v; `check_collection.py herodotus`: 0 hard
failures, 0 warnings). Books 5-9 are not built. Book 5 begins on fol. 198r (title Τερψιχόρη ε´); the page map has
readings for 198r only. To continue: read the remaining breaks, raise `verified_through` in the page map, add the
book to `complete_books` and its chapter groups to GROUPS, and rerun the importer.

Prefix: `verified-herodotus-book-`, not `verified-herodotus-`, because the shorter prefix would also match the
existing `verified-herodotus-egypt-*` files (the checker would report them as orphans and `collections_lib` would
count them as rows of this collection).

## Contents
| book | entries | folios |
|---|---|---|
| 1 | 1.1-14, 15-25, 26-45, 46-56, 57-70, 71-85, 86-94, 95-106, 107-122, 123-130, 131-140, 141-151, 152-161, 162-177, 178-187, 188-200, 201-216 | 1r-55v |
| 2 | 2.1-18, 19-34, 35-53, 54-64, 65-76, 77-90, 91-98, 99-110, 111-123, 124-136, 137-150, 151-169, 170-182 | 56r-102r |
| 3 | 3.1-16, 17-29, 30-38, 39-49, 50-60, 61-79, 80-88, 89-105, 106-117, 118-138, 139-149, 150-160 | 102v-146v |
| 4 | 4.1-15, 16-36, 37-45, 46-58, 59-75, 76-82, 83-98, 99-117, 118-131, 132-142, 143-158, 159-167, 168-185, 186-199, 200-205 | 147r-197v |

## Sources
- Scans: Florence, Biblioteca Medicea Laurenziana, Plut. 70.3 (codex A, 10th c., 374 fols., 31 lines a page),
  the oldest manuscript of the complete Histories, from the Teca Digitale IIIF (record plutei 1358114, access
  "Pubblico"; spec rule 9). Saved at 1500 px wide.
- Greek: Perseus canonical-greekLit tlg0016.tlg001.perseus-grc2, the Greek printed in Godley's Loeb (1920-1925),
  CC BY-SA 4.0, used throughout (the same text as the herodotus-egypt collection). `<del>` shown in square brackets,
  `<gap>` as [...], note markers omitted. One digitisation error corrected to the printed page (GREEK_FIXES:
  1.153.1 dittography "ἑωυτῷ προαγορεύουσι·", checked on the 1920 printing).
- English: A. D. Godley, Loeb vols. 1-4 (1920-1925), public domain, from the Wikisource transcriptions
  "Herodotus The Persian Wars (Godley)/Book I-IX" (cached in data/sources/herodotus). Not the Perseus English,
  which is modernised. Footnotes omitted. Two Wikisource typos in Book II corrected (as in herodotus-egypt).
  Godley's English prints only chapter numbers: the section numbers were placed by aligning each chapter
  word by word with the Perseus version of his translation (which carries sections) and moving each start to the
  nearest sentence end where one lies within 60 characters.

## Mapping
For every page the first and last words were read on the photograph (strips of the first and last lines; larger
crops where readers' notes in the margins or faded lines confused the line finder) and located in the Greek by an
edit-distance match. Consecutive pages must join with no gap: the end of each page must be immediately followed by
the start of the next. Every remaining difference at a page break is explained in the page map (`join`) and in the
scan notes (e.g. 1.35.3 εἰμὶ παῖς and 1.181.5 ἀνθρώπων are not at the breaks; 1.50.3 the manuscript reads ἐν τοῖσι
Κορινθίων θησαυροῖσι). Breaks for fol. 78v-92v (2.96-2.147) were taken from the herodotus-egypt collection, where
they were read on the same images, and checked for continuity here. Each scan note quotes the first and last words
of the page from the edition with their chapter.section.

Greek per section: cut exactly at the page break (at word level; a word divided between two pages goes with the
first page, and the note says so). English per section: each of Godley's sections goes with the page part that holds
most of its Greek letters; a section that begins inside one of Godley's sentences stays with the page of that
sentence's start, so every page's English begins and ends at a sentence end. A page part with no English of its own
(a few words at a chapter-group boundary) is joined to the neighbouring page in one section listing both images.
Each note gives the exact Greek and English ranges.

## Notes on the manuscript
Many pages carry readers' notes in the lower or upper margin (summaries such as "on Solon and Croesus", a list of
the seven conspirators at 3.70, an oracle in hexameters at 1.65); these are mentioned in the notes. On fol. 64v three
lines in the lower margin give words of 2.36.1. Books end with the red subscription Ἡροδότου α´ (55v), β´ (102r),
γ´ (146v), δ´ (197v, with a stichometric figure); books begin under red titles with the Muse names (Εὐτέρπη 56r, Θάλεια 102v, Μελπομένη 147r, Τερψιχόρη 198r). Book 4 breaks at 4.67.2 (καὶ διαλύων χρᾷ) and 4.78.4 (ἐφύλασσον) are noted as not at the page break.

## Uncertainties
- 1.203.1 (fol. 52r/52v): the edition's ἐστὶ before ἑτέρη was not read at the break; 3.117.3 (fol. 134r/134v): τοῦ
  appears to stand at the end of one page and the start of the next. Both are stated in the notes.
- English section numbers are placed by an automatic word alignment with the Perseus version of Godley; a number
  can sit a clause away from where Perseus puts it. The page cuts use only section starts that fall at sentence ends.

## Open questions
- The page map records readings, not full transcriptions; the Greek shown is the edition, whose wording differs from
  the manuscript in places.
- `data/authors.json` already has a `herodotus` author; this collection reuses it.
