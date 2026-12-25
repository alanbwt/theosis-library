# Principal Upanishads (`upanishads`)

Importer: `scripts/import_upanishads.py` (re-runnable; `--tif-dir DIR` may be given more than once to reuse downloaded OPenn TIFFs;
scans that already exist are not remade unless `--force`).
Shelf: India. Era: Axial Age. Tradition: hindu. Language code: `sa`.

## Contents (37 entries, 341 sections)

| Order | Entry | Sections | Manuscript pages |
|---|---|---|---|
| 1 | Isa Upanishad (18 verses, Kanva recension) | 2 | Item 869 fol. 1v-2r |
| 2 | Kena Upanishad (34 verses as printed; Müller's 35) | 6 | Item 869 fol. 2v-3v |
| 3-8 | Katha Upanishad, vallis I.1-I.3, II.1-II.3 (119 verses) | 15 | Item 869 fol. 3v-8v |
| 9-14 | Prasna Upanishad, questions 1-6 (67 paragraphs) | 11 | Item 869 fol. 8v-12v |
| 15-17 | Mundaka Upanishad, mundakas 1-3 (64 verses) | 4+4+2 | Item 869 fol. 12v-15v |
| 18 | Mandukya Upanishad (12 paragraphs) | 2 | Item 869 fol. 16r-16v |
| 19 | Aitareya Upanishad (33 verses, Samkara's division) | 12 | Item 1216 fol. 1v-7r |
| 20-22 | Taittiriya Upanishad, vallis 1-3 (Siksha, Brahmananda, Bhrigu; 31 anuvakas) | 12+9+10 | Item 868 fol. 1r-10v |
| 23 | Svetasvatara Upanishad (113 verses, 6 adhyayas) | 20 | Item 1203 fol. 1v-9r |
| 24-28 | Chandogya Upanishad, prapathakas 1-5 | 19+18+17+18+16 | Item 945 fol. 1v-47v |
| 29 | Chandogya Upanishad, prapathaka 6 ("tat tvam asi") | 26 | Item 1213 fol. 1v-7v |
| 30-31 | Chandogya Upanishad, prapathakas 7-8 | 15+11 | Item 945 fol. 56r-74v |
| 32-37 | Brihadaranyaka Upanishad, adhyayas 1-6 (Kanva recension, 434 of 435 kandikas) | 17+13+17+19+6+18 | Items 994-999 (87 pages) |

The Isa, Kena, Katha, Prasna, Mundaka, Mandukya, Aitareya, Taittiriya, Svetasvatara, Chandogya and Brihadaranyaka are complete, apart
from the gaps listed below. Reading order now follows the works (Item 869 order first), so the order numbers of the older entries moved.

## Sources

- **Images.** University of Pennsylvania Libraries, Kislak Center, via OPenn (Public Domain Mark 1.0). Each OPenn photograph shows
  an opening (verso above, recto below); the importer crops each leaf from the master TIFF.
  - Ms. Coll. 390 Item 869, "Six early upanisads", 16 leaves, 13 x 27 cm, undated (catalogued 18th/19th c.).
  - Ms. Coll. 390 Item 1216, Aitareyopanisad, 7 leaves, 10 x 24 cm, undated.
  - Ms. Coll. 390 Item 945, Chandogyopanisad complete, 74 leaves, 11 x 17 cm, blue machine-made paper, undated.
  - Ms. Coll. 390 Item 1213, Chandogya prapathaka 6, 7 leaves, dated saka 1758 (1836 CE).
  - Ms. Coll. 390 Item 1203, Svetasvataropanisad, 9 leaves, 11 x 25 cm, 9 lines per side, undated (catalogued 18th/19th c.).
  - Ms. Coll. 390 Item 868, Taittiriyopanisad, 10 leaves, 13 x 28 cm, 10-12 lines per side, red accents, undated (catalogued
    18th/19th c.). Fol. 1r and 10v are single photographs; the importer keeps the whole photograph for them.
  - Ms. Coll. 390 Items 994-999, Brhadaranyakopanisad, Kanva recension, text without commentary: one manuscript of 46 leaves
    kept as six items, one per adhyaya (9, 7, 9, 10, 3 and 8 leaves), 13 x 31 cm, 10-11 lines per side. The scribe's note on
    Item 999 fol. 8r dates it samvat 1846, Sravana, bright half, eighth day (1789 CE) and says Govinda wrote it at Varanasi.
    Items 996 and 997 carry small glosses on single words between the lines and in the margins. Item 994 has an unnumbered
    title leaf, so its photographs run one ahead of the folio numbers. On these wide leaves the importer finds the gap
    between the two leaves of a photograph by brightness (`fold`), and saves 2,000 px wide JPEGs at quality 82.
  Files: `site/assets/scans/upanishads/penn{869,1216,945,1213,1203,868}-fNN[rv].jpg` (223 files) and
  `penn{994,995,996,997,998,999}-fNN[rv].jpg` (87 files, added Dec. 2026; 37 MB).
- **Sanskrit.** GRETIL TEI files (CC BY-NC-SA 4.0), cached in `data/sources/upanishads/gretil/`: Isa (Kanva, mula of the file with
  Samkara's commentary; Sansknet input checked against Limaye and Vadekar 1958), Katha (Vienna student team after Olivelle 1998),
  Prasna, Aitareya and Chandogya (mula of the files with Samkara's commentary; Sansknet input), Mandukya (input by Jeff Samuels),
  Taittiriya (mula paragraphs of the file with Samkarabhasya, data entry Ivan Andrijanic after the Motilal Banarsidass 1964 text),
  Brihadaranyaka (Kanva recension, mula of the file with the commentary ascribed to Samkara; 435 kandikas, counts per brahmana
  checked against the edition's numbering). The e-text breaks off in the middle of 4.4.22; the missing half was typed from the
  page image of the Nirnaya Sagar print of 1925, p. 107 (`ns1925/brihad_4_4_22.txt`, page image in `ns1925/ia/`).
- **English.** F. Max Müller, The Upanishads, SBE 1 (1879: Isa, Aitareya, Chandogya) and SBE 15 (1884: Katha, Prasna); R. E. Hume,
  The Thirteen Principal Upanishads (1921) for the Mandukya. All public domain. Isa, Katha, Prasna and Chandogya come from the
  proofread English Wikisource transcription (`english/ws_*.json`). The Aitareya (SBE 1 pp. 237-246) and the Mandukya (Hume
  pp. 391-393) are not transcribed elsewhere and were transcribed from the page images for this collection
  (`english/muller1879_aitareya.json`, `english/hume1921_mandukya.json`).
  The Kena (SBE 1, Talavakara-upanishad) and Mundaka (SBE 15) come from English Wikisource (`english/ws_kena.json`,
  `ws_mundaka.json`), compared word by word with the archive.org OCR of the printed books; three Mundaka slips were corrected on
  the page images (1.1.1 'knowlede', 1.2.4 'Visvarutpi', 2.2.9 'light of light' for 'light of lights'). The Svetasvatara (SBE 15
  pp. 231-267) has no proofread transcription online; it was transcribed from the page images of archive.org
  `p2upanishads00mluoft` (leaves n288-n324) into `english/muller1884_svetasvatara.txt` and aligned word by word with the OCR of
  two copies (`p2upanishads00mluoft`, `upanishads02ml`); every remaining difference was OCR noise or a footnote marker.
  The Taittiriya (SBE 15 pp. 45-69) was likewise transcribed from the page images of `p2upanishads00mluoft` (leaves n102-n126,
  each page read in full on the image) into `english/muller1884_taittiriya.txt`, then aligned word by word with the hOCR of that
  copy; all 96 remaining differences were checked: OCR noise in diacritics and italics, footnote markers, the vallī invocations
  (kept apart) or Müller's sentence numbers.
  The Brihadaranyaka (SBE 15 pp. 73-227) is too long to transcribe from page images in one round. English Wikisource has no
  proofread text of it. The sacred-texts.com transcription (J. B. Hare) is complete, but sacred-texts.com refuses automated
  requests (as does oll.libertyfund.org); that was not worked around. The same files were read from the Internet Archive's
  Wayback Machine copies of 2015-2016 (`english/sbe15_wayback/`, with the snapshot addresses in `fetch_log.tsv`), one request
  at a time. All 30,565 words were then aligned with the archive.org OCR of two scanned copies of the book; the eight slips
  found were corrected to the printed page, each checked on the page image (`english/sbe15_pages/`): three paragraph numbers
  (2.4.8, 3.1.3, 5.11.1) and five words or marks (1.3.18, 1.5.2, 3.9.10, 4.3.34, 5.1.1). Footnotes are left out.
  Müller did not translate everything: he printed nine paragraphs of 6.4 in Sanskrit and left one sentence of 6.2.13 in Sanskrit
  in a footnote (his footnotes were searched for other such cases; none found). For 6.4 (28 paragraphs) and 6.2.13 the English
  is R. E. Hume's (1921, pp. 168-174 and 162), transcribed from the page images of archive.org `thirteenprincipa00hume`
  (`english/hume1921_brihad.json`, pages in `english/hume_pages/`) and compared word by word with the OCR of that copy: no
  difference in wording. The Hume text that sacred-texts.com appends to this chapter was not used: its wording differs
  from the 1921 print in more than a dozen places.

## Mapping method

Items 869 to 1216 below do not number verses or paragraphs; Items 994-999 number the kandikas. Every page used was read on the image.
- Items 869, 1213, 1216, 1203: every verse was located by its words; chapter ends by the scribe's colophons and khanda numbers.
  Line-by-line readings: `data/sources/upanishads/mapping_notes_869.txt`, `mapping_notes_1213.txt`, `mapping_notes_1216.txt`,
  `mapping_notes_1203.txt`, `mapping_notes_868.txt`. In Item 868 the scribe ends every anuvaka with its number and a summary line
  (first words and number of sentences), so each anuvaka was found by its words and its number; every page turn was read. The Kena and Mundaka pages of Item 869 (fol. 2v-3r, 12v-15v) were re-read on the new crops in
  Nov. 2026 and agree with the earlier notes. In Item 1203 the scribe's verse numbers run behind the edition in adhyayas 2, 5
  and 6, so they were not used; the first and last line of every page were checked on enlarged strips.
- Item 945 (131 pages): the first and last words of every page were read on the image (`mapping_945.json`, transliterated) and
  located in the GRETIL text by string matching; the page boundaries follow from them. A few pages matched less closely because
  of variant wording, a page break inside a word, or words the copyist skipped; each of these was reviewed against the edition text
  and, where text is missing, on the image.
- Items 994-999 (87 pages): the first and last words of every page were read on enlarged strips of the image and typed in
  transliteration into `data/sources/upanishads/brihad_readings.json`, with what else stands on the page (invocations, chapter
  endings, words added in the margin). The importer reduces both the reading and the edition text to a letter skeleton (vowel
  length, kind of nasal and sibilant, b/v and doubled consonants disregarded) and finds each reading by edit distance. It
  refuses to build unless every page begins exactly where the page before it ended, the first page begins at the first letter
  of the adhyaya, the last page ends at its last letter, and every page end is found at one place only (or the next page begins
  right after it at a place found without a rival). The two places where the scribe left text out are declared in the reading
  file with the number of letters missing. Results: `mapping_brihad.json`. The brahmana endings and kandika numbers the scribe
  writes were read as a check and agree with the Kanva edition (in places his kandika numbers run one behind or ahead).
  As a check on the e-text, the amount of edition text placed on each page was compared within each item: full pages hold about 950 to
  1,320 letters; the one page that held far less (Item 997 fol. 8r, 748) led to the lacuna in 4.4.22.
- A section holds the verses or paragraphs that end on one page, listed with every page they occupy.
- The OPenn catalogue's folio ranges for Item 869 are off (Katha ends and Prasna begins on fol. 8v, the Mundaka ends on 15v and the
  Mandukya fills 16r-16v); the marginal running titles and colophons confirm the ranges used.
- The Wikisource English was compared word by word with the archive.org OCR of the printed SBE volumes, and disagreements were
  checked on the page images. Nine transcription slips and one stray heading were corrected to the printed page (listed in each entry's notes).

## Gaps and known issues

- **Brihadaranyaka 6.1.10 is not shown.** At the turn from fol. 1r to 1v of Item 999 the scribe's eye passed from
  'prajāyamānā' in 6.1.9 to the same word in 6.1.10, so the paragraph on the departure of the ear is on no page. 6.1.9 is shown
  with both pages (its last word on fol. 1v is 'śrotram' where the edition has 'cakṣuḥ').
- **Brihadaranyaka 2.4.5:** at the turn from fol. 4r to 4v of Item 995 the scribe left out six words ('priyā bhavaty ātmanas
  tu kāmāya jāyā'). The paragraph is shown whole from the edition and the scan note names the missing words. Other words the
  scribe passed over were added by him in the margins (1.3.15-16, 2.1.11, 2.6.2, 3.2.11, 5.4.1) and are noted.
- **Brihadaranyaka 4.4.22:** the second half of the Sanskrit comes from the Nirnaya Sagar print of 1925, transliterated letter by
  letter, so its words are not divided as in the GRETIL text around it. GRETIL's plain-text file and the Sanskrit Wikisource
  copy have the same break. Smaller lacunae of the e-text inside a page would not be caught by the page check.
- **Brihadaranyaka English is a mix in adhyaya 6:** Müller, except 6.2.13 and 6.4, which are Hume's (see Sources). Hume's and
  Müller's passages never share a section, so on three pages of Item 999 two sections end instead of one.
- **Brihadaranyaka, Müller's paragraph division:** at 1.3.17-18, 1.3.21-22, 1.3.27-28 and 3.9.18-19 his breaks fall elsewhere
  than the kandikas, he prints 2.4.13-14 as one paragraph, and he numbers the four verses of 5.15 as 1-4. Each such passage is
  given whole with his numbers. At 3.7.14-15 the difference is one clause and is only noted.
- **Brihadaranyaka, not shown:** the scribe's invocations and chapter endings, the glosses of Items 996 and 997, three verses in
  another hand on Item 996 fol. 9v, the verse in praise of Kashi and the table of sections on Item 999 fol. 8r, and Müller's
  line 'Adoration to the Highest Self (Paramâtman)!' before 3.1.1, which has no Sanskrit counterpart in the edition.
  Other Penn copies (722, 847, 1099, 1104, 1223, 1238) were not needed; 847 was looked at and not used.
- **Kaushitaki and Maitri (Maitrayana-Brahmana) Upanishads not built.** Müller translated both (SBE 1 and SBE 15). Not started
  in this round: no manuscript was looked for, and neither the Sanskrit nor the English source was checked. Owner: next builder
  of this key.
- **Taittiriya:** each section is one anuvaka (31 sections). The invocation 'saha nau avatu' that the manuscript and Müller
  give before vallis 2 and 3 is not in the GRETIL text and is not shown (Müller's English for it is kept in the
  transcription file under '## invocation'). The manuscript's anuvaka summaries are not shown. In 3.10 the manuscript has
  'ya evam veda' before 'ksema iti vaci', which the edition lacks. Müller's sentence counts '(1-5)' etc. are kept as printed.
- **Svetasvatara:** the scribe of Item 1203 writes only the first and last words of 3.14, 3.15, 4.6 and 4.8 (verses also found
  elsewhere); the full verses are shown, and each scan note says so. The invocation 'oṃ brahmavādino vadanti' before 1.1 is not
  shown. Item 848, another Penn Svetasvatara, opens with Samkara's commentary ('idaṃ vivaraṇam ...') and was not used; Items 723
  and 1101 were not examined.
- **Kena and Mundaka Sanskrit** is a 1925 printed text typed from page images, not a critical edition; it was checked word by
  word against the OCR of the same print and on the page images, but a reader comparing it with Olivelle or Limaye-Vadekar will
  find small orthographic differences (sandhi before pausa, anusvara). The Kena colophon numbers and the Mundaka khanda
  colophons of the print are left out.
- **Prasna 2.9:** GRETIL prints Samkara's paraphrase in place of the verse, so its Sanskrit is shown as [...]; the verse is on
  Item 869 fol. 10r lines 7-8.
- **Chandogya 5.1.8-14:** the copyist of Item 945 skipped from the middle of 5.1.7 to 5.1.15 (fol. 38v line 8). These seven paragraphs
  are not on any page and are not shown.
- **Chandogya 3.18.5-6:** Item 945 passes from the end of fol. 28v (3.18.5) to the close of 3.18.6 (fol. 29r line 1). The edition text
  is shown in full and the scan notes say which words are missing from the pages. Smaller omissions are noted where they occur
  (3.17.7 repetition, 5.17.2).
- **Chandogya, Müller's paragraph division:** in 15 khandas Müller divides the text into a different number of paragraphs than the
  Sanskrit edition (for example 1.3, 2.13, 3.11, 4.17, 8.2). Each such khanda stands whole in one section with his numbers, which makes
  some sections cover several pages (up to six for 8.4-8.7).
- **Aitareya:** Item 1216 has "apakrāmantu garbhiṇyaḥ" before 2.1 and "yathāsthānaṃ garbhiṇyaḥ" before 3.1, and the closing prayer
  "vāṅ me manasi" after 3.4. GRETIL lacks all three. Müller translates the first two, so his sentences are kept in the English; the
  prayer (his seventh adhyaya) is not shown.
- **Manuscript readings differ from the editions** in places (noted per section where noticeable). The Sanskrit shown is the edition
  text, not a transcription of the manuscript.
- **Dates:** Items 869, 945 and 1216 are undated; Item 1213 is dated 1836. Item 945 also carries prapathaka 6 (fol. 48r-55v), which
  is not used because the dated Item 1213 was mapped first.

## Open questions

- Prasna 6.8 in Müller ends "Tat sat. Harih, Om!", which is not in the GRETIL Sanskrit; kept as printed.
- Chandogya 1.2.1 in Müller reads "Whent he Devas" (a misprint in the 1879 book, marked [sic] on Wikisource); kept as printed.
- Brihadaranyaka: Müller's English rests on a transcription read from web-archive copies. Its words were checked against OCR of
  the printed book, but OCR cannot check his italic letters and diacritics (Yâ*gñ*avalkya and the like), so those were not
  verified letter by letter.
- Brihadaranyaka 3.9.15: GRETIL reads 'hṛdayaṃ loko'; the manuscript has 'cakṣur loko', which is what Müller translates. The
  edition text is shown as GRETIL has it.
- Brihadaranyaka 4.4.22: the 1925 print reads 'sajjate' where the same formula elsewhere in GRETIL reads 'sajyate'; kept as printed.

## Check

`python3 scripts/check_collection.py upanishads` -> `upanishads: 37 entries, 341 sections, 0 hard failures, 0 warnings`

`python3 scripts/audit_three_parts.py --only upanishads` -> `HARD FAILURES 0   warnings 10`. Seven of the warnings are new and are
"English may not be English" on sections that are mostly proper names or short (the three lines of teachers 2.6, 4.6 and 6.5,
3.9.10-14, 6.4.1); the other three were there before (two Chandogya sections spread over 5 and 6 photographs, Taittiriya 1.2).

Re-running the importer leaves an unchanged entry's `verified_date` alone, so the 31 older entries come out byte for byte as
before (compared with copies taken before the Brihadaranyaka was added, Dec. 24, 2026); the 223 older scan files and the 31
older rows of `data/collections/upanishads.json` are unchanged too.

## Proposed atlas block (for the integrator)

No change proposed. The existing block for `upanishads` in `data/atlas.json` still fits: region `india`, place `kashi`, composed
-700 to -200, copy 1700 to 1850, medium `folio`. The Brihadaranyaka manuscript was written at Varanasi (Kashi) in 1789, inside
that copy range.
