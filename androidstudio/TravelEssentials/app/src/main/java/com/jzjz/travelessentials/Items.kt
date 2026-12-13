package com.jzjz.travelessentials

import androidx.annotation.DrawableRes

/*
 * YOUR PACKING LIST - this is the only file you need to edit.
 *
 *   Add a category : add a  Category("Name", listOf( ... ))  block
 *   Add an item    : add an  Item(...)  line inside a category
 *   Remove         : delete the block or line
 *   Reorder        : move it up or down (the app keeps this order)
 *
 *   name         required
 *   description  optional
 *   images       optional list of pictures from res/drawable, in display order
 *   chinese      optional Chinese name     \
 *   pinyin       optional pronunciation     > shown only on the item's page
 *   thai         optional Thai translation /
 *
 * Image file names may only use a-z, 0-9 and _  (my_bag_1.jpg, not My Bag-1.jpg).
 * The file  res/drawable/my_bag_1.jpg  is written as  R.drawable.my_bag_1
 */

data class Item(
    val name: String,
    val description: String = "",
    @DrawableRes val images: List<Int> = emptyList(),
    val chinese: String = "",
    val pinyin: String = "",
    val thai: String = "",
)

data class Category(val name: String, val items: List<Item>)

val CATEGORIES = listOf(
    Category(
        "Documents", listOf(
            Item(
                "Passport",
                "Check the expiry date: many countries require 6 months of validity.\n" +
                        "Keep a photo of the ID page on your phone.",
                listOf(R.drawable.passport),
                chinese = "护照", pinyin = "hù zhào",
                thai = "หนังสือเดินทาง",
            ),
            Item("640 yuan cash",
                "Modest amount for soveniers and extra food.",
                listOf(R.drawable.yuan),
                chinese = "640元现金", pinyin = "liù bǎi sì shí yuán xiàn jīn",
                thai = "เงินสด 640 หยวน",
            ),
            Item("Normal Wallet local baht cash", "just in case",
                chinese = "钱包（泰铢现金）", pinyin = "qián bāo (tài zhū xiàn jīn)",
                thai = "กระเป๋าสตางค์ (เงินสดสกุลบาท)",
            ),
            Item("YouTrip Card",
                "A card for Youtrip app topup and cash out in overseas.",
                listOf(R.drawable.youtrip),
                chinese = "YouTrip卡", pinyin = "YouTrip kǎ",
                thai = "บัตร YouTrip",
            ),
        )
    ),
    Category(
        "Electronics", listOf(
            Item(
                "Universal adapter",
                "Set the plug type for your destination before you need it.",
                listOf(R.drawable.adapter_1, R.drawable.adapter_2, R.drawable.adapter_3, R.drawable.adapter_4, R.drawable.adapter_5, R.drawable.adapter_6,
                    R.drawable.adapter_7, R.drawable.adapter_8, R.drawable.adapter_9, R.drawable.adapter_10, R.drawable.adapter_11, R.drawable.adapter_12,
                    R.drawable.adapter_13, R.drawable.adapter_14, R.drawable.adapter_15, R.drawable.adapter_16),
                chinese = "万能转换插头", pinyin = "wàn néng zhuǎn huàn chā tóu",
                thai = "ปลั๊กแปลงอเนกประสงค์",
            ),
            Item("Phone",
                "the usual phone, Samsung Galaxy A54 5G",
                chinese = "手机", pinyin = "shǒu jī",
                thai = "โทรศัพท์มือถือ",
            ),
            Item("Super Fast Phone Charger",
                "...", listOf(R.drawable.fast_charger),
                chinese = "超级快充充电器", pinyin = "chāo jí kuài chōng chōng diàn qì",
                thai = "ที่ชาร์จโทรศัพท์แบบเร็วพิเศษ",
            ),
            Item("Normal Phone Charger", "...",
                chinese = "普通手机充电器", pinyin = "pǔ tōng shǒu jī chōng diàn qì",
                thai = "ที่ชาร์จโทรศัพท์แบบธรรมดา",
            ),
            Item("Mini-Fan", "...", listOf(R.drawable.mini_fan),
                chinese = "小风扇", pinyin = "xiǎo fēng shàn",
                thai = "พัดลมพกพา",
            ),
            Item("Mini-Fan Charger", "...", listOf(R.drawable.mini_fan_charger),
                chinese = "小风扇充电器", pinyin = "xiǎo fēng shàn chōng diàn qì",
                thai = "ที่ชาร์จพัดลมพกพา",
            ),
        )
    ),
    Category(
        "Applications", listOf(
            Item("WeChat", "...",
                chinese = "微信", pinyin = "wēi xìn",
                thai = "วีแชต",
            ),
            Item("YouTrip", "...",
                chinese = "YouTrip应用", pinyin = "YouTrip yìng yòng",
                thai = "แอป YouTrip",
            ),
            Item("Alipay", "...",
                chinese = "支付宝", pinyin = "zhī fù bǎo",
                thai = "อาลีเพย์",
            ),
            Item("True : Roaming Activation", "...",
                chinese = "开通True漫游", pinyin = "kāi tōng True màn yóu",
                thai = "เปิดใช้งานโรมมิ่ง True",
            ),
        )
    ),
    Category(
        "Toiletries", listOf(
            Item("Toothbrush and toothpaste in a box", "...", listOf(R.drawable.toothbrush_paste_kit),
                chinese = "牙刷牙膏套装", pinyin = "yá shuā yá gāo tào zhuāng",
                thai = "ชุดแปรงสีฟันและยาสีฟันในกล่อง",
            ),
            Item("Bidet", "....", listOf(R.drawable.bidet),
                chinese = "便携式冲洗器", pinyin = "biàn xié shì chōng xǐ qì",
                thai = "ที่ฉีดชำระแบบพกพา",
            ),
            Item("Handkerchief", "....",
                chinese = "手帕", pinyin = "shǒu pà",
                thai = "ผ้าเช็ดหน้า",
            ),
        )
    ),
    Category(
        "Clothing", listOf(
            Item("Swing bag", "for carry items mid trip", listOf(R.drawable.carry_bag),
                chinese = "斜挎包", pinyin = "xié kuà bāo",
                thai = "กระเป๋าสะพายข้าง",
            ),
            Item("Anti-Snow Shoe-wear", "...",
                listOf(R.drawable.anti_snow_feet_1, R.drawable.anti_snow_feet_2, R.drawable.anti_snow_feet_3, R.drawable.anti_snow_feet_4),
                chinese = "防雪鞋套", pinyin = "fáng xuě xié tào",
                thai = "ที่หุ้มรองเท้ากันหิมะ",
            ),
            Item("Strong Winter Shoes", "...",
                listOf(R.drawable.winter_shoes_1, R.drawable.winter_shoes_2, R.drawable.winter_shoes_3, R.drawable.winter_shoes_4, R.drawable.winter_shoes_5),
                chinese = "加厚冬靴", pinyin = "jiā hòu dōng xuē",
                thai = "รองเท้าบูทกันหนาวแบบหนา",
            ),
            Item("Wool Socks x5 pairs", "...", listOf(R.drawable.wool_socks),
                chinese = "羊毛袜（5双）", pinyin = "yáng máo wà (wǔ shuāng)",
                thai = "ถุงเท้าขนสัตว์ 5 คู่",
            ),
            Item("Layer 0 shirt : t-shirt", "....",
                chinese = "T恤（打底层）", pinyin = "T xù (dǎ dǐ céng)",
                thai = "เสื้อยืด (ชั้นในสุด)",
            ),
            Item("Layer 1 Shirt : Heatteach clothing", "....", listOf(R.drawable.heattech_up_1, R.drawable.heattech_up_2),
                chinese = "保暖内衣（上衣）", pinyin = "bǎo nuǎn nèi yī (shàng yī)",
                thai = "เสื้อฮีทเทค",
            ),
            Item("Layer 2 Shirt : very light sweaters", "....", listOf(R.drawable.layer_2_up),
                chinese = "很薄的毛衣", pinyin = "hěn báo de máo yī",
                thai = "สเวตเตอร์แบบบางมาก",
            ),
            Item("Layer 3 Shirt : light sweaters or turtlenecks", "....", listOf(R.drawable.layer_3_up, R.drawable.layer_3_turtleneck),
                chinese = "薄毛衣或高领衫", pinyin = "báo máo yī huò gāo lǐng shān",
                thai = "สเวตเตอร์แบบบาง หรือเสื้อคอเต่า",
            ),
            Item("Layer 4 Shirt : bold outerwear shirt", "....", listOf(R.drawable.layer_4_1),
                chinese = "厚外套", pinyin = "hòu wài tào",
                thai = "เสื้อคลุมตัวหนา",
            ),
            Item("Layer 5 Shirt : very bold outerwear shirt", "....", listOf(R.drawable.layer_5_1, R.drawable.layer_5_2),
                chinese = "加厚外套", pinyin = "jiā hòu wài tào",
                thai = "เสื้อคลุมตัวหนามาก",
            ),
            Item("Scarf", "....", listOf(R.drawable.scarf),
                chinese = "围巾", pinyin = "wéi jīn",
                thai = "ผ้าพันคอ",
            ),
            Item("Layer 1 pants : Heatteach clothing", "....", listOf(R.drawable.heattech_down_1, R.drawable.heattech_down_2),
                chinese = "保暖内裤（秋裤）", pinyin = "bǎo nuǎn nèi kù (qiū kù)",
                thai = "กางเกงฮีทเทค",
            ),
            Item("Layer 2 pants : jeans", "....", listOf(R.drawable.layer_2_down_1, R.drawable.layer_2_down_2),
                chinese = "牛仔裤", pinyin = "niú zǎi kù",
                thai = "กางเกงยีนส์",
            ),
            Item("Feet Warmer", "just in case it is too cold", listOf(R.drawable.feet_warmer),
                chinese = "暖脚贴", pinyin = "nuǎn jiǎo tiē",
                thai = "แผ่นแปะอุ่นเท้า",
            ),
            Item("Winter Beanie", "headwear", listOf(R.drawable.beanie),
                chinese = "毛线帽", pinyin = "máo xiàn mào",
                thai = "หมวกไหมพรม",
            ),
            Item("Winter Gloves", "handwear", listOf(R.drawable.winter_gloves_1, R.drawable.winter_gloves_2),
                chinese = "保暖手套", pinyin = "bǎo nuǎn shǒu tào",
                thai = "ถุงมือกันหนาว",
            ),
            Item("Sunglasses", "for sunlight at the mountains", listOf(R.drawable.sunglasses_1, R.drawable.sunglasses_2),
                chinese = "太阳镜", pinyin = "tài yáng jìng",
                thai = "แว่นกันแดด",
            ),
            Item("Belt",
                chinese = "腰带", pinyin = "yāo dài",
                thai = "เข็มขัด",
            ),
        )
    ),
    Category(
        "Health", listOf(
            Item("Personal medication box (4 nights)", "....", listOf(R.drawable.personal_med_box),
                chinese = "个人药盒（4晚）", pinyin = "gè rén yào hé (sì wǎn)",
                thai = "กล่องยาส่วนตัว (4 คืน)",
            ),
            Item("Betadine", "anti-germs in wounds", listOf(R.drawable.betadine),
                chinese = "碘伏", pinyin = "diǎn fú",
                thai = "เบตาดีน (ยาฆ่าเชื้อแผล)",
            ),
            Item("Liquiplast", "plaster liquid", listOf(R.drawable.liquiplast),
                chinese = "液体创可贴", pinyin = "yè tǐ chuāng kě tiē",
                thai = "พลาสเตอร์น้ำ",
            ),
            Item("Vicks", "against running nose, use at throat area", listOf(R.drawable.vicks),
                chinese = "通鼻膏", pinyin = "tōng bí gāo",
                thai = "ยาหม่องวิคส์แก้คัดจมูก",
            ),
            Item("Cleansing Alcohol pad : Alsoff", "for washing hands and wash wounds", listOf(R.drawable.cleansing_alcohol_pad_alsoff),
                chinese = "酒精棉片", pinyin = "jiǔ jīng mián piàn",
                thai = "แผ่นแอลกอฮอล์ทำความสะอาด",
            ),
            Item("Warm pad", "for heating, consumable", listOf(R.drawable.warm_pad),
                chinese = "暖贴", pinyin = "nuǎn tiē",
                thai = "แผ่นแปะให้ความร้อน",
            ),
            Item("Anti-Stomachache : Carbon (non liquid)", "...", listOf(R.drawable.stomachache_carbon),
                chinese = "药用炭片", pinyin = "yào yòng tàn piàn",
                thai = "ยาเม็ดผงถ่าน (คาร์บอน)",
            ),
            Item("Anti-Cough : Difflam", "...", listOf(R.drawable.cough_difflam),
                chinese = "润喉含片（Difflam）", pinyin = "rùn hóu hán piàn (Difflam)",
                thai = "ยาอมแก้เจ็บคอ ดิฟแฟลม",
            ),
            Item("Anti-Fever : Tylenol (non-liquid)", "...", listOf(R.drawable.fever_tylenol),
                chinese = "退烧药（对乙酰氨基酚）", pinyin = "tuì shāo yào (duì yǐ xiān ān jī fēn)",
                thai = "ยาลดไข้ ไทลินอล (พาราเซตามอล)",
            ),
            Item("Anti-Allergy : Bilexten", "ยาแก้แพ้ ทุกอย่าง ผิวหนัง ผื่น หายใจ ขี้มูก หายใจไม่ออก กินเช้า แล้วทาวิก แพ้อาหาร คลื่นไส้ ท้องเสีย (ต้องกินเกลือแร่ผสมน้ำด้วย)",
                listOf(R.drawable.allergy_bilexten),
                chinese = "抗过敏药（比拉斯汀）", pinyin = "kàng guò mǐn yào (bǐ lā sī tīng)",
                thai = "ยาแก้แพ้ ไบแล็กซ์เทน (บิลาสทีน)",
            ),
            Item("Anti-exhaust : Voltaren", "...", listOf(R.drawable.exhaust_voltaren_1, R.drawable.exhaust_voltaren_2),
                chinese = "扶他林（双氯芬酸）", pinyin = "fú tā lín (shuāng lǜ fēn suān)",
                thai = "ยาแก้ปวดเมื่อย โวลทาเรน (ไดโคลฟีแนค)",
            ),
            Item("Anti-headache : Inhaler", "...", listOf(R.drawable.inhaler),
                chinese = "鼻通棒", pinyin = "bí tōng bàng",
                thai = "ยาดม",
            ),
        )
    ),
    Category(
        "Misc.", listOf(
            Item("Luggage", "...",
                chinese = "行李箱", pinyin = "xíng li xiāng",
                thai = "กระเป๋าเดินทาง",
            ),
        )
    ),
)
