# sinuhe: Story of Sinuhe (Berlin P 10499 and P 3022)

Partial collection. Built 2026-12-24 by `scripts/import_sinuhe.py`. It holds the two stretches of the tale
for which an open photograph of the papyrus exists and whose line numbers can be fixed.

## Contents

| Entry | Lines | Sections | Images |
|---|---|---|---|
| `verified-sinuhe-opening-ramesseum` | R 1-30 (pBerlin P 10499 verso, pages 1-5) | 5 (one per page of six lines) | 5 |
| `verified-sinuhe-audience-berlin-3022` | B 263-282 (pBerlin P 3022, frame H) | 2 (14 horizontal lines; 6 vertical columns) | 2 |

7 sections, 7 image files (`site/assets/scans/sinuhe/`).

The tale has 311 lines in B; the TLA text of R is numbered to line 202. Given here: 30 lines of R (the opening, which B has lost) and 20
lines of B (Sinuhe before the king, the song of the royal children).

## Sources

- **Photographs**
  - P 10499 verso, frames A to C: Staatliche Museen zu Berlin, Ägyptisches Museum und Papyrussammlung,
    digital asset 2647485 (9092 x 1181 px, photo Sandra Steiß), record https://id.smb.museum/object/606744.
    Stated licence: CC BY-SA 4.0 on search.smb.museum, CC BY-NC-SA on smb.museum-digital.de. Each page was
    cut from this photograph without rescaling.
  - P 3022 frame H: digital asset 5043823 (2074 x 1181 px, photo Lisa Baylis), record
    https://id.smb.museum/object/2048808, CC BY-NC-SA 4.0. It is the only frame of P 3022 the museum has
    put online.
  - Georg Möller, *Hieratische Paläographie* I (Leipzig 1909), Tafel VI: a collotype of the same stretch of
    P 3022 ("Berl. Pap. 3022. Aus der Geschichte des Sinuhe", 1:1), archive.org `hieratischepalao01moll`,
    leaf 195. Public domain. Printed sideways; turned upright.
- **Egyptian**: Thesaurus Linguae Aegyptiae, Sinuhe, edition by Frank Feder, through AED-TEI
  (commit 462c722e), files `QZCOZWR7YVAGNLPTMZIMHL6TYQ` (R) and `JIPPXMXOTNCQDIKJIQVYWMKOWU` (B),
  CC BY-SA 4.0: transliteration with Gardiner's line numbers, and Unicode hieroglyphs.
- **English**: Alan H. Gardiner, *Notes on the Story of Sinuhe* (Paris 1916), chapter VII, pp. 168-169 and
  175 (archive.org `notes-on-the-story-of-sinuhe`, leaves 174, 175, 181). Public domain. The archive.org OCR
  is poor, so the passages were typed from the page images; the importer holds the typed text and checks it
  against the OCR word by word (the only differences allowed are the OCR's own misreadings, listed in the
  importer).

## Mapping method

- **R 1-30.** The Commons photograph `File:Papyrus_Ramesseum_A_01.jpg` (Olaf Tausch, 2017) is described as
  "Papyrus P 10499 B, Zeilen 13-30" and shows three pages; compared side by side with the museum photograph,
  they are its third, fourth and fifth pages from the right. Checked by eye on the museum photograph: every
  one of the five pages has six lines; page 1 begins in red (the titles) and the end of its fifth line is
  in red, where line 5 of the TLA text ends with the date; the first line of page 3 has a cartouche in
  mid-line, where line 13 has the name of Senwosret. So pages 1-5 are lines 1-6, 7-12, 13-18, 19-24, 25-30.
- **B 263-282.** Line numbers are pencilled on the papyrus and can be read on the photographs: 263, 265 and
  270 in the right margin (both photographs), 275 and 276 (Möller), 277 under the first vertical column and
  280 under the fourth (Möller). Möller's list of plates gives "Pap. Berl. 3022 (Sinuhe) Z 263-281".
  Counted by eye: 14 horizontal lines, the first in red, then six vertical columns on the museum photograph
  (277-282) and five on Möller's plate (277-281).
- **English.** Gardiner prints a margin number only every fifth line and does not divide by line. Each
  section takes whole sentences; its note says which words belong to the neighbouring page. One sentence is
  cut: the section R 25-30 stops at "for I thought", because the rest of that sentence is line 31, which
  is not given; the same bracketed marker stands in both columns.

All seven images were opened and checked after the build.

## Known gaps

- **R 31-202**: not given. Frame C (two pages, to the left on the same museum photograph) is too rubbed to
  tie to line numbers by eye. No open photograph of the later frames was found.
- **B 1-262 and B 283-311**: not given. The museum has published only frame H. The plates of the first
  edition (A. H. Gardiner, *Die Erzählung des Sinuhe und die Hirtengeschichte*, Hieratische Papyrus aus den
  Königlichen Museen zu Berlin V, 1909) were not found in any open scan: not on archive.org (metadata and
  full-text search), not in the Heidelberg digital library (its OAI list has no volume of the series), not on
  Wikimedia Commons; HathiTrust page images and the Heidelberg viewer sit behind bot checks and were not
  used. The photographic record by Parkinson and Baylis (2012) is in copyright and not online.
- The Amherst fragments of B (lines Am.1 to Aq of the TLA text) and the ostraca are not covered.
- Lepsius's *Denkmäler* plates of P 3022 are lithographed hand copies, not photographs, and were not used.

## Open questions

- Gardiner translated "an eclectic text". In R 1-30 the one place where it leaves the papyrus is the clause
  in lines 13-14, which has no English; the section note says so. If that is not acceptable, the section
  R 13-18 would have to go.
- In B 276 the TLA text puts several words in angle brackets. "hrw pn nfr" is taken from another copy and is
  neither on this papyrus nor in Gardiner's English. "mṯn" is a different matter: the photograph shows a word
  in that place, Gardiner (Notes, p. 107, cached as leaf 112) prints it as the reading of B, and his "this
  sheikh" translates it. The TLA text is kept as published and the section note says this. The bracketed words
  in B 263 and B 269 are not on the papyrus.
- The museum states two different licences for the P 10499 photograph (see Sources). Both are recorded.
- The date of P 10499: the museum says 12th Dynasty (variant 12th-13th), the TLA 13th/14th Dynasty. Both
  are in the entry.
- If the 1909 plates (R on Tafel 1-4, B on Tafel 5-15) become available, the whole tale can be built: the
  importer's line mapping would then come from the plate captions.

## Proposed atlas block

```json
"sinuhe": {"region": "egypt", "place": "thebes",
           "note": "The Ramesseum papyrus was found in a tomb under the Ramesseum at Thebes",
           "composed": [-1950, -1850], "copy": [-1850, -1650], "medium": "papyrus",
           "cover": "sinuhe/p3022-frame-h-b263-282.jpg", "fit": "cover", "focus": [0.7, 0.4]}
```

`thebes` is already in `places`.
