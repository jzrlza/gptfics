package com.jzjz.hungrytraveler

private val ZH_D = listOf("", "一", "二", "三", "四", "五", "六", "七", "八", "九")
private val PY_D = listOf("", "yī", "èr", "sān", "sì", "wǔ", "liù", "qī", "bā", "jiǔ")
private const val VOWELS = "aeiouāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ"
private val EN_SMALL = listOf(
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
    "eighteen", "nineteen",
)
private val EN_TENS = listOf(
    "", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety",
)

private fun joinPy(a: String, b: String): String = when {
    a.isEmpty() -> b
    b.isEmpty() -> a
    b.first().lowercaseChar() in VOWELS -> "$a'$b"
    else -> a + b
}

/** Chinese characters and pinyin for 1..100. */
fun numToZhPy(n: Int): Phrase = when {
    n < 1 || n > 100 -> Phrase("", "")
    n == 100 -> Phrase("一百", "yībǎi")
    n < 10 -> Phrase(ZH_D[n], PY_D[n])
    n == 10 -> Phrase("十", "shí")
    n < 20 -> Phrase("十" + ZH_D[n - 10], joinPy("shí", PY_D[n - 10]))
    else -> Phrase(
        ZH_D[n / 10] + "十" + ZH_D[n % 10],
        joinPy(joinPy(PY_D[n / 10], "shí"), PY_D[n % 10]),
    )
}

/** Before a measure word, 2 is 两 liǎng. */
fun numToZhPyMeasure(n: Int): Phrase = if (n == 2) Phrase("两", "liǎng") else numToZhPy(n)

fun numToEn(n: Int): String = when {
    n < 1 || n > 100 -> ""
    n == 100 -> "one hundred"
    n < 20 -> EN_SMALL[n]
    n % 10 == 0 -> EN_TENS[n / 10]
    else -> EN_TENS[n / 10] + "-" + EN_SMALL[n % 10]
}

fun measureWord(key: String): Phrase = when (key) {
    in SKEWER_ITEMS -> Phrase("串", "chuàn")
    in BOWL_ITEMS -> Phrase("碗", "wǎn")
    in CUP_ITEMS -> Phrase("杯", "bēi")
    in PORTION_ITEMS -> Phrase("份", "fèn")
    else -> Phrase("个", "gè")
}
