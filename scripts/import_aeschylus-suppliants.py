#!/usr/bin/env python3
"""
import_aeschylus-suppliants.py: Aeschylus, Suppliants (lines 1-1073), one section per page of the Medicean manuscript, the
only independent authority for this play.

  SCANS    Florence, Biblioteca Medicea Laurenziana, Plut. 32.9, fol. 179r-188r (Teca digitale; IIIF manifest saved in
           data/sources/aeschylus-prometheus/). The photographs are read from data/sources/<key>/photos/; nothing is
           downloaded from the library's server, which refuses automated requests since December 2026.
  GREEK    Smyth, Aeschylus I (Loeb 1922), Perseus tlg0085.tlg001.perseus-grc2.
  ENGLISH  Smyth 1922 (1927 printing; "Suppliant Maidens"), pp. 3-103, Wikisource transcription. The Perseus English
           ("modernized") is used only to number the speeches; none of its words are shown.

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

KEY = "aeschylus-suppliants"
PLAY = "Suppliants"
TLG = "001"
PERSEUS_ENG = "eng2"
WS_INDEX = "Aeschylus (Smyth 1927) v1.djvu"
WS_PAGES = (49, 149)
SMYTH_VOL = "Aeschylus I: Suppliant Maidens, Persians, Prometheus, Seven against Thebes"
SMYTH_FIRST = "1922"
SMYTH_PRINT = "1927 printing of the 1922 edition"
SMYTH_YEAR = "1922"
SMYTH_PP = "3-103"
SMYTH_LICENSE = "public domain in the United States (first published 1922, this printing 1927); Wikisource transcription CC BY-SA 4.0"
LAST_VERSE = 1073
HYPHEN_JOIN = {139: 'prepared'}

PAGES = [
    # (folio, IIIF id, first verse, last verse, words read on the first and the last verse line of the page, note)
    ('179r', '710961', '1', '35', "Ζεὺς μὲν ἀφίκτωρ ἐπίδοι προφρόνως", "ὀμβροφόροισί τ' ἀνέμοις ἀγρίας",
     "The end of the Seven Against Thebes stands above on the same page."),
    ('179v', '710962', '36', '115', "ἁλὸς ἀντήσαντες ὄλοιντο", "θρεομένη μέλη",
     ""),
    ('180r', '710963', '116', '189', "ζῶσα γόοις με τιμῶ", "πάγον προσίζειν τῶνδ' ἀγωνίων θεῶν",
     ""),
    ('180v', '710964', '190', '237', "κρεῖσσον δὲ πύργου βωμὸς ἄρρηκτον σάκος", "ἐσθὴς γυναικῶν οὐδ' ἀφ' Ἑλλάδος τόπων",
     ""),
    ('181r', '710965', '238', '285', "ὅπως δὲ χώραν οὐδὲ κηρύκων ὕπο", "εἶναι καμήλοις ἀστραβιζούσας χθόνα",
     ""),
    ('181v', '710966', '286', '337', "παρ' Αἰθίοψιν ἀστυγειτονουμένας", "τίς δ' ἂν φίλους ὤνοιτο τοὺς κεκτημένους",
     ""),
    ('182r', '710967', '338', '386', "σθένος μὲν οὕτως μεῖζον αὔξεται βροτοῖς", "ὦ δυσπαραθέλκτοις παθόντος οἴκτοις",
     ""),
    ('182v', '710968', '387', '441', "εἴ τοι κρατοῦσι παῖδες Αἰγύπτου σέθεν", "στρέβλαισι ναυτικαῖσιν ὡς προσηγμένον",
     ""),
    ('183r', '710969', '442', '489', "ἄνευ δὲ λύπης οὐδαμοῦ καταστροφή", "τοῖς ἥσσοσιν γὰρ πᾶς τις εὐνοίας φέρει",
     ""),
    ('183v', '710970', '490', '539', "πολλῶν τάδ' ἡμῖν ἐστὶν ἠξιωμένα", "ματέρος ἀνθονόμους ἐπωπάς",
     ""),
    ('184r', '710971', '540', '590', "λειμῶνα βούχιλον ἔνθεν Ἰώ", "τίν' ἂν θεῶν ἐνδικωτέροισιν",
     ""),
    ('184v', '710972', '591', '641', "κεκλοίμαν εὐλόγως ἐπ' ἔργοις", "αἰδοῦνται δ' ἱκέτας Διὸς",
     ""),
    ('185r', '710973', '642', '724', "ποίμναν τάνδ' ἀμέγαρτον", "ἀλλ' ἡσύχως χρὴ καὶ σεσωφρονισμένως",
     ""),
    ('185v', '710974', '725', '774', "πρὸς πρᾶγμ' ὁρώσας τῶνδε μὴ ἀμελεῖν θεῶν", "πράξας ἀρωγήν ἄγγελον δ' οὐ μέμψεται",
     ""),
    ('186r', '710975', '775', '853', "πόλις γέρονθ' ἡβῶντα δ' εὐγλώσσῳ φρενί", "ἀτίετον ἀνὰ πόλιν εὐσεβῶν",
     "Smyth marks one verse as lost at 774 and supplies its sense in brackets in the English."),
    ('186v', '710976', '854', '921', "μήποτε πάλιν ἴδοι ἀλφεσίβοιον ὕδωρ", "θεοῖσιν εἰπὼν τοὺς θεοὺς οὐδὲν σέβῃ",
     ""),
    ('187r', '710977', '922', '971', "τοὺς ἀμφὶ Νεῖλον δαίμονας σεβίζομαι", "μῆτις ὅπου χρὴ δώματα ναίειν",
     ""),
    ('187v', '710978', '972', '1026', "καὶ τόπος εὔφρων πᾶς τις ἐπειπεῖν", "ποταμοὺς δ' οἳ διὰ χώρας",
     ""),
    ('188r', '710979', '1027', '1073', "θελεμὸν πῶμα χέουσιν πολύτεκνοι", "μηχαναῖς θεοῦ πάρα",
     "The play ends on this page; below it the scribe wrote τέλος δεδωκὼς Χριστὲ σοὶ χάριν φέρω, “having brought the end, Christ, I give you thanks”."),
]
STRADDLE = {}
ALSO = {}
READINGS = {('182r', 'last'), ('186r', 'last')}
B_FIX = set()
SEGMENT_END = {}
CUTS = {'179v': 'and perish by the tempest’s',
 '180r': 'while yet I live',
 '180v': 'Stronger than a castle',
 '181r': 'How ye gained courage',
 '181v': 'women dwelling in a land neighbouring',
 '183r': 'There is no issue without',
 '184r': 'into that pasturing mead',
 '184v': 'that, with good reason, warrant',
 '185r': 'and have respect for our pitiable flock',
 '185v': 'and not be unmindful of yonder gods',
 '186r': 'The city shall find no fault',
 '187v': 'and what neighbourhood is friendly',
 '188r': 'pour their gentle draught'}
END_CUTS = {}
COUNTS = {}
SMYTH_FIX = []
SMYTH_ANGLE = set()
PERSEUS_N_FIX = {'4097': '407'}
SPEECH_N = {146: ('909', 'Methinks I shall have')}
ABSENT_LINES = {'317b', '315b', '317c'}
ABSENT_ENGLISH = {'162a-167a': ('Ah Zeus, ’tis through poisonous hate of Io that vengeance from the gods pursueth us. I ken thy consort’s spite '
               'that subdueth all heaven; for upon a stubborn wind followeth a stormy sea.',
               'second'),
 '315b': ('[And who was begotten of Epaphus?]', ''),
 '317b': ('[What offspring, then, had Libya?]', ''),
 '317c': ('[Agenor was the first child born of her.]', '')}
ABSENT_WHY = {'162a-167a': 'the refrain, which stands once on this page and which he prints a second time',
 '315b': 'verses that he supposes to be lost; his translation supplies their sense',
 '317b': 'verses that he supposes to be lost; his translation supplies their sense',
 '317c': 'verses that he supposes to be lost; his translation supplies their sense',
 '315b, 317b, 317c': 'verses that he supposes to be lost; his translation supplies their sense'}
SUPPLEMENT_ENGLISH = {'289': '',
 '317': 'portion of the ⟨earth⟩',
 '325': '',
 '510': 'not give ⟨thee⟩ up',
 '531': '',
 '592': 'Father ⟨himself⟩ and lord',
 '661': 'nor ⟨strife⟩ stain',
 '730': '',
 '791': '',
 '809': '',
 '837': '',
 '926': '⟨and⟩ thy speech',
 '1022': '⟨And⟩ do ye handmaidens',
 '1034': '',
 '1039': 'she ⟨to whom⟩ nothing'}
GREEK_SPEAKERS = {'Χορός': 'Chorus',
 'Βασιλεύς': 'King',
 'βασιλεύς': 'King',
 'Δαναός': 'Danaüs',
 'Κῆρυξ': 'Herald',
 'Χορὸς Θεραπαινῶν': 'Chorus of Handmaidens',
 'Χορός Δαναΐδων': 'Chorus [of the Danaïds]',
 'Δαναΐς': 'A Danaïd',
 'Θεράπαινα': 'A Handmaiden'}
SPEAKER_DIFF = {'1062': "At verse 1062 Smyth's English names the speakers [Chorus of Danaïds and Handmaidens]."}
ENTRIES = [('1-285-the-daughters-of-danaus-at-argos',
  'Aeschylus, Suppliants 1-285: the daughters of Danaus reach Argos',
  '179r',
  '181r',
  'The daughters of Danaus have fled from Egypt to escape marriage with their cousins. At a shrine near Argos they pray to Zeus, '
  'and the king comes to ask who they are. Page by page on the 10th-century Medicean manuscript, Laur. Plut. 32.9, fol. '
  '179r-181r.',
  'The women tell why they fled and claim descent from Io, once loved by Zeus in this land (1-39). They sing of Zeus, whose '
  'thought reaches its end without effort, and threaten to hang themselves if the gods do not hear them (40-175). Their father '
  'Danaus sees dust and chariots and sends them to the altars (176-233). The king of Argos arrives with his men, wonders at '
  'their foreign dress and hears that they are of Argive blood (234-285).',
  ['suppliants', 'danaids', 'danaus', 'argos', 'io', 'zeus', 'egypt', 'asylum', 'supplication']),
 ('286-489-the-king-must-choose',
  'Aeschylus, Suppliants 286-489: the plea for protection and the king who must choose',
  '181v',
  '183r',
  'The women prove their descent from Io and ask for shelter. King Pelasgus fears war if he helps them and the anger of Zeus if '
  'he does not. Page by page on the 10th-century Medicean manuscript, Laur. Plut. 32.9, fol. 181v-183r.',
  'Question by question the king and the women go over the story of Io, Epaphus and Belus (291-324). They ask him not to hand '
  'them over to the sons of Aegyptus (325-353). He says that he cannot decide without the people, and that he needs deep '
  'thought, like a diver (354-437). When they threaten to hang themselves from the statues of the gods he gives way, and sends '
  'Danaus to lay the branches on the altars of the city (438-489).',
  ['suppliants', 'danaids', 'pelasgus', 'argos', 'io', 'epaphus', 'zeus', 'asylum', 'democracy', 'supplication']),
 ('490-724-the-vote-of-argos',
  'Aeschylus, Suppliants 490-724: the hymn to Zeus, the vote of the people and the blessing of Argos',
  '183v',
  '185r',
  "The women sing of Io's wandering and her release by Zeus; Danaus reports that the people of Argos voted to protect them, and "
  'they bless the city. Page by page on the 10th-century Medicean manuscript, Laur. Plut. 32.9, fol. 183v-185r.',
  'Danaus asks for an escort and goes to the city; the king leaves the women in the grove (490-523). They call on Zeus, lord of '
  'lords, and tell how Io was driven by the gadfly through Asia to the Nile, where Zeus freed her (524-599). Danaus returns: the '
  'whole assembly raised its hands to give them a home (600-624). They pray that Argos may be spared war, plague and civil '
  'strife (625-709). Then Danaus sees the Egyptian ship coming in (710-724).',
  ['suppliants', 'danaids', 'danaus', 'argos', 'zeus', 'io', 'democracy', 'blessing', 'assembly', 'hymn']),
 ('725-1073-the-egyptian-herald',
  'Aeschylus, Suppliants 725-1073: the Egyptian herald and the refuge in the city',
  '185v',
  '188r',
  'The herald of the Egyptians tries to drag the women away to the ship; the king stops him, and Danaus leads his daughters into '
  'Argos. Page by page on the 10th-century Medicean manuscript, Laur. Plut. 32.9, fol. 185v-188r.',
  'Danaus goes for help and the women, terrified, wish to become smoke or die (725-824). The herald and his men land and try to '
  'seize them (825-910). The king arrives, refuses to give them up without their consent and sends the herald away with a threat '
  'of war (911-953). He offers them houses in the city; Danaus warns them to guard their honour (954-1017). They set out '
  'singing, and their attendants remind them that the power of Aphrodite must also be respected (1018-1073).',
  ['suppliants', 'danaids', 'danaus', 'argos', 'egypt', 'herald', 'aphrodite', 'marriage', 'asylum', 'zeus'])]
INTRO_PLAY = ("<em>Suppliants</em> (Smyth's title is <em>Suppliant Maidens</em>) was first staged at Athens probably in the 460s BCE, as part "
 'of a group of plays about the fifty daughters of Danaus; the other plays are lost. The chorus of women, fleeing from a forced '
 'marriage, is itself the main character.')
INTRO_MS = ('The pages shown are from Florence, Biblioteca Medicea Laurenziana, Plut. 32.9, the Medicean manuscript of the 10th century '
 '(Aeschylus siglum M). The other surviving copies of this play are held to come from it. The Suppliants stands on fol. '
 '179r-188r, the last pages of Aeschylus in the book. Each section below is one page of the manuscript, with ancient commentary '
 "(scholia) in the margins. The first and last verse of every page were read on the photographs. The Greek is Smyth's edition, "
 'not a transcription of the manuscript; the English is his Loeb translation, cut at the clause nearest each page break.')
NOTES = ['Greek: Herbert Weir Smyth, Aeschylus I (Loeb Classical Library, 1922), Perseus digital text; speaker names as in Perseus. '
 "Smyth's editorial signs are kept: words he deletes in [ ], words he supplies in ⟨ ⟩, daggers (†) for corrupt text, metrical "
 'signs (– ⏑) where he marks missing syllables and dots for lost text. Lines that Perseus numbers with a letter (e.g. 195b) '
 'stand in their place.',
 'English: Herbert Weir Smyth, Aeschylus I (Loeb Classical Library, first published 1922; the 1927 printing was transcribed), '
 'pp. 3-103, from the Wikisource transcription of the scanned volume; footnotes and critical notes are omitted, stage directions '
 'are printed as he gives them. The printed translation has no line numbers: the numbers in the English column mark the verse '
 'with which a speech or a sentence begins.',
 'Words that the manuscript does not have and that Smyth prints as a whole line are left out of both columns and marked [not in '
 'Laur. 32.9] (the shelfmark of this manuscript).',
 'The refrain 162-167 stands once in the manuscript; Smyth prints it a second time after 175. The second printing is not shown '
 'here.',
 'Between 315 and 318 Smyth supposes three lost verses (315b, 317b, 317c) and supplies their sense in the English; there is no '
 'Greek for them, so they are not shown.',
 "The text of the herald's scene (825-910) is badly damaged in the manuscript; editors differ, and Smyth's English there rests "
 'on his own reconstruction.']
MAPPING = ('Own visual check: first and last verse of every page of the play (fol. 179r-188r) read on enlarged, contrast-enhanced crops of '
 "the page photographs and identified in Smyth's Greek (words recorded in each scan_note); each page's last verse checked "
 "against the next page's first; the lines of every page then compared with the edition for verses left out, moved or written in "
 'the margin.')
MS_WHERE = 'Suppliants on fol. 179r-188r'
THEMES = ['aeschylus']
COLLECTION = {'key': '',
 'prefix': '',
 'label': 'Aeschylus: Suppliants',
 'group': 'Greece',
 'date_sort': -463,
 'author_name': 'Aeschylus (c. 525-456 BCE); Medicean manuscript of the 10th century',
 'source_url': 'https://tecabml.contentdm.oclc.org/digital/collection/plutei/id/711140',
 'critical_edition': 'Smyth, Aeschylus I (Loeb 1922), via Perseus',
 'translator_name': 'H. W. Smyth (Loeb, 1922)',
 'original_lang_label': 'Greek · Smyth',
 'original_lang_code': 'grc',
 'edition_label': '',
 'search_terms': 'aeschylus suppliants suppliant maidens supplices danaus danaids io epaphus pelasgus argos aegyptus egypt '
                 'herald zeus asylum medicean laurentianus',
 'description': "Aeschylus' Suppliants, complete (lines 1-1073), page by page on the 10th-century Medicean manuscript, the "
                "source of the other copies of this play, with Smyth's Greek and his English of 1922."}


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
