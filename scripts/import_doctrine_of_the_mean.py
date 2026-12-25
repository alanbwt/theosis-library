#!/usr/bin/env python3
"""Import the Doctrine of the Mean (中庸) in Zhu Xi's 33 chapters, on a bare-text print of the Four Books dated
1612, with the received Chinese text and James Legge's English.

Witness   National Diet Library, Tokyo, call no. 838-5 (pid 2538647): 國子監校正四書正文, woodblock print,
          colophon 萬曆壬子歲石馬陳弼廷繡梓 (1612). The Doctrine of the Mean is the second book of the volume:
          frames 12 to 27. In this copy its first two leaves are bound in the reverse order, so the text runs
          13 left, 14 right, 12 left, 13 right, 14 left, then 15 right onward. Public domain (PDM).
Chinese   zh.wikisource 四書章句集註/中庸章句: the main text between Zhu Xi's commentary blocks.
English   James Legge, The Chinese Classics vol. 1 (2nd ed., Oxford 1893), e-text at nothingistic.org, corrected
          against the 1893 print where the e-text departs from it (EN_FIX: mostly American spellings).

Images    The book fills 31 pages and the budget is 20 files. The five pages of the two misbound leaves are
          shown one page to a photograph, in reading order; frames 15 to 27 are shown as two-page openings
          (right-hand page read first). 18 files.
Mapping   data/sources/doctrine-of-the-mean/column-heads.tsv: what every column of every page opens with, read
          on the photographs. The engine in scripts/import_great_learning.py sets the text out in the print's
          grid and stops unless every text column opens as recorded. A section is the paragraphs that begin
          on one photograph; it lists the next photograph too when its last paragraph runs over.

Usage
  python3 scripts/import_doctrine_of_the_mean.py                      # build; download any image not yet present
  python3 scripts/import_doctrine_of_the_mean.py --no-download        # build only
  python3 scripts/import_doctrine_of_the_mean.py --detect-crops DIR   # re-measure page boxes from 1800 px openings
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_great_learning as G        # the page-by-page engine

KEY = "doctrine-of-the-mean"
SRC = G.ROOT / "data" / "sources" / KEY
cj = G.cj

# The two misbound leaves: these pages are shown singly; every other frame as a two-page opening.
SINGLE = {(13, "L"), (14, "R"), (12, "L"), (13, "R"), (14, "L")}

# Where the e-text departs from Legge's 1893 print (checked in the scan of the print,
# https://archive.org/details/chineseclassics01legg): (regular expression, print reading, times).
EN_FIX = [
    (r"\bhonor\b", "honour", 7), (r"\bhonors\b", "honours", 1), (r"\bhonored\b", "honoured", 2),
    (r"\bhonoring\b", "honouring", 3), (r"\bUnhonored\b", "Unhonoured", 1),
    (r"\bax[- ]handle\b", "axe-handle", 3),
    (r"could practice it", "could practise it", 1), (r"yet practice wonders", "yet practise wonders", 1),
    (r"Some practice them", "Some practise them", 1), (r"To practice with vigor", "To practise with vigour", 1),
    (r"\bpracticing\b", "practising", 1), (r"\bpracticed\b", "practised", 3),
    (r"\bfavor\b", "favour", 1), (r"\bfavors\b", "favours", 1), (r"\bcenter\b", "centre", 1),
    (r"\btraveling\b", "travelling", 1), (r"\barmor\b", "armour", 1), (r"\bskillful\b", "skilful", 2),
    (r"\blabors\b", "labours", 1), (r"\blabor\b", "labour", 5), (r"\bconnection\b", "connexion", 1),
    (r"\bdemeanor\b", "demeanour", 1), (r"\brealize\b", "realise", 1), (r"\brecognized\b", "recognised", 1),
    (r"\btranquility\b", "tranquillity", 1),
    (r"his emoluments of dignity", "the emoluments of dignity", 1),          # 17.4
    (r"But these are virtues", "Both these are virtues", 1),                 # 25.3
    (r"are produced in it, articles", "are produced in them, articles", 1),  # 26.9
    (r"wealth abound in it\b", "wealth abound in them", 1),                  # 26.9
    (r"Such a one\b", "Such an one", 1),                                     # 33.1
    (r"its fun development", "its full development", 1),                     # 22
    (r"\bsound and appearances", "sounds and appearances", 1),               # 33.6
]
EN_DROP = ["[Editor's Note: This chapter continues next page.]"]

# One whole column of chapter 31 is not in the print (see OBSERVED for frame 26).
LEFT_OUT = [(30, "力所通天之所覆地之所載日月所照霜露所")]

LAYOUT_NOTE = ("nine columns to the page; the main text has eighteen characters to the column, a ring ○ before each "
               "chapter and a small 節 between paragraphs; Zhu Xi's remarks stand in columns set lower; sound glosses in "
               "the upper margin.")
REMARK_NOTE = ("Zhu Xi's remarks belong to his edition, not to the old text; they are left out of the Chinese and the "
               "English given here.")
MISBOUND = ("In this copy the first two leaves of the book are bound in the reverse order: the text begins on the left-hand "
            "page of frame 13, goes on to the right-hand page of frame 14, then to the left-hand page of frame 12, the "
            "right-hand page of frame 13 and the left-hand page of frame 14. The pages are shown here in reading order.")

# What was seen on a photograph (key = section id) or in a paragraph (key = (unit, paragraph)).
OBSERVED = {
    "c13l": MISBOUND, "c14r": MISBOUND, "c12l": MISBOUND, "c13r": MISBOUND, "c14l": MISBOUND,
    "c16": "The lower outer corners of both leaves are torn away. On the right-hand page the last character of column 1 "
           "(天) is lost. On the left-hand page the last four characters of column 8 (素富貴行) and the last three of "
           "column 9 (夷狄素) are lost, and the 乎 above them is damaged. " + G.M.LOST_NOTE,
    "c17": "On the left-hand page the lower outer corner is torn; the last character of column 9 (富) is damaged.",
    "c26": "The print passes from the last column of the right-hand page (…舟車所至人) straight to 隊凡有血氣者 at the top of "
           "the left-hand page: one whole column of paragraph 31.4, 力所通天之所覆地之所載日月所照霜露所 (eighteen characters), "
           "was left out when the blocks were cut. A reader has written the words in red in the inner margin of the "
           "left-hand page.",
}

# The characters named there as lost, bracketed in the Chinese: (page, column, characters).
LOST = [((16, "R"), 1, "天"), ((16, "L"), 8, "素富貴行"), ((16, "L"), 9, "夷狄素")]


def lab(p):
    return f"{p['u'] + 1}" if p["n"] == 1 else f"{p['u'] + 1}.{p['k']}"


def config(args):
    cfg = {"key": KEY, "src": SRC, "budget": 20, "ref_name": "Doctrine of the Mean", "lab": lab, "ref": lab,
           "layout_note": LAYOUT_NOTE, "remark_note": REMARK_NOTE, "observed": OBSERVED, "en_html": G.en_html,
           "left_out": LEFT_OUT, "lost": LOST}
    cfg["zh"] = G.zh_units(SRC / "wikisource-zh" / "zhongyong-zhangju.wiki", range(2, 67, 2))
    cfg["en"] = G.legge_units(SRC, "mean", range(1, 7), EN_FIX, drops=EN_DROP)
    crops = G.crops_for(cfg, args)
    cfg["unit_for"] = lambda pg: G.page_unit(KEY, crops, pg) if pg in SINGLE else G.opening_unit(KEY, crops, pg[0])
    return cfg


SOURCE_LINE = ("National Diet Library 838-5 (國子監校正四書正文, bare-text print of the Four Books, 1612) + Wikisource "
               "received text (四書章句集註) + James Legge's English (1893)")


def entry_json(cfg, b):
    eid = f"verified-{KEY}-01"
    npar, nchar = len(b["pars"]), sum(len(cj(p["zh"])) for p in b["pars"])
    intro = (
        "<p>The <em>Doctrine of the Mean</em> (中庸), which tradition assigns to Zisi, the grandson of Confucius, in the "
        f"33 chapters of Zhu Xi (1130-1200): {npar} paragraphs, {nchar:,} characters.</p>"
        "<p>It is shown on a woodblock print of the bare text (正文) of the Four Books, 國子監校正四書正文 (cover title "
        "官板文魁四書正文), National Diet Library, Tokyo, call no. 838-5, of which it is the second book (heading 中庸二卷). "
        "The colophon at the end of the volume reads 萬曆壬子歲石馬陳弼廷繡梓, the renzi year of Wanli, 1612. Each page has "
        "nine columns of eighteen large characters. A ring ○ opens each chapter and a small 節 marks each paragraph; "
        "these are Zhu Xi's paragraphs, which Legge numbers. Zhu Xi's own remarks (his opening note and the note after "
        "each chapter) are printed in columns set lower than the main text.</p>"
        "<p>In this copy the first two leaves are bound in the reverse order; their five pages are shown one to a "
        "photograph, in the order of reading (frames 13 left, 14 right, 12 left, 13 right, 14 left). From frame 15 to "
        "frame 27 each photograph is a two-page opening, read from the right-hand page to the left-hand page. Every "
        "column opening on every page was read on the photograph and matched to the text.</p>"
        "<p>Two slips of the block-cutter show in chapters 29 and 31: one column is cut twice (frame 25) and one "
        "column is left out (frame 26), where a reader has written the words in red in the margin.</p>")
    notes = [
        "English: James Legge, The Chinese Classics vol. 1 (2nd ed., Oxford 1893), from the e-text at nothingistic.org, "
        "which keeps Legge's chapter and paragraph numbers (shown as superscripts, chapter.paragraph). Legge's chapter "
        "headings and footnotes are not included.",
        "The e-text was compared with the scan of the 1893 print. It spells in the American way (honor, labor, practice "
        "as a verb) and departs from the print in seven other readings; all are put back to the print's reading (list in "
        "scripts/import_doctrine_of_the_mean.py). It uses double quotation marks where the print has single ones.",
        "Zhu Xi's remarks, which the print carries between the chapters, are not given in Chinese or in English: Legge "
        "translates them in his volume, but the e-text used here does not have them.",
        "Chinese: the main text of the punctuated 四書章句集註 on zh.wikisource (中庸章句). The print's own character forms "
        "differ here and there (脩 for 修, 于 for 於 in quotations from the Odes, 羣 for 群); those met at column openings "
        "are named in the note under each photograph. Legge translated the received text shown.",
    ]
    return {
        "id": eid, "slug": eid, "title": "The Doctrine of the Mean 中庸 (Ming print of 1612)",
        "language": "Classical Chinese (received text) / English",
        "source": SOURCE_LINE,
        "description": "The Doctrine of the Mean in Zhu Xi's 33 chapters, on a bare-text print of the Four Books dated 1612 in "
                       "the National Diet Library, Tokyo, with the received Chinese text and James Legge's English.",
        "introduction": intro,
        "translator_notes": notes,
        "translation": b["sections"],
        "verification": dict(G.VERIFICATION_SCAN, **{
            "scan_license": "Public domain: the National Diet Library marks the item PDM (copyright term expired, free to reuse); "
                            "pages and openings are cut from the library's frames",
            "scan_mapping": "The opening characters of every column on every page were read on the images "
                            f"(data/sources/{KEY}/column-heads.tsv), with the columns of Zhu Xi's remarks marked. The importer sets "
                            "the received text out in the print's grid and requires every text column to open as recorded; a "
                            "section is the paragraphs that begin on one photograph (a page, or a two-page opening from frame 15 "
                            "on) and lists the next photograph when the last paragraph runs over.",
            "scan_local_paths": [u["file"] for u in b["units"]],
            "original_text_source": "Wikisource (zh) 四書章句集註/中庸章句, main text between the commentary blocks "
                                    f"(revision in data/sources/{KEY}/wikisource-zh/revisions.json), "
                                    "https://zh.wikisource.org/wiki/四書章句集註/中庸章句",
            "translation_source": "James Legge, The Doctrine of the Mean, in The Chinese Classics vol. 1 (1861; 2nd ed. Oxford: "
                                  "Clarendon Press, 1893), e-text http://nothingistic.org/library/confucius/mean/ ; print checked "
                                  "at https://archive.org/details/chineseclassics01legg",
        }),
    }


def collection_json(cfg, b, e):
    return {
        "collection": {
            "key": KEY, "prefix": f"verified-{KEY}-",
            "label": "The Doctrine of the Mean (Ming bare-text print, 1612)",
            "group": "China", "date_sort": -400,
            "author_name": "Attributed to Zisi (print of 1612, National Diet Library)",
            "source_url": G.NDL_ITEM,
            "critical_edition": "Received text in Zhu Xi's 33 chapters (Wikisource 四書章句集註), in his paragraphs, which Legge numbers",
            "translator_name": "James Legge (1861/1893)",
            "original_lang_label": "Classical Chinese · received text",
            "original_lang_code": "lzh", "edition_label": "",
            "search_terms": "doctrine of the mean zhongyong chung yung 中庸 four books sishu zisi zhu xi confucius sincerity legge ming print",
            "description": e["description"],
        },
        "texts": [{
            "id": e["id"], "slug": e["slug"], "order": 1, "title": e["title"], "author_id": "zisi",
            "language": "Classical Chinese", "era": "Axial Age", "tradition": "confucian", "category": "philosophy",
            "date_approx": "c. 5th-3rd century BCE (composition); print dated 1612 CE (Ming, Wanli 40)", "century": -4,
            "source": SOURCE_LINE, "description": e["description"],
            "themes": ["doctrine-of-the-mean", "zhongyong", "confucian", "four-books", "print", "chinese", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": u["file"], "caption": u["caption"]} for u in b["units"]]},
        }],
        "authors": [{
            "id": "zisi", "name": "Zisi (attributed)", "dates": "c. 481-402 BCE", "century": -5, "era": "Axial Age",
            "tradition": "confucian", "language": "Classical Chinese",
            "bio": "Kong Ji, grandson of Confucius, to whom tradition assigns the Doctrine of the Mean.",
        }],
    }


def main():
    args = sys.argv[1:]
    cfg = config(args)
    b = G.build(cfg)
    e = entry_json(cfg, b)
    G.write_out(cfg, b, e, collection_json(cfg, b, e), download="--no-download" not in args)


if __name__ == "__main__":
    main()
