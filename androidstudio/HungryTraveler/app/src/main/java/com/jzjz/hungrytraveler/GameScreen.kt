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
import androidx.compose.runtime.LaunchedEffect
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
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.withStyle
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

private const val TITLE_ZH_PY = "饥饿的旅行者 · Jī'è de lǚxíngzhě"
// English is kept for the game over screen only.
private const val TITLE = "Hungry Traveler · $TITLE_ZH_PY"

@Composable
fun GameScreen(vm: GameViewModel) {
    val ui = vm.ui
    Column(Modifier.fillMaxSize().background(Paper)) {
        Header(ui)
        val body = Modifier
            .weight(1f)
            .fillMaxWidth()
            .windowInsetsPadding(
                WindowInsets.safeDrawing.only(WindowInsetsSides.Horizontal + WindowInsetsSides.Bottom)
            )
        if (ui.gameOver) GameOver(ui, vm::restart, body) else Playing(ui, vm, body)
    }
    Dialogs(vm)
}

@Composable
private fun Header(ui: UiState) {
    Column(
        Modifier
            .fillMaxWidth()
            .background(Navy)
            .windowInsetsPadding(
                WindowInsets.safeDrawing.only(WindowInsetsSides.Horizontal + WindowInsetsSides.Top)
            )
            .padding(horizontal = 12.dp, vertical = 8.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                val badge = if (ui.lastIncome > 0) "  📹 +${ui.lastIncome}¥" else ""
                Label("💰 钱 Qián$badge", 11.sp, Paper)
                Label(yuan(ui.money), 24.sp, Gold, bold = true)
            }
            Column(horizontalAlignment = Alignment.End) {
                Label("⏱ 时间 Shíjiān（分钟 fēnzhōng）", 11.sp, Paper)
                Label("${ui.time}", 24.sp, Color(0xFF2ECC71), bold = true)
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Meter("饥饿 Jī'è", ui.hunger, Color(0xFFE74C3C), Color(0xFF8E1B0F), Modifier.weight(1f))
            Meter("口渴 Kǒukě", ui.thirst, Color(0xFF3498DB), Color(0xFF154360), Modifier.weight(1f))
        }
        val warnings = buildList {
            if (ui.hunger < 20) add("⚠ 饥饿 Jī'è!")
            if (ui.thirst < 20) add("⚠ 口渴 Kǒukě!")
        }
        if (warnings.isNotEmpty()) Label(warnings.joinToString("  "), 13.sp, Amber, bold = true)
    }
}

@Composable
private fun Meter(title: String, value: Int, color: Color, low: Color, modifier: Modifier) {
    Column(modifier) {
        Label(title, 11.sp, Paper)
        Box(
            Modifier.fillMaxWidth().height(20.dp).clip(RoundedCornerShape(4.dp)).background(Slate),
            contentAlignment = Alignment.Center,
        ) {
            Box(
                Modifier
                    .align(Alignment.CenterStart)
                    .fillMaxHeight()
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
    Column(
        modifier.verticalScroll(rememberScrollState()).padding(vertical = 8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Banner("🍽  $TITLE_ZH_PY", Slate, Paper, 13.sp)
        Banner("${theme.emoji}  ${theme.zh}  ·  ${theme.py}", Color(theme.color), Navy, 18.sp)

        SectionTitle("菜单 Càidān — 点击 Diǎnjī「买 Mǎi」购买 Gòumǎi")
        key(ui.themeKey) {
            CardRow {
                ui.shop.forEach { key(it.key) { ShopCard(it, ui, vm) } }
            }
        }

        SectionTitle("你的物品 Nǐ de wùpǐn — 未处理的订单 Wèi chǔlǐ de dìngdān")
        if (ui.inventory.isEmpty()) {
            EmptyNote("（空）Kōng — 买些东西吧！ Mǎi xiē dōngxi ba!")
        } else {
            CardRow { ui.inventory.forEach { InventoryCard(it, vm) } }
        }

        SectionTitle("烹饪中 Pēngrèn zhōng — 每回合 Měi huíhé 减 jiǎn 1 分钟 fēnzhōng")
        if (ui.cooking.isEmpty()) {
            EmptyNote("（没有在煮的东西）Méiyǒu zài zhǔ de dōngxi")
        } else {
            CardRow {
                ui.cooking.forEachIndexed { index, dish -> CookingCard(index, dish, vm) }
            }
        }

        Actions(ui, vm)
        ChatBox(ui.chat)
        NumberHelper()
        Help()
    }
}

/** Full-width stacked buttons, so they are all the same size. */
@Composable
private fun Actions(ui: UiState, vm: GameViewModel) {
    Column(
        Modifier.padding(horizontal = 10.dp, vertical = 4.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        ActionButton(
            "⏳ 等 Děng 1 分钟 Fēnzhōng",
            "-1🍽️ / -1💧 · 随机补货 suíjī bǔhuò",
            Orange,
            vm::waitShort,
        )
        ActionButton(
            "⏳ 等 Děng 15 分钟 Fēnzhōng",
            "-15🍽️ / -15💧 · 一定补货 yídìng bǔhuò",
            Amber,
            vm::waitLong,
        )
        val free = ui.pendingFine == 0
        ActionButton(
            "🚶 换地方 Huàn dìfang",
            "-5🍽️ / -5💧 · " +
                    if (free) "免费 Miǎnfèi" else "罚款 Fákuǎn: ${ui.pendingFine}¥",
            if (free) Purple else Red,
        ) { vm.changeLocation() }
    }
}

@Composable
private fun ActionButton(title: String, detail: String, color: Color, onClick: () -> Unit) {
    GameButton(color, onClick, Modifier.fillMaxWidth().heightIn(min = 64.dp)) {
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text(title, fontSize = 14.sp, fontWeight = FontWeight.Bold, textAlign = TextAlign.Center)
            Text(detail, fontSize = 12.sp, textAlign = TextAlign.Center)
        }
    }
}

/** A sideways-scrolling row where every card is as tall as the tallest one. */
@Composable
private fun CardRow(content: @Composable () -> Unit) {
    Row(
        Modifier
            .horizontalScroll(rememberScrollState())
            .height(IntrinsicSize.Max)
            .padding(horizontal = 10.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) { content() }
}

@Composable
private fun FoodCard(
    key: String,
    background: Color = Color.White,
    bottom: @Composable ColumnScope.() -> Unit,
    details: @Composable ColumnScope.() -> Unit,
) {
    val item = ITEMS.getValue(key)
    Column(
        Modifier
            .width(172.dp)
            .fillMaxHeight()
            .background(background, RoundedCornerShape(8.dp))
            .border(1.dp, Color(0xFFBDC3C7), RoundedCornerShape(8.dp))
            .padding(8.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        FoodPicture(key)
        SelectionContainer {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Label(item.zh, 18.sp, Navy, bold = true)
                Label(item.py, 13.sp, Grey, italic = true)
            }
        }
        details()
        Spacer(Modifier.weight(1f)) // pins the controls to the bottom
        bottom()
    }
}

/** Optional picture: res/drawable/<key>.png (or .jpg, .webp, .xml), otherwise the emoji. */
@SuppressLint("DiscouragedApi") // looked up by name so that every picture is optional
@Composable
private fun FoodPicture(key: String) {
    val context = LocalContext.current
    val picture = remember(key) {
        context.resources.getIdentifier(key, "drawable", context.packageName)
    }
    if (picture != 0) {
        Image(painterResource(picture), contentDescription = null, modifier = Modifier.size(64.dp))
    } else {
        Text(ITEMS.getValue(key).emoji, fontSize = 38.sp)
    }
}

@Composable
private fun ShopCard(entry: ShopEntry, ui: UiState, vm: GameViewModel) {
    val item = ITEMS.getValue(entry.key)
    val mala = entry.key in ui.mala
    val qty = ui.qty[entry.key] ?: 1
    FoodCard(
        key = entry.key,
        bottom = {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Label("数量\nShùliàng ", 12.sp, Grey)
                Stepper(qty, 1..6) { vm.setQty(entry.key, it) }
            }
            if (entry.stock > 0) {
                Label("库存 Kùcún: ${entry.stock}", 12.sp, Green)
                GameButton(Green, { vm.buy(entry.key) }, Modifier.fillMaxWidth()) {
                    Text("买 Mǎi", fontWeight = FontWeight.Bold)
                }
            } else {
                Label("缺货 Quēhuò", 12.sp, Red, bold = true)
                Button(onClick = {}, enabled = false, modifier = Modifier.fillMaxWidth()) {
                    Text("缺货 Quēhuò", fontSize = 12.sp)
                }
            }
        },
    ) {
        if (item.prep > 0) Label("🔥 需 Xū ${item.prep} 回合 Huíhé", 11.sp, Red, bold = true)
        Label(yuan(entry.price + if (mala) MALA_PRICE else 0.0), 16.sp, Red, bold = true)
        if (entry.key in MALA_ITEMS) {
            Row(
                Modifier.clickable { vm.toggleMala(entry.key) },
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Checkbox(checked = mala, onCheckedChange = null)
                Label(" 🌶️ 麻辣 Málà +2¥", 12.sp, Red, bold = true)
            }
        }
    }
}

@Composable
private fun InventoryCard(stack: Stack, vm: GameViewModel) {
    val item = ITEMS.getValue(stack.key)
    FoodCard(
        key = stack.key,
        bottom = {
            GameButton(Teal, { vm.eatInventory(stack.key, stack.mala) }, Modifier.fillMaxWidth()) {
                Text(if (item.isFood) "吃 Chī" else "喝 Hē", fontWeight = FontWeight.Bold)
            }
        },
    ) {
        if (stack.mala) Label("🌶️ 麻辣 Málà", 12.sp, Red, bold = true)
        if (stack.count > 1) Label("×${stack.count}", 14.sp, Red, bold = true)
        val gain = item.hunger + if (stack.mala) MALA_BONUS_HUNGER else 0
        Label("+$gain🍽️  +${item.thirst}💧", 12.sp, Teal, bold = true)
    }
}

@Composable
private fun CookingCard(index: Int, dish: Cooking, vm: GameViewModel) {
    val item = ITEMS.getValue(dish.key)
    val ready = dish.remaining <= 0
    FoodCard(
        key = dish.key,
        background = if (ready) Color(0xFFFFFBE6) else Color.White,
        bottom = {
            if (ready) {
                GameButton(Teal, { vm.eatCooking(index) }, Modifier.fillMaxWidth()) {
                    Text(if (item.isFood) "吃 Chī" else "喝 Hē", fontWeight = FontWeight.Bold)
                }
            } else {
                Button(onClick = {}, enabled = false, modifier = Modifier.fillMaxWidth()) {
                    Text("⏳ 烹饪中 Pēngrèn zhōng", fontSize = 12.sp)
                }
            }
        },
    ) {
        if (dish.mala) Label("🌶️ 麻辣 Málà", 12.sp, Red, bold = true)
        val gain = item.hunger + if (dish.mala) MALA_BONUS_HUNGER else 0
        Label("+$gain🍽️  +${item.thirst}💧", 12.sp, Teal, bold = true)
        if (ready) {
            Label("✅ 准备好了\nZhǔnbèi hǎo le", 12.sp, Green, bold = true)
        } else {
            Label("⏳ 还需 Hái xū ${dish.remaining} 回合 Huíhé", 12.sp, Orange, bold = true)
        }
    }
}

@Composable
private fun Stepper(value: Int, range: IntRange, onChange: (Int) -> Unit) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        StepKey("−", value > range.first) { onChange(value - 1) }
        Text(
            "$value",
            Modifier.width(44.dp),
            color = Navy,
            fontSize = 16.sp,
            fontWeight = FontWeight.Bold,
            textAlign = TextAlign.Center,
        )
        StepKey("+", value < range.last) { onChange(value + 1) }
    }
}

@Composable
private fun StepKey(symbol: String, enabled: Boolean, onClick: () -> Unit) {
    Box(
        Modifier
            .size(36.dp)
            .clip(RoundedCornerShape(6.dp))
            .background(if (enabled) Paper else Color(0xFFF7F9F9))
            .clickable(enabled = enabled, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Text(symbol, color = if (enabled) Navy else Color(0xFFBDC3C7), fontSize = 20.sp)
    }
}

@Composable
private fun GameButton(
    color: Color,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    content: @Composable () -> Unit,
) {
    Button(
        onClick = onClick,
        modifier = modifier,
        shape = RoundedCornerShape(8.dp),
        colors = ButtonDefaults.buttonColors(containerColor = color, contentColor = Color.White),
        contentPadding = PaddingValues(horizontal = 8.dp, vertical = 6.dp),
    ) { content() }
}

@Composable
private fun Label(
    text: String,
    size: TextUnit,
    color: Color,
    bold: Boolean = false,
    italic: Boolean = false,
) {
    Text(
        text,
        color = color,
        fontSize = size,
        fontWeight = if (bold) FontWeight.Bold else FontWeight.Normal,
        fontStyle = if (italic) FontStyle.Italic else FontStyle.Normal,
        textAlign = TextAlign.Center,
    )
}

@Composable
private fun Banner(text: String, background: Color, color: Color, size: TextUnit) {
    SelectionContainer {
        Text(
            text,
            Modifier.fillMaxWidth().padding(horizontal = 10.dp).background(background).padding(10.dp),
            color = color,
            fontSize = size,
            fontWeight = FontWeight.Bold,
        )
    }
}

@Composable
private fun SectionTitle(text: String) {
    Text(text, Modifier.padding(horizontal = 14.dp), color = Navy, fontSize = 14.sp, fontWeight = FontWeight.Bold)
}

@Composable
private fun EmptyNote(text: String) {
    Text(
        text,
        Modifier.padding(horizontal = 14.dp),
        color = Color(0xFF95A5A6),
        fontSize = 13.sp,
        fontStyle = FontStyle.Italic,
    )
}

@Composable
private fun Help() {
    val rules = listOf(
        Phrase(
            "每回合：饥饿 −1，口渴 −1，时间 +1 分钟。",
            "Měi huíhé: jī'è −1, kǒukě −1, shíjiān +1 fēnzhōng.",
        ),
        Phrase(
            "需要准备的食物会进入「烹饪中」，倒数到 0 才能吃。",
            "Xūyào zhǔnbèi de shíwù huì jìnrù “pēngrèn zhōng”, dàoshǔ dào líng cái néng chī.",
        ),
        Phrase("麻辣 +2¥，饥饿 +5。", "Málà +2¥, jī'è +5."),
        Phrase("其他顾客每回合会买走一些商品。", "Qítā gùkè měi huíhé huì mǎi zǒu yīxiē shāngpǐn."),
        Phrase(
            "每存活 $PAYOUT_EVERY 分钟，美食视频收入 📹 $INCOME_MIN~$INCOME_MAX¥。",
            "Měi cúnhuó $PAYOUT_EVERY fēnzhōng, měishí shìpín shōurù $INCOME_MIN~$INCOME_MAX yuán.",
        ),
        Phrase("饥饿或口渴到 0，游戏结束。", "Jī'è huò kǒukě dào líng, yóuxì jiéshù."),
    )
    Panel("提示 Tíshì") {
        rules.forEach { rule ->
            Column {
                Text(rule.zh, color = Navy, fontSize = 13.sp)
                Text(rule.py, color = Grey, fontSize = 12.sp, fontStyle = FontStyle.Italic)
            }
        }
    }
}

@Composable
private fun Panel(title: String, content: @Composable ColumnScope.() -> Unit) {
    Column(
        Modifier
            .fillMaxWidth()
            .padding(horizontal = 10.dp)
            .background(Color.White, RoundedCornerShape(8.dp))
            .border(1.dp, Color(0xFFBDC3C7), RoundedCornerShape(8.dp))
            .padding(12.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Text(title, color = Navy, fontSize = 14.sp, fontWeight = FontWeight.Bold)
        content()
    }
}

@Composable
private fun ChatBox(lines: List<ChatLine>) {
    val scroll = rememberScrollState()
    LaunchedEffect(scroll.maxValue) { scroll.scrollTo(scroll.maxValue) }
    Panel("聊天 Liáotiān — 顾客 Gùkè / 你 Nǐ / 老板 Lǎobǎn") {
        SelectionContainer {
            Column(
                Modifier.fillMaxWidth().height(200.dp).verticalScroll(scroll),
                verticalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                lines.forEach { line ->
                    val speakerColor = when {
                        "顾客" in line.speaker -> Red
                        "收入" in line.speaker -> Color(0xFFD68910)
                        "你" in line.speaker -> Blue
                        else -> Green
                    }
                    Text(
                        buildAnnotatedString {
                            withStyle(SpanStyle(color = speakerColor, fontWeight = FontWeight.Bold)) {
                                append("${line.speaker}: ")
                            }
                            withStyle(SpanStyle(color = Navy)) { append(line.zh + "\n") }
                            withStyle(SpanStyle(color = Grey, fontStyle = FontStyle.Italic)) {
                                append(line.py)
                            }
                        },
                        fontSize = 13.sp,
                    )
                }
            }
        }
    }
}

@Composable
private fun NumberHelper() {
    var number by rememberSaveable { mutableIntStateOf(0) }
    val zhPy = numToZhPy(number)
    Panel("数字 Shùzì (0-1000)") {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Stepper(number, 0..1000) { number = it }
            Spacer(Modifier.width(12.dp))
            SelectionContainer {
                Column {
                    Text("$number(${zhPy.py})", color = Red, fontSize = 20.sp, fontWeight = FontWeight.Bold)
                    Text(zhPy.zh, color = Navy, fontSize = 22.sp, fontWeight = FontWeight.Bold)
                }
            }
        }
        Slider(
            value = number.toFloat(),
            onValueChange = { number = it.roundToInt() },
            valueRange = 0f..1000f,
        )
        // The slider is coarse over 1000 numbers, so these jump by exact amounts.
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            listOf(-100, -10, 10, 100).forEach { step ->
                GameButton(
                    Slate,
                    { number = (number + step).coerceIn(0, 1000) },
                    Modifier.weight(1f),
                ) { Text(if (step > 0) "+$step" else "$step") }
            }
        }
    }
}

@Composable
private fun GameOver(ui: UiState, onRestart: () -> Unit, modifier: Modifier) {
    val zh = if (ui.starved) "饥饿" else "口渴"
    val py = if (ui.starved) "jī'è" else "kǒukě"
    val en = if (ui.starved) "hunger" else "thirst"
    Column(
        modifier.verticalScroll(rememberScrollState()).padding(24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        Label(TITLE, 14.sp, Slate, bold = true)
        Label("游戏结束\nYóuxì jiéshù\nGAME OVER", 28.sp, Red, bold = true)
        Label("你因${zh}倒下了。\nNǐ yīn $py dǎoxià le.", 18.sp, Navy)
        Label("You collapsed from $en.", 14.sp, Grey)
        Label("存活时间 Cúnhuó shíjiān · Time Survived\n${ui.time} 分钟 fēnzhōng", 15.sp, Navy, bold = true)
        Label("剩余金钱 Shèngyú jīnqián · Money Left\n${yuan(ui.money)}", 15.sp, Teal, bold = true)
        GameButton(Green, onRestart) {
            Text("重新开始 Chóngxīn kāishǐ · Restart", fontSize = 15.sp, fontWeight = FontWeight.Bold)
        }
    }
}

@Composable
private fun Dialogs(vm: GameViewModel) {
    when (val dialog = vm.dialog) {
        null -> Unit
        is GameDialog.Message -> AlertDialog(
            onDismissRequest = vm::dismissDialog,
            title = { Text(dialog.title) },
            text = { Text(dialog.text) },
            confirmButton = { TextButton(onClick = vm::dismissDialog) { Text("好的 Hǎo de") } },
        )
        is GameDialog.ConfirmLeave -> AlertDialog(
            onDismissRequest = vm::dismissDialog,
            title = { Text("换地方 Huàn dìfang") },
            text = {
                Text(
                    "你有未处理的订单。罚款 ${dialog.fine}¥。离开吗？\n" +
                            "Nǐ yǒu wèi chǔlǐ de dìngdān. Fákuǎn ${dialog.fine} yuán. Líkāi ma?"
                )
            },
            confirmButton = {
                TextButton(onClick = { vm.changeLocation(confirmed = true) }) { Text("离开 Líkāi") }
            },
            dismissButton = { TextButton(onClick = vm::dismissDialog) { Text("取消 Qǔxiāo") } },
        )
    }
}