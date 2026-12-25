# The Teaching for King Merikare (papyrus Hermitage 1116A verso) - NOT BUILT

Status: not built, 2026-12-24. No collection file, no importer, no entries, no images. Findings for a later attempt.

## Why

No photograph of the papyrus could be downloaded. Every section needs the photograph of the papyrus page that carries
its lines, so nothing was built.

## The photographs: what was tried

The only full photographic publication is W. Golénischeff, *Les papyrus hiératiques NoNo 1115, 1116 A et 1116 B de
l'Ermitage Impérial à St-Pétersbourg* (St Petersburg, 1913; 28 plates and 4 supplementary plates A-D). The TLA
bibliography gives plates 9-14 (IX-XIV) for the Merikare side of 1116A. Golénischeff calls that side "recto"; the TLA
and later editions call it verso.

- `scripts/import_shipwrecked_sailor.py` holds no scan of this volume. It uses two Wikimedia Commons photographs of
  papyrus 1115 in its display case, and `docs/collections/shipwrecked-sailor.md` records that the 1913 volume was not
  found on an open image service.
- archive.org: no copy under any spelling of the author or title (only Golénischeff's 1912 *Le conte du naufragé*).
- Wikimedia Commons: no photograph of papyrus 1116A, and none on the Wikipedia articles (en, ru, fr).
- Google Books: the records found for the volume are catalogue entries without a preview link; the Books API was over
  its daily quota, so this was not confirmed record by record.
- Heidelberg University Library, TIB Hannover, Deutsche Digitale Bibliothek: every request returns a bot check. Not
  pursued. A search of the Heidelberg site through a search engine shows only Golénischeff's 1927 Cairo catalogue.
- HathiTrust and Gallica: refuse automated requests (HTTP 403). A search engine query limited to each site shows no
  record of the volume.
- State Hermitage Museum: the e-catalogue host `collections.hermitage.ru` does not answer from here (connection times
  out); the main site answered once and then stopped answering, so its collection pages were not searched.
- Russian national libraries (rusneb.ru, prlib.ru): refuse the request or show a security check. Not pursued.
- **Found, but not downloadable by this build:** the bookseller Meretseger Books publishes the complete volume as a
  public FlippingBook, 82 pages: <https://meretsegerbooks.cld.bz/golenischeffpapyrusermitage> (publication id
  `YpVB9My`; its page data shows no password or sign-in setting). The page images are served by `pages.cld.bz` only
  with a signed policy that the viewer script requests from `pages.cld.bz/res/policy`; plain requests for files under
  the publication's data path return 403 AccessDenied. The
  request for that policy was stopped by this session's permission system as unauthorized access, so no page image was
  downloaded and no other route to the same files was tried. Which flipbook pages hold plates IX-XIV was therefore not
  read.

## The other two parts: verified and ready

- **Egyptian**: Thesaurus Linguae Aegyptiae, "Verso: Die Lehre für Merikare", pPetersburg 1116 A, edition by Peter
  Dils, CC BY-SA 4.0; AED-TEI file `YZSISQLOINELTMJDPXQ45O5IUU.xml` (commit 462c722e, the same commit the Shipwrecked
  Sailor importer uses). 314 sentence elements, 2,197 word elements, 149 line labels in the form page,line from 1,1 to 13,9. The pages
  run to line 12, 12, 11, 11, 11, 12, 11, 12, 13, 15, 10, 11 and 9. So the TLA itself gives the page of every line,
  and a section per papyrus page (13 sections) needs no further source for the Egyptian.
- **English**: A. M. Blackman's English in A. Erman, *The Literature of the Ancient Egyptians* (London: Methuen,
  1927), "The Instruction for King Merikere", p. 75 ff.; public domain (published 1927). Scan with OCR text:
  archive.org `in.ernet.dli.2015.532519`. A. H. Gardiner, "New Literary Works from Ancient Egypt", JEA 1 (1914),
  20-36, is public domain too, but JEA volume 1 was not found on archive.org (the scanned runs there begin with
  volume 2); it was not looked for further once the photographs failed. Neither English was cut into pages.
- The TLA also holds the two other copies, pMoskau 4658 (`Z3IP3NIFJVGTNIV47MWEMXKQJQ`) and pCarlsberg VI
  (`FTVMO4SFGBHHBA4RTMZITSRNAM`). A. Volten, *Zwei altägyptische politische Schriften* (1945), which publishes
  pCarlsberg VI, is on archive.org (`AnAeg4`); whether it has photographic plates was not checked, and both public
  domain English versions were made from the Petersburg papyrus, not from these copies.

## Next step

1. Get plates IX-XIV of the 1913 volume as page images: either with permission to let the importer make the viewer's
   own policy request to `pages.cld.bz` for publication `YpVB9My`, or by saving the six plate pages from the flipbook
   by hand into `data/sources/merikare/plates/`, or from a library copy.
2. On each plate read the page numbers and the first and last words of each page against the TLA labels 1,1 to 13,9
   and record that in `scan_note`. Crop one JPEG per papyrus page (13 files, inside the 30-file budget).
3. Cut the English at the page ends by reading it against the TLA lines.

## Atlas block proposed for a later build

```json
"merikare": {"region": "egypt", "place": "saqqara", "note": "The Hermitage papyrus 1116A is recorded as coming from Saqqara",
             "composed": [-2100, -1900], "copy": [-1400, -1350], "medium": "papyrus"}
```

`saqqara` is already in `places`. The copy date is the TLA's (Thutmose IV to Amenhotep III). No cover can be named
until there is an image.
