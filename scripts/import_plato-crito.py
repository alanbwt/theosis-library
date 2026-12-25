#!/usr/bin/env python3
"""
import_plato-crito.py: Plato, Crito, complete (Stephanus 43a-54e), on the Clarke Plato of 895 AD.

One entry per Stephanus page (verified-plato-crito-<page>), one section per Stephanus subsection
(43a ... 54e). Each section is linked to the manuscript page or pages that carry it.

Chain of evidence (details in scripts/import_plato_clarke_common.py, which does the work):
  1. SCAN     Oxford, Bodleian Library, MS. E. D. Clarke 39 (895 AD), fol. 20v-26r; Digital Bodleian IIIF,
              CC BY-NC 4.0. One JPEG per page, long side 2,000 px.
  2. MAPPING  PAGES below: for every manuscript page, the words of its first and last line of this
              dialogue, read on the Bodleian photograph and written here in Burnet's spelling. A word
              divided between two pages has the part that stands on the neighbouring page in ( ).
              build() stops unless the close of each page is followed at once by the opening of
              the next, and the last page closes at the last letter of the dialogue. "extra" records
              what else was seen on the page (titles, subscriptions, damage, readings that differ).
  3. GREEK    Burnet, Platonis Opera I, Perseus tlg0059.tlg003.perseus-grc2 (CC BY-SA 4.0).
  4. ENGLISH  H. N. Fowler, Plato I (Loeb, 1914), Perseus tlg0059.tlg003.perseus-eng2; public domain in the US.

Run:  python3 scripts/import_plato-crito.py [--force]      (--force downloads the page images again)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_plato_clarke_common as C  # noqa: E402

# Read on the images (crops of the IIIF pages at 3,400 px page height), page by page.
PAGES = [
    {"folio": "20v",
     "opens_dialogue": True,
     "first": "τί τηνικάδε ἀφῖξαι, ὦ Κρίτων; ἢ οὐ πρῲ ἔτι ἐστίν; πάνυ μὲν οὖν. πηνίκα",
     "last": "ἐναργὲς μὲν οὖν, ὥς γέ μοι δοκεῖ, ὦ Κρίτων. λίαν γε, ὡς ἔοικεν",
     "extra": "the text opens at the top of the page under a faded title of which περὶ πρακτέου· ἠθικός can be read"},
    {"folio": "21r",
     "first": "ἀλλʼ, ὦ δαιμόνιε Σώκρατες, ἔτι καὶ νῦν ἐμοὶ πιθοῦ καὶ σώθητι· ὡς ἐμοί",
     "last": "(Κέ)βης καὶ ἄλλοι πολλοὶ πάνυ. ὥστε, ὅπερ λέγω, μήτε ταῦτα φοβούμε(νος)"},
    {"folio": "21v",
     "first": "(φοβούμε)νος ἀποκάμῃς σαυτὸν σῶσαι, μήτε, ὃ ἔλεγες ἐν τῷ δικαστηρίῳ",
     "last": "(ἡ)μᾶς εἴτε ταῦτα πρακτέον εἴτε μή· ὡς ἐγὼ οὐ νῦν πρῶτον ἀλλὰ καὶ",
     "extra": "in the last line the manuscript reads οὐ μόνον νῦν where Burnet prints οὐ νῦν πρῶτον"},
    {"folio": "22r",
     "first": "ἀεὶ τοιοῦτος οἷος τῶν ἐμῶν μηδενὶ ἄλλῳ πείθεσθαι ἢ τῷ λόγῳ",
     "last": "(πρα)κτέον καὶ γυμναστέον καὶ ἐδεστέον γε καὶ ποτέον, ᾗ ἂν τῷ ἑνὶ δο(κῇ)"},
    {"folio": "22v",
     "first": "(δο)κῇ, τῷ ἐπιστάτῃ καὶ ἐπαΐοντι, μᾶλλον ἢ ᾗ σύμπασι τοῖς ἄλλοις. ἔστι",
     "last": "(τοῦ)το σκεπτέον, πότερον δίκαιον ἐμὲ ἐνθένδε πειρᾶσθαι ἐξιέναι μὴ"},
    {"folio": "23r",
     "first": "ἀφιέντων Ἀθηναίων ἢ οὐ δίκαιον· καὶ ἐὰν μὲν φαίνηται δίκαιον, πει(ρώμεθα)",
     "last": "Κρίτων, ἢ οὔ; οὐ δεῖ δήπου, ὦ Σώκρατες. τί δέ; ἀντικακουργεῖν κα(κῶς)"},
    {"folio": "23v",
     "first": "(κα)κῶς πάσχοντα, ὡς οἱ πολλοί φασιν, δίκαιον ἢ οὐ δίκαιον; οὐδαμῶς",
     "last": "(Σώ)κρατες. τί οὖν ἂν εἴπωσιν οἱ νόμοι· ὦ Σώκρατες, ἦ καὶ ταῦτα ὡμο(λόγητο)"},
    {"folio": "24r",
     "first": "(ὡμο)λόγητο ἡμῖν τε καὶ σοί, ἢ ἐμμενεῖν ταῖς δίκαις αἷς ἂν ἡ πόλις δικά(ζῃ)",
     "last": "(ποιητέ)ον ταῦτα, καὶ τὸ δίκαιον οὕτως ἔχει, καὶ οὐχὶ ὑπεικτέον οὐδὲ"},
    {"folio": "24v",
     "first": "ἀναχωρητέον οὐδὲ λειπτέον τὴν τάξιν, ἀλλὰ καὶ ἐν πολέμῳ καὶ ἐν",
     "last": "ἐκ τῆς πόλεως ἐξῆλθες, ὅτι μὴ ἅπαξ εἰς Ἰσθμόν, οὔτε ἄλλοσε οὐ(δαμόσε)",
     "extra": "the last line reads ἐκ τῆς πόλεως ἐξῆλθες, οὔτε ἄλλοσε οὐ; the words ὅτι μὴ ἅπαξ εἰς Ἰσθμόν are added in a small hand in the margin under it"},
    {"folio": "25r",
     "first": "(οὐ)δαμόσε, εἰ μή ποι στρατευσόμενος, οὔτε ἄλλην ἀποδημίαν ἐποιήσω",
     "last": "(ἀπολέ)σαι, σχεδόν τι δῆλον· αὐτὸς δὲ πρῶτον μὲν ἐὰν εἰς τῶν ἐγγύτατά"},
    {"folio": "25v",
     "first": "τινα πόλεων ἔλθῃς, ἢ Θήβαζε ἢ Μέγαράδε— εὐνομοῦνται γὰρ ἀμ(φότεραι)",
     "last": "οὐχὶ ἐπιμελήσονται; εἴπερ γέ τι ὄφελος αὐτῶν ἐστιν τῶν σοι φασκόν(των)"},
    {"folio": "26r",
     "short": True,
     "first": "(φασκόν)των ἐπιτηδείων εἶναι, οἴεσθαί γε χρή. ἀλλʼ, ὦ Σώκρατες, πειθόμενος",
     "last": "καὶ πράττωμεν ταύτῃ, ἐπειδὴ ταύτῃ ὁ θεὸς ὑφηγεῖται",
     "extra": "the Crito ends in line 22 of the page, followed by the subscription ΚΡΙΤΩΝ Η ΠΕΡΙ ΠΡΑΚΤΕΟΥ and an ornamental rule; the title and first six lines of the Phaedo fill the rest of the page"},
]

# One line per Stephanus page: what the page is about (editorial heading, not source text).
TOPICS = {
    43: "Crito comes to the prison before dawn and finds Socrates asleep; the ship from Delos is near",
    44: "The dream of the woman in white; Crito begs him to escape and fears what people will say",
    45: "The money is ready and friends abroad will receive him; Crito charges him with deserting his sons",
    46: "Crito's last appeal; Socrates will follow only the argument that seems best to him, as always",
    47: "Not every opinion counts, only that of the one who knows: the trainer and the body",
    48: "Not life but a good life is to be valued; the only question is whether escape is just",
    49: "One must never do wrong, not even in return for wrong; just agreements must be kept",
    50: "The Laws of Athens ask whether he means to destroy them; they gave him birth and upbringing",
    51: "Country is to be honoured above father and mother: persuade it or obey; whoever stays has agreed",
    52: "Socrates above all agreed to the Laws: he hardly ever left Athens and chose death before exile",
    53: "What escape would bring: danger to his friends and a life of shame in another city",
    54: "His children and the judges in Hades; Socrates hears the Laws as Corybants hear flutes",
}

WORK = {
    "key": "plato-crito",
    "name": "Crito",
    "title_name": "Crito",
    "abbr": "Cri.",
    "tlg": "tlg003",
    "range": ("43a", "54e"),
    "folios": "20v-26r",
    "pages": PAGES,
    "topics": TOPICS,
    "date_approx": "c. 399-390 BCE (composition); 895 AD (Clarke Plato)",
    "themes": ["plato", "crito", "socrates", "greek", "philosophy", "law", "clarke-plato", "verified"],
    "about": "<p>The <em>Crito</em> is set in the prison in Athens in 399 BCE, a day or two before the execution of Socrates. His old friend Crito has arranged an escape and begs him to take it. Socrates answers that the only question is whether escaping would be just, and lets the Laws of Athens speak for themselves: he owes them his birth and upbringing, he has agreed by a lifetime in the city to obey them, and wrong may not be answered with wrong.</p>",
    "collection": {
        "key": "plato-crito",
        "prefix": "verified-plato-crito-",
        "label": "Plato, Crito (Clarke Plato)",
        "group": "Greece",
        "date_sort": -394,
        "author_name": "Plato (c. 428-348 BCE); Clarke Plato manuscript of 895 AD",
        "source_url": C.OBJECT_URL,
        "critical_edition": "Burnet, Platonis Opera I (1900), via Perseus",
        "translator_name": "H. N. Fowler (Loeb, 1914)",
        "original_lang_label": "Greek · Burnet",
        "original_lang_code": "grc",
        "edition_label": "",
        "search_terms": "plato crito socrates prison escape laws of athens justice obedience clarke plato 895 bodleian",
        "description": "The complete Crito: Socrates in prison refuses the escape his friend has arranged and lets the Laws of Athens speak. Every Stephanus section is shown on the page of the Clarke Plato (895 AD) that carries it, with Burnet's Greek and H. N. Fowler's English.",
    },
}

if __name__ == "__main__":
    C.build(WORK, force="--force" in sys.argv)
