# Plato, Euthyphro (Clarke Plato)

Key `plato-euthyphro`, prefix `verified-plato-euthyphro-`, shelf Greece, language code `grc`. Importer: `scripts/import_plato-euthyphro.py`
(shared engine: `scripts/import_plato_clarke_common.py`). Built 2026-12-24.

## Contents

- The complete Euthyphro, Stephanus 2a-16a: **15 entries** (one per Stephanus page),
  **70 sections** (one per Stephanus subsection), 5,402 Greek words and 7,011 English words.
- Manuscript pages: 14 (Clarke 39 fol. 1r-7v). Image files in `site/assets/scans/plato-euthyphro/`: **14**
  (10.4 MB, each about 1,502 x 2,000 px, JPEG quality 82).
- Every section has all three parts. 57 sections stand on one page; 13 run over a page turn and show both pages.

| Entry | Sections | Folios | Heading |
|---|---|---|---|
| `verified-plato-euthyphro-2` | 2a-2d | 1r | Euthyphro meets Socrates at the King's Porch; Meletus has indicted him |
| `verified-plato-euthyphro-3` | 3a-3e | 1r-1v | The charge of making new gods; Euthyphro too is laughed at for his prophecies |
| `verified-plato-euthyphro-4` | 4a-4e | 1v-2r | Euthyphro is prosecuting his own father for the death of a hired man |
| `verified-plato-euthyphro-5` | 5a-5e | 2r-2v | Socrates asks to become his pupil: what is the holy? First answer: what I am doing now |
| `verified-plato-euthyphro-6` | 6a-6e | 2v-3r | The quarrels of the gods in the old stories; Socrates wants the one form that makes holy things holy |
| `verified-plato-euthyphro-7` | 7a-7e | 3r-3v | Second answer: what is dear to the gods; but the gods disagree about the just and the unjust |
| `verified-plato-euthyphro-8` | 8a-8e | 3v-4r | The same things would be holy and unholy; no one denies that the wrongdoer must pay |
| `verified-plato-euthyphro-9` | 9a-9e | 4r-4v | What proof that all the gods approve the prosecution? The amended answer: what all the gods love |
| `verified-plato-euthyphro-10` | 10a-10e | 4v-5r | Is the holy loved because it is holy, or holy because it is loved? |
| `verified-plato-euthyphro-11` | 11a-11e | 5r-5v | The god-loved and the holy are not the same; the arguments walk off like the statues of Daedalus |
| `verified-plato-euthyphro-12` | 12a-12e | 5v-6r | Is all that is just holy? Fear and reverence; holiness as a part of justice |
| `verified-plato-euthyphro-13` | 13a-13e | 6r-6v | Holiness as care of the gods: what kind of care, and what does this service produce? |
| `verified-plato-euthyphro-14` | 14a-14e | 6v-7r | Holiness as a knowledge of sacrifice and prayer: asking from the gods and giving to them |
| `verified-plato-euthyphro-15` | 15a-15e | 7r-7v | A trade between gods and men; the argument has come round to what is dear to the gods; Euthyphro must go |
| `verified-plato-euthyphro-16` | 16a | 7v | Socrates' last words: his hope of learning what is holy is gone |

## Sources

1. **Photograph**: Oxford, Bodleian Library, MS. E. D. Clarke 39 (the Clarke Plato, Plato B), parchment, copied in 895
   by John the Calligrapher for Arethas of Patrae. Digital Bodleian, IIIF manifest
   https://iiif.bodleian.ox.ac.uk/iiif/manifest/f57d074b-cff1-4172-8236-797c7b8f0403.json ; object page https://digital.bodleian.ox.ac.uk/objects/f57d074b-cff1-4172-8236-797c7b8f0403/ .
   Terms: CC BY-NC 4.0 (https://digital.bodleian.ox.ac.uk/terms/). One JPEG per page, fetched as
   `<image service>/full/!2000,2000/0/default.jpg` and saved at quality 82. User-Agent
   `TheosisLibrary/1.0 (non-commercial research)`, 1.2 s between requests, manifest cached in
   `data/sources/plato-euthyphro/iiif/`.
2. **Greek**: John Burnet, *Platonis Opera* I (Oxford, 1900; Perseus digitises the 1905 printing), Perseus
   canonical-greekLit `tlg0059.tlg001.perseus-grc1` (CC BY-SA 4.0), cached in `data/sources/plato-euthyphro/`.
   Burnet's deletions are shown in [ ], his additions in < >.
3. **English**: Harold North Fowler, *Plato I: Euthyphro, Apology, Crito, Phaedo, Phaedrus* (Loeb Classical Library, 1914),
   Perseus `tlg0059.tlg001.perseus-eng2`. First published 1914, so public domain in the United States; Perseus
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

    1r 2a-3b | 1v 3b-4b | 2r 4b-5b | 2v 5b-6b | 3r 6b-7b | 3v 7b-8b
    4r 8b-9b | 4v 9b-10b | 5r 10b-11b | 5v 11b-12b | 6r 12b-13b | 6v 13b-14b
    7r 14b-15b | 7v 15b-16a

## Gaps and notes

- No gap in the text: all 70 Stephanus sections 2a-16a are present in Greek and English and linked to
  the manuscript page or pages that carry them.
- The Greek is Burnet's critical text, not a transcription of the manuscript. Spelling, accents and some readings of
  the copyist differ. Only the first and last lines of each page were read; the body of each page was not collated.
- Greek source: Perseus has no perseus-grc2 file for the Euthyphro; the importer uses tlg0059.tlg001.perseus-grc1 (Burnet, same edition). That file has a stray letter γ after the last word of nine speeches (in 7b, 7e, 9d, 10b, 10d, 10e, 14a, 15a, 15b), which is not in Burnet's printed text. The importer drops those nine letters in memory (SOURCE_FIXES) and says so in each entry's notes. Nothing else in the source is changed.
- The first leaves of the manuscript are worn: fol. 2r, 2v and 3r have damaged and repaired patches at the top or foot, and on fol. 4v, 5r, 6v and 7r a later hand has gone over faded lines. The first and last lines could still be read on every page; each case is recorded in the scan notes.
- Fol. 5v (12a-b): the copyist jumped from the first ἔνθα καὶ αἰδώς to πολλοὶ γάρ; the missing words are added in the margin. Recorded in the scan notes.
- Pinakes gives fol. 1-8 for the Euthyphro. On the images it ends on fol. 7v (the lower third of the page is blank); 8r opens with the title of the Apology.
- Speaker labels are shown once per speech; Perseus repeats a label where it splits a speech at a Stephanus page, and
  those repeats are dropped. Quotation marks stand where Perseus marks quoted speech. Fowler's section breaks can
  fall a few words from Burnet's because English word order differs; they are Perseus' positions and are not moved.
- Scholia and marginal notes on the pages are not transcribed.
- The photographs show the whole opening as Digital Bodleian serves it: the page, a strip of the facing page and a
  ruler. They are not cropped.

## Checks

Run on 2026-12-24 after the last build:

- `python3 scripts/check_collection.py plato-euthyphro`: `plato-euthyphro: 15 entries, 70 sections, 0 hard failures, 1 warnings`.
  Warning: `verified-plato-euthyphro-2`, all 4 sections point at one image (`plato-euthyphro/clarke39-f1r.jpg`). That is correct: the whole
  Stephanus page stands on that one manuscript page.
- `python3 scripts/audit_three_parts.py --only plato-euthyphro`: `HARD FAILURES 0   warnings 0   sections whose note admits a missing part 0`.
- Every published image was compared with the 3,400 px copy on which its first and last lines were read (same page in
  every case).

## Atlas block proposed for the integrator

`athens` already exists in `data/atlas.json` places.

```json
"plato-euthyphro": {"region": "greece", "place": "athens", "note": "Set at the King's Porch in the Agora of Athens; Plato wrote there",
    "composed": [-399, -390], "copy": [895, 895], "medium": "codex",
    "cover": "plato-euthyphro/clarke39-f1r.jpg", "fit": "cover", "focus": [0.45, 0.35]}
```
