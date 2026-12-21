package com.jzjz.hungrytraveler

import android.annotation.SuppressLint
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.WindowInsetsSides
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.only
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Checkbox
import androidx.compose.material3.Slider
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.roundToInt

private val Navy = Color(0xFF2C3E50)
private val Slate = Color(0xFF34495E)
private val Paper = Color(0xFFECF0F1)
private val Grey = Color(0xFF7F8C8D)
private val Red = Color(0xFFC0392B)
private val Green = Color(0xFF27AE60)
private val Teal = Color(0xFF16A085)
private val Orange = Color(0xFFE67E22)
private val Amber = Color(0xFFF39C12)
private val Gold = Color(0xFFF1C40F)
private val Purple = Color(0xFF8E44AD)
private val Blue = Color(0xFF2980B9)
private val DarkGrey = Color(0xFF95A5A6)

private const val TITLE_ZH_PY = "饥饿的旅行者 · Jī'è de lǚxíngzhě"
private const val TITLE_JA = "<空腹|くうふく>の<旅行者|りょこうしゃ>"
private const val TITLE = "Hungry Traveler · $TITLE_ZH_PY"

@Composable
private fun RubySegment(
    text: String, reading: String?,
    fontSize: TextUnit, textColor: Color, rubyColor: Color,
) {
    val rubySize = fontSize * 0.55f
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        if (reading != null) {
            Text(reading, fontSize = rubySize, color = rubyColor,
                maxLines = 1, softWrap = false, lineHeight = rubySize)
        } else {
            Text(" ", fontSize = rubySize, color = Color.Transparent,
                maxLines = 1, softWrap = false, lineHeight = rubySize)
        }
        Text(text, fontSize = fontSize, color = textColor,
            maxLines = 1, softWrap = false)
    }
}

@Composable
private fun RubyText(
    markup: String, fontSize: TextUnit, textColor: Color,
    rubyColor: Color = Color(0xFF999999),
    modifier: Modifier = Modifier,
) {
    val segments = remember(markup) { parseRuby(markup) }
    Row(modifier, verticalAlignment = Alignment.Bottom) {
        for ((text, reading) in segments) {
            RubySegment(text, reading, fontSize, textColor, rubyColor)
        }
    }
}

@Composable
private fun LangText(
    zh: String, ja: String, size: TextUnit, color: Color,
    lang: String, bold: Boolean = false, italic: Boolean = false,
    rubyColor: Color = Color(0xFF999999),
    modifier: Modifier = Modifier,
) {
    if (lang == "ja" && ja.isNotEmpty()) {
        RubyText(ja, size, color, rubyColor, modifier)
    } else {
        Text(
            text = zh, fontSize = size, color = color,
            fontWeight = if (bold) FontWeight.Bold else FontWeight.Normal,
            fontStyle = if (italic) FontStyle.Italic else FontStyle.Normal,
            modifier = modifier,
        )
    }
}

@Composable
private fun Label(
    text: String, size: TextUnit, color: Color,
    bold: Boolean = false, italic: Boolean = false,
    modifier: Modifier = Modifier,
) {
    Text(
        text = text, fontSize = size, color = color,
        fontWeight = if (bold) FontWeight.Bold else FontWeight.Normal,
        fontStyle = if (italic) FontStyle.Italic else FontStyle.Normal,
        modifier = modifier,
    )
}

@Composable
private fun GameButton(
    color: Color, onClick: () -> Unit, modifier: Modifier = Modifier,
    content: @Composable () -> Unit,
) {
    Button(
        onClick = onClick,
        modifier = modifier,
        colors = ButtonDefaults.buttonColors(containerColor = color),
    ) { content() }
}

@Composable
fun GameScreen(vm: GameViewModel) {
    val ui = vm.ui
    Column(Modifier.fillMaxSize().background(Paper)) {
        Header(ui, vm)
        val body = Modifier
            .weight(1f)
            .fillMaxWidth()
            .windowInsetsPadding(
                WindowInsets.safeDrawing.only(
                    WindowInsetsSides.Horizontal + WindowInsetsSides.Bottom
                )
            )
        if (ui.gameOver) GameOver(ui, vm::restart, body) else Playing(ui, vm, body)
    }
    Dialogs(vm)
}

@Composable
private fun Header(ui: UiState, vm: GameViewModel) {
    val lang = ui.lang
    Column(
        Modifier.fillMaxWidth().background(Navy)
            .windowInsetsPadding(
                WindowInsets.safeDrawing.only(
                    WindowInsetsSides.Horizontal + WindowInsetsSides.Top
                )
            )
            .padding(horizontal = 12.dp, vertical = 8.dp)
    ) {
        Row(
            Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            Text(
                if (lang == "ja") "言語" else "语言 Yǔyán",
                fontSize = 11.sp, color = Paper,
                modifier = Modifier.weight(1f),
            )
            LangSwitchButton("zh", "中文", ui.lang, vm::setLanguage)
            LangSwitchButton("ja", "日本語", ui.lang, vm::setLanguage)
        }
        Spacer(Modifier.height(4.dp))

        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                val badgeZh = if (ui.lastIncome > 0)
                    "  📹 +${money(ui.lastIncome.toDouble(), "zh")}" else ""
                val badgeJa = if (ui.lastIncome > 0)
                    "  📹 +${money(ui.lastIncome.toDouble(), "ja")}" else ""
                LangText(
                    "💰 钱 Qián$badgeZh", "💰 お<金|かね>$badgeJa",
                    11.sp, Paper, lang, rubyColor = Paper,
                )
                Label(money(ui.money, lang), 24.sp, Gold, bold = true)
            }
            Column(horizontalAlignment = Alignment.End) {
                LangText(
                    "⏱ 时间 Shíjiān（分钟 fēnzhōng）",
                    "⏱ <時間|じかん>（<分|ふん>）",
                    11.sp, Paper, lang, rubyColor = Paper,
                )
                Label("${ui.time}", 24.sp, Color(0xFF2ECC71), bold = true)
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Meter(
                if (lang == "ja") "<空腹|くうふく>" else "饥饿 Jī'è",
                ui.hunger, Color(0xFFE74C3C), Color(0xFF8E1B0F),
                Modifier.weight(1f), lang,
            )
            Meter(
                if (lang == "ja") "<喉|のど>の<渇|かわ>き" else "口渴 Kǒukě",
                ui.thirst, Color(0xFF3498DB), Color(0xFF154360),
                Modifier.weight(1f), lang,
            )
        }
        val warnings = buildList {
            if (ui.hunger < 20) add(
                if (lang == "ja") "⚠ <空腹|くうふく>！" else "⚠ 饥饿 Jī'è!"
            )
            if (ui.thirst < 20) add(
                if (lang == "ja") "⚠ <喉|のど>の<渇|かわ>き！" else "⚠ 口渴 Kǒukě!"
            )
        }
        if (warnings.isNotEmpty()) {
            if (lang == "ja") {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    warnings.forEach { RubyText(it, 13.sp, Amber, rubyColor = Amber) }
                }
            } else {
                Label(warnings.joinToString("  "), 13.sp, Amber, bold = true)
            }
        }
    }
}

@Composable
private fun LangSwitchButton(
    mode: String, label: String, current: String, onClick: (String) -> Unit,
) {
    val active = current == mode
    Button(
        onClick = { onClick(mode) },
        modifier = Modifier.height(28.dp),
        contentPadding = PaddingValues(horizontal = 10.dp, vertical = 0.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = if (active) Color(0xFF1A252F) else DarkGrey,
        ),
    ) {
        Text(label, fontSize = 11.sp, fontWeight = FontWeight.Bold)
    }
}

@Composable
private fun Meter(
    title: String, value: Int, color: Color, low: Color,
    modifier: Modifier, lang: String,
) {
    Column(modifier) {
        if (lang == "ja") RubyText(title, 11.sp, Paper, rubyColor = Paper)
        else Label(title, 11.sp, Paper)
        Box(
            Modifier.fillMaxWidth().height(20.dp)
                .clip(RoundedCornerShape(4.dp)).background(Slate),
            contentAlignment = Alignment.Center,
        ) {
            Box(
                Modifier.align(Alignment.CenterStart).fillMaxHeight()
                    .fillMaxWidth(value / 100f)
                    .background(if (value > 30) color else low)
            )
            Label("$value / 100", 11.sp, Color.White, bold = true)
        }
    }
}

@Composable
private fun Playing(ui: UiState, vm: GameViewModel, modifier: Modifier) {
    val theme = THEMES.getValue(ui.themeKey)
    val lang = ui.lang
    Column(
        modifier.verticalScroll(rememberScrollState()).padding(vertical = 8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Banner(
            if (lang == "ja") "🍽  $TITLE_JA" else "🍽  $TITLE_ZH_PY",
            Slate, Paper, 13.sp, lang,
        )
        Banner(
            if (lang == "ja") "${theme.emoji}  ${theme.ja}"
            else "${theme.emoji}  ${theme.zh}  ·  ${theme.py}",
            Color(theme.color), Navy, 18.sp, lang,
        )

        SectionTitle(
            if (lang == "ja") "メニュー — 「<買|か>う」をクリックして<購入|こうにゅう>"
            else "菜单 Càidān — 点击 Diǎnjī「买 Mǎi」购买 Gòumǎi",
            lang,
        )
        key(ui.themeKey) {
            CardRow { ui.shop.forEach { key(it.key) { ShopCard(it, ui, vm) } } }
        }

        SectionTitle(
            if (lang == "ja") "あなたの<物|もの> — <未処理|みしょり>のオーダー"
            else "你的物品 Nǐ de wùpǐn — 未处理的订单 Wèi chǔlǐ de dìngdān",
            lang,
        )
        if (ui.inventory.isEmpty()) {
            EmptyNote(
                if (lang == "ja") "（<空|から>）— なにか<買|か>いましょう！"
                else "（空）Kōng — 买些东西吧！ Mǎi xiē dōngxi ba!",
                lang,
            )
        } else {
            CardRow { ui.inventory.forEach { InventoryCard(it, vm, lang) } }
        }

        SectionTitle(
            if (lang == "ja") "<調理中|ちょうりちゅう> — <毎|まい>ターン1<分|ぷん>マイナス"
            else "烹饪中 Pēngrèn zhōng — 每回合 Měi huíhé 减 jiǎn 1 分钟 fēnzhōng",
            lang,
        )
        if (ui.cooking.isEmpty()) {
            EmptyNote(
                if (lang == "ja") "（<調理中|ちょうりちゅう>のものはありません）"
                else "（没有在煮的东西）Méiyǒu zài zhǔ de dōngxi",
                lang,
            )
        } else {
            CardRow {
                ui.cooking.forEachIndexed { index, dish -> CookingCard(index, dish, vm, lang) }
            }
        }

        Actions(ui, vm, lang)
        ChatBox(ui.chat, lang)
        NumberHelper(lang)
        Help(lang)
    }
}

@Composable
private fun Banner(text: String, bg: Color, fg: Color, size: TextUnit, lang: String) {
    Box(Modifier.fillMaxWidth().background(bg).padding(15.dp)) {
        if (lang == "ja") RubyText(text, size, fg, rubyColor = fg)
        else Label(text, size, fg)
    }
}

@Composable
private fun SectionTitle(text: String, lang: String) {
    if (lang == "ja") {
        RubyText(
            text, 14.sp, Navy, rubyColor = Color(0xFF555555),
            modifier = Modifier.padding(horizontal = 20.dp, vertical = 4.dp),
        )
    } else {
        Box(Modifier.padding(horizontal = 20.dp, vertical = 4.dp)) {
            Label(text, 14.sp, Navy, bold = true)
        }
    }
}

@Composable
private fun EmptyNote(text: String, lang: String) {
    if (lang == "ja") {
        RubyText(
            text, 12.sp, Grey, rubyColor = Color(0xFFAAAAAA),
            modifier = Modifier.padding(horizontal = 30.dp, vertical = 6.dp),
        )
    } else {
        Box(Modifier.padding(horizontal = 30.dp, vertical = 6.dp)) {
            Label(text, 12.sp, Grey, italic = true)
        }
    }
}

@Composable
private fun Actions(ui: UiState, vm: GameViewModel, lang: String) {
    Column(
        Modifier.padding(horizontal = 10.dp, vertical = 4.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        ActionButton(
            if (lang == "ja") "⏳ 1<分|ぷん><待|ま>つ" else "⏳ 等 Děng 1 分钟 Fēnzhōng",
            if (lang == "ja") "-1🍽️ / -1💧 · ランダム<補充|ほじゅう>"
            else "-1🍽️ / -1💧 · 随机补货 suíjī bǔhuò",
            Orange, vm::waitShort, lang,
        )
        ActionButton(
            if (lang == "ja") "⏳ 15<分|ぷん><待|ま>つ" else "⏳ 等 Děng 15 分钟 Fēnzhōng",
            if (lang == "ja") "-15🍽️ / -15💧 · <必|かなら>ず<補充|ほじゅう>"
            else "-15🍽️ / -15💧 · 一定补货 yídìng bǔhuò",
            Amber, vm::waitLong, lang,
        )
        val free = ui.pendingFine == 0
        val fineZh = if (free) "免费 Miǎnfèi"
        else "罚款 Fákuǎn: ${money(ui.pendingFine.toDouble(), "zh")}"
        val fineJa = if (free) "<無料|むりょう>"
        else "<罰金|ばっきん>: ${money(ui.pendingFine.toDouble(), "ja")}"
        ActionButton(
            if (lang == "ja") "🚶 <移動|いどう>" else "🚶 换地方 Huàn dìfang",
            if (lang == "ja") "-5🍽️ / -5💧 · $fineJa"
            else "-5🍽️ / -5💧 · $fineZh",
            if (free) Purple else Red,
            { vm.changeLocation() }, lang,
        )
    }
}

@Composable
private fun ActionButton(
    title: String, detail: String, color: Color,
    onClick: () -> Unit, lang: String,
) {
    Box(
        Modifier.fillMaxWidth().heightIn(min = 64.dp)
            .clip(RoundedCornerShape(6.dp)).background(color)
            .clickable(onClick = onClick)
            .padding(horizontal = 14.dp, vertical = 10.dp),
        contentAlignment = Alignment.Center,
    ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            if (lang == "ja") {
                RubyText(title, 14.sp, Color.White, rubyColor = Color.White.copy(alpha = 0.85f))
                RubyText(detail, 12.sp, Color.White, rubyColor = Color.White.copy(alpha = 0.85f))
            } else {
                Text(title, fontSize = 14.sp, fontWeight = FontWeight.Bold,
                    color = Color.White, textAlign = TextAlign.Center)
                Text(detail, fontSize = 12.sp, color = Color.White,
                    textAlign = TextAlign.Center)
            }
        }
    }
}

@Composable
private fun CardRow(content: @Composable () -> Unit) {
    Row(
        Modifier.horizontalScroll(rememberScrollState())
            .height(IntrinsicSize.Max).padding(horizontal = 10.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) { content() }
}

@Composable
private fun FoodCard(
    key: String, lang: String,
    background: Color = Color.White,
    bottom: @Composable ColumnScope.() -> Unit,
    details: @Composable ColumnScope.() -> Unit,
) {
    val item = ITEMS.getValue(key)
    Column(
        Modifier.width(172.dp).fillMaxHeight()
            .background(background, RoundedCornerShape(8.dp))
            .border(1.dp, Color(0xFFBDC3C7), RoundedCornerShape(8.dp))
            .padding(8.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        FoodPicture(key)
        if (lang == "ja") {
            RubyText(item.ja, 18.sp, Navy,
                modifier = Modifier.padding(vertical = 2.dp))
        } else {
            SelectionContainer {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Label(item.zh, 18.sp, Navy, bold = true)
                    Label(item.py, 13.sp, Grey, italic = true)
                }
            }
        }
        details()
        Spacer(Modifier.weight(1f))
        bottom()
    }
}

@SuppressLint("DiscouragedApi")
@Composable
private fun FoodPicture(key: String) {
    val context = LocalContext.current
    val picture = remember(key) {
        context.resources.getIdentifier(key, "drawable", context.packageName)
    }
    if (picture != 0) {
        Image(painterResource(picture), contentDescription = null,
            modifier = Modifier.size(64.dp))
    } else {
        Text(ITEMS.getValue(key).emoji, fontSize = 38.sp)
    }
}

@Composable
private fun ShopCard(entry: ShopEntry, ui: UiState, vm: GameViewModel) {
    val lang = ui.lang
    val item = ITEMS.getValue(entry.key)
    val mala = entry.key in ui.mala
    val qty = ui.qty[entry.key] ?: 1
    FoodCard(
        key = entry.key, lang = lang,
        bottom = {
            Row(verticalAlignment = Alignment.CenterVertically) {
                if (lang == "ja") RubyText("<数量|すうりょう>", 12.sp, Grey)
                else Label("数量\nShùliàng ", 12.sp, Grey)
                Stepper(qty, 1..6) { vm.setQty(entry.key, it) }
            }
            if (entry.stock > 0) {
                if (lang == "ja") RubyText("<在庫|ざいこ>: ${entry.stock}", 12.sp, Green)
                else Label("库存 Kùcún: ${entry.stock}", 12.sp, Green)
                GameButton(Green, { vm.buy(entry.key) }, Modifier.fillMaxWidth()) {
                    if (lang == "ja") RubyText("<買|か>う", 14.sp, Color.White, rubyColor = Color.White)
                    else Text("买 Mǎi", fontWeight = FontWeight.Bold)
                }
            } else {
                if (lang == "ja") RubyText("<品切|しなぎ>れ", 12.sp, Red)
                else Label("缺货 Quēhuò", 12.sp, Red, bold = true)
                Button(onClick = {}, enabled = false, modifier = Modifier.fillMaxWidth()) {
                    if (lang == "ja") Text("品切れ", fontSize = 12.sp)
                    else Text("缺货 Quēhuò", fontSize = 12.sp)
                }
            }
        },
    ) {
        if (item.prep > 0) {
            if (lang == "ja") RubyText("🔥 <必要|ひつよう> ${item.prep} ターン", 11.sp, Red)
            else Label("🔥 需 Xū ${item.prep} 回合 Huíhé", 11.sp, Red, bold = true)
        }
        Label(money(entry.price + if (mala) MALA_PRICE else 0.0, lang), 16.sp, Red, bold = true)
        if (entry.key in MALA_ITEMS) {
            Row(
                Modifier.clickable { vm.toggleMala(entry.key) },
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Checkbox(checked = mala, onCheckedChange = null)
                if (lang == "ja")
                    RubyText(" 🌶️ <唐辛子|とうがらし> +${money(MALA_PRICE, "ja")}", 12.sp, Red)
                else
                    Label(" 🌶️ 麻辣 Málà +2¥", 12.sp, Red, bold = true)
            }
        }
    }
}

@Composable
private fun InventoryCard(stack: Stack, vm: GameViewModel, lang: String) {
    val item = ITEMS.getValue(stack.key)
    FoodCard(
        key = stack.key, lang = lang,
        bottom = {
            val foodText = if (lang == "ja") "<食|た>べる" else "吃 Chī"
            val drinkText = if (lang == "ja") "<飲|の>む" else "喝 Hē"
            GameButton(Teal, { vm.eatInventory(stack.key, stack.mala) }, Modifier.fillMaxWidth()) {
                if (lang == "ja") RubyText(if (item.isFood) foodText else drinkText, 14.sp, Color.White)
                else Text(if (item.isFood) foodText else drinkText, fontWeight = FontWeight.Bold)
            }
        },
    ) {
        if (stack.mala) {
            if (lang == "ja") RubyText("🌶️ <唐辛子|とうがらし>", 12.sp, Red)
            else Label("🌶️ 麻辣 Málà", 12.sp, Red, bold = true)
        }
        if (stack.count > 1) Label("×${stack.count}", 14.sp, Red, bold = true)
        val gain = item.hunger + if (stack.mala) MALA_BONUS_HUNGER else 0
        Label("+$gain🍽️  +${item.thirst}💧", 12.sp, Teal, bold = true)
    }
}

@Composable
private fun CookingCard(index: Int, dish: Cooking, vm: GameViewModel, lang: String) {
    val item = ITEMS.getValue(dish.key)
    val ready = dish.remaining <= 0
    FoodCard(
        key = dish.key, lang = lang,
        background = if (ready) Color(0xFFFFFBE6) else Color.White,
        bottom = {
            if (ready) {
                val foodText = if (lang == "ja") "<食|た>べる" else "吃 Chī"
                val drinkText = if (lang == "ja") "<飲|の>む" else "喝 Hē"
                GameButton(Teal, { vm.eatCooking(index) }, Modifier.fillMaxWidth()) {
                    if (lang == "ja") RubyText(if (item.isFood) foodText else drinkText, 14.sp, Color.White)
                    else Text(if (item.isFood) foodText else drinkText, fontWeight = FontWeight.Bold)
                }
            } else {
                Button(onClick = {}, enabled = false, modifier = Modifier.fillMaxWidth()) {
                    if (lang == "ja") Text("調理中", fontSize = 12.sp)
                    else Text("⏳ 烹饪中 Pēngrèn zhōng", fontSize = 12.sp)
                }
            }
        },
    ) {
        if (dish.mala) {
            if (lang == "ja") RubyText("🌶️ <唐辛子|とうがらし>", 12.sp, Red)
            else Label("🌶️ 麻辣 Málà", 12.sp, Red, bold = true)
        }
        val gain = item.hunger + if (dish.mala) MALA_BONUS_HUNGER else 0
        Label("+$gain🍽️  +${item.thirst}💧", 12.sp, Teal, bold = true)
        if (ready) {
            if (lang == "ja") RubyText("✅ <準備完了|じゅんびかんりょう>", 12.sp, Green)
            else Label("✅ 准备好了\nZhǔnbèi hǎo le", 12.sp, Green, bold = true)
        } else {
            if (lang == "ja") RubyText("⏳ あと ${dish.remaining} ターン", 12.sp, Orange)
            else Label("⏳ 还需 Hái xū ${dish.remaining} 回合 Huíhé", 12.sp, Orange, bold = true)
        }
    }
}

@Composable
private fun Stepper(value: Int, range: IntRange, onChange: (Int) -> Unit) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        StepKey("−", value > range.first) { onChange(value - 1) }
        Text(
            "$value", Modifier.width(44.dp), color = Navy,
            fontSize = 16.sp, fontWeight = FontWeight.Bold,
            textAlign = TextAlign.Center,
        )
        StepKey("+", value < range.last) { onChange(value + 1) }
    }
}

@Composable
private fun StepKey(label: String, enabled: Boolean, onClick: () -> Unit) {
    Button(
        onClick = onClick, enabled = enabled,
        modifier = Modifier.size(32.dp),
        contentPadding = PaddingValues(0.dp),
        colors = ButtonDefaults.buttonColors(containerColor = Navy),
    ) {
        Text(label, color = Color.White, fontSize = 16.sp, fontWeight = FontWeight.Bold)
    }
}

@Composable
private fun ChatBox(chat: List<ChatLine>, lang: String) {
    Box(
        Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 4.dp)
            .background(Color.White, RoundedCornerShape(6.dp))
            .border(1.dp, Color(0xFFBDC3C7), RoundedCornerShape(6.dp))
            .padding(10.dp),
    ) {
        Column(Modifier.fillMaxWidth()) {
            if (lang == "ja")
                RubyText("チャット — <客|きゃく> / あなた / <大将|たいしょう>", 13.sp, Navy)
            else Label("聊天 Liáotiān — 顾客 Gùkè / 你 Nǐ / 老板 Lǎobǎn", 13.sp, Navy, bold = true)
            Spacer(Modifier.height(6.dp))
            Column(
                Modifier.fillMaxWidth().heightIn(max = 180.dp)
                    .background(Color(0xFFF9F9F9), RoundedCornerShape(4.dp))
                    .padding(8.dp).verticalScroll(rememberScrollState()),
            ) {
                if (chat.isEmpty()) {
                    Text(
                        if (lang == "ja") "（<会話|かいわ>なし）" else "（暂无对话）Zàn wú duìhuà",
                        fontSize = 11.sp, color = Grey, fontStyle = FontStyle.Italic,
                    )
                } else {
                    for (line in chat) {
                        val color = when {
                            "顾客" in line.speaker -> Red
                            "收入" in line.speaker -> Color(0xFFD68910)
                            "你" in line.speaker -> Blue
                            else -> Green
                        }
                        if (lang == "ja") {
                            Column(Modifier.padding(vertical = 2.dp)) {
                                Text("${line.speakerJa}:", fontSize = 11.sp, color = color,
                                    fontWeight = FontWeight.Bold)
                                RubyText(line.ja, 11.sp, Navy)
                            }
                        } else {
                            Column(Modifier.padding(vertical = 2.dp)) {
                                Row {
                                    Text("${line.speaker}: ", fontSize = 11.sp, color = color,
                                        fontWeight = FontWeight.Bold)
                                    Text(line.zh, fontSize = 11.sp, color = Navy)
                                }
                                Text(line.py, fontSize = 10.sp, color = Grey,
                                    fontStyle = FontStyle.Italic)
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun NumberHelper(lang: String) {
    var num by rememberSaveable { mutableIntStateOf(0) }
    val reading = if (lang == "ja") numToJa(num) else numToZhPy(num).py
    val kanji = numToZhPy(num).zh

    Column(
        Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 4.dp)
            .background(Color.White, RoundedCornerShape(8.dp))
            .border(1.dp, Color(0xFFBDC3C7), RoundedCornerShape(8.dp))
            .padding(15.dp),
    ) {
        if (lang == "ja") RubyText("<数字|すうじ> (0-1000)", 14.sp, Navy)
        else Label("数字 Shùzì (0-1000)", 14.sp, Navy, bold = true)

        Spacer(Modifier.height(10.dp))

        Slider(
            value = num.toFloat(),
            onValueChange = { num = it.roundToInt() },
            valueRange = 0f..1000f,
        )

        Spacer(Modifier.height(8.dp))

        Row(verticalAlignment = Alignment.CenterVertically) {
            Label("$num", 20.sp, Red, bold = true)
            Label(" ($reading)", 14.sp, Grey, italic = true)
            Label("  ·  ", 20.sp, Grey)
            Label(kanji, 20.sp, Navy, bold = true)
        }
    }
}

@Composable
private fun Help(lang: String) {
    val hints = listOf(
        Triple(
            "每回合：饥饿 −1，口渴 −1，时间 +1 分钟。",
            "Měi huíhé: jī'è −1, kǒukě −1, shíjiān +1 fēnzhōng.",
            "<毎|まい>ターン：<空腹|くうふく> −1、<喉|のど>の<渇|かわ>き −1、<時間|じかん> +1<分|ぷん>。",
        ),
        Triple(
            "需要准备的食物会进入「烹饪中」，倒数到 0 才能吃。",
            "Xūyào zhǔnbèi de shíwù huì jìnrù “pēngrèn zhōng”, dàoshǔ dào líng cái néng chī.",
            "<準備|じゅんび>が<必要|ひつよう>な<食|た>べ<物|もの>は「<調理中|ちょうりちゅう>」になり、カウントが0になれば<食|た>べられます。",
        ),
        Triple(
            "麻辣 +2¥，饥饿 +5。",
            "Málà +2¥, jī'è +5.",
            "<唐辛子|とうがらし> +${money(MALA_PRICE, "ja")}、<空腹|くうふく> +5。",
        ),
        Triple(
            "其他顾客每回合会买走一些商品。",
            "Qítā gùkè měi huíhé huì mǎi zǒu yīxiē shāngpǐn.",
            "<他|ほか>の<客|きゃく>は<毎|まい>ターン<商品|しょうひん>を<買|か>っていきます。",
        ),
        Triple(
            "每存活 60 分钟，美食视频收入 📹 40~70¥。",
            "Měi cúnhuó 60 fēnzhōng, měishí shìpín shōurù 40~70 yuán.",
            "<60分|ろくじゅっぷん><生存|せいぞん>するごとに、グルメ<動画|どうが>の<収入|しゅうにゅう> 📹 ${money(INCOME_MIN.toDouble(), "ja")}~${money(INCOME_MAX.toDouble(), "ja")}。",
        ),
        Triple(
            "饥饿或口渴到 0，游戏结束。",
            "Jī'è huò kǒukě dào líng, yóuxì jiéshù.",
            "<空腹|くうふく>または<喉|のど>の<渇|か>きが0になるとゲームオーバー。",
        ),
    )
    Column(Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 8.dp)) {
        for ((zh, py, ja) in hints) {
            if (lang == "ja") {
                RubyText(ja, 12.sp, Navy, rubyColor = Color(0xFF999999),
                    modifier = Modifier.padding(vertical = 2.dp))
            } else {
                Label(zh, 12.sp, Navy)
                Label(py, 10.sp, Grey, italic = true)
            }
        }
    }
}

@Composable
private fun GameOver(ui: UiState, onRestart: () -> Unit, modifier: Modifier) {
    val lang = ui.lang
    Column(
        modifier.verticalScroll(rememberScrollState()).padding(60.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        if (lang == "ja") RubyText("Hungry Traveler · $TITLE_JA", 16.sp, Slate)
        else Label(TITLE, 16.sp, Slate, bold = true)

        Spacer(Modifier.height(20.dp))

        if (lang == "ja") RubyText("ゲームオーバー · GAME OVER", 34.sp, Red)
        else Label("游戏结束 Yóuxì jiéshù · GAME OVER", 34.sp, Red, bold = true)

        Spacer(Modifier.height(20.dp))

        if (ui.starved) {
            if (lang == "ja") RubyText("<空腹|くうふく>で<倒|たお>れた。", 18.sp, Navy)
            else Label("你因饥饿倒下了。 Nǐ yīn jī'è dǎoxià le.", 18.sp, Navy)
        } else {
            if (lang == "ja") RubyText("<喉|のど>の<渇|かわ>きで<倒|たお>れた。", 18.sp, Navy)
            else Label("你因口渴倒下了。 Nǐ yīn kǒukě dǎoxià le.", 18.sp, Navy)
        }

        Spacer(Modifier.height(12.dp))

        if (lang == "ja")
            RubyText("<生存時間|せいぞんじかん>: ${ui.time} <分|ぷん>", 14.sp, Navy)
        else Label("存活时间 Cúnhuó shíjiān · Time Survived: ${ui.time} 分钟 fēnzhōng",
            14.sp, Navy, bold = true)

        Spacer(Modifier.height(6.dp))

        if (lang == "ja")
            RubyText("<残|のこ>り<金|かね>: ${money(ui.money, "ja")}", 14.sp, Teal)
        else Label("剩余金钱 Shèngyú jīnqián · Money Left: ${money(ui.money, "zh")}",
            14.sp, Teal, bold = true)

        Spacer(Modifier.height(30.dp))

        GameButton(Green, onRestart, Modifier.fillMaxWidth()) {
            if (lang == "ja") RubyText("<最初|さいしょ>から · Restart", 14.sp, Color.White)
            else Text("重新开始 Chóngxīn kāishǐ · Restart", fontWeight = FontWeight.Bold)
        }
    }
}

@Composable
private fun Dialogs(vm: GameViewModel) {
    val dlg = vm.dialog ?: return
    val cancelText = dlg.cancelLabel
    if (cancelText != null) {
        AlertDialog(
            onDismissRequest = { vm.dismissDialog() },
            title = { Text(dlg.title) },
            text = { Text(dlg.message) },
            confirmButton = {
                TextButton(onClick = { vm.confirmDialog() }) { Text(dlg.confirmLabel) }
            },
            dismissButton = {
                TextButton(onClick = { vm.dismissDialog() }) { Text(cancelText) }
            },
        )
    } else {
        AlertDialog(
            onDismissRequest = { vm.dismissDialog() },
            title = { Text(dlg.title) },
            text = { Text(dlg.message) },
            confirmButton = {
                TextButton(onClick = { vm.confirmDialog() }) { Text(dlg.confirmLabel) }
            },
        )
    }
}