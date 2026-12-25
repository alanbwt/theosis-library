# sunzi: Sunzi, The Art of War (Keichō movable-type print)

- **Status:** complete. 13 entries (one per chapter), 56 sections (one per printed page and chapter), 383 paragraphs in Giles's division, 49 image files (one per printed page).
- **Photographs:** National Diet Library, Tokyo, 孫子 3卷, `info:ndljp/pid/2532203`, call number WA7-235, from the library's open IIIF image service. Public domain (the library marks it PDM). A Japanese movable-type print of the Keichō era, a reprint of the Seven Military Classics (七書) printed at Fushimi in 1606; no colophon, dated by the library to between 1606 and about 1614. Eight columns of 17 characters, with Japanese reading marks added by hand. Each opening is cut to its two pages, long side at most 2,000 px, quality 82.
- **Chinese:** the received text from Chinese Wikisource (孫子兵法, revision saved in `data/sources/sunzi/wikisource/`), divided into Giles's paragraphs (`paragraph-starts.json`).
- **English:** Lionel Giles, Sun Tzŭ on the Art of War (London: Luzac, 1910), Project Gutenberg #17405, which is the translation without the commentary. Public domain in the United States.

## Mapping

- The first and last column of every page were read on the images (`page-readings.tsv`) and the first column was found in the received text; the importer stops if a column does not match. A section holds the paragraphs that begin on one page and lists every page its text runs on to (`mapping.tsv`).
- Second review, 2026-12-24: all 49 pages were opened and compared with the received text column by column, first to last character. Every page opening and page end in `page-readings.tsv` was confirmed.

## Print against received text

- The collation is the `PRINT` table in the importer. Each entry must be found exactly once in the chapter or the build stops.
- Characters of the received text that the print does not have stand in square brackets in the Chinese (for example [高下] in 1.8, [貴] in 2.2, [民也] in 4.20, the five [也] in 8.12).
- Other readings of the print are listed in the scan note of the section (for example 逃 for 守 in 3.9, 敗 for 殆 in 3.18, 水無常形 in 6.32, 殺馬肉食者軍無粮也懸缻 in 9.34). Several of them are what Giles translates.
- Different forms of the same character are not listed.

## English: Giles's notes kept out

- The text was compared sentence by sentence with the annotated Gutenberg text (#132) after its bracketed notes were removed; no commentary is mixed in.
- Three glosses that #17405 prints in round brackets inside a sentence (the five colours in 5.8, the five tastes in 5.9, the five elements in 6.34) are notes in small type in the 1910 book (checked in the Internet Archive text of `artofwaroldestmi00suntuoft`). They are removed in the importer (`EN_NOTES`).
- The words (1), (2) and so on, and the paragraph numbers, are Giles's.
- Four English words or phrases that translate characters missing in the print are bracketed like the Chinese (2.17, 7.29, 9.18, 11.30; `EN_ABSENT`). The translator notes say these brackets are not his.

## Gaps and open points

- No text is missing: all 13 chapters are on the photographs.
- The witness is an early print, not an ancient manuscript. The Han bamboo slips from Yinqueshan are fragmentary; no open photographs of them were used here.
- Giles translated the Chinese of his own edition, so here and there his English and the Chinese shown do not match word for word. Small connective words missing in the print (for example 故 in 9.40 and 11.19) are bracketed in the Chinese only, where the English has no separate word for them.
- On 26R the last character, 因, opens paragraph 13.9 (received text 鄉).

## Checks

```
python3 scripts/check_collection.py sunzi
sunzi: 13 entries, 56 sections, 0 hard failures, 0 warnings

python3 scripts/audit_three_parts.py --only sunzi
HARD FAILURES 0   warnings 0   sections whose note admits a missing part 0
```

## Rebuild

`python3 scripts/import_sunzi.py` builds from the saved files; `--fetch` fetches a missing page image from the library (2 s apart).

## Proposed atlas block

`gusu` is a new place: the capital of Wu, modern Suzhou, where tradition has Sunzi serve King Helü.

```json
"places": {
  "gusu": {"name": "Gusu (Suzhou)", "lat": 31.299, "lon": 120.585}
},
"collections": {
  "sunzi": {
    "region": "china",
    "place": "gusu",
    "note": "By tradition Sunzi served the king of Wu, whose capital was at Suzhou",
    "composed": [-500, -300],
    "copy": [1606, 1614],
    "medium": "print",
    "cover": "sunzi/ndl-2532203-003l.jpg",
    "fit": "cover",
    "focus": [0.5, 0.35]
  }
}
```
