#!/usr/bin/env python3
"""
在

迷路旅行者 · 迷子の旅人  —  Lost Traveler v7.0 (中文 / 日本語)

New in v7.0
- Language switch: 中文 (Simplified Chinese + pinyin) <-> 日本語 (Japanese).
  Switching is instant and keeps the game running; the log is re-rendered.
- Japanese mode: furigana (hiragana) is drawn ABOVE every kanji word and
  nothing else. Hiragana / katakana are assumed known and get no help.
  Readings sit over the whole kanji word (友達 -> ともだち), because many
  words cannot be split per character. Each word gets its own little column,
  so long readings push neighbours apart instead of colliding.
- Chinese mode is unchanged: pinyin on the line below, text is selectable.
  (Japanese ruby is built from widgets, so it is not drag-selectable;
  the "copy log" button copies it as 漢字(かんじ).)

Game rules are those of v6.1:
- Easy: no disasters, 7 obstacles. Hard: 6 obstacles + 1 crumbled site and
  10 more disasters with 3x3 kill zones, 7x7 view, moving + static,
  ask() danger warnings.
- 8 destinations, mission order, +25 reward (capped 200).
- 9 landmarks always visible; cooldowns: restaurant +50/55cd, hotel +150/155cd,
  hospital revive/155cd (respawn, half stamina).

Requires Python 3 (tkinter built-in). Optional: Pillow.
A Japanese-capable font is picked automatically (Yu Gothic, Meiryo,
Hiragino, Noto Sans CJK JP ...).
"""

import tkinter as tk
from tkinter import font as tkfont
from collections import deque, namedtuple
import random
import math
import os
import re
import unicodedata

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
LOG_MAX = 60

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

# --------------------------------------------------------------------------
# Ruby markup:  <漢字|かんじ>  = kanji word with its reading.
# Everything outside <...|...> is plain text and gets no reading.
# --------------------------------------------------------------------------
RUBY_RE = re.compile(r"<([^<>|]+)\|([^<>]+)>")


def parse_ruby(markup):
    """-> [(text, reading_or_None), ...]"""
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
    """<友達|ともだち> -> 友達(ともだち)  (for copying)"""
    return RUBY_RE.sub(lambda m: f"{m.group(1)}({m.group(2)})", markup)


# --------------------------------------------------------------------------
# Data.  Everything is keyed by an id so both languages share one game.
#   Entity(id, 中文, pinyin, English, colour, 日本語 ruby markup)
# --------------------------------------------------------------------------
Entity = namedtuple("Entity", "id cn py en color ja")

LANDMARK_DEFS = [
    Entity("hotel",      "酒店",   "jiǔdiàn",    "Hotel",         "#e74c3c", "ホテル"),
    Entity("station",    "火车站", "huǒchēzhàn", "Train Station", "#f39c12", "<駅|えき>"),
    Entity("hospital",   "医院",   "yīyuàn",     "Hospital",      "#16a085", "<病院|びょういん>"),
    Entity("bank",       "银行",   "yínháng",    "Bank",          "#2980b9", "<銀行|ぎんこう>"),
    Entity("park",       "公园",   "gōngyuán",   "Park",          "#27ae60", "<公園|こうえん>"),
    Entity("subway",     "地铁站", "dìtiězhàn",  "Subway",        "#d35400", "<地下鉄|ちかてつ>"),
    Entity("museum",     "博物馆", "bówùguǎn",   "Museum",        "#8e44ad", "<博物館|はくぶつかん>"),
    Entity("restaurant", "餐厅",   "cāntīng",    "Restaurant",    "#c0392b", "レストラン"),
    Entity("airport",    "机场",   "jīchǎng",    "Airport",       "#34495e", "<空港|くうこう>"),
]

DESTINATIONS = [
    Entity("friend",    "朋友家",   "péngyou jiā",    "Friend's House",    "#ff6b9d", "<友達|ともだち>の<家|いえ>"),
    Entity("conf",      "会议中心", "huìyì zhōngxīn", "Conference Center", "#4ecdc4", "<会議場|かいぎじょう>"),
    Entity("market",    "超市",     "chāoshì",        "Supermarket",       "#ffd93d", "スーパー"),
    Entity("company",   "公司",     "gōngsī",         "Company Office",    "#6c5ce7", "<会社|かいしゃ>"),
    Entity("classmate", "同学家",   "tóngxué jiā",    "Classmate's House", "#a29bfe", "<同級生|どうきゅうせい>の<家|いえ>"),
    Entity("library",   "图书馆",   "túshūguǎn",      "Library",           "#fd79a8", "<図書館|としょかん>"),
    Entity("toilet",    "洗手间",   "xǐshǒujiān",     "Toilet",            "#00b894", "トイレ"),
    Entity("school",    "学校",     "xuéxiào",        "School",            "#fdcb6e", "<学校|がっこう>"),
]

DISASTER_SPRITES = [
    Entity("typhoon",  "台风",     "táifēng",       "Typhoon",       "#2980b9", "<台風|たいふう>"),
    Entity("tornado",  "龙卷风",   "lóngjuǎnfēng",  "Tornado",       "#7f8c8d", "<竜巻|たつまき>"),
    Entity("robber",   "强盗",     "qiángdào",      "Robber",        "#8e44ad", "<強盗|ごうとう>"),
    Entity("gangster", "黑帮",     "hēibāng",       "Gangster",      "#2c3e50", "ギャング"),
    Entity("carcrash", "车祸",     "chēhuò",        "Car Crash",     "#e67e22", "<交通事故|こうつうじこ>"),
    Entity("volcano",  "火山",     "huǒshān",       "Volcano",       "#c0392b", "<火山|かざん>"),
    Entity("quake",    "地震",     "dìzhèn",        "Earthquake",    "#7f8c8d", "<地震|じしん>"),
    Entity("den",      "贼窝",     "zéiwō",         "Robber's Den",  "#8e44ad", "<強盗|ごうとう>のアジト"),
    Entity("site",     "工地塌方", "gōngdì tāfāng", "Site Collapse", "#f39c12", "<工事現場|こうじげんば>の<崩落|ほうらく>"),
]

ENT = {e.id: e for e in LANDMARK_DEFS + DESTINATIONS + DISASTER_SPRITES}
LM_IDS = [e.id for e in LANDMARK_DEFS]
DEST_IDS = [e.id for e in DESTINATIONS]

DISASTER_BEHAVIOR = {          # id: (moving, speed)
    "typhoon":  (True, 3),
    "tornado":  (True, 2),
    "robber":   (True, 4),
    "gangster": (True, 4),
    "carcrash": (True, 1),
    "volcano":  (False, 0),
    "quake":    (False, 0),
    "den":      (False, 0),
    "site":     (False, 0),
}

DISASTER_QUOTA = {
    "typhoon": 1, "tornado": 1,
    "robber": 2, "gangster": 2, "carcrash": 2,
    "volcano": 1, "quake": 1, "den": 1,
}

# people are "いる", things are "ある"
LIVING = {"robber", "gangster"}

# label shown for a cause of death
EXHAUSTED = Entity("exhaust", "体力耗尽", "tǐlì hàojìn", "Exhausted", "#888",
                   "<体力|たいりょく><切|ぎ>れ")
ENT["exhaust"] = EXHAUSTED

NEIGHBORS = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]

# key: (中文 label, pinyin, 日本語 ruby, dx, dy)
DIRS = {
    "up":       ("↑ 前",   "qián",      "↑ <前|まえ>",         0,  1),
    "down":     ("↓ 后",   "hòu",       "↓ <後|うし>ろ",       0, -1),
    "left":     ("← 左",   "zuǒ",       "← <左|ひだり>",      -1,  0),
    "right":    ("→ 右",   "yòu",       "→ <右|みぎ>",         1,  0),
    "up-left":  ("↖ 左上", "zuǒshàng",  "↖ <左上|ひだりうえ>", -1,  1),
    "up-right": ("↗ 右上", "yòushàng",  "↗ <右上|みぎうえ>",   1,  1),
    "dn-left":  ("↙ 左下", "zuǒxià",    "↙ <左下|ひだりした>", -1, -1),
    "dn-right": ("↘ 右下", "yòuxià",    "↘ <右下|みぎした>",   1, -1),
}

DIFFICULTIES = {
    "easy": ("简单 Jiǎndān", "<簡単|かんたん>"),
    "hard": ("困难 Kùnnán",  "<難|むずか>しい"),
}

# cardinal (as produced by cardinal_cn): (pinyin, 日本語)
CARD = {
    "北": ("běi", "<北|きた>"), "南": ("nán", "<南|みなみ>"),
    "东": ("dōng", "<東|ひがし>"), "西": ("xī", "<西|にし>"),
    "东北": ("dōngběi", "<北東|ほくとう>"), "西北": ("xīběi", "<北西|ほくせい>"),
    "东南": ("dōngnán", "<南東|なんとう>"), "西南": ("xīnán", "<南西|なんせい>"),
    "": ("", ""),
}

# (max distance, [(中文, pinyin, 日本語), ...])
DIST_TIERS = [
    (2, [("就在旁边", "jiù zài pángbiān", "すぐそば"),
         ("隔壁就是", "gébi jiù shì", "すぐ<隣|となり>"),
         ("正对着", "zhèng duìzhe", "<目|め>の<前|まえ>")]),
    (6, [("很近", "hěn jìn", "<近|ちか>い"),
         ("不太远", "bù tài yuǎn", "そんなに<遠|とお>くない"),
         ("一会儿就到", "yīhuìr jiù dào", "すぐ<着|つ>く")]),
    (12, [("走几分钟", "zǒu jǐ fēnzhōng", "<歩|ある>いて<数分|すうふん>"),
          ("有一小段路", "yǒu yī xiǎo duàn lù", "<少|すこ>し<歩|ある>く"),
          ("不算太远", "bù suàn tài yuǎn", "<遠|とお>すぎない")]),
    (20, [("走一段路", "zǒu yī duàn lù", "しばらく<歩|ある>く"),
          ("有点距离", "yǒudiǎn jùlí", "ちょっと<距離|きょり>がある"),
          ("得走一会儿", "děi zǒu yīhuìr", "<歩|ある>いてしばらくかかる")]),
    (None, [("有点远", "yǒudiǎn yuǎn", "<遠|とお>い"),
            ("挺远的", "tǐng yuǎn de", "かなり<遠|とお>い"),
            ("要走一阵子", "yào zǒu yīzhènzi", "<長|なが>い<道|みち>のり")]),
]

# fonts: first installed one wins
ZH_FAMILIES = ["Arial"]
JA_FAMILIES = ["Yu Gothic UI", "Yu Gothic", "Meiryo UI", "Meiryo",
               "Hiragino Sans", "Hiragino Kaku Gothic ProN",
               "Noto Sans CJK JP", "Noto Sans JP", "IPAexGothic", "IPAGothic",
               "TakaoGothic", "VL Gothic", "MS Gothic"]

TAG_COLORS = {
    "sys": "#888888", "me": "#8e44ad", "local": "#1f6feb", "win": "#27ae60",
    "err": "#c0392b", "revive": "#16a085", "danger": "#e74c3c",
}


def chebyshev(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def fov_cells(pos, r=FOV_R):
    x, y = pos
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            nx, ny = x + dx, y + dy
            if 0 <= nx < GRID and 0 <= ny < GRID:
                yield (nx, ny)


def cardinal_cn(dx, dy):
    ax, ay = abs(dx), abs(dy)
    if ax == 0 and ay == 0:
        return ""
    dominant = max(ax, ay)
    minor = min(ax, ay)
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


def pick_dist(dist):
    """-> (中文, pinyin, 日本語) distance phrase"""
    for limit, options in DIST_TIERS:
        if limit is None or dist <= limit:
            return random.choice(options)


def to_screen(gx, gy):
    return (MARGIN + gx * CELL + CELL / 2,
            MARGIN + (GRID - 1 - gy) * CELL + CELL / 2)


def bfs_from(start, obstacles):
    blocked = set(obstacles)
    dist = {start: 0}
    q = deque([start])
    while q:
        cur = q.popleft()
        for dx, dy in NEIGHBORS:
            nxt = (cur[0] + dx, cur[1] + dy)
            if (0 <= nxt[0] < GRID and 0 <= nxt[1] < GRID
                    and nxt not in blocked and nxt not in dist):
                dist[nxt] = dist[cur] + 1
                q.append(nxt)
    return dist


class Disaster:
    __slots__ = ("type", "pos", "moving", "speed", "acc", "seen")

    def __init__(self, d_type, pos, moving=False, speed=0):
        self.type = d_type          # an id from DISASTER_SPRITES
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
            dis_list = [Disaster("site", crumble_pos, False, 0)]
            dis_positions = [crumble_pos]

            ok = True
            for d_id, quota in DISASTER_QUOTA.items():
                moving, speed = DISASTER_BEHAVIOR[d_id]
                for _q in range(quota):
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
                    dis_list.append(Disaster(d_id, chosen, moving, speed))
                    dis_positions.append(chosen)
                if not ok:
                    break
            if not ok:
                continue
            if any(chebyshev(d.pos, player) <= 1 for d in dis_list):
                continue

        return {
            "player": player,
            "landmarks": dict(zip(LM_IDS, lm_cells)),
            "destinations": dict(zip(DEST_IDS, dest_cells)),
            "obstacles": set(obs_cells),
            "disasters": dis_list,
        }
    raise RuntimeError("Could not generate world")


def make_local_hint(dest, lm_pos, lm_id):
    """-> (中文, pinyin, 日本語) one sentence from a local"""
    dx = dest[0] - lm_pos[0]
    dy = dest[1] - lm_pos[1]
    card = cardinal_cn(dx, dy)
    d_cn, d_py, d_ja = pick_dist(max(abs(dx), abs(dy)))
    cp, c_ja = CARD[card]
    lm = ENT[lm_id]

    if not card:
        templates = [
            (f"{lm.cn}那儿,{d_cn}。", f"{lm.py} nàr, {d_py}.",
             f"{lm.ja}のところだよ、{d_ja}。"),
            (f"就在{lm.cn}那里,{d_cn}。", f"jiù zài {lm.py} nàlǐ, {d_py}.",
             f"ちょうど{lm.ja}のあたり、{d_ja}。"),
        ]
    else:
        templates = [
            (f"哦,{lm.cn}{card}边,{d_cn}。", f"ó, {lm.py} {cp}biān, {d_py}.",
             f"ああ、{lm.ja}の{c_ja}の<方|ほう>だよ、{d_ja}。"),
            (f"{lm.cn}那边,往{card}走,{d_cn}。",
             f"{lm.py} nàbiān, wǎng {cp} zǒu, {d_py}.",
             f"{lm.ja}から{c_ja}へ、{d_ja}。"),
            (f"从{lm.cn}往{card},{d_cn}就到了。",
             f"cóng {lm.py} wǎng {cp}, {d_py} jiù dào le.",
             f"{lm.ja}を<目指|めざ>して、そこから{c_ja}へ。{d_ja}。"),
            (f"你到{lm.cn}再往{card}走,{d_cn}。",
             f"nǐ dào {lm.py} zài wǎng {cp} zǒu, {d_py}.",
             f"{lm.ja}から{c_ja}へ<向|む>かうと、{d_ja}。"),
            (f"{lm.cn}{card}方向,{d_cn}。", f"{lm.py} {cp} fāngxiàng, {d_py}.",
             f"{lm.ja}の{c_ja}<方向|ほうこう>、{d_ja}。"),
        ]
    return random.choice(templates)


def make_danger_warning(disaster, landmarks):
    """-> (中文, pinyin, 日本語)"""
    lm_id, lm_pos = min(landmarks.items(),
                        key=lambda kv: chebyshev(kv[1], disaster.pos))
    dx = disaster.pos[0] - lm_pos[0]
    dy = disaster.pos[1] - lm_pos[1]
    card = cardinal_cn(dx, dy)
    d_cn, d_py, d_ja = pick_dist(max(abs(dx), abs(dy)))
    cp, c_ja = CARD[card]
    lm = ENT[lm_id]
    dis = ENT[disaster.type]
    verb = "いる" if disaster.type in LIVING else "ある"

    if card:
        return (f"{dis.cn}在{lm.cn}{card}边,{d_cn}。",
                f"{dis.py} zài {lm.py} {cp}biān, {d_py}.",
                f"{dis.ja}は{lm.ja}の{c_ja}に{verb}よ、{d_ja}。")
    return (f"{dis.cn}在{lm.cn}那儿,{d_cn}。",
            f"{dis.py} zài {lm.py} nàr, {d_py}.",
            f"{dis.ja}は{lm.ja}のあたりに{verb}よ、{d_ja}。")


def load_sprite_images(defs, base_dir, target):
    images = {}
    for e in defs:
        en_fn = e.en.lower().replace(" ", "_").replace("'", "") + ".png"
        candidates = [
            os.path.join(base_dir, en_fn),
            os.path.join(base_dir, f"{e.cn}.png"),
            os.path.join(base_dir, f"{e.py}.png"),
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
            except Exception as ex:
                print(f"Failed to load {path}: {ex}")
        if img is None:
            print(f"[img] No image for {e.cn} ({e.en}). "
                  f"Looked in: {[os.path.basename(c) for c in candidates]}")
        images[e.id] = img
    return images


# --------------------------------------------------------------------------
# Widgets
# --------------------------------------------------------------------------
def pick_family(root, prefs, fallback="Arial"):
    have = set(tkfont.families(root))
    for f in prefs:
        if f in have:
            return f
    return fallback


def make_ruby_seg(parent, text, reading, font, ruby_font, bg, fg, ruby_fg):
    """One column: reading (small) above, text below. Plain text keeps an
    empty reading row so every column in a line has the same height."""
    seg = tk.Frame(parent, bg=bg, bd=0, highlightthickness=0)
    tk.Label(seg, text=reading if reading else " ", font=ruby_font, bg=bg,
             fg=ruby_fg, bd=0, padx=0, pady=0).pack()
    tk.Label(seg, text=text, font=font, bg=bg, fg=fg, bd=0,
             padx=0, pady=0).pack()
    return seg


class RubyRow(tk.Frame):
    """A line of text.
    zh: selectable Entry (+ pinyin Entry underneath), as in v6.1.
    ja: ruby columns, furigana above kanji words only."""

    def __init__(self, parent, bg, fg, font, ruby_font, py_font=None,
                 py_fg="#888", ruby_fg="#666", anchor="w", width=None,
                 justify="left"):
        super().__init__(parent, bg=bg, bd=0, highlightthickness=0)
        self.bg, self.fg = bg, fg
        self.font, self.ruby_font, self.py_font = font, ruby_font, py_font
        self.py_fg, self.ruby_fg = py_fg, ruby_fg
        self.anchor, self.width, self.justify = anchor, width, justify
        self._last = None

    @staticmethod
    def _auto_width(text):
        # Entry width is counted in "0" widths: wide (CJK) characters take two
        n = sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1
                for ch in text)
        return n + 2

    def _entry(self, parent, text, font, fg):
        kw = {"width": self.width or self._auto_width(text)}
        e = tk.Entry(parent, font=font, bg=self.bg, fg=fg, bd=0,
                     highlightthickness=0, readonlybackground=self.bg,
                     cursor="xterm", takefocus=1, justify=self.justify, **kw)
        e.insert(0, text)
        e.config(state="readonly")
        return e

    def set(self, lang, zh, py=None, ja=None):
        key = (lang, zh, py, ja)
        if key == self._last:
            return
        self._last = key
        for w in self.winfo_children():
            w.destroy()
        if lang == "ja":
            text = ja if ja is not None else zh
            if not text:
                return
            inner = tk.Frame(self, bg=self.bg, bd=0, highlightthickness=0)
            inner.pack(anchor=self.anchor)
            for t, r in parse_ruby(text):
                make_ruby_seg(inner, t, r, self.font, self.ruby_font, self.bg,
                              self.fg, self.ruby_fg).pack(
                    side="left", anchor="s", padx=(1, 1) if r else 0)
        else:
            if zh:
                self._entry(self, zh, self.font, self.fg).pack(
                    anchor=self.anchor)
            if py:
                self._entry(self, py, self.py_font or self.font,
                            self.py_fg).pack(anchor=self.anchor)


class RubyButton(tk.Frame):
    """Clickable frame that can show ruby text (a normal Button cannot)."""

    def __init__(self, parent, command, bg, fg, font, ruby_font,
                 ruby_fg=None, hover=None):
        super().__init__(parent, bg=bg, relief="raised", bd=1,
                         highlightthickness=0, cursor="hand2")
        self.command = command
        self.bg, self.fg = bg, fg
        self.font, self.ruby_font = font, ruby_font
        self.ruby_fg = ruby_fg or fg
        self.hover = hover or self._lighten(bg)
        self._last = None

    @staticmethod
    def _lighten(hex_color):
        c = hex_color.lstrip("#")
        r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
        r, g, b = (min(255, v + 22) for v in (r, g, b))
        return f"#{r:02x}{g:02x}{b:02x}"

    def set_bg(self, bg, hover=None):
        self.bg = bg
        self.hover = hover or self._lighten(bg)
        self._paint(bg)

    def _all(self):
        out, stack = [self], list(self.winfo_children())
        while stack:
            w = stack.pop()
            out.append(w)
            stack.extend(w.winfo_children())
        return out

    def _paint(self, color):
        for w in self._all():
            try:
                w.config(bg=color)
            except tk.TclError:
                pass

    def _inside(self):
        x, y = self.winfo_pointerxy()
        w = self.winfo_containing(x, y)
        return w is not None and str(w).startswith(str(self))

    def set(self, lang, zh, ja=None):
        key = (lang, zh, ja)
        if key == self._last:
            return
        self._last = key
        for w in self.winfo_children():
            w.destroy()
        holder = tk.Frame(self, bg=self.bg, bd=0, highlightthickness=0)
        holder.pack(expand=True, padx=2, pady=1)
        if lang == "ja":
            for t, r in parse_ruby(ja if ja is not None else zh):
                make_ruby_seg(holder, t, r, self.font, self.ruby_font, self.bg,
                              self.fg, self.ruby_fg).pack(
                    side="left", anchor="s", padx=(1, 1) if r else 0)
        else:
            tk.Label(holder, text=zh, font=self.font, bg=self.bg, fg=self.fg,
                     justify="center", bd=0, padx=0, pady=0).pack()
        for w in self._all():
            w.bind("<ButtonPress-1>", self._press)
            w.bind("<ButtonRelease-1>", self._release)
            w.bind("<Enter>", lambda e: self._paint(self.hover))
            w.bind("<Leave>", self._leave)

    def _press(self, _e):
        self.config(relief="sunken")

    def _release(self, _e):
        self.config(relief="raised")
        if self._inside():
            self.command()

    def _leave(self, _e):
        if not self._inside():
            self._paint(self.bg)


# --------------------------------------------------------------------------
# App
# --------------------------------------------------------------------------
class App:
    def __init__(self, root):
        self.root = root
        root.configure(bg="#f0f0f0")
        root.resizable(False, False)

        self.lang = "zh"
        self.difficulty = "easy"
        self.log_entries = []          # (zh, tag, pinyin, ja)

        self._make_fonts()

        canvas_w = MAP_W + 2 * MARGIN
        canvas_h = MAP_H + 2 * MARGIN
        self.canvas = tk.Canvas(root, width=canvas_w, height=canvas_h,
                                bg="white", highlightthickness=1,
                                highlightbackground="#aaa", takefocus=1)
        self.canvas.grid(row=0, column=0, padx=(8, 4), pady=8)

        map_vocab = tk.Frame(root, bg="#f0f0f0")
        map_vocab.grid(row=1, column=0, padx=(8, 4), pady=(0, 8), sticky="ew")
        self.map_vocab_row = self._row(map_vocab, "#f0f0f0", "#555", "sm",
                                       anchor="center", width=18)
        self.map_vocab_row.pack(side="left", expand=True)
        self.ctrl_vocab_row = self._row(map_vocab, "#f0f0f0", "#555", "sm",
                                        anchor="center", width=18)
        self.ctrl_vocab_row.pack(side="left", expand=True)

        # The panel spans the map and the caption under it, and keeps a fixed
        # size, so switching language never resizes the window.
        self.panel = tk.Frame(root, bg="#f0f0f0", width=410, height=canvas_h)
        self.panel.grid(row=0, column=1, rowspan=2, sticky="ns",
                        padx=(0, 8), pady=8)
        self.panel.grid_propagate(False)
        self.panel.pack_propagate(False)

        base_dir = os.path.join(SCRIPT_DIR, "img_lost_traveler")
        sprite_size = 3 * CELL
        self.landmark_images = load_sprite_images(
            LANDMARK_DEFS, base_dir, sprite_size)
        self.dest_images = load_sprite_images(
            DESTINATIONS, base_dir, sprite_size)
        self.disaster_images = load_sprite_images(
            DISASTER_SPRITES, base_dir, sprite_size)

        self._build_panel()
        self._apply_language_fonts()
        self.new_game()
        self.canvas.focus_set()

    # ---- fonts ----------------------------------------------------------
    def _make_fonts(self):
        F = tkfont.Font
        self.fonts = {
            "lg":  F(family="Arial", size=12, weight="bold"),
            "sm":  F(family="Arial", size=9),
            "xs":  F(family="Arial", size=8),
            "q":   F(family="Arial", size=11, weight="bold"),
            "btn": F(family="Arial", size=9, weight="bold"),
            "py":  F(family="Arial", size=7, slant="italic"),
            # ruby (furigana) fonts, ~60% of the base size
            "r_lg": F(family="Arial", size=7),
            "r_sm": F(family="Arial", size=7),
            "r_xs": F(family="Arial", size=6),
            "r_q":  F(family="Arial", size=7),
            "r_btn": F(family="Arial", size=7),
        }
        self.ja_family = pick_family(self.root, JA_FAMILIES)
        self.zh_family = pick_family(self.root, ZH_FAMILIES)
        # which (font, ruby font) the log uses for each tag
        self.tag_fonts = {
            t: (self.fonts["xs"], self.fonts["r_xs"]) if t == "sys"
            else (self.fonts["sm"], self.fonts["r_sm"]) for t in TAG_COLORS}

    def _apply_language_fonts(self):
        fam = self.ja_family if self.lang == "ja" else self.zh_family
        for f in self.fonts.values():
            f.configure(family=fam)

    def _apply_tag_offsets(self):
        """Japanese log: plain text is raised by the font descent so it lines
        up with the kanji inside the ruby windows."""
        for tag, (font, _ruby) in self.tag_fonts.items():
            off = font.metrics("descent") if self.lang == "ja" else 0
            self.log_widget.tag_config(tag, offset=off)

    def _row(self, parent, bg, fg, size, **kw):
        return RubyRow(parent, bg, fg, self.fonts[size], self.fonts["r_" + size],
                       py_font=self.fonts["py"], **kw)

    def _button(self, parent, command, bg, fg, size, ruby_fg=None):
        return RubyButton(parent, command, bg, fg, self.fonts[size],
                          self.fonts["r_" + size], ruby_fg=ruby_fg)

    # ---- layout ---------------------------------------------------------
    def _build_panel(self):
        p = self.panel
        BG = "#f0f0f0"

        # title (left) + language switch (right) share one row
        top = tk.Frame(p, bg=BG)
        top.pack(fill="x")
        lang_frame = tk.Frame(top, bg=BG)
        lang_frame.pack(side="right", anchor="n")
        self.lang_btns = {}
        for key, label in (("zh", "中文"), ("ja", "日本語")):
            b = tk.Button(lang_frame, text=label, font=self.fonts["btn"],
                          fg="white", relief="raised", bd=1, width=7,
                          command=lambda k=key: self.set_language(k))
            b.pack(side="left", padx=1)
            self.lang_btns[key] = b
        self.title_row = self._row(top, BG, "#000", "lg", anchor="w")
        self.title_row.pack(side="left", padx=(2, 0))

        # difficulty
        df = tk.Frame(p, bg=BG)
        df.pack(fill="x", pady=4)
        self.diff_btns = {}
        for key in DIFFICULTIES:
            btn = self._button(df, lambda k=key: self.set_difficulty(k),
                               "#95a5a6", "white", "btn", ruby_fg="#f2f2f2")
            btn.pack(side="left", fill="x", expand=True, padx=1)
            self.diff_btns[key] = btn

        # target card
        tf = tk.Frame(p, bg="#fff8e1", relief="solid", bd=1)
        tf.pack(fill="x", pady=4)
        self.target_label = self._row(tf, "#fff8e1", "#888", "xs")
        self.target_label.pack(anchor="w", padx=6, pady=(3, 0))
        self.target_row = self._row(tf, "#fff8e1", "#000", "q",
                                    py_fg="#888")
        self.target_row.pack(fill="x", padx=6, pady=(0, 4))

        # status line
        sf = tk.Frame(p, bg=BG)
        sf.pack(fill="x", pady=(2, 0))
        self.stamina_row = self._row(sf, BG, "#222", "sm")
        self.stamina_row.pack(side="left")
        self.round_row = self._row(sf, BG, "#666", "sm", anchor="e",
                                   width=22, justify="right")
        self.round_row.pack(side="right")
        self.extra_row = self._row(p, BG, "#b9770e", "xs")
        self.extra_row.pack(fill="x")

        self.stamina_canvas = tk.Canvas(p, width=380, height=8,
                                        bg="#dddddd", highlightthickness=0)
        self.stamina_canvas.pack(fill="x", pady=(2, 4))

        self.ask_btn = self._button(p, self.ask, "#f39c12", "white", "btn",
                                    ruby_fg="#fff3e0")
        self.ask_btn.pack(fill="x", pady=2)

        # landmark list
        lmf = tk.Frame(p, bg=BG)
        lmf.pack(fill="x", pady=3)
        self.lm_header = self._row(lmf, BG, "#666", "xs")
        self.lm_header.grid(row=0, column=0, columnspan=6, sticky="w",
                            pady=(0, 2))
        self.lm_rows = {}
        for i, e in enumerate(LANDMARK_DEFS):
            r, c = i // 3 + 1, (i % 3) * 2
            tk.Canvas(lmf, width=10, height=10, bg=e.color,
                      highlightthickness=0).grid(
                          row=r, column=c, padx=(2, 1), pady=1, sticky="nw")
            row = self._row(lmf, BG, "#000", "xs", py_fg="#888")
            row.grid(row=r, column=c + 1, padx=(0, 4), pady=1, sticky="w")
            self.lm_rows[e.id] = row

        # bottom items are packed first (side=bottom) so the log is the
        # part that shrinks if a language needs more height
        bottom = tk.Frame(p, bg=BG)
        bottom.pack(side="bottom", fill="x", pady=(3, 0))
        self.copy_btn = self._button(bottom, self.copy_log, "#e0e0e0", "#000",
                                     "xs", ruby_fg="#555")
        self.copy_btn.pack(side="left", fill="both", expand=True, padx=(0, 1))
        self.restart_btn = self._button(bottom, self.new_game, "#e0e0e0",
                                        "#000", "xs", ruby_fg="#555")
        self.restart_btn.pack(side="left", fill="both", expand=True, padx=(1, 0))

        mf = tk.Frame(p, bg=BG)
        mf.pack(side="bottom", fill="x", pady=2)
        for i in range(3):
            mf.rowconfigure(i, weight=1, uniform="r")
            mf.columnconfigure(i, weight=1, uniform="c")
        layout = [
            ("up-left", 0, 0), ("up", 0, 1), ("up-right", 0, 2),
            ("left",    1, 0), (None, 1, 1), ("right",    1, 2),
            ("dn-left", 2, 0), ("down", 2, 1), ("dn-right", 2, 2),
        ]
        self.dir_btns = {}
        for key, r, c in layout:
            if key is None:
                cell = tk.Frame(mf, bg="#f1c40f", relief="ridge", bd=1)
                cell.grid(row=r, column=c, padx=1, pady=1, sticky="nsew")
                self.you_row = self._row(cell, "#f1c40f", "#000", "xs",
                                         anchor="center", py_fg="#333")
                self.you_row.pack(expand=True)
            else:
                b = self._button(mf, lambda k=key: self.move(k), "#3498db",
                                 "white", "xs", ruby_fg="#e8f4fd")
                b.grid(row=r, column=c, padx=1, pady=1, sticky="nsew")
                self.dir_btns[key] = b

        # log fills whatever is left
        lf = tk.Frame(p, bg="white", relief="solid", bd=1)
        lf.pack(fill="both", expand=True, pady=4)
        self.log_widget = tk.Text(lf, wrap="word", height=5,
                                  font=self.fonts["sm"], bg="white", bd=0,
                                  padx=6, pady=4, state="disabled",
                                  cursor="xterm", takefocus=1, insertwidth=0)
        self.log_widget.pack(fill="both", expand=True)
        for tag, color in TAG_COLORS.items():
            self.log_widget.tag_config(
                tag, foreground=color, font=self.tag_fonts[tag][0])
        self.log_widget.tag_config("py", foreground="#999",
                                   font=self.fonts["py"])

    # ---- language -------------------------------------------------------
    def set_language(self, lang):
        if lang == self.lang:
            return
        self.lang = lang
        self._apply_language_fonts()
        self._apply_tag_offsets()
        self.refresh_texts()
        self.refresh_lm_labels()
        self.update_status()
        self._render_log()

    def refresh_texts(self):
        L = self.lang
        self.root.title("迷路旅行者 · Lost Traveler" if L == "zh"
                        else "迷子の旅人 · Lost Traveler")
        self.title_row.set(L, "迷路旅行者 Mílù Lǚxíngzhě", None,
                           "<迷子|まいご>の<旅人|たびびと>")
        for key, b in self.lang_btns.items():
            b.config(bg="#2c3e50" if key == L else "#95a5a6",
                     activebackground="#2c3e50" if key == L else "#95a5a6",
                     activeforeground="white")
        for key, (zh, ja) in DIFFICULTIES.items():
            self.diff_btns[key].set(L, zh, ja)
        self._update_diff_buttons()
        self.ask_btn.set(L, "问路  wènlù  —  ask a local",
                         "<道|みち>を<聞|き>く · ask a local")
        self.lm_header.set(L, "已知地点 Yǐzhī dìdiǎn · Known landmarks (x, y)",
                           None, "<知|し>っている<場所|ばしょ> · Known landmarks (x, y)")
        for key, b in self.dir_btns.items():
            zh, py, ja, _dx, _dy = DIRS[key]
            b.set(L, f"{zh}\n{py}", ja)
        self.you_row.set(L, "你", "nǐ", "あなた")
        self.copy_btn.set(L, "复制记录\nFùzhì jìlù · Copy log",
                          "<記録|きろく>をコピー · Copy log")
        self.restart_btn.set(L, "重新开始\nChóngxīn kāishǐ · Restart",
                             "<最初|さいしょ>から · Restart")
        self.map_vocab_row.set(L, "地图 dìtú · map", None,
                               "<地図|ちず> · map")
        self.ctrl_vocab_row.set(L, "旅行 lǚxíng · travel", None,
                                "<旅行|りょこう> · travel")
        self._refresh_target_panel()

    def set_difficulty(self, key):
        if key == self.difficulty:
            return
        self.difficulty = key
        self._update_diff_buttons()
        self.new_game()

    def _update_diff_buttons(self):
        for key, btn in self.diff_btns.items():
            btn.set_bg("#27ae60" if key == self.difficulty else "#95a5a6")

    # ---- game -----------------------------------------------------------
    def new_game(self):
        world = generate_world(self.difficulty)
        self.player = world["player"]
        self.landmarks = world["landmarks"]
        self.destinations = world["destinations"]
        self.obstacles_all = world["obstacles"]
        self.disasters = world["disasters"]

        order = list(DEST_IDS)
        random.shuffle(order)
        self.mission_order = order
        self.mission_idx = 0
        self.current_target = order[0]
        self.visited = set()

        self.turn = 0
        self.dest_visible_until = {}

        self.seen_obstacles = set()
        self.stamina = STAMINA
        self.game_over = False
        self.won = False

        self.rest_cooldown_until = -1
        self.hotel_cooldown_until = -1
        self.revive_cooldown_until = -1

        self.log_clear()
        if self.difficulty == "hard":
            self.log("困难模式:有灾害!灾害有 3×3 危险区,进入即死。"
                     "其中一个工地已经塌方。",
                     "danger",
                     "kùnnán móshì: yǒu zāihài! zāihài yǒu 3×3 wēixiǎn qū, "
                     "jìnrù jí sǐ. qízhōng yī gè gōngdì yǐjīng tāfāng.",
                     "<難|むずか>しいモード：<災害|さいがい>があります！"
                     "<災害|さいがい>の<周|まわ>りの3×3は<危険|きけん>エリア、"
                     "<入|はい>ると<即死|そくし>します。"
                     "<工事現場|こうじげんば>の1つはすでに<崩落|ほうらく>しています。")
        else:
            self.log("简单模式:没有灾害,只需找到目的地。", "sys",
                     "jiǎndān móshì: méiyǒu zāihài, zhǐ xū zhǎodào mùdìdì.",
                     "<簡単|かんたん>モード：<災害|さいがい>はありません。"
                     "<目的地|もくてきち>を<見|み>つけるだけです。")

        n = len(self.mission_order)
        self.log(f"你迷路了。体力:{STAMINA} 步。共 {n} 个任务。", "sys",
                 f"nǐ mílù le. tǐlì: {STAMINA} bù. gòng {n} gè rènwu.",
                 f"<道|みち>に<迷|まよ>いました。<体力|たいりょく>は{STAMINA}。"
                 f"ミッションは<全部|ぜんぶ>で{n}つ。")
        self.log("按「问路」向当地人打听,再走过去。", "sys",
                 "àn “wènlù” xiàng dāngdìrén dǎtīng, zài zǒu guòqù.",
                 "「<道|みち>を<聞|き>く」で<地元|じもと>の<人|ひと>に"
                 "<尋|たず>ねて、そこへ<歩|ある>こう。")
        self.log(f"餐厅 +{REST_RECOVER}/{REST_COOLDOWN}cd, "
                 f"酒店 +{HOTEL_RECOVER}/{HOTEL_COOLDOWN}cd, "
                 f"医院复活/{REVIVE_COOLDOWN}cd.", "sys",
                 f"cāntīng +{REST_RECOVER}/{REST_COOLDOWN}cd, "
                 f"jiǔdiàn +{HOTEL_RECOVER}/{HOTEL_COOLDOWN}cd, "
                 f"yīyuàn fùhuó/{REVIVE_COOLDOWN}cd.",
                 f"レストラン +{REST_RECOVER}/{REST_COOLDOWN}cd、"
                 f"ホテル +{HOTEL_RECOVER}/{HOTEL_COOLDOWN}cd、"
                 f"<病院|びょういん>で<復活|ふっかつ>/{REVIVE_COOLDOWN}cd。")

        self.refresh_texts()
        self.update_fov()
        if self.difficulty == "hard":
            self.check_disaster_fov()
        self.refresh_lm_labels()
        self.draw()
        self.update_status()

    def _refresh_target_panel(self):
        if not hasattr(self, "current_target"):
            return
        e = ENT[self.current_target]
        i, n = self.mission_idx + 1, len(self.mission_order)
        self.target_label.set(
            self.lang, f"目标 Mùbiāo · Target  ({i}/{n})", None,
            f"<目標|もくひょう> · Target  ({i}/{n})")
        self.target_row.set(self.lang, e.cn, e.py, e.ja)

    def refresh_lm_labels(self):
        cds = {"hotel": self.hotel_cooldown_until,
               "hospital": self.revive_cooldown_until,
               "restaurant": self.rest_cooldown_until}
        for e in LANDMARK_DEFS:
            x, y = self.landmarks[e.id]
            tail = ""
            if e.id in cds and self.turn < cds[e.id]:
                tail = f" {cds[e.id] - self.turn}"
            self.lm_rows[e.id].set(
                self.lang, f"{e.cn} ({x},{y}){tail}", e.py,
                f"{e.ja} ({x},{y}){tail}")

    def update_fov(self):
        for c in fov_cells(self.player, FOV_R):
            if c in self.obstacles_all:
                self.seen_obstacles.add(c)

        for dest_id, dest_pos in self.destinations.items():
            if chebyshev(dest_pos, self.player) <= FOV_R:
                was_visible = self.turn <= self.dest_visible_until.get(dest_id, -1)
                self.dest_visible_until[dest_id] = self.turn + DEST_MEMORY
                if (not was_visible
                        and dest_id != self.current_target
                        and dest_id not in self.visited):
                    e = ENT[dest_id]
                    self.log(f"看到【{e.cn}】(不是当前目标,{DEST_MEMORY}回合内会消失)",
                             "sys",
                             f"kàndào {e.py} (bù shì dāngqián mùbiāo, "
                             f"{DEST_MEMORY} huíhé nèi huì xiāoshī)",
                             f"【{e.ja}】を<見|み>つけた（<今|いま>の<目標|もくひょう>"
                             f"ではないので、{DEST_MEMORY}ターン<以内|いない>に"
                             f"<消|き>えます）")

    def check_disaster_fov(self):
        for d in self.disasters:
            if not d.seen and chebyshev(d.pos, self.player) <= DISASTER_FOV_R:
                d.seen = True
                e = ENT[d.type]
                self.log(f"发现【{e.cn}】!", "danger", f"fāxiàn {e.py}!",
                         f"【{e.ja}】を<発見|はっけん>！")

    def _is_dest_visible(self, dest_id):
        if dest_id in self.visited:
            return True
        return self.turn <= self.dest_visible_until.get(dest_id, -1)

    def move(self, key):
        if self.game_over:
            return
        dx, dy = DIRS[key][3], DIRS[key][4]
        self.try_move(dx, dy)

    def try_move(self, dx, dy):
        if self.game_over:
            return
        nx, ny = self.player[0] + dx, self.player[1] + dy
        if not (0 <= nx < GRID and 0 <= ny < GRID):
            return
        if (nx, ny) in self.obstacles_all:
            self.log("前面是施工工地,过不去。", "sys",
                     "qiánmiàn shì shīgōng gōngdì, guò bù qù.",
                     "<前|まえ>は<工事現場|こうじげんば>です。<通|とお>れません。")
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

        target_pos = self.destinations[self.current_target]
        if self.player == target_pos and self.current_target not in self.visited:
            self.draw(); self.refresh_lm_labels(); self.update_status()
            self.complete_mission()
            return

        self.draw()
        self.refresh_lm_labels()
        self.update_status()

        if self.stamina <= 0:
            if not self.try_revive("exhaust"):
                self.end_game()

    def disaster_killer(self):
        for d in self.disasters:
            if chebyshev(self.player, d.pos) <= 1:
                return d.type
        return None

    def move_disasters(self):
        for d in self.disasters:
            if not d.moving:
                continue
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

    def try_revive(self, killer="exhaust"):
        if self.turn < self.revive_cooldown_until:
            return False
        hx, hy = self.landmarks["hospital"]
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

        k = ENT[killer]
        self.log(f"医院就在附近,医生及时赶到!你被送回医院,体力恢复一半。"
                 f"({REVIVE_COOLDOWN} 步冷却) [死因: {k.cn}]",
                 "revive",
                 f"yīyuàn jiù zài fùjìn, yīshēng jíshí gǎndào! "
                 f"nǐ bèi sònghuí yīyuàn, tǐlì huīfù yībàn. "
                 f"({REVIVE_COOLDOWN} bù lěngquè)",
                 f"<病院|びょういん>が<近|ちか>くにあり、<医者|いしゃ>がすぐ"
                 f"<駆|か>けつけた！<病院|びょういん>に<運|はこ>ばれ、"
                 f"<体力|たいりょく>が<半分|はんぶん><回復|かいふく>した。"
                 f"({REVIVE_COOLDOWN} cd) [<死因|しいん>：{k.ja}]")
        return True

    def check_recovery(self):
        for lm_id, lm_pos in self.landmarks.items():
            if lm_pos != self.player:
                continue
            if lm_id == "restaurant":
                if self.turn >= self.rest_cooldown_until and self.stamina < STAMINA:
                    add = min(REST_RECOVER, STAMINA - self.stamina)
                    self.stamina += add
                    self.rest_cooldown_until = self.turn + REST_COOLDOWN
                    self.log(f"在餐厅吃了点东西,体力 +{add}。"
                             f"({REST_COOLDOWN} 步冷却)", "win",
                             f"zài cāntīng chī le diǎn dōngxi, tǐlì +{add}. "
                             f"({REST_COOLDOWN} bù lěngquè)",
                             f"レストランで<少|すこ>し<食|た>べた。"
                             f"<体力|たいりょく> +{add}。({REST_COOLDOWN} cd)")
            elif lm_id == "hotel":
                if self.turn >= self.hotel_cooldown_until and self.stamina < STAMINA:
                    add = min(HOTEL_RECOVER, STAMINA - self.stamina)
                    self.stamina += add
                    self.hotel_cooldown_until = self.turn + HOTEL_COOLDOWN
                    self.log(f"在酒店休息了一会儿,体力 +{add}。"
                             f"({HOTEL_COOLDOWN} 步冷却)", "win",
                             f"zài jiǔdiàn xiūxi le yīhuìr, tǐlì +{add}. "
                             f"({HOTEL_COOLDOWN} bù lěngquè)",
                             f"ホテルでしばらく<休|やす>んだ。"
                             f"<体力|たいりょく> +{add}。({HOTEL_COOLDOWN} cd)")

    def complete_mission(self):
        name = self.current_target
        e = ENT[name]
        i, n = self.mission_idx + 1, len(self.mission_order)
        self.visited.add(name)
        self.log(f"✓ 找到了【{e.cn}】!(任务 {i}/{n} 完成)", "win",
                 f"zhǎodào le {e.py}! (rènwu {i}/{n} wánchéng)",
                 f"✓ 【{e.ja}】を<見|み>つけた！"
                 f"（ミッション {i}/{n} <完了|かんりょう>）")

        if self.mission_idx >= len(self.mission_order) - 1:
            self.win_game()
            return

        self.mission_idx += 1
        self.current_target = self.mission_order[self.mission_idx]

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
                     f"(dāngqián {self.stamina}/{STAMINA}).",
                     f"ひと<休|やす>みした。<体力|たいりょく> +{gained}"
                     f"（<現在|げんざい> {self.stamina}/{STAMINA}）。")
        else:
            self.log(f"体力已满,这次没有额外恢复。({self.stamina}/{STAMINA})",
                     "sys",
                     f"tǐlì yǐ mǎn, zhè cì méiyǒu èwài huīfù. "
                     f"({self.stamina}/{STAMINA})",
                     f"<体力|たいりょく>は<満|まん>タンなので、<今回|こんかい>は"
                     f"<追加|ついか>の<回復|かいふく>はありません。"
                     f"({self.stamina}/{STAMINA})")

        ne = ENT[self.current_target]
        i, n = self.mission_idx + 1, len(self.mission_order)
        self.log(f"新目标:{ne.cn} (任务 {i}/{n})", "sys",
                 f"xīn mùbiāo: {ne.py} (rènwu {i}/{n})",
                 f"<新|あたら>しい<目標|もくひょう>：{ne.ja}（ミッション {i}/{n}）")

    def win_game(self):
        self.game_over = True
        self.won = True
        n = len(self.mission_order)
        self.log(f"🎉 太棒了!你完成了全部 {n} 个任务!", "win",
                 f"tài bàng le! nǐ wánchéng le quánbù {n} gè rènwu!",
                 f"🎉 すごい！<全部|ぜんぶ>で{n}つのミッションを"
                 f"<完了|かんりょう>した！")
        self.log("游戏胜利!按「重新开始」/ Restart 再来一局。", "win",
                 "yóuxì shènglì! àn “chóngxīn kāishǐ” / Restart "
                 "zàilái yī jú.",
                 "<勝利|しょうり>！「<最初|さいしょ>から」を<押|お>して、"
                 "もう<一度|いちど>あそぼう。")
        self.update_status()

    def end_game(self):
        self.game_over = True
        self.won = False
        self.log("体力用完了。游戏结束。", "err",
                 "tǐlì yòng wán le. yóuxì jiéshù.",
                 "<体力|たいりょく>が<尽|つ>きた。ゲームオーバー。")
        self._log_score()

    def end_game_killed(self, killer):
        self.game_over = True
        self.won = False
        k = ENT[killer]
        self.log(f"你被【{k.cn}】击中了!游戏结束。", "danger",
                 f"nǐ bèi {k.py} jīzhòng le! yóuxì jiéshù.",
                 f"【{k.ja}】に<当|あ>たってしまった！ゲームオーバー。")
        self._log_score()

    def _log_score(self):
        v, n = len(self.visited), len(self.mission_order)
        self.log(f"你完成了 {v} / {n} 个任务。", "sys",
                 f"nǐ wánchéng le {v} / {n} gè rènwu.",
                 f"<完了|かんりょう>したミッション：{v} / {n}")

    def ask(self):
        if self.game_over:
            return
        target = self.current_target
        e = ENT[target]
        self.log(f"你:请问,{e.cn}在哪里?", "me",
                 f"nǐ: qǐngwèn, {e.py} zài nǎlǐ?",
                 f"あなた：すみません、{e.ja}はどこですか？")
        lm_id, lm_pos = min(
            self.landmarks.items(),
            key=lambda kv: chebyshev(kv[1], self.destinations[target]))
        zh, py, ja = make_local_hint(self.destinations[target], lm_pos, lm_id)
        self.log(f"当地人:「{zh}」", "local",
                 f"dāngdìrén: “{py}”",
                 f"<地元|じもと>の<人|ひと>：「{ja}」")

        if self.difficulty == "hard":
            nearby = [d for d in self.disasters
                      if chebyshev(d.pos, self.player) <= WARN_RADIUS]
            nearby.sort(key=lambda d: chebyshev(d.pos, self.player))
            nearby = nearby[:3]
            if nearby:
                parts = [make_danger_warning(d, self.landmarks) for d in nearby]
                self.log("当地人:小心! " + " ".join(p[0] for p in parts),
                         "danger",
                         "dāngdìrén: xiǎoxīn! " + " ".join(p[1] for p in parts),
                         "<地元|じもと>の<人|ひと>：<気|き>をつけて！ "
                         + " ".join(p[2] for p in parts))

    def update_status(self):
        zh_x, ja_x = [], []
        if self.turn >= self.revive_cooldown_until:
            hx, hy = self.landmarks["hospital"]
            if chebyshev(self.player, (hx, hy)) <= REVIVE_RADIUS:
                zh_x.append("[复活可用]")
                ja_x.append("[<復活|ふっかつ><可能|かのう>]")
        if self.turn < self.rest_cooldown_until:
            n = self.rest_cooldown_until - self.turn
            zh_x.append(f"[餐厅冷却 {n}]")
            ja_x.append(f"[レストランcd {n}]")
        if self.turn < self.hotel_cooldown_until:
            n = self.hotel_cooldown_until - self.turn
            zh_x.append(f"[酒店冷却 {n}]")
            ja_x.append(f"[ホテルcd {n}]")
        if self.turn < self.revive_cooldown_until:
            n = self.revive_cooldown_until - self.turn
            zh_x.append(f"[医院冷却 {n}]")
            ja_x.append(f"[<病院|びょういん>cd {n}]")

        x, y = self.player
        s = self.stamina
        self.stamina_row.set(
            self.lang,
            f"体力 tǐlì {s}/{STAMINA}   位置 wèizhì ({x}, {y})", None,
            f"<体力|たいりょく> {s}/{STAMINA}   <位置|いち> ({x}, {y})")
        i, n = self.mission_idx + 1, len(self.mission_order)
        self.round_row.set(self.lang, f"任务 rènwu {i}/{n}", None,
                           f"ミッション {i}/{n}")
        self.extra_row.set(self.lang, " ".join(zh_x), None, " ".join(ja_x))

        self.stamina_canvas.update_idletasks()
        w = self.stamina_canvas.winfo_width() or 380
        frac = max(0, self.stamina) / STAMINA
        color = ("#27ae60" if frac > 0.5
                 else "#f39c12" if frac > 0.25 else "#e74c3c")
        self.stamina_canvas.delete("all")
        self.stamina_canvas.create_rectangle(0, 0, w * frac, 8,
                                             fill=color, outline="")

    # ---- drawing --------------------------------------------------------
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
            c.create_line(MARGIN + i * CELL, MARGIN,
                          MARGIN + i * CELL, MARGIN + MAP_H, fill=color)
            c.create_line(MARGIN, MARGIN + i * CELL,
                          MARGIN + MAP_W, MARGIN + i * CELL, fill=color)
        for i in range(0, GRID, 10):
            c.create_text(MARGIN + i * CELL + CELL / 2, MARGIN + MAP_H + 12,
                          text=str(i), font=self.fonts["xs"], fill="#999")
            c.create_text(MARGIN - 14,
                          MARGIN + (GRID - 1 - i) * CELL + CELL / 2,
                          text=str(i), font=self.fonts["xs"], fill="#999")

        px, py = to_screen(*self.player)
        fov_size = (2 * FOV_R + 1) * CELL
        c.create_rectangle(px - fov_size / 2, py - fov_size / 2,
                           px + fov_size / 2, py + fov_size / 2,
                           outline="#f1c40f", width=2, dash=(4, 2),
                           fill="#fffbe6", stipple="gray25")

        if self.difficulty == "hard":
            dis_fov_size = (2 * DISASTER_FOV_R + 1) * CELL
            c.create_rectangle(px - dis_fov_size / 2, py - dis_fov_size / 2,
                               px + dis_fov_size / 2, py + dis_fov_size / 2,
                               outline="#e74c3c", width=1, dash=(2, 3),
                               fill="")

        half = 1.5 * CELL

        cds = {"hotel": self.hotel_cooldown_until,
               "hospital": self.revive_cooldown_until,
               "restaurant": self.rest_cooldown_until}
        for e in LANDMARK_DEFS:
            gx, gy = self.landmarks[e.id]
            sx, sy = to_screen(gx, gy)
            img = self.landmark_images.get(e.id)
            if img is not None:
                c.create_image(sx, sy, image=img, anchor="center")
            else:
                c.create_oval(sx - 5, sy - 5, sx + 5, sy + 5,
                              fill=e.color, outline="white", width=1)

            cooldown_until = cds.get(e.id, -1)
            remaining = (cooldown_until - self.turn
                         if cooldown_until > self.turn else 0)

            if remaining > 0:
                c.create_rectangle(sx - half, sy - half, sx + half, sy + half,
                                   outline=e.color, width=2,
                                   dash=(3, 2), fill="")
                self._draw_cooldown_badge(c, sx, sy, half, e.color, remaining)
            else:
                c.create_rectangle(sx - half, sy - half, sx + half, sy + half,
                                   outline=e.color, width=2, fill="")

            if (e.id == "hospital"
                    and self.turn >= self.revive_cooldown_until
                    and chebyshev((gx, gy), self.player) <= REVIVE_RADIUS):
                r = half + 4
                c.create_rectangle(sx - r, sy - r, sx + r, sy + r,
                                   outline="#16a085", width=1,
                                   dash=(2, 3), fill="")

        for e in DESTINATIONS:
            if not self._is_dest_visible(e.id):
                continue
            gx, gy = self.destinations[e.id]
            sx, sy = to_screen(gx, gy)
            img = self.dest_images.get(e.id)
            if img is not None:
                c.create_image(sx, sy, image=img, anchor="center")
            else:
                c.create_oval(sx - 5, sy - 5, sx + 5, sy + 5,
                              fill=e.color, outline="white", width=1)
            c.create_oval(sx - 2, sy - 2, sx + 2, sy + 2,
                          fill=e.color, outline="white", width=1)

            if e.id in self.visited:
                c.create_rectangle(sx - half, sy - half, sx + half, sy + half,
                                   outline="#27ae60", width=2, fill="")
                c.create_text(sx + half - 4, sy - half + 4, text="✓",
                              font=("Arial", 9, "bold"), fill="#27ae60")
            elif e.id == self.current_target:
                c.create_rectangle(sx - half, sy - half, sx + half, sy + half,
                                   outline="#f39c12", width=3, fill="")
            else:
                c.create_rectangle(sx - half, sy - half, sx + half, sy + half,
                                   outline="#bbbbbb", width=1, fill="")

        for ox, oy in self.seen_obstacles:
            sx, sy = to_screen(ox, oy)
            r = 4
            c.create_polygon(sx, sy - r, sx - r * 0.9, sy + r * 0.7,
                             sx + r * 0.9, sy + r * 0.7,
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
                    c.create_oval(sx - 6, sy - 6, sx + 6, sy + 6,
                                  fill="#e74c3c", outline="white", width=1)
                c.create_rectangle(sx - half, sy - half, sx + half, sy + half,
                                   outline="#e74c3c", width=2, fill="")
                c.create_rectangle(sx - half + 2, sy - half + 2,
                                   sx + half - 2, sy + half - 2,
                                   outline="#c0392b", width=1,
                                   dash=(2, 2), fill="")

        c.create_oval(px - 5, py - 5, px + 5, py + 5,
                      fill="#f1c40f", outline="#222", width=2)

    # ---- log ------------------------------------------------------------
    def log(self, zh, tag, pinyin=None, ja=None):
        entry = (zh, tag, pinyin, ja if ja is not None else zh)
        self.log_entries.append(entry)
        w = self.log_widget
        w.config(state="normal")
        self._render_entry(entry)
        while len(self.log_entries) > LOG_MAX:
            old = self.log_entries.pop(0)
            n = self._entry_lines(old)
            w.delete("1.0", f"{n + 1}.0")
        w.config(state="disabled")
        self._scroll_log_to_end()

    def _entry_lines(self, entry):
        # number of text lines an entry occupies in the current language
        return 2 if (self.lang == "zh" and entry[2]) else 1

    def _render_entry(self, entry):
        zh, tag, py, ja = entry
        w = self.log_widget
        if self.lang == "ja":
            font, ruby_font = self.tag_fonts[tag]
            for text, reading in parse_ruby(ja):
                if reading is None:
                    w.insert("end", text, tag)
                else:
                    seg = make_ruby_seg(w, text, reading, font, ruby_font,
                                        "white", TAG_COLORS[tag], "#777")
                    # baseline: window bottom = text baseline. The label's own
                    # descent is made up for by raising plain text (tag offset,
                    # see _apply_tag_offsets) so kanji and kana share a baseline.
                    w.window_create("end", window=seg, align="baseline", padx=1)
            w.insert("end", "\n", tag)
        else:
            w.insert("end", zh + "\n", tag)
            if py:
                w.insert("end", f"   {py}\n", "py")

    def _render_log(self):
        w = self.log_widget
        w.config(state="normal")
        w.config(wrap="char" if self.lang == "ja" else "word")
        w.delete("1.0", "end")
        for entry in self.log_entries:
            self._render_entry(entry)
        w.config(state="disabled")
        self._scroll_log_to_end()

    def _scroll_log_to_end(self):
        # embedded ruby windows only get their height after layout, so
        # measure first, then scroll (and once more when idle)
        self.log_widget.update_idletasks()
        self.log_widget.see("end")
        self.log_widget.after_idle(lambda: self.log_widget.see("end"))

    def log_clear(self):
        self.log_entries = []
        w = self.log_widget
        w.config(state="normal")
        w.delete("1.0", "end")
        w.config(state="disabled")

    def copy_log(self):
        lines = []
        for zh, _tag, py, ja in self.log_entries:
            if self.lang == "ja":
                lines.append(ruby_paren(ja))
            else:
                lines.append(zh)
                if py:
                    lines.append(f"   {py}")
        self.root.clipboard_clear()
        self.root.clipboard_append("\n".join(lines))


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()