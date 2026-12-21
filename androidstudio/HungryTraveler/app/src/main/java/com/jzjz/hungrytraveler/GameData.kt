package com.jzjz.hungrytraveler

// ---------- Ruby parsing ----------
private val RUBY_RE = Regex("<([^<>|]+)\\|([^<>]+)>")

fun parseRuby(markup: String): List<Pair<String, String?>> {
    val out = mutableListOf<Pair<String, String?>>()
    var pos = 0
    for (m in RUBY_RE.findAll(markup)) {
        if (m.range.first > pos) out.add(markup.substring(pos, m.range.first) to null)
        out.add(m.groupValues[1] to m.groupValues[2])
        pos = m.range.last + 1
    }
    if (pos < markup.length) out.add(markup.substring(pos) to null)
    return out
}

fun rubyParen(markup: String): String =
    RUBY_RE.replace(markup) { "${it.groupValues[1]}(${it.groupValues[2]})" }

// ---------- Data types ----------
data class Item(
    val zh: String, val py: String, val en: String,
    val ja: String,
    val isFood: Boolean,
    val priceMin: Int, val priceMax: Int, val hunger: Int, val thirst: Int,
    val emoji: String, val prep: Int,
)

data class Theme(
    val zh: String, val py: String, val en: String,
    val ja: String,
    val emoji: String,
    val color: Long, val items: List<String>,
)

data class Phrase(
    val zh: String, val py: String, val ja: String,
)

data class ChatLine(
    val speaker: String,
    val speakerJa: String,
    val zh: String, val py: String,
    val ja: String,
)

// ---------- ITEMS ----------
// Reading fixes: tea_egg (チャーイエダン), spicy_fish (スイジューユー),
// hotpot (ホーコー), youtiao (ヨウティアオ)
val ITEMS: Map<String, Item> = linkedMapOf(
    "apple" to Item("苹果", "píngguǒ", "apple", "<林檎|りんご>", true, 3, 6, 12, 6, "🍎", 0),
    "banana" to Item("香蕉", "xiāngjiāo", "banana", "バナナ", true, 2, 5, 14, 4, "🍌", 0),
    "orange" to Item("橙子", "chéngzi", "orange", "オレンジ", true, 3, 7, 10, 8, "🍊", 0),
    "watermelon" to Item("西瓜", "xīguā", "watermelon", "<西瓜|すいか>", true, 8, 15, 15, 18, "🍉", 2),
    "grape" to Item("葡萄", "pútao", "grape", "<葡萄|ぶどう>", true, 10, 20, 10, 5, "🍇", 0),
    "pear" to Item("梨", "lí", "pear", "<梨|なし>", true, 3, 6, 12, 7, "🍐", 0),
    "strawberry" to Item("草莓", "cǎoméi", "strawberry", "<苺|いちご>", true, 15, 30, 10, 6, "🍓", 0),
    "carrot" to Item("胡萝卜", "húluóbo", "carrot", "<人参|にんじん>", true, 2, 4, 8, 3, "🥕", 0),
    "chili" to Item("辣椒", "làjiāo", "chili", "<唐辛子|とうがらし>", true, 5, 10, 5, 2, "🌶️", 0),
    "egg" to Item("鸡蛋", "jīdàn", "egg", "<卵|たまご>", true, 2, 4, 10, 2, "🥚", 5),
    "chicken" to Item("鸡肉", "jīròu", "chicken meat", "<鶏肉|とりにく>", true, 10, 20, 30, 3, "🍗", 20),
    "pork" to Item("猪肉", "zhūròu", "pork", "<豚肉|ぶたにく>", true, 12, 22, 35, 2, "🥩", 20),
    "rice_dish" to Item("米饭", "mǐfàn", "rice dish", "ご<飯|はん>", true, 8, 15, 30, 3, "🍚", 0),
    "fried_rice" to Item("炒饭", "chǎofàn", "fried rice", "<炒飯|チャーハン>", true, 12, 20, 38, 4, "🍛", 8),
    "noodle" to Item("面条", "miàntiáo", "noodles", "<麺|めん>", true, 12, 22, 40, 8, "🍜", 8),
    "beef_noodle" to Item("牛肉面", "niúròumiàn", "beef noodles", "<牛肉麺|ぎゅうにくめん>", true, 18, 30, 50, 12, "🍜", 12),
    "dumpling" to Item("饺子", "jiǎozi", "dumplings", "<餃子|ぎょうざ>", true, 15, 25, 35, 5, "🥟", 15),
    "wonton" to Item("馄饨", "húntun", "wonton", "<雲呑|わんたん>", true, 12, 20, 28, 10, "🥟", 12),
    "baozi" to Item("包子", "bāozi", "steamed bun", "<肉|にく>まん", true, 3, 6, 18, 2, "🥟", 0),
    "youtiao" to Item("油条", "yóutiáo", "fried dough", "ヨウティアオ", true, 3, 5, 15, 1, "🥖", 0),
    "congee" to Item("粥", "zhōu", "congee", "お<粥|かゆ>", true, 5, 10, 20, 15, "🥣", 0),
    "tea_egg" to Item("茶叶蛋", "cháyèdàn", "tea egg", "<茶葉蛋|チャーイエダン>", true, 3, 5, 12, 3, "🥚", 0),
    "sushi_salmon" to Item("三文鱼寿司", "sānwényú shòusī", "salmon sushi", "<鮭|さけ>の<寿司|すし>", true, 10, 18, 12, 2, "🍣", 0),
    "sushi_tuna" to Item("金枪鱼寿司", "jīnqiāngyú shòusī", "tuna sushi", "<鮪|まぐろ>の<寿司|すし>", true, 10, 18, 12, 2, "🍣", 0),
    "california_roll" to Item("加州卷", "jiāzhōujuǎn", "California roll", "カリフォルニアロール", true, 15, 25, 20, 3, "🍱", 0),
    "miso_soup" to Item("味噌汤", "wèicēngtāng", "miso soup", "<味噌汁|みそしる>", true, 5, 10, 8, 15, "🍲", 0),
    "mapo_tofu" to Item("麻婆豆腐", "mápó dòufu", "mapo tofu", "<麻婆豆腐|マーボードウフ>", true, 15, 25, 30, 5, "🍲", 15),
    "kung_pao_chicken" to Item("宫保鸡丁", "gōngbǎo jīdīng", "kung pao chicken", "<宮保鶏丁|ゴンバオジーディン>", true, 20, 35, 35, 5, "🍗", 20),
    "hotpot" to Item("火锅", "huǒguō", "hotpot", "<火鍋|ホーコー>", true, 40, 80, 60, 20, "🍲", 30),
    "spicy_fish" to Item("水煮鱼", "shuǐzhǔyú", "spicy fish", "<水煮魚|スイジューユー>", true, 35, 60, 45, 15, "🐟", 25),
    "chicken_skewer" to Item("鸡肉串", "jīròuchuàn", "chicken skewer", "<鶏串|とりぐし>", true, 5, 10, 15, 2, "🍢", 8),
    "pork_skewer" to Item("猪肉串", "zhūròuchuàn", "pork skewer", "<豚串|ぶたぐし>", true, 6, 12, 18, 2, "🍢", 8),
    "lamb_skewer" to Item("羊肉串", "yángròuchuàn", "lamb skewer", "ラム<串|くし>", true, 8, 15, 20, 2, "🍢", 10),
    "corn" to Item("玉米", "yùmǐ", "corn", "<玉蜀黍|とうもろこし>", true, 5, 10, 18, 5, "🌽", 5),
    "eggplant" to Item("茄子", "qiézi", "eggplant", "<茄子|なす>", true, 8, 15, 20, 4, "🍆", 10),
    "sour_plum" to Item("酸梅汤", "suānméitāng", "sour plum drink", "<酸梅湯|さんばいとう>", false, 5, 10, 2, 28, "🥤", 2),
    "bread" to Item("面包", "miànbāo", "bread", "パン", true, 5, 10, 22, 2, "🍞", 0),
    "instant_noodle" to Item("方便面", "fāngbiànmiàn", "instant noodles", "インスタントラーメン", true, 5, 10, 30, 10, "🍜", 5),
    "sausage" to Item("香肠", "xiāngcháng", "sausage", "ソーセージ", true, 3, 8, 15, 2, "🌭", 3),
    "water" to Item("水", "shuǐ", "water", "<水|みず>", false, 2, 4, 1, 30, "💧", 0),
    "cola" to Item("可乐", "kělè", "cola", "コーラ", false, 3, 6, 2, 25, "🥤", 0),
    "milk" to Item("牛奶", "niúnǎi", "milk", "<牛乳|ぎゅうにゅう>", false, 5, 10, 8, 22, "🥛", 0),
    "green_tea" to Item("绿茶", "lǜchá", "green tea", "<緑茶|りょくちゃ>", false, 5, 12, 1, 25, "🍵", 2),
    "oolong_tea" to Item("乌龙茶", "wūlóngchá", "oolong tea", "<烏龍茶|うーろんちゃ>", false, 6, 14, 1, 26, "🍵", 2),
    "lemon_tea" to Item("柠檬茶", "níngméngchá", "lemon tea", "<檸檬|れもん><紅茶|こうちゃ>", false, 8, 15, 2, 28, "🍋", 3),
    "milk_tea" to Item("奶茶", "nǎichá", "milk tea", "<紅茶|こうちゃ>ラテ", false, 10, 18, 5, 30, "🧋", 3),
    "bubble_tea" to Item("珍珠奶茶", "zhēnzhū nǎichá", "bubble tea", "タピオカ<紅茶|こうちゃ>", false, 12, 22, 8, 35, "🧋", 3),
    "orange_juice" to Item("橙汁", "chéngzhī", "orange juice", "オレンジジュース", false, 8, 15, 3, 28, "🧃", 2),
    "coffee" to Item("咖啡", "kāfēi", "coffee", "<珈琲|こーひー>", false, 10, 20, 2, 22, "☕", 3),
    "soy_milk" to Item("豆浆", "dòujiāng", "soy milk", "<豆乳|とうにゅう>", false, 3, 6, 6, 20, "🥛", 0),
    "steak" to Item("牛排", "niúpái", "steak", "ステーキ", true, 40, 80, 60, 5, "🥩", 20),
    "burger" to Item("汉堡", "hànbǎo", "burger", "ハンバーガー", true, 15, 30, 35, 5, "🍔", 10),
    "pizza" to Item("披萨", "pīsà", "pizza", "ピザ", true, 30, 60, 50, 8, "🍕", 15),
    "pasta" to Item("意大利面", "yìdàlìmiàn", "pasta", "パスタ", true, 20, 35, 40, 8, "🍝", 10),
    "salad" to Item("沙拉", "shālā", "salad", "サラダ", true, 10, 20, 15, 10, "🥗", 2),
    "red_wine" to Item("红酒", "hóngjiǔ", "red wine", "<赤|あか>ワイン", false, 30, 80, 2, 15, "🍷", 0),
    "buffet_plate" to Item("自助餐盘", "zìzhùcān pán", "buffet plate", "<食|た>べ<放題|ほうだい>の<皿|さら>", true, 60, 120, 90, 10, "🍽️", 0),
    "fried_chicken" to Item("炸鸡", "zhàjī", "fried chicken", "<唐揚|からあ>げ", true, 15, 25, 30, 3, "🍗", 15),
    "hot_dog" to Item("热狗", "règǒu", "hot dog", "ホットドッグ", true, 8, 15, 22, 3, "🌭", 5),
    "nachos" to Item("玉米片", "yùmǐpiàn", "nachos", "ナチョス", true, 10, 18, 18, 6, "🌮", 5),
    "ice_cream" to Item("冰淇淋", "bīngqílín", "ice cream", "アイスクリーム", true, 8, 15, 10, 12, "🍦", 0),
    "soft_drink" to Item("汽水", "qìshuǐ", "soft drink", "<炭酸飲料|たんさんいんりょう>", false, 5, 8, 1, 25, "🥤", 0),
)

val MALA_ITEMS = setOf("beef_noodle", "chicken_skewer", "corn", "dumpling", "eggplant", "fried_rice", "hotpot", "instant_noodle", "lamb_skewer", "mapo_tofu", "noodle", "pork_skewer", "rice_dish", "sausage", "spicy_fish", "wonton")
val SKEWER_ITEMS = setOf("chicken_skewer", "lamb_skewer", "pork_skewer")
val BOWL_ITEMS = setOf("beef_noodle", "congee", "miso_soup", "noodle", "wonton")
val CUP_ITEMS = setOf("bubble_tea", "coffee", "cola", "green_tea", "lemon_tea", "milk", "milk_tea", "oolong_tea", "orange_juice", "red_wine", "soft_drink", "sour_plum", "soy_milk", "water")
val PORTION_ITEMS = setOf("buffet_plate", "fried_rice", "kung_pao_chicken", "mapo_tofu", "nachos", "pasta", "rice_dish", "salad", "spicy_fish")

fun measureWord(key: String): Triple<String, String, String> = when {
    key in SKEWER_ITEMS -> Triple("串", "chuàn", "<串|くし>")
    key in BOWL_ITEMS -> Triple("碗", "wǎn", "<碗|わん>")
    key in CUP_ITEMS -> Triple("杯", "bēi", "<杯|はい>")
    key in PORTION_ITEMS -> Triple("份", "fèn", "<皿|さら>")
    else -> Triple("个", "gè", "<個|こ>")
}

val THEMES: Map<String, Theme> = linkedMapOf(
    "fruit_stand" to Theme("水果摊", "shuǐguǒtān", "Fruit Stand", "<果物屋|くだものや>", "🍉", 0xFFFFE4B5,
        listOf("apple", "banana", "orange", "watermelon", "grape", "pear", "strawberry")),
    "noodle_shop" to Theme("面馆", "miànguǎn", "Noodle Shop", "<麺屋|めんや>", "🍜", 0xFFFFDAB9,
        listOf("noodle", "beef_noodle", "dumpling", "wonton", "fried_rice", "water")),
    "sichuan" to Theme("川菜馆", "chuāncàiguǎn", "Sichuan Restaurant", "<四川料理|しせんりょうり><店|てん>", "🌶️", 0xFFFFA0A0,
        listOf("mapo_tofu", "kung_pao_chicken", "hotpot", "spicy_fish", "chili", "rice_dish")),
    "bbq" to Theme("烧烤摊", "shāokǎotān", "BBQ Stall", "バーベキュー<屋|や>", "🍢", 0xFFFFA07A,
        listOf("chicken_skewer", "pork_skewer", "lamb_skewer", "corn", "eggplant", "sour_plum")),
    "sushi" to Theme("寿司店", "shòusīdiàn", "Sushi Shop", "<寿司屋|すしや>", "🍣", 0xFFB0E0E6,
        listOf("sushi_salmon", "sushi_tuna", "california_roll", "miso_soup", "green_tea")),
    "convenience" to Theme("便利店", "biànlìdiàn", "Convenience Store", "コンビニ", "🏪", 0xFFE0FFFF,
        listOf("water", "cola", "milk", "bread", "instant_noodle", "sausage", "egg")),
    "tea_shop" to Theme("茶饮店", "cháyǐndiàn", "Tea Shop", "<茶屋|ちゃや>", "🧋", 0xFFD8BFD8,
        listOf("bubble_tea", "green_tea", "oolong_tea", "lemon_tea", "milk_tea")),
    "breakfast" to Theme("早餐店", "zǎocāndiàn", "Breakfast Shop", "<朝食|ちょうしょく><屋|や>", "🥣", 0xFFFFFACD,
        listOf("congee", "soy_milk", "youtiao", "baozi", "tea_egg", "egg")),
    "juice_bar" to Theme("果汁店", "guǒzhīdiàn", "Juice Bar", "ジュースバー", "🧃", 0xFF98FB98,
        listOf("orange_juice", "watermelon", "lemon_tea")),
    "western" to Theme("西餐厅", "xīcāntīng", "Western Restaurant", "<洋食屋|ようしょくや>", "🥩", 0xFFF5DEB3,
        listOf("steak", "burger", "pizza", "pasta", "salad", "red_wine")),
    "buffet" to Theme("自助餐厅", "zìzhùcāntīng", "Buffet Restaurant", "ビュッフェ", "🍽️", 0xFFFFD700,
        listOf("buffet_plate", "fried_chicken", "hot_dog", "nachos", "ice_cream", "soft_drink")),
)

val CHAT_INIT = listOf(
    ChatLine("老板 Lǎobǎn", "大将", "欢迎光临！", "Huānyíng guānglín!", "いらっしゃいませ！"),
    ChatLine("老板 Lǎobǎn", "大将", "您要买什么？", "Nín yào mǎi shénme?", "なにを<買|か>いますか？"),
)

val ORDER_TEMPLATES = listOf(
    Phrase("我要{N}{MW}{ITEM}。", "Wǒ yào {NPY} {MWPY} {ITEMPY}.",
        "{ITEMJA}を{NJA}{MWJA}ください。"),
    Phrase("给我{N}{MW}{ITEM}。", "Gěi wǒ {NPY} {MWPY} {ITEMPY}.",
        "{ITEMJA}を{NJA}{MWJA}。"),
    Phrase("请给我{N}{MW}{ITEM}。", "Qǐng gěi wǒ {NPY} {MWPY} {ITEMPY}.",
        "{ITEMJA}を{NJA}{MWJA}お<願|ねが>いします。"),
    Phrase("老板，来{N}{MW}{ITEM}。", "Lǎobǎn, lái {NPY} {MWPY} {ITEMPY}.",
        "<大将|たいしょう>、{ITEMJA}を{NJA}{MWJA}。"),
)

val BOSS_REPLIES = listOf(
    Phrase("好的，给你。", "Hǎo de, gěi nǐ.", "はい、どうぞ。"),
    Phrase("来了！", "Lái le!", "はいよ！"),
    Phrase("请拿好。", "Qǐng ná hǎo.", "お<持|も>ちください。"),
    Phrase("马上来。", "Mǎshàng lái.", "<少々|しょうしょう>お<待|ま>ちください。"),
    Phrase("谢谢！", "Xièxie!", "ありがとう！"),
)