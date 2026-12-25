#!/usr/bin/env python3
"""
import_abercius-inscription.py: the epitaph of Abercius of Hieropolis in Phrygia
(before AD 216), the fragment of the stone in the Vatican Museums (Museo Pio Cristiano).

  photograph   the two joined pieces of the marble altar as displayed in the museum,
               photograph by Fabrizio Garrisi on Wikimedia Commons (CC BY-SA 4.0)
  Greek        the letters of the fragment, line by line, as printed by J. B. Lightfoot,
               The Apostolic Fathers II.1 (2nd ed. 1889), p. 495, from W. M. Ramsay's copy;
               Lightfoot's restored verses 7-15 are added as edition_text
  English      the part of Lightfoot's translation that renders verses 7-15 (public domain)

Only the nine verses that are on the stone are published. Verses 1-6 and 16-22 survive only
in the medieval Life of Abercius, with no ancient witness to photograph, and are left out.

Text files: data/sources/abercius-inscription/ (typed by hand from the page images).
Re-runnable. The image is downloaded once and reused (--force fetches it again). Wikimedia
answers 429 with Retry-After when busy: the script stops and says how long to wait.

  python3 scripts/import_abercius-inscription.py [--force]
"""
import argparse
import io
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "translations" / "published"
SCANS = ROOT / "site" / "assets" / "scans"
COLL = ROOT / "data" / "collections"
KEY = "abercius-inscription"
PREFIX = f"verified-{KEY}-"
SRC = ROOT / "data" / "sources" / KEY
TODAY = date.today().isoformat()
UA = "TheosisLibrary/1.0 (static reference library)"

COMMONS_PAGE = "https://commons.wikimedia.org/wiki/File:Cippo_di_Abercio,_fine_II_-_inizi_III_sec._-FG5.jpg"
COMMONS_FILE = ("https://upload.wikimedia.org/wikipedia/commons/a/ab/"
                "Cippo_di_Abercio%2C_fine_II_-_inizi_III_sec._-FG5.jpg")
IMAGE = "abercius-stone.jpg"
IA = "https://archive.org/details/apostolicfathep2v1clemuoft"
ED = ("J. B. Lightfoot, The Apostolic Fathers, Part II, S. Ignatius, S. Polycarp, vol. 1 (2nd edition, London: "
      "Macmillan, 1889)")
PD = "public domain (published 1889; Lightfoot died 1889)"


def fetch(url, timeout=180):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise SystemExit(f"429 from {url.split('/')[2]}: wait {e.headers.get('Retry-After', '?')} s and run again")
        raise SystemExit(f"download failed: {url}: {e}")
    time.sleep(1.5)
    return data


def save_jpeg(data, path, long_side=2000, quality=82):
    from PIL import Image
    im = Image.open(io.BytesIO(data)).convert("RGB")
    if max(im.size) > long_side:
        k = long_side / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "JPEG", quality=quality, optimize=True)


def read_rows(name):
    rows = []
    for ln in (SRC / name).read_text(encoding="utf-8").splitlines():
        if ln.strip() and not ln.startswith("#"):
            label, text = ln.split("|", 1)
            rows.append((label, text))
    return rows


def lines_html(name):
    return "<p>" + "<br>".join(f"<sup>{n}</sup> {t}" for n, t in read_rows(name)) + "</p>"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="download the image again")
    args = ap.parse_args()
    path = SCANS / KEY / IMAGE
    if args.force or not path.exists():
        save_jpeg(fetch(COMMONS_FILE), path)
        print(f"  image {IMAGE}")

    stone = read_rows("stone.txt")
    verses = read_rows("lightfoot-text.txt")
    en_label, en_text = read_rows("lightfoot-en.txt")[0]
    if len(stone) != 18 or len(verses) != 9:
        raise SystemExit("unexpected number of lines in the source files")

    section = {
        "section": "fragment",
        "original_ref": "Epitaph of Abercius, verses 7-15: the 18 lines on the stone",
        "original_text": lines_html("stone.txt"),
        "edition_text": lines_html("lightfoot-text.txt"),
        "text": f"<p><sup>{en_label}</sup> {en_text}</p>",
        "scan_pages": [f"{KEY}/{IMAGE}"],
        "scan_note": (
            "The inscribed face of the stone in the Museo Pio Cristiano, Vatican Museums: two pieces of a marble "
            "altar, set one above the other as they joined. The stone is whole at the top and the left and broken "
            "at the right, so it has the first half of each of its lines. Each verse of the epitaph fills two "
            "lines of the stone: lines 1-2 are verse 7, lines 17-18 verse 15. The first Greek column gives the "
            "letters on the stone as Lightfoot printed them from Ramsay's copy, without word division; square "
            "brackets there mark letters only partly legible. The second column is Lightfoot's text of the same "
            "nine verses, completed from the copy of the epitaph in the medieval Life of Abercius, and the English "
            "translates that completed text. Checked on the photograph: line 1 ΕΙΣ ΡΩΜΗ; line 2 ΕΜΕΝ ΒΑΣ; line 3 "
            "ΚΑΙ ΒΑΣΙΛΙΣ; line 4 ΤΟΛΟΝ ΧΡ; line 5 ΛΑΟΝ Δ ΕΙΔΟΝ; line 6 ΣΦΡΑΓΕΙΔΑΝ Ε; line 7 ΚΑΙ ΣΥΡΙΗΣ ΠΕ; line 8 "
            "ΚΑΙ ΑΣΤΕΑ ΠΑ; line 9 ΕΥΦΡΑΤΗΝ ΔΙΑ; line 10 ΤΗ Δ ΕΣΧΟΝ, with ΝΟ further right; lines 11 and 12 worn "
            "down to traces along the break between the two pieces, as Lightfoot reports; line 13 ΚΑΙ ΠΑΡΕΘΗΚΕ; "
            "line 14 ΠΑΝΤΗ ΙΧΘΥΝ Α; line 15 ΠΑΝΜΕΓΕΘΗ ΚΑΘ; line 16 ΕΔΡΑΞΑΤΟ ΠΑΡΘΕ; line 17 ΚΑΙ ΤΟΥΤΟΝ ΕΠΕ; of "
            "line 18 only the tops of letters at the lower edge."),
    }

    eid = PREFIX + "epitaph"
    source = ("Vatican Museums, Museo Pio Cristiano, the Abercius stone (photograph by Fabrizio Garrisi, Wikimedia "
              "Commons) + letters of the fragment, restored verses and English from J. B. Lightfoot, The Apostolic "
              "Fathers II.1 (1889), pp. 495-497")
    description = ("The gravestone of Abercius, a Christian of Hieropolis in Phrygia, carved before AD 216: the "
                   "surviving fragment in the Vatican with its 18 lines (Rome, the people with the seal, Paul, the "
                   "fish from the fountain), Lightfoot's restored verses and his English.")
    entry = {
        "id": eid,
        "slug": eid,
        "title": "Epitaph of Abercius: the fragment of the stone (verses 7-15)",
        "language": "Greek",
        "source": source,
        "description": description,
        "introduction": (
            "<p><strong>Abercius</strong> of Hieropolis in Phrygia had his epitaph cut on his tomb in his own "
            "lifetime, in his seventy-second year. In 22 verses he calls himself the disciple of a pure Shepherd "
            "who sent him to Rome, tells of his journey through Syria and beyond the Euphrates, and says that "
            "everywhere faith set before him <em>the fish from the fountain</em> as food, with wine and bread. It "
            "is one of the oldest Christian inscriptions that can be dated: the epitaph of a certain Alexander "
            "from the same town, dated to the year 300 of the Sullan era (AD 216), is plainly copied from it, so "
            "the stone of Abercius is older than that.</p>"
            "<p>The whole text was long known only from a medieval <em>Life of Abercius</em>, which copies it, "
            "and its genuineness was doubted. In 1883 W. M. Ramsay published part of the stone itself, which he "
            "had found in the passage to the men's bath-room at the hot springs near Hieropolis: a piece of a "
            "marble altar, whole at the top and left, broken at the right and below. The epitaph had been cut on three faces of the altar; "
            "the fragment is the middle face, with verses 7 to 15. The Latin inscription on its pedestal in the "
            "museum records that the Sultan Abdul Hamid gave it to Pope Leo XIII in 1892. It is now in the Museo "
            "Pio Cristiano of the Vatican Museums.</p>"
            "<p><strong>What is shown.</strong> Only the nine verses that are on the stone. The stone has the "
            "first half of each line; the second half is filled in from the <em>Life</em>. Verses 1-6 and 16-22 "
            "survive only in the <em>Life</em>, which has no ancient copy to photograph, so they are left out, in "
            "keeping with the rule of this library that every passage is shown on its source.</p>"),
        "translator_notes": [
            "Letters on the stone: as printed by Lightfoot (p. 495) from Ramsay's copy, line by line and without "
            "word division. Square brackets mark letters that Lightfoot says are only legible in part; in line 2 "
            "the brackets enclose a gap. He notes that lines 11 and 12 have been partially erased.",
            "Restored verses: Lightfoot's text of verses 7-15 (p. 496), numbered by verse. He restored the whole "
            "epitaph from three sources: the text in the Life, the fragment of the stone, and the epitaph of "
            "Alexander that imitates it. He prints it in an uncial type with the rounded sigma (ϲ), kept here. "
            "Square brackets in verse 12 are his.",
            "English: Lightfoot's translation (pp. 496-497), the sentences that render verses 7-15. It begins in "
            "the middle of his paragraph (He is the Shepherd of verse 3) and stops at the comma that ends verse "
            "15; his next words translate verse 16, which is not on the stone. The round brackets are his.",
            "Later study of the stone corrected a few readings; the text here is Lightfoot's of 1889 throughout.",
        ],
        "translation": [section],
        "verification": {
            "scan_source": (f"Wikimedia Commons, File:Cippo di Abercio, fine II - inizi III sec. -FG5.jpg, "
                            f"photograph by Fabrizio Garrisi, taken in the Museo Pio Cristiano, Vatican Museums "
                            f"({COMMONS_PAGE})"),
            "scan_license": "CC BY-SA 4.0 (Fabrizio Garrisi, Wikimedia Commons)",
            "scan_manuscript": ("Vatican City, Vatican Museums, Museo Pio Cristiano: the Abercius inscription, two "
                                "joined fragments of a marble funerary altar from Hieropolis in Phrygia, before "
                                "AD 216"),
            "scan_mapping": (
                "One photograph of the inscribed face. The 18 lines of the fragment printed by Lightfoot were "
                "followed on the photograph one by one; all but lines 11, 12 and 18 are plainly legible and are "
                "listed in the scan note. Lightfoot states that the fragment carries verses 7-15 of the 22 "
                "(p. 496)."),
            "scan_mapping_urls": [COMMONS_PAGE, IA + "/page/n524/mode/1up"],
            "scan_local_paths": [f"{KEY}/{IMAGE}"],
            "original_text_source": (f"{ED}, p. 495, 'The letters of the fragment' ({IA}/page/n524/mode/1up), typed "
                                     f"from the page image into data/sources/{KEY}/stone.txt"),
            "original_text_license": PD,
            "edition_text_source": (f"{ED}, p. 496, restored text of the epitaph, verses 7-15 "
                                    f"({IA}/page/n525/mode/1up)"),
            "edition_text_license": PD,
            "translation_source": f"{ED}, pp. 496-497, translation of the epitaph ({IA}/page/n525/mode/1up)",
            "translation_license": PD,
            "translator": "J. B. Lightfoot",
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
        "author_id": "abercius", "language": "Greek", "era": "Apostolic", "tradition": "christian",
        "category": "inscription", "date_approx": "before AD 216", "century": 2,
        "source": source, "description": description,
        "themes": ["abercius", "epitaph", "phrygia", "rome", "eucharist", "ichthys", "fish", "early-church",
                   "greek", "verified"],
        "is_first_translation": False, "status": "published",
        "scans": {"pages": [{"file": f"{KEY}/{IMAGE}",
                             "caption": "The Abercius stone, Museo Pio Cristiano, Vatican Museums (photo: "
                                        "Fabrizio Garrisi, CC BY-SA 4.0)"}]},
    }
    collection = {
        "key": KEY,
        "prefix": PREFIX,
        "label": "Epitaph of Abercius",
        "group": "Early Christian",
        "date_sort": 200,
        "author_name": "Abercius of Hieropolis (before AD 216)",
        "source_url": COMMONS_PAGE,
        "critical_edition": "J. B. Lightfoot, The Apostolic Fathers II.1 (2nd ed. 1889), pp. 492-501",
        "translator_name": "J. B. Lightfoot (1889)",
        "original_lang_label": "Greek · letters on the stone (Lightfoot 1889)",
        "original_lang_code": "grc",
        "edition_label": "Restored verses · Lightfoot 1889",
        "search_terms": ("abercius avircius marcellus epitaph inscription hieropolis hierapolis phrygia vatican "
                         "museo pio cristiano lateran ramsay lightfoot fish from the fountain ichthys pure virgin "
                         "golden-robed queen rome seal paul eucharist"),
        "description": ("The gravestone of Abercius of Hieropolis in Phrygia (before AD 216): the fragment in the "
                        "Vatican in a photograph, the letters on the stone line by line, Lightfoot's restored "
                        "verses 7-15 and his English."),
    }
    authors = [{
        "id": "abercius", "name": "Abercius of Hieropolis", "dates": "died before AD 216", "century": 2,
        "era": "Apostolic", "tradition": "christian", "language": "Greek",
        "bio": ("A Christian of Hieropolis in Phrygia, by later tradition its bishop, who travelled to Rome and "
                "beyond the Euphrates and composed his own epitaph in his seventy-second year."),
    }]
    (COLL / f"{KEY}.json").write_text(
        json.dumps({"collection": collection, "texts": [row], "authors": authors}, indent=2, ensure_ascii=False)
        + "\n", encoding="utf-8")
    print(f"{KEY}: 1 entry, 1 section, 1 image")


if __name__ == "__main__":
    sys.exit(main())
