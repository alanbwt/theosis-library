#!/usr/bin/env python3
"""
import_aeschylus-seven-against-thebes.py: Aeschylus, Seven Against Thebes (lines 1-1084), one section per page of the
Medicean manuscript.

  SCANS    Florence, Biblioteca Medicea Laurenziana, Plut. 32.9, fol. 169r-179r (Teca digitale; IIIF manifest saved in
           data/sources/aeschylus-prometheus/). The photographs are read from data/sources/<key>/photos/; nothing is
           downloaded from the library's server, which refuses automated requests since December 2026.
  GREEK    Smyth, Aeschylus I (Loeb 1922), Perseus tlg0085.tlg004.perseus-grc2.
  ENGLISH  Smyth 1922 (1927 printing), pp. 321-417, Wikisource transcription. The Perseus English ("modernized") is used
           only to number the speeches; none of its words are shown.

The first and last words of every page (PAGES) were read on the photographs. Run with --probe for text-side checks,
--force to make the page images again.
"""

import argparse
import difflib
import html as H
import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

KEY = "aeschylus-seven-against-thebes"
PLAY = "Seven Against Thebes"
TLG = "004"
PERSEUS_ENG = "eng2"
WS_INDEX = "Aeschylus (Smyth 1927) v1.djvu"
WS_PAGES = (367, 463)
SMYTH_VOL = "Aeschylus I: Suppliant Maidens, Persians, Prometheus, Seven against Thebes"
SMYTH_FIRST = "1922"
SMYTH_PRINT = "1927 printing of the 1922 edition"
SMYTH_YEAR = "1922"
SMYTH_PP = "321-417"
SMYTH_LICENSE = "public domain in the United States (first published 1922, this printing 1927); Wikisource transcription CC BY-SA 4.0"
LAST_VERSE = 1084
HYPHEN_JOIN = {379: 'womenkind', 437: 'twofold'}

PAGES = [
    # (folio, IIIF id, first verse, last verse, words read on the first and the last verse line of the page, note)
    ('169r', '710941', '1', '20', "Κάδμου πολῖται χρὴ λέγειν τὰ καίρια", "πιστοὺς ὅπως γένοισθε πρὸς χρέος τόδε",
     "The end of the Eumenides stands at the top of the page; the title and list of characters of this play come before the first verse, and an ancient summary (hypothesis) is written below."),
    ('169v', '710942', '21', '66', "καὶ νῦν μὲν ἐς τόδ' ἦμαρ εὖ ῥέπει θεός", "κἀγὼ τὰ λοιπὰ πιστὸν ἡμεροσκόπον",
     ""),
    ('170r', '710943', '67', '116', "ὀφθαλμὸν ἕξω καὶ σαφηνείᾳ λόγου", "ἀλλ' ὦ Ζεῦ πάτερ παντελές πάντως",
     ""),
    ('170v', '710944', '117', '195', "ἄρηξον δαΐων ἅλωσιν", "αὐτοὶ δ' ὑφ' αὑτῶν ἔνδοθεν πορθούμεθα",
     ""),
    ('171r', '710945', '196', '242', "κεἰ μή τις ἀρχῆς τῆς ἐμῆς ἀκούσεται", "μή νυν ἐὰν θνήσκοντας ἢ τετρωμένους",
     ""),
    ('171v', '710946', '243', '288', "πύθησθε κωκυτοῖσιν ἁρπαλίζετε", "μέλει φόβῳ δ' οὐχ ὑπνώσσει κέαρ",
     ""),
    ('172r', '710947', '289', '359', "γείτονες δὲ καρδίας μέριμναι ζωπυροῦσι τάρβος", "πικρὸν δ' ὄμμα θαλαμηπόλων",
     ""),
    ('172v', '710948', '360', '408', "πολλὰ δ' ἀκριτόφυρτος γᾶς δόσις οὐτιδανοῖς", "τόνδ' ἀντιτάξω προστάτην πυλωμάτων",
     ""),
    ('173r', '710949', '409', '453', "μάλ' εὐγενῆ τε καὶ τὸν αἰσχύνης θρόνον", "πρὶν ἐμὸν ἐσθορεῖν δόμον",
     ""),
    ('173v', '710950', '454', '500', "πωλικῶν θ' ἑδωλίων", "φόβος γὰρ ἤδη πρὸς πύλαις κομπάζεται",
     ""),
    ('174r', '710951', '501', '546', "πρῶτον μὲν Ὄγκα Παλλὰς ἥτ' ἀγχίπτολις", "μακρᾶς κελεύθου δ' οὐ καταισχυνεῖν πόρον",
     ""),
    ('174v', '710952', '547', '592', "Παρθενοπαῖος Ἀρκάς ὁ δὲ τοιόσδ' ἀνὴρ", "οὐ γὰρ δοκεῖν ἄριστος ἀλλ' εἶναι θέλει",
     ""),
    ('175r', '710953', '593', '638', "βαθεῖαν ἄλοκα διὰ φρενὸς καρπούμενος", "φυγῇ τὸν αὐτὸν τόνδε τίσασθαι τρόπον",
     ""),
    ('175v', '710954', '639', '684', "τοιαῦτ' ἀυτεῖ καὶ θεοὺς γενεθλίους", "ἔστω μόνον γὰρ κέρδος ἐν τεθνηκόσιν",
     ""),
    ('176r', '710955', '685', '730', "κακῶν δὲ κᾀσχρῶν οὔτιν' εὐκλείαν ἐρεῖς", "πικρὸς ὠμόφρων σίδαρος",
     ""),
    ('176v', '710956', '731', '796', "χθόνα ναίειν διαπήλας", "πολλαῖσι πληγαῖς ἄντλον οὐκ ἐδέξατο",
     ""),
    ('177r', '710957', '797', '855', "στέγει δὲ πύργος καὶ πύλας φερεγγύοις", "ἐρέσσετ' ἀμφὶ κρατὶ πόμπιμον χεροῖν",
     "The manuscript has verse 810 directly after 804; Smyth moves it."),
    ('177v', '710958', '856', '917', "πίτυλον ὃς αἰὲν δι' Ἀχέροντ' ἀμείβεται", "δαϊκτὴρ γόος αὐτόστονος αὐτοπήμων",
     ""),
    ('178r', '710959', '918', '1005', "δαΐφρων οὐ φιλογαθής ἐτύμως", "ἰὼ ἰὼ δυστόνων κακῶν ἄναξ",
     "The manuscript writes ὀλοὰ λέγειν and ὀλοὰ δ᾽ ὁρᾶν here and again before verse 991."),
    ('178v', '710960', '1006', '1055', "ἰὼ πάντων πολυπονώτατοι", "παθὼν κακῶς κακοῖσιν ἀντημείβετο",
     ""),
    ('179r', '710961', '1056', '1084', "ἀλλ' εἰς ἅπαντας ἀνθ' ἑνὸς τόδ' ἔργον ἦν", "κατακλυσθῆναι τὰ μάλιστα",
     "The play ends on this page; the Suppliants begins below."),
]
STRADDLE = {'170v': ('170r', 'πάντως'), '173v': ('173r', 'πρὶν ἐμὸν ἐσθορεῖν δόμον')}
ALSO = {}
READINGS = {('170v', 'last'), ('173r', 'last')}
B_FIX = set()
SEGMENT_END = {}
CUTS = {'169v': 'And, as the case now stands',
 '170r': 'and thou, apprised by true report',
 '170v': 'deliver us altogether from capture',
 '171r': 'Now if there be one who shall refuse',
 '171v': 'seize not on the news',
 '172r': 'Anxieties, pressing close',
 '172v': 'In wild confusion the plenteous',
 '173r': 'Right nobly born is he',
 '173v': 'ere ever he burst into my home',
 '174v': 'Parthenopaeus, of Arcadia',
 '175r': 'and he reaps the harvest',
 '175v': 'Such menaces he shouts',
 '176r': 'But of ill coupled',
 '176v': 'that hath allotted them',
 '177r': 'Her walls are proof',
 '177v': 'which alway over Acheron',
 '178r': 'from minds distressed'}
END_CUTS = {}
COUNTS = {}
SMYTH_FIX = [(377, 'pity of it !', 'pity of it!'),
 (393, 'betide me ?—', 'betide me?—'),
 (395, 'carries fire ; the', 'carries fire; the'),
 (395, 'pillager ; the', 'pillager; the')]
SMYTH_ANGLE = set()
PERSEUS_N_FIX = {}
SPEECH_N = {156: ('1059', 'Well, follow thine'), 157: ('1059b', 'Alas, alas! O Vengeful')}
ABSENT_LINES = {'195'}
ABSENT_ENGLISH = {'195': ('Verily you may expect such troubles if you house with womenkind. ', '')}
ABSENT_WHY = {'195': 'the verse is on neither fol. 170v, which ends with 194, nor fol. 171r, which begins with 196'}
SUPPLEMENT_ENGLISH = {'83': '',
 '93': 'images of our ⟨ancestral⟩ gods',
 '175': '',
 '318': '',
 '347': '',
 '521': '',
 '628': 'from us ⟨upon⟩ the invaders',
 '899': 'they shared ⟨without⟩ discord',
 '985': '',
 '1009': '',
 '1072': ''}
GREEK_SPEAKERS = {'Χορός': 'Chorus',
 'Ἐτεοκλής': 'Eteocles',
 'Ἄγγελος': 'Scout',
 'Ἀντιγόνη': 'Antigone',
 'Κῆρυξ': 'Herald',
 'Ἰσμήνη': 'Ismene',
 'Ἡμιχόριον Α': 'First Half-Chorus',
 'Ἡμιχόριον Β': 'Second Half-Chorus'}
SPEAKER_DIFF = {'369': "At verse 369 the Greek has the Chorus as speaker; Smyth's English names the Leader of the First Half-Chorus.",
 '372': "At verse 372 the Greek has the Chorus as speaker; Smyth's English names the Leader of the Second Half-Chorus.",
 '792': "The Greek calls the speaker of 792-821 Ἄγγελος, as before; Smyth's English calls him Messenger here and Scout in the "
        'earlier scenes.',
 '804': '',
 '806': '',
 '808': '',
 '810': '',
 '812': "Verses 812-821 are given to the Chorus in the Greek text of Perseus and to the Messenger in Smyth's English."}
ENTRIES = [('1-288-the-city-under-siege',
  'Aeschylus, Seven Against Thebes 1-288: Eteocles and the frightened women',
  '169r',
  '171v',
  'Thebes is surrounded. King Eteocles calls the citizens to the walls, a scout reports that seven captains have sworn to take '
  'the city, and the king rebukes the women who cling to the images of the gods. Page by page on the 10th-century Medicean '
  'manuscript, Laur. Plut. 32.9, fol. 169r-171v.',
  'Eteocles speaks as a helmsman of the city and orders every man to the walls (1-38). The scout has seen seven captains swear '
  "an oath over bull's blood and draw lots for the gates (39-68). The king prays to Zeus and to the Curse of his father Oedipus "
  '(69-77). The women of the chorus hear the horses and shields and beg the gods for help (78-180). Eteocles scolds them for '
  'spreading fear and makes them promise to be quiet; he will set seven men at the seven gates (181-288).',
  ['seven-against-thebes', 'thebes', 'eteocles', 'oedipus', 'siege', 'chorus', 'prayer', 'war']),
 ('289-500-the-first-four-gates',
  'Aeschylus, Seven Against Thebes 289-500: the fear of capture and the first four gates',
  '172r',
  '173v',
  'The women sing of what happens to a captured city; then the scout describes the attackers and their shields at the first four '
  'gates, and Eteocles names a defender against each. Page by page on the 10th-century Medicean manuscript, Laur. Plut. 32.9, '
  'fol. 172r-173v.',
  'The chorus imagines fire, plunder and the women led away as slaves (289-368). The scout begins his report. At the first gate '
  'stands Tydeus, with the night sky on his shield; Eteocles sends Melanippus (375-416). At the second is Capaneus, who boasts '
  'against Zeus; at the third Eteoclus, whose shield shows a man climbing a ladder; at the fourth Hippomedon, with '
  'fire-breathing Typhon on his shield (422-500).',
  ['seven-against-thebes', 'thebes', 'eteocles', 'tydeus', 'capaneus', 'hippomedon', 'typhon', 'shields', 'zeus', 'siege']),
 ('501-684-the-last-gates-and-the-two-brothers',
  'Aeschylus, Seven Against Thebes 501-684: Amphiaraus, Polynices and the decision of Eteocles',
  '174r',
  '175v',
  'The scout describes Parthenopaeus with the Sphinx on his shield, the just seer Amphiaraus with no device at all, and at the '
  "seventh gate the king's own brother Polynices. Eteocles goes to fight him. Page by page on the 10th-century Medicean "
  'manuscript, Laur. Plut. 32.9, fol. 174r-175v.',
  'Hyperbius, with Zeus on his shield, is set against Hippomedon (501-525). At the fifth gate is the young Parthenopaeus of '
  'Arcadia, carrying the Sphinx (526-567). At the sixth is the seer Amphiaraus, who blames the war, foresees his own death and '
  'wants to be the best, not to seem so (568-625). At the seventh is Polynices, who calls on the gods of his family against his '
  "brother (631-652). Eteocles sees his father's curse coming true and chooses to meet his brother himself (653-684).",
  ['seven-against-thebes',
   'thebes',
   'eteocles',
   'polynices',
   'amphiaraus',
   'parthenopaeus',
   'sphinx',
   'curse',
   'oedipus',
   'justice']),
 ('685-855-the-curse-fulfilled',
  'Aeschylus, Seven Against Thebes 685-855: the curse of Oedipus and the death of the brothers',
  '176r',
  '177r',
  'The women cannot hold Eteocles back; they sing of the curse of Oedipus, and a messenger reports that the city is saved and '
  'both brothers are dead. Page by page on the 10th-century Medicean manuscript, Laur. Plut. 32.9, fol. 176r-177r.',
  "The chorus begs Eteocles not to shed his brother's blood, but he goes out (685-719). The women tell the story of the family: "
  'Laius, warned three times by Apollo, his son Oedipus, and the curse that iron will divide the inheritance (720-791). The '
  'messenger says that Thebes has won at six gates, while at the seventh the brothers killed each other (792-821). The bodies '
  'are carried in and the chorus begins the lament (822-855).',
  ['seven-against-thebes', 'thebes', 'eteocles', 'polynices', 'oedipus', 'laius', 'curse', 'fate', 'apollo']),
 ('856-1084-the-lament-and-the-burial',
  'Aeschylus, Seven Against Thebes 856-1084: the lament and Antigone',
  '177v',
  '179r',
  'The dirge over the two brothers; then a herald forbids the burial of Polynices, and Antigone declares that she will bury him. '
  'Page by page on the 10th-century Medicean manuscript, Laur. Plut. 32.9, fol. 177v-179r.',
  'The chorus mourns the brothers, who now have equal shares of land: their graves (856-956). Antigone and Ismene answer each '
  'other over the bodies (957-1010). A herald announces that Eteocles will be buried with honour and Polynices left for the '
  'dogs; Antigone defies the order (1011-1059). The chorus divides, one half going with her and the other with the body of '
  'Eteocles (1060-1084). Many scholars think that the ending with the herald was added after Aeschylus.',
  ['seven-against-thebes', 'thebes', 'antigone', 'ismene', 'eteocles', 'polynices', 'burial', 'lament', 'oedipus'])]
INTRO_PLAY = ('<em>Seven Against Thebes</em> was first staged at Athens in 467 BCE as the last part of a trilogy on the house of Laius; the '
 'other two plays, <em>Laius</em> and <em>Oedipus</em>, are lost. The sons of Oedipus quarrel over the throne: Polynices brings '
 'an army with seven captains against Thebes, which his brother Eteocles defends.')
INTRO_MS = ('The pages shown are from Florence, Biblioteca Medicea Laurenziana, Plut. 32.9, the Medicean manuscript of the 10th century '
 '(Aeschylus siglum M). The Seven Against Thebes stands on fol. 169r-179r. Each section below is one page of the manuscript, '
 'with ancient commentary (scholia) in the margins. The first and last verse of every page were read on the photographs. The '
 "Greek is Smyth's edition, not a transcription of the manuscript; the English is his Loeb translation, cut at the clause "
 'nearest each page break.')
NOTES = ['Greek: Herbert Weir Smyth, Aeschylus I (Loeb Classical Library, 1922), Perseus digital text; speaker names as in Perseus. '
 "Smyth's editorial signs are kept: words he deletes in [ ], words he supplies in ⟨ ⟩, daggers (†) for corrupt text, metrical "
 'signs (– ⏑) where he marks missing syllables and dots for lost text. Lines that Perseus numbers with a letter (e.g. 195b) '
 'stand in their place.',
 'English: Herbert Weir Smyth, Aeschylus I (Loeb Classical Library, first published 1922; the 1927 printing was transcribed), '
 'pp. 321-417, from the Wikisource transcription of the scanned volume; footnotes and critical notes are omitted, stage '
 'directions are printed as he gives them. The printed translation has no line numbers: the numbers in the English column mark '
 'the verse with which a speech or a sentence begins.',
 'Words that the manuscript does not have and that Smyth prints as a whole line are left out of both columns and marked [not in '
 'Laur. 32.9] (the shelfmark of this manuscript).',
 'Verse 195 is not in this manuscript and is not shown.',
 'The English of 1059 is left as transcribed (“follow thine own-will”).']
MAPPING = ('Own visual check: first and last verse of every page of the play (fol. 169r-179r) read on enlarged, contrast-enhanced crops of '
 "the page photographs and identified in Smyth's Greek (words recorded in each scan_note); each page's last verse checked "
 "against the next page's first; the lines of every page then compared with the edition for verses left out, moved or written in "
 'the margin.')
MS_WHERE = 'Seven Against Thebes on fol. 169r-179r'
THEMES = ['aeschylus']
COLLECTION = {'key': '',
 'prefix': '',
 'label': 'Aeschylus: Seven Against Thebes',
 'group': 'Greece',
 'date_sort': -467,
 'author_name': 'Aeschylus (c. 525-456 BCE); Medicean manuscript of the 10th century',
 'source_url': 'https://tecabml.contentdm.oclc.org/digital/collection/plutei/id/711140',
 'critical_edition': 'Smyth, Aeschylus I (Loeb 1922), via Perseus',
 'translator_name': 'H. W. Smyth (Loeb, 1922)',
 'original_lang_label': 'Greek · Smyth',
 'original_lang_code': 'grc',
 'edition_label': '',
 'search_terms': 'aeschylus seven against thebes septem eteocles polynices polyneices antigone ismene oedipus laius amphiaraus '
                 'tydeus capaneus shields curse sphinx medicean laurentianus',
 'description': "Aeschylus' Seven Against Thebes, lines 1-1084 (without verse 195, which the manuscript lacks), page by page on "
                "the 10th-century Medicean manuscript, with Smyth's Greek and his English of 1922."}


# ================================================================================================ engine
# (the same code in the six Aeschylus importers; everything specific to the play is in the tables above)
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB_DIR = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
PREFIX = f"verified-{KEY}-"
TODAY = date.today().isoformat()
TEI = "{http://www.tei-c.org/ns/1.0}"
UA = "TheosisLibrary/1.0 (non-commercial research; +https://theosislibrary.com)"

GREEK_FILE = f"tlg0085.tlg{TLG}.perseus-grc2.xml"
PERSEUS_ENG_FILE = f"tlg0085.tlg{TLG}.perseus-{PERSEUS_ENG}.xml"
PERSEUS_BASE = f"https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0085/tlg{TLG}/"
GREEK_URL = PERSEUS_BASE + GREEK_FILE
WS_API = "https://en.wikisource.org/w/api.php"
WS_TITLE = "Page:" + WS_INDEX + "/%d"
WS_INDEX_URL = "https://en.wikisource.org/wiki/Index:" + WS_INDEX.replace(" ", "_")
WS_CACHE = "smyth-wikisource-pages.json"
SMYTH_TXT = f"smyth_{KEY.split('-', 1)[1]}_by_page.txt"

BML_VIEW = "https://tecabml.contentdm.oclc.org/digital/collection/plutei/id/"
MANIFEST = "https://cdm21059.contentdm.oclc.org/iiif/2/plutei:711140/manifest.json"
BML_LICENSE = ("Biblioteca Medicea Laurenziana, Teca digitale (access 'Pubblico'); su concessione del Ministero della Cultura; "
               "reproduced for non-commercial study with credit (Italian Code of Cultural Heritage, art. 108 c. 3-bis)")
MARKER = "not in Laur. 32.9"

# ------------------------------------------------------------------------------------------------ fetching
_last = [0.0]


def fetch(url, tries=6):
    """GET with the project User-Agent; at least 1.3 s between requests; retries on 5xx and timeouts only."""
    err = None
    for k in range(tries):
        wait = 1.3 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=240) as r:
                data = r.read()
            _last[0] = time.time()
            if len(data) > 200:
                return data
            err = f"short answer ({len(data)} bytes)"
        except urllib.error.HTTPError as e:
            _last[0] = time.time()
            if e.code in (401, 403, 429):                 # an access refusal is final (spec rule 19)
                raise RuntimeError(f"{url}: HTTP {e.code}; not retried")
            err = e
        except Exception as e:                            # noqa: BLE001 (the library site answers 502 now and then)
            err = e
            _last[0] = time.time()
        time.sleep(5 * (k + 1))
    raise RuntimeError(f"could not fetch {url}: {err}")


def cached(name, url):
    p = SRC / name
    if not p.exists() or p.stat().st_size < 1000:
        SRC.mkdir(parents=True, exist_ok=True)
        p.write_bytes(fetch(url))
    return p


def get_scan(folio, sid, force):
    """One JPEG per page, long side 2,000 px, quality 82, made from the full-size photograph kept in
    data/sources/<key>/photos/<folio>.jpg. This importer never downloads photographs: the library's image server
    answers automated requests with a refusal (403) since December 2026, and a refusal is final (spec rule 19)."""
    from PIL import Image
    path = SCAN_DIR / f"laur32-9-f{folio}.jpg"
    if path.exists() and path.stat().st_size > 20_000 and not force:
        return path
    full = SRC / "photos" / f"{folio}.jpg"
    if not full.exists():
        raise SystemExit(f"photograph missing: {full} (fol. {folio}, id {sid}; see {BML_VIEW}{sid}); nothing was written")
    im = Image.open(full).convert("RGB")
    want = canvas_sizes()[folio]
    assert im.size == want, (folio, im.size, want)         # the photograph is the one the library's manifest describes
    if max(im.size) > 2000:
        s = 2000 / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    im.save(path, quality=82)
    return path


def manifest():
    """The library's IIIF manifest, as saved for the Prometheus Bound collection."""
    return json.loads((ROOT / "data" / "sources" / "aeschylus-prometheus" / "laur32-9-manifest.json").read_text(encoding="utf-8"))


def canvas_sizes():
    return {c["label"].replace("Carta:", "").strip(): (c["images"][0]["resource"]["width"], c["images"][0]["resource"]["height"])
            for c in manifest()["sequences"][0]["canvases"]}


def check_manifest():
    """The IIIF ids in PAGES must be the canvases the library's manifest labels with those folio numbers."""
    m = manifest()
    ids = {}
    for c in m["sequences"][0]["canvases"]:
        lab = c.get("label", "")
        mm = re.search(r"plutei:(\d+)", json.dumps(c))
        if mm:
            ids[lab.replace("Carta:", "").strip()] = mm.group(1)
    for p in PAGES:
        assert ids.get(p[0]) == p[1], (p[0], p[1], ids.get(p[0]))


def wikisource_pages():
    """Wikitext of the Wikisource pages (the English pages of the Loeb, every second page of the scan), with
    revision id, date and proofreading status; cached."""
    p = SRC / WS_CACHE
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    out = {}
    nums = list(range(WS_PAGES[0], WS_PAGES[1] + 1, 2))
    for i in range(0, len(nums), 20):
        q = urllib.parse.urlencode({
            "action": "query", "prop": "revisions|proofread", "rvprop": "ids|timestamp|content", "rvslots": "main",
            "titles": "|".join(WS_TITLE % n for n in nums[i:i + 20]), "format": "json", "formatversion": "2"})
        d = json.loads(fetch(f"{WS_API}?{q}"))
        for pg in d["query"]["pages"]:
            r = pg["revisions"][0]
            n = pg["title"].rsplit("/", 1)[1]
            out[n] = {"title": pg["title"], "quality": (pg.get("proofread") or {}).get("quality_text", ""),
                      "revid": r["revid"], "ts": r["timestamp"], "text": r["slots"]["main"]["content"]}
    assert len(out) == len(nums), (len(out), len(nums))
    SRC.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    return out


# ------------------------------------------------------------------------------------------------ Greek
def esc(t):
    return H.escape(t, quote=False)


def num(n):
    return int(re.match(r"\d+", n).group())


def letters(t):
    """Greek words of a line, lower case, without accents, breathings or punctuation; final sigma as sigma."""
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c)).replace("ς", "σ")
    return re.findall(r"[α-ω]+", t)


def greek_rows():
    """-> rows in document order. Each row: raw (Perseus line number), who (speaker), sp (index of the <sp>),
    html (the line with Smyth's signs), plain (the line without signs), absent (the whole line is a supplement
    of the editor, so the manuscript does not have it), supp (words supplied inside the line), dele (words deleted),
    gap (the editor marks lost text), lost (the line is nothing but such a mark)."""
    root = ET.parse(cached(GREEK_FILE, GREEK_URL)).getroot()
    body = root.find(f".//{TEI}body")
    rows = []
    for spi, sp in enumerate(body.iter(f"{TEI}sp")):
        who = sp.find(f"{TEI}speaker")
        who = re.sub(r"\s+", " ", "".join(who.itertext())).strip() if who is not None else ""
        for l in sp.iter(f"{TEI}l"):
            raw = l.get("n")
            if raw == "0":                                       # Perseus repeats the first speaker's name as a "line 0"
                continue
            info = {"supp": [], "dele": [], "gap": 0, "sic": 0}

            def walk(e, top=False):
                s = esc(e.text or "") if not top or True else ""
                for c in e:
                    tag = c.tag.replace(TEI, "")
                    if tag in ("note", "milestone"):
                        inner = ""
                    elif tag == "add":
                        inner = walk(c)
                        plain_inner = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", inner)).strip()
                        if plain_inner:
                            info["supp"].append(H.unescape(plain_inner))
                            inner = "⟨" + inner.strip() + "⟩" + (" " if inner.endswith(" ") else "")
                    elif tag == "del":
                        inner = walk(c)
                        info["dele"].append(H.unescape(re.sub(r"\s+", " ", inner).strip()))
                        inner = "[" + inner.strip() + "]" + (" " if inner.endswith(" ") else "")
                    elif tag == "sic":
                        info["sic"] += 1
                        inner = "†" + walk(c).strip() + "†"
                    elif tag == "gap":
                        info["gap"] += 1
                        inner = " . . . "
                    else:
                        inner = walk(c)
                    s += inner + esc(c.tail or "")
                return s

            html_ = re.sub(r"\s+", " ", walk(l)).strip()
            kids = [c for c in l if c.tag.replace(TEI, "") != "milestone"]
            whole_add = (len(kids) == 1 and kids[0].tag == TEI + "add" and not (l.text or "").strip()
                         and not (kids[0].tail or "").strip())
            plain_ = re.sub(r"\s+", " ", "".join(l.itertext())).strip()
            rows.append({"raw": raw, "who": who, "sp": spi, "html": html_, "plain": plain_,
                         "absent": whole_add or raw in ABSENT_LINES, "supp": [] if whole_add else info["supp"],
                         "dele": info["dele"], "gap": info["gap"], "lost": bool(info["gap"]) and not letters(plain_)})
    seen = [r["raw"] for r in rows]
    assert len(seen) == len(set(seen)), "line numbers repeat"
    return rows


# ------------------------------------------------------------------------------------------------ English
def strip_refs(t):
    """Smyth's footnotes (<ref>...</ref> in the transcription) are left out."""
    out, i = "", 0
    while True:
        j = t.find("<ref", i)
        if j < 0:
            return out + t[i:]
        k = t.find("</ref>", j)
        assert k > 0
        out += t[i:j]
        i = k + 6


def _tmpl(name, text, fn):
    """Replace {{name|...}} (balanced braces) by fn(list of parameters)."""
    pat = "{{" + name
    i, res = 0, ""
    while True:
        j = text.find(pat, i)
        if j < 0:
            return res + text[i:]
        if len(text) > j + len(pat) and text[j + len(pat)] not in "|}":
            res += text[i:j + len(pat)]
            i = j + len(pat)
            continue
        depth, k = 0, j
        while k < len(text):
            if text.startswith("{{", k):
                depth += 1
                k += 2
            elif text.startswith("}}", k):
                depth -= 1
                k += 2
                if depth == 0:
                    break
            else:
                k += 1
        inner = text[j + 2:k - 2]
        params, d, cur, p = [], 0, "", 0
        while p < len(inner):
            if inner.startswith("{{", p):
                d += 1
                cur += "{{"
                p += 2
            elif inner.startswith("}}", p):
                d -= 1
                cur += "}}"
                p += 2
            elif inner[p] == "|" and d == 0:
                params.append(cur)
                cur = ""
                p += 1
            else:
                cur += inner[p]
                p += 1
        params.append(cur)
        res += text[i:j] + fn(params[1:])
        i = k


def smyth_text(pages):
    """Wikisource pages -> one text. Speaker headings and centred lines become ‹c›..‹/c›, small capitals ‹sc›..‹/sc›,
    stage directions set at the right or indented ‹right›..‹/right› and ‹dent›..‹/dent›, stanza breaks ‹dhr›."""
    out = ""
    for n in range(WS_PAGES[0], WS_PAGES[1] + 1, 2):
        t = pages[str(n)]["text"]
        t = re.sub(r"<noinclude>.*?</noinclude>", "", t, flags=re.S)
        t = strip_refs(t)
        for pg, old, new in SMYTH_FIX:
            if pg == n:
                assert t.count(old) == 1, (pg, old, t.count(old))
                t = t.replace(old, new)
        endnop = bool(re.search(r"\{\{nop\}\}\s*$", t))           # {{nop}} at a page end = the paragraph ends with the page
        t = re.sub(r"\{\{nop\}\}", "", t).strip("\n ")
        if t.endswith("{{peh}}"):                                  # a compound divided at its hyphen
            t, glue = t[:-7] + "-", ""
        elif t.endswith("{{peh|—}}"):                              # the page ends with a dash
            t, glue = t[:-9] + "—", ""
        elif t.endswith("{{upe}}"):                                # the next page begins with a dash
            t, glue = t[:-7], ""
        elif t.endswith("-"):                                      # a word divided between two pages
            assert n in HYPHEN_JOIN, n
            t, glue = t[:-1], ""
        else:
            glue = "\n\n" if endnop else " "
        out += t + glue
    for n, word in HYPHEN_JOIN.items():
        assert out.count(word) >= 1, (n, word)
    t = out.replace("&#160;", " ").replace("&nbsp;", " ")
    t = re.sub(r"<br\s*/?>", " ", t)
    t = _tmpl("x-larger", t, lambda p: p[0])
    t = _tmpl("...", t, lambda p: ". . .")
    t = _tmpl("“ ’", t, lambda p: "“’")
    t = _tmpl("polytonic", t, lambda p: p[0])
    t = _tmpl("asc", t, lambda p: p[0])
    t = _tmpl("sc", t, lambda p: "‹sc›" + p[0] + "‹/sc›")
    t = re.sub(r"\{\{dent/s\|[^{}]*\}\}\s*(.*?)\s*\{\{dent/e\}\}",
               lambda m: "\n\n‹dent›" + m.group(1).strip() + "‹/dent›\n\n", t, flags=re.S)
    t = _tmpl("right", t, lambda p: "\n\n‹right›" + p[0].strip() + "‹/right›\n\n")
    t = _tmpl("c", t, lambda p: "".join("\n\n‹c›" + part.strip() + "‹/c›\n\n" for part in re.split(r"\n\s*\n", p[0]) if part.strip()))
    t = _tmpl("dhr", t, lambda p: "\n\n")
    t = H.unescape(t)
    left = [x for x in re.findall(r"\{\{[^|{}]+|<[a-z/][^>]*>|&[#\w]+;", t) if x not in SMYTH_ANGLE]
    assert not left, left[:5]
    return t


def bare(name):
    """A speaker's name without the brackets Smyth sets round a name he supplies."""
    return name[1:-1] if name.startswith("[") and name.endswith("]") else name


def smyth_items(text):
    """-> items in order: speeches {'kind','who','paren','note','paras':[{'text','stage'?}]} and stage directions
    {'kind','pos','text'} that stand between speeches."""
    items, cur = [], None
    for para in re.split(r"\n\s*\n", text):
        p = re.sub(r"\s+", " ", para).strip()
        if not p:
            continue
        m = re.fullmatch(r"‹c›(.*)‹/c›", p)
        if m:
            inner = m.group(1).strip()
            m2 = re.fullmatch(r"([(\[]?)‹sc›([^‹]+)‹/sc›([)\]]?)\.?\s*(\(.*\))?", inner)
            if m2:                                             # a speaker's name printed as a centred heading
                assert m2.group(1) + m2.group(3) in ("", "()", "[]"), inner
                who = m2.group(2).strip()                      # Smyth brackets a name that the manuscripts do not give
                cur = {"kind": "speech", "who": f"[{who}]" if m2.group(1) == "[" else who, "paren": m2.group(1) == "(",
                       "note": m2.group(4) or "", "paras": []}
                items.append(cur)
                continue
            if re.fullmatch(r"[A-Z -]+\.?", inner):            # the play's title
                continue
            if "is here lost" in inner and cur is not None and not cur["paras"]:      # Smyth's note stands for the speech
                cur["paras"].append({"text": inner})
                continue
            items.append({"kind": "stage", "pos": "c", "text": inner})
            continue
        m = re.fullmatch(r"‹(right|dent)›(.*)‹/(right|dent)›", p)
        if m:
            items.append({"kind": "stage", "pos": m.group(1), "text": m.group(2).strip()})
            continue
        assert "‹c›" not in p and "‹right›" not in p and "‹dent›" not in p, p[:120]
        assert cur is not None, p[:80]
        moved = []
        while items[-1]["kind"] == "stage":                    # a direction printed inside a speech stays inside it
            moved.insert(0, {"text": items.pop()["text"], "stage": True})
        assert items[-1] is cur, p[:80]
        cur["paras"].extend(moved)
        cur["paras"].append({"text": p})
    return items


def perseus_english():
    """The Perseus edition of this translation ('Modernized by Perseus'). Its words are not shown anywhere; it is used
    only because it divides the translation into blocks numbered by the Greek line, which lets every speech of
    Smyth's printed text be given the number of its first verse."""
    root = ET.parse(cached(PERSEUS_ENG_FILE, PERSEUS_BASE + PERSEUS_ENG_FILE)).getroot()
    body = root.find(f".//{TEI}body")

    def txt(e):
        s = e.text or ""
        for c in e:
            if c.tag.replace(TEI, "") not in ("note", "stage", "bibl"):
                s += txt(c)
            s += c.tail or ""
        return s

    out, names = [], []
    for sp in body.iter(f"{TEI}sp"):
        who = sp.find(f"{TEI}speaker")
        who = re.sub(r"\s+", " ", "".join(who.itertext())).strip() if who is not None else ""
        chunks = [(PERSEUS_N_FIX.get(l.get("n"), l.get("n")), re.sub(r"\s+", " ", txt(l)).strip()) for l in sp.iter(f"{TEI}l")]
        chunks = [c for c in chunks if c[0]]
        if chunks:
            out.append(chunks)
            names.append(who)
    return out, names


ARCHAIC = {"thou": "you", "thee": "you", "ye": "you", "thy": "your", "thine": "your", "hath": "has", "doth": "does",
           "art": "are", "hast": "have", "dost": "do", "shalt": "shall", "wilt": "will", "thyself": "yourself",
           "unto": "to", "mine": "my", "wert": "were", "canst": "can", "didst": "did", "wouldst": "would",
           "shouldst": "should", "couldst": "could", "mayest": "may", "hadst": "had"}


def norm_word(w):
    w = w.lower().replace("’", "'")
    w = re.sub(r"^[^a-zà-ÿ']+|[^a-zà-ÿ']+$", "", w)
    w = ARCHAIC.get(w, w)
    if len(w) > 4 and w.endswith("eth"):
        w = w[:-3]
    elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    return w.replace("our", "or")


def norm_words(t):
    return [w for w in (norm_word(x) for x in re.findall(r"\S+", t)) if w]


def dice(a, b):
    if not a or not b:
        return 0.0
    ca, cb = Counter(a), Counter(b)
    return 2 * sum((ca & cb).values()) / (len(a) + len(b))


def align_speeches(X, Y, XN, YN, K=30):
    """X: the speeches of the printed translation, Y: the speeches of the Perseus edition (lists of words); XN, YN:
    the speakers' names. -> groups (i0, i1, j0, j1): speeches i0..i1-1 of X answer to speeches j0..j1-1 of Y (one to
    one, one to several, or several to one), found by dynamic programming on the shared words and the names."""
    n, m = len(X), len(Y)
    CX, CY = [Counter(x) for x in X], [Counter(y) for y in Y]
    cumx, cumy = [0], [0]
    for x in X:
        cumx.append(cumx[-1] + len(x))
    for y in Y:
        cumy.append(cumy[-1] + len(y))
    NEG = -1e18
    best = [[NEG] * (m + 1) for _ in range(n + 1)]
    back = [[None] * (m + 1) for _ in range(n + 1)]
    best[0][0] = 0.0

    def name_score(a_, b_):
        if XN[a_] and YN[b_]:
            return 2.0 if XN[a_].lower() == YN[b_].lower() else -2.0
        return 0.0

    def relax(i, j, i2, j2, common, la, lb, names):
        d = 2 * common / (la + lb) if la + lb else 0.0
        s = d * (la + lb) - 0.6 * (i2 - i + j2 - j - 2) - (3.0 if d < 0.25 and i2 - i + j2 - j > 2 else 0) + names
        if best[i][j] + s > best[i2][j2]:
            best[i2][j2] = best[i][j] + s
            back[i2][j2] = (i, j)

    for i in range(n + 1):
        for j in range(m + 1):
            if best[i][j] == NEG:
                continue
            if abs(cumx[i] / max(1, cumx[-1]) - cumy[j] / max(1, cumy[-1])) > 0.12:     # far from the diagonal
                continue
            if i < n:                                            # one speech of X against 1..K of Y
                cb, names = Counter(), 0.0
                for k in range(1, K + 1):
                    if j + k > m:
                        break
                    cb.update(CY[j + k - 1])
                    names += name_score(i, j + k - 1)
                    lb = cumy[j + k] - cumy[j]
                    relax(i, j, i + 1, j + k, sum((CX[i] & cb).values()), len(X[i]), lb, names)
                    if lb > 3 * len(X[i]) + 60:
                        break
            if j < m:                                            # 2..K speeches of X against one of Y
                ca, names = Counter(CX[i]) if i < n else Counter(), name_score(i, j) if i < n else 0.0
                for k in range(2, K + 1):
                    if i + k > n:
                        break
                    ca.update(CX[i + k - 1])
                    names += name_score(i + k - 1, j)
                    la = cumx[i + k] - cumx[i]
                    relax(i, j, i + k, j + 1, sum((ca & CY[j]).values()), la, len(Y[j]), names)
                    if la > 3 * len(Y[j]) + 60:
                        break
    assert best[n][m] > NEG
    groups, i, j = [], n, m
    while (i, j) != (0, 0):
        pi, pj = back[i][j]
        groups.append((pi, i, pj, j))
        i, j = pi, pj
    return groups[::-1]


FLAT_P = "\u2029"


def flat(sp):
    return FLAT_P.join(("‹dir›" if p.get("stage") else "") + p["text"] for p in sp["paras"])


def unflat(s):
    out = []
    for part in s.split(FLAT_P):
        part = part.strip()
        if not part:
            continue
        if part.startswith("‹dir›"):
            out.append({"text": part[len("‹dir›"):], "stage": True})
        else:
            out.append({"text": part})
    return out


def sentence_starts(s):
    """Character positions in a flat speech at which a sentence or clause begins (after . ; : ? ! or at a paragraph)."""
    pos = set()
    for m in re.finditer(r"(?:^|%s)(?:‹dir›[^%s]*%s)*\s*(?=\S)" % (FLAT_P, FLAT_P, FLAT_P), s):
        pos.add(m.end())
    for m in re.finditer(r"[.;:?!][”’\"')\]]*\s+(?=\S)", s):
        pos.add(m.end())
    return pos


def number_speeches(rows, items):
    """Give every speech of the printed translation the number of its first Greek verse (through the Perseus blocks),
    and collect the block numbers that fall on a sentence start inside a speech (anchors)."""
    idx = {r["raw"]: i for i, r in enumerate(rows)}
    speeches = [it for it in items if it["kind"] == "speech"]
    pe, pe_names = perseus_english()
    # A Perseus block number that heads no line of the Greek (in the songs the edition prints two short verses as one
    # line under the number of the first) is moved back to the line that holds that verse.
    numbered = sorted(((num(r["raw"]), i) for i, r in enumerate(rows) if r["raw"].isdigit()))

    def resolve(n):
        if n in idx:
            return n
        below = [i for v, i in numbered if v <= num(n)]
        assert below, n
        return rows[below[-1]]["raw"]
    pe = [[(resolve(n), t) for n, t in chunks] for chunks in pe]
    X = [norm_words(" ".join(p["text"] for p in s["paras"] if not p.get("stage"))) for s in speeches]
    Y = [norm_words(" ".join(t for _, t in chunks)) for chunks in pe]
    groups = align_speeches(X, Y, [bare(s["who"]) for s in speeches], [bare(x) for x in pe_names])
    for si, sp in enumerate(speeches):
        sp["i"] = si
        sp["flat"] = flat(sp)
        sp["anchors"] = []
    for i0, i1, j0, j1 in groups:
        speeches[i0]["n"] = pe[j0][0][0]
        for i in range(i0 + 1, i1):
            assert i in SPEECH_N, ("speech needs a number in SPEECH_N", i, speeches[i]["who"], speeches[i]["flat"][:50])
        # anchors: where the Perseus blocks begin inside the printed text of this group
        if i1 - i0 != 1:
            continue
        sp = speeches[i0]
        s = sp["flat"]
        A = []                                               # (word, char position) of the printed speech
        for m in re.finditer(r"\S+", re.sub(r"‹dir›[^%s]*" % FLAT_P, lambda mm: " " * len(mm.group(0)), s)):
            w = norm_word(m.group(0))
            if w:
                A.append((w, m.start()))
        B, starts = [], []                                   # words of the Perseus speeches, block starts
        for j in range(j0, j1):
            for ci, (n, t) in enumerate(pe[j]):
                if not (j == j0 and ci == 0):
                    starts.append((n, len(B)))
                B.extend(norm_words(t))
        if not starts or not A or not B:
            continue
        b2a = {}
        for a, b, size in difflib.SequenceMatcher(None, [x[0] for x in A], B, autojunk=False).get_matching_blocks():
            for k in range(size):
                b2a[b + k] = a + k
        sent = sentence_starts(s)
        apos = [x[1] for x in A]
        for n, w0 in starts:
            j = next((x for x in range(w0, min(len(B), w0 + 10)) if x in b2a), None)
            if j is None:
                continue
            a = b2a[j] - (j - w0)
            if a < 0 or a >= len(A):
                continue
            cand = [k for k in range(max(0, a - 4), min(len(A), a + 5)) if apos[k] in sent]
            if not cand:
                continue
            k = min(cand, key=lambda k: abs(k - a))
            if k == 0:
                continue
            sp["anchors"].append((apos[k], n))
    for i, (n, start) in SPEECH_N.items():
        assert speeches[i]["flat"].startswith(start), (i, speeches[i]["flat"][:40])
        speeches[i]["n"] = n
    prev = -1
    for sp in speeches:
        assert sp["n"] in idx, sp["n"]
        sp["row"] = idx[sp["n"]]
        assert sp["row"] > prev, ("speech numbers must rise", sp["i"], sp["n"])
        prev = sp["row"]
    for k, sp in enumerate(speeches):
        sp["row_end"] = speeches[k + 1]["row"] if k + 1 < len(speeches) else len(rows)
        want = GREEK_SPEAKERS[rows[sp["row"]]["who"]]
        if want != bare(sp["who"]):
            assert sp["n"] in SPEAKER_DIFF, ("speaker differs", sp["n"], want, sp["who"])
        # anchors must lie inside the speech, rise, and not repeat
        good, last_pos, last_row = [], 0, sp["row"]
        for pos, n in sorted(set(sp["anchors"])):
            r = idx[n]
            if sp["row"] < r < sp["row_end"] and r > last_row and pos > last_pos and not rows[r]["absent"]:
                good.append((pos, n))
                last_pos, last_row = pos, r
        sp["anchors"] = good
    return speeches, groups


def inline(t):
    """Smyth's text -> HTML: italics; small capitals are not kept."""
    t = re.sub(r"‹/?sc›", "", t)
    t = esc(t)
    t = re.sub(r"''(.+?)''", r"<em>\1</em>", t)
    return t


def stage_html(text):
    t = re.sub(r"‹/?sc›", "", text).replace("''", "")
    return f"<p><em>{esc(t)}</em></p>"


def words(t, k, tail=False):
    t = re.sub(r"‹dir›[^%s]*" % FLAT_P, " ", t)
    w = re.sub(r"⟦[^⟧]*⟧|‹[^›]*›|''|%s" % FLAT_P, " ", t).split()
    return " ".join(w[-k:] if tail else w[:k])


def english_part(sp, label_n, part, used, lo, hi, idx, repeat_name=True):
    """One speech, or the part of it that stands on this page, as HTML. Numbers: the speech (or the page's first
    verse, where the page begins inside the speech) at the head; inside, the Perseus block numbers ⟦n⟧ that fall in
    this page's verses."""
    out = []
    paras = unflat(part)
    first_text = True
    for p in paras:
        if p.get("stage"):
            out.append(stage_html(p["text"]))
            continue
        body = inline(p["text"])

        def mark(m):
            n = m.group(1)
            if n in used or not (lo <= idx[n] <= hi):
                return ""
            used.add(n)
            return f"<sup>{n}</sup>"

        def absent(m):
            lab, nxt = m.group(1), m.group(2)
            if idx[nxt] >= sp["row_end"] or idx[nxt] > hi:     # nothing of this speech is left on the page after the marker
                used.add(lab)
                return f"<sup>{lab}</sup><em>[{MARKER}]</em>"
            used.update((lab, nxt))
            return f" <sup>{lab}</sup><em>[{MARKER}]</em> <sup>{nxt}</sup>"
        head = num_ = ""
        if first_text:
            used.add(label_n)
            name = esc(("(" + sp["who"] + ")") if sp["paren"] else sp["who"])
            if sp["note"]:
                name += " " + esc(sp["note"].replace("''", ""))
            head = f"<em>{name}</em><br>\n" if repeat_name else ""
            num_ = f"<sup>{label_n}</sup>"
            first_text = False
        body = re.sub(r"\s*⟪([^⟫|]+)\|([^⟫]+)⟫\s*", absent, body)
        body = re.sub(r"⟦([^⟧]+)⟧", mark, body)
        body = re.sub(r"\s{2,}", " ", body).strip()
        if num_ and body.startswith(("<sup>", " <sup>")):                 # an absent block at the very head of the part
            num_ = ""
        out.append(f"<p>{head}{num_}{body}</p>")
    return "\n".join(out)


# ------------------------------------------------------------------------------------------------ build
def build(force):
    check_manifest()
    rows = greek_rows()
    idx = {r["raw"]: i for i, r in enumerate(rows)}
    pages_ws = wikisource_pages()
    items = smyth_items(smyth_text(pages_ws))
    speeches, groups = number_speeches(rows, items)
    files = {p[0]: get_scan(p[0], p[1], force) for p in PAGES}
    order = [p[0] for p in PAGES]

    # which page holds which Greek row. A page holds the rows from its first verse up to the row before the next
    # page's first verse; where leaves are lost after a page (SEGMENT_END), up to that page's last verse.
    span, page_of = {}, {}
    for pi, (f, sid, a, b, fw, lw, extra) in enumerate(PAGES):
        ia = idx[a]
        if f in SEGMENT_END or pi + 1 == len(PAGES):
            ib = idx[SEGMENT_END[f]] if f in SEGMENT_END else len(rows) - 1
            if pi + 1 == len(PAGES) and f not in SEGMENT_END:
                assert num(rows[ib]["raw"]) == int(b) == LAST_VERSE, (f, b, rows[ib]["raw"])
        else:
            ib = idx[PAGES[pi + 1][2]] - 1
            assert int(b) == num(PAGES[pi + 1][2]) - 1 or f in B_FIX, (f, b, PAGES[pi + 1][2])
        assert ia <= ib, (f, a, b)
        assert num(rows[ib]["raw"]) <= int(b) or f in B_FIX, (f, b, rows[ib]["raw"])
        span[f] = (ia, ib)
        for i in range(ia, ib + 1):
            assert i not in page_of
            page_of[i] = f
        # the words read on the page must be words of that verse in the edition (letters only, accents ignored);
        # a page edge where the manuscript's wording or line division differs from the edition is listed in READINGS
        for what, wds, k in (("first", fw, ia), ("last", lw, ib)):
            got = letters(wds)
            near = [w for j in (k - 1, k, k + 1) if 0 <= j < len(rows) for w in letters(rows[j]["plain"])]
            here = letters(rows[k]["plain"])
            split_next = what == "last" and any(v[0] == f for v in STRADDLE.values())
            if (f, what) in READINGS:
                continue
            assert split_next or any(w in here for w in got), (f, what, wds, rows[k]["raw"], rows[k]["plain"])
            hit = sum(1 for w in got if w in near)
            assert hit * 3 >= len(got) * 2, (f, what, wds, rows[k]["raw"], rows[k]["plain"])
    shown = sorted(page_of)
    first_page_of_segment = {order[0]} | {order[order.index(f) + 1] for f in SEGMENT_END if order.index(f) + 1 < len(order)}

    # absent verses (the editor's whole-line supplements): blocks of consecutive rows, each with a label
    blocks = {}                                              # first row index -> (label, last row index)
    i = 0
    while i < len(rows):
        if rows[i]["absent"] and i in page_of:
            j = i
            while j + 1 < len(rows) and rows[j + 1]["absent"] and j + 1 in page_of and rows[j + 1]["sp"] == rows[i]["sp"]:
                j += 1
            lab = rows[i]["raw"] if i == j else f"{rows[i]['raw']}-{rows[j]['raw']}"
            assert len(lab) <= 12, lab
            blocks[i] = (lab, j)
            i = j + 1
        else:
            i += 1
    block_labels = {lab for lab, _ in blocks.values()}
    assert block_labels == set(ABSENT_ENGLISH), (sorted(block_labels), sorted(ABSENT_ENGLISH))

    # English: every speech goes to the page(s) of its verses; a speech that runs over a page break is cut there
    eng = {f: [] for f in order}
    cut_note = {f: {} for f in order}
    used_cuts, used_end_cuts = set(), set()
    pending_stage, last_page = [], None
    for it in items:
        if it["kind"] == "stage":
            if it["pos"] == "right" and not re.match(r"\[?Enter\b", it["text"].replace("''", "")):
                if last_page is not None:                     # an exit closes the speech before it
                    eng[last_page].append(("stage", stage_html(it["text"])))
            else:
                pending_stage.append(stage_html(it["text"]))
            continue
        sp = it
        s = sp["flat"]
        marks = list(sp["anchors"])                           # (position, text to insert)
        marks = [(pos, f"⟦{n}⟧") for pos, n in marks]
        # the editor's whole-line supplements: Smyth's English for them is taken out, the marker put in its place
        for bi, (lab, bj) in blocks.items():
            if not (sp["row"] <= bi < sp["row_end"]):
                continue
            remove, before = ABSENT_ENGLISH[lab]
            nxt = next(rows[k]["raw"] for k in range(bj + 1, len(rows)) if not rows[k]["absent"])
            if remove:
                if before == "second":                        # a refrain printed again: the second time is taken out
                    assert s.count(remove) == 2, (lab, s.count(remove))
                    k = s.rindex(remove)
                else:
                    assert s.count(remove) == 1, (lab, s.count(remove))
                    k = s.index(remove)
                s = s[:k] + "\x00" * len(remove) + s[k + len(remove):]
                marks.append((k, f"⟪{lab}|{nxt}⟫"))
            else:
                assert s.count(before) == 1, (lab, before, s.count(before))
                marks.append((s.index(before), f"⟪{lab}|{nxt}⟫"))
        for n_, phrase in SUPPLEMENT_ENGLISH.items():         # the English words that render a supplement, in ⟨ ⟩
            if phrase and sp["row"] <= idx[n_] < sp["row_end"]:
                pre, mid, post = re.fullmatch(r"([^⟨]*)⟨([^⟩]+)⟩([^⟩]*)", phrase).groups()
                assert s.count(pre + mid + post) == 1, (n_, phrase, s.count(pre + mid + post))
                k = s.index(pre + mid + post) + len(pre)
                marks.append((k, "⟨"))
                marks.append((k + len(mid), "⟩"))
        # the pages this speech stands on, in order (rows that are on no page are not shown)
        pgs = []
        for i in range(sp["row"], sp["row_end"]):
            f = page_of.get(i)
            if f is not None and (not pgs or pgs[-1] != f):
                pgs.append(f)
        if not pgs:
            pending_stage = []
            continue
        # cut positions: (position, page) where a page's part begins; the end of the shown text where leaves are lost
        bounds = []
        for k, f in enumerate(pgs):
            starts_inside = span[f][0] > sp["row"]
            if not starts_inside:
                assert k == 0
                bounds.append([0, f])
                continue
            phrase = CUTS[f]
            used_cuts.add(f)
            assert s.count(phrase) == 1, (f, phrase, s.count(phrase))
            j = s.index(phrase)
            while True:                                       # a paragraph break just before the phrase goes with it
                m = re.search(r"(%s|\s)$" % FLAT_P, s[:j])
                if not m:
                    break
                j = m.start()
            bounds.append([j, f])
        ends = {}
        for k, f in enumerate(pgs):
            nxt_pos = bounds[k + 1][0] if k + 1 < len(pgs) else len(s)
            if f in SEGMENT_END and span[f][1] < sp["row_end"] - 1:      # the speech goes on after the last verse of the page
                phrase = END_CUTS[f]
                used_end_cuts.add(f)
                assert s.count(phrase) == 1, (f, phrase, s.count(phrase))
                nxt_pos = s.index(phrase)
            ends[f] = nxt_pos
        assert [b[0] for b in bounds] == sorted(b[0] for b in bounds), (sp["n"], bounds)
        for h in pending_stage:
            if span[pgs[0]][0] <= sp["row"]:
                eng[pgs[0]].append(("stage", h))
        pending_stage = []
        for k, (start, f) in enumerate(bounds):
            end = ends[f]
            assert end > start, (f, sp["n"])
            piece = s[start:end]
            ins = sorted(((pos - start, txt) for pos, txt in marks if start <= pos < end or (txt == "⟩" and pos == end)),
                         key=lambda x: x[0], reverse=True)
            for pos, txt in ins:
                piece = piece[:pos] + txt + piece[pos:]
            piece = piece.replace("\x00", "")
            first = sp["n"] if (k == 0 and span[f][0] <= sp["row"]) else rows[span[f][0]]["raw"]
            eng[f].append(("speech", sp, first, piece))
            inside_start = not (k == 0 and span[f][0] <= sp["row"])
            if inside_start:
                cut_note[f]["start"] = (sp["who"], words(piece, 5))
            if end < len(s):
                cut_note[f]["end"] = (sp["who"], words(piece, 5, tail=True))
        last_page = pgs[-1] if page_of.get(sp["row_end"] - 1) == pgs[-1] else None
    assert used_cuts == set(CUTS), (sorted(set(CUTS) - used_cuts), sorted(used_cuts - set(CUTS)))
    assert used_end_cuts == set(END_CUTS), (sorted(set(END_CUTS) - used_end_cuts), sorted(used_end_cuts - set(END_CUTS)))

    # sections, one per page
    sections, plain = {}, []
    supp_seen = set()
    for pi, (f, sid, a, b, fw, lw, extra) in enumerate(PAGES):
        ia, ib = span[f]
        out, prev_who, prev_sp = [], None, None
        supp_here, order_note = [], []
        i = ia
        while i <= ib:
            r = rows[i]
            if i in blocks:
                lab, j = blocks[i]
                line = f"<sup>{lab}</sup><em>[{MARKER}]</em>"
                i = j + 1
            else:
                assert not r["absent"], r["raw"]
                line = f"<sup>{r['raw']}</sup>{r['html']}"
                for w in r["supp"]:
                    supp_here.append((r["raw"], w))
                i += 1
            if r["sp"] != prev_sp:
                out.append([f"<em>{esc(r['who'])}</em>"] if r["who"] != prev_who or not out else [])
                prev_who, prev_sp = r["who"], r["sp"]
            out[-1].append(line)
        nums = [num(rows[k]["raw"]) for k in range(ia, ib + 1) if not rows[k]["absent"]]
        swaps = [(rows[k]["raw"], rows[k + 1]["raw"]) for k in range(ia, ib) if not rows[k]["absent"] and not rows[k + 1]["absent"]
                 and num(rows[k + 1]["raw"]) < num(rows[k]["raw"])]
        greek = "\n".join("<p>" + "<br>\n".join(block) + "</p>" for block in out if block)
        used = set()
        ehtml = []
        for e in eng[f]:
            if e[0] == "stage":
                ehtml.append(e[1])
            else:
                ehtml.append(english_part(e[1], e[2], e[3], used, ia, ib, idx))
        ehtml = "\n".join(x for x in ehtml if x)
        assert ehtml, f
        plain.append(f"[fol. {f}: {a}-{b}]\n" + re.sub(r"<[^>]+>", "", ehtml.replace("</p>", "\n").replace("<br>", " ")))
        nxt = PAGES[pi + 1] if pi + 1 < len(PAGES) and f not in SEGMENT_END else None
        scans = [f"{KEY}/{files[f].name}"]
        note = (f"Laur. Plut. 32.9 fol. {f}: {PLAY} {a}-{b}, from ‹{fw}› on the first verse line of the page to ‹{lw}› on the last; "
                "read on enlarged, contrast-enhanced crops of the page image"
                + (", and the last verse checked against the first verse of the next page." if nxt else "."))
        if f in STRADDLE:
            pf, wds = STRADDLE[f]
            scans = [f"{KEY}/{files[pf].name}"] + scans
            note += (f" The scribe divides verse {a} between two pages: ‹{wds}› stands at the foot of fol. {pf} and the rest opens "
                     f"fol. {f}; the verse is printed here whole, and both photographs are given (fol. {pf} first).")
        for g, why in ALSO.get(f, []):
            scans.append(f"{KEY}/{files[g].name}")
            note += " " + why
        if f in COUNTS:
            note += " " + COUNTS[f]
        if extra:
            note += " " + extra
        if any(i_ in blocks for i_ in range(ia, ib + 1)):
            labs = [blocks[i_][0] for i_ in range(ia, ib + 1) if i_ in blocks]
            note += (f" {', '.join(labs)}: Smyth prints here words that the manuscript does not have ({ABSENT_WHY[labs[0]]}); "
                     "they are replaced by a bracketed marker in both columns.")
        if supp_here:
            parts_ = []
            for n_, w in supp_here:
                ph = "".join(re.findall(r"⟨(.*?)⟩", SUPPLEMENT_ENGLISH[n_]))
                parts_.append(f"{n_} {w}" + (f" (English ⟨{ph}⟩)" if ph else ""))
                supp_seen.add(n_)
            note += (" Words in ⟨ ⟩ are supplied by Smyth and are not in the manuscript: " + "; ".join(parts_) + "."
                     + (" Where no English is quoted, no separate English word answers to the supplement." if any(not SUPPLEMENT_ENGLISH[n_] for n_, _ in supp_here) else ""))
        if swaps:
            note += (" Smyth prints " + ", ".join(f"{x} before {y}" for x, y in swaps) + ", changing the order of the verses; "
                     "the Greek column follows his order.")
        cn = cut_note[f]
        if "start" in cn and "end" in cn:
            note += (f" The page begins and ends inside a speech: Smyth's English is cut at the clause nearest each break, "
                     f"beginning at ‹{cn['start'][1]}› and ending at ‹{cn['end'][1]}›.")
        elif "start" in cn:
            note += (f" The page begins inside a speech ({cn['start'][0]}): Smyth's English is cut at the clause nearest the break "
                     f"and begins at ‹{cn['start'][1]}›.")
        elif "end" in cn:
            note += (f" The page ends inside a speech ({cn['end'][0]}): Smyth's English is cut at the clause nearest the break "
                     f"and ends at ‹{cn['end'][1]}›.")
        for n_, why in SPEAKER_DIFF.items():
            if why and ia <= idx[n_] <= ib:
                note += " " + why
        note += (" The Greek shown is Smyth's edited text; the manuscript's spelling, accents, line division in the songs and "
                 f"some readings differ from it. Viewer: {BML_VIEW}{sid}")
        sections[f] = {
            "section": f"{a}-{b}",
            "original_ref": f"Aeschylus, {PLAY} {a}-{b}; Laur. Plut. 32.9 fol. {f}"
                            + (f" (with the foot of fol. {STRADDLE[f][0]})" if f in STRADDLE else ""),
            "original_text": greek, "text": ehtml, "scan_pages": scans, "scan_note": note,
        }
    want_supp = {r["raw"] for i_, r in enumerate(rows) if r["supp"] and i_ in page_of}
    assert want_supp == set(SUPPLEMENT_ENGLISH), (sorted(want_supp - set(SUPPLEMENT_ENGLISH)), sorted(set(SUPPLEMENT_ENGLISH) - want_supp))
    (SRC / SMYTH_TXT).write_text("\n\n".join(plain) + "\n", encoding="utf-8")

    quality = Counter(pages_ws[str(n)]["quality"] for n in range(WS_PAGES[0], WS_PAGES[1] + 1, 2))
    qtxt = ", ".join(f"{v} {k.lower()}" for k, v in sorted(quality.items()))
    newest = max(pages_ws[str(n)]["ts"] for n in range(WS_PAGES[0], WS_PAGES[1] + 1, 2))[:10]
    fol_a, fol_b = order[0], order[-1]

    texts = []
    for order_no, (suffix, title, fa, fb, desc, summary, themes) in enumerate(ENTRIES, 1):
        ia_, ib_ = order.index(fa), order.index(fb)
        pp = PAGES[ia_:ib_ + 1]
        secs = [sections[p[0]] for p in pp]
        la, lb = pp[0][2], pp[-1][3]
        tid = PREFIX + suffix
        assert suffix.startswith(f"{la}-{lb}-"), (suffix, la, lb)
        intro = (f"<p>{INTRO_PLAY} This entry holds lines {la}-{lb}. {summary}</p>\n\n<p>{INTRO_MS}</p>")
        entry = {
            "id": tid, "slug": tid, "title": title,
            "language": f"Greek (Smyth) / English (H. W. Smyth, {SMYTH_YEAR})",
            "source": (f"Florence, Laur. Plut. 32.9 (Medicean Aeschylus, M) fol. {fa}-{fb} via Teca digitale BML + Smyth Greek (Perseus) "
                       f"+ Smyth English ({SMYTH_PRINT}; Wikisource transcription)"),
            "description": desc, "introduction": intro,
            "translator_notes": NOTES,
            "translation": secs,
            "verification": {
                "scan_source": f"Biblioteca Medicea Laurenziana, Teca digitale (CONTENTdm), Plut. 32.9, IIIF manifest {MANIFEST} (fol. {fa}-{fb})",
                "scan_license": BML_LICENSE,
                "scan_manuscript": ("Florence, Biblioteca Medicea Laurenziana, Plut. 32.9 (Aeschylus siglum M; Medicean manuscript), parchment, "
                                    f"library dating 901-1000; Sophocles, Aeschylus and Apollonius Rhodius with scholia; {MS_WHERE}"),
                "scan_mapping": MAPPING,
                "scan_mapping_urls": [MANIFEST, "https://tecabml.contentdm.oclc.org/digital/collection/plutei/id/711140"]
                                     + [BML_VIEW + p[1] for p in pp],
                "scan_local_paths": sorted({s for sec in secs for s in sec["scan_pages"]},
                                           key=lambda x: [files[o].name for o in order].index(x.split("/")[1])),
                "original_text_source": (f"Herbert Weir Smyth, {SMYTH_VOL} (Loeb Classical Library; London: Heinemann / New York: Putnam, "
                                         f"{SMYTH_FIRST}), Perseus canonical-greekLit tlg0085.tlg{TLG}.perseus-grc2 ({GREEK_URL})"),
                "original_text_license": "edition public domain; Perseus digital text CC BY-SA 4.0",
                "translation_source": (f"Herbert Weir Smyth, {SMYTH_VOL} (Loeb Classical Library; London: Heinemann / New York: Putnam; "
                                       f"{SMYTH_PRINT}), pp. {SMYTH_PP}; Wikisource transcription {WS_INDEX_URL} (Page: {WS_PAGES[0]}-{WS_PAGES[1]}, "
                                       f"the odd pages; {qtxt}; latest revision {newest}); plain text data/sources/{KEY}/{SMYTH_TXT}"),
                "translation_license": SMYTH_LICENSE,
                "translator": f"H. W. Smyth ({SMYTH_YEAR})",
                "verified_date": TODAY,
            },
        }
        PUB_DIR.mkdir(parents=True, exist_ok=True)
        (PUB_DIR / f"{tid}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
        texts.append({
            "id": tid, "slug": tid, "order": order_no, "title": title, "author_id": "aeschylus",
            "language": "Greek", "era": "Classical", "tradition": "greek", "category": "literature",
            "date_approx": "5th century BCE (composition); manuscript 10th century", "century": -5,
            "source": entry["source"], "description": desc,
            "themes": THEMES + themes + ["tragedy", "greek", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": s, "caption": "Laur. Plut. 32.9 fol. " + s.split("-f")[-1][:-4]} for s in entry["verification"]["scan_local_paths"]]},
        })
        print(f"wrote {tid} ({len(secs)} sections)")
    COLLECTION["key"], COLLECTION["prefix"] = KEY, PREFIX
    COLL.write_text(json.dumps({"collection": COLLECTION, "texts": texts}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(texts)} entries, {sum(len(sections) for _ in [0])} sections, {len(files)} page images")


def probe():
    """Text-side checks without the page table: writes the Greek lines (one per line, with numbers) and the joined
    English to data/sources/<key>/ and prints short counts."""
    rows = greek_rows()
    items = smyth_items(smyth_text(wikisource_pages()))
    speeches, groups = number_speeches(rows, items)
    (SRC / "greek-lines.txt").write_text("".join(f"{r['raw']}\t{r['who']}\t{'ABSENT ' if r['absent'] else ''}{r['plain']}\n" for r in rows), encoding="utf-8")
    (SRC / "smyth-speeches.txt").write_text("".join(f"[{sp['n']}] {sp['who']}: {sp['flat'].replace(FLAT_P, ' ¶ ')}\n" for sp in speeches), encoding="utf-8")
    kinds = Counter((g[1] - g[0], g[3] - g[2]) for g in groups)
    print(f"{KEY}: {len(rows)} Greek lines, {len(speeches)} speeches, groups {dict(kinds)}, anchors {sum(len(s['anchors']) for s in speeches)}")
    print(" absent lines:", [r["raw"] for r in rows if r["absent"]])
    print(" supplements:", [(r["raw"], r["supp"]) for r in rows if r["supp"]])
    print(" lost-line marks:", [r["raw"] for r in rows if r["lost"]], " gaps inside lines:", [r["raw"] for r in rows if r["gap"] and not r["lost"]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="re-make the page images")
    ap.add_argument("--probe", action="store_true", help="text-side checks only; writes greek-lines.txt and smyth-speeches.txt")
    args = ap.parse_args()
    SRC.mkdir(parents=True, exist_ok=True)
    if args.probe:
        probe()
        return
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    build(args.force)


if __name__ == "__main__":
    main()
