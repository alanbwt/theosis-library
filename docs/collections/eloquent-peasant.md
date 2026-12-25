# eloquent-peasant: Tale of the Eloquent Peasant (Berlin P 10499 recto and P 3025)

Partial collection. Built 2026-12-24 by `scripts/import_eloquent_peasant.py`. It holds the
two stretches of the tale for which an open photograph of a papyrus exists, whose lines can be fixed, and which
Gardiner translates from that same copy: the opening, on the Ramesseum papyrus (copy R), and the ninth petition
with the start of the conclusion, on the Berlin roll B2.

## Contents

| Entry | Lines | Sections | Images |
|---|---|---|---|
| `verified-eloquent-peasant-opening-ramesseum` | pages 1-7 of pBerlin P 10499 recto = lines 1,1-7,7 (R 1-48 in the older running count) | 7 (one per page) | 7 |
| `verified-eloquent-peasant-ninth-petition-berlin-3025` | pBerlin P 3025 (B2), lines 91-125 | 3 (91-97, 98-110, 111-125) | 3 |

10 sections, 10 image files (`site/assets/scans/eloquent-peasant/`).

The TLA text of R runs to page 31 (line 229 of the older count). Given here: the peasant and his wife, the
list of goods, the journey south, and the vassal's trap as far as "And it was brought to him straightway".
Of the nine petitions only the last is given (see Known gaps).

## Sources

- **Photograph**: P 10499 recto, frames A to C: Staatliche Museen zu Berlin, Ägyptisches Museum und
  Papyrussammlung, digital asset 454246 (9416 x 1181 px, photo Sandra Steiß), record
  https://id.smb.museum/object/606744. Stated licence: CC BY-SA 4.0 on search.smb.museum, CC BY-NC-SA on
  smb.museum-digital.de. Each page was cut from this photograph without rescaling.
- **Photographs of B2**: P 3025, frames D and E: same museum, digital assets 2675794 (4005 x 1181 px) and 2675824
  (3951 x 1181 px), photo Sandra Steiß, records https://smb.museum-digital.de/object/279329 and /279330, CC BY-NC-SA.
- **Egyptian**: Thesaurus Linguae Aegyptiae, "Der beredte Bauer (Version R)", edition by Peter Dils, through
  AED-TEI (commit 462c722e), file `2NTZNJ65V5FZBCZ3BM55HZEQDQ`, CC BY-SA 4.0: transliteration numbered by
  page and line of the papyrus ("1,1/alt 1"), and Unicode hieroglyphs. B2 is the file `TTH5MM5DPRBI5MM2U5M5YT3RME`. Two line labels in the R file are
  miswritten ("{7,1/alt 42]", "13,7/alt 92]"); the importer reads them as page and line all the same.
- **English**: Alan H. Gardiner, "The Eloquent Peasant", *Journal of Egyptian Archaeology* 9 (1923), pp. 5-25;
  the Introductory Narrative on pp. 7-8 (archive.org `in.ernet.dli.2015.70982`, leaves 17 and 18). Published
  1923. Gardiner follows R, with R numbers in his margin, as far as "Then came this peasant along the public
  road", and the Berlin roll B1 after that. The passage was typed from the page images; the importer holds
  the typed text and checks it against the archive.org OCR word by word (the only differences allowed are
  the OCR's own misreadings and the words printed with special letters, listed in the importer). The ninth
  petition is on pp. 20-21 (leaves 30 and 31), where Gardiner translates B2 and prints its line numbers in the
  margin (B 2, 91; 95; 100 ... 130).

## Mapping method

Nothing documents which lines stand on which part of the photograph, so every page was fixed by eye against
the page and line count of the TLA text (pages of 7, 7, 7, 7, 6, 7, 7, 8 lines):

- **Page 1** is at the right-hand end, with the blank start of the roll beyond it. Seven lines; the first
  begins in red; a stretch in the middle of line 2 and the beginning of line 5 are in red, where the TLA
  text has the formula "And this peasant said to his wife" (in mid-line 1,2 and at the start of 1,5).
- **Pages 2-5** are four narrow columns of short entries, the list of goods, one article to a line. Each
  entry ends in a closing group set apart at the left: slanting strokes for plants, a group with short level
  bars for minerals, stones and birds.
  - Page 3 has seven lines, the first long (line 3,1 is the only entry of three words on that page).
  - Page 4 has seven lines; strokes in lines 1, 4, 5 and bars in lines 2, 3, 6, 7, which is the order of
    plants against stones and birds in Gardiner's list for lines 4,1-4,7.
  - Page 5 has six lines (the only page of six in this stretch of the TLA text); strokes in lines 2, 3, 5.
  - Page 2 is broken in its upper half. Its lines cannot be counted one by one. It is fixed by its place
    between page 1 and page 3, by its two long lines at the foot (lines 2,6 and 2,7 are the longest entries
    of the list), by the hole where the TLA text has the word ends of lines 2,1, 2,3, 2,4 and 2,5 in
    brackets, and by the closing groups of its first four entries (strokes, strokes, bar, bar: two plants,
    natron, salt).
- **Page 6** has seven lines with a stretch in red in the middle of the last, where line 6,7 has "And this
  Nemtynakht said" between the name of Rensi and "when he saw".
- **Page 7** has seven lines; most of the sixth is red, where line 7,6 has "And this Nemtynakht said to his
  servant", with black words before and one black word after.
- **English.** Gardiner does not divide by line. His list has 27 articles for the 27 lines of pages 2 to 5,
  so the list is divided at the page ends. Two sentences run across a page end and are divided there
  (pages 1 to 6: "So this peasant went down ... full measure ..."; pages 6 to 7: "And this Dḥutnakht said,
  when he saw / asses belonging to this peasant"). The sections put end to end are Gardiner's text without
  a word added or dropped (the importer checks this).

All seven images were opened and checked after the build.

**B2 (P 3025, frames D and E).** Neither the papyrus nor the museum's record gives line numbers. The columns were
fixed by eye against the TLA text:

- Frame D has 29 columns. One of them, the seventh from the left end, opens in red and closes with nine strokes
  and a round sign. That is line 91, "Then this peasant came to make petition to him a ninth time". The seventh
  petition opens in line 21 and the eighth in the middle of line 50, so no other line of B2 fits.
- Counted from line 91, the other columns agree with the text: 72 has the repeated groups of the word nfr, 81 and
  82 the repeated basket (=k), 94 a basket at its foot. Frame D is lines 69-97.
- Frame E has 28 columns and goes on with line 98: baskets at the foot of 106 and 107, the field sign of sḫ,tj
  ("peasant") in 117, 118, 123 and 124, water signs in 119, two reeds and legs at the head of 122, the eye at the
  head of 124. Frame E is lines 98-125.
- The three cuts (7, 13 and 15 columns) were opened and counted after the build.
- Two joins do not fall at a line end in the English: the first words of line 111 finish the sentence of line 110
  (translated in section 98-110), and line 126, the end of the peasant's question, is not on the photograph; the
  same marker stands for it in both columns.

## Known gaps

- **Page 8 of R (lines 8,1-8,8, R 49-56)** is on the same photograph and can be recognised (eight lines, red
  in lines 4 and 7 as in the TLA text), but is not built: Gardiner's English leaves R in the middle of line
  8,4 and follows B1, whose wording differs from R (line 8,6).
- **Pages 9-31 of R (R 57-229)**: no open photograph found. The museum record shows frames A to C only.
- **B1 (Berlin P 3023)** and the rest of **B2 (Berlin P 3025)**, with the first eight petitions: not built.
  - The plates of the first edition (F. Vogelsang and A. H. Gardiner, *Die Klagen des Bauern*, Hieratische
    Papyrus aus den Königlichen Museen zu Berlin IV, 1908) were not found in any open scan: not on
    archive.org (metadata and full-text search), not in the Heidelberg digital library (its OAI list has no
    volume of the series), not on Wikimedia Commons. HathiTrust page images, the Heidelberg viewer, the
    Deutsche Digitale Bibliothek, Gallica and the NYPL viewer sit behind bot checks or refuse automated
    access and were not used.
  - B2, lines 69-90 (most of the eighth petition) are on frame D and are tied to
    their lines, but Gardiner's English there follows B1, whose wording differs in places. Not built.
  - B2, lines 1-68 and 126-142: only frames D and E of P 3025 were found online.
  - No photograph of P 3023 was found in the museum's online records that were examined.
  - Lepsius's *Denkmäler* plates and Möller's *Hieratische Lesestücke* are hand copies, not photographs.
    Möller's *Hieratische Paläographie* I has no plate of the Peasant.
- **Papyrus Butler (British Museum EA 10274)**, the fourth copy, was outside the brief (Berlin papyri).

## Open questions

- Page 2: the line count could not be confirmed on the image; the page is fixed by the other marks listed
  above. If that is not enough, section R8-14 would have to go, which leaves a hole in Gardiner's sentence.
- The three list sections on pages 3 to 5 draw the audit warning "English may not be English": Gardiner
  leaves most of the plant, stone and bird names in transliteration.
- Gardiner's margin numbers (R 5, R 10, R 20 ...) sit a line or two off the TLA's older count in places.
  The sections are tied to the Egyptian by content (names, list words, the red formulas), not by his margin.
- Gardiner died in 1963. The translation meets the project rule (first published 1930 or earlier) and is in
  the public domain in the United States; in countries with a term of life plus 70 years it is protected
  until the end of 2033.
- The museum states two different licences for its photographs of P 10499 (see Sources). Both are recorded.
- The mapping of B2 rests on the reading of signs by eye, not on a published line range. The 1908 plates would
  confirm it.
- If the 1908 plates become available, B1 and the rest of B2 can be built from the plate captions.

## Proposed atlas block

```json
"eloquent-peasant": {"region": "egypt", "place": "thebes",
                     "note": "The Ramesseum papyrus was found in a tomb under the Ramesseum at Thebes; the find place of P 3025 is not recorded by the museum",
                     "composed": [-1900, -1800], "copy": [-1976, -1650], "medium": "papyrus",
                     "cover": "eloquent-peasant/p10499-recto-page7-r042-048.jpg", "fit": "cover",
                     "focus": [0.5, 0.6]}
```

`thebes` is already in `places`.
