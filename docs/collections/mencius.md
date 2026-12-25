# mencius: the Mencius, Books 1, 6 and 7, on a bare-text print of 1612

- **Status:** partial by design of the file budget. Built: Book 1 (1A, 1B), Book 6 (6A, 6B) and Book 7 (7A, 7B), six of the
  fourteen parts, every chapter and paragraph of each. 6 entries, 109 sections, 107 page images (budget 110).
- **Importer:** `scripts/import_mencius.py` (rerun writes everything; `--no-download` skips the image fetch).

## Witness

National Diet Library, Tokyo, call no. 838-5: 國子監校正四書正文 6卷 (cover title 官板文魁四書正文 國子監校正; first leaf
書林南國陳氏梓). Woodblock print of the bare main text (正文) of the Four Books in Zhu Xi's arrangement. Colophon on the last
page (frame 215, right-hand page), in a cartouche: 萬曆壬子歲石馬陳弼廷繡梓, the renzi year of Wanli, 1612. The library's record
gives the publisher as 陳弼廷 and the date as 萬暦40.

- Digital copy: https://dl.ndl.go.jp/pid/2538647 (DOI 10.11501/2538647), IIIF manifest
  https://dl.ndl.go.jp/api/iiif/2538647/manifest.json. The manifest marks the item PDM (public domain).
- Each frame is a two-page opening of 5,508 x 5,310 px. Each page was cut from its opening at the fold
  (`data/sources/mencius/page-crops.json`, boxes measured from the paper edges) and saved at 2,000 px on the long side,
  JPEG quality 82. Files: `site/assets/scans/mencius/ndl2538647-NNN{r|l}.jpg` (frame number, right or left page).
- Layout: nine columns of eighteen large characters to the page. A ring ○ opens each chapter, a small 節 marks each
  paragraph (Zhu Xi's paragraphs, which Legge numbers). Sound glosses stand in the upper margin and at the free end of
  some chapter-final columns.
- The Mencius fills frames 94 (left page) to 215 (right page). Parts built: 1A 94L to 102R, 1B 102L to 112R column 5,
  6A 180R to 188L, 6B 189R to 197L column 4, 7A 197L column 5 to 206L column 5, 7B 206L column 6 to 215R column 3.

## Entries

| Entry | Part | Chapters | Paragraphs | Sections | Pages |
|---|---|---|---|---|---|
| verified-mencius-1a | 1A 梁惠王上 | 7 | 57 | 16 | 16 |
| verified-mencius-1b | 1B 梁惠王下 | 16 | 70 | 20 | 20 |
| verified-mencius-6a | 6A 告子上 | 20 | 75 | 18 | 18 |
| verified-mencius-6b | 6B 告子下 | 16 | 84 | 18 | 18 |
| verified-mencius-7a | 7A 盡心上 | 46 | 118 | 19 | 19 |
| verified-mencius-7b | 7B 盡心下 | 38 | 93 | 18 | 18 |

Two pages are shared by two parts (197L holds the end of 6B and the start of 7A; 206L the end of 7A and the start of
7B), so the six parts use 107 distinct page images.

## Sources

- **Chinese:** zh.wikisource 四書章句集註 (維基文庫點校本), 孟子集注 卷一, 二, 十一, 十二, 十三, 十四: the main text between the
  commentary blocks. The breaks between commentary blocks are Zhu Xi's paragraphs. Files and revision ids in
  `data/sources/mencius/wikisource-zh/`. CC BY-SA 4.0 transcription of a public-domain text. Compared character by
  character with the plain 孟子 pages on zh.wikisource: orthographic variants only, plus three transcription slips that
  are corrected in the importer (`ZH_FIX`), each confirmed on the photograph: 決諸西方 (6A2), 徵於色 (6B15), 旱乾水溢 (7B14).
- **English:** James Legge, The Works of Mencius, The Chinese Classics vol. 2 (1861; 2nd ed. Oxford 1895), e-text at
  http://nothingistic.org/library/mencius/ (files in `data/sources/mencius/legge-nothingistic/`). It keeps Legge's
  chapter and paragraph numbers and his own spelling of names. Paragraph counts agree with the Chinese in all 143
  chapters of the six parts. Compared word for word with the en.wikisource copy: apart from name spellings, eight
  slips of the e-text, corrected in the importer (`EN_FIX`) from the 1895 print
  (https://archive.org/details/chineseclassics02legg). Legge's chapter summaries and footnotes are not included.

## Mapping method

1. Every page of the six parts was viewed and the opening characters of all nine columns were read on the image and
   recorded: `data/sources/mencius/column-heads.tsv` (958 rows; titles marked `T:`, print forms that differ from the
   received text in the last field, 〓 for a cell that cannot be read).
2. The importer sets the received text out in the print's grid (ring before each chapter, one cell for each 節 mark,
   titles in their own columns) and stops unless the first five cells of every column agree with what was read.
3. A paragraph belongs to the page where it begins. A section is the paragraphs that begin on one page; `scan_pages`
   lists that page and the next one when its last paragraph runs over (never more than two pages).
4. Each `scan_note` gives the first and last column openings read on the page, where the section's first paragraph
   begins, what else stands on the page (titles, the end of the previous paragraph, the next part, the colophon) and
   the print forms met at column openings.

Places where the print's layout departs from the received text, all read on the images and written into the notes:
no 節 mark before 1B4.9 and before 7B4.3; 7A36 carries a four-cell small note 張鄒皆云羨文也 after 孟子曰 and no 節 mark,
where Legge has three paragraphs; 7A41.1 reads 似不及也 (no 可); one small 句 cell in 6B2.2 and two in 7B21; two columns
of nineteen characters on 195L (6B10); 7B37.10 reads 萬章曰 for 萬子曰.

## Gaps

- **Parts 2A to 5B are not built** (公孫丑 上下, 滕文公 上下, 離婁 上下, 萬章 上下). They stand in the same print on frames 112
  (right page, column 6) to 179 (left page): 135 more page images, which with the 107 built would make 242 against
  a budget of 110. Saved as two-page openings the whole Mencius would be 122 files, still over the budget. The text
  sources already fetched cover them (`wikisource-zh/jizhu-03` to `-10`, nothingistic files 09 to 40 not fetched);
  the work needed is the page-by-page reading of column openings.
- The heading 告子章句上 is the last column of frame 179, left-hand page, which is not among the images; Book 6A begins
  with its first chapter at the top of frame 180, right-hand page.
- The print's own prefatory matter and the other three books are outside this collection.

## Uncertain

- The Chinese shown is the received text, not a transcription of this print. Variants were noted only at column
  openings and where the layout check exposed them; a full collation was not made. Legge translated the received text.
- The e-text does not reproduce Legge's breve (his Wăn and Tsăng appear as Wan and Tsang). His other diacritics are kept.
- 石馬 in the colophon is given as printed and not interpreted.
- Two places cannot be read on the photographs and are said so in the notes of those pages: on 204L column 1 the two
  cells after 負而 are blank (the text has 逃遵, 7A35.6), and on 207L column 6 a paper repair covers the two characters
  after ○孟子 (曰舜, 7B6). The Chinese shown there is the received text.

## Checks

```
python3 scripts/check_collection.py mencius
mencius: 6 entries, 109 sections, 0 hard failures, 0 warnings

python3 scripts/audit_three_parts.py --only mencius
HARD FAILURES 0   warnings 0   sections whose note admits a missing part 0
```

## Proposed atlas block

`zou` is a new place (Mencius's home state, modern Zoucheng in Shandong).

```json
"places": {
  "zou": {"name": "Zou (Zoucheng)", "lat": 35.405, "lon": 116.973}
},
"collections": {
  "mencius": {
    "region": "china",
    "place": "zou",
    "note": "Mencius was a native of Zou, beside Lu",
    "composed": [-320, -280],
    "copy": [1612, 1612],
    "medium": "print",
    "cover": "mencius/ndl2538647-094l.jpg",
    "fit": "cover",
    "focus": [0.5, 0.35]
  }
}
```
