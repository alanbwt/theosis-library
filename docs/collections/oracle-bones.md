# oracle-bones: Shang oracle bone inscriptions (Cambridge, Hopkins Collection)

- **Status:** partial. 9 entries (one per bone), 10 sections (one per inscription), 9 image files. The brief asked for 20 to 40 bones; the three parts could be met honestly for 9.
- **Photographs:** Cambridge University Library, Hopkins Collection, from the Cambridge Digital Library IIIF image service (`images.lib.cam.ac.uk/iiif/MS-CHI-BONES-CUL-NNNNN-000-00001.jp2`, the obverse). Licence as stated in every record: images CC BY-NC 4.0. Each frame is cut to the bone by the importer (the black cloth and the scale bar are removed). Where the inscription is small on a large or long bone the photograph is cut to the part that holds it, as the spec allows: CUL 4, 180, 269, 271, 360 and 605 are such details, CUL 82, 347 and 375 show the whole face. Long side at most 2,000 px, quality 82, nothing enlarged. The boxes used are in `data/sources/oracle-bones/photos/bone-boxes.json` and `regions.tsv`.
- **Chinese and English:** L. C. Hopkins, "The Archives of an Oracle", Journal of the Royal Asiatic Society 1915, pp. 49-61, sentences 111, 112, 117, 118, 121, 135, 139, 140, 145 and 147, each with his transcription into modern characters and his English. Public domain (1915; Hopkins died 1952). Read from the page images of the Internet Archive scan `in.ernet.dli.2015.70562` (saved in `data/sources/oracle-bones/jras-pages/`), not from the OCR. His romanisation and his notes are left out. Brackets and asterisks in the Chinese are his.
- **Mapping:** Hopkins printed no specimen numbers, so the bones had to be found.
  1. Each sentence was searched in the full-text search of the Academia Sinica lexicon database of pre-Qin inscriptions (`inscription.asdc.sinica.edu.tw`, the catalogue of British collections, Yingcang). That database is all rights reserved and was used as a finding aid only; none of its text is published here beyond single readings quoted in notes.
  2. The Yingcang number was turned into the Cambridge number through the library's finding list (Wayback copy, parsed to `data/sources/oracle-bones/cul-finding-list.json`).
  3. The inscription was read on the photograph and compared column by column with Hopkins's own facsimile of the sentence (plate in JRAS April 1915, `jras-pages/j1915-n316.jpg`). The scan note of every section says where on the bone it stands and what was seen.
  The table is `data/sources/oracle-bones/mapping.tsv`.
- **What the reader should know about the text:** this is a pioneer's reading of 1915, shown as a historical transcription and translation. Hopkins printed 無 for the graph written 亡 and 徙 for a verb of the king's going that later transcriptions read differently. Where the later transcription differs in a way that matters the scan note says so: no. 121 (the tally: the database has 二百五十 and 象 where Hopkins printed 二百十五 and 兔), no. 139 (the sacrifice graph), no. 117 (two graphs for the place name), no. 147 (date and charge listed as separate items).
- **Forged carving:** two of the bones (CUL 271, CUL 360) also carry modern forged carving beside the genuine inscriptions, as the database notes (其餘偽刻). The photographs are cut to the genuine inscriptions and the scan notes say this.

## Gaps

- **Cambridge Digital Library has no translations.** The lead in the brief did not hold: of 693 records only CUL 1 has a transcription and none has English, only a theme word.
- **Topics not covered:** war, childbirth, the ten-day week formula, and an eclipse or date record. No public-domain or openly licensed English keyed to a photographed bone was found for any of them. The eclipse bone CUL 1 is photographed and transcribed by Cambridge but has no open English.
- **Hopkins sentences left out:**
  - 113 (CUL 360, under no. 112): bone and inscription confirmed, but its last two graphs (無災, "nothing harmful") lie round the edge of the bone and are not visible in either Cambridge photograph, front or back. Cut in the second review.
  - 144 獲鹿三 (CUL 368, found and confirmed): three characters, under the audit's floor of four letters for an original.
  - 141 (same bone as 140): Hopkins's day and his 月 differ from the later transcription.
  - 142, 143 (the ten-day formula): Hopkins read the word for the ten-day week as 有, so his English misses the sense.
  - 129, 122, 124: Hopkins took the diviners' names for the words "expedition" and "journey".
  - 115 (CUL 24) and 134 (CUL 330): the bone was identified but the inscription could not be placed on the photograph with confidence (CUL 24 is mostly forged carving, CUL 330 is faint).
  - 114 (CUL 150, the building of a great settlement), 146, 119, 130, 133: not matched exactly or the reading is unsound. 114 is the best lead for a later pass.
  - 106-110 and 148-155: amulet-type pieces, not included.
- **Other sources tried and why not:** Chalfant and Britton give drawings, not photographs. Couling 1914 has no translations. Britton's "Fifty Shang Inscriptions" (1940) is not online. Schwartz 2019 (Huayuanzhuang East, CC BY-NC-ND) has Chinese and English but no open photographs of those plastrons. The Academia Sinica museum has photographs but no open English. Hopkins's "Working the Oracle" (New China Review 1919) translates about twenty inscriptions from Luo Zhenyu's rubbings (both scans are on Internet Archive); that would add sections on rubbings only and was not built.

## Unsure

- CUL 269 (no. 111): the graphs of the charge can be followed on the photograph in three columns (申 is faint) and agree in order with Hopkins's facsimile, but he drew them in two columns. The bone number supports the match and no other bone in the Yingcang catalogue has this opening.
- Second review, 2026-12-24: all nine photographs and all ten sentences were opened again and compared with Hopkins's printed text (pp. 54-57) and plate. Corrected then: the column descriptions of no. 139 and no. 147, the note on no. 111, and no. 113 removed.
- `era` is set to "Axial Age" to follow the other China collections; the fixed list has no era that fits the late Shang.
- The audit prints one warning ("English may not be English") on a short section; the English is Hopkins's.

## Checks

- `python3 scripts/check_collection.py oracle-bones`: `oracle-bones: 9 entries, 10 sections, 0 hard failures, 4 warnings` (four originals under ten characters, as the inscriptions are).
- `python3 scripts/audit_three_parts.py --only oracle-bones`: `HARD FAILURES 0   warnings 1   sections whose note admits a missing part 0`.

## Rebuild

`python3 scripts/import_oracle_bones.py` rebuilds the entries and the collection file from the saved photographs. `--fetch` fetches any missing photograph from Cambridge (one request every 1.5 s).

## Proposed atlas block

```json
"places": {"yinxu": {"name": "Yinxu (Anyang)", "lat": 36.127, "lon": 114.316}}

"oracle-bones": {"region": "china", "place": "yinxu", "note": "Cut for the diviners of the last Shang kings at Yin, near Anyang",
                 "composed": [-1250, -1050], "copy": [-1250, -1050], "medium": "stone",
                 "cover": "oracle-bones/cul-0375-obverse.jpg", "fit": "contain", "focus": [0.5, 0.45]}
```

`medium`: the list has no entry for bone or shell. "stone" is the nearest (an inscription cut into a hard surface); a new medium for bone would be more exact.
