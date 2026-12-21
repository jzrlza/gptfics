package com.jzjz.losttraveler

import android.graphics.BitmapFactory
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.drawIntoCanvas
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.min

@Composable
private fun rememberDrawable(name: String): ImageBitmap? {
    val ctx = LocalContext.current
    return remember(name) {
        val id = ctx.resources.getIdentifier(name, "drawable", ctx.packageName)
        if (id == 0) {
            android.util.Log.w("LostTraveler", "drawable/${name} not found — using fallback")
            null
        } else {
            runCatching {
                BitmapFactory.decodeResource(ctx.resources, id)?.asImageBitmap()
            }.getOrNull()
        }
    }
}

// ---------- Ruby text ----------
// Renders "<友達|ともだち>の<家|いえ>" as columns: reading above text, plain text
// aligned with ruby text. Plain chars reserve a small empty row so all
// columns have the same height.
@Composable
private fun RubySegment(
    text: String,
    reading: String?,
    fontSize: TextUnit,
    textColor: Color,
    rubyColor: Color,
) {
    val rubySize = fontSize * 0.55f
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        if (reading != null) {
            Text(
                text = reading,
                fontSize = rubySize,
                color = rubyColor,
                maxLines = 1,
                softWrap = false,
                lineHeight = rubySize,
            )
        } else {
            Text(
                text = " ",
                fontSize = rubySize,
                color = Color.Transparent,
                maxLines = 1,
                softWrap = false,
                lineHeight = rubySize,
            )
        }
        Text(
            text = text,
            fontSize = fontSize,
            color = textColor,
            maxLines = 1,
            softWrap = false,
        )
    }
}

@Composable
private fun RubyText(
    markup: String,
    fontSize: TextUnit,
    textColor: Color,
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

// ---------- Top controls: language + difficulty ----------
@Composable
private fun TopControls(vm: GameState) {
    Column(Modifier.fillMaxWidth()) {
        Row(
            Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(4.dp),
        ) {
            LanguageButton("zh", "中文", vm, Modifier.weight(1f))
            LanguageButton("ja", "日本語", vm, Modifier.weight(1f))
        }
        Spacer(Modifier.height(4.dp))
        Row(
            Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(4.dp),
        ) {
            DifficultyButton("easy", vm, Modifier.weight(1f))
            DifficultyButton("hard", vm, Modifier.weight(1f))
        }
    }
}

@Composable
private fun LanguageButton(
    mode: String, label: String, vm: GameState, modifier: Modifier,
) {
    val active = vm.lang == mode
    Button(
        onClick = { vm.switchLanguage(mode) },
        modifier = modifier.height(38.dp),
        contentPadding = PaddingValues(2.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = if (active) Color(0xFF2C3E50) else Color(0xFF95A5A6),
        ),
    ) {
        Text(label, fontSize = 12.sp, fontWeight = FontWeight.Bold)
    }
}

@Composable
private fun DifficultyButton(mode: String, vm: GameState, modifier: Modifier) {
    val active = vm.difficulty == mode
    Button(
        onClick = { vm.changeDifficulty(mode) },
        modifier = modifier.height(42.dp),
        contentPadding = PaddingValues(2.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = if (active) Color(0xFF27AE60) else Color(0xFF95A5A6),
        ),
    ) {
        if (vm.lang == "ja") {
            val label = if (mode == "easy") "<簡単|かんたん>" else "<難|むずか>しい"
            RubyText(label, fontSize = 11.sp, textColor = Color.White, rubyColor = Color(0xFFE8F5E9))
        } else {
            val label = if (mode == "easy") "简单 Jiǎndān" else "困难 Kùnnán"
            Text(label, fontSize = 11.sp, fontWeight = FontWeight.Bold)
        }
    }
}

// ---------- Screen ----------
@Composable
fun LostTravelerScreen(vm: GameState = remember { GameState() }) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(8.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        TopControls(vm)
        Spacer(Modifier.height(6.dp))

        Box(
            modifier = Modifier
                .fillMaxWidth()
                .aspectRatio(1f)
                .background(Color.White)
                .border(1.dp, Color.LightGray)
        ) {
            MapCanvas(vm, Modifier.fillMaxSize())
        }

        SelectionContainer {
            val label = if (vm.lang == "ja") "地図(ちず) · map" else "地图 dìtú · map"
            Text(
                label,
                fontSize = 11.sp, color = Color(0xFF555555),
                textAlign = TextAlign.Center,
                modifier = Modifier.fillMaxWidth().padding(top = 4.dp, bottom = 4.dp),
            )
        }

        TargetCard(vm)
        Spacer(Modifier.height(6.dp))
        StaminaBar(vm)
        Spacer(Modifier.height(8.dp))
        DirectionGrid(vm)
        Spacer(Modifier.height(8.dp))
        Button(
            onClick = { vm.ask() },
            enabled = !vm.gameOver,
            modifier = Modifier.fillMaxWidth(),
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFF39C12)),
        ) {
            if (vm.lang == "ja") {
                RubyText("<道|みち>を<聞|き>く · ask a local",
                    fontSize = 11.sp, textColor = Color.White, rubyColor = Color(0xFFFFF3E0))
            } else {
                Text("问路  wènlù", fontWeight = FontWeight.Bold)
            }
        }
        Spacer(Modifier.height(8.dp))
        LogView(vm)
        Spacer(Modifier.height(8.dp))
        LandmarkList(vm)
        Spacer(Modifier.height(8.dp))
        Button(onClick = { vm.newGame() }, modifier = Modifier.fillMaxWidth()) {
            if (vm.lang == "ja") {
                RubyText("<最初|さいしょ>から · Restart", fontSize = 11.sp, textColor = Color.White)
            } else {
                Text("重新开始 Chóngxīn kāishǐ")
            }
        }
    }
}

// ---------- Map ----------
@Composable
private fun MapCanvas(vm: GameState, modifier: Modifier = Modifier) {
    val landmarkBitmaps = GameData.LANDMARKS.associate { it.id to rememberDrawable(it.drawable) }
    val destBitmaps     = GameData.DESTINATIONS.associate { it.id to rememberDrawable(it.drawable) }
    val disasterBitmaps = GameData.DISASTER_SPRITES.associate { it.id to rememberDrawable(it.drawable) }

    Canvas(modifier = modifier) {
        if (size.width <= 0f || size.height <= 0f) return@Canvas
        val cell = min(size.width, size.height) / GRID

        for (i in 0..GRID step 5) {
            val c = if (i % 10 == 0) Color(0xFFBBBBBB) else Color(0xFFE6E6E6)
            val p = i * cell
            drawLine(c, Offset(p, 0f), Offset(p, GRID * cell), 1f)
            drawLine(c, Offset(0f, p), Offset(GRID * cell, p), 1f)
        }

        fun toScreen(gx: Int, gy: Int): Offset =
            Offset(gx * cell + cell / 2f, (GRID - 1 - gy) * cell + cell / 2f)

        val px = vm.player.x * cell + cell / 2f
        val py = (GRID - 1 - vm.player.y) * cell + cell / 2f

        val fovSize = (2 * FOV_R + 1) * cell
        drawRect(Color(0x33F1C40F), Offset(px - fovSize / 2f, py - fovSize / 2f), Size(fovSize, fovSize))
        drawRect(Color(0xFFF1C40F), Offset(px - fovSize / 2f, py - fovSize / 2f), Size(fovSize, fovSize), style = Stroke(2f))

        if (vm.difficulty == "hard") {
            val disFovSize = (2 * DISASTER_FOV_R + 1) * cell
            drawDashedRect(
                Offset(px - disFovSize / 2f, py - disFovSize / 2f),
                Size(disFovSize, disFovSize),
                Color(0xFFE74C3C),
            )
        }

        val half = 1.5f * cell

        for (def in GameData.LANDMARKS) {
            val pos = vm.landmarks[def.id] ?: continue
            val center = toScreen(pos.x, pos.y)
            val bmp = landmarkBitmaps[def.id]
            if (bmp != null) {
                val s = (3 * cell).toInt().coerceAtLeast(1)
                drawImage(bmp,
                    dstOffset = IntOffset((center.x - s / 2f).toInt(), (center.y - s / 2f).toInt()),
                    dstSize = IntSize(s, s))
            } else {
                drawCircle(def.color, cell * 0.5f, center)
            }

            val cdUntil = when (def.id) {
                "hotel" -> vm.hotelCooldownUntil
                "hospital" -> vm.reviveCooldownUntil
                "restaurant" -> vm.restCooldownUntil
                else -> -1
            }
            val remaining = if (cdUntil > vm.turn) cdUntil - vm.turn else 0
            val topLeft = Offset(center.x - half, center.y - half)
            val boxSize = Size(half * 2f, half * 2f)

            if (remaining > 0) {
                drawDashedRect(topLeft, boxSize, def.color)
                drawCooldownBadge(center, half, cell, def.color, remaining)
            } else {
                drawRect(def.color, topLeft, boxSize, style = Stroke(2f))
            }

            if (def.id == "hospital" && vm.turn >= vm.reviveCooldownUntil &&
                chebyshev(pos, vm.player) <= REVIVE_RADIUS) {
                val r = half + 4f
                drawDashedRect(Offset(center.x - r, center.y - r),
                    Size(r * 2f, r * 2f), Color(0xFF16A085))
            }
        }

        for (def in GameData.DESTINATIONS) {
            if (!vm.isDestVisible(def.id)) continue
            val pos = vm.destinations[def.id] ?: continue
            val center = toScreen(pos.x, pos.y)
            val bmp = destBitmaps[def.id]
            if (bmp != null) {
                val s = (3 * cell).toInt().coerceAtLeast(1)
                drawImage(bmp,
                    dstOffset = IntOffset((center.x - s / 2f).toInt(), (center.y - s / 2f).toInt()),
                    dstSize = IntSize(s, s))
            } else {
                drawCircle(def.color, cell * 0.5f, center)
            }
            drawCircle(def.color, cell * 0.25f, center)

            val topLeft = Offset(center.x - half, center.y - half)
            val boxSize = Size(half * 2f, half * 2f)
            when {
                def.id in vm.visited -> {
                    drawRect(Color(0xFF27AE60), topLeft, boxSize, style = Stroke(2f))
                    drawIntoCanvas { canvas ->
                        val p = android.graphics.Paint().apply {
                            color = Color(0xFF27AE60).toArgb()
                            textSize = (cell * 1.2f).coerceAtLeast(9f)
                            isAntiAlias = true
                        }
                        canvas.nativeCanvas.drawText(
                            "✓", center.x + half - 4, center.y - half + cell, p)
                    }
                }
                def.id == vm.currentTarget ->
                    drawRect(Color(0xFFF39C12), topLeft, boxSize, style = Stroke(3f))
                else ->
                    drawRect(Color(0xFFBBBBBB), topLeft, boxSize, style = Stroke(1f))
            }
        }

        for (o in vm.seenObstacles) {
            val c = toScreen(o.x, o.y)
            val r = cell * 0.5f
            val path = Path().apply {
                moveTo(c.x, c.y - r)
                lineTo(c.x - r * 0.9f, c.y + r * 0.7f)
                lineTo(c.x + r * 0.9f, c.y + r * 0.7f)
                close()
            }
            drawPath(path, Color(0xFFF39C12))
            drawPath(path, Color(0xFF333333), style = Stroke(1f))
        }

        if (vm.difficulty == "hard") {
            for (d in vm.disasters) {
                if (chebyshev(vm.player, d.pos) > DISASTER_FOV_R) continue
                val center = toScreen(d.pos.x, d.pos.y)
                val bmp = disasterBitmaps[d.type]
                if (bmp != null) {
                    val s = (3 * cell).toInt().coerceAtLeast(1)
                    drawImage(bmp,
                        dstOffset = IntOffset((center.x - s / 2f).toInt(), (center.y - s / 2f).toInt()),
                        dstSize = IntSize(s, s))
                } else {
                    drawCircle(Color(0xFFE74C3C), cell * 0.5f, center)
                }
                val topLeft = Offset(center.x - half, center.y - half)
                val boxSize = Size(half * 2f, half * 2f)
                drawRect(Color(0xFFE74C3C), topLeft, boxSize, style = Stroke(2f))
                drawDashedRect(
                    Offset(topLeft.x + 2f, topLeft.y + 2f),
                    Size(boxSize.width - 4f, boxSize.height - 4f),
                    Color(0xFFC0392B),
                )
            }
        }

        drawCircle(Color(0xFFF1C40F), cell * 0.5f, Offset(px, py))
        drawCircle(Color(0xFF222222), cell * 0.5f, Offset(px, py), style = Stroke(2f))
    }
}

private fun DrawScope.drawDashedRect(topLeft: Offset, size: Size, color: Color) {
    val dash = 3f; val gap = 3f
    var x = topLeft.x
    while (x < topLeft.x + size.width) {
        drawLine(color, Offset(x, topLeft.y),
            Offset(min(x + dash, topLeft.x + size.width), topLeft.y), 1f)
        x += dash + gap
    }
    x = topLeft.x
    while (x < topLeft.x + size.width) {
        drawLine(color, Offset(x, topLeft.y + size.height),
            Offset(min(x + dash, topLeft.x + size.width), topLeft.y + size.height), 1f)
        x += dash + gap
    }
    var y = topLeft.y
    while (y < topLeft.y + size.height) {
        drawLine(color, Offset(topLeft.x, y),
            Offset(topLeft.x, min(y + dash, topLeft.y + size.height)), 1f)
        y += dash + gap
    }
    y = topLeft.y
    while (y < topLeft.y + size.height) {
        drawLine(color, Offset(topLeft.x + size.width, y),
            Offset(topLeft.x + size.width, min(y + dash, topLeft.y + size.height)), 1f)
        y += dash + gap
    }
}

private fun DrawScope.drawCooldownBadge(
    center: Offset, half: Float, cell: Float, color: Color, remaining: Int,
) {
    drawIntoCanvas { canvas ->
        val badgeW = (6 + 4 * remaining.toString().length) * cell / 6f
        val badgeH = cell * 1.2f
        val badgeX = center.x + half - badgeW - 1
        val badgeY = center.y - half + 2
        val paint = android.graphics.Paint().apply { isAntiAlias = true }

        paint.color = android.graphics.Color.WHITE
        paint.style = android.graphics.Paint.Style.FILL
        canvas.nativeCanvas.drawRect(badgeX, badgeY, badgeX + badgeW, badgeY + badgeH, paint)

        paint.color = color.toArgb()
        paint.style = android.graphics.Paint.Style.STROKE
        paint.strokeWidth = 1f
        canvas.nativeCanvas.drawRect(badgeX, badgeY, badgeX + badgeW, badgeY + badgeH, paint)

        paint.style = android.graphics.Paint.Style.FILL
        paint.textSize = (cell * 0.6f).coerceAtLeast(6f)
        canvas.nativeCanvas.drawText(
            remaining.toString(),
            badgeX + badgeW / 2f,
            badgeY + badgeH * 0.7f,
            paint,
        )
    }
}

// ---------- Target card ----------
@Composable
private fun TargetCard(vm: GameState) {
    val def = GameData.ENT[vm.currentTarget]
    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = Color(0xFFFFF8E1)),
    ) {
        Column(Modifier.padding(8.dp)) {
            val header = if (vm.lang == "ja")
                "目標(もくひょう) · Target  (${vm.missionIdx + 1}/${vm.missionOrder.size})"
            else
                "目标 Mùbiāo · Target  (${vm.missionIdx + 1}/${vm.missionOrder.size})"
            if (vm.lang == "ja") {
                RubyText("<目標|もくひょう> · Target  (${vm.missionIdx + 1}/${vm.missionOrder.size})",
                    fontSize = 11.sp, textColor = Color(0xFF888888), rubyColor = Color(0xFF999999))
            } else {
                Text(header, fontSize = 11.sp, color = Color(0xFF888888))
            }
            if (vm.lang == "ja" && def != null) {
                RubyText(def.ja, fontSize = 18.sp, textColor = Color.Black)
            } else if (def != null) {
                Text(def.cn, fontSize = 18.sp, fontWeight = FontWeight.Bold)
                Text(def.py, fontSize = 11.sp, color = Color(0xFF888888))
            }
        }
    }
}

// ---------- Stamina bar ----------
@Composable
private fun StaminaBar(vm: GameState) {
    val frac = (vm.stamina.toFloat() / STAMINA_MAX).coerceIn(0f, 1f)
    val color = when {
        frac > 0.5f -> Color(0xFF27AE60)
        frac > 0.25f -> Color(0xFFF39C12)
        else -> Color(0xFFE74C3C)
    }
    val staminaLabel = if (vm.lang == "ja") "体力(たいりょく) ${vm.stamina}/${STAMINA_MAX}"
    else "体力 tǐlì ${vm.stamina}/${STAMINA_MAX}"
    Column(Modifier.fillMaxWidth()) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            Text(staminaLabel, fontSize = 12.sp)
            Text("(${vm.player.x}, ${vm.player.y})",
                fontSize = 12.sp, color = Color(0xFF888888))
        }
        Spacer(Modifier.height(2.dp))
        Box(Modifier.fillMaxWidth().height(8.dp).background(Color(0xFFDDDDDD))) {
            Box(Modifier.fillMaxWidth(frac).height(8.dp).background(color))
        }
    }
}

// ---------- Direction grid ----------
@Composable
private fun DirectionGrid(vm: GameState) {
    val enabled = !vm.gameOver
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(2.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(2.dp)) {
            DirButton(Dir.UP_LEFT, vm, enabled, Modifier.weight(1f))
            DirButton(Dir.UP, vm, enabled, Modifier.weight(1f))
            DirButton(Dir.UP_RIGHT, vm, enabled, Modifier.weight(1f))
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(2.dp)) {
            DirButton(Dir.LEFT, vm, enabled, Modifier.weight(1f))
            Box(
                Modifier.weight(1f).height(52.dp).background(Color(0xFFF1C40F)),
                contentAlignment = Alignment.Center,
            ) {
                if (vm.lang == "ja") {
                    RubyText("<自分|じぶん>", fontSize = 10.sp, textColor = Color.Black)
                } else {
                    Text("你", fontSize = 13.sp, fontWeight = FontWeight.Bold)
                }
            }
            DirButton(Dir.RIGHT, vm, enabled, Modifier.weight(1f))
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(2.dp)) {
            DirButton(Dir.DN_LEFT, vm, enabled, Modifier.weight(1f))
            DirButton(Dir.DOWN, vm, enabled, Modifier.weight(1f))
            DirButton(Dir.DN_RIGHT, vm, enabled, Modifier.weight(1f))
        }
    }
}

@Composable
private fun DirButton(dir: Dir, vm: GameState, enabled: Boolean, modifier: Modifier) {
    Button(
        onClick = { vm.move(dir) },
        enabled = enabled,
        modifier = modifier.height(52.dp),
        contentPadding = PaddingValues(2.dp),
        colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF3498DB)),
    ) {
        if (vm.lang == "ja") {
            RubyText(dir.ja, fontSize = 10.sp,
                textColor = Color.White, rubyColor = Color(0xFFE8F4FD))
        } else {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                val arrow = when (dir) {
                    Dir.UP -> "↑ "; Dir.DOWN -> "↓ "; Dir.LEFT -> "← "; Dir.RIGHT -> "→ "
                    Dir.UP_LEFT -> "↖ "; Dir.UP_RIGHT -> "↗ "
                    Dir.DN_LEFT -> "↙ "; Dir.DN_RIGHT -> "↘ "
                }
                Text("$arrow${dir.cn}", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                Text(dir.py, fontSize = 9.sp)
            }
        }
    }
}

// ---------- Landmark list ----------
@Composable
private fun LandmarkList(vm: GameState) {
    Column(Modifier.fillMaxWidth()) {
        if (vm.lang == "ja") {
            RubyText("<知|し>っている<場所|ばしょ> · Known landmarks (x, y)",
                fontSize = 11.sp, textColor = Color(0xFF666666))
        } else {
            Text("已知地点 Yǐzhī dìdiǎn · Known landmarks (x, y)",
                fontSize = 11.sp, color = Color(0xFF666666))
        }
        Spacer(Modifier.height(2.dp))
        for (def in GameData.LANDMARKS) {
            val pos = vm.landmarks[def.id] ?: continue
            val cdUntil = when (def.id) {
                "hotel" -> vm.hotelCooldownUntil
                "hospital" -> vm.reviveCooldownUntil
                "restaurant" -> vm.restCooldownUntil
                else -> -1
            }
            val cdSuffix = if (cdUntil > vm.turn) " [${cdUntil - vm.turn}]" else ""
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(Modifier.size(10.dp).background(def.color))
                Spacer(Modifier.width(4.dp))
                if (vm.lang == "ja") {
                    RubyText("${def.ja} (${pos.x},${pos.y})${cdSuffix}",
                        fontSize = 11.sp, textColor = Color(0xFF333333))
                } else {
                    Text("${def.cn} (${pos.x},${pos.y})${cdSuffix}",
                        fontSize = 11.sp, color = Color(0xFF333333))
                    Spacer(Modifier.width(6.dp))
                    Text(def.py, fontSize = 9.sp, color = Color(0xFF999999))
                }
            }
        }
    }
}

// ---------- Log ----------
@Composable
private fun LogView(vm: GameState) {
    val scroll = rememberScrollState()
    LaunchedEffect(vm.logEntries.size) {
        if (scroll.maxValue > 0) scroll.animateScrollTo(scroll.maxValue)
    }
    Column(
        Modifier
            .fillMaxWidth()
            .heightIn(min = 80.dp, max = 160.dp)
            .border(1.dp, Color(0xFFDDDDDD))
            .background(Color.White)
            .padding(6.dp)
            .verticalScroll(scroll)
    ) {
        for (e in vm.logEntries) {
            val c = when (e.kind) {
                LogKind.SYS -> Color(0xFF888888)
                LogKind.ME -> Color(0xFF8E44AD)
                LogKind.LOCAL -> Color(0xFF1F6FEB)
                LogKind.WIN -> Color(0xFF27AE60)
                LogKind.ERR -> Color(0xFFC0392B)
                LogKind.REVIVE -> Color(0xFF16A085)
                LogKind.DANGER -> Color(0xFFE74C3C)
            }
            if (vm.lang == "ja" && e.ja != null) {
                RubyText(e.ja, fontSize = 10.sp, textColor = c,
                    rubyColor = Color(0xFF999999))
            } else {
                Text(e.zh, fontSize = 11.sp, color = c)
                if (e.py != null) {
                    Text("   ${e.py}", fontSize = 9.sp,
                        color = Color(0xFF999999), fontStyle = FontStyle.Italic)
                }
            }
        }
    }
}