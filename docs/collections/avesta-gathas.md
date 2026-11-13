# Gathas of Zarathustra, Yasna 28-34 and 43-46 (`avesta-gathas`)

Importer: `scripts/import_avesta_gathas.py` (re-runnable; scans that exist are not remade).
Shelf: Persia. Era: Vedic (Old Avestan, c. 1500-1000 BCE, date disputed). Tradition: zoroastrian. Language code: `ae`.

## Contents (11 entries, 11 sections, 121 page images)

| Order | Entry | Verses | Manuscript pages |
|---|---|---|---|
| 1 | `verified-avesta-gathas-yasna-28` | 28.0-11 | fol. 89v-93v (9 pages) |
| 2 | `...-yasna-29` | 29.1-11 | fol. 93v-97r (8) |
| 3 | `...-yasna-30` | 30.1-11 | fol. 97r-100r (7) |
| 4 | `...-yasna-31` | 31.1-22 | fol. 100r-107r (15) |
| 5 | `...-yasna-32` | 32.1-16 | fol. 107r-112v (12) |
| 6 | `...-yasna-33` | 33.1-14 | fol. 112v-117r (10) |
| 7 | `...-yasna-34` | 34.1-15 | fol. 117r-122r (11) |
| 8 | `...-yasna-43` | 43.1-16 | fol. 133v-140r (14) |
| 9 | `...-yasna-44` | 44.1-20 | fol. 140r-148v (18) |
| 10 | `...-yasna-45` | 45.1-11 | fol. 148v-153r (10) |
| 11 | `...-yasna-46` | 46.1-19 | fol. 153r-160v (16); the manuscript ends in 46.19 |

Complete: the Ahunavaiti Gatha (Yasna 28-34) and the Ushtavaiti Gatha (43-46), except the end of 46.19.

## Sources

- **Manuscript:** Columbia University, Rare Book & Manuscript Library, X892.5 Av3 N22, Yasna with the Sanskrit translation of
  Neryosangh (Geldner's S1), 160 leaves, fol. 1-3 and 30-31 lost, undated (catalogued "between 1700 and 1896?"), gift of Mobed
  Mancherji Barzoji Pavri, 1902. OPenn (https://openn.library.upenn.edu/Data/0032/html/X892_5_Av3_N22.html), Public Domain Mark.
  Scans: the OPenn web JPEGs (1800 px), re-encoded, `site/assets/scans/avesta-gathas/n22-fNNN[rv].jpg` (121 files, 49 MB).
  The TEI, the mapping log and the web JPEGs used are in `data/sources/avesta-gathas/columbia_n22/`.
- **Avestan:** Geldner's text in the avesta.org transliteration (Joseph H. Peterson), `avesta_org/y28to34.htm`, `y43to46.htm`;
  no license stated. The recitation rubrics "(zot,)" / "(zot u raspi,)" and the closing formula after each chapter are left out.
- **English:** L. H. Mills, SBE 31 (1887), public domain. Text from the sacred-texts.com transcription (`sacred_texts_sbe31/`),
  aligned word by word with the OCR of the archive.org scan `zendavesta03darm` (`sbe31/sbe31_lines.json`, main-text lines only,
  footnotes cut by line height and spacing). Every disagreement that was not OCR noise was read on the page image. Results:
  29.3 "who war capable" corrected to "who was capable" (p. 7); 43.10-11 had run together with "II." for "11." (p. 103), now
  separated; the speaker heading and line "The Ameshospends. ((Aye,) when shall he ever appear ...)" of 29.9 kept. Other flags
  ("camest", "give", "becry", "O") were checked on the pages and the transcription was right. Footnotes and chapter summaries
  are omitted; Mills's italic letters in names are printed roman.
- **Neryosangh's Sanskrit (for mapping only, not published):** L. H. Mills, A Study of the Five Zarathushtrian Gathas (1894),
  archive.org `in.ernet.dli.2015.217500`, OCR in `mills1894/`.

## Mapping method

The OPenn photographs show the Avestan and the Devanagari folio numbers upright. The Sanskrit is written upside down relative to
them (so that it also runs right to left along the line); turned through 180 degrees it is ordinary Devanagari, and its lines
then follow each other from the bottom of the page to the top. The earlier report that the Sanskrit "can be read" was right,
but only after this rotation.

For every chapter the opening and the close were read on the images (Sanskrit, master TIFFs for doubtful words) and compared with
Neryosangh's text in Mills 1894. The readings are in `OPENINGS` in the importer, in each scan_note and in `mapping_log.json`.
Summary of the openings: 28 at the foot of fol. 89v ("sobhanamanah sobhanava-", then "asya samihe namaskaranena" on 90r);
29 on 93v ("yusmasu gopasunam atma akra-"); 30 on 97r ("evam te vaco 'bhilasukah ... avistavani vyakhyanam ca"); 31 on 100r
("[tau] ca prasiddhau manyamahe ... trin varan"); 32 on 107r ("asya svadhinataya ... svaminah svadhinasya prasadasya");
33 on 112v ("tat suniriksyam evam vidhatavyam yat dattam bhuvane purvam"); 34 on 117r ("yan me karma yan me vacah ya me
ijisnih"); the Ahunavaiti closes on 122r, where Yasna 35 begins; 43 on 133v ("namo yusmabhyam he gathah ... sundarah sa yasya
subham kebhyascit"); 44 on the last line of 140r (Avestan "tat thwa peresa ..." compared letter by letter; its Sanskrit "tat
tvattah prcchami satyam me bruhi svamin" opens 140v); 45 on 148v ("evam prakrstam bravimi"); 46 on 153r ("kam namaskaromi
jagatim"). Chapter ends carry the rubrics "dvivaram vacya" and "aradhanavak" and rows of ornaments. Modern pencil notes "after
Geldner" (per A. V. W. Jackson's label in the box) appear on some leaves ("Y.28,1" on 90r, "34,15 b" and "35,1" on 122r,
"Y. 46,18+" on 160v) and agree with the readings.

Each chapter is one section listing all its pages in order. Individual verses were not placed on single pages.

## Gaps and open questions

- **Yasna 47-51 and 53 (Spenta Mainyu, Vohu Khshathra and Vahishta Ishti Gathas) are not published.** N22 breaks off in
  46.19 after "azi" (fol. 160v, as Geldner reports); the "modern" supplement Geldner mentions is not among the OPenn images.
  Second attempt (Nov. 12 2026) on Columbia MS Or 320 (Vendidad Sade, Surat 1762, OPenn), where these Gathas stand between
  fargards (liturgical order: Vd 11-12, Y47-50 + Vr 19, Vd 13-14, Y51 + Vr 20, ..., Vd 17-18, Y52-53, Vd 19-20):
  the Persian fargard headings were found by their rosette rows and read on the images: fol. 202v 'yāzdahum' (11th, with
  the numeral 11 in the rosette row), fol. 206v (numeral 12 in the rosette row), fol. 217v 'sīzdahum' (13th, numeral 13). So
  Y47-50 lie between the end of fargard 12 and fol. 217v; fol. 212r has a division marked by red rubrics and rosettes,
  probably the end of fargard 12 and the start of Y47. The Avestan of this hand could not be matched with certainty to the
  expected opening words (Noto Avestan renderings compared with the page), so no chapter opening was verified and nothing
  was published. The fargard 14-19 headings were not located. Lead: a reader of Avestan script can confirm fol. 212r and the
  Y48-50 openings on fol. 212r-217v. MS Or 320 thumbnails and a red-ink survey are not kept (scratch). The English for
  Y47-51 and 53 (Mills, sacred-texts files sbe31017-022) is already parsed by the importer and aligned with the OCR: two
  slips, '11.' for 47.1 and '7,' for 49.7, are corrected in `english_file()`; the rest agreed apart from OCR noise.
- **End of 46.19:** the Avestan and English show the whole verse; the manuscript stops after "gavo azi"; the scan_note says so.
- **Page-level mapping:** a reader who wants a verse on a single page has to use the chapter's page list. The Sanskrit is legible
  enough to place every verse page by page (first lines of each page, read bottom to top after rotation) if this is done later.
- Yasna 35-42 (Haptanghaiti, fol. 122r-133v) is in the manuscript but outside this collection.
- Neryosangh's Sanskrit is not shown (no edited digital text was found; Mills 1894 gives it in an OCR that would need typing).

## Check

`python3 scripts/check_collection.py avesta-gathas` -> `avesta-gathas: 11 entries, 11 sections, 0 hard failures, 0 warnings`
