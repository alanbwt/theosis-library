#!/usr/bin/env python3
"""
import_p-oxy-840.py: P.Oxy. 840, a leaf of a miniature parchment book with part of an
unknown gospel (Jesus and a Pharisee chief priest in the temple), 4th century AD.

  photograph   Oxford, Bodleian Library, MS. Gr. th. g. 11 (P), both sides
               (Digital Bodleian IIIF, CC BY-NC 4.0)
  Greek        Grenfell and Hunt's reading text, line for line, The Oxyrhynchus Papyri V
               (1908), no. 840, typed by hand into data/sources/p-oxy-840/poxy840-text.txt
  English      Grenfell and Hunt's translation from the same pages (public domain)

Two sections, one per side: lines 1-22 and lines 23-45. The Bodleian image labels (recto,
verso) are the reverse of Grenfell and Hunt's; the sides were matched by reading them.

Re-runnable. Images are downloaded once into site/assets/scans/p-oxy-840/ and reused
(--force fetches them again). One request at a time, 1.5 s apart.

  python3 scripts/import_p-oxy-840.py [--force]
"""
import argparse
import io
import json
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "translations" / "published"
SCANS = ROOT / "site" / "assets" / "scans"
COLL = ROOT / "data" / "collections"
KEY = "p-oxy-840"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (static reference library)"

BOD = "https://iiif.bodleian.ox.ac.uk/iiif/image/{id}/3760,1300,3640,4200/,2000/0/default.jpg"
BOD_OBJ = "https://digital.bodleian.ox.ac.uk/objects/b250073b-9368-4d24-a3ae-abfd819fe9e8/"
BOD_MANIFEST = "https://iiif.bodleian.ox.ac.uk/iiif/manifest/b250073b-9368-4d24-a3ae-abfd819fe9e8.json"
IA = "https://archive.org/details/pt5oxyrhynchuspa00grenuoft"
IMAGES = {
    # file name by the lines it carries; the Bodleian label of each image is noted beside it
    "poxy840-lines-1-22.jpg": BOD.format(id="84cb4d63-639d-47c3-8feb-9417352267de"),   # labelled recto
    "poxy840-lines-23-45.jpg": BOD.format(id="d949a81c-8a37-44cc-9a46-f1282dc7a823"),  # labelled verso
}
ED = ("B. P. Grenfell and A. S. Hunt, The Oxyrhynchus Papyri, Part V (London: Egypt Exploration Fund, 1908), "
      "no. 840")
PD = "public domain (published 1908; Grenfell died 1926, Hunt 1934)"


def fetch(url, timeout=180):
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
            time.sleep(1.5)
            return data
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(4 * (attempt + 1))
    raise SystemExit(f"download failed: {url}: {last}")


def save_jpeg(data, path, long_side=2000, quality=82):
    from PIL import Image
    im = Image.open(io.BytesIO(data)).convert("RGB")
    if max(im.size) > long_side:
        k = long_side / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "JPEG", quality=quality, optimize=True)


def get_images(force=False):
    for name, url in IMAGES.items():
        path = SCANS / KEY / name
        if path.exists() and not force:
            continue
        save_jpeg(fetch(url), path)
        print(f"  image {name}")


def read_rows(name):
    rows = []
    for ln in (SRC / name).read_text(encoding="utf-8").splitlines():
        if ln.strip() and not ln.startswith("#"):
            label, text = ln.split("|", 1)
            rows.append((label, text))
    return rows


def greek_html(lo, hi):
    rows = [(int(n), t) for n, t in read_rows("poxy840-text.txt")]
    got = [f"<sup>{n}</sup> {t}" for n, t in rows if lo <= n <= hi]
    if len(got) != hi - lo + 1:
        raise SystemExit(f"lines {lo}-{hi}: found {len(got)} rows")
    return "<p>" + "<br>".join(got) + "</p>"


def english_html(label):
    for lab, text in read_rows("poxy840-en.txt"):
        if lab == label:
            return f"<p><sup>{label}</sup> {text}</p>"
    raise SystemExit(f"no English for {label}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="download the images again")
    args = ap.parse_args()
    get_images(args.force)

    sections = [
        {
            "section": "lines-1-22",
            "original_ref": "P.Oxy. 840, first page, lines 1-22 (Grenfell and Hunt: Verso)",
            "original_text": greek_html(1, 22),
            "text": english_html("1-22"),
            "scan_pages": [f"{KEY}/poxy840-lines-1-22.jpg"],
            "scan_note": (
                "Digital Bodleian, MS. Gr. th. g. 11 (P), cropped to the leaf. This is the image the Bodleian "
                "labels recto; it carries the lines Grenfell and Hunt print first, under the heading Verso. The "
                "leaf is 8.8 x 7.4 cm and the writing very small. The lower right corner of this side is torn "
                "away, so the ends of lines 12-22 are restorations, in square brackets in the Greek. The English "
                "follows the Greek line by line and is cut here at the end of line 22, in the middle of a "
                "sentence that goes on overleaf. Checked on the photograph: line 1 ΠΡΟΤΕΡΟΝ ΠΡΟ ΑΔΙΚΗ; line 2 "
                "ΖΕΤΑΙ ΑΛΛΑ ΠΡΟϹΕΧΕΤΕ ΜΗ ΠΩϹ ΚΑΙ; line 3 ΥΜΕΙϹ ΤΑ ΟΜΟΙΑ ΑΥΤΟΙϹ ΠΑΘΗΤΕ ΟΥ ΓΑΡ; line 4 ΕΝ ΤΟΙϹ "
                "ΖΩΟΙϹ ΜΟΝΟΙϹ ΑΠΟΛΑΜΒΑ; line 5 ϹΙΝ ΟΙ ΚΑΚΟΥΡΓΟΙ ΤΩΝ ΑΝΩΝ with a red bar over ΑΝΩΝ; line 7 "
                "ΒΑϹΑΝΟΝ, a point ringed in red, a space, then ΚΑΙ ΠΑΡΑΛΑΒΩΝ with a large Κ touched with red; "
                "line 8 ΕΙϹΗΓΑΓΕΝ ΕΙϹ ΑΥΤΟ ΤΟ ΑΓΝΕΥΤΗΡΙΟ; line 9 ΠΕΡΙΕΠΑΤΕΙ ΕΝ ΤΩ ΙΕΡΩ ΚΑΙ ΠΡΟϹΕ."),
        },
        {
            "section": "lines-23-45",
            "original_ref": "P.Oxy. 840, second page, lines 23-45 (Grenfell and Hunt: Recto)",
            "original_text": greek_html(23, 45),
            "text": english_html("23-45"),
            "scan_pages": [f"{KEY}/poxy840-lines-23-45.jpg"],
            "scan_note": (
                "Digital Bodleian, MS. Gr. th. g. 11 (P), cropped to the leaf. This is the image the Bodleian "
                "labels verso; it carries the lines Grenfell and Hunt print second, under the heading Recto. The "
                "lower left corner of this side is torn away, so the beginnings of lines 31-45 are restorations, "
                "in square brackets in the Greek, and the last two lines break off; the English ends with the "
                "editors' dots. Checked on the photograph: line 23 ΕΝΤΑΥΘΑ ΩΝ ΕΝ ΤΩ ΙΕΡΩ ΚΑΘΑ; line 24 ΡΕΥΕΙϹ "
                "ΛΕΓΕΙ ΑΥΤΩ, then ΚΑΘΑΡΕΥΩ ΕΛΟΥϹΑ, with a word added in small letters above the line; line 25 "
                "ΜΗΝ ΓΑΡ ΕΝ ΤΗ ΛΙΜΝΗ ΤΟΥ and the short form of David, ΚΑΙ ΔΙ ΕΤΕ; line 26 ΡΑϹ ΚΛΙΜΑΚΟϹ ΚΑΤΕΛΘΩΝ "
                "ΔΙ ΕΤΕΡΑϹ; line 27 ΗΛΘΟΝ ΚΑΙ ΛΕΥΚΑ ΕΝΔΥΜΑΤΑ ΕΝΕ; line 30 ϹΚΕΥΕϹΙΝ, then a large Ο in red and "
                "ϹΩΡ ΠΡΟϹ ΑΥΤΟΝ ΑΠΟ; line 31 ΘΕΙϹ ΕΙΠΕΝ ΟΥΑΙ ΤΥΦΛΟΙ ΜΗ ΟΡΩ."),
        },
    ]
    for s in sections:
        for p in s["scan_pages"]:
            if not (SCANS / p).exists():
                raise SystemExit(f"missing image {p}")

    eid = PREFIX + "uncanonical-gospel"
    source = ("Oxford, Bodleian Library, MS. Gr. th. g. 11 (P) (Digital Bodleian) + Grenfell and Hunt's text and "
              "English, The Oxyrhynchus Papyri V (1908), no. 840")
    description = ("One small parchment leaf from Oxyrhynchus with a scene found in no other gospel: Jesus in the "
                   "temple, challenged by a Pharisee chief priest about washing. Both sides in the Bodleian's "
                   "photographs, with Grenfell and Hunt's Greek line by line and their English.")
    entry = {
        "id": eid,
        "slug": eid,
        "title": "P.Oxy. 840: Fragment of an Uncanonical Gospel",
        "language": "Greek",
        "source": source,
        "description": description,
        "introduction": (
            "<p>Among their finds at Oxyrhynchus Grenfell and Hunt had a single leaf of parchment, 8.8 by 7.4 "
            "cm, written on both sides in a very small hand: 45 lines in a written space little more than two "
            "inches square. They dated the hand to the 4th century rather than the 5th and published the leaf in "
            "1908 as <strong>Fragment of an Uncanonical Gospel</strong> (P.Oxy. 840). It is now in the Bodleian "
            "Library, Oxford.</p>"
            "<p>The leaf begins at the end of a warning spoken by Jesus. Then he takes his disciples into the "
            "<em>place of purification</em> in the temple, where a Pharisee, a chief priest, reproaches him for "
            "walking there and looking at the holy vessels without having washed. Jesus answers that the priest "
            "has washed only his outer skin in running water where dogs and swine lie, while he and his "
            "disciples have been dipped in the waters of eternal life. The scene is in no other gospel, and the "
            "book it comes from is unknown; the editors thought it was written before AD 200.</p>"
            "<p>The scribe marked pauses with points ringed in red and began new sentences with larger letters "
            "touched with red; both can be seen in the photographs. The leaf is whole except for one lower "
            "corner, so the ends of lines 12-22 and the beginnings of lines 31-45 are restored by the editors "
            "and the text breaks off in the last two lines.</p>"),
        "translator_notes": [
            "Greek: Grenfell and Hunt's reading text, line for line with the leaf and numbered as in their edition, "
            "with their accents, breathings and punctuation. Square brackets enclose letters gone from the leaf "
            "and restored by the editors; a bracket left open runs to the torn end of the line. Round brackets "
            "fill out words the scribe wrote short: ἀν(θρώπ)ων of men, σω(τὴ)ρ Saviour, Δ(αυεὶ)δ David. Angle "
            "brackets are letters the editors add. A dot stands for one missing letter. The name of the chief "
            "priest in line 10 is doubtful: only the first three letters are read, and the editors print Levi "
            "with a question mark.",
            "English: Grenfell and Hunt's translation, printed as one paragraph in the edition and divided here "
            "at the turn of the leaf (after line 22), in the middle of a sentence. Rows of dots are theirs.",
            "Their edition also prints a letter-by-letter transcript of the leaf without accents (pp. 4-6). It "
            "gives the same lines and is not repeated here.",
        ],
        "translation": sections,
        "verification": {
            "scan_source": (f"Bodleian Libraries, University of Oxford, Digital Bodleian, MS. Gr. th. g. 11 (P) "
                            f"({BOD_OBJ}; IIIF manifest {BOD_MANIFEST})"),
            "scan_license": ("Photo: © Bodleian Libraries, University of Oxford. Terms of use: CC BY-NC 4.0 "
                             "(statement in the IIIF manifest)"),
            "scan_manuscript": ("Oxford, Bodleian Library, MS. Gr. th. g. 11 (P) (P.Oxy. V 840; Trismegistos "
                                "64601), one leaf of a miniature parchment codex, 4th century (?), Oxyrhynchus"),
            "scan_mapping": (
                "Two photographs, one per side, matched to the edition by reading them. The image the Bodleian "
                "labels recto opens ΠΡΟΤΕΡΟΝ ΠΡΟ ΑΔΙΚΗϹΑΙ, which is line 1 of the edition (printed there under "
                "Verso); the image labelled verso opens with ΕΝΤΑΥΘΑ ΩΝ ΕΝ ΤΩ ΙΕΡΩ ΚΑΘΑ, line 23 (printed under "
                "Recto). Lines read on the downloaded images are listed in each scan note."),
            "scan_mapping_urls": [BOD_OBJ, BOD_MANIFEST, IA + "/page/n17/mode/1up"],
            "scan_local_paths": [f"{KEY}/{f}" for f in IMAGES],
            "original_text_source": (f"{ED}, reading text, pp. 6-7 ({IA}/page/n17/mode/1up), typed from the page "
                                     f"images into data/sources/{KEY}/poxy840-text.txt"),
            "original_text_license": PD,
            "translation_source": f"{ED}, translation, pp. 7-8 ({IA}/page/n18/mode/1up)",
            "translation_license": PD,
            "translator": "Bernard P. Grenfell and Arthur S. Hunt",
            "verified_date": TODAY,
        },
    }
    PUB.mkdir(parents=True, exist_ok=True)
    (PUB / f"{eid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for f in PUB.glob(f"{PREFIX}*.json"):
        if f.stem != eid:
            f.unlink()

    row = {
        "id": eid, "slug": eid, "order": 1, "title": entry["title"],
        "author_id": "p-oxy-840-gospel", "language": "Greek", "era": "Apostolic", "tradition": "christian",
        "category": "sacred-text",
        "date_approx": "composed before AD 200 (Grenfell and Hunt); parchment leaf 4th century (?)",
        "century": 4, "source": source, "description": description,
        "themes": ["apocryphal-gospel", "oxyrhynchus", "temple", "purity", "pharisees", "parchment", "greek",
                   "verified"],
        "is_first_translation": False, "status": "published",
        "scans": {"pages": [
            {"file": f"{KEY}/poxy840-lines-1-22.jpg", "caption": "P.Oxy. 840, first page (lines 1-22): Bodleian "
                                                                 "MS. Gr. th. g. 11 (P)"},
            {"file": f"{KEY}/poxy840-lines-23-45.jpg", "caption": "P.Oxy. 840, second page (lines 23-45): "
                                                                  "Bodleian MS. Gr. th. g. 11 (P)"},
        ]},
    }
    collection = {
        "key": KEY,
        "prefix": PREFIX,
        "label": "P.Oxy. 840: Fragment of an Uncanonical Gospel",
        "group": "Early Christian",
        "date_sort": 350,
        "author_name": "Unknown gospel (parchment leaf from Oxyrhynchus, 4th c. AD)",
        "source_url": BOD_OBJ,
        "critical_edition": "Grenfell and Hunt, The Oxyrhynchus Papyri V (1908) no. 840",
        "translator_name": "B. P. Grenfell and A. S. Hunt (1908)",
        "original_lang_label": "Greek · Grenfell and Hunt 1908 (line by line)",
        "original_lang_code": "grc",
        "edition_label": "",
        "search_terms": ("p.oxy. 840 oxyrhynchus 840 uncanonical gospel apocryphal gospel fragment temple "
                         "pharisee chief priest levi pool of david purification holy vessels waters of eternal "
                         "life grenfell hunt bodleian"),
        "description": ("A 4th-century parchment leaf from Oxyrhynchus with a scene from an unknown gospel "
                        "(Jesus and a Pharisee chief priest in the temple), both sides in the Bodleian's "
                        "photographs with Grenfell and Hunt's Greek and English."),
    }
    authors = [{
        "id": "p-oxy-840-gospel", "name": "Unknown gospel (P.Oxy. 840)",
        "dates": "before AD 200 (Grenfell and Hunt); leaf 4th c.", "century": 2, "era": "Apostolic",
        "tradition": "christian", "language": "Greek",
        "bio": ("An otherwise unknown gospel, of which one small parchment leaf was found at Oxyrhynchus and "
                "published in 1908."),
    }]
    (COLL / f"{KEY}.json").write_text(
        json.dumps({"collection": collection, "texts": [row], "authors": authors}, indent=2, ensure_ascii=False)
        + "\n", encoding="utf-8")
    print(f"{KEY}: 1 entry, {len(sections)} sections, {len(IMAGES)} images")


if __name__ == "__main__":
    sys.exit(main())
