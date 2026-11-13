# Ignatius of Antioch, seven letters (key `ignatius`)

Built 2026-11-12 by `scripts/import_ignatius.py`.

## Contents

| Entry | Sections | Manuscript pages |
|---|---|---|
| `verified-ignatius-ephesians` | 22 (address + 1-21) | Laur. Plut. 57.7 fol. 244v-246v |
| `verified-ignatius-magnesians` | 16 (address + 1-15) | fol. 246v-248r |
| `verified-ignatius-trallians` | 14 (address + 1-13) | fol. 249r-250v |
| `verified-ignatius-romans` | 11 (address + 1-10) | Paris gr. 1451 fol. 111r-113v |
| `verified-ignatius-philadelphians` | 12 (address + 1-11) | Laur. fol. 248r-249r |
| `verified-ignatius-smyrnaeans` | 14 (address + 1-13) | Laur. fol. 242r-243v |
| `verified-ignatius-polycarp` | 9 (address + 1-8) | Laur. fol. 243v-244v |

All seven letters complete; 98 sections; 25 page images (19 Laurentian, 6 Paris).

## Sources

| Layer | Source | Terms |
|---|---|---|
| Photographs (G) | Florence, BML, Plut. 57.7 (11th c.), BML IIIF manifest plutei:867884 | "Diritti di accesso: Pubblico"; credit BML (rule 9) |
| Photographs (Romans) | Paris, BnF, grec 1451 (11th c.), IIIF ark:/12148/btv1b100840657 via openapi.bnf.fr (digitised from microfilm) | Gallica non-commercial reuse with credit |
| Greek | Lake 1912, First1KGreek `tlg1443.tlg001.1st1K-grc1` | edition PD; digital text CC BY-SA 4.0 |
| English | Lightfoot 1891, earlychristianwritings.com | public domain |

## Mapping method

- Laur. 57.7: Lightfoot (AF II.1, 1889, p. 73) gives fol. 242a-252b and the order Smyrnaeans, Polycarp, Ephesians,
  Magnesians, Philadelphians, Trallians (then spurious letters). The first three and last three lines of each page
  242r-250v were read on the images and located in the Greek (table `LAUR_PAGES`, with the words read).
- Paris gr. 1451: catalogue "(109) Martyrium S. Ignatii". Folio numbers read on the rectos of BnF images 111-118;
  image 115 repeats image 114 (microfilm), so the image-to-folio offset changes there. The top and bottom of every
  column of fol. 109r-114r were read; Romans runs from fol. 111r col. a to 113v col. a (`PARIS_PAGES`).
- A chapter section lists every page whose span overlaps it.

## Text notes

- Greek proofread against Lake's pages (leaves 184-288): two OCR passes; every word both passes read differently
  from the digital text (105) and every impossible form was checked on the page image; 58 corrections
  (`PRINT_FIXES`), e.g. relative pronouns with wrong breathing (ὦν -> ὧν, οὖ -> οὗ), ἦ -> ἢ, ᾅδεται -> ᾄδεται,
  πρώγματα -> πράγματα, προσκαλεῖταν -> προσκαλεῖται, πρυσευχῆς -> προσευχῆς, Χρις τιανούς -> Χριστιανούς.
  Words on which the two OCR passes disagreed with each other (about 100) were not individually looked up, so a
  few accent errors may remain. Section numbers leaked into the digital text are shown as section markers.
- The Romans address keeps the digital text's unaccented Ἰγνατιος (not checked on the print).
- The Greek is Lake's edited middle-recension text; the Paris manuscript gives Romans inside the Martyrdom of
  Ignatius with variants (e.g. 7.3 adds ἄρτον οὐράνιον, ἄρτον ζωῆς).

## Gaps

- None in coverage. The spurious letters that follow in Laur. 57.7 (fol. 250v-252v) are not included.
