# Bacchylides, odes on the London papyrus (`bacchylides`)

Built 2026-12-24. Shelf: Greece. Importer: `scripts/import_bacchylides.py` (re-runnable; image downloads are cached under `data/sources/bacchylides/iiif/`).

## What is in it

6 entries, 21 sections, 21 image files. One section is one column of the papyrus, or the part of a column that holds the poem.

| Entry | Poem | Columns | Verses |
|---|---|---|---|
| `verified-bacchylides-ode-2` | Ode 2, for Argeius of Ceos | 2 (middle) | 1-14 |
| `verified-bacchylides-ode-3` | Ode 3, for Hieron, 468 BCE | 2 (foot) to 5 (top) | 1-98 |
| `verified-bacchylides-ode-5` | Ode 5, for Hieron, 476 BCE | 6 (lower) to 12 (top) | 1-200 |
| `verified-bacchylides-ode-6` | Ode 6, for Lachon of Ceos | 12 (lower) | 1-16 |
| `verified-bacchylides-ode-17` | Ode 17, Theseus and Minos | 32 (foot) to 36 (top) | 1-132 |
| `verified-bacchylides-ode-18` | Ode 18, Aegeus and the chorus | 36 (lower) to 38 (top) | 1-60 |

Each of the six poems is complete, as far as the papyrus keeps it.

## The three parts

**Photograph.** British Library, Papyrus 733, the Library's own colour photographs, taken from its open IIIF image service. Manifest: `https://bl.digirati.io/iiif/ark:/81055/vdc_100059353531.0x000001` (saved in `data/sources/bacchylides/`), which states "Usage terms: Public Domain". Catalogue record: `https://searcharchives.bl.uk/catalog/040-002105120`. The roll is mounted in four frames; each picture is one column cut from its frame, long side at most 2,000 px, quality 82.

**Greek.** R. C. Jebb, *Bacchylides: The Poems and Fragments* (Cambridge, 1905), digital text of the Perseus Digital Library (tlg0199.tlg001 and tlg002, `perseus-grc2`, CC BY-SA 4.0). Places where the digital file departs from the printed page are set back to the print (`G_FIXES` in the importer). The largest is 3.41-43: the print gives Jebb's restoration of the lost beginnings inside a bracket, the file has only signs for the metre.

**English.** Jebb's prose translation, printed facing his Greek in the same volume (1905, public domain), transcribed from the scan at archive.org (`bacchylidespoems00bacciala`); the slips of the OCR are corrected in `FIXES`.

## Words the papyrus has lost

Jebb brackets restored letters in the Greek, but in the English he brackets only a few passages. So that no word stands in plain English that the papyrus does not carry:

- Every Greek word of which fewer than half the letters survive is found by the importer from the brackets (`lost_words`). The English that renders it is set in square brackets (`E_MARKS`). The build stops if a verse with a lost word is not dealt with.
- Words Jebb adds in angle brackets have angle brackets in the English too (for example ‘with ivory hilt’, 18.48).
- Ten words that Jebb prints without a bracket are gone, or all but gone, from the photograph: 3.38 and 3.39 ποῦ, 3.62 Πυθώ, 5.54 τις, 5.187 χρή, 17.10 αἰνά, 17.11 οὐκέτι, 17.23 θυμόν, 17.28 σύ, 17.66 μεδέων. This library sets the bracket in both columns (`PHOTO_LOST`).
- No word of Jebb's is changed, only brackets are added. The note under each picture lists the words and says which English brackets are Jebb's own (two places in Ode 3).

Letters lost inside a word of which at least half survives are bracketed only where Jebb brackets them. Jebb's corrections of the scribe are not marked in the text; the larger ones (changed word order at 17.62-63, 17.100-101, 17.109-110 and 18.52-53) are named in the notes.

## How the columns were mapped

Jebb prints the papyrus column numbers beside the Greek and the Perseus file carries them. The importer checks that every section begins at the verse he marks. All 21 pictures were then compared with the Greek by eye, first and last lines included; the worn columns (3, 4, 5, 6, 7, 10, 11, 33, 34, 35) at enlarged scale. What was read is in each section's note. The brackets in the Greek were compared with the page images of Jebb's edition for all six poems.

The English is cut at the phrase nearest each column break. Where Jebb's word order differs from the Greek, a few words belong to the neighbouring column, and the note says so.

## Gaps and why

- The roll holds fourteen victory odes and six dithyrambs. Six poems are built. The other fourteen are left for a later round: each needs Jebb's English read against the page images and cut by hand at every column break.
- Ode 4 is left out on purpose: verses 7 to 12 are broken, and Jebb's English there renders a conjecture and not the Greek he prints (rule 12).

## Open questions

- Which words count as gone where the surface is worn and traces of ink remain is a judgement made on the Library's photograph. Worn but traceable words (for example φύλαξʼ in 3.29) are left as Jebb prints them.

## Checks

- `python3 scripts/check_collection.py bacchylides`: `bacchylides: 6 entries, 21 sections, 0 hard failures, 0 warnings`
- `python3 scripts/audit_three_parts.py --only bacchylides`: `HARD FAILURES 0   warnings 0   sections whose note admits a missing part 0`

## Proposed atlas block (for the integrator)

`ceos` is a new place: Iulis on Ceos (modern Ioulida, Kea), the poet's home town.

```json
"places": {
  "ceos": {"name": "Iulis, Ceos (Kea)", "lat": 37.639, "lon": 24.342}
},
"collections": {
  "bacchylides": {
    "region": "greece",
    "place": "ceos",
    "note": "Bacchylides was a native of Iulis on Ceos; the papyrus roll was found in Egypt",
    "composed": [-485, -450],
    "copy": [100, 200],
    "medium": "papyrus",
    "cover": "bacchylides/ode-05-col-08.jpg",
    "fit": "cover",
    "focus": [0.45, 0.2]
  }
}
```
