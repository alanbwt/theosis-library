# abercius-inscription: Epitaph of Abercius, the fragment of the stone (verses 7-15)

Built by `scripts/import_abercius-inscription.py` (re-runnable; `--force` downloads the image again).
Shelf: Early Christian. Language code `grc`.

## Contents

One entry, `verified-abercius-inscription-epitaph`, one section, one image file.

| Section | Stone lines | Verses of the epitaph | Image |
|---|---|---|---|
| fragment | 1-18 | 7-15 (of 22) | abercius-inscription/abercius-stone.jpg |

Partial by design: only the verses that are on the stone are published.

## Sources

- **Photograph**: Wikimedia Commons, `File:Cippo di Abercio, fine II - inizi III sec. -FG5.jpg`, by Fabrizio Garrisi,
  CC BY-SA 4.0, 3620 x 3619 px, scaled to 2,000 px. It shows the inscribed face of the stone in the Museo Pio
  Cristiano (Vatican Museums): two pieces of a marble altar, one set above the other. A wider view by the same
  photographer (`...-FG3.jpg`) shows the stone on its pedestal, whose Latin inscription names the fragment, Abercius
  of Hieropolis and the gift of Sultan Abdul Hamid to Leo XIII in 1892; that is how the object was identified.
- **Greek (letters on the stone)**: J. B. Lightfoot, The Apostolic Fathers, Part II, vol. 1 (2nd ed. 1889), p. 495,
  "The letters of the fragment are as follows", 18 lines from W. M. Ramsay's copy (Internet Archive
  `apostolicfathep2v1clemuoft`, leaf n524). File `data/sources/abercius-inscription/stone.txt`.
- **Restored verses** (`edition_text`): Lightfoot's text of the whole epitaph, p. 496 (leaf n525), verses 7-15 only.
  File `lightfoot-text.txt`.
- **English**: Lightfoot's translation, pp. 496-497 (leaves n525-n526), the sentences for verses 7-15.
  File `lightfoot-en.txt`. Public domain (Lightfoot died 1889).

All three were typed by hand from the page images and proofread on enlarged crops.

## Mapping method

One photograph, one section. Each of the 18 lines Lightfoot prints was followed on the photograph; 15 are plainly
legible and are listed in the `scan_note`. Lines 11 and 12 are worn down to traces along the break between the two
pieces (Lightfoot: "partially erased"), and line 18 shows only the tops of letters at the lower edge. Lightfoot
states that the fragment carries verses 7-15; two stone lines make one verse.

## Rendering

- `original_text`: capitals without word division, as Lightfoot prints the fragment; `[ ]` letters only partly
  legible (his note), and a gap in line 2.
- `edition_text` (label "Restored verses · Lightfoot 1889"): verses 7-15 numbered by verse, with Lightfoot's rounded
  sigma (ϲ) kept from his uncial type.
- `text`: one paragraph, `<sup>7-15</sup>`.

## Gaps and notes

- **Verses 1-6 and 16-22 are not published.** They survive only in the medieval Life of Abercius (medieval
  manuscripts, none photographed here), not on the stone. Rule 11.
- **The right half of every stone line is not on the stone** (it is broken at the right). The restored verses and
  the English give those halves from the Life. By letter count about 185 of roughly 315 letters of verses 7-15 are
  on the stone. Said in the `scan_note` and the introduction (rules 7 and 12).
- Lightfoot's English is cut out of his continuous translation: it starts at "He also sent me to royal Rome" and
  stops at the comma after "to eat always". Nothing was reworded.
- Lightfoot's readings are those of 1889 (for example `βασίληαν` in verse 7); later editions read a few words
  differently. No public-domain English follows the later text.
- Not used: `File:Ricostruzione moderna del Cippo di Abercio -FG.jpg` (the modern reconstruction beside the stone)
  and the cast in the Museo della Civiltà Romana (`File:XV01 - Roma, Museo civiltà romana - Iscrizione di
  Abercio...`): neither is the ancient object.
- The museum inventory number is not given in the entry: it could be read only in part on the museum label in the
  wider photograph.

## Checks (2026-12-24)

- `python3 scripts/check_collection.py abercius-inscription`: 1 entries, 1 sections, 0 hard failures, 0 warnings.
- `python3 scripts/audit_three_parts.py --only abercius-inscription`: HARD FAILURES 0, warnings 0.

## Proposed atlas block (for the integrator)

New place (Hieropolis of the Phrygian Pentapolis, modern Koçhisar near Sandıklı; the coordinates are those of the
Sandıklı district and should be checked before use):

```json
"hieropolis-phrygia": {"name": "Hieropolis (Phrygia)", "lat": 38.5, "lon": 30.3}
```

Collection:

```json
"abercius-inscription": {
  "region": "greece",
  "place": "hieropolis-phrygia",
  "note": "Abercius set up his tomb at Hieropolis in Phrygia; Ramsay published the fragment from the hot springs there in 1883",
  "composed": [170, 216],
  "copy": [170, 216],
  "medium": "stone",
  "cover": "abercius-inscription/abercius-stone.jpg",
  "fit": "contain"
}
```
