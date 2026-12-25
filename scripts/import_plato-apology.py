#!/usr/bin/env python3
"""
import_plato-apology.py: Plato, Apology of Socrates, complete (Stephanus 17a-42a), on the Clarke Plato of 895 AD.

One entry per Stephanus page (verified-plato-apology-<page>), one section per Stephanus subsection
(17a ... 42a). Each section is linked to the manuscript page or pages that carry it.

Chain of evidence (details in scripts/import_plato_clarke_common.py, which does the work):
  1. SCAN     Oxford, Bodleian Library, MS. E. D. Clarke 39 (895 AD), fol. 8r-20r; Digital Bodleian IIIF,
              CC BY-NC 4.0. One JPEG per page, long side 2,000 px.
  2. MAPPING  PAGES below: for every manuscript page, the words of its first and last line of this
              dialogue, read on the Bodleian photograph and written here in Burnet's spelling. A word
              divided between two pages has the part that stands on the neighbouring page in ( ).
              build() stops unless the close of each page is followed at once by the opening of
              the next, and the last page closes at the last letter of the dialogue. "extra" records
              what else was seen on the page (titles, subscriptions, damage, readings that differ).
  3. GREEK    Burnet, Platonis Opera I, Perseus tlg0059.tlg002.perseus-grc2 (CC BY-SA 4.0).
  4. ENGLISH  H. N. Fowler, Plato I (Loeb, 1914), Perseus tlg0059.tlg002.perseus-eng2; public domain in the US.

Run:  python3 scripts/import_plato-apology.py [--force]      (--force downloads the page images again)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_plato_clarke_common as C  # noqa: E402

# Read on the images (crops of the IIIF pages at 3,400 px page height), page by page.
PAGES = [
    {"folio": "8r",
     "opens_dialogue": True,
     "first": "ὅτι μὲν ὑμεῖς, ὦ ἄνδρες Ἀθηναῖοι, πεπόνθατε ὑπὸ τῶν ἐμῶν κατηγόρων",
     "last": "ψευδῆ κατηγορημένα καὶ τοὺς πρώτους κατηγόρους, ἔπειτα",
     "extra": "the text opens at the top of the page under the title ἀπολογία Σωκράτους· ἠθικός"},
    {"folio": "8v",
     "first": "δὲ πρὸς τὰ ὕστερον καὶ τοὺς ὑστέρους. ἐμοῦ γὰρ πολλοὶ κατήγοροι",
     "last": "(ἀπο)λογητέον. ἀναλάβωμεν οὖν ἐξ ἀρχῆς τίς ἡ κατηγορία ἐστὶν"},
    {"folio": "9r",
     "first": "ἐξ ἧς ἡ ἐμὴ διαβολὴ γέγονεν, ᾗ δὴ καὶ πιστεύων Μέλητός με ἐγράψατο",
     "last": "νῦν δʼ ἐπειδὴ ἀνθρώπω ἐστόν, τίνα αὐτοῖν ἐν νῷ ἔχεις ἐπιστάτην λα(βεῖν)"},
    {"folio": "9v",
     "first": "(λα)βεῖν; τίς τῆς τοιαύτης ἀρετῆς, τῆς ἀνθρωπίνης τε καὶ πολιτικῆς",
     "last": "μοι ἡ διαβολὴ γέγονεν. ταῦτα γὰρ ἐγὼ ἀκούσας ἐνεθυμούμην"},
    {"folio": "10r",
     "first": "οὑτωσί· τί ποτε λέγει ὁ θεός, καὶ τί ποτε αἰνίττεται; ἐγὼ γὰρ δὴ οὔτε μέγα",
     "last": "καταληψόμενος ἐμαυτὸν ἀμαθέστερον ἐκείνων ὄντα. ἀναλαμβά(νων)"},
    {"folio": "10v",
     "first": "(ἀναλαμβά)νων οὖν αὐτῶν τὰ ποιήματα ἅ μοι ἐδόκει μάλιστα πεπραγματεῦσθαι",
     "last": "σοφώτατός ἐστιν, ὅστις ὥσπερ Σωκράτης ἔγνωκεν ὅτι οὐ(δενὸς)"},
    {"folio": "11r",
     "first": "(οὐ)δενὸς ἄξιός ἐστι τῇ ἀληθείᾳ πρὸς σοφίαν. ταῦτʼ οὖν ἐγὼ μὲν ἔτι",
     "last": "οἱ πρῶτοί μου κατήγοροι κατηγόρουν αὕτη ἔστω ἱκανὴ ἀπολογία"},
    {"folio": "11v",
     "first": "πρὸς ὑμᾶς· πρὸς δὲ Μέλητον τὸν ἀγαθὸν καὶ φιλόπολιν, ὥς φησι",
     "last": "καί μοι ἀπόκριναι· ἦ καὶ περὶ ἵππους οὕτω σοι δοκεῖ ἔχειν"},
    {"folio": "12r",
     "first": "οἱ μὲν βελτίους ποιοῦντες αὐτοὺς πάντες ἄνθρωποι εἶναι, εἷς",
     "last": "ἀλλʼ οὐ μαθήσεως. ἀλλὰ γάρ, ὦ ἄνδρες Ἀθηναῖοι, τοῦτο μὲν ἤδη δῆλον"},
    {"folio": "12v",
     "first": "οὑγὼ ἔλεγον, ὅτι Μελήτῳ τούτων οὔτε μέγα οὔτε μικρὸν",
     "last": "τῇ γραφῇ ὥσπερ ἂν εἰ εἴποι· ἀδικεῖ Σωκράτης θεοὺς οὐ νομί(ζων)",
     "extra": "the copyist writes ὃ ἐγὼ for οὑγὼ and σμικρὸν for μικρὸν in the first line, which a later hand has gone over"},
    {"folio": "13r",
     "first": "(νομί)ζων, ἀλλὰ θεοὺς νομίζων. καίτοι τοῦτό ἐστι παίζοντος. συνεπισκέψα(σθε)",
     "last": "ὦ ἄνδρες Ἀθηναῖοι, ὡς μὲν ἐγὼ οὐκ ἀδικῶ κατὰ τὴν Μελήτου"},
    {"folio": "13v",
     "first": "γραφήν, οὐ πολλῆς μοι δοκεῖ εἶναι ἀπολογίας, ἀλλὰ ἱκανὰ καὶ ταῦτα",
     "last": "τάττοντος, ὡς ἐγὼ ᾠήθην τε καὶ ὑπέλαβον, φιλοσοφοῦν(τά)"},
    {"folio": "14r",
     "first": "(φιλοσοφοῦν)τά με δεῖν ζῆν καὶ ἐξετάζοντα ἐμαυτὸν καὶ τοὺς ἄλλους, ἐνταῦθα δὲ",
     "last": "ὅπως σοι ἔσται ὡς πλεῖστα, καὶ δόξης καὶ τιμῆς, φρονή(σεως)"},
    {"folio": "14v",
     "first": "(φρονή)σεως δὲ καὶ ἀληθείας καὶ τῆς ψυχῆς ὅπως ὡς βελτίστη ἔσται",
     "last": "ὑπὲρ ἐμαυτοῦ ἀπολογεῖσθαι, ὥς τις ἂν οἴοιτο, ἀλλὰ ὑπὲρ ὑ(μῶν)"},
    {"folio": "15r",
     "first": "(ὑ)μῶν, μή τι ἐξαμάρτητε περὶ τὴν τοῦ θεοῦ δόσιν ὑμῖν ἐμοῦ καταψη(φισάμενοι)",
     "last": "(πολι)τικὰ πράττειν, καὶ παγκάλως γέ μοι δοκεῖ ἐναντιοῦσθαι· εὖ γὰρ"},
    {"folio": "15v",
     "first": "ἴστε, ὦ ἄνδρες Ἀθηναῖοι, εἰ ἐγὼ πάλαι ἐπεχείρησα πράττειν τὰ πολιτι(κὰ)",
     "last": "(τα)χέων κατελύθη. καὶ τούτων ὑμῖν ἔσονται πολλοὶ μάρτυρες. ἆρʼ οὖν"},
    {"folio": "16r",
     "first": "ἄν με οἴεσθε τοσάδε ἔτη διαγενέσθαι εἰ ἔπραττον τὰ δημόσια, καὶ πράτ(των)",
     "last": "(ἡλικιώ)της καὶ δημότης, Κριτοβούλου τοῦδε πατήρ, ἔπειτα Λυσανίας"},
    {"folio": "16v",
     "first": "ὁ Σφήττιος, Αἰσχίνου τοῦδε πατήρ, ἔτι δʼ Ἀντιφῶν ὁ Κηφισιεὺς οὑτο(σί)",
     "last": "(ἀνα)βιβασάμενος δεήσομαι ὑμῶν ἀποψηφίσασθαι. τί δὴ οὖν οὐδὲν"},
    {"folio": "17r",
     "first": "τούτων ποιήσω; οὐκ αὐθαδιζόμενος, ὦ ἄνδρες Ἀθηναῖοι, οὐδʼ ὑμᾶς ἀτιμά(ζων)",
     "last": "(οὐ)δεὶς τῶν ἐμῶν κατηγόρων, καὶ ὑμῖν ἐπιτρέπω καὶ τῷ θεῷ κρῖναι"},
    {"folio": "17v",
     "first": "περὶ ἐμοῦ ὅπῃ μέλλει ἐμοί τε ἄριστα εἶναι καὶ ὑμῖν. τὸ μὲν μὴ ἀγανακτεῖν",
     "last": "(λέ)γειν ὥσπερ περὶ τοῦ οἴκτου καὶ τῆς ἀντιβολήσεως, ἀπαυθαδιζόμε(νος)"},
    {"folio": "18r",
     "first": "(ἀπαυθαδιζόμε)νος· τὸ δὲ οὐκ ἔστιν, ὦ ἄνδρες Ἀθηναῖοι, τοιοῦτον ἀλλὰ τοιόνδε μᾶλλον. πέπεισ(μαι)",
     "last": "(ἐμαυ)τὸν καὶ ἄλλους ἐξετάζοντος, ὁ δὲ ἀνεξέταστος βίος οὐ βιωτὸς ἀν(θρώπῳ)"},
    {"folio": "18v",
     "first": "(ἀν)θρώπῳ, ταῦτα δʼ ἔτι ἧττον πείσεσθέ μοι λέγοντι. τὰ δὲ ἔχει μὲν οὕτως",
     "last": "(εἰ)σιν ἐν ἑκάστοις τοῖς κινδύνοις ὥστε διαφεύγειν θάνατον, ἐάν"},
    {"folio": "19r",
     "first": "τις τολμᾷ πᾶν ποιεῖν καὶ λέγειν. ἀλλὰ μὴ οὐ τοῦτʼ ᾖ χαλεπόν, ὦ ἄνδρες",
     "last": "συμβέβηκέ μοι ἅπερ ὁρᾶτε καὶ αὐτοί, ταυτὶ ἅ γε δὴ οἰηθείη ἄν τις"},
    {"folio": "19v",
     "first": "καὶ νομίζεται ἔσχατα κακῶν εἶναι· ἐμοὶ δὲ οὔτε ἐξιόντι ἕωθεν οἴκο(θεν)",
     "last": "(ἀπο)δημία; ἢ αὖ Ὀρφεῖ συγγενέσθαι καὶ Μουσαίῳ καὶ Ἡσιόδῳ καὶ Ὁ(μήρῳ)"},
    {"folio": "20r",
     "first": "(Ὁ)μήρῳ ἐπὶ πόσῳ ἄν τις δέξαιτʼ ἂν ὑμῶν; ἐγὼ μὲν γὰρ πολλάκις",
     "last": "ἔρχονται ἐπὶ ἄμεινον πρᾶγμα, ἄδηλον παντὶ πλὴν ἢ τῷ θεῷ",
     "extra": "the Apology ends in the last line of the page, followed on the same line by the subscription ΑΠΟΛΟΓΙΑ ΣΩΚΡΑΤΟΥΣ and by an ornamental rule"},
]

# One line per Stephanus page: what the page is about (editorial heading, not source text).
TOPICS = {
    17: "Socrates asks the court to listen to the truth, not to the style of his speech",
    18: "Two sets of accusers: the old slanders are the more dangerous",
    19: "The old charge as Aristophanes staged it; he studies no such things and takes no fees",
    20: "Callias, Evenus and the sophists' fees; his name comes from a human kind of wisdom",
    21: "Chaerephon asks at Delphi whether anyone is wiser; Socrates tests the oracle on a politician",
    22: "He examines the politicians, the poets and the craftsmen",
    23: "Only the god is wise; the enmity his questioning earned and the young men who copy him",
    24: "The indictment of Meletus; the cross-examination begins: who makes the young better?",
    25: "Meletus says all Athens improves the young and Socrates alone corrupts them; no one harms his neighbours on purpose",
    26: "Either he does not corrupt, or not willingly; Meletus says he believes in no gods at all",
    27: "Meletus contradicts himself: no one believes in divine things and not in divinities",
    28: "Slander, not Meletus, will convict him; like Achilles, a man must hold his post and not count death",
    29: "To fear death is to think oneself wise; he will obey the god rather than the court",
    30: "Care for the soul before money and the body; a worse man cannot harm a better; the gadfly",
    31: "The gadfly given to the city by the god; his poverty as witness; the divine sign kept him from politics",
    32: "No one who opposes the many survives in public life: the trial of the generals and the arrest of Leon",
    33: "He was never anyone's teacher; why the young enjoy his company; their fathers and brothers are in court",
    34: "The relatives of his companions stand by him; he will not bring his children to plead for pity",
    35: "Begging the judges would be shameful and impious; after the verdict, he is not surprised by the vote",
    36: "The narrow vote; what does he deserve? Maintenance in the Prytaneum",
    37: "He will not propose prison or exile for himself",
    38: "The unexamined life is not worth living; a fine of thirty minas; after the sentence, to those who voted for death",
    39: "It is harder to escape wickedness than death; his prophecy to those who condemned him",
    40: "To those who voted to acquit: the divine sign did not oppose him; death is one of two things",
    41: "The true judges in Hades and the heroes he would question; no evil comes to a good man; his sons",
    42: "The parting: he goes to die, they to live; which is better only the god knows",
}

WORK = {
    "key": "plato-apology",
    "name": "Apology",
    "title_name": "Apology",
    "abbr": "Ap.",
    "tlg": "tlg002",
    "range": ("17a", "42a"),
    "folios": "8r-20r",
    "pages": PAGES,
    "topics": TOPICS,
    "date_approx": "c. 399-390 BCE (composition); 895 AD (Clarke Plato)",
    "themes": ["plato", "apology", "socrates", "greek", "philosophy", "clarke-plato", "verified"],
    "about": "<p>The <em>Apology</em> is Plato's version of the speeches Socrates made at his trial in Athens in 399 BCE, where he was charged with corrupting the young and with not acknowledging the gods of the city. It has three parts: the defence (17a-35d), the speech on the penalty after the verdict (35e-38b) and his last words to the court after the sentence of death (38c-42a). Plato names himself among those present (34a, 38b).</p>",
    "collection": {
        "key": "plato-apology",
        "prefix": "verified-plato-apology-",
        "label": "Plato, Apology (Clarke Plato)",
        "group": "Greece",
        "date_sort": -395,
        "author_name": "Plato (c. 428-348 BCE); Clarke Plato manuscript of 895 AD",
        "source_url": C.OBJECT_URL,
        "critical_edition": "Burnet, Platonis Opera I (1900), via Perseus",
        "translator_name": "H. N. Fowler (Loeb, 1914)",
        "original_lang_label": "Greek · Burnet",
        "original_lang_code": "grc",
        "edition_label": "",
        "search_terms": "plato apology of socrates trial defence speech meletus anytus delphi oracle gadfly unexamined life clarke plato 895 bodleian",
        "description": "The complete Apology, Plato's version of the speeches of Socrates at his trial in 399 BCE. Every Stephanus section is shown on the page of the Clarke Plato (895 AD), the oldest manuscript that carries it, with Burnet's Greek and H. N. Fowler's English.",
    },
}

if __name__ == "__main__":
    C.build(WORK, force="--force" in sys.argv)
