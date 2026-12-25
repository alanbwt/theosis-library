# thucydides

**Entries:** 18 entries, 353 sections, 193 page images (`verified-thucydides-*`), group Greece. Thucydides, History of the
Peloponnesian War, on Florence, Laur. Plut. 69.2 (codex C, 10th century).

## Contents
| chapters | entry | folios |
|---|---|---|
| 1.1-11 | The opening; early Greece down to the Trojan War | 2r-6v |
| 1.12-19 | After Troy: colonies, tyrants, navies, Sparta and Athens | 6v-9v |
| 1.20-23 | His method; the greatness and the causes of the war | 9v-12r |
| 1.24-31 | Epidamnus: the quarrel of Corcyra and Corinth | 12r-16v |
| 1.32-43 | The Corcyraeans and the Corinthians speak at Athens | 16v-23r |
| 1.44-55 | The alliance with Corcyra and the battle of Sybota | 23r-28v |
| 1.56-66 | The revolt of Potidaea | 28v-33r |
| 1.67-78 | The congress at Sparta: the Corinthians and the Athenians speak | 33r-41r |
| 1.79-88 | Archidamus and Sthenelaidas; the vote | 41r-45v |
| 1.89-96 | The Fifty Years (1): the walls and the Delian League | 45v-50r |
| 1.97-108 | The Fifty Years (2): from league to empire | 50r-55v |
| 1.109-118 | The Fifty Years (3): Egypt, the Thirty Years' Peace, Samos | 55v-60v |
| 1.119-125 | The allies vote for war | 60v-64r |
| 1.126-138 | Cylon, Pausanias and Themistocles | 64r-73r |
| 1.139-146 | The last embassies and the first speech of Pericles | 73r-78v |
| 2.34-46 | The Funeral Oration of Pericles | 97r-104r |
| 2.47-54 | The plague at Athens | 104r-108v |
| 5.84-116 | The Melian Dialogue and the fall of Melos | 331r-338r |

Book 1 is complete. One section per chapter; where a page turns inside a chapter the chapter is divided between two of
its numbered sections, and the numbered section in which the page turns shows both pages.

## Sources
- Scans: Florence, Biblioteca Medicea Laurenziana, Plut. 69.2, Teca digitale IIIF (record plutei 1364710, access
  "Pubblico"), 2,000 px JPEG. Only the IIIF manifests and images were used. The host's ordinary web pages, its robots.txt
  and its query service answer with a bot check; they were left alone, so its robots.txt has not been read.
- Greek: H. Stuart Jones, Thucydidis Historiae (Oxford), Perseus tlg0003.tlg001.perseus-grc2.
- English: Richard Crawley (1874) in the Everyman/Dent printing, Perseus tlg0003.tlg001.perseus-eng6. The selection was
  compared word by word with the OCR of the Dent book (`data/sources/thucydides/crawley_dent_djvu.txt`). The Perseus file
  respells Crawley in the American way and has slips; the importer restores the printed spelling (`SPELLING`) and twelve
  readings (`PRINTED`, e.g. "strife of faction" 1.23.2, "Proteas" 1.45.2, "unfaltering" 2.43.1). "in Pamphylia" (1.100.1)
  is in Perseus but not in Dent; it is kept because the Greek has it, and the note says so.

## Mapping
The words at the head and foot of every page were read on the photograph (`data/sources/thucydides/page_map.json`) and
found in the Greek by the importer, which stops unless each page begins where the one before ends. Exceptions entered by
hand: 40r (the manuscript has ἔχουσιν ἀρχήν, the edition ἀρχὴν ἔχουσι) and 64v/65r (πολλοί for πολλά). The line in which
each of the three runs begins and ends was read on the image.

87 of the 193 pages were read through against the edition: 2r-12r (1.1-23), 97r-108v, 331r-338r, and 27 other pages of
Book 1, mostly those whose count of the edition's letters stood highest above their neighbours. The other 106 pages, all
in Book 1 after chapter 23, were read at head and foot only. Each entry says how many of its pages were read through.

## Words the page lacks (rule 21; all in the importer, `ABSENT` and `SMALL`, and in the scan notes)
- Taken out of both columns: πρὸς ἑκατέρους 1.1.1; Ζευξιδάμου 2.47.2.
- Replaced by […] in both columns: μείζω 1.9.2; κακοῦ νικώμενοι 2.51.5; ἐς πόλεμον φανερὸν κατέστησαν. στρατοπεδευσάμενοι
  οὖν ἐς τὴν γῆν αὐτῶν 5.84.2-3 (the scribe's eye passed from one τὴν γῆν to the next); μὴ 5.111.5.
- Editor's supplements in angle brackets are left out of the Greek; "three of" (τριῶν) in 1.76.2 is also out of the English.
- Eleven particles and articles are out of the Greek only, since Crawley does not show them.
- On the page but added in the margin by another hand: 1.108.5 (55v), 1.128.3 (66r), 5.115.2 (337v). Kept, and noted.

## Gaps and uncertainties
- Not included: 2.1-33, 2.55 to 5.83, and Books 6-8. The 200-image limit is all but used.
- On the 106 pages read only at head and foot, a missing line should have shown in the letter count, but a missing word or
  short phrase could still be there. The 87 pages read through gave six losses that touch the English.
- The Greek is the edition, not a transcription; variant wordings of the manuscript are not all listed.
- Fol. 2-7 (1.1.1-1.15.1) are in a later cursive hand; the entries concerned say so.
- 1.39.1: δοκεῖν δεῖ is small and smudged at the head of 21r; δεῖ is kept.
- `data/authors.json` has a `thucydides` author with tradition "neoplatonist" and bio "Thucydides"; it is reused here and
  should be corrected by the integrator.

## Proposed atlas block
`athens` is already a place.

```json
"thucydides": {
  "region": "greece",
  "place": "athens",
  "note": "Thucydides of Athens; the war he records was fought between Athens and Sparta",
  "composed": [-431, -400],
  "copy": [901, 1000],
  "medium": "codex",
  "cover": "thucydides/laur-plut-69-2-f078v.jpg",
  "fit": "cover",
  "focus": [0.6, 0.3]
}
```
