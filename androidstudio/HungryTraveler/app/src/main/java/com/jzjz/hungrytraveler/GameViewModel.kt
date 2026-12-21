package com.jzjz.hungrytraveler

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel

data class DialogState(
    val title: String,
    val message: String,
    val confirmLabel: String,
    val cancelLabel: String? = null,
    val onConfirm: () -> Unit = {},
)

class GameViewModel : ViewModel() {
    private val game = Game()
    var ui by mutableStateOf(game.snapshot())
        private set
    var dialog by mutableStateOf<DialogState?>(null)
        private set

    private fun refresh() { ui = game.snapshot() }

    fun setLanguage(lang: String) {
        game.setLanguage(lang)
        refresh()
    }

    fun toggleMala(key: String) { game.toggleMala(key); refresh() }

    fun setQty(key: String, value: Int) {
        game.setQty(key, value)
        refresh()
    }

    fun buy(key: String) {
        val err = game.buy(key)
        if (err != null) {
            dialog = DialogState(
                title = if (ui.lang == "ja") "お金が足りない" else "钱不够 Qián bù gòu",
                message = err,
                confirmLabel = "OK",
                onConfirm = {},
            )
        }
        refresh()
    }

    fun eatInventory(key: String, mala: Boolean) {
        game.eatInventory(key, mala)
        refresh()
    }

    fun eatCooking(index: Int) {
        game.eatCooking(index)
        refresh()
    }

    fun waitShort() { game.waitShort(); refresh() }
    fun waitLong() { game.waitLong(); refresh() }

    fun changeLocation() {
        val isJa = ui.lang == "ja"
        when (val result = game.changeLocation()) {
            is ChangeResult.Done -> refresh()
            is ChangeResult.NeedConfirm -> {
                val fineText = money(result.fine.toDouble(), if (isJa) "ja" else "zh")
                val title = if (isJa) "移動" else "换地方 Huàn dìfang"
                val msg = if (isJa) {
                    "未処理のオーダーがあります。罰金: $fineText。移動しますか？"
                } else {
                    "You have unprocessed orders. Fine: $fineText. Leave?"
                }
                dialog = DialogState(
                    title = title,
                    message = msg,
                    confirmLabel = if (isJa) "移動" else "Leave",
                    cancelLabel = if (isJa) "キャンセル" else "Cancel",
                    onConfirm = {
                        game.changeLocation(confirmed = true)
                        refresh()
                    },
                )
            }
            is ChangeResult.CannotAfford -> {
                val fineText = money(result.fine.toDouble(), if (isJa) "ja" else "zh")
                val title = if (isJa) "罰金が払えない" else "罚款付不起"
                val msg = if (isJa) {
                    "罰金は $fineText ですが、お金が足りません。先に食べてください。"
                } else {
                    "Fine is $fineText, but you don't have enough. Eat something first."
                }
                dialog = DialogState(
                    title = title,
                    message = msg,
                    confirmLabel = "OK",
                    onConfirm = {},
                )
            }
        }
    }

    fun dismissDialog() { dialog = null }

    fun confirmDialog() {
        val d = dialog ?: return
        d.onConfirm()
        dialog = null
    }

    fun restart() { game.restart(); refresh() }
}