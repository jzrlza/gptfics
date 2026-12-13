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
                listOf(R.drawable.yuan),),
            Item("Normal Wallet local baht cash", "just in case"),
            Item("YouTrip Cayrd",
                "A card for Youtrip app topup and cash out in overseas.",
                listOf(R.drawable.youtrip),),
        )
    ),
    Category(
        "Electronics", listOf(
            Item(
                "Universal adapter",
                "Set the plug type for your destination before you need it.",
                listOf(R.drawable.adapter, R.drawable.adapter_2, R.drawable.adapter_3),
            ),
            Item("Phone", "..."),
            Item("Super Fast Phone Charger", "..."),
            Item("Normal Phone Charger", "..."),
            Item("Mini-Fan", "..."),
            Item("Mini-Fan Charger", "..."),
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
            Item("Toothbrush and toothpaste in a box", "..."),
            Item("Bidet"),
            Item("Handkerchief"),
        )
    ),
    Category(
        "Clothing", listOf(
            Item("Swing bag", "for carry items mid trip"),
            Item("Anti-Snow Shoe-wear", "..."),
            Item("Strong Winter Shoe"),
            Item("Wool Socks x5 pairs"),
            Item("Layer 0 shirt : t-shirt"),
            Item("Layer 1 Shirt : Heatteach clothing"),
            Item("Layer 2 Shirt :"),
            Item("Layer 3 Shirt :"),
            Item("Layer 4 Shirt :"),
            Item("Layer 5 Shirt :"),
            Item("Layer 1 pants : Heatteach clothing"),
            Item("Layer 2 pants : jeans"),
            Item("Feet heater", "just in case it is too cold"),
            Item("Winter Beanie", "headwear"),
            Item("Winter Gloves", "handwear"),
            Item("Sunglasses", "for sunlight at the mountains"),
            Item("Belt"),
        )
    ),
    Category(
        "Health", listOf(
            Item("Personal medication box (4 nights)", "...."),
            Item("Betadine", "anti-germs in wounds"),
            Item("Liquiplast", "plaster liquid"),
            Item("Vicks", "against running nose, use at throat area"),
            Item("Cleansing Alcohol pad : Alsoff", "for washing hands and wash wounds"),
            Item("Heat pad", "for heating, consumable"),
            Item("Anti-Stomacheache : Carbon (non liquid)", "..."),
            Item("Anti-Stomacheache : Minerals (non liquid)", "5-6 pieces, mix with water, dip slowly"),
            Item("Anti-Cough : Difflam", "..."),
            Item("Anti-Cough : Difflam", "..."),
            Item("Anti-Fever : Tylenol (non-liquid)", "..."),
            Item("Anti-Allergy : Bilexten", "ยาแก้แพ้ ทุกอย่าง ผิวหนัง ผื่น หายใจ ขี้มูก หายใจไม่ออก กินเช้า แล้วทาวิก แพ้อาหาร คลื่นไส้ ท้องเสีย (ต้องกินเกลือแร่ผสมน้ำด้วย)"),
        )
    ),
    Category(
        "Misc.", listOf(
            Item("Luggage", "..."),
        )
    ),
)
