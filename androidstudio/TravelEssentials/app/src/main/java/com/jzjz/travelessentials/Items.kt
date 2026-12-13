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
 *   name         required, unique inside its category
 *   description  optional
 *   images       optional list of pictures from res/drawable, in display order
 *
 * Image file names may only use a-z, 0-9 and _  (my_bag_1.jpg, not My Bag-1.jpg).
 * The file  res/drawable/my_bag_1.jpg  is written as  R.drawable.my_bag_1
 */

data class Item(
    val name: String,
    val description: String = "",
    @DrawableRes val images: List<Int> = emptyList(),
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
            ),
            Item("640 yuan cash",
                "Modest amount for soveniers and extra food.",
                listOf(R.drawable.yuan),
            ),
            Item("Normal Wallet local baht cash", "just in case"),
            Item("YouTrip Card",
                "A card for Youtrip app topup and cash out in overseas.",
                listOf(R.drawable.youtrip),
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
            ),
            Item("Phone",
                "the usual phone, Samsung Galaxy A54 5G"),
            Item("Super Fast Phone Charger",
                "...", listOf(R.drawable.fast_charger),
            ),
            Item("Normal Phone Charger", "..."),
            Item("Mini-Fan", "...", listOf(R.drawable.mini_fan),),
            Item("Mini-Fan Charger", "...", listOf(R.drawable.mini_fan_charger),),
        )
    ),
    Category(
        "Applications", listOf(
            Item("WeChat", "..."),
            Item("YouTrip", "..."),
            Item("Alipay", "..."),
            Item("True : Roaming Activation", "..."),
        )
    ),
    Category(
        "Toiletries", listOf(
            Item("Toothbrush and toothpaste in a box", "...", listOf(R.drawable.toothbrush_paste_kit),),
            Item("Bidet", "....", listOf(R.drawable.bidet),),
            Item("Handkerchief", "...."),
        )
    ),
    Category(
        "Clothing", listOf(
            Item("Swing bag", "for carry items mid trip", listOf(R.drawable.carry_bag),),
            Item("Anti-Snow Shoe-wear", "...",
                listOf(R.drawable.anti_snow_feet_1, R.drawable.anti_snow_feet_2, R.drawable.anti_snow_feet_3, R.drawable.anti_snow_feet_4),),
            Item("Strong Winter Shoes", "...",
                listOf(R.drawable.winter_shoes_1, R.drawable.winter_shoes_2, R.drawable.winter_shoes_3, R.drawable.winter_shoes_4, R.drawable.winter_shoes_5),),
            Item("Wool Socks x5 pairs", "...", listOf(R.drawable.wool_socks),),
            Item("Layer 0 shirt : t-shirt", "...."),
            Item("Layer 1 Shirt : Heatteach clothing", "...."),
            Item("Layer 2 Shirt :", "...."),
            Item("Layer 3 Shirt :", "...."),
            Item("Layer 4 Shirt :", "...."),
            Item("Layer 5 Shirt :", "...."),
            Item("Layer 1 pants : Heatteach clothing", "...."),
            Item("Layer 2 pants : jeans", "...."),
            Item("Feet Warmer", "just in case it is too cold", listOf(R.drawable.feet_warmer),),
            Item("Winter Beanie", "headwear", listOf(R.drawable.beanie),),
            Item("Winter Gloves", "handwear", listOf(R.drawable.winter_gloves_1, R.drawable.winter_gloves_2),),
            Item("Sunglasses", "for sunlight at the mountains", listOf(R.drawable.sunglasses_1, R.drawable.sunglasses_2),),
            Item("Belt"),
        )
    ),
    Category(
        "Health", listOf(
            Item("Personal medication box (4 nights)", "....", listOf(R.drawable.personal_med_box),),
            Item("Betadine", "anti-germs in wounds", listOf(R.drawable.betadine),),
            Item("Liquiplast", "plaster liquid", listOf(R.drawable.liquiplast),),
            Item("Vicks", "against running nose, use at throat area", listOf(R.drawable.vicks),),
            Item("Cleansing Alcohol pad : Alsoff", "for washing hands and wash wounds", listOf(R.drawable.cleansing_alcohol_pad_alsoff),),
            Item("Warm pad", "for heating, consumable", listOf(R.drawable.warm_pad),),
            Item("Anti-Stomachache : Carbon (non liquid)", "...", listOf(R.drawable.stomachache_carbon),),
            Item("Anti-Cough : Difflam", "...", listOf(R.drawable.cough_difflam),),
            Item("Anti-Fever : Tylenol (non-liquid)", "...", listOf(R.drawable.fever_tylenol),),
            Item("Anti-Allergy : Bilexten", "ยาแก้แพ้ ทุกอย่าง ผิวหนัง ผื่น หายใจ ขี้มูก หายใจไม่ออก กินเช้า แล้วทาวิก แพ้อาหาร คลื่นไส้ ท้องเสีย (ต้องกินเกลือแร่ผสมน้ำด้วย)",
                listOf(R.drawable.allergy_bilexten),),
            Item("Anti-exhaust : Voltaren", "...", listOf(R.drawable.exhaust_voltaren_1, R.drawable.exhaust_voltaren_2),),
            Item("Anti-headache : Inhaler", "...", listOf(R.drawable.inhaler)),
        )
    ),
    Category(
        "Misc.", listOf(
            Item("Luggage", "..."),
        )
    ),
)
