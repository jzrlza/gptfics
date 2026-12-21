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
const val DISASTER_FOV_R = 3
const val WARN_RADIUS = 15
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
    val id: String,
    val cn: String,
    val py: String,
    val en: String,
    val color: Color,
    val drawable: String,
    val ja: String,      // ruby markup for Japanese mode, or plain kana
)

data class DisasterState(
    val type: String,    // id
    var pos: Pos,
    val moving: Boolean,
    val speed: Int,
    var acc: Int = 0,
    var seen: Boolean = false,
)

enum class Dir(
    val dx: Int, val dy: Int,
    val cn: String, val py: String, val ja: String,
) {
    UP(0, 1, "前", "qián", "↑ <前|まえ>"),
    DOWN(0, -1, "后", "hòu", "↓ <後|うし>ろ"),
    LEFT(-1, 0, "左", "zuǒ", "← <左|ひだり>"),
    RIGHT(1, 0, "右", "yòu", "→ <右|みぎ>"),
    UP_LEFT(-1, 1, "左上", "zuǒshàng", "↖ <左上|ひだりうえ>"),
    UP_RIGHT(1, 1, "右上", "yòushàng", "↗ <右上|みぎうえ>"),
    DN_LEFT(-1, -1, "左下", "zuǒxià", "↙ <左下|ひだりした>"),
    DN_RIGHT(1, -1, "右下", "yòuxià", "↘ <右下|みぎした>"),
}

enum class LogKind { SYS, ME, LOCAL, WIN, ERR, REVIVE, DANGER }
data class LogEntry(
    val zh: String, val py: String?, val ja: String?, val kind: LogKind,
)

object GameData {
    val LANDMARKS = listOf(
        SpriteDef("hotel", "酒店", "jiǔdiàn", "Hotel", Color(0xFFE74C3C), "hotel", "ホテル"),
        SpriteDef("station", "火车站", "huǒchēzhàn", "Train Station", Color(0xFFF39C12), "train_station", "<駅|えき>"),
        SpriteDef("hospital", "医院", "yīyuàn", "Hospital", Color(0xFF16A085), "hospital", "<病院|びょういん>"),
        SpriteDef("bank", "银行", "yínháng", "Bank", Color(0xFF2980B9), "bank", "<銀行|ぎんこう>"),
        SpriteDef("park", "公园", "gōngyuán", "Park", Color(0xFF27AE60), "park", "<公園|こうえん>"),
        SpriteDef("subway", "地铁站", "dìtiězhàn", "Subway", Color(0xFFD35400), "subway", "<地下鉄|ちかてつ>"),
        SpriteDef("museum", "博物馆", "bówùguǎn", "Museum", Color(0xFF8E44AD), "museum", "<博物館|はくぶつかん>"),
        SpriteDef("restaurant", "餐厅", "cāntīng", "Restaurant", Color(0xFFC0392B), "restaurant", "レストラン"),
        SpriteDef("airport", "机场", "jīchǎng", "Airport", Color(0xFF34495E), "airport", "<空港|くうこう>"),
    )
    val DESTINATIONS = listOf(
        SpriteDef("friend", "朋友家", "péngyou jiā", "Friend's House", Color(0xFFFF6B9D), "friends_house", "<友達|ともだち>の<家|いえ>"),
        SpriteDef("conf", "会议中心", "huìyì zhōngxīn", "Conference Center", Color(0xFF4ECDC4), "conference_center", "<会議場|かいぎじょう>"),
        SpriteDef("market", "超市", "chāoshì", "Supermarket", Color(0xFFFFD93D), "supermarket", "スーパー"),
        SpriteDef("company", "公司", "gōngsī", "Company Office", Color(0xFF6C5CE7), "company_office", "<会社|かいしゃ>"),
        SpriteDef("classmate", "同学家", "tóngxué jiā", "Classmate's House", Color(0xFFA29BFE), "classmates_house", "<同級生|どうきゅうせい>の<家|いえ>"),
        SpriteDef("library", "图书馆", "túshūguǎn", "Library", Color(0xFFFD79A8), "library", "<図書館|としょかん>"),
        SpriteDef("toilet", "洗手间", "xǐshǒujiān", "Toilet", Color(0xFF00B894), "toilet", "トイレ"),
        SpriteDef("school", "学校", "xuéxiào", "School", Color(0xFFFDCB6E), "school", "<学校|がっこう>"),
    )
    val DISASTER_SPRITES = listOf(
        SpriteDef("typhoon", "台风", "táifēng", "Typhoon", Color(0xFF2980B9), "typhoon", "<台風|たいふう>"),
        SpriteDef("tornado", "龙卷风", "lóngjuǎnfēng", "Tornado", Color(0xFF7F8C8D), "tornado", "<竜巻|たつまき>"),
        SpriteDef("robber", "强盗", "qiángdào", "Robber", Color(0xFF8E44AD), "robber", "<強盗|ごうとう>"),
        SpriteDef("gangster", "黑帮", "hēibāng", "Gangster", Color(0xFF2C3E50), "gangster", "ギャング"),
        SpriteDef("carcrash", "车祸", "chēhuò", "Car Crash", Color(0xFFE67E22), "car_crash", "<交通事故|こうつうじこ>"),
        SpriteDef("volcano", "火山", "huǒshān", "Volcano", Color(0xFFC0392B), "volcano", "<火山|かざん>"),
        SpriteDef("quake", "地震", "dìzhèn", "Earthquake", Color(0xFF7F8C8D), "earthquake", "<地震|じしん>"),
        SpriteDef("den", "贼窝", "zéiwō", "Robber's Den", Color(0xFF8E44AD), "robbers_den", "<強盗|ごうとう>のアジト"),
        SpriteDef("site", "工地塌方", "gōngdì tāfāng", "Site Collapse", Color(0xFFF39C12), "site_collapse", "<工事現場|こうじげんば>の<崩落|ほうらく>"),
    )
    val EXHAUSTED = SpriteDef("exhaust", "体力耗尽", "tǐlì hàojìn", "Exhausted",
        Color(0xFF888888), "", "<体力|たいりょく><切|ぎ>れ")

    val ENT: Map<String, SpriteDef> =
        (LANDMARKS + DESTINATIONS + DISASTER_SPRITES + listOf(EXHAUSTED)).associateBy { it.id }

    val LM_IDS = LANDMARKS.map { it.id }
    val DEST_IDS = DESTINATIONS.map { it.id }

    val DISASTER_BEHAVIOR = mapOf(
        "typhoon" to (true to 3),
        "tornado" to (true to 2),
        "robber" to (true to 4),
        "gangster" to (true to 4),
        "carcrash" to (true to 1),
        "volcano" to (false to 0),
        "quake" to (false to 0),
        "den" to (false to 0),
        "site" to (false to 0),
    )
    val DISASTER_QUOTA = mapOf(
        "typhoon" to 1, "tornado" to 1,
        "robber" to 2, "gangster" to 2, "carcrash" to 2,
        "volcano" to 1, "quake" to 1, "den" to 1,
    )

    val LIVING = setOf("robber", "gangster")

    val CARD_PY = mapOf(
        "北" to "běi", "南" to "nán", "东" to "dōng", "西" to "xī",
        "东北" to "dōngběi", "西北" to "xīběi",
        "东南" to "dōngnán", "西南" to "xīnán", "" to "",
    )
    val CARD_JA = mapOf(
        "北" to "<北|きた>", "南" to "<南|みなみ>",
        "东" to "<東|ひがし>", "西" to "<西|にし>",
        "东北" to "<北東|ほくとう>", "西北" to "<北西|ほくせい>",
        "东南" to "<南東|なんとう>", "西南" to "<南西|なんせい>",
        "" to "",
    )

    val DIST_TIERS: List<Pair<Int?, List<Triple<String, String, String>>>> = listOf(
        2 to listOf(
            Triple("就在旁边", "jiù zài pángbiān", "すぐそば"),
            Triple("隔壁就是", "gébi jiù shì", "すぐ<隣|となり>"),
            Triple("正对着", "zhèng duìzhe", "<目|め>の<前|まえ>"),
        ),
        6 to listOf(
            Triple("很近", "hěn jìn", "<近|ちか>い"),
            Triple("不太远", "bù tài yuǎn", "そんなに<遠|とお>くない"),
            Triple("一会儿就到", "yīhuìr jiù dào", "すぐ<着|つ>く"),
        ),
        12 to listOf(
            Triple("走几分钟", "zǒu jǐ fēnzhōng", "<歩|ある>いて<数分|すうふん>"),
            Triple("有一小段路", "yǒu yī xiǎo duàn lù", "<少|すこ>し<歩|ある>く"),
            Triple("不算太远", "bù suàn tài yuǎn", "<遠|とお>すぎない"),
        ),
        20 to listOf(
            Triple("走一段路", "zǒu yī duàn lù", "しばらく<歩|ある>く"),
            Triple("有点距离", "yǒudiǎn jùlí", "ちょっと<距離|きょり>がある"),
            Triple("得走一会儿", "děi zǒu yīhuìr", "<歩|ある>いてしばらくかかる"),
        ),
        null to listOf(
            Triple("有点远", "yǒudiǎn yuǎn", "<遠|とお>い"),
            Triple("挺远的", "tǐng yuǎn de", "かなり<遠|とお>い"),
            Triple("要走一阵子", "yào zǒu yīzhènzi", "<長|なが>い<道|みち>のり"),
        ),
    )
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

private fun pickDist(dist: Int): Triple<String, String, String> {
    for ((limit, options) in GameData.DIST_TIERS) {
        if (limit == null || dist <= limit) return options.random()
    }
    return GameData.DIST_TIERS.last().second.random()
}

// ---------- ruby markup parsing ----------
private val RUBY_RE = Regex("<([^<>|]+)\\|([^<>]+)>")

internal fun parseRuby(markup: String): List<Pair<String, String?>> {
    val out = mutableListOf<Pair<String, String?>>()
    var pos = 0
    for (m in RUBY_RE.findAll(markup)) {
        if (m.range.first > pos) out.add(markup.substring(pos, m.range.first) to null)
        out.add(m.groupValues[1] to m.groupValues[2])
        pos = m.range.last + 1
    }
    if (pos < markup.length) out.add(markup.substring(pos) to null)
    return out
}

internal fun rubyParen(markup: String): String =
    RUBY_RE.replace(markup) { "${it.groupValues[1]}(${it.groupValues[2]})" }

// ---------- hint generators ----------
private fun makeLocalHint(dest: Pos, lmPos: Pos, lmId: String): Triple<String, String, String> {
    val dx = dest.x - lmPos.x
    val dy = dest.y - lmPos.y
    val card = cardinalCn(dx, dy)
    val (dCn, dPy, dJa) = pickDist(max(abs(dx), abs(dy)))
    val cP = GameData.CARD_PY[card] ?: ""
    val cJ = GameData.CARD_JA[card] ?: ""
    val lm = GameData.ENT[lmId] ?: return Triple("", "", "")

    val templates: List<Triple<String, String, String>> = if (card.isEmpty()) listOf(
        Triple("${lm.cn}那儿，${dCn}。", "${lm.py} nàr, ${dPy}.",
            "${lm.ja}のところだよ、${dJa}。"),
        Triple("就在${lm.cn}那里，${dCn}。", "jiù zài ${lm.py} nàlǐ, ${dPy}.",
            "ちょうど${lm.ja}のあたり、${dJa}。"),
    ) else listOf(
        Triple("哦，${lm.cn}${card}边，${dCn}。", "ó, ${lm.py} ${cP}biān, ${dPy}.",
            "ああ、${lm.ja}の${cJ}の<方|ほう>だよ、${dJa}。"),
        Triple("${lm.cn}那边，往${card}走，${dCn}。",
            "${lm.py} nàbiān, wǎng ${cP} zǒu, ${dPy}.",
            "${lm.ja}から${cJ}へ、${dJa}。"),
        Triple("从${lm.cn}往${card}，${dCn}就到了。",
            "cóng ${lm.py} wǎng ${cP}, ${dPy} jiù dào le.",
            "${lm.ja}を<目指|めざ>して、そこから${cJ}へ。${dJa}。"),
        Triple("你到${lm.cn}再往${card}走，${dCn}。",
            "nǐ dào ${lm.py} zài wǎng ${cP} zǒu, ${dPy}.",
            "${lm.ja}から${cJ}へ<向|む>かうと、${dJa}。"),
        Triple("${lm.cn}${card}方向，${dCn}。",
            "${lm.py} ${cP} fāngxiàng, ${dPy}.",
            "${lm.ja}の${cJ}<方向|ほうこう>、${dJa}。"),
    )
    return templates.random()
}

private fun makeDangerWarning(
    disaster: DisasterState,
    landmarks: Map<String, Pos>,
): Triple<String, String, String> {
    val nearest = landmarks.minByOrNull { chebyshev(it.value, disaster.pos) }
        ?: return Triple("", "", "")
    val lmId = nearest.key
    val lmPos = nearest.value
    val dx = disaster.pos.x - lmPos.x
    val dy = disaster.pos.y - lmPos.y
    val card = cardinalCn(dx, dy)
    val (dCn, dPy, dJa) = pickDist(max(abs(dx), abs(dy)))
    val cP = GameData.CARD_PY[card] ?: ""
    val cJ = GameData.CARD_JA[card] ?: ""
    val lm = GameData.ENT[lmId] ?: return Triple("", "", "")
    val dis = GameData.ENT[disaster.type] ?: return Triple("", "", "")
    val verb = if (disaster.type in GameData.LIVING) "いる" else "ある"

    return if (card.isNotEmpty()) {
        Triple("${dis.cn}在${lm.cn}${card}边，${dCn}。",
            "${dis.py} zài ${lm.py} ${cP}biān, ${dPy}.",
            "${dis.ja}は${lm.ja}の${cJ}に${verb}よ、${dJa}。")
    } else {
        Triple("${dis.cn}在${lm.cn}那儿，${dCn}。",
            "${dis.py} zài ${lm.py} nàr, ${dPy}.",
            "${dis.ja}は${lm.ja}のあたりに${verb}よ、${dJa}。")
    }
}

private data class World(
    val player: Pos,
    val landmarks: Map<String, Pos>,
    val destinations: Map<String, Pos>,
    val obstacles: Set<Pos>,
    val disasters: List<DisasterState>,
)

private fun generateWorld(difficulty: String): World {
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

        val obsCells: Set<Pos>
        val disasters: List<DisasterState>
        if (difficulty == "easy") {
            obsCells = obsPool.shuffled().take(N_OBS).toSet()
            disasters = emptyList()
        } else {
            val obsShuffled = obsPool.shuffled().take(N_OBS)
            val crumbleIdx = obsShuffled.indices.random()
            val crumblePos = obsShuffled[crumbleIdx]
            obsCells = obsShuffled.toMutableSet().apply { remove(crumblePos) }

            val disList = mutableListOf<DisasterState>()
            disList += DisasterState("site", crumblePos, false, 0)
            val disPositions = mutableListOf(crumblePos)

            var ok = true
            outer@ for ((dId, quota) in GameData.DISASTER_QUOTA) {
                val (moving, speed) = GameData.DISASTER_BEHAVIOR[dId] ?: (false to 0)
                for (i in 0 until quota) {
                    val disPool = allCells.filter { c ->
                        c != playerPos &&
                                c !in lmCells &&
                                c !in destCells &&
                                c !in obsCells &&
                                lmCells.all { chebyshev(c, it) >= 4 } &&
                                destCells.all { chebyshev(c, it) >= 4 } &&
                                disPositions.all { chebyshev(c, it) >= 4 }
                    }
                    if (disPool.isEmpty()) { ok = false; break@outer }
                    val chosen = disPool.random()
                    disList += DisasterState(dId, chosen, moving, speed)
                    disPositions += chosen
                }
            }
            if (!ok) return@repeat
            if (disList.any { chebyshev(it.pos, playerPos) <= 1 }) return@repeat
            disasters = disList
        }

        return World(
            player = playerPos,
            landmarks = GameData.LANDMARKS.mapIndexed { i, d -> d.id to lmCells[i] }.toMap(),
            destinations = GameData.DESTINATIONS.mapIndexed { i, d -> d.id to destCells[i] }.toMap(),
            obstacles = obsCells,
            disasters = disasters,
        )
    }
    error("Could not generate world")
}

class GameState {
    var lang by mutableStateOf("zh"); private set
    var difficulty by mutableStateOf("easy"); private set

    var player by mutableStateOf(Pos(0, 0)); private set
    var landmarks by mutableStateOf<Map<String, Pos>>(emptyMap()); private set
    var destinations by mutableStateOf<Map<String, Pos>>(emptyMap()); private set
    var obstacles by mutableStateOf<Set<Pos>>(emptySet()); private set
    var disasters by mutableStateOf<List<DisasterState>>(emptyList()); private set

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

    fun switchLanguage(newLang: String) {
        if (newLang == lang) return
        lang = newLang
    }

    fun changeDifficulty(mode: String) {
        if (mode == difficulty) return
        difficulty = mode
        newGame()
    }

    private fun log(zh: String, kind: LogKind, py: String? = null, ja: String? = null) {
        logEntries = (logEntries + LogEntry(zh, py, ja, kind)).takeLast(60)
    }

    fun newGame() {
        val w = generateWorld(difficulty)
        player = w.player
        landmarks = w.landmarks
        destinations = w.destinations
        obstacles = w.obstacles
        disasters = w.disasters

        missionOrder = GameData.DEST_IDS.shuffled()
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

        if (difficulty == "hard") {
            log(
                "困难模式:有灾害!灾害有 3×3 危险区,进入即死。其中一个工地已经塌方。",
                LogKind.DANGER,
                "kùnnán móshì: yǒu zāihài! zāihài yǒu 3×3 wēixiǎn qū, " +
                        "jìnrù jí sǐ. qízhōng yī gè gōngdì yǐjīng tāfāng.",
                "<難|むずか>しいモード：<災害|さいがい>があります！" +
                        "<災害|さいがい>の<周|まわ>りの3×3は<危険|きけん>エリア、" +
                        "<入|はい>ると<即死|そくし>します。" +
                        "<工事現場|こうじげんば>の1つはすでに<崩落|ほうらく>しています。"
            )
        } else {
            log(
                "简单模式:没有灾害,只需找到目的地。",
                LogKind.SYS,
                "jiǎndān móshì: méiyǒu zāihài, zhǐ xū zhǎodào mùdìdì.",
                "<簡単|かんたん>モード：<災害|さいがい>はありません。" +
                        "<目的地|もくてきち>を<見|み>つけるだけです。"
            )
        }

        val n = missionOrder.size
        log(
            "你迷路了。体力：${STAMINA_MAX} 步。共 ${n} 个任务。",
            LogKind.SYS,
            "nǐ mílù le. tǐlì: ${STAMINA_MAX} bù. gòng ${n} gè rènwu.",
            "<道|みち>に<迷|まよ>いました。<体力|たいりょく>は${STAMINA_MAX}。" +
                    "ミッションは<全部|ぜんぶ>で${n}つ。"
        )
        log("按「问路」向当地人打听，再走过去。", LogKind.SYS,
            "àn \"wènlù\" xiàng dāngdìrén dǎtīng, zài zǒu guòqù.",
            "「<道|みち>を<聞|き>く」で<地元|じもと>の<人|ひと>に" +
                    "<尋|たず>ねて、そこへ<歩|ある>こう。")
        log(
            "餐厅 +${REST_RECOVER} (${REST_COOLDOWN}步冷却)，酒店 +${HOTEL_RECOVER} (${HOTEL_COOLDOWN}步冷却)，医院复活 (${REVIVE_COOLDOWN}步冷却)。完成任务 +${MISSION_REWARD}。",
            LogKind.SYS,
            "cāntīng +${REST_RECOVER} (${REST_COOLDOWN} bù lěngquè), " +
                    "jiǔdiàn +${HOTEL_RECOVER} (${HOTEL_COOLDOWN} bù lěngquè), " +
                    "yīyuàn fùhuó (${REVIVE_COOLDOWN} bù lěngquè). " +
                    "wánchéng rènwu +${MISSION_REWARD}.",
            "レストラン +${REST_RECOVER}/${REST_COOLDOWN}cd、" +
                    "ホテル +${HOTEL_RECOVER}/${HOTEL_COOLDOWN}cd、" +
                    "<病院|びょういん>で<復活|ふっかつ>/${REVIVE_COOLDOWN}cd。"
        )

        updateFov()
        if (difficulty == "hard") checkDisasterFov()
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
        for ((destId, pos) in destinations) {
            if (chebyshev(pos, player) > FOV_R) continue
            val wasVisible = turn <= (newUntil[destId] ?: -1)
            newUntil[destId] = turn + DEST_MEMORY
            if (!wasVisible && destId != currentTarget && destId !in visited) {
                val e = GameData.ENT[destId] ?: continue
                log(
                    "看到【${e.cn}】(不是当前目标，${DEST_MEMORY}回合内会消失)",
                    LogKind.SYS,
                    "kàndào ${e.py} (bù shì dāngqián mùbiāo, ${DEST_MEMORY} huíhé nèi huì xiāoshī)",
                    "【${e.ja}】を<見|み>つけた（<今|いま>の<目標|もくひょう>" +
                            "ではないので、${DEST_MEMORY}ターン<以内|いない>に<消|き>えます）"
                )
            }
        }
        destVisibleUntil = newUntil
    }

    private fun checkDisasterFov() {
        disasters = disasters.map { d ->
            if (!d.seen && chebyshev(d.pos, player) <= DISASTER_FOV_R) {
                val e = GameData.ENT[d.type]
                if (e != null) {
                    log("发现【${e.cn}】!", LogKind.DANGER,
                        "fāxiàn ${e.py}!",
                        "【${e.ja}】を<発見|はっけん>！")
                }
                d.copy(seen = true)
            } else d
        }
    }

    private fun disasterKiller(): String? {
        for (d in disasters) if (chebyshev(player, d.pos) <= 1) return d.type
        return null
    }

    private fun moveDisasters() {
        disasters = disasters.map { d ->
            if (!d.moving) return@map d
            val newAcc = d.acc + 1
            if (newAcc >= d.speed) {
                val newPos = randomDisasterStep(d.pos)
                d.copy(pos = newPos ?: d.pos, acc = 0)
            } else {
                d.copy(acc = newAcc)
            }
        }
    }

    private fun randomDisasterStep(pos: Pos): Pos? {
        val dirs = listOf(
            -1 to -1, 0 to -1, 1 to -1,
            -1 to 0,            1 to 0,
            -1 to 1,  0 to 1,  1 to 1,
        ).shuffled()
        for ((dx, dy) in dirs) {
            val nx = pos.x + dx
            val ny = pos.y + dy
            if (nx in 0 until GRID && ny in 0 until GRID) return Pos(nx, ny)
        }
        return null
    }

    fun isDestVisible(id: String): Boolean {
        if (id in visited) return true
        return turn <= (destVisibleUntil[id] ?: -1)
    }

    fun move(dir: Dir) {
        if (gameOver) return
        val nx = player.x + dir.dx
        val ny = player.y + dir.dy
        if (nx !in 0 until GRID || ny !in 0 until GRID) return
        if (Pos(nx, ny) in obstacles) {
            log("前面是施工工地，过不去。", LogKind.SYS,
                "qiánmiàn shì shīgōng gōngdì, guò bù qù.",
                "<前|まえ>は<工事現場|こうじげんば>です。<通|とお>れません。")
            return
        }
        player = Pos(nx, ny)
        stamina -= 1
        turn += 1
        updateFov()

        if (difficulty == "hard") {
            var killer = disasterKiller()
            if (killer != null) {
                if (!tryRevive(killer)) { endGameKilled(killer); return }
            }

            moveDisasters()
            checkDisasterFov()

            killer = disasterKiller()
            if (killer != null) {
                if (!tryRevive(killer)) { endGameKilled(killer); return }
            }
        }

        checkRecovery()

        if (player == destinations[currentTarget] && currentTarget !in visited) {
            completeMission()
            return
        }
        if (stamina <= 0) {
            if (!tryRevive("exhaust")) endGame()
        }
    }

    private fun tryRevive(killer: String = "exhaust"): Boolean {
        if (turn < reviveCooldownUntil) return false
        val h = landmarks["hospital"] ?: return false
        if (chebyshev(player, h) > REVIVE_RADIUS) return false

        player = h
        stamina = REVIVE_STAMINA
        reviveCooldownUntil = turn + REVIVE_COOLDOWN
        updateFov()
        if (difficulty == "hard") checkDisasterFov()

        val k = GameData.ENT[killer]
        log(
            "医院就在附近，医生及时赶到！你被送回医院，体力恢复一半。(${REVIVE_COOLDOWN} 步冷却) [死因: ${k?.cn ?: killer}]",
            LogKind.REVIVE,
            "yīyuàn jiù zài fùjìn, yīshēng jíshí gǎndào! nǐ bèi sònghuí yīyuàn, " +
                    "tǐlì huīfù yībàn. (${REVIVE_COOLDOWN} bù lěngquè)",
            "<病院|びょういん>が<近|ちか>くにあり、<医者|いしゃ>がすぐ" +
                    "<駆|か>けつけた！<病院|びょういん>に<運|はこ>ばれ、" +
                    "<体力|たいりょく>が<半分|はんぶん><回復|かいふく>した。" +
                    "(${REVIVE_COOLDOWN} cd) [<死因|しいん>：${k?.ja ?: ""}]"
        )
        return true
    }

    private fun checkRecovery() {
        for ((lmId, pos) in landmarks) {
            if (pos != player) continue
            when (lmId) {
                "restaurant" -> if (turn >= restCooldownUntil && stamina < STAMINA_MAX) {
                    val add = min(REST_RECOVER, STAMINA_MAX - stamina)
                    stamina += add
                    restCooldownUntil = turn + REST_COOLDOWN
                    log(
                        "在餐厅吃了点东西，体力 +${add}。(${REST_COOLDOWN} 步冷却)",
                        LogKind.WIN,
                        "zài cāntīng chī le diǎn dōngxi, tǐlì +${add}. (${REST_COOLDOWN} bù lěngquè)",
                        "レストランで<少|すこ>し<食|た>べた。" +
                                "<体力|たいりょく> +${add}。(${REST_COOLDOWN} cd)"
                    )
                }
                "hotel" -> if (turn >= hotelCooldownUntil && stamina < STAMINA_MAX) {
                    val add = min(HOTEL_RECOVER, STAMINA_MAX - stamina)
                    stamina += add
                    hotelCooldownUntil = turn + HOTEL_COOLDOWN
                    log(
                        "在酒店休息了一会儿，体力 +${add}。(${HOTEL_COOLDOWN} 步冷却)",
                        LogKind.WIN,
                        "zài jiǔdiàn xiūxi le yīhuìr, tǐlì +${add}. (${HOTEL_COOLDOWN} bù lěngquè)",
                        "ホテルで<少|すこ>し<休|やす>んだ。" +
                                "<体力|たいりょく> +${add}。(${HOTEL_COOLDOWN} cd)"
                    )
                }
            }
        }
    }

    private fun completeMission() {
        val id = currentTarget
        val e = GameData.ENT[id] ?: return
        visited = visited + id
        log(
            "✓ 找到了【${e.cn}】！(任务 ${missionIdx + 1}/${missionOrder.size} 完成)",
            LogKind.WIN,
            "zhǎodào le ${e.py}! (rènwu ${missionIdx + 1}/${missionOrder.size} wánchéng)",
            "【${e.ja}】を<発見|はっけん>！(ミッション ${missionIdx + 1}/${missionOrder.size} <完了|かんりょう>)"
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
                "xiūxi le yīxià, tǐlì +${gained} (dāngqián ${stamina}/${STAMINA_MAX}).",
                "<少|すこ>し<休|やす>んだ。<体力|たいりょく> +${gained} " +
                        "(<現在|げんざい> ${stamina}/${STAMINA_MAX})。"
            )
        } else {
            log(
                "体力已满，这次没有额外恢复。(${stamina}/${STAMINA_MAX})",
                LogKind.SYS,
                "tǐlì yǐ mǎn, zhè cì méiyǒu èwài huīfù. (${stamina}/${STAMINA_MAX})",
                "<体力|たいりょく>は<満|まん>タン。もう<回復|かいふく>しません。" +
                        "(${stamina}/${STAMINA_MAX})"
            )
        }

        val newE = GameData.ENT[currentTarget] ?: return
        log(
            "新目标：${newE.cn} (任务 ${missionIdx + 1}/${missionOrder.size})",
            LogKind.SYS,
            "xīn mùbiāo: ${newE.py} (rènwu ${missionIdx + 1}/${missionOrder.size})",
            "<新|あたら>しい<目標|もくひょう>：${newE.ja} " +
                    "(ミッション ${missionIdx + 1}/${missionOrder.size})"
        )
    }

    private fun winGame() {
        gameOver = true
        won = true
        log(
            "🎉 太棒了！你完成了全部 ${missionOrder.size} 个任务！",
            LogKind.WIN,
            "tài bàng le! nǐ wánchéng le quánbù ${missionOrder.size} gè rènwu!",
            "🎉 おめでとう！ミッションを<全部|ぜんぶ>クリアした！"
        )
        log("游戏胜利！按「重新开始」再来一局。", LogKind.WIN,
            "yóuxì shènglì! àn \"chóngxīn kāishǐ\" zàilái yī jú.",
            "ゲーム<勝利|しょうり>！「<最初|さいしょ>から」でまた<遊|あそ>べます。")
    }

    private fun endGame() {
        gameOver = true
        won = false
        log("体力用完了。游戏结束。", LogKind.ERR,
            "tǐlì yòng wán le. yóuxì jiéshù.",
            "<体力|たいりょく>が<尽|つ>きました。ゲームオーバー。")
        log(
            "你完成了 ${visited.size}/${missionOrder.size} 个任务。",
            LogKind.SYS,
            "nǐ wánchéng le ${visited.size}/${missionOrder.size} gè rènwu.",
            "ミッション ${visited.size}/${missionOrder.size} をクリアした。"
        )
    }

    private fun endGameKilled(killer: String) {
        gameOver = true
        won = false
        val e = GameData.ENT[killer]
        log(
            "你被【${e?.cn ?: killer}】击中了！游戏结束。",
            LogKind.DANGER,
            "nǐ bèi ${e?.py ?: killer} jīzhòng le! yóuxì jiéshù.",
            "【${e?.ja ?: killer}】に<倒|たお>された！ゲームオーバー。"
        )
        log(
            "你完成了 ${visited.size}/${missionOrder.size} 个任务。",
            LogKind.SYS,
            "nǐ wánchéng le ${visited.size}/${missionOrder.size} gè rènwu.",
            "ミッション ${visited.size}/${missionOrder.size} をクリアした。"
        )
    }

    fun ask() {
        if (gameOver) return
        val id = currentTarget
        val e = GameData.ENT[id] ?: return
        log(
            "你：请问，${e.cn}在哪里？",
            LogKind.ME,
            "nǐ: qǐngwèn, ${e.py} zài nǎlǐ?",
            "「すみません、${e.ja}はどこですか？」"
        )

        val destPos = destinations[id] ?: return
        val nearest = landmarks.minByOrNull { chebyshev(it.value, destPos) } ?: return
        val hint = makeLocalHint(destPos, nearest.value, nearest.key)
        log("当地人：「${hint.first}」", LogKind.LOCAL,
            "dāngdìrén: \"${hint.second}\"",
            "「${hint.third}」")

        if (difficulty == "hard") {
            val nearby = disasters
                .filter { chebyshev(it.pos, player) <= WARN_RADIUS }
                .sortedBy { chebyshev(it.pos, player) }
                .take(3)
            if (nearby.isNotEmpty()) {
                val partsCn = mutableListOf<String>()
                val partsPy = mutableListOf<String>()
                val partsJa = mutableListOf<String>()
                for (d in nearby) {
                    val w = makeDangerWarning(d, landmarks)
                    partsCn += w.first
                    partsPy += w.second
                    partsJa += w.third
                }
                log("当地人:小心! " + partsCn.joinToString(" "),
                    LogKind.DANGER,
                    "dāngdìrén: xiǎoxīn! " + partsPy.joinToString(" "),
                    "<気|き>をつけて！ " + partsJa.joinToString(" "))
            }
        }
    }
}