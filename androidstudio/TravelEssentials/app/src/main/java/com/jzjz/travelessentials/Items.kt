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
                listOf(R.drawable.passport, R.drawable.passport_2),
            ),
            Item("Tickets and bookings", "Flights, hotel and transport. Save offline copies."),
            Item("Travel insurance", "Keep the policy number and emergency phone number with you."),
        )
    ),
    Category(
        "Electronics", listOf(
            Item(
                "Power bank",
                "Carry it in your cabin bag, never in checked luggage.\n" +
                    "Check your airline's capacity limit.",
                listOf(R.drawable.power_bank, R.drawable.power_bank_2),
            ),
            Item(
                "Universal adapter",
                "Set the plug type for your destination before you need it.",
                listOf(R.drawable.adapter, R.drawable.adapter_2, R.drawable.adapter_3),
            ),
            Item("Phone and charger", "Include the cable."),
        )
    ),
    Category(
        "Toiletries", listOf(
            Item("Toothbrush and toothpaste"),
            Item("Liquids bag", "For cabin bags: containers up to 100 ml in one clear bag (rules vary by airport)."),
            Item("Sunscreen"),
        )
    ),
    Category(
        "Clothing", listOf(
            Item("Light jacket", "Useful on planes and in air-conditioned rooms."),
            Item("Comfortable shoes"),
            Item("Socks and underwear"),
        )
    ),
    Category(
        "Health", listOf(
            Item("Personal medication", "Keep it in original packaging, in your cabin bag."),
            Item("First aid kit", "Plasters, painkiller, antiseptic wipes."),
        )
    ),
)
