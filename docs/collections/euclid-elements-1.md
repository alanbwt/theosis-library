# euclid-elements-1: Euclid, Elements, Book 1

Importer: `scripts/import_euclid-elements-1.py` (re-runnable; `--force` re-downloads the page images; `--check-readings` compares the stored page readings with Heiberg's text). Scans cached in `site/assets/scans/euclid-elements-1/`.
Shelf: Greece. Era Hellenistic, tradition greek, category philosophy. 1 entry, 51 sections, 53 page images.

## Contents

| order | entry | sections | manuscript pages |
|---|---|---|---|
| 1 | `verified-euclid-elements-1-book-1` | 51: Definitions, Postulates, Common Notions, Propositions 1-48 | Oxford, Bodleian Library, MS. D'Orville 301, fol. 6r-32r (53 pages, all of Book 1) |

Book 1 is complete. Every section shows the page or pages that carry it; no section uses more than three pages.

## Sources

- **Photographs**: Oxford, Bodleian Library, MS. D'Orville 301 (Summary Catalogue 17179; Heiberg's B), Elements I-XV, written by Stephanos the clerk in 888 and bought by Arethas of Patrae. Digital Bodleian IIIF, object `d4a23501-0b98-4aff-acd6-fe06fe9b62e3`, CC BY-NC 4.0. The library photographs openings (two pages, 10880 x 8160 px); the importer cuts each page out of its opening with a fixed IIIF region (table `REGIONS`) and saves it 2,000 px high, JPEG quality 82 (440-555 KB each, 25 MB in all).
- **Greek**: J. L. Heiberg, Euclidis Opera Omnia vol. 1 (Teubner, 1883), from Perseus canonical-greekLit `tlg1799.tlg001.perseus-grc2` (digital text CC BY-SA 4.0). Heiberg's brackets are shown as [ ].
- **English**: T. L. Heath, The Thirteen Books of Euclid's Elements, vol. 1 (Cambridge, 1908; public domain in the US), from Perseus `tlg1799.tlg001.perseus-eng2`. Heath's footnotes and the "Enunciation" / "Proof." labels added by Perseus are left out. The English of Common Notions 4, 5, 6 and 9 is from Heath's notes in the same volume (pp. 223, 232), checked in the archive.org scan `thirteenbookseu02heibgoog`.
- Cached under `data/sources/euclid-elements-1/`: the IIIF manifest, both Perseus XML files, the Bodleian catalogue TEI, and the OCR text of Heath 1908 vol. 1 and Heiberg vol. 1.

## Mapping method

Every page from fol. 6r to fol. 32r was read on the image: the whole page at 2,000 px, and faded passages on enlarged, contrast-stretched crops at full IIIF resolution. Two tables in the importer hold what was read:

- `PAGES`: the first and last line of the main text of each page, and the section each of those lines belongs to.
- `PROPS`: for each proposition, the pages it touches, the Greek numeral read in the margin beside its start (or `None` where it could not be made out) and its opening words.

Each scan_note quotes these readings and links the Bodleian viewer for the opening. The importer checks that the two tables agree with each other (a page is listed for a proposition exactly when its first-to-last-line span includes it). `--check-readings` compares all 154 stored readings with Heiberg's text of the section they are assigned to: 143 match at 0.90 or better; the 11 below that are real differences of wording on the page (listed below) or hyphenated or abbreviated line ends, each looked at again on the image. Nothing was placed by counting lines or by text length.

Book 1 ends on fol. 32r with "ὅπερ ἔδει δεῖξαι" above a dotted rule; fol. 32v opens with the title of Book 2.

## Notes and gaps

1. **Folios 6-14 are replacement leaves, not the writing of 888.** The original first leaves were lost; fol. 6-14 (Definitions, Postulates, Common Notions, Props. 1-13 and the start of Prop. 14) are in a larger later hand, dated to the 13th century by Heiberg and Heath (Heath 1908, vol. 1, pp. 47-48). The hand of 888 starts on fol. 15r in the middle of Prop. 14 and carries Props. 14-48. The pages are still part of this codex and carry the text shown, so they meet the three-part rule, but 14 of the 51 sections are shown only on the later leaves and Prop. 14 on one page of each kind. This is stated in the introduction, in every scan_note ("later replacement leaf, 13th c. hand" / "hand of 888") and in the captions ("later leaf"). An older witness for the opening exists (Vatican, Vat. gr. 190, 9th century); it was not looked into here.
2. **One sentence left out (Addendum rule 11).** The second sentence of Heiberg's Def. 18 ("κέντρον δὲ τοῦ ἡμικυκλίου τὸ αὐτό, ὃ καὶ τοῦ κύκλου ἐστίν", Heath "And the centre of the semicircle is the same as that of the circle") is absent on fol. 6v. It is cut from both columns (table `OMIT`, with asserts) and the cut is stated in the introduction, the scan_note and the translator notes.
3. **The manuscript has the Theonine text; the Greek shown is Heiberg's critical text.** Differences read on the pages and recorded in the scan_notes: Def. 15 has the words Heiberg brackets; Def. 18 ends "ὑπ' αὐτοῦ τοῦ κύκλου περιφερείας" for "ὑπ' αὐτῆς περιφερείας"; fol. 6v has an extra definition (segment of a circle) after Def. 18, not printed here; Def. 21 has a marginal supplement; Prop. 13 opens "ὡς ἂν" for "ἐὰν"; the porism to Prop. 15 stands in the lower margin of fol. 15v in small uncial, with "ὁσαιδηποτοῦν" where Heiberg has "δύο"; Prop. 22 has an extra clause in the enunciation; Prop. 26 word order on fol. 21r; Prop. 29 has "καὶ ἐπὶ τὰ αὐτὰ μέρη" twice where Heiberg omits it; Prop. 32 has "ἐκτὸς" at the page turn; Props. 39 and 40 lack "καὶ ἐπὶ τὰ αὐτὰ μέρη" in the enunciation; Prop. 47 is shorter at the top of fol. 31v. The pages were read for placement, not collated word by word, so this list is what was noticed, not a full collation.
4. **Common Notions.** The page has all nine. Heath's text prints five (Heiberg's 1, 2, 3, 7, 8); the English of 4, 5, 6 and 9 is Heath's own wording from his notes, hard-coded in the importer with page numbers (`HEATH_NOTES_CN`). Numbers shown are Heiberg's in both columns.
5. **Perseus slips handled in the importer.** Prop. 30 sits inside the Greek div of Prop. 29 and is split out at its enunciation. Heath's closing bracket after the porism to Prop. 15 is missing in the digital text and restored (checked on p. 278 of the scan). Heath brackets the whole of Prop. 40; his opening bracket stands in the heading and is put back before the first paragraph.
6. **Marginal numerals not made out**: Props. 1, 11, 14, 15, 24, 30, 31. These are placed by their opening words alone, read in sequence between numbered neighbours. Fol. 23r (end of 29, all of 30, start of 31) and fol. 30v (end of 45, start of 46) are badly rubbed and are the least certain readings; the notes say so.
7. Diagrams are the manuscript's own and are not redrawn; the letters in the text refer to them.

### What further books would need

D'Orville 301 has all of Books 2-13 (and the spurious 14-15) in the hand of 888: Heath gives leaves 15-118 for Book 1.14 to the end of Book 6 and leaves 123-387 for Books 7-15. Perseus has Heiberg's Greek and Heath's English for all thirteen books in the same two files, aligned by proposition, so the texts are ready. The cost is the page reading: Books 2-6 alone are fol. 32v-118, about 170 pages, and Books 7-13 several hundred more, each page to be cut from its opening and read for its first and last lines and proposition numerals. With the limit of 120 image files a collection, that means one collection per book (the longest, Book 10, split in two or three). Where each book starts and ends has not been looked up yet; it has to be read from the titles and subscriptions on the pages. The later books are easier than Book 1 in one respect: they are all in the clear hand of 888 with regular marginal numerals. The region list for more pages can be produced from the same manifest in the way `REGIONS` was.

## Proposed atlas block

```json
"euclid-elements-1": {"region": "greece", "place": "alexandria",
  "note": "Euclid taught at Alexandria under Ptolemy I; the manuscript was written at Constantinople in 888",
  "composed": [-300, -300], "copy": [888, 888], "medium": "codex",
  "cover": "euclid-elements-1/dorville301-f31r.jpg", "fit": "cover", "focus": [0.47, 0.62]}
```

`alexandria` is already in `places`. The cover, fol. 31r, is in the hand of 888 and shows the figure of the three squares for Prop. 47. The 13th-century leaves (fol. 6-14) are not reflected in `copy`; if the integrator wants a range, `[888, 1300]`.
