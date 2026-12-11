"""
Hungry Traveler · 饥饿的旅行者 · Jī'è de lǚxíngzhě
Learn Chinese by buying food & drinks.
Optional:  pip install pillow   (for images in ./images/<key>.png)
"""

import tkinter as tk
from tkinter import messagebox
import tkinter.font as tkfont
import random
import os
from collections import Counter

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


TITLE_EN = "Hungry Traveler"
TITLE_ZH = "饥饿的旅行者"
TITLE_PY = "Jī'è de lǚxíngzhě"


# ============================================================
# Selectable label (auto-expanding width)
# ============================================================
def _calc_width(text, font_tuple, pad=4):
    try:
        f = tkfont.Font(font=font_tuple)
        if not text:
            return pad
        px = f.measure(text)
        ref = max(1, f.measure("0"))
        return max(1, (px + ref - 1) // ref + pad)
    except Exception:
        return max(pad, len(text) + pad)


class SL(tk.Text):
    def __init__(self, master, text="", font=None, fg="black", bg="white",
                 justify="center", pad=4, **kw):
        if font is None:
            font = ("TkDefaultFont", 10)
        self._pad = pad
        w = _calc_width(text, font, pad)
        super().__init__(master, height=1, width=w, wrap="none",
                         bd=0, highlightthickness=0, font=font, fg=fg, bg=bg,
                         cursor="xterm", padx=1, pady=0, **kw)
        self.tag_configure("j", justify=justify)
        self.insert("1.0", text, "j")
        self.bind("<Key>", self._block_keys)

    def _block_keys(self, e):
        if (e.state & 0x4) and e.keysym.lower() in ("c", "a", "x"):
            return None
        return "break"

    def set_text(self, text):
        self.delete("1.0", "end")
        self.insert("1.0", text, "j")
        w = _calc_width(text, self.cget("font"), self._pad)
        if w > int(self.cget("width")):
            self.configure(width=w)


# ============================================================
# ITEMS
# ============================================================
ITEMS = {
    "apple":       {"zh": "苹果", "py": "píngguǒ", "en": "apple",       "type": "food",  "price": (3, 6),   "hunger": 12, "thirst": 6,  "emoji": "🍎"},
    "banana":      {"zh": "香蕉", "py": "xiāngjiāo", "en": "banana",    "type": "food",  "price": (2, 5),   "hunger": 14, "thirst": 4,  "emoji": "🍌"},
    "orange":      {"zh": "橙子", "py": "chéngzi", "en": "orange",      "type": "food",  "price": (3, 7),   "hunger": 10, "thirst": 8,  "emoji": "🍊"},
    "watermelon":  {"zh": "西瓜", "py": "xīguā", "en": "watermelon",    "type": "food",  "price": (8, 15),  "hunger": 15, "thirst": 18, "emoji": "🍉"},
    "grape":       {"zh": "葡萄", "py": "pútao", "en": "grape",         "type": "food",  "price": (10, 20), "hunger": 10, "thirst": 5,  "emoji": "🍇"},
    "pear":        {"zh": "梨", "py": "lí", "en": "pear",               "type": "food",  "price": (3, 6),   "hunger": 12, "thirst": 7,  "emoji": "🍐"},
    "strawberry":  {"zh": "草莓", "py": "cǎoméi", "en": "strawberry",   "type": "food",  "price": (15, 30), "hunger": 10, "thirst": 6,  "emoji": "🍓"},
    "carrot":      {"zh": "胡萝卜", "py": "húluóbo", "en": "carrot",    "type": "food",  "price": (2, 4),   "hunger": 8,  "thirst": 3,  "emoji": "🥕"},
    "chili":       {"zh": "辣椒", "py": "làjiāo", "en": "chili",        "type": "food",  "price": (5, 10),  "hunger": 5,  "thirst": 2,  "emoji": "🌶️"},
    "egg":         {"zh": "鸡蛋", "py": "jīdàn", "en": "egg",           "type": "food",  "price": (2, 4),   "hunger": 10, "thirst": 2,  "emoji": "🥚"},
    "chicken":     {"zh": "鸡肉", "py": "jīròu", "en": "chicken meat",  "type": "food",  "price": (10, 20), "hunger": 30, "thirst": 3,  "emoji": "🍗"},
    "pork":        {"zh": "猪肉", "py": "zhūròu", "en": "pork",         "type": "food",  "price": (12, 22), "hunger": 35, "thirst": 2,  "emoji": "🥩"},
    "rice_dish":   {"zh": "米饭", "py": "mǐfàn", "en": "rice dish",     "type": "food",  "price": (8, 15),  "hunger": 30, "thirst": 3,  "emoji": "🍚"},
    "fried_rice":  {"zh": "炒饭", "py": "chǎofàn", "en": "fried rice",  "type": "food",  "price": (12, 20), "hunger": 38, "thirst": 4,  "emoji": "🍛"},
    "noodle":      {"zh": "面条", "py": "miàntiáo", "en": "noodles",    "type": "food",  "price": (12, 22), "hunger": 40, "thirst": 8,  "emoji": "🍜"},
    "beef_noodle": {"zh": "牛肉面", "py": "niúròumiàn", "en": "beef noodles", "type": "food", "price": (18, 30), "hunger": 50, "thirst": 12, "emoji": "🍜"},
    "dumpling":    {"zh": "饺子", "py": "jiǎozi", "en": "dumplings",    "type": "food",  "price": (15, 25), "hunger": 35, "thirst": 5,  "emoji": "🥟"},
    "wonton":      {"zh": "馄饨", "py": "húntun", "en": "wonton",       "type": "food",  "price": (12, 20), "hunger": 28, "thirst": 10, "emoji": "🥟"},
    "baozi":       {"zh": "包子", "py": "bāozi", "en": "steamed bun",   "type": "food",  "price": (3, 6),   "hunger": 18, "thirst": 2,  "emoji": "🥟"},
    "youtiao":     {"zh": "油条", "py": "yóutiáo", "en": "fried dough", "type": "food",  "price": (3, 5),   "hunger": 15, "thirst": 1,  "emoji": "🥖"},
    "congee":      {"zh": "粥", "py": "zhōu", "en": "congee",           "type": "food",  "price": (5, 10),  "hunger": 20, "thirst": 15, "emoji": "🥣"},
    "tea_egg":     {"zh": "茶叶蛋", "py": "cháyèdàn", "en": "tea egg",  "type": "food",  "price": (3, 5),   "hunger": 12, "thirst": 3,  "emoji": "🥚"},
    "sushi_salmon":{"zh": "三文鱼寿司", "py": "sānwényú shòusī", "en": "salmon sushi", "type": "food", "price": (10, 18), "hunger": 12, "thirst": 2, "emoji": "🍣"},
    "sushi_tuna":  {"zh": "金枪鱼寿司", "py": "jīnqiāngyú shòusī", "en": "tuna sushi", "type": "food", "price": (10, 18), "hunger": 12, "thirst": 2, "emoji": "🍣"},
    "california_roll": {"zh": "加州卷", "py": "jiāzhōujuǎn", "en": "California roll", "type": "food", "price": (15, 25), "hunger": 20, "thirst": 3, "emoji": "🍱"},
    "miso_soup":   {"zh": "味噌汤", "py": "wèicēngtāng", "en": "miso soup", "type": "food", "price": (5, 10), "hunger": 8, "thirst": 15, "emoji": "🍲"},
    "mapo_tofu":   {"zh": "麻婆豆腐", "py": "mápó dòufu", "en": "mapo tofu", "type": "food", "price": (15, 25), "hunger": 30, "thirst": 5, "emoji": "🍲"},
    "kung_pao_chicken": {"zh": "宫保鸡丁", "py": "gōngbǎo jīdīng", "en": "kung pao chicken", "type": "food", "price": (20, 35), "hunger": 35, "thirst": 5, "emoji": "🍗"},
    "hotpot":      {"zh": "火锅", "py": "huǒguō", "en": "hotpot", "type": "food", "price": (40, 80), "hunger": 60, "thirst": 20, "emoji": "🍲"},
    "spicy_fish":  {"zh": "水煮鱼", "py": "shuǐzhǔyú", "en": "spicy fish", "type": "food", "price": (35, 60), "hunger": 45, "thirst": 15, "emoji": "🐟"},
    "chicken_skewer": {"zh": "鸡肉串", "py": "jīròuchuàn", "en": "chicken skewer", "type": "food", "price": (5, 10), "hunger": 15, "thirst": 2, "emoji": "🍢"},
    "pork_skewer": {"zh": "猪肉串", "py": "zhūròuchuàn", "en": "pork skewer", "type": "food", "price": (6, 12), "hunger": 18, "thirst": 2, "emoji": "🍢"},
    "lamb_skewer": {"zh": "羊肉串", "py": "yángròuchuàn", "en": "lamb skewer", "type": "food", "price": (8, 15), "hunger": 20, "thirst": 2, "emoji": "🍢"},
    "corn":        {"zh": "玉米", "py": "yùmǐ", "en": "corn", "type": "food", "price": (5, 10), "hunger": 18, "thirst": 5, "emoji": "🌽"},
    "eggplant":    {"zh": "茄子", "py": "qiézi", "en": "eggplant", "type": "food", "price": (8, 15), "hunger": 20, "thirst": 4, "emoji": "🍆"},
    "sour_plum":   {"zh": "酸梅汤", "py": "suānméitāng", "en": "sour plum drink", "type": "drink", "price": (5, 10), "hunger": 2, "thirst": 28, "emoji": "🥤"},
    "bread":       {"zh": "面包", "py": "miànbāo", "en": "bread", "type": "food", "price": (5, 10), "hunger": 22, "thirst": 2, "emoji": "🍞"},
    "instant_noodle": {"zh": "方便面", "py": "fāngbiànmiàn", "en": "instant noodles", "type": "food", "price": (5, 10), "hunger": 30, "thirst": 10, "emoji": "🍜"},
    "sausage":     {"zh": "香肠", "py": "xiāngcháng", "en": "sausage", "type": "food", "price": (3, 8), "hunger": 15, "thirst": 2, "emoji": "🌭"},
    "water":       {"zh": "水", "py": "shuǐ", "en": "water", "type": "drink", "price": (2, 4), "hunger": 1, "thirst": 30, "emoji": "💧"},
    "cola":        {"zh": "可乐", "py": "kělè", "en": "cola", "type": "drink", "price": (3, 6), "hunger": 2, "thirst": 25, "emoji": "🥤"},
    "milk":        {"zh": "牛奶", "py": "niúnǎi", "en": "milk", "type": "drink", "price": (5, 10), "hunger": 8, "thirst": 22, "emoji": "🥛"},
    "bubble_tea":  {"zh": "珍珠奶茶", "py": "zhēnzhū nǎichá", "en": "bubble tea", "type": "drink", "price": (12, 22), "hunger": 8, "thirst": 35, "emoji": "🧋"},
    "green_tea":   {"zh": "绿茶", "py": "lǜchá", "en": "green tea", "type": "drink", "price": (5, 12), "hunger": 1, "thirst": 25, "emoji": "🍵"},
    "oolong_tea":  {"zh": "乌龙茶", "py": "wūlóngchá", "en": "oolong tea", "type": "drink", "price": (6, 14), "hunger": 1, "thirst": 26, "emoji": "🍵"},
    "lemon_tea":   {"zh": "柠檬茶", "py": "níngméngchá", "en": "lemon tea", "type": "drink", "price": (8, 15), "hunger": 2, "thirst": 28, "emoji": "🍋"},
    "milk_tea":    {"zh": "奶茶", "py": "nǎichá", "en": "milk tea", "type": "drink", "price": (10, 18), "hunger": 5, "thirst": 30, "emoji": "🧋"},
    "orange_juice":{"zh": "橙汁", "py": "chéngzhī", "en": "orange juice", "type": "drink", "price": (8, 15), "hunger": 3, "thirst": 28, "emoji": "🧃"},
    "coffee":      {"zh": "咖啡", "py": "kāfēi", "en": "coffee", "type": "drink", "price": (10, 20), "hunger": 2, "thirst": 22, "emoji": "☕"},
    "soy_milk":    {"zh": "豆浆", "py": "dòujiāng", "en": "soy milk", "type": "drink", "price": (3, 6), "hunger": 6, "thirst": 20, "emoji": "🥛"},
}

# Prep time = number of turns (1 turn = 1 min) before the item is ready.
PREP = {
    # Fruits (raw, eaten directly)
    "apple": 0, "banana": 0, "orange": 0, "watermelon": 2, "grape": 0, "pear": 0, "strawberry": 0,
    # Raw basics
    "carrot": 0, "chili": 0, "egg": 5, "chicken": 20, "pork": 20,
    # Already-cooked dishes
    "rice_dish": 0, "fried_rice": 8, "noodle": 8, "beef_noodle": 12,
    "dumpling": 15, "wonton": 12, "baozi": 0, "youtiao": 0, "congee": 0, "tea_egg": 0,
    # Sushi (pre-made)
    "sushi_salmon": 0, "sushi_tuna": 0, "california_roll": 0, "miso_soup": 0,
    # Sichuan
    "mapo_tofu": 15, "kung_pao_chicken": 20, "hotpot": 30, "spicy_fish": 25,
    # BBQ
    "chicken_skewer": 8, "pork_skewer": 8, "lamb_skewer": 10,
    "corn": 5, "eggplant": 10,
    # Convenience store
    "bread": 0, "instant_noodle": 5, "sausage": 3,
    # Drinks
    "sour_plum": 2,
    "water": 0, "cola": 0, "milk": 0, "soy_milk": 0,
    "bubble_tea": 3, "green_tea": 2, "oolong_tea": 2,
    "lemon_tea": 3, "milk_tea": 3, "orange_juice": 2, "coffee": 3,
}


# ============================================================
# THEMES
# ============================================================
THEMES = {
    "fruit_stand": {"zh": "水果摊", "py": "shuǐguǒtān", "en": "Fruit Stand", "emoji": "🍉", "color": "#FFE4B5",
        "items": ["apple", "banana", "orange", "watermelon", "grape", "pear", "strawberry"]},
    "noodle_shop": {"zh": "面馆", "py": "miànguǎn", "en": "Noodle Shop", "emoji": "🍜", "color": "#FFDAB9",
        "items": ["noodle", "beef_noodle", "dumpling", "wonton", "fried_rice", "water"]},
    "sichuan":     {"zh": "川菜馆", "py": "chuāncàiguǎn", "en": "Sichuan Restaurant", "emoji": "🌶️", "color": "#FFA0A0",
        "items": ["mapo_tofu", "kung_pao_chicken", "hotpot", "spicy_fish", "chili", "rice_dish"]},
    "bbq":         {"zh": "烧烤摊", "py": "shāokǎotān", "en": "BBQ Stall", "emoji": "🍢", "color": "#FFA07A",
        "items": ["chicken_skewer", "pork_skewer", "lamb_skewer", "corn", "eggplant", "sour_plum"]},
    "sushi":       {"zh": "寿司店", "py": "shòusīdiàn", "en": "Sushi Shop", "emoji": "🍣", "color": "#B0E0E6",
        "items": ["sushi_salmon", "sushi_tuna", "california_roll", "miso_soup", "green_tea"]},
    "convenience": {"zh": "便利店", "py": "biànlìdiàn", "en": "Convenience Store", "emoji": "🏪", "color": "#E0FFFF",
        "items": ["water", "cola", "milk", "bread", "instant_noodle", "sausage", "egg"]},
    "tea_shop":    {"zh": "茶饮店", "py": "cháyǐndiàn", "en": "Tea Shop", "emoji": "🧋", "color": "#D8BFD8",
        "items": ["bubble_tea", "green_tea", "oolong_tea", "lemon_tea", "milk_tea"]},
    "breakfast":   {"zh": "早餐店", "py": "zǎocāndiàn", "en": "Breakfast Shop", "emoji": "🥣", "color": "#FFFACD",
        "items": ["congee", "soy_milk", "youtiao", "baozi", "tea_egg", "egg"]},
    "juice_bar":   {"zh": "果汁店", "py": "guǒzhīdiàn", "en": "Juice Bar", "emoji": "🧃", "color": "#98FB98",
        "items": ["orange_juice", "watermelon", "coffee", "milk_tea", "lemon_tea"]},
}


def load_image(key, size=(80, 80)):
    if not HAS_PIL:
        return None
    try:
        resample = Image.Resampling.LANCZOS
    except AttributeError:
        resample = Image.LANCZOS
    for ext in (".png", ".jpg", ".jpeg", ".gif", ".webp"):
        path = os.path.join("images", key + ext)
        if os.path.exists(path):
            try:
                img = Image.open(path).convert("RGBA").resize(size, resample)
                return ImageTk.PhotoImage(img)
            except Exception:
                return None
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
        stock = random.randint(1, 3)
        shop.append({"key": key, "price": price, "stock": stock})
    return shop


# ============================================================
# GAME
# ============================================================
class FoodGame:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{TITLE_EN} · {TITLE_ZH} · {TITLE_PY}")
        self.root.geometry("1280x880")
        self.root.minsize(900, 600)
        self.image_cache = {}
        self.init_state()
        self.build_ui()
        self.refresh()

    def init_state(self):
        self.money = 8000.0
        self.hunger = 100.0
        self.thirst = 100.0
        self.time = 0
        self.inventory = []   # [{"key":..., "price":...}]
        self.cooking = []     # [{"key":..., "price":..., "remaining": int}]
        self.game_over = False
        self.current_theme = None
        self.shop_items = []
        self._change_location_silent()

    def _change_location_silent(self):
        choices = [t for t in THEMES if t != self.current_theme]
        self.current_theme = random.choice(choices)
        self.shop_items = generate_shop(self.current_theme)

    def get_image(self, key):
        if key in self.image_cache:
            return self.image_cache[key]
        img = load_image(key)
        self.image_cache[key] = img
        return img

    # ---------- TIME / TURN ----------
    def tick(self, hunger_loss=1.0, thirst_loss=1.0, minutes=1):
        """Advance time. Decrements ALL cooking timers by `minutes`."""
        if self.game_over:
            return
        self.hunger -= hunger_loss
        self.thirst -= thirst_loss
        self.time += minutes
        for c in self.cooking:
            c["remaining"] = max(0, c["remaining"] - minutes)
        if self.hunger <= 0 or self.thirst <= 0:
            self.hunger = max(0.0, self.hunger)
            self.thirst = max(0.0, self.thirst)
            self.game_over = True

    # ---------- UI ----------
    def build_ui(self):
        # ===== HEADER =====
        header = tk.Frame(self.root, bg="#2c3e50", height=92)
        header.pack(fill="x")
        header.pack_propagate(False)

        mf = tk.Frame(header, bg="#2c3e50")
        mf.pack(side="left", padx=15, pady=8)
        SL(mf, "💰 钱 Qián · Money", font=("Segoe UI", 10),
           fg="#ecf0f1", bg="#2c3e50", justify="left").pack(anchor="w")
        self.money_label = SL(mf, f"{self.money:.1f}¥",
                              font=("Segoe UI", 22, "bold"),
                              fg="#f1c40f", bg="#2c3e50", justify="left", pad=6)
        self.money_label.pack(anchor="w")

        hf = tk.Frame(header, bg="#2c3e50")
        hf.pack(side="left", padx=20, pady=8)
        SL(hf, "饥饿 Jī'è · Hunger", font=("Segoe UI", 9),
           fg="#ecf0f1", bg="#2c3e50", justify="left").pack(anchor="w")
        self.hunger_bar = tk.Canvas(hf, width=210, height=20, bg="#34495e",
                                    highlightthickness=0)
        self.hunger_bar.pack()
        self.hunger_rect = self.hunger_bar.create_rectangle(0, 0, 210, 20,
                                                            fill="#e74c3c", outline="")
        self.hunger_text = self.hunger_bar.create_text(105, 10, text="", fill="white",
                                                       font=("Segoe UI", 10, "bold"))

        tf = tk.Frame(header, bg="#2c3e50")
        tf.pack(side="left", padx=20, pady=8)
        SL(tf, "口渴 Kǒukě · Thirst", font=("Segoe UI", 9),
           fg="#ecf0f1", bg="#2c3e50", justify="left").pack(anchor="w")
        self.thirst_bar = tk.Canvas(tf, width=210, height=20, bg="#34495e",
                                    highlightthickness=0)
        self.thirst_bar.pack()
        self.thirst_rect = self.thirst_bar.create_rectangle(0, 0, 210, 20,
                                                            fill="#3498db", outline="")
        self.thirst_text = self.thirst_bar.create_text(105, 10, text="", fill="white",
                                                       font=("Segoe UI", 10, "bold"))

        timef = tk.Frame(header, bg="#2c3e50")
        timef.pack(side="right", padx=15, pady=8)
        SL(timef, "⏱ 时间 Shíjiān · Time (min)", font=("Segoe UI", 10),
           fg="#ecf0f1", bg="#2c3e50", justify="right").pack(anchor="e")
        self.time_label = SL(timef, "0", font=("Segoe UI", 22, "bold"),
                             fg="#2ecc71", bg="#2c3e50", justify="right", pad=6)
        self.time_label.pack(anchor="e")

        self.warning_label = SL(header, "", font=("Microsoft YaHei", 13, "bold"),
                                fg="#f39c12", bg="#2c3e50", justify="right")
        self.warning_label.pack(side="right", padx=10)

        # ===== SCROLL CONTENT =====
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
        self.canvas.bind_all("<MouseWheel>",
            lambda e: self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

    # ---------- CARDS ----------
    def make_shop_card(self, parent, key, price, stock):
        item = ITEMS[key]
        prep = PREP.get(key, 0)
        card = tk.Frame(parent, bg="white", relief="ridge", bd=2, padx=6, pady=6)

        img = self.get_image(key)
        if img:
            lbl = tk.Label(card, image=img, bg="white")
            lbl.image = img
            lbl.pack(pady=(2, 2))
        else:
            tk.Label(card, text=item["emoji"], font=("Segoe UI Emoji", 34),
                     bg="white").pack(pady=(4, 2))

        SL(card, item["zh"], font=("Microsoft YaHei", 15, "bold"),
           fg="#2c3e50", bg="white").pack()
        SL(card, item["py"], font=("Segoe UI", 10, "italic"),
           fg="#7f8c8d", bg="white").pack()
        SL(card, item["en"], font=("Segoe UI", 9),
           fg="#95a5a6", bg="white").pack()

        if prep > 0:
            SL(card, f"🔥 需 {prep} 回合 · {prep} turns to cook",
               font=("Microsoft YaHei", 9, "bold"),
               fg="#c0392b", bg="white").pack(pady=(2, 0))

        SL(card, f"{price:.1f}¥", font=("Segoe UI", 13, "bold"),
           fg="#c0392b", bg="white").pack(pady=(4, 0))

        if stock > 0:
            SL(card, f"库存 Kùcún · Stock: {stock}",
               font=("Microsoft YaHei", 9), fg="#27ae60", bg="white").pack()
            tk.Button(card, text="买 Mǎi · Buy",
                      font=("Microsoft YaHei", 10, "bold"),
                      bg="#27ae60", fg="white", activebackground="#2ecc71",
                      relief="flat", cursor="hand2",
                      command=lambda k=key, p=price: self.buy(k, p)).pack(
                          fill="x", padx=4, pady=4)
        else:
            SL(card, "缺货 Quēhuò · Sold Out",
               font=("Microsoft YaHei", 10, "bold"),
               fg="#e74c3c", bg="white").pack(pady=(2, 0))
            tk.Button(card, text="缺货 Sold Out", state="disabled",
                      font=("Microsoft YaHei", 10)).pack(fill="x", padx=4, pady=4)
        return card

    def make_inventory_card(self, parent, key, count):
        item = ITEMS[key]
        prep = PREP.get(key, 0)
        card = tk.Frame(parent, bg="white", relief="ridge", bd=2, padx=6, pady=6)

        img = self.get_image(key)
        if img:
            lbl = tk.Label(card, image=img, bg="white")
            lbl.image = img
            lbl.pack(pady=(2, 2))
        else:
            tk.Label(card, text=item["emoji"], font=("Segoe UI Emoji", 34),
                     bg="white").pack(pady=(4, 2))

        SL(card, item["zh"], font=("Microsoft YaHei", 15, "bold"),
           fg="#2c3e50", bg="white").pack()
        SL(card, item["py"], font=("Segoe UI", 10, "italic"),
           fg="#7f8c8d", bg="white").pack()
        SL(card, item["en"], font=("Segoe UI", 9),
           fg="#95a5a6", bg="white").pack()

        if count > 1:
            SL(card, f"×{count}", font=("Segoe UI", 11, "bold"),
               fg="#c0392b", bg="white").pack(pady=(2, 0))

        SL(card, f"+{item['hunger']}🍽️  +{item['thirst']}💧",
           font=("Segoe UI", 9, "bold"), fg="#16a085", bg="white").pack(pady=(4, 0))

        if prep > 0:
            SL(card, f"🔥 需 {prep} 回合 · {prep} turns to cook",
               font=("Microsoft YaHei", 9, "bold"),
               fg="#c0392b", bg="white").pack(pady=(2, 0))
            tk.Button(card, text="🔥 准备 Zhǔnbèi · Prep",
                      font=("Microsoft YaHei", 10, "bold"),
                      bg="#e67e22", fg="white", activebackground="#f39c12",
                      relief="flat", cursor="hand2",
                      command=lambda k=key: self.start_cooking(k)).pack(
                          fill="x", padx=4, pady=4)
        else:
            label = "吃 Chī · Eat" if item["type"] == "food" else "喝 Hē · Drink"
            tk.Button(card, text=label,
                      font=("Microsoft YaHei", 10, "bold"),
                      bg="#16a085", fg="white", activebackground="#1abc9c",
                      relief="flat", cursor="hand2",
                      command=lambda k=key: self.eat_inventory(k)).pack(
                          fill="x", padx=4, pady=4)
        return card

    def make_cooking_card(self, parent, idx, cook):
        item = ITEMS[cook["key"]]
        remaining = cook["remaining"]
        ready = remaining <= 0
        card = tk.Frame(parent, bg="#fffbe6" if ready else "white",
                        relief="ridge", bd=2, padx=6, pady=6)

        img = self.get_image(cook["key"])
        if img:
            lbl = tk.Label(card, image=img, bg=card.cget("bg"))
            lbl.image = img
            lbl.pack(pady=(2, 2))
        else:
            tk.Label(card, text=item["emoji"], font=("Segoe UI Emoji", 34),
                     bg=card.cget("bg")).pack(pady=(4, 2))

        SL(card, item["zh"], font=("Microsoft YaHei", 15, "bold"),
           fg="#2c3e50", bg=card.cget("bg")).pack()
        SL(card, item["py"], font=("Segoe UI", 10, "italic"),
           fg="#7f8c8d", bg=card.cget("bg")).pack()
        SL(card, item["en"], font=("Segoe UI", 9),
           fg="#95a5a6", bg=card.cget("bg")).pack()

        if ready:
            SL(card, "✅ 准备好了 · Ready!",
               font=("Microsoft YaHei", 11, "bold"),
               fg="#27ae60", bg=card.cget("bg")).pack(pady=(6, 0))
            label = "吃 Chī · Eat" if item["type"] == "food" else "喝 Hē · Drink"
            tk.Button(card, text=label,
                      font=("Microsoft YaHei", 10, "bold"),
                      bg="#16a085", fg="white", activebackground="#1abc9c",
                      relief="flat", cursor="hand2",
                      command=lambda i=idx: self.eat_cooking(i)).pack(
                          fill="x", padx=4, pady=4)
        else:
            SL(card, f"⏳ 还需 {remaining} 回合 · {remaining} turns left",
               font=("Microsoft YaHei", 10, "bold"),
               fg="#e67e22", bg=card.cget("bg")).pack(pady=(6, 0))
            tk.Button(card, text="⏳ 烹饪中 · Cooking", state="disabled",
                      font=("Microsoft YaHei", 10)).pack(fill="x", padx=4, pady=4)
        return card

    # ---------- REFRESH ----------
    def refresh(self):
        self.money_label.set_text(f"{self.money:.1f}¥")
        self.time_label.set_text(str(self.time))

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

        warns = []
        if self.hunger < 20: warns.append("⚠ 饥饿 Jī'è!")
        if self.thirst < 20: warns.append("⚠ 口渴 Kǒukě!")
        self.warning_label.set_text("  ".join(warns))

        if self.game_over:
            self._render_game_over()
            return

        for c in self.content.winfo_children():
            c.destroy()

        # === APP TITLE BANNER ===
        title_banner = tk.Frame(self.content, bg="#34495e", padx=15, pady=8)
        title_banner.pack(fill="x", padx=10, pady=(10, 4))
        SL(title_banner,
           f"🍽  {TITLE_EN}  ·  {TITLE_ZH}  ·  {TITLE_PY}",
           font=("Microsoft YaHei", 16, "bold"),
           fg="#ecf0f1", bg="#34495e", justify="left").pack(anchor="w")

        # === THEME BANNER ===
        theme = THEMES[self.current_theme]
        banner = tk.Frame(self.content, bg=theme["color"], padx=15, pady=10)
        banner.pack(fill="x", padx=10, pady=(4, 4))
        SL(banner,
           f"{theme['emoji']}  {theme['zh']}  ·  {theme['py']}  ·  {theme['en']}",
           font=("Microsoft YaHei", 18, "bold"),
           fg="#2c3e50", bg=theme["color"], justify="left").pack(anchor="w")

        # === SHOP ===
        SL(self.content, "菜单 Càidān · Menu   —   点击「买 Mǎi」购买  ·  Click Buy to purchase",
           font=("Microsoft YaHei", 12, "bold"),
           fg="#2c3e50", bg="#ecf0f1", justify="left").pack(anchor="w", padx=20, pady=(12, 0))

        shop_row = tk.Frame(self.content, bg="#ecf0f1")
        shop_row.pack(fill="x", padx=10, pady=6)
        for si in self.shop_items:
            self.make_shop_card(shop_row, si["key"], si["price"], si["stock"]).pack(
                side="left", padx=5, pady=4, anchor="n")

        # === INVENTORY ===
        SL(self.content, "你的物品 Nǐ de wùpǐn · Your Items   —   未处理的订单 Wèi chǔlǐ de dìngdān · Pending Orders",
           font=("Microsoft YaHei", 12, "bold"),
           fg="#2c3e50", bg="#ecf0f1", justify="left").pack(anchor="w", padx=20, pady=(15, 0))

        inv_row = tk.Frame(self.content, bg="#ecf0f1")
        inv_row.pack(fill="x", padx=10, pady=6)

        if not self.inventory:
            SL(inv_row, "（空）Kōng · Empty — 买些东西吧！ Mǎi xiē dōngxi ba! · Buy something!",
               font=("Segoe UI", 10, "italic"),
               fg="#95a5a6", bg="#ecf0f1", justify="left").pack(anchor="w", padx=10, pady=10)
        else:
            counts = Counter(inv["key"] for inv in self.inventory)
            for key, n in counts.items():
                self.make_inventory_card(inv_row, key, n).pack(
                    side="left", padx=5, pady=4, anchor="n")

        # === COOKING ===
        SL(self.content, "烹饪中 Pēngrèn zhōng · Cooking   —   每回合减少 1 分钟  ·  Loses 1 min per turn",
           font=("Microsoft YaHei", 12, "bold"),
           fg="#2c3e50", bg="#ecf0f1", justify="left").pack(anchor="w", padx=20, pady=(15, 0))

        cook_row = tk.Frame(self.content, bg="#ecf0f1")
        cook_row.pack(fill="x", padx=10, pady=6)

        if not self.cooking:
            SL(cook_row, "（没有在煮的东西）Méiyǒu zài zhǔ de dōngxi · Nothing cooking.",
               font=("Segoe UI", 10, "italic"),
               fg="#95a5a6", bg="#ecf0f1", justify="left").pack(anchor="w", padx=10, pady=10)
        else:
            for idx, c in enumerate(self.cooking):
                self.make_cooking_card(cook_row, idx, c).pack(
                    side="left", padx=5, pady=4, anchor="n")

        # === ACTION BUTTONS ===
        btn_row = tk.Frame(self.content, bg="#ecf0f1")
        btn_row.pack(fill="x", padx=10, pady=20)

        tk.Button(btn_row,
                  text="⏳ 等 1 分钟 Děng 1 fēnzhōng · Wait 1 min  (-1🍽️ / -1💧 / +1 min)",
                  font=("Microsoft YaHei", 11, "bold"),
                  bg="#e67e22", fg="white", activebackground="#f39c12",
                  relief="flat", padx=12, pady=8, cursor="hand2",
                  command=self.do_wait_short).pack(side="left", padx=6)

        tk.Button(btn_row,
                  text="⏳ 等 15 分钟 Děng 15 fēnzhōng · Wait 15 min  (-3🍽️ / -3💧 / +15 min, restock)",
                  font=("Microsoft YaHei", 11, "bold"),
                  bg="#f39c12", fg="white", activebackground="#f1c40f",
                  relief="flat", padx=12, pady=8, cursor="hand2",
                  command=self.do_wait_long).pack(side="left", padx=6)

        inv_val = (sum(i["price"] for i in self.inventory)
                   + sum(c["price"] for c in self.cooking))
        if inv_val > 0:
            fine = max(5, round(inv_val * 0.2))
            change_text = f"🚶 换地方 Huàn dìfang · Change Location  (-5🍽️/-5💧 | 罚款 Fákuǎn Fine: {fine}¥)"
            change_bg = "#c0392b"
        else:
            change_text = "🚶 换地方 Huàn dìfang · Change Location  (-5🍽️ / -5💧 | 免费 Miǎnfèi Free)"
            change_bg = "#8e44ad"

        tk.Button(btn_row, text=change_text,
                  font=("Microsoft YaHei", 11, "bold"),
                  bg=change_bg, fg="white", activebackground="#6c3483",
                  relief="flat", padx=12, pady=8, cursor="hand2",
                  command=self.do_change).pack(side="left", padx=6)

        SL(self.content,
           "每回合 Turn = −1 饥饿 Jī'è / −1 口渴 Kǒukě / +1 分钟 Fēnzhōng.  "
           "需准备的食物在「烹饪中 Cooking」区倒数回合，归 0 后才能吃。  "
           "饥饿或口渴到 0 → 游戏结束 Yóuxì jiéshù · GAME OVER.",
           font=("Microsoft YaHei", 9), fg="#7f8c8d", bg="#ecf0f1",
           justify="left").pack(anchor="w", padx=20, pady=(0, 15))

        self.content.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    # ---------- ACTIONS ----------
    def buy(self, key, price):
        if self.game_over: return
        if self.money < price:
            messagebox.showwarning(
                "钱不够 Qián bù gòu · Not Enough Money",
                f"你需要 Nǐ xūyào {price:.1f}¥，但你只有 dàn nǐ zhǐyǒu {self.money:.1f}¥.\n"
                f"You need {price:.1f}¥ but only have {self.money:.1f}¥.")
            return
        for si in self.shop_items:
            if si["key"] == key and si["stock"] > 0:
                si["stock"] -= 1
                self.money -= price
                self.inventory.append({"key": key, "price": price})
                self.tick()
                self.refresh()
                return

    def start_cooking(self, key):
        if self.game_over: return
        for i, inv in enumerate(self.inventory):
            if inv["key"] == key:
                item = self.inventory.pop(i)
                prep = PREP.get(item["key"], 0)
                self.cooking.append({
                    "key": item["key"],
                    "price": item["price"],
                    "remaining": prep,
                })
                self.tick()   # 1 turn passes; ALL cooking timers -1
                self.refresh()
                return

    def eat_inventory(self, key):
        if self.game_over: return
        for i, inv in enumerate(self.inventory):
            if inv["key"] == key:
                item = ITEMS[key]
                self.hunger = min(100.0, self.hunger + item["hunger"])
                self.thirst = min(100.0, self.thirst + item["thirst"])
                self.inventory.pop(i)
                self.tick()
                self.refresh()
                return

    def eat_cooking(self, idx):
        if self.game_over: return
        if idx >= len(self.cooking): return
        c = self.cooking[idx]
        if c["remaining"] > 0: return
        item = ITEMS[c["key"]]
        self.cooking.pop(idx)   # remove first, so this tick doesn't affect it
        self.hunger = min(100.0, self.hunger + item["hunger"])
        self.thirst = min(100.0, self.thirst + item["thirst"])
        self.tick()
        self.refresh()

    def do_wait_short(self):
        if self.game_over: return
        self.tick(hunger_loss=1, thirst_loss=1, minutes=1)
        self.refresh()

    def do_wait_long(self):
        if self.game_over: return
        self.tick(hunger_loss=3, thirst_loss=3, minutes=15)
        for si in self.shop_items:
            if si["stock"] == 0 and random.random() < 0.8:
                si["stock"] = random.randint(1, 2)
            elif si["stock"] > 0 and random.random() < 0.4:
                si["stock"] = min(3, si["stock"] + 1)
        if random.random() < 0.35 and len(self.shop_items) < 6:
            theme = THEMES[self.current_theme]
            existing = {si["key"] for si in self.shop_items}
            pool = [k for k in theme["items"] if k not in existing]
            if pool:
                key = random.choice(pool)
                lo, hi = ITEMS[key]["price"]
                price = round(random.uniform(lo, hi) * 2) / 2
                self.shop_items.append(
                    {"key": key, "price": price, "stock": random.randint(1, 3)})
        self.refresh()

    def do_change(self):
        if self.game_over: return
        inv_val = (sum(i["price"] for i in self.inventory)
                   + sum(c["price"] for c in self.cooking))
        if inv_val > 0:
            fine = max(5, round(inv_val * 0.2))
            if self.money < fine:
                messagebox.showwarning(
                    "罚款 Fákuǎn · Fine",
                    f"你有未处理的订单，需要支付罚款 {fine}¥，但你钱不够。\n"
                    f"You have pending orders and the fine is {fine}¥, "
                    f"but you can't afford it.\n\n"
                    f"先把你的东西吃掉吧！ · Eat your items first!")
                return
            if not messagebox.askyesno(
                    "换地方 Huàn dìfang · Change Location",
                    f"你有未处理的订单。罚款: {fine}¥\n\n"
                    f"You have pending orders. Fine: {fine}¥\n\n"
                    f"离开吗？ · Leave anyway?"):
                return
            self.money -= fine
        self.tick(hunger_loss=5, thirst_loss=5, minutes=1)
        self._change_location_silent()
        self.refresh()

    # ---------- GAME OVER ----------
    def _render_game_over(self):
        for c in self.content.winfo_children():
            c.destroy()
        f = tk.Frame(self.content, bg="#ecf0f1")
        f.pack(fill="both", expand=True, pady=60)
        reason_zh = "饥饿 Jī'è" if self.hunger <= 0 else "口渴 Kǒukě"
        reason_en = "hunger" if self.hunger <= 0 else "thirst"

        SL(f, f"{TITLE_EN} · {TITLE_ZH} · {TITLE_PY}",
           font=("Microsoft YaHei", 16, "bold"),
           fg="#34495e", bg="#ecf0f1").pack(pady=(0, 10))
        SL(f, "游戏结束 Yóuxì jiéshù · GAME OVER",
           font=("Microsoft YaHei", 34, "bold"),
           fg="#c0392b", bg="#ecf0f1").pack(pady=20)
        SL(f, f"你因{reason_zh}倒下了。 Nǐ yīn {reason_en} dǎoxià le.",
           font=("Microsoft YaHei", 18), fg="#2c3e50", bg="#ecf0f1").pack()
        SL(f, f"You collapsed from {reason_en}.",
           font=("Segoe UI", 14), fg="#7f8c8d", bg="#ecf0f1").pack(pady=6)
        SL(f, f"存活时间 Cúnhuó shíjiān · Time Survived: {self.time} 分钟 fēnzhōng",
           font=("Microsoft YaHei", 14, "bold"),
           fg="#2c3e50", bg="#ecf0f1").pack(pady=12)
        SL(f, f"剩余金钱 Shèngyú jīnqián · Money Left: {self.money:.1f}¥",
           font=("Microsoft YaHei", 14, "bold"),
           fg="#16a085", bg="#ecf0f1").pack(pady=4)

        tk.Button(f, text="重新开始 Chóngxīn kāishǐ · Restart",
                  font=("Microsoft YaHei", 14, "bold"),
                  bg="#27ae60", fg="white", activebackground="#2ecc71",
                  relief="flat", padx=24, pady=10, cursor="hand2",
                  command=self.restart).pack(pady=30)
        self.content.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def restart(self):
        self.init_state()
        self.refresh()


def main():
    root = tk.Tk()
    FoodGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()