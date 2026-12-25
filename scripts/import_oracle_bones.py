#!/usr/bin/env python3
"""Import the oracle-bones collection.

Three parts for every section:
  1. Photograph: Cambridge University Library, Hopkins Collection of inscribed
     oracle bones, from Cambridge Digital Library IIIF (CC BY-NC 4.0).
  2. Original text: the modern-character transcription printed by L. C. Hopkins,
     "The Archives of an Oracle", Journal of the Royal Asiatic Society 1915,
     pp. 49-61 (sentences 106-155 are facsimiled on the plate facing p. 289).
  3. English: Hopkins's translation printed beside each sentence in the same article.

Hopkins printed no specimen numbers. Each sentence was matched to its bone by
number through the Cambridge finding list (CUL number, Hopkins's own H number,
Yingcang number) and then checked by eye against the photograph and against
Hopkins's facsimile. The table BONES below records that check.

Run from the repository root:
    python3 scripts/import_oracle_bones.py            # build entries from saved sources
    python3 scripts/import_oracle_bones.py --fetch    # also fetch any missing photographs
"""
import io
import json
import os
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = "oracle-bones"
SRC = os.path.join(ROOT, "data", "sources", KEY)
PHOTOS = os.path.join(SRC, "photos")
SCANS = os.path.join(ROOT, "site", "assets", "scans", KEY)
PUB = os.path.join(ROOT, "translations", "published")
UA = "theosis-library-builder/1.0 (static reference library; one request per 1.5 s)"
IIIF = "https://images.lib.cam.ac.uk/iiif/MS-CHI-BONES-CUL-%05d-000-%05d.jp2"
VIEW = "https://cudl.lib.cam.ac.uk/view/MS-CHI-BONES-CUL-%05d/%d"
MAX_SIDE = 2000
QUALITY = 82


def get(url, timeout=120):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    time.sleep(1.5)
    return data


def bone_box(thumb):
    """Bounding box of the bone in a reduced frame, as fractions of the frame.

    The Cambridge frames show the bone on black cloth, some with a grey scale bar
    along the top edge. The frame is averaged in blocks of eight pixels so that
    lint on the cloth disappears. The scale bar is told from the bone by colour
    (the bar is neutral grey, the bone is warmer: red well above blue). Rows of
    the bar are skipped and the box of the bone is taken, with a small margin."""
    from PIL import Image
    g = thumb.convert("RGB")
    g = g.resize((max(1, g.width // 8), max(1, g.height // 8)), Image.BOX)
    w, h = g.size
    px = g.load()

    def is_bar(p):
        return p[0] > 90 and p[0] - p[2] < 18

    def is_bone(p):
        return p[0] > 60 and p[0] - p[2] >= 18

    y0 = 0
    bar_rows = [y for y in range(h // 3)
                if sum(1 for x in range(w) if is_bar(px[x, y])) >= 0.3 * w]
    if bar_rows:
        y0 = max(bar_rows) + 2
    xs, ys = [], []
    for y in range(y0, h):
        for x in range(w):
            if is_bone(px[x, y]):
                xs.append(x)
                ys.append(y)
    m = 0.025 * max(w, h)
    return (max(0, min(xs) - m) / w, max(y0, min(ys) - m) / h,
            min(w, max(xs) + 1 + m) / w, min(h, max(ys) + 1 + m) / h)


def load_boxes():
    path = os.path.join(PHOTOS, "bone-boxes.json")
    return json.load(open(path)) if os.path.exists(path) else {}


def save_boxes(boxes):
    with open(os.path.join(PHOTOS, "bone-boxes.json"), "w") as f:
        json.dump(boxes, f, indent=1, sort_keys=True)
        f.write("\n")


def fetch_photo(cul, face, name, detail=None, fetch=False):
    """One face of one bone, cut to the bone or to a named part of it.

    detail is (x0, y0, x1, y1) as fractions of the bone's own box. The fetched
    JPEG is kept under data/sources/oracle-bones/photos/ and the published copy
    (long side at most 2,000 px, quality 82, never enlarged) is written to
    site/assets/scans/oracle-bones/."""
    from PIL import Image
    os.makedirs(PHOTOS, exist_ok=True)
    os.makedirs(SCANS, exist_ok=True)
    raw = os.path.join(PHOTOS, name)
    out = os.path.join(SCANS, name)
    base = IIIF % (cul, face)
    if not os.path.exists(raw):
        if not fetch:
            raise SystemExit("missing photograph %s: run with --fetch" % name)
        boxes = load_boxes()
        k = "%d/%d" % (cul, face)
        if k not in boxes:
            info = json.loads(get(base + "/info.json"))
            W, H = info["width"], info["height"]
            thumb = Image.open(io.BytesIO(get(base + "/full/,1000/0/default.jpg")))
            fx0, fy0, fx1, fy1 = bone_box(thumb)
            boxes[k] = {"box": [int(fx0 * W), int(fy0 * H), int((fx1 - fx0) * W), int((fy1 - fy0) * H)],
                        "full": [W, H]}
            save_boxes(boxes)
        X, Y, W, H = boxes[k]["box"]
        d = detail or (0.0, 0.0, 1.0, 1.0)
        x, y = X + int(d[0] * W), Y + int(d[1] * H)
        w, h = int((d[2] - d[0]) * W), int((d[3] - d[1]) * H)
        size = "!%d,%d" % (MAX_SIDE, MAX_SIDE) if max(w, h) > MAX_SIDE else "full"
        data = get("%s/%d,%d,%d,%d/%s/0/default.jpg" % (base, x, y, w, h, size))
        with open(raw, "wb") as f:
            f.write(data)
        with open(os.path.join(PHOTOS, "regions.tsv"), "a") as f:
            f.write("%s\t%d\t%d\t%d,%d,%d,%d\t%s\n" % (name, cul, face, x, y, w, h, size))
    im = Image.open(raw).convert("RGB")
    if max(im.size) > MAX_SIDE:
        s = MAX_SIDE / float(max(im.size))
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im.save(out, "JPEG", quality=QUALITY)
    return im.size


# ---------------------------------------------------------------------------
# The bones. Chinese and English are copied from the page images of Hopkins
# 1915 (data/sources/oracle-bones/jras-pages/j1915-n76.jpg to n79.jpg, pp. 54-57),
# sentence by sentence. Day names are italic in the print. In no. 139 the first
# sort looks like 已; Hopkins romanises it chi, so it is 己.
# ---------------------------------------------------------------------------

PERIODS = {
    "I": "Period I of the five periods of Shang inscriptions (reign of Wu Ding)",
    "II": "Period II of the five periods of Shang inscriptions (reigns of Zu Geng and Zu Jia)",
    "III": "Period III of the five periods of Shang inscriptions (reigns of Lin Xin and Kang Ding)",
    "IV": "Period IV of the five periods of Shang inscriptions (reigns of Wu Yi and Wen Ding)",
    "V": "Period V of the five periods of Shang inscriptions (reigns of Di Yi and Di Xin, the last two Shang kings)",
}
CENTURY = {"I": -13, "II": -12, "III": -12, "IV": -12, "V": -11}
LEXICON = "the Academia Sinica lexicon database of pre-Qin inscriptions"

BONES = [
    {
        "slug": "cul-0004", "cul": 4, "h": "474", "ying": "1011", "period": "I", "ark": "cckk2j9v0",
        "material": "ox shoulder blade", "detail": (0.0, 0.36, 1.0, 0.84),
        "shows": "obverse; the photograph is cut to the lower middle of the strip, where this inscription stands",
        "title": "Oracle Bone CUL 4: No Rain Before the Day Kêng-hsü",
        "themes": ["rain", "weather"],
        "about": "A charge about rain: counting from the day of the divination to the day gengxu (kêng-hsü in Hopkins's spelling), it will not rain.",
        "sections": [{
            "no": 145, "page": 57,
            "zh": "貞自今至于庚戌不其雨",
            "en": "Took an omen that from now till the day <em>kêng-hsü</em> it will not rain.",
            "where": "The inscription stands under the scored line, and its graphs are filled with red pigment. Three columns read from right to left: 貞自今, then 至于庚, then 戌不其雨. Checked against Hopkins's facsimile no. 145, which shows the same three columns.",
        }],
    },
    {
        "slug": "cul-0180", "cul": 180, "h": "530", "ying": "1957", "period": "II", "ark": "0g2h59gz4",
        "material": "bone", "detail": (0.0, 0.10, 1.0, 0.52),
        "shows": "obverse; the photograph is cut to the upper part of the strip, where this inscription stands",
        "title": "Oracle Bone CUL 180: An Announcement to Father Ting",
        "themes": ["ancestors", "ritual"],
        "about": "A charge about making an announcement to an ancestor addressed as Father Ding (Ting in Hopkins's spelling).",
        "sections": [{
            "no": 147, "page": 57,
            "zh": "己卯貞告于父丁",
            "en": "On the day <em>chi-mao</em> took an omen as to an announcement to Father Ting.",
            "where": "己卯貞告 runs down the middle of the bone, 于父 stands in a short column to its right, and 丁 to the right of 于. Checked against Hopkins's facsimile no. 147, which has the same arrangement. Hopkins reads the date and the charge as one sentence; under Yingcang 1957 " + LEXICON + " lists 己卯 and 貞告于父丁 as separate items.",
        }],
    },
    {
        "slug": "cul-0271", "cul": 271, "h": "", "ying": "2306", "period": "III", "ark": "gh45m5sm1",
        "material": "bone", "detail": (0.68, 0.52, 1.0, 0.78),
        "shows": "obverse; the photograph is cut to the right-hand edge of the bone, where this inscription stands",
        "title": "Oracle Bone CUL 271: The King's Hunting",
        "themes": ["hunting", "king"],
        "about": "A charge on the day yihai about the king's hunt: there will be no mishap.",
        "sections": [{
            "no": 135, "page": 56,
            "zh": "乙亥卜貞王其田無災",
            "en": "On the day <em>i-hai</em> took an omen as to the king's hunting: no mishap.",
            "where": "Three short columns read from left to right: 乙亥卜, then 貞王其, then 田無災. 乙, 亥, 貞, 王, 田, 無 (written 亡) and 災 are plain on the photograph; the foot of the first two columns, where 卜 and 其 belong, is crossed by a crack. Checked against Hopkins's facsimile no. 135, which shows the same three columns. Under Yingcang 2306 " + LEXICON + " lists this inscription and one other hunting charge and marks the rest of the carving on the bone as forged (其餘偽刻).",
        }],
    },
    {
        "slug": "cul-0082", "cul": 82, "h": "375", "ying": "2402", "period": "IV", "ark": "n6c8h7vrc",
        "material": "ox shoulder blade", "detail": None, "shows": "obverse, whole face",
        "title": "Oracle Bone CUL 82: A Sacrifice to Tsu I",
        "themes": ["ancestors", "sacrifice"],
        "about": "A charge on the day jihai about a sacrifice to the ancestor Zu Yi (Tsu I in Hopkins's spelling).",
        "sections": [{
            "no": 139, "page": 56,
            "zh": "己亥貞其祠于祖乙",
            "en": "On the day <em>chi-hai</em> took an omen as to the sacrifice to Tsu I.",
            "where": "Upper middle of the piece, in large graphs. Three columns read from right to left: 己亥, then 貞其 and the sacrifice graph that Hopkins printed as 祠, with 乙 at the foot of that column, then 于祖. Checked against Hopkins's facsimile no. 139, which shows the same three columns. Under Yingcang 2402 " + LEXICON + " transcribes the sacrifice graph as 餗.",
        }],
    },
    {
        "slug": "cul-0605", "cul": 605, "h": "377", "ying": "2593", "period": "V", "ark": "x1j3f39q7",
        "material": "bone", "detail": (0.0, 0.36, 1.0, 0.66),
        "shows": "obverse; the photograph is cut to the middle of the strip, where this inscription stands",
        "title": "Oracle Bone CUL 605: No Floods This Harvest",
        "themes": ["harvest", "floods", "weather"],
        "about": "A charge on the day guichou about the harvest year: there will be no great flood.",
        "sections": [{
            "no": 140, "page": 57,
            "zh": "癸丑卜貞今歲無大水",
            "en": "On the day <em>kuei-ch’ou</em>, ascertained by omen that this harvest there will be no floods.",
            "where": "Two columns: 癸丑卜貞今 on the left and 歲無大水 on the right. 癸, 丑, 卜 and 貞 can be followed down the left column, and 歲, 無 (written 亡), 大 and 水 down the right. Checked against Hopkins's facsimile no. 140, which shows the same two columns. Hopkins notes that his no. 141, a rain inscription, is on the same bone; it stands above this one, outside the photograph.",
        }],
    },
    {
        "slug": "cul-0269", "cul": 269, "h": "469", "ying": "2557", "period": "V", "ark": "k4f2n2nn3",
        "material": "bone", "detail": (0.25, 0.47, 1.0, 0.74),
        "shows": "obverse; the photograph is cut to the lower middle of the strip, around the crack, where this inscription stands",
        "title": "Oracle Bone CUL 269: The King Moving to Shao",
        "themes": ["king", "journeys"],
        "about": "One of a run of charges on successive days about the king going to a place Hopkins read as Shao: nothing harmful in going or returning.",
        "sections": [{
            "no": 111, "page": 54,
            "zh": "戊申卜貞王徙于邵往來無災",
            "en": "On the day <em>mou-shên</em> took an omen as to the king moving to Shao: nothing harmful in going or returning.",
            "where": "The bone carries a run of charges about the king going to this place on successive days, and its surface is stained. Of this charge 申, 卜 and 貞 can be made out in the left-hand column above the crack and 王 below it, with the place-name graph to the right of 王. The match rests on the bone number and on Hopkins's facsimile no. 111: the Cambridge finding list equates CUL 269 with Hopkins's H 469 and Yingcang 2557, and under Yingcang 2557 " + LEXICON + " lists a charge dated 戊申 about the king going to this place, the third of five on the bone.",
        }],
    },
    {
        "slug": "cul-0347", "cul": 347, "h": "721", "ying": "2561", "period": "V", "ark": "5hh5kh80t",
        "material": "turtle shell", "detail": None, "shows": "obverse, whole fragment",
        "title": "Oracle Bone CUL 347: The King Moving to the Capital and to Yung",
        "themes": ["king", "journeys"],
        "about": "Two charges, three days apart, about the king going to two places: nothing harmful in going or returning.",
        "sections": [
            {
                "no": 117, "page": 54,
                "zh": "辛卯卜貞王徙于京往來無災",
                "en": "On the day <em>hsin-mao</em> took an omen as to the king moving to the capital: nothing harmful in going or returning.",
                "where": "Centre of the fragment, to the left of the hole. Four columns read from right to left: 辛卯卜貞, then 王徙于, then the place name and 往, then 來無災. Hopkins printed the place name as 京; the bone has two graphs there. Checked against Hopkins's facsimile no. 117, which shows the same four columns.",
            },
            {
                "no": 118, "page": 54,
                "zh": "戊子卜貞王徙于雝往來",
                "en": "On the day <em>mou-tzŭ</em> took an omen as to the king moving to Yung: in going or returning . . .",
                "where": "Upper right of the fragment. Four columns read from right to left: 戊子卜 down the right-hand edge, then 貞王徙, then 于雝往, then 來 alone at the head of the fourth. Hopkins adds beside this sentence: [the usual <em>wu tsai</em>, “nothing harmful,” is omitted]. Checked against Hopkins's facsimile no. 118, which shows the same four columns.",
            },
        ],
    },
    {
        "slug": "cul-0360", "cul": 360, "h": "689", "ying": "2560", "period": "V", "ark": "zm9zjz8ws",
        "material": "bone", "detail": (0.0, 0.44, 0.5, 0.80),
        "shows": "obverse; the photograph is cut to the left-hand edge of the bone below its middle, where these two inscriptions stand in small fine graphs",
        "title": "Oracle Bone CUL 360: The King Moving, the King Hunting",
        "themes": ["king", "journeys", "hunting"],
        "about": "Two charges, on the days dinghai and renwu, about the king going out and the king hunting: nothing harmful in going or returning.",
        "sections": [
            {
                "no": 112, "page": 54,
                "zh": "丁亥卜貞王徙往來無災",
                "en": "On the day <em>ting-hai</em> took an omen as to the king moving: nothing harmful in going or returning.",
                "where": "The upper of the two inscriptions at this edge. Three short columns read from right to left: 丁亥卜貞, then 王徙往, then 來無災. Checked against Hopkins's facsimile no. 112, which shows the same three columns. Under Yingcang 2560 " + LEXICON + " lists three charges of this kind and marks the rest of the carving on the bone as forged (其餘偽刻); some of that larger carving shows at the right of the photograph.",
            },
            {
                "no": 113, "page": 54,
                "zh": "壬午卜貞王田往來無災",
                "en": "On the day <em>jên-wu</em> took an omen as to the king hunting: nothing harmful in going or returning.",
                "where": "The lower of the two inscriptions at this edge, directly under the last. Three short columns read from right to left: 壬午卜貞, then 王田往來, then 無災. Checked against Hopkins's facsimile no. 113, which shows the same three columns.",
            },
        ],
    },
    {
        "slug": "cul-0375", "cul": 375, "h": "742", "ying": "2542", "period": "V", "ark": "gk363t1ck",
        "material": "turtle shell", "detail": None, "shows": "obverse, whole fragment",
        "title": "Oracle Bone CUL 375: A Royal Hunt and Its Tally",
        "themes": ["hunting", "king"],
        "about": "The king himself divines about a hunt, reads the cracks as lucky, and the catch is counted at the end.",
        "sections": [{
            "no": 121, "page": 55,
            "zh": "王卜貞田秢往[來無]災王*曰吉茲記獲隹二百十五兔一雉二",
            "en": "The king took an omen as to hunting in Ling: [nothing] harmful in going [or returning]. The king's — said good luck. It is now noted that there were captured small birds 215, hare 1, pheasants 2.",
            "where": "The block of three long columns in the middle of the fragment, read from left to right: 王卜貞田, the place name and 往; then 災王, the graph Hopkins left as an asterisk, 曰吉茲 and the graph he printed as 記; then 獲 and the tally. The two characters Hopkins set in brackets are his filling of the formula: on the bone the first column ends with 往 and the second begins with 災. Checked against Hopkins's facsimile no. 121, which shows the same three columns. Under Yingcang 2542 " + LEXICON + " transcribes the tally as 隹二百五十象一雉二, where Hopkins printed 隹二百十五兔一雉二.",
        }],
    },
]

HOPKINS = ("L. C. Hopkins, \"The Archives of an Oracle\", Journal of the Royal Asiatic Society, January 1915, pp. 49-61 "
           "(sentences on pp. 54-57; facsimiles of sentences 106-155 on the plate with \"Notes on the Text\", April 1915, pp. 289-303)")
HOPKINS_SCAN = "https://archive.org/details/in.ernet.dli.2015.70562"
FINDING_LIST = ("Cambridge University Library, finding list of the Hopkins oracle bones "
                "(Wayback Machine copy of 2022-07-05, saved in data/sources/oracle-bones/cul-pages/)")
LEXICON_URL = "https://inscription.asdc.sinica.edu.tw/"


def name_of(b):
    return "cul-%04d-obverse.jpg" % b["cul"]


def ark(b):
    return "https://resolver.ark.lib.cam.ac.uk/ark:/12090/cula/" + b["ark"]


def ident(b):
    s = "Cambridge University Library CUL %d" % b["cul"]
    bits = []
    if b["h"]:
        bits.append("Hopkins's own number H %s" % b["h"])
    bits.append("Yingcang %s" % b["ying"])
    return s + " (" + ", ".join(bits) + ")"


def build_entry(b, order):
    slug = "verified-%s-%s" % (KEY, b["slug"])
    rel = "%s/%s" % (KEY, name_of(b))
    period = PERIODS[b["period"]]
    nos = [s["no"] for s in b["sections"]]
    nos_txt = " and ".join("no. %d" % n for n in nos)
    source = ("%s, Hopkins Collection (photograph: Cambridge Digital Library) + L. C. Hopkins, \"The Archives of an Oracle\", "
              "JRAS 1915, %s (Chinese transcription and English)" % (ident(b), nos_txt))
    desc = ("%s Inscribed on %s at the Shang royal seat at Yin (Yinxu, Anyang) and now %s, with L. C. Hopkins's "
            "transcription and translation of 1915." % (b["about"], b["material"], ident(b)))
    intro = (
        "<p>%s</p>"
        "<p>The piece is %s, found at Yinxu near Anyang, the last seat of the Shang kings, where bones and shells of this kind "
        "were heated until they cracked and the charge put to the cracks was then cut into the surface. It is %s. The Cambridge "
        "finding list of the collection places it in %s. Lionel Charles Hopkins (1854-1952) collected it in China and left it "
        "with the rest of his collection to Cambridge University Library.</p>"
        "<p>The Chinese shown here is not a modern edition. It is the transcription into modern characters that Hopkins printed in 1915, "
        "eleven years after the first book on the bones appeared, in a list of sentences copied from his own specimens, and the English "
        "is the translation he printed beside it. Hopkins gave no specimen numbers. The bone was found through the Cambridge finding list "
        "and a search of the published transcriptions of the British collections, and the inscription was then checked by eye on the "
        "photograph against the facsimile Hopkins drew of it. His “took an omen” stands for the opening words of a divination charge. "
        "Later study has changed several of his readings; where a later transcription of this inscription differs in a way that matters, "
        "the note under the photograph says so.</p>"
    ) % (b["about"], "a piece of " + b["material"], ident(b), period)
    notes = [
        "Chinese and English: %s. Public domain (published 1915; Hopkins died in 1952)." % HOPKINS,
        "The Chinese is given exactly as Hopkins printed it, in modern characters: 無 stands for the graph written 亡 on the bones, 徙 is his reading of a verb of the king's going that later transcriptions read differently, and an asterisk marks a graph he left unread. Square brackets are his.",
        "Hopkins's romanisation, printed between the Chinese and the English of each sentence, is left out. His notes on the sentences (JRAS 1915, pp. 289-303) are left out.",
        "This is a pioneer's reading of 1915 and is shown as a historical translation. It is the only English version of these inscriptions that could be found in the public domain or under an open licence.",
    ]
    sections = []
    for s in b["sections"]:
        sections.append({
            "section": "h%d" % s["no"],
            "original_ref": "Hopkins 1915, sentence %d (JRAS 1915, p. %d); %s, obverse" % (s["no"], s["page"], ident(b)),
            "original_text": "<p>%s</p>" % s["zh"],
            "text": "<p>%s</p>" % s["en"],
            "scan_pages": [rel],
            "scan_note": "%s, %s. %s" % (ident(b), b["shows"], s["where"]),
        })
    entry = {
        "id": slug,
        "slug": slug,
        "title": b["title"],
        "language": "Old Chinese (Shang oracle-bone inscription) / English",
        "source": source,
        "description": desc,
        "introduction": intro,
        "translator_notes": notes,
        "translation": sections,
        "verification": {
            "scan_source": "Cambridge Digital Library, Chinese Oracle Bones (Hopkins Collection), CUL %d: %s (IIIF manifest https://cudl.lib.cam.ac.uk/iiif/MS-CHI-BONES-CUL-%05d, image 1 of 2, the obverse)" % (b["cul"], ark(b), b["cul"]),
            "scan_license": "Images provided by Cambridge University Library under a Creative Commons Attribution-NonCommercial 4.0 licence (CC BY-NC 4.0), as stated in the Cambridge Digital Library record. The frame is cut to the bone%s and reduced to at most 2,000 px on the long side." % (", then to the part named in the scan note," if b["detail"] else ""),
            "scan_manuscript": "%s, %s, from Yinxu, Anyang; bequeathed by Lionel Charles Hopkins (1854-1952). %s." % (ident(b), b["material"], period[0].upper() + period[1:]),
            "scan_mapping": "By bone number, then by eye. Hopkins printed no specimen numbers, so each sentence was first located by searching %s (%s, used as a finding aid only) for its wording in the catalogue of British collections (Yingcang), and the Yingcang number was turned into the Cambridge number through the finding list. The inscription was then read on the photograph and compared, column by column, with the facsimile of the same sentence on Hopkins's plate. The scan note of each section records what was seen." % (LEXICON, LEXICON_URL),
            "scan_mapping_urls": [
                ark(b),
                "https://cudl.lib.cam.ac.uk/iiif/MS-CHI-BONES-CUL-%05d" % b["cul"],
                HOPKINS_SCAN,
                LEXICON_URL,
            ],
            "scan_local_paths": [rel],
            "original_text_source": "%s, sentence%s %s, read from the page images of the Internet Archive scan %s" % (HOPKINS, "s" if len(nos) > 1 else "", " and ".join(str(n) for n in nos), HOPKINS_SCAN),
            "original_text_license": "Public domain (inscription of the Shang period; transcription published 1915, Hopkins died 1952)",
            "translation_source": "%s, sentence%s %s, read from the page images of the Internet Archive scan %s" % (HOPKINS, "s" if len(nos) > 1 else "", " and ".join(str(n) for n in nos), HOPKINS_SCAN),
            "translation_license": "Public domain (published 1915; Hopkins died 1952)",
            "translator": "L. C. Hopkins (1915)",
            "verified_date": "2026-12-24",
        },
    }
    row = {
        "id": slug,
        "slug": slug,
        "order": order,
        "title": b["title"],
        "author_id": "shang-diviners",
        "language": "Old Chinese",
        "era": "Axial Age",
        "tradition": "chinese",
        "category": "inscription",
        "date_approx": "Late Shang (c. 1250-1050 BCE); %s" % period,
        "century": CENTURY[b["period"]],
        "source": source,
        "description": desc,
        "themes": ["oracle-bones", "shang", "divination"] + b["themes"] + ["verified"],
        "is_first_translation": False,
        "status": "published",
        "scans": {"pages": [{"file": rel, "caption": "CUL %d, obverse%s. Cambridge University Library, CC BY-NC 4.0" % (b["cul"], " (detail)" if b["detail"] else "")}]},
    }
    return entry, row


def main():
    fetch = "--fetch" in sys.argv
    os.makedirs(PUB, exist_ok=True)
    rows, mapping = [], ["sentence\tcul\thopkins_h\tyingcang\tfile\tdetail_box"]
    for i, b in enumerate(BONES, 1):
        size = fetch_photo(b["cul"], 1, name_of(b), b["detail"], fetch)
        entry, row = build_entry(b, i)
        with open(os.path.join(PUB, entry["slug"] + ".json"), "w", encoding="utf-8") as f:
            json.dump(entry, f, ensure_ascii=False, indent=2)
            f.write("\n")
        rows.append(row)
        for s in b["sections"]:
            mapping.append("%d\tCUL %d\t%s\t%s\t%s\t%s" % (s["no"], b["cul"], b["h"] or "-", b["ying"], name_of(b),
                                                     ",".join(str(v) for v in b["detail"]) if b["detail"] else "whole"))
        print("%-34s %d section(s) %dx%d" % (entry["slug"], len(b["sections"]), size[0], size[1]))
    with open(os.path.join(SRC, "mapping.tsv"), "w", encoding="utf-8") as f:
        f.write("\n".join(mapping) + "\n")
    coll = {
        "collection": {
            "key": KEY,
            "prefix": "verified-%s-" % KEY,
            "label": "Shang Oracle Bones (Cambridge, Hopkins Collection)",
            "group": "China",
            "date_sort": -1200,
            "author_name": "Diviners of the Shang kings at Yin (Anyang)",
            "source_url": "https://cudl.lib.cam.ac.uk/collections/chinese",
            "critical_edition": "L. C. Hopkins's transcription of 1915 (Journal of the Royal Asiatic Society)",
            "translator_name": "L. C. Hopkins (1915)",
            "original_lang_label": "Shang Chinese · Hopkins's transcription into modern characters",
            "original_lang_code": "lzh",
            "edition_label": "",
            "search_terms": "oracle bones oracle bone inscriptions jiaguwen 甲骨文 卜辭 shang yin yinxu anyang divination scapula plastron turtle shell hopkins cambridge wu ding rain harvest flood hunting royal hunt ancestor sacrifice tsu i zu yi father ding",
            "description": "Inscriptions cut into ox bone and turtle shell for the diviners of the last Shang kings, about 1250 to 1050 BCE: charges about rain, floods and the harvest, the king's journeys and hunts, and offerings to royal ancestors. Each is shown on a photograph of its own bone in Cambridge University Library, with the transcription and English that L. C. Hopkins, who collected the bones, printed in 1915.",
        },
        "texts": rows,
        "authors": [{
            "id": "shang-diviners",
            "name": "Diviners of the Shang court",
            "dates": "Late Shang (c. 1250-1050 BCE)",
            "century": -12,
            "era": "Axial Age",
            "tradition": "chinese",
            "language": "Chinese",
            "bio": "The diviners and scribes who cracked ox bones and turtle shells for the last Shang kings at Yin, near modern Anyang, and cut the charges into them. Their inscriptions are the oldest body of Chinese writing that survives.",
        }],
    }
    with open(os.path.join(ROOT, "data", "collections", KEY + ".json"), "w", encoding="utf-8") as f:
        json.dump(coll, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("%d entries, %d sections, %d image files" % (len(rows), sum(len(b["sections"]) for b in BONES), len(BONES)))


if __name__ == "__main__":
    main()
