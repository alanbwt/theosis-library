# Phoenician and Aramaic Inscriptions (`phoenician-aramaic-inscriptions`)

Built 2026-12-24. Importer: `scripts/import_phoenician_aramaic_inscriptions.py` (rebuilds images and JSON from
`data/sources/phoenician-aramaic-inscriptions/`).

## Contents

13 entries, 38 sections, 45 images.

| # | Entry | Text and English | Photograph |
|---|---|---|---|
| 1 | Ahiram of Byblos (KAI 1), both lines | Torrey 1925 | line 1: Library of Congress, Matson Collection, matpc.03493 (1936); line 2: Commons, 2019 |
| 2 | Yehimilk of Byblos (KAI 4), 7 lines | Albright 1947 | photographic plate, Commons |
| 3 | Shipitbaal of Byblos (KAI 7), 5 lines | Albright 1947 | Commons, Faqscl 2018 |
| 4 | Kilamuwa of Sam'al (KAI 24), 16 lines | text Lidzbarski 1912, English Torrey 1917 | Commons, Dosseman 2022 |
| 5 | Zakkur of Hamath, front (KAI 202 A), 17 lines | Torrey 1917 | Commons, Rama 2007; Shonagon 2025 |
| 6 | Bar-Rakib of Sam'al (KAI 216), 20 lines | Cooke 1903, no. 63 | plate of 1911; Commons, Dosseman 2014 |
| 7 | Nerab, Sin-zer-ibni (KAI 225), 14 lines | Cooke, no. 64 | Commons, Louvre |
| 8 | Nerab, Si-gabbar (KAI 226), 10 lines | Cooke, no. 65 | Commons, Louvre |
| 9 | Tabnit of Sidon (KAI 13), 8 lines | Cooke, no. 4 | Commons, Istanbul |
| 10 | Eshmunazar of Sidon (KAI 14), 22 lines | Cooke, no. 5 | Commons, Louvre |
| 11 | Yehawmilk of Byblos (KAI 10), 15 lines | Cooke, no. 3 | CIS I plate I (1881); Commons, Louvre |
| 12 | Tema stele (KAI 228), 23 lines and 2 on the side | Cooke, no. 69 | CIS II plate IX (1889); Commons, Louvre |
| 13 | Carpentras stele (KAI 269), 4 lines | Cooke, no. 75 | CIS II plate, Commons |

## Sources and rights

- G. A. Cooke, *A Text-Book of North-Semitic Inscriptions* (Oxford 1903), archive.org `textbookofnorths00cook`. Public domain.
- C. C. Torrey, JAOS 35 (1915-17) 353-369 and JAOS 45 (1925). Public domain.
- M. Lidzbarski, *Ephemeris* III, part 4 (1912) 222-223, archive.org `32882013556066-ephemerisfursem`. Public domain.
- W. F. Albright, JAOS 67 (1947) 153-160. The Online Books Page first-period list states for the JAOS "no issue renewals found in CCE or
  CPRS; no contribution renewals found in CCE or CPRS" (read 2026-12-24). Public domain in the United States on that record.
- Corpus Inscriptionum Semiticarum plates: archive.org `corpusinscriptio11acad` (n15-n16) and `corpusinscriptio21acad_0` (n27-n28).
- Licence and photographer of every Commons image are in `photos/commons_metadata.json` and in each entry's verification block.

## Mapping

Every edition used prints the text line for line with the stone. Rows of letters were counted on the photograph, and each section was tied
to its close view by that count and by letters named in the section note. The English is divided at the line numbers the translator prints.
Hebrew square letters are the editor's; the Latin line is made from them letter for letter by the importer.

## Checked by eye

- All 45 images opened.
- Ahiram line 1 was followed on the 1936 photograph; the draft had left it out for want of a photograph.
- Rows counted on every close view: Yehimilk 7, Shipitbaal 5, Kilamuwa 8 + 8, Zakkur 7 + 10, Bar-Rakib 11 + 9, Nerab 8 + 6 and 5 + 5,
  Tabnit 8, Eshmunazar 22, Yehawmilk 4 + 5 + 6, Tema lines 9 to 23 and b, Carpentras 4.
- Kilamuwa, Yehimilk and Shipitbaal were transcribed from enlarged page images; Torrey's Kilamuwa English was compared word by word with the page.

## Gaps

- **Zakkur, second fragment** (28 lines on the side): the open photographs show the front only.
- **Elibaal on the bust of Osorkon I** (KAI 6, Louvre AO 9502): text and English exist (Albright 1947), and open photographs too, but the
  letters run round the cartouche and over the broken edge and the three lines could not be followed on the two photographs opened.
- **Abibaal** (KAI 5): mostly restored; no open photograph with readable letters was looked for beyond the first search.
- **Hadad statue, Panamuwa statue (KAI 214, 215), Marseille tariff (KAI 69)**: photographs are in the source folder, but the texts were not
  transcribed or mapped. Not built.

## Uncertain

- The Yehimilk photograph is stated CC BY-SA 4.0 by its uploader on Commons, but is credited there to a journal article on JSTOR
  (Revue biblique, 1930). The licence is recorded as stated; the original photographer is not named.
- Shipitbaal: Albright dates it to the end of the tenth century, the exhibition label to the ninth. Glass reflections cross lines 4 and 5.
- Yehawmilk, lines 13 to 15, and Tema, lines 1 to 8, are so worn that hardly any letter can be confirmed. The Tema rows there were placed by
  counting up from line 12.
- Kilamuwa: Torrey prints no text. His English differs from Lidzbarski's text in lines 4 and 6; the entry's notes say so.
- Yehimilk, line 6: Albright's article prints גכל for גבל. Kept as printed, with a note.

## Checks

```
python3 scripts/check_collection.py phoenician-aramaic-inscriptions
phoenician-aramaic-inscriptions: 13 entries, 38 sections, 0 hard failures, 0 warnings

python3 scripts/audit_three_parts.py --only phoenician-aramaic-inscriptions
HARD FAILURES 0   warnings 1   sections whose note admits a missing part 0
```

The one warning (`eng_lowstop`, few common English words) is Tema lines 9 to 11: a short passage, mostly names. It is English.

## Proposed atlas block

`byblos` is already a place. The `sites` rows are for the find-spots; the Carpentras stele (Egypt, find-spot unknown) has none.

```json
"collections": {
  "phoenician-aramaic-inscriptions": {
    "region": "levant",
    "place": "byblos",
    "note": "Four of the thirteen inscriptions were set up at Byblos; the others come from Sidon, Sam'al, Nerab, Tell Afis, Tema and Egypt",
    "composed": [-1000, -300],
    "copy": [-1000, -300],
    "medium": "stone",
    "cover": "phoenician-aramaic-inscriptions/kilamuwa-orthostat.jpg",
    "fit": "cover",
    "focus": [0.45, 0.3]
  }
},
"sites": {
  "phoenician-aramaic-inscriptions": [
    ["verified-phoenician-aramaic-inscriptions-ahiram-byblos", "Byblos", 34.119, 35.646],
    ["verified-phoenician-aramaic-inscriptions-kilamuwa-samal", "Sam'al (Zincirli)", 37.103, 36.679],
    ["verified-phoenician-aramaic-inscriptions-zakkur-hamath", "Tell Afis", 35.985, 36.799],
    ["verified-phoenician-aramaic-inscriptions-nerab-sin-zer-ibni", "Nerab (Al-Nayrab)", 36.17, 37.23],
    ["verified-phoenician-aramaic-inscriptions-eshmunazar-sidon", "Sidon", 33.56, 35.37],
    ["verified-phoenician-aramaic-inscriptions-tema-stele", "Tema (Tayma)", 27.63, 38.54]
  ]
}
```
