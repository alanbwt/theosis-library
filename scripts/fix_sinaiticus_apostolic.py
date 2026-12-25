#!/usr/bin/env python3
"""Shepherd of Hermas and Epistle of Barnabas in Codex Sinaiticus: make the English say only what the
Greek beside it says.

The library's rule is that a passage shows a photograph of the page, the original text as it stands on
that page, and an English translation of those same words. The English of these two books is J. B.
Lightfoot's, made from a printed Greek text, so in places it carried words the page does not have: the
codex breaks off or is torn, the scribe skipped a clause, Lightfoot counts the verses differently, or
(Hermas 13 and 92) the wrong chapter had been set beside the Greek.

This script rebuilds the English of every section of the 57 entries from data/sources (never from the
English already in the entry, so it can be run any number of times) and applies the tables below:

  SPEC      how each Greek verse's English is made from Lightfoot's verses. A verse that is not listed
            is Lightfoot's verse of the same number, whole. Every cut is at a word or clause boundary,
            only Lightfoot's words are kept, and every cut is marked with a short bracket in italics.
  RENAME    sections whose label no longer described what they hold.
  NOTES     one sentence per change, added to the section's "Where on the image" note after the words
            "On the English:". Everything from those words to the end of the note belongs to this script.
  INTRO     the entry's closing "Numbering:" remark, where the old one had become wrong.

The Greek in the entries is the Codex Sinaiticus Project's transcription and is the authority for what
is on the page. Where a later corrector wrote missing words into the margin, the Greek given is still
the scribe's own text, so the English follows that and the bracket says a corrector added the words
(marker kind "corr"; the corrector readings were checked in the Project's XML, v1.95).

It stops with an error if a string it is told to cut at is not in Lightfoot's text, and it ends with a
self-test: in every section the English verse numbers and the Greek verse numbers must be the same.

Usage:
  python3 scripts/fix_sinaiticus_apostolic.py            # apply
  python3 scripts/fix_sinaiticus_apostolic.py --check    # list what would change, write nothing, exit 1
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "translations" / "published"
sys.path.insert(0, str(ROOT / "scripts"))
from import_sinaiticus_extra import load_lightfoot      # noqa: E402
from strict_three_parts import split_verses, plain, marker_of      # noqa: E402

CHAPTERS = {
    "hermas": list(range(1, 28)) + [65, 66, 67, 68] + [91, 92, 93, 94, 95],
    "barnabas": list(range(1, 22)),
}
SOURCE = {"hermas": "lightfoot-hermas.html", "barnabas": "lightfoot-barnabas.html"}
BOOKNAME = {"hermas": "Shepherd of Hermas", "barnabas": "Epistle of Barnabas"}

MARK = {
    "begin": "<em>[the page begins partway through this verse]</em>",
    "break": "<em>[the page breaks off here]</em>",
    "lost": "<em>[lost with the damaged part of the page]</em>",
    "omit": "<em>[words found in other copies are not in this one]</em>",
    "corr": "<em>[words added by a corrector are not in the Greek given here]</em>",
}
LEAD = "On the English: "

# The web page the English was taken from runs its footer into the last verse of Barnabas.
SOURCE_END = {("barnabas", 21, 9): "be with your spirit."}


class TableError(Exception):
    pass


# ---------------------------------------------------------------------------------------------------
# Pieces a verse's English is built from
# ---------------------------------------------------------------------------------------------------
def V(n, drop=(), glue=False):
    """Lightfoot's verse n, whole. drop: bracketed strings to take out. glue: no space before it."""
    return ("lf", n, None, None, 1, tuple(drop), glue)


def S(n, a=None, b=None, nth=1, drop=(), glue=False):
    """Part of Lightfoot's verse n: from string a (or the start) through string b (or the end).
    nth: which occurrence of a to start at, when a comes more than once."""
    return ("lf", n, a, b, nth, tuple(drop), glue)


def M(kind):
    return ("mark", kind)


def H(text):
    """An editorial bracket for a heading the scribe wrote (not Lightfoot's words)."""
    return ("head", text)


# ---------------------------------------------------------------------------------------------------
# SPEC[book][chapter][Greek verse label] = pieces. Anything not listed = Lightfoot's same verse, whole.
# ---------------------------------------------------------------------------------------------------
SPEC = {
    "hermas": {
        4: {
            "1": [S(1, None, "there came four young men,"), M("corr"), S(1, "and departed towards the East.")],
            "2": [S(2, None, '"Lady, these last words'), M("corr"), S(2, 'difficult and hard."')],
        },
        5: {
            "0": [H("heading: Vision 2")],
            "3": [S(3, None, 'that I may copy it."'), M("corr")],
        },
        8: {
            "1": [S(1, None, '"The Church," saith he.'), M("corr"), S(1, '"she was created before all things;')],
        },
        9: {
            "0": [H("heading"), S(1, None, "The third vision,")],
            "1": [S(1, "which I saw, brethren,")],
            "5": [S(5, None, "to the Lord once more"), M("omit")],
            "6": [M("omit"), S(6, "And she touched me,")],
            "9": [S(9, None, "she would not allow me,"), M("corr"),
                  S(9, "to sit on the right side, she saith to me,")],
        },
        10: {
            "7": [S(7, None, "and threw to a distance")],
            "8": [S(7, "from the tower."), M("omit"), S(8, "and they did not use them for the building;")],
            "9": [S(9, None, "and others falling into the fire"), M("corr"), S(9, "near the waters,")],
        },
        11: {
            "1": [S(1, None, 'in great glory."', drop=["[may be the more gladdened and] ", "[these things] "])],
            "2": [S(1, "Then said she,"), V(2)],
        },
        12: {
            "3": [S(3, None, "may be glorified,"), M("corr"),
                  S(3, "all shall be revealed,", "who question in their hearts"), M("corr"),
                  S(3, "Tell them that")],
        },
        13: {
            "1": [S(1, None, "they both had peace among themselves"), M("corr"), S(1, "Therefore their joinings")],
        },
        14: {
            "2": [S(2, None, "but did not abide in it"), M("omit")],
            "5": [S(5, None, "but have also riches"), M("omit"), S(5, "they deny their Lord")],
            "7": [S(7, None, "Be ye useful unto God"), M("omit")],
        },
        16: {
            "4": [S(4, None, "for he shall refrain from all evil deeds,"), M("omit"), S(4, "every evil desire,")],
            "10": [S(10, None, "unto all.")],
            "11": [S(10, "After three days--"), V(11, glue=True)],
        },
        17: {
            "6": [V(6, drop=["[abundance of "])],
        },
        18: {
            "5": [S(5, None, "seated on a couch.")],
            "6": [S(5, "Touching these things"), V(6)],
            "8": [M("corr"), S(8, "Canst thou see")],
        },
        20: {
            "2": [S(2, None, "when you heard the revelation"), M("corr")],
        },
        22: {
            "0": [H("heading"), S(1, None, "The fourth vision")],
            "1": [S(1, "which I saw, brethren,", "which came unto me,"), M("omit")],
        },
        24: {
            "5": [S(5, None, "shall dwell;"), M("omit"), S(5, "unto life eternal.")],
            "7": [S(7, None, "With these words she departed,"), M("corr"), S(7, "for a noise was made:")],
        },
        25: {"0": [H("heading: Revelation 5 (Vision 5)")]},
        26: {"0": [H("heading: Commandment 1 (Mandate 1)")]},
        27: {
            "0": [H("heading: Commandment 2 (Mandate 2)")],
            "7": [M("lost"), S(7, 'undefiled."')],
        },
        65: {
            "5": [M("begin"), S(5, '"is self-indulgence to a man,')],
            "7": [V(7), H("heading: The beginning of another parable")],
        },
        66: {
            "3": [S(3, None, "perpetrated such deeds that"), M("lost"),
                  S(3, "they also of necessity will be afflicted;")],
            "4": [S(4, None, '"they have repented with their whole heart."'), M("omit"),
                  S(4, "well, thinkest thou", "which come upon him, assuredly"), M("lost")],
            "5": [M("lost"), S(5, "But why speak I many words to thee?")],
            "6": [S(6, None, "to minister unto the Lord", drop=[" [easily]"]), M("lost")],
        },
        67: {
            "2": [S(2, None, "from the willow,"), M("corr"), S(2, "and he gave them little rods")],
            "4": [S(4, None, "The shepherd saith to me,"), M("lost")],
            "5": [M("lost"), S(5, "returned the several rods.", "took them,"), M("lost")],
            "6": [M("lost"), S(6, "those who gave up rods like these")],
            "10": [S(10, None, "these also stood apart.")],
            "11": [S(10, "And others gave up", "And others gave up", nth=2), M("lost")],
            "14": [M("lost"), S(12, "their rods nearly all green,", "but a very small portion"), M("lost"),
                   S(12, "but they had cracks in them;")],
            "15": [V(13)],
            "16": [V(14)],
            "17": [V(15)],
            "18": [V(16)],
        },
        68: {
            "5": [S(5, None, "and so send them away."), M("break")],
        },
        91: {
            "4": [M("begin"), S(4, "for all are great and glorious")],
            "5": [S(5, None, "and bear the name", drop=[" [of God]"]), M("omit"),
                  S(5, "and walk according to His commandments?")],
        },
        92: {
            "1": [S(1, None, 'in the black garments."'), M("lost")],
            "2": [M("lost"), S(2, "Continence, and the third,")],
            "4": [S(4, None, 'who are they?"'), M("lost"), S(4, "of righteous men;")],
        },
        93: {
            "2": [S(2, None, '"It was necessary for them," saith he,'), M("lost"), S(2, "the kingdom of God,")],
            "5": [S(5, None, "that had fallen asleep before them,"), M("lost")],
            "6": [M("lost"), S(6, "with them into the water,")],
            "7": [S(7, None, 'of these things also."'), M("corr")],
        },
        94: {
            "2": [M("lost"), S(2, "why they are various", "why they are various"), M("lost"),
                  S(2, "and each has a different appearance.\"", "and each has a different appearance.\""),
                  M("lost"), S(2, "tribes which inhabit the whole world")],
            "4": [S(4, None, "along with the Name;"), M("lost")],
            "5": [M("lost"), S(5, "they entered in together,")],
        },
        95: {
            "2": [S(2, None, "and shall die eternally."), M("lost")],
            "3": [M("lost"), S(3, "they too shall be cast out;", "became made as it were of one stone."),
                  M("omit"), S(3, "and the wicked and hypocrites")],
            "5": [S(5, None, "that every"), M("lost")],
        },
    },
    "barnabas": {
        1: {
            "4": [S(4, None, "which is His)--")],
            "5": [S(4, "considering this therefore, that,"), V(5)],
            "7": [S(7, None, "to the fear of Him.")],
            "8": [S(7, "But I, not as though I were a teacher,")],
        },
        4: {
            "6": [V(6), S(7, None, "when Moses had just received it.")],
            "7": [S(7, "For the scripture saith;")],
            "11": [V(11, drop=["[and] "])],
            "12": [S(12, None, "is before him;")],
            "13": [S(12, "lest perchance,"), V(13)],
        },
        5: {
            "5": [V(5), S(6, None, "Understand ye.")],
            "6": [S(6, "The prophets, receiving grace")],
        },
        6: {
            "18": [V(18, drop=["[now] "])],
        },
        9: {
            "2": [S(2, None, "the voice of My servant.")],
            "3": [S(2, "And again He saith; Hear, O heaven,", "crying in the wilderness.")],
            "4": [S(2, "Therefore He circumcised our ears,"), V(3)],
            "5": [V(4)],
            "6": [V(5)],
            "7": [V(6)],
            "8": [S(7, None, "In the eighteen"), M("omit"), S(7, "Here thou hast JESUS")],
            "9": [V(8)],
        },
        11: {
            "4": [V(4), S(5, None, "of a strong rock.")],
            "5": [S(5, "And; His water shall be sure;")],
        },
        15: {
            "8": [V(8, drop=[" [unto Me]"])],
        },
        16: {
            "4": [M("omit"), S(4, "for because they went to war")],
            "8": [V(8), S(9, None, "in our habitation within us.")],
            "9": [S(9, "How? The word of his faith,")],
        },
        17: {
            "1": [V(1, drop=[" [of the matters pertaining unto salvation and so failed in my desire]"])],
        },
        19: {
            "6": [S(6, None, "without God.")],
            "7": [S(6, "Thou shalt not be double minded"), V(7)],
            "10": [S(10, None, "thou shalt seek out day by day"), M("corr"), S(10, "either laboring by word")],
            "12": [S(12, None, "with an evil conscience."), M("corr")],
        },
        21: {
            "9": [S(9, None, "so far as I was able,"), M("corr"), S(9, "Fare ye well,", "be with your spirit.")],
        },
    },
}

# What the scribe's heading (Greek verse 0) must read, letters only, so a changed Greek is noticed.
HEADING_GREEK = {5: "οραϲιϲβ", 9: "οραϲιϲγ", 22: "οραϲιϲδ", 25: "αποκαλυψειϲε", 26: "εντοληα", 27: "εντοληβ"}

# (book, chapter, old section id) -> (new section id, new original_ref)
RENAME = {
    ("hermas", 65, "65.1-5"): ("65.5", "Shepherd of Hermas 65:5"),
    ("hermas", 66, "66.6-7"): ("66.6", "Shepherd of Hermas 66:6"),
    ("hermas", 91, "91.1-5"): ("91.4-5", "Shepherd of Hermas 91:4-5"),
    ("hermas", 92, "92.6-7"): ("92.6", "Shepherd of Hermas 92:6"),
}

# Where Lightfoot counts the verses differently the note is written by the script from SPEC, except
# for these chapters: a sentence here is used instead, and None means no sentence (NOTES explains it).
DIVISION = {
    ("hermas", 9): None,
    ("hermas", 22): None,
    ("hermas", 67): "The Codex Sinaiticus Project divides this chapter into 18 verses where Lightfoot has 16: "
                    "its verses 10 and 11 are his verse 10, its 12 and 13 are his 11, and its 14 to 18 are his "
                    "12 to 16. The English carries the Greek verse numbers.",
    ("barnabas", 9): "The Codex Sinaiticus Project divides this chapter into 9 verses where Lightfoot has 8: "
                     "its verses 2 and 3 and the first sentence of its 4 are his verse 2, the rest of its 4 is "
                     "his 3, and its 5 to 9 are his 4 to 8. The English carries the Greek verse numbers.",
}

WRONG_CHAPTER = ("The English is Lightfoot's text of this chapter; before this check his following chapter "
                 "stood here by mistake.")

# Extra sentences. Key: (book, chapter, Greek verse label) = the section holding that verse;
# (book, chapter, None) = every section of the chapter.
NOTES = {
    ("hermas", 5, "0"): "Verse 0 is the heading the scribe wrote above the chapter; the English names it in a bracket.",
    ("hermas", 9, "0"): "Verse 0 is the heading the scribe wrote above the chapter; Lightfoot's opening words "
                        "translate it, so they stand under verse 0 and the rest of his sentence under verse 1.",
    ("hermas", 10, "8"): "In verse 8 the scribe's eye went from one mention of the tower to the next; of the "
                         "clause passed over only the Greek for \"were lying\" is on the page, and those two "
                         "words are not kept in the English.",
    ("hermas", 13, None): WRONG_CHAPTER,
    ("hermas", 14, "5"): "In verse 5 the Greek has \"riches\" once where the English has it twice.",
    ("hermas", 22, "0"): "Verse 0 is the heading the scribe wrote above the chapter; Lightfoot's opening words "
                         "translate it, so they stand under verse 0 and the rest of his sentence under verse 1.",
    ("hermas", 25, "0"): "Verse 0 is the heading the scribe wrote above the chapter; the English names it in a "
                         "bracket (Lightfoot calls this part Vision 5).",
    ("hermas", 26, "0"): "Verse 0 is the heading the scribe wrote above the chapter; the English names it in a "
                         "bracket (Lightfoot's word is Mandate).",
    ("hermas", 27, "0"): "Verse 0 is the heading the scribe wrote above the chapter; the English names it in a "
                         "bracket (Lightfoot's word is Mandate).",
    ("hermas", 27, "7"): "Of verse 7 only the last word can be read, below two lines now gone from the head of the column.",
    ("hermas", 65, "5"): "The leaves before this page are gone, so the chapter begins here in verse 5.",
    ("hermas", 65, "7"): "Verse 7 ends with the scribe's heading for the next parable, named in a bracket.",
    ("hermas", 66, "6"): "The end of verse 6 and the whole of verse 7 went with the torn lower corner of the leaf.",
    ("hermas", 67, "11"): "Verses 12 and 13 stood in the twelve lines torn from the foot of column 2.",
    ("hermas", 91, "4"): "The leaves before this page are gone, so the chapter begins here in verse 4.",
    ("hermas", 91, "6"): "The last four Greek words of verse 6 are not in Lightfoot's text and have no English.",
    ("hermas", 92, None): WRONG_CHAPTER,
    ("hermas", 95, "5"): "At the start of verse 5 the scribe wrote the closing words of verse 4 a second time; "
                         "they are not repeated in the English.",
    ("barnabas", 16, "8"): "In verse 8 the scribe wrote a few words of verse 7 a second time by mistake; they "
                           "have no English.",
}

# The entry's closing "Numbering:" remark. None = take the old remark away and put nothing in its place.
INTRO = {
    ("hermas", 5): "Greek verse 0 is the heading the scribe wrote above this chapter. The English names it in a bracket.",
    ("hermas", 9): "Greek verse 0 is the heading the scribe wrote above this chapter. Lightfoot's opening words "
                   "translate it, so they stand under verse 0.",
    ("hermas", 13): None,
    ("hermas", 22): "Greek verse 0 is the heading the scribe wrote above this chapter. Lightfoot's opening words "
                    "translate it, so they stand under verse 0.",
    ("hermas", 25): "Greek verse 0 is the heading the scribe wrote above this chapter. The English names it in a bracket.",
    ("hermas", 26): "Greek verse 0 is the heading the scribe wrote above this chapter. The English names it in a bracket.",
    ("hermas", 27): "Greek verse 0 is the heading the scribe wrote above this chapter. The English names it in a bracket.",
    ("hermas", 65): "The leaves before this page are gone, so the Greek of this chapter begins partway through "
                    "verse 5. The English begins at the same point.",
    ("hermas", 66): "The lower corner of this leaf is torn away, so the Greek breaks off in verse 6 and verse 7 "
                    "is gone. The English stops where the Greek stops.",
    ("hermas", 67): "The Codex Sinaiticus Project divides this chapter into 18 verses where Lightfoot has 16: its "
                    "verses 10 and 11 are his verse 10, its 12 and 13 are his 11, and its 14 to 18 are his 12 to "
                    "16. The English carries the Greek verse numbers. Verses 12 and 13 went with the torn corner "
                    "of the leaf.",
    ("hermas", 68): "The leaf after this page is gone, so the Greek breaks off in verse 5. The English stops at "
                    "the same point, and verses 6 to 9 are not given.",
    ("hermas", 91): "The leaves before this page are gone, so the Greek of this chapter begins partway through "
                    "verse 4. The English begins at the same point.",
    ("hermas", 92): None,
    ("barnabas", 1): "The Codex Sinaiticus Project counts the last sentence of Lightfoot's verse 7 as verse 8. "
                     "The English carries the Greek verse numbers.",
    ("barnabas", 9): "The Codex Sinaiticus Project divides this chapter into 9 verses where Lightfoot has 8: its "
                     "verses 2 and 3 and the first sentence of its 4 are his verse 2, the rest of its 4 is his 3, "
                     "and its 5 to 9 are his 4 to 8. The English carries the Greek verse numbers.",
}

# Hermas 13: a record of "13:6-7" as verses missing from the codex came from the wrong chapter having
# stood here (Lightfoot's next chapter has seven verses; this one has five). It is taken out.
FALSE_RECORD = {("hermas", 13): "Shepherd of Hermas 13:6-7"}

AUTO = {
    "begin": "the page begins partway through the verse, and the English begins at the same point.",
    "lost": "the English keeps only what can still be read on the damaged page.",
    "break": "the page breaks off partway through the verse, and the English stops at the same point.",
    "omit": "words that Lightfoot translates from other copies are not in this one and are left out of the English.",
    "corr": "words that a corrector added on the page are left out of the English, because the Greek given "
            "here is the scribe's own text.",
    "drop": "words that Lightfoot set in brackets are not in the Greek given here and are removed.",
}
AUTO_ORDER = ["begin", "lost", "break", "omit", "corr", "drop"]

_LF = {}


def lightfoot(book, ch, n, where):
    if book not in _LF:
        _LF[book] = load_lightfoot(SOURCE[book], book)
    t = (_LF[book].get(ch) or {}).get(n)
    if not t:
        raise TableError(f"{where}: Lightfoot has no verse {ch}:{n} in data/sources/{SOURCE[book]}")
    end = SOURCE_END.get((book, ch, n))
    if end:
        if end not in t:
            raise TableError(f"{where}: the closing words {end!r} are not in Lightfoot {ch}:{n}")
        t = t[: t.index(end) + len(end)]
    return t.strip()


def piece_text(book, ch, p, where):
    if p[0] == "mark":
        return MARK[p[1]]
    if p[0] == "head":
        return f"<em>[{p[1]}]</em>"
    _, n, a, b, nth, drop, _glue = p
    t = lightfoot(book, ch, n, where)
    start, end = 0, len(t)
    if a is not None:
        if nth == 1 and t.count(a) != 1:
            raise TableError(f"{where}: expected {a!r} once in Lightfoot {ch}:{n}, found it {t.count(a)} times")
        pos = -1
        for _ in range(nth):
            pos = t.find(a, pos + 1)
            if pos < 0:
                raise TableError(f"{where}: {a!r} does not come {nth} times in Lightfoot {ch}:{n}")
        start = pos
    if b is not None:
        q = t.find(b, start)
        if q < 0:
            raise TableError(f"{where}: {b!r} is not in Lightfoot {ch}:{n}" + (" after the start string" if a else ""))
        end = q + len(b)
    out = t[start:end]
    for dstr in drop:
        if out.count(dstr) != 1:
            raise TableError(f"{where}: expected {dstr!r} once in this part of Lightfoot {ch}:{n}, "
                             f"found it {out.count(dstr)} times")
        out = out.replace(dstr, "")
    out = out.strip()
    if not out:
        raise TableError(f"{where}: nothing left of Lightfoot {ch}:{n}")
    return out


def pieces_for(book, ch, label):
    spec = SPEC[book].get(ch, {}).get(label)
    if spec is not None:
        return spec
    if not label.isdigit() or label == "0":
        raise TableError(f"{book} {ch}: Greek verse {label!r} has no entry in SPEC and is not a plain verse number")
    return [V(int(label))]


def verse_english(book, ch, label):
    where = f"{book} {ch}:{label}"
    out = ""
    for p in pieces_for(book, ch, label):
        t = piece_text(book, ch, p, where)
        glue = p[0] == "lf" and p[6]
        out += t if (not out or glue) else " " + t
    return out


def verses_phrase(labels):
    if len(labels) == 1:
        return f"Verse {labels[0]}"
    return "Verses " + ", ".join(labels[:-1]) + " and " + labels[-1]


def division_of(label, spec):
    """None if the verse is Lightfoot's verse of the same number (whole, or cut and marked);
    otherwise words for what it is made of."""
    lf = [p for p in spec if p[0] == "lf"]
    marked = any(p[0] == "mark" for p in spec)
    own = int(label)
    if all(p[1] == own for p in lf) and (marked or all(p[2] is None and p[3] is None for p in lf)):
        return None
    if not lf:
        return None
    words = []
    for _, n, a, b, _nth, _drop, _glue in lf:
        if (a is None and b is None) or (n == own and marked):
            w = f"his verse {n}"
        elif a is None:
            w = f"the first part of his verse {n}"
        elif b is None:
            w = f"the last part of his verse {n}"
        else:
            w = f"part of his verse {n}"
        if w not in words:
            words.append(w)
    return " and ".join(words)


def section_note(book, ch, labels):
    """The sentences this script adds to a section's scan_note."""
    out = []
    specs = {g: pieces_for(book, ch, g) for g in labels}
    divided = [(g, division_of(g, specs[g])) for g in labels if g != "0" or (book, ch) not in DIVISION]
    divided = [(g, w) for g, w in divided if w]
    if divided:
        if (book, ch) in DIVISION:
            if DIVISION[(book, ch)]:
                out.append(DIVISION[(book, ch)])
        else:
            out.append("Lightfoot divides the verses differently here: "
                       + "; ".join(f"verse {g} is {w}" for g, w in divided)
                       + ". The English carries the Greek verse numbers.")
    kinds = {k: [] for k in AUTO_ORDER}
    for g in labels:
        for p in specs[g]:
            if p[0] == "mark" and g not in kinds[p[1]]:
                kinds[p[1]].append(g)
            if p[0] == "lf" and p[5] and g not in kinds["drop"]:
                kinds["drop"].append(g)
    for k in AUTO_ORDER:
        if kinds[k]:
            out.append(f"{verses_phrase(kinds[k])}: {AUTO[k]}")
    if (book, ch, None) in NOTES:
        out.append(NOTES[(book, ch, None)])
    for g in labels:
        if (book, ch, g) in NOTES:
            out.append(NOTES[(book, ch, g)])
    return out


NUM_P = re.compile(r"<p><strong>Numbering:</strong>(.*?)</p>", re.S)


def fix_intro(intro, book, ch):
    if (book, ch) not in INTRO or not intro:
        return intro
    # the first Numbering paragraph of Hermas ("Chapter N in the continuous numbering ...") stays
    out = NUM_P.sub(lambda m: m.group(0) if m.group(1).strip().startswith("Chapter ") else "", intro)
    new = INTRO[(book, ch)]
    if new:
        out += f"<p><strong>Numbering:</strong> {new}</p>"
    return out


def fix_entry(book, ch, d):
    """Mutates d. Returns [(section id or '', what changed)]."""
    changes = []
    false_ref = FALSE_RECORD.get((book, ch))
    for s in d.get("translation") or []:
        sid = str(s.get("section"))
        what = []
        new = RENAME.get((book, ch, sid))
        if new:
            s["section"], s["original_ref"] = new
            what.append(f"renamed from {sid}")
            sid = new[0]
        _, gvs = split_verses(s.get("original_text"))
        labels = [lab for _, lab, _ in gvs]
        if not labels:
            raise TableError(f"{book} {ch} section {sid}: the Greek has no verse numbers")
        if all(marker_of(body) for _, _, body in gvs):
            # no Greek at all (an importer re-run can bring such a section back): strict_three_parts.py,
            # which runs next in the build, takes the section out
            if what:
                changes.append((sid, ", ".join(what)))
            continue
        for _, lab, body in gvs:
            if lab == "0":
                got = "".join(c for c in plain(body) if c.isalpha())
                if got != HEADING_GREEK.get(ch):
                    raise TableError(f"{book} {ch}: Greek verse 0 reads {plain(body)!r}, not the heading SPEC expects")
        text = " ".join(f"<sup>{lab}</sup>{verse_english(book, ch, lab)}" for lab in labels)
        if text != s.get("text"):
            s["text"] = text
            what.append("English")
        note = s.get("scan_note") or ""
        base = note.split(LEAD)[0].rstrip()
        if false_ref:
            base = re.sub(r"\s*" + re.escape(false_ref) + r":.*$", "", base, flags=re.S).rstrip()
        add = section_note(book, ch, labels)
        note2 = (base + " " + LEAD + " ".join(add)).strip() if add else base
        if note2 != note:
            s["scan_note"] = note2
            what.append("note")
        if what:
            changes.append((sid, ", ".join(what)))
    intro = d.get("introduction")
    intro2 = fix_intro(intro, book, ch)
    if intro2 != intro:
        d["introduction"] = intro2
        changes.append(("", "introduction: Numbering remark"))
    if false_ref:
        tn = d.get("translator_notes")
        if isinstance(tn, list) and any(str(x).startswith(false_ref + ":") for x in tn):
            d["translator_notes"] = [x for x in tn if not str(x).startswith(false_ref + ":")]
            changes.append(("", f"translator_notes: record of {false_ref} removed"))
        v = d.get("verification") or {}
        k = "sections_removed_not_in_manuscript"
        if false_ref in (v.get(k) or []):
            v[k] = [x for x in v[k] if x != false_ref]
            if not v[k]:
                del v[k]
            changes.append(("", f"verification: record of {false_ref} removed"))
    return changes


def self_test(book, ch, d):
    """English and Greek verse numbers must be the same in every section. Returns a list of failures."""
    bad = []
    for s in d.get("translation") or []:
        sid = str(s.get("section"))
        where = f"verified-sinaiticus-{book}-{ch} section {sid}"
        g = [lab for _, lab, _ in split_verses(s.get("original_text"))[1]]
        ev = split_verses(s.get("text"))[1]
        e = [lab for _, lab, _ in ev]
        for lab in e:
            if lab not in g:
                bad.append(f"{where}: English verse {lab} has no Greek verse {lab}")
        for lab in g:
            if lab not in e:
                bad.append(f"{where}: Greek verse {lab} has no English")
        if len(set(e)) != len(e):
            bad.append(f"{where}: an English verse number comes twice")
        for _, lab, body in ev:
            if not plain(body):
                bad.append(f"{where}: English verse {lab} is empty")
        m = re.fullmatch(r"(\d+)\.(\d+)(?:-(\d+))?", sid)
        if not m or int(m.group(1)) != ch:
            bad.append(f"{where}: unexpected section label")
        elif g and (g[0] != m.group(2) or g[-1] != (m.group(3) or m.group(2))):
            bad.append(f"{where}: label does not match its Greek verses {g[0]} to {g[-1]}")
        for k in ("text", "scan_note"):
            if "\u2014" in (s.get(k) or ""):
                bad.append(f"{where}: em dash in {k}")
        if (s.get("text") or "") != (s.get("text") or "").strip():
            bad.append(f"{where}: English has space at its start or end")
    if "\u2014" in (d.get("introduction") or ""):
        bad.append(f"verified-sinaiticus-{book}-{ch}: em dash in the introduction")
    return bad


def table_counts():
    c = {k: 0 for k in AUTO_ORDER}
    c.update(divided=0, heading=0)
    for book in SPEC:
        for ch, verses in SPEC[book].items():
            for g, spec in verses.items():
                for k in AUTO_ORDER[:-1]:
                    if any(p == ("mark", k) for p in spec):
                        c[k] += 1
                if any(p[0] == "lf" and p[5] for p in spec):
                    c["drop"] += 1
                if any(p[0] == "head" for p in spec):
                    c["heading"] += 1
                if g != "0" and division_of(g, spec):
                    c["divided"] += 1
    return c


def main():
    check = "--check" in sys.argv
    changed = {b: [0, 0] for b in CHAPTERS}      # book -> [entries, sections]
    renamed, failures, lines, pending = [], [], [], []
    for book, chapters in CHAPTERS.items():
        for ch in chapters:
            f = PUB / f"verified-sinaiticus-{book}-{ch}.json"
            if not f.exists():
                raise TableError(f"missing entry {f.name}")
            raw = f.read_text(encoding="utf-8")
            d = json.loads(raw)
            ch_changes = fix_entry(book, ch, d)
            out = json.dumps(d, ensure_ascii=False, indent=2)
            failures += self_test(book, ch, d)
            if out != raw:
                changed[book][0] += 1
                changed[book][1] += sum(1 for sid, _ in ch_changes if sid)
                for sid, what in ch_changes:
                    lines.append(f"{f.stem}  " + (f"§{sid}: {what}" if sid else what))
                    if "renamed" in what:
                        renamed.append(f"{f.stem}: {what.split(',')[0].replace('renamed from ', '')} -> {sid}")
                if not ch_changes:
                    lines.append(f"{f.stem}  file rewritten (formatting only)")
                pending.append((f, out))
    if failures:
        print("SELF-TEST FAILED (nothing was written):")
        for x in failures:
            print("  " + x)
        sys.exit(2)
    if not check:
        for f, out in pending:
            f.write_text(out, encoding="utf-8")
        # the self-test again, on the files as they now stand on disk
        for book, chapters in CHAPTERS.items():
            for ch in chapters:
                f = PUB / f"verified-sinaiticus-{book}-{ch}.json"
                failures += self_test(book, ch, json.loads(f.read_text(encoding="utf-8")))
        if failures:
            print("SELF-TEST FAILED on the written files:")
            for x in failures:
                print("  " + x)
            sys.exit(2)
    if check or "-v" in sys.argv:
        for x in lines:
            print(x)
    c = table_counts()
    n_sec = sum(len(json.loads(dict(pending).get(f, None) or f.read_text(encoding="utf-8"))["translation"])
                for f in (PUB / f"verified-sinaiticus-{b}-{ch}.json" for b in CHAPTERS for ch in CHAPTERS[b]))
    print("fix_sinaiticus_apostolic: the tables hold")
    print(f"  verses cut where the page is damaged ............ {c['lost']}")
    print(f"  verses cut where the page begins or breaks off .. {c['begin'] + c['break']}")
    print(f"  verses cut where this copy lacks words .......... {c['omit']}")
    print(f"  verses cut where a corrector added the words .... {c['corr']}")
    print(f"  verses with Lightfoot's bracketed words removed . {c['drop']}")
    print(f"  verses numbered as the Greek, not as Lightfoot .. {c['divided']}")
    print(f"  headings (Greek verse 0, and Hermas 65:7) ....... {c['heading']}")
    print(f"  sections renamed ................................ {len(RENAME)}")
    print(f"  introductions with the Numbering remark set ..... {len(INTRO)}")
    for b in CHAPTERS:
        print(f"  {BOOKNAME[b]}: {changed[b][1]} section(s) in {changed[b][0]} entr"
              f"{'y' if changed[b][0] == 1 else 'ies'} {'would change' if check else 'changed'} in this run")
    for x in renamed:
        print(f"  renamed: {x}")
    print(f"  self-test passed: English and Greek verse numbers agree in all {n_sec} sections of "
          f"{sum(len(v) for v in CHAPTERS.values())} entries")
    n = sum(v[0] for v in changed.values())
    if check and n:
        print(f"  {n} entr{'y' if n == 1 else 'ies'} would change (check only, nothing written)")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except TableError as e:
        print(f"fix_sinaiticus_apostolic: STOPPED: {e}")
        sys.exit(2)
