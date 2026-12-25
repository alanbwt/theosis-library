# aeneid-mediceus: Virgil, Aeneid 1, 2, 4 and 6 on the Codex Mediceus

Importer: `scripts/import_aeneid-mediceus.py` (re-runnable, works offline). Sources: `data/sources/virgil-aeneid/`.
Scans: `site/assets/scans/aeneid-mediceus/` (111 files, 50 MB). Author id `virgil` (already in `data/authors.json`).

New collection, not more rows in `virgil`: that one shows two short passages on Vatican manuscripts, and
`import_virgil.py` deletes any published file starting `verified-virgil-` that it did not write. The key and prefix here
avoid that. Aeneid 6.724-751 appears in both, on different manuscripts; the Book 6 introduction and the 724-751 note say so.

## Contents
| order | entry | sections | lines shown | pages |
|---|---|---|---|---|
| 1 | `verified-aeneid-mediceus-book-1` | 39 | 1-756 | 48r-61r |
| 2 | `verified-aeneid-mediceus-book-2` | 35 | 1-566, 589-804 | 61v-74v |
| 3 | `verified-aeneid-mediceus-book-4` | 30 | 1-272, 274-527, 529-705 | 87v-99v |
| 4 | `verified-aeneid-mediceus-book-6` | 41 | 1-241, 243-901 | 116r-131v |

## Sources
- Scans: Florence, BML, Plut. 39.1, Teca digitale (CONTENTdm IIIF), manifest
  `https://cdm21059.contentdm.oclc.org/iiif/plutei:669574/manifest.json`; access "Pubblico", no reuse licence stated.
  The 116 photographs were already on disk. On 2026-12-24 the host answered a request for robots.txt with a bot check, so its
  robots.txt has not been read and nothing was downloaded from it for this build.
- Latin: Greenough, Perseus `phi0690.phi003.perseus-lat2` (CC BY-SA 4.0; edition public domain).
- English: Theodore C. Williams, Perseus `phi0690.phi003.perseus-eng2` (CC BY-SA 4.0), header: Houghton Mifflin, 1910.
  Compared word by word with the OCR of the first printing (archive.org `neidofvirgil00virg_0`: copyright 1908, published
  November 1908); 98 to 99 percent of the words agree as they stand and nearly all the rest are OCR errors. Scanning slips
  in Perseus are corrected from that printing (`PRINTED`, capital I for l, zero for O).
  Some wordings differ between the printings and the Perseus text is kept: e.g. 1.262 while / erst, 1.392 dress / dight,
  1.487 empty / fair glozing, 1.744 land / glebe, 1.850 thy due reward / thy guerdon due, 4.239, 4.244, 4.389 reward / guerdon,
  6.802-803. The 1910 printing itself was not seen.

## Mapping
First two and last two written lines of all 111 pages used were read on the photographs and found in the Latin. The written
lines of every page were counted by a row detector on the image (29 to a full page) and compared with the line numbers; the
importer stops if they disagree. Every page where they did not simply agree was then read in full or at the place concerned:
- skipped by the copyist, added on the same page: 1.170 (50v, foot), 2.8 (61v, between lines), 2.76 (62v, foot, red),
  2.418 (68v, foot, very faint), 2.644 (72r, foot);
- 1.588 written twice, one copy erased (58r); 1.169 stands before 1.168 with correction letters (50v);
- not in the manuscript, left out of both columns with the same marker: 2.567-588 (71r), 6.242 (120r);
- not in the column, and the line added at the foot cannot be read: 4.273 (92r), 4.528 (96v), also left out.
The middle lines of the other pages were counted, not read one by one.

Section breaks are Perseus' paragraph breaks in the English, which carry Latin line numbers; all were checked by reading the
two texts side by side, one was moved (2.453), and 13 long paragraphs were divided.

## Gaps
Books 3, 5 and 7-12 are not built: no photographs of them are on disk beyond single boundary pages, and they need about 230 more
images against the limit of 120 per collection. The manuscript has them.

## Proposed atlas block
```json
"aeneid-mediceus": {"region": "rome", "place": "rome", "note": "Virgil's poem on the founding of the Roman people; the copy shown is kept in Florence",
  "composed": [-29, -19], "copy": [401, 500], "medium": "codex",
  "cover": "aeneid-mediceus/plut39-1-f48r.jpg", "fit": "cover", "focus": [0.45, 0.45]}
```
