package com.jzjz.hungrytraveler

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel

sealed interface GameDialog {
    data class Message(val title: String, val text: String) : GameDialog
    data class ConfirmLeave(val fine: Int) : GameDialog
}

/** Keeps the game alive across screen rotation. */
class GameViewModel : ViewModel() {
    private val game = Game()

    var ui by mutableStateOf(game.snapshot())
        private set

    var dialog by mutableStateOf<GameDialog?>(null)
        private set

    private fun act(block: Game.() -> Unit) {
        game.block()
        ui = game.snapshot()
    }

    fun toggleMala(key: String) = act { toggleMala(key) }
    fun setQty(key: String, value: Int) = act { setQty(key, value) }
    fun eatInventory(key: String, mala: Boolean) = act { eatInventory(key, mala) }
    fun eatCooking(index: Int) = act { eatCooking(index) }
    fun waitShort() = act { waitShort() }
    fun waitLong() = act { waitLong() }
    fun restart() = act { restart() }

    fun buy(key: String) = act {
        buy(key)?.let {
            dialog = GameDialog.Message("钱不够 Qián bù gòu · Not Enough Money", it)
        }
    }

    fun changeLocation(confirmed: Boolean = false) = act {
        dialog = when (val result = changeLocation(confirmed)) {
            is ChangeResult.Done -> null
            is ChangeResult.NeedConfirm -> GameDialog.ConfirmLeave(result.fine)
            is ChangeResult.CannotAfford -> GameDialog.Message(
                "罚款 Fákuǎn · Fine",
                "你有未处理的订单，需要支付罚款 ${result.fine}¥，但你钱不够。\n" +
                        "Nǐ yǒu wèi chǔlǐ de dìngdān, xūyào zhīfù fákuǎn ${result.fine} yuán, dàn nǐ qián bùgòu.\n" +
                        "You have pending orders and the fine is ${result.fine}¥, " +
                        "but you can't afford it.\n\n先把你的东西吃掉吧！\nXiān bǎ nǐ de dōngxi chī diào ba! · Eat your items first!",
            )
        }
    }

    fun dismissDialog() {
        dialog = null
    }
}
