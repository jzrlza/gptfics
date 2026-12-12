package com.jzjz.hungrytraveler

data class Item(
    val zh: String, val py: String, val en: String, val isFood: Boolean,
    val priceMin: Int, val priceMax: Int, val hunger: Int, val thirst: Int,
    val emoji: String, val prep: Int,
)

data class Theme(
    val zh: String, val py: String, val en: String, val emoji: String,
    val color: Long, val items: List<String>,
)

data class Phrase(val zh: String, val py: String)

data class ChatLine(val speaker: String, val zh: String, val py: String)

val ITEMS: Map<String, Item> = linkedMapOf(
    "apple" to Item("苹果", "píngguǒ", "apple", true, 3, 6, 12, 6, "🍎", 0),
    "banana" to Item("香蕉", "xiāngjiāo", "banana", true, 2, 5, 14, 4, "🍌", 0),
    "orange" to Item("橙子", "chéngzi", "orange", true, 3, 7, 10, 8, "🍊", 0),
    "watermelon" to Item("西瓜", "xīguā", "watermelon", true, 8, 15, 15, 18, "🍉", 2),
    "grape" to Item("葡萄", "pútao", "grape", true, 10, 20, 10, 5, "🍇", 0),
    "pear" to Item("梨", "lí", "pear", true, 3, 6, 12, 7, "🍐", 0),
    "strawberry" to Item("草莓", "cǎoméi", "strawberry", true, 15, 30, 10, 6, "🍓", 0),
    "carrot" to Item("胡萝卜", "húluóbo", "carrot", true, 2, 4, 8, 3, "🥕", 0),
    "chili" to Item("辣椒", "làjiāo", "chili", true, 5, 10, 5, 2, "🌶️", 0),
    "egg" to Item("鸡蛋", "jīdàn", "egg", true, 2, 4, 10, 2, "🥚", 5),
    "chicken" to Item("鸡肉", "jīròu", "chicken meat", true, 10, 20, 30, 3, "🍗", 20),
    "pork" to Item("猪肉", "zhūròu", "pork", true, 12, 22, 35, 2, "🥩", 20),
    "rice_dish" to Item("米饭", "mǐfàn", "rice dish", true, 8, 15, 30, 3, "🍚", 0),
    "fried_rice" to Item("炒饭", "chǎofàn", "fried rice", true, 12, 20, 38, 4, "🍛", 8),
    "noodle" to Item("面条", "miàntiáo", "noodles", true, 12, 22, 40, 8, "🍜", 8),
    "beef_noodle" to Item("牛肉面", "niúròumiàn", "beef noodles", true, 18, 30, 50, 12, "🍜", 12),
    "dumpling" to Item("饺子", "jiǎozi", "dumplings", true, 15, 25, 35, 5, "🥟", 15),
    "wonton" to Item("馄饨", "húntun", "wonton", true, 12, 20, 28, 10, "🥟", 12),
    "baozi" to Item("包子", "bāozi", "steamed bun", true, 3, 6, 18, 2, "🥟", 0),
    "youtiao" to Item("油条", "yóutiáo", "fried dough", true, 3, 5, 15, 1, "🥖", 0),
    "congee" to Item("粥", "zhōu", "congee", true, 5, 10, 20, 15, "🥣", 0),
    "tea_egg" to Item("茶叶蛋", "cháyèdàn", "tea egg", true, 3, 5, 12, 3, "🥚", 0),
    "sushi_salmon" to Item("三文鱼寿司", "sānwényú shòusī", "salmon sushi", true, 10, 18, 12, 2, "🍣", 0),
    "sushi_tuna" to Item("金枪鱼寿司", "jīnqiāngyú shòusī", "tuna sushi", true, 10, 18, 12, 2, "🍣", 0),
    "california_roll" to Item("加州卷", "jiāzhōujuǎn", "California roll", true, 15, 25, 20, 3, "🍱", 0),
    "miso_soup" to Item("味噌汤", "wèicēngtāng", "miso soup", true, 5, 10, 8, 15, "🍲", 0),
    "mapo_tofu" to Item("麻婆豆腐", "mápó dòufu", "mapo tofu", true, 15, 25, 30, 5, "🍲", 15),
    "kung_pao_chicken" to Item("宫保鸡丁", "gōngbǎo jīdīng", "kung pao chicken", true, 20, 35, 35, 5, "🍗", 20),
    "hotpot" to Item("火锅", "huǒguō", "hotpot", true, 40, 80, 60, 20, "🍲", 30),
    "spicy_fish" to Item("水煮鱼", "shuǐzhǔyú", "spicy fish", true, 35, 60, 45, 15, "🐟", 25),
    "chicken_skewer" to Item("鸡肉串", "jīròuchuàn", "chicken skewer", true, 5, 10, 15, 2, "🍢", 8),
    "pork_skewer" to Item("猪肉串", "zhūròuchuàn", "pork skewer", true, 6, 12, 18, 2, "🍢", 8),
    "lamb_skewer" to Item("羊肉串", "yángròuchuàn", "lamb skewer", true, 8, 15, 20, 2, "🍢", 10),
    "corn" to Item("玉米", "yùmǐ", "corn", true, 5, 10, 18, 5, "🌽", 5),
    "eggplant" to Item("茄子", "qiézi", "eggplant", true, 8, 15, 20, 4, "🍆", 10),
    "sour_plum" to Item("酸梅汤", "suānméitāng", "sour plum drink", false, 5, 10, 2, 28, "🥤", 2),
    "bread" to Item("面包", "miànbāo", "bread", true, 5, 10, 22, 2, "🍞", 0),
    "instant_noodle" to Item("方便面", "fāngbiànmiàn", "instant noodles", true, 5, 10, 30, 10, "🍜", 5),
    "sausage" to Item("香肠", "xiāngcháng", "sausage", true, 3, 8, 15, 2, "🌭", 3),
    "water" to Item("水", "shuǐ", "water", false, 2, 4, 1, 30, "💧", 0),
    "cola" to Item("可乐", "kělè", "cola", false, 3, 6, 2, 25, "🥤", 0),
    "milk" to Item("牛奶", "niúnǎi", "milk", false, 5, 10, 8, 22, "🥛", 0),
    "bubble_tea" to Item("珍珠奶茶", "zhēnzhū nǎichá", "bubble tea", false, 12, 22, 8, 35, "🧋", 3),
    "green_tea" to Item("绿茶", "lǜchá", "green tea", false, 5, 12, 1, 25, "🍵", 2),
    "oolong_tea" to Item("乌龙茶", "wūlóngchá", "oolong tea", false, 6, 14, 1, 26, "🍵", 2),
    "lemon_tea" to Item("柠檬茶", "níngméngchá", "lemon tea", false, 8, 15, 2, 28, "🍋", 3),
    "milk_tea" to Item("奶茶", "nǎichá", "milk tea", false, 10, 18, 5, 30, "🧋", 3),
    "orange_juice" to Item("橙汁", "chéngzhī", "orange juice", false, 8, 15, 3, 28, "🧃", 2),
    "coffee" to Item("咖啡", "kāfēi", "coffee", false, 10, 20, 2, 22, "☕", 3),
    "soy_milk" to Item("豆浆", "dòujiāng", "soy milk", false, 3, 6, 6, 20, "🥛", 0),
    "steak" to Item("牛排", "niúpái", "steak", true, 40, 80, 60, 5, "🥩", 20),
    "burger" to Item("汉堡", "hànbǎo", "burger", true, 15, 30, 35, 5, "🍔", 10),
    "pizza" to Item("披萨", "pīsà", "pizza", true, 30, 60, 50, 8, "🍕", 15),
    "pasta" to Item("意大利面", "yìdàlìmiàn", "pasta", true, 20, 35, 40, 8, "🍝", 10),
    "salad" to Item("沙拉", "shālā", "salad", true, 10, 20, 15, 10, "🥗", 2),
    "red_wine" to Item("红酒", "hóngjiǔ", "red wine", false, 30, 80, 2, 15, "🍷", 0),
    "buffet_plate" to Item("自助餐盘", "zìzhùcān pán", "buffet plate", true, 60, 120, 90, 10, "🍽️", 0),
    "fried_chicken" to Item("炸鸡", "zhàjī", "fried chicken", true, 15, 25, 30, 3, "🍗", 15),
    "hot_dog" to Item("热狗", "règǒu", "hot dog", true, 8, 15, 22, 3, "🌭", 5),
    "nachos" to Item("玉米片", "yùmǐpiàn", "nachos", true, 10, 18, 18, 6, "🌮", 5),
    "ice_cream" to Item("冰淇淋", "bīngqílín", "ice cream", true, 8, 15, 10, 12, "🍦", 0),
    "soft_drink" to Item("汽水", "qìshuǐ", "soft drink", false, 5, 8, 1, 25, "🥤", 0),
)

val MALA_ITEMS = setOf("beef_noodle", "chicken_skewer", "corn", "dumpling", "eggplant", "fried_rice", "hotpot", "instant_noodle", "lamb_skewer", "mapo_tofu", "noodle", "pork_skewer", "rice_dish", "sausage", "spicy_fish", "wonton")
val SKEWER_ITEMS = setOf("chicken_skewer", "lamb_skewer", "pork_skewer")
val BOWL_ITEMS = setOf("beef_noodle", "congee", "miso_soup", "noodle", "wonton")
val CUP_ITEMS = setOf("bubble_tea", "coffee", "cola", "green_tea", "lemon_tea", "milk", "milk_tea", "oolong_tea", "orange_juice", "red_wine", "soft_drink", "sour_plum", "soy_milk", "water")
val PORTION_ITEMS = setOf("buffet_plate", "fried_rice", "kung_pao_chicken", "mapo_tofu", "nachos", "pasta", "rice_dish", "salad", "spicy_fish")

val THEMES: Map<String, Theme> = linkedMapOf(
    "fruit_stand" to Theme("水果摊", "shuǐguǒtān", "Fruit Stand", "🍉", 0xFFFFE4B5,
        listOf("apple", "banana", "orange", "watermelon", "grape", "pear", "strawberry")),
    "noodle_shop" to Theme("面馆", "miànguǎn", "Noodle Shop", "🍜", 0xFFFFDAB9,
        listOf("noodle", "beef_noodle", "dumpling", "wonton", "fried_rice", "water")),
    "sichuan" to Theme("川菜馆", "chuāncàiguǎn", "Sichuan Restaurant", "🌶️", 0xFFFFA0A0,
        listOf("mapo_tofu", "kung_pao_chicken", "hotpot", "spicy_fish", "chili", "rice_dish")),
    "bbq" to Theme("烧烤摊", "shāokǎotān", "BBQ Stall", "🍢", 0xFFFFA07A,
        listOf("chicken_skewer", "pork_skewer", "lamb_skewer", "corn", "eggplant", "sour_plum")),
    "sushi" to Theme("寿司店", "shòusīdiàn", "Sushi Shop", "🍣", 0xFFB0E0E6,
        listOf("sushi_salmon", "sushi_tuna", "california_roll", "miso_soup", "green_tea")),
    "convenience" to Theme("便利店", "biànlìdiàn", "Convenience Store", "🏪", 0xFFE0FFFF,
        listOf("water", "cola", "milk", "bread", "instant_noodle", "sausage", "egg")),
    "tea_shop" to Theme("茶饮店", "cháyǐndiàn", "Tea Shop", "🧋", 0xFFD8BFD8,
        listOf("bubble_tea", "green_tea", "oolong_tea", "lemon_tea", "milk_tea")),
    "breakfast" to Theme("早餐店", "zǎocāndiàn", "Breakfast Shop", "🥣", 0xFFFFFACD,
        listOf("congee", "soy_milk", "youtiao", "baozi", "tea_egg", "egg")),
    "juice_bar" to Theme("果汁店", "guǒzhīdiàn", "Juice Bar", "🧃", 0xFF98FB98,
        listOf("orange_juice", "watermelon", "coffee", "milk_tea", "lemon_tea")),
    "western" to Theme("西餐厅", "xīcāntīng", "Western Restaurant", "🥩", 0xFFF5DEB3,
        listOf("steak", "burger", "pizza", "pasta", "salad", "red_wine")),
    "buffet" to Theme("自助餐厅", "zìzhùcāntīng", "Buffet Restaurant", "🍽️", 0xFFFFD700,
        listOf("buffet_plate", "fried_chicken", "hot_dog", "nachos", "ice_cream", "soft_drink")),
)

val CHAT_INIT = listOf(
    ChatLine("老板 Lǎobǎn", "欢迎光临！", "Huānyíng guānglín!"),
    ChatLine("老板 Lǎobǎn", "您要买什么？", "Nín yào mǎi shénme?"),
)

/** Placeholders: {N} {MW} {ITEM} / {NPY} {MWPY} {ITEMPY} */
val ORDER_TEMPLATES = listOf(
    Phrase("我要{N}{MW}{ITEM}。", "Wǒ yào {NPY} {MWPY} {ITEMPY}."),
    Phrase("给我{N}{MW}{ITEM}。", "Gěi wǒ {NPY} {MWPY} {ITEMPY}."),
    Phrase("请给我{N}{MW}{ITEM}。", "Qǐng gěi wǒ {NPY} {MWPY} {ITEMPY}."),
    Phrase("老板，来{N}{MW}{ITEM}。", "Lǎobǎn, lái {NPY} {MWPY} {ITEMPY}."),
)

val BOSS_REPLIES = listOf(
    Phrase("好的，给你。", "Hǎo de, gěi nǐ."),
    Phrase("来了！", "Lái le!"),
    Phrase("请拿好。", "Qǐng ná hǎo."),
    Phrase("马上来。", "Mǎshàng lái."),
    Phrase("谢谢！", "Xièxie!"),
)
