# Admonitions of Ipuwer (Papyrus Leiden I 344 recto)

Key `admonitions-of-ipuwer`, importer `scripts/import_admonitions_of_ipuwer.py`, shelf Egypt, language code `egy`.

## Contents

| Entry | Sections | Papyrus pages | Photographs |
|---|---|---|---|
| `verified-admonitions-of-ipuwer-leiden-i-344-recto` | 127 (Gardiner's passages 1,1-1,6 to 2,14 and 5,2-5,3 to 16,1-17,2) | I, II, V-XVII of 17 | 19 files |

**Partial.** 15 of the 17 pages are published. Sections per page (by the page on which a passage starts):
I 4, II 19, V 10, VI 12, VII 22, VIII 17, IX 12, X 10, XI 7, XII 2, XIII 7, XIV 3, XV 1, XVI 1 (the last runs on
to XVII). About 3,100 Egyptian words and 4,350 English words.

Photographs (`site/assets/scans/admonitions-of-ipuwer/`):

- `recto-01.jpg` ... `recto-15.jpg`, `recto-16-17.jpg`: 14 infrared plates of the Rijksmuseum van Oudheden, one
  for each of pages I, II, V-XV and one for XVI with XVII, 1,600 px wide, copied as the museum serves them.
- Colour: `recto-01-colour.jpg` (page I, cropped from a visitor's photograph of the showcase, Commons),
  `recto-02-colour.jpg` (RMO, sheet 1), `recto-07-colour.jpg` (page VII, Commons / Google Art Project, reduced to
  2,000 px), `recto-07-08-colour.jpg` (RMO, sheet 4, only 1,200 x 535 px; used for page VIII),
  `recto-11-12-colour.jpg` (RMO, sheet 6).

## Sources

- **Object**: Leiden, Rijksmuseum van Oudheden (RMO), AMS 27 = Papyrus Leiden I 344, recto. Hieratic, 19th
  Dynasty (TLA: 1292-1187 BCE, probably late in the dynasty); bought in 1828 with the Anastasi collection,
  probably from Saqqara. Cut into eight sheets. RMO records: https://hdl.handle.net/21.12126/170909 and 170911
  to 170917 (read through Europeana; JSON cached in `data/sources/admonitions-of-ipuwer/europeana/`).
- **Photographs**: the museum's own images, ids 148481-148507 (infrared plates, each with a typed label such as
  "Hierat.Pap.Leiden I 344 Recto VII. = Gardiner Admonitions. = Leemans Monum.ég. IIe Partie Pl.CVIII" and a
  scale bar) and 148484, 196207, 247128 (colour). Rights: the Europeana records for AMS 27 vel 1-8 carry
  CC BY 4.0 ("Creative Commons By-licensie: bron: Rijksmuseum van Oudheden, Leiden") and name images of this
  series. **How they were fetched**: `www.rmo.nl` answers automated requests with a bot check and was not used;
  the older image host named in the Europeana records (`img.rmo.nl`) allows our client in its robots.txt but
  returns HTTP 502. The files are the Internet Archive Wayback Machine copies of
  `https://www.rmo.nl/imageproxy/jpg/<id>` (captures of 2024), cached in `wayback/img/`.
  Commons: `File:Papyrus van Ipoewer - Google Art Project.jpg` (public domain) and `File:Ipuwer Papyrus.jpg`
  (Yuropoulos, 2019, CC BY-SA 4.0).
- **Egyptian**: Thesaurus Linguae Aegyptiae, edition by Roland Enmarch, TLA extract of January 2018 in the
  AED-TEI conversion (text `GJA5VMSJDFAOPG6TP6ZYY3KCRI`), CC BY-SA 4.0. Transliteration with page,line numbers;
  Unicode hieroglyphs as `edition_text` (348 of the published words have no complete encoding and are shown
  there in italic transliteration). Same route as the Papyrus Prisse model.
- **English**: Alan H. Gardiner, *The Admonitions of an Egyptian Sage* (Leipzig, 1909), pp. 19-95, public domain.
  The OCR of the italic translation is unusable, so all 128 passages were transcribed by hand from the page
  images of archive.org `admonitionsofegy00gard_0` into
  `data/sources/admonitions-of-ipuwer/gardiner1909/gardiner_translation_verified.txt`, then compared word by
  word with the OCR of three archive.org copies; every word that no copy confirmed was looked at again on the
  page image.

## Mapping method

1. **Photograph to page.** The typed label on each plate names the page; it was read on all 14 plates. Lines
   were counted on each plate and compared with the RMO description of the sheet (lines per page, lines with
   rubrics, damage) and with the TLA line count per page (I 12 with the torn foot, II and V-IX 14, X 13, XI 13,
   XII-XVI 14). Each colour photograph was matched to its plate by line count, torn outline and holes.
2. **Rubrics as a second check.** On pages I, II and V-IX the lines in which the TLA text has a passage opening
   are the lines the museum lists as having rubrics, except in four damaged or doubtful places (5,2; 6,4; 8,6;
   9,11). On the colour photograph of page VII the faded rubrics open 2, 2, 1, 2, 1, 1 passages in lines 1-6, as
   in the TLA text.
3. **English to Egyptian.** Gardiner's passages are the sections. Each was matched to TLA sentences by its opening
   formula (jw ms "Forsooth", m=tn "Behold", ḥḏi̯ "Destroy(ed)", sḫꜣ "Remember", jw jr=f ḥm nfr "It is however
   good") and its line numbers; the count of each formula per page agrees in Gardiner and the TLA, apart from five
   fragmentary places (1,11; 8,5; 9,7; 10,11; 14,5). The boundaries without a formula (about a dozen) were set by
   reading the two texts side by side. The table `SECTIONS` in the
   importer lists first and last sentence for every passage, with an assertion on the opening words.
4. **Section to photograph.** A section is linked to the plate of every page on which it has surviving words,
   plus the colour photograph of that page where there is one. The `scan_note` gives the lines on the page.

## Known gaps and caveats

- **Pages III and IV are missing** (Gardiner 3,1 to 4,13-5,2, TLA sentences 80-157, about a sixth of the text).
  The museum's photographs of sheet 2 (ids 148486-148489) were never captured by the Wayback Machine, the
  museum site is behind a bot check, its image host returns 502, and Europeana has only a 400 px thumbnail. The
  two lines of page V that end the last passage of page IV are left out with it.
- **Red ink on the infrared plates.** Infrared hardly registers red, so on pages I, II and V-X the red opening
  words of each passage (two or three words) show only as faint traces on the plate; the black text is sharp.
  Pages I, II, VII and VIII also have a colour photograph that shows the red. **Pages V, VI, IX and X have the
  plate alone** (45 sections touch them). Every scan note on those pages says so. If the rule is read to require
  every word to be legible, these four pages would have to come out; that is the integrator's call.
- **The Wayback route** for the museum's files should be confirmed as acceptable.
- **Torn pages.** Pages XIV-XVII are torn right across; their line numbers are the edition's (upper lines
  counted from the top, lower lines from the foot). Words in square brackets are the editor's restorations.
- Section `1,14(?)-2,1`: its opening words stood at the torn foot of page I and are restorations; the section is
  linked to page II, where its surviving words are. Gardiner's line 1,14(?) is TLA 1,12.
- Left out besides pages III-IV: traces in 14,6-14,10 (TLA sentences 473-474) and one word in 17,3 (sentence
  522), which Gardiner does not translate.
- Gardiner prints 5,6-5,7 and 6,14 with their doublets on page IV and translates each pair once; that translation
  is used. His two passages headed 8,5 are one section.
- Gardiner (1909) and Enmarch's text differ in places, so English and Egyptian do not always match word for
  word. Gardiner's wording is kept exactly, including the misprint "nobles ladies" and one racial term of his
  time in 14,10-15,13.
- The plates of Gardiner 1909 are hand copies (except a collotype of page VII) and were not used.
- Page XV exists in four exposures (148503-148506); 148505 is used.

## Check results

- `python3 scripts/check_collection.py admonitions-of-ipuwer`: 1 entries, 127 sections, 0 hard failures,
  0 warnings.
- `python3 scripts/audit_three_parts.py --only admonitions-of-ipuwer`: HARD FAILURES 0, warnings 4, sections
  whose note admits a missing part 0. The four warnings are "English may not be English" on short passages with
  few common words (2,8-2,9; 7,6-7,7; 10,13-11,1; 11,1-11,2); the English is Gardiner's.

## Proposed atlas block

`saqqara` is already in `"places"`.

```json
"admonitions-of-ipuwer": {"region": "egypt", "place": "saqqara",
  "note": "The only copy, bought with the Anastasi collection in 1828 and thought to come from Saqqara",
  "composed": [-1850, -1650], "copy": [-1292, -1187], "medium": "papyrus",
  "cover": "admonitions-of-ipuwer/recto-07-colour.jpg", "fit": "cover", "focus": [0.5, 0.4]}
```
