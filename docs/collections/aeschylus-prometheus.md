# aeschylus-prometheus: Aeschylus, Prometheus Bound 1-525

Importer: `scripts/import_aeschylus-prometheus.py` (re-runnable; sources cached in `data/sources/aeschylus-prometheus/`, scans in `site/assets/scans/aeschylus-prometheus/`).
Shelf: Greece. Era Classical, tradition greek, category literature. Author id `aeschylus` (already in `data/authors.json`; no author row added).

## Contents

| order | entry | sections | manuscript pages |
|---|---|---|---|
| 1 | `verified-aeschylus-prometheus-1-435-prometheus-chained` (added 2026-11-12) | 11, one per manuscript page (1-11, 12-57, 58-103, 104-143, 144-183, 184-225, 226-271, 272-317, 318-363, 364-407, 408-435) | Florence, Laur. Plut. 32.9 fol. 147v-152v |
| 2 | `verified-aeschylus-prometheus-436-525-the-gifts-of-prometheus` | 9 (436-446, 447-458, 459-468, 469-471, 472-475, 476-483, 484-499, 500-506, 507-525) | Florence, Laur. Plut. 32.9 fol. 152v, 153r, 153v |

## Sources

- Scans: Florence, Biblioteca Medicea Laurenziana, Plut. 32.9 (Medicean manuscript, Aeschylus M, 10th century), Teca digitale BML (CONTENTdm IIIF), manifest `https://cdm21059.contentdm.oclc.org/iiif/2/plutei:711140/manifest.json` (fol. 152v = id 710908, 153r = 710909, 153v = 710910). The play begins on fol. 147v (id 710898: title, hypothesis, list of characters). Terms as recorded for the other BML collections.
- Greek: Smyth, Aeschylus I (Loeb 1922), Perseus `tlg0085.tlg003.perseus-grc2` (CC BY-SA 4.0). Speaker names from the Perseus `<sp>` markup.
- English: Smyth, Aeschylus I (Loeb 1922), pp. 255-263, public domain in the US. Taken from the archive.org scan `aeschyluswithan00smytgoog` (OCR, then checked against the page images n301-n309). The Perseus English (`perseus-eng2`) was not used: its header says it was modernised in 1988 (archaisms removed), so it is not Smyth's printed text.

## Mapping method

First and last verse of each page read on IIIF crops: fol. 152v runs 408-453 (436 begins in the lower half, marked with a dash), fol. 153r runs 454-501 (459 is its sixth line), fol. 153v runs 502-561 (525 mid-page, then the first stasimon; the last line is Io's entry, 561). Words read are in `PAGES` and in every scan_note. Sections 447-458 and 500-506 cross page breaks and list two pages.

## Lines 1-435 (added 2026-11-12)

- Mapping: the play starts on fol. 147v below the end of the Persians, the title, hypothesis and list of characters (1-11 end
  the page). The first and last verse of fol. 148r-152r were read on contrast-enhanced crops of the IIIF images (the ink is
  faint) and identified in Smyth's Greek; each page's last verse was checked against the next page's first. Page ranges:
  147v 1-11, 148r 12-57, 148v 58-103, 149r 104-143, 149v 144-183, 150r 184-225, 150v 226-271, 151r 272-317, 151v 318-363,
  152r 364-407, 152v 408-453 (408-435 here). Words read are in `PAGES_1_435` and the scan_notes.
- English: Smyth 1922, pp. 215-255, from the OCR of the 1922 scan (`aeschyluswithan00smytgoog`) merged word by word with the
  OCR of the 1930 reprint (`aeschylusvolumei0001herb`, "First printed 1922, Reprinted 1927, 1930"). The 1930 reprint revises
  a few phrases (e.g. 51 "I have realized it by this sight here" became "I know it", 100 "shall dawn" became "shall
  rise"); the 1922 wording is kept throughout. Disagreements in wording and odd tokens (footnote residue, stray
  marks, dropped short lines such as "limbs. [Exit" and "purpose.") were checked on the 1922 page images; footnotes and the
  critical apparatus are omitted. Transcription: `data/sources/aeschylus-prometheus/smyth1922_pv_1-435.txt`.
- English cut at the speech start or sentence end nearest each page break (`CUTS_1_435`); five sections start on the same
  line as the Greek, the others 1-2 lines away (stated in each scan_note).

## Notes and gaps

- Partial: lines 1-525 are built (fol. 147v-153v). Lines 526-1093 (fol. 153v to about 159v; Io, the second half of the play)
  are not yet built: not reached in the 2026-11-12 round. The same method extends it (page edges read on contrast-enhanced
  Teca crops; Smyth 1922 English from the 1922 scan, pp. 263-315, merged with the 1930 OCR). Already read: fol. 153v ends with
  561 (τίς γῆ; τί γένος; τίνα φῶ λεύσσειν).
- The Greek is Smyth's edited text, not M's; Smyth's apparatus (in the 1922 printing, not reproduced here) records where M differs.
- Smyth's English has no line numbers, so English and Greek are matched by speech and sense unit, not line by line.
