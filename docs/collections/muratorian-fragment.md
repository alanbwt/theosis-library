# muratorian-fragment: NOT BUILT (gap)

Key reserved for the Muratorian fragment (Milan, Biblioteca Ambrosiana, Cod. I 101 sup., also cited as J 101 sup.,
fol. 10r-11r; 85 lines of Latin, copied at Bobbio in the 7th or 8th century from a list of about AD 200).

**Status 2026-12-24: no collection, no entries, no images.** There is no `data/collections/muratorian-fragment.json`
and no importer. The work fails the first of the three parts: no usable photograph of all three pages can be had
without getting round an access control.

## What was looked for and what was found

| Source | Result |
|---|---|
| Biblioteca Ambrosiana catalogue (`ambrosiana.comperio.it`) | Bot check ("Verifica in corso"). Not bypassed. |
| Ambrosiana Mirador viewer (`digitallibrary.unicatt.it/veneranda/`) | The viewer page loads, but a manifest needs the book's 16-character id, which only the catalogue gives. The manifest folder answers with a script challenge. Not bypassed. So it is not known whether the codex is digitised there. |
| Wikimedia Commons `File:Muratorian Fragment.jpg` | A real colour photograph of the opening fol. 10v-11r (lines 32-85). 770 x 581 px for the two pages together: single words can be made out when enlarged, the page cannot be read. Source given as a third-party website; licence claimed public domain. |
| bible-researcher.com/muratorian.jpg | The same photograph, 915 x 772, captioned "Diritti Biblioteca Ambrosiana. Vietata la riproduzione. Aut. No. F 157 / 05" and "Lines 32-85". Reproduction is expressly forbidden by the holding library. |
| Wikimedia Commons `File:Canon Muratori.png` | Tregelles's lithographed tracing (1867). A hand copy, so it does not count as a photograph (spec rule 5). |
| Commons searches (Muratorianum, Canone muratoriano, Frammento muratoriano, Codex Muratorianus, Ambrosiana I 101 sup) and the English, Italian, German, French and Latin Wikipedia articles | Nothing beyond the two files above. |
| E. S. Buchanan, "The Codex Muratorianus", Journal of Theological Studies 8 (1907), 537-545 (Internet Archive `sim_journal-of-theological-studies_1907-07_8`) | Line-by-line transcript of the three pages. No plates. |
| S. P. Tregelles, Canon Muratorianus (1867); H. Lietzmann, Das Muratorische Fragment (Kleine Texte 1, 1902) | Tregelles has the lithographed tracing, no photograph. Lietzmann is a text edition; its scan was not examined for plates. |
| S. Ritter, Rivista di archeologia cristiana 3 (1926); H. Leclercq, DACL 12 (1935); E. A. Lowe, CLA III no. 352; Galbiati's facsimile | These have photographic plates. Not openly online: DACL 12 on the Internet Archive is lending only (`access-restricted-item`), the others were not found. Lowe and Galbiati are in copyright. |

**No photograph of fol. 10r (lines 1-31: the gospels of Luke and John) was found anywhere.**

## Why no partial was built

A partial from the Commons photograph (lines 32-85 only) was considered and not built:

1. The brief asks for the three pages; the opening of the list, on fol. 10r, would be missing.
2. At 770 x 581 px for two pages the photograph works as a thumbnail (rule 15), and a line-by-line check of the
   54 lines against it is not possible. About the first 17 lines of fol. 10v could be recognised when enlarged
   (line 32 ending `non solum uisurem sed et auditorem`, then `acta autem omnium apostolorum`, `epistulae autem
   pauli`), which confirms what the photograph shows but is not a reading of the page.
3. The holding library's own caption on the same photograph forbids reproduction. Rule 9 accepts restrictive or
   unstated terms with credit; an express prohibition is a decision for the owner.

## What would close the gap

- The Ambrosiana's own images, if the codex is in its digital library: someone opening the catalogue in a browser
  can find the record for I 101 sup. and its viewer link (the 16-character id); the IIIF manifest then follows the
  pattern in the viewer page. Fol. 10r, 10v, 11r are needed.
- Or the plates in Ritter 1926 (public domain in the US; Italian status to be checked) from a library copy.

Text sources are ready for that day: Latin line by line in Buchanan 1907 (public domain); English in Ante-Nicene
Fathers 5 (1886), "Canon Muratorianus", translated by S. D. F. Salmond (public domain).

## Proposed atlas block (for the integrator, only if the collection is built later)

New place:

```json
"bobbio": {"name": "Bobbio", "lat": 44.767, "lon": 9.386}
```

Collection:

```json
"muratorian-fragment": {
  "region": "rome",
  "place": "rome",
  "note": "A list of the books read in the church of Rome about AD 200; the only copy was made at Bobbio",
  "composed": [170, 200],
  "copy": [650, 800],
  "medium": "codex"
}
```
