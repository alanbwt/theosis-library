# QC review wave 2-b: yijing, shijing, upanishads, avesta-gathas, ashoka-edicts, lxx-alexandrinus, herodotus, amenemope, shipwrecked-sailor

Independent reviewer, 2026-11-12. This is the only file written; no project file was edited.

## Method

- For each sampled section the image(s) were opened, cropped and zoomed, and the first and last words, lines,
  columns or characters were read directly on the image. Those readings were compared with the `scan_note`,
  `original_text` and English. Chinese: the opening characters of every column on the page. Devanagari: the first
  and last lines of the folio. Avestan manuscript (N22): the Sanskrit gloss read after turning the image 180 degrees.
  LXX: the uncials at the head of column 1 and the page number. Ashoka: whether the plate is an impression (estampage)
  or a drawing, plus its line count and numbering. Egyptian: line and column counts and the rubrics.
- English was checked to cover the same passage (first and last sentence against the verse, line or section range).
- Introductions and notes were read for claims that are wrong.
- `python3 scripts/check_collection.py <key>` was run for all nine collections. All had **0 hard failures**.
  yijing had 12 warnings (expected short sections). lxx-alexandrinus had 2 one-image warnings (1 Chronicles, outside
  this scope). amenemope had 1 one-image warning. The other six collections had none.
- ashoka-edicts: every JSON file had mtime 21:00:58, because the importer was re-run. Scans for Jaugada (20:38-20:42),
  Shahbazgarhi (20:53) and Mansehra (20:59-21:00) were still being written, so those entries were skipped. Rupnath,
  Allahabad-Kosam (minor) and Sahasram were reviewed (scans written 20:25). lxx-alexandrinus: Genesis to Ruth only.

## Result

46 sections were checked against images: yijing 6, shijing 9 (6 odes), upanishads 5, avesta-gathas 3 chapters,
ashoka-edicts 4, lxx-alexandrinus 7, herodotus 6, amenemope 4 (all), shipwrecked-sailor 2 (all). Every sampled
page/column/line mapping holds on the image. Table: 54 rows, 43 OK, 3 DEFECT, 8 DOUBT.

| collection | entry | section | check | verdict | evidence |
|---|---|---|---|---|---|
| yijing | verified-yijing-25-wuwang | c49l | scan + text | OK | 49L, 8 cols: c1 象曰不耕穫未富也; c2 六三无妄之災; c5 九四可貞无咎; c7 九五无妄之疾; c8 象曰无妄之藥. Matches note and lines 3-5; English lines 3-5 |
| yijing | verified-yijing-41-sun | c71l | scan + text | OK | 71L c1 損有孚元吉无咎; c8 初九已事遄往. 71R c8 hexagram figure + 兌下 |
| yijing | verified-yijing-57-xun | c95r | scan + text | OK | 95R c1 巽小亨利有攸往; c6 初六進退利武. 94L c8 figure 巽下巽上 |
| yijing | verified-yijing-57-xun | c95r | note wording | DOUBT | Note calls canvas 94 left-hand page "the facing" page. 94L and 95R are on different openings (consecutive pages), not facing. Minor |
| yijing | verified-yijing-38-kui | c67r | scan + text | OK | 67R c2 figure 兌下離上; c3 睽小事吉. Short-section warning expected |
| yijing | verified-yijing-xici-1-09 | c113r | scan + text | OK | 113R c4 後掛乾之策; c6 之日二篇之策; c7 當萬物之數; c8 有八變而成卦八卦而小成引而伸. 113L c1 之觸類而長之天下之能事畢矣. English ¶52-56 |
| yijing | verified-yijing-xici-2-05 | c122l | scan + text | OK | 122L c2 子曰小人不恥; c6 善不積不足以成名. 123R c1 不可掩罪大而不可解易曰何校; c2 滅耳凶 |
| yijing | verified-yijing-xici-2-05 | c122l | variant reporting | DOUBT | The print (123R c1) reads 掩, but original_text has 揜 (Wikisource). The importer silently treats 揜/掩 as the same (import_yijing.py:105). The note quotes ‹不可掩罪› but does not flag the difference. The doc claims only 4 character differences |
| shijing | verified-shijing-31-ji-gu | c29l | scan + text | OK | 29L c1 擊鼓其鏜; c2 從孫子仲; c3 爰居爰處; c4 死生契闊; c5 于嗟闊兮; c6 擊鼓五章章四句. English 5 stanzas |
| shijing | verified-shijing-61-he-guang | c43l | scan + text | OK | 43L c1 竹竿 count line; c2-5 芄蘭; c6 芄蘭 count; c7 誰謂河廣一葦杭之 |
| shijing | verified-shijing-61-he-guang | c44r | scan + text | OK | 44R c1 誰謂河廣曾不容刀; c2 河廣二章 count; c7 伯兮四章 count |
| shijing | verified-shijing-91-zi-jin | c55l | scan + text | OK | 55L c3 風雨三章; c4 青青子衿; c5 青青子佩; c6 挑兮達兮; c7 子衿三章章四句 |
| shijing | verified-shijing-121-bao-yu | c68l | scan + text | OK | 68L c1 杕杜 count; c2 羔裘豹袪; c3 羔裘豹褎; c4 羔裘 count; c5 肅肅鴇羽; c6 父母何怙; c7 肅肅鴇翼. 69R c1 父母何食 |
| shijing | verified-shijing-151-hou-ren | c80r, c80l | scan + text | OK | 80R c4 蜉蝣三章; c5 彼候人兮; c6/c7 維鵜在梁. 80L c1 薈兮蔚兮; c2 候人四章 |
| shijing | verified-shijing-243-xia-wu | c67r, c67l | scan + text | OK | Vol. 2 67R c2 靈臺 count; c3 下武維周; c4 王配于京; c5 成王之孚; c6 媚茲一人; c7 昭茲來許. 67L c1 受天之祜; c2 下武六章 |
| upanishads | verified-upanishads-kena | 1.1-9, 2.1-3 | scan + text | OK | Item 869 f2v, 12 lines. l1 ends ‹oṃ śāntiḥ 3 keneṣitaṃ patati preṣitaṃ ma-›. l9 ‹prāṇaḥ praṇīyate tad eva° ne° yadi manyase suve-›. l12 ‹vijñātam avijānatāṃ pratibodhaviditaṃ ...›. English 1.1-1.9 / 2.1-2.3 |
| upanishads | verified-upanishads-mundaka-2 | 2.1.4-10 | scan + text | OK | f13v last line ends ‹agnir mūrdhā cakṣu-›. f14r l1 ‹-ṣī candrasūryau›; l2 ‹...bhūtāntarātmā›; l8 ‹rasāś ca›; l9 ‹vikiratīha somya ‖3‖ āviḥ saṃnihitaṃ›. English 2.1.4-2.1.10 |
| upanishads | verified-upanishads-svetasvatara | 4.9-16 | scan + text | OK | Item 1203 f5v, 10 lines. l1 ‹chandāṃsi yajñāḥ kratavo vratāni›; scribe's 9, 10, 11 in lines 2-4; l10 ‹...mucyate sarvapāśaiḥ 16 eṣa›. English 4.9-4.16. The doc says this manuscript has 9 lines a side; this page has 10 (trivial) |
| upanishads | verified-upanishads-taittiriya-2 | 2.4 | scan + text | OK | Item 868 f5v l8 ‹...śloko bhavati ‖3‖ yato vāco ni-›. l10 ends ‹manomayāt ‖ ātmā vijñānamayaḥ›, with ‹anyo 'ntara› below and a caret mark (an insertion; the mapping notes call it a catchword) |
| avesta-gathas | verified-avesta-gathas-yasna-29 | y29 | scan (opening) | OK | f93v mid-page, rotated: ‹ārādhanāvāk›, ornament row, then ‹yuṣmāsu gopaśūnāṃ ātmā kraṃ-›, ‹kasmai ghaṭ-› |
| avesta-gathas | verified-avesta-gathas-yasna-44 | y44 | scan (opening) | OK | f140v, first Sanskrit line (bottom after rotation): ‹tat tvattaḥ pṛcchāmi satyaṃ me brūhi svāmin kila ahaṃ satyaṃ pṛcchā-› |
| avesta-gathas | verified-avesta-gathas-yasna-46 | y46 | scan (close) | OK | f160v, last line ‹...prasāde vā go aji nāmnī ‖ yā mahyaṃ kiṃcit dadāti›; pencil "Y. 46,18+". Note states the end of 46.19 is not on the manuscript |
| avesta-gathas | all 11 entries | y28-y46 | section granularity | DEFECT | One section per chapter, listing 7-18 pages (Y44 18 pp., Y46 16, Y31 15). Verses are not placed on pages. The spec requires sections "small enough that a reader can find the text on the image". The doc admits it ("Page-level mapping") |
| ashoka-edicts | verified-ashoka-edicts-rupnath | Rupnath | plate type + lines | OK | Inked impression (white letters on black), "LEFT HALF" 6 rows with 2/4/6 at left, "RIGHT HALF" 5 rows with 2/4 at right. Not a drawing. English A-N |
| ashoka-edicts | verified-ashoka-edicts-sahasram | Sahasram | plate type + lines | OK | Lower figure captioned "FROM AN INKED ESTAMPAGE". 8 lines, 2/4/6/8 in both margins, upper middle broken (matches [[ ]] and dots) |
| ashoka-edicts | verified-ashoka-edicts-allahabad-kosam-minor | Queen | plate type + lines | OK | "QUEEN'S EDICT" impression, 5 Brahmi rows, 2/4 in both margins. Damaged patch at the right of rows 3-4 matches the restored brackets in lines 3-4 |
| ashoka-edicts | verified-ashoka-edicts-allahabad-kosam-minor | Kausambi | plate type + lines | OK | "KAUSAMBI EDICT" impression, 4 Brahmi rows under Nagari graffiti, 2/4 in margins. Letters too overwritten to verify word by word |
| ashoka-edicts | (collection doc) | docs/collections/ashoka-edicts.md | doc accuracy | DOUBT | Says "10 entries, 47 sections" and lists Sahasram, Delhi-Mirath, Lauriya, Rampurva, Jaugada, Shahbazgarhi, Mansehra as "not built". The checker shows 17 entries, 121 sections. May be mid-update by the other agent |
| lxx-alexandrinus | verified-lxx-alexandrinus-genesis-19 | 19.1-8, 19.25-32 | scan + text | OK | f10v col 1 head ‹ΚΑΙ ΤΗΝ ΘΥΡΑΝ ΠΡΟΣΕΩΞΕΝ ΟΠΙΣΩ ΑΥΤΟΥ ΕΙΠΕΝ ΔΕ ΠΡΟΣ ΑΥΤΟΥΣ ΜΗΔΑΜΩΣ›. Col 2 ends ‹ΩΡΘΡΙΣΕΝ ΔΕ ΑΒΡΑΑΜ›, which joins the 11r head ‹ΕΙΣ ΤΟΝ ΤΟΠΟΝ› |
| lxx-alexandrinus | verified-lxx-alexandrinus-exodus-15 | 15.17-24 | scan + text | OK | f43v head ‹ΕΙΣ ΟΡΟΣ ΚΛΗΡΟΝΟΜΙΑΣ ΣΟΥ ΕΙΣ ΕΤΟΙΜΟΝ ΚΑΤΟΙΚΗΤΗΡΙΟΝ ΣΟΥ Ο ΚΑΤΗΡΤΙΣΩ ΚΕ›. English 15:17-24 |
| lxx-alexandrinus | verified-lxx-alexandrinus-numbers-22 | 22.33-41 | scan + text | OK | f94r (folio "94" visible) head ‹ΚΑΙ ΕΠΟΡΕΥΘΗ ΒΑΛΑΑΜ ΜΕΤΑ ΤΩΝ ΑΡΧΟΝΤΩΝ ΒΑΛΑΚ ΚΑΙ ΑΚΟΥΣΑΣ›. Brenton's 22:32/33 division checked in the USFM |
| lxx-alexandrinus | verified-lxx-alexandrinus-deuteronomy-32 | 32.25-32 | scan + text | OK | f123r (folio "123") head ‹ΚΑΤΑΔΕΞΑΣΘΩΣΑΝ ΕΙΣ ΤΟΝ ΕΠΙΟΝΤΑ ΧΡΟΝΟΝ ΠΩΣ ΔΙΩΞΕΤΑΙ ΕΙΣ ΧΙΛΙΟΥΣ› |
| lxx-alexandrinus | verified-lxx-alexandrinus-judges-16 | 16.1-8 | scan (page start) | OK | f153v head ‹ΕΠΙ ΤΟΥ ΧΕΙΜΑΡΡΟΥ ΣΩΡΗΧ ΚΑΙ ΟΝΟΜΑ ΑΥΤΗ ΔΑΛΙΛΑ ΚΑΙ ΑΝΕΒΗΣΑΝ ... ΣΑΤΡΑΠΑΙ› |
| lxx-alexandrinus | verified-lxx-alexandrinus-judges-16 (all Judges entries) | 16.1-8 | text = image | DEFECT | original_text is Swete's B text (16:4 ‹ἐν Ἁλσωρήχ ... Δαλειδά ... οἱ ἄρχοντες›). The plate carries the A text (‹ἐπὶ τοῦ χειμάρρου Σωρηχ ... Δαλιλα ... οἱ σατράπαι›). The image does not carry the section's text. Disclosed in intro and notes, but the promise is broken for all 21 Judges chapters |
| lxx-alexandrinus | verified-lxx-alexandrinus-ruth-2 | 2.9-16 | scan + text | OK | f159v head ‹ΚΑΙ ΑΦΗΣΕΤΕ ΚΑΙ ΣΥΛΛΕΞΕΙ ΚΑΙ ΟΥΚ ΕΠΙΤΙΜΗΣΕΤΑΙ ΑΥΤΗ ΚΑΙ ΣΥΝΕΛΕΞΕΝ› |
| lxx-alexandrinus | exodus-15, numbers-22, deuteronomy-32, ruth-2 (all after Gen 46:28) | as above | text = image | DOUBT | After Gen 46:28 the Greek is Vaticanus' text (Swete's base), not Alexandrinus'. Disclosed in each intro. Differences are smaller than in Judges, but the Greek shown is not what the photographed page reads |
| lxx-alexandrinus | all Genesis-Ruth entries (232 files) + data/collections/lxx-alexandrinus.json | introduction | factual claim | DEFECT | "for most of Genesis it is the oldest surviving Greek manuscript" is wrong. Older Greek witnesses cover most of Genesis: Berlin Genesis papyrus (Rahlfs 911, c. 300 CE, Gen 1:16-35:8), Chester Beatty 961 (4th c.) and 962 (3rd c.). Alexandrinus is the oldest complete or near-complete Greek text of Genesis, not the oldest manuscript |
| herodotus | verified-herodotus-book-1-86-94-croesus-on-the-pyre-lydia | fol. 24r | scan + text | OK | First line ‹ἐκέλευε λέγειν ὅ τι βούλοιτο ... οὗτος ὁ πολλὸς›. Last ‹-θεὶς τῷ μαντηίῳ ἐστρατεύσατο ἐπὶ Πέρσας· λέγων δὲ› |
| herodotus | verified-herodotus-book-2-124-136-the-pyramid-builders | fol. 88r | scan + text | OK | First ‹ἐς τὴν ἑτέρην ῥέουσα· διοικοδομημένου›. Last ‹θυμιήματα δὲ παρ' αὐτῇ› |
| herodotus | verified-herodotus-book-3-80-88-the-debate-on-government | fol. 126v | scan + text | OK | First ‹τῆς ἀρίστης ἡμάρτηκε· ὁμίλου γὰρ ἀχρηίου›. Last ‹... ἔχθεα μὲν οὐκ ἐγ-› |
| herodotus | verified-herodotus-book-4-118-131-darius-pursues-the-scythians | fol. 177r | scan + text | OK | First ‹-λεμον τὸν πρὸς Πέρσας›. Last ‹τούτου τοῦ τείχεος πάντων, ἐνέπρησαν αὐτό› |
| herodotus | verified-herodotus-book-5-49-61-aristagoras-at-sparta-royal-road | fol. 212r | scan + text | OK | First ‹καὶ ὁ Ἀρισταγόρης ἀπαλλάσσετο›. Last ‹ποταμὸς ὡυτὸς οὐνομαζόμενος, οὐκ ὡυτὸς ἐὼν›. English runs to 5.52.5 (Gyndes) under the stated sentence rule |
| herodotus | verified-herodotus-book-6-111-124-the-battle-of-marathon | fol. 258v | scan + text | OK | First ‹Ἀθηναῖοι δὲ ἐπείτε ἀθρόοι προσέμιξαν τοῖσι βαρβά-›. Last ‹βαρβάρους ἥκειν, καὶ ἐστρατοπε-› |
| herodotus | (collection doc) | docs/collections/herodotus.md | doc accuracy | DOUBT | Doc (19:40) says "books 1-4 complete (57 entries)... Books 5-9 are not built". The checker shows 76 entries; the collection description says books 1-6 are complete (book 5-6 files 20:11) |
| amenemope | verified-amenemope-pages-11-14 | 11 | scan + text | OK | Rightmost page, 20 lines, short red heading on line 12, line 19 runs into the left margin. English Budge 195-214 |
| amenemope | verified-amenemope-pages-11-14 | 12 | scan + text | OK | 2nd from right, 19 lines, line 11 all red |
| amenemope | verified-amenemope-pages-11-14 | 13 | scan + text | OK | 3rd from right, 19 lines, short red heading on line 10, line 11 long |
| amenemope | verified-amenemope-pages-11-14 | 14 | scan + text | OK | Leftmost, 19 lines, red heading on line 4 |
| amenemope | verified-amenemope-pages-11-14 | 11-14 | image crop | DOUBT | All 4 sections point at the uncropped 4-page frame (checker warning). The spec says "crop a multi-page spread to the one page" |
| amenemope | (collection doc) | docs/collections/amenemope.md | arithmetic | DOUBT | "78 of 551 lines": 20+19+19+19 = 77 (Budge 195-271 = 77). Coverage 4 of 27 pages, as stated |
| shipwrecked-sailor | verified-shipwrecked-sailor-lines-24-50 | 24-36 | scan + text | OK | 13 columns counted right to left. A column with a red start is 8th from right (line 31), not mentioned. English sentence overlap with line 23/36 is stated |
| shipwrecked-sailor | verified-shipwrecked-sailor-lines-24-50 | 37-50 | scan + text | OK | 14 columns. The 11th from right (line 47) begins in red, as the note says. "and birds" = line 51 stated |
| shipwrecked-sailor | verified-shipwrecked-sailor-lines-24-50 | introduction | factual claim | DOUBT | "published by W. Golenischeff in 1913": 1913 is the plates edition. The tale was announced in 1881, and Petrie (whose 1895 English is used here) translated it before then |
| shipwrecked-sailor | verified-shipwrecked-sailor-lines-24-50 | coverage | completeness | OK | Lines 24-50 of 189 only; the gap is stated in the intro and doc (only open photographs) |

## Notes

- No section was found linked to a page that does not carry it. Every first and last word or column opening read on
  the images agreed with the notes.
- Two of the DEFECTs (Avesta chapter-sized sections, LXX Judges A/B text) are disclosed in the docs. They are known
  spec breaks, not hidden errors. The third (the LXX "oldest Greek manuscript of Genesis" claim) is a factual error
  in 232 introductions and the collection description.
