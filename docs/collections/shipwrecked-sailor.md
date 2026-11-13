# Tale of the Shipwrecked Sailor

Key `shipwrecked-sailor`, importer `scripts/import_shipwrecked_sailor.py`, shelf Egypt.

## Contents

| Entry | Sections | Lines | Photographs |
|---|---|---|---|
| `verified-shipwrecked-sailor-lines-24-50` | 2 (24-36, 37-50) | 24-50 of 189: the voyage, the storm, the wreck, the first day on the island | `phermitage-1115-lines-24-36.jpg`, `phermitage-1115-lines-37-50.jpg` |

Partial: 27 of the 189 lines. Lines 1-23 (the frame story) and 51-189 (the serpent, the return) are not included because no other openly licensed photograph of the papyrus was found.

## Sources

- **Object**: St Petersburg, State Hermitage Museum, papyrus 1115, the only copy of the tale; Middle Egyptian in hieratic, 12th Dynasty (TLA: 1992-1794 BCE; same hand-date as papyrus Prisse), provenance unknown.
- **Photographs**: Wikimedia Commons, `File:Pap_1115_24_36.jpg` and `File:Pap_1115_37_50.jpg` (4160 x 3120 px each), by NeoEuripides (2023), CC BY-SA 4.0; reduced to 2600 px. The photographs were taken through the display glass; reflections cross the lower half but the columns are legible.
- **Egyptian**: Thesaurus Linguae Aegyptiae, "Die Geschichte des Schiffbrüchigen", ed. Peter Dils and Heinz Felber, 2018 data via AED-TEI (commit 462c722e), text `QUFWZTEPLRE4NHKCPAJXGSAOSQ` and its `_hiero.xml`, CC BY-SA 4.0. Transliteration as `original_text`, Unicode hieroglyphs as `edition_text` (words without hieroglyphs shown in italic transliteration). The TEI header contains an unescaped `&`, which the importer escapes before parsing.
- **English**: W. M. Flinders Petrie, *Egyptian Tales, Translated from the Papyri, First Series* (2nd ed., Methuen, 1899), "The Shipwrecked Sailor", Project Gutenberg #7386. Public domain.

## Mapping method

1. Line ranges from the photographer's file titles ("строки 24-36", "lines 37-50"), checked by eye: 13 and 14 vertical columns, read from right to left. In the second photograph the 11th column from the right (line 47, "I found there figs and grapes") begins in red ink.
2. English: Petrie's continuous prose was cut at sentence ends: "I was going to the mines of Pharaoh ... eight cubits high." (lines 23-36) and "As for me, I seized a piece of wood; ... fishes and birds." (lines 36-51). The scan notes state where a sentence runs past the photographed lines: the opening clause begins at the end of line 23 (just right of the first photograph), "As for me, I seized a piece of wood" begins with the last words of line 36, and "and birds" is the start of line 51 (just left of the second photograph). Petrie's first narration is used, not the sailor's retelling to the serpent (lines 89-110).

## Known gaps and caveats

- Petrie's translation is free. He gives 150 cubits and 150 sailors where the TLA reads 120 (lines 26-27); noted in `translator_notes`.
- The TLA labels "30-31" and "40-41" are kept as line labels (words the TLA places between two columns).

## Open questions

- W. Golenischeff, *Les papyrus hiératiques nos. 1115, 1116A et 1116B de l'Ermitage impérial* (1913) has photographic plates of the whole roll (pl. I-VIII) but was not found on an open image service; with it the whole tale could be added.
