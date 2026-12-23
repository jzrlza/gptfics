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

# -*- coding: utf-8 -*-
"""booking_traveler.py - a schedule management game for a travel vlogger.

Run:  python booking_traveler.py      (standard library only, Python 3.8+)

All in-game text is Chinese / Japanese (switchable). Readings are drawn above
the characters. Drag across text to copy it (without readings); right-click
copies a whole sentence. Japanese strings mark readings as [kanji|kana]; Chinese pinyin
comes from the tables below. Click any sentence to see it in the other language.
"""
import datetime
import math
import random
import re
import tkinter as tk
import tkinter.font as tkfont

# ───────────────────────── tunable numbers ─────────────────────────
START_MONEY = 2000            # yuan
YEN_RATE = 48                 # display multiplier in Japanese mode
GOAL_MONEY = 8000             # yuan
MAP_SIZE = 60
KM_PER_CELL = 0.3
INCOME_DAYS = 7
EVENTS_PER_CITY = 12
OPEN_BEFORE = 30              # event doors open (minutes before start)
LATE_LIMIT = 10               # latest entry (minutes after start)
CHECKIN_OPEN = 180            # airport counter opens
CHECKIN_CLOSE = 45            # airport counter closes
GATE_CLOSE = 15
HOTEL_IN = 14 * 60
HOTEL_OUT = 12 * 60
BASE_DATE = datetime.date(2027, 4, 1)

# daily income range (yuan) and ticket price range, by excitement 1..5
INCOME = {1: (8, 18), 2: (15, 32), 3: (28, 55), 4: (45, 90), 5: (70, 135)}
PRICE = {1: (30, 70), 2: (60, 120), 3: (100, 190), 4: (170, 300), 5: (260, 450)}

# ───────────────────────── readings ─────────────────────────
PINYIN = {
    "一": "yī", "七": "qī", "三": "sān", "上": "shàng", "下": "xià", "不": "bù",
    "东": "dōng", "两": "liǎng", "个": "gè", "中": "zhōng", "临": "lín", "主": "zhǔ",
    "么": "me", "之": "zhī", "乐": "lè", "九": "jiǔ", "习": "xí", "买": "mǎi",
    "了": "le", "予": "yǔ", "二": "èr", "五": "wǔ", "交": "jiāo", "京": "jīng",
    "人": "rén", "什": "shén", "今": "jīn", "从": "cóng", "付": "fù", "代": "dài",
    "以": "yǐ", "价": "jià", "休": "xiū", "会": "huì", "住": "zhù", "作": "zuò",
    "你": "nǐ", "候": "hòu", "值": "zhí", "停": "tíng", "偶": "ǒu", "傍": "bàng",
    "像": "xiàng", "儿": "ér", "元": "yuán", "充": "chōng", "先": "xiān", "光": "guāng",
    "入": "rù", "八": "bā", "公": "gōng", "六": "liù", "共": "gòng", "关": "guān",
    "典": "diǎn", "内": "nèi", "再": "zài", "冲": "chōng", "冷": "lěng", "凌": "líng",
    "几": "jǐ", "出": "chū", "分": "fēn", "列": "liè", "别": "bié", "到": "dào",
    "制": "zhì", "刻": "kè", "前": "qián", "剩": "shèng", "剪": "jiǎn", "办": "bàn",
    "加": "jiā", "务": "wù", "动": "dòng", "勤": "qín", "包": "bāo", "北": "běi",
    "十": "shí", "午": "wǔ", "半": "bàn", "博": "bó", "历": "lì", "去": "qù",
    "参": "cān", "友": "yǒu", "口": "kǒu", "古": "gǔ", "句": "jù", "只": "zhǐ",
    "可": "kě", "台": "tái", "史": "shǐ", "号": "hào", "司": "sī", "同": "tóng",
    "后": "hòu", "吗": "ma", "吧": "ba", "员": "yuán", "呢": "ne", "和": "hé",
    "哦": "ó", "哪": "nǎ", "售": "shòu", "唯": "wéi", "唱": "chàng", "商": "shāng",
    "啊": "a", "喜": "xǐ", "喝": "hē", "囊": "náng", "四": "sì", "回": "huí",
    "园": "yuán", "图": "tú", "土": "tǔ", "在": "zài", "地": "dì", "场": "chǎng",
    "坐": "zuò", "城": "chéng", "堵": "dǔ", "复": "fù", "多": "duō", "夜": "yè",
    "够": "gòu", "大": "dà", "天": "tiān", "央": "yāng", "好": "hǎo", "始": "shǐ",
    "子": "zi", "存": "cún", "学": "xué", "安": "ān", "完": "wán", "宝": "bǎo",
    "家": "jiā", "宿": "sù", "对": "duì", "小": "xiǎo", "就": "jiù", "展": "zhǎn",
    "峰": "fēng", "差": "chà", "已": "yǐ", "市": "shì", "带": "dài", "常": "cháng",
    "年": "nián", "幻": "huàn", "店": "diàn", "废": "fèi", "度": "dù", "座": "zuò",
    "开": "kāi", "张": "zhāng", "当": "dāng", "影": "yǐng", "往": "wǎng", "待": "dài",
    "很": "hěn", "必": "bì", "忘": "wàng", "快": "kuài", "思": "sī", "恕": "shù",
    "恭": "gōng", "息": "xī", "您": "nín", "想": "xiǎng", "愉": "yú", "意": "yì",
    "憾": "hàn", "戏": "xì", "成": "chéng", "我": "wǒ", "或": "huò", "房": "fáng",
    "手": "shǒu", "才": "cái", "打": "dǎ", "托": "tuō", "技": "jì", "把": "bǎ",
    "投": "tóu", "折": "zhé", "拍": "pāi", "拼": "pīn", "拿": "ná", "换": "huàn",
    "掉": "diào", "排": "pái", "探": "tàn", "接": "jiē", "提": "tí", "摄": "shè",
    "摇": "yáo", "收": "shōu", "放": "fàng", "新": "xīn", "方": "fāng", "旅": "lǚ",
    "族": "zú", "日": "rì", "早": "zǎo", "时": "shí", "明": "míng", "星": "xīng",
    "是": "shì", "時": "shí", "晚": "wǎn", "晨": "chén", "普": "pǔ", "曜": "yào",
    "最": "zuì", "月": "yuè", "有": "yǒu", "朋": "péng", "期": "qī", "木": "mù",
    "本": "běn", "术": "shù", "机": "jī", "李": "lǐ", "束": "shù", "条": "tiáo",
    "来": "lái", "柜": "guì", "查": "chá", "标": "biāo", "梦": "mèng", "检": "jiǎn",
    "概": "gài", "樱": "yīng", "次": "cì", "欢": "huān", "款": "kuǎn", "止": "zhǐ",
    "每": "měi", "比": "bǐ", "毕": "bì", "水": "shuǐ", "没": "méi", "泉": "quán",
    "法": "fǎ", "注": "zhù", "洋": "yáng", "活": "huó", "流": "liú", "海": "hǎi",
    "深": "shēn", "温": "wēn", "游": "yóu", "滚": "gǔn", "满": "mǎn", "演": "yǎn",
    "漫": "màn", "火": "huǒ", "点": "diǎn", "热": "rè", "烹": "pēng", "然": "rán",
    "熊": "xióng", "爆": "bào", "物": "wù", "猫": "māo", "玩": "wán", "现": "xiàn",
    "班": "bān", "理": "lǐ", "瓶": "píng", "用": "yòng", "电": "diàn", "登": "dēng",
    "的": "de", "目": "mù", "看": "kàn", "睡": "shuì", "短": "duǎn", "研": "yán",
    "确": "què", "示": "shì", "祝": "zhù", "票": "piào", "离": "lí", "科": "kē",
    "租": "zū", "程": "chéng", "突": "tū", "窗": "chuāng", "站": "zhàn", "笔": "bǐ",
    "等": "děng", "算": "suàn", "系": "xì", "約": "yuē", "索": "suǒ", "累": "lèi",
    "约": "yuē", "经": "jīng", "结": "jié", "统": "tǒng", "继": "jì", "续": "xù",
    "罚": "fá", "美": "měi", "聚": "jù", "胶": "jiāo", "能": "néng", "脑": "nǎo",
    "自": "zì", "舍": "shè", "航": "háng", "般": "bān", "花": "huā", "菜": "cài",
    "行": "xíng", "街": "jiē", "表": "biǎo", "要": "yào", "观": "guān", "视": "shì",
    "言": "yán", "计": "jì", "订": "dìng", "认": "rèn", "讨": "tǎo", "记": "jì",
    "讲": "jiǎng", "话": "huà", "语": "yǔ", "误": "wù", "请": "qǐng", "课": "kè",
    "财": "cái", "费": "fèi", "资": "zī", "赚": "zhuàn", "走": "zǒu", "赶": "gǎn",
    "起": "qǐ", "超": "chāo", "路": "lù", "身": "shēn", "车": "chē", "辑": "jí",
    "边": "biān", "达": "dá", "过": "guò", "迎": "yíng", "运": "yùn", "还": "hái",
    "这": "zhè", "进": "jìn", "迟": "chí", "退": "tuì", "送": "sòng", "选": "xuǎn",
    "途": "tú", "通": "tōng", "道": "dào", "遗": "yí", "那": "nà", "都": "dōu",
    "酒": "jiǔ", "里": "lǐ", "重": "zhòng", "金": "jīn", "钟": "zhōng", "钱": "qián",
    "铁": "tiě", "错": "cuò", "間": "jiān", "门": "mén", "闭": "bì", "问": "wèn",
    "间": "jiān", "队": "duì", "阪": "bǎn", "随": "suí", "零": "líng", "需": "xū",
    "青": "qīng", "音": "yīn", "须": "xū", "预": "yù", "频": "pín", "题": "tí",
    "飞": "fēi", "饪": "rèn", "饭": "fàn", "馆": "guǎn", "高": "gāo", "鸟": "niǎo",
    "鿿": "xìng",
}
PHRASES = {
    "音乐": "yīn yuè", "同好": "tóng hào", "重新": "chóng xīn", "累计": "lěi jì", "旅舍": "lǚ shè", "一个": "yí gè",
    "一刻": "yí kè", "一共": "yí gòng", "一下": "yí xià", "一晚": "yì wǎn", "一般": "yì bān", "一条": "yì tiáo",
    "一张": "yì zhāng", "一天": "yì tiān", "不要": "bú yào", "不是": "bú shì", "不错": "bú cuò", "不对": "bú duì",
    "不用": "bú yòng", "不过": "bú guò", "不了": "bù liǎo",
}

RUBY_RE = re.compile(r"\[([^|\[\]]+)\|([^\[\]]+)\]")
RUN_RE = re.compile(r"[A-Za-z0-9:.+\-~〜×/]+|.", re.S)


def is_hanzi(ch):
    return "\u3400" <= ch <= "\u9fff" or ch == "々"


def tokenize(text, lang):
    """Return [(base, reading)] tokens."""
    out, pos = [], 0

    def plain(seg):
        i = 0
        while i < len(seg):
            if lang == "zh":
                for n in (4, 3, 2):
                    piece = seg[i:i + n]
                    if piece in PHRASES:
                        out.extend(zip(piece, PHRASES[piece].split()))
                        i += n
                        break
                else:
                    m = RUN_RE.match(seg, i)
                    s = m.group()
                    out.append((s, PINYIN.get(s, "")))
                    i = m.end()
            else:
                m = RUN_RE.match(seg, i)
                out.append((m.group(), ""))
                i = m.end()

    for m in RUBY_RE.finditer(text):
        plain(text[pos:m.start()])
        out.append((m.group(1), m.group(2)))
        pos = m.end()
    plain(text[pos:])
    return out


# ───────────────────────── bilingual strings ─────────────────────────
class P(tuple):
    """A (Chinese, Japanese) pair."""

    def __new__(cls, zh, ja):
        return super().__new__(cls, (zh, ja))

    def f(self, **kw):
        res = []
        for i in (0, 1):
            vals = {k: (v[i] if isinstance(v, P) else v) for k, v in kw.items()}
            res.append(self[i].format(**vals))
        return P(*res)

    def __add__(self, other):
        return P(self[0] + other[0], self[1] + other[1])


def money(y):
    return P(f"{y}元", f"{y * YEN_RATE}[円|えん]")


# ───────────────────────── time grammar ─────────────────────────
ZH_NUM = "零 一 二 三 四 五 六 七 八 九 十".split()


def zh_num(n):
    if n <= 10:
        return ZH_NUM[n]
    if n < 20:
        return "十" + ZH_NUM[n - 10]
    return ZH_NUM[n // 10] + "十" + (ZH_NUM[n % 10] if n % 10 else "")


def zh_hour(h):
    return "两" if h == 2 else zh_num(h)


def zh_time(tod, style=0):
    h, m = divmod(tod % 1440, 60)
    diff_form = style % 3 == 2 and m >= 40
    if diff_form:
        h = (h + 1) % 24
    for limit, word in ((5, "凌晨"), (8, "早上"), (11, "上午"), (13, "中午"),
                        (17, "下午"), (19, "傍晚"), (24, "晚上")):
        if h < limit:
            period = word
            break
    if h == 0:
        h12 = "零"
    else:
        h12 = zh_hour(h if h <= 12 else h - 12)
    if diff_form:
        d = 60 - m
        left = "一刻" if d == 15 else zh_num(d) + "分"
        return f"{period}差{left}{h12}点"
    if m == 0:
        tail = ""
    elif m == 30 and style % 3:
        tail = "半"
    elif m == 15 and style % 3:
        tail = "一刻"
    elif m == 45 and style % 3:
        tail = "三刻"
    elif m < 10:
        tail = "零" + zh_num(m) + "分"
    else:
        tail = zh_num(m) + "分"
    return f"{period}{h12}点{tail}"


HOUR_KANA = ("れいじ いちじ にじ さんじ よじ ごじ ろくじ しちじ はちじ くじ じゅうじ じゅういちじ "
             "じゅうにじ じゅうさんじ じゅうよじ じゅうごじ じゅうろくじ じゅうしちじ じゅうはちじ "
             "じゅうくじ にじゅうじ にじゅういちじ にじゅうにじ にじゅうさんじ").split()
MIN_KANA = {5: "ごふん", 10: "じゅっぷん", 15: "じゅうごふん", 20: "にじゅっぷん",
            25: "にじゅうごふん", 30: "さんじゅっぷん", 35: "さんじゅうごふん",
            40: "よんじゅっぷん", 45: "よんじゅうごふん", 50: "ごじゅっぷん",
            55: "ごじゅうごふん"}


def ja_hour(h):
    return f"[{h}時|{HOUR_KANA[h]}]"


def ja_min(m):
    return f"[{m}分|{MIN_KANA[m]}]"


def ja_time(tod, style=0):
    h, m = divmod(tod % 1440, 60)
    mae = style % 3 == 2 and m >= 40
    if mae:
        h = (h + 1) % 24
    if style % 3 == 0:                       # 24-hour style
        head = ja_hour(h)
    else:
        if h == 12 and m == 0:
            return "[正午|しょうご]"
        if h == 12:
            head = "[昼|ひる]の" + ja_hour(12)
            if mae:
                return f"{head}の{ja_min(60 - m)}[前|まえ]"
            return head + ("[半|はん]" if m == 30 else ja_min(m))
        if h < 4:
            period = "[深夜|しんや]"
        elif h < 12:
            period = "[午前|ごぜん]"
        else:
            period = "[午後|ごご]"
        head = period + ja_hour(h % 12)
    if mae:
        return f"{head}{ja_min(60 - m)}[前|まえ]"
    if m == 0:
        return head
    if m == 30 and style % 3:
        return head + "[半|はん]"
    return head + ja_min(m)


def time_p(t, style=0):
    return P(zh_time(t % 1440, style), ja_time(t % 1440, style))


def duration_p(mins):
    h, m = divmod(mins, 60)
    zh_h = {1: "一", 2: "两", 3: "三", 4: "四", 5: "五", 6: "六", 7: "七", 8: "八",
            9: "九", 10: "十", 11: "十一", 12: "十二"}
    ja_h = {i: k + "かん" for i, k in enumerate(HOUR_KANA) if i}
    if h == 0:
        zh = "一刻钟" if m == 15 else zh_num(m) + "分钟"
        return P(zh, ja_min(m))
    zh_head = zh_h.get(h, str(h)) + "个"
    ja_head = f"[{h}時間|{ja_h.get(h, '')}]"
    if m == 0:
        return P(zh_head + "小时", ja_head)
    if m == 30:
        return P(zh_head + "半小时", ja_head + "[半|はん]")
    return P(f"{zh_head}小时{zh_num(m)}分钟", ja_head + ja_min(m))


MONTH_KANA = ("いちがつ にがつ さんがつ しがつ ごがつ ろくがつ しちがつ はちがつ くがつ "
              "じゅうがつ じゅういちがつ じゅうにがつ").split()
DAY_KANA = ("ついたち ふつか みっか よっか いつか むいか なのか ようか ここのか とおか "
            "じゅういちにち じゅうににち じゅうさんにち じゅうよっか じゅうごにち じゅうろくにち "
            "じゅうしちにち じゅうはちにち じゅうくにち はつか にじゅういちにち にじゅうににち "
            "にじゅうさんにち にじゅうよっか にじゅうごにち にじゅうろくにち にじゅうしちにち "
            "にじゅうはちにち にじゅうくにち さんじゅうにち さんじゅういちにち").split()
ZH_WEEK = "一二三四五六日"
JA_WEEK = [("月", "げつ"), ("火", "か"), ("水", "すい"), ("木", "もく"),
           ("金", "きん"), ("土", "ど"), ("日", "にち")]


def date_p(d):
    date = BASE_DATE + datetime.timedelta(days=d)
    return P(f"{date.month}月{date.day}号",
             f"[{date.month}月|{MONTH_KANA[date.month - 1]}][{date.day}日|{DAY_KANA[date.day - 1]}]")


def week_p(d):
    w = (BASE_DATE + datetime.timedelta(days=d)).weekday()
    k, r = JA_WEEK[w]
    return P("星期" + ZH_WEEK[w], f"[{k}曜日|{r}ようび]")


def day_p(d, today, style=0):
    """Relative day words for near dates, calendar dates otherwise."""
    rel = [P("今天", "[今日|きょう]"), P("明天", "[明日|あした]"),
           P("后天", "あさって"), P("大后天", "しあさって")]
    diff = d - today
    if 0 <= diff <= 3 and style % 4 != 3:
        return rel[diff]
    return date_p(d) + P(f"（{week_p(d)[0]}）", f"（{week_p(d)[1]}）")


# ───────────────────────── world data ─────────────────────────
CITIES = [P("北京", "[北京|ペキン]"), P("上海", "[上海|シャンハイ]"),
          P("东京", "[東京|とうきょう]"), P("大阪", "[大阪|おおさか]")]
FLIGHT_MINUTES = {(0, 1): 135, (0, 2): 210, (0, 3): 195,
                  (1, 2): 170, (1, 3): 150, (2, 3): 75}

KINDS = {
    "concert": (P("演", "[演|えん]"), P("演唱会", "コンサート"), "phone", "#d81b60", [
        P("流行音乐演唱会", "ポップ[音楽|おんがく]コンサート"), P("古典音乐会", "クラシック[演奏会|えんそうかい]"),
        P("摇滚之夜", "ロックナイト"), P("偶像公演", "アイドル[公演|こうえん]")]),
    "seminar": (P("讲", "[講|こう]"), P("研讨会", "セミナー"), "phone", "#3949ab", [
        P("旅行摄影研讨会", "[旅行写真|りょこうしゃしん]セミナー"), P("短视频剪辑讲座", "[動画編集|どうがへんしゅう][講座|こうざ]"),
        P("投资理财讲座", "[投資|とうし]セミナー")]),
    "study": (P("学", "[学|がく]"), P("学习会", "[勉強会|べんきょうかい]"), "phone", "#00897b", [
        P("语言交换会", "[言語交換会|げんごこうかんかい]"), P("历史学习会", "[歴史勉強会|れきしべんきょうかい]"),
        P("家常菜烹饪课", "[家庭料理教室|かていりょうりきょうしつ]")]),
    "otaku": (P("漫", "[漫|まん]"), P("动漫聚会", "オフ[会|かい]"), "phone", "#8e24aa", [
        P("动漫同好会", "アニメファン[交流会|こうりゅうかい]"), P("手办展示会", "フィギュア[展示会|てんじかい]"),
        P("游戏玩家聚会", "ゲーム[愛好会|あいこうかい]")]),
    "zoo": (P("动", "[動|どう]"), P("动物园", "[動物園|どうぶつえん]"), "walk", "#558b2f", [
        P("熊猫动物园", "パンダ[動物園|どうぶつえん]"), P("海洋水族馆", "[海|うみ]の[水族館|すいぞくかん]"),
        P("小鸟公园", "[小鳥|ことり][公園|こうえん]")]),
    "park": (P("游", "[遊|ゆう]"), P("游乐园", "[遊園地|ゆうえんち]"), "walk", "#ef6c00", [
        P("梦幻游乐园", "ドリーム[遊園地|ゆうえんち]"), P("水上乐园", "ウォーターパーク"),
        P("古城主题公园", "お[城|しろ]のテーマパーク")]),
    "museum": (P("博", "[博|はく]"), P("博物馆", "[博物館|はくぶつかん]"), "walk", "#6d4c41", [
        P("历史博物馆", "[歴史博物館|れきしはくぶつかん]"), P("现代美术馆", "[現代美術館|げんだいびじゅつかん]"),
        P("科学技术馆", "[科学技術館|かがくぎじゅつかん]")]),
    "train": (P("车", "[車|しゃ]"), P("观光列车", "[観光列車|かんこうれっしゃ]"), "walk", "#0277bd", [
        P("樱花小火车", "[桜|さくら]トロッコ[列車|れっしゃ]"), P("地铁探索之旅", "[地下鉄|ちかてつ]めぐりツアー"),
        P("海边观光列车", "[海辺|うみべ]の[観光列車|かんこうれっしゃ]")]),
}
HOTEL_NAMES = [P("青年旅舍", "ゲストハウス"), P("车站商务酒店", "[駅前|えきまえ]ビジネスホテル"),
               P("樱花大酒店", "さくらホテル"), P("月光旅馆", "[月光旅館|げっこうりょかん]"),
               P("中央饭店", "セントラルホテル"), P("胶囊旅馆", "カプセルホテル"),
               P("温泉旅馆", "[温泉旅館|おんせんりょかん]"), P("机场酒店", "[空港|くうこう]ホテル")]
HOTELS_PER_CITY = 6
HYPE = {1: P("冷门", "[地味|じみ]"), 2: P("一般", "[普通|ふつう]"), 3: P("不错", "まあまあ[人気|にんき]"),
        4: P("很火", "とても[人気|にんき]"), 5: P("爆满", "[超満員|ちょうまんいん]")}

WHO = {
    "sys": P("系统", "システム"), "me": P("我", "[私|わたし]"),
    "staff": P("售票员", "[係員|かかりいん]"), "hotel": P("前台", "フロント"),
    "driver": P("司机", "[運転手|うんてんしゅ]"), "air": P("地勤", "[空港|くうこう]スタッフ"),
    "guard": P("安检员", "[保安検査員|ほあんけんさいん]"),
}


# ───────────────────────── game logic (no GUI) ─────────────────────────
class Game:
    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.now = 9 * 60
        self.money = START_MONEY
        self.log = []                 # (who, P)
        self.dialog = None            # [(P label, callback)]
        self.over = False
        self.won = False
        self.streams = []             # passive income
        self.total_income = 0
        self.events = {}
        self.flights = {}             # (city, day) -> list
        self.my_flights = []
        self.stays = []               # hotel reservations (any number)
        self.night_return = False
        self.next_id = 1
        self.city = self.rng.randrange(len(CITIES))
        self.maps = [self._make_map(i) for i in range(len(CITIES))]
        self.pos = self.maps[self.city]["airport"]
        self.fill_events()
        self.say("sys", P("欢迎来到{c}！现在是{t}。今天晚上以前，别忘了订酒店。",
                          "{c}へようこそ！[今|いま]は{t}です。[今夜|こんや]までに、ホテルの[予約|よやく]を[忘|わす]れないでください。")
                 .f(c=CITIES[self.city], t=time_p(self.now, 1)))
        self.say("sys", P("目标：存到{m}。错过预订，钱不退；没钱住酒店，游戏就结束了。",
                          "[目標|もくひょう]：{m}を[貯|た]めること。[予約|よやく]に[行|い]かないとお[金|かね]は[戻|もど]りません。ホテル[代|だい]がなくなったら、ゲーム[終了|しゅうりょう]です。")
                 .f(m=money(GOAL_MONEY)))

    # ── basics ──
    @property
    def day(self):
        return self.now // 1440

    @property
    def tod(self):
        return self.now % 1440

    def say(self, who, text):
        self.log.append((who, text))

    def ask(self, options):
        self.dialog = options

    def answer(self, index):
        if not self.dialog:
            return
        label, fn = self.dialog[index]
        self.dialog = None
        self.say("me", label)
        fn()

    def cancel_option(self, who="staff"):
        def fn():
            self.say(who, P("好的，欢迎下次光临。", "かしこまりました。またお[越|こ]しください。"))
        return (P("算了，不要了。", "やっぱり、やめます。"), fn)

    def game_over(self, why):
        self.over = True
        self.dialog = None
        self.say("sys", why + P("游戏结束。", "ゲーム[終了|しゅうりょう]です。"))

    def when_p(self, t, style=0):
        return day_p(t // 1440, self.day, style) + time_p(t, style)

    # ── world generation ──
    def _free_cell(self, used):
        while True:
            c = (self.rng.randrange(2, MAP_SIZE - 2), self.rng.randrange(2, MAP_SIZE - 2))
            if all(abs(c[0] - u[0]) + abs(c[1] - u[1]) > 4 for u in used):
                return c

    def _make_map(self, city):
        used = []
        airport = self._free_cell(used)
        used.append(airport)
        hotels = []
        for i, name in enumerate(self.rng.sample(HOTEL_NAMES, HOTELS_PER_CITY)):
            cell = self._free_cell(used)
            used.append(cell)
            rate = self.rng.randrange(*[(120, 201), (200, 301), (300, 451)][i % 3], 10)
            hotels.append({"name": name, "pos": cell, "rate": rate})
        return {"airport": airport, "hotels": hotels}

    def used_cells(self, city):
        m = self.maps[city]
        cells = [m["airport"]] + [h["pos"] for h in m["hotels"]]
        return cells + [e["pos"] for e in self.events.values() if e["city"] == city]

    def fill_events(self):
        for eid, e in list(self.events.items()):
            if not e["booked"] and self.now > e["start"] + LATE_LIMIT:
                del self.events[eid]
        have = sum(1 for e in self.events.values() if e["city"] == self.city and not e["booked"])
        for _ in range(EVENTS_PER_CITY - have):
            self.spawn_event()

    def spawn_event(self, start=None, kind=None):
        rng = self.rng
        if start is None:
            while True:
                start = (self.now + rng.randrange(120, 60 * 60)) // 15 * 15
                if 9 * 60 <= start % 1440 <= 20 * 60:
                    break
        kind = kind or rng.choice(list(KINDS))
        stars = rng.choices([1, 2, 3, 4, 5], [15, 25, 30, 20, 10])[0]
        eid = self.next_id
        self.next_id += 1
        mode = KINDS[kind][2]
        if rng.random() < 0.15:
            mode = "walk" if mode == "phone" else "phone"
        self.events[eid] = {
            "id": eid, "kind": kind, "name": rng.choice(KINDS[kind][4]), "city": self.city,
            "pos": self._free_cell(self.used_cells(self.city)), "start": start,
            "dur": rng.choice([45, 60, 90, 105, 120, 150, 180]), "stars": stars,
            "price": rng.randrange(*PRICE[stars], 5), "mode": mode,
            "style": rng.randrange(12), "booked": False,
        }
        return self.events[eid]

    def flights_on(self, city, d):
        key = (city, d)
        if key not in self.flights:
            out = []
            for dst in range(len(CITIES)):
                if dst == city:
                    continue
                mins = FLIGHT_MINUTES[tuple(sorted((city, dst)))]
                for lo, hi in ((7, 10), (11, 15), (16, 19)):
                    dep = d * 1440 + self.rng.randrange(lo * 60, hi * 60, 15)
                    out.append({
                        "id": self.next_id, "src": city, "dst": dst, "dep": dep,
                        "arr": dep + mins, "price": self.rng.randrange(220, 521, 10),
                        "no": f"{self.rng.choice(['CA', 'MU', 'NH', 'JL'])}{self.rng.randrange(100, 999)}",
                        "gate": self.rng.randrange(1, 30), "style": self.rng.randrange(12),
                    })
                    self.next_id += 1
            self.flights[key] = sorted(out, key=lambda f: f["dep"])
        return self.flights[key]

    # ── descriptions ──
    def event_info(self, e):
        s = e["style"]
        day = day_p(e["start"] // 1440, self.day, s)
        start = time_p(e["start"], s)
        end = time_p(e["start"] + e["dur"], s + 1)
        last = time_p(e["start"] + LATE_LIMIT, s + 2)
        kw = dict(n=e["name"], d=day, s=start, e=end, l=last, dur=duration_p(e["dur"]))
        body = [
            P("{n}{d}{s}开场，一共{dur}。开场前半个小时开始检票，开场十分钟以后就不能入场了。",
              "{n}は{d}の{s}に[開演|かいえん]し、{dur}かかります。[開演|かいえん]の[30分|さんじゅっぷん][前|まえ]から[受付|うけつけ]を[始|はじ]めます。[開演|かいえん]から[10分|じゅっぷん]を[過|す]ぎると[入場|にゅうじょう]できません。"),
            P("{d}的{n}从{s}开始，到{e}结束。请提前到场，最晚{l}以前必须进去。",
              "{d}の{n}は{s}から{e}までです。[早|はや]めにお[越|こ]しください。{l}までに[入|はい]らなければなりません。"),
            P("想参加{n}的朋友请注意：时间是{d}{s}，大约{dur}后结束。过了{l}，恕不接待。",
              "{n}に[参加|さんか]したい[方|かた]へ：[日時|にちじ]は{d}の{s}、{dur}ほどで[終|お]わる[予定|よてい]です。{l}を[過|す]ぎた[場合|ばあい]は、お[断|ことわ]りします。"),
        ][s % 3].f(**kw)
        how = (P("只能到现场窗口买票。", "チケットは[会場|かいじょう]の[窓口|まどぐち]でしか[買|か]えません。")
               if e["mode"] == "walk" else
               P("可以打电话提前预订。", "[電話|でんわ]で[事前|じぜん]に[予約|よやく]できます。"))
        lo, hi = INCOME[e["stars"]]
        extra = P("\n票价{p}。热度：{h}。参加以后，{days}天内每天能赚{lo}到{hi}。",
                  "\n[料金|りょうきん]は{p}です。[人気度|にんきど]：{h}。[参加|さんか]すると、{days}[日間|にちかん]、[毎日|まいにち]{lo}から{hi}の[収入|しゅうにゅう]があります。").f(
            p=money(e["price"]), h=HYPE[e["stars"]], days=INCOME_DAYS, lo=money(lo), hi=money(hi))
        return body + P("\n", "\n") + how + extra

    def flight_info(self, f):
        s = f["style"]
        return P("{no}航班：{d}{t}从{a}起飞，{dur}以后到达{b}。票价{p}。起飞前三个小时开始值机，前四十五分钟停止办理，登机口{g}号。",
                 "{no}[便|びん]：{d}の{t}に{a}を[出発|しゅっぱつ]し、{dur}[後|ご]に{b}に[到着|とうちゃく]します。[運賃|うんちん]は{p}です。チェックインは[出発|しゅっぱつ]の[3時間|さんじかん][前|まえ]から[45分|よんじゅうごふん][前|まえ]まで。[搭乗口|とうじょうぐち]は{g}[番|ばん]です。").f(
            no=f["no"], d=day_p(f["dep"] // 1440, self.day, s), t=time_p(f["dep"], s),
            a=CITIES[f["src"]], b=CITIES[f["dst"]], dur=duration_p(f["arr"] - f["dep"]),
            p=money(f["price"]), g=f["gate"])

    def hotel_info(self, i):
        h = self.maps[self.city]["hotels"][i]
        km, taxi, fare, _, _ = self.trip(h["pos"])
        text = P("{n}：一晚{p}。下午两点以后可以入住，退房时间是中午十二点以前。超时自动续住一晚，房费多加两成。",
                 "{n}：[一泊|いっぱく]{p}です。チェックインは[午後|ごご][2時|にじ]から、チェックアウトは[正午|しょうご]までです。[時間|じかん]を[過|す]ぎると[自動的|じどうてき]に[延泊|えんぱく]になり、[料金|りょうきん]は[2割|にわり][増|ま]しです。").f(
            n=h["name"], p=money(h["rate"]))
        if self.pos != h["pos"]:
            text += P("\n离这里{k}公里，坐出租车大约{t}，{m}。", "\nここから{k}キロ、タクシーで{t}ぐらい、{m}です。").f(
                k=f"{km:.1f}", t=duration_p(taxi), m=money(fare))
        for r in self.stays_at(i):
            state = P("已入住", "チェックイン[済|ず]み") if r["in"] else P("还没入住", "まだチェックインしていません")
            text += P("\n您的预订：{a}入住，{b}中午退房（{s}）。",
                      "\nご[予約|よやく]：{a}にチェックイン、{b}の[正午|しょうご]にチェックアウト（{s}）。").f(
                a=date_p(r["in_day"]), b=date_p(r["out"]), s=state)
        return text

    # ── schedule ──
    def bookings(self):
        items = [(e["start"], e["start"] + e["dur"], "event", e)
                 for e in self.events.values() if e["booked"]]
        items += [(f["dep"], f["arr"], "flight", f) for f in self.my_flights]
        return sorted(items, key=lambda x: x[0])

    def clash(self, a, b):
        for s, e, kind, obj in self.bookings():
            if a < e and s < b:
                name = obj["name"] if kind == "event" else P(obj["no"] + "航班", obj["no"] + "[便|びん]")
                return name
        return None

    # ── passing time ──
    def stays_here(self):
        return sorted((r for r in self.stays if r["city"] == self.city), key=lambda r: (not r["in"], r["in_day"]))

    def stays_at(self, i):
        return [r for r in self.stays_here() if r["hotel"] == i]

    def hotel(self, r):
        return self.maps[r["city"]]["hotels"][r["hotel"]]

    def covered(self, night):
        """Reservations in this city that include the given night."""
        return [r for r in self.stays_here() if r["in_day"] <= night < r["out"]]

    def advance(self, minutes, flying=False):
        target = self.now + minutes
        while self.now < target and not self.over:
            self.now += 5
            if self.tod == 0:
                self._pay_income()
                if not flying:
                    self._night_check(self.day - 1)
            if not flying and not self.over:
                if self.tod == 23 * 60:
                    tonight = self.covered(self.day)
                    if not tonight:
                        self.say("sys", P("快到半夜了，今晚还没有订酒店！",
                                          "もうすぐ[夜中|よなか]です。[今夜|こんや]のホテルがまだ[予約|よやく]されていません！"))
                    elif all(self.hotel(r)["pos"] != self.pos for r in tonight):
                        self.say("sys", P("半夜十二点以前请回酒店，不然要付夜间车费回去。",
                                          "[夜中|よなか]の[12時|じゅうにじ]までにホテルへ[戻|もど]ってください。[戻|もど]らないと、[深夜料金|しんやりょうきん]のタクシーで[帰|かえ]ることになります。"))
                if self.tod == HOTEL_OUT:
                    self._checkout_deadline()
            self._expire()
            if self.tod % 360 == 0 and not flying:
                self.fill_events()

    def _pay_income(self):
        total = 0
        for s in self.streams:
            total += self.rng.randint(s["lo"], s["hi"])
            s["left"] -= 1
        self.streams = [s for s in self.streams if s["left"] > 0]
        if total:
            self.money += total
            self.total_income += total
            self.say("sys", P("午夜结算：视频收入{m}。", "[深夜|しんや]の[精算|せいさん]：[動画|どうが]の[収入|しゅうにゅう]は{m}です。").f(m=money(total)))
            if self.money >= GOAL_MONEY and not self.won:
                self.won = True
                self.say("sys", P("恭喜！达到目标了！还可以继续玩。", "おめでとうございます！[目標|もくひょう][達成|たっせい]です！このまま[続|つづ]けて[遊|あそ]べます。"))

    def _night_check(self, night):
        tonight = self.covered(night)
        if not tonight:
            hotels = self.maps[self.city]["hotels"]
            i = min(range(len(hotels)), key=lambda k: hotels[k]["rate"])
            cost = int(hotels[i]["rate"] * 1.5)
            if self.money < cost:
                self.game_over(P("半夜了，可是钱不够住酒店。", "[夜中|よなか]になりましたが、ホテル[代|だい]が[足|た]りません。"))
                return
            self.money -= cost
            tonight = [{"city": self.city, "hotel": i, "in_day": night, "out": night + 1, "in": False}]
            self.stays += tonight
            self.say("hotel", P("您今晚没有订房，只好临时入住{n}，收费{m}。请在中午以前退房。",
                                "[今夜|こんや]のご[予約|よやく]がないので、{n}に[緊急|きんきゅう]で[宿泊|しゅくはく]となります。[料金|りょうきん]は{m}です。[正午|しょうご]までにチェックアウトしてください。")
                     .f(n=hotels[i]["name"], m=money(cost)))
        for r in tonight:
            if self.hotel(r)["pos"] == self.pos:
                r["in"] = True
                return
        self.night_return = True          # resolved once the current action ends

    def settle(self):
        """A night can only be spent at a hotel: go there if you are elsewhere."""
        if not self.night_return or self.over or self.dialog:
            return
        self.night_return = False
        tonight = self.covered(self.day - 1)
        if not tonight:
            return
        here = [r for r in tonight if self.hotel(r)["pos"] == self.pos]
        r = here[0] if here else min(tonight, key=lambda r: self.trip(self.hotel(r)["pos"])[0])
        r["in"] = True
        if here:
            return
        dest = self.hotel(r)["pos"]
        _, taxi, fare, walk, _ = self.trip(dest)
        by_taxi = self.money >= fare
        if by_taxi:
            self.money -= fare
        self.pos = dest
        self.say("driver" if by_taxi else "sys",
                 P("夜深了，送您回{n}。车费{m}。", "もう[夜遅|よるおそ]いので、{n}までお[送|おく]りします。[料金|りょうきん]は{m}です。").f(
                     n=self.hotel(r)["name"], m=money(fare))
                 if by_taxi else
                 P("没钱坐车，只好走回{n}。", "タクシー[代|だい]がないので、{n}まで[歩|ある]いて[帰|かえ]りました。").f(n=self.hotel(r)["name"]))
        self.advance(taxi if by_taxi else walk)

    def _checkout_deadline(self):
        for r in list(self.stays):
            if self.day < r["out"]:
                continue
            if not r["in"]:
                self.stays.remove(r)
                continue
            if r["city"] != self.city:
                continue
            f = self.departing_flight()
            if f and f["dep"] // 1440 == self.day and self.pos == self.maps[self.city]["airport"]:
                continue                  # leaving without checkout: fined at departure instead
            h = self.hotel(r)
            cost = int(h["rate"] * 1.2)
            if self.money < cost:
                self.game_over(P("过了退房时间，可是付不起续住费。", "チェックアウトの[時間|じかん]を[過|す]ぎましたが、[延泊料金|えんぱくりょうきん]が[払|はら]えません。"))
                return
            self.money -= cost
            r["out"] += 1
            self.say("hotel", P("您没有在中午以前退{n}的房，已经自动续住一晚，收费{m}。",
                                "[正午|しょうご]までに{n}をチェックアウトされなかったため、[自動|じどう]で[一泊|いっぱく][延長|えんちょう]しました。{m}いただきます。").f(n=h["name"], m=money(cost)))

    def _expire(self):
        for eid, e in list(self.events.items()):
            if e["booked"] and self.now > e["start"] + LATE_LIMIT:
                del self.events[eid]
                self.say("sys", P("您没赶上{n}，票钱{m}不退。", "{n}に[間|ま]に[合|あ]いませんでした。{m}は[戻|もど]りません。")
                         .f(n=e["name"], m=money(e["price"])))
        for f in list(self.my_flights):
            if self.now > f["dep"] - CHECKIN_CLOSE and not f.get("checked"):
                self.my_flights.remove(f)
                self.say("air", P("{no}航班的值机已经结束了，机票作废。", "{no}[便|びん]の[受付|うけつけ]は[終了|しゅうりょう]しました。チケットは[無効|むこう]です。").f(no=f["no"]))

    def wait(self, minutes):
        self.say("sys", P("等了{d}。", "{d}[待|ま]ちました。").f(d=duration_p(minutes)))
        self.advance(minutes)

    def wait_until(self, tod):
        delta = (tod - self.tod) % 1440
        if delta:
            self.wait(delta)

    # ── travel ──
    def trip(self, dest):
        km = (abs(dest[0] - self.pos[0]) + abs(dest[1] - self.pos[1])) * KM_PER_CELL
        rush = 7 * 60 <= self.tod < 9 * 60 or 17 * 60 <= self.tod < 19 * 60
        taxi = math.ceil((4 + km / (16 if rush else 28) * 60) / 5) * 5
        fare = 13 + max(0.0, km - 3) * 2.5
        if self.tod >= 23 * 60 or self.tod < 5 * 60:
            fare *= 1.2
        walk = math.ceil(km / 4.8 * 60 / 5) * 5
        return km, taxi, int(round(fare)), walk, rush

    def travel(self, dest):
        if tuple(dest) == tuple(self.pos):
            return
        km, taxi, fare, walk, rush = self.trip(dest)
        text = P("到那儿{k}公里。大概{t}能到，车费{m}。走路的话要{w}。",
                 "そこまで{k}キロです。タクシーなら{t}ぐらいで、[料金|りょうきん]は{m}です。[歩|ある]くと{w}かかります。").f(
            k=f"{km:.1f}", t=duration_p(taxi), m=money(fare), w=duration_p(walk))
        if rush:
            text += P("现在是高峰时间，路上很堵。", "[今|いま]はラッシュの[時間|じかん]なので、[道|みち]が[込|こ]んでいます。")
        self.say("driver", text)

        def go(mins, cost, done):
            def fn():
                if self.money < cost:
                    self.say("driver", P("您的钱不够啊。", "お[金|かね]が[足|た]りませんよ。"))
                    return
                self.money -= cost
                self.pos = tuple(dest)
                self.advance(mins)
                if not self.over:
                    self.say("sys", done.f(t=time_p(self.now, self.rng.randrange(3))))
            return fn

        self.ask([
            (P("好的，坐出租车。", "じゃ、タクシーでお[願|ねが]いします。"),
             go(taxi, fare, P("到了。现在是{t}。", "[着|つ]きました。[今|いま]は{t}です。"))),
            (P("我走路去。", "[歩|ある]いて[行|い]きます。"),
             go(walk, 0, P("走到了。现在是{t}。", "[歩|ある]いて[着|つ]きました。[今|いま]は{t}です。"))),
            self.cancel_option("driver"),
        ])

    # ── time quiz used by all staff ──
    def quiz_time(self, who, question, t, on_ok, with_day=True):
        """Ask the player to restate a time; wrong answers cost 5 minutes."""
        rng = self.rng
        style = rng.randrange(12)
        offsets = [0] + rng.sample([-60, 60, -30, 30, -15, 15, 720], 2)
        if with_day and rng.random() < 0.5:
            offsets[2] = rng.choice([1440, 2880])

        def phrase(x):
            return self.when_p(x, style) if with_day else time_p(x, style)

        def make(off):
            def fn():
                if off == 0:
                    on_ok()
                    return
                self.say(who, P("不对哦，请您再看一下时间。", "いいえ、[違|ちが]います。もう[一度|いちど][時間|じかん]をご[確認|かくにん]ください。"))
                self.advance(5)
                if not self.over:
                    self.quiz_time(who, question, t, on_ok, with_day)
            return (P("是", "") + phrase(t + off) + P("。", "です。"), fn)

        options = [make(o) for o in offsets]
        rng.shuffle(options)
        options.append(self.cancel_option(who))
        self.say(who, question)
        self.ask(options)

    # ── events ──
    def book_event(self, eid):
        e = self.events.get(eid)
        if not e or e["booked"]:
            return
        if e["mode"] == "walk" and self.pos != e["pos"]:
            self.say("staff", P("不好意思，这个只能到现场买票。", "[申|もう]し[訳|わけ]ありません。こちらは[会場|かいじょう]での[販売|はんばい]のみです。"))
            return
        if self.now > e["start"] + LATE_LIMIT:
            self.say("staff", P("已经停止售票了。", "[販売|はんばい]は[終了|しゅうりょう]しました。"))
            return
        self.say("me", P("你好，我想订{n}的票。", "すみません、{n}のチケットを[予約|よやく]したいんですが。").f(n=e["name"]))
        other = self.clash(e["start"], e["start"] + e["dur"])
        if other:
            self.say("staff", P("您那个时间已经安排了{n}，时间冲突了。", "そのお[時間|じかん]は{n}のご[予定|よてい]があり、[重|かさ]なっています。").f(n=other))
            return
        if self.money < e["price"]:
            self.say("staff", P("您的钱好像不够。", "お[金|かね]が[足|た]りないようです。"))
            return

        def ok():
            if eid not in self.events or self.now > e["start"] + LATE_LIMIT:
                self.say("staff", P("已经停止售票了。", "[販売|はんばい]は[終了|しゅうりょう]しました。"))
                return
            self.money -= e["price"]
            e["booked"] = True
            self.say("staff", P("订好了，一共{m}。请别迟到！", "[予約|よやく]できました。{m}です。[遅|おく]れないようにお[願|ねが]いします！").f(m=money(e["price"])))

        self.quiz_time("staff", P("好的。请确认一下，您订的场次几点开始？",
                                  "かしこまりました。[確認|かくにん]ですが、ご[希望|きぼう]の[回|かい]はいつ[始|はじ]まりますか。"), e["start"], ok)

    def attend(self, eid):
        e = self.events.get(eid)
        if not e or not e["booked"] or self.pos != e["pos"]:
            return
        if self.now < e["start"] - OPEN_BEFORE:
            self.say("staff", P("还没开始检票呢。请{t}以后再来。", "まだ[受付|うけつけ]の[前|まえ]です。{t}[以降|いこう]にお[越|こ]しください。")
                     .f(t=time_p(e["start"] - OPEN_BEFORE, self.rng.randrange(12))))
            return
        del self.events[eid]
        self.say("staff", P("欢迎光临！请进。", "いらっしゃいませ！どうぞお[入|はい]りください。"))
        self.advance(e["start"] + e["dur"] - self.now)
        lo, hi = INCOME[e["stars"]]
        self.streams.append({"name": e["name"], "lo": lo, "hi": hi, "left": INCOME_DAYS})
        self.say("sys", P("{n}拍摄完毕！从今晚起{d}天都有收入。", "{n}の[撮影|さつえい][完了|かんりょう]！[今夜|こんや]から{d}[日間|にちかん]、[収入|しゅうにゅう]があります。")
                 .f(n=e["name"], d=INCOME_DAYS))

    # ── hotels ──
    def book_hotel(self, i):
        h = self.maps[self.city]["hotels"][i]
        self.say("me", P("你好，我想订{n}的房间。", "{n}の[部屋|へや]を[予約|よやく]したいんですが。").f(n=h["name"]))
        today = self.day

        def pick_day(d):
            def fn():
                self._pick_nights(i, d)
            return (day_p(d, today, 0) + P("开始住。", "から[泊|と]まります。"), fn)

        self.say("hotel", P("请问您从哪天开始住？", "いつからのご[宿泊|しゅくはく]ですか。"))
        self.ask([pick_day(today + k) for k in range(4)] + [self.cancel_option("hotel")])

    def _pick_nights(self, i, start):
        h = self.maps[self.city]["hotels"][i]

        def choose(n):
            def fn():
                cost = h["rate"] * n
                if self.money < cost:
                    self.say("hotel", P("不好意思，您的钱不够付房费。", "[申|もう]し[訳|わけ]ありませんが、[宿泊料金|しゅくはくりょうきん]が[足|た]りません。"))
                    return
                out = start + n

                def ok():
                    if self.money < cost or self.day > start:
                        self.say("hotel", P("不好意思，现在订不了了。", "[申|もう]し[訳|わけ]ありませんが、ご[予約|よやく]できなくなりました。"))
                        return
                    self.money -= cost
                    others = [r for r in self.stays_here() if r["in_day"] < out and start < r["out"]]
                    self.stays.append({"city": self.city, "hotel": i, "in_day": start, "out": out, "in": False})
                    self.say("hotel", P("预订好了，一共{m}。入住那天下午两点以后请来办理手续。",
                                        "ご[予約|よやく]を[承|うけたまわ]りました。{m}です。[当日|とうじつ]は[午後|ごご][2時|にじ][以降|いこう]にチェックインしてください。").f(m=money(cost)))
                    if others:
                        self.say("hotel", P("请注意：同一个晚上您还订了别的房间。", "ご[注意|ちゅうい]ください。[同|おな]じ[夜|よる]に[別|べつ]のご[予約|よやく]もあります。"))
                    f = self.departing_flight()
                    if f and f["dep"] // 1440 != out:
                        self.say("hotel", P("请注意：退房日和您的航班不是同一天。", "ご[注意|ちゅうい]ください。チェックアウトの[日|ひ]とフライトの[日|ひ]が[違|ちが]います。"))

                self.quiz_time("hotel", P("好的，住{n}晚。那您最晚什么时候退房？",
                                          "{n}[泊|はく]ですね。では、チェックアウトはいつまでですか。").f(n=n),
                               out * 1440 + HOTEL_OUT, ok)
            return (P("住{n}晚。", "{n}[泊|はく]します。").f(n=n), fn)

        self.say("hotel", P("请问您住几晚？一晚{m}。", "[何泊|なんぱく]なさいますか。[一泊|いっぱく]{m}です。").f(m=money(h["rate"])))
        self.ask([choose(n) for n in (1, 2, 3, 4)] + [self.cancel_option("hotel")])

    def can_check_in(self, i):
        if self.pos != self.maps[self.city]["hotels"][i]["pos"]:
            return None
        return next((r for r in self.stays_at(i) if not r["in"] and r["in_day"] <= self.day < r["out"]), None)

    def checked_in(self, i):
        if self.pos != self.maps[self.city]["hotels"][i]["pos"]:
            return None
        return next((r for r in self.stays_at(i) if r["in"]), None)

    def check_in(self, i):
        r = self.can_check_in(i)
        if not r:
            return
        if self.day == r["in_day"] and self.tod < HOTEL_IN:
            self.say("hotel", P("现在还早，下午两点以后才能入住。", "まだ[早|はや]いです。チェックインは[午後|ごご][2時|にじ]からです。"))
            return
        r["in"] = True
        self.say("hotel", P("入住手续办好了，请好好休息。", "チェックインが[完了|かんりょう]しました。ごゆっくりどうぞ。"))
        self.advance(10)

    def check_out(self, i):
        r = self.checked_in(i)
        if not r:
            return
        self.stays.remove(r)
        self.say("hotel", P("退房手续办好了。欢迎下次光临！", "チェックアウトが[完了|かんりょう]しました。またのご[利用|りよう]をお[待|ま]ちしております。"))
        self.advance(10)

    def extend(self, i):
        stays = self.stays_at(i)
        if not stays:
            return
        r = stays[0]
        rate = self.hotel(r)["rate"]
        if self.money < rate:
            self.say("hotel", P("钱不够续住。", "[延泊|えんぱく]の[料金|りょうきん]が[足|た]りません。"))
            return
        self.money -= rate
        r["out"] += 1
        self.say("hotel", P("好的，续住一晚，收您{m}。现在退房日是{d}。", "[一泊|いっぱく][延長|えんちょう]で{m}です。チェックアウトは{d}になりました。")
                 .f(m=money(rate), d=date_p(r["out"])))

    def sleep(self):
        if not any(r["in"] and self.hotel(r)["pos"] == self.pos for r in self.stays_here()):
            return
        delta = (7 * 60 - self.tod) % 1440 or 1440
        self.say("sys", P("晚安……", "おやすみなさい……"))
        self.advance(delta)
        if not self.over:
            self.say("sys", P("早上好！现在是{t}。", "おはようございます！[今|いま]は{t}です。").f(t=time_p(self.now, 1)))

    def go_hotel(self):
        """Offer a ride to tonight's (or the next) reserved hotel."""
        stays = self.covered(self.day) or self.stays_here()
        if not stays:
            self.say("sys", P("您在这个城市还没订酒店。", "この[都市|とし]のホテルはまだ[予約|よやく]していません。"))
            return
        dest = min((self.hotel(r)["pos"] for r in stays), key=lambda p: self.trip(p)[0])
        if tuple(dest) == tuple(self.pos):
            self.say("sys", P("您已经在酒店了。", "もうホテルにいます。"))
        else:
            self.travel(dest)

    # ── flights ──
    def book_flight(self, f):
        if f in self.my_flights or f["src"] != self.city:
            return
        if self.now > f["dep"] - CHECKIN_CLOSE:
            self.say("air", P("这个航班已经停止售票了。", "この[便|びん]の[販売|はんばい]は[終了|しゅうりょう]しました。"))
            return
        counter = self.pos == self.maps[self.city]["airport"]
        price = f["price"] * 9 // 10 if counter else f["price"]
        self.say("me", P("我想订去{c}的{no}航班。", "{c}[行|い]きの{no}[便|びん]を[予約|よやく]したいです。").f(c=CITIES[f["dst"]], no=f["no"]))
        other = self.clash(f["dep"], f["arr"])
        if other:
            self.say("air", P("您那个时间已经安排了{n}，时间冲突了。", "そのお[時間|じかん]は{n}のご[予定|よてい]があり、[重|かさ]なっています。").f(n=other))
            return
        if any(x["src"] == self.city for x in self.my_flights):
            self.say("air", P("您已经订了一张离开这里的机票。", "ここを[出発|しゅっぱつ]する[航空券|こうくうけん]は、もうお[持|も]ちです。"))
            return
        if counter:
            self.say("air", P("在柜台买打九折。", "カウンターでのご[購入|こうにゅう]は[1割引|いちわりびき]です。"))
        dep_day = f["dep"] // 1440
        stays = self.stays_here()
        used = [x for x in stays if x["in_day"] <= dep_day]
        last = max(used, key=lambda x: x["out"]) if used else None
        extra = 0
        if last and dep_day > last["out"]:
            nights = dep_day - last["out"]
            extra = nights * self.hotel(last)["rate"]
            self.say("hotel", P("您的退房日比航班早。需要续住{n}晚，房费{m}。", "チェックアウトがフライトより[早|はや]いです。{n}[泊|はく]の[延泊|えんぱく]が[必要|ひつよう]で、{m}かかります。")
                     .f(n=nights, m=money(extra)))
        elif last and dep_day < last["out"]:
            self.say("hotel", P("您打算提前离开，房费不退。起飞以前别忘了退房。", "[早|はや]めのご[出発|しゅっぱつ]ですね。[返金|へんきん]はできません。[出発|しゅっぱつ]の[前|まえ]にチェックアウトをお[忘|わす]れなく。"))
        if any(x["in_day"] >= dep_day for x in stays):
            self.say("hotel", P("请注意：您还订了起飞以后的房间。", "ご[注意|ちゅうい]ください。[出発後|しゅっぱつご]のご[宿泊|しゅくはく][予約|よやく]もあります。"))
        if self.money < price + extra:
            self.say("air", P("您的钱不够。", "お[金|かね]が[足|た]りません。"))
            return

        def ok():
            if self.now > f["dep"] - CHECKIN_CLOSE:
                self.say("air", P("这个航班已经停止售票了。", "この[便|びん]の[販売|はんばい]は[終了|しゅうりょう]しました。"))
                return
            self.money -= price + extra
            if extra:
                last["out"] = dep_day
            self.my_flights.append(dict(f))
            self.say("air", P("出票了，一共{m}。请提前到机场！", "[発券|はっけん]しました。{m}です。お[早|はや]めに[空港|くうこう]へお[越|こ]しください！").f(m=money(price + extra)))

        self.quiz_time("air", P("请确认：您的航班什么时候起飞？", "ご[確認|かくにん]ください。[出発|しゅっぱつ]はいつですか。"), f["dep"], ok)

    def departing_flight(self):
        for f in self.my_flights:
            if f["src"] == self.city:
                return f
        return None

    def airport_checkin(self):
        f = self.departing_flight()
        if not f or self.pos != self.maps[self.city]["airport"]:
            return
        if self.now < f["dep"] - CHECKIN_OPEN:
            self.say("air", P("还没开始值机，请{t}以后再来。", "チェックインはまだです。{t}[以降|いこう]にお[越|こ]しください。")
                     .f(t=time_p(f["dep"] - CHECKIN_OPEN, self.rng.randrange(12))))
            return
        f["checked"] = True
        self.say("air", P("值机完成。登机口{g}号，起飞前一刻钟关闭。请先过安检。", "チェックイン[完了|かんりょう]です。[搭乗口|とうじょうぐち]は{g}[番|ばん]、[出発|しゅっぱつ]の[15分|じゅうごふん][前|まえ]に[締|し]め[切|き]ります。[保安検査|ほあんけんさ]へどうぞ。").f(g=f["gate"]))
        queue = self.rng.randrange(10, 41, 5)
        self.say("guard", P("今天人很多，排队要{d}。", "[本日|ほんじつ]は[混雑|こんざつ]していて、{d}[待|ま]ちです。").f(d=duration_p(queue)))
        self.advance(10 + queue)
        if not self.over:
            self._security(f, 0)

    def _security(self, f, step):
        if step == 0:
            yes, no, q = self.rng.choice([
                (P("带了，放在随身行李里。", "はい、[手荷物|てにもつ]に[入|い]れています。"), P("带了，放在托运行李里了。", "はい、[預|あず]ける[荷物|にもつ]に[入|い]れました。"),
                 P("您带充电宝了吗？放在哪儿了？", "モバイルバッテリーはお[持|も]ちですか。どこに[入|い]れましたか。")),
                (P("好的，我现在拿出来。", "はい、[今|いま][出|だ]します。"), P("不用拿出来吧，就放在包里。", "かばんに[入|い]れたままでいいですよね。"),
                 P("请把笔记本电脑拿出来。", "ノートパソコンを[出|だ]してください。")),
                (P("我现在喝掉。", "[今|いま]、[飲|の]んでしまいます。"), P("我带上飞机喝。", "[機内|きない]に[持|も]って[行|い]って[飲|の]みます。"),
                 P("这瓶水不能带进去。", "この[水|みず]は[持|も]ち[込|こ]めません。")),
            ])

            def right():
                self._security(f, 1)

            def wrong():
                self.say("guard", P("那可不行。请重新检查。", "それはできません。もう[一度|いちど][検査|けんさ]します。"))
                self.advance(10)
                if not self.over:
                    self._security(f, 0)

            options = [(yes, right), (no, wrong)]
            self.rng.shuffle(options)
            self.say("guard", q)
            self.ask(options)
        else:
            self._gate_quiz(f)

    def _gate_quiz(self, f):
        rng = self.rng
        right = f["dep"] - GATE_CLOSE
        style = rng.randrange(12)

        def make(off):
            def fn():
                if off == 0:
                    self._board(f)
                    return
                self.say("guard", P("时间记错了会误机的！请再看一下。", "[時間|じかん]を[間違|まちが]えると[乗|の]り[遅|おく]れますよ！もう[一度|いちど][確認|かくにん]してください。"))
                self.advance(10)
                if not self.over:
                    self._gate_quiz(f)
            return (time_p(right + off, style) + P("关闭。", "に[締|し]め[切|き]ります。"), fn)

        options = [make(o) for o in [0, 15, rng.choice([-15, -30, 30])]]
        rng.shuffle(options)
        self.say("guard", P("最后一个问题：您的登机口几点关闭？", "[最後|さいご]の[質問|しつもん]です。[搭乗口|とうじょうぐち]は[何時|なんじ]に[締|し]め[切|き]りますか。"))
        self.ask(options)

    def _board(self, f):
        if f not in self.my_flights:
            return
        if self.now > f["dep"] - GATE_CLOSE:
            self.my_flights.remove(f)
            self.say("air", P("很遗憾，登机口已经关闭了。机票作废。", "[残念|ざんねん]ですが、[搭乗口|とうじょうぐち]は[締|し]め[切|き]りました。チケットは[無効|むこう]です。"))
            return
        self.say("air", P("请登机，祝您旅途愉快！", "ご[搭乗|とうじょう]ください。よい[旅|たび]を！"))
        self.advance(f["dep"] - self.now)
        if self.over:
            return
        fine = 0
        for r in self.stays_here():
            if r["in_day"] > self.day:
                continue                  # a later booking stays valid
            if r["in"]:
                fine += int(self.hotel(r)["rate"] * 1.5)
            self.stays.remove(r)
        if fine:
            if self.money < fine:
                self.money = 0
                self.game_over(P("您没退房就走了，可是付不起罚款。", "チェックアウトせずに[出発|しゅっぱつ]しましたが、[違約金|いやくきん]が[払|はら]えません。"))
                return
            self.money -= fine
            self.say("hotel", P("您没退房就离开了，罚款{m}。", "チェックアウトせずに[出発|しゅっぱつ]されたので、[違約金|いやくきん]{m}をいただきます。").f(m=money(fine)))
        self.my_flights.remove(f)
        self.advance(f["arr"] - self.now, flying=True)
        self.city = f["dst"]
        self.pos = self.maps[self.city]["airport"]
        self.fill_events()
        self.say("sys", P("到达{c}了！当地时间{t}。别忘了订酒店。", "{c}に[到着|とうちゃく]しました！[時刻|じこく]は{t}です。ホテルの[予約|よやく]を[忘|わす]れずに。")
                 .f(c=CITIES[self.city], t=time_p(self.now, self.rng.randrange(12))))


# ───────────────────────── ruby text widgets ─────────────────────────
class Fonts:
    ruby_on = True

    def __init__(self, root):
        have = set(tkfont.families(root))

        def pick(*names):
            return next((n for n in names if n in have), "TkDefaultFont")

        fams = [pick("Noto Sans CJK SC", "Microsoft YaHei", "PingFang SC", "WenQuanYi Micro Hei"),
                pick("Noto Sans CJK JP", "Yu Gothic UI", "Meiryo", "Hiragino Sans", "MS Gothic")]
        self.sets = {}
        for i, fam in enumerate(fams):
            for name, size, rsize in (("n", 13, 8), ("s", 10, 7)):
                base = tkfont.Font(root, family=fam, size=size)
                ruby = tkfont.Font(root, family=fam, size=rsize)
                self.sets[i, name] = (base, ruby, base.metrics("linespace"), ruby.metrics("linespace"))


def plain_text(text, lang):
    """The sentence without readings, for copying."""
    return "".join(t for t, _ in tokenize(text, "zh" if lang == 0 else "ja"))


def bind_copy(widget, app, getter):
    for seq in ("<Button-3>", "<Button-2>"):
        widget.bind(seq, lambda e: app.copy(getter()))


def draw_text(canvas, fonts, lang, text, x, y, width, size="n", fill="#222",
              tags=(), max_lines=99, record=None):
    """Draw ruby text with wrapping. Returns (height, widest line)."""
    base, ruby, bh, rh = fonts.sets[lang, size]
    if not fonts.ruby_on:
        rh = 0
    line_h = bh + rh + 2
    cx, cy, widest, lines = 0, 0, 0, 1
    for tok, reading in tokenize(text, "zh" if lang == 0 else "ja"):
        if tok == "\n":
            if record is not None:
                record.append((x + cx, y + cy, x + cx, y + cy + line_h, "\n"))
            cx, cy, lines = 0, cy + line_h, lines + 1
            continue
        rd = reading if fonts.ruby_on else ""
        w = max(base.measure(tok), ruby.measure(rd) if rd else 0) + (2 if rd else 0)
        if cx and cx + w > width and tok not in "，。！？：；）」、…":
            cx, cy, lines = 0, cy + line_h, lines + 1
        if lines > max_lines:
            break
        if rd:
            canvas.create_text(x + cx + w / 2, y + cy, text=rd, font=ruby, anchor="n",
                               fill="#777" if fill == "#222" else fill, tags=tags)
        canvas.create_text(x + cx + w / 2, y + cy + rh, text=tok, font=base, anchor="n",
                           fill=fill, tags=tags)
        if record is not None:
            record.append((x + cx, y + cy, x + cx + w, y + cy + line_h, tok))
        cx += w
        widest = max(widest, cx)
    return cy + line_h, widest


class RubyButton(tk.Canvas):
    def __init__(self, master, app, text, command, bg="#e8eef7", size="s", active=False):
        super().__init__(master, highlightthickness=1, highlightbackground="#9aa9c0",
                         bg="#ffe082" if active else bg, cursor="hand2")
        h, w = draw_text(self, app.fonts, app.lang, text[app.lang], 6, 2, 420, size)
        self.configure(width=w + 11, height=h + 1)
        self.bind("<Button-1>", lambda e: command())
        bind_copy(self, app, lambda: plain_text(text[app.lang], app.lang))


class RubyView(tk.Frame):
    """Scrollable list of bilingual paragraphs; click one for the other language."""

    def __init__(self, master, app, height, width=200, size="n"):
        super().__init__(master, bd=1, relief="solid")
        self.app, self.size = app, size
        self.canvas = tk.Canvas(self, bg="white", height=height, width=width, highlightthickness=0)
        bar = tk.Scrollbar(self, command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.items, self.opened = [], set()
        self.to_end = False
        self.canvas.bind("<Configure>", lambda e: self.render())
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.canvas.bind(seq, self.wheel)
        self.toks, self.paras = [], []
        self.anchor, self.press, self.dragging = 0, (0, 0), False
        self.canvas.configure(cursor="xterm")
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        for seq in ("<Button-3>", "<Button-2>"):
            self.canvas.bind(seq, self.on_right)

    def wheel(self, e):
        up = e.num == 4 or getattr(e, "delta", 0) > 0
        if self.canvas.yview() != (0.0, 1.0):
            self.canvas.yview_scroll(-2 if up else 2, "units")

    def show(self, items, to_end=False, reset=False):
        """items: list of (key, P, color, on_click or None, translatable)"""
        if reset:
            self.opened.clear()
            self.canvas.yview_moveto(0)
        self.items, self.to_end = items, to_end
        self.render()

    def render(self):
        c = self.canvas
        c.delete("all")
        self.toks, self.paras, block = [], [], 0
        width = max(c.winfo_width(), int(c.cget("width")))
        y = 4
        for n, (key, text, color, click) in enumerate(self.items):
            lang = self.app.lang
            parts = [(lang, 6, width - 14, self.size, color)]
            if key in self.opened:
                parts.append((1 - lang, 20, width - 28, "s", "#2e7d32"))
            top = y
            for lg, x, w, size, fill in parts:
                rec = []
                h, _ = draw_text(c, self.app.fonts, lg, text[lg], x, y, w, size, fill, record=rec)
                self.toks += [r + (block,) for r in rec]
                block += 1
                y += h
            self.paras.append((top, y, key, click, block - len(parts), plain_text(text[lang], lang)))
            y += 5
        c.configure(scrollregion=(0, 0, width, max(y, c.winfo_height())))
        if self.to_end:
            c.yview_moveto(1.0)

    # ── mouse: drag selects, plain click acts, right-click copies ──
    def point(self, e):
        return self.canvas.canvasx(e.x), self.canvas.canvasy(e.y)

    def index_at(self, x, y):
        def dist(i):
            x0, y0, x1, y1 = self.toks[i][:4]
            return (max(y0 - y, 0, y - y1 + 1), max(x0 - x, 0, x - x1 + 1))
        return min(range(len(self.toks)), key=dist) if self.toks else None

    def on_press(self, e):
        self.press, self.dragging = (e.x, e.y), False
        self.anchor = self.index_at(*self.point(e))
        self.canvas.delete("sel")

    def on_drag(self, e):
        if abs(e.x - self.press[0]) + abs(e.y - self.press[1]) > 4:
            self.dragging = True
        if not self.dragging or self.anchor is None:
            return
        if e.y < 0 or e.y > self.canvas.winfo_height():
            self.canvas.yview_scroll(-1 if e.y < 0 else 1, "units")
        end = self.index_at(*self.point(e))
        self.select_range(*sorted((self.anchor, end)))

    def select_range(self, a, b):
        c = self.canvas
        c.delete("sel")
        out, block = [], self.toks[a][5]
        for x0, y0, x1, y1, tok, blk in self.toks[a:b + 1]:
            if blk != block:
                out.append("\n")
                block = blk
            out.append(tok)
            if x1 > x0:
                c.create_rectangle(x0, y0, x1, y1 - 2, fill="#b3d4ff", outline="", tags="sel")
        c.tag_lower("sel")
        self.app.selection = "".join(out)

    def on_release(self, e):
        if self.dragging:
            self.app.copy(self.app.selection)
            return
        x, y = self.point(e)
        for top, bottom, key, fn, _, _ in self.paras:
            if top - 2 <= y <= bottom + 2:
                self.clicked(key, fn)
                return

    def on_right(self, e):
        x, y = self.point(e)
        for top, bottom, key, fn, first, text in self.paras:
            if top - 2 <= y <= bottom + 2:
                i = self.index_at(x, y)
                if i is not None and self.toks[i][5] != first:      # the translation line
                    blk = self.toks[i][5]
                    text = "".join(t[4] for t in self.toks if t[5] == blk)
                self.app.copy(text)
                return

    def clicked(self, key, fn):
        if fn:
            fn()
        else:
            self.opened ^= {key}
            self.to_end = False
            self.render()


# ───────────────────────── main window ─────────────────────────
class App:
    CELL = 9
    HOUR_H = 22
    DAY_W = 92
    LIST_H = 250
    CHAT_H = 190

    def __init__(self, root):
        self.root = root
        self.lang = 0
        self.fonts = Fonts(root)
        root.title("订票旅行家 / 予約トラベラー")
        self.selection, self.toast = "", None
        root.bind_all("<Control-c>", self.copy_key)
        root.bind_all("<Command-c>" if root.tk.call("tk", "windowingsystem") == "aqua" else "<Control-C>", self.copy_key)
        if root.winfo_screenheight() < 900:          # small laptop screens
            self.CELL, self.HOUR_H, self.LIST_H, self.CHAT_H = 7, 16, 150, 130
            root.geometry("1340x730")
        else:
            root.geometry("1420x900")
        self.new_game()

    def new_game(self):
        self.game = Game()
        self.tab = "events"
        self.selected = None          # ("event", id) / ("hotel", i) / ("flight", f) / ("airport",) / ("cell", xy)
        self.view_day = 0
        self.flight_day = 0
        self.wait_h, self.wait_m = "12", "00"
        self.build()

    # ── clipboard ──
    def copy(self, text):
        if not text:
            return
        self.selection = text
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        if self.toast and self.toast.winfo_exists():
            self.toast.destroy()
        self.toast = tk.Frame(self.root, bg="#333")
        msg = P("已复制", "コピーしました")
        c = tk.Canvas(self.toast, bg="#333", highlightthickness=0)
        h, w = draw_text(c, self.fonts, self.lang, msg[self.lang], 8, 2, 400, "s", "white")
        c.configure(width=w + 16, height=h + 2)
        c.pack()
        self.toast.place(relx=0.5, y=4, anchor="n")
        self.root.after(1200, self.toast.destroy)

    def copy_key(self, e):
        if not isinstance(e.widget, (tk.Spinbox, tk.Entry)):
            self.copy(self.selection)

    # ── layout ──
    def build(self):
        for w in self.root.winfo_children():
            w.destroy()
        self.top = tk.Frame(self.root)
        self.top.pack(fill="x", padx=6, pady=2)
        bottom = tk.Frame(self.root)
        bottom.pack(side="bottom", fill="x", padx=6, pady=4)
        main = tk.Frame(self.root)
        main.pack(fill="both", expand=True, padx=6)

        left = tk.Frame(main)
        left.pack(side="left", anchor="n")
        side = self.CELL * MAP_SIZE
        self.map = tk.Canvas(left, width=side, height=side, bg="#f4f1e8", highlightthickness=1)
        self.map.pack()
        self.map.bind("<Button-1>", self.map_click)
        self.map.bind("<Motion>", self.map_hover)
        self.waitbar = tk.Frame(left)
        self.waitbar.pack(fill="x", pady=2)

        right = tk.Frame(main)
        right.pack(side="right", anchor="n")
        self.schednav = tk.Frame(right)
        self.schednav.pack(fill="x")
        self.sched = tk.Canvas(right, width=40 + 4 * self.DAY_W, height=34 + 24 * self.HOUR_H,
                               bg="white", highlightthickness=1)
        self.sched.pack()

        mid = tk.Frame(main)
        mid.pack(side="left", fill="both", expand=True, padx=6)
        self.tabs = tk.Frame(mid)
        self.tabs.pack(fill="x")
        self.listview = RubyView(mid, self, height=self.LIST_H, size="s")
        self.listview.pack(fill="both", expand=True)
        self.detail = RubyView(mid, self, height=self.LIST_H - 20)
        self.detail.pack(fill="x", pady=3)
        self.actions = tk.Frame(mid)
        self.actions.pack(fill="x")

        self.chat = RubyView(bottom, self, height=self.CHAT_H)
        self.chat.pack(side="left", fill="both", expand=True)
        self.replies = tk.Frame(bottom, width=470, height=self.CHAT_H + 4)
        self.replies.pack(side="right", fill="y", padx=(6, 0))
        self.replies.pack_propagate(False)
        self.refresh(reset=True)

    def button(self, parent, text, cmd, **kw):
        side = kw.pop("side", "left")
        b = RubyButton(parent, self, text, cmd, **kw)
        b.pack(side=side, padx=2, pady=1, anchor="w")
        return b

    # ── actions ──
    def do(self, fn, *args):
        """Run a game action unless a conversation is waiting for a reply."""
        if self.game.over or self.game.dialog:
            return
        fn(*args)
        self.game.settle()
        self.view_day = self.game.day
        self.refresh()

    def reply(self, i):
        self.game.answer(i)
        self.game.settle()
        self.view_day = self.game.day
        self.refresh()

    def select(self, sel):
        self.selected = sel
        self.refresh(reset=True)

    def set_tab(self, tab):
        self.tab = tab
        self.listview.canvas.yview_moveto(0)
        self.refresh()

    def toggle_lang(self):
        self.lang = 1 - self.lang
        self.refresh()

    def toggle_ruby(self):
        self.fonts.ruby_on = not self.fonts.ruby_on
        self.refresh()

    def shift_view(self, d):
        self.view_day = max(0, self.view_day + d)
        self.draw_schedule()

    def shift_flight_day(self, d):
        self.flight_day = min(5, max(0, self.flight_day + d))
        self.refresh()

    # ── drawing ──
    def refresh(self, reset=False):
        self.draw_top()
        self.draw_map()
        self.draw_waitbar()
        self.draw_tabs()
        self.draw_list()
        self.draw_detail(reset)
        self.draw_schedule()
        self.draw_chat()
        self.draw_replies()

    def clear(self, frame):
        for w in frame.winfo_children():
            w.destroy()

    def label(self, parent, text, size="n", bg=None, side="left"):
        bg = bg or parent.cget("bg")
        c = tk.Canvas(parent, bg=bg, highlightthickness=0)
        h, w = draw_text(c, self.fonts, self.lang, text[self.lang], 2, 1, 1200, size)
        c.configure(width=w + 6, height=h + 2)
        c.pack(side=side, padx=4)
        bind_copy(c, self, lambda: plain_text(text[self.lang], self.lang))
        return c

    def draw_top(self):
        g = self.game
        self.clear(self.top)
        clock = f"{g.tod // 60:02d}:{g.tod % 60:02d}"
        self.label(self.top, date_p(g.day) + P("　", "　") + week_p(g.day) + P("　" + clock, "　" + clock))
        self.label(self.top, P("城市：", "[都市|とし]：") + CITIES[g.city])
        self.label(self.top, P("钱：", "お[金|かね]：") + money(g.money))
        self.label(self.top, P("收入中：{n}个", "[収入源|しゅうにゅうげん]：{n}[件|けん]").f(n=len(g.streams)))
        self.button(self.top, P("重新开始", "[最初|さいしょ]から"), self.new_game, side="right")
        self.button(self.top, P("拼音开关", "ふりがな[切替|きりかえ]"), self.toggle_ruby, side="right")
        self.button(self.top, P("日语", "[中国語|ちゅうごくご]") , self.toggle_lang, side="right", bg="#ffd7d7")

    def places(self):
        g, m = self.game, self.game.maps[self.game.city]
        yield ("airport",), m["airport"], "#263238", P("机", "[空|そら]")
        for i, h in enumerate(m["hotels"]):
            yield ("hotel", i), h["pos"], "#c62828", P("宿", "[宿|やど]")
        for e in g.events.values():
            if e["city"] == g.city:
                k = KINDS[e["kind"]]
                yield ("event", e["id"]), e["pos"], k[3], k[0]

    def draw_map(self):
        c, s, g = self.map, self.CELL, self.game
        c.delete("all")
        for i in range(0, MAP_SIZE + 1, 5):
            c.create_line(i * s, 0, i * s, MAP_SIZE * s, fill="#ddd6c4")
            c.create_line(0, i * s, MAP_SIZE * s, i * s, fill="#ddd6c4")
        for sel, (x, y), color, mark in self.places():
            cx, cy = x * s + s / 2, y * s + s / 2
            booked = (sel[0] == "event" and g.events[sel[1]]["booked"]) or (sel[0] == "hotel" and g.stays_at(sel[1]))
            if sel == self.selected:
                c.create_oval(cx - 15, cy - 15, cx + 15, cy + 15, outline="#ff6f00", width=3)
            c.create_oval(cx - 10, cy - 10, cx + 10, cy + 10, fill=color,
                          outline="#ffd600" if booked else "white", width=3 if booked else 1)
            zh_or_ja = RUBY_RE.sub(r"\1", mark[self.lang])
            c.create_text(cx, cy, text=zh_or_ja, fill="white", font=self.fonts.sets[self.lang, "s"][0])
        if self.selected and self.selected[0] == "cell":
            x, y = self.selected[1]
            c.create_rectangle(x * s - 2, y * s - 2, x * s + s + 2, y * s + s + 2, outline="#ff6f00", width=2)
        px, py = g.pos[0] * s + s / 2, g.pos[1] * s + s / 2
        c.create_oval(px - 13, py - 13, px + 13, py + 13, outline="#00c853", width=3)
        c.create_polygon(px, py - 12, px - 6, py - 22, px + 6, py - 22, fill="#00c853")

    def map_hover(self, ev):
        """Name of the place under the pointer."""
        self.map.delete("tip")
        sel = self.place_at(ev.x, ev.y)
        if not sel:
            return
        g = self.game
        if sel[0] == "hotel":
            name = g.maps[g.city]["hotels"][sel[1]]["name"]
        elif sel[0] == "event":
            name = g.events[sel[1]]["name"]
        else:
            name = P("机场", "[空港|くうこう]")
        side = self.CELL * MAP_SIZE
        rec = []
        h, w = draw_text(self.map, self.fonts, self.lang, name[self.lang], 0, 0, side, "s", tags=("tip",), record=rec)
        x = min(max(ev.x - w / 2, 4), side - w - 4)
        y = ev.y - h - 16 if ev.y > h + 20 else ev.y + 18
        self.map.move("tip", x, y)
        back = self.map.create_rectangle(x - 3, y - 1, x + w + 3, y + h, fill="#fffde7", outline="#999", tags="tip")
        self.map.tag_lower(back, self.map.find_withtag("tip")[0])

    def place_at(self, x, y):
        s = self.CELL
        best = None
        for sel, (px, py), _, _ in self.places():
            d = math.hypot(x - (px * s + s / 2), y - (py * s + s / 2))
            if d <= 13 and (best is None or d < best[0]):
                best = (d, sel)
        return best[1] if best else None

    def map_click(self, ev):
        s = self.CELL
        cell = (min(MAP_SIZE - 1, max(0, ev.x // s)), min(MAP_SIZE - 1, max(0, ev.y // s)))
        self.select(self.place_at(ev.x, ev.y) or ("cell", cell))

    def draw_waitbar(self):
        self.clear(self.waitbar)
        row1, row2 = tk.Frame(self.waitbar), tk.Frame(self.waitbar)
        row1.pack(fill="x")
        row2.pack(fill="x")
        for mins in (5, 15, 60, 180):
            self.button(row1, P("等", "") + duration_p(mins) + P("", "[待|ま]つ"),
                        lambda m=mins: self.do(self.game.wait, m))
        self.label(row2, P("等到", "[指定|してい]の[時刻|じこく]："), "s")
        hv, mv = tk.StringVar(value=self.wait_h), tk.StringVar(value=self.wait_m)
        hv.trace_add("write", lambda *a: setattr(self, "wait_h", hv.get()))
        mv.trace_add("write", lambda *a: setattr(self, "wait_m", mv.get()))
        tk.Spinbox(row2, values=[f"{i:02d}" for i in range(24)], width=3, textvariable=hv).pack(side="left")
        hv.set(self.wait_h)
        tk.Label(row2, text=":").pack(side="left")
        tk.Spinbox(row2, values=[f"{i:02d}" for i in range(0, 60, 5)], width=3, textvariable=mv).pack(side="left")
        mv.set(self.wait_m)

        def until():
            try:
                t = int(hv.get()) * 60 + int(mv.get()) // 5 * 5
            except ValueError:
                return
            self.do(self.game.wait_until, t)

        self.button(row2, P("开始等", "[待|ま]つ"), until)
        self.button(row2, P("回酒店", "ホテルへ[帰|かえ]る"), lambda: self.do(self.game.go_hotel), bg="#ffe0e0")

    def draw_tabs(self):
        self.clear(self.tabs)
        for key, text in (("events", P("活动", "イベント")), ("hotels", P("酒店", "ホテル")),
                          ("flights", P("航班", "フライト")), ("mine", P("我的预订", "[予約|よやく][一覧|いちらん]")),
                          ("income", P("收入", "[収入|しゅうにゅう]"))):
            self.button(self.tabs, text, lambda k=key: self.set_tab(k), active=self.tab == key)
        if self.tab == "flights":
            self.button(self.tabs, P("前一天", "[前|まえ]の[日|ひ]"), lambda: self.shift_flight_day(-1))
            self.button(self.tabs, P("后一天", "[次|つぎ]の[日|ひ]"), lambda: self.shift_flight_day(1))

    def draw_list(self):
        g, items = self.game, []

        def add(sel, text, color="#222"):
            key = f"{sel}"
            if sel == self.selected:
                color = "#e65100"
            items.append((key, text, color, lambda s=sel: self.select(s)))

        if self.tab == "events":
            for e in sorted(g.events.values(), key=lambda e: e["start"]):
                if e["city"] != g.city:
                    continue
                mark = P("★", "★") if e["booked"] else P("・", "・")
                way = P("（现场）", "（[窓口|まどぐち]）") if e["mode"] == "walk" else P("（电话）", "（[電話|でんわ]）")
                add(("event", e["id"]), mark + e["name"] + way)
        elif self.tab == "hotels":
            for i, h in enumerate(g.maps[g.city]["hotels"]):
                add(("hotel", i), h["name"] + P("　一晚", "　[一泊|いっぱく]") + money(h["rate"]))
        elif self.tab == "flights":
            d = g.day + self.flight_day
            items.append(("hd", date_p(d) + P("的航班", "のフライト"), "#555", lambda: None))
            add(("airport",), P("机场（地图）", "[空港|くうこう]（[地図|ちず]）"))
            for f in g.flights_on(g.city, d):
                if f["dep"] - CHECKIN_CLOSE >= g.now:
                    add(("flight", f), P(f"{f['no']}　去", f"{f['no']}　") + CITIES[f["dst"]] + P("　", "[行|い]き　") + money(f["price"]))
        elif self.tab == "mine":
            for start, _, kind, obj in g.bookings():
                if kind == "event":
                    add(("event", obj["id"]), obj["name"])
                else:
                    add(("myflight", obj), P(obj["no"] + "航班去", obj["no"] + "[便|びん]　") + CITIES[obj["dst"]] + P("", "[行|い]き"))
            for n, r in enumerate(g.stays_here()):
                text = g.hotel(r)["name"] + P("　{a}到{b}", "　{a}から{b}まで").f(a=date_p(r["in_day"]), b=date_p(r["out"]))
                items.append((f"stay{n}", text, "#c62828", lambda i=r["hotel"]: self.select(("hotel", i))))
        else:
            items.append(("tot", P("累计收入：", "[累計収入|るいけいしゅうにゅう]：") + money(g.total_income), "#222", None))
            for n, s in enumerate(g.streams):
                items.append((f"s{n}", s["name"] + P("　还剩{d}天", "　あと{d}[日|にち]").f(d=s["left"]), "#222", None))
        if not items:
            items.append(("none", P("什么都没有。", "[何|なに]もありません。"), "#888", None))
        self.listview.show(items)

    def draw_detail(self, reset=False):
        g, sel = self.game, self.selected
        self.clear(self.actions)
        text, buttons = P("请在地图或列表上选一个地方。点句子可以看日语。", "[地図|ちず]か[一覧|いちらん]から[場所|ばしょ]を[選|えら]んでください。[文|ぶん]を[押|お]すと[中国語|ちゅうごくご]が[出|で]ます。"), []
        city = g.maps[g.city]
        dest = None
        go = P("去那里", "そこへ[行|い]く")
        kind = sel[0] if sel else None
        if kind == "event":
            e = g.events.get(sel[1])
            if not e or e["city"] != g.city:
                self.selected, kind = None, None
            else:
                dest, text = e["pos"], g.event_info(e)
                if e["booked"]:
                    if g.pos == e["pos"]:
                        buttons.append((P("入场", "[入場|にゅうじょう]する"), lambda: self.do(g.attend, e["id"])))
                elif e["mode"] == "phone" or g.pos == e["pos"]:
                    buttons.append((P("订票", "[予約|よやく]する"), lambda: self.do(g.book_event, e["id"])))
        elif kind == "hotel":
            i = sel[1]
            dest, text = city["hotels"][i]["pos"], g.hotel_info(i)
            buttons.append((P("订房间", "[部屋|へや]を[予約|よやく]する"), lambda: self.do(g.book_hotel, i)))
            if g.can_check_in(i):
                buttons.append((P("办理入住", "チェックイン"), lambda: self.do(g.check_in, i)))
            if g.checked_in(i):
                buttons.append((P("退房", "チェックアウト"), lambda: self.do(g.check_out, i)))
                buttons.append((P("睡到早上七点", "[朝|あさ][7時|しちじ]まで[寝|ね]る"), lambda: self.do(g.sleep)))
            if g.stays_at(i):
                buttons.append((P("续住一晚", "[延泊|えんぱく]する"), lambda: self.do(g.extend, i)))
        elif kind in ("flight", "myflight", "airport"):
            dest = city["airport"]
            if kind == "airport":
                text = P("这里是机场。坐飞机是离开城市的唯一办法。", "ここは[空港|くうこう]です。[飛行機|ひこうき]は[都市|とし]を[出|で]る[唯一|ゆいいつ]の[方法|ほうほう]です。")
                buttons.append((P("看航班", "フライトを[見|み]る"), lambda: self.set_tab("flights")))
            else:
                f = sel[1]
                if f["src"] != g.city:
                    self.selected = None
                    dest = None
                else:
                    text = g.flight_info(f)
                    if not any(x["id"] == f["id"] for x in g.my_flights):
                        buttons.append((P("订机票", "[航空券|こうくうけん]を[予約|よやく]する"), lambda: self.do(g.book_flight, f)))
            if g.pos == city["airport"] and g.departing_flight():
                buttons.append((P("办理值机", "チェックインする"), lambda: self.do(g.airport_checkin)))
        elif kind == "cell":
            dest = sel[1]
            text = P("一条普通的街道。", "ふつうの[道|みち]です。")
        if dest and tuple(dest) != tuple(g.pos):
            buttons.insert(0, (go, lambda d=dest: self.do(g.travel, d)))
        elif dest and kind != "cell":
            text += P("\n（您现在在这里。）", "\n（[今|いま]、ここにいます。）")
        self.detail.show([("info", text, "#222", None)], reset=reset)
        for label, cmd in buttons:
            self.button(self.actions, label, cmd, size="n", bg="#d7f0d8")

    def draw_schedule(self):
        g, c = self.game, self.sched
        self.clear(self.schednav)
        self.label(self.schednav, P("日程表", "スケジュール"))
        self.button(self.schednav, P("往后", "[次|つぎ]へ"), lambda: self.shift_view(1), side="right")
        self.button(self.schednav, P("今天", "[今日|きょう]"), lambda: self.shift_view(g.day - self.view_day), side="right")
        self.button(self.schednav, P("往前", "[前|まえ]へ"), lambda: self.shift_view(-1), side="right")
        c.delete("all")
        x0, y0, hh, dw = 40, 34, self.HOUR_H, self.DAY_W
        for h in range(25):
            y = y0 + h * hh
            c.create_line(x0, y, x0 + 4 * dw, y, fill="#e0e0e0")
            if h < 24:
                c.create_text(x0 - 4, y, text=f"{h:02d}:00", anchor="ne", font=("TkDefaultFont", 7))
        items = g.bookings()
        for col in range(4):
            d = self.view_day + col
            x = x0 + col * dw
            c.create_line(x, 0, x, y0 + 24 * hh, fill="#bbb")
            for k, r in enumerate(g.stays_here()):
                if not r["in_day"] <= d <= r["out"]:
                    continue
                top = HOTEL_IN if d == r["in_day"] else 0
                end = HOTEL_OUT if d == r["out"] else 1440
                left = x + 1 + (k % 3) * 3
                tag = f"h{k}"
                c.create_rectangle(left, y0 + top * hh / 60, left + (8 if k == 0 else 3), y0 + end * hh / 60,
                                   fill=("#ef9a9a", "#ce93d8", "#90caf9")[k % 3], outline="", tags=(tag,))
                c.tag_bind(tag, "<Button-1>", lambda ev, i=r["hotel"]: self.select(("hotel", i)))
            draw_text(c, self.fonts, self.lang, date_p(d)[self.lang], x + 8, 3, dw, "s",
                      "#d32f2f" if d == g.day else "#222")
            lo, hi = d * 1440, (d + 1) * 1440
            for start, end, kind, obj in items:
                if end <= lo or start >= hi:
                    continue
                ya = y0 + (max(start, lo) - lo) * hh / 60
                yb = y0 + (min(end, hi) - lo) * hh / 60
                tag = f"b{kind}{obj['id']}"
                color = KINDS[obj["kind"]][3] if kind == "event" else "#37474f"
                c.create_rectangle(x + 10, ya, x + dw - 2, yb, fill="#fff8e1", outline=color, width=2, tags=(tag,))
                name = KINDS[obj["kind"]][1] if kind == "event" else P(obj["no"], obj["no"])
                if yb - ya >= 24:
                    draw_text(c, self.fonts, self.lang, name[self.lang], x + 13, ya + 1, dw - 17, "s",
                              tags=(tag,), max_lines=1)
                sel = ("event", obj["id"]) if kind == "event" else ("myflight", obj)
                c.tag_bind(tag, "<Button-1>", lambda ev, s=sel: self.select(s))
        if 0 <= g.day - self.view_day < 4:
            x = x0 + (g.day - self.view_day) * dw
            y = y0 + g.tod * hh / 60
            c.create_line(x, y, x + dw, y, fill="red", width=2)

    def draw_chat(self):
        items = []
        for n, (who, text) in enumerate(self.game.log[-60:], max(0, len(self.game.log) - 60)):
            color = {"me": "#1565c0", "sys": "#6a1b9a"}.get(who, "#222")
            items.append((f"m{n}", WHO[who] + P("：", "：") + text, color, None))
        self.chat.show(items, to_end=True)

    def draw_replies(self):
        self.clear(self.replies)
        g = self.game
        if g.over:
            self.label(self.replies, P("游戏结束", "ゲーム[終了|しゅうりょう]"), side="top")
            self.button(self.replies, P("再玩一次", "もう[一度|いちど][遊|あそ]ぶ"), self.new_game, side="top")
        elif g.dialog:
            x = y = row_h = 0                    # wrap replies side by side
            for i, (label, _) in enumerate(g.dialog):
                btn = RubyButton(self.replies, self, label, lambda i=i: self.reply(i), bg="#e3f2fd")
                w, h = btn.winfo_reqwidth() + 4, btn.winfo_reqheight() + 2
                if x and x + w > 470:
                    x, y, row_h = 0, y + row_h, 0
                btn.place(x=x, y=y)
                x, row_h = x + w, max(row_h, h)
        else:
            self.label(self.replies, P("（现在没有人在问你。）", "（[今|いま]は[返事|へんじ]がいりません。）"), "s", side="top")


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()