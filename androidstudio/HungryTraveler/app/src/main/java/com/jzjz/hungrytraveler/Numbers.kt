package com.jzjz.hungrytraveler

private val ZH_D = listOf("", "一", "二", "三", "四", "五", "六", "七", "八", "九")
private val PY_D = listOf("", "yī", "èr", "sān", "sì", "wǔ", "liù", "qī", "bā", "jiǔ")
private const val VOWELS = "aeiouāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ"
private fun joinPy(a: String, b: String): String = when {
    a.isEmpty() -> b
    b.isEmpty() -> a
    b.first().lowercaseChar() in VOWELS -> "$a'$b"
    else -> a + b
}

/** Chinese characters and pinyin for 0..1000. */
fun numToZhPy(n: Int): Phrase = when {
    n < 0 || n > 1000 -> Phrase("", "")
    n == 0 -> Phrase("零", "líng")
    n == 1000 -> Phrase("一千", "yīqiān")
    n >= 100 -> hundredsToZhPy(n)
    n < 10 -> Phrase(ZH_D[n], PY_D[n])
    n == 10 -> Phrase("十", "shí")
    n < 20 -> Phrase("十" + ZH_D[n - 10], joinPy("shí", PY_D[n - 10]))
    else -> Phrase(
        ZH_D[n / 10] + "十" + ZH_D[n % 10],
        joinPy(joinPy(PY_D[n / 10], "shí"), PY_D[n % 10]),
    )
}

private fun hundredsToZhPy(n: Int): Phrase {
    val zh = ZH_D[n / 100] + "百"
    val py = PY_D[n / 100] + "bǎi"
    val rest = n % 100
    if (rest == 0) return Phrase(zh, py)
    val tail = numToZhPy(rest)
    return when {
        rest < 10 -> Phrase(zh + "零" + tail.zh, "$py líng ${tail.py}") // 105 = 一百零五
        rest < 20 -> Phrase(zh + "一" + tail.zh, "$py ${joinPy("yī", tail.py)}") // 115 = 一百一十五
        else -> Phrase(zh + tail.zh, "$py ${tail.py}")
    }
}

/** Before a measure word, 2 is 两 liǎng. */
fun numToZhPyMeasure(n: Int): Phrase = if (n == 2) Phrase("两", "liǎng") else numToZhPy(n)

fun measureWord(key: String): Phrase = when (key) {
    in SKEWER_ITEMS -> Phrase("串", "chuàn")
    in BOWL_ITEMS -> Phrase("碗", "wǎn")
    in CUP_ITEMS -> Phrase("杯", "bēi")
    in PORTION_ITEMS -> Phrase("份", "fèn")
    else -> Phrase("个", "gè")
}