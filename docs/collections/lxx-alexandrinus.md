# Septuagint in Codex Alexandrinus (`lxx-alexandrinus`)

Key `lxx-alexandrinus`, prefix `verified-lxx-alexandrinus-`, shelf "Old Testament", era "Old Testament",
tradition `jewish`, language `grc`. Importer: `scripts/import_lxx_alexandrinus.py`.

## Contents

The Greek Old Testament (Septuagint) of Codex Alexandrinus, volume I (British Library Royal MS 1 D. V),
Genesis to Ruth, one entry per chapter, 236 entries and 930 sections:

| Book | Chapters | Sections | Folios |
|---|---|---|---|
| Genesis | 1-50 | 198 | 1r-34r |
| Exodus | 1-40 | 154 | 34r-59r |
| Leviticus | 1-27 | 112 | 59v-77v |
| Numbers | 1-36 | 165 | 78r-102v |
| Deuteronomy | 1-34 | 127 | 103r-124r |
| Joshua | 1-24 | 83 | 125r-141r |
| Judges | 1-21 | 80 | 141v-158r |
| Ruth | 1-4 | 11 | 158v-160v |

Every verse of Swete's text of these books is published; no verse is left without a page.
Chapter and verse numbers are Swete's (LXX numbering), so a few chapters begin where the English Bible
does not (for example Exodus 8:1-4 in Swete is 7:26-29 in Brenton, Leviticus 6:1-7 is 5:20-26).

## Sources

- **Page images**: the British Museum's full-size autotype (photographic) facsimile of the whole codex,
  1879-1883 (ed. E. Maunde Thompson), Internet Archive item `codex-alexandrinus` (Public Domain Mark).
  Fol. 23r is missing from that item (it photographs fol. 23v twice), so for that one page the plate of the
  1915 reduced facsimile is shown. 319 page images, 216 MB.
- **Verse range of each page**: the British Museum's reduced photographic facsimile, Old Testament Part I,
  Genesis-Ruth (1915), Internet Archive item `TheCodexAlexandrinusV.1`. Each plate prints the verse range of
  the page beneath it ("Gen. xix. 6-27"). All captions were read by eye from contact sheets of the caption
  strips; the long dash in the captions is written as a hyphen.
- **Greek**: H. B. Swete, *The Old Testament in Greek according to the Septuagint*, vol. I (4th ed. 1909,
  public domain), digital text from github.com/eliranwong/LXX-Swete-1930 (repository GPL-3.0), cached in
  `data/sources/lxx-alexandrinus/`. In Genesis 1:1-46:28 Swete prints the text of Codex Alexandrinus itself
  (Codex Vaticanus has lost these chapters); from Gen. 46:28 on he prints Codex Vaticanus, with Alexandrinus
  in his apparatus (not reproduced). Each entry says which.
- **English**: L. C. L. Brenton, *The Septuagint Version of the Old Testament* (1844; 1851 edition), public
  domain, eBible.org `eng-Brenton` USFM (`data/sources/ebible-eng-Brenton/`).

## Mapping method

1. Page table (`PAGES` in the importer, 319 rows): for each page, the 1915 caption, the verse in which the
   page begins (and whether it begins inside that verse), the leaf of each facsimile, and the first words of
   column 1 read on the full-size plate.
2. The full-size plate was matched to each page by reading its first lines (contact sheets of the head of
   column 1 for all 319 pages). This confirmed the leaf offset (full-size leaf = reduced leaf + 11) and the
   exact start of every page. `--check-pages` re-checks every reading against Swete's Greek with a fuzzy
   match; 303 pages pass automatically. 16 pages are marked as read by eye (`nocheck`) because Codex
   Alexandrinus' wording differs from Swete's (Vaticanus) text at that point: Exod. 3:12, Num. 15:25,
   Deut. 14:16, Josh. 10:41, 12:13, 19:29, 20:5-7, 21:14, Judg. 5:16, 9:49, 11:34, 15:7, 16:4, 17:3, 18:9,
   Ruth 1:1. Each carries a note in the table and in the section's `scan_note`.
3. A page carries the verses from its first verse to the verse in which the next page begins. A verse
   divided between two pages is given to both. Where the captions and the plates disagree with Swete's
   verse division (Gen. 37:29/30, Exod. 3:11/12, Num. 16:36/37, Judg. 15:7/8) the page start read on the
   plate governs and the difference is noted.
4. Folio numbers are those written at the head of each recto and visible on the plates (36 on the plate of
   Exod. 4:8-31, 146 on Judg. 6:25-7:2, 160 on Ruth 4:11-22). Some leaves carry a second number at the top
   right (150 beside 146); the British Library's current foliation may follow that series.
5. Greek and English are paired by an alignment of Swete's verses with Brenton's (verse lengths, proper names
   and a short list of common words), reviewed by hand for every place where the two number or divide verses
   differently (Gen. 31-32, 35, 47; Exod. 8, 22, 25, 28, 35-36, 40; Lev. 6-8; Num. 13, 16-17, 21, 27;
   Deut. 13-14, 22-23; Josh. 9). Sections of about eight verses are cut only where the two texts agree, and
   each entry lists its numbering differences in a "Numbering" note.

## Gaps and cautions

- **Genesis 14:14-17, 15:1-5, 15:16-19, 16:6-9**: the lower part of fol. 8 is torn away. The Greek column marks
  the gap (`[…lost in A…]`); the English is Brenton's full text. Letters lost on the damaged first leaf
  (Gen. 1:20-2:3) are in Swete's square brackets.
- **Greek after Gen. 46:28 is Vaticanus' text** (Swete's base), not a transcription of Alexandrinus. No open
  diplomatic transcription of Alexandrinus' Old Testament was found; sleeptillseven/LXX.Alex (CC BY-SA) is an
  unfinished typing project.
- **Judges**: Alexandrinus carries the "A" form of the Greek Judges, which differs widely from the "B" form
  that Swete prints and Brenton translates. Every Judges entry says so; the page images show the A text.
- **Fol. 23r** is shown from the 1915 reduced plate (lower resolution, 1437 x 1735).
- The captions under two plates (Gen. 41:5-29, fol. 26v; Josh. 15:48-17:2, fol. 135r) are not legible in the
  scan; their ranges are bounded by the neighbouring captions and their starts were read on the plates.
- Josh. 20:4-6 is in Alexandrinus but not in Vaticanus, so it has no Greek here.

## Not done (next steps)

The same route works for the rest of the codex: the full-size item `codex-alexandrinus` holds all four
volumes (1,595 leaves), and the reduced facsimile with verse captions is on the Internet Archive as
`TheCodexAlexandrinusV.2` (1 Samuel-2 Chronicles), `TheCodexAlexandrinusV.3` (Hosea-Judith: Minor Prophets,
Isaiah, Jeremiah, Baruch, Lamentations, Ezekiel, Daniel (Theodotion), Esther, Tobit, Judith) and
`TheCodexAlexandrinusV.4` (1 Esdras-Ecclesiasticus). Each needs its own page table (captions read, first
lines read on the full-size plates, offsets checked) and the Brenton alignment reviewed. Note 1 Kingdoms
12:19-14:9 and Psalms 49:19-79:10 are lost in Alexandrinus. Daniel in Alexandrinus is Theodotion's version;
the Old Greek Daniel is not in this codex.

## Check

`python3 scripts/check_collection.py lxx-alexandrinus` -> 236 entries, 930 sections, 0 hard failures,
0 warnings. `python3 scripts/import_lxx_alexandrinus.py --check-pages` -> 319 pages, 0 to check.
