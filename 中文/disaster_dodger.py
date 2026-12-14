#!/usr/bin/env python3
"""
逃难者 v1.1 — Disaster Dodger.

- 9 landmarks (1 each, ALL visible from start):
  酒店 火车站 医院 银行 公园 地铁站 博物馆 餐厅 机场.
- 12 disasters: typhoon, tornado, robbers×2, gangsters×2,
  car crash×2, volcano, earthquake, robber's den, site collapse.
- Each disaster has a 3×3 kill zone (Chebyshev ≤ 1).
- Disasters visible only within 7×7 FOV of player.
- Ask local (问路): warns about disasters within 20 cells of player,
  each described relative to its nearest landmark.
- Score = turns survived. Endless survival.
- Recovery: restaurant +50/55cd, hotel +150/155cd,
  hospital revive/155cd (teleport to hospital, half stamina).
- All text pinyin-tagged; selectable for copy.
"""

import tkinter as tk
from tkinter import font as tkfont
import random
import os

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

GRID    = 60
CELL    = 10
MARGIN  = 30
STAMINA = 200
FOV_R   = 3
WARN_RADIUS = 20

REST_RECOVER    = 50
HOTEL_RECOVER   = 150
REST_COOLDOWN   = 55
HOTEL_COOLDOWN  = 155
REVIVE_COOLDOWN = 155
REVIVE_RADIUS   = 10
REVIVE_STAMINA  = STAMINA // 2

MAP_W = GRID * CELL
MAP_H = GRID * CELL

LANDMARK_DEFS = [
    ("酒店",   "jiǔdiàn",    "Hotel",         "#e74c3c", "hotel"),
    ("火车站", "huǒchēzhàn", "Train Station", "#f39c12", "train_station"),
    ("医院",   "yīyuàn",     "Hospital",      "#16a085", "hospital"),
    ("银行",   "yínháng",    "Bank",          "#2980b9", "bank"),
    ("公园",   "gōngyuán",   "Park",          "#27ae60", "park"),
    ("地铁站", "dìtiězhàn",  "Subway",        "#d35400", "subway"),
    ("博物馆", "bówùguǎn",   "Museum",        "#8e44ad", "museum"),
    ("餐厅",   "cāntīng",    "Restaurant",    "#c0392b", "restaurant"),
    ("机场",   "jīchǎng",    "Airport",       "#34495e", "airport"),
]

DISASTER_DEFS = [
    ("台风",     "táifēng",        "Typhoon",       "#2980b9", "typhoon",       True,  3),
    ("龙卷风",   "lóngjuǎnfēng",   "Tornado",       "#7f8c8d", "tornado",       True,  2),
    ("强盗",     "qiángdào",       "Robber",        "#8e44ad", "robber",        True,  4),
    ("黑帮",     "hēibāng",        "Gangster",      "#2c3e50", "gangster",      True,  4),
    ("车祸",     "chēhuò",         "Car Crash",     "#e67e22", "car_crash",     True,  1),
    ("火山",     "huǒshān",        "Volcano",       "#c0392b", "volcano",       False, 0),
    ("地震",     "dìzhèn",         "Earthquake",    "#7f8c8d", "earthquake",    False, 0),
    ("贼窝",     "zéiwō",          "Robber's Den",  "#8e44ad", "robbers_den",   False, 0),
    ("工地塌方", "gōngdì tāfāng",  "Site Collapse", "#f39c12", "site_collapse", False, 0),
]

DISASTER_QUOTA = {
    "台风": 1, "龙卷风": 1,
    "强盗": 2, "黑帮": 2, "车祸": 2,
    "火山": 1, "地震": 1,
    "贼窝": 1, "工地塌方": 1,
}

LM_PY = {lm[0]: lm[1] for lm in LANDMARK_DEFS}
DIS_PY = {d[0]: d[1] for d in DISASTER_DEFS}

CARD_PY = {"北": "běi", "南": "nán", "东": "dōng", "西": "xī",
           "东北": "dōngběi", "西北": "xīběi",
           "东南": "dōngnán", "西南": "xīnán", "": ""}

DIST_PY = {
    "就在旁边": "jiù zài pángbiān",
    "隔壁就是": "gébi jiù shì",
    "正对着": "zhèng duìzhe",
    "很近": "hěn jìn",
    "不太远": "bù tài yuǎn",
    "一会儿就到": "yīhuìr jiù dào",
    "走几分钟": "zǒu jǐ fēnzhōng",
    "有一小段路": "yǒu yī xiǎo duàn lù",
    "不算太远": "bù suàn tài yuǎn",
    "走一段路": "zǒu yī duàn lù",
    "有点距离": "yǒudiǎn jùlí",
    "得走一会儿": "děi zǒu yīhuìr",
    "有点远": "yǒudiǎn yuǎn",
    "挺远的": "tǐng yuǎn de",
    "要走一阵子": "yào zǒu yīzhènzi",
}

DIRS = {
    "up":       ("↑ 前",  "qián",      0,  1),
    "down":     ("↓ 后",  "hòu",       0, -1),
    "left":     ("← 左",  "zuǒ",      -1,  0),
    "right":    ("→ 右",  "yòu",       1,  0),
    "up-left":  ("↖ 左上", "zuǒshàng", -1,  1),
    "up-right": ("↗ 右上", "yòushàng",  1,  1),
    "dn-left":  ("↙ 左下", "zuǒxià",   -1, -1),
    "dn-right": ("↘ 右下", "yòuxià",    1, -1),
}


def chebyshev(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))

def to_screen(gx, gy):
    return (MARGIN + gx * CELL + CELL / 2,
            MARGIN + (GRID - 1 - gy) * CELL + CELL / 2)

def pick_dist_phrase(dist):
    if dist <= 2:  return random.choice(["就在旁边", "隔壁就是", "正对着"])
    if dist <= 6:  return random.choice(["很近", "不太远", "一会儿就到"])
    if dist <= 12: return random.choice(["走几分钟", "有一小段路", "不算太远"])
    if dist <= 20: return random.choice(["走一段路", "有点距离", "得走一会儿"])
    return random.choice(["有点远", "挺远的", "要走一阵子"])


class Landmark:
    __slots__ = ("type", "pos")
    def __init__(self, lm_type, pos):
        self.type = lm_type
        self.pos = pos

class Disaster:
    __slots__ = ("type", "pos", "moving", "speed", "acc", "seen")
    def __init__(self, d_type, pos, moving, speed):
        self.type = d_type
        self.pos = pos
        self.moving = moving
        self.speed = speed
        self.acc = 0
        self.seen = False


def generate_world():
    all_cells = [(x, y) for x in range(GRID) for y in range(GRID)]
    for _ in range(2000):
        player = random.choice(all_cells)

        lm_positions = []
        lm_list = []
        ok = True
        for cn, py, en, color, drawable in LANDMARK_DEFS:
            placed = None
            for _ in range(300):
                c = random.choice(all_cells)
                if c == player: continue
                if chebyshev(c, player) < 4: continue
                if any(chebyshev(c, lp) < 3 for lp in lm_positions): continue
                placed = c
                break
            if placed is None:
                ok = False; break
            lm_list.append(Landmark(cn, placed))
            lm_positions.append(placed)
        if not ok: continue

        dis_positions = []
        dis_list = []
        for cn, py, en, color, drawable, moving, speed in DISASTER_DEFS:
            count = DISASTER_QUOTA[cn]
            for _ in range(count):
                placed = None
                for _ in range(300):
                    c = random.choice(all_cells)
                    if c == player: continue
                    if chebyshev(c, player) < 5: continue
                    if any(chebyshev(c, lp) < 4 for lp in lm_positions): continue
                    if any(chebyshev(c, dp) < 4 for dp in dis_positions): continue
                    placed = c
                    break
                if placed is None:
                    ok = False; break
                dis_list.append(Disaster(cn, placed, moving, speed))
                dis_positions.append(placed)
            if not ok: break
        if not ok: continue

        return {"player": player, "landmarks": lm_list, "disasters": dis_list}
    raise RuntimeError("Could not generate world")


def cardinal_cn(dx, dy):
    """Simplified cardinal for landmark→disaster descriptions."""
    if dx == 0 and dy == 0:
        return ""
    parts = []
    if dx > 0: parts.append("东")
    elif dx < 0: parts.append("西")
    if dy > 0: parts.append("北")
    elif dy < 0: parts.append("南")
    return "".join(parts)


def load_sprite_images(defs, base_dir, target):
    images = {}
    for entry in defs:
        cn, py, en = entry[0], entry[1], entry[2]
        en_fn = en.lower().replace(" ", "_").replace("'", "") + ".png"
        candidates = [
            os.path.join(base_dir, en_fn),
            os.path.join(base_dir, f"{cn}.png"),
            os.path.join(base_dir, f"{py}.png"),
        ]
        img = None
        for path in candidates:
            if not os.path.exists(path): continue
            try:
                if HAS_PIL:
                    pil_img = Image.open(path).convert("RGBA")
                    pil_img = pil_img.resize((target, target), Image.LANCZOS)
                    img = ImageTk.PhotoImage(pil_img)
                else:
                    raw = tk.PhotoImage(file=path)
                    w = raw.width()
                    if w > target:
                        factor = max(1, round(w / target))
                        raw = raw.subsample(factor)
                    img = raw
                break
            except Exception as e:
                print(f"Failed to load {path}: {e}")
        if img is None:
            print(f"[img] No image for {cn} ({en}) in {base_dir}")
        images[cn] = img
    return images


def make_selectable(parent, text="", font=None, bg="white", fg="black",
                    multiline=False, height=1, width=None):
    if multiline:
        w = tk.Text(parent, font=font, bg=bg, fg=fg, bd=0,
                    highlightthickness=0, wrap="word",
                    height=height, cursor="xterm",
                    insertwidth=0, takefocus=1)
        if width is not None: w.config(width=width)
        w.insert("1.0", text)
        w.config(state="disabled")
    else:
        w = tk.Entry(parent, font=font, bg=bg, fg=fg, bd=0,
                     highlightthickness=0, readonlybackground=bg,
                     cursor="xterm", takefocus=1)
        if width is not None: w.config(width=width)
        w.insert(0, text)
        w.config(state="readonly")
    return w


def update_selectable(w, text):
    w.config(state="normal")
    w.delete(0, "end")
    w.insert(0, text)
    w.config(state="readonly")


class App:
    def __init__(self, root):
        self.root = root
        root.title("逃难者 · Disaster Dodger")
        root.configure(bg="#f0f0f0")
        root.resizable(False, False)

        self.f_lg      = tkfont.Font(family="Arial", size=12, weight="bold")
        self.f_sm      = tkfont.Font(family="Arial", size=9)
        self.f_xs      = tkfont.Font(family="Arial", size=8)
        self.f_q       = tkfont.Font(family="Arial", size=11, weight="bold")
        self.f_btn     = tkfont.Font(family="Arial", size=9, weight="bold")
        self.f_py_tiny = tkfont.Font(family="Arial", size=7, slant="italic")

        canvas_w = MAP_W + 2 * MARGIN
        canvas_h = MAP_H + 2 * MARGIN
        self.canvas = tk.Canvas(root, width=canvas_w, height=canvas_h,
                                bg="white", highlightthickness=1,
                                highlightbackground="#aaa", takefocus=1)
        self.canvas.grid(row=0, column=0, padx=(8, 4), pady=8)

        map_vocab = tk.Frame(root, bg="#f0f0f0")
        map_vocab.grid(row=1, column=0, padx=(8, 4), pady=(0, 8), sticky="ew")
        make_selectable(map_vocab, "地图 dìtú · map",
                        font=self.f_sm, bg="#f0f0f0", fg="#555",
                        width=18).pack(anchor="center")

        self.panel = tk.Frame(root, bg="#f0f0f0", width=410, height=canvas_h)
        self.panel.grid(row=0, column=1, sticky="ns", padx=(0, 8), pady=8)
        self.panel.grid_propagate(False)

        base_dir = os.path.join(SCRIPT_DIR, "img_lost_traveler")
        sprite_size = 3 * CELL
        self.landmark_images = load_sprite_images(LANDMARK_DEFS, base_dir, sprite_size)
        self.disaster_images = load_sprite_images(DISASTER_DEFS, base_dir, sprite_size)

        self._build_panel()
        self.new_game()
        self.canvas.focus_set()

    def _build_panel(self):
        p = self.panel
        tk.Label(p, text="逃难者 Táonànzhě", font=self.f_lg,
                 bg="#f0f0f0").pack()

        tf = tk.Frame(p, bg="#fff8e1", relief="solid", bd=1)
        tf.pack(fill="x", pady=4)
        tk.Label(tf, text="存活 Cúnhuó · Survived", font=self.f_xs,
                 bg="#fff8e1", fg="#888").pack(anchor="w", padx=6, pady=(3, 0))
        self.score_entry = make_selectable(tf, "", font=self.f_q,
                                           bg="#fff8e1", fg="#000")
        self.score_entry.pack(fill="x", padx=6)
        self.score_py = make_selectable(tf, "", font=self.f_py_tiny,
                                        bg="#fff8e1", fg="#888")
        self.score_py.pack(fill="x", padx=6, pady=(0, 4))

        sf = tk.Frame(p, bg="#f0f0f0")
        sf.pack(fill="x", pady=(2, 0))
        self.stamina_var = tk.StringVar(value="")
        self.stamina_entry = tk.Entry(
            sf, textvariable=self.stamina_var, font=self.f_sm,
            bg="#f0f0f0", readonlybackground="#f0f0f0", fg="#222",
            bd=0, highlightthickness=0, state="readonly",
            cursor="xterm", takefocus=1)
        self.stamina_entry.pack(side="left", fill="x", expand=True)

        self.stamina_canvas = tk.Canvas(p, width=380, height=8,
                                        bg="#dddddd", highlightthickness=0)
        self.stamina_canvas.pack(fill="x", pady=(2, 4))

        # Ask button (below stamina, above controller — matches old layout)
        tk.Button(p, text="问路  wènlù  —  ask a local",
                  font=self.f_btn, bg="#f39c12", fg="white",
                  activebackground="#e67e22", activeforeground="white",
                  command=self.ask).pack(fill="x", pady=2)

        # Direction controller
        mf = tk.Frame(p, bg="#f0f0f0")
        mf.pack(fill="x", pady=2)
        for i in range(3):
            mf.rowconfigure(i, weight=1, uniform="r")
            mf.columnconfigure(i, weight=1, uniform="c")
        layout = [
            ("up-left", 0, 0), ("up", 0, 1), ("up-right", 0, 2),
            ("left",    1, 0), (None, 1, 1), ("right",    1, 2),
            ("dn-left", 2, 0), ("down", 2, 1), ("dn-right", 2, 2),
        ]
        for key, r, c in layout:
            if key is None:
                tk.Label(mf, text="你\nnǐ", font=self.f_xs, bg="#f1c40f",
                         relief="ridge", bd=1
                         ).grid(row=r, column=c, padx=1, pady=1, sticky="nsew")
            else:
                text, py, dx, dy = DIRS[key]
                tk.Button(mf, text=f"{text}\n{py}", font=self.f_xs,
                          bg="#3498db", fg="white", relief="raised", bd=1,
                          command=lambda k=key: self.move(k)
                          ).grid(row=r, column=c, padx=1, pady=1, sticky="nsew")

        ctrl_vocab = tk.Frame(p, bg="#f0f0f0")
        ctrl_vocab.pack(fill="x", pady=(2, 0))
        make_selectable(ctrl_vocab, "旅行 lǚxíng · travel",
                        font=self.f_sm, bg="#f0f0f0", fg="#555",
                        width=18).pack(anchor="center")

        # Log
        lf = tk.Frame(p, bg="white", relief="solid", bd=1)
        lf.pack(fill="both", expand=True, pady=4)
        self.log_widget = tk.Text(lf, wrap="word", height=7, font=self.f_sm,
                                  bg="white", bd=0, padx=6, pady=4,
                                  state="disabled", cursor="xterm",
                                  takefocus=1, insertwidth=0)
        self.log_widget.pack(fill="both", expand=True)
        self.log_widget.tag_config("sys",    foreground="#888", font=self.f_xs)
        self.log_widget.tag_config("win",    foreground="#27ae60")
        self.log_widget.tag_config("err",    foreground="#c0392b")
        self.log_widget.tag_config("revive", foreground="#16a085", font=self.f_sm)
        self.log_widget.tag_config("danger", foreground="#e74c3c", font=self.f_sm)
        self.log_widget.tag_config("py",     foreground="#999", font=self.f_py_tiny)

        tk.Button(p, text="复制记录 Fùzhì jìlù · Copy log to clipboard",
                  font=self.f_xs, command=self.copy_log
                  ).pack(fill="x", pady=(0, 3))

        # Landmark list (all 9, always visible)
        lmf = tk.Frame(p, bg="#f0f0f0")
        lmf.pack(fill="x", pady=3)
        tk.Label(lmf, text="已知地点 Yǐzhī dìdiǎn · Known landmarks (x, y)",
                 font=self.f_xs, bg="#f0f0f0", fg="#666").pack(anchor="w")
        self.lm_container = tk.Frame(lmf, bg="#f0f0f0")
        self.lm_container.pack(fill="x")
        self.lm_entries = {}

        tk.Button(p, text="重新开始 Chóngxīn kāishǐ · Restart",
                  font=self.f_sm, command=self.new_game
                  ).pack(fill="x", pady=(3, 0))

    def new_game(self):
        world = generate_world()
        self.player = world["player"]
        self.landmarks = world["landmarks"]
        self.disasters = world["disasters"]

        self.turn = 0
        self.stamina = STAMINA
        self.game_over = False

        self.rest_cooldown_until   = -1
        self.hotel_cooldown_until  = -1
        self.revive_cooldown_until = -1

        self.log_clear()
        self.log(f"你开始逃难。体力 tǐlì: {STAMINA} 步. 避开灾害。", "sys",
                 f"nǐ kāishǐ táonàn. tǐlì: {STAMINA} bù. bìkāi zāihài.")
        self.log("灾害的 3×3 区域会杀死你。存活越久分数越高。", "sys",
                 "zāihài de 3×3 qūyù huì shāsǐ nǐ. "
                 "cúnhuó yuè jiǔ fēnshù yuè gāo.")
        self.log("按「问路」让当地人告诉你附近的危险。", "sys",
                 "àn “wènlù” ràng dāngdìrén gàosu nǐ fùjìn de wēixiǎn.")

        self.update_score_panel()
        self.update_status()
        self.refresh_lm_list()
        self.draw()

    def update_score_panel(self):
        update_selectable(self.score_entry, f"{self.turn} 回合")
        update_selectable(self.score_py, f"{self.turn} huíhé · turns survived")

    def update_status(self):
        self.stamina_var.set(
            f"体力 tǐlì {self.stamina}/{STAMINA}   位置 wèizhì "
            f"({self.player[0]}, {self.player[1]})")
        self.stamina_canvas.update_idletasks()
        w = self.stamina_canvas.winfo_width() or 380
        frac = max(0, self.stamina) / STAMINA
        color = ("#27ae60" if frac > 0.5
                 else "#f39c12" if frac > 0.25 else "#e74c3c")
        self.stamina_canvas.delete("all")
        self.stamina_canvas.create_rectangle(0, 0, w * frac, 8,
                                             fill=color, outline="")

    def refresh_lm_list(self):
        # Build once per new_game / on demand
        if self.lm_entries:
            # update existing entries with cooldown suffixes
            for lm in self.landmarks:
                row_data = self.lm_entries[lm.type]
                suffix = ""
                if lm.type == "餐厅" and self.turn < self.rest_cooldown_until:
                    suffix = f" [{self.rest_cooldown_until - self.turn}]"
                elif lm.type == "酒店" and self.turn < self.hotel_cooldown_until:
                    suffix = f" [{self.hotel_cooldown_until - self.turn}]"
                elif lm.type == "医院" and self.turn < self.revive_cooldown_until:
                    suffix = f" [{self.revive_cooldown_until - self.turn}]"
                update_selectable(
                    row_data,
                    f"{lm.type} ({lm.pos[0]},{lm.pos[1]}){suffix}")
            return

        for w in self.lm_container.winfo_children():
            w.destroy()
        self.lm_entries = {}

        for lm in self.landmarks:
            row = tk.Frame(self.lm_container, bg="#f0f0f0")
            row.pack(fill="x")
            color = next(entry[3] for entry in LANDMARK_DEFS if entry[0] == lm.type)
            tk.Canvas(row, width=10, height=10, bg=color,
                      highlightthickness=0).pack(side="left", padx=(2, 3))
            e = make_selectable(row, f"{lm.type} ({lm.pos[0]},{lm.pos[1]})",
                                font=self.f_xs, bg="#f0f0f0")
            e.pack(side="left")
            make_selectable(row, LM_PY[lm.type], font=self.f_py_tiny,
                            bg="#f0f0f0", fg="#888").pack(side="left", padx=(4, 0))
            self.lm_entries[lm.type] = e

    def move(self, key):
        if self.game_over: return
        _, _, dx, dy = DIRS[key]
        self.try_move(dx, dy)

    def try_move(self, dx, dy):
        if self.game_over: return
        nx, ny = self.player[0] + dx, self.player[1] + dy
        if not (0 <= nx < GRID and 0 <= ny < GRID):
            return

        self.player = (nx, ny)
        self.stamina -= 1
        self.turn += 1

        killer = self.disaster_killer()
        if killer is not None:
            if not self.try_revive(killer):
                self.end_game(killer)
                self.draw(); self.update_status(); self.update_score_panel()
                self.refresh_lm_list()
                return

        self.move_disasters()
        self.check_disaster_fov()

        killer = self.disaster_killer()
        if killer is not None:
            if not self.try_revive(killer):
                self.end_game(killer)
                self.draw(); self.update_status(); self.update_score_panel()
                self.refresh_lm_list()
                return

        self.check_recovery()

        if self.stamina <= 0:
            if not self.try_revive("体力耗尽"):
                self.end_game("体力耗尽")
                self.draw(); self.update_status(); self.update_score_panel()
                self.refresh_lm_list()
                return

        self.draw()
        self.update_status()
        self.update_score_panel()
        self.refresh_lm_list()

    def check_disaster_fov(self):
        for d in self.disasters:
            if not d.seen and chebyshev(d.pos, self.player) <= FOV_R:
                d.seen = True
                self.log(f"发现【{d.type}】!", "danger",
                         f"fāxiàn {DIS_PY[d.type]}!")

    def disaster_killer(self):
        for d in self.disasters:
            if chebyshev(self.player, d.pos) <= 1:
                return d.type
        return None

    def try_revive(self, killer):
        if self.turn < self.revive_cooldown_until:
            return False
        for lm in self.landmarks:
            if lm.type != "医院": continue
            if chebyshev(self.player, lm.pos) <= REVIVE_RADIUS:
                self.player = lm.pos
                self.stamina = REVIVE_STAMINA
                self.revive_cooldown_until = self.turn + REVIVE_COOLDOWN
                self.log(f"医院就在附近, 医生及时赶到! 你被送回医院, 体力恢复一半。"
                         f" ({REVIVE_COOLDOWN} 步冷却) [死因: {killer}]",
                         "revive",
                         f"yīyuàn jiù zài fùjìn, yīshēng jíshí gǎndào! "
                         f"nǐ bèi sònghuí yīyuàn, tǐlì huīfù yībàn. "
                         f"({REVIVE_COOLDOWN} bù lěngquè)")
                return True
        return False

    def move_disasters(self):
        for d in self.disasters:
            if not d.moving: continue
            d.acc += 1
            if d.acc >= d.speed:
                d.acc = 0
                new_pos = self.random_disaster_step(d.pos)
                if new_pos is not None:
                    d.pos = new_pos

    def random_disaster_step(self, pos):
        dirs = [(-1, -1), (0, -1), (1, -1),
                (-1, 0),           (1, 0),
                (-1, 1),  (0, 1),  (1, 1)]
        random.shuffle(dirs)
        for dx, dy in dirs:
            nx, ny = pos[0] + dx, pos[1] + dy
            if 0 <= nx < GRID and 0 <= ny < GRID:
                return (nx, ny)
        return None

    def check_recovery(self):
        for lm in self.landmarks:
            if lm.pos != self.player: continue
            if lm.type == "餐厅":
                if self.turn >= self.rest_cooldown_until and self.stamina < STAMINA:
                    add = min(REST_RECOVER, STAMINA - self.stamina)
                    self.stamina += add
                    self.rest_cooldown_until = self.turn + REST_COOLDOWN
                    self.log(f"在餐厅吃了点东西, 体力 +{add}. "
                             f"({REST_COOLDOWN} 步冷却)", "win",
                             f"zài cāntīng chī le diǎn dōngxi, tǐlì +{add}. "
                             f"({REST_COOLDOWN} bù lěngquè)")
            elif lm.type == "酒店":
                if self.turn >= self.hotel_cooldown_until and self.stamina < STAMINA:
                    add = min(HOTEL_RECOVER, STAMINA - self.stamina)
                    self.stamina += add
                    self.hotel_cooldown_until = self.turn + HOTEL_COOLDOWN
                    self.log(f"在酒店休息了一会儿, 体力 +{add}. "
                             f"({HOTEL_COOLDOWN} 步冷却)", "win",
                             f"zài jiǔdiàn xiūxi le yīhuìr, tǐlì +{add}. "
                             f"({HOTEL_COOLDOWN} bù lěngquè)")

    def ask(self):
        """Local warns about disasters within WARN_RADIUS of the player."""
        if self.game_over: return

        nearby = [d for d in self.disasters
                  if chebyshev(d.pos, self.player) <= WARN_RADIUS]
        nearby.sort(key=lambda d: chebyshev(d.pos, self.player))
        nearby = nearby[:3]

        if not nearby:
            self.log("当地人：这里很安全，附近没有危险。", "win",
                     "dāngdìrén: zhèlǐ hěn ānquán, fùjìn méiyǒu wēixiǎn.")
            return

        parts = []
        parts_py = []
        for d in nearby:
            lm = min(self.landmarks, key=lambda L: chebyshev(L.pos, d.pos))
            dx = d.pos[0] - lm.pos[0]
            dy = d.pos[1] - lm.pos[1]
            cardinal = cardinal_cn(dx, dy)
            dist = max(abs(dx), abs(dy))
            dist_phrase = pick_dist_phrase(dist)
            dp = DIST_PY[dist_phrase]
            cp = CARD_PY[cardinal]
            dpy = DIS_PY[d.type]
            lpy = LM_PY[lm.type]

            if cardinal:
                parts.append(f"{d.type}在{lm.type}{cardinal}边，{dist_phrase}。")
                parts_py.append(f"{dpy} zài {lpy} {cp}biān, {dp}.")
            else:
                parts.append(f"{d.type}在{lm.type}那儿，{dist_phrase}。")
                parts_py.append(f"{dpy} zài {lpy} nàr, {dp}.")

        full_cn = "当地人：小心！" + " ".join(parts)
        full_py = "dāngdìrén: xiǎoxīn! " + " ".join(parts_py)
        self.log(full_cn, "danger", full_py)

    def end_game(self, killer):
        self.game_over = True
        self.log(f"你被【{killer}】击中了! 游戏结束。", "danger",
                 f"nǐ bèi {DIS_PY.get(killer, killer)} jīzhòng le! "
                 f"yóuxì jiéshù.")
        self.log(f"你存活了 {self.turn} 回合。", "sys",
                 f"nǐ cúnhuó le {self.turn} huíhé.")

    # ---------------- drawing ----------------
    def draw(self):
        c = self.canvas
        c.delete("all")
        for i in range(0, GRID + 1, 5):
            color = "#bbbbbb" if i % 10 == 0 else "#e6e6e6"
            c.create_line(MARGIN + i*CELL, MARGIN,
                          MARGIN + i*CELL, MARGIN + MAP_H, fill=color)
            c.create_line(MARGIN, MARGIN + i*CELL,
                          MARGIN + MAP_W, MARGIN + i*CELL, fill=color)
        for i in range(0, GRID, 10):
            c.create_text(MARGIN + i*CELL + CELL/2, MARGIN + MAP_H + 12,
                          text=str(i), font=self.f_xs, fill="#999")
            c.create_text(MARGIN - 14,
                          MARGIN + (GRID - 1 - i)*CELL + CELL/2,
                          text=str(i), font=self.f_xs, fill="#999")

        px, py = to_screen(*self.player)
        fov_size = (2*FOV_R + 1) * CELL
        c.create_rectangle(px - fov_size/2, py - fov_size/2,
                           px + fov_size/2, py + fov_size/2,
                           outline="#f1c40f", width=2, dash=(4, 2),
                           fill="#fffbe6", stipple="gray25")

        half = 1.5 * CELL

        # ALL landmarks (always visible)
        for lm in self.landmarks:
            sx, sy = to_screen(*lm.pos)
            color = next(entry[3] for entry in LANDMARK_DEFS if entry[0] == lm.type)
            img = self.landmark_images.get(lm.type)
            if img is not None:
                c.create_image(sx, sy, image=img, anchor="center")
            else:
                c.create_oval(sx-6, sy-6, sx+6, sy+6,
                              fill=color, outline="white", width=1)

            cooldown_until = -1
            if lm.type == "餐厅": cooldown_until = self.rest_cooldown_until
            elif lm.type == "酒店": cooldown_until = self.hotel_cooldown_until
            elif lm.type == "医院": cooldown_until = self.revive_cooldown_until
            remaining = cooldown_until - self.turn if cooldown_until > self.turn else 0
            if remaining > 0:
                c.create_rectangle(sx - half, sy - half, sx + half, sy + half,
                                   outline=color, width=2, dash=(3, 2), fill="")
            else:
                c.create_rectangle(sx - half, sy - half, sx + half, sy + half,
                                   outline=color, width=2, fill="")

        # Disasters (only in FOV)
        for d in self.disasters:
            if chebyshev(self.player, d.pos) > FOV_R:
                continue
            sx, sy = to_screen(*d.pos)
            img = self.disaster_images.get(d.type)
            if img is not None:
                c.create_image(sx, sy, image=img, anchor="center")
            else:
                c.create_oval(sx-6, sy-6, sx+6, sy+6,
                              fill="#e74c3c", outline="white", width=1)
            # RED 3×3 kill zone
            c.create_rectangle(sx - half, sy - half, sx + half, sy + half,
                               outline="#e74c3c", width=2, fill="")
            c.create_rectangle(sx - half + 2, sy - half + 2,
                               sx + half - 2, sy + half - 2,
                               outline="#c0392b", width=1, dash=(2, 2), fill="")

        c.create_oval(px-5, py-5, px+5, py+5,
                      fill="#f1c40f", outline="#222", width=2)

    # ---------------- log ----------------
    def log(self, text, tag, pinyin=None):
        self.log_widget.config(state="normal")
        self.log_widget.insert("end", text + "\n", tag)
        if pinyin:
            self.log_widget.insert("end", f"   {pinyin}\n", "py")
        lines = int(self.log_widget.index("end-1c").split(".")[0])
        if lines > 60:
            self.log_widget.delete("1.0", f"{lines - 60}.0")
        self.log_widget.see("end")
        self.log_widget.config(state="disabled")

    def log_clear(self):
        self.log_widget.config(state="normal")
        self.log_widget.delete("1.0", "end")
        self.log_widget.config(state="disabled")

    def copy_log(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.log_widget.get("1.0", "end-1c"))


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()