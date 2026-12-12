package com.jzjz.hungrytraveler

import kotlin.math.max
import kotlin.math.min
import kotlin.math.round
import kotlin.math.roundToInt
import kotlin.random.Random

const val MALA_BONUS_HUNGER = 5
const val MALA_PRICE = 2.0

// Travel-video income, paid for every PAYOUT_EVERY minutes survived.
const val INCOME_MIN = 40
const val INCOME_MAX = 70
const val PAYOUT_EVERY = 60

data class ShopEntry(val key: String, val price: Double, val stock: Int)

data class Owned(val key: String, val price: Double, val mala: Boolean)

data class Cooking(val key: String, val price: Double, val mala: Boolean, val remaining: Int)

data class Stack(val key: String, val mala: Boolean, val count: Int)

/** Immutable picture of the game, which is what the screen draws. */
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
)

sealed interface ChangeResult {
    data object Done : ChangeResult
    data class NeedConfirm(val fine: Int) : ChangeResult
    data class CannotAfford(val fine: Int) : ChangeResult
}

/** Game rules only. No Android imports. */
class Game(private val random: Random = Random.Default) {
    private var money = 800.0
    private var hunger = 100.0
    private var thirst = 100.0
    private var time = 0
    private var nextPayout = PAYOUT_EVERY
    private var lastIncome = 0
    private var gameOver = false
    private var themeKey = ""
    private val shop = mutableListOf<ShopEntry>()
    private val inventory = mutableListOf<Owned>()
    private val cooking = mutableListOf<Cooking>()
    private val mala = mutableSetOf<String>()
    private val qty = mutableMapOf<String, Int>()
    private val chat = mutableListOf<ChatLine>()

    init {
        restart()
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

    /** Call once after each action; the income badge is shown one time. */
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
        )
        lastIncome = 0
        return state
    }

    fun toggleMala(key: String) {
        if (!mala.remove(key)) mala.add(key)
    }

    fun setQty(key: String, value: Int) {
        qty[key] = value.coerceIn(1, 5)
    }

    /** Returns a message when the player cannot afford even one. */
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
            return "你需要 Nǐ xūyào ${yuan(unit)}，但你只有 dàn nǐ zhǐyǒu ${yuan(money)}.\n" +
                "You need ${yuan(unit)} but only have ${yuan(money)}."
        }

        shop[index] = entry.copy(stock = entry.stock - count)
        money -= unit * count
        val prep = ITEMS.getValue(key).prep
        repeat(count) {
            if (prep > 0) cooking.add(Cooking(key, unit, isMala, prep))
            else inventory.add(Owned(key, unit, isMala))
        }
        addOrderChat("你 Nǐ", key, count)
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
        tick(hungerLoss = 5, thirstLoss = 5)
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
        } else {
            payContentIncome()
        }
    }

    private fun payContentIncome() {
        while (time >= nextPayout) {
            val amount = random.nextInt(INCOME_MIN, INCOME_MAX + 1)
            money += amount
            lastIncome += amount
            nextPayout += PAYOUT_EVERY
            val n = numToZhPy(amount)
            addChat(
                ChatLine(
                    "收入 Shōurù",
                    "你的美食旅行视频赚了${n.zh}元！",
                    "Nǐ de měishí lǚxíng shìpín zhuànle ${n.py} yuán!",
                )
            )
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
                addOrderChat("顾客 Gùkè", s.key, actual)
            }
        }
    }

    private fun addChat(line: ChatLine) {
        chat.add(line)
        while (chat.size > 60) chat.removeAt(0)
    }

    private fun addOrderChat(speaker: String, key: String, count: Int) {
        val item = ITEMS.getValue(key)
        val mw = measureWord(key)
        val n = numToZhPyMeasure(count)
        val template = ORDER_TEMPLATES.random(random)
        val zh = template.zh.replace("{N}", n.zh).replace("{MW}", mw.zh).replace("{ITEM}", item.zh)
        val py = template.py.replace("{NPY}", n.py).replace("{MWPY}", mw.py)
            .replace("{ITEMPY}", item.py)
        addChat(ChatLine(speaker, zh, py))
        val reply = BOSS_REPLIES.random(random)
        addChat(ChatLine("老板 Lǎobǎn", reply.zh, reply.py))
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

fun yuan(value: Double): String = String.format(java.util.Locale.US, "%.1f¥", value)
