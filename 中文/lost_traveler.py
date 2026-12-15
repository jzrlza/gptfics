#!/usr/bin/env python3
"""
迷路旅行者 v6.1 — Lost Traveler + difficulty selection.

- Easy mode: v5.3 — no disasters, 7 obstacles, no crumble.
- Hard mode: v6.0 — 6 obstacles + 1 crumble (= 工地塌方) + 10 more
  disasters with 3×3 kill zones, 7×7 FOV, moving + static, ask() danger
  warnings.
- 8 destinations, mission order, +25 reward (capped 200).
- 9 landmarks always visible; cooldowns: 餐厅 +50/55cd, 酒店 +150/155cd,
  医院 revive/155cd (respawn, half stamina).
- FOV_R=2 for destination reveal, DISASTER_FOV_R=3 for hard-mode
  disasters.
- Pinyin + selectable everywhere.

Requires Python 3 (tkinter built-in). Optional: Pillow.
"""

import tkinter as tk
from tkinter import font as tkfont
from collections import deque
import random
import math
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
FOV_R   = 2
DISASTER_FOV_R = 3
WARN_RADIUS = 15
N_LM    = 9
N_OBS   = 7
MAP_W = GRID * CELL
MAP_H = GRID * CELL

REST_RECOVER    = 50
HOTEL_RECOVER   = 150
MISSION_REWARD  = 25
REST_COOLDOWN   = 55
HOTEL_COOLDOWN  = 155
REVIVE_COOLDOWN = 155
REVIVE_RADIUS   = 10
REVIVE_STAMINA  = STAMINA // 2
DEST_MEMORY     = 5

CUTOFF_ANGLE = math.atan(0.3)

DIFFICULTIES = {
    "easy": "简单 Jiǎndān",
    "hard": "困难 Kùnnán",
}

LANDMARK_DEFS = [
    ("酒店",   "jiǔdiàn",    "Hotel",         "#e74c3c"),
    ("火车站", "huǒchēzhàn", "Train Station", "#f39c12"),
    ("医院",   "yīyuàn",     "Hospital",      "#16a085"),
    ("银行",   "yínháng",    "Bank",          "#2980b9"),
    ("公园",   "gōngyuán",   "Park",          "#27ae60"),
    ("地铁站", "dìtiězhàn",  "Subway",        "#d35400"),
    ("博物馆", "bówùguǎn",   "Museum",        "#8e44ad"),
    ("餐厅",   "cāntīng",    "Restaurant",    "#c0392b"),
    ("机场",   "jīchǎng",    "Airport",       "#34495e"),
]

DESTINATIONS = [
    ("朋友家",   "péngyou jiā",    "Friend's House",    "#ff6b9d"),
    ("会议中心", "huìyì zhōngxīn", "Conference Center", "#4ecdc4"),
    ("超市",     "chāoshì",        "Supermarket",       "#ffd93d"),
    ("公司",     "gōngsī",         "Company Office",    "#6c5ce7"),
    ("同学家",   "tóngxué jiā",    "Classmate's House", "#a29bfe"),
    ("图书馆",   "túshūguǎn",      "Library",           "#fd79a8"),
    ("洗手间",   "xǐshǒujiān",     "Toilet",            "#00b894"),
    ("学校",     "xuéxiào",        "School",            "#fdcb6e"),
]

DISASTER_SPRITES = [
    ("台风",     "táifēng",       "Typhoon",        "#2980b9"),
    ("龙卷风",   "lóngjuǎnfēng",  "Tornado",        "#7f8c8d"),
    ("强盗",     "qiángdào",      "Robber",         "#8e44ad"),
    ("黑帮",     "hēibāng",       "Gangster",       "#2c3e50"),
    ("车祸",     "chēhuò",        "Car Crash",      "#e67e22"),
    ("火山",     "huǒshān",       "Volcano",        "#c0392b"),
    ("地震",     "dìzhèn",        "Earthquake",     "#7f8c8d"),
    ("贼窝",     "zéiwō",         "Robber's Den",   "#8e44ad"),
    ("工地塌方", "gōngdì tāfāng", "Site Collapse",  "#f39c12"),
]

DISASTER_BEHAVIOR = {
    "台风":     (True, 3),
    "龙卷风":   (True, 2),
    "强盗":     (True, 4),
    "黑帮":     (True, 4),
    "车祸":     (True, 1),
    "火山":     (False, 0),
    "地震":     (False, 0),
    "贼窝":     (False, 0),
    "工地塌方": (False, 0),
}

DISASTER_QUOTA = {
    "台风": 1, "龙卷风": 1,
    "强盗": 2, "黑帮": 2, "车祸": 2,
    "火山": 1, "地震": 1, "贼窝": 1,
}

DIS_PY = {d[0]: d[1] for d in DISASTER_SPRITES}

NEIGHBORS = [(0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)]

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

LM_PY      = {lm[0]: lm[1] for lm in LANDMARK_DEFS}
DEST_PY    = {d[0]: d[1] for d in DESTINATIONS}
DEST_BY_CN = {d[0]: d for d in DESTINATIONS}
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


def chebyshev(a, b):
    return max(abs(a[0]-b[0]), abs(a[1]-b[1]))

def fov_cells(pos, r=FOV_R):
    x, y = pos
    for dx in range(-r, r+1):
        for dy in range(-r, r+1):
            nx, ny = x+dx, y+dy
            if 0 <= nx < GRID and 0 <= ny < GRID:
                yield (nx, ny)

def cardinal_cn(dx, dy):
    ax, ay = abs(dx), abs(dy)
    if ax == 0 and ay == 0:
        return ""
    dominant = max(ax, ay)
    minor    = min(ax, ay)
    theta = math.atan2(minor, dominant)
    if theta <= CUTOFF_ANGLE:
        if ax >= ay:
            return "东" if dx > 0 else "西"
        return "北" if dy > 0 else "南"
    parts = []
    if dx > 0: parts.append("东")
    elif dx < 0: parts.append("西")
    if dy > 0: parts.append("北")
    elif dy < 0: parts.append("南")
    return "".join(parts)

def pick_dist_phrase(dist):
    if dist <= 2:  return random.choice(["就在旁边", "隔壁就是", "正对着"])
    if dist <= 6:  return random.choice(["很近", "不太远", "一会儿就到"])
    if dist <= 12: return random.choice(["走几分钟", "有一小段路", "不算太远"])
    if dist <= 20: return random.choice(["走一段路", "有点距离", "得走一会儿"])
    return random.choice(["有点远", "挺远的", "要走一阵子"])

def to_screen(gx, gy):
    return (MARGIN + gx * CELL + CELL/2,
            MARGIN + (GRID - 1 - gy) * CELL + CELL/2)

def bfs_from(start, obstacles):
    blocked = set(obstacles)
    dist = {start: 0}
    q = deque([start])
    while q:
        cur = q.popleft()
        for dx, dy in NEIGHBORS:
            nxt = (cur[0]+dx, cur[1]+dy)
            if (0 <= nxt[0] < GRID and 0 <= nxt[1] < GRID
                    and nxt not in blocked and nxt not in dist):
                dist[nxt] = dist[cur] + 1
                q.append(nxt)
    return dist


class Disaster:
    __slots__ = ("type", "pos", "moving", "speed", "acc", "seen")
    def __init__(self, d_type, pos, moving=False, speed=0):
        self.type = d_type
        self.pos = pos
        self.moving = moving
        self.speed = speed
        self.acc = 0
        self.seen = False


def generate_world(difficulty="hard"):
    all_cells = [(x, y) for x in range(GRID) for y in range(GRID)]
    for _ in range(2000):
        player = random.choice(all_cells)

        lm_cells = []
        avail = [c for c in all_cells if c != player]
        random.shuffle(avail)
        for c in avail:
            if len(lm_cells) >= N_LM:
                break
            if all(chebyshev(c, lm) >= 3 for lm in lm_cells):
                lm_cells.append(c)
        if len(lm_cells) < N_LM:
            continue

        dest_cells = []
        avail = [c for c in all_cells
                 if chebyshev(c, player) >= 4
                 and all(chebyshev(c, lm) >= 3 for lm in lm_cells)]
        random.shuffle(avail)
        for c in avail:
            if len(dest_cells) >= len(DESTINATIONS):
                break
            if all(chebyshev(c, d) >= 3 for d in dest_cells):
                dest_cells.append(c)
        if len(dest_cells) < len(DESTINATIONS):
            continue

        obs_pool = [c for c in all_cells
                    if c != player
                    and c not in lm_cells
                    and c not in dest_cells
                    and all(chebyshev(c, lm) >= 2 for lm in lm_cells)
                    and all(chebyshev(c, d) >= 2 for d in dest_cells)]
        if len(obs_pool) < N_OBS:
            continue

        if difficulty == "easy":
            obs_cells = random.sample(obs_pool, N_OBS)
            dis_list = []
        else:
            obs_cells = random.sample(obs_pool, N_OBS)
            crumble_idx = random.randint(0, len(obs_cells) - 1)
            crumble_pos = obs_cells.pop(crumble_idx)
            dis_list = [Disaster("工地塌方", crumble_pos, False, 0)]
            dis_positions = [crumble_pos]

            ok = True
            for cn, quota in DISASTER_QUOTA.items():
                moving, speed = DISASTER_BEHAVIOR[cn]
                for _ in range(quota):
                    dis_pool = [c for c in all_cells
                                if c != player
                                and c not in lm_cells
                                and c not in dest_cells
                                and c not in obs_cells
                                and all(chebyshev(c, lm) >= 4 for lm in lm_cells)
                                and all(chebyshev(c, d) >= 4 for d in dest_cells)
                                and all(chebyshev(c, dp) >= 4 for dp in dis_positions)]
                    if not dis_pool:
                        ok = False
                        break
                    chosen = random.choice(dis_pool)
                    dis_list.append(Disaster(cn, chosen, moving, speed))
                    dis_positions.append(chosen)
                if not ok:
                    break
            if not ok:
                continue
            if any(chebyshev(d.pos, player) <= 1 for d in dis_list):
                continue

        return {
            "player": player,
            "landmarks": dict(zip([lm[0] for lm in LANDMARK_DEFS], lm_cells)),
            "destinations": dict(zip([d[0] for d in DESTINATIONS], dest_cells)),
            "obstacles": set(obs_cells),
            "disasters": dis_list,
        }
    raise RuntimeError("Could not generate world")


def make_local_hint(dest, lm_pos, lm_name):
    dx = dest[0] - lm_pos[0]
    dy = dest[1] - lm_pos[1]
    cardinal = cardinal_cn(dx, dy)
    dist = max(abs(dx), abs(dy))
    dist_phrase = pick_dist_phrase(dist)
    dp = DIST_PY[dist_phrase]
    cp = CARD_PY[cardinal]
    lp = LM_PY.get(lm_name, "")

    if not cardinal:
        templates = [
            (f"{lm_name}那儿,{dist_phrase}。", f"{lp} nàr, {dp}."),
            (f"就在{lm_name}那里,{dist_phrase}。", f"jiù zài {lp} nàlǐ, {dp}."),
        ]
    else:
        templates = [
            (f"哦,{lm_name}{cardinal}边,{dist_phrase}。",
             f"ó, {lp} {cp}biān, {dp}."),
            (f"{lm_name}那边,往{cardinal}走,{dist_phrase}。",
             f"{lp} nàbiān, wǎng {cp} zǒu, {dp}."),
            (f"从{lm_name}往{cardinal},{dist_phrase}就到了。",
             f"cóng {lp} wǎng {cp}, {dp} jiù dào le."),
            (f"你到{lm_name}再往{cardinal}走,{dist_phrase}。",
             f"nǐ dào {lp} zài wǎng {cp} zǒu, {dp}."),
            (f"{lm_name}{cardinal}方向,{dist_phrase}。",
             f"{lp} {cp} fāngxiàng, {dp}."),
        ]
    return random.choice(templates)


def make_danger_warning(disaster, landmarks):
    lm_name, lm_pos = min(landmarks.items(),
                          key=lambda kv: chebyshev(kv[1], disaster.pos))
    dx = disaster.pos[0] - lm_pos[0]
    dy = disaster.pos[1] - lm_pos[1]
    cardinal = cardinal_cn(dx, dy)
    dist = max(abs(dx), abs(dy))
    dist_phrase = pick_dist_phrase(dist)
    dp = DIST_PY[dist_phrase]
    cp = CARD_PY[cardinal]
    dpy = DIS_PY.get(disaster.type, "")
    lpy = LM_PY.get(lm_name, "")

    if cardinal:
        return (f"{disaster.type}在{lm_name}{cardinal}边,{dist_phrase}。",
                f"{dpy} zài {lpy} {cp}biān, {dp}.")
    else:
        return (f"{disaster.type}在{lm_name}那儿,{dist_phrase}。",
                f"{dpy} zài {lpy} nàr, {dp}.")


def load_sprite_images(defs, base_dir, target):
    images = {}
    for cn, py, en, _color in defs:
        en_fn = en.lower().replace(" ", "_").replace("'", "") + ".png"
        candidates = [
            os.path.join(base_dir, en_fn),
            os.path.join(base_dir, f"{cn}.png"),
            os.path.join(base_dir, f"{py}.png"),
        ]
        img = None
        for path in candidates:
            if not os.path.exists(path):
                continue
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
            print(f"[img] No image for {cn} ({en}). "
                  f"Looked in: {[os.path.basename(c) for c in candidates]}")
        images[cn] = img
    return images


def make_selectable(parent, text="", font=None, bg="white", fg="black",
                    multiline=False, height=1, width=None):
    if multiline:
        w = tk.Text(parent, font=font, bg=bg, fg=fg, bd=0,
                    highlightthickness=0, wrap="word",
                    height=height, cursor="xterm",
                    insertwidth=0, takefocus=1)
        if width is not None:
            w.config(width=width)
        w.insert("1.0", text)
        w.config(state="disabled")
    else:
        w = tk.Entry(parent, font=font, bg=bg, fg=fg, bd=0,
                     highlightthickness=0, readonlybackground=bg,
                     cursor="xterm", takefocus=1)
        if width is not None:
            w.config(width=width)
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
        root.title("迷路旅行者 · Lost Traveler")
        root.configure(bg="#f0f0f0")
        root.resizable(False, False)

        self.difficulty = "easy"

        self.f_lg      = tkfont.Font(family="Arial", size=12, weight="bold")
        self.f_sm      = tkfont.Font(family="Arial", size=9)
        self.f_xs      = tkfont.Font(family="Arial", size=8)
        self.f_q       = tkfont.Font(family="Arial", size=11, weight="bold")
        self.f_btn     = tkfont.Font(family="Arial", size=9, weight="bold")
        self.f_py_tiny = tkfont.Font(family="Arial", size=7, slant="italic")

        canvas_w = MAP_W + 2*MARGIN
        canvas_h = MAP_H + 2*MARGIN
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
        self.landmark_images = load_sprite_images(
            LANDMARK_DEFS, base_dir, sprite_size)
        self.dest_images = load_sprite_images(
            DESTINATIONS, base_dir, sprite_size)
        self.disaster_images = load_sprite_images(
            DISASTER_SPRITES, base_dir, sprite_size)

        self._build_panel()
        self.new_game()
        self.canvas.focus_set()

    def _build_panel(self):
        p = self.panel
        tk.Label(p, text="迷路旅行者 Mílù Lǚxíngzhě",
                 font=self.f_lg, bg="#f0f0f0").pack()

        # Difficulty selector
        df = tk.Frame(p, bg="#f0f0f0")
        df.pack(fill="x", pady=4)
        self.diff_btns = {}
        for key, label in DIFFICULTIES.items():
            active = (key == self.difficulty)
            bg = "#27ae60" if active else "#95a5a6"
            btn = tk.Button(df, text=label, font=self.f_btn, bg=bg, fg="white",
                            activebackground=bg, activeforeground="white",
                            command=lambda k=key: self.set_difficulty(k))
            btn.pack(side="left", fill="x", expand=True, padx=1)
            self.diff_btns[key] = btn

        tf = tk.Frame(p, bg="#fff8e1", relief="solid", bd=1)
        tf.pack(fill="x", pady=4)
        self.target_label = tk.Label(
            tf, text="目标 Mùbiāo · Target", font=self.f_xs,
            bg="#fff8e1", fg="#888")
        self.target_label.pack(anchor="w", padx=6, pady=(3, 0))
        self.target_entry = make_selectable(
            tf, "", font=self.f_q, bg="#fff8e1", fg="#000")
        self.target_entry.pack(fill="x", padx=6)
        self.target_py_entry = make_selectable(
            tf, "", font=self.f_py_tiny, bg="#fff8e1", fg="#888")
        self.target_py_entry.pack(fill="x", padx=6, pady=(0, 4))

        sf = tk.Frame(p, bg="#f0f0f0")
        sf.pack(fill="x", pady=(2, 0))
        self.stamina_var = tk.StringVar(value="")
        self.stamina_entry = tk.Entry(
            sf, textvariable=self.stamina_var, font=self.f_sm,
            bg="#f0f0f0", readonlybackground="#f0f0f0", fg="#222",
            bd=0, highlightthickness=0, state="readonly",
            cursor="xterm", takefocus=1)
        self.stamina_entry.pack(side="left", fill="x", expand=True)
        self.round_var = tk.StringVar(value="")
        self.round_entry = tk.Entry(
            sf, textvariable=self.round_var, font=self.f_sm,
            bg="#f0f0f0", readonlybackground="#f0f0f0", fg="#666",
            bd=0, highlightthickness=0, state="readonly",
            cursor="xterm", takefocus=1, width=22, justify="right")
        self.round_entry.pack(side="right")

        self.stamina_canvas = tk.Canvas(p, width=380, height=8,
                                        bg="#dddddd", highlightthickness=0)
        self.stamina_canvas.pack(fill="x", pady=(2, 4))

        tk.Button(p, text="问路  wènlù  —  ask a local",
                  font=self.f_btn, bg="#f39c12", fg="white",
                  activebackground="#e67e22", activeforeground="white",
                  command=self.ask).pack(fill="x", pady=2)

        lmf = tk.Frame(p, bg="#f0f0f0")
        lmf.pack(fill="x", pady=3)
        tk.Label(lmf, text="已知地点 Yǐzhī dìdiǎn · Known landmarks (x, y)",
                 font=self.f_xs, bg="#f0f0f0", fg="#666"
                 ).grid(row=0, column=0, columnspan=6, sticky="w", pady=(0, 2))
        self.lm_entries = {}
        for i, (cn, py, en, color) in enumerate(LANDMARK_DEFS):
            r, c = i // 3 + 1, (i % 3) * 2
            tk.Canvas(lmf, width=10, height=10, bg=color,
                      highlightthickness=0).grid(
                          row=r, column=c, padx=(2, 1), pady=1, sticky="nw")
            cell = tk.Frame(lmf, bg="#f0f0f0")
            cell.grid(row=r, column=c+1, padx=(0, 4), pady=1, sticky="w")
            e = make_selectable(cell, f"{cn} ?", font=self.f_xs, bg="#f0f0f0")
            e.pack(anchor="w")
            pe = make_selectable(cell, py, font=self.f_py_tiny,
                                 bg="#f0f0f0", fg="#888")
            pe.pack(anchor="w")
            self.lm_entries[cn] = e

        lf = tk.Frame(p, bg="white", relief="solid", bd=1)
        lf.pack(fill="both", expand=True, pady=4)
        self.log_widget = tk.Text(lf, wrap="word", height=5, font=self.f_sm,
                                  bg="white", bd=0, padx=6, pady=4,
                                  state="disabled", cursor="xterm",
                                  takefocus=1, insertwidth=0)
        self.log_widget.pack(fill="both", expand=True)
        self.log_widget.tag_config("sys",    foreground="#888", font=self.f_xs)
        self.log_widget.tag_config("me",     foreground="#8e44ad")
        self.log_widget.tag_config("local",  foreground="#1f6feb")
        self.log_widget.tag_config("win",    foreground="#27ae60")
        self.log_widget.tag_config("err",    foreground="#c0392b")
        self.log_widget.tag_config("revive", foreground="#16a085",
                                   font=self.f_sm)
        self.log_widget.tag_config("danger", foreground="#e74c3c",
                                   font=self.f_sm)
        self.log_widget.tag_config("py",     foreground="#999",
                                   font=self.f_py_tiny)

        tk.Button(p, text="复制记录 Fùzhì jìlù · Copy log to clipboard",
                  font=self.f_xs, command=self.copy_log
                  ).pack(fill="x", pady=(0, 3))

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

        tk.Button(p, text="重新开始 Chóngxīn kāishǐ · Restart",
                  font=self.f_sm, command=self.new_game
                  ).pack(fill="x", pady=(3, 0))

    def set_difficulty(self, key):
        if key == self.difficulty:
            return
        self.difficulty = key
        self._update_diff_buttons()
        self.new_game()

    def _update_diff_buttons(self):
        for key, btn in self.diff_btns.items():
            if key == self.difficulty:
                btn.config(bg="#27ae60", activebackground="#27ae60")
            else:
                btn.config(bg="#95a5a6", activebackground="#95a5a6")

    def new_game(self):
        world = generate_world(self.difficulty)
        self.player = world["player"]
        self.landmarks = world["landmarks"]
        self.destinations = world["destinations"]
        self.obstacles_all = world["obstacles"]
        self.disasters = world["disasters"]

        order = [d[0] for d in DESTINATIONS]
        random.shuffle(order)
        self.mission_order = order
        self.mission_idx = 0
        self.current_target_name = order[0]
        self.visited = set()

        self.turn = 0
        self.dest_visible_until = {}

        self.seen_obstacles = set()
        self.stamina = STAMINA
        self.game_over = False
        self.won = False

        self.rest_cooldown_until   = -1
        self.hotel_cooldown_until  = -1
        self.revive_cooldown_until = -1

        self.log_clear()
        if self.difficulty == "hard":
            self.log("困难模式:有灾害!灾害有 3×3 危险区,进入即死。"
                     "其中一个工地已经塌方。",
                     "danger",
                     "kùnnán móshì: yǒu zāihài! zāihài yǒu 3×3 wēixiǎn qū, "
                     "jìnrù jí sǐ. qízhōng yī gè gōngdì yǐjīng tāfāng.")
        else:
            self.log("简单模式:没有灾害,只需找到目的地。", "sys",
                     "jiǎndān móshì: méiyǒu zāihài, zhǐ xū zhǎodào mùdìdì.")

        self.log(f"你迷路了。体力:{STAMINA} 步。共 8 个任务。", "sys",
                 f"nǐ mílù le. tǐlì: {STAMINA} bù. gòng 8 gè rènwu.")
        self.log("按「问路」向当地人打听,再走过去。", "sys",
                 "àn “wènlù” xiàng dāngdìrén dǎtīng, zài zǒu guòqù.")
        self.log(f"餐厅 +{REST_RECOVER}/{REST_COOLDOWN}cd, "
                 f"酒店 +{HOTEL_RECOVER}/{HOTEL_COOLDOWN}cd, "
                 f"医院复活/{REVIVE_COOLDOWN}cd.", "sys",
                 f"cāntīng +{REST_RECOVER}/{REST_COOLDOWN}cd, "
                 f"jiǔdiàn +{HOTEL_RECOVER}/{HOTEL_COOLDOWN}cd, "
                 f"yīyuàn fùhuó/{REVIVE_COOLDOWN}cd.")

        self._refresh_target_panel()
        self.update_fov()
        if self.difficulty == "hard":
            self.check_disaster_fov()
        self.refresh_lm_labels()
        self.draw()
        self.update_status()

    def _refresh_target_panel(self):
        dest_cn, dest_py, _en, _c = DEST_BY_CN[self.current_target_name]
        self.target_label.config(
            text=f"目标 Mùbiāo · Target  "
                 f"({self.mission_idx + 1}/{len(self.mission_order)})")
        update_selectable(self.target_entry, dest_cn)
        update_selectable(self.target_py_entry, dest_py)
        self.round_var.set(
            f"任务 rènwu {self.mission_idx + 1}/{len(self.mission_order)}")

    def refresh_lm_labels(self):
        for cn, _, _, _ in LANDMARK_DEFS:
            x, y = self.landmarks[cn]
            label = f"{cn} ({x},{y})"
            if cn == "酒店" and self.turn < self.hotel_cooldown_until:
                label += f" {self.hotel_cooldown_until - self.turn}"
            elif cn == "医院" and self.turn < self.revive_cooldown_until:
                label += f" {self.revive_cooldown_until - self.turn}"
            elif cn == "餐厅" and self.turn < self.rest_cooldown_until:
                label += f" {self.rest_cooldown_until - self.turn}"
            update_selectable(self.lm_entries[cn], label)

    def update_fov(self):
        for c in fov_cells(self.player, FOV_R):
            if c in self.obstacles_all:
                self.seen_obstacles.add(c)

        for dest_cn, dest_pos in self.destinations.items():
            if chebyshev(dest_pos, self.player) <= FOV_R:
                was_visible = self.turn <= self.dest_visible_until.get(dest_cn, -1)
                self.dest_visible_until[dest_cn] = self.turn + DEST_MEMORY
                if (not was_visible
                        and dest_cn != self.current_target_name
                        and dest_cn not in self.visited):
                    self.log(f"看到【{dest_cn}】(不是当前目标,7回合内会消失)",
                             "sys",
                             f"kàndào {DEST_PY[dest_cn]} "
                             f"(bù shì dāngqián mùbiāo, 7 huíhé nèi huì xiāoshī)")

    def check_disaster_fov(self):
        for d in self.disasters:
            if not d.seen and chebyshev(d.pos, self.player) <= DISASTER_FOV_R:
                d.seen = True
                self.log(f"发现【{d.type}】!", "danger",
                         f"fāxiàn {DIS_PY.get(d.type, d.type)}!")

    def _is_dest_visible(self, name):
        if name in self.visited:
            return True
        return self.turn <= self.dest_visible_until.get(name, -1)

    def move(self, key):
        if self.game_over: return
        _, _, dx, dy = DIRS[key]
        self.try_move(dx, dy)

    def try_move(self, dx, dy):
        if self.game_over: return
        nx, ny = self.player[0] + dx, self.player[1] + dy
        if not (0 <= nx < GRID and 0 <= ny < GRID):
            return
        if (nx, ny) in self.obstacles_all:
            self.log("前面是施工工地,过不去。", "sys",
                     "qiánmiàn shì shīgōng gōngdì, guò bù qù.")
            return

        self.player = (nx, ny)
        self.stamina -= 1
        self.turn += 1
        self.update_fov()

        if self.difficulty == "hard":
            killer = self.disaster_killer()
            if killer is not None:
                if not self.try_revive(killer):
                    self.end_game_killed(killer)
                    self.draw(); self.refresh_lm_labels(); self.update_status()
                    return

            self.move_disasters()
            self.check_disaster_fov()

            killer = self.disaster_killer()
            if killer is not None:
                if not self.try_revive(killer):
                    self.end_game_killed(killer)
                    self.draw(); self.refresh_lm_labels(); self.update_status()
                    return

        self.check_recovery()

        target_pos = self.destinations[self.current_target_name]
        if self.player == target_pos and self.current_target_name not in self.visited:
            self.draw(); self.refresh_lm_labels(); self.update_status()
            self.complete_mission()
            return

        self.draw()
        self.refresh_lm_labels()
        self.update_status()

        if self.stamina <= 0:
            if not self.try_revive("体力耗尽"):
                self.end_game()

    def disaster_killer(self):
        for d in self.disasters:
            if chebyshev(self.player, d.pos) <= 1:
                return d.type
        return None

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

    def try_revive(self, killer="体力耗尽"):
        if self.turn < self.revive_cooldown_until:
            return False
        hx, hy = self.landmarks["医院"]
        if chebyshev(self.player, (hx, hy)) > REVIVE_RADIUS:
            return False

        self.player = (hx, hy)
        self.stamina = REVIVE_STAMINA
        self.revive_cooldown_until = self.turn + REVIVE_COOLDOWN

        self.update_fov()
        if self.difficulty == "hard":
            self.check_disaster_fov()
        self.draw()
        self.refresh_lm_labels()
        self.update_status()

        self.log(f"医院就在附近,医生及时赶到!你被送回医院,体力恢复一半。"
                 f"({REVIVE_COOLDOWN} 步冷却) [死因: {killer}]",
                 "revive",
                 f"yīyuàn jiù zài fùjìn, yīshēng jíshí gǎndào! "
                 f"nǐ bèi sònghuí yīyuàn, tǐlì huīfù yībàn. "
                 f"({REVIVE_COOLDOWN} bù lěngquè)")
        return True

    def check_recovery(self):
        for lm_name, lm_pos in self.landmarks.items():
            if lm_pos != self.player:
                continue
            if lm_name == "餐厅":
                if self.turn >= self.rest_cooldown_until and self.stamina < STAMINA:
                    add = min(REST_RECOVER, STAMINA - self.stamina)
                    self.stamina += add
                    self.rest_cooldown_until = self.turn + REST_COOLDOWN
                    self.log(f"在餐厅吃了点东西,体力 +{add}。"
                             f"({REST_COOLDOWN} 步冷却)", "win",
                             f"zài cāntīng chī le diǎn dōngxi, tǐlì +{add}. "
                             f"({REST_COOLDOWN} bù lěngquè)")
            elif lm_name == "酒店":
                if self.turn >= self.hotel_cooldown_until and self.stamina < STAMINA:
                    add = min(HOTEL_RECOVER, STAMINA - self.stamina)
                    self.stamina += add
                    self.hotel_cooldown_until = self.turn + HOTEL_COOLDOWN
                    self.log(f"在酒店休息了一会儿,体力 +{add}。"
                             f"({HOTEL_COOLDOWN} 步冷却)", "win",
                             f"zài jiǔdiàn xiūxi le yīhuìr, tǐlì +{add}. "
                             f"({HOTEL_COOLDOWN} bù lěngquè)")

    def complete_mission(self):
        name = self.current_target_name
        _, dest_py, _, _ = DEST_BY_CN[name]
        self.visited.add(name)
        self.log(f"✓ 找到了【{name}】!(任务 "
                 f"{self.mission_idx + 1}/{len(self.mission_order)} 完成)",
                 "win",
                 f"zhǎodào le {dest_py}! (rènwu "
                 f"{self.mission_idx + 1}/{len(self.mission_order)} wánchéng)")

        if self.mission_idx >= len(self.mission_order) - 1:
            self.win_game()
            return

        self.mission_idx += 1
        self.current_target_name = self.mission_order[self.mission_idx]

        old_stamina = self.stamina
        self.stamina = min(STAMINA, self.stamina + MISSION_REWARD)
        gained = self.stamina - old_stamina

        self._refresh_target_panel()
        self.draw()
        self.refresh_lm_labels()
        self.update_status()

        if gained > 0:
            self.log(f"休息了一下,体力 +{gained} (当前 {self.stamina}/{STAMINA})。",
                     "win",
                     f"xiūxi le yīxià, tǐlì +{gained} "
                     f"(dāngqián {self.stamina}/{STAMINA}).")
        else:
            self.log(f"体力已满,这次没有额外恢复。({self.stamina}/{STAMINA})",
                     "sys",
                     f"tǐlì yǐ mǎn, zhè cì méiyǒu èwài huīfù. "
                     f"({self.stamina}/{STAMINA})")

        new_py = DEST_PY[self.current_target_name]
        self.log(f"新目标:{self.current_target_name} (任务 "
                 f"{self.mission_idx + 1}/{len(self.mission_order)})",
                 "sys",
                 f"xīn mùbiāo: {new_py} (rènwu "
                 f"{self.mission_idx + 1}/{len(self.mission_order)})")

    def win_game(self):
        self.game_over = True
        self.won = True
        self.log("🎉 太棒了!你完成了全部 8 个任务!", "win",
                 "tài bàng le! nǐ wánchéng le quánbù 8 gè rènwu!")
        self.log("游戏胜利!按「重新开始」/ Restart 再来一局。", "win",
                 "yóuxì shènglì! àn “chóngxīn kāishǐ” / Restart "
                 "zàilái yī jú.")
        self.update_status()

    def end_game(self):
        self.game_over = True
        self.won = False
        self.log("体力用完了。游戏结束。", "err",
                 "tǐlì yòng wán le. yóuxì jiéshù.")
        self.log(f"你完成了 {len(self.visited)} / "
                 f"{len(self.mission_order)} 个任务。", "sys",
                 f"nǐ wánchéng le {len(self.visited)} / "
                 f"{len(self.mission_order)} gè rènwu.")

    def end_game_killed(self, killer):
        self.game_over = True
        self.won = False
        self.log(f"你被【{killer}】击中了!游戏结束。", "danger",
                 f"nǐ bèi {DIS_PY.get(killer, killer)} jīzhòng le! "
                 f"yóuxì jiéshù.")
        self.log(f"你完成了 {len(self.visited)} / "
                 f"{len(self.mission_order)} 个任务。", "sys",
                 f"nǐ wánchéng le {len(self.visited)} / "
                 f"{len(self.mission_order)} gè rènwu.")

    def ask(self):
        if self.game_over: return
        target = self.current_target_name
        _, dest_py, _, _ = DEST_BY_CN[target]
        self.log(f"你:请问,{target}在哪里?", "me",
                 f"nǐ: qǐngwèn, {dest_py} zài nǎlǐ?")
        lm_name, lm_pos = min(
            self.landmarks.items(),
            key=lambda kv: chebyshev(kv[1], self.destinations[target]))
        hint_cn, hint_py = make_local_hint(
            self.destinations[target], lm_pos, lm_name)
        self.log(f"当地人:「{hint_cn}」", "local",
                 f"dāngdìrén: “{hint_py}”")

        if self.difficulty == "hard":
            nearby = [d for d in self.disasters
                      if chebyshev(d.pos, self.player) <= WARN_RADIUS]
            nearby.sort(key=lambda d: chebyshev(d.pos, self.player))
            nearby = nearby[:3]
            if nearby:
                parts_cn = []
                parts_py = []
                for d in nearby:
                    cn, py = make_danger_warning(d, self.landmarks)
                    parts_cn.append(cn)
                    parts_py.append(py)
                self.log("当地人:小心! " + " ".join(parts_cn),
                         "danger",
                         "dāngdìrén: xiǎoxīn! " + " ".join(parts_py))

    def update_status(self):
        extra_parts = []
        if self.turn >= self.revive_cooldown_until:
            hx, hy = self.landmarks["医院"]
            if chebyshev(self.player, (hx, hy)) <= REVIVE_RADIUS:
                extra_parts.append("[复活可用]")
        if self.turn < self.rest_cooldown_until:
            extra_parts.append(
                f"[餐厅冷却 {self.rest_cooldown_until - self.turn}]")
        if self.turn < self.hotel_cooldown_until:
            extra_parts.append(
                f"[酒店冷却 {self.hotel_cooldown_until - self.turn}]")
        if self.turn < self.revive_cooldown_until:
            extra_parts.append(
                f"[医院冷却 {self.revive_cooldown_until - self.turn}]")
        extra = ("   " + " ".join(extra_parts)) if extra_parts else ""

        self.stamina_var.set(
            f"体力 tǐlì {self.stamina}/{STAMINA}   位置 wèizhì "
            f"({self.player[0]}, {self.player[1]}){extra}")
        self.stamina_canvas.update_idletasks()
        w = self.stamina_canvas.winfo_width() or 380
        frac = max(0, self.stamina) / STAMINA
        color = ("#27ae60" if frac > 0.5
                 else "#f39c12" if frac > 0.25 else "#e74c3c")
        self.stamina_canvas.delete("all")
        self.stamina_canvas.create_rectangle(0, 0, w * frac, 8,
                                             fill=color, outline="")

    def _draw_cooldown_badge(self, c, sx, sy, half, color, remaining):
        digits = len(str(remaining))
        badge_w = 6 + 4 * digits
        badge_h = 12
        x1 = sx + half - badge_w - 1
        y1 = sy - half + 2
        c.create_rectangle(x1, y1, x1 + badge_w, y1 + badge_h,
                           fill="white", outline=color, width=1)
        c.create_text(x1 + badge_w / 2, y1 + badge_h / 2,
                      text=str(remaining),
                      font=("Arial", 6, "bold"), fill=color)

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

        if self.difficulty == "hard":
            dis_fov_size = (2*DISASTER_FOV_R + 1) * CELL
            c.create_rectangle(px - dis_fov_size/2, py - dis_fov_size/2,
                               px + dis_fov_size/2, py + dis_fov_size/2,
                               outline="#e74c3c", width=1, dash=(2, 3),
                               fill="")

        half = 1.5 * CELL

        for cn, _, _, color in LANDMARK_DEFS:
            gx, gy = self.landmarks[cn]
            sx, sy = to_screen(gx, gy)
            img = self.landmark_images.get(cn)
            if img is not None:
                c.create_image(sx, sy, image=img, anchor="center")
            else:
                c.create_oval(sx-5, sy-5, sx+5, sy+5,
                              fill=color, outline="white", width=1)

            cooldown_until = -1
            if cn == "酒店":
                cooldown_until = self.hotel_cooldown_until
            elif cn == "医院":
                cooldown_until = self.revive_cooldown_until
            elif cn == "餐厅":
                cooldown_until = self.rest_cooldown_until
            remaining = (cooldown_until - self.turn
                         if cooldown_until > self.turn else 0)

            if remaining > 0:
                c.create_rectangle(sx - half, sy - half,
                                   sx + half, sy + half,
                                   outline=color, width=2,
                                   dash=(3, 2), fill="")
                self._draw_cooldown_badge(c, sx, sy, half, color, remaining)
            else:
                c.create_rectangle(sx - half, sy - half,
                                   sx + half, sy + half,
                                   outline=color, width=2, fill="")

            if (cn == "医院"
                    and self.turn >= self.revive_cooldown_until
                    and chebyshev((gx, gy), self.player) <= REVIVE_RADIUS):
                r = half + 4
                c.create_rectangle(sx - r, sy - r, sx + r, sy + r,
                                   outline="#16a085", width=1,
                                   dash=(2, 3), fill="")

        for dest_cn, _dest_py, _dest_en, dest_color in DESTINATIONS:
            if not self._is_dest_visible(dest_cn):
                continue
            gx, gy = self.destinations[dest_cn]
            sx, sy = to_screen(gx, gy)
            img = self.dest_images.get(dest_cn)
            if img is not None:
                c.create_image(sx, sy, image=img, anchor="center")
            else:
                c.create_oval(sx-5, sy-5, sx+5, sy+5,
                              fill=dest_color, outline="white", width=1)
            c.create_oval(sx-2, sy-2, sx+2, sy+2,
                          fill=dest_color, outline="white", width=1)

            if dest_cn in self.visited:
                c.create_rectangle(sx - half, sy - half,
                                   sx + half, sy + half,
                                   outline="#27ae60", width=2, fill="")
                c.create_text(sx + half - 4, sy - half + 4, text="✓",
                              font=("Arial", 9, "bold"), fill="#27ae60")
            elif dest_cn == self.current_target_name:
                c.create_rectangle(sx - half, sy - half,
                                   sx + half, sy + half,
                                   outline="#f39c12", width=3, fill="")
            else:
                c.create_rectangle(sx - half, sy - half,
                                   sx + half, sy + half,
                                   outline="#bbbbbb", width=1, fill="")

        for ox, oy in self.seen_obstacles:
            sx, sy = to_screen(ox, oy)
            r = 4
            c.create_polygon(sx, sy - r, sx - r*0.9, sy + r*0.7,
                             sx + r*0.9, sy + r*0.7,
                             fill="#f39c12", outline="#333", width=1)

        if self.difficulty == "hard":
            for d in self.disasters:
                if chebyshev(d.pos, self.player) > DISASTER_FOV_R:
                    continue
                sx, sy = to_screen(d.pos[0], d.pos[1])
                img = self.disaster_images.get(d.type)
                if img is not None:
                    c.create_image(sx, sy, image=img, anchor="center")
                else:
                    c.create_oval(sx-6, sy-6, sx+6, sy+6,
                                  fill="#e74c3c", outline="white", width=1)
                c.create_rectangle(sx - half, sy - half, sx + half, sy + half,
                                   outline="#e74c3c", width=2, fill="")
                c.create_rectangle(sx - half + 2, sy - half + 2,
                                   sx + half - 2, sy + half - 2,
                                   outline="#c0392b", width=1,
                                   dash=(2, 2), fill="")

        c.create_oval(px-5, py-5, px+5, py+5,
                      fill="#f1c40f", outline="#222", width=2)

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