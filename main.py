"""The World in One Page -- Saturday 5 December 2026: 38 stories.

A one-page newspaper front page rendered entirely in code with the
Python 3.13 standard library. Three AI-generated scene images shipped
under assets/ (already at display size) are composited in; every
letter is drawn by BitmapFont, a 5x7 bitmap font defined below, so no
text is inherited from an image generator.

Deterministic by construction: no network, no randomness, no clock,
no reads outside this repository. Writes entry.png (1024x1024) into
MAKEFUN_OUTPUT_DIR (created if missing), else /output, else ./out.
"""

import os
import struct
import sys
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (247, 242, 231)
INK = (22, 22, 22)
RED = (178, 34, 34)
TEAL = (38, 92, 96)
GREY = (110, 104, 92)
WHITE = (255, 255, 255)


class BitmapFont:
    """5x7 pixel font. Glyphs are rows of '1' (ink) and '0' (blank).

    Only capitals, digits and punctuation are stored; draw() uppercases
    its input, which suits the newspaper's all-caps voice.
    """

    GLYPHS = {
        "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
        "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
        "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
        "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
        "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
        "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
        "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
        "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
        "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
        "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
        "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
        "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
        "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
        "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
        "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
        "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
        "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
        "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
        "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
        "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
        "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
        "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
        "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
        "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
        "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
        "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
        "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
        "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
        "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
        "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
        "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
        "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
        "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
        "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
        "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
        "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
        " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
        ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
        ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
        ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
        ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
        "'": ("00100", "00100", "00010", "00000", "00000", "00000", "00000"),
        '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
        "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
        "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
        ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
        "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
        "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
        "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
        "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
        "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
        "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
        "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
        "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
        "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
        "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    }
    BLANK = ("00000",) * 7

    @classmethod
    def width(cls, text, scale):
        return len(text) * 6 * scale

    @classmethod
    def draw(cls, page, x, y, text, scale, color):
        cx = x
        for ch in text.upper():
            glyph = cls.GLYPHS.get(ch, cls.BLANK)
            for r in range(7):
                row = glyph[r]
                for c in range(5):
                    if row[c] == "1":
                        page.rect(cx + c * scale, y + r * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx


def wrap(text, width):
    """Greedy word wrap to at most `width` characters per line."""
    lines, cur = [], ""
    for word in text.split(" "):
        nxt = (cur + " " + word).strip()
        if len(nxt) <= width:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Png:
    """Minimal PNG reader: 8-bit, non-interlaced, colour types 0/2/6."""

    @staticmethod
    def _paeth(a, b, c):
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        if pa <= pb and pa <= pc:
            return a
        return b if pb <= pc else c

    @classmethod
    def load(cls, path):
        data = open(path, "rb").read()
        assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG: " + path
        pos, width, height, ctype = 8, 0, 0, 0
        idat = b""
        while pos < len(data):
            size = struct.unpack(">I", data[pos:pos + 4])[0]
            kind = data[pos + 4:pos + 8]
            chunk = data[pos + 8:pos + 8 + size]
            if kind == b"IHDR":
                width, height, depth, ctype = struct.unpack(">IIBB", chunk[:10])
                assert depth == 8, "only 8-bit PNG supported"
            elif kind == b"IDAT":
                idat += chunk
            elif kind == b"IEND":
                break
            pos += 12 + size
        channels = {0: 1, 2: 3, 6: 4}[ctype]
        raw = zlib.decompress(idat)
        stride = width * channels
        out = bytearray(width * height * 3)
        prev = bytearray(stride)
        p = 0
        for y in range(height):
            f = raw[p]
            p += 1
            line = bytearray(raw[p:p + stride])
            p += stride
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                if f == 1:
                    line[i] = (line[i] + a) & 255
                elif f == 2:
                    line[i] = (line[i] + b) & 255
                elif f == 3:
                    line[i] = (line[i] + (a + b) // 2) & 255
                elif f == 4:
                    line[i] = (line[i] + cls._paeth(a, b, c)) & 255
            prev = line
            base = y * width * 3
            for x in range(width):
                s = x * channels
                if ctype == 0:
                    v = line[s]
                    out[base + x * 3:base + x * 3 + 3] = bytes((v, v, v))
                else:
                    out[base + x * 3:base + x * 3 + 3] = line[s:s + 3]
        return width, height, out

    @staticmethod
    def save(path, pixels, width, height):
        raw = bytearray()
        for y in range(height):
            raw.append(0)
            raw += pixels[y * width * 3:(y + 1) * width * 3]
        png = b"\x89PNG\r\n\x1a\n"
        for kind, payload in (
            (b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)),
            (b"IDAT", zlib.compress(bytes(raw), 9)),
            (b"IEND", b""),
        ):
            png += struct.pack(">I", len(payload)) + kind + payload
            png += struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
        with open(path, "wb") as fh:
            fh.write(png)
        return len(png)


class Canvas:
    """An RGB frame buffer with the drawing primitives the page needs."""

    def __init__(self, width, height, color):
        self.width = width
        self.height = height
        self.px = bytearray(width * height * 3)
        self.fill(color)

    def fill(self, color):
        self.px[0::3] = bytes([color[0]]) * (self.width * self.height)
        self.px[1::3] = bytes([color[1]]) * (self.width * self.height)
        self.px[2::3] = bytes([color[2]]) * (self.width * self.height)

    def set(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(max(y, 0), min(y + h, self.height)):
            row = yy * self.width * 3
            for xx in range(max(x, 0), min(x + w, self.width)):
                i = row + xx * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def text(self, x, y, s, scale, color):
        return BitmapFont.draw(self, x, y, s, scale, color)

    def centred(self, y, s, scale, color):
        self.text((self.width - BitmapFont.width(s, scale)) // 2,
                  y, s, scale, color)

    def photo(self, path, dx, dy):
        """Paste a display-size PNG asset 1:1, quantised to 5 bits per
        channel so the flat paper areas still compress well."""
        w, h, src = Png.load(path)
        for y in range(h):
            for x in range(w):
                o = (y * w + x) * 3
                self.set(dx + x, dy + y,
                         ((src[o] >> 3 << 3) | 4,
                          (src[o + 1] >> 3 << 3) | 4,
                          (src[o + 2] >> 3 << 3) | 4))


# -------------------------------------------------------------- content ---
# 38 verified stories from RISET.md: (headline, one-line detail).
STORIES = [
    ("BITCOIN BELOW $50,000", "First time since Aug 2024; worst week since FTX."),
    ("BITCOIN LOW $42,715", "Intraday low, then above $45,000; ETFs lost $715M."),
    ("WHY THE SELLOFF", "NSA warning, AI findings on encryption; no hack."),
    ("FORT HOOD EXECUTION", "Court lets firing squad execute Nidal Hasan, 5 Dec."),
    ("BILLIE HOLIDAY PARDONED", "Trump pardons the jazz singer over her 1947 case."),
    ("63 PARDONS SIGNED", "Trump signs 63 pardons, incl. Joe Louis, Ames."),
    ("BOLTON JAILED 6 MONTHS", "Ex-Trump adviser John Bolton sentenced to prison."),
    ("NVIDIA CHIEF SUMMONED", "CEO Jensen Huang called to a closed House hearing."),
    ("PUTIN TO SKIP G20", "Putin will not attend the Florida G20; Lavrov goes."),
    ("VANCE MEETS GULF ENVOYS", "VP Vance meets Qatar and UAE officials over Iran."),
    ("SEIZED TANKER RULING", "Trump loses bid to sell a seized oil tanker."),
    ("UKRAINE: 25 KILLED", "Russian strikes in Ukraine kill 25; German embassy in Kyiv damaged."),
    ("SAROV BLAST KILLS 5", "Fire at Russia's Sarov nuclear centre; no leak."),
    ("UKRAINE HITS BACK", "Kyiv claims strikes on Sverdlov plant, Temryuk."),
    ("KHARKIV BUS TERMINAL", "Russian drone strike kills 6 and wounds 34."),
    ("MINERS GET 1.2BN GBP", "UK confirms 1.2bn pound transfer to miners."),
    ("EL NINO WARNING", "WMO: strong El Nino could run into 2027."),
    ("BEIRUT: 3 SOLDIERS HURT", "Grenade and gunfire wound soldiers amid protest."),
    ("GAZA CAMPS FLOOD", "Winter rains flood Gaza displacement camps."),
    ("SYRIA WON'T PAY OLD DEBT", "Damascus won't repay Assad-era debts to Russia."),
    ("GAMBIA VOTES TODAY", "Barrow seeks third term; 7 candidates, marble vote."),
    ("TUNISIA BOAT SINKS", "At least 23 African migrants die off Tunisia."),
    ("MADAGASCAR WARRANTS", "Warrants for ex-president Rajoelina, ex-PM Ntsay."),
    ("UN CHIEF: LATIN BID", "Latin America, Caribbean seek the next UN chief."),
    ("REKO DIQ HOSTAGES", "Militants attack Reko Diq mine; hostages taken."),
    ("INDIA RATE UP TO 6%", "Reserve Bank raises repo rate 50bp; inflation 6.1%."),
    ("INDIA PASSES REFORMS", "Delimitation and women's quota pass parliament."),
    ("AMARINDER RETURNS", "Amarinder Singh rejoins Congress for Punjab polls."),
    ("MAMATA APOLOGISES", "Mamata Banerjee apologises to Bengal voters."),
    ("KASHMIR RAIN AND SNOW", "Rain and snow end a long dry spell in Kashmir."),
    ("CHEETAH CUBS BORN", "Botswana cheetah has four cubs at Kuno Park, India."),
    ("NARANG LEADS IOA", "Gagan Narang becomes Indian Olympic chief."),
    ("KIM ENDS CHINA VISIT", "Kim Jong Un ends state visit after meeting Xi."),
    ("US RESEARCHER JAILED", "China jails US researcher Min Zin before a summit."),
    ("JOSHUA WONG APPEALS", "Joshua Wong appeals his 10-year sentence."),
    ("HASINA PLANS RETURN", "Ex-PM Sheikh Hasina plans to return to Bangladesh."),
    ("HORN OF AFRICA APPEAL", "UN seeks $2.8bn to fight hunger in Horn of Africa."),
    ("ADB GIVES $350M", "ADB approves $350M for Bangladesh education."),
]

COLUMNS = [
    ("NORTH AMERICA + EUROPE", STORIES[0:13]),
    ("EUROPE + MIDDLE EAST", STORIES[13:26]),
    ("AFRICA + ASIA", STORIES[26:38]),
]

TIMELINE = [
    ("03 DEC 10:30 UTC", "INDIA PASSES DELIMITATION BILL, 177-65"),
    ("04 DEC 04:30 UTC", "INDIA RAISES KEY RATE TO 6 PER CENT"),
    ("04 DEC 18:00 UTC", "BITCOIN FALLS BELOW $50,000"),
    ("04 DEC 21:00 UTC", "REKO DIQ ATTACK, HOSTAGES TAKEN"),
    ("05 DEC 08:00 GMT", "GAMBIA POLLS OPEN, MARBLE VOTE"),
    ("05 DEC 19:00 UTC", "FORT HOOD FIRING SQUAD DUE"),
]

TICKER = ("UKRAINE: 25 KILLED - SAROV BLAST KILLS 5 - BEIRUT: 3 SOLDIERS HURT - "
          "TUNISIA BOAT: 23 DEAD - GAZA CAMPS FLOOD - HORN OF AFRICA: UN SEEKS $2.8BN")

LEAD = ("BITCOIN FELL BELOW $50,000 ON FRIDAY, ITS WORST WEEK SINCE THE FTX COLLAPSE, "
        "AS QUANTUM AND AI FEARS SHOOK CRYPTO MARKETS. OVERNIGHT, MILITANTS ATTACKED THE "
        "REKO DIQ MINE IN PAKISTAN AND TOOK HOSTAGES. TODAY, GAMBIA VOTES FOR PRESIDENT.")


class Newspaper:
    """Lays out the front page top to bottom, tracking a y cursor so
    sections can never overlap: each section starts below the last."""

    MARGIN = 28
    RIGHT = WIDTH - 28

    def __init__(self, page, asset_dir):
        self.page = page
        self.assets = asset_dir
        self.y = 0

    def masthead(self):
        p = self.page
        p.rect(8, 8, WIDTH - 16, HEIGHT - 16, INK)
        p.rect(12, 12, WIDTH - 24, HEIGHT - 24, PAPER)
        p.centred(30, "THE WORLD IN ONE PAGE", 6, INK)
        p.hline(self.MARGIN, 84, self.RIGHT - self.MARGIN, INK, 3)
        p.centred(94, "SATURDAY 5 DECEMBER 2026  -  38 STORIES FROM SIX REGIONS",
                  1, INK)
        p.hline(self.MARGIN, 112, self.RIGHT - self.MARGIN, INK, 1)
        p.centred(124, "BITCOIN CRASHES BELOW $50,000", 3, RED)
        p.centred(152, "WORST WEEK SINCE FTX - LOW $42,715", 2, INK)
        p.centred(178, "HOSTAGES AT REKO DIQ MINE - GAMBIA VOTES WITH MARBLES",
                  1, TEAL)
        p.hline(self.MARGIN, 198, self.RIGHT - self.MARGIN, INK, 1)
        self.y = 206

    def photos(self):
        p = self.page
        p.photo(os.path.join(self.assets, "scene-bitcoin.png"), 28, self.y)
        p.photo(os.path.join(self.assets, "scene-map.png"), 644, self.y)
        self.y += 240
        p.text(28, self.y + 6,
               "TRADERS WATCH BITCOIN FALL - FIRST TIME BELOW $50,000 SINCE AUG 2024",
               1, INK)
        p.text(644, self.y + 6, "WHERE IT HAPPENED - 8 PLACES, 6 REGIONS", 1, INK)
        self.y += 22
        p.hline(self.MARGIN, self.y, self.RIGHT - self.MARGIN, INK, 1)
        self.y += 10

    def lead_paragraph(self):
        p = self.page
        for line in wrap(LEAD, 158):
            p.text(self.MARGIN, self.y, line, 1, INK)
            self.y += 11
        self.y += 4
        p.hline(self.MARGIN, self.y, self.RIGHT - self.MARGIN, INK, 1)
        self.y += 10

    def story_columns(self):
        p = self.page
        top = self.y
        deepest = top
        col_w, xs = 306, [28, 358, 688]
        for (title, items), x in zip(COLUMNS, xs):
            p.text(x, top, title, 1, RED)
            p.hline(x, top + 12, col_w, RED, 2)
            yy = top + 20
            for head, detail in items:
                for line in wrap(head, col_w // 6):
                    p.text(x, yy, line, 1, INK)
                    yy += 9
                for line in wrap(detail, col_w // 6):
                    p.text(x, yy, line, 1, GREY)
                    yy += 9
                yy += 2
            deepest = max(deepest, yy)
        self.y = deepest + 6
        p.hline(self.MARGIN, self.y, self.RIGHT - self.MARGIN, INK, 1)
        self.y += 10

    def bottom_band(self):
        p = self.page
        p.photo(os.path.join(self.assets, "scene-gambia.png"), 28, self.y)
        tx = 352
        p.text(tx, self.y, "THE DAY IN TIME - UTC", 1, RED)
        p.hline(tx, self.y + 12, 644, RED, 2)
        ty = self.y + 20
        for when, what in TIMELINE:
            p.text(tx, ty, when, 1, RED)
            p.text(tx + 132, ty, what, 1, INK)
            ty += 14
        p.text(28, self.y + 114, "GAMBIA VOTES WITH MARBLES", 1, INK)
        self.y += 132

    def ticker_and_footer(self):
        p = self.page
        p.rect(self.MARGIN, self.y, self.RIGHT - self.MARGIN, 26, RED)
        p.text(self.MARGIN + 8, self.y + 9, TICKER[:152], 1, WHITE)
        self.y += 34
        p.centred(self.y,
                  "38 STORIES - SOURCES: REUTERS, AP, WSJ, AL JAZEERA, THE HINDU, WMO",
                  1, GREY)
        self.y += 12
        p.centred(self.y, "WORLD SOIL DAY - INTERNATIONAL VOLUNTEER DAY", 1, GREY)

    def build(self):
        self.masthead()
        self.photos()
        self.lead_paragraph()
        self.story_columns()
        self.bottom_band()
        self.ticker_and_footer()
        return self.y


def output_dir():
    for candidate in (os.environ.get("MAKEFUN_OUTPUT_DIR"), "/output", "./out"):
        if candidate:
            os.makedirs(candidate, exist_ok=True)
            return candidate
    return "./out"


def main():
    page = Canvas(WIDTH, HEIGHT, PAPER)
    base = os.path.dirname(os.path.abspath(__file__))
    paper = Newspaper(page, os.path.join(base, "assets"))
    end_y = paper.build()
    assert end_y < HEIGHT - 12, "page overflow: %d" % end_y
    out = output_dir()
    path = os.path.join(out, "entry.png")
    size = Png.save(path, page.px, WIDTH, HEIGHT)
    print("wrote %s (%d bytes, page ends at y=%d)" % (path, size, end_y))
    return 0


if __name__ == "__main__":
    sys.exit(main())
