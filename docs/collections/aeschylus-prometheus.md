# aeschylus-prometheus: Aeschylus, Prometheus Bound (complete, 1-1093)

Importer: `scripts/import_aeschylus-prometheus.py` (re-runnable; sources cached in `data/sources/aeschylus-prometheus/`, scans in `site/assets/scans/aeschylus-prometheus/`).
Shelf: Greece. Era Classical, tradition greek, category literature. Author id `aeschylus` (already in `data/authors.json`; no author row added).

## Contents

| order | entry | sections | manuscript pages |
|---|---|---|---|
| 1 | `verified-aeschylus-prometheus-1-435-prometheus-chained` (added 2026-11-12) | 11, one per manuscript page (1-11, 12-57, 58-103, 104-143, 144-183, 184-225, 226-271, 272-317, 318-363, 364-407, 408-435) | Florence, Laur. Plut. 32.9 fol. 147v-152v |
| 3 | `verified-aeschylus-prometheus-526-1093-io-hermes-and-the-end` (added 2026-11-12) | 12, one per manuscript page (526-561, 562-610, 611-658, 659-708, 709-756, 757-804, 805-853, 854-903, 904-951, 952-999, 1000-1047, 1048-1093) | Florence, Laur. Plut. 32.9 fol. 153v-159r |
| 2 | `verified-aeschylus-prometheus-436-525-the-gifts-of-prometheus` | 9 (436-446, 447-458, 459-468, 469-471, 472-475, 476-483, 484-499, 500-506, 507-525) | Florence, Laur. Plut. 32.9 fol. 152v, 153r, 153v |

## Sources

- Scans: Florence, Biblioteca Medicea Laurenziana, Plut. 32.9 (Medicean manuscript, Aeschylus M, 10th century), Teca digitale BML (CONTENTdm IIIF), manifest `https://cdm21059.contentdm.oclc.org/iiif/2/plutei:711140/manifest.json` (fol. 152v = id 710908, 153r = 710909, 153v = 710910). The play begins on fol. 147v (id 710898: title, hypothesis, list of characters). Terms as recorded for the other BML collections.
- Greek: Smyth, Aeschylus I (Loeb 1922), Perseus `tlg0085.tlg003.perseus-grc2` (CC BY-SA 4.0). Speaker names from the Perseus `<sp>` markup.
- English: Smyth, Aeschylus I (Loeb 1922), pp. 255-263, public domain in the US. Taken from the archive.org scan `aeschyluswithan00smytgoog` (OCR, then checked against the page images n301-n309). The Perseus English (`perseus-eng2`) was not used: its header says it was modernised in 1988 (archaisms removed), so it is not Smyth's printed text.

## Mapping method

First and last verse of each page read on IIIF crops: fol. 152v runs 408-453 (436 begins in the lower half, marked with a dash), fol. 153r runs 454-501 (459 is its sixth line), fol. 153v runs 502-561 (525 mid-page, then the first stasimon; the last line is Io's entry, 561). Words read are in `PAGES` and in every scan_note. Sections 447-458 and 500-506 cross page breaks and list two pages.

## Lines 1-435 (added 2026-11-12)

- Mapping: the play starts on fol. 147v below the end of the Choephori (from 1053-1054 οὐκ εἰσὶ δόξαι ... σαφῶς γὰρ αἵδε
  μητρὸς ἔγκοτοι κύνες to the closing anapaests and the subscription), the title, hypothesis and list of characters (1-11 end
  the page). (Corrected 2026-11-12: an earlier version said the end of the Persians.) The first and last verse of fol. 148r-152r were read on contrast-enhanced crops of the IIIF images (the ink is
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

- Complete: lines 1-1093 in three entries (fol. 147v-159r).

## Lines 526-1093 (added 2026-11-12)

- Mapping as for 1-435: fol. 153v (526-561, the lower part of the page), 154r 562-610, 154v 611-658, 155r 659-708, 155v 709-756,
  156r 757-804, 156v 805-853, 157r 854-903, 157v 904-951, 158r 952-999, 158v 1000-1047, 159r 1048-1093. Line 1048 straddles
  the page break (its first words κῦμα δὲ end the last line of 158v), so the section 1048-1093 lists both 158v and 159r. The play ends on fol.
  159r with 1093 (ἐσορᾷς μ' ὡς ἔκδικα πάσχω), then the end title and the title and hypothesis of the Eumenides (which begins
  on 159v). Bottom lines were read on fixed lower-page crops after the automatic line finder stopped short on faint pages; one
  first reading (157r) was corrected this way: 156v ends with 853 and 157r begins with 854.
- English: Smyth 1922 pp. 263-315, same two-OCR method; footnotes (e.g. on Io in vase-paintings, Hybristes, Bosporus,
  Ploutos, Epaphus, Heracles, the attribution of 968-969) and apparatus removed; dropped short lines ("distress.") and
  misread labels (Io as "To"/"lo") restored from the page images. `smyth1922_pv_526-1093.txt`. Cuts in `CUTS_526`; the cut for
  fol. 159r falls at a semicolon inside Prometheus' long sentence 1043-1053, where the clause for 1048 begins.
- The Greek is Smyth's edited text, not M's; Smyth's apparatus (in the 1922 printing, not reproduced here) records where M differs.
- Smyth's editorial signs are kept (QC fix 2026-11-12; the first import flattened the Perseus markup): words he deletes in
  [ ] (190, 356, 428, 429, 691, 693, 887, 902), words he supplies in ⟨ ⟩ (248, 429, 430, 583, 598, 600a, 688, 895, 980, 1056),
  his daggers (420; 425-430 bracketed and daggered as [† ... †], after Badham), the metrical signs he prints for missing
  syllables (409, 541, 550) and his row of dots for the lost line 792. The signs, the daggers, the dots and one Perseus slip
  (a semicolon after [αἰὲν] in 428 that the print does not have) were checked on the 1922 page images (pp. 252, 254, 262, 286).
- The fourteen lines Perseus numbers with a letter (128b, 130b, 143b, 150a, 151a, 200b, 343b, 570a, 585a, 586a, 600a, 795a,
  906b, 980a) were left out of the Greek by the first import; they are now shown in their place (QC fix 2026-11-12).
- Smyth's English has no line numbers, so English and Greek are matched by speech and sense unit, not line by line.
