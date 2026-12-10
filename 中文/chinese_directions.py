#!/usr/bin/env python3
"""
小明问路 v2 — 8-direction Chinese practice with construction-site obstacles.
Xiao Ming (NPC) walks a 2D grid. You tell him how to reach a random target
in Chinese. 8 directions: 前/后/左/右 + 左上/右上/左下/右下.
A 步数 (steps) spinner lets you command "往右上走 3 步".
Three 施工工地 (construction sites) block movement. Hint uses BFS.

Requires Python 3 (tkinter built-in).
Run:  python xiaoming_directions_v2.py
"""

import tkinter as tk
from tkinter import font as tkfont
from collections import deque
import random

CELL   = 62
GRID   = 9
MARGIN = 38
MAP_W  = CELL * GRID
MAP_H  = CELL * GRID
N_OBS  = 3

PLACE_DEFS = [
    ("酒店",   "jiǔdiàn",    "Hotel",         "#e74c3c"),
    ("火车站", "huǒchēzhàn", "Train Station", "#e67e22"),
    ("医院",   "yīyuàn",     "Hospital",      "#16a085"),
    ("银行",   "yínháng",    "Bank",          "#2980b9"),
    ("洗手间", "xǐshǒujiān", "Toilet",        "#8e44ad"),
    ("地铁站", "dìtiězhàn",  "Subway",        "#d35400"),
    ("超市",   "chāoshì",    "Supermarket",   "#27ae60"),
    ("餐厅",   "cāntīng",    "Restaurant",    "#c0392b"),
    ("机场",   "jīchǎng",    "Airport",       "#34495e"),
]

# key -> (char, pinyin, dx, dy, phrase, phrase-pinyin)
DIRS = {
    "up":       ("前",   "qián",      0,  1, "往前走",   "wǎng qián zǒu"),
    "down":     ("后",   "hòu",       0, -1, "往后走",   "wǎng hòu zǒu"),
    "left":     ("左",   "zuǒ",      -1,  0, "往左走",   "wǎng zuǒ zǒu"),
    "right":    ("右",   "yòu",       1,  0, "往右走",   "wǎng yòu zǒu"),
    "up-left":  ("左上", "zuǒshàng", -1,  1, "往左上走", "wǎng zuǒ shàng zǒu"),
    "up-right": ("右上", "yòushàng",  1,  1, "往右上走", "wǎng yòu shàng zǒu"),
    "dn-left":  ("左下", "zuǒxià",   -1, -1, "往左下走", "wǎng zuǒ xià zǒu"),
    "dn-right": ("右下", "yòuxià",    1, -1, "往右下走", "wǎng yòu xià zǒu"),
}

# Order matters for BFS: try cardinals first so hints prefer them
NEIGHBORS = [(0,1),(0,-1),(1,0),(-1,0),
             (1,1),(1,-1),(-1,1),(-1,-1)]


def to_screen(gx, gy):
    return (MARGIN + gx * CELL + CELL / 2,
            MARGIN + (GRID - 1 - gy) * CELL + CELL / 2)


def to_grid(sx, sy):
    return (int((sx - MARGIN) // CELL),
            GRID - 1 - int((sy - MARGIN) // CELL))


def bfs_path(start, goal, blocked):
    """Return shortest path [start, ..., goal] using 8-direction moves, or None."""
    if start == goal:
        return [start]
    blocked = set(blocked) - {goal}
    q = deque([start])
    prev = {start: None}
    while q:
        cur = q.popleft()
        if cur == goal:
            break
        for dx, dy in NEIGHBORS:
            nxt = (cur[0] + dx, cur[1] + dy)
            if (0 <= nxt[0] < GRID and 0 <= nxt[1] < GRID
                    and nxt not in blocked and nxt not in prev):
                prev[nxt] = cur
                q.append(nxt)
    if goal not in prev:
        return None
    path, cur = [], goal
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    return list(reversed(path))


def key_of_delta(dx, dy):
    for k, (_, _, kdx, kdy, _, _) in DIRS.items():
        if kdx == dx and kdy == dy:
            return k
    return None


def path_to_runs(path):
    """Compress a list of cells into [ [dir_key, count], ... ] runs."""
    runs = []
    for i in range(1, len(path)):
        dx = path[i][0] - path[i - 1][0]
        dy = path[i][1] - path[i - 1][1]
        k = key_of_delta(dx, dy)
        if runs and runs[-1][0] == k:
            runs[-1][1] += 1
        else:
            runs.append([k, 1])
    return runs


def describe_route(path):
    runs = path_to_runs(path)
    if not runs:
        return ""
    parts = []
    for k, n in runs:
        _, _, _, _, phrase, _ = DIRS[k]
        parts.append(phrase if n == 1 else f"{phrase} {n} 步")
    return " → ".join(parts)


class App:
    def __init__(self, root):
        self.root = root
        root.title("小明问路 v2 · 8 Directions + Construction Sites")
        root.configure(bg="#f0f0f0")
        root.resizable(False, False)

        self.f_cn    = tkfont.Font(family="Arial", size=11, weight="bold")
        self.f_py    = tkfont.Font(family="Arial", size=8,  slant="italic")
        self.f_small = tkfont.Font(family="Arial", size=10)
        self.f_big   = tkfont.Font(family="Arial", size=15, weight="bold")
        self.f_q     = tkfont.Font(family="Arial", size=13, weight="bold")
        self.f_btn   = tkfont.Font(family="Arial", size=10, weight="bold")

        self._pending = None

        canvas_h = MAP_H + 2 * MARGIN + 26
        self.canvas = tk.Canvas(root, width=MAP_W + 2 * MARGIN,
                                height=canvas_h, bg="white",
                                highlightthickness=1,
                                highlightbackground="#bbb")
        self.canvas.grid(row=0, column=0, padx=(10, 6), pady=10)
        self.canvas.bind("<Button-1>", self.on_click)

        self.panel = tk.Frame(root, bg="#f0f0f0", width=430, height=canvas_h)
        self.panel.grid(row=0, column=1, sticky="ns", padx=(0, 10), pady=10)
        self.panel.grid_propagate(False)

        self._build_panel()
        self.new_game()

    # ------------------------------------------------------------ UI
    def _build_panel(self):
        p = self.panel
        tk.Label(p, text="小明问路 · 2.0", font=self.f_big, bg="#f0f0f0").pack()
        tk.Label(p, text="8 directions · 施工工地 construction sites",
                 font=self.f_py, bg="#f0f0f0", fg="#888").pack(pady=(0, 6))

        qf = tk.Frame(p, bg="#fffbe6", relief="solid", bd=1)
        qf.pack(fill="x")
        self.q_label = tk.Label(qf, text="", font=self.f_q, bg="#fffbe6",
                                wraplength=410, justify="center", pady=8)
        self.q_label.pack(fill="x")

        self.info_label = tk.Label(
            p, text="点击地图上的地点查看路线提示\nClick a landmark for a route hint",
            font=self.f_small, bg="#f0f0f0", fg="#666",
            wraplength=420, justify="center", height=3)
        self.info_label.pack(fill="x", pady=2)

        # --- 8-direction button grid (3×3 with 小明 at center) ---
        bf = tk.Frame(p, bg="#f0f0f0")
        bf.pack(pady=4)
        for i in range(3):
            bf.rowconfigure(i, weight=1, uniform="r")
            bf.columnconfigure(i, weight=1, uniform="c")

        layout = [
            ("up-left",  0, 0), ("up",       0, 1), ("up-right", 0, 2),
            ("left",     1, 0), (None,       1, 1), ("right",    1, 2),
            ("dn-left",  2, 0), ("down",     2, 1), ("dn-right", 2, 2),
        ]
        for key, r, c in layout:
            if key is None:
                tk.Label(bf, text="明\n小明", font=self.f_py,
                         bg="#f1c40f", fg="#333", relief="ridge", bd=2
                        ).grid(row=r, column=c, padx=2, pady=2, sticky="nsew")
            else:
                char, py, _, _, _, _ = DIRS[key]
                tk.Button(bf, text=f"{char}\n{py}", font=self.f_btn,
                          bg="#3498db", fg="white",
                          activebackground="#2980b9", activeforeground="white",
                          relief="raised", bd=2,
                          command=lambda k=key: self.move(k)
                         ).grid(row=r, column=c, padx=2, pady=2, sticky="nsew")

        # --- steps spinner ---
        sf = tk.Frame(p, bg="#f0f0f0")
        sf.pack(pady=2)
        tk.Label(sf, text="步数 steps:", font=self.f_small, bg="#f0f0f0").pack(side="left")
        self.steps_var = tk.IntVar(value=1)
        tk.Spinbox(sf, from_=1, to=5, textvariable=self.steps_var,
                   width=3, font=self.f_small).pack(side="left", padx=4)
        tk.Label(sf, text="(multi-step command)", font=self.f_py,
                 bg="#f0f0f0", fg="#888").pack(side="left")

        # --- action buttons ---
        af = tk.Frame(p, bg="#f0f0f0")
        af.pack(fill="x", pady=3)
        for text, cmd in [
            ("提示\ntíshì",       self.hint_to_target),
            ("重来\nchónglái",    self.restart_round),
            ("换目标\nhuàn",      self.skip_target),
            ("新地图\nxīn dìtú",  self.new_game),
        ]:
            tk.Button(af, text=text, font=self.f_small, command=cmd
                     ).pack(side="left", expand=True, fill="x", padx=1)

        self.status_var = tk.StringVar(value="")
        tk.Label(p, textvariable=self.status_var, font=self.f_py,
                 bg="#f0f0f0", fg="#555").pack(pady=1)

        # --- conversation log ---
        lf = tk.Frame(p, bg="white", relief="solid", bd=1)
        lf.pack(fill="both", expand=True, pady=2)
        self.log_widget = tk.Text(lf, wrap="word", height=7,
                                  font=self.f_small, bg="white", bd=0,
                                  padx=8, pady=6, state="disabled",
                                  cursor="arrow")
        self.log_widget.pack(fill="both", expand=True)
        self.log_widget.tag_config("xiao", foreground="#1f6feb")
        self.log_widget.tag_config("you",  foreground="#c0392b")
        self.log_widget.tag_config("sys",  foreground="#999", font=self.f_py)

        # --- legend ---
        lg = tk.Frame(p, bg="#e9e9e9", relief="sunken", bd=1)
        lg.pack(fill="x", pady=(2, 0))
        tk.Label(lg,
                 text="前 qián ↑   后 hòu ↓   左 zuǒ ←   右 yòu →\n"
                      "左上 zuǒshàng ↖   右上 yòushàng ↗\n"
                      "左下 zuǒxià ↙      右下 yòuxià ↘\n"
                      "△ 工 = 施工工地 construction site (blocked)",
                 font=self.f_py, bg="#e9e9e9", fg="#555",
                 justify="left").pack(anchor="w", padx=8, pady=3)

    # ------------------------------------------------------------ game
    def new_game(self):
        self._cancel_pending()
        # Generate until every landmark is reachable from 小明
        while True:
            cells = [(x, y) for x in range(GRID) for y in range(GRID)]
            random.shuffle(cells)
            self.positions = {}
            for name, _, _, _ in PLACE_DEFS:
                self.positions[name] = cells.pop()
            self.dummy = cells.pop()
            self.obstacles = set()
            for _ in range(N_OBS):
                self.obstacles.add(cells.pop())
            if all(bfs_path(self.dummy, self.positions[n], self.obstacles)
                   is not None for n in self.positions):
                break

        self.log_clear()
        self.log("小明：你好！我是小明。这个城市我不熟，请帮帮我。", "xiao")
        self.new_round(first=True)
        self.draw()

    def new_round(self, first=False):
        self._cancel_pending()
        self.solved = False
        self.trail = [self.dummy]
        self.round_start = self.dummy
        candidates = [n for n, p in self.positions.items() if p != self.dummy]
        self.target = random.choice(candidates)

        prefix = "" if first else "现在"
        self.log(f"小明：{prefix}我要去【{self.target}】。怎么走？", "xiao")
        self.q_label.config(text=f"我要去【{self.target}】\n怎么走？")
        self.update_status()
        self.draw()

    def move(self, key):
        if self.solved:
            return
        _, _, dx, dy, phrase, ppy = DIRS[key]
        try:
            steps = max(1, min(5, int(self.steps_var.get())))
        except (tk.TclError, ValueError):
            steps = 1

        self.log(f"你：{phrase}" + (f" {steps} 步。" if steps > 1 else "。"), "you")

        moved = 0
        for _ in range(steps):
            nx, ny = self.dummy[0] + dx, self.dummy[1] + dy
            if not (0 <= nx < GRID and 0 <= ny < GRID):
                break
            if (nx, ny) in self.obstacles:
                break
            self.dummy = (nx, ny)
            self.trail.append(self.dummy)
            moved += 1
            if self.positions[self.target] == self.dummy:
                break

        reached = (self.positions[self.target] == self.dummy)

        if moved == 0:
            nx, ny = self.dummy[0] + dx, self.dummy[1] + dy
            if not (0 <= nx < GRID and 0 <= ny < GRID):
                self.log("小明：那边是地图外面，过不去。", "xiao")
            else:
                self.log("小明：那边有施工工地，过不去。", "xiao")
            return

        if reached:
            self.log(f"小明：好的，我走了 {moved} 步——到了！", "xiao")
        elif moved == steps:
            if moved == 1:
                self.log(f"小明：好的，我{phrase}。", "xiao")
            else:
                self.log(f"小明：好的，我走了 {moved} 步。", "xiao")
        else:
            self.log(f"小明：我走了 {moved} 步，前面过不去了。", "xiao")

        self.update_status()
        self.draw()

        if reached:
            self.solved = True
            self.q_label.config(text=f"✓ 到了【{self.target}】！\nArrived!")
            self.log(f"小明：谢谢！找到【{self.target}】了。", "xiao")
            self._pending = self.root.after(2000, self.new_round)

    def restart_round(self):
        if self.solved:
            return
        self.dummy = self.round_start
        self.trail = [self.dummy]
        self.log("（小明回到起点）", "sys")
        self.update_status()
        self.draw()

    def skip_target(self):
        self.log("（换一个目的地）", "sys")
        self.new_round()

    def hint_to_target(self):
        path = bfs_path(self.dummy, self.positions[self.target], self.obstacles)
        if path is None or len(path) < 2:
            self.log("（提示：现在过不去）", "sys")
            return
        self.log(f"（提示：{describe_route(path)}）", "sys")

    def _cancel_pending(self):
        if self._pending:
            try:
                self.root.after_cancel(self._pending)
            except Exception:
                pass
            self._pending = None

    def update_status(self):
        x, y = self.dummy
        self.status_var.set(
            f"小明 ({x},{y}) · 步数 {len(self.trail)-1} · 目标 {self.target} · "
            f"障碍 {len(self.obstacles)}")

    # ------------------------------------------------------------ logging
    def log(self, text, tag):
        self.log_widget.config(state="normal")
        self.log_widget.insert("end", text + "\n", tag)
        self.log_widget.see("end")
        self.log_widget.config(state="disabled")

    def log_clear(self):
        self.log_widget.config(state="normal")
        self.log_widget.delete("1.0", "end")
        self.log_widget.config(state="disabled")

    # ------------------------------------------------------------ click
    def on_click(self, event):
        gx, gy = to_grid(event.x, event.y)
        for name, _, _, _ in PLACE_DEFS:
            if self.positions[name] == (gx, gy):
                self.show_info(name)
                return
        self.info_label.config(
            text="点击地图上的地点查看路线提示\nClick a landmark for a route hint")

    def show_info(self, name):
        py = en = ""
        for n, p, e, _ in PLACE_DEFS:
            if n == name:
                py, en = p, e
                break
        path = bfs_path(self.dummy, self.positions[name], self.obstacles)
        if path is None:
            hint = "过不去 (blocked by 施工工地)."
        elif len(path) < 2:
            hint = "小明已经在这里了。"
        else:
            hint = describe_route(path)
        self.info_label.config(
            text=f"{name}  {py} — {en}\n从小明当前位置: {hint}")

    # ------------------------------------------------------------ drawing
    def draw(self):
        c = self.canvas
        c.delete("all")

        for i in range(GRID + 1):
            c.create_line(MARGIN + i * CELL, MARGIN,
                          MARGIN + i * CELL, MARGIN + MAP_H, fill="#e6e6e6")
            c.create_line(MARGIN, MARGIN + i * CELL,
                          MARGIN + MAP_W, MARGIN + i * CELL, fill="#e6e6e6")
        for i in range(GRID):
            c.create_text(MARGIN + i * CELL + CELL / 2, MARGIN + MAP_H + 14,
                          text=str(i), font=self.f_py, fill="#aaa")
            c.create_text(MARGIN - 16, MARGIN + (GRID - 1 - i) * CELL + CELL / 2,
                          text=str(i), font=self.f_py, fill="#aaa")
        c.create_text(MARGIN + MAP_W / 2, MARGIN + MAP_H + 32,
                      text="X →", font=self.f_py, fill="#999")
        c.create_text(14, MARGIN + MAP_H / 2, text="Y ↑",
                      font=self.f_py, fill="#999", angle=90)

        # trail
        if len(self.trail) > 1:
            pts = []
            for gx, gy in self.trail:
                sx, sy = to_screen(gx, gy)
                pts.extend([sx, sy])
            c.create_line(*pts, fill="#f39c12", width=2, dash=(4, 3))

        # obstacles (施工工地)
        for ox, oy in self.obstacles:
            sx, sy = to_screen(ox, oy)
            r = 20
            c.create_polygon(sx, sy - r,
                             sx - r * 1.0, sy + r * 0.75,
                             sx + r * 1.0, sy + r * 0.75,
                             fill="#f39c12", outline="#222", width=2)
            c.create_text(sx, sy + r * 0.2, text="工",
                          font=self.f_cn, fill="#222")

        # landmarks
        for name, py, _, color in PLACE_DEFS:
            gx, gy = self.positions[name]
            sx, sy = to_screen(gx, gy)
            r = 22
            if name == self.target:
                ring = "#2ecc71" if self.solved else "#e67e22"
                c.create_oval(sx - r - 6, sy - r - 6, sx + r + 6, sy + r + 6,
                              outline=ring, width=3, dash=(4, 2))
            c.create_oval(sx - r, sy - r, sx + r, sy + r,
                          fill=color, outline="white", width=2)
            c.create_text(sx, sy - 6, text=name, font=self.f_cn, fill="white")
            c.create_text(sx, sy + 8, text=py, font=self.f_py, fill="white")

        # 小明
        sx, sy = to_screen(*self.dummy)
        c.create_rectangle(sx - CELL / 2 + 3, sy - CELL / 2 + 3,
                           sx + CELL / 2 - 3, sy + CELL / 2 - 3,
                           outline="#f1c40f", width=3)
        bx, by = sx + CELL / 2 - 13, sy - CELL / 2 + 13
        c.create_oval(bx - 12, by - 12, bx + 12, by + 12,
                      fill="#f1c40f", outline="#b8860b", width=1)
        c.create_text(bx, by, text="明", font=self.f_cn, fill="#333")


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()