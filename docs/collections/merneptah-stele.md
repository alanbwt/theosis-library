# Victory Stele of Merneptah (Israel Stele), Cairo CG 34025

Key `merneptah-stele`, importer `scripts/import_merneptah_stele.py`, shelf Egypt, language code `egy`.

(This file replaces the note of November that said the collection could not be built. A public hieroglyphic
encoding of all 28 lines was found, so it is built now.)

## Contents

| Entry | Sections | Text | Photographs |
|---|---|---|---|
| `verified-merneptah-stele-cg34025` | 7, of four lines each: 1-4, 5-8, 9-12, 13-16, 17-20, 21-24, 25-28 | all 28 lines of the main text | 23 files |

Each section has three views of its four rows: the whole band (`lines-NN-NN.jpg`, 2,000 px wide) and its right
and left halves at the full resolution of the photograph (`-right.jpg`, `-left.jpg`). Section 1-4 also has the
whole stele (`stele-whole.jpg`), section 25-28 a close view of the Israel passage
(`lines-26-28-israel-closeup.jpg`). The text is complete: every line of the stele is published.

## Sources

- **Object**: Cairo, Egyptian Museum, CG 34025 (JE 31408). Granite stele of Merneptah, year 5 (c. 1208 BCE),
  found by Flinders Petrie in 1896 in the king's funerary temple at Thebes.
- **Photographs** (Wikimedia Commons, licences read from the Commons API, cached in
  `data/sources/merneptah-stele/commons/`):
  - `Merneptah Stele 2022 12` and `2022 11`, Onceinawhile, 2022, CC BY-SA 4.0, 4032 x 3024: frontal view of the
    upper rows (used for lines 1-16) and angled view of the lower rows (lines 17-28, straightened).
  - `Kairo Museum Merenptah-Stele 01`, Olaf Tausch, 2019, CC BY 3.0: the whole stele.
  - `Closeup of the Merenptah Stele, mentioning ysrỉꜣr ("Israel")`, Darer101, 2023, CC BY-SA 4.0.
- **Egyptian**: St Andrews Corpus, "Merneptah stela", hieroglyphic encoding by Mark-Jan Nederhof (2008,
  revised 2019, after Serge Rosmorduc and Petrie's copy, *Six Temples at Thebes*, 1897, pl. 13-14), file
  `MerneptahHi.xml` in the PhilologEg 0.5.14 package. The importer converts the RES encoding to Unicode
  hieroglyphs sign by sign with the package's own sign tables (3,433 signs, none unresolved). There is no
  transliteration: the label is "Egyptian · hieroglyphs (Unicode)".
- **English**: J. H. Breasted, *Ancient Records of Egypt* III (1906), §§ 607-617, pp. 259-264, public domain.
  Transcribed by hand from the page images of archive.org `ancientrecordsof03brea_0` and compared word by word
  with the OCR (only footnote letters and OCR noise differ):
  `data/sources/merneptah-stele/breasted/breasted_607_617_verified.txt`. Breasted's superscript line numbers
  are kept and are the same 28 lines.

## Mapping method

1. The 28 lines are divided by incised rules. Rows were counted on the photographs from the first row under the
   lunette; the rule positions are constants in the importer (`P12_RULE`, `P11_RULE`), read on enlarged strips.
2. Check: royal cartouches stand in lines 1, 2, 4, 9, 15, 17, 19, 20, 21, 26 and 28 of the encoded text, of
   Petrie's numbered hand copy (pl. XIV) and of the same rows of the photographs. The importer asserts the
   cartouche count of every line, the year-5 date at the start of line 1, the Israel group in line 27 and the
   closing formula of line 28.
3. Every band crop was opened: each shows exactly four rows with the expected cartouches. The close view shows
   the end of the name Israel (throw-stick, seated man and woman over three strokes) in line 27, with a
   cartouche of line 28 below it. What was seen is written in each `scan_note`.

## Known gaps and caveats

- **Lunette labels** (the short captions in the scene above the text, a-g in the encoding) are not published:
  Breasted does not translate them.
- **No transliteration.** The TLA website is behind a bot check and was not used; the open TLA data (AED-TEI
  2018) do not contain the stele.
- **Reliability of the encoding.** Its author warns: "Further corrections are needed, and the transcription given
  here may not be reliable." This is quoted in the translator notes. The encoder's four queries (lines 6, 11, 14,
  27) are shown as (?).
- **Licence of the encoding.** The package is under the GNU GPL; no separate licence is stated for the corpus
  texts. The entry credits Nederhof and Rosmorduc and says so in `original_text_license`. The integrator should
  decide whether that is enough.
- Breasted leaves single words untranslated in lines 6, 11, 13 and 18 (his half brackets and dashes are kept).
  His "Palestine" renders Kharu.
- Sign grouping (the arrangement of signs in squares) is not shown; spaces separate the groups of the encoding.
- Petrie's plate XIV (a hand copy) and the retouched Wellcome photograph were used for reference only.

## Check results

- `python3 scripts/check_collection.py merneptah-stele`: 1 entries, 7 sections, 0 hard failures, 7 warnings.
  All seven are "scan small" for the full-width bands (2,000 x about 390 px: the short side is under 500 px
  because a band is four rows high). The two half-band images of each section are at full resolution.
- `python3 scripts/audit_three_parts.py --only merneptah-stele`: HARD FAILURES 0, warnings 0, sections whose
  note admits a missing part 0.

## Proposed atlas block

`thebes` is already in `"places"`.

```json
"merneptah-stele": {"region": "egypt", "place": "thebes",
  "note": "Set up in the funerary temple of Merneptah at Thebes, where Petrie found it in 1896",
  "composed": [-1208, -1208], "copy": [-1208, -1208], "medium": "stone",
  "cover": "merneptah-stele/stele-whole.jpg", "fit": "contain", "focus": [0.5, 0.5]}
```
