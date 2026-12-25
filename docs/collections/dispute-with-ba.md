# dispute-with-ba: Dispute of a Man with his Ba (Berlin P 3024)

Built 2026-12-24 by `scripts/import_dispute_with_ba.py`.

## Contents

| Entry | Lines | Sections | Images |
|---|---|---|---|
| `verified-dispute-with-ba-berlin-3024` | pBerlin P 3024, lines 3-154, with four gaps | 10 (one per plate of Erman 1896) | 16 |

Images are in `site/assets/scans/dispute-with-ba/`: ten plates, and six colour cuts for lines 64-155.

## Sources

- **Plates**: Adolf Erman, *Gespräch eines Lebensmüden mit seiner Seele*, Abhandlungen der Königlichen Preussischen
  Akademie der Wissenschaften zu Berlin 1896, Tafel 1-10, photographs of the papyrus. archive.org
  `abhandlungenderk1896deut`, leaves 345, 347 ... 363. Public domain. Printed sideways; turned upright here.
- **Colour photographs**: Staatliche Museen zu Berlin, photo Sandra Steiß, digital assets 2647565, 2675787 (frame D)
  and 2675788 (frame E); record https://smb.museum-digital.de/object/6192, CC BY-NC-SA.
- **Egyptian**: Thesaurus Linguae Aegyptiae, "Der Lebensmüde", edition by Peter Dils, through AED-TEI (commit
  462c722e), file `XZIG534KFVGODK6N7G5RP7SSDE`, CC BY-SA 4.0.
- **English**: Adolf Erman, *The Literature of the Ancient Egyptians*, translated by Aylward M. Blackman (London:
  Methuen, 1927), pp. 86-92; archive.org `literatureofanci0000unse_q0r2`, leaves 134-140. Published 1927, public domain
  in the United States. Typed from the page images and checked word by word against the archive.org OCR (the eight
  words the OCR misreads are listed in the importer).

## Mapping method

- Erman's plates are captioned with their lines (1-16, 17-32, 33-47, 48-63, 64-78, 79-94, 95-110, 111-125, 126-140,
  141-155) and have a number label over every fifth column. All ten were opened. The scans of Tafel 2 and Tafel 10
  are blurred, but captions and labels can be made out.
- The colour photographs have no numbers. They were compared with the plates at both ends and at the cut, and the
  columns counted: 15 + 16, 16 + 15, 15 + 15, that is lines 64-94, 95-125 and 126-155. The foot of line 154 and all of
  line 155 are in red, where the TLA text has the copyist's closing note.
- The six colour cuts were opened after the build. Each overlaps its neighbour a little, so a strip of the next column
  shows at the inner edge.

## Known gaps

The same bracketed marker stands in the Egyptian and the English at each of these places:

- lines 1 to the middle of 3: broken; Erman gives no translation;
- lines 43-51: Erman gives only a summary;
- lines 80-85, the tale of the man and his wife's supper: Erman says he understands still less of it than of the first tale, and gives one sentence of summary;
- the end of 154 and line 155, the copyist's closing note: not translated by Erman.

The fragments of the lost beginning (Papyrus Amherst III, New York) were not looked for beyond the TLA text.
The museum's record for frame C points to an image (2675781) that the server reports as not found; the same stretch is
on asset 2647565. For lines 1-63 there is no colour photograph here, only Erman's plates.

## Open questions

- Inside the lines that are given, Erman prints dashes for some sentences he did not translate (lines 6, 8-9, 14, 17,
  20-21, 27-28, 31-32, 34-35, 37-40, 149-150). The Egyptian of those sentences is kept, the dashes stand in the English,
  and the section notes name the lines.
- Tafel 2 is the only photograph of lines 17-32 and is blurred. A sharper scan of the 1896 volume would be worth having.
- Erman's understanding of the text is that of the 1920s; the TLA reads many lines differently.
- Erman died in 1937 and Blackman in 1956.

## Proposed atlas block

```json
"dispute-with-ba": {"region": "egypt", "place": "thebes",
                    "note": "Said to come from the tombs of Thebes (sale catalogue of the d'Athanasi collection, 1837)",
                    "composed": [-1950, -1800], "copy": [-1853, -1806], "medium": "papyrus",
                    "cover": "dispute-with-ba/p3024-colour-l126-140.jpg", "fit": "cover",
                    "focus": [0.5, 0.5]}
```

`thebes` is already in `places`.
