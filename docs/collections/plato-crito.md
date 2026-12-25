# Plato, Crito (Clarke Plato)

Key `plato-crito`, prefix `verified-plato-crito-`, shelf Greece, language code `grc`. Importer: `scripts/import_plato-crito.py`
(shared engine: `scripts/import_plato_clarke_common.py`). Built 2026-12-24.

## Contents

- The complete Crito, Stephanus 43a-54e: **12 entries** (one per Stephanus page),
  **59 sections** (one per Stephanus subsection), 4,270 Greek words and 5,722 English words.
- Manuscript pages: 12 (Clarke 39 fol. 20v-26r). Image files in `site/assets/scans/plato-crito/`: **12**
  (8.8 MB, each about 1,502 x 2,000 px, JPEG quality 82).
- Every section has all three parts. 48 sections stand on one page; 11 run over a page turn and show both pages.

| Entry | Sections | Folios | Heading |
|---|---|---|---|
| `verified-plato-crito-43` | 43a-43d | 20v | Crito comes to the prison before dawn and finds Socrates asleep; the ship from Delos is near |
| `verified-plato-crito-44` | 44a-44e | 20v-21r | The dream of the woman in white; Crito begs him to escape and fears what people will say |
| `verified-plato-crito-45` | 45a-45e | 21r-21v | The money is ready and friends abroad will receive him; Crito charges him with deserting his sons |
| `verified-plato-crito-46` | 46a-46e | 21v-22r | Crito's last appeal; Socrates will follow only the argument that seems best to him, as always |
| `verified-plato-crito-47` | 47a-47e | 22r-22v | Not every opinion counts, only that of the one who knows: the trainer and the body |
| `verified-plato-crito-48` | 48a-48e | 22v-23r | Not life but a good life is to be valued; the only question is whether escape is just |
| `verified-plato-crito-49` | 49a-49e | 23r-23v | One must never do wrong, not even in return for wrong; just agreements must be kept |
| `verified-plato-crito-50` | 50a-50e | 23v-24r | The Laws of Athens ask whether he means to destroy them; they gave him birth and upbringing |
| `verified-plato-crito-51` | 51a-51e | 24r-24v | Country is to be honoured above father and mother: persuade it or obey; whoever stays has agreed |
| `verified-plato-crito-52` | 52a-52e | 24v-25r | Socrates above all agreed to the Laws: he hardly ever left Athens and chose death before exile |
| `verified-plato-crito-53` | 53a-53e | 25r-25v | What escape would bring: danger to his friends and a life of shame in another city |
| `verified-plato-crito-54` | 54a-54e | 25v-26r | His children and the judges in Hades; Socrates hears the Laws as Corybants hear flutes |

## Sources

1. **Photograph**: Oxford, Bodleian Library, MS. E. D. Clarke 39 (the Clarke Plato, Plato B), parchment, copied in 895
   by John the Calligrapher for Arethas of Patrae. Digital Bodleian, IIIF manifest
   https://iiif.bodleian.ox.ac.uk/iiif/manifest/f57d074b-cff1-4172-8236-797c7b8f0403.json ; object page https://digital.bodleian.ox.ac.uk/objects/f57d074b-cff1-4172-8236-797c7b8f0403/ .
   Terms: CC BY-NC 4.0 (https://digital.bodleian.ox.ac.uk/terms/). One JPEG per page, fetched as
   `<image service>/full/!2000,2000/0/default.jpg` and saved at quality 82. User-Agent
   `TheosisLibrary/1.0 (non-commercial research)`, 1.2 s between requests, manifest cached in
   `data/sources/plato-crito/iiif/`.
2. **Greek**: John Burnet, *Platonis Opera* I (Oxford, 1900; Perseus digitises the 1905 printing), Perseus
   canonical-greekLit `tlg0059.tlg003.perseus-grc2` (CC BY-SA 4.0), cached in `data/sources/plato-crito/`.
   Burnet's deletions are shown in [ ], his additions in < >.
3. **English**: Harold North Fowler, *Plato I: Euthyphro, Apology, Crito, Phaedo, Phaedrus* (Loeb Classical Library, 1914),
   Perseus `tlg0059.tlg003.perseus-eng2`. First published 1914, so public domain in the United States; Perseus
   digital text CC BY-SA 4.0. Footnotes are not reproduced.

## Mapping method

Own visual check on the images, no interpolation by length.

- Every page of the dialogue was downloaded at 3,400 px page height. The top two and bottom two lines of each page
  were cropped and enlarged, and the words of the first and last line were read on the image and found in Burnet's
  text. The importer's `PAGES` table holds those words for every page, in Burnet's spelling; a word divided between
  two pages has the part on the neighbouring page in ( ).
- `build()` locates each opening and closing in the letters of Burnet's text and stops unless the close of every page
  is followed at once (0 letters between) by the opening of the next, the first page opens at the first letter of the
  dialogue and the last page closes at its last letter. So every letter of the dialogue is assigned to a page.
- A section is linked to each page whose span of letters overlaps it: one page, or two where the page turn falls inside
  the section. Each section's `scan_note` quotes the words read on its page or pages and links the page in the
  Digital Bodleian viewer.
- Text conservation was checked after the build: the words of all sections, joined, are the same sequence as the
  words of the Perseus file, in Greek and in English.

Pages and the sections on them:

    20v 43a-44b | 21r 44b-45b | 21v 45b-46b | 22r 46b-47b | 22v 47b-48b | 23r 48b-49c
    23v 49c-50c | 24r 50c-51b | 24v 51b-52b | 25r 52b-53b | 25v 53b-54b | 26r 54b-54e

## Gaps and notes

- No gap in the text: all 59 Stephanus sections 43a-54e are present in Greek and English and linked to
  the manuscript page or pages that carry them.
- The Greek is Burnet's critical text, not a transcription of the manuscript. Spelling, accents and some readings of
  the copyist differ. Only the first and last lines of each page were read; the body of each page was not collated.
- Readings that differ from Burnet, seen at page ends: fol. 21v last line, οὐ μόνον νῦν where Burnet prints οὐ νῦν πρῶτον (46b); fol. 24v last line, the words ὅτι μὴ ἅπαξ εἰς Ἰσθμόν (52b) are not in the line but added in a small hand in the margin below it. Both are recorded in the scan notes of the sections on those pages.
- The Crito ends on line 22 of fol. 26r; the same page holds the title and first six lines of the Phaedo, so plato-crito and plato-phaedo each hold their own copy of fol. 26r.
- Speaker labels are shown once per speech; Perseus repeats a label where it splits a speech at a Stephanus page, and
  those repeats are dropped. Quotation marks stand where Perseus marks quoted speech. Fowler's section breaks can
  fall a few words from Burnet's because English word order differs; they are Perseus' positions and are not moved.
- Scholia and marginal notes on the pages are not transcribed.
- The photographs show the whole opening as Digital Bodleian serves it: the page, a strip of the facing page and a
  ruler. They are not cropped.

## Checks

Run on 2026-12-24 after the last build:

- `python3 scripts/check_collection.py plato-crito`: `plato-crito: 12 entries, 59 sections, 0 hard failures, 1 warnings`.
  Warning: `verified-plato-crito-43`, all 4 sections point at one image (`plato-crito/clarke39-f20v.jpg`). That is correct: the whole
  Stephanus page stands on that one manuscript page.
- `python3 scripts/audit_three_parts.py --only plato-crito`: `HARD FAILURES 0   warnings 0   sections whose note admits a missing part 0`.
- Every published image was compared with the 3,400 px copy on which its first and last lines were read (same page in
  every case).

## Atlas block proposed for the integrator

`athens` already exists in `data/atlas.json` places.

```json
"plato-crito": {"region": "greece", "place": "athens", "note": "Set in the prison of Athens in 399 BCE; Plato wrote there",
    "composed": [-399, -390], "copy": [895, 895], "medium": "codex",
    "cover": "plato-crito/clarke39-f20v.jpg", "fit": "cover", "focus": [0.45, 0.35]}
```
