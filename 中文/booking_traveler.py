# schedule managing game for a travel vlogger
# booking_traveler.py

# invest money for events to earn content creator money in passive revenue that last 7 days depends on how exciting it is (randomly between 2 values)
# hotel is a nessisaty for stay in a city, no money left to book hotel means game over
# not attend booked events is simply loss of investment
# leaving city via airport before checkout means pay fine
# checkout hotel date usually needs to be same date as airplane flight book time departure, otherwise have to extend dates and rates apply, given having enough money
# start with 2000 yuan, multiply by 48 for Japan yen in japan switch mode

# booking tickets (airplane [the only city changer]/zoo/theme park/subway/train/musuem, etc) airplane may has security check extra steps
# booking events (concert/educational meeting/seminar/otaku meeting)
# booking hotels [separate mechanic]
# you can extend these as you see fit

# a game to manage schedule and make them not clash for every ticket booked (except hotel, and using airplane means leaving the city into another set of avaliable bookings)

# this challenge time grammar and words around them, make chinese and japanese swithcable language
# python game, make pinyin and ruby kana helpers much like my past projects, chinese japanese only retranslate each other like past projects
# no english handholding
# needs to have chat box as always so you can reply correctly to booking staffs (oh, this is for hearing what chatters happened when you use UI to interact with hhotels and booking stuffs)
# time is 24 hours per day, tick per turn and you can wait or choose to travel
# events spawn in maps randomly and hotel and airport location randomized, time takes to travel would be realistic between taxi time consumpion by distance
# and distance travel taxi also cost money
# map 60x60, with schedule time slot UI
# two type of event booking, walk in booking (has to visit the place), and scheduled booking
# all events can show info, in either chinese or japanese of course, to challenge players


































#!/usr/bin/env python3
"""
预订旅行者 · Booking Traveler · Yùdìng Lǚxíngzhě
A schedule management game for a travel vlogger.
"""

import tkinter as tk
import tkinter.font as tkfont
import random
import re


START_MONEY = 2000.0
JPY_FACTOR = 48.0
HOURS_PER_DAY = 24
GRID = 60
TAXI_SPEED = 15.0
TAXI_COST_PER_CELL = 2.0
FLIGHT_COST = 400
FLIGHT_DURATION = 3
FLIGHT_ADVANCE = 6
EVENT_INCOME_MULT = 4.0
EVENT_INCOME_DAYS = 7
ATTRACTION_INCOME_MULT = 2.0
ATTRACTION_INCOME_DAYS = 5

RUBY_RE = re.compile(r"<([^<>|]+)\|([^<>]+)>")


CITIES = {
    "beijing":  {"zh": "北京", "py": "Běijīng",  "ja": "ペキン",     "hotel": 300, "emoji": "🏯"},
    "shanghai": {"zh": "上海", "py": "Shànghǎi", "ja": "シャンハイ", "hotel": 400, "emoji": "🌃"},
    "chengdu":  {"zh": "成都", "py": "Chéngdū",  "ja": "チェンドゥ", "hotel": 250, "emoji": "🐼"},
    "xian":     {"zh": "西安", "py": "Xī'ān",    "ja": "シーアン",   "hotel": 280, "emoji": "🏛️"},
}

ATTRACTIONS = {
    "zoo": {"zh": "动物园", "py": "dòngwùyuán", "ja": "<動物園|どうぶつえん>",
            "cost": 60, "duration": 2, "emoji": "🦁", "excitement": (10, 20)},
    "museum": {"zh": "博物馆", "py": "bówùguǎn", "ja": "<博物館|はくぶつかん>",
               "cost": 40, "duration": 2, "emoji": "🏛️", "excitement": (8, 15)},
    "theme_park": {"zh": "主题公园", "py": "zhǔtí gōngyuán", "ja": "テーマパーク",
                   "cost": 200, "duration": 4, "emoji": "🎢", "excitement": (20, 40)},
    "aquarium": {"zh": "水族馆", "py": "shuǐzúguǎn", "ja": "<水族館|すいぞくかん>",
                 "cost": 100, "duration": 2, "emoji": "🐠", "excitement": (12, 25)},
    "temple": {"zh": "寺庙", "py": "sìmiào", "ja": "<寺|てら>",
               "cost": 30, "duration": 1, "emoji": "🏯", "excitement": (6, 12)},
}

EVENTS = {
    "concert": {"zh": "演唱会", "py": "yǎnchànghuì", "ja": "コンサート",
                "cost_base": 8, "duration": 3, "emoji": "🎤", "excitement": (20, 45)},
    "seminar": {"zh": "讲座", "py": "jiǎngzuò", "ja": "セミナー",
                "cost_base": 8, "duration": 2, "emoji": "📚", "excitement": (10, 25)},
    "otaku_meet": {"zh": "动漫展", "py": "dòngmànzhǎn", "ja": "アニメフェア",
                   "cost_base": 8, "duration": 4, "emoji": "🎌", "excitement": (15, 35)},
    "food_festival": {"zh": "美食节", "py": "měishíjié", "ja": "グルメフェス",
                      "cost_base": 8, "duration": 3, "emoji": "🍜", "excitement": (12, 28)},
    "art_show": {"zh": "艺术展", "py": "yìshùzhǎn", "ja": "<芸術展|げいじゅつてん>",
                 "cost_base": 8, "duration": 2, "emoji": "🎨", "excitement": (18, 38)},
    "tech_conf": {"zh": "科技大会", "py": "kējì dàhuì", "ja": "<技術|ぎじゅつ>カンファレンス",
                  "cost_base": 8, "duration": 6, "emoji": "💻", "excitement": (25, 50)},
}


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


def format_money(cny, lang):
    if lang == "ja":
        return f"¥{round(cny * JPY_FACTOR):,}"
    return f"{cny:.1f}¥"


def _font_parts(font):
    if font is None:
        return ("TkDefaultFont", 10)
    if isinstance(font, tkfont.Font):
        a = font.actual()
        size = a.get("size", 10)
        try:
            size = abs(int(size))
        except Exception:
            size = 10
        return (a.get("family", "TkDefaultFont"), size)
    if isinstance(font, (tuple, list)) and len(font) >= 2:
        size = font[1]
        if isinstance(size, int):
            size = abs(size)
        return (font[0], size)
    return ("TkDefaultFont", 10)


def day_hour(time_abs):
    return time_abs // HOURS_PER_DAY, time_abs % HOURS_PER_DAY


def block_keys(event):
    if (event.state & 0x4) and event.keysym.lower() in ("c", "a", "x"):
        return None
    return "break"


def estimate_lines(text):
    if not text:
        return 1
    visual = sum(2 if ord(c) > 127 else 1 for c in text)
    return max(1, (visual + 49) // 50)


class RubyText(tk.Frame):
    def __init__(self, parent, lang="zh", zh="", ja=None, py=None, *,
                 font=None, fg="black", bg="white", justify="left",
                 py_font=None, py_fg="#888888",
                 ruby_font=None, ruby_fg="#888888",
                 fill_x=True, **kw):
        super().__init__(parent, bg=bg, bd=0, highlightthickness=0, **kw)
        self._lang = lang
        self._zh = zh or ""
        self._ja = ja if ja is not None else (zh or "")
        self._py = py or ""
        self._font = font or ("TkDefaultFont", 10)
        fam, sz = _font_parts(self._font)
        self._py_font = py_font or (fam, max(6, sz - 2), "italic")
        self._ruby_font = ruby_font or (fam, max(5, int(sz * 0.6)))
        self._fg = fg
        self._py_fg = py_fg
        self._ruby_fg = ruby_fg
        self._bg = bg
        self._justify = justify
        self._fill_x = fill_x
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

    def _render(self):
        for w in self.winfo_children():
            w.destroy()
        if self._lang == "ja":
            self._render_ja()
        else:
            self._render_zh()

    def _render_zh(self):
        if self._zh:
            self._make_text(self._zh, self._font, self._fg).pack(
                anchor=self._anchor(),
                fill="x" if self._fill_x else None)
        if self._py:
            self._make_text(self._py, self._py_font, self._py_fg).pack(
                anchor=self._anchor(),
                fill="x" if self._fill_x else None)

    def _render_ja(self):
        if not self._ja:
            return
        inner = tk.Frame(self, bg=self._bg, bd=0, highlightthickness=0)
        inner.pack(anchor=self._anchor())
        for text, reading in parse_ruby(self._ja):
            self._make_seg(inner, text, reading).pack(side="left", anchor="s")

    def _make_text(self, text, font, fg):
        lines = estimate_lines(text)
        t = tk.Text(self, height=lines, wrap="word", bd=0,
                    highlightthickness=0, font=font, fg=fg, bg=self._bg,
                    cursor="xterm", padx=0, pady=0, takefocus=1)
        t.tag_configure("j", justify=self._justify)
        t.insert("1.0", text, "j")
        t.bind("<Key>", block_keys)
        t.config(state="disabled")
        return t

    def _make_seg(self, parent, text, reading):
        seg = tk.Frame(parent, bg=self._bg, bd=0, highlightthickness=0)
        if reading:
            tk.Label(seg, text=reading, font=self._ruby_font, bg=self._bg,
                     fg=self._ruby_fg, bd=0, padx=0, pady=0).pack()
        else:
            tk.Label(seg, text="", font=self._ruby_font, bg=self._bg,
                     bd=0, padx=0, pady=0).pack()
        tk.Label(seg, text=text, font=self._font, bg=self._bg, fg=self._fg,
                 bd=0, padx=0, pady=0).pack()
        return seg


class RubyButton(tk.Frame):
    def __init__(self, parent, lang, zh, ja=None, *, py=None, command=None,
                 font=None, fg="white", bg="#3498db",
                 ruby_font=None, ruby_fg=None, disabled=False, **kw):
        super().__init__(parent, bg=bg, relief="raised", bd=1,
                         cursor="hand2" if not disabled else "arrow", **kw)
        self._command = command
        self._lang = lang
        self._zh = zh
        self._ja = ja if ja is not None else zh
        self._py = py or ""
        self._font = font or ("TkDefaultFont", 10, "bold")
        fam, sz = _font_parts(self._font)
        self._py_font = (fam, max(6, sz - 2), "italic")
        self._ruby_font = ruby_font or (fam, max(5, int(sz * 0.6)))
        self._fg = fg
        self._bg = bg
        self._ruby_fg = ruby_fg or fg
        self._disabled = disabled
        self._render()

    def _render(self):
        for w in self.winfo_children():
            w.destroy()
        holder = tk.Frame(self, bg=self._bg, bd=0, highlightthickness=0)
        holder.pack(expand=True, padx=4, pady=2)
        if self._lang == "ja":
            for text, reading in parse_ruby(self._ja):
                seg = tk.Frame(holder, bg=self._bg, bd=0, highlightthickness=0)
                if reading:
                    tk.Label(seg, text=reading, font=self._ruby_font,
                             bg=self._bg, fg=self._ruby_fg,
                             bd=0, padx=0, pady=0).pack()
                else:
                    tk.Label(seg, text="", font=self._ruby_font,
                             bg=self._bg, bd=0, padx=0, pady=0).pack()
                tk.Label(seg, text=text, font=self._font, bg=self._bg,
                         fg=self._fg, bd=0, padx=0, pady=0).pack()
                seg.pack(side="left", anchor="s")
        else:
            tk.Label(holder, text=self._zh, font=self._font, bg=self._bg,
                     fg=self._fg, justify="center", bd=0, padx=0, pady=0
                     ).pack()
            if self._py:
                tk.Label(holder, text=self._py, font=self._py_font,
                         bg=self._bg, fg=self._ruby_fg, justify="center",
                         bd=0, padx=0, pady=0).pack()
        self._bind_all(self)

    def _bind_all(self, widget):
        widget.bind("<ButtonPress-1>", self._press)
        widget.bind("<ButtonRelease-1>", self._release)
        for w in widget.winfo_children():
            self._bind_all(w)

    def _press(self, e):
        if not self._disabled:
            self.config(relief="sunken")

    def _release(self, e):
        if self._disabled:
            return
        self.config(relief="raised")
        if self._command:
            self._command()


class Game:
    def __init__(self):
        self.money = START_MONEY
        self.lang = "zh"
        self.time = 0
        self.current_city = random.choice(list(CITIES))
        self.map_items = []
        self.bookings = []
        self.hotel_booking = None
        self.passive_income = []
        self.chat_log = []
        self.game_over = False
        self.game_over_reason = None
        self.airport_pos = None
        self.hotel_pos = None
        self.player_pos = (-1, -1)
        self.just_arrived_at = -100

        self._init_city(self.current_city)
        self.player_pos = self.hotel_pos

        city = CITIES[self.current_city]
        self.chat("系统",
                  f"欢迎来到{city['zh']}！",
                  f"Huānyíng lái dào {city['py']}!",
                  f"{city['ja']}へようこそ！")
        self.chat("系统",
                  "别忘了订酒店，否则晚上会被赶出去！",
                  "Bié wàng le dìng jiǔdiàn, fǒuzé wǎnshang huì bèi gǎn chūqù!",
                  "ホテルの<予約|よやく>を<忘|わす>れずに！<夜|よる>になると<追|お>い<出|だ>されます！")

    def chat(self, speaker, zh, py, ja):
        self.chat_log.append({"speaker": speaker, "zh": zh, "py": py, "ja": ja})
        if len(self.chat_log) > 60:
            self.chat_log = self.chat_log[-60:]

    def chat_system(self, zh, py, ja):
        self.chat("系统", zh, py, ja)

    def chat_you(self, zh, py, ja):
        self.chat("你", zh, py, ja)

    def chat_staff(self, zh, py, ja, speaker_name="老板"):
        self.chat(speaker_name, zh, py, ja)

    def _init_city(self, city_key):
        self.current_city = city_key
        self.map_items = []

        self.airport_pos = random.choice([
            (5, 5), (5, 54), (54, 5), (54, 54),
        ])
        self.map_items.append({
            "type": "airport", "pos": self.airport_pos, "emoji": "✈️",
            "zh": "机场", "py": "jīchǎng", "ja": "<空港|くうこう>",
        })

        self.hotel_pos = self._far_pos([self.airport_pos], 12)
        self.map_items.append({
            "type": "hotel", "pos": self.hotel_pos, "emoji": "🏨",
            "zh": "酒店", "py": "jiǔdiàn", "ja": "ホテル",
        })

        used = [self.airport_pos, self.hotel_pos]
        for ak in random.sample(list(ATTRACTIONS), k=random.randint(3, 4)):
            pos = self._far_pos(used, 8)
            used.append(pos)
            a = ATTRACTIONS[ak]
            self.map_items.append({"type": "attraction", "att_key": ak, "pos": pos, **a})

        current_day = self.time // HOURS_PER_DAY
        for ek in random.sample(list(EVENTS), k=random.randint(2, 3)):
            pos = self._far_pos(used, 8)
            used.append(pos)
            e = EVENTS[ek]
            ev_day = current_day + random.randint(1, 3)
            ev_hour = random.choice([14, 15, 19, 20])
            self.map_items.append({
                "type": "event", "event_key": ek, "pos": pos,
                "day": ev_day, "hour": ev_hour, **e,
            })

    def _far_pos(self, existing, min_dist):
        for _ in range(200):
            x = random.randint(5, GRID - 6)
            y = random.randint(5, GRID - 6)
            if all(abs(x - ex) + abs(y - ey) >= min_dist for ex, ey in existing):
                return (x, y)
        return (GRID // 2, GRID // 2)

    def _tick_hour(self):
        if self.game_over:
            return
        self.time += 1
        day, hour = day_hour(self.time)

        for b in self.bookings:
            if b["type"] != "flight" or b["status"] != "scheduled":
                continue

            if b["start_time"] == self.time and not b.get("departed", False):
                b["departed"] = True
                if self.player_pos != self.airport_pos:
                    b["status"] = "missed"
                    c = CITIES[b["target_city"]]
                    self.chat_system(
                        f"你错过了飞往{c['zh']}的航班。",
                        f"Nǐ cuòguò le fēi wǎng {c['py']} de hángbān.",
                        f"{c['ja']}への<便|びん>を<逃|のが>しました。")
                else:
                    c = CITIES[b["target_city"]]
                    self.chat_system(
                        f"你登上了飞往{c['zh']}的航班。",
                        f"Nǐ dēngshàng le fēi wǎng {c['py']} de hángbān.",
                        f"{c['ja']}への<便|びん>に<搭乗|とうじょう>しました。")
                    self.player_pos = (-1, -1)

            if (b["status"] == "scheduled" and b.get("departed", False)
                    and self.time >= b["end_time"]):
                target = b["target_city"]
                b["arrived"] = True
                b["status"] = "attended"

                self._init_city(target)
                self.player_pos = self.hotel_pos
                self.hotel_booking = None
                self.just_arrived_at = self.time

                for b2 in self.bookings:
                    if b2["type"] != "flight" and b2["status"] == "scheduled":
                        b2["status"] = "void"

                c = CITIES[target]
                self.chat_system(
                    f"你到达了{c['zh']}。",
                    f"Nǐ dàodá le {c['py']}.",
                    f"{c['ja']}に<到着|とうちゃく>しました。")

        for b in self.bookings:
            if b["status"] != "scheduled" or b["type"] == "flight":
                continue
            if b["start_time"] == self.time:
                if b.get("location") == self.player_pos:
                    b["status"] = "attended"
                    self._on_attend(b)
                else:
                    b["status"] = "missed"
                    self.chat_system(
                        f"你错过了{b['zh']}。",
                        f"Nǐ cuòguò le {b['py']}.",
                        f"{b['ja']}を<逃|のが>しました。")

        if hour == 0:
            total = 0
            new_list = []
            for inc in self.passive_income:
                if inc["days_left"] > 0:
                    total += inc["amount"]
                    inc["days_left"] -= 1
                    if inc["days_left"] > 0:
                        new_list.append(inc)
            if total > 0:
                self.money += total
                self.chat_system(
                    f"内容创作者收入 +{format_money(total, 'zh')}。",
                    f"Nèiróng chuàngzuò zhě shōurù +{total:.1f} yuán.",
                    f"コンテンツ<収入|しゅうにゅう> +{format_money(total, 'ja')}。")
            self.passive_income = new_list

        if hour == 0 and not self.game_over:
            if self.time - self.just_arrived_at > 1:
                night_ended = day - 1
                if not self._has_hotel_for_night(night_ended):
                    self._game_over(
                        "没有酒店可以过夜。",
                        "Méiyǒu jiǔdiàn kěyǐ guòyè.",
                        "ホテルがなくて<泊|と>まれません。")

    def _has_hotel_for_night(self, night):
        if not self.hotel_booking:
            return False
        return self.hotel_booking["checkin_day"] <= night < self.hotel_booking["checkout_day"]

    def _advance(self, hours):
        for _ in range(hours):
            if self.game_over:
                return
            self._tick_hour()

    def wait_hours(self, hours):
        if self.game_over:
            return
        self.chat_you(
            f"（等待 {hours} 小时）",
            f"(Děngdài {hours} xiǎoshí)",
            f"（{hours}<時間|じかん><待|ま>つ）")
        self._advance(hours)

    def travel_to(self, target_pos):
        if self.game_over or self.player_pos[0] < 0:
            return
        if target_pos == self.player_pos:
            return
        dist = abs(target_pos[0] - self.player_pos[0]) + abs(target_pos[1] - self.player_pos[1])
        cost = dist * TAXI_COST_PER_CELL
        hours = max(1, int(dist / TAXI_SPEED + 0.5))

        if cost > self.money:
            self.chat_system(
                "钱不够打车。",
                "Qián bù gòu dǎchē.",
                "お<金|かね>が<足|た>りなくてタクシーに<乗|の>れません。")
            return

        self.chat_you(
            f"打车去 ({target_pos[0]}, {target_pos[1]})。",
            f"Dǎchē qù ({target_pos[0]}, {target_pos[1]}).",
            f"タクシーで ({target_pos[0]}, {target_pos[1]}) へ。")
        self.chat_staff(
            f"好的，大约 {hours} 小时，{format_money(cost, 'zh')}。",
            f"Hǎo de, dàyuē {hours} xiǎoshí, {cost:.1f} yuán.",
            f"かしこまりました。{hours}<時間|じかん>、{format_money(cost, 'ja')}です。",
            speaker_name="司机")

        self.money -= cost
        self.player_pos = (-1, -1)
        self._advance(hours)
        if self.game_over:
            return
        self.player_pos = target_pos

    def book_hotel(self, nights):
        if self.game_over:
            return False
        city = CITIES[self.current_city]
        cost = nights * city["hotel"]

        if cost > self.money:
            self.chat_staff(
                f"您需要 {format_money(cost, 'zh')}，但您只有 {format_money(self.money, 'zh')}。",
                f"Nín xūyào {cost:.1f} yuán, dàn nín zhǐyǒu {self.money:.1f} yuán.",
                f"{format_money(cost, 'ja')} が<必要|ひつよう>ですが、{format_money(self.money, 'ja')} しかありません。",
                speaker_name="酒店前台")
            return False

        current_day = self.time // HOURS_PER_DAY

        if self.hotel_booking and self.hotel_booking["checkout_day"] > current_day:
            new_co = current_day + nights
            if new_co <= self.hotel_booking["checkout_day"]:
                self.chat_staff(
                    "您已经有足够的预订了。",
                    "Nín yǐjīng yǒu zúgòu de yùdìng le.",
                    "すでに<十分|じゅうぶん>な<予約|よやく>があります。",
                    speaker_name="酒店前台")
                return False
            self.hotel_booking["checkout_day"] = new_co
            self.money -= cost
            self.chat_staff(
                f"已延长至第{new_co}天退房。",
                f"Yǐ yáncháng zhì dì {new_co} tiān tuìfáng.",
                f"{new_co}<日目|にちめ>まで<延長|えんちょう>しました。",
                speaker_name="酒店前台")
        else:
            self.hotel_booking = {
                "checkin_day": current_day,
                "checkout_day": current_day + nights,
            }
            self.money -= cost
            self.chat_staff(
                f"欢迎光临！第{current_day}天入住，第{current_day + nights}天退房。",
                f"Huānyíng guānglín! Dì {current_day} tiān rùzhù, dì {current_day + nights} tiān tuìfáng.",
                f"いらっしゃいませ！{current_day}<日目|にちめ>チェックイン、{current_day + nights}<日目|にちめ>チェックアウトです。",
                speaker_name="酒店前台")
        return True

    def book_attraction(self, item):
        if self.game_over:
            return False
        if self.player_pos != item["pos"]:
            self.chat_system(
                "你必须亲自到场才能预订。",
                "Nǐ bìxū qīnzì dàochǎng cái néng yùdìng.",
                "<自分|じぶん>で<行|い>かないと<予約|よやく>できません。")
            return False

        cost = item["cost"]
        if cost > self.money:
            self.chat_staff(
                f"您需要 {format_money(cost, 'zh')}，但您只有 {format_money(self.money, 'zh')}。",
                f"Nín xūyào {cost:.1f} yuán, dàn nín zhǐyǒu {self.money:.1f} yuán.",
                f"{format_money(cost, 'ja')} が<必要|ひつよう>ですが、{format_money(self.money, 'ja')} しかありません。",
                speaker_name="售票员")
            return False

        current_day, current_hour = day_hour(self.time)
        duration = item["duration"]

        slot_hour = current_hour + 1
        slot_day = current_day
        if slot_hour + duration > 22:
            slot_day += 1
            slot_hour = 9

        start_time = slot_day * HOURS_PER_DAY + slot_hour
        end_time = start_time + duration

        for b in self.bookings:
            if b["status"] != "scheduled":
                continue
            if b["start_time"] < end_time and start_time < b["end_time"]:
                self.chat_system(
                    "时间冲突。",
                    "Shíjiān chōngtū.",
                    "<時間|じかん>が<重|かさ>なっています。")
                return False

        self.money -= cost
        self.bookings.append({
            "type": "attraction",
            "zh": item["zh"], "py": item["py"], "ja": item["ja"],
            "start_time": start_time, "end_time": end_time,
            "cost": cost, "location": item["pos"], "status": "scheduled",
            "excitement": item["excitement"],
        })
        self.chat_staff(
            f"好的，第{slot_day}天 {slot_hour} 点开始，{format_money(cost, 'zh')}。",
            f"Hǎo de, dì {slot_day} tiān {slot_hour} diǎn kāishǐ, {cost:.1f} yuán.",
            f"はい、{slot_day}<日目|にちめ> {slot_hour}<時|じ>から、{format_money(cost, 'ja')}です。",
            speaker_name="售票员")
        return True

    def book_event(self, item):
        if self.game_over:
            return False
        ex_min, ex_max = item["excitement"]
        ex_mid = (ex_min + ex_max) / 2
        cost = item["cost_base"] * ex_mid

        if cost > self.money:
            self.chat_staff(
                f"您需要 {format_money(cost, 'zh')}，但您只有 {format_money(self.money, 'zh')}。",
                f"Nín xūyào {cost:.1f} yuán, dàn nín zhǐyǒu {self.money:.1f} yuán.",
                f"{format_money(cost, 'ja')} が<必要|ひつよう>ですが、{format_money(self.money, 'ja')} しかありません。",
                speaker_name="票务")
            return False

        start_time = item["day"] * HOURS_PER_DAY + item["hour"]
        end_time = start_time + item["duration"]

        for b in self.bookings:
            if b["status"] != "scheduled":
                continue
            if b["start_time"] < end_time and start_time < b["end_time"]:
                self.chat_system(
                    "时间冲突。",
                    "Shíjiān chōngtū.",
                    "<時間|じかん>が<重|かさ>なっています。")
                return False

        self.money -= cost
        self.bookings.append({
            "type": "event",
            "zh": item["zh"], "py": item["py"], "ja": item["ja"],
            "start_time": start_time, "end_time": end_time,
            "cost": cost, "location": item["pos"], "status": "scheduled",
            "excitement": random.uniform(ex_min, ex_max),
        })
        self.chat_staff(
            f"好的，第{item['day']}天 {item['hour']} 点，{format_money(cost, 'zh')}。",
            f"Hǎo de, dì {item['day']} tiān {item['hour']} diǎn, {cost:.1f} yuán.",
            f"はい、{item['day']}<日目|にちめ> {item['hour']}<時|じ>、{format_money(cost, 'ja')}です。",
            speaker_name="票务")
        return True

    def _on_attend(self, booking):
        if booking["type"] == "event":
            daily = booking["excitement"] * EVENT_INCOME_MULT
            days = EVENT_INCOME_DAYS
        else:
            ex_min, ex_max = booking["excitement"]
            daily = random.uniform(ex_min, ex_max) * ATTRACTION_INCOME_MULT
            days = ATTRACTION_INCOME_DAYS

        self.passive_income.append({"amount": daily, "days_left": days})
        self.chat_system(
            f"你参加了{booking['zh']}！将在 {days} 天内每天获得约 {format_money(daily, 'zh')} 收入。",
            f"Nǐ cānjiā le {booking['py']}! Jiāng zài {days} tiān nèi měitiān huòdé yuē {daily:.1f} yuán shōurù.",
            f"{booking['ja']}に<参加|さんか>しました！{days}<日間|にちかん>、1<日|にち>あたり {format_money(daily, 'ja')} の<収入|しゅうにゅう>があります。")

    def book_flight(self, target_city):
        if self.game_over or target_city == self.current_city:
            return False

        if FLIGHT_COST > self.money:
            self.chat_staff(
                f"您需要 {format_money(FLIGHT_COST, 'zh')}，但您只有 {format_money(self.money, 'zh')}。",
                f"Nín xūyào {FLIGHT_COST:.1f} yuán, dàn nín zhǐyǒu {self.money:.1f} yuán.",
                f"{format_money(FLIGHT_COST, 'ja')} が<必要|ひつよう>ですが、{format_money(self.money, 'ja')} しかありません。",
                speaker_name="票务")
            return False

        current_day = self.time // HOURS_PER_DAY
        dep_day = current_day
        dep_hour = (self.time % HOURS_PER_DAY) + FLIGHT_ADVANCE
        if dep_hour >= HOURS_PER_DAY:
            dep_day += 1
            dep_hour -= HOURS_PER_DAY

        if self.hotel_booking:
            if dep_day < self.hotel_booking["checkout_day"]:
                fine = (self.hotel_booking["checkout_day"] - dep_day) * CITIES[self.current_city]["hotel"] * 0.5
                if self.money < fine + FLIGHT_COST:
                    self.chat_staff(
                        f"提前退房罚款 {format_money(fine, 'zh')}，钱不够。",
                        f"Tíqián tuìfáng fákuǎn {fine:.1f} yuán, qián bù gòu.",
                        f"<早|はや>めのチェックアウトには {format_money(fine, 'ja')} の<罰金|ばっきん>が<必要|ひつよう>ですが、<足|た>りません。",
                        speaker_name="票务")
                    return False
                self.money -= fine
                self.chat_system(
                    f"提前退房罚款 {format_money(fine, 'zh')}。",
                    f"Tíqián tuìfáng fákuǎn {fine:.1f} yuán.",
                    f"<早|はや>めのチェックアウト<罰金|ばっきん> {format_money(fine, 'ja')}。")
            elif dep_day > self.hotel_booking["checkout_day"]:
                nights_extra = dep_day - self.hotel_booking["checkout_day"]
                ext_cost = nights_extra * CITIES[self.current_city]["hotel"]
                if self.money < ext_cost + FLIGHT_COST:
                    self.chat_staff(
                        f"需要延长酒店 {nights_extra} 晚，钱不够。",
                        f"Xūyào yáncháng jiǔdiàn {nights_extra} wǎn, qián bù gòu.",
                        f"ホテルを {nights_extra}<泊|はく><延長|えんちょう>する<必要|ひつよう>がありますが、<足|た>りません。",
                        speaker_name="票务")
                    return False
                self.money -= ext_cost
                self.hotel_booking["checkout_day"] = dep_day
                self.chat_system(
                    f"已延长酒店 {nights_extra} 晚。",
                    f"Yǐ yáncháng jiǔdiàn {nights_extra} wǎn.",
                    f"ホテルを {nights_extra}<泊|はく><延長|えんちょう>しました。")
        else:
            nights = max(1, dep_day - current_day)
            hotel_cost = nights * CITIES[self.current_city]["hotel"]
            if self.money < hotel_cost + FLIGHT_COST:
                self.chat_staff(
                    "需要先订酒店，钱不够。",
                    "Xūyào xiān dìng jiǔdiàn, qián bù gòu.",
                    "まずホテルを<予約|よやく>する<必要|ひつよう>がありますが、<足|た>りません。",
                    speaker_name="票务")
                return False
            self.money -= hotel_cost
            self.hotel_booking = {
                "checkin_day": current_day,
                "checkout_day": dep_day,
            }
            self.chat_system(
                f"已自动预订酒店 {nights} 晚。",
                f"Yǐ zìdòng yùdìng jiǔdiàn {nights} wǎn.",
                f"ホテルを {nights}<泊|はく><自動|じどう><予約|よやく>しました。")

        self.money -= FLIGHT_COST
        c = CITIES[target_city]
        dep_time = dep_day * HOURS_PER_DAY + dep_hour
        arrival = dep_time + FLIGHT_DURATION

        self.bookings.append({
            "type": "flight",
            "target_city": target_city,
            "zh": f"飞往{c['zh']}", "py": f"Fēi wǎng {c['py']}",
            "ja": f"{c['ja']}へ<飛行機|ひこうき>",
            "start_time": dep_time, "end_time": arrival,
            "cost": FLIGHT_COST, "status": "scheduled",
            "departed": False, "arrived": False,
        })
        self.chat_staff(
            f"好的，第{dep_day}天 {dep_hour} 点出发飞往{c['zh']}。请提前2小时到机场。",
            f"Hǎo de, dì {dep_day} tiān {dep_hour} diǎn chūfā fēi wǎng {c['py']}. Qǐng tíqián 2 xiǎoshí dào jīchǎng.",
            f"はい、{dep_day}<日目|にちめ> {dep_hour}<時|じ><出発|しゅっぱつ>、{c['ja']}へ。2<時間前|じかんまえ>に<空港|くうこう>へお<越|こ>しください。",
            speaker_name="票务")
        return True

    def _game_over(self, zh, py, ja):
        self.game_over = True
        self.game_over_reason = {"zh": zh, "py": py, "ja": ja}
        self.chat_system(zh, py, ja)


class App:
    def __init__(self, root):
        self.root = root
        root.title("Booking Traveler")
        root.geometry("1150x850")

        self.game = Game()

        self.f_h = tkfont.Font(family="Arial", size=13, weight="bold")
        self.f_m = tkfont.Font(family="Arial", size=11)
        self.f_s = tkfont.Font(family="Arial", size=10)
        self.f_xs = tkfont.Font(family="Arial", size=9)
        self.f_btn = tkfont.Font(family="Arial", size=10, weight="bold")
        self.f_py = tkfont.Font(family="Arial", size=8, slant="italic")
        self.f_ruby = tkfont.Font(family="Arial", size=7)

        self._build_ui()
        self.refresh()

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#2c3e50", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)

        lang_frame = tk.Frame(header, bg="#2c3e50")
        lang_frame.pack(side="left", padx=10, pady=10)
        self.lang_btns = {}
        for key, label in [("zh", "中文"), ("ja", "日本語")]:
            b = tk.Button(lang_frame, text=label, font=self.f_s, fg="white",
                          bg="#16a085" if key == self.game.lang else "#7f8c8d",
                          relief="raised", bd=1, width=6,
                          command=lambda k=key: self._set_lang(k))
            b.pack(side="left", padx=2)
            self.lang_btns[key] = b

        self.money_var = tk.StringVar()
        self.money_lbl = tk.Entry(header, textvariable=self.money_var,
                                  font=self.f_h, fg="#f1c40f", bg="#2c3e50",
                                  readonlybackground="#2c3e50", bd=0,
                                  highlightthickness=0, state="readonly",
                                  cursor="xterm", takefocus=1, width=14)
        self.money_lbl.pack(side="left", padx=15)
        self.money_lbl.bind("<Key>", block_keys)

        self.time_var = tk.StringVar()
        self.time_lbl = tk.Entry(header, textvariable=self.time_var,
                                 font=self.f_h, fg="#2ecc71", bg="#2c3e50",
                                 readonlybackground="#2c3e50", bd=0,
                                 highlightthickness=0, state="readonly",
                                 cursor="xterm", takefocus=1, width=16)
        self.time_lbl.pack(side="left", padx=15)
        self.time_lbl.bind("<Key>", block_keys)

        self.city_var = tk.StringVar()
        self.city_lbl = tk.Entry(header, textvariable=self.city_var,
                                 font=self.f_h, fg="#ecf0f1", bg="#2c3e50",
                                 readonlybackground="#2c3e50", bd=0,
                                 highlightthickness=0, state="readonly",
                                 cursor="xterm", takefocus=1, width=22)
        self.city_lbl.pack(side="left", padx=15)
        self.city_lbl.bind("<Key>", block_keys)

        content = tk.Frame(self.root, bg="#ecf0f1")
        content.pack(fill="both", expand=True, padx=10, pady=10)

        map_frame = tk.Frame(content, bg="#ecf0f1")
        map_frame.pack(side="left", padx=(0, 10))

        self.canvas = tk.Canvas(map_frame, width=GRID * 10, height=GRID * 10,
                                bg="white", highlightthickness=1,
                                highlightbackground="#aaa")
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._on_map_click)

        self.map_info = tk.Label(map_frame, text="", font=self.f_s,
                                 bg="#ecf0f1", fg="#333")
        self.map_info.pack(pady=4)

        panel = tk.Frame(content, bg="#ecf0f1", width=440)
        panel.pack(side="right", fill="both", expand=True)
        panel.pack_propagate(False)

        self.title_chat = RubyText(panel, self.game.lang, "对话", "チャット",
                                   py="duìhuà", font=self.f_h, bg="#ecf0f1",
                                   fill_x=False)
        self.title_chat.pack(anchor="w")

        chat_frame = tk.Frame(panel, bg="white", relief="solid", bd=1, height=280)
        chat_frame.pack(fill="x", pady=4)
        chat_frame.pack_propagate(False)

        self.chat_canvas = tk.Canvas(chat_frame, bg="white", height=260,
                                     highlightthickness=0)
        chat_sb = tk.Scrollbar(chat_frame, orient="vertical",
                               command=self.chat_canvas.yview)
        self.chat_canvas.configure(yscrollcommand=chat_sb.set)
        chat_sb.pack(side="right", fill="y")
        self.chat_canvas.pack(side="left", fill="both", expand=True)

        self.chat_inner = tk.Frame(self.chat_canvas, bg="white")
        self.chat_win = self.chat_canvas.create_window((0, 0),
                                                       window=self.chat_inner,
                                                       anchor="nw")
        self.chat_inner.bind("<Configure>",
            lambda e: self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all")))
        self.chat_canvas.bind("<Configure>",
            lambda e: self.chat_canvas.itemconfig(self.chat_win, width=e.width))

        self.title_sched = RubyText(panel, self.game.lang, "行程", "スケジュール",
                                    py="xíngchéng", font=self.f_h, bg="#ecf0f1",
                                    fill_x=False)
        self.title_sched.pack(anchor="w", pady=(6, 0))

        sched_frame = tk.Frame(panel, bg="white", relief="solid", bd=1, height=140)
        sched_frame.pack(fill="x", pady=4)
        sched_frame.pack_propagate(False)

        self.sched_text = tk.Text(sched_frame, height=6, wrap="word",
                                  font=self.f_s, bg="white", bd=0,
                                  padx=6, pady=4, state="disabled")
        sched_sb = tk.Scrollbar(sched_frame, orient="vertical",
                                command=self.sched_text.yview)
        self.sched_text.configure(yscrollcommand=sched_sb.set)
        sched_sb.pack(side="right", fill="y")
        self.sched_text.pack(side="left", fill="both", expand=True)

        self.title_act = RubyText(panel, self.game.lang, "操作", "アクション",
                                  py="cāozuò", font=self.f_h, bg="#ecf0f1",
                                  fill_x=False)
        self.title_act.pack(anchor="w", pady=(6, 0))

        act_outer = tk.Frame(panel, bg="#ecf0f1")
        act_outer.pack(fill="both", expand=True, pady=4)

        self.act_canvas = tk.Canvas(act_outer, bg="#ecf0f1", highlightthickness=0)
        act_sb = tk.Scrollbar(act_outer, orient="vertical",
                              command=self.act_canvas.yview)
        self.act_canvas.configure(yscrollcommand=act_sb.set)
        act_sb.pack(side="right", fill="y")
        self.act_canvas.pack(side="left", fill="both", expand=True)

        self.act_inner = tk.Frame(self.act_canvas, bg="#ecf0f1")
        self.act_win = self.act_canvas.create_window((0, 0),
                                                     window=self.act_inner,
                                                     anchor="nw")
        self.act_inner.bind("<Configure>",
            lambda e: self.act_canvas.configure(scrollregion=self.act_canvas.bbox("all")))
        self.act_canvas.bind("<Configure>",
            lambda e: self.act_canvas.itemconfig(self.act_win, width=e.width))

    def _set_lang(self, lang):
        self.game.lang = lang
        for k, b in self.lang_btns.items():
            b.config(bg="#16a085" if k == lang else "#7f8c8d")
        self.refresh()

    def refresh(self):
        g = self.game
        lang = g.lang

        self.title_chat.set(lang, "对话", "チャット", py="duìhuà")
        self.title_sched.set(lang, "行程", "スケジュール", py="xíngchéng")
        self.title_act.set(lang, "操作", "アクション", py="cāozuò")

        self.money_var.set(format_money(g.money, lang))
        day, hour = day_hour(g.time)
        if lang == "zh":
            self.time_var.set(f"第{day}天 {hour:02d}:00")
        else:
            self.time_var.set(f"{day}日目 {hour:02d}時")

        c = CITIES[g.current_city]
        if lang == "zh":
            self.city_var.set(f"{c['emoji']} {c['zh']} {c['py']}")
        else:
            self.city_var.set(f"{c['emoji']} {c['ja']}")

        self._draw_map()
        self._refresh_chat()
        self._refresh_schedule()
        self._refresh_actions()

    def _draw_map(self):
        c = self.canvas
        c.delete("all")

        for i in range(0, GRID, 5):
            col = "#ccc" if i % 10 == 0 else "#eee"
            c.create_line(i * 10, 0, i * 10, GRID * 10, fill=col)
            c.create_line(0, i * 10, GRID * 10, i * 10, fill=col)

        palette = {"airport": "#f39c12", "hotel": "#3498db",
                   "attraction": "#27ae60", "event": "#9b59b6"}

        for item in self.game.map_items:
            x, y = item["pos"]
            cx, cy = x * 10 + 5, y * 10 + 5
            color = palette.get(item["type"], "#666")
            c.create_oval(cx - 11, cy - 11, cx + 11, cy + 11,
                          fill=color, outline="white", width=2)
            c.create_text(cx, cy, text=item["emoji"], font=("Arial", 14))

        px, py = self.game.player_pos
        if px >= 0 and py >= 0:
            cx, cy = px * 10 + 5, py * 10 + 5
            c.create_oval(cx - 13, cy - 13, cx + 13, cy + 13,
                          outline="#e74c3c", width=3)
            c.create_text(cx, cy, text="🧍", font=("Arial", 14))

    def _refresh_chat(self):
        for w in self.chat_inner.winfo_children():
            w.destroy()

        lang = self.game.lang
        speaker_map = {"老板": "大将", "酒店前台": "フロント",
                       "售票员": "チケット", "票务": "チケット",
                       "司机": "ドライバー", "系统": "システム", "你": "あなた"}
        speaker_pinyin = {"老板": "lǎobǎn", "酒店前台": "jiǔdiàn qiántái",
                          "售票员": "shòupiàoyuán", "票务": "piàowù",
                          "司机": "sījī", "系统": "xìtǒng", "你": "nǐ"}

        for msg in self.game.chat_log[-20:]:
            sp = msg["speaker"]
            if sp == "系统":
                color = "#95a5a6"
            elif sp == "你":
                color = "#2980b9"
            else:
                color = "#27ae60"

            if lang == "zh":
                sp_py = speaker_pinyin.get(sp, "")
                sp_disp = f"{sp} ({sp_py}):" if sp_py else f"{sp}:"
            else:
                sp_disp = f"{speaker_map.get(sp, sp)}:"

            frame = tk.Frame(self.chat_inner, bg="white")
            frame.pack(fill="x", padx=4, pady=2)

            sp_entry = tk.Entry(frame, font=self.f_s, fg=color, bg="white",
                                readonlybackground="white", bd=0,
                                highlightthickness=0, state="readonly",
                                cursor="xterm", takefocus=1)
            sp_entry.insert(0, sp_disp)
            sp_entry.config(state="readonly")
            sp_entry.bind("<Key>", block_keys)
            sp_entry.pack(anchor="w", fill="x")

            if lang == "zh":
                lines = 2
                if len(msg["zh"]) + len(msg["py"]) > 80:
                    lines = 3
                t = tk.Text(frame, font=self.f_s, bg="white", fg="#2c3e50",
                            bd=0, highlightthickness=0, wrap="word",
                            padx=0, pady=0, height=lines, cursor="xterm",
                            takefocus=1)
                t.tag_configure("zh", font=self.f_s, foreground="#2c3e50")
                t.tag_configure("py", font=self.f_py, foreground="#888888")
                t.insert("end", msg["zh"] + "\n", "zh")
                t.insert("end", msg["py"], "py")
                t.config(state="disabled")
                t.bind("<Key>", block_keys)
                t.pack(fill="x", padx=(10, 0), anchor="w")
            else:
                rt = RubyText(frame, "ja", msg["zh"], msg["ja"],
                              font=self.f_s, bg="white", justify="left",
                              fill_x=True)
                rt.pack(fill="x", padx=(10, 0), anchor="w")

        self.chat_inner.update_idletasks()
        self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))
        self.chat_canvas.yview_moveto(1.0)

    def _refresh_schedule(self):
        self.sched_text.config(state="normal")
        self.sched_text.delete("1.0", "end")

        lang = self.game.lang

        for b in sorted(self.game.bookings, key=lambda x: x["start_time"]):
            if b["status"] != "scheduled":
                continue
            sd, sh = day_hour(b["start_time"])
            ed, eh = day_hour(b["end_time"])
            if lang == "zh":
                line = f"第{sd}天 {sh:02d}:00-{eh:02d}:00 {b['zh']}\n"
            else:
                line = f"{sd}日目 {sh:02d}時-{eh:02d}時 {b['ja']}\n"
            self.sched_text.insert("end", line)

        if self.game.hotel_booking:
            cd = self.game.hotel_booking["checkin_day"]
            co = self.game.hotel_booking["checkout_day"]
            if lang == "zh":
                self.sched_text.insert("end",
                    f"第{cd}天入住 → 第{co}天退房 (酒店)\n")
            else:
                self.sched_text.insert("end",
                    f"{cd}日目チェックイン → {co}日目チェックアウト (ホテル)\n")

        self.sched_text.config(state="disabled")

    def _refresh_actions(self):
        for w in self.act_inner.winfo_children():
            w.destroy()

        g = self.game
        lang = g.lang

        if g.game_over:
            if g.game_over_reason:
                r = g.game_over_reason
                RubyText(self.act_inner, lang, r["zh"], r["ja"], py=r["py"],
                         font=self.f_m, fg="#c0392b", bg="#ecf0f1",
                         fill_x=True).pack(fill="x", pady=10)
            RubyButton(self.act_inner, lang,
                       "重新开始", "<最初|さいしょ>から<再|ふたた>び",
                       py="chóngxīn kāishǐ",
                       command=self._restart, font=self.f_btn,
                       bg="#27ae60", fg="white").pack(fill="x", pady=6)
            return

        wait_frame = tk.Frame(self.act_inner, bg="#ecf0f1")
        wait_frame.pack(fill="x", pady=2)
        for h, py_h in [(1, "yī"), (4, "sì"), (8, "bā"), (24, "èrshísì")]:
            zh = f"等{h}小时"
            ja = f"{h}時間<待|ま>つ"
            py = f"děng {py_h} xiǎoshí"
            RubyButton(wait_frame, lang, zh, ja, py=py,
                       command=lambda hh=h: self._do_wait(hh),
                       font=self.f_btn, bg="#e67e22", fg="white"
                       ).pack(side="left", padx=1, expand=True, fill="x")

        if g.player_pos == g.airport_pos:
            RubyText(self.act_inner, lang, "✈️ 机票", "✈️ <航空券|こうくうけん>",
                     py="jīpiào", font=self.f_s, bg="#ecf0f1",
                     fill_x=False).pack(anchor="w", pady=(6, 0))
            for ck, cd in CITIES.items():
                if ck == g.current_city:
                    continue
                py = f"fēi wǎng {cd['py']}"
                RubyButton(self.act_inner, lang,
                           f"飞往{cd['zh']}", f"{cd['ja']}へ", py=py,
                           command=lambda k=ck: self._do_flight(k),
                           font=self.f_btn, bg="#3498db", fg="white"
                           ).pack(fill="x", pady=1)

        for item in g.map_items:
            if item["type"] == "attraction" and item["pos"] == g.player_pos:
                RubyText(self.act_inner, lang,
                         f"🎫 {item['zh']} 门票", f"🎫 {item['ja']}",
                         py=f"{item['py']} ménpiào",
                         font=self.f_s, bg="#ecf0f1",
                         fill_x=False).pack(anchor="w", pady=(6, 0))
                cost_str = format_money(item['cost'], 'zh')
                py = f"yùdìng {item['py']}"
                RubyButton(self.act_inner, lang,
                           f"预订 {item['zh']} ({cost_str})",
                           f"{item['ja']} を<予約|よやく> ({format_money(item['cost'], 'ja')})",
                           py=py,
                           command=lambda it=item: self._do_attraction(it),
                           font=self.f_btn, bg="#27ae60", fg="white"
                           ).pack(fill="x", pady=1)

        events = [it for it in g.map_items if it["type"] == "event"]
        if events:
            RubyText(self.act_inner, lang, "🎤 活动", "🎤 イベント",
                     py="huódòng", font=self.f_s, bg="#ecf0f1",
                     fill_x=False).pack(anchor="w", pady=(6, 0))
            for ev in events:
                if any(b["status"] == "scheduled" and b["type"] == "event"
                       and b["start_time"] == ev["day"] * HOURS_PER_DAY + ev["hour"]
                       for b in g.bookings):
                    continue
                ex_mid = sum(ev["excitement"]) / 2
                cost = ev["cost_base"] * ex_mid
                cost_str = format_money(cost, 'zh')
                py = f"dìng {ev['py']}"
                RubyButton(self.act_inner, lang,
                           f"订 {ev['zh']} ({cost_str})",
                           f"{ev['ja']} を<予約|よやく> ({format_money(cost, 'ja')})",
                           py=py,
                           command=lambda it=ev: self._do_event(it),
                           font=self.f_btn, bg="#9b59b6", fg="white"
                           ).pack(fill="x", pady=1)

        RubyText(self.act_inner, lang, "🏨 酒店", "🏨 ホテル",
                 py="jiǔdiàn", font=self.f_s, bg="#ecf0f1",
                 fill_x=False).pack(anchor="w", pady=(6, 0))
        hf = tk.Frame(self.act_inner, bg="#ecf0f1")
        hf.pack(fill="x", pady=1)
        for n, py_n in [(1, "yī"), (3, "sān"), (5, "wǔ")]:
            zh = f"订{n}晚"
            ja = f"{n}<泊|はく>"
            py = f"dìng {py_n} wǎn"
            RubyButton(hf, lang, zh, ja, py=py,
                       command=lambda nn=n: self._do_hotel(nn),
                       font=self.f_btn, bg="#16a085", fg="white"
                       ).pack(side="left", padx=1, expand=True, fill="x")

    def _do_wait(self, h):
        if self.game.game_over:
            return
        self.game.wait_hours(h)
        self.refresh()

    def _do_hotel(self, n):
        if self.game.game_over:
            return
        self.game.book_hotel(n)
        self.refresh()

    def _do_attraction(self, item):
        if self.game.game_over:
            return
        self.game.book_attraction(item)
        self.refresh()

    def _do_event(self, item):
        if self.game.game_over:
            return
        self.game.book_event(item)
        self.refresh()

    def _do_flight(self, ck):
        if self.game.game_over:
            return
        self.game.book_flight(ck)
        self.refresh()

    def _on_map_click(self, event):
        if self.game.game_over or self.game.player_pos[0] < 0:
            return
        x, y = event.x // 10, event.y // 10
        if (x, y) == self.game.player_pos:
            return
        self.game.travel_to((x, y))
        self.refresh()

    def _restart(self):
        self.game = Game()
        self.refresh()


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()