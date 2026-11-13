# Polycarp of Smyrna: Letter to the Philippians and Martyrdom (key `polycarp`)

Built 2026-11-12 by `scripts/import_polycarp.py`.

## Contents

| Entry | Sections | Manuscript pages |
|---|---|---|
| `verified-polycarp-philippians` | 15 (address + 1-14) | Vat. gr. 859 fol. 195r-198r (address-9.2); Paris gr. 1431 fol. 78v (Eusebius, ch. 9 and 13); Reg. lat. 81 fol. 93r-95r (ch. 10-14, Latin) |
| `verified-polycarp-martyrdom` | 23 (inscription + 1-22) | Paris gr. 1452 fol. 192v-196v |

Both works complete; 38 sections; 22 page images (7 Vat. gr. 859, 1 Paris gr. 1431, 5 Reg. lat. 81, 9 Paris gr. 1452).

## Sources

| Layer | Source | Terms |
|---|---|---|
| Photographs (Phil.) | Vatican, BAV, Vat. gr. 859 (end of 12th c., Pinakes diktyon 67490), DigiVatLib IIIF images 198-202 | "Images Copyright Biblioteca Apostolica Vaticana"; credit (rule 9) |
| Photographs (Phil. 9, 13) | Paris, BnF, grec 1431 (Eusebius, Church History, 11th c.), BnF IIIF ark:/12148/btv1b10722126s image 83 (from microfilm) | Gallica non-commercial reuse with credit |
| Photographs (Phil. 10-14) | Vatican, BAV, Reg. lat. 81 (9th c.), DigiVatLib IIIF, fol. 93r-95r | as above, BAV |
| Photographs (Mart.) | Paris, BnF, grec 1452 (10th c.), BnF IIIF ark:/12148/btv1b11000020q images 198-202 (found via the Biblissima IIIF search) | Gallica non-commercial reuse with credit |
| Greek | Lake, Apostolic Fathers I (1912) and II (1913), First1KGreek `tlg1622.tlg001` and `tlg1484.tlg001` `.1st1K-grc1` | edition PD; digital text CC BY-SA 4.0 |
| Latin (Phil. 10-14) | Lake 1912 pp. 294-300, transcribed from the print | edition PD |
| English | Lightfoot 1891 (ed. Harmer), pp. 177-181 and 203-211; earlychristianwritings.com transcription corrected to the print | public domain |

The manuscript list of the Helsinki "Epistula Polycarpi" guide (folios 195rb1-198ra17 for Vat. gr. 859, f. 89r-95r
for Reg. lat. 81, f. 78v for Paris gr. 1431) and the BnF catalogue (grec 1452: "(192 v°) Martyrium S. Polycarpi")
located the texts; every page was then read on the images.

## Mapping method

- Vat. gr. 859: image 198 = fol. 194v | 195r, 199 = 195v alone, 200 = 196r alone, 201 = 196v | 197r, 202 = 197v | 198r
  (folio numbers 196-198 read on the rectos). Polycarp begins in 195r col. b under the heading τοῦ ἁγίου Πολυκάρπου
  ἐπισκόπου Σμύρνης καὶ ἱερομάρτυρος πρὸς Φιλιππησίους ἐπιστολή and breaks off at 198r col. a line 17 (καὶ δι’ ἡμᾶς),
  running on into Barnabas 5.7. Page spans: 195r address-1.2, 195v 1.2-2.3, 196r 2.3-4.2, 196v 4.2-5.3, 197r 5.3-6.3,
  197v 6.3-9.1, 198r 9.1-9.2 (table `V_PAGES`).
- Paris gr. 1431 fol. 78v (left half of image 83; "79" read on the facing recto): Eusebius HE 3.36.13-15, quoting
  Phil. 9.1-2 and 13.1-2 with diplai in the margin; read from Καὶ ὁ Πολύκαρπος δὲ τούτων to ἀνήκουσαν.
- Reg. lat. 81: 93r 9.1-10.3, 93v 10.3-11.4, 94r 11.4-12.3, 94v 12.3-14, 95r 14 (Amen, then the explicit and Jerome's
  notice on Polycarp). Folio numbers 93, 94, 95 read on the rectos (table `L_PAGES`).
- Paris gr. 1452: image n = fol. (n-6)v | (n-5)r (193-196 read on the rectos). 192v title and inscription-2.3,
  193r 2.3-6.1, 193v 6.1-8.2, 194r 8.2-11.1, 194v 11.1-13.3, 195r 13.3-16.2, 195v 16.2-19.1, 196r 19.1-22.3,
  196v 22.3 (three lines, then the next text) (table `P_PAGES`).
- A chapter section lists every page whose span overlaps it. Chapter 13 of the letter links to Paris gr. 1431 (Greek)
  and Reg. lat. 81 fol. 94v (Latin, including the last sentence).

## Text notes

- Greek proofread against Lake's pages (vol. I leaves 293-311, leaf = page + 11; vol. II leaves 321-353, leaf = page + 9):
  two Tesseract passes aligned word by word with the digital text; every word on which both passes agreed against the
  digital text was looked up on the page image, and dropped-word candidates (OCR words missing from the digital text)
  were listed (all were hyphenations, chapter numerals or Latin). Corrections (`PRINT_FIXES`): Phil. 2.1 οὖ -> οὗ,
  2.3 αὑτῶν -> αὐτῶν, 13.1 ὄν -> ὃν; Mart. inscription ἐλεος -> ἔλεος, 14.2 οἶς -> οἷς. Kept: Lake prints ἀμαρτιῶν
  (smooth breathing) at Phil. 1.2, the digital ἁμαρτιῶν is kept; Lake's unaccented Ἰησου (Mart. inscription) and
  lowercase καίσαρος (Mart. 10.1) are as printed.
- Phil. 10-12, 14 and the last sentence of 13: the First1KGreek file has the Latin in garbled Greek letters, so Lake's
  Latin was transcribed from the print and read against the page images (`LATIN`).
- English: the earlychristianwritings.com text modernises Lightfoot (Savior, honor, Caesar, befell, Sabbath) and drops
  some punctuation. It was aligned with three OCR readings of the 1891 print (Toronto and Cornell copies) and the
  differences looked up on the page images; 33 fixes plus Caesar -> Cæsar, Irenaeus -> Irenæus (`EN_FIXES`), e.g.
  Phil. 10.2 "that from your good works" (word missing in the transcription), 10.3 "is blasphemed", 12.2 "the [Son of] God".
  Lightfoot's italics are kept for the letter; the transcription of the Martyrdom has none, so they are not shown there.
- Lightfoot's verse numbers follow the transcription and differ from Lake's in places (Mart. 22 has four English
  verses against three Greek sections).
- The Greek is Lake's edited text, not a transcription of the manuscripts. Paris gr. 1452 differs in places, e.g. its
  inscription names the church ἐν Φιλαδελφίᾳ where Lake prints ἐν Φιλομηλίῳ.

## Gaps

- None in coverage. Not included: Lake's alternative epilogue from the Moscow manuscript (not in Paris gr. 1452), and
  the other Greek and Latin manuscripts.
