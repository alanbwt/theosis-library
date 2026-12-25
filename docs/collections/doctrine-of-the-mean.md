# doctrine-of-the-mean: the Doctrine of the Mean on a bare-text print of 1612

- **Status:** complete. The whole main text in Zhu Xi's 33 chapters, 130 paragraphs. 1 entry, 18 sections, 18 image
  files (budget 20).
- **Importer:** `scripts/import_doctrine_of_the_mean.py` (rerun writes everything; `--no-download` skips the image
  fetch). It uses the page-by-page engine in `scripts/import_great_learning.py`.

## Witness

National Diet Library, Tokyo, call no. 838-5: 國子監校正四書正文 6卷 (cover title 官板文魁四書正文 國子監校正; first leaf
書林南國陳氏梓). Woodblock print of the bare main text (正文) of the Four Books in Zhu Xi's arrangement. Colophon on the last
page of the volume (frame 215, right-hand page): 萬曆壬子歲石馬陳弼廷繡梓, the renzi year of Wanli, 1612. The library's
record gives the publisher as 陳弼廷 and the date as 萬暦40. The same volume is the witness of `great-learning` and
`mencius`.

- Digital copy: https://dl.ndl.go.jp/pid/2538647 (DOI 10.11501/2538647), IIIF manifest
  https://dl.ndl.go.jp/api/iiif/2538647/manifest.json. The manifest marks the item PDM (public domain).
- Layout: nine columns to the page. The main text has eighteen large characters to the column, a ring ○ before each
  chapter and a small 節 between paragraphs (Zhu Xi's paragraphs, which Legge numbers). Zhu Xi's own remarks are
  printed in columns set lower than the main text. Sound glosses stand in the upper margin.
- The Doctrine of the Mean is the second book of the volume (heading 中庸二卷, end title 中庸二卷終). It fills 31 pages,
  from frame 12, left-hand page to frame 27, left-hand page.
- **The first two leaves are bound in the reverse order in this copy.** The text begins on 13L, goes on to 14R, then
  12L, 13R, 14L, and from 15R runs in the normal order. This was read on the pages: 13L carries the heading and
  chapter 1.1, 14R the rest of chapter 1, 12L the end of Zhu Xi's remark on chapter 1 and chapters 2 and 3, 13R
  chapters 4 to 6, 14L the last word of chapter 6 and chapters 7 and 8.
- **Images.** 31 pages would not fit a budget of 20 files, so: the five pages of the two misbound leaves are shown
  one page to a file, in reading order (`ndl2538647-013l`, `-014r`, `-012l`, `-013r`, `-014l`), and frames 15 to 27
  are shown as two-page openings (`ndl2538647-015.jpg` to `-027.jpg`, right-hand page read first). Each frame is
  5,508 x 5,310 px at the library; boxes measured from the paper edges are in
  `data/sources/doctrine-of-the-mean/page-crops.json`; every file is saved at 2,000 px on the long side, JPEG
  quality 82. In the openings a cell of the print's grid is about 78 px high.

## Entry and sections

`verified-doctrine-of-the-mean-01`, one section to a photograph.

| Section | Paragraphs (Legge) | Count | Photograph, and the next when the last paragraph runs over |
|---|---|---|---|
| c13l | 1.1 to 1.2 | 2 | 13L, 14R |
| c14r | 1.3 to 1.5 | 3 | 14R |
| c12l | 2.1 to 3 | 3 | 12L |
| c13r | 4.1 to 6 | 4 | 13R, 14L |
| c14l | 7 to 8 | 2 | 14L |
| c15 | 9 to 12.2 | 11 | 15, 16 |
| c16 | 12.3 to 14.2 | 8 | 16, 17 |
| c17 | 14.3 to 17.1 | 12 | 17, 18 |
| c18 | 17.2 to 19.2 | 9 | 18, 19 |
| c19 | 19.3 to 20.8 | 12 | 19, 20 |
| c20 | 20.9 to 20.14 | 6 | 20, 21 |
| c21 | 20.15 to 20.21 | 7 | 21 |
| c22 | 21 to 24 | 4 | 22 |
| c23 | 25.1 to 26.10 | 13 | 23, 24 |
| c24 | 27.1 to 28.5 | 12 | 24, 25 |
| c25 | 29.1 to 30.3 | 9 | 25, 26 |
| c26 | 31.1 to 33.1 | 8 | 26, 27 |
| c27 | 33.2 to 33.6 | 5 | 27 |

130 paragraphs, 3,568 Chinese characters.

## Sources

- **Chinese:** zh.wikisource 四書章句集註/中庸章句 (維基文庫點校本): the main text between Zhu Xi's commentary blocks. The
  breaks between commentary blocks are Zhu Xi's paragraphs. File and revision id in
  `data/sources/doctrine-of-the-mean/wikisource-zh/`. CC BY-SA 4.0 transcription of a public-domain text. Compared
  with the Chinese carried on the en.wikisource page of Legge's translation: orthographic variants only, no
  correction needed.
- **English:** James Legge, The Doctrine of the Mean, The Chinese Classics vol. 1 (1861; 2nd ed. Oxford 1893), e-text
  at http://nothingistic.org/library/confucius/mean/ (files in
  `data/sources/doctrine-of-the-mean/legge-nothingistic/`). It keeps Legge's chapter and paragraph numbers.
  Paragraph counts agree with the Chinese in all 33 chapters. Every run of four words was looked up in the scan of
  the 1893 print (https://archive.org/details/chineseclassics01legg); the runs not found were read one by one.
  The e-text spells in the American way and has a few slips; all are put back to the print (`EN_FIX`, each with the
  number of times it must apply, or the importer stops):
  - spelling, 44 places: honour and its forms (14), axe-handle (3), practise as a verb and its forms (8), favour(s)
    (2), centre, travelling, armour, skilful (2), labour(s) (6), connexion, demeanour, realise, recognised,
    tranquillity, vigour, "Such an one" (33.1);
  - wording, 6 places: "the emoluments of dignity" for "his emoluments" (17.4), "Both these are virtues" for "But
    these" (25.3), "produced in them" and "abound in them" for "in it" (26.9), "its full development" for "its fun
    development" (22), "sounds and appearances" for "sound and appearances" (33.6).
  The editor's line "This chapter continues next page" inside chapter 20 is dropped.

## Mapping method

1. Every page was viewed and the opening characters of all nine columns were read on the image and recorded, in
   reading order: `data/sources/doctrine-of-the-mean/column-heads.tsv` (279 rows; `T:` title column, `N:` column of
   Zhu Xi's remarks with its first five characters, `D:` a column that repeats the one before; print forms that
   differ in the last field).
2. The importer sets the received text out in the print's grid (ring before each chapter, one cell for each 節 mark,
   eighteen cells to the column, a new column for each chapter) and stops unless the first five cells of every text
   column agree with what was read, unless the remark columns fall between chapters, and unless every page has its
   nine columns.
3. A paragraph belongs to the photograph where it begins. A section is the paragraphs that begin on one photograph;
   `scan_pages` lists that photograph and the next one when its last paragraph runs over (never more than two).
4. Each `scan_note` gives the first and last column openings read on each page, which columns are titles or Zhu
   Xi's remarks, where the section's first paragraph begins, whether the photograph opens with the end of an earlier
   paragraph, print forms met at column openings, and what else was seen (the misbound leaves, the two slips of the
   block-cutter, damage).

Two slips of the block-cutter, both read on the images and written into the notes:

- **Frame 25:** column 1 of the left-hand page repeats column 9 of the right-hand page (惑知人也節是故君子動而世為天下道行而,
  29.4 to 29.5). The same column was cut at the end of one leaf and again at the start of the next.
- **Frame 26:** between column 9 of the right-hand page (…舟車所至人) and column 1 of the left-hand page (隊凡有血氣者…)
  one whole column of 31.4 is not printed: 力所通天之所覆地之所載日月所照霜露所, eighteen characters. A reader has written
  the words in red in the inner margin of the left-hand page. The Chinese shown is the received text, with the words.

Print forms read at column openings: 于 for 於 in three quotations from the Odes (16R column 2, 18R column 5, 27R
column 5), 脩 for 修 (19L column 4, 20R column 7, 20L column 2), 羣 for 群 (20L column 1).

## Gaps

- **Zhu Xi's remarks are on the photographs but are not given in Chinese or in English.** They are: his opening note
  (13L columns 2 to 8), his remark after chapter 1 (14R columns 7 to 9 and 12L columns 1 to 4), the note after each
  chapter (one column; three columns after chapters 12 and 21) and his closing remark (27L columns 3 to 8). Legge
  translates them in the 1893 volume; the e-text used does not carry them and the OCR of the print is too poor to
  quote from. Adding them needs Legge's renderings keyed in from the print.
- **Torn corners.** Named in the note of section c16 (this is why the audit counts 1 section whose note admits a
  missing part). In the Chinese column the lost characters are supplied from the received text inside square brackets
  (`LOST` in the importer), and the note says so:
  - 16R column 1: the last character (天, end of the quotation 鳶飛戾天, 12.3) is lost.
  - 16L column 8: the last four characters (素富貴行, 14.2) are lost; column 9: the last three (夷狄素) are lost and the
    乎 above them is damaged.
  - 17L column 9: the last character (富, 17.1) is damaged but can be read (note of c17).
- Legge's chapter headings, summaries and footnotes are not included.

## Uncertain

- The Chinese shown is the received text, not a transcription of this print. Variants were noted only at column
  openings and where the layout check exposed them; a full collation was not made. Legge translated the received text.
- The e-text uses double quotation marks where the 1893 print has single ones, and it does not reproduce Legge's
  breve (his Wăn appears as Wan). His other diacritics are kept.
- The red marginal note on frame 26 is in a reader's hand of unknown date.
- In the two-page openings the characters are smaller than in the single-page files of the other two collections
  from this volume (a cell of the print's grid is about 78 px high against about 91 px). Both checkers pass them; if the budget were 31 files, every
  page could be shown singly with no other change than `SINGLE` in the importer.

## Checks

```
python3 scripts/check_collection.py doctrine-of-the-mean
doctrine-of-the-mean: 1 entries, 18 sections, 0 hard failures, 0 warnings

python3 scripts/audit_three_parts.py --only doctrine-of-the-mean
HARD FAILURES 0   warnings 0   sections whose note admits a missing part 1
```

## Proposed atlas block

Uses the existing place `qufu` (Lu). The new author `zisi` is supplied in `data/collections/doctrine-of-the-mean.json`.

```json
"collections": {
  "doctrine-of-the-mean": {
    "region": "china",
    "place": "qufu",
    "note": "Tradition assigns the text to Zisi, grandson of Confucius, of the state of Lu",
    "composed": [-450, -200],
    "copy": [1612, 1612],
    "medium": "print",
    "cover": "doctrine-of-the-mean/ndl2538647-013l.jpg",
    "fit": "cover",
    "focus": [0.5, 0.35]
  }
}
```
