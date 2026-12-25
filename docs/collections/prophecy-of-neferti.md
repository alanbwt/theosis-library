# The Prophecy of Neferti (papyrus Hermitage 1116B verso) - NOT BUILT

Status: not built, 2026-12-24. No collection file, no importer, no entries, no images. Findings for a later attempt.

## Why

No photograph of the papyrus could be downloaded. Every section needs the photograph of the papyrus page that carries
its lines, so nothing was built.

## The photographs: what was tried

The only full photographic publication is W. Golénischeff, *Les papyrus hiératiques NoNo 1115, 1116 A et 1116 B de
l'Ermitage Impérial à St-Pétersbourg* (St Petersburg, 1913; 28 plates and 4 supplementary plates A-D). The TLA
bibliography gives plates 23-25 (XXIII-XXV) for the Neferti side of 1116B. Golénischeff calls that side "recto"; the
TLA and later editions call it verso.

The search is the same as for `merikare` (see `docs/collections/merikare.md` for the full list): not on archive.org,
Wikimedia Commons or Google Books; Heidelberg, TIB, the Deutsche Digitale Bibliothek, HathiTrust, Gallica and the
Russian national libraries refuse automated requests and were not pursued; the Hermitage e-catalogue does not answer
from here.

**Found, but not downloadable by this build:** the bookseller Meretseger Books publishes the complete volume as a
public FlippingBook, 82 pages: <https://meretsegerbooks.cld.bz/golenischeffpapyrusermitage> (publication id `YpVB9My`;
its page data shows no password or sign-in setting). The page images are served by `pages.cld.bz` only with a signed
policy that the viewer script requests from `pages.cld.bz/res/policy`; plain requests for files under the
publication's data path return 403 AccessDenied. The request for that policy
was stopped by this session's permission system as unauthorized access, so no page image was downloaded and no other
route to the same files was tried. Which flipbook pages hold plates XXIII-XXV was therefore not read.

## The other two parts: verified and ready

- **Egyptian**: Thesaurus Linguae Aegyptiae, "Verso: Die Prophezeiungen des Neferti", pPetersburg 1116 B, edition by
  Peter Dils and Heinz Felber, CC BY-SA 4.0; AED-TEI file `SSUM6V6CCVGJLB2DIIB5DQ4I6U.xml` (commit 462c722e). 162
  sentence elements, 1,185 word elements, 71 line labels, 1 to 71, numbered straight through. The TLA labels do not mark where one
  papyrus page ends and the next begins, so the page ends have to be read on the plates.
- **English**: A. M. Blackman's English in A. Erman, *The Literature of the Ancient Egyptians* (London: Methuen,
  1927), "The Prophecy of Neferrohu", p. 110 ff.; public domain (published 1927). Scan with OCR text: archive.org
  `in.ernet.dli.2015.532519`. A. H. Gardiner, "New Literary Works from Ancient Egypt", JEA 1 (1914), 100-106, is
  public domain too, but JEA volume 1 was not found on archive.org (the scanned runs there begin with volume 2); it
  was not looked for further once the photographs failed. Neither English was cut into pages.

## Other copies with open photographs (not used)

Wikimedia Commons has photographs of ostraca with excerpts of the text (category "The Prophecies of Neferti": Museo
Egizio, Turin S 9596, three views; Los Angeles County Museum of Art M.80.203.196), and Khaled Hassan, BIFAO 117
(2018), 261-280 (<https://www.ifao.eg/bifao/117/10/>), prints photographs of the Cairo writing board CG 25224. None of these copies is
in the open TLA data (its concordance lists only pPetersburg 1116 B for this work), so they have no open line-numbered
Egyptian text, and both public domain English versions were made from the Petersburg papyrus. They do not meet the
three-part rule as they stand.

## Next step

1. Get plates XXIII-XXV of the 1913 volume as page images: either with permission to let the importer make the
   viewer's own policy request to `pages.cld.bz` for publication `YpVB9My`, or by saving the three plate pages from
   the flipbook by hand into `data/sources/prophecy-of-neferti/plates/`, or from a library copy.
2. On each plate count the lines of each page and read its first and last words against the TLA lines 1-71; record
   that in `scan_note`. Crop one JPEG per papyrus page.
3. Cut the English at the page ends by reading it against the TLA lines.

## Atlas block proposed for a later build

```json
"prophecy-of-neferti": {"region": "egypt", "place": "saqqara", "note": "The Hermitage papyrus 1116B is recorded as coming from Saqqara",
                        "composed": [-1990, -1960], "copy": [-1425, -1400], "medium": "papyrus"}
```

`saqqara` is already in `places`. The copy date is the TLA's (Amenhotep II). No cover can be named until there is an
image.
