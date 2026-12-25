# hippocratic-oath: Hippocrates, The Oath

Importer: `scripts/import_hippocratic-oath.py` (re-runnable; `--force` re-downloads the page image). Scan cached in `site/assets/scans/hippocratic-oath/`.
Shelf: Greece. Era Classical, tradition greek, category philosophy. 1 entry, 9 sections, 1 page image.

## Contents

| order | entry | sections | manuscript page |
|---|---|---|---|
| 1 | `verified-hippocratic-oath-the-oath` | 9: the nine sentences of the Oath | Oxford, Bodleian Library, MS. Barocci 204, fol. 9r |

The classical Oath is complete. All of it is on one page, so all nine sections show the same photograph.

## Sources

- **Photograph**: Oxford, Bodleian Library, MS. Barocci 204 ("Hippocrates, works"; paper; early 14th century, Digital Bodleian 1301-1325), fol. 9r. Digital Bodleian IIIF, object `9a09027b-4dff-4150-b03b-8bc28fc90b85`, CC BY-NC 4.0. The photograph (5327 x 6416 px, with ruler) is cut down to the leaf with a fixed IIIF region and saved 1418 x 1999 px, JPEG quality 82 (783 KB).
- **Greek**: W. H. S. Jones, Hippocrates vol. 1 (Loeb Classical Library, 1923), pp. 298-300, from Perseus canonical-greekLit `tlg0627.tlg013.perseus-grc2` (digital text CC BY-SA 4.0).
- **English**: Jones's facing translation in the same volume (public domain in the US, published 1923), from Perseus `tlg0627.tlg013.perseus-eng5`. His three footnotes are left out.
- Cached under `data/sources/hippocratic-oath/`: the IIIF manifest and both Perseus XML files.

## Mapping method

The opening leaves of Barocci 204 were looked through on small images (fol. 1r-30r rectos), then fol. 8r, 8v and 9r at reading size: fol. 1r has a list in two columns, fol. 2r-8r a Hippocratic glossary, and on fol. 8r the red title "Ἱπποκράτους γένος καὶ βίος κατὰ Σωρανόν" opens the Life of Hippocrates, which ends on fol. 9r. There the red title "Ἱπποκράτους ὅρκος" follows, with a large red initial, and the Oath runs for 24 lines to "τἀναντία τουτέων"; on that same line the red title "νόμος Ἱπποκράτους" opens the Law.

All 24 lines were read on enlarged crops at full IIIF resolution. The importer's `SECTIONS` table holds, for each sentence, the lines of the Oath on which it opens and closes, the words read there, and the forms read on the page where Jones prints something else. Each scan_note quotes them and links the Bodleian viewer. The importer asserts that the line ranges follow on from 1 to 24 and that the nine pieces put together give Jones's Greek and English exactly.

## Notes and gaps

1. **The page has the classical Oath, not the Christian adaptation.** It opens "Ὄμνυμι Ἀπόλλωνα ἰητρὸν καὶ Ἀσκληπιὸν καὶ Ὑγείαν καὶ Πανάκειαν καὶ θεοὺς πάντας τε καὶ πάσας" and has every clause of Jones's text.
2. **Spelling differs from Jones's printed Greek.** The copyist writes Ionic forms and aorist infinitives where Jones prints Attic forms and futures (ἐμοῖσι / ἐμοῖς, ἡγήσασθαι δὲ / ἡγήσεσθαι μὲν, ξυγγραφῆς / συγγραφῆς, τουτέων / τούτων and others; 17 are listed in the scan_notes). The wording is otherwise the same clause for clause. Two words were not read with confidence and are not quoted: the first word of line 5 (Jones γενέτῃσιν) and the verb at the end of line 20 (Jones ἐκλαλεῖσθαι).
3. **Section division is mine.** Jones and the manuscript run the Oath on as one paragraph; it is cut at Jones's full stops (and once at the colon after the opening period) into nine sentences. The section labels ("1. The gods called to witness" and so on) are descriptive headings added here.
4. **Checker warning, expected**: "all 9 sections point at one image", which the checker itself notes is right for a text on one page.
5. Not printed: the small glosses between the lines, and four lines added in the lower margin by a later hand under the heading "ἕτερος ὅρκος Ἱπποκράτους" (another oath).

### Other witnesses looked at

- **Venice, Marcianus gr. 269 (10th century), fol. 12r**: the oldest manuscript, and the whole Oath is on that one page in two columns under the title "Ἱπποκράτους ὅρκος". Not used. The only online copy is on Internet Culturale, whose viewer answers automated requests with a CAPTCHA page and whose robots.txt disallows the image path. Two test images and the page list fetched before that was seen were deleted and nothing from that site is in the repo. If the owner wants the 10th-century page, it has to be saved by hand in a browser, and the Marciana's reuse terms checked first.
- **Vatican, Vat. gr. 276 (12th century)**: on DigiVatLib (manifest `MSS_Vat.gr.276`); the Oath starts on image 3 under the title "Ἱπποκράτους ὅρκος". The scan is a bitonal microfilm copy, 1104 px wide, with an "all rights reserved" watermark across the page, and is hard to read. Not used.
- **Paris, BnF gr. 2140 and 2146**: Gallica answered a test IIIF manifest request with HTTP 403 (a block page), so the Paris manuscripts were not looked at.
- **P.Oxy. 2547 (Wellcome MS.5754, 3rd century)**: the oldest witness, but a fragment with the right-hand ends of 16 lines. The Wellcome catalogue API lists no online image for it (closed stores only); a Wellcome photograph is on Wikimedia Commons, whose licence could not be confirmed (the API was rate-limiting). Publishing it would also need an openly licensed transcription and an English version of half-lines. Left out.
- **Vatican, Urb. gr. 64, fol. 116 (the cross-shaped oath)**: the Christian adaptation, a different text. Not used; it would need the Greek and English of that version from Jones, The Doctor's Oath (1924).

## Proposed atlas block

```json
"hippocratic-oath": {"region": "greece", "place": "cos",
  "note": "Hippocrates practised and taught on the island of Cos",
  "composed": [-430, -350], "copy": [1301, 1325], "medium": "codex",
  "cover": "hippocratic-oath/barocci204-f009r.jpg", "fit": "cover", "focus": [0.5, 0.45]}
```

New place needed: `"cos": {"name": "Cos", "lat": 36.893, "lon": 27.288}`. The focus puts the red title and the first lines of the Oath in the middle of the cover.
