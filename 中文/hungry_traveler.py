#!/usr/bin/env python3
"""
个

Hungry Traveler · 饥饿的旅行者 · Jī'è de lǚxíngzhě
Learn Chinese by buying food & drinks. Japanese mode with furigana.
Currency: internal values are CNY; Japanese mode displays in yen.
Optional:  pip install pillow   (for images in ./images/<key>.png)
"""

import tkinter as tk
import tkinter.font as tkfont
import random
import os
import re
from collections import Counter

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

TITLE_EN = "Hungry Traveler"
TITLE_ZH = "饥饿的旅行者"
TITLE_PY = "Jī'è de lǚxíngzhě"
TITLE_JA = "<空腹|くうふく>の<旅行者|りょこうしゃ>"

MALA_BONUS_HUNGER = 5
MALA_PRICE = 2.0
JPY_FACTOR = 48.0

RUBY_RE = re.compile(r"<([^<>|]+)\|([^<>]+)>")

def parse_ruby(markup):
    out, pos = [], 0
    for m in RUBY_RE.finditer(markup):
        if m.start() > pos:
            out.append((markup[pos:m.start()], None))
        out.append((m.group(1), m.group(2)))
        pos = m.end()
    if pos < len(markup):
        out.append((markup[pos:], None))
    return out

def ruby_paren(markup):
    return RUBY_RE.sub(lambda m: f"{m.group(1)}({m.group(2)})", markup)


# ============================================================
# Numbers and currency
# ============================================================
_ZH_D = ["", "一", "二", "三", "四", "五", "六", "七", "八", "九"]
_PY_D = ["", "yī", "èr", "sān", "sì", "wǔ", "liù", "qī", "bā", "jiǔ"]
_VOWELS = set("aeiouāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ")

def _join_py(a, b):
    if not a: return b
    if not b: return a
    return a + ("'" if b[0].lower() in _VOWELS else "") + b

def num_to_zh_py(n):
    if n < 0 or n > 1000: return "", ""
    if n == 0: return "零", "líng"
    if n == 1000: return "一千", "yīqiān"
    if n >= 100:
        hundreds, rest = divmod(n, 100)
        zh, py = _ZH_D[hundreds] + "百", _PY_D[hundreds] + "bǎi"
        if rest == 0: return zh, py
        rest_zh, rest_py = num_to_zh_py(rest)
        if rest < 10: rest_zh, rest_py = "零" + rest_zh, "líng " + rest_py
        elif rest < 20: rest_zh, rest_py = "一" + rest_zh, _join_py("yī", rest_py)
        return zh + rest_zh, f"{py} {rest_py}"
    if n < 10: return _ZH_D[n], _PY_D[n]
    if n == 10: return "十", "shí"
    if n < 20: return "十" + _ZH_D[n - 10], _join_py("shí", _PY_D[n - 10])
    tens, ones = divmod(n, 10)
    zh = _ZH_D[tens] + "十"
    py = _join_py(_PY_D[tens], "shí")
    if ones:
        zh += _ZH_D[ones]
        py = _join_py(py, _PY_D[ones])
    return zh, py

def num_to_zh_py_measure(n):
    if n == 2: return "两", "liǎng"
    return num_to_zh_py(n)

_JA_D = ["", "いち", "に", "さん", "よん", "ご", "ろく", "なな", "はち", "きゅう"]
_JA_HYAKU = ["", "ひゃく", "にひゃく", "さんびゃく", "よんひゃく",
             "ごひゃく", "ろっぴゃく", "ななひゃく", "きゅうひゃく"]

def num_to_ja(n):
    if n < 0 or n > 1000: return ""
    if n == 0: return "れい"
    if n == 1000: return "せん"
    if n >= 100:
        h, rest = divmod(n, 100)
        prefix = _JA_HYAKU[h]
        if rest == 0: return prefix
        return prefix + num_to_ja(rest)
    if n < 10: return _JA_D[n]
    if n == 10: return "じゅう"
    if n < 20: return "じゅう" + _JA_D[n - 10]
    tens, ones = divmod(n, 10)
    result = _JA_D[tens] + "じゅう"
    if ones: result += _JA_D[ones]
    return result

def format_money(cny, lang):
    if lang == "ja":
        return f"¥{round(cny * JPY_FACTOR):,}"
    return f"{cny:.1f}¥"


# ============================================================
# Ruby-capable widgets
# ============================================================
class RubyText(tk.Frame):
    def __init__(self, parent, lang="zh", zh="", ja=None, py=None, *,
                 font=None, fg="black", bg="white", justify="center", pad=4,
                 py_font=None, py_fg="#888888",
                 ruby_font=None, ruby_fg="#888888", **kw):
        super().__init__(parent, bg=bg, bd=0, highlightthickness=0, **kw)
        self._lang = lang
        self._zh = zh or ""
        self._ja = ja if ja is not None else (zh or "")
        self._py = py or ""
        self._font = font or ("TkDefaultFont", 10)
        self._py_font = py_font or (self._font[0], max(6, self._font[1] - 2), "italic")
        self._ruby_font = ruby_font or (self._font[0], max(5, int(self._font[1] * 0.55)))
        self._fg = fg
        self._py_fg = py_fg
        self._ruby_fg = ruby_fg
        self._bg = bg
        self._justify = justify
        self._pad = pad
        self._render()

    def _anchor(self):
        return {"left": "w", "center": "center", "right": "e"}.get(self._justify, "w")

    def set(self, lang, zh, ja=None, py=None):
        self._lang = lang
        self._zh = zh or ""
        self._ja = ja if ja is not None else (zh or "")
        if py is not None:
            self._py = py
        self._render()
        return self

    def set_text(self, text):
        self._zh = text
        self._ja = text
        self._render()

    def _render(self):
        for w in self.winfo_children():
            w.destroy()
        if self._lang == "ja":
            self._render_ja()
        else:
            self._render_zh()

    def _render_zh(self):
        if self._zh:
            self._make_text(self._zh, self._font, self._fg).pack(anchor=self._anchor())
        if self._py:
            self._make_text(self._py, self._py_font, self._py_fg).pack(anchor=self._anchor())

    def _render_ja(self):
        if not self._ja: return
        inner = tk.Frame(self, bg=self._bg, bd=0, highlightthickness=0)
        inner.pack(anchor=self._anchor())
        for text, reading in parse_ruby(self._ja):
            self._make_ruby_seg(inner, text, reading).pack(side="left", anchor="s")

    def _make_text(self, text, font, fg):
        e = tk.Text(self, height=1, wrap="none", bd=0, highlightthickness=0,
                    font=font, fg=fg, bg=self._bg, cursor="xterm",
                    padx=2, pady=0, takefocus=1)
        e.tag_configure("j", justify=self._justify)
        e.insert("1.0", text, "j")
        e.bind("<Key>", self._block_keys)
        try:
            f = tkfont.Font(font=font)
            px = f.measure(text)
            ref = max(1, f.measure("0"))
            w = max(1, (px + ref - 1) // ref + self._pad + 2)
            e.configure(width=w)
        except Exception:
            e.configure(width=max(4, len(text) + 6))
        return e

    def _make_ruby_seg(self, parent, text, reading):
        seg = tk.Frame(parent, bg=self._bg, bd=0, highlightthickness=0)
        if reading:
            tk.Label(seg, text=reading, font=self._ruby_font, bg=self._bg,
                     fg=self._ruby_fg, bd=0, padx=0, pady=0).pack()
        else:
            tk.Label(seg, text=" ", font=self._ruby_font, bg=self._bg,
                     fg=self._bg, bd=0, padx=0, pady=0).pack()
        tk.Label(seg, text=text, font=self._font, bg=self._bg, fg=self._fg,
                 bd=0, padx=0, pady=0).pack()
        return seg

    def _block_keys(self, e):
        if (e.state & 0x4) and e.keysym.lower() in ("c", "a", "x"):
            return None
        return "break"


class RubyButton(tk.Frame):
    def __init__(self, parent, lang, zh, ja=None, *, command=None,
                 font=None, fg="white", bg="#3498db",
                 ruby_font=None, ruby_fg=None, disabled=False, **kw):
        super().__init__(parent, bg=bg, relief="raised", bd=1,
                         cursor="hand2" if not disabled else "arrow", **kw)
        self._command = command
        self._lang = lang
        self._zh = zh
        self._ja = ja if ja is not None else zh
        self._font = font or ("TkDefaultFont", 10, "bold")
        self._ruby_font = ruby_font or (self._font[0], max(5, int(self._font[1] * 0.55)))
        self._fg = fg
        self._bg = bg
        self._ruby_fg = ruby_fg or fg
        self._disabled = disabled
        self._pressed = False
        self._render()

    def set(self, lang, zh, ja=None):
        self._lang = lang
        self._zh = zh
        self._ja = ja if ja is not None else zh
        self._render()
        return self

    def _render(self):
        for w in self.winfo_children():
            w.destroy()
        holder = tk.Frame(self, bg=self._bg, bd=0, highlightthickness=0)
        holder.pack(expand=True, padx=4, pady=2)
        if self._lang == "ja":
            for text, reading in parse_ruby(self._ja):
                seg = tk.Frame(holder, bg=self._bg, bd=0, highlightthickness=0)
                if reading:
                    tk.Label(seg, text=reading, font=self._ruby_font, bg=self._bg,
                             fg=self._ruby_fg, bd=0, padx=0, pady=0).pack()
                else:
                    tk.Label(seg, text=" ", font=self._ruby_font, bg=self._bg,
                             fg=self._bg, bd=0, padx=0, pady=0).pack()
                tk.Label(seg, text=text, font=self._font, bg=self._bg, fg=self._fg,
                         bd=0, padx=0, pady=0).pack()
                seg.pack(side="left", anchor="s")
        else:
            tk.Label(holder, text=self._zh, font=self._font, bg=self._bg, fg=self._fg,
                     justify="center", bd=0, padx=0, pady=0).pack()
        self._bind_all(self)

    def _bind_all(self, widget):
        widget.bind("<ButtonPress-1>", self._press)
        widget.bind("<ButtonRelease-1>", self._release)
        widget.bind("<Leave>", self._leave)
        for w in widget.winfo_children():
            self._bind_all(w)

    def _press(self, e):
        if not self._disabled:
            self._pressed = True
            self.config(relief="sunken")

    def _leave(self, e):
        if self._pressed:
            # Only cancel if pointer actually left the outer button frame
            x, y = self.winfo_pointerxy()
            rx, ry = self.winfo_rootx(), self.winfo_rooty()
            if not (rx <= x <= rx + self.winfo_width() and ry <= y <= ry + self.winfo_height()):
                self._pressed = False
                self.config(relief="raised")

    def _release(self, e):
        was_pressed = self._pressed
        self._pressed = False
        if self._disabled: return
        self.config(relief="raised")
        if was_pressed and self._command:
            self._command()


# ============================================================
# ITEMS
# ============================================================
ITEMS = {
    "apple":           {"zh": "苹果", "py": "píngguǒ", "en": "apple",             "ja": "<林檎|りんご>", "type": "food",  "price": (3, 6),   "hunger": 12, "thirst": 6,  "emoji": "🍎"},
    "banana":          {"zh": "香蕉", "py": "xiāngjiāo", "en": "banana",          "ja": "バナナ", "type": "food",  "price": (2, 5),   "hunger": 14, "thirst": 4,  "emoji": "🍌"},
    "orange":          {"zh": "橙子", "py": "chéngzi", "en": "orange",            "ja": "オレンジ", "type": "food",  "price": (3, 7),   "hunger": 10, "thirst": 8,  "emoji": "🍊"},
    "watermelon":      {"zh": "西瓜", "py": "xīguā", "en": "watermelon",          "ja": "<西瓜|すいか>", "type": "food",  "price": (8, 15),  "hunger": 15, "thirst": 18, "emoji": "🍉"},
    "grape":           {"zh": "葡萄", "py": "pútao", "en": "grape",               "ja": "<葡萄|ぶどう>", "type": "food",  "price": (10, 20), "hunger": 10, "thirst": 5,  "emoji": "🍇"},
    "pear":            {"zh": "梨", "py": "lí", "en": "pear",                     "ja": "<梨|なし>", "type": "food",  "price": (3, 6),   "hunger": 12, "thirst": 7,  "emoji": "🍐"},
    "strawberry":      {"zh": "草莓", "py": "cǎoméi", "en": "strawberry",         "ja": "<苺|いちご>", "type": "food",  "price": (15, 30), "hunger": 10, "thirst": 6,  "emoji": "🍓"},
    "carrot":          {"zh": "胡萝卜", "py": "húluóbo", "en": "carrot",          "ja": "<人参|にんじん>", "type": "food",  "price": (2, 4),   "hunger": 8,  "thirst": 3,  "emoji": "🥕"},
    "chili":           {"zh": "辣椒", "py": "làjiāo", "en": "chili",              "ja": "<唐辛子|とうがらし>", "type": "food",  "price": (5, 10),  "hunger": 5,  "thirst": 2,  "emoji": "🌶️"},
    "egg":             {"zh": "鸡蛋", "py": "jīdàn", "en": "egg",                 "ja": "<卵|たまご>", "type": "food",  "price": (2, 4),   "hunger": 10, "thirst": 2,  "emoji": "🥚"},
    "chicken":         {"zh": "鸡肉", "py": "jīròu", "en": "chicken meat",        "ja": "<鶏肉|とりにく>", "type": "food",  "price": (10, 20), "hunger": 30, "thirst": 3,  "emoji": "🍗"},
    "pork":            {"zh": "猪肉", "py": "zhūròu", "en": "pork",               "ja": "<豚肉|ぶたにく>", "type": "food",  "price": (12, 22), "hunger": 35, "thirst": 2,  "emoji": "🥩"},
    "rice_dish":       {"zh": "米饭", "py": "mǐfàn", "en": "rice dish",           "ja": "ご<飯|はん>", "type": "food",  "price": (8, 15),  "hunger": 30, "thirst": 3,  "emoji": "🍚"},
    "fried_rice":      {"zh": "炒饭", "py": "chǎofàn", "en": "fried rice",        "ja": "<炒飯|チャーハン>", "type": "food",  "price": (12, 20), "hunger": 38, "thirst": 4,  "emoji": "🍛"},
    "noodle":          {"zh": "面条", "py": "miàntiáo", "en": "noodles",          "ja": "<麺|めん>", "type": "food",  "price": (12, 22), "hunger": 40, "thirst": 8,  "emoji": "🍜"},
    "beef_noodle":     {"zh": "牛肉面", "py": "niúròumiàn", "en": "beef noodles", "ja": "<牛肉麺|ぎゅうにくめん>", "type": "food", "price": (18, 30), "hunger": 50, "thirst": 12, "emoji": "🍜"},
    "dumpling":        {"zh": "饺子", "py": "jiǎozi", "en": "dumplings",          "ja": "<餃子|ぎょうざ>", "type": "food",  "price": (15, 25), "hunger": 35, "thirst": 5,  "emoji": "🥟"},
    "wonton":          {"zh": "馄饨", "py": "húntun", "en": "wonton",             "ja": "<雲呑|わんたん>", "type": "food",  "price": (12, 20), "hunger": 28, "thirst": 10, "emoji": "🥟"},
    "baozi":           {"zh": "包子", "py": "bāozi", "en": "steamed bun",         "ja": "<肉|にく>まん", "type": "food",  "price": (3, 6),   "hunger": 18, "thirst": 2,  "emoji": "🥟"},
    "youtiao":         {"zh": "油条", "py": "yóutiáo", "en": "fried dough",       "ja": "ヨウティアオ", "type": "food",  "price": (3, 5),   "hunger": 15, "thirst": 1,  "emoji": "🥖"},
    "congee":          {"zh": "粥", "py": "zhōu", "en": "congee",                 "ja": "お<粥|かゆ>", "type": "food",  "price": (5, 10),  "hunger": 20, "thirst": 15, "emoji": "🥣"},
    "tea_egg":         {"zh": "茶叶蛋", "py": "cháyèdàn", "en": "tea egg",        "ja": "<茶葉蛋|チャーイエダン>", "type": "food",  "price": (3, 5),   "hunger": 12, "thirst": 3,  "emoji": "🥚"},
    "sushi_salmon":    {"zh": "三文鱼寿司", "py": "sānwényú shòusī", "en": "salmon sushi", "ja": "<鮭|さけ>の<寿司|すし>", "type": "food", "price": (10, 18), "hunger": 12, "thirst": 2, "emoji": "🍣"},
    "sushi_tuna":      {"zh": "金枪鱼寿司", "py": "jīnqiāngyú shòusī", "en": "tuna sushi", "ja": "<鮪|まぐろ>の<寿司|すし>", "type": "food", "price": (10, 18), "hunger": 12, "thirst": 2, "emoji": "🍣"},
    "california_roll": {"zh": "加州卷", "py": "jiāzhōujuǎn", "en": "California roll", "ja": "カリフォルニアロール", "type": "food", "price": (15, 25), "hunger": 20, "thirst": 3, "emoji": "🍱"},
    "miso_soup":       {"zh": "味噌汤", "py": "wèicēngtāng", "en": "miso soup",   "ja": "<味噌汁|みそしる>", "type": "food", "price": (5, 10), "hunger": 8, "thirst": 15, "emoji": "🍲"},
    "mapo_tofu":       {"zh": "麻婆豆腐", "py": "mápó dòufu", "en": "mapo tofu",  "ja": "<麻婆豆腐|マーボードウフ>", "type": "food", "price": (15, 25), "hunger": 30, "thirst": 5, "emoji": "🍲"},
    "kung_pao_chicken":{"zh": "宫保鸡丁", "py": "gōngbǎo jīdīng", "en": "kung pao chicken", "ja": "<宮保鶏丁|ゴンバオジーディン>", "type": "food", "price": (20, 35), "hunger": 35, "thirst": 5, "emoji": "🍗"},
    "hotpot":          {"zh": "火锅", "py": "huǒguō", "en": "hotpot",             "ja": "<火鍋|ホーコー>", "type": "food", "price": (40, 80), "hunger": 60, "thirst": 20, "emoji": "🍲"},
    "spicy_fish":      {"zh": "水煮鱼", "py": "shuǐzhǔyú", "en": "spicy fish",    "ja": "<水煮魚|スイジューユー>", "type": "food", "price": (35, 60), "hunger": 45, "thirst": 15, "emoji": "🐟"},
    "chicken_skewer":  {"zh": "鸡肉串", "py": "jīròuchuàn", "en": "chicken skewer","ja": "<鶏串|とりぐし>", "type": "food", "price": (5, 10), "hunger": 15, "thirst": 2, "emoji": "🍢"},
    "pork_skewer":     {"zh": "猪肉串", "py": "zhūròuchuàn", "en": "pork skewer", "ja": "<豚串|ぶたぐし>", "type": "food", "price": (6, 12), "hunger": 18, "thirst": 2, "emoji": "🍢"},
    "lamb_skewer":     {"zh": "羊肉串", "py": "yángròuchuàn", "en": "lamb skewer","ja": "ラム<串|くし>", "type": "food", "price": (8, 15), "hunger": 20, "thirst": 2, "emoji": "🍢"},
    "corn":            {"zh": "玉米", "py": "yùmǐ", "en": "corn",                 "ja": "<玉蜀黍|とうもろこし>", "type": "food", "price": (5, 10), "hunger": 18, "thirst": 5, "emoji": "🌽"},
    "eggplant":        {"zh": "茄子", "py": "qiézi", "en": "eggplant",            "ja": "<茄子|なす>", "type": "food", "price": (8, 15), "hunger": 20, "thirst": 4, "emoji": "🍆"},
    "sour_plum":       {"zh": "酸梅汤", "py": "suānméitāng", "en": "sour plum drink", "ja": "<酸梅湯|さんばいとう>", "type": "drink", "price": (5, 10), "hunger": 2, "thirst": 28, "emoji": "🥤"},
    "bread":           {"zh": "面包", "py": "miànbāo", "en": "bread",             "ja": "パン", "type": "food", "price": (5, 10), "hunger": 22, "thirst": 2, "emoji": "🍞"},
    "instant_noodle":  {"zh": "方便面", "py": "fāngbiànmiàn", "en": "instant noodles", "ja": "インスタントラーメン", "type": "food", "price": (5, 10), "hunger": 30, "thirst": 10, "emoji": "🍜"},
    "sausage":         {"zh": "香肠", "py": "xiāngcháng", "en": "sausage",        "ja": "ソーセージ", "type": "food", "price": (3, 8), "hunger": 15, "thirst": 2, "emoji": "🌭"},
    "water":           {"zh": "水", "py": "shuǐ", "en": "water",                  "ja": "<水|みず>", "type": "drink", "price": (2, 4), "hunger": 1, "thirst": 30, "emoji": "💧"},
    "cola":            {"zh": "可乐", "py": "kělè", "en": "cola",                 "ja": "コーラ", "type": "drink", "price": (3, 6), "hunger": 2, "thirst": 25, "emoji": "🥤"},
    "milk":            {"zh": "牛奶", "py": "niúnǎi", "en": "milk",               "ja": "<牛乳|ぎゅうにゅう>", "type": "drink", "price": (5, 10), "hunger": 8, "thirst": 22, "emoji": "🥛"},
    "green_tea":       {"zh": "绿茶", "py": "lǜchá", "en": "green tea",           "ja": "<緑茶|りょくちゃ>", "type": "drink", "price": (5, 12), "hunger": 1, "thirst": 25, "emoji": "🍵"},
    "oolong_tea":      {"zh": "乌龙茶", "py": "wūlóngchá", "en": "oolong tea",    "ja": "<烏龍茶|うーろんちゃ>", "type": "drink", "price": (6, 14), "hunger": 1, "thirst": 26, "emoji": "🍵"},
    "lemon_tea":       {"zh": "柠檬茶", "py": "níngméngchá", "en": "lemon tea",   "ja": "<檸檬|れもん><紅茶|こうちゃ>", "type": "drink", "price": (8, 15), "hunger": 2, "thirst": 28, "emoji": "🍋"},
    "milk_tea":        {"zh": "奶茶", "py": "nǎichá", "en": "milk tea",           "ja": "<紅茶|こうちゃ>ラテ", "type": "drink", "price": (10, 18), "hunger": 5, "thirst": 30, "emoji": "🧋"},
    "bubble_tea":      {"zh": "珍珠奶茶", "py": "zhēnzhū nǎichá", "en": "bubble tea", "ja": "タピオカ<紅茶|こうちゃ>", "type": "drink", "price": (12, 22), "hunger": 8, "thirst": 35, "emoji": "🧋"},
    "orange_juice":    {"zh": "橙汁", "py": "chéngzhī", "en": "orange juice",     "ja": "オレンジジュース", "type": "drink", "price": (8, 15), "hunger": 3, "thirst": 28, "emoji": "🧃"},
    "coffee":          {"zh": "咖啡", "py": "kāfēi", "en": "coffee",              "ja": "<珈琲|こーひー>", "type": "drink", "price": (10, 20), "hunger": 2, "thirst": 22, "emoji": "☕"},
    "soy_milk":        {"zh": "豆浆", "py": "dòujiāng", "en": "soy milk",         "ja": "<豆乳|とうにゅう>", "type": "drink", "price": (3, 6), "hunger": 6, "thirst": 20, "emoji": "🥛"},
    "steak":           {"zh": "牛排", "py": "niúpái", "en": "steak",              "ja": "ステーキ", "type": "food", "price": (40, 80), "hunger": 60, "thirst": 5, "emoji": "🥩"},
    "burger":          {"zh": "汉堡", "py": "hànbǎo", "en": "burger",             "ja": "ハンバーガー", "type": "food", "price": (15, 30), "hunger": 35, "thirst": 5, "emoji": "🍔"},
    "pizza":           {"zh": "披萨", "py": "pīsà", "en": "pizza",                "ja": "ピザ", "type": "food", "price": (30, 60), "hunger": 50, "thirst": 8, "emoji": "🍕"},
    "pasta":           {"zh": "意大利面", "py": "yìdàlìmiàn", "en": "pasta",      "ja": "パスタ", "type": "food", "price": (20, 35), "hunger": 40, "thirst": 8, "emoji": "🍝"},
    "salad":           {"zh": "沙拉", "py": "shālā", "en": "salad",               "ja": "サラダ", "type": "food", "price": (10, 20), "hunger": 15, "thirst": 10, "emoji": "🥗"},
    "red_wine":        {"zh": "红酒", "py": "hóngjiǔ", "en": "red wine",          "ja": "<赤|あか>ワイン", "type": "drink", "price": (30, 80), "hunger": 2, "thirst": 15, "emoji": "🍷"},
    "buffet_plate":    {"zh": "自助餐盘", "py": "zìzhùcān pán", "en": "buffet plate", "ja": "<食|た>べ<放題|ほうだい>の<皿|さら>", "type": "food", "price": (60, 120), "hunger": 90, "thirst": 10, "emoji": "🍽️"},
    "fried_chicken":   {"zh": "炸鸡", "py": "zhàjī", "en": "fried chicken",       "ja": "<唐揚|からあ>げ", "type": "food", "price": (15, 25), "hunger": 30, "thirst": 3, "emoji": "🍗"},
    "hot_dog":         {"zh": "热狗", "py": "règǒu", "en": "hot dog",             "ja": "ホットドッグ", "type": "food", "price": (8, 15), "hunger": 22, "thirst": 3, "emoji": "🌭"},
    "nachos":          {"zh": "玉米片", "py": "yùmǐpiàn", "en": "nachos",         "ja": "ナチョス", "type": "food", "price": (10, 18), "hunger": 18, "thirst": 6, "emoji": "🌮"},
    "ice_cream":       {"zh": "冰淇淋", "py": "bīngqílín", "en": "ice cream",     "ja": "アイスクリーム", "type": "food", "price": (8, 15), "hunger": 10, "thirst": 12, "emoji": "🍦"},
    "soft_drink":      {"zh": "汽水", "py": "qìshuǐ", "en": "soft drink",         "ja": "<炭酸飲料|たんさんいんりょう>", "type": "drink", "price": (5, 8), "hunger": 1, "thirst": 25, "emoji": "🥤"},
}

PREP = {
    "apple": 0, "banana": 0, "orange": 0, "watermelon": 2, "grape": 0, "pear": 0, "strawberry": 0,
    "carrot": 0, "chili": 0, "egg": 5, "chicken": 20, "pork": 20,
    "rice_dish": 0, "fried_rice": 8, "noodle": 8, "beef_noodle": 12,
    "dumpling": 15, "wonton": 12, "baozi": 0, "youtiao": 0, "congee": 0, "tea_egg": 0,
    "sushi_salmon": 0, "sushi_tuna": 0, "california_roll": 0, "miso_soup": 0,
    "mapo_tofu": 15, "kung_pao_chicken": 20, "hotpot": 30, "spicy_fish": 25,
    "chicken_skewer": 8, "pork_skewer": 8, "lamb_skewer": 10,
    "corn": 5, "eggplant": 10,
    "bread": 0, "instant_noodle": 5, "sausage": 3,
    "sour_plum": 2,
    "water": 0, "cola": 0, "milk": 0, "soy_milk": 0,
    "bubble_tea": 3, "green_tea": 2, "oolong_tea": 2,
    "lemon_tea": 3, "milk_tea": 3, "orange_juice": 2, "coffee": 3,
    "steak": 20, "burger": 10, "pizza": 15, "pasta": 10, "salad": 2, "red_wine": 0,
    "buffet_plate": 0, "fried_chicken": 15, "hot_dog": 5, "nachos": 5,
    "ice_cream": 0, "soft_drink": 0,
}

MALA_ITEMS = {
    "chicken_skewer", "pork_skewer", "lamb_skewer",
    "noodle", "beef_noodle", "instant_noodle",
    "dumpling", "wonton",
    "rice_dish", "fried_rice",
    "hotpot", "mapo_tofu", "spicy_fish",
    "eggplant", "corn", "sausage",
}

SKEWER_ITEMS = {"chicken_skewer", "pork_skewer", "lamb_skewer"}
BOWL_ITEMS   = {"noodle", "beef_noodle", "wonton", "miso_soup", "congee"}
CUP_ITEMS    = {"water", "cola", "milk", "green_tea", "oolong_tea", "lemon_tea",
                "milk_tea", "bubble_tea", "orange_juice", "coffee", "soy_milk",
                "sour_plum", "soft_drink", "red_wine"}
PORTION_ITEMS = {"rice_dish", "fried_rice", "mapo_tofu", "kung_pao_chicken",
                 "spicy_fish", "pasta", "salad", "buffet_plate", "nachos"}

def get_measure(key):
    if key in SKEWER_ITEMS:  return "串", "chuàn", "<串|くし>"
    if key in BOWL_ITEMS:    return "碗", "wǎn", "<碗|わん>"
    if key in CUP_ITEMS:     return "杯", "bēi", "<杯|はい>"
    if key in PORTION_ITEMS: return "份", "fèn", "<皿|さら>"
    return "个", "gè", "<個|こ>"


# ============================================================
# Chat templates — 5-tuple: (speaker_zh, speaker_ja, zh, py, ja)
# ============================================================
CHAT_INIT = [
    ("老板 Lǎobǎn", "大将", "欢迎光临！", "Huānyíng guānglín!", "いらっしゃいませ！"),
    ("老板 Lǎobǎn", "大将", "您要买什么？", "Nín yào mǎi shénme?", "なにを<買|か>いますか？"),
]

ORDER_TEMPLATES = [
    ("我要{N}{MW}{ITEM}。",       "Wǒ yào {NPY} {MWPY} {ITEMPY}.",
     "{ITEMJA}を{NJA}{MWJA}ください。"),
    ("给我{N}{MW}{ITEM}。",       "Gěi wǒ {NPY} {MWPY} {ITEMPY}.",
     "{ITEMJA}を{NJA}{MWJA}。"),
    ("请给我{N}{MW}{ITEM}。",     "Qǐng gěi wǒ {NPY} {MWPY} {ITEMPY}.",
     "{ITEMJA}を{NJA}{MWJA}お<願|ねが>いします。"),
    ("老板，来{N}{MW}{ITEM}。",   "Lǎobǎn, lái {NPY} {MWPY} {ITEMPY}.",
     "<大将|たいしょう>、{ITEMJA}を{NJA}{MWJA}。"),
]

BOSS_REPLIES = [
    ("好的，给你。",  "Hǎo de, gěi nǐ.", "はい、どうぞ。"),
    ("来了！",        "Lái le!", "はいよ！"),
    ("请拿好。",      "Qǐng ná hǎo.", "お<持|も>ちください。"),
    ("马上来。",      "Mǎshàng lái.", "<少々|しょうしょう>お<待|ま>ちください。"),
    ("谢谢！",        "Xièxie!", "ありがとう！"),
]

HINTS = [
    ("每回合：饥饿 −1，口渴 −1，时间 +1 分钟。",
     "Měi huíhé: jī'è −1, kǒukě −1, shíjiān +1 fēnzhōng.",
     "<毎|まい>ターン：<空腹|くうふく> −1、<喉|のど>の<渇|かわ>き −1、<時間|じかん> +1<分|ぷん>。"),
    ("需要准备的食物会进入「烹饪中」，倒数到 0 才能吃。",
     "Xūyào zhǔnbèi de shíwù huì jìnrù “pēngrèn zhōng”, dàoshǔ dào líng cái néng chī.",
     "<準備|じゅんび>が<必要|ひつよう>な<食|た>べ<物|もの>は「<調理中|ちょうりちゅう>」になり、カウントが0になれば<食|た>べられます。"),
    ("麻辣 +2¥，饥饿 +5。",
     "Málà +2¥, jī'è +5.",
     "<麻辣|マーラー> +2¥、<空腹|くうふく> +5。"),
    ("其他顾客每回合会买走一些商品。",
     "Qítā gùkè měi huíhé huì mǎi zǒu yīxiē shāngpǐn.",
     "<他|ほか>の<客|きゃく>は<毎|まい>ターン<商品|しょうひん>を<買|か>っていきます。"),
    ("每存活 60 分钟，美食视频收入 📹 40~70¥。",
     "Měi cúnhuó 60 fēnzhōng, měishí shìpín shōurù 40~70 yuán.",
     "<60分|ろくじゅっぷん><生存|せいぞん>するごとに、グルメ<動画|どうが>の<収入|しゅうにゅう> 📹 40~70¥。"),
    ("饥饿或口渴到 0，游戏结束。",
     "Jī'è huò kǒukě dào líng, yóuxì jiéshù.",
     "<空腹|くうふく>または<喉|のど>の<渇|かわ>きが0になるとゲームオーバー。"),
]

THEMES = {
    "fruit_stand": {"zh": "水果摊", "py": "shuǐguǒtān", "en": "Fruit Stand", "ja": "<果物屋|くだものや>", "emoji": "🍉", "color": "#FFE4B5",
        "items": ["apple", "banana", "orange", "watermelon", "grape", "pear", "strawberry"]},
    "noodle_shop": {"zh": "面馆", "py": "miànguǎn", "en": "Noodle Shop", "ja": "<麺屋|めんや>", "emoji": "🍜", "color": "#FFDAB9",
        "items": ["noodle", "beef_noodle", "dumpling", "wonton", "fried_rice", "water"]},
    "sichuan":     {"zh": "川菜馆", "py": "chuāncàiguǎn", "en": "Sichuan Restaurant", "ja": "<四川料理|しせんりょうり><店|てん>", "emoji": "🌶️", "color": "#FFA0A0",
        "items": ["mapo_tofu", "kung_pao_chicken", "hotpot", "spicy_fish", "chili", "rice_dish"]},
    "bbq":         {"zh": "烧烤摊", "py": "shāokǎotān", "en": "BBQ Stall", "ja": "バーベキュー<屋|や>", "emoji": "🍢", "color": "#FFA07A",
        "items": ["chicken_skewer", "pork_skewer", "lamb_skewer", "corn", "eggplant", "sour_plum"]},
    "sushi":       {"zh": "寿司店", "py": "shòusīdiàn", "en": "Sushi Shop", "ja": "<寿司屋|すしや>", "emoji": "🍣", "color": "#B0E0E6",
        "items": ["sushi_salmon", "sushi_tuna", "california_roll", "miso_soup", "green_tea"]},
    "convenience": {"zh": "便利店", "py": "biànlìdiàn", "en": "Convenience Store", "ja": "コンビニ", "emoji": "🏪", "color": "#E0FFFF",
        "items": ["water", "cola", "milk", "bread", "instant_noodle", "sausage", "egg"]},
    "tea_shop":    {"zh": "茶饮店", "py": "cháyǐndiàn", "en": "Tea Shop", "ja": "<茶屋|ちゃや>", "emoji": "🧋", "color": "#D8BFD8",
        "items": ["bubble_tea", "green_tea", "oolong_tea", "lemon_tea", "milk_tea"]},
    "breakfast":   {"zh": "早餐店", "py": "zǎocāndiàn", "en": "Breakfast Shop", "ja": "<朝食|ちょうしょく><屋|や>", "emoji": "🥣", "color": "#FFFACD",
        "items": ["congee", "soy_milk", "youtiao", "baozi", "tea_egg", "egg"]},
    "juice_bar":   {"zh": "果汁店", "py": "guǒzhīdiàn", "en": "Juice Bar", "ja": "ジュースバー", "emoji": "🧃", "color": "#98FB98",
        "items": ["orange_juice", "watermelon", "lemon_tea"]},
    "western":     {"zh": "西餐厅", "py": "xīcāntīng", "en": "Western Restaurant", "ja": "<洋食屋|ようしょくや>", "emoji": "🥩", "color": "#F5DEB3",
        "items": ["steak", "burger", "pizza", "pasta", "salad", "red_wine"]},
    "buffet":      {"zh": "自助餐厅", "py": "zìzhùcāntīng", "en": "Buffet Restaurant", "ja": "ビュッフェ", "emoji": "🍽️", "color": "#FFD700",
        "items": ["buffet_plate", "fried_chicken", "hot_dog", "nachos", "ice_cream", "soft_drink"]},
}


def load_image(key, size=(80, 80)):
    if not HAS_PIL: return None
    try: resample = Image.Resampling.LANCZOS
    except AttributeError: resample = Image.LANCZOS
    for ext in (".png", ".jpg", ".jpeg", ".gif", ".webp"):
        path = os.path.join("images", key + ext)
        if os.path.exists(path):
            try:
                img = Image.open(path).convert("RGBA").resize(size, resample)
                return ImageTk.PhotoImage(img)
            except Exception: return None
    return None


def generate_shop(theme_key):
    theme = THEMES[theme_key]
    pool = theme["items"][:]
    random.shuffle(pool)
    n = random.randint(3, min(6, len(pool)))
    shop = []
    for key in pool[:n]:
        lo, hi = ITEMS[key]["price"]
        price = round(random.uniform(lo, hi) * 2) / 2
        stock = random.randint(1, 6)
        shop.append({"key": key, "price": price, "stock": stock})
    return shop


# ============================================================
# GAME
# ============================================================
class FoodGame:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{TITLE_ZH} · {TITLE_PY}")
        self.root.geometry("1100x860")
        self.root.minsize(800, 600)
        self.image_cache = {}
        self.lang = "zh"

        self.num_var = tk.IntVar(master=root, value=0)
        self.num_var.trace_add("write", self._on_num_change)

        self.init_state()
        self.build_ui()
        self.refresh()

    def init_state(self):
        self.money = 800.0
        self.hunger = 100.0
        self.thirst = 100.0
        self.time = 0
        self.inventory = []
        self.cooking = []
        self.game_over = False
        self.next_payout = 60
        self.last_income = 0
        self.current_theme = None
        self.shop_items = []
        self.mala_vars = {}
        self.qty_vars = {}
        self.chat_log = [list(m) for m in CHAT_INIT]
        self._change_location_silent()

    def _change_location_silent(self):
        choices = [t for t in THEMES if t != self.current_theme]
        self.current_theme = random.choice(choices)
        self.shop_items = generate_shop(self.current_theme)
        self.mala_vars = {}
        self.qty_vars = {}

    def get_image(self, key):
        if key in self.image_cache: return self.image_cache[key]
        img = load_image(key)
        self.image_cache[key] = img
        return img

    def _get_mala_var(self, key):
        if key not in self.mala_vars:
            self.mala_vars[key] = tk.BooleanVar(master=self.root, value=False)
        return self.mala_vars[key]

    def _get_qty_var(self, key):
        if key not in self.qty_vars:
            self.qty_vars[key] = tk.IntVar(master=self.root, value=1)
        return self.qty_vars[key]

    def _is_mala(self, key):
        if key not in MALA_ITEMS: return False
        v = self.mala_vars.get(key)
        return bool(v and v.get())

    def _on_mala_toggle(self, key):
        self.root.after_idle(self.refresh)

    def _apply_food(self, key, mala):
        item = ITEMS[key]
        hunger_gain = item["hunger"] + (MALA_BONUS_HUNGER if mala else 0)
        self.hunger = min(100.0, self.hunger + hunger_gain)
        self.thirst = min(100.0, self.thirst + item["thirst"])

    def set_language(self, lang):
        if lang == self.lang: return
        self.lang = lang
        self._update_lang_buttons()
        self.refresh()

    def _update_lang_buttons(self):
        for key, b in self.lang_btns.items():
            if key == self.lang:
                b.config(bg="#2c3e50", activebackground="#2c3e50")
            else:
                b.config(bg="#7f8c8d", activebackground="#7f8c8d")

    # ---------- CHAT ----------
    def _trim_chat(self):
        if len(self.chat_log) > 60:
            self.chat_log = self.chat_log[-60:]

    def _add_order_chat(self, speaker_zh, speaker_ja, key, n):
        item = ITEMS[key]
        mw_zh, mw_py, mw_ja = get_measure(key)
        n_zh, n_py = num_to_zh_py_measure(n)
        n_ja = str(n)
        tpl_zh, tpl_py, tpl_ja = random.choice(ORDER_TEMPLATES)
        zh = tpl_zh.format(N=n_zh, MW=mw_zh, ITEM=item["zh"])
        py = tpl_py.format(NPY=n_py, MWPY=mw_py, ITEMPY=item["py"])
        ja = tpl_ja.format(NJA=n_ja, MWJA=mw_ja, ITEMJA=item["ja"])
        self.chat_log.append((speaker_zh, speaker_ja, zh, py, ja))
        b_zh, b_py, b_ja = random.choice(BOSS_REPLIES)
        self.chat_log.append(("老板 Lǎobǎn", "大将", b_zh, b_py, b_ja))
        self._trim_chat()

    # ---------- CUSTOMERS ----------
    def _customers_buy(self):
        if not self.shop_items: return
        for si in self.shop_items:
            if si["stock"] <= 0: continue
            r = random.random()
            qty = 0
            if r < 0.08: qty = random.randint(2, 3)
            elif r < 0.22: qty = 1
            if qty > 0:
                actual = min(qty, si["stock"])
                si["stock"] -= actual
                self._add_order_chat("顾客 Gùkè", "客", si["key"], actual)

    # ---------- TIME ----------
    def tick(self, hunger_loss=1.0, thirst_loss=1.0, minutes=1):
        if self.game_over: return
        self.hunger -= hunger_loss
        self.thirst -= thirst_loss
        self.time += minutes
        for c in self.cooking:
            c["remaining"] = max(0, c["remaining"] - minutes)
        self._customers_buy()
        if self.hunger <= 0 or self.thirst <= 0:
            self.hunger = max(0.0, self.hunger)
            self.thirst = max(0.0, self.thirst)
            self.game_over = True
        else:
            self._pay_content_income()

    def _pay_content_income(self):
        while self.time >= self.next_payout:
            amount = random.randint(40, 70)
            self.money += amount
            self.last_income += amount
            self.next_payout += 60
            zh, py = num_to_zh_py(amount)
            self.chat_log.append((
                "收入 Shōurù", "収入",
                f"你的美食旅行视频赚了{zh}元！",
                f"Nǐ de měishí lǚxíng shìpín zhuànle {py} yuán!",
                f"グルメ<旅行|りょこう>の<動画|どうが>で{format_money(amount, 'ja')}<稼|かせ>いだ！"
            ))
            self._trim_chat()

    # ---------- NUMBER HELPER ----------
    def _on_num_change(self, *args):
        try: self._update_number_helper()
        except Exception: pass

    def _update_number_helper(self):
        try:
            n = self.num_var.get()
        except (tk.TclError, ValueError):
            return
        n = max(0, min(1000, n))
        if self.lang == "ja":
            reading = num_to_ja(n)
            kanji = num_to_zh_py(n)[0]
            if hasattr(self, "num_display_num") and self.num_display_num.winfo_exists():
                self.num_display_num.set_text(f"{n}({reading})")
            if hasattr(self, "num_display_zh") and self.num_display_zh.winfo_exists():
                self.num_display_zh.set_text(kanji)
        else:
            zh, py = num_to_zh_py(n)
            if hasattr(self, "num_display_num") and self.num_display_num.winfo_exists():
                self.num_display_num.set_text(f"{n}({py})")
            if hasattr(self, "num_display_zh") and self.num_display_zh.winfo_exists():
                self.num_display_zh.set_text(zh)

    # ---------- SCROLLING HELPERS ----------
    def _on_mousewheel(self, e):
        if not self.canvas.winfo_exists():
            return
        if getattr(e, "num", None) == 4:
            self.canvas.yview_scroll(-1, "units")
        elif getattr(e, "num", None) == 5:
            self.canvas.yview_scroll(1, "units")
        elif e.delta:
            self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")

    def _bind_mousewheel(self, e=None):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind_all("<Button-4>", self._on_mousewheel)
        self.canvas.bind_all("<Button-5>", self._on_mousewheel)

    def _unbind_mousewheel(self, e=None):
        self.canvas.unbind_all("<MouseWheel>")
        self.canvas.unbind_all("<Button-4>")
        self.canvas.unbind_all("<Button-5>")

    # ---------- LAYOUT HELPERS ----------
    def _sync_canvas_h(self, canvas, inner):
        try:
            if not canvas.winfo_exists() or not inner.winfo_exists(): return
            h = inner.winfo_reqheight()
            if h > 0 and canvas.winfo_height() != h:
                canvas.configure(height=h)
        except tk.TclError: pass

    def _relayout_wrap(self, wrap):
        try:
            if not wrap.winfo_exists() or getattr(wrap, "_laying_out", False):
                return
            w = wrap.winfo_width()
            if w <= 1: return
            children = wrap.winfo_children()
            if getattr(wrap, "_lw", -1) == w and getattr(wrap, "_lc", -1) == len(children):
                return
            wrap._laying_out = True
            wrap._lw = w
            wrap._lc = len(children)
            for child in children:
                child.update_idletasks()
            cw = max((c.winfo_reqwidth() for c in children), default=0)
            ch = max((c.winfo_reqheight() for c in children), default=0)
            x = 0; y = 0; row_h = 0
            for child in children:
                if x + cw > w and x > 0:
                    x = 0; y += row_h + 6; row_h = 0
                child.place(x=x, y=y, width=cw, height=ch)
                x += cw + 6; row_h = ch
            total = (y + row_h) if children else 0
            if abs(wrap.winfo_height() - total) > 1:
                wrap.configure(height=total)
        except tk.TclError:
            pass
        finally:
            try:
                if wrap.winfo_exists():
                    wrap._laying_out = False
            except tk.TclError:
                pass

    def make_hscroll(self, parent, height_hint=320):
        outer = tk.Frame(parent, bg="#ecf0f1")
        outer.pack(fill="x", padx=10, pady=6)
        canvas = tk.Canvas(outer, bg="#ecf0f1", highlightthickness=0, height=height_hint)
        hsb = tk.Scrollbar(outer, orient="horizontal", command=canvas.xview)
        canvas.configure(xscrollcommand=hsb.set)
        canvas.pack(fill="x", expand=True)
        hsb.pack(fill="x")
        inner = tk.Frame(canvas, bg="#ecf0f1")
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas._sync_job = None

        def _on_inner_config(e):
            try:
                if not canvas.winfo_exists(): return
                canvas.configure(scrollregion=canvas.bbox("all"))
                if canvas._sync_job is not None:
                    self.root.after_cancel(canvas._sync_job)
                canvas._sync_job = self.root.after_idle(
                    lambda: self._sync_canvas_h(canvas, inner)
                )
            except tk.TclError:
                pass

        inner.bind("<Configure>", _on_inner_config)
        canvas.bind("<Shift-MouseWheel>",
                    lambda e: canvas.xview_scroll(int(-1 * (e.delta / 120)), "units"))
        return inner

    # ---------- UI ----------
    def build_ui(self):
        header = tk.Frame(self.root, bg="#2c3e50", height=122)
        header.pack(fill="x")
        header.pack_propagate(False)

        lang_row = tk.Frame(header, bg="#2c3e50")
        lang_row.pack(fill="x", padx=15, pady=(4, 0))
        tk.Label(lang_row, text="语言 Yǔyán / 言語", font=("Segoe UI", 9),
                 fg="#ecf0f1", bg="#2c3e50").pack(side="left")

        self.warning_label = RubyText(lang_row, self.lang, "", "",
                                      font=("Microsoft YaHei", 11, "bold"),
                                      fg="#f39c12", bg="#2c3e50", justify="center")
        self.warning_label.pack(side="left", padx=20)

        self.lang_btns = {}
        for key, label in (("zh", "中文"), ("ja", "日本語")):
            b = tk.Button(lang_row, text=label, font=("Segoe UI", 9, "bold"),
                          fg="white", relief="raised", bd=1, width=7,
                          command=lambda k=key: self.set_language(k))
            b.pack(side="right", padx=1)
            self.lang_btns[key] = b
        self._update_lang_buttons()

        body = tk.Frame(header, bg="#2c3e50")
        body.pack(fill="x")

        mf = tk.Frame(body, bg="#2c3e50")
        mf.pack(side="left", padx=15, pady=4)
        self.money_title = RubyText(mf, self.lang, "💰 钱 Qián", "💰 お<金|かね>",
                                    font=("Segoe UI", 10), fg="#ecf0f1",
                                    bg="#2c3e50", justify="left")
        self.money_title.pack(anchor="w")
        self.money_label = RubyText(mf, self.lang, format_money(self.money, "zh"),
                                    format_money(self.money, "ja"),
                                    font=("Segoe UI", 22, "bold"), fg="#f1c40f",
                                    bg="#2c3e50", justify="left", pad=6)
        self.money_label.pack(anchor="w")

        hf = tk.Frame(body, bg="#2c3e50")
        hf.pack(side="left", padx=20, pady=4)
        self.hunger_title = RubyText(hf, self.lang, "饥饿 Jī'è", "<空腹|くうふく>",
                                     font=("Segoe UI", 9), fg="#ecf0f1",
                                     bg="#2c3e50", justify="left")
        self.hunger_title.pack(anchor="w")
        self.hunger_bar = tk.Canvas(hf, width=210, height=20, bg="#34495e", highlightthickness=0)
        self.hunger_bar.pack()
        self.hunger_rect = self.hunger_bar.create_rectangle(0, 0, 210, 20, fill="#e74c3c", outline="")
        self.hunger_text = self.hunger_bar.create_text(105, 10, text="", fill="white",
                                                       font=("Segoe UI", 10, "bold"))

        tf = tk.Frame(body, bg="#2c3e50")
        tf.pack(side="left", padx=20, pady=4)
        self.thirst_title = RubyText(tf, self.lang, "口渴 Kǒukě", "<喉|のど>の<渇|かわ>き",
                                     font=("Segoe UI", 9), fg="#ecf0f1",
                                     bg="#2c3e50", justify="left")
        self.thirst_title.pack(anchor="w")
        self.thirst_bar = tk.Canvas(tf, width=210, height=20, bg="#34495e", highlightthickness=0)
        self.thirst_bar.pack()
        self.thirst_rect = self.thirst_bar.create_rectangle(0, 0, 210, 20, fill="#3498db", outline="")
        self.thirst_text = self.thirst_bar.create_text(105, 10, text="", fill="white",
                                                       font=("Segoe UI", 10, "bold"))

        timef = tk.Frame(body, bg="#2c3e50")
        timef.pack(side="right", padx=15, pady=4)
        self.time_title = RubyText(timef, self.lang,
                                   "⏱ 时间 Shíjiān（分钟 fēnzhōng）",
                                   "⏱ <時間|じかん>（<分|ふん>）",
                                   font=("Segoe UI", 10), fg="#ecf0f1",
                                   bg="#2c3e50", justify="right")
        self.time_title.pack(anchor="e")
        self.time_label = RubyText(timef, self.lang, "0", "0",
                                   font=("Segoe UI", 22, "bold"), fg="#2ecc71",
                                   bg="#2c3e50", justify="right", pad=6)
        self.time_label.pack(anchor="e")

        cf = tk.Frame(self.root, bg="#ecf0f1")
        cf.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(cf, bg="#ecf0f1", highlightthickness=0)
        sb = tk.Scrollbar(cf, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.content = tk.Frame(self.canvas, bg="#ecf0f1")
        self.cwin = self.canvas.create_window((0, 0), window=self.content, anchor="nw")
        self.content.bind("<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>",
            lambda e: self.canvas.itemconfig(self.cwin, width=e.width))
        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)
        self.canvas.bind("<Destroy>", self._unbind_mousewheel)

    # ---------- CARDS ----------
    def make_shop_card(self, parent, key, base_price, stock):
        item = ITEMS[key]
        prep = PREP.get(key, 0)
        mala_eligible = key in MALA_ITEMS
        mala_on = self._is_mala(key)
        effective_price = base_price + (MALA_PRICE if mala_on else 0)
        lang = self.lang

        card = tk.Frame(parent, bg="white", relief="ridge", bd=2, padx=6, pady=6)

        img = self.get_image(key)
        if img:
            lbl = tk.Label(card, image=img, bg="white")
            lbl.image = img
            lbl.pack(pady=(2, 2))
        else:
            tk.Label(card, text=item["emoji"], font=("Segoe UI Emoji", 34),
                     bg="white").pack(pady=(4, 2))

        RubyText(card, lang, item["zh"], item["ja"], py=item["py"],
                 font=("Microsoft YaHei", 15, "bold"), fg="#2c3e50", bg="white",
                 py_font=("Segoe UI", 10, "italic"), py_fg="#7f8c8d").pack()

        if prep > 0:
            RubyText(card, lang, f"🔥 需 Xū {prep} 回合 Huíhé",
                     f"🔥 <必要|ひつよう> {prep} ターン",
                     font=("Microsoft YaHei", 9, "bold"),
                     fg="#c0392b", bg="white").pack(pady=(2, 0))

        RubyText(card, lang, format_money(effective_price, "zh"),
                 format_money(effective_price, "ja"),
                 font=("Segoe UI", 13, "bold"), fg="#c0392b", bg="white").pack(pady=(4, 0))

        if mala_eligible:
            if lang == "ja":
                mala_text = f"🌶️ 唐辛子 +{format_money(MALA_PRICE, 'ja')}"
            else:
                mala_text = "🌶️ 麻辣 Málà +2¥"
            tk.Checkbutton(card, text=mala_text,
                           variable=self._get_mala_var(key),
                           font=("Microsoft YaHei", 9, "bold"),
                           bg="white", fg="#c0392b",
                           activebackground="white", activeforeground="#c0392b",
                           selectcolor="white", cursor="hand2",
                           command=lambda k=key: self._on_mala_toggle(k)
                           ).pack(pady=(2, 0))

        if stock > 0:
            RubyButton(card, lang, "买 Mǎi", "<買|か>う",
                       command=lambda k=key, p=base_price: self.buy(k, p),
                       font=("Microsoft YaHei", 10, "bold"),
                       bg="#27ae60", fg="white").pack(side="bottom", fill="x", padx=4, pady=4)
            RubyText(card, lang, f"库存 Kùcún: {stock}", f"<在庫|ざいこ>: {stock}",
                     font=("Microsoft YaHei", 9), fg="#27ae60", bg="white"
                     ).pack(side="bottom", pady=(3, 0))
        else:
            RubyButton(card, lang, "缺货 Quēhuò", "<品切|しなぎ>れ",
                       disabled=True, font=("Microsoft YaHei", 10),
                       bg="#bdc3c7", fg="white").pack(side="bottom", fill="x", padx=4, pady=4)
            RubyText(card, lang, "缺货 Quēhuò", "<品切|しなぎ>れ",
                     font=("Microsoft YaHei", 10, "bold"),
                     fg="#e74c3c", bg="white").pack(side="bottom", pady=(2, 0))

        qty_row = tk.Frame(card, bg="white")
        qty_row.pack(side="bottom", pady=(3, 0))
        RubyText(qty_row, lang, "数量 Shùliàng:", "<数量|すうりょう>:",
                 font=("Microsoft YaHei", 9), fg="#7f8c8d", bg="white").pack(side="left")
        tk.Spinbox(qty_row, from_=1, to=6, textvariable=self._get_qty_var(key),
                   width=3, font=("Segoe UI", 10, "bold"),
                   justify="center", relief="solid", bd=1).pack(side="left", padx=(2, 0))
        return card

    def make_inventory_card(self, parent, key, count, mala):
        item = ITEMS[key]
        lang = self.lang
        card = tk.Frame(parent, bg="white", relief="ridge", bd=2, padx=6, pady=6)

        img = self.get_image(key)
        if img:
            lbl = tk.Label(card, image=img, bg="white")
            lbl.image = img
            lbl.pack(pady=(2, 2))
        else:
            tk.Label(card, text=item["emoji"], font=("Segoe UI Emoji", 34),
                     bg="white").pack(pady=(4, 2))

        RubyText(card, lang, item["zh"], item["ja"], py=item["py"],
                 font=("Microsoft YaHei", 15, "bold"), fg="#2c3e50", bg="white",
                 py_font=("Segoe UI", 10, "italic"), py_fg="#7f8c8d").pack()

        if mala:
            RubyText(card, lang, "🌶️ 麻辣 Málà", "🌶️ <唐辛子|とうがらし>",
                     font=("Microsoft YaHei", 10, "bold"),
                     fg="#c0392b", bg="white").pack(pady=(2, 0))

        if count > 1:
            RubyText(card, lang, f"×{count}", f"×{count}",
                     font=("Segoe UI", 11, "bold"),
                     fg="#c0392b", bg="white").pack(pady=(2, 0))

        h_gain = item["hunger"] + (MALA_BONUS_HUNGER if mala else 0)
        RubyText(card, lang, f"+{h_gain}🍽️  +{item['thirst']}💧",
                 f"+{h_gain}🍽️  +{item['thirst']}💧",
                 font=("Segoe UI", 9, "bold"), fg="#16a085", bg="white"
                 ).pack(pady=(4, 0))

        label_zh = "吃 Chī" if item["type"] == "food" else "喝 Hē"
        label_ja = "<食|た>べる" if item["type"] == "food" else "<飲|の>む"
        RubyButton(card, lang, label_zh, label_ja,
                   command=lambda k=key, m=mala: self.eat_inventory(k, m),
                   font=("Microsoft YaHei", 10, "bold"),
                   bg="#16a085", fg="white").pack(side="bottom", fill="x", padx=4, pady=4)
        return card

    def make_cooking_card(self, parent, idx, cook):
        item = ITEMS[cook["key"]]
        remaining = cook["remaining"]
        mala = cook.get("mala", False)
        ready = remaining <= 0
        bg = "#fffbe6" if ready else "white"
        lang = self.lang
        card = tk.Frame(parent, bg=bg, relief="ridge", bd=2, padx=6, pady=6)

        img = self.get_image(cook["key"])
        if img:
            lbl = tk.Label(card, image=img, bg=bg)
            lbl.image = img
            lbl.pack(pady=(2, 2))
        else:
            tk.Label(card, text=item["emoji"], font=("Segoe UI Emoji", 34),
                     bg=bg).pack(pady=(4, 2))

        RubyText(card, lang, item["zh"], item["ja"], py=item["py"],
                 font=("Microsoft YaHei", 15, "bold"), fg="#2c3e50", bg=bg,
                 py_font=("Segoe UI", 10, "italic"), py_fg="#7f8c8d").pack()

        if mala:
            RubyText(card, lang, "🌶️ 麻辣 Málà", "🌶️ <唐辛子|とうがらし>",
                     font=("Microsoft YaHei", 10, "bold"),
                     fg="#c0392b", bg=bg).pack(pady=(2, 0))

        h_gain = item["hunger"] + (MALA_BONUS_HUNGER if mala else 0)
        RubyText(card, lang, f"+{h_gain}🍽️  +{item['thirst']}💧",
                 f"+{h_gain}🍽️  +{item['thirst']}💧",
                 font=("Segoe UI", 9, "bold"), fg="#16a085", bg=bg).pack(pady=(4, 0))

        if ready:
            RubyText(card, lang, "✅ 准备好了 Zhǔnbèi hǎo le",
                     "✅ <準備完了|じゅんびかんりょう>",
                     font=("Microsoft YaHei", 11, "bold"),
                     fg="#27ae60", bg=bg).pack(pady=(6, 0))
            label_zh = "吃 Chī" if item["type"] == "food" else "喝 Hē"
            label_ja = "<食|た>べる" if item["type"] == "food" else "<飲|の>む"
            RubyButton(card, lang, label_zh, label_ja,
                       command=lambda i=idx: self.eat_cooking(i),
                       font=("Microsoft YaHei", 10, "bold"),
                       bg="#16a085", fg="white").pack(side="bottom", fill="x", padx=4, pady=4)
        else:
            RubyText(card, lang, f"⏳ 还需 Hái xū {remaining} 回合 Huíhé",
                     f"⏳ あと {remaining} ターン",
                     font=("Microsoft YaHei", 10, "bold"),
                     fg="#e67e22", bg=bg).pack(pady=(6, 0))
            RubyButton(card, lang, "⏳ 烹饪中 Pēngrèn zhōng",
                       "⏳ <調理中|ちょうりちゅう>",
                       disabled=True, font=("Microsoft YaHei", 10),
                       bg="#bdc3c7", fg="white").pack(side="bottom", fill="x", padx=4, pady=4)
        return card

    # ---------- REFRESH ----------
    def refresh(self, reset_scroll=False):
        lang = self.lang
        self.hunger_title.set(lang, "饥饿 Jī'è", "<空腹|くうふく>")
        self.thirst_title.set(lang, "口渴 Kǒukě", "<喉|のど>の<渇|かわ>き")
        self.time_title.set(lang, "⏱ 时间 Shíjiān（分钟 fēnzhōng）",
                            "⏱ <時間|じかん>（<分|ふん>）")

        self.money_label.set(lang, format_money(self.money, "zh"),
                             format_money(self.money, "ja"))
        self.time_label.set(lang, str(self.time), str(self.time))

        title_zh = "💰 钱 Qián"
        title_ja = "💰 お<金|かね>"
        if self.last_income:
            title_zh += f"  📹 +{format_money(self.last_income, 'zh')}"
            title_ja += f"  📹 +{format_money(self.last_income, 'ja')}"
            self.last_income = 0
        self.money_title.set(lang, title_zh, title_ja)

        w = 210
        hp = max(0, min(100, self.hunger))
        tp = max(0, min(100, self.thirst))
        self.hunger_bar.coords(self.hunger_rect, 0, 0, w * hp / 100, 20)
        self.thirst_bar.coords(self.thirst_rect, 0, 0, w * tp / 100, 20)
        self.hunger_bar.itemconfig(self.hunger_text, text=f"{int(hp)} / 100")
        self.thirst_bar.itemconfig(self.thirst_text, text=f"{int(tp)} / 100")
        self.hunger_bar.itemconfig(self.hunger_rect,
                                   fill="#e74c3c" if hp > 30 else "#8e1b0f")
        self.thirst_bar.itemconfig(self.thirst_rect,
                                   fill="#3498db" if tp > 30 else "#154360")

        warns_zh, warns_ja = [], []
        if self.hunger < 20:
            warns_zh.append("⚠ 饥饿 Jī'è!")
            warns_ja.append("⚠ <空腹|くうふく>！")
        if self.thirst < 20:
            warns_zh.append("⚠ 口渴 Kǒukě!")
            warns_ja.append("⚠ <喉|のど>の<渇|かわ>き！")
        self.warning_label.set(lang, "  ".join(warns_zh), "  ".join(warns_ja))

        if self.game_over:
            self._render_game_over()
            return

        if reset_scroll: prev_y = 0.0
        else:
            try: prev_y = self.canvas.yview()[0]
            except Exception: prev_y = 0.0

        for c in self.content.winfo_children():
            c.destroy()

        title_banner = tk.Frame(self.content, bg="#34495e", padx=15, pady=6)
        title_banner.pack(fill="x", padx=10, pady=(2, 4))
        RubyText(title_banner, lang,
                 f"🍽  {TITLE_ZH}  ·  {TITLE_PY}",
                 f"🍽  {TITLE_JA}",
                 font=("Microsoft YaHei", 16, "bold"),
                 fg="#ecf0f1", bg="#34495e", justify="left").pack(anchor="w")

        theme = THEMES[self.current_theme]
        banner = tk.Frame(self.content, bg=theme["color"], padx=15, pady=8)
        banner.pack(fill="x", padx=10, pady=(2, 4))
        RubyText(banner, lang,
                 f"{theme['emoji']}  {theme['zh']}  ·  {theme['py']}",
                 f"{theme['emoji']}  {theme['ja']}",
                 font=("Microsoft YaHei", 18, "bold"),
                 fg="#2c3e50", bg=theme["color"], justify="left").pack(anchor="w")

        RubyText(self.content, lang,
                 "菜单 Càidān   —   点击 Diǎnjī「买 Mǎi」购买 Gòumǎi",
                 "メニュー — 「<買|か>う」をクリックして<購入|こうにゅう>",
                 font=("Microsoft YaHei", 12, "bold"),
                 fg="#2c3e50", bg="#ecf0f1", justify="left"
                 ).pack(anchor="w", padx=20, pady=(10, 0))
        shop_inner = self.make_hscroll(self.content)
        for si in self.shop_items:
            self.make_shop_card(shop_inner, si["key"], si["price"], si["stock"]
                                ).pack(side="left", padx=5, pady=4, fill="y")

        RubyText(self.content, lang,
                 "你的物品 Nǐ de wùpǐn   —   未处理的订单 Wèi chǔlǐ de dìngdān",
                 "あなたの<物|もの> — <未処理|みしょり>のオーダー",
                 font=("Microsoft YaHei", 12, "bold"),
                 fg="#2c3e50", bg="#ecf0f1", justify="left"
                 ).pack(anchor="w", padx=20, pady=(10, 0))

        if not self.inventory:
            empty = tk.Frame(self.content, bg="#ecf0f1")
            empty.pack(fill="x", padx=10, pady=4)
            RubyText(empty, lang,
                     "（空）Kōng — 买些东西吧！ Mǎi xiē dōngxi ba!",
                     "（<空|から>）— なにか<買|か>いましょう！",
                     font=("Segoe UI", 10, "italic"),
                     fg="#95a5a6", bg="#ecf0f1", justify="left"
                     ).pack(anchor="w", padx=10, pady=6)
        else:
            inv_inner = self.make_hscroll(self.content)
            counts = Counter((inv["key"], inv.get("mala", False))
                             for inv in self.inventory)
            for (key, mala), n in counts.items():
                self.make_inventory_card(inv_inner, key, n, mala).pack(
                    side="left", padx=5, pady=4, fill="y")

        RubyText(self.content, lang,
                 "烹饪中 Pēngrèn zhōng   —   每回合 Měi huíhé 减 jiǎn 1 分钟 fēnzhōng",
                 "<調理中|ちょうりちゅう> — <毎|まい>ターン1<分|ぷん>マイナス",
                 font=("Microsoft YaHei", 12, "bold"),
                 fg="#2c3e50", bg="#ecf0f1", justify="left"
                 ).pack(anchor="w", padx=20, pady=(10, 0))

        if not self.cooking:
            empty = tk.Frame(self.content, bg="#ecf0f1")
            empty.pack(fill="x", padx=10, pady=4)
            RubyText(empty, lang,
                     "（没有在煮的东西）Méiyǒu zài zhǔ de dōngxi",
                     "（<調理中|ちょうりちゅう>のものはありません）",
                     font=("Segoe UI", 10, "italic"),
                     fg="#95a5a6", bg="#ecf0f1", justify="left"
                     ).pack(anchor="w", padx=10, pady=6)
        else:
            cook_inner = self.make_hscroll(self.content)
            for idx, c in enumerate(self.cooking):
                self.make_cooking_card(cook_inner, idx, c).pack(
                    side="left", padx=5, pady=4, fill="y")

        btn_wrap = tk.Frame(self.content, bg="#ecf0f1", height=50)
        btn_wrap.pack(fill="x", padx=10, pady=15)

        RubyButton(btn_wrap, lang,
                   "⏳ 等 Děng 1 分钟 Fēnzhōng  (-1🍽️ / -1💧, 随机补货 suíjī bǔhuò)",
                   "⏳ 1<分|ぷん><待|ま>つ (-1🍽️ / -1💧, ランダム<補充|ほじゅう>)",
                   command=self.do_wait_short, font=("Microsoft YaHei", 11, "bold"),
                   bg="#e67e22", fg="white").pack(side="left", padx=(0, 6))

        RubyButton(btn_wrap, lang,
                   "⏳ 等 Děng 15 分钟 Fēnzhōng  (-15🍽️ / -15💧, 一定补货 yídìng bǔhuò)",
                   "⏳ 15<分|ぷん><待|ま>つ (-15🍽️ / -15💧, <必|かなら>ず<補充|ほじゅう>)",
                   command=self.do_wait_long, font=("Microsoft YaHei", 11, "bold"),
                   bg="#f39c12", fg="white").pack(side="left", padx=(0, 6))

        inv_val = (sum(i["price"] for i in self.inventory)
                   + sum(c["price"] for c in self.cooking))
        if inv_val > 0:
            fine = max(5, round(inv_val * 0.2))
            zh_text = f"🚶 换地方 Huàn dìfang  (-5🍽️/-5💧 | 罚款 Fákuǎn: {format_money(fine, 'zh')})"
            ja_text = f"🚶 <移動|いどう>  (-5🍽️/-5💧 | <罰金|ばっきん>: {format_money(fine, 'ja')})"
            change_bg = "#c0392b"
        else:
            zh_text = "🚶 换地方 Huàn dìfang  (-5🍽️ / -5💧 | 免费 Miǎnfèi)"
            ja_text = "🚶 <移動|いどう>  (-5🍽️ / -5💧 | <無料|むりょう>)"
            change_bg = "#8e44ad"

        RubyButton(btn_wrap, lang, zh_text, ja_text,
                   command=self.do_change, font=("Microsoft YaHei", 11, "bold"),
                   bg=change_bg, fg="white").pack(side="left", padx=(0, 6))

        btn_wrap.bind("<Configure>", lambda e: self._relayout_wrap(btn_wrap))
        self.root.after_idle(lambda: self._relayout_wrap(btn_wrap))

        self._build_chat_box()
        self._build_number_helper()

        for zh, py, ja in HINTS:
            RubyText(self.content, lang, zh, ja, py=py,
                     font=("Microsoft YaHei", 10), fg="#2c3e50", bg="#ecf0f1",
                     py_font=("Segoe UI", 9, "italic"), py_fg="#7f8c8d",
                     justify="left").pack(anchor="w", padx=20)

        self.content.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.canvas.yview_moveto(prev_y)

    def _build_chat_box(self):
        lang = self.lang
        frame = tk.Frame(self.content, bg="white", relief="ridge", bd=2, padx=10, pady=8)
        frame.pack(fill="x", padx=10, pady=(8, 4))

        RubyText(frame, lang,
                 "聊天 Liáotiān   —   顾客 Gùkè / 你 Nǐ / 老板 Lǎobǎn",
                 "チャット — <客|きゃく> / あなた / <大将|たいしょう>",
                 font=("Microsoft YaHei", 13, "bold"),
                 fg="#2c3e50", bg="white", justify="left").pack(anchor="w")

        text_frame = tk.Frame(frame, bg="white")
        text_frame.pack(fill="x", pady=(6, 0))

        chat_widget = tk.Text(text_frame, height=8, wrap="word",
                              bd=0, highlightthickness=0,
                              font=("Microsoft YaHei", 10),
                              bg="#f9f9f9", fg="#2c3e50", padx=8, pady=6)
        scrollbar = tk.Scrollbar(text_frame, orient="vertical", command=chat_widget.yview)
        chat_widget.config(yscrollcommand=scrollbar.set)
        chat_widget.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        chat_widget.tag_configure("speaker_customer", foreground="#c0392b",
                                  font=("Microsoft YaHei", 10, "bold"))
        chat_widget.tag_configure("speaker_boss", foreground="#27ae60",
                                  font=("Microsoft YaHei", 10, "bold"))
        chat_widget.tag_configure("speaker_income", foreground="#d68910",
                                  font=("Microsoft YaHei", 10, "bold"))
        chat_widget.tag_configure("speaker_you", foreground="#2980b9",
                                  font=("Microsoft YaHei", 10, "bold"))
        chat_widget.tag_configure("text", foreground="#2c3e50",
                                  font=("Microsoft YaHei", 10))
        chat_widget.tag_configure("py", foreground="#7f8c8d",
                                  font=("Microsoft YaHei", 10, "italic"))

        if not self.chat_log:
            msg = "（暂无对话）Zàn wú duìhuà" if lang == "zh" else "（<会話|かいわ>なし）"
            chat_widget.insert("end", msg + "\n", "py")
        else:
            for entry in self.chat_log[-30:]:
                if len(entry) == 5:
                    sp_zh, sp_ja, zh, py, ja = entry
                else:
                    sp_zh, zh, py = entry
                    sp_ja = sp_zh
                    ja = zh
                if "顾客" in sp_zh: tag = "speaker_customer"
                elif "收入" in sp_zh: tag = "speaker_income"
                elif "你" in sp_zh: tag = "speaker_you"
                else: tag = "speaker_boss"
                if lang == "ja":
                    chat_widget.insert("end", f"{sp_ja}: ", tag)
                    chat_widget.insert("end", ruby_paren(ja) + "\n", "text")
                else:
                    chat_widget.insert("end", f"{sp_zh}: ", tag)
                    chat_widget.insert("end", zh + "  ", "text")
                    chat_widget.insert("end", py + "\n", "py")

        chat_widget.config(state="disabled")
        chat_widget.see("end")

    def _build_number_helper(self):
        lang = self.lang
        num_card = tk.Frame(self.content, bg="white", relief="ridge", bd=2,
                            padx=15, pady=12)
        num_card.pack(fill="x", padx=10, pady=(4, 15))

        RubyText(num_card, lang, "数字 Shùzì (0-1000)", "<数字|すうじ> (0-1000)",
                 font=("Microsoft YaHei", 13, "bold"),
                 fg="#2c3e50", bg="white", justify="left").pack(anchor="w")

        row = tk.Frame(num_card, bg="white")
        row.pack(anchor="w", pady=(10, 0))

        tk.Spinbox(row, from_=0, to=1000, textvariable=self.num_var,
                   width=5, font=("Segoe UI", 16, "bold"),
                   justify="center", relief="solid", bd=1).pack(side="left")

        tk.Label(row, text="  →  ", bg="white", fg="#7f8c8d",
                 font=("Segoe UI", 14)).pack(side="left")

        self.num_display_num = RubyText(row, "zh", "", "",
                                        font=("Segoe UI", 20, "bold"),
                                        fg="#c0392b", bg="white", justify="left")
        self.num_display_num.pack(side="left", padx=(6, 0))

        tk.Label(row, text="  ·  ", bg="white", fg="#bdc3c7",
                 font=("Segoe UI", 14)).pack(side="left")

        self.num_display_zh = RubyText(row, "zh", "", "",
                                       font=("Microsoft YaHei", 20, "bold"),
                                       fg="#2c3e50", bg="white", justify="left")
        self.num_display_zh.pack(side="left")

        self._update_number_helper()

    # ---------- DIALOG ----------
    def _dialog(self, title, message, buttons):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.transient(self.root)
        win.resizable(False, False)
        result = []

        def choose(value):
            result.append(value)
            win.destroy()

        tk.Label(win, text=message, font=("Microsoft YaHei", 11), justify="left",
                 wraplength=460, padx=20, pady=16).pack()
        row = tk.Frame(win)
        row.pack(pady=(0, 14))
        for label, value in buttons:
            tk.Button(row, text=label, width=12, font=("Microsoft YaHei", 10),
                      command=lambda v=value: choose(v)).pack(side="left", padx=6)
        win.bind("<Escape>", lambda e: win.destroy())
        win.wait_visibility()
        win.grab_set()
        self.root.wait_window(win)
        return result[0] if result else None

    # ---------- ACTIONS ----------
    def buy(self, key, base_price):
        if self.game_over: return
        mala = self._is_mala(key)
        unit_price = base_price + (MALA_PRICE if mala else 0)
        shop_entry = next((si for si in self.shop_items if si["key"] == key), None)
        if not shop_entry or shop_entry["stock"] <= 0: return
        try: requested = max(1, int(self._get_qty_var(key).get()))
        except (tk.TclError, ValueError): requested = 1
        qty = min(requested, shop_entry["stock"])
        affordable = int(self.money // unit_price) if unit_price > 0 else qty
        qty = min(qty, affordable)
        if qty <= 0:
            if self.lang == "ja":
                msg = (f"必要: {format_money(unit_price, 'ja')}、"
                       f"所持: {format_money(self.money, 'ja')}。お金が足りません。")
                self._dialog("お金が足りない", msg, [("OK", True)])
            else:
                self._dialog("钱不够 Qián bù gòu",
                    f"你需要 {format_money(unit_price, 'zh')}，但你只有 {format_money(self.money, 'zh')}。\n"
                    f"Nǐ xūyào {unit_price:.1f} yuán, dàn nǐ zhǐyǒu {self.money:.1f} yuán.",
                    [("好的 Hǎo de", True)])
            return
        total = unit_price * qty
        shop_entry["stock"] -= qty
        self.money -= total
        prep = PREP.get(key, 0)
        for _ in range(qty):
            entry = {"key": key, "price": unit_price, "mala": mala}
            if prep > 0: self.cooking.append({**entry, "remaining": prep})
            else: self.inventory.append(entry)
        self._add_order_chat("你 Nǐ", "あなた", key, qty)
        self.tick()
        self.refresh()

    def eat_inventory(self, key, mala):
        if self.game_over: return
        for i, inv in enumerate(self.inventory):
            if inv["key"] == key and inv.get("mala", False) == mala:
                self._apply_food(key, mala)
                self.inventory.pop(i)
                self.tick()
                self.refresh()
                return

    def eat_cooking(self, idx):
        if self.game_over: return
        if idx >= len(self.cooking): return
        c = self.cooking[idx]
        if c["remaining"] > 0: return
        mala = c.get("mala", False)
        key = c["key"]
        self.cooking.pop(idx)
        self._apply_food(key, mala)
        self.tick()
        self.refresh()

    def do_wait_short(self):
        if self.game_over: return
        self.tick(hunger_loss=1, thirst_loss=1, minutes=1)
        for si in self.shop_items:
            if si["stock"] < 6 and random.random() < 0.30:
                si["stock"] = min(6, si["stock"] + 1)
        if random.random() < 0.10 and len(self.shop_items) < 6:
            theme = THEMES[self.current_theme]
            existing = {si["key"] for si in self.shop_items}
            pool = [k for k in theme["items"] if k not in existing]
            if pool:
                key = random.choice(pool)
                lo, hi = ITEMS[key]["price"]
                price = round(random.uniform(lo, hi) * 2) / 2
                self.shop_items.append({"key": key, "price": price, "stock": random.randint(1, 3)})
        self.refresh()

    def do_wait_long(self):
        if self.game_over: return
        self.tick(hunger_loss=15, thirst_loss=15, minutes=15)
        for si in self.shop_items:
            si["stock"] = min(6, si["stock"] + random.randint(1, 4))
        if random.random() < 0.40 and len(self.shop_items) < 6:
            theme = THEMES[self.current_theme]
            existing = {si["key"] for si in self.shop_items}
            pool = [k for k in theme["items"] if k not in existing]
            if pool:
                key = random.choice(pool)
                lo, hi = ITEMS[key]["price"]
                price = round(random.uniform(lo, hi) * 2) / 2
                self.shop_items.append({"key": key, "price": price, "stock": 3})
        self.refresh()

    def do_change(self):
        if self.game_over: return
        inv_val = (sum(i["price"] for i in self.inventory)
                   + sum(c["price"] for c in self.cooking))
        if inv_val > 0:
            fine = max(5, round(inv_val * 0.2))
            if self.money < fine:
                if self.lang == "ja":
                    msg = (f"未処理のオーダーがあります。罰金は {format_money(fine, 'ja')} ですが、"
                           f"お金が足りません。先に食べてください。")
                    self._dialog("お金が足りない", msg, [("OK", True)])
                else:
                    self._dialog("罚款 Fákuǎn",
                        f"你有未处理的订单，需要支付罚款 {format_money(fine, 'zh')}，但你的钱不够。先把东西吃掉吧！\n"
                        f"Nǐ yǒu wèi chǔlǐ de dìngdān, xūyào zhīfù fákuǎn {fine} yuán, "
                        f"dàn nǐ de qián bù gòu. Xiān bǎ dōngxi chī diào ba!",
                        [("好的 Hǎo de", True)])
                return
            if self.lang == "ja":
                title = "移動"
                msg = (f"未処理のオーダーがあります。罰金は {format_money(fine, 'ja')}。移動しますか？")
                buttons = [("移動", True), ("キャンセル", False)]
            else:
                title = "换地方 Huàn dìfang"
                msg = (f"你有未处理的订单。罚款 {format_money(fine, 'zh')}。离开吗？\n"
                       f"Nǐ yǒu wèi chǔlǐ de dìngdān. Fákuǎn {fine} yuán. Líkāi ma?")
                buttons = [("离开 Líkāi", True), ("取消 Qǔxiāo", False)]
            if not self._dialog(title, msg, buttons):
                return
            self.money -= fine
        self.tick(hunger_loss=5, thirst_loss=5, minutes=5)
        self._change_location_silent()
        self.refresh()

    # ---------- GAME OVER ----------
    def _render_game_over(self):
        lang = self.lang
        for c in self.content.winfo_children():
            c.destroy()
        f = tk.Frame(self.content, bg="#ecf0f1")
        f.pack(fill="both", expand=True, pady=60)

        if self.hunger <= 0:
            reason_zh, reason_py, reason_ja = "饥饿", "jī'è", "<空腹|くうふく>"
        else:
            reason_zh, reason_py, reason_ja = "口渴", "kǒukě", "<喉|のど>の<渇|かわ>き"

        RubyText(f, lang, f"{TITLE_EN} · {TITLE_ZH} · {TITLE_PY}",
                 f"{TITLE_EN} · {TITLE_JA}",
                 font=("Microsoft YaHei", 16, "bold"),
                 fg="#34495e", bg="#ecf0f1").pack(pady=(0, 10))
        RubyText(f, lang, "游戏结束 Yóuxì jiéshù · GAME OVER",
                 "ゲームオーバー · GAME OVER",
                 font=("Microsoft YaHei", 34, "bold"),
                 fg="#c0392b", bg="#ecf0f1").pack(pady=20)
        RubyText(f, lang, f"你因{reason_zh}倒下了。 Nǐ yīn {reason_py} dǎoxià le.",
                 f"{reason_ja}で<倒|たお>れた。",
                 font=("Microsoft YaHei", 18), fg="#2c3e50", bg="#ecf0f1").pack()
        RubyText(f, lang,
                 f"存活时间 Cúnhuó shíjiān · Time Survived: {self.time} 分钟 fēnzhōng",
                 f"<生存時間|せいぞんじかん>: {self.time} <分|ぷん>",
                 font=("Microsoft YaHei", 14, "bold"),
                 fg="#2c3e50", bg="#ecf0f1").pack(pady=12)
        RubyText(f, lang,
                 f"剩余金钱 Shèngyú jīnqián · Money Left: {format_money(self.money, 'zh')}",
                 f"<残|のこ>り<金|かね>: {format_money(self.money, 'ja')}",
                 font=("Microsoft YaHei", 14, "bold"),
                 fg="#16a085", bg="#ecf0f1").pack(pady=4)

        RubyButton(f, lang, "重新开始 Chóngxīn kāishǐ · Restart",
                   "<最初|さいしょ>から · Restart",
                   command=self.restart, font=("Microsoft YaHei", 14, "bold"),
                   bg="#27ae60", fg="white").pack(pady=30)
        self.content.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.canvas.yview_moveto(0)

    def restart(self):
        self.init_state()
        self.refresh(reset_scroll=True)


def main():
    root = tk.Tk()
    FoodGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
