# mencius: the whole Mencius on a bare-text print of 1612

- **Status:** complete. All fourteen parts (1A to 7B), every chapter and paragraph. 14 entries, 181 sections, 175 images:
  107 single pages (Books 1, 6 and 7, built first) and 68 two-page openings (Books 2 to 5).
- **Importer:** `scripts/import_mencius.py` (rerun writes everything; `--no-download` skips the image fetch).

## Witness

National Diet Library, Tokyo, call no. 838-5: 國子監校正四書正文 6卷 (cover title 官板文魁四書正文 國子監校正; first leaf
書林南國陳氏梓). Woodblock print of the bare main text (正文) of the Four Books in Zhu Xi's arrangement. Colophon on the last
page (frame 215, right-hand page), in a cartouche: 萬曆壬子歲石馬陳弼廷繡梓, the renzi year of Wanli, 1612. The library's record
gives the publisher as 陳弼廷 and the date as 萬暦40.

- Digital copy: https://dl.ndl.go.jp/pid/2538647 (DOI 10.11501/2538647), IIIF manifest
  https://dl.ndl.go.jp/api/iiif/2538647/manifest.json. The manifest marks the item PDM (public domain).
- Each frame is a two-page opening of 5,508 x 5,310 px. In Books 1, 6 and 7 each page was cut from its opening at the fold
  (`data/sources/mencius/page-crops.json`, boxes measured from the paper edges); in Books 2 to 5 both pages of an opening
  are on one JPEG, trimmed to the paper. All are saved at 2,000 px on the long side, JPEG quality 82. Files:
  `site/assets/scans/mencius/ndl2538647-NNN{r|l}.jpg` (single pages) and `ndl2538647-NNN.jpg` (openings).
- Layout: nine columns of eighteen large characters to the page. A ring ○ opens each chapter, a small 節 marks each
  paragraph (Zhu Xi's paragraphs, which Legge numbers). Sound glosses stand in the upper margin and at the free end of
  some chapter-final columns.
- The Mencius fills frames 94 (left page) to 215 (right page). Parts: 1A 94L to 102R, 1B 102L to 112R column 5,
  2A 112R column 6 to 121R column 2, 2B to 129R column 5, 3A to 137R column 7, 3B to 145L column 4 (column 9 end title
  上孟五卷終), 146R without text, 4A 146L to 154L column 8, 4B to 163R column 5, 5A to 171L, 5B 172R to 179L column 8,
  6A 180R to 188L, 6B 189R to 197L column 4, 7A 197L column 5 to 206L column 5, 7B 206L column 6 to 215R column 3.

## Entries

| Entry | Part | Chapters | Paragraphs | Sections | Images |
|---|---|---|---|---|---|
| verified-mencius-1a | 1A 梁惠王上 | 7 | 57 | 16 | 16 |
| verified-mencius-1b | 1B 梁惠王下 | 16 | 70 | 20 | 20 |
| verified-mencius-2a | 2A 公孫丑上 | 9 | 75 | 10 | 10 |
| verified-mencius-2b | 2B 公孫丑下 | 14 | 68 | 9 | 9 |
| verified-mencius-3a | 3A 滕文公上 | 5 | 53 | 9 | 9 |
| verified-mencius-3b | 3B 滕文公下 | 10 | 55 | 9 | 9 |
| verified-mencius-4a | 4A 離婁上 | 28 | 85 | 9 | 9 |
| verified-mencius-4b | 4B 離婁下 | 33 | 78 | 9 | 9 |
| verified-mencius-5a | 5A 萬章上 | 9 | 47 | 9 | 9 |
| verified-mencius-5b | 5B 萬章下 | 9 | 55 | 8 | 8 |
| verified-mencius-6a | 6A 告子上 | 20 | 75 | 18 | 18 |
| verified-mencius-6b | 6B 告子下 | 16 | 84 | 18 | 18 |
| verified-mencius-7a | 7A 盡心上 | 46 | 118 | 19 | 19 |
| verified-mencius-7b | 7B 盡心下 | 38 | 93 | 18 | 18 |

Frames 121, 129, 137, 163 (openings) and pages 197L and 206L are shared by two parts, so the count of distinct images is
175. Page 112R is present twice, alone (end of 1B) and in opening 112 (start of 2A). Frame 154 ends with the title of 4B,
whose first paragraph is on frame 155.

## Sources

- **Chinese:** zh.wikisource 四書章句集註 (維基文庫點校本), 孟子集注 卷一 to 卷十四: the main text between the
  commentary blocks. The breaks between commentary blocks are Zhu Xi's paragraphs. Files and revision ids in
  `data/sources/mencius/wikisource-zh/`. CC BY-SA 4.0 transcription of a public-domain text. Compared character by
  character with the plain 孟子 pages on zh.wikisource: orthographic variants only, plus transcription slips that
  are corrected in the importer (`ZH_FIX`), each confirmed on the photograph (frame and column are given there): 決諸西方
  (6A2), 徵於色 (6B15), 旱乾水溢 (7B14), and in Books 2 to 5 sixteen more, of which these change the sense: 尹士語人 (2B12),
  未聞下喬木 (3A4), 丈夫生 (3B3), 禽獸者 (4B19), 如伋去 (4B31), 孔子不悅於魯衛 (5A8), 未聞以割烹 (5A7), and 公養之仕
  without 也 (5B4). In three places (3A3, 3B4, 4B10) commentary standing outside its template is excluded from the text.
- **English:** James Legge, The Works of Mencius, The Chinese Classics vol. 2 (1861; 2nd ed. Oxford 1895), e-text at
  http://nothingistic.org/library/mencius/ (files in `data/sources/mencius/legge-nothingistic/`). It keeps Legge's
  chapter and paragraph numbers and his own spelling of names. Paragraph counts agree with the Chinese in all 260
  chapters. Compared word for word with the en.wikisource copy: apart from name spellings, only typing
  slips of the e-text, corrected in the importer (`EN_FIX`) from the 1895 print
  (https://archive.org/details/chineseclassics02legg). Legge's chapter summaries and footnotes are not included.

## Mapping method

1. Every page of the fourteen parts was viewed and the opening characters of all nine columns were read on the image and
   recorded: `data/sources/mencius/column-heads.tsv` (2,160 rows; titles marked `T:`, print forms that differ from the
   received text in the last field, 〓 for a cell that cannot be read).
2. The importer sets the received text out in the print's grid (ring before each chapter, one cell for each 節 mark,
   titles in their own columns) and stops unless the first five cells of every column agree with what was read.
3. A paragraph belongs to the photograph where it begins. A section is the paragraphs that begin on one photograph (a
   page, or an opening in Books 2 to 5); `scan_pages` lists that photograph and the next one when its last paragraph runs over (never more than two).
4. Each `scan_note` gives the first and last column openings read on the page, where the section's first paragraph
   begins, what else stands on the page (titles, the end of the previous paragraph, the next part, the colophon) and
   the print forms met at column openings.

Places where the print's layout departs from the received text, all read on the images and written into the notes:
no 節 mark before 1B4.9, 3A3.11, 3B9.2 and 7B4.3; one
character more in 2B7.2 (吾聞之也君子) and one fewer in 3B4.5 (no 曰 before 然則子非食志也); 7A36 carries a four-cell small note 張鄒皆云羨文也 after 孟子曰 and no 節 mark,
where Legge has three paragraphs; 7A41.1 reads 似不及也 (no 可); one small 句 cell in 6B2.2 and two in 7B21; two columns
of nineteen characters on 195L (6B10); 7B37.10 reads 萬章曰 for 萬子曰.

## Gaps

- No chapter or paragraph is missing.
- The heading 告子章句上 of 6A is the last column of frame 179, left-hand page. The 6A entry, whose own images begin at
  180R, says it is not among its images; that photograph is now in the 5B entry.
- The print's own prefatory matter and the other three books are outside this collection.

## Uncertain

- The Chinese shown is the received text, not a transcription of this print. Variants were noted only at column
  openings and where the layout check exposed them; a full collation was not made. Legge translated the received text.
- The e-text does not reproduce Legge's breve (his Wăn and Tsăng appear as Wan and Tsang). His other diacritics are kept.
- 石馬 in the colophon is given as printed and not interpreted.
- Characters lost on this copy stand in the Chinese inside square brackets, supplied from the received text (`LOST` in the
  importer), and the note of the photograph says so: 而已 (2A1.2, 112R column 9, not printed), 里 (4B1.3, 155R column 3, a
  black block), 逃遵 (7A35.6, 204L column 1, blank), 曰舜 (7B6, 207L column 6, under a paper repair).
- A band of wear crosses the middle of many leaves in frames 112 to 136 and breaks strokes there (worst on 112, 113, 127
  and 136, where 相 of 3A4.18 is only traces). These characters are not bracketed: enough of each remains to place it.

## Checks

```
python3 scripts/check_collection.py mencius
mencius: 14 entries, 181 sections, 0 hard failures, 0 warnings

python3 scripts/audit_three_parts.py --only mencius
HARD FAILURES 0   warnings 0   sections whose note admits a missing part 5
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
