package com.jzjz.losttraveler

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.graphics.Color
import kotlin.math.abs
import kotlin.math.atan
import kotlin.math.atan2
import kotlin.math.max
import kotlin.math.min

const val GRID = 60
const val STAMINA_MAX = 200
const val FOV_R = 2
const val N_LM = 9
const val N_OBS = 7
const val REST_RECOVER = 50
const val HOTEL_RECOVER = 150
const val MISSION_REWARD = 25
const val REST_COOLDOWN = 55
const val HOTEL_COOLDOWN = 155
const val REVIVE_COOLDOWN = 155
const val REVIVE_RADIUS = 10
const val REVIVE_STAMINA = STAMINA_MAX / 2
const val DEST_MEMORY = 5

private val CUTOFF_ANGLE = atan(0.3)

data class Pos(val x: Int, val y: Int)

data class SpriteDef(
    val cn: String,
    val py: String,
    val en: String,
    val color: Color,
    val drawable: String,
)

enum class Dir(val dx: Int, val dy: Int, val symbol: String, val py: String) {
    UP(0, 1, "前", "qián"), DOWN(0, -1, "后", "hòu"),
    LEFT(-1, 0, "左", "zuǒ"), RIGHT(1, 0, "右", "yòu"),
    UP_LEFT(-1, 1, "左上", "zuǒshàng"), UP_RIGHT(1, 1, "右上", "yòushàng"),
    DN_LEFT(-1, -1, "左下", "zuǒxià"), DN_RIGHT(1, -1, "右下", "yòuxià"),
}

enum class LogKind { SYS, ME, LOCAL, WIN, ERR, REVIVE }
data class LogEntry(val text: String, val pinyin: String?, val kind: LogKind)

object GameData {
    val LANDMARKS = listOf(
        SpriteDef("酒店", "jiǔdiàn", "Hotel", Color(0xFFE74C3C), "hotel"),
        SpriteDef("火车站", "huǒchēzhàn", "Train Station", Color(0xFFF39C12), "train_station"),
        SpriteDef("医院", "yīyuàn", "Hospital", Color(0xFF16A085), "hospital"),
        SpriteDef("银行", "yínháng", "Bank", Color(0xFF2980B9), "bank"),
        SpriteDef("公园", "gōngyuán", "Park", Color(0xFF27AE60), "park"),
        SpriteDef("地铁站", "dìtiězhàn", "Subway", Color(0xFFD35400), "subway"),
        SpriteDef("博物馆", "bówùguǎn", "Museum", Color(0xFF8E44AD), "museum"),
        SpriteDef("餐厅", "cāntīng", "Restaurant", Color(0xFFC0392B), "restaurant"),
        SpriteDef("机场", "jīchǎng", "Airport", Color(0xFF34495E), "airport"),
    )
    val DESTINATIONS = listOf(
        SpriteDef("朋友家", "péngyou jiā", "Friend's House", Color(0xFFFF6B9D), "friends_house"),
        SpriteDef("会议中心", "huìyì zhōngxīn", "Conference Center", Color(0xFF4ECDC4), "conference_center"),
        SpriteDef("超市", "chāoshì", "Supermarket", Color(0xFFFFD93D), "supermarket"),
        SpriteDef("公司", "gōngsī", "Company Office", Color(0xFF6C5CE7), "company_office"),
        SpriteDef("同学家", "tóngxué jiā", "Classmate's House", Color(0xFFA29BFE), "classmates_house"),
        SpriteDef("图书馆", "túshūguǎn", "Library", Color(0xFFFD79A8), "library"),
        SpriteDef("洗手间", "xǐshǒujiān", "Toilet", Color(0xFF00B894), "toilet"),
        SpriteDef("学校", "xuéxiào", "School", Color(0xFFFDCB6E), "school"),
    )
    val LM_PY = LANDMARKS.associate { it.cn to it.py }
    val DEST_PY = DESTINATIONS.associate { it.cn to it.py }
}

internal fun chebyshev(a: Pos, b: Pos) = max(abs(a.x - b.x), abs(a.y - b.y))

private fun cardinalCn(dx: Int, dy: Int): String {
    val ax = abs(dx); val ay = abs(dy)
    if (ax == 0 && ay == 0) return ""
    val dom = max(ax, ay); val minor = min(ax, ay)
    if (atan2(minor.toDouble(), dom.toDouble()) <= CUTOFF_ANGLE) {
        return if (ax >= ay) { if (dx > 0) "东" else "西" }
        else          { if (dy > 0) "北" else "南" }
    }
    val sb = StringBuilder()
    if (dx > 0) sb.append("东") else if (dx < 0) sb.append("西")
    if (dy > 0) sb.append("北") else if (dy < 0) sb.append("南")
    return sb.toString()
}

private val CARD_PY = mapOf(
    "北" to "běi", "南" to "nán", "东" to "dōng", "西" to "xī",
    "东北" to "dōngběi", "西北" to "xīběi",
    "东南" to "dōngnán", "西南" to "xīnán", "" to "",
)

private val DIST_PY = mapOf(
    "就在旁边" to "jiù zài pángbiān", "隔壁就是" to "gébi jiù shì",
    "正对着" to "zhèng duìzhe", "很近" to "hěn jìn",
    "不太远" to "bù tài yuǎn", "一会儿就到" to "yīhuìr jiù dào",
    "走几分钟" to "zǒu jǐ fēnzhōng", "有一小段路" to "yǒu yī xiǎo duàn lù",
    "不算太远" to "bù suàn tài yuǎn", "走一段路" to "zǒu yī duàn lù",
    "有点距离" to "yǒudiǎn jùlí", "得走一会儿" to "děi zǒu yīhuìr",
    "有点远" to "yǒudiǎn yuǎn", "挺远的" to "tǐng yuǎn de",
    "要走一阵子" to "yào zǒu yīzhènzi",
)

// Every `${var}` followed by a Han char uses explicit braces.
private fun makeLocalHint(dest: Pos, lmPos: Pos, lmName: String): Pair<String, String> {
    val dx = dest.x - lmPos.x
    val dy = dest.y - lmPos.y
    val cardinal = cardinalCn(dx, dy)
    val dist = max(abs(dx), abs(dy))

    val distPhrase = when {
        dist <= 2  -> listOf("就在旁边", "隔壁就是", "正对着").random()
        dist <= 6  -> listOf("很近", "不太远", "一会儿就到").random()
        dist <= 12 -> listOf("走几分钟", "有一小段路", "不算太远").random()
        dist <= 20 -> listOf("走一段路", "有点距离", "得走一会儿").random()
        else       -> listOf("有点远", "挺远的", "要走一阵子").random()
    }
    val dp = DIST_PY[distPhrase] ?: ""
    val cp = CARD_PY[cardinal] ?: ""
    val lp = GameData.LM_PY[lmName] ?: ""

    val templates: List<Pair<String, String>> = if (cardinal.isEmpty()) listOf(
        "${lmName}那儿，${distPhrase}。" to "${lp} nàr, ${dp}.",
        "就在${lmName}那里，${distPhrase}。" to "jiù zài ${lp} nàlǐ, ${dp}.",
    ) else listOf(
        "哦，${lmName}${cardinal}边，${distPhrase}。" to "ó, ${lp} ${cp}biān, ${dp}.",
        "${lmName}那边，往${cardinal}走，${distPhrase}。" to "${lp} nàbiān, wǎng ${cp} zǒu, ${dp}.",
        "从${lmName}往${cardinal}，${distPhrase}就到了。" to "cóng ${lp} wǎng ${cp}, ${dp} jiù dào le.",
        "你到${lmName}再往${cardinal}走，${distPhrase}。" to "nǐ dào ${lp} zài wǎng ${cp} zǒu, ${dp}.",
        "${lmName}${cardinal}方向，${distPhrase}。" to "${lp} ${cp} fāngxiàng, ${dp}.",
    )
    return templates.random()
}

private data class World(
    val player: Pos,
    val landmarks: Map<String, Pos>,
    val destinations: Map<String, Pos>,
    val obstacles: Set<Pos>,
)

private fun generateWorld(): World {
    val allCells = (0 until GRID).flatMap { x -> (0 until GRID).map { y -> Pos(x, y) } }
    repeat(1000) {
        val playerPos = allCells.random()

        val lmCells = mutableListOf<Pos>()
        for (c in allCells.shuffled()) {
            if (lmCells.size >= N_LM) break
            if (c != playerPos && lmCells.all { chebyshev(c, it) >= 3 }) lmCells += c
        }
        if (lmCells.size < N_LM) return@repeat

        val destCells = mutableListOf<Pos>()
        for (c in allCells.shuffled()) {
            if (destCells.size >= GameData.DESTINATIONS.size) break
            if (chebyshev(c, playerPos) < 4) continue
            if (lmCells.any { chebyshev(c, it) < 3 }) continue
            if (destCells.all { chebyshev(c, it) >= 3 }) destCells += c
        }
        if (destCells.size < GameData.DESTINATIONS.size) return@repeat

        val obsPool = allCells.filter { c ->
            c != playerPos && c !in lmCells && c !in destCells &&
                    lmCells.all { chebyshev(c, it) >= 2 } &&
                    destCells.all { chebyshev(c, it) >= 2 }
        }
        if (obsPool.size < N_OBS) return@repeat
        val obsCells = obsPool.shuffled().take(N_OBS).toSet()

        return World(
            player = playerPos,
            landmarks = GameData.LANDMARKS.mapIndexed { i, d -> d.cn to lmCells[i] }.toMap(),
            destinations = GameData.DESTINATIONS.mapIndexed { i, d -> d.cn to destCells[i] }.toMap(),
            obstacles = obsCells,
        )
    }
    error("Could not generate world")
}

// ---------------- GameState ----------------
// Plain state holder. No ViewModel, no lifecycle imports.
// Driven by `remember { GameState() }` in GameUI.kt.
class GameState {
    var player by mutableStateOf(Pos(0, 0)); private set
    var landmarks by mutableStateOf<Map<String, Pos>>(emptyMap()); private set
    var destinations by mutableStateOf<Map<String, Pos>>(emptyMap()); private set
    var obstacles by mutableStateOf<Set<Pos>>(emptySet()); private set

    var missionOrder by mutableStateOf<List<String>>(emptyList()); private set
    var missionIdx by mutableStateOf(0); private set
    var currentTarget by mutableStateOf(""); private set
    var visited by mutableStateOf<Set<String>>(emptySet()); private set

    var turn by mutableStateOf(0); private set
    var destVisibleUntil by mutableStateOf<Map<String, Int>>(emptyMap()); private set
    var seenObstacles by mutableStateOf<Set<Pos>>(emptySet()); private set

    var stamina by mutableStateOf(STAMINA_MAX); private set
    var gameOver by mutableStateOf(false); private set
    var won by mutableStateOf(false); private set

    var restCooldownUntil by mutableStateOf(-1); private set
    var hotelCooldownUntil by mutableStateOf(-1); private set
    var reviveCooldownUntil by mutableStateOf(-1); private set

    var logEntries by mutableStateOf<List<LogEntry>>(emptyList()); private set

    init { newGame() }

    private fun log(text: String, kind: LogKind, pinyin: String? = null) {
        logEntries = (logEntries + LogEntry(text, pinyin, kind)).takeLast(60)
    }

    fun newGame() {
        val w = generateWorld()
        player = w.player
        landmarks = w.landmarks
        destinations = w.destinations
        obstacles = w.obstacles

        missionOrder = GameData.DESTINATIONS.map { it.cn }.shuffled()
        missionIdx = 0
        currentTarget = missionOrder[0]
        visited = emptySet()

        turn = 0
        destVisibleUntil = emptyMap()
        seenObstacles = emptySet()
        stamina = STAMINA_MAX
        gameOver = false
        won = false
        restCooldownUntil = -1
        hotelCooldownUntil = -1
        reviveCooldownUntil = -1
        logEntries = emptyList()

        log(
            "你迷路了。体力：${STAMINA_MAX} 步。共 ${missionOrder.size} 个任务。",
            LogKind.SYS,
            "nǐ mílù le. tǐlì: ${STAMINA_MAX} bù. gòng ${missionOrder.size} gè rènwu."
        )
        log("按「问路」向当地人打听，再走过去。", LogKind.SYS,
            "àn \"wènlù\" xiàng dāngdìrén dǎtīng, zài zǒu guòqù.")
        log(
            "餐厅 +${REST_RECOVER} (${REST_COOLDOWN}步冷却)，酒店 +${HOTEL_RECOVER} (${HOTEL_COOLDOWN}步冷却)，医院复活 (${REVIVE_COOLDOWN}步冷却)。完成任务 +${MISSION_REWARD}。",
            LogKind.SYS,
            "cāntīng +${REST_RECOVER} (${REST_COOLDOWN} bù lěngquè), " +
                    "jiǔdiàn +${HOTEL_RECOVER} (${HOTEL_COOLDOWN} bù lěngquè), " +
                    "yīyuàn fùhuó (${REVIVE_COOLDOWN} bù lěngquè). " +
                    "wánchéng rènwu +${MISSION_REWARD}."
        )
        log(
            "目的地现身 ${DEST_MEMORY} 回合，访问过永久可见。",
            LogKind.SYS,
            "mùdìdì xiànshēn ${DEST_MEMORY} huíhé, fǎngwèn guò yǒngjiǔ kějiàn."
        )

        updateFov()
    }

    private fun updateFov() {
        val newSeen = seenObstacles.toMutableSet()
        for (x in (player.x - FOV_R)..(player.x + FOV_R)) {
            for (y in (player.y - FOV_R)..(player.y + FOV_R)) {
                if (x !in 0 until GRID || y !in 0 until GRID) continue
                val p = Pos(x, y)
                if (p in obstacles) newSeen += p
            }
        }
        seenObstacles = newSeen

        val newUntil = destVisibleUntil.toMutableMap()
        for ((cn, pos) in destinations) {
            if (chebyshev(pos, player) > FOV_R) continue
            val wasVisible = turn <= (newUntil[cn] ?: -1)
            newUntil[cn] = turn + DEST_MEMORY
            if (!wasVisible && cn != currentTarget && cn !in visited) {
                log(
                    "看到【${cn}】(不是当前目标，${DEST_MEMORY}回合内会消失)",
                    LogKind.SYS,
                    "kàndào ${GameData.DEST_PY[cn]} " +
                            "(bù shì dāngqián mùbiāo, ${DEST_MEMORY} huíhé nèi huì xiāoshī)"
                )
            }
        }
        destVisibleUntil = newUntil
    }

    fun isDestVisible(name: String): Boolean {
        if (name in visited) return true
        return turn <= (destVisibleUntil[name] ?: -1)
    }

    fun move(dir: Dir) {
        if (gameOver) return
        val nx = player.x + dir.dx
        val ny = player.y + dir.dy
        if (nx !in 0 until GRID || ny !in 0 until GRID) return
        if (Pos(nx, ny) in obstacles) {
            log("前面是施工工地，过不去。", LogKind.SYS,
                "qiánmiàn shì shīgōng gōngdì, guò bù qù.")
            return
        }
        player = Pos(nx, ny)
        stamina -= 1
        turn += 1
        updateFov()
        checkRecovery()

        if (player == destinations[currentTarget] && currentTarget !in visited) {
            completeMission()
            return
        }
        if (stamina <= 0) {
            if (!tryRevive()) endGame()
        }
    }

    private fun tryRevive(): Boolean {
        if (turn < reviveCooldownUntil) return false
        val h = landmarks["医院"] ?: return false
        if (chebyshev(player, h) > REVIVE_RADIUS) return false

        player = h
        stamina = REVIVE_STAMINA
        reviveCooldownUntil = turn + REVIVE_COOLDOWN
        updateFov()
        log(
            "医院就在附近，医生及时赶到！你被送回医院，体力恢复一半。(${REVIVE_COOLDOWN} 步冷却)",
            LogKind.REVIVE,
            "yīyuàn jiù zài fùjìn, yīshēng jíshí gǎndào! nǐ bèi sònghuí yīyuàn, " +
                    "tǐlì huīfù yībàn. (${REVIVE_COOLDOWN} bù lěngquè)"
        )
        return true
    }

    private fun checkRecovery() {
        for ((cn, pos) in landmarks) {
            if (pos != player) continue
            when (cn) {
                "餐厅" -> if (turn >= restCooldownUntil && stamina < STAMINA_MAX) {
                    val add = min(REST_RECOVER, STAMINA_MAX - stamina)
                    stamina += add
                    restCooldownUntil = turn + REST_COOLDOWN
                    log(
                        "在餐厅吃了点东西，体力 +${add}。(${REST_COOLDOWN} 步冷却)",
                        LogKind.WIN,
                        "zài cāntīng chī le diǎn dōngxi, tǐlì +${add}. (${REST_COOLDOWN} bù lěngquè)"
                    )
                }
                "酒店" -> if (turn >= hotelCooldownUntil && stamina < STAMINA_MAX) {
                    val add = min(HOTEL_RECOVER, STAMINA_MAX - stamina)
                    stamina += add
                    hotelCooldownUntil = turn + HOTEL_COOLDOWN
                    log(
                        "在酒店休息了一会儿，体力 +${add}。(${HOTEL_COOLDOWN} 步冷却)",
                        LogKind.WIN,
                        "zài jiǔdiàn xiūxi le yīhuìr, tǐlì +${add}. (${HOTEL_COOLDOWN} bù lěngquè)"
                    )
                }
            }
        }
    }

    private fun completeMission() {
        val name = currentTarget
        val py = GameData.DEST_PY[name] ?: ""
        visited = visited + name
        log(
            "✓ 找到了【${name}】！(任务 ${missionIdx + 1}/${missionOrder.size} 完成)",
            LogKind.WIN,
            "zhǎodào le ${py}! (rènwu ${missionIdx + 1}/${missionOrder.size} wánchéng)"
        )

        if (missionIdx >= missionOrder.size - 1) {
            winGame()
            return
        }
        missionIdx += 1
        currentTarget = missionOrder[missionIdx]

        val old = stamina
        stamina = min(STAMINA_MAX, stamina + MISSION_REWARD)
        val gained = stamina - old

        if (gained > 0) {
            log(
                "休息了一下，体力 +${gained} (当前 ${stamina}/${STAMINA_MAX})。",
                LogKind.WIN,
                "xiūxi le yīxià, tǐlì +${gained} (dāngqián ${stamina}/${STAMINA_MAX})."
            )
        } else {
            log(
                "体力已满，这次没有额外恢复。(${stamina}/${STAMINA_MAX})",
                LogKind.SYS,
                "tǐlì yǐ mǎn, zhè cì méiyǒu èwài huīfù. (${stamina}/${STAMINA_MAX})"
            )
        }

        val newPy = GameData.DEST_PY[currentTarget] ?: ""
        log(
            "新目标：${currentTarget} (任务 ${missionIdx + 1}/${missionOrder.size})",
            LogKind.SYS,
            "xīn mùbiāo: ${newPy} (rènwu ${missionIdx + 1}/${missionOrder.size})"
        )
    }

    private fun winGame() {
        gameOver = true
        won = true
        log(
            "🎉 太棒了！你完成了全部 ${missionOrder.size} 个任务！",
            LogKind.WIN,
            "tài bàng le! nǐ wánchéng le quánbù ${missionOrder.size} gè rènwu!"
        )
        log("游戏胜利！按「重新开始」再来一局。", LogKind.WIN,
            "yóuxì shènglì! àn \"chóngxīn kāishǐ\" zàilái yī jú.")
    }

    private fun endGame() {
        gameOver = true
        won = false
        log("体力用完了。游戏结束。", LogKind.ERR,
            "tǐlì yòng wán le. yóuxì jiéshù.")
        log(
            "你完成了 ${visited.size}/${missionOrder.size} 个任务。",
            LogKind.SYS,
            "nǐ wánchéng le ${visited.size}/${missionOrder.size} gè rènwu."
        )
    }

    fun ask() {
        if (gameOver) return
        val target = currentTarget
        val destPy = GameData.DEST_PY[target] ?: ""
        log(
            "你：请问，${target}在哪里？",
            LogKind.ME,
            "nǐ: qǐngwèn, ${destPy} zài nǎlǐ?"
        )

        val destPos = destinations[target] ?: return
        val nearest = landmarks.minByOrNull { chebyshev(it.value, destPos) } ?: return
        val (cn, py) = makeLocalHint(destPos, nearest.value, nearest.key)
        log("当地人：「${cn}」", LogKind.LOCAL, "dāngdìrén: \"${py}\"")
    }
}