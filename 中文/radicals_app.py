# -*- coding: utf-8 -*-
"""
Kangxi Radicals Dictionary (214)

A small desktop app showing traditional / simplified / Japanese forms,
pinyin, on'yomi, kun'yomi, Japanese radical name and English gloss for all
214 Kangxi radicals.

Search notes
  * Pinyin search ignores tones: "yi" finds yī, yí, yǐ, yì.
  * "v" can be typed for ü: "nv" finds nǚ (so can "nu").
  * Typing the tone marks still works: "yī" finds only yī.
  * Chinese characters, kana and English are searched as plain text.

"―" in the Simp. / JP columns means "same as the traditional form".
"―" in the readings columns means the radical has no common reading as a
standalone kanji.
"""

import csv
import json
import tkinter as tk
import unicodedata
from tkinter import filedialog, ttk

# Data: [no, traditional, simplified, japanese, pinyin, onyomi, kunyomi, jp_name, english]
RADICALS = [
    [1, "一", "一", "―", "yī", "イチ/イツ", "ひと(つ)", "いち", "one"],
    [2, "丨", "丨", "―", "gǔn", "コン", "―", "たてぼう", "line"],
    [3, "丶", "丶", "―", "zhǔ", "チュ", "―", "てん", "dot"],
    [4, "丿", "丿", "―", "piě", "ヘツ", "―", "の", "slash"],
    [5, "乙", "乙", "―", "yǐ", "オツ", "―", "おつ", "second"],
    [6, "亅", "亅", "―", "jué", "ケツ", "―", "はねぼう", "hook"],
    [7, "二", "二", "―", "èr", "ニ", "ふた(つ)", "に", "two"],
    [8, "亠", "亠", "―", "tóu", "トウ", "―", "なべぶた", "lid"],
    [9, "人/亻", "人/亻", "―", "rén", "ジン/ニン", "ひと", "ひと/にんべん", "person"],
    [10, "儿", "儿", "―", "ér", "ジン", "―", "ひとあし/にんにょう", "legs"],
    [11, "入", "入", "―", "rù", "ニュウ", "い(る)", "いる/にゅう", "enter"],
    [12, "八", "八", "―", "bā", "ハチ", "や(つ)", "はち/はちがしら", "eight"],
    [13, "冂", "冂", "―", "jiōng", "ケイ", "―", "けいがまえ/まきがまえ", "down box"],
    [14, "冖", "冖", "―", "mì", "ベキ", "―", "わかんむり", "cloth cover"],
    [15, "冫", "冫", "―", "bīng", "ヒョウ", "―", "にすい", "ice"],
    [16, "几", "几", "―", "jī", "キ", "つくえ", "きにょう/つくえ", "table"],
    [17, "凵", "凵", "―", "kǎn", "カン/ケン", "―", "うけばこ/かんにょう", "open box"],
    [18, "刀/刂", "刀/刂", "―", "dāo", "トウ", "かたな", "かたな/りっとう", "knife"],
    [19, "力", "力", "―", "lì", "リョク/リキ", "ちから", "ちから", "power"],
    [20, "勹", "勹", "―", "bāo", "ホウ", "つつ(む)", "つつみがまえ", "wrap"],
    [21, "匕", "匕", "―", "bǐ", "ヒ", "さじ", "さじ/ひ", "spoon"],
    [22, "匚", "匚", "―", "fāng", "ホウ", "―", "はこがまえ", "box"],
    [23, "匸", "匸", "―", "xǐ", "ケイ", "かく(す)", "かくしがまえ", "hiding enclosure"],
    [24, "十", "十", "―", "shí", "ジュウ/ジッ", "とお", "じゅう", "ten"],
    [25, "卜", "卜", "―", "bǔ", "ボク", "うらな(う)", "ぼく/ぼくのと", "divination"],
    [26, "卩", "卩", "―", "jié", "セツ", "―", "ふしづくり/わりふ", "seal"],
    [27, "厂", "厂", "―", "hǎn", "カン/ガン", "―", "がんだれ", "cliff"],
    [28, "厶", "厶", "―", "sī", "シ", "わたくし", "む", "private"],
    [29, "又", "又", "―", "yòu", "ユウ", "また", "また", "again"],
    [30, "口", "口", "―", "kǒu", "コウ/ク", "くち", "くち/くちへん", "mouth"],
    [31, "囗", "囗", "―", "wéi", "イ", "―", "くにがまえ", "enclosure"],
    [32, "土", "土", "―", "tǔ", "ド/ト", "つち", "つち/つちへん", "earth"],
    [33, "士", "士", "―", "shì", "シ", "さむらい", "さむらい", "scholar"],
    [34, "夂", "夂", "―", "zhǐ", "チ", "―", "ふゆがしら", "go"],
    [35, "夊", "夊", "―", "suī", "スイ", "―", "すいにょう/なつあし", "go slowly"],
    [36, "夕", "夕", "―", "xī", "セキ", "ゆう", "ゆうべ", "evening"],
    [37, "大", "大", "―", "dà", "ダイ/タイ", "おお(きい)", "だい", "big"],
    [38, "女", "女", "―", "nǚ", "ジョ/ニョ", "おんな", "おんな/おんなへん", "woman"],
    [39, "子", "子", "―", "zǐ", "シ/ス", "こ", "こ/こへん", "child"],
    [40, "宀", "宀", "―", "mián", "ベン/メン", "―", "うかんむり", "roof"],
    [41, "寸", "寸", "―", "cùn", "スン", "―", "すん", "inch"],
    [42, "小", "小", "―", "xiǎo", "ショウ", "ちい(さい)", "しょう", "small"],
    [43, "尢", "尢", "―", "wāng", "オウ", "―", "だいのまげあし/まげあし", "lame"],
    [44, "尸", "尸", "―", "shī", "シ", "しかばね", "しかばね/かばね", "corpse"],
    [45, "屮", "屮", "―", "chè", "テツ", "―", "くさのめ/てつ", "sprout"],
    [46, "山", "山", "―", "shān", "サン", "やま", "やま/やまへん", "mountain"],
    [47, "巛", "巛", "―", "chuān", "セン", "かわ", "まがりがわ", "river"],
    [48, "工", "工", "―", "gōng", "コウ/ク", "たくみ", "たくみ", "work"],
    [49, "己", "己", "―", "jǐ", "コ/キ", "おのれ", "おのれ", "self"],
    [50, "巾", "巾", "―", "jīn", "キン", "はば", "はば/きんへん", "turban / cloth"],
    [51, "干", "干", "―", "gān", "カン", "ほ(す)", "かん/ほす", "dry"],
    [52, "幺", "幺", "―", "yāo", "ヨウ", "―", "いとがしら", "short thread"],
    [53, "广", "广", "―", "yǎn", "ゲン", "―", "まだれ", "dotted cliff"],
    [54, "廴", "廴", "―", "yǐn", "イン", "―", "えんにょう/いんにょう", "long stride"],
    [55, "廾", "廾", "―", "gǒng", "キョウ", "―", "にじゅうあし/こまぬき", "two hands"],
    [56, "弋", "弋", "―", "yì", "ヨク", "―", "しきがまえ", "shoot"],
    [57, "弓", "弓", "―", "gōng", "キュウ", "ゆみ", "ゆみ/ゆみへん", "bow"],
    [58, "彐", "彐", "―", "jì", "ケイ", "―", "けいがしら", "snout"],
    [59, "彡", "彡", "―", "shān", "サン", "―", "さんづくり", "bristle"],
    [60, "彳", "彳", "―", "chì", "テキ", "―", "ぎょうにんべん", "step"],
    [61, "心/忄", "心/忄", "―", "xīn", "シン", "こころ", "こころ/りっしんべん/したごころ", "heart"],
    [62, "戈", "戈", "―", "gē", "カ", "ほこ", "ほこづくり/ほこがまえ", "halberd"],
    [63, "戶", "户", "戸", "hù", "コ", "と", "と/とだれ", "door"],
    [64, "手/扌", "手/扌", "―", "shǒu", "シュ", "て", "て/てへん", "hand"],
    [65, "支", "支", "―", "zhī", "シ", "ささ(える)", "しにょう/えだにょう", "branch"],
    [66, "攴/攵", "攴/攵", "―", "pū", "ボク", "―", "ぼくづくり/のぶん", "rap, tap"],
    [67, "文", "文", "―", "wén", "ブン/モン", "ふみ", "ぶん/ぶんにょう", "script"],
    [68, "斗", "斗", "―", "dǒu", "ト", "ます", "とます/ます", "dipper"],
    [69, "斤", "斤", "―", "jīn", "キン", "おの", "おの/おのづくり", "axe"],
    [70, "方", "方", "―", "fāng", "ホウ", "かた", "ほう/ほうへん", "square"],
    [71, "无", "无", "―", "wú", "ブ/ム", "―", "むにょう/なし", "not"],
    [72, "日", "日", "―", "rì", "ニチ/ジツ", "ひ/か", "ひ/ひへん", "sun"],
    [73, "曰", "曰", "―", "yuē", "エツ", "いわ(く)", "ひらび/いわく", "say"],
    [74, "月", "月", "―", "yuè", "ゲツ/ガツ", "つき", "つき/つきへん", "moon"],
    [75, "木", "木", "―", "mù", "ボク/モク", "き", "き/きへん", "tree"],
    [76, "欠", "欠", "―", "qiàn", "ケツ", "か(ける)", "あくび/かける", "lack"],
    [77, "止", "止", "―", "zhǐ", "シ", "と(まる)", "とめる/とめへん", "stop"],
    [78, "歹", "歹", "―", "dǎi", "ガツ/タイ", "―", "がつ/いちたへん", "death"],
    [79, "殳", "殳", "―", "shū", "シュ", "―", "ほこづくり/るまた", "weapon"],
    [80, "毋", "毋", "―", "wú", "ブ/ム", "なか(れ)", "なかれ", "do not"],
    [81, "比", "比", "―", "bǐ", "ヒ", "くら(べる)", "ならびひ/くらべる", "compare"],
    [82, "毛", "毛", "―", "máo", "モウ", "け", "け", "fur"],
    [83, "氏", "氏", "―", "shì", "シ", "うじ", "うじ", "clan"],
    [84, "气", "气", "―", "qì", "キ/ケ", "―", "きがまえ", "steam / breath"],
    [85, "水/氵", "水/氵", "―", "shuǐ", "スイ", "みず", "みず/さんずい/したみず", "water"],
    [86, "火/灬", "火/灬", "―", "huǒ", "カ", "ひ", "ひ/ひへん/れっか", "fire"],
    [87, "爪", "爪", "―", "zhǎo", "ソウ", "つめ", "つめ/つめかんむり", "claw"],
    [88, "父", "父", "―", "fù", "フ", "ちち", "ちち", "father"],
    [89, "爻", "爻", "―", "yáo", "コウ", "―", "こう/めめ", "trigrams"],
    [90, "爿", "爿", "―", "qiáng", "ショウ", "―", "しょうへん/へん", "split wood"],
    [91, "片", "片", "―", "piàn", "ヘン", "かた", "かた/かたへん", "slice"],
    [92, "牙", "牙", "―", "yá", "ガ/ゲ", "きば", "きば", "fang"],
    [93, "牛", "牛", "―", "niú", "ギュウ", "うし", "うし/うしへん", "cow"],
    [94, "犬/犭", "犬/犭", "―", "quǎn", "ケン", "いぬ", "いぬ/けものへん", "dog"],
    [95, "玄", "玄", "―", "xuán", "ゲン", "―", "げん", "dark / profound"],
    [96, "玉/王", "玉/王", "―", "yù", "ギョク", "たま", "たま/おうへん", "jade"],
    [97, "瓜", "瓜", "―", "guā", "カ", "うり", "うり", "melon"],
    [98, "瓦", "瓦", "―", "wǎ", "ガ", "かわら", "かわら", "tile"],
    [99, "甘", "甘", "―", "gān", "カン", "あま(い)", "あまい", "sweet"],
    [100, "生", "生", "―", "shēng", "セイ/ショウ", "い(きる)/う(まれる)", "うまれる", "life"],
    [101, "用", "用", "―", "yòng", "ヨウ", "もち(いる)", "もちいる", "use"],
    [102, "田", "田", "―", "tián", "デン", "た", "た/たへん", "field"],
    [103, "疋", "疋", "―", "pǐ", "ヒツ/ヒキ", "ひき", "ひき/ひきへん", "bolt of cloth"],
    [104, "疒", "疒", "―", "nè", "―", "―", "やまいだれ", "sickness"],
    [105, "癶", "癶", "―", "bō", "ハツ", "―", "はつがしら", "footsteps"],
    [106, "白", "白", "―", "bái", "ハク/ビャク", "しろ", "しろ/しろへん", "white"],
    [107, "皮", "皮", "―", "pí", "ヒ", "かわ", "けがわ/ひのかわ", "skin"],
    [108, "皿", "皿", "―", "mǐn", "ベイ", "さら", "さら", "dish"],
    [109, "目", "目", "―", "mù", "モク/ボク", "め", "め/めへん", "eye"],
    [110, "矛", "矛", "―", "máo", "ム", "ほこ", "ほこ/ほこへん", "spear"],
    [111, "矢", "矢", "―", "shǐ", "シ", "や", "や/やへん", "arrow"],
    [112, "石", "石", "―", "shí", "セキ/シャク/コク", "いし", "いし/いしへん", "stone"],
    [113, "示/礻", "示/礻", "―", "shì", "ジ/シ", "しめ(す)", "しめす/しめすへん", "spirit"],
    [114, "禸", "禸", "―", "róu", "ジュウ", "―", "ぐうのあし/じゅうのあし", "track"],
    [115, "禾", "禾", "―", "hé", "カ", "いね", "のぎ/のぎへん", "grain"],
    [116, "穴", "穴", "―", "xué", "ケツ", "あな", "あな/あなかんむり", "cave"],
    [117, "立", "立", "―", "lì", "リツ", "た(つ)", "たつ/たつへん", "stand"],
    [118, "竹", "竹", "―", "zhú", "チク", "たけ", "たけ/たけかんむり", "bamboo"],
    [119, "米", "米", "―", "mǐ", "ベイ/マイ", "こめ", "こめ/こめへん", "rice"],
    [120, "糸/糹", "纟", "―", "mì", "シ", "いと", "いと/いとへん", "silk"],
    [121, "缶", "缶", "―", "fǒu", "カン", "―", "ほとぎ/みずがめ", "jar"],
    [122, "网", "网", "―", "wǎng", "モウ", "あみ", "あみがしら/あみめ", "net"],
    [123, "羊", "羊", "―", "yáng", "ヨウ", "ひつじ", "ひつじ", "sheep"],
    [124, "羽", "羽", "―", "yǔ", "ウ", "は/はね", "はね", "feather"],
    [125, "老", "老", "―", "lǎo", "ロウ", "お(いる)", "おいかんむり/おい", "old"],
    [126, "而", "而", "―", "ér", "ジ/ニ", "―", "しかして/しこうして", "and"],
    [127, "耒", "耒", "―", "lěi", "ライ", "すき", "らいすき/すきへん", "plow"],
    [128, "耳", "耳", "―", "ěr", "ジ", "みみ", "みみ/みみへん", "ear"],
    [129, "聿", "聿", "―", "yù", "イツ", "ふで", "ふでづくり", "brush"],
    [130, "肉", "肉/月", "―", "ròu", "ニク", "―", "にく/にくづき", "meat"],
    [131, "臣", "臣", "―", "chén", "シン/ジン", "おみ", "しん", "minister"],
    [132, "自", "自", "―", "zì", "ジ/シ", "みずか(ら)", "みずから", "self"],
    [133, "至", "至", "―", "zhì", "シ", "いた(る)", "いたる", "arrive"],
    [134, "臼", "臼", "―", "jiù", "キュウ", "うす", "うす", "mortar"],
    [135, "舌", "舌", "―", "shé", "ゼツ", "した", "した", "tongue"],
    [136, "舛", "舛", "―", "chuǎn", "セン", "―", "まいあし", "oppose"],
    [137, "舟", "舟", "―", "zhōu", "シュウ", "ふね", "ふね/ふねへん", "boat"],
    [138, "艮", "艮", "―", "gèn", "コン", "―", "こん", "stopping"],
    [139, "色", "色", "―", "sè", "ショク/シキ", "いろ", "いろ", "color"],
    [140, "艸/艹", "艹", "―", "cǎo", "ソウ", "くさ", "くさ/くさかんむり", "grass"],
    [141, "虍", "虍", "―", "hū", "コ", "―", "とらかんむり/とらがしら", "tiger"],
    [142, "虫", "虫", "―", "chóng", "チュウ/キ", "むし", "むし/むしへん", "insect"],
    [143, "血", "血", "―", "xuè", "ケツ", "ち", "ち", "blood"],
    [144, "行", "行", "―", "xíng", "コウ/ギョウ", "い(く)/おこな(う)", "ぎょうがまえ/ゆきがまえ", "walk enclosure"],
    [145, "衣/衤", "衣/衤", "―", "yī", "イ", "ころも", "ころも/ころもへん", "clothes"],
    [146, "襾", "襾", "―", "yà", "ア", "―", "にし/おおいかんむり", "cover / west"],
    [147, "見", "见", "―", "jiàn", "ケン", "み(る)", "みる/みへん", "see"],
    [148, "角", "角", "―", "jiǎo", "カク", "つの/かど", "つの/つのへん", "horn"],
    [149, "言/訁", "讠", "―", "yán", "ゲン/ゴン", "い(う)/こと", "げん/ごんべん", "speech"],
    [150, "谷", "谷", "―", "gǔ", "コク", "たに", "たに", "valley"],
    [151, "豆", "豆", "―", "dòu", "トウ/ズ", "まめ", "まめ/まめへん", "bean"],
    [152, "豕", "豕", "―", "shǐ", "シ", "いのこ", "いのこ", "pig"],
    [153, "豸", "豸", "―", "zhì", "チ", "―", "むじな/むじなへん", "badger"],
    [154, "貝", "贝", "―", "bèi", "バイ", "かい", "かい/かいへん", "shell"],
    [155, "赤", "赤", "―", "chì", "セキ/シャク", "あか", "あか", "red"],
    [156, "走", "走", "―", "zǒu", "ソウ", "はし(る)", "はしる/そうにょう", "run"],
    [157, "足", "足", "―", "zú", "ソク", "あし", "あし/あしへん", "foot"],
    [158, "身", "身", "―", "shēn", "シン", "み", "み/みへん", "body"],
    [159, "車", "车", "―", "chē", "シャ", "くるま", "くるま/くるまへん", "cart"],
    [160, "辛", "辛", "―", "xīn", "シン", "から(い)", "からい", "bitter"],
    [161, "辰", "辰", "―", "chén", "シン", "たつ", "しんのたつ", "morning"],
    [162, "辵/辶", "辶", "―", "chuò", "チャク", "―", "しんにょう/しんにゅう", "walk"],
    [163, "邑/阝", "阝", "―", "yì", "ユウ", "むら", "おおざと/むら", "city"],
    [164, "酉", "酉", "―", "yǒu", "ユウ", "とり", "ひよみのとり/とりへん", "wine"],
    [165, "釆", "釆", "―", "biàn", "ハン/ベン", "―", "のごめ", "distinguish"],
    [166, "里", "里", "―", "lǐ", "リ", "さと", "さと/さとへん", "village"],
    [167, "金/釒", "钅", "―", "jīn", "キン/コン", "かね", "かね/かねへん", "metal"],
    [168, "長", "长", "―", "cháng", "チョウ", "なが(い)", "ながい", "long"],
    [169, "門", "门", "―", "mén", "モン", "かど", "もんがまえ", "gate"],
    [170, "阜/阝", "阝", "―", "fù", "フ", "おか", "こざと/こざとへん", "mound"],
    [171, "隶", "隶", "―", "lì", "―", "―", "れいづくり", "slave"],
    [172, "隹", "隹", "―", "zhuī", "スイ", "とり", "ふるとり", "short-tailed bird"],
    [173, "雨", "雨", "―", "yǔ", "ウ", "あめ", "あめ/あめかんむり", "rain"],
    [174, "靑/青", "青", "―", "qīng", "セイ/ショウ", "あお", "あお", "blue / green"],
    [175, "非", "非", "―", "fēi", "ヒ", "あら(ず)", "あらず", "wrong"],
    [176, "面", "面", "―", "miàn", "メン", "おも/おもて/つら", "めん", "face"],
    [177, "革", "革", "―", "gé", "カク", "かわ", "かくのかわ/つくりがわ", "leather"],
    [178, "韋", "韦", "―", "wéi", "イ", "―", "なめしがわ", "tanned leather"],
    [179, "韭", "韭", "―", "jiǔ", "キュウ", "にら", "にら", "leek"],
    [180, "音", "音", "―", "yīn", "オン/イン", "おと/ね", "おと/おとへん", "sound"],
    [181, "頁", "页", "―", "yè", "ケツ", "―", "おおがい", "leaf / page"],
    [182, "風", "风", "―", "fēng", "フウ/フ", "かぜ", "かぜ", "wind"],
    [183, "飛", "飞", "―", "fēi", "ヒ", "と(ぶ)", "とぶ", "fly"],
    [184, "食/飠", "饣", "―", "shí", "ショク/ジキ", "く(う)/た(べる)", "しょく/しょくへん", "eat"],
    [185, "首", "首", "―", "shǒu", "シュ", "くび", "くび", "head"],
    [186, "香", "香", "―", "xiāng", "コウ/キョウ", "か/かお(り)", "においこう/かおり", "fragrant"],
    [187, "馬", "马", "―", "mǎ", "バ", "うま", "うま/うまへん", "horse"],
    [188, "骨", "骨", "―", "gǔ", "コツ", "ほね", "ほね/ほねへん", "bone"],
    [189, "高/髙", "高", "―", "gāo", "コウ", "たか(い)", "たかい", "tall"],
    [190, "髟", "髟", "―", "biāo", "ヒョウ", "―", "かみがしら/かみかんむり", "hair"],
    [191, "鬥", "斗", "―", "dòu", "トウ", "たたか(う)", "たたかいがまえ/とうがまえ", "fight"],
    [192, "鬯", "鬯", "―", "chàng", "チョウ", "―", "においざけ/ちょう", "sacrificial wine"],
    [193, "鬲", "鬲", "―", "lì", "レキ", "かなえ", "かなえ/れき", "cauldron"],
    [194, "鬼", "鬼", "―", "guǐ", "キ", "おに", "おに", "ghost"],
    [195, "魚", "鱼", "―", "yú", "ギョ", "うお/さかな", "うお/うおへん", "fish"],
    [196, "鳥", "鸟", "―", "niǎo", "チョウ", "とり", "とり/とりへん", "bird"],
    [197, "鹵", "卤", "―", "lǔ", "ロ", "しお", "ろ/しお", "salt"],
    [198, "鹿", "鹿", "―", "lù", "ロク", "しか", "しか", "deer"],
    [199, "麥", "麦", "麦", "mài", "バク", "むぎ", "むぎ/ばくにょう", "wheat"],
    [200, "麻", "麻", "―", "má", "マ", "あさ", "あさ", "hemp"],
    [201, "黃", "黄", "黄", "huáng", "コウ/オウ", "き", "き", "yellow"],
    [202, "黍", "黍", "―", "shǔ", "ショ", "きび", "きび", "millet"],
    [203, "黑", "黑", "黒", "hēi", "コク", "くろ", "くろ", "black"],
    [204, "黹", "黹", "―", "zhǐ", "チ", "―", "ぬいとり/ふつ", "embroidery"],
    [205, "黽", "黾", "―", "mǐn", "ビン/ボウ", "かえる", "かえる/べん", "frog"],
    [206, "鼎", "鼎", "―", "dǐng", "テイ", "かなえ", "かなえ", "tripod"],
    [207, "鼓", "鼓", "―", "gǔ", "コ", "つづみ", "つづみ", "drum"],
    [208, "鼠", "鼠", "―", "shǔ", "ソ", "ねずみ", "ねずみ", "rat"],
    [209, "鼻", "鼻", "―", "bí", "ビ", "はな", "はな/はなへん", "nose"],
    [210, "齊", "齐", "斉", "qí", "セイ", "ひと(しい)", "せい", "even"],
    [211, "齒", "齿", "歯", "chǐ", "シ", "は", "は/はへん", "tooth"],
    [212, "龍", "龙", "竜", "lóng", "リュウ", "たつ", "りゅう", "dragon"],
    [213, "龜", "龟", "亀", "guī", "キ", "かめ", "かめ", "turtle"],
    [214, "龠", "龠", "―", "yuè", "ヤク", "ふえ", "やく", "flute"],
]

COLUMNS = ("no", "trad", "simp", "jp", "pinyin", "on", "kun", "jpname", "en")
HEADERS = ("No.", "Trad.", "Simp.", "JP", "Pinyin", "On'yomi", "Kun'yomi", "JP name", "English")
PINYIN_COL = COLUMNS.index("pinyin")


# ----------------- search helpers -----------------
def fold_pinyin(text):
    """Return (tones_removed, tones_removed_with_v_for_u_umlaut) for a string.

    "nǚ" -> ("nu", "nv"),  "yī" -> ("yi", "yi")
    """
    nfd = unicodedata.normalize("NFD", text.lower())
    plain_u = "".join(c for c in nfd if not unicodedata.combining(c))
    plain_v = "".join(c for c in nfd.replace("u\u0308", "v") if not unicodedata.combining(c))
    return plain_u, plain_v


def build_index(rows):
    """Pre-compute lowercase fields and tone-free pinyin for each row."""
    index = []
    for r in rows:
        raw = [str(f).lower() for f in r]
        py_u, py_v = fold_pinyin(str(r[PINYIN_COL]))
        index.append((r, raw, py_u, py_v))
    return index


def search(index, query):
    """Rows matching query. Pinyin matches with or without tone marks."""
    q = query.strip().lower()
    if not q:
        return [r for r, *_ in index]
    q_plain = fold_pinyin(q)[0]
    # If the user typed tone marks, match them exactly; only tone-free input
    # is allowed to match across all tones.
    toneless = q_plain == q
    out = []
    for r, raw, py_u, py_v in index:
        if any(q in f for f in raw) or (toneless and (q in py_u or q in py_v)):
            out.append(r)
    return out


class RadicalsApp:
    def __init__(self, root):
        self.root = root
        root.title("Kangxi Radicals Dictionary (214)")
        root.geometry("1250x700")
        root.minsize(950, 500)

        self.index = build_index(RADICALS)

        # --- Top bar: search + export ---
        top = ttk.Frame(root, padding=8)
        top.pack(fill=tk.X)

        ttk.Label(top, text="Search:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(top, textvariable=self.search_var, width=32)
        self.search_entry.pack(side=tk.LEFT, padx=6)
        self.search_entry.bind("<KeyRelease>", lambda e: self.refresh())
        ttk.Button(top, text="Clear", command=self.clear_search).pack(side=tk.LEFT)
        ttk.Label(top, text="(pinyin works without tones: yi, shui, nv)",
                  foreground="#666666").pack(side=tk.LEFT, padx=10)

        ttk.Button(top, text="Export JSON", command=lambda: self.export("json")).pack(side=tk.RIGHT, padx=4)
        ttk.Button(top, text="Export CSV", command=lambda: self.export("csv")).pack(side=tk.RIGHT, padx=4)

        # --- Count label ---
        self.count_var = tk.StringVar()
        ttk.Label(root, textvariable=self.count_var, padding=(10, 0)).pack(anchor=tk.W)

        # --- Table ---
        table_frame = ttk.Frame(root, padding=(8, 4, 8, 4))
        table_frame.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(table_frame, columns=COLUMNS, show="headings", height=20)
        widths = {"no": 50, "trad": 80, "simp": 80, "jp": 60, "pinyin": 90,
                  "on": 130, "kun": 140, "jpname": 210, "en": 170}
        anchors = {"no": tk.CENTER, "trad": tk.CENTER, "simp": tk.CENTER,
                   "jp": tk.CENTER, "pinyin": tk.CENTER, "on": tk.CENTER,
                   "kun": tk.CENTER, "jpname": tk.W, "en": tk.W}
        for c, h in zip(COLUMNS, HEADERS):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=widths[c], anchor=anchors[c], stretch=False)

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        # Zebra striping
        self.tree.tag_configure("odd", background="#f5f5f5")

        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        # --- Detail panel ---
        detail_frame = ttk.LabelFrame(root, text="Details", padding=8)
        detail_frame.pack(fill=tk.X, padx=8, pady=8)

        self.detail = tk.Text(detail_frame, height=7, wrap=tk.WORD,
                              font=("TkDefaultFont", 11))
        self.detail.pack(fill=tk.X)
        self.detail.configure(state=tk.DISABLED)

        self.refresh()

    # ----------------- helpers -----------------
    def filtered(self):
        return search(self.index, self.search_var.get())

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        rows = self.filtered()
        for i, r in enumerate(rows):
            tag = "odd" if i % 2 else ""
            self.tree.insert("", tk.END, values=[str(x) for x in r], tags=(tag,))
        self.count_var.set(f"Showing {len(rows)} of {len(RADICALS)} radicals")

    def clear_search(self):
        self.search_var.set("")
        self.refresh()

    def on_select(self, _event):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0], "values")
        if len(vals) < len(COLUMNS):
            return
        no, trad, simp, jp, py, on, kun, jpname, en = vals
        text = (
            f"No. {no}\n"
            f"  Traditional: {trad}    Simplified: {simp}    Japanese: {jp}\n"
            f"  Pinyin: {py}\n"
            f"  On'yomi: {on}    Kun'yomi: {kun}\n"
            f"  Japanese radical name: {jpname}\n"
            f"  English: {en}\n"
        )
        self.detail.configure(state=tk.NORMAL)
        self.detail.delete("1.0", tk.END)
        self.detail.insert(tk.END, text)
        self.detail.configure(state=tk.DISABLED)

    def export(self, fmt):
        rows = self.filtered()
        if fmt == "json":
            path = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON", "*.json")],
                initialfile="radicals.json",
            )
            if not path:
                return
            data = [dict(zip(COLUMNS, r)) for r in rows]
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        else:
            path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV", "*.csv")],
                initialfile="radicals.csv",
            )
            if not path:
                return
            # utf-8-sig so Excel opens the CJK text correctly
            with open(path, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow(HEADERS)
                for r in rows:
                    w.writerow(r)


def main():
    root = tk.Tk()
    try:
        style = ttk.Style()
        style.theme_use("clam")
    except Exception:
        pass
    RadicalsApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()