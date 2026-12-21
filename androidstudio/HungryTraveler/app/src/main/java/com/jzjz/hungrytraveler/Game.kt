package com.jzjz.hungrytraveler

import kotlin.math.max
import kotlin.math.min
import kotlin.math.round
import kotlin.math.roundToInt
import kotlin.random.Random

const val MALA_BONUS_HUNGER = 5
const val MALA_PRICE = 2.0
const val INCOME_MIN = 40
const val INCOME_MAX = 70
const val PAYOUT_EVERY = 60
const val JPY_FACTOR = 48.0   // 1 CNY ≈ 24 JPY, ×2 for Japan food price level

data class ShopEntry(val key: String, val price: Double, val stock: Int)
data class Owned(val key: String, val price: Double, val mala: Boolean)
data class Cooking(val key: String, val price: Double, val mala: Boolean, val remaining: Int)
data class Stack(val key: String, val mala: Boolean, val count: Int)

data class UiState(
    val money: Double,
    val hunger: Int,
    val thirst: Int,
    val time: Int,
    val lastIncome: Int,
    val gameOver: Boolean,
    val starved: Boolean,
    val themeKey: String,
    val shop: List<ShopEntry>,
    val inventory: List<Stack>,
    val cooking: List<Cooking>,
    val mala: Set<String>,
    val qty: Map<String, Int>,
    val chat: List<ChatLine>,
    val pendingFine: Int,
    val lang: String,
)

sealed interface ChangeResult {
    data object Done : ChangeResult
    data class NeedConfirm(val fine: Int) : ChangeResult
    data class CannotAfford(val fine: Int) : ChangeResult
}

class Game(private val random: Random = Random.Default) {
    private var money = 800.0
    private var hunger = 100.0
    private var thirst = 100.0
    private var time = 0
    private var nextPayout = PAYOUT_EVERY
    private var lastIncome = 0
    private var gameOver = false
    private var themeKey = ""
    private var lang = "zh"
    private val shop = mutableListOf<ShopEntry>()
    private val inventory = mutableListOf<Owned>()
    private val cooking = mutableListOf<Cooking>()
    private val mala = mutableSetOf<String>()
    private val qty = mutableMapOf<String, Int>()
    private val chat = mutableListOf<ChatLine>()

    init { restart() }

    fun setLanguage(newLang: String) {
        if (newLang == lang) return
        lang = newLang
    }

    fun restart() {
        money = 800.0
        hunger = 100.0
        thirst = 100.0
        time = 0
        nextPayout = PAYOUT_EVERY
        lastIncome = 0
        gameOver = false
        themeKey = ""
        inventory.clear()
        cooking.clear()
        chat.clear()
        chat.addAll(CHAT_INIT)
        moveToNewPlace()
    }

    fun snapshot(): UiState {
        val state = UiState(
            money = money,
            hunger = hunger.coerceIn(0.0, 100.0).toInt(),
            thirst = thirst.coerceIn(0.0, 100.0).toInt(),
            time = time,
            lastIncome = lastIncome,
            gameOver = gameOver,
            starved = hunger <= 0,
            themeKey = themeKey,
            shop = shop.toList(),
            inventory = inventory.groupingBy { it.key to it.mala }.eachCount()
                .map { (id, count) -> Stack(id.first, id.second, count) },
            cooking = cooking.toList(),
            mala = mala.toSet(),
            qty = qty.toMap(),
            chat = chat.takeLast(30),
            pendingFine = fine(),
            lang = lang,
        )
        lastIncome = 0
        return state
    }

    fun toggleMala(key: String) { if (!mala.remove(key)) mala.add(key) }
    fun setQty(key: String, value: Int) { qty[key] = value.coerceIn(1, 6) }

    fun buy(key: String): String? {
        if (gameOver) return null
        val index = shop.indexOfFirst { it.key == key }
        if (index < 0 || shop[index].stock <= 0) return null
        val entry = shop[index]
        val isMala = key in MALA_ITEMS && key in mala
        val unit = entry.price + if (isMala) MALA_PRICE else 0.0
        var count = min(qty[key] ?: 1, entry.stock)
        count = min(count, (money / unit).toInt())
        if (count <= 0) {
            return if (lang == "ja") {
                "必要: ${money(unit, "ja")}、所持: ${money(money, "ja")}。お金が足りません。"
            } else {
                "需要 ${money(unit, "zh")}，但只有 ${money(money, "zh")}。钱不够。"
            }
        }
        shop[index] = entry.copy(stock = entry.stock - count)
        money -= unit * count
        val prep = ITEMS.getValue(key).prep
        repeat(count) {
            if (prep > 0) cooking.add(Cooking(key, unit, isMala, prep))
            else inventory.add(Owned(key, unit, isMala))
        }
        addOrderChat("你 Nǐ", "あなた", key, count)
        tick()
        return null
    }

    fun eatInventory(key: String, isMala: Boolean) {
        if (gameOver) return
        val index = inventory.indexOfFirst { it.key == key && it.mala == isMala }
        if (index < 0) return
        inventory.removeAt(index)
        applyFood(key, isMala)
        tick()
    }

    fun eatCooking(index: Int) {
        if (gameOver) return
        val dish = cooking.getOrNull(index) ?: return
        if (dish.remaining > 0) return
        cooking.removeAt(index)
        applyFood(dish.key, dish.mala)
        tick()
    }

    fun waitShort() {
        if (gameOver) return
        tick()
        for (i in shop.indices) {
            val s = shop[i]
            if (s.stock < 6 && random.nextDouble() < 0.30) shop[i] = s.copy(stock = s.stock + 1)
        }
        if (random.nextDouble() < 0.10) addNewDish(random.nextInt(1, 4))
    }

    fun waitLong() {
        if (gameOver) return
        tick(hungerLoss = 15, thirstLoss = 15, minutes = 15)
        for (i in shop.indices) {
            val s = shop[i]
            shop[i] = s.copy(stock = min(6, s.stock + random.nextInt(1, 5)))
        }
        if (random.nextDouble() < 0.40) addNewDish(3)
    }

    fun changeLocation(confirmed: Boolean = false): ChangeResult {
        if (gameOver) return ChangeResult.Done
        val fine = fine()
        if (fine > 0) {
            if (money < fine) return ChangeResult.CannotAfford(fine)
            if (!confirmed) return ChangeResult.NeedConfirm(fine)
            money -= fine
        }
        tick(hungerLoss = 5, thirstLoss = 5, minutes = 5)
        moveToNewPlace()
        return ChangeResult.Done
    }

    private fun fine(): Int {
        val value = inventory.sumOf { it.price } + cooking.sumOf { it.price }
        return if (value > 0) max(5, round(value * 0.2).toInt()) else 0
    }

    private fun applyFood(key: String, isMala: Boolean) {
        val item = ITEMS.getValue(key)
        val gain = item.hunger + if (isMala) MALA_BONUS_HUNGER else 0
        hunger = min(100.0, hunger + gain)
        thirst = min(100.0, thirst + item.thirst)
    }

    private fun tick(hungerLoss: Int = 1, thirstLoss: Int = 1, minutes: Int = 1) {
        if (gameOver) return
        hunger -= hungerLoss
        thirst -= thirstLoss
        time += minutes
        for (i in cooking.indices) {
            cooking[i] = cooking[i].copy(remaining = max(0, cooking[i].remaining - minutes))
        }
        customersBuy()
        if (hunger <= 0 || thirst <= 0) {
            hunger = max(0.0, hunger)
            thirst = max(0.0, thirst)
            gameOver = true
        } else payContentIncome()
    }

    private fun payContentIncome() {
        while (time >= nextPayout) {
            val amount = random.nextInt(INCOME_MIN, INCOME_MAX + 1)
            money += amount
            lastIncome += amount
            nextPayout += PAYOUT_EVERY
            val n = numToZhPy(amount)
            addChat(ChatLine(
                "收入 Shōurù", "収入",
                "你的美食旅行视频赚了${n.zh}元！",
                "Nǐ de měishí lǚxíng shìpín zhuànle ${n.py} yuán!",
                "グルメ<旅行|りょこう>の<動画|どうが>で${money(amount.toDouble(), "ja")}<稼|かせ>いだ！",
            ))
        }
    }

    private fun customersBuy() {
        for (i in shop.indices) {
            val s = shop[i]
            if (s.stock <= 0) continue
            val r = random.nextDouble()
            val wanted = when {
                r < 0.08 -> random.nextInt(2, 4)
                r < 0.22 -> 1
                else -> 0
            }
            if (wanted > 0) {
                val actual = min(wanted, s.stock)
                shop[i] = s.copy(stock = s.stock - actual)
                addOrderChat("顾客 Gùkè", "客", s.key, actual)
            }
        }
    }

    private fun addChat(line: ChatLine) {
        chat.add(line)
        while (chat.size > 60) chat.removeAt(0)
    }

    private fun addOrderChat(speakerZh: String, speakerJa: String, key: String, count: Int) {
        val item = ITEMS.getValue(key)
        val (mwZh, mwPy, mwJa) = measureWord(key)
        val nZh = numToZhPyMeasure(count)
        val nJa = count.toString()
        val tpl = ORDER_TEMPLATES.random(random)
        val zh = tpl.zh.replace("{N}", nZh.zh).replace("{MW}", mwZh).replace("{ITEM}", item.zh)
        val py = tpl.py.replace("{NPY}", nZh.py).replace("{MWPY}", mwPy).replace("{ITEMPY}", item.py)
        val ja = tpl.ja.replace("{NJA}", nJa).replace("{MWJA}", mwJa).replace("{ITEMJA}", item.ja)
        addChat(ChatLine(speakerZh, speakerJa, zh, py, ja))
        val reply = BOSS_REPLIES.random(random)
        addChat(ChatLine("老板 Lǎobǎn", "大将", reply.zh, reply.py, reply.ja))
    }

    private fun randomPrice(key: String): Double {
        val item = ITEMS.getValue(key)
        val raw = item.priceMin + random.nextDouble() * (item.priceMax - item.priceMin)
        return (raw * 2).roundToInt() / 2.0
    }

    private fun addNewDish(stock: Int) {
        if (shop.size >= 6) return
        val existing = shop.map { it.key }.toSet()
        val pool = THEMES.getValue(themeKey).items.filter { it !in existing }
        if (pool.isEmpty()) return
        val key = pool.random(random)
        shop.add(ShopEntry(key, randomPrice(key), stock))
    }

    private fun moveToNewPlace() {
        themeKey = THEMES.keys.filter { it != themeKey }.random(random)
        val pool = THEMES.getValue(themeKey).items.shuffled(random)
        val count = random.nextInt(3, min(6, pool.size) + 1)
        shop.clear()
        pool.take(count).forEach { shop.add(ShopEntry(it, randomPrice(it), random.nextInt(1, 7))) }
        mala.clear()
        qty.clear()
    }
}

// ---------- Currency formatting ----------
fun yuan(value: Double): String = String.format(java.util.Locale.US, "%.1f¥", value)

fun money(value: Double, lang: String): String {
    return if (lang == "ja") {
        "¥" + String.format(java.util.Locale.US, "%,d",
            kotlin.math.round(value * JPY_FACTOR).toLong())
    } else {
        String.format(java.util.Locale.US, "%.1f¥", value)
    }
}

// ---------- Numbers ----------
data class ZhPy(val zh: String, val py: String)

private val ZH_D = arrayOf("", "一", "二", "三", "四", "五", "六", "七", "八", "九")
private val PY_D = arrayOf("", "yī", "èr", "sān", "sì", "wǔ", "liù", "qī", "bā", "jiǔ")
private val VOWELS = "aeiouāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ".toSet()

private fun joinPy(a: String, b: String): String {
    if (a.isEmpty()) return b
    if (b.isEmpty()) return a
    val first = b.first()
    val sep = if (first.lowercaseChar() in VOWELS) "'" else ""
    return "$a$sep$b"
}

fun numToZhPy(n: Int): ZhPy {
    if (n < 0 || n > 1000) return ZhPy("", "")
    if (n == 0) return ZhPy("零", "líng")
    if (n == 1000) return ZhPy("一千", "yīqiān")
    if (n >= 100) {
        val hundreds = n / 100
        val rest = n % 100
        val zh = ZH_D[hundreds] + "百"
        val py = PY_D[hundreds] + "bǎi"
        if (rest == 0) return ZhPy(zh, py)
        val r = numToZhPy(rest)
        return when {
            rest < 10 -> ZhPy(zh + "零" + r.zh, "$py líng ${r.py}")
            rest < 20 -> ZhPy(zh + "一" + r.zh, "$py ${joinPy("yī", r.py)}")
            else -> ZhPy(zh + r.zh, "$py ${r.py}")
        }
    }
    if (n < 10) return ZhPy(ZH_D[n], PY_D[n])
    if (n == 10) return ZhPy("十", "shí")
    if (n < 20) return ZhPy("十" + ZH_D[n - 10], joinPy("shí", PY_D[n - 10]))
    val tens = n / 10
    val ones = n % 10
    var zh = ZH_D[tens] + "十"
    var py = joinPy(PY_D[tens], "shí")
    if (ones > 0) {
        zh += ZH_D[ones]
        py = joinPy(py, PY_D[ones])
    }
    return ZhPy(zh, py)
}

fun numToZhPyMeasure(n: Int): ZhPy {
    if (n == 2) return ZhPy("两", "liǎng")
    return numToZhPy(n)
}

private val JA_D = arrayOf("", "いち", "に", "さん", "よん", "ご", "ろく", "なな", "はち", "きゅう")
private val JA_HYAKU = arrayOf("", "ひゃく", "にひゃく", "さんびゃく", "よんひゃく",
    "ごひゃく", "ろっぴゃく", "ななひゃく", "はっぴゃく", "きゅうひゃく")

fun numToJa(n: Int): String {
    if (n < 0 || n > 1000) return ""
    if (n == 0) return "れい"
    if (n == 1000) return "せん"
    if (n >= 100) {
        val h = n / 100
        val rest = n % 100
        val prefix = JA_HYAKU[h]
        if (rest == 0) return prefix
        return prefix + numToJa(rest)
    }
    if (n < 10) return JA_D[n]
    if (n == 10) return "じゅう"
    if (n < 20) return "じゅう" + JA_D[n - 10]
    val tens = n / 10
    val ones = n % 10
    var result = JA_D[tens] + "じゅう"
    if (ones > 0) result += JA_D[ones]
    return result
}