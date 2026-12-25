# great-learning: the Great Learning on a bare-text print of 1612

- **Status:** complete. The whole main text in Zhu Xi's arrangement: the classic text (經, 7 paragraphs) and the ten
  chapters of commentary (傳, 58 paragraphs). 1 entry, 15 sections, 15 page images (budget 20).
- **Importer:** `scripts/import_great_learning.py` (rerun writes everything; `--no-download` skips the image fetch).
  The same file holds the page-by-page engine that `scripts/import_doctrine_of_the_mean.py` reuses.

## Witness

National Diet Library, Tokyo, call no. 838-5: 國子監校正四書正文 6卷 (cover title 官板文魁四書正文 國子監校正; first leaf
書林南國陳氏梓). Woodblock print of the bare main text (正文) of the Four Books in Zhu Xi's arrangement. Colophon on the last
page of the volume (frame 215, right-hand page): 萬曆壬子歲石馬陳弼廷繡梓, the renzi year of Wanli, 1612. The library's
record gives the publisher as 陳弼廷 and the date as 萬暦40. The same volume is the witness of `mencius` and
`doctrine-of-the-mean`.

- Digital copy: https://dl.ndl.go.jp/pid/2538647 (DOI 10.11501/2538647), IIIF manifest
  https://dl.ndl.go.jp/api/iiif/2538647/manifest.json. The manifest marks the item PDM (public domain).
- Each frame is a two-page opening of 5,508 x 5,310 px. Each page was cut from its opening at the fold
  (`data/sources/great-learning/page-crops.json`, boxes measured from the paper edges) and saved at 2,000 px on the
  long side, JPEG quality 82. Files: `site/assets/scans/great-learning/ndl2538647-NNN{r|l}.jpg`.
- Layout: nine columns to the page. The main text has eighteen large characters to the column, a ring ○ before each
  chapter and a small 節 between paragraphs (Zhu Xi's paragraphs, which Legge numbers). Zhu Xi's own remarks are
  printed in columns set lower than the main text. Sound glosses stand in the upper margin.
- The Great Learning is the first book of the volume (heading 國子監校正四書正文大學一). Its main text runs from frame 4,
  left-hand page, column 7 to frame 11, left-hand page, column 9.

## Entry and sections

`verified-great-learning-01`, one section to a page.

| Section | Paragraphs (Legge) | Count | Page, and next page when the last paragraph runs over |
|---|---|---|---|
| c4l | Text 1 to 3 | 3 | 4L, 5R |
| c5r | Text 4 to 7 | 4 | 5R |
| c5l | Commentary 1.1 to 2.4 | 8 | 5L, 6R |
| c6r | Commentary 3.1 to 3.4 | 4 | 6R, 6L |
| c6l | Commentary 3.5 to 4 | 2 | 6L |
| c7r | Commentary 5.1 to 5.2 | 2 | 7R |
| c7l | Commentary 6.1 to 6.4 | 4 | 7L, 8R |
| c8r | Commentary 7.1 to 8.1 | 4 | 8R, 8L |
| c8l | Commentary 8.2 to 9.1 | 3 | 8L, 9R |
| c9r | Commentary 9.2 to 9.6 | 5 | 9R, 9L |
| c9l | Commentary 9.7 to 10.2 | 5 | 9L, 10R |
| c10r | Commentary 10.3 to 10.8 | 6 | 10R, 10L |
| c10l | Commentary 10.9 to 10.14 | 6 | 10L, 11R |
| c11r | Commentary 10.15 to 10.20 | 6 | 11R, 11L |
| c11l | Commentary 10.21 to 10.23 | 3 | 11L |

65 paragraphs, 1,753 Chinese characters. Paragraphs per unit: Text 7; commentary chapters 4, 4, 5, 1, 2, 4, 3, 3, 9, 23.

## Sources

- **Chinese:** zh.wikisource 四書章句集註/大學章句 (維基文庫點校本): the main text between Zhu Xi's commentary blocks, in
  the forms of his edition (脩, 后, 衆), which are also the print's. The breaks between commentary blocks are Zhu Xi's
  paragraphs. File and revision id in `data/sources/great-learning/wikisource-zh/`. CC BY-SA 4.0 transcription of a
  public-domain text. Compared with the Chinese carried on the en.wikisource page of Legge's translation: orthographic
  variants only, no correction needed.
- **English:** James Legge, The Great Learning, The Chinese Classics vol. 1 (1861; 2nd ed. Oxford 1893), e-text at
  http://nothingistic.org/library/confucius/learning/ (files in `data/sources/great-learning/legge-nothingistic/`).
  It keeps Legge's paragraph numbers. Paragraph counts agree with the Chinese in all eleven units. Every run of four
  words was looked up in the scan of the 1893 print (https://archive.org/details/chineseclassics01legg); the runs
  not found were read one by one. Five places where the e-text departs from the print are put back (`EN_FIX`):
  endeavors to endeavours (2.4), "people become final" to "people become filial" (10.1), "and people followed" to
  "and the people followed" (9.4), "will give the territory" to "will give him the territory" (10.6), befall to
  befal (10.23). The importer stops unless each correction applies exactly once.

## Mapping method

1. Every page was viewed and the opening characters of all nine columns were read on the image and recorded:
   `data/sources/great-learning/column-heads.tsv` (144 rows, frames 4L to 12R; `T:` title column, `N:` column of
   Zhu Xi's remarks with its first five characters, `B:` blank column; print forms that differ in the last field).
2. The importer sets the received text out in the print's grid (ring before each chapter, one cell for each 節 mark,
   eighteen cells to the column, a new column for each chapter) and stops unless the first five cells of every text
   column agree with what was read, unless the remark columns fall between chapters, and unless every page has its
   nine columns.
3. A paragraph belongs to the page where it begins. A section is the paragraphs that begin on one page; `scan_pages`
   lists that page and the next one when its last paragraph runs over (never more than two pages).
4. Each `scan_note` gives the first and last column openings read on the page, which columns are titles or Zhu Xi's
   remarks, where the section's first paragraph begins, whether the page opens with the end of an earlier paragraph,
   print forms met at column openings, and damage to the page.

Print forms read: 疾 for 嫉 at the head of 11R column 1 (媢疾, 10.14, in the note of c11r); 惟仁人 for 唯仁人 in 11R
column 2 (10.15, mid-column, seen in passing and not in a note).

## Gaps

- **Zhu Xi's remarks are on the photographs but are not given in Chinese or in English.** They are: his opening note
  (4L columns 3 to 6), the note after the classic text (5L columns 1 to 4), the one-column note after each chapter
  of commentary, his supplement to the fifth chapter (7R columns 2 to 9 and 7L columns 1 to 3) and his closing
  remark. Legge translates them in the 1893 volume; the e-text used does not carry them and the OCR of the print is
  too poor to quote from. Adding them needs Legge's renderings keyed in from the print.
- **Torn corners.** The lower outer corners of the first leaves are torn away, some patched with blank paper. The
  characters affected are named in the notes of these five sections (this is why the audit counts 5 sections whose
  note admits a missing part). In the Chinese column the lost characters are supplied from the received text inside
  square brackets (`LOST` in the importer), and each note says so:

  | Page | Lost | Damaged |
  |---|---|---|
  | 4L | column 8 last three (安安而); column 9 last four (有終始知) | 能 in column 8; the 節 mark at the foot of column 7 |
  | 5R | column 1 last two (下者); column 2 last one (者) | 家 in column 2; 者 at the foot of column 3 |
  | 6L | column 7 last six (無訟乎無情者); column 8 last one (本) | most of Zhu Xi's remark in column 9 |
  | 7L | column 9 last two (潤屋) | 富 in column 9 |
  | 11L | column 6 last one (人); column 7 last two (雖有); column 8 last one (義) | 小 in column 6; 以 in column 8 |

  On 7R the tear takes only the ends of two columns of Zhu Xi's remark.
- Frame 12, right-hand page (Zhu Xi's closing remark in five columns and the end title 大學一卷) is not among the
  images: no paragraph of the main text stands on it.
- Legge's chapter headings, summaries and footnotes are not included.

## Uncertain

- The Chinese shown is the received text, not a transcription of this print. Variants were noted only at column
  openings; a full collation was not made. Legge translated the received text.
- The e-text uses double quotation marks where the 1893 print has single ones, and it does not reproduce Legge's
  breve (his Tsăng and Wăn appear as Tsang and Wan). His other diacritics are kept.
- A red seal stands over column 2 of 4L; it was not read. 石馬 in the colophon is given as printed and not interpreted.

## Checks

```
python3 scripts/check_collection.py great-learning
great-learning: 1 entries, 15 sections, 0 hard failures, 0 warnings

python3 scripts/audit_three_parts.py --only great-learning
HARD FAILURES 0   warnings 0   sections whose note admits a missing part 5
```

## Proposed atlas block

Uses the existing place `qufu` (Lu). The new author `zengzi` is supplied in `data/collections/great-learning.json`.

```json
"collections": {
  "great-learning": {
    "region": "china",
    "place": "qufu",
    "note": "Zhu Xi assigned the text to Confucius and his disciple Zengzi, of the state of Lu",
    "composed": [-450, -200],
    "copy": [1612, 1612],
    "medium": "print",
    "cover": "great-learning/ndl2538647-004l.jpg",
    "fit": "cover",
    "focus": [0.5, 0.35]
  }
}
```
