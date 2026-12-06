#!/usr/bin/env python3
"""The World Chronicle - Saturday 5 December 2026.

Pure Python (standard library only). Draws a 1024x1024 broadsheet summing
up Saturday 5 December 2026 world news in one image and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default ./output/entry.png).

Run: python3 -P -s main.py
No network, no randomness, no clock: three runs write identical bytes.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
INK = (24, 28, 36)
NAVY = (16, 32, 64)
NAVY2 = (24, 46, 88)
RED = (178, 44, 32)
GOLD = (201, 162, 39)
BLUE = (52, 101, 164)
TEAL = (42, 120, 110)
GREEN = (74, 124, 60)
ORANGE = (198, 110, 30)
PURPLE = (122, 90, 140)
GREY = (96, 96, 96)
CREAM = (247, 242, 231)
SKY = (168, 205, 226)
SKY2 = (196, 222, 236)
SEA = (110, 165, 200)
SEA2 = (80, 140, 180)
SAND = (226, 214, 186)
SAND2 = (210, 196, 164)
TAN = (188, 158, 110)
WHITE = (255, 255, 255)
DARK = (30, 34, 44)
MIDGREY = (120, 120, 118)
LIGHTGREY = (200, 198, 190)

REGION_COLORS = {
    "Americas": RED,
    "Europe": BLUE,
    "Middle East": ORANGE,
    "Asia-Pacific": PURPLE,
    "Africa": GREEN,
    "Oceania": TEAL,
    "World": GREY,
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.buf), 3):
            self.buf[i] = r
            self.buf[i + 1] = g
            self.buf[i + 2] = b

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = c[0]
            self.buf[i + 1] = c[1]
            self.buf[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i] = c[0]
                self.buf[i + 1] = c[1]
                self.buf[i + 2] = c[2]

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def outline(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c):
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for i in range(steps + 1):
            x = x0 + dx * i // steps
            y = y0 + dy * i // steps
            self.px(x, y, c)

    def circle(self, cx, cy, r, c, fill=True):
        if fill:
            for yy in range(cy - r, cy + r + 1):
                for xx in range(cx - r, cx + r + 1):
                    if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                        self.px(xx, yy, c)
        else:
            for a in range(360):
                import math
                x = cx + int(r * math.cos(a * 3.14159265 / 180))
                y = cy + int(r * math.sin(a * 3.14159265 / 180))
                self.px(x, y, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon (list of (x, y))."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        ymin, ymax = min(ys), max(ys)
        n = len(pts)
        for y in range(ymin, ymax + 1):
            xs = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) // (y1 - y0)
                    xs.append(x)
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(xs[k], xs[k + 1] + 1):
                    self.px(x, y, c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        self.poly([(x0, y0), (x1, y1), (x2, y2)], c)


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * stride:(y + 1) * stride]
    data = zlib.compress(bytes(raw), 9)

    def chunk(typ, payload):
        out = struct.pack(">I", len(payload)) + typ + payload
        out += struct.pack(">I", zlib.crc32(typ + payload) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", data)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '#' = ink, '.' = empty.
FONT = {
"A": ("01110","10001","10001","11111","10001","10001","10001"),
"B": ("11110","10001","10001","11110","10001","10001","11110"),
"C": ("01110","10001","10000","10000","10000","10001","01110"),
"D": ("11110","10001","10001","10001","10001","10001","11110"),
"E": ("11111","10000","10000","11110","10000","10000","11111"),
"F": ("11111","10000","10000","11110","10000","10000","10000"),
"G": ("01110","10001","10000","10111","10001","10001","01111"),
"H": ("10001","10001","10001","11111","10001","10001","10001"),
"I": ("01110","00100","00100","00100","00100","00100","01110"),
"J": ("00111","00010","00010","00010","00010","10010","01100"),
"K": ("10001","10010","10100","11000","10100","10010","10001"),
"L": ("10000","10000","10000","10000","10000","10000","11111"),
"M": ("10001","11011","10101","10101","10001","10001","10001"),
"N": ("10001","11001","10101","10011","10001","10001","10001"),
"O": ("01110","10001","10001","10001","10001","10001","01110"),
"P": ("11110","10001","10001","11110","10000","10000","10000"),
"Q": ("01110","10001","10001","10001","10101","10010","01101"),
"R": ("11110","10001","10001","11110","10100","10010","10001"),
"S": ("01111","10000","10000","01110","00001","00001","11110"),
"T": ("11111","00100","00100","00100","00100","00100","00100"),
"U": ("10001","10001","10001","10001","10001","10001","01110"),
"V": ("10001","10001","10001","10001","10001","01010","00100"),
"W": ("10001","10001","10001","10101","10101","10101","01010"),
"X": ("10001","10001","01010","00100","01010","10001","10001"),
"Y": ("10001","10001","01010","00100","00100","00100","00100"),
"Z": ("11111","00001","00010","00100","01000","10000","11111"),
"a": (".....",".....","01110","00001","01111","10001","01111"),
"b": ("10000","10000","11110","10001","10001","10001","11110"),
"c": (".....",".....","01110","10001","10000","10001","01110"),
"d": ("00001","00001","01111","10001","10001","10001","01111"),
"e": (".....",".....","01110","10001","11111","10000","01110"),
"f": ("00110","01001","01000","11110","01000","01000","01000"),
"g": (".....","01111","10001","10001","01111","00001","01110"),
"h": ("10000","10000","11110","10001","10001","10001","10001"),
"i": ("00100",".....","01100","00100","00100","00100","01110"),
"j": ("00010",".....","00110","00010","00010","10010","01100"),
"k": ("10000","10000","10010","10100","11000","10100","10001"),
"l": ("01100","00100","00100","00100","00100","00100","01110"),
"m": (".....",".....","11010","10101","10101","10101","10101"),
"n": (".....",".....","11110","10001","10001","10001","10001"),
"o": (".....",".....","01110","10001","10001","10001","01110"),
"p": (".....","11110","10001","10001","11110","10000","10000"),
"q": (".....","01111","10001","10001","01111","00001","00001"),
"r": (".....",".....","10110","11001","10000","10000","10000"),
"s": (".....",".....","01111","10000","01110","00001","11110"),
"t": ("01000","01000","11100","01000","01000","01000","00110"),
"u": (".....",".....","10001","10001","10001","10011","01101"),
"v": (".....",".....","10001","10001","10001","01010","00100"),
"w": (".....",".....","10001","10101","10101","10101","01010"),
"x": (".....",".....","10001","01010","00100","01010","10001"),
"y": (".....","10001","10001","10011","01101","00001","01110"),
"z": (".....",".....","11111","00010","00100","01000","11111"),
"0": ("01110","10001","10011","10101","11001","10001","01110"),
"1": ("00100","01100","00100","00100","00100","00100","01110"),
"2": ("01110","10001","00001","00110","01000","10000","11111"),
"3": ("11110","00001","00001","01110","00001","00001","11110"),
"4": ("00010","00110","01010","10010","11111","00010","00010"),
"5": ("11111","10000","11110","00001","00001","10001","01110"),
"6": ("01110","10000","10000","11110","10001","10001","01110"),
"7": ("11111","00001","00010","00100","01000","01000","01000"),
"8": ("01110","10001","10001","01110","10001","10001","01110"),
"9": ("01110","10001","10001","01111","00001","00001","01110"),
" ": (".....",".....",".....",".....",".....",".....","....."),
".": (".....",".....",".....",".....",".....",".....","00100"),
",": (".....",".....",".....",".....",".....","00100","01000"),
"'": ("00100","00100","01000",".....",".....",".....","....."),
'"': ("01010","01010","01010",".....",".....",".....","....."),
"-": (".....",".....",".....","11111",".....",".....","....."),
":": (".....","00100",".....","00100",".....","00100","....."),
";": (".....","00100",".....","00100",".....","00100","01000"),
"!": ("00100","00100","00100","00100","00100",".....","00100"),
"?": ("01110","10001","00001","00110","00100",".....","00100"),
"/": ("00001","00010","00010","00100","01000","01000","10000"),
"(": ("00010","00100","01000","01000","01000","00100","00010"),
")": ("01000","00100","00010","00010","00010","00100","01000"),
"&": ("01100","10010","10100","01000","10101","10010","01101"),
"%": ("11001","11010","00010","00100","01000","01011","10011"),
"$": ("00100","01111","10100","01110","00101","11110","00100"),
"+": (".....","00100","00100","11111","00100","00100","....."),
"=": (".....",".....","11111",".....","11111",".....","....."),
"*": (".....","10101","01110","11111","01110","10101","....."),
"#": ("01010","01010","11111","01010","11111","01010","01010"),
"@": ("01110","10001","10111","10101","10110","10000","01110"),
"_": (".....",".....",".....",".....",".....",".....","11111"),
"<": ("00010","00100","01000","10000","01000","00100","00010"),
">": ("01000","00100","00010","00001","00010","00100","01000"),
"[": ("01110","01000","01000","01000","01000","01000","01110"),
"]": ("01110","00010","00010","00010","00010","00010","01110"),
"~": (".....",".....","01001","10110",".....",".....","....."),
}
BULLET = (".....", ".....", "01110", "01110", ".....", ".....", ".....")

ALIASES = {
    "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u2022": "\u2022",
    "\u02bb": "'", "\u00b0": "\u00b0",
}
FONT["\u2022"] = BULLET
FONT["\u00b0"] = ("01100", "10010", "10010", "01100", ".....", ".....", ".....")


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, s, x, y, scale, color, align="l"):
    s = "".join(ALIASES.get(ch, ch) for ch in s)
    w = text_w(s, scale)
    if align == "c":
        x = x - w // 2
    elif align == "r":
        x = x - w
    cx = x
    for ch in s:
        glyph = FONT.get(ch)
        if glyph is None:
            cx += 6 * scale
            continue
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    cv.rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale


def wrap(s, max_w, scale):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    lines = []
    for para in s.split("\n"):
        words = para.split(" ")
        cur = ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
    return lines


def draw_lines(cv, lines, x, y, scale, color, lh=None):
    if lh is None:
        lh = 7 * scale + 2
    for i, ln in enumerate(lines):
        draw_text(cv, ln, x, y + i * lh, scale, color)
    return y + len(lines) * lh

# ---------------------------------------------------------------- stories
# All 35 happened, or were first reported, on Saturday 5 December 2026.
# Region counts: Americas 7, Europe 8, Middle East 6, Asia-Pacific 7,
# Africa 5, Oceania 1, World 1.
KPI_BAR = ("US JOBS -6,000 \u2022 S&P -1.47% \u2022 NASDAQ -2.37% \u2022 "
           "NVIDIA -7.8% \u2022 BITCOIN $43,079 \u2022 EBOLA 12,500 CASES")

HEROES = [
    {"num": 1, "region": "Middle East", "tag": "GAZA \u2022 HUMANITARIAN",
     "head": ["HEAVY RAINS FLOOD", "12 DISPLACEMENT CAMPS"],
     "sub": "More than 4,000 Palestinians live in the affected camps, "
            "Anadolu reports.",
     "source": "ANADOLU AGENCY", "scene": "gaza"},
    {"num": 2, "region": "Middle East", "tag": "STRAIT OF HORMUZ \u2022 RESCUE",
     "head": ["F-16 PILOT RESCUED", "AFTER JET GOES DOWN"],
     "sub": "A drone boat reportedly helped rescue the pilot near the "
            "Strait, AA reports.",
     "source": "ANADOLU AGENCY", "scene": "hormuz"},
    {"num": 3, "region": "Europe", "tag": "UKRAINE \u2022 DIPLOMACY",
     "head": ["MOSCOW MAY WAIT", "UNTIL SPRING TO TALK"],
     "sub": "CIA chief Ratcliffe says a deal may not be weighed until spring.",
     "source": "REUTERS", "scene": "talks"},
]

MEDIUM = [
    {"num": 4, "region": "Europe", "tag": "FRANCE \u2022 RIGHTS",
     "head": ["SWEDISH SCHOLAR", "MALM DEPORTED"],
     "sub": "France removes Andreas Malm after detention in Paris.",
     "source": "AL JAZEERA", "scene": "paris"},
    {"num": 5, "region": "Middle East", "tag": "QATAR \u2022 FORUM",
     "head": ["AL-SHARAA AT", "DOHA FORUM"],
     "sub": "Syria's president takes the stage at the 24th Doha Forum.",
     "source": "QNA", "scene": "doha"},
    {"num": 6, "region": "Europe", "tag": "EUROPE \u2022 RUSSIA",
     "head": ["EU ADOPTS NEW", "SANCTIONS"],
     "sub": "Bloc says the measures aim to pressure Moscow to negotiate.",
     "source": "REUTERS", "scene": "eu"},
    {"num": 7, "region": "Americas", "tag": "UNITED STATES \u2022 JUSTICE",
     "head": ["FIRST U.S. MILITARY", "EXECUTION, 65 YRS"],
     "sub": "Hasan put to death by firing squad after stay refused.",
     "source": "AP", "scene": "court"},
    {"num": 8, "region": "Middle East", "tag": "GAZA \u2022 HEALTH",
     "head": ["MENINGITIS CASES", "IN GAZA UP 4X"],
     "sub": "WHO counts 570 cases since mid-October as rains flood camps.",
     "source": "WHO", "scene": "hospital"},
    {"num": 9, "region": "Americas", "tag": "WASHINGTON \u2022 POLITICS",
     "head": ["WALTZ NAMED", "PRESS SECRETARY"],
     "sub": "Ex-UN envoy Mike Waltz takes the White House podium from Jan. 1.",
     "source": "AP", "scene": "podium"},
    {"num": 10, "region": "Europe", "tag": "RUSSIA \u2022 BLAST",
     "head": ["FIVE KILLED IN", "SAROV BLAST"],
     "sub": "Explosion at nuclear weapons centre; no radiation release reported.",
     "source": "REUTERS", "scene": "blast"},
    {"num": 11, "region": "Asia-Pacific", "tag": "PAKISTAN \u2022 SIEGE",
     "head": ["REKO DIQ SIEGE", "ENDS, 8 DEAD"],
     "sub": "Eight hostages dead at mine camp; all seven gunmen killed.",
     "source": "REUTERS", "scene": "mine"},
]

DIGEST = [
    (12, "Europe", "UKRAINE STRIKES KILL 12",
     "Strikes hit Kyiv and Kaniv; a dam is damaged."),
    (13, "Americas", "U.S. JOBS FALL 6,000",
     "Payrolls dip, but the jobless rate falls to 4.0%."),
    (14, "Americas", "NVIDIA MISSES SEC DEADLINE",
     "Chipmaker cites 'material weaknesses' in controls."),
    (15, "Americas", "HUANG: 'I DO NOT RECALL'",
     "Nvidia chief says it 138 times in 12 hours."),
    (16, "Asia-Pacific", "TSMC ADDS $100BN IN ARIZONA",
     "Fifth chip plant breaks ground in Phoenix."),
    (17, "Americas", "CHINA SAID TO HACK U.S. AGENCIES",
     "AI is said to have aided breaches of agencies."),
    (18, "Asia-Pacific", "TIANWEN-2 SAMPLES ASTEROID",
     "China samples a near-Earth asteroid."),
    (19, "Africa", "HIV DRUG REACHES ZAMBIA AT $40",
     "Generic lenacapavir lands via the Global Fund."),
    (20, "Africa", "EBOLA CASES PASS 12,500",
     "Africa CDC counts 6,166 deaths in the outbreak."),
    (21, "Africa", "NIGERIA GUNMEN KILL 50",
     "Attackers hit villages in Plateau State."),
    (22, "Africa", "GAMBIA POLLS CLOSE",
     "Results due Sunday; Touray is first woman to run."),
    (23, "Africa", "S. SUDAN REGISTERS 2.86M VOTERS",
     "Registration closes ahead of the vote."),
    (24, "Asia-Pacific", "PAPUA UNREST TOLL 62",
     "Deaths counted after days of unrest."),
    (25, "Asia-Pacific", "YOON SENTENCE CUT TO 23 YEARS",
     "Seoul court shortens the ex-president's term."),
    (26, "Asia-Pacific", "INDIA RAISES RATES 50 BPS",
     "Central bank tightens policy."),
    (27, "Asia-Pacific", "FUJIAN TUNNEL FIRE KILLS 26",
     "Truck blaze traps drivers in an expressway tunnel."),
    (28, "Middle East", "SAUDI VOWS HOUTHI RESPONSE",
     "Riyadh escalates after a missile hits a port pier."),
    (29, "Middle East", "IRAN CLAIMS 5 TANKERS HIT*",
     "Guard claim near Hormuz is unverified."),
    (30, "Europe", "RUSSIA ACCUSES UK, FRANCE*",
     "Moscow alleges a plot to seize Kaliningrad."),
    (31, "Europe", "GREEK TAX PORTAL HACKED",
     "Cyber-attack takes the revenue site offline."),
    (32, "Europe", "BELGIUM TALKS SET FOR MONDAY",
     "De Wever seeks a deal to avert a collapse."),
    (33, "Oceania", "AUSTRALIA HEAT HITS 47C",
     "Outback scorches; Sydney Airport records 41.7C."),
    (34, "World", "LAGARDE OFFERED WEF CHAIR",
     "ECB chief would take over in March 2027."),
    (35, "Americas", "TRUMP PARDONS BILLIE HOLIDAY",
     "Posthumous pardon for the jazz singer."),
]

FOOTER_1 = ("Every story here happened or was first reported on Saturday "
            "5 December 2026. Contested claims are marked as claims.")
FOOTER_2 = ("Sources: Anadolu Agency, Reuters, AP, QNA, WHO, Africa CDC, "
            "ABC. Original drawings.")

# ---------------------------------------------------------------- scenes
def scene_gaza(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY2)
    cv.rect(x, y + h - 26, w, 26, SAND)
    cv.rect(x, y + 6, 60, 10, (150, 160, 170))
    cv.rect(x + 90, y + 2, 46, 9, (150, 160, 170))
    for tx in (x + 18, x + 118, x + 218):
        cv.tri(tx, y + h - 26, tx + 34, y + h - 26, tx + 17, y + h - 56, TAN)
        cv.vline(tx + 17, y + h - 60, 6, DARK)
    for rx in range(x + 8, x + w - 8, 26):
        cv.line(rx, y + 18, rx - 6, y + 34, SEA2)
        cv.line(rx + 12, y + 44, rx + 6, y + 60, SEA2)
    cv.rect(x, y + h - 26, w, 3, (120, 150, 180))


def scene_hormuz(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 42, y + 22, 13, (240, 200, 80))
    cv.rect(x, y + h - 46, w, 46, SEA)
    cv.rect(x, y + h - 30, w, 3, SEA2)
    cv.rect(x, y + h - 14, w, 3, SEA2)
    cv.rect(x + 60, y + h - 66, 150, 16, DARK)
    cv.tri(x + 210, y + h - 66, x + 232, y + h - 66, x + 210, y + h - 50, DARK)
    cv.rect(x + 100, y + h - 84, 46, 18, WHITE)
    cv.rect(x + 112, y + h - 84, 6, 6, NAVY)
    cv.rect(x + 126, y + h - 84, 6, 6, NAVY)
    cv.rect(x + 236, y + h - 40, 34, 8, (230, 120, 40))
    cv.line(x + 236, y + h - 40, x + 236, y + h - 52, DARK)
    cv.line(x + 240, y + h - 32, x + 252, y + h - 32, WHITE)
    cv.line(x + 240, y + h - 28, x + 256, y + h - 28, WHITE)


def scene_talks(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY2)
    cv.rect(x, y + h - 22, w, 22, SAND)
    cx = x + w // 2
    cv.rect(cx - 90, y + h - 34, 180, 12, NAVY2)
    cv.rect(cx - 70, y + h - 22, 12, 22, NAVY2)
    cv.rect(cx + 58, y + h - 22, 12, 22, NAVY2)
    # Russian flag (white/blue/red) on the left, Ukrainian (blue/yellow) right
    cv.vline(x + 52, y + 14, h - 48, DARK)
    cv.rect(x + 52, y + 14, 56, 9, WHITE)
    cv.rect(x + 52, y + 23, 56, 9, BLUE)
    cv.rect(x + 52, y + 32, 56, 9, RED)
    cv.vline(x + w - 52, y + 14, h - 48, DARK)
    cv.rect(x + w - 108, y + 14, 56, 13, BLUE)
    cv.rect(x + w - 108, y + 27, 56, 13, GOLD)
    cv.circle(cx, y + 34, 16, WHITE)
    cv.circle(cx, y + 34, 16, NAVY, fill=False)
    cv.line(cx, y + 34, cx, y + 22, NAVY)
    cv.line(cx, y + 34, cx + 9, y + 40, NAVY)


def scene_paris(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY2)
    gh = int(h * 0.82)
    cv.rect(x, y + gh, w, h - gh, SAND)
    cx = x + w // 2 - 30
    base = y + gh
    apex = y + int(h * 0.08)
    cv.tri(cx - 30, base, cx + 30, base, cx, apex, DARK)
    cv.rect(cx - 18, base - int(h * 0.34), 36, 4, PAPER)
    cv.rect(cx - 9, base - int(h * 0.58), 18, 4, PAPER)
    fx = x + w - 46
    cv.vline(fx, y + int(h * 0.14), int(h * 0.42), DARK)
    cv.rect(fx, y + int(h * 0.14), 12, 7, BLUE)
    cv.rect(fx + 12, y + int(h * 0.14), 12, 7, WHITE)
    cv.rect(fx + 24, y + int(h * 0.14), 12, 7, RED)


def scene_doha(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    gh = int(h * 0.86)
    cv.rect(x, y + gh, w, h - gh, SAND2)
    cv.rect(x + 14, y + gh - int(h * 0.36), 30, int(h * 0.36), (200, 190, 170))
    cv.rect(x + 54, y + gh - int(h * 0.54), 26, int(h * 0.54), (170, 165, 150))
    cv.rect(x + 90, y + gh - int(h * 0.28), 40, int(h * 0.28), (200, 190, 170))
    cv.rect(x + 140, y + gh - int(h * 0.44), 24, int(h * 0.44), (170, 165, 150))
    cv.rect(x + 174, y + gh - int(h * 0.66), 30, int(h * 0.66), (140, 60, 70))
    cv.circle(x + 189, y + gh - int(h * 0.66), 15, (140, 60, 70))
    cv.vline(x + 220, y + int(h * 0.10), int(h * 0.30), DARK)
    cv.rect(x + 220, y + int(h * 0.10), 20, 11, (140, 60, 70))


def scene_eu(cv, x, y, w, h):
    cv.rect(x, y, w, h, BLUE)
    import math
    cx, cy = x + w // 2, y + h // 2
    r = min(int(w * 0.16), int(h * 0.36))
    for k in range(12):
        a = k * 30 * 3.14159265 / 180
        sx = cx + int(r * math.cos(a))
        sy = cy + int(r * math.sin(a))
        cv.circle(sx, sy, 3, GOLD)
    dw, dh = int(w * 0.16), int(h * 0.52)
    cv.rect(cx - dw // 2, cy - dh // 2, dw, dh, WHITE)
    cv.hline(cx - dw // 2 + 4, cy - dh // 6, dw - 8, NAVY)
    cv.hline(cx - dw // 2 + 4, cy + dh // 6, dw - 8, NAVY)


def scene_court(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY2)
    gh = int(h * 0.88)
    cv.rect(x, y + gh, w, h - gh, SAND2)
    cx = x + w // 2
    cv.tri(cx - 46, y + int(h * 0.14), cx + 46, y + int(h * 0.14), cx,
           y + int(h * 0.02), NAVY2)
    cv.rect(cx - 52, y + int(h * 0.14), 104, gh - int(h * 0.14), (224, 222, 210))
    for off in (-32, 0, 32):
        cv.rect(cx + off - 6, y + int(h * 0.18), 12, gh - int(h * 0.18), WHITE)
        cv.rect(cx + off - 8, y + int(h * 0.16), 16, 3, NAVY2)
    cv.rect(x + 10, gh, w - 20, 3, NAVY2)


def scene_hospital(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY2)
    gh = int(h * 0.88)
    cv.rect(x, y + gh, w, h - gh, SAND2)
    bw = int(w * 0.46)
    bx = x + (w - bw) // 2
    cv.rect(bx, y + int(h * 0.12), bw, gh - int(h * 0.12), WHITE)
    cv.rect(bx, y + int(h * 0.12), bw, 5, NAVY2)
    cw = 16
    cv.rect(bx + bw // 2 - cw // 2, y + int(h * 0.22), cw, 5, RED)
    cv.rect(bx + bw // 2 - 2, y + int(h * 0.22) - 5, 5, 15, RED)
    for k in range(3):
        wx = bx + 8 + k * (bw // 3)
        cv.rect(wx, y + int(h * 0.52), 12, 10, SKY)
    cv.rect(bx + bw // 2 - 12, y + gh - 14, 24, 14, NAVY2)


def scene_podium(cv, x, y, w, h):
    for i in range(7):
        cv.rect(x, y + i * (h // 7), w, h // 7,
               RED if i % 2 == 0 else WHITE)
    cv.rect(x, y, int(w * 0.36), h, BLUE)
    for sy in range(y + 6, y + h, 14):
        cv.circle(x + 14, sy, 2, WHITE)
        cv.circle(x + 34, sy + 7, 2, WHITE)
        cv.circle(x + 54, sy, 2, WHITE)
    cx = x + int(w * 0.68)
    cv.rect(cx - 30, y + int(h * 0.58), 60, h - int(h * 0.58), NAVY2)
    cv.vline(cx, y + int(h * 0.42), int(h * 0.16), DARK)
    cv.circle(cx, y + int(h * 0.38), 5, DARK)


def scene_blast(cv, x, y, w, h):
    cv.rect(x, y, w, h, (40, 44, 58))
    gh = int(h * 0.78)
    cv.rect(x, y + gh, w, h - gh, (60, 60, 66))
    bw = w // 6
    for k in range(6):
        cv.rect(x + k * bw + 4, y + gh - int(h * 0.16), bw - 8, int(h * 0.16),
                (80, 80, 88))
    cx, cy = x + w // 2, y + int(h * 0.36)
    r = int(h * 0.22)
    cv.circle(cx, cy, r, (240, 180, 60))
    cv.circle(cx, cy, int(r * 0.62), (240, 120, 30))
    cv.circle(cx, cy, int(r * 0.32), (250, 220, 120))
    for ang in range(0, 360, 30):
        import math
        a = ang * 3.14159265 / 180
        x1 = cx + int((r + 2) * math.cos(a))
        y1 = cy + int((r + 2) * math.sin(a))
        x2 = cx + int((r + 12) * math.cos(a))
        y2 = cy + int((r + 12) * math.sin(a))
        cv.line(x1, y1, x2, y2, (240, 180, 60))


def scene_mine(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY2)
    gh = int(h * 0.88)
    cv.rect(x, y + gh, w, h - gh, SAND2)
    cv.tri(x + 16, y + gh, x + 170, y + gh, x + 93, y + int(h * 0.10),
           (150, 120, 90))
    cv.tri(x + 130, y + gh, x + w - 8, y + gh, x + int(w * 0.72),
           y + int(h * 0.28), (170, 140, 105))
    tw = 22
    cv.poly([(x + 82, y + gh), (x + 82, y + gh - int(h * 0.26)),
             (x + 93, y + gh - int(h * 0.34)), (x + 104, y + gh - int(h * 0.26)),
             (x + 104, y + gh)], DARK)
    cv.rect(x + w - 66, y + gh - 14, 44, 12, (200, 60, 40))
    cv.circle(x + w - 56, y + gh - 2, 5, DARK)
    cv.circle(x + w - 34, y + gh - 2, 5, DARK)
    cv.circle(x + 34, y + int(h * 0.14), 8, (240, 200, 80))


SCENES = {
    "gaza": scene_gaza, "hormuz": scene_hormuz, "talks": scene_talks,
    "paris": scene_paris, "doha": scene_doha, "eu": scene_eu,
    "court": scene_court, "hospital": scene_hospital, "podium": scene_podium,
    "blast": scene_blast, "mine": scene_mine,
}

# ---------------------------------------------------------------- map
# Simplified continent outlines in (lon, lat); schematic, drawn by hand.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-75, 62), (-65, 60), (-55, 52), (-60, 45), (-70, 42), (-75, 35),
     (-80, 25), (-90, 21), (-97, 16), (-105, 20), (-115, 28), (-125, 40),
     (-125, 48), (-135, 60), (-155, 58)],
    # Greenland
    [(-55, 60), (-45, 60), (-40, 65), (-30, 68), (-22, 70), (-25, 76),
     (-40, 80), (-55, 76), (-58, 70)],
    # South America
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5), (-40, -10),
     (-35, -20), (-40, -30), (-50, -35), (-60, -40), (-65, -50), (-70, -55),
     (-75, -45), (-75, -30), (-80, -20), (-80, -10)],
    # Africa
    [(-10, 35), (-5, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 11), (51, 10), (45, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (12, -18), (10, -5), (5, 5), (-5, 5), (-10, 15),
     (-15, 25)],
    # Europe
    [(-10, 36), (-5, 40), (-2, 48), (0, 50), (5, 55), (10, 58), (15, 55),
     (20, 55), (25, 60), (30, 60), (30, 65), (25, 70), (20, 70), (15, 65),
     (10, 60), (5, 58), (0, 55), (-5, 50), (-10, 45)],
    # Asia
    [(30, 65), (40, 68), (60, 70), (80, 72), (100, 75), (120, 73),
     (140, 72), (160, 70), (180, 66), (170, 60), (160, 55), (150, 45),
     (140, 35), (130, 30), (120, 25), (110, 20), (105, 10), (100, 5),
     (95, 10), (90, 15), (85, 20), (80, 10), (75, 8), (70, 15), (65, 25),
     (60, 25), (55, 28), (50, 30), (45, 30), (40, 35), (35, 36), (30, 40),
     (30, 50)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (150, -25),
     (146, -19), (142, -15), (140, -17), (135, -12), (130, -13), (125, -14),
     (120, -20)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-2, 57), (-5, 58), (-6, 54)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 42), (143, 44),
     (140, 40), (137, 36), (133, 33)],
    # Indonesia / New Guinea
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -10),
     (125, -9), (130, -8), (135, -5), (140, -4), (141, -8), (135, -9),
     (130, -10), (125, -10), (120, -9), (115, -8), (110, -6), (105, -2),
     (100, 2)],
]

# One pin per distinct place, numbered with its first story.
PINS = [
    (1, "Middle East", 35.5, 31.5), (2, "Middle East", 56.5, 26.5),
    (3, "Europe", 37.6, 55.8), (4, "Europe", 2.35, 48.85),
    (5, "Middle East", 51.5, 25.3), (6, "Europe", 4.35, 50.85),
    (7, "Americas", -97.8, 31.1), (9, "Americas", -77.0, 38.9),
    (10, "Europe", 43.3, 54.9), (11, "Asia-Pacific", 62.0, 29.0),
    (12, "Europe", 30.5, 50.5), (16, "Americas", -112.0, 33.4),
    (18, "Asia-Pacific", 110.0, 35.0), (19, "Africa", 28.3, -15.4),
    (20, "Africa", 25.0, -2.0), (21, "Africa", 9.0, 9.5),
    (22, "Africa", -16.6, 13.5), (23, "Africa", 31.6, 4.85),
    (24, "Asia-Pacific", 140.0, -4.0), (25, "Asia-Pacific", 127.0, 37.5),
    (26, "Asia-Pacific", 77.2, 28.6), (27, "Asia-Pacific", 118.0, 26.0),
    (28, "Middle East", 46.7, 24.6), (30, "Europe", 20.5, 54.7),
    (31, "Europe", 23.7, 38.0), (33, "Oceania", 151.2, -33.9),
    (34, "World", 9.8, 46.8),
]

REGION_COUNTS = [
    ("Americas", 7), ("Europe", 8), ("Middle East", 6), ("Asia-Pacific", 7),
    ("Africa", 5), ("Oceania", 1), ("World", 1),
]


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, (196, 222, 236))
    for gx in range(x + 20, x + w, 20):
        cv.vline(gx, y, h, (210, 230, 240))
    for gy in range(y + 20, y + h, 20):
        cv.hline(x, gy, w, (210, 230, 240))
    for cont in CONTINENTS:
        pts = []
        for lon, lat in cont:
            px = x + int((lon + 168) / 360.0 * w)
            py = y + int((78 - lat) / 134.0 * h)
            pts.append((px, py))
        cv.poly(pts, SAND2)
    for num, region, lon, lat in PINS:
        px = x + int((lon + 168) / 360.0 * w)
        py = y + int((78 - lat) / 134.0 * h)
        col = REGION_COLORS[region]
        cv.circle(px, py, 7, col)
        cv.circle(px, py, 7, WHITE, fill=False)
        label = str(num)
        draw_text(cv, label, px, py - 3, 1, WHITE, align="c")


# ---------------------------------------------------------------- cards
def badge(cv, x, y, num, region, scale=1):
    col = REGION_COLORS[region]
    s = str(num)
    bw = len(s) * 6 * scale + 6 * scale
    cv.rect(x, y, bw, 9 * scale, col)
    draw_text(cv, s, x + 3 * scale, y + scale, scale, WHITE)


def draw_hero(cv, story, x, y, w, h):
    cv.rect(x, y, w, h, WHITE)
    cv.outline(x, y, w, h, NAVY, 2)
    SCENES[story["scene"]](cv, x + 2, y + 2, w - 4, 140)
    badge(cv, x + 10, y + 148, story["num"], story["region"])
    draw_text(cv, story["tag"], x + 10 + 6 * len(str(story["num"])) + 16,
              y + 149, 1, REGION_COLORS[story["region"]])
    draw_text(cv, story["source"], x + w - 10, y + 149, 1, GREY, align="r")
    yy = y + 166
    for ln in story["head"]:
        draw_text(cv, ln, x + 10, yy, 2, INK)
        yy += 17
    sub_lines = wrap(story["sub"], w - 20, 1)
    draw_lines(cv, sub_lines[:2], x + 10, yy + 4, 1, INK, lh=10)


def draw_medium(cv, story, x, y, w, h):
    cv.rect(x, y, w, h, WHITE)
    cv.outline(x, y, w, h, NAVY, 2)
    SCENES[story["scene"]](cv, x + 2, y + 2, w - 4, 46)
    badge(cv, x + 8, y + 52, story["num"], story["region"])
    draw_text(cv, story["tag"], x + 8 + 6 * len(str(story["num"])) + 14,
              y + 53, 1, REGION_COLORS[story["region"]])
    draw_text(cv, story["source"], x + w - 8, y + 53, 1, GREY, align="r")
    yy = y + 68
    for ln in story["head"]:
        draw_text(cv, ln, x + 8, yy, 2, INK)
        yy += 17
    sub_lines = wrap(story["sub"], w - 16, 1)
    draw_lines(cv, sub_lines[:2], x + 8, yy + 2, 1, INK, lh=10)


def draw_digest(cv, x, y, col_w, items):
    row_h = 25
    for i, (num, region, head, detail) in enumerate(items):
        ry = y + i * row_h
        col = REGION_COLORS[region]
        draw_text(cv, str(num), x, ry, 1, col)
        draw_text(cv, head, x + 16, ry, 1, INK)
        draw_text(cv, detail, x + 16, ry + 10, 1, GREY)


# ---------------------------------------------------------------- main
def build():
    cv = Canvas(W, H, PAPER)
    # Eyebrow
    draw_text(cv, "THE WORLD'S NEWS IN ONE PICTURE", 12, 10, 1, RED)
    draw_text(cv, "35 STORIES \u2022 7 REGIONS \u2022 ALL FROM SATURDAY",
              1012, 10, 1, RED, align="r")
    # Title
    title = "Saturday, 5 December 2026"
    draw_text(cv, title, 12, 26, 6, NAVY)
    # KPI bar
    cv.hline(12, 76, 1000, GOLD, 2)
    draw_text(cv, KPI_BAR, 512, 84, 1, NAVY, align="c")
    cv.hline(12, 98, 1000, NAVY, 2)
    # Hero row
    hx = [12, 350, 688]
    for i, st in enumerate(HEROES):
        draw_hero(cv, st, hx[i], 106, 324, 242)
    # Medium rows
    mx = [12, 264, 516, 768]
    for i, st in enumerate(MEDIUM):
        row = i // 4
        col = i % 4
        draw_medium(cv, st, mx[col], 360 + row * 140, 244, 130)
    # Map section
    draw_text(cv, "WHERE IT HAPPENED", 12, 642, 2, NAVY)
    cv.outline(12, 668, 340, 280, NAVY, 2)
    draw_map(cv, 14, 670, 336, 276)
    lx = 12
    ly = 954
    parts1 = [("Americas", 7), ("Europe", 8), ("Middle East", 6),
              ("Asia-Pacific", 7)]
    parts2 = [("Africa", 5), ("Oceania", 1), ("World", 1)]
    cx = lx
    for name, n in parts1:
        cv.circle(cx + 4, ly + 4, 3, REGION_COLORS[name])
        label = "%s %d" % (name, n)
        draw_text(cv, label, cx + 10, ly, 1, INK)
        cx += text_w(label, 1) + 18
    cx = lx
    for name, n in parts2:
        cv.circle(cx + 4, ly + 16, 3, REGION_COLORS[name])
        label = "%s %d" % (name, n)
        draw_text(cv, label, cx + 10, ly + 12, 1, INK)
        cx += text_w(label, 1) + 18
    # Digest
    draw_text(cv, "ALSO ON SATURDAY, 5 DECEMBER", 368, 642, 2, NAVY)
    draw_digest(cv, 368, 672, 316, DIGEST[:12])
    draw_digest(cv, 696, 672, 316, DIGEST[12:])
    # Footer
    cv.rect(12, 984, 1000, 30, NAVY)
    draw_text(cv, FOOTER_1, 512, 989, 1, CREAM, align="c")
    draw_text(cv, FOOTER_2, 512, 1000, 1, CREAM, align="c")
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
