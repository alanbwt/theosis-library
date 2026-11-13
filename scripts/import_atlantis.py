#!/usr/bin/env python3
"""
import_atlantis.py — ancient testimonia on Atlantis outside Plato's Timaeus and Critias (which are
the collections plato-timaeus and plato-critias), one entry per passage, every section linked to
the manuscript page(s) that carry it.

Uses the builder, text helpers and the Pliny passage defined in import_hyperborea.py; source texts
are cached in data/sources/hyperborea/ (shared Perseus and Gutenberg files) and
data/sources/atlantis/ (LacusCurtius Diodorus book 3, Stanley's Aelian).

Chain of evidence: as in import_hyperborea.py. Every folio/line position was read on the page images
and is quoted in the section's scan_note.

Plutarch, Solon 26 and 31-32 (added 2026-11-12):
  SCAN     Paris, BnF, grec 1671 (Plutarch A, copied 1296), volume I, colour images via the BnF IIIF
           service (openapi.bnf.fr, ark:/12148/btv1b525011326). The BnF description in the manifest gives
           the start folios of every Life (Solon fol. 10, Publicola fol. 15); fol. 13v, 14v and 15r were read
           line by line (lines counted on each column; 55 lines to a full column). Positions in PLUT_PLACE.
  ORIGINAL Perrin's Greek (Loeb 1914), Perseus tlg0007.tlg007.perseus-grc2 (CC BY-SA 4.0).
  ENGLISH  Perrin's translation, Loeb vol. 1 (1914), public domain; transcribed from the archive.org scan of
           the 1914 printing (plutarchslives00cohogoog, title page MCMXIV, pp. 477-479, 493-499) and checked
           against the page images. Perseus' English (perseus-eng2) drops the quotation marks and changes the
           spelling (e.g. "honor", "Hercleides"), so it was not used. Perrin's footnotes are omitted.

Usage:
    python3 scripts/import_atlantis.py [--force]
"""
import argparse
import html as H
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_hyperborea as hb  # noqa: E402

COLLECTION = {
    "key": "atlantis",
    "prefix": "verified-atlantis-",
    "label": "Atlantis: the ancient testimonia",
    "group": "Greece",
    "date_sort": -355,
    "author_name": "Greek and Latin writers after Plato, 5th c. BCE - 3rd c. AD (medieval manuscripts)",
    "source_url": "https://www.perseus.tufts.edu/",
    "critical_edition": "Perseus editions named per passage",
    "translator_name": "Public-domain translators named per passage",
    "original_lang_label": "Greek / Latin",
    "original_lang_code": "grc",
    "edition_label": "",
    "search_terms": "atlantis atlantes atlantians atlas plato solon posidonius strabo pliny diodorus meropis theopompus plutarch sais critias",
    "description": ("Ancient passages on Atlantis and the peoples of Atlas outside Plato's own dialogues, each shown on the "
                    "medieval manuscript page that carries it. Plato's Timaeus and Critias are separate collections."),
}

# ------------------------------------------------------------------ Plutarch, Solon 26 and 31-32
GR1671 = "https://openapi.bnf.fr/iiif/image/v3/ark:/12148/btv1b525011326/f"
GR1671_MS = {
    "scan_source": ("Bibliothèque nationale de France, Gallica https://gallica.bnf.fr/ark:/12148/btv1b525011326 (IIIF via "
                    "openapi.bnf.fr; colour images of both volumes under one manifest; image 38 = vol. I fol. 13v, image 40 = "
                    "fol. 14v, image 41 = fol. 15r)"),
    "license": hb.BNF_LICENSE,
    "manuscript": ("Paris, BnF, grec 1671 (Plutarch, Lives, siglum A), parchment, two volumes of 272 and 220 fol., copied in 1296 "
                   "(BnF catalogue); the Life of Solon is vol. I fol. 10r-15r, two columns to the page"),
    "mapping": ("Own visual check: the start folio of the Life from the BnF description (Solon fol. 10, Publicola fol. 15); every "
                "section's first and last words read on the page images and their line numbers counted in the column (55 lines in "
                "a full column on fol. 13v and 14v); see each scan_note"),
    "urls": ["https://gallica.bnf.fr/ark:/12148/btv1b525011326", "http://archivesetmanuscrits.bnf.fr/ark:/12148/cc218013",
             "https://openapi.bnf.fr/iiif/presentation/v3/ark:/12148/btv1b525011326/manifest.json"],
}
GR1671_IMAGES = {
    "13v": {"file": "bnf-gr1671-f13v.jpg", "service": GR1671 + "38", "width": 1900, "caption": "Paris gr. 1671 vol. I fol. 13v"},
    "14v": {"file": "bnf-gr1671-f14v.jpg", "service": GR1671 + "40", "width": 1900, "caption": "Paris gr. 1671 vol. I fol. 14v"},
    "15r": {"file": "bnf-gr1671-f15r.jpg", "service": GR1671 + "41", "width": 1900, "caption": "Paris gr. 1671 vol. I fol. 15r"},
}

# Perrin's English, Loeb vol. 1 (1914), from the 1914 printing (archive.org plutarchslives00cohogoog), checked against the
# page images; divided at the Perseus section breaks. Verse lines are separated by newlines.
PERRIN_SOLON = {
    "26.1": ("In the first place, then, he went to Egypt, and lived, as he himself says,\n"
             "“Where Nile pours forth his floods, near the Canobic shore.”\n"
             "He also spent some time in studies with Psenophis of Heliopolis and Sonchis of Saïs, who were very learned priests. "
             "From these, as Plato says, he heard the story of the lost Atlantis, and tried to introduce it in a poetical form to the Greeks."),
    "26.2": ("Next he sailed to Cyprus, and was greatly beloved of Philocyprus, one of the kings of the island. This prince had a small "
             "city, founded by Demophon, the son of Theseus, and lying near the river Clarius, in a position which was strong, but "
             "otherwise incommodious and sorry. Solon therefore persuaded him to remove the city to the fair plain which lay below it, "
             "and make it more spacious and pleasant."),
    "26.3": ("He also remained and took charge of the new city’s consolidation, and helped to arrange it in the best possible manner "
             "both for convenience of living and for safety. The result was that many colonists flocked to Philocyprus, and he was the "
             "envy of the other kings. He therefore paid Solon the honour of naming the new city after him, and called it Soli; its "
             "name had been Aipeia."),
    "26.4": ("Solon himself also makes mention of this consolidation. In his elegies, namely, he addresses Philocyprus, and says:—\n"
             "“Now mayest thou long time be lord and master for the Solii here,\n"
             "Dwelling in this city thyself, and thy family after thee;\n"
             "But may I and my swift ship, as we leave this storied isle,\n"
             "Be brought upon our way in safety by Cypris of the violet crown.\n"
             "Upon this settlement of thine may she bestow favour and glory;\n"
             "And upon me an auspicious return to my fatherland.”"),
    "31.1": ("In view of this, many warned him that the tyrant would put him to death, and asked him on what he relied that he was so "
             "lost to all sense, to which he answered, “My old age.” However, when Peisistratus had become master of the situation, he "
             "paid such court to Solon by honouring him, showing him kindness, and inviting him to his palace, that Solon actually "
             "became his counsellor and approved of many of his acts. For he retained most of Solon’s laws, observing them first "
             "himself, and compelling his friends to do so."),
    "31.2": ("For instance, he was summoned before the Areiopagus on a charge of murder, when he was already tyrant, and presented "
             "himself there to make his defence in due form, but his accuser did not put in an appearance. He also made other laws "
             "himself, one of which provides that those who are maimed in war shall be maintained at the public charge. But "
             "Heracleides says that even before that Solon had caused a decree to be passed to this effect in the case of Thersippus, "
             "who had been so maimed, and that Peisistratus was following his example. Moreover, Theophrastus writes that the law "
             "against idleness, in consequence of which the country became more productive and the city more tranquil, was not made "
             "by Solon, but by Peisistratus."),
    "31.3": ("Now Solon, after beginning his great work on the story or fable of the lost Atlantis, which, as he had heard from the "
             "learned men of Saïs, particularly concerned the Athenians, abandoned it, not for lack of leisure, as Plato says, but "
             "rather because of his old age, fearing the magnitude of the task. For that he had abundant leisure, such verses as these "
             "testify:—\n"
             "“But I grow old ever learning many things;”\n"
             "and again,\n"
             "“But now the works of the Cyprus-born goddess are dear to my soul,\n"
             "Of Dionysus, too, and the Muses, which impart delights to men.”"),
    "32.1": ("Plato, ambitious to elaborate and adorn the subject of the lost Atlantis, as if it were the soil of a fair estate "
             "unoccupied, but appropriately his by virtue of some kinship with Solon, began the work by laying out great porches, "
             "enclosures, and courtyards, such as no story, tale, or poesy ever had before."),
    "32.2": ("But he was late in beginning, and ended his life before his work. Therefore the greater our delight in what he actually "
             "wrote, the greater is our distress in view of what he left undone. For as the Olympieium in the city of Athens, so the "
             "tale of the lost Atlantis in the wisdom of Plato is the only one among many beautiful works to remain unfinished."),
    "32.3": ("Well, then, Solon lived on after Peisistratus had made himself tyrant, as Heracleides Ponticus states, a long time; but "
             "as Phanias of Eresos says, less than two years. For it was in the archonship of Comeas that Peisistratus began his "
             "tyranny, and Phanias says that Solon died in the archonship of Hegestratus, the successor of Comeas."),
    "32.4": ("The story that his body was burned and his ashes scattered on the island of Salamis is strange enough to be altogether "
             "incredible and fabulous, and yet it is given by noteworthy authors, and even by Aristotle the philosopher."),
}

# Positions read on the BnF images (full pages at 1806 px and full-resolution column crops); line numbers counted down the column.
PLUT_PLACE = {
    "26.1": ("fol. 13v col. b lines 26-33", ["13v"],
             "26.1 begins in fol. 13v col. b line 26, after the end of 25.6 ‹τοὺς νόμους αὐτοῖς ἐσεσθαι συνέθετο›: ‹πρῶτον μὲν οὖν εἰς "
             "αἴγυπτον›; line 28 is the verse ‹νείλου ἐπὶ προχοῇσι κανωβίδος ἐγγύθεν ἀκτῆς› (marked by a sign in the margin); the words "
             "‹τὸν ἀτλαν|τικὸν ἀκούσας λόγον ὡς πλάτων φησὶν› run over lines 31-32, beside a note in red in the left margin; the section ends "
             "in line 33, ‹ἐξενεγκεῖν ἐς τοὺς ἕλληνας›."),
    "26.2": ("fol. 13v col. b lines 34-41", ["13v"],
             "26.2 begins at the start of fol. 13v col. b line 34, ‹ἔπειτα πλεύσας εἰς κύπρον ἠγαπήθη διαφερόντως›, and ends in line 41, "
             "‹καὶ μείζονα κατασκευάσαι›."),
    "26.3": ("fol. 13v col. b lines 41-47", ["13v"],
             "26.3 begins in fol. 13v col. b line 41, ‹καὶ παρὼν ἐπεμε|λήθη τοῦ συνοικισμοῦ›, and ends in line 47, ‹σόλους "
             "προσηγόρευσε›."),
    "26.4": ("fol. 13v col. b lines 47-54", ["13v"],
             "26.4 begins in fol. 13v col. b line 47, ‹καὶ αὐτὸς | δὲ μέμνηται τοῦ συνοικισμοῦ›; Solon's elegiac lines (‹νῦν δέ φησι σὺ μὲν "
             "| σολίοισι πολὺν χρόνον›, lines 49-54) are written as prose, with a sign in the margin beside each line; the section ends in "
             "line 54, ‹πατρίδ' ἐς ἡμετέρην›, followed in the same line by 27.1 ‹τὴν δὲ πρὸς›; line 55, the last of the column, begins "
             "‹κροῖσον›."),
    "31.1": ("fol. 14v col. b lines 22-32", ["14v"],
             "31.1 begins at the end of fol. 14v col. b line 22, after the verse ‹καὶ διὰ ταῦτα κακὴν ἔσχετε δουλοσύνην›: ‹ἐπὶ›; line 23 "
             "reads ‹τούτοις δὲ πολλῶν νουθετούντων αὐτὸν ὡς ἀποθα-›, line 25 ends with Solon's answer ‹τῷ γήρᾳ εἶπεν›; the section ends "
             "in line 32, ‹καὶ τοὺς φίλους | ἀναγκάζων›."),
    "31.2": ("fol. 14v col. b lines 32-43", ["14v"],
             "31.2 begins in fol. 14v col. b line 32, ‹ὅς γε καὶ φόνου προσκληθεὶς εἰς ἄ|ρειον πάγον›; line 40 begins with an enlarged "
             "‹ὡς δὲ θεόφραστος ἱστόρηκε›; the section ends in line 43, ‹ἠρεμαιοτέ|ραν ἐποίησεν›."),
    "31.3": ("fol. 14v col. b lines 43-52", ["14v"],
             "31.3 begins in fol. 14v col. b line 43, ‹ὁ δὲ σόλων ἁψάμενος μεγάλης›; line 44 reads ‹τῆς περὶ τὸν ἀτλαντικὸν λόγον ἢ "
             "μῦθον πραγματεί-›; the two verse quotations (lines 50-52) carry signs in the margin; the section ends in line 52, ‹ἃ "
             "τίθησ' ἀνδράσιν εὐφροσύνας›."),
    "32.1": ("fol. 14v col. b lines 53-55 and fol. 15r col. a lines 1-3", ["14v", "15r"],
             "32.1 begins at the start of fol. 14v col. b line 53, ‹ὡς δὲ χώρας καλῆς ἔδαφος ὁ πλάτων ἔ|ρημον›; the column ends in line "
             "55 with ‹ἐξεργάσασθαι καὶ διακοσμῆσαι φιλοτιμούμενος›; fol. 15r col. a (folio number 15 read) begins ‹τὴν ἀτλαντικὴν "
             "ὑπόθεσιν›, and the section ends in line 3, ‹οὐδὲ μῦθος οὐδὲ ποίησις›."),
    "32.2": ("fol. 15r col. a lines 3-9", ["15r"],
             "32.2 begins at the end of fol. 15r col. a line 3, ‹ὀ|ψὲ δὲ ἀρξάμενος›; lines 7-8 read ‹οὕτως ἡ πλάτω|νος σοφία τὸν "
             "ἀτλαντικὸν ἐν πολλοῖς καλοῖς›; the section ends in line 9, ‹ἔργον ἀτελὲς ἔσχηκεν›."),
    "32.3": ("fol. 15r col. a lines 9-15", ["15r"],
             "32.3 begins in fol. 15r col. a line 9, ‹ἐπεβίωσε δ' οὖν ὁ σόλων›, and ends in line 15, ‹τοῦ μετὰ κω|μίαν ἄρξαντος›."),
    "32.4": ("fol. 15r col. a lines 15-20", ["15r"],
             "32.4 begins in fol. 15r col. a line 15, ‹ἡ δὲ διασπορὰ κατα|καυθέντος αὐτοῦ›, and ends in line 20, ‹τοῦ φιλοσόφου›, the "
             "last words of the Life, followed by a stichometric note; below a rule the Life of Publicola begins with a large initial "
             "and a title in red."),
}


def perrin_html(text):
    """Perrin's English: prose paragraphs and verse lines, one <p> per line of the text above."""
    return "\n".join(f"<p>{H.escape(t, quote=False)}</p>" for t in text.split("\n"))


def plutarch_solon():
    g = hb.SRC_ATL / "tlg0007.tlg007.perseus-grc2.xml"
    if not g.exists():
        hb.cached(g.name, "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0007/tlg007/"
                  "tlg0007.tlg007.perseus-grc2.xml", hb.SRC_ATL)
    secs = []
    for ref, (where, keys, note) in PLUT_PLACE.items():
        ch, n = ref.split(".")
        greek = hb.para_html(hb.cts_text(g, ch, n, levels=("chapter", "section")))
        secs.append((ref, f"Plutarch, Solon {ref}; Paris gr. 1671, {where}", greek, perrin_html(PERRIN_SOLON[ref]), keys,
                     note + " Read on the BnF colour images (full page and full-resolution crops of the column)."))
    return hb.passage(
        slug="plutarch-solon-26-31-32",
        title="Plutarch, Solon 26 and 31-32: Solon in Egypt and his unfinished poem on Atlantis",
        themes=["atlantis", "plato", "solon", "plutarch", "egypt", "sais", "critias", "greek"],
        description=("Plutarch on Solon's studies with the priests of Heliopolis and Saïs, where he heard the story of Atlantis, his "
                     "unfinished poem on it, and Plato's unfinished Critias (Solon 26, 31-32), on the manuscript Paris gr. 1671 "
                     "(1296), fol. 13v-15r."),
        source=("Paris, BnF, grec 1671 (Plutarch A, 1296) fol. 13v, 14v, 15r via Gallica (BnF IIIF) + Perrin's Greek (Perseus) + "
                "Perrin's English (Loeb 1914)"),
        intro=["<p>Plutarch of Chaeronea (c. 46-120 AD) wrote his Life of Solon in the early 2nd century AD. Two passages concern Atlantis. In "
               "chapter 26 Solon, after his legislation, travels to Egypt and studies with the priests Psenophis of Heliopolis and "
               "Sonchis of Saïs; from them, 'as Plato says', he heard the Atlantic story and tried to bring it to the Greeks in a poem. "
               "The rest of the chapter tells of his stay with Philocyprus in Cyprus. In chapters 31-32, after Peisistratus has made "
               "himself tyrant, Plutarch says that Solon gave up the poem because of his age, not for lack of leisure as Plato has it "
               "(Timaeus 21c), and that Plato, taking up the subject, began it on a grand scale but died before he finished it: like "
               "the temple of Olympian Zeus at Athens, the Atlantis story was the one unfinished work among his many fine ones. The "
               "chapters close with Solon's death.</p>",
               "<p>Plato names no priest; Plutarch names Sonchis of Saïs as Solon's teacher again in On Isis and Osiris 10. No line of "
               "a poem by Solon on Atlantis survives.</p>",
               "<p>The manuscript is Paris, Bibliothèque nationale de France, grec 1671 (siglum A in the editions of the Lives), "
               "copied in 1296, which holds all the Parallel Lives and many of the Moralia in two large volumes. Each page has two "
               "columns. Chapter 26 stands in the lower half of the second column of fol. 13v; chapters 31-32 begin in the second "
               "column of fol. 14v and end at the top of the first column of fol. 15r, where the Life of Publicola follows.</p>",
               "<p>The Greek is Perrin's Loeb text of 1914 (via Perseus), not a transcription of the manuscript. The English is "
               "Bernadotte Perrin's Loeb translation of 1914, which renders Plutarch's 'Atlantic story' as 'the story of the lost "
               "Atlantis'.</p>"],
        images=GR1671_IMAGES, sections=secs, ms=GR1671_MS,
        author_id="plutarch", era="Imperial", tradition="greek", category="historical-witness", lang_name="Greek",
        language="Greek (Perrin 1914) / English (Bernadotte Perrin 1914)", century=2,
        date_approx="c. 100-120 AD (composition); 1296 (Paris gr. 1671)",
        original_source=("Bernadotte Perrin, Plutarch's Lives I (Loeb Classical Library, 1914), Greek text, Perseus canonical-greekLit "
                         "tlg0007.tlg007.perseus-grc2"),
        original_license=hb.PERSEUS_LIC,
        translation_source=("Bernadotte Perrin, Plutarch's Lives I: Theseus and Romulus, Lycurgus and Numa, Solon and Publicola "
                            "(Loeb Classical Library; London: Heinemann, New York: Macmillan, 1914), pp. 477-479 and 493-499, "
                            "transcribed from the scan of the 1914 printing at https://archive.org/details/plutarchslives00cohogoog"),
        translation_license="public domain (published 1914)", translator="Bernadotte Perrin (1914)",
        notes=["Greek: Perrin's Loeb text (1914) via Perseus, not a transcription of the manuscript; the manuscript writes the verse "
               "quotations as prose.",
               "English: Perrin's footnotes are omitted. Perseus' digital English of the same translation was not used: it drops the "
               "quotation marks and changes some spellings.",
               "Chapters 27-30 (Croesus, Thespis, Peisistratus' rise) are not included; the chapters shown are the two passages on Atlantis "
               "and the close of the Life."],
    )


PASSAGE_BUILDERS = [hb.herodotus_4_184_185, hb.diodorus_3_53_61, hb.strabo_2_3_6, hb.pliny_2_205, plutarch_solon,
                    hb.aelian_vh_3_18]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    hb.build(COLLECTION, [f() for f in PASSAGE_BUILDERS], args.force)


if __name__ == "__main__":
    main()
