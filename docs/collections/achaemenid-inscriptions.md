# Achaemenid Royal Inscriptions (`achaemenid-inscriptions`)

Shelf: Persia. Language code: `peo`. Built 2026-12-24 by `scripts/import_achaemenid_inscriptions.py` (re-runnable).

Old Persian royal inscriptions of Cyrus, Darius and Xerxes. Each entry is one inscription. Each section is one of
Tolman's paragraphs and shows three things: photographs of the stone cut to the rows that carry the section's
lines, Tolman's 1908 transliteration with the line numbers of the monument, and Tolman's 1908 English.

## Contents

6 entries, 13 sections, 23 image files (6.5 MB).

| # | Entry id (`verified-achaemenid-inscriptions-...`) | Siglum | Lines | Sections | Photographs used |
|---|---|---|---|---|---|
| 1 | `cma-pasargadae` | CMa | 2 | 1 | Carole Raddato 2019 (Palace S); Truth Seeker 2010 (second pillar) |
| 2 | `de-ganj-nameh` | DE | 20 | 2 (lines 1-11, 11-20) | Klaus-Norbert Müller 2008; Homan pedia 2020 |
| 3 | `dpa-persepolis-tachara` | DPa | 6 | 1 | Marco Prins 2020 |
| 4 | `xpa-gate-of-all-nations` | XPa | 20 | 4 (lines 1-6, 6-11, 11-17, 17-20) | Davide Mauro 2016 |
| 5 | `xe-ganj-nameh` | XE | 20 | 2 (lines 1-11, 12-20) | Klaus-Norbert Müller 2008; Homan pedia 2020 |
| 6 | `xv-van` | XV | 27 | 3 (lines 1-9, 9-16, 16-27) | Bjørn Christian Tørrissen 2009 |

Where a paragraph begins or ends inside a line of the stone, that line is shown in both sections (DE line 11,
XPa lines 6, 11, 17, XV lines 9, 16).

Images per entry: one context photograph (the whole photograph, in the entry gallery only) and one cropped image
per section and photograph. DPa has a single image.

## Sources and licences

**Photographs** (all Wikimedia Commons, cached in `data/sources/achaemenid-inscriptions/photos/`, metadata in
`commons_meta.json`):

| Entry | File on Commons | Photographer | Licence |
|---|---|---|---|
| CMa | Palace S of Cyrus inscription.jpg | Carole Raddato, 2019 | CC BY-SA 2.0 |
| CMa | I am Cyrus, Achaemenid King - Pasargadae.JPG | Truth Seeker (Persian Wikipedia), 2010 | CC BY-SA 3.0 |
| DE | Darius Inschrift.JPG | Klaus-Norbert Müller, 2008 | CC BY-SA 3.0 |
| DE | گنجنامه کتیبه بالایی.jpg | Homan pedia, 2020 | CC BY-SA 4.0 |
| DPa | Persepolis, Palace of Darius, Inscription DPa.jpg | Marco Prins, 2020 | CC0 1.0 |
| XPa | Inscription at Gate of all Nations 1.jpg | Davide Mauro, 2016 | CC BY-SA 4.0 |
| XE | Xerxes Inschrift.JPG | Klaus-Norbert Müller, 2008 | CC BY-SA 3.0 |
| XE | گنجنامه کتیبه پایینی.jpg | Homan pedia, 2020 | CC BY-SA 4.0 |
| XV | Xerxes Cuneiform Van.JPG | Bjørn Christian Tørrissen, 2009 | CC BY-SA 3.0 |

All are photographs of the monuments themselves. No drawings, squeezes or hand copies are used.

**Text and translation**: H. C. Tolman, *Ancient Persian Lexicon and the Texts of the Achaemenidan Inscriptions
Transliterated and Translated* (Vanderbilt Oriental Series VI, American Book Company, 1908), pp. 31-56
(archive.org `cu31924026893150`). Public domain: published in the United States in 1908; Tolman died in 1923.
No clean digital text exists, so the transliteration (with his line numbers) and the English were transcribed
from the page images into `data/sources/achaemenid-inscriptions/tolman_1908_transcription.txt` and proofread
against zoomed page images. Tolman's readings are kept as printed (for example `vazarka`, and `Hāxāmanišiya`
in XPa, which he notes is written wrongly on the stone). His footnote figures are left out.

**Check only, not published**: the ARIo (ORACC) sign transcriptions, CC BY-SA 3.0, cached in
`data/sources/achaemenid-inscriptions/ario/`, were used to test the transliteration-to-sign conversion described
below. Nothing from ARIo appears in the entries.

## Mapping method

1. Old Persian is a syllabary of 36 signs with a slanting word divider. A rule-based converter turns Tolman's
   transliteration of each line into the sign sequence it stands for (C+a is the bare sign, long ā adds the
   a sign, i and u take the special consonant forms where they exist, and so on). Its output is identical to the
   ARIo sign stream for XV, DE and DPa. It differs at two points in XPa (a word divider in line 8 and the extra
   a of Hāxāmanišiya in line 10) and at one in XE (ahiyāyā in line 17); at all three the photograph shows what
   Tolman printed. ARIo's CMa file could not be parsed, so CMa was checked on the photographs only.
2. For each photograph the corners of the Old Persian text block were set and the image squared to them. The
   rulings between the rows were then measured on the squared image (brightness profile across the block) and
   are stored in the importer as `ys`. Van needed more: its rulings bend upward at the lower left of the
   photograph, so five rulings were traced across the block and are stored as `curves`. XPa and the second
   CMa photograph have even rows, so their blocks are divided equally; DPa and the first CMa photograph are
   plain crops.
3. Check sheets were made: every row of the photograph as a strip with Tolman's line, rendered in Old Persian
   signs, under it. Each row was compared sign by sign. What was read, and what is hidden or unreadable, is in
   each section's `scan_note`.
4. Section images are the rows of the section's lines, squared to the rulings, with a margin of a third of a row
   or a little more, kept inside the photograph. Nothing is upscaled; long side at most 2,000 px; JPEG quality 82.

Results of the reading:

- **CMa**: both lines read complete on both photographs.
- **DE**: lines 3-13 read on Müller's photograph and lines 4-20 on Homan pedia's. Lines 1 and 2 are worn and
  dark on both and could not be read; they are the two rows above line 3. The right part of line 20 is hidden
  by the ledge of rock in front of the niche on both photographs, so the last word, Haxāmanišiya, is not visible.
- **DPa**: the start of each of the six lines read; the right ends of lines 1-3 are in shadow.
- **XPa**: all 20 lines read. The copy photographed has the line division of Tolman's main text.
- **XE**: lines 1-20 read on Müller's photograph (line 1 dim) and lines 4-20 on Homan pedia's (lines 1-3 in
  shadow, line 2 readable when brightened). As at DE, the ledge hides the right part of line 20 (Haxāmanišiya).
- **XV**: lines 1-22 compared sign by sign with the check sheets and matched (the left half of line 1 is in
  shadow). Dry grass covers parts of lines 22-27 and a boulder hides line 27 after its first signs. Tolman printed the end of the text (from mām in line 25) in square brackets as
  restored; the photograph shows signs standing there (line 25 m-a-m and the start of a-u-r-m-z-d-a).

An earlier Van geometry (straight quad, equal rows) drifted by up to a row at the lower left. It was replaced
by the measured rulings and traced curves above and the readings were repeated on the final section images.

## Checker results

```
python3 scripts/check_collection.py achaemenid-inscriptions
  achaemenid-inscriptions: 6 entries, 13 sections, 0 hard failures, 6 warnings
python3 scripts/audit_three_parts.py --only achaemenid-inscriptions
  HARD FAILURES 0   warnings 1   sections whose note admits a missing part 3
```

The 6 warnings are all "scan small" (short side under 500 px): the four XPa strips (the panel is about 43 px
per row in the photograph), the second CMa photograph (a two-line strip, 2000 x 323) and DPa (500 x 470, the
full size of the published file). The audit warning is the same DPa image. The three flagged notes are DE §2,
XE §2 and XV §3, which state the hidden parts described above.

## Left out, and why

| Inscription | Reason |
|---|---|
| Behistun, main text (DB) | No photograph found on which the Old Persian signs can be read. The plates of King and Thompson 1907 are small halftones. The best Commons photograph (Behistun relief.jpg, 7000 x 2553) gives about 23 px per line with sharpening artefacts. |
| Behistun labels (DBa-DBk) | Same photographs; the label blocks cannot be read reliably. Tolman's text and English for DBa-DBk are already transcribed in the source file for when a legible photograph is found. |
| DPd, DPe (south terrace wall) | No open photograph with legible signs (Commons has only small thumbnails). E. F. Schmidt's plates (OIP 68) are sharp, but the ISAC terms of use require permission to reproduce and bar passing the material to external AI services, so they were not used (terms saved in `isac/terms_of_use.txt`). Tolman's texts are transcribed in the source file (`dpd`, `dpe`). |
| DNa (tomb of Darius, Naqsh-e Rostam) | The one usable Commons photograph (Diego Delso, 2975 x 2360) has lines 1 to about 21 in deep shadow, unreadable even when brightened; lines 22-60 are lit, at about 35 px per line. Only a partial entry (end of §3 to §6) would be possible, and Tolman's NRa text is not yet transcribed. Not built. |
| DSf (Susa foundation tablet, Louvre Sb 2789) | An open photograph exists (Shonagon, CC0), but the text was found in 1929 and is in neither Tolman 1908 nor King and Thompson 1907. ARIo has an openly licensed text and translation (CC BY-SA 3.0); using it would mean a second source and mapping the tablet's own lines. Not built. |

Within reach but outside the named scope: XPc on the south stairs of the Tachara (Diego Delso panorama, about
80 px per line; Tolman "Xerx. Pers. c"), DPc on the window frames (small photograph), and A3Pa of Artaxerxes III
(Luigi Pesce, 1850s, Metropolitan Museum, CC0, and a modern close-up; Tolman "Art. Pers. a").

## Unsure, for the integrator

- **Hidden words.** DE §2 and XE §2 each end with a word that stands behind the rock ledge in the photographs,
  and XV §3 has words behind grass and a boulder. The rows are the right rows and the notes say what is hidden.
  If the three-part rule is read strictly word for word, these three sections are the ones to look at.
- **DE lines 1-2** could not be read on either photograph; they are placed as the two rows above line 3.
- **DPa** is a 500 x 470 image. It is legible but small; drop the entry if that is below the bar.
- **XPa**: Commons does not say which of the four copies on the gate is photographed.
- **CMa**: the second photograph is described on Commons only as "a column in Pasargadae". The date given
  (c. 540-500 BCE) covers both the view that Cyrus had it carved and the view that Darius added it.
- **`author_id`**: `cyrus-ii` and `darius-i` exist in `data/authors.json`; `xerxes-i` does not and needs a row.
- **Coordinates** below are rounded, from general knowledge of the sites, and should be checked on a map.
- The photo cache holds 55 candidate photographs (256 MB); only the 9 listed above are used.

## Proposed atlas block

New place (if not already present):

```json
"persepolis": {"name": "Persepolis", "lat": 29.935, "lon": 52.891}
```

Under `"collections"`:

```json
"achaemenid-inscriptions": {
  "region": "persia", "place": "persepolis",
  "note": "Carved at Pasargadae, Persepolis, Ganj Nameh near Hamadan and Van; the pin marks Persepolis",
  "composed": [-540, -465], "copy": [-540, -465], "medium": "stone",
  "cover": "achaemenid-inscriptions/cma-pasargadae-palace-s.jpg", "fit": "cover", "focus": [0.5, 0.45]
}
```

Under `"sites"`:

```json
"achaemenid-inscriptions": [
  ["verified-achaemenid-inscriptions-cma-pasargadae", "Pasargadae", 30.20, 53.18],
  ["verified-achaemenid-inscriptions-de-ganj-nameh", "Ganj Nameh (Darius)", 34.76, 48.44],
  ["verified-achaemenid-inscriptions-dpa-persepolis-tachara", "Persepolis, Tachara", 29.934, 52.890],
  ["verified-achaemenid-inscriptions-xpa-gate-of-all-nations", "Persepolis, Gate of All Nations", 29.936, 52.890],
  ["verified-achaemenid-inscriptions-xe-ganj-nameh", "Ganj Nameh (Xerxes)", 34.76, 48.44],
  ["verified-achaemenid-inscriptions-xv-van", "Van citadel", 38.50, 43.34]
]
```

## Files

- `scripts/import_achaemenid_inscriptions.py`
- `data/sources/achaemenid-inscriptions/` (Tolman transcription and page images, photo cache, Commons metadata, ARIo check files)
- `site/assets/scans/achaemenid-inscriptions/` (23 JPEGs)
- `translations/published/verified-achaemenid-inscriptions-*.json` (6)
- `data/collections/achaemenid-inscriptions.json`
- `docs/collections/achaemenid-inscriptions.md`
