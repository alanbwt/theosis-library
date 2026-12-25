#!/usr/bin/env python3
"""
import_lucretius.py: Lucretius, De rerum natura, Books I-V, on Leiden, VLQ 94 (Codex Quadratus, 9th century).

Eleven entries. One section per manuscript page; a page that holds parts of two books, or on which a passage
is missing that the scribe wrote later at the end of the codex, is divided, so that each book reads in order.

Chain of evidence
  1. MANUSCRIPT  Leiden University Libraries, VLQ 94 (north-eastern France, 9th century, 69 leaves, two columns).
     Manifest cached in data/sources/lucretius/vlq94-manifest.json (canvases labelled by leaf; Public Domain Mark 1.0);
     photographs cached in data/sources/lucretius/photos/. This importer never goes online.
  2. MAPPING  All 114 pages used here (fol. 1r-55v and 68r-69v) were read by eye on enlarged, contrast-enhanced
     crops: the first and last written lines, and the opening words of every written line between them, against the
     edition. The words read are in PAGES and are quoted in each scan_note; the importer asserts that they match the
     edition's lines. The lines are listed in the order in which the page has them. No page was placed by counting.
     The displaced passages (II.757-806, V.928-979, I.734-785, II.253-304) and the lines missing after I.1067 and
     I.1093 agree with the library's own record in the manifest.
  3. LATIN  Perseus phi0550.phi001.perseus-lat1 (CC BY-SA). Its header names no printed source ("Lost information");
     compared by script with the OCR of five editions it is closest by far to H. A. J. Munro's recension (1886
     printing): four lines in five are identical, and the rest are mostly OCR errors.
  4. ENGLISH  William Ellery Leonard, Of the Nature of Things: A Metrical Translation (Dutton, 1916), Perseus
     phi0550.phi001.perseus-eng1, compared line by line with the OCR of two scans of the 1916 book on archive.org
     (ofnatureofthings00lucrrich, naturethingsame00leongoog). Slips of the Perseus text on which both scans agree
     are corrected in ENG_FIX.

Not on these pages (marked in both columns): I.890-891, 1068-1075, 1094-1101; II.42-43, 507-509; III.615, 759, 805,
905, 949 and the words between "gravis" and "atque" in 1066-1067; V.209. Words the editor added inside a line are in
square brackets in the Latin (each was looked for on the photograph) and listed in the scan_note.

Usage: python3 scripts/import_lucretius.py [--force]
"""
import argparse
import html
import json
import re
from pathlib import Path

from PIL import Image

KEY = "lucretius"
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / KEY
SCAN_DIR = ROOT / "site" / "assets" / "scans" / KEY
PUB = ROOT / "translations" / "published"
COLL = ROOT / "data" / "collections" / f"{KEY}.json"
PREFIX = f"verified-{KEY}-"
VERIFIED = "2026-12-24"
MISSING = "not in this manuscript"
ROMAN = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V"}
RECORD = "http://hdl.handle.net/1887.1/item:3619870"
LAT_URL = "https://github.com/PerseusDL/canonical-latinLit/blob/master/data/phi0550/phi001/phi0550.phi001.perseus-lat1.xml"
ENG_URL = "https://github.com/PerseusDL/canonical-latinLit/blob/master/data/phi0550/phi001/phi0550.phi001.perseus-eng1.xml"
BOOK_URLS = ["https://archive.org/details/ofnatureofthings00lucrrich", "https://archive.org/details/naturethingsame00leongoog"]

# folio | lines in the order of the page | words read in the first written line | words read in the last written line
PAGES_TEXT = """\
1r|1:1-52|Aeneadum genetrix hominum divomque voluptas|Ne mea dona tibi studio disposta fideli
1v|1:53-106|Intellecta prius quam sint contempta relinquas|Fortunasque tuas omnis turbare timore
2r|1:107-160|Et merito nam si certam finem esse viderent|Omne genus nasci posset nil semine egeret
2v|1:161-215|Et mare primum homines et terra posset oriri|Huc accedit uti quidquid in sua corpora rursum
3r|1:216-270|Dissoluat natura neque ad nihilum interemat res|Confiteare esse in rebus nec posse videri
3v|1:271-322|Principio venti vis verberat incita cortus|Postremo quaecumque dies naturaque rebus
4r|1:323-376|Paulatim tribuit moderatim crescere cogens|Et mutare locum quamvis sint omnia plena
4v|1:377-431|Scilicet id falsa totum ratione receptum est|Corpore seiunctum secretumque esse ab inani
5r|1:432-487|Quod quasi tertia sit numero natura reperta|Etsi difficile esse videntur credere quicquam
5v|1:488-542|In rebus solido reperiri corpore posse|De nihiloque renata forent quaecumque videmus
6r|1:543-596|At quoniam supra docui nihil posse creari|Quanam sit ratione atque alte terminus herens
6v|1:597-651|Nec totiens possent generatim saecla referre|Languidior porro disiectis disque supatis
7r|1:652-706|Amplius hoc fieri nihil est quod posse rearis|Ignem atque ex igni summam consistere posse
7v|1:707-733,786-813|Et qui principium gignundis aera rebus|Certis ab rebus certis aliae atque aliae res
8r|1:814-868|Nimirum quia multimodis communia multis|Si sunt in terris terram constare necessest
8v|1:869-889,892-926|Ex alienigenis quae terris exoriuntur|Avia Pieridum peragro loca nullius ante
9r|1:927-980|Trita solo iuvat integros accedere fontis|Hoc pacto sequar atque oras ubicumque locaris
9v|1:981-1036|Extremas quaeram quid telo denique fiat|Ex infinito suboriri copia posset
10r|1:1037-1067,1076-1093,1102-1107|Unde admissa solent reparare in tempore quaeque|Inter mixtas rerum caelique ruinas
10v|1:1108-1117;2:1-35|Corpora solventes abeant per inane profundum|Textilibus si in picturis ostroque rubenti
11r|2:36-41,44-88|Iacteris quam si in plebeia veste cubandum est|Ponderibus solidis neque quicquam a tergibus obstet
11v|2:89-142|Et quo iactari magis omnia materiai|Nunc quae mobilitas sit reddita materiai
12r|2:143-196|Corporibus paucis licet hinc cognoscere Memmi|Nonne vides etiam quanta vi tigna trabesque
12v|2:197-251|Respuat umor aquae nam quo magis ursimus altu|Denique si semper motus conectitur omnis
13r|2:252,305-358|Et vetere exoritur novus ordine certo|Conspicere amissum fetum completque querellis
13v|2:359-409|Frondiferum nemus adsistens et crebra revisit|Dissimili inter se pugnant perfecta figura
14r|2:410-463|Ne tu forte putes serrae stridentis acerbum|Non perplexis sed acutis esse elementis
14v|2:464-506,510-520|Sed quod amara vides eadem quae fluvida constant|Ancipiti quoniam mucroni utrimque notantur
15r|2:521-562,564,563,565-574|Hinc flammis illinc rigidis infessa pruinis|Ex infinito contractum tempore bellum
15v|2:575-626|Nunc hic nunc illic superant vitalia rerum|Aere atque argento sternunt iter omnia virum
16r|2:627-681|Largifica stipe ditantes ninguntque rosarum|Reddita sunt cum odore in primis pleraque dona
16v|2:682-733|Haec igitur variis debent constare figuris|Aut ea quae nigrant nigro de semine nata
17r|2:734-756,807-838|Neve alium quemvis quae sunt inbuta colore|Scire licet quaedam tam constare orba colore
17v|2:839-890|Quam sine odore quaedam sonituque remota|Mixta tamen nequeunt vitalem reddere sensum
18r|2:891-946|Illud in his igitur sedulus meminisse decebit|Corporis atque animi pergit confundere sensus
18v|2:947-1002|Dissoluuntur enim positurae principiorum|Nec sic interemit mors ut res materiai
19r|2:1003-1057|Corpora conficiat sed coetum dissipat ollis|Nihil agere illa foris tot corpora materiai
19v|2:1058-1110|Cum praesertim hic sit natura factus et ipsa|Appareret spatium caeli domus altaque tecta
20r|2:1111-1164|Tolleret a terris procul et consurgeret aer|Iamque caput quassans grandis suspirat arator
20v|2:1165-1174;3:1-40|Crebrius in cassum magnos cecidisse labores|Esse voluptatem liquidam puramque relinquit
21r|3:41-43,45,46,44,47-95|Nam quod saepe homines morbos magis esse timendos|In quo consilium vitae regimenque locatum est
21v|3:96-150|Esse hominis partem nihilo minus ac manus et pes|Laetitiaque viget cum cetera pars animai
22r|3:151-205|Per membra atque artus nulla novitate cietur|Corporibus parvis et levibus atque rutundis
22v|3:206-259|Quae tibi cognita res in multis o bone rebus|Compta modis vigeant rationem reddere aventem
23r|3:260-313|Abstrahit invitum patrii sermonis egestas|Tertius accipiat quaedam clementius aequo
23v|3:314-368|Inque aliis rebus multis differre necessest|Iam magis exemptis oculis debere videtur
24r|3:369-421|Cernere res animus sublatis postibus ipsis|Tu fac utrumque uno subiungas nomine eorum
24v|3:422-474|Atque animam verbi causa cum dicere pergam|Et quoniam mentem sanari corpus ut aegrum
25r|3:475-530|Et pariter mentem sanari corpus inani|Ire alios tractim gelidi vestigia leti
25v|3:531-586|Scinditur atque animo haec quoniam natura nec uno|Fundamenta foras manant animaeque per artus
26r|3:587-614,616-642|Perque viarum omnis flexus in corpore qui sunt|Falciferos memorant currus abscidere membra
26v|3:643-696|Saepe ita de subito permixta caede calentis|Incolumes posse et salvas exsolvere sese
27r|3:697-750|Omnibus e nervis atque ossibus articulisque|Effugeret canes Hyrcano de semine saepe
27v|3:751-758,760-804|Cornigeri incursum cervi tremeretque per auras|Quam mortale quod est inmortali atque perenni
28r|3:806-857,859-862|Praeterea quaecumque manent aeterna necessest|Debet enim misere est forte aegreque futurum est
28v|3:863-865,858,866-904,906-916|Ipse quoque esse in eo cum tempore cui male possit|Tamquam in morte mali cum primis hoc sit eorum
29r|3:917-948,950,951,953-955,952,956-972|Quod sitis exurat miseros atque arida torrat|Respice item quam nihil ad nos ante acta vetustas
29v|3:973-1027|Temporis aeterni fuerit quam nascimur ante|Inde alii multi reges rerumque potentes
30r|3:1028-1083|Occiderunt magnis qui gentibus imperitarunt|Cetera post aliud cum contigit illud avemus
30v|3:1084-1094;4:1-10|Et sitis aequa tenet vitae semper hiantes|Id quoque enim non ab nulla ratione videtur
31r|4:11-25,33-37,40-53,26-32,38,39,54-65|Nam veluti pueris absinthia taetra medentes|Nam cur illa cadant magis ab rebusque recedant
31v|4:66-119|Quamque tenuia sunt hiscendi nulla potestas|Quid cordis globus aut oculi quid membra quid artus
32r|4:120-132,134,135,133,136-174|Quantula sunt quid praeterea primordia quaeque|Quorum quantula pars sit imago dicere nemost
32v|4:175-228|Qui possit neque eam ratione reddere dictis|Perpetuo quo sentimus et omnia semper
33r|4:229-249,251,250,252-259,261,260,262-277|Cum mare versamur propter dilutaque contra|Post extraria lux oculos perterget et aer
33v|4:278-298,324-347,299-305|Alter et illa foris quae vere transpiciuntur|Inde tamen quamvis torte penitusque remota
34r|4:306-323,348-383|Omnia per flexos aditus educta lucebit|An potius fiat paulo quod diximus ante
34v|4:384-438|Hoc animi demum ratio discernere debet|Nam quaecumque supra rorem salis edita pars est
35r|4:439-493|Remorum recta est et recta superne guberna|Et quaecumque coloribus sint coniuncta necesse est
35v|4:494-541,544-548|Seorsus item sapor oris habet vim seorsus odoris|Cum liquidam tollunt lucubri voce querelam
36r|4:549-552,542,543,553-600|Hasce igitur penitus voces cum corpore nostro|Incolomis transire potest simulacra rerum tam
36v|4:601-654|Perscinduntur enim nisi recta foramina tranant|Multa rotunda modis multis multangula quaedam
37r|4:655-709|Namque figurarum ratio motusque reposcunt|Ut non sint aliis quaedam magis acria visu
37v|4:710-764|Qur etiam gallum noctem explendentibus alis|Nec possunt falsum veris convincere rebus
38r|4:765-819|Propterea meminisse iacet languetque sopore|Eiusdem generis sed femina quae fuit ante
38v|4:820,821,823-826,822,827-873|In manibus vir uti factus videatur adesse|Dissupat adveniens licor ac restinguit ignem
39r|4:874-927|Urere nec possit calor amplius aridus artus|Unde reconflari sensus per membra repente
39v|4:928-982|Possit ut ex igni caeco consurgere flamma|Auribus accipere et consensum cernere eundem
40r|4:983-990,992-999,991,1000-1037|Scenaeque simul varios splendere decores|Sollicitatur id nobis quod diximus ante
40v|4:1038-1093|Semen adulta aetas cum primum roborat artus|Hoc facile expletur laticum frugumque cupido
41r|4:1094-1122,1124,1123,1125-1149|Ex hominis vero facie pulchroque colore|Et tamen implicitus quoque possis inque peditus
41v|4:1150-1203,1205,1206|Effugere infestum nisi tute tibi obvius obstes|Quod facerent numquam nisi mutua gaudia nossent
42r|4:1207-1210,1204,1211-1261|Quae iacere in fraudem possent vinctosque tenere|Namque aliis rebus concrescunt semina membris
42v|4:1262-1287|Atque aliis extenuantur tabentque vicissim|Umoris longo in spatio pertundere saxa
43r|5:1-25,27-30,26,31-51|Quis potis est dignum pollenti pectore carmen|Hunc hominem numero divum dignarier esse
43v|5:52-103|Cum bene praesertim multa ac divinitus ipsis|Proxima fert haud manum in pectus templaque mentis
44r|5:104-156|Sed tamen effabor dictis dabit ipsa fidem res|Dicere porro hominum causa voluisse parare
44v|5:157-208,210-212|Praeclaram mundi naturam proptereaque|Sponte sua nequeant liquidas existere in auras
45r|5:213-265|Et tamen interdum magno quaesita labore|Tollitur in summaque fit ut nihil umor abundet
45v|5:266-317|Partim quod validi verrentes aequora venti|Omnia tormenta aetatis privata fragore
46r|5:318-371|Denique iam tuere hoc circum supraque quod omne|Deficit exspargi quo possint moenia mundi
46v|5:372-424|Aut alia quamvis possunt vi pulsa perire|Ponderibusque suis consuerunt concita ferri
47r|5:425-478|Omnimodisque coire atque omnia pertemptare|Quod genus in nobis quaedam licet in statione
47v|5:479-534|Membra manere tamen cum sint ea quae moveantur|Terraque ut in media mundi regione quiescat
48r|5:535-569,571-573,570,574-585,588-591|Evanescere paulatim et decrescere pondus|Alteram utram in partem filum quo longius absit
48v|5:592-595,586,587,596-642|Illud item non est mirandum qua ratione|Aestiferas usque in partis et fervida signa
49r|5:643-696|Et ratione pari lunam stellasque putandum est|Aut quia crassior est certis in partibus aer
49v|5:697-750|Sub terris ideo tremulum iubar haesitat ignis|Cum fieri possint tam certo tempore multa
50r|5:751-803|Solis item quoque defectus lunaeque latebras|Folliculos ut nunc teretis aestate cicadae
50v|5:804-859|Lincunt sponte sua victum vitamque petentes|Ex ineunte aevo genus id tutata reservans
51r|5:860-912|Multaque sunt nobis ex utilitate sua quae|Fluxisse et gemmis florere arbusta suesse
51v|5:913-927,980-1018|Aut hominem tanto membrorum esse impete natum|Blanditiis facile ingenium fregere superbum
52r|5:1019-1074|Tunc et amicitiam coeperunt iungere aventes|Inter equas ubi equus florenti aetate iuvencus
52v|5:1075-1126,1129-1132|Pinnigeri saevit calcaribus ictus amoris|Angustum per iter luctantes ambitionis
53r|5:1127,1128,1133-1184|Invidia quoniam ceu fulmine summa vaporant|Et varia annorum cernebant tempora verti
53v|5:1185-1240|Nec poterant quibus id fieret cognoscere causis|In rebus viris divum quae cuncta gubernent
54r|5:1241-1293|Quod superest aeque aurum ferrumque repertum est|Inde minutatim processit ferreus ensis
54v|5:1294-1340,1344-1349,1341-1343|Versaque in obprobrium species est falcis athene|Qui numero diffidebant armisque vacabant
55r|5:1350-1358,1360,1359,1361-1405|Nexilis ante fuit vestis quam textile tegimen|Et vigilantibus hinc aderant solacia somno
55v|5:1406-1457|Ducere multimodis voces et flectere cantus|Artibus ad summum donec venere cacumen
68r|2:757-802|Praeterea si nulla coloris principiis est|Quae sita cervices circum collumque coronat
68v|2:803-806;5:928-967,969-975,968,976,977|Namque alias fit uti claro sit rubro pyropo|A parvis quod enim consuerant cernere semper
69r|5:978,979;1:734-785|Alterno tenebras et lucem tempore gigni|Ex igni terram atque in terram cuncta reverti
69v|2:253-304|Nec declinando faciunt primordia motus|Nam neque quo possit genus ullum materiai"""

# page -> (book, line) with which the words read are compared, where that is not the first or last line listed
FIRST_AS = {"33r": (4, 223)}
LAST_LOOSE = {"69r"}          # I.785: the page has "Ex igni terram atque in terram cuncta reverti"; the edition reads otherwise

ABSENT = {1: [(890, 891), (1068, 1075), (1094, 1101)], 2: [(42, 43), (507, 509)],
          3: [(615, 615), (759, 759), (805, 805), (905, 905), (949, 949)], 4: [], 5: [(209, 209)]}

# (book, first Latin line of a run) -> index in Leonard's lines[, words at which his line is cut]
CUTS = {
    (1, 1): 0, (1, 53): 58, (1, 107): 118, (1, 161): (179, "Men from the sea"), (1, 216): (244, "and naught"), (1, 271): 311,
    (1, 323): 367, (1, 377): 432, (1, 432): 494, (1, 488): (562, "in things has"), (1, 543): 623, (1, 597): 695, (1, 652): 763,
    (1, 707): 830, (1, 734): 863, (1, 786): 926, (1, 814): 959, (1, 869): (1024, "of alien substances"), (1, 927): 1096,
    (1, 981): 1172, (1, 1037): (1248, "whence in season"), (1, 1108): 1336,
    (2, 1): 0, (2, 36): (46, "than if"), (2, 89): 120, (2, 143): 187, (2, 197): (257, "the water will disgorge"), (2, 252): 326,
    (2, 253): (327, "and primordial seeds"), (2, 305): 395, (2, 359): 466, (2, 410): (524, "lest thou suppose"), (2, 464): 579,
    (2, 521): (665, "on one side plagued"), (2, 575): (733, "Now here, now there"), (2, 627): (801, "gifting her"), (2, 682): 875,
    (2, 734): (942, "or yet believe"), (2, 757): 972, (2, 803): 1025, (2, 807): 1029, (2, 839): (1067, "as others without smell"),
    (2, 891): 1132, (2, 947): (1208, "For of the primal germs"), (2, 1003): 1288, (2, 1058): 1360, (2, 1111): 1437, (2, 1165): 1511,
    (3, 1): 0, (3, 41): 55, (3, 96): (123, "is part no less"), (3, 151): (189, "through the limbs"), (3, 206): (249, "Which fact once known"),
    (3, 260): (311, "my country's pauper-speech"), (3, 314): 375, (3, 369): 441, (3, 422): 508, (3, 475): (571, "Again, O why"),
    (3, 526): (795, "Again, how often"), (3, 531): 801, (3, 548): 638, (3, 587): 688, (3, 643): (764, "so suddenly that there"),
    (3, 670): 823, (3, 697): 856, (3, 751): 925, (3, 806): 991, (3, 858): None, (3, 859): None,
    (3, 863): (1070, "must himself be there"), (3, 917): 1154, (3, 973): 1214, (3, 1028): (1282, "have gone under"),
    (3, 1084): (1355, "ever one equal thirst"),
    (4, 1): 0, (4, 11): 17, (4, 66): 86, (4, 120): (153, "How tiny"), (4, 175): 225, (4, 229): 297, (4, 278): 360, (4, 306): 397,
    (4, 324): 422, (4, 348): (451, "what we cannot do"), (4, 384): 500, (4, 439): (571, "is straight, and straight"),
    (4, 494): (642, "Likewise the tasting tongue"), (4, 542): 708, (4, 544): 711, (4, 549): 717,
    (4, 601): (785, "for they're rent"), (4, 655): (856, "For, as the combination"), (4, 710): (909, "Lo, the raving lions"),
    (4, 765): 1010, (4, 820): (1028, "now at hand"), (4, 874): (1150, "that parching heat"), (4, 928): 1221, (4, 983): 1293,
    (4, 1038): (1360, "when once ripe age"), (4, 1094): 1441, (4, 1150): 1521, (4, 1204): (1598, "strain eagerly"),
    (4, 1205): (1599, "When all the while"), (4, 1207): 1602, (4, 1262): 1677,
    (5, 1): 0, (5, 52): 69, (5, 104): (143, "But yet"), (5, 157): (215, "this world's magnificence"), (5, 213): (296, "Even then sometimes"),
    (5, 266): (375, "in part because"), (5, 318): 455, (5, 372): (536, "Or some other power"), (5, 425): 613, (5, 479): 690, (5, 535): 776,
    (5, 586): (843, "these"), (5, 588): (846, "since whatso"), (5, 592): 852, (5, 643): (925, "So, too,"), (5, 697): 1004, (5, 751): 1085,
    (5, 804): 1162, (5, 860): (1242, "And many a stock"), (5, 913): 1312, (5, 928): 1338, (5, 978): (1405, "the dark and day"),
    (5, 980): (1407, "lest a night"), (5, 1019): 1464, (5, 1075): 1539, (5, 1127): (1609, "for, lo,"), (5, 1129): 1612, (5, 1133): 1618,
    (5, 1185): (1692, "nor were able then"), (5, 1241): 1771, (5, 1294): (1839, "and the shape"), (5, 1350): 1916, (5, 1406): 1990,
}
# Leonard moves these passages; the English is put back in the order of the Latin and of the pages. Found by comparing the
# order of his lines with C. Bailey's prose (1910) by script, and then read: (book, first, last): place in his book
MOVED = {(2, 456, 463): "after line 477", (3, 526, 547): "after line 669", (3, 912, 918): "after line 930",
         (4, 706, 721): "before line 687", (4, 818, 822): "before line 777"}
BREAKS = {2: (456, 464, 478), 3: (526, 548, 670, 912, 919, 931), 4: (687, 706, 722, 777, 818, 823)}
CUTS.update({(2, 456): 597, (2, 478): 606, (3, 912): 1147, (3, 919): 1132, (3, 931): 1156, (4, 687): 926, (4, 706): 904,
             (4, 722): 952, (4, 777): 1033, (4, 818): 1026, (4, 823): 1086})
ENDS = {(2, 455): 579, (2, 463): 606, (2, 477): 597, (3, 525): 638, (3, 547): 823, (3, 669): (795, "Again, how often"),
        (3, 911): 1132, (3, 918): 1156, (3, 930): 1147, (4, 686): 904, (4, 705): 952, (4, 721): 926, (4, 776): 1026,
        (4, 817): 1086, (4, 822): 1033}

# slips of the Perseus text, corrected from both scans of the 1916 book: (book, index, printed by Perseus, in the book)
ENG_FIX = [
    (1, 11, "For thee waters", "For thee the waters"), (1, 384, "at an times", "at all times"), (1, 466, "Can hunt", "Canst hunt"),
    (1, 496, "fight and slight", "light and slight"), (1, 582, "in which an things", "in which all things"),
    (1, 369, "No more", "Nor more"), (1, 825, "only, then deny", "only, than deny"),
    (1, 866, "from out of the heart", "from out the heart"), (1, 869, "triped", "tripod"), (1, 938, "Lest an things", "Lest all things"),
    (1, 972, "many worlds", "many words"), (1, 1106, "Songs so", "Song so"), (1, 1293, "the night coequal", "the nights coequal"),
    (1, 1295, "Which they've", "What they've"), (2, 622, "follows next", "'twill follow next"), (2, 1008, "colours to the seeds", "colour to the seeds"),
    (2, 1053, "thou see its", "thou seest its"), (3, 118, "of morning sun disperse", "of morning can disperse"),
    (3, 307, "These motion aIl", "These motions all"), (3, 410, "Learns from", "Learn from"), (3, 605, "By the same venom", "By that same venom"),
    (3, 651, "alone of self", "alone of itself"), (3, 828, "we did of, old", "we did of old"), (4, 120, "Streams out", "Stream out"),
    (4, 291, "wormword", "wormwood"), (4, 429, "piecing", "piercing"), (4, 736, "asunder", "asudden"), (4, 828, "Others for others", "Other for others"),
    (4, 1154, "It, too", "Is, too"), (4, 1212, "Exist in us", "Exists in us"), (4, 1472, "There come a", "There comes a"),
    (5, 549, "members the world", "members of the world"), (5, 564, "Arrive at the end", "Arrive the end"), (5, 757, "Whileth", "Whirleth"),
    (5, 789, "Though often far", "Though oft far"), (5, 886, "the thence reverting", "and thence reverting"), (5, 1189, "Each breast that", "Each beast that"),
    (5, 1665, "still a poor mortality", "still in poor mortality"), (5, 1803, "sharpest points", "sharpest point"),
    (5, 1823, "Objects of", "Object of"), (5, 1870, "horsemen", "horseman"), (5, 2043, "sea flower and sail", "sea flower with sail"),
]

M = "\u27e6"      # stands for the marker "[not in this manuscript]"
# English for lines or words that are not on the pages: (book, first index, last index, new lines); same number of lines or fewer
ENG_MARK = [
    (1, 1048, 1048, [M]), (1, 1049, 1050, ["In cloven wood " + M, "and bits of fire there hid."]),
    (1, 1294, 1301, [M]), (1, 1327, 1327, [M]),
    (1, 1229, 1229, ["Forsooth, [a compact how each germ should move];"]),
    (2, 274, 274, ["Seest not? Nay, too, the sun from peak [of heaven]"]),
    (2, 1520, 1520, ["The gloomy planter of the [withered] vine"]),
    (2, 53, 57, ["Rousing a mimic warfare- " + M]), (2, 644, 647, [M]),
    (3, 546, 546, ["Thought hobbles, tongue wanders, and the mind [gives way];"]),
    (3, 729, 730, [M + " begotten in the head,"]), (3, 934, 934, [M]), (3, 988, 988, ["Than something mortal " + M]), (3, 990, 990, []),
    (3, 1062, 1062, ["[(From which we are to-day) of old were set]"]),
    (3, 1123, 1124, ["So shalt thou " + M, "But we,"]), (3, 1180, 1180, ["With length of days, " + M + "\"-"]),
    (3, 1324, 1324, ["Forth from his splendid halls, and straight- [returns],"]),
    (3, 1330, 1332, ["Or drowsily goes off in sleep [and seeks", "Forgetfulness, or maybe bustles about",
                     "And makes for town] again. In such a way"]),
    (4, 449, 449, ["[Black] air had blocked, there follow straightaway"]),
    (4, 685, 685, ["Even [voice] and sound to be corporeal,"]),
    (4, 789, 789, ["In passing through shut chambers [of a house],"]),
    (5, 289, 291, [M, "Over the two-pronged mattock " + M]),
    (5, 846, 846, ["Than they appear- since whatso [fires] we view"]),
    (5, 1121, 1121, ["They [can] succumb, the while with thwarted light,"]),
    (5, 1449, 1449, ["They give the drafts [to others]."]),
]
# repeated lines on the page that Leonard leaves out: (book, line(s)) -> (index, words before which the marker stands)
NOENG = {(1, "769"): (905, "But if percase"), (1, "873"): (1030, "Which spring"), (2, "636"): (816, "To measured step"),
         (3, "763"): (939, "And the mare's"), (4, "30-32"): (47, "Now will I"), (4, "102-103"): (133, "There are, then"),
         (4, "808"): (1076, None), (4, "1000, 1003"): (1314, "As if beholding"), (4, "1047"): (1372, "and body seeks"),
         (5, "574"): (830, "And whether"), (5, "596"): (857, "For it may be"), (5, "771"): (1114, None)}
NOENG_END = {(3, 474): "474"}
NOENG_START = {(3, 475): "475"}

EXTRA = {
    "1r": "The top right corner of the leaf is torn away and the text is written round the loss.",
    "7v": "I.734-785 are not on this page; the scribe passes from 733 to 786. He wrote the missing lines later on fol. 69r, and they are given there.",
    "10r": "The library's description of the manuscript records the same two gaps on this page.",
    "13r": "The page passes from II.252 to II.305. The lines between them, II.253-304, were written later on fol. 69v, and they are given there.",
    "17r": "II.757-806 are not on this page; the scribe passes from 756 to 807. He wrote the missing lines later on fol. 68r-68v, and they are given there.",
    "28v": "Line 858 stands on this page after 865; its English is the parenthesis of Leonard's sentence about lines 857-858, and is bracketed in the section before.",
    "30r": "Lines 1066 and 1067 are one written line on the page, ‹Aut abit in somnum gravis atque revisit›; the words between are in square brackets in both columns.",
    "30v": "The rest of the page has the chapter list of Book IV, which is not transcribed.",
    "32v": "After 228 the scribe writes line 222 a second time; it is printed once.",
    "33r": "The page begins by repeating IV.223-228 from the page before, so the words read in the first line are those of 223; the repeated lines are printed once.",
    "42v": "The rest of the page has the chapter list of Book V, which is not transcribed.",
    "51v": "V.928-979 are not on this page; the scribe passes from 927 to 980. He wrote the missing lines later on fol. 68v-69r, and they are given there.",
    "68r": "This leaf stands after the end of Book VI. The top of the first column has the last five lines of Book VI (VI.1282-1286), a later hand's ‹Finis› and note; below them begins the passage that was left out on fol. 17r.",
    "68v": "This leaf stands after the end of Book VI and carries passages left out earlier.",
    "69r": "This leaf stands after the end of Book VI and carries passages left out earlier. A hole in the parchment has damaged the ends of I.782-783.",
    "69v": "This leaf stands after the end of Book VI and carries a passage left out on fol. 13r. A hole in the parchment has damaged II.276-278; the opening of 277 is lost.",
}

ENTRIES = [
    # book, first line, slug tail, title, description, themes
    (1, 1, "book-1-lines-1-651-nothing-from-nothing", "On the Nature of Things, Book I (1): Nothing Comes from Nothing",
     "The prayer to Venus, the praise of Epicurus, the sacrifice of Iphianassa, and the first principles: nothing comes from nothing, nothing goes back to nothing, and all that exists is atoms and void.",
     ["atoms", "void", "venus", "epicurus"]),
    (1, 652, "book-1-lines-652-1117-the-infinite-universe", "On the Nature of Things, Book I (2): The Infinite Universe",
     "Against Heraclitus, Empedocles and Anaxagoras, who made the world of fire, of four elements or of tiny samples of everything; then the poet's task, and the proof that the universe has no edge.",
     ["infinity", "heraclitus", "empedocles", "anaxagoras"]),
    (2, 1, "book-2-lines-1-574-the-motion-of-atoms", "On the Nature of Things, Book II (1): The Motion of Atoms",
     "The calm of the wise, the dust in the sunbeam, the speed of the atoms, the small swerve that breaks fate, and the shapes that make things sweet or bitter, soft or hard.",
     ["atoms", "swerve", "free-will"]),
    (2, 575, "book-2-lines-575-1174-many-worlds", "On the Nature of Things, Book II (2): Many Worlds",
     "The procession of the Great Mother, atoms without colour, sound, smell or feeling, worlds beyond number, and an earth that is growing old.",
     ["atoms", "cybele", "many-worlds"]),
    (3, 1, "book-3-lines-1-421-mind-and-soul", "On the Nature of Things, Book III (1): Mind and Soul",
     "The praise of Epicurus, the fear of death behind greed and ambition, and what mind and soul are: parts of the body, made of very small and quick atoms.",
     ["soul", "mind", "epicurus"]),
    (3, 422, "book-3-lines-422-1094-death-is-nothing-to-us", "On the Nature of Things, Book III (2): Death Is Nothing to Us",
     "The proofs that the soul dies with the body, and the conclusion that death is nothing to us, with Nature's rebuke to those who grieve at having to leave life.",
     ["soul", "death", "mortality"]),
    (4, 1, "book-4-lines-1-600-images-and-the-senses", "On the Nature of Things, Book IV (1): Images and the Senses",
     "Thin films that leave the surface of things and strike the eyes, mirrors and illusions, why the senses must be trusted, and how voice and echo travel.",
     ["senses", "vision", "illusion"]),
    (4, 601, "book-4-lines-601-1287-dreams-and-desire", "On the Nature of Things, Book IV (2): Dreams and Desire",
     "Taste and smell, how the mind forms images, sleep and dreams, and the famous attack on the passion of love.",
     ["dreams", "senses", "love"]),
    (5, 1, "book-5-lines-1-424-the-world-had-a-beginning", "On the Nature of Things, Book V (1): The World Had a Beginning",
     "Epicurus set above Hercules, the argument that the world was not made for us by gods, and the proofs that it was born and will end.",
     ["epicurus", "cosmos", "gods"]),
    (5, 425, "book-5-lines-425-927-sky-and-first-life", "On the Nature of Things, Book V (2): The Sky and the First Living Things",
     "How the world formed out of a storm of atoms, the movements and light of sun, moon and stars, and how earth bore the first plants and animals, some of which could not survive.",
     ["cosmos", "astronomy", "origins-of-life"]),
    (5, 928, "book-5-lines-928-1457-the-first-human-beings", "On the Nature of Things, Book V (3): The First Human Beings",
     "The hard life of the first people, fire, families and speech, kings and laws, the origin of religion, metals, war, weaving, farming and music.",
     ["origins-of-civilization", "language", "religion"]),
]
CURLY = "Curly brackets mark a line that the page has and that the editor struck out as a repetition."


def esc(t):
    return html.escape(t, quote=False)


def squeeze(t):
    return re.sub(r"\s+", " ", t).strip()


def parse(spec):
    out = []
    for part in spec.split(";"):
        b, r = part.split(":")
        for x in r.split(","):
            a, _, z = x.partition("-")
            out += [(int(b), i) for i in range(int(a), int(z or a) + 1)]
    return out


PAGES = [(f, parse(s), s, a, z) for f, s, a, z in (ln.split("|") for ln in PAGES_TEXT.split("\n"))]


def latin():
    """{(book, line): (text, whole_line_struck_out)}; words the editor added inside a line are in [ ]."""
    raw = (SRC / "phi0550.phi001.perseus-lat1.xml").read_text()
    res = {}
    for bi, book in enumerate(re.split(r'<div type="textpart" subtype="book"', raw)[1:6], 1):
        for n, t in re.findall(r'<l n="([^"]*)">(.*?)</l>', book, re.S):
            t = re.sub(r"<reg>.*?</reg>", "", t, flags=re.S)
            for tag, m in (("<del>", "["), ("</del>", "]"), ("<add>", "["), ("</add>", "]")):
                t = t.replace(tag, m)
            t = squeeze(html.unescape(re.sub(r"</?[a-zA-Z][^>]*>", "", t))).replace("<", "[").replace(">", "]")
            if not n.isdigit():
                assert re.fullmatch(r"[* ]*", t), (bi, n, t)
                continue
            t = squeeze(re.sub(r"\* \* \*", "", t))
            struck = bool(re.fullmatch(r"\[[^\[\]]*\][.,;:]?", t)) and t.count(" ") > 2
            if struck:
                t = t.replace("[", "{").replace("]", "}")
            assert (bi, int(n)) not in res
            res[bi, int(n)] = (t, struck)
    t, s = res[3, 1066]
    assert t.endswith("oblivia quaerit,")
    res[3, 1066] = (t.replace("oblivia quaerit,", "[oblivia quaerit,"), s)
    t, s = res[3, 1067]
    res[3, 1067] = (t.replace("petit atque", "petit] atque"), s)
    assert "petit] atque" in res[3, 1067][0]
    # printed by the digital text as aATERa and tutaaTAa
    t, s = res[4, 346]
    res[4, 346] = (re.sub(r"\[ATER\]", "[ater]", t), s)
    t, s = res[5, 859]
    res[5, 859] = (t.replace("tuta[TA]", "tuta[ta]"), s)
    return res


def dash(t):
    t = re.sub(r"(?<=[^\s-])-(?=\s|$)", "\u2014", t)
    return re.sub(r"\u2014 ", "\u2014", t)


def english():
    """per book: list of [kind, text]; cards: {index: Latin line of the edition}"""
    raw = (SRC / "phi0550.phi001.perseus-eng1.xml").read_text()
    books, cards = {}, {}
    for bi, x in enumerate(re.split(r'subtype="book"', raw)[1:6], 1):
        ls, cs = [], {}
        for m in re.finditer(r'subtype="card" n="(\d+)"|<head>(.*?)</head>|<l\b[^>]*>(.*?)</l>', x, re.S):
            if m.group(1):
                cs[len(ls)] = int(m.group(1))
            elif m.group(2) is not None:
                ls.append(["h", squeeze(re.sub("<[^>]+>", "", m.group(2)))])
            else:
                ls.append(["l", squeeze(re.sub("<[^>]+>", "", html.unescape(m.group(3))))])
        books[bi], cards[bi] = ls, cs
    for b, i, bad, good in ENG_FIX:
        assert books[b][i][1].count(bad) == 1, (b, i, bad, books[b][i])
        books[b][i][1] = books[b][i][1].replace(bad, good)
    for b, i, j, new in ENG_MARK:
        assert len(new) <= j - i + 1
        for k in range(i, j + 1):
            books[b][k][1] = new[k - i] if k - i < len(new) else ""
    for (b, n), (i, ph) in NOENG.items():
        note = f"[line{'s' if re.search('[-,]', n) else ''} {n} repeated on the page, left out by the translator]"
        t = books[b][i][1]
        assert ph is None or t.count(ph) == 1, (b, n, t)
        k = t.index(ph) if ph else 0
        books[b][i][1] = (t[:k] + "\n" + note + "\n" + t[k:]).strip("\n")
    return books, cards


def runs(lines):
    """the lines of one book on one page, joined over lines absent from the manuscript, as runs of the edition's order"""
    b = lines[0][0]
    s = {n for _, n in lines}
    for a, z in ABSENT[b]:
        if a - 1 in s:
            s |= set(range(a, z + 1))
    out = []
    for n in sorted(s):
        if out and n == out[-1][1] + 1 and n not in BREAKS.get(b, ()) :
            out[-1][1] = n
        else:
            out.append([n, n])
    return [tuple(r) for r in out]


def cut(c):
    return c if isinstance(c, tuple) else (c, None)


used = set()


def eng_run(b, a, z, books, cards):
    if (b, a) == (3, 858):
        return [["<sup>858</sup>(From which we are to-day) of old were set"]]
    if b == 3 and a == 859:
        return []
    ls = books[b]
    i, p = cut(CUTS[b, a])
    used.add((b, a))
    nxt = z + 1
    if b == 3 and z == 857:
        nxt = 863
    if (b, z) in ENDS:
        j, q = cut(ENDS[b, z])
    elif (b, nxt) in CUTS:
        j, q = cut(CUTS[b, nxt])
        used.add((b, nxt))
    else:
        assert (b, nxt) in ((1, 1118), (2, 1175), (3, 1095), (4, 1288), (5, 1458)), (b, a, z)
        j, q = len(ls), None
    if p is None and i > 0 and ls[i - 1][0] == "h":
        i -= 1
    if q is None and j < len(ls) and j > 0 and ls[j - 1][0] == "h":
        j -= 1
    paras, first = [[]], True
    for k in range(i, j + (1 if q else 0)):
        kind, t = ls[k]
        lo = t.index(p) if (k == i and p) else 0
        hi = t.index(q) if (k == j and q) else len(t)
        assert not (k == i and p) or t.count(p) == 1, (b, a, t)
        assert not (k == j and q) or t.count(q) == 1, (b, z, t)
        t = t[lo:hi].strip()
        if not t:
            continue
        if kind == "h":
            if not t.startswith("BOOK "):
                paras += [[f"<strong>{esc(squeeze(t).capitalize())}</strong>"], []]
            continue
        num = ""
        if first:
            num, first = f"<sup>{a}</sup>", False
        elif k in cards[b] and lo == 0 and a < cards[b][k] <= z:
            num = f"<sup>{cards[b][k]}</sup>"
            paras.append([])
        parts = [esc(dash(u)) for u in t.split("\n") if u.strip()]
        parts = [u.replace(M, f"[{MISSING}]") for u in parts]
        parts = ["…" if re.fullmatch(r"[. ]+", u) else re.sub(r"\.{4}$", "….", re.sub(r"(?<!\.)\.{3}(?!\.)", "…", u)) for u in parts]
        parts = [f"<em>{u}</em>" if u.startswith("[line") else u for u in parts]
        parts[0] = num + parts[0]
        paras[-1] += parts
    return [x for x in paras if x]


def letters(t):
    t = t.lower().replace("v", "u").replace("j", "i").replace("ae", "e")
    return re.findall(r"[a-z]{2,}", t)


def matches(words, line, lat):
    have = set(letters(lat[line][0]))
    got = letters(words)
    return sum(w in have for w in got) / len(got)


def scan(folio, force):
    dst = SCAN_DIR / f"vlq94-f{folio}.jpg"
    if force or not dst.exists():
        op = int(folio[:-1]) + (6 if folio.endswith("r") else 7)
        im = Image.open(SRC / "photos" / f"opening-{op:02d}.jpg").convert("RGB")
        w, h = im.size
        box = (int(.02 * w), int(.03 * h), int(.505 * w), h) if folio.endswith("v") else (int(.495 * w), int(.03 * h), int(.98 * w), h)
        im = im.crop(box)
        im.thumbnail((1800, 1800), Image.LANCZOS)
        im.save(dst, quality=82, optimize=True)
    return f"{KEY}/{dst.name}"


def canvases():
    m = json.loads((SRC / "vlq94-manifest.json").read_text())
    return {i: c["label"]["none"][0] for i, c in enumerate(m["items"], 1)}


def spans(nums):
    out = []
    for n in nums:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(f"{a}-{z}" if z > a else str(a) for a, z in out)


def sections():
    """(book, folio, lines in page order), one or two per page, sorted in the reading order of the poem"""
    out = []
    for f, lines, spec, fw, lw in PAGES:
        groups = []
        for x in lines:
            if not groups or groups[-1][-1][0] != x[0]:
                groups.append([])
            groups[-1].append(x)
        res = []
        for g in groups:
            k = {"7v": 786, "51v": 980}.get(f)
            if k:
                res += [[x for x in g if x[1] < k], [x for x in g if x[1] >= k]]
            elif f == "13r" or f == "17r":
                k = {"13r": 305, "17r": 807}[f]
                res += [[x for x in g if x[1] < k], [x for x in g if x[1] >= k]]
            else:
                res.append(g)
        out += [(g[0][0], f, g) for g in res]
    # by the lowest line, except that the leaves keep their own order (33v before 34r and so on)
    return sorted(out, key=lambda s: (s[0], min(n for _, n in s[2])))


def build(force):
    lat = latin()
    books, cards = english()
    labels = canvases()
    page = {p[0]: p for p in PAGES}
    allp = [x for p in PAGES for x in p[1]]
    assert len(allp) == len(set(allp)), "a line is on two pages"
    absent = {(b, n) for b in ABSENT for a, z in ABSENT[b] for n in range(a, z + 1)}
    assert set(lat) == set(allp) | {x for x in absent if x in lat}, sorted(set(lat) ^ (set(allp) | absent))[:20]
    assert not absent & set(allp)
    for f, lines, spec, fw, lw in PAGES:
        op = int(f[:-1]) + (6 if f.endswith("r") else 7)
        lab = labels[op]
        assert (f"f{int(f[:-1]):03d}{f[-1]}" in lab) or (f.endswith("r") and lab.endswith(f"-{int(f[:-1]):03d}r")), (f, lab)
        assert matches(fw, FIRST_AS.get(f, lines[0]), lat) >= .5, (f, fw)
        assert f in LAST_LOOSE or matches(lw, lines[-1], lat) >= .5 or f == "32v", (f, lw)
    secs, plain = [], []
    todo = sections()
    count = {}
    for b, f, g in todo:
        count[f] = count.get(f, 0) + 1
    for b, f, g in todo:
        nums = [n for _, n in g]
        ab = [(a, z) for a, z in ABSENT[b] if a - 1 in nums]
        rows, prev, adds, curl = [], None, [], []
        for n in nums:
            t, struck = lat[b, n]
            t = esc(t)
            rows.append(f"<sup>{n}</sup>{t}")
            if struck:
                curl.append(n)
            adds += [(n, w) for w in re.findall(r"\[([^\]]+)\]?", t)] if n not in (1066, 1067) or b != 3 else []
            for a, z in ab:
                if n == a - 1:
                    rows.append(f"<sup>{a}{'-' + str(z) if z > a else ''}</sup><em>[{MISSING}]</em>")
        latin_html = "<p>" + "<br>\n".join(rows) + "</p>"
        paras = []
        rs = runs(g)
        for a, z in rs:
            paras += eng_run(b, a, z, books, cards)
        if (b, nums[0]) in NOENG_START:
            paras.insert(0, [f"<em>[line {NOENG_START[b, nums[0]]} repeated on the page, left out by the translator]</em>"])
        if (b, nums[-1]) in NOENG_END:
            paras[-1].append(f"<em>[line {NOENG_END[b, nums[-1]]} repeated on the page, left out by the translator]</em>")
        eng_html = "\n".join("<p>" + "<br>\n".join(x) + "</p>" for x in paras)
        assert M not in eng_html and eng_html.count("<p>") >= 1
        rng = spans(sorted(set(nums) | {n for a, z in ab for n in range(a, z + 1)}))
        fw, lw = page[f][3], page[f][4]
        note = (f"Leiden, VLQ 94, fol. {f}: De rerum natura, Book {ROMAN[b]}, lines {spans(nums) if sorted(nums) == nums else spans(sorted(nums))}. "
                f"The first written line of the page's text reads ‹{fw}› and the last ‹{lw}›, as the page has them, with abbreviations written out. "
                "Checked on enlarged crops of the photograph: the first and last lines, and the opening words of every written line between them.")
        if count[f] > 1:
            note += f" The page also carries lines shown in another section; this section has only the lines named."
        if sorted(nums) != nums:
            note += f" The lines stand on the page in this order: {spans(nums)}. The Latin is printed in that order and the English in the order of the poem."
        for a, z in ab:
            note += (f" Lines {a}-{z} are" if z > a else f" Line {a} is") + " not in this manuscript and marked so in both columns."
        if adds:
            note += " Words in square brackets in the Latin were added by the editor and are not on the page: " + ", ".join(f"{n} ‹{w}›" for n, w in adds) + "."
        if curl:
            note += f" Line{'s' if len(curl) > 1 else ''} {spans(curl)}, in curly brackets, {'are' if len(curl) > 1 else 'is'} on the page; the editor struck {'them' if len(curl) > 1 else 'it'} out as a repetition."
        for (mb, ma, mz), where in MOVED.items():
            if mb == b and set(nums) & set(range(ma, mz + 1)):
                note += f" Leonard's book has the English of lines {ma}-{mz} {where}; it is put back here beside its Latin."
        if f == "28r":
            note += " Line 858 is on the next page; Leonard's words for it are in square brackets."
        if f in EXTRA:
            note += " " + EXTRA[f]
        secs.append({"section": f"{ROMAN[b]}.{rng}", "original_ref": f"Lucretius, De rerum natura {ROMAN[b]}.{rng}; Leiden, VLQ 94, fol. {f}",
                     "original_text": latin_html, "text": eng_html, "scan_pages": [scan(f, force)], "scan_note": note, "_f": f, "_b": b, "_a": min(nums)})
        plain.append(f"[{ROMAN[b]}.{rng} fol. {f}]\n" + re.sub("<[^>]+>", "", eng_html))
    assert set(CUTS) - used == {(3, 858), (3, 859)}, set(CUTS) - used
    (SRC / "leonard1916-cut.txt").write_text("\n\n".join(plain))
    texts = []
    for ei, (b, a, suf, title, desc, themes) in enumerate(ENTRIES):
        nb = ENTRIES[ei + 1][:2] if ei + 1 < len(ENTRIES) else (9, 0)
        part = [s for s in secs if (b, a) <= (s["_b"], s["_a"]) < nb]
        assert part[0]["_a"] == a
        slug = PREFIX + suf
        fol = []
        for s in part:
            if s["_f"] not in fol:
                fol.append(s["_f"])
        main = [f for f in fol if int(f[:-1]) < 60]
        late = [f for f in fol if int(f[:-1]) > 60]
        where = f"fol. {main[0]}-{main[-1]}" + (f" and {', '.join(late)}" if late else "")
        moved = (f"<p>Part of the text of this section of the poem ({'; '.join(s['section'] for s in part if s['_f'] in late)}) was skipped by the scribe and written later on leaves at the "
                 f"end of the book, after Book VI. It is shown here where it belongs in the poem, with the photograph of the later leaf (fol. {', '.join(late)}).</p>") if late else ""
        intro = (f"<p>{esc(desc)}</p>"
                 "<p>Titus Lucretius Carus wrote De rerum natura, On the Nature of Things, in the 50s BCE. In six books of verse it explains the philosophy of Epicurus to Roman readers: "
                 "the world is made of atoms and void, the gods do not rule it, and death is not to be feared.</p>"
                 "<p>The photographs show Leiden, VLQ 94, called the Codex Quadratus from its square shape. It was written in north-eastern France in the 9th century and is one of the two oldest "
                 f"complete copies of the poem. This part is on {where}.</p>" + moved +
                 "<p>Each section is a page of the manuscript, or the part of a page that belongs to this book, with its photograph. The Latin beside it is a printed edition, not a transcription: "
                 "the words of the manuscript often differ. Square brackets in the Latin mark words the editor added, which are not on the page; curly brackets mark lines that are on the page and that "
                 "the editor struck out as repetitions. Lines that this manuscript does not have are marked as missing in both columns.</p>")
        source = f"Leiden, VLQ 94, {where} (Leiden University Libraries) + Munro's Latin (Perseus) + Leonard's English (Dutton 1916, Perseus)"
        pages, caps = [], []
        for s in part:
            if s["scan_pages"][0] not in pages:
                pages.append(s["scan_pages"][0])
                caps.append(f"Leiden, VLQ 94, fol. {s['_f']}")
        entry = {
            "id": slug, "slug": slug, "title": title, "language": "Latin / English", "source": source,
            "description": f"{desc} Page by page on the 9th-century Codex Quadratus, Leiden VLQ 94, {where}.",
            "introduction": intro,
            "translator_notes": [
                "Leonard's English is verse and does not match the Latin line for line. The small numbers in it are Latin line numbers. Where a page of the manuscript ends inside one of his sentences, the English is cut at the nearest clause.",
                "Square brackets in the English are Leonard's own additions, or his words for something that is not on the page. Dots mark places where he or the editor thought lines had been lost.",
                "The section headings in the English are Leonard's.",
                "Leonard's book moves a few passages of the poem (II.456-463, III.526-547 and 912-918, IV.706-721 and 818-822). They are put back here in the order of the Latin and of the manuscript.",
                "Slips of the digital English text were corrected from two scans of the 1916 book.",
        "The digital Latin text does not name the printed edition it was taken from. It is credited to H. A. J. Munro here because, of five editions compared, his (Cambridge 1886) agrees with it most closely by far.",
            ],
            "translation": [{k: v for k, v in s.items() if not k.startswith("_")} for s in part],
            "verification": {
                "scan_source": f"Leiden University Libraries, VLQ 94, {', '.join('fol. ' + f for f in fol)}; IIIF images of the openings, cropped to the page; library description {RECORD}",
                "scan_license": "Public Domain Mark 1.0 (stated in the library's IIIF manifest); credit: Leiden University Libraries, VLQ 94",
                "scan_manuscript": "Leiden, Universitaire Bibliotheken, VLQ 94 (Codex Quadratus); parchment, 69 leaves, two columns; north-eastern France, 9th century (Bischoff)",
                "scan_mapping": ("Direct visual check of every page: first and last written lines and the opening words of each line between them, read on enlarged crops of the photographs and compared with the "
                                 "edition; leaf numbers from the canvas labels of the library's IIIF manifest and the numbers on the leaves; the displaced passages agree with the library's description"),
                "scan_mapping_urls": [json.loads((SRC / "vlq94-manifest.json").read_text())["id"], RECORD],
                "scan_local_paths": pages,
                "original_text_source": ("Lucretius, De rerum natura, Perseus Digital Library phi0550.phi001.perseus-lat1, " + LAT_URL + "; the file does not name its printed source; "
                                         "comparison with five printed editions shows the text of H. A. J. Munro (4th edition, Cambridge 1886)"),
                "original_text_license": "edition public domain (1886); Perseus digital text CC BY-SA 4.0",
                "translation_source": ("William Ellery Leonard, Of the Nature of Things: A Metrical Translation (New York: E. P. Dutton, 1916); Perseus Digital Library phi0550.phi001.perseus-eng1, " + ENG_URL +
                                       "; compared with two scans of the 1916 book, " + " and ".join(BOOK_URLS)),
                "translation_license": "public domain in the US (published 1916); Perseus digital text CC BY-SA 4.0",
                "translator": "William Ellery Leonard (1916)", "verified_date": VERIFIED,
            },
        }
        (PUB / f"{slug}.json").write_text(json.dumps(entry, ensure_ascii=False, indent=2))
        texts.append({
            "id": slug, "slug": slug, "order": ei + 1, "title": title, "author_id": "lucretius", "language": "Latin", "era": "Late Republic",
            "tradition": "roman", "category": "philosophy", "date_approx": "c. 55 BCE; manuscript 9th century", "century": -1,
            "source": source, "description": entry["description"], "themes": ["lucretius", "epicureanism"] + themes + ["latin", "verified"],
            "is_first_translation": False, "status": "published",
            "scans": {"pages": [{"file": p, "caption": c} for p, c in zip(pages, caps)]}})
        print(slug, len(part), "sections", where)
    assert sum(len(json.loads((PUB / f"{t['slug']}.json").read_text())["translation"]) for t in texts) == len(secs)
    COLL.write_text(json.dumps({"collection": {
        "key": KEY, "prefix": PREFIX, "label": "Lucretius: On the Nature of Things", "group": "Rome", "date_sort": -55,
        "author_name": "Lucretius (c. 99-55 BCE); Leiden manuscript of the 9th century",
        "source_url": RECORD, "critical_edition": "Munro, T. Lucreti Cari De rerum natura, via Perseus",
        "translator_name": "William Ellery Leonard (Dutton, 1916)", "original_lang_label": "Latin · Munro", "original_lang_code": "la", "edition_label": "",
        "search_terms": "lucretius de rerum natura on the nature of things epicurus epicurean epicureanism atoms atomism void swerve clinamen venus iphigenia iphianassa soul death simulacra love plague evolution memmius codex quadratus leiden vossianus munro leonard",
        "description": "Lucretius' On the Nature of Things, Books I-V, page by page on the 9th-century Codex Quadratus in Leiden, with Munro's Latin and Leonard's English verse."},
        "texts": texts}, ensure_ascii=False, indent=2))
    print(len(secs), "sections", len({s["scan_pages"][0] for s in secs}), "images")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="re-make the page images")
    a = ap.parse_args()
    SCAN_DIR.mkdir(parents=True, exist_ok=True)
    build(a.force)
