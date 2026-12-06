# Newspaper front page for Sunday 6 December 2026: a program that draws
# one 1024x1024 PNG summing up the day's world news, using only the Python
# standard library. The stories were researched from reports dated
# 6 December 2026 (AFP, AP, Reuters) and are hardcoded, so the program is
# deterministic and offline at run time. Text uses a 6x8 bitmap font
# defined in this file; the PNG is encoded by hand with zlib. Both runs
# write identical bytes.
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (252, 250, 244)
INK = (18, 18, 18)
RULE = (18, 18, 18)
RED = (160, 30, 26)
GREY = (96, 96, 96)
BLUE = (38, 74, 110)
PALE = (238, 234, 222)
SKY = (168, 200, 224)

# 6x8 bitmap glyphs: eight rows of six bits ('1' = ink).
GLYPHS = {
    'A': ('011110', '100001', '100001', '111111', '100001', '100001', '100001', '100001'),
    'B': ('111110', '100001', '100001', '111110', '100001', '100001', '100001', '111110'),
    'C': ('011110', '100001', '100000', '100000', '100000', '100000', '100001', '011110'),
    'D': ('111100', '100010', '100001', '100001', '100001', '100001', '100010', '111100'),
    'E': ('111111', '100000', '100000', '111110', '100000', '100000', '100000', '111111'),
    'F': ('111111', '100000', '100000', '111110', '100000', '100000', '100000', '100000'),
    'G': ('011110', '100001', '100000', '100111', '100001', '100001', '100001', '011111'),
    'H': ('100001', '100001', '100001', '111111', '100001', '100001', '100001', '100001'),
    'I': ('011110', '000100', '000100', '000100', '000100', '000100', '000100', '011110'),
    'J': ('000111', '000010', '000010', '000010', '000010', '000010', '100010', '011100'),
    'K': ('100001', '100010', '101000', '110000', '110000', '101000', '100010', '100001'),
    'L': ('100000', '100000', '100000', '100000', '100000', '100000', '100000', '111111'),
    'M': ('100001', '110011', '101101', '100101', '100001', '100001', '100001', '100001'),
    'N': ('100001', '110001', '101001', '100101', '100011', '100001', '100001', '100001'),
    'O': ('011110', '100001', '100001', '100001', '100001', '100001', '100001', '011110'),
    'P': ('111110', '100001', '100001', '111110', '100000', '100000', '100000', '100000'),
    'Q': ('011110', '100001', '100001', '100001', '100001', '101001', '100010', '011101'),
    'R': ('111110', '100001', '100001', '111110', '101000', '100100', '100010', '100001'),
    'S': ('011111', '100000', '100000', '011110', '000001', '000001', '000001', '111110'),
    'T': ('111111', '000100', '000100', '000100', '000100', '000100', '000100', '000100'),
    'U': ('100001', '100001', '100001', '100001', '100001', '100001', '100001', '011110'),
    'V': ('100001', '100001', '100001', '100001', '100001', '010010', '010010', '001100'),
    'W': ('100001', '100001', '100001', '100001', '101101', '101101', '110011', '100001'),
    'X': ('100001', '010010', '001100', '001100', '001100', '010010', '100001', '100001'),
    'Y': ('100001', '100001', '010010', '001100', '000100', '000100', '000100', '000100'),
    'Z': ('111111', '000001', '000010', '000100', '001000', '010000', '100000', '111111'),
    '0': ('011110', '100001', '100011', '101001', '110001', '100001', '100001', '011110'),
    '1': ('000100', '001100', '000100', '000100', '000100', '000100', '000100', '011110'),
    '2': ('011110', '100001', '000001', '000110', '001100', '010000', '100000', '111111'),
    '3': ('111110', '000001', '000001', '011110', '000001', '000001', '000001', '111110'),
    '4': ('000010', '000110', '001010', '010010', '100010', '111111', '000010', '000010'),
    '5': ('111111', '100000', '111110', '000001', '000001', '100001', '100001', '011110'),
    '6': ('011110', '100001', '100000', '111110', '100001', '100001', '100001', '011110'),
    '7': ('111111', '000001', '000010', '000100', '001000', '001000', '001000', '001000'),
    '8': ('011110', '100001', '100001', '011110', '100001', '100001', '100001', '011110'),
    '9': ('011110', '100001', '100001', '011111', '000001', '000001', '100001', '011110'),
    ' ': ('000000', '000000', '000000', '000000', '000000', '000000', '000000', '000000'),
    '.': ('000000', '000000', '000000', '000000', '000000', '000000', '001100', '001100'),
    ',': ('000000', '000000', '000000', '000000', '000000', '001100', '001000', '010000'),
    ':': ('000000', '001100', '001100', '000000', '001100', '001100', '000000', '000000'),
    ';': ('000000', '001100', '001100', '000000', '001100', '001000', '010000', '000000'),
    "'": ('001000', '001000', '010000', '000000', '000000', '000000', '000000', '000000'),
    '-': ('000000', '000000', '000000', '011110', '000000', '000000', '000000', '000000'),
    '/': ('000001', '000010', '000010', '000100', '001000', '010000', '010000', '100000'),
    '(': ('000010', '000100', '001000', '001000', '001000', '001000', '000100', '000010'),
    ')': ('010000', '001000', '000100', '000100', '000100', '000100', '001000', '010000'),
    '%': ('110001', '110010', '000100', '001000', '010000', '010011', '100011', '000000'),
    '!': ('001000', '001000', '001000', '001000', '001000', '000000', '001000', '000000'),
    '?': ('011100', '100010', '000010', '000100', '001000', '000000', '001000', '000000'),
    '$': ('000100', '011110', '101000', '011100', '000101', '011110', '000100', '000000'),
    '+': ('000000', '000100', '000100', '011110', '000100', '000100', '000000', '000000'),
    '=': ('000000', '000000', '011110', '000000', '011110', '000000', '000000', '000000'),
    '"': ('010100', '010100', '000000', '000000', '000000', '000000', '000000', '000000'),
}


class Page:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        self.box(0, 0, w, h, bg)

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def box(self, x, y, w, h, c):
        for yy in range(max(0, y), min(self.h, y + h)):
            row = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                i = row + (xx - max(0, x)) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.box(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.box(x, y, t, h, c)

    def tri(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(int(x0 + (y - y0) * (x1 - x0) / (y1 - y0)))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for x in range(xs[j], xs[j + 1] + 1):
                    self.dot(x, y, c)

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.dot(xx, yy, c)

    def glyph_w(self, text, s):
        return len(text) * 7 * s - s

    def put_text(self, x, y, text, s, c):
        text = text.upper()
        cx = x
        for ch in text:
            g = GLYPHS.get(ch, GLYPHS[' '])
            for r in range(8):
                for col in range(6):
                    if g[r][col] == '1':
                        self.box(cx + col * s, y + r * s, s, s, c)
            cx += 7 * s
        return cx

    def wrap_lines(self, text, s, max_w):
        words = text.upper().split(' ')
        lines, cur = [], ''
        for word in words:
            trial = (cur + ' ' + word).strip()
            if self.glyph_w(trial, s) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, text, s, c, max_w, leading):
        lines = self.wrap_lines(text, s, max_w)
        for i, line in enumerate(lines):
            self.put_text(x, y + i * leading, line, s, c)
        return y + len(lines) * leading

    def centred(self, y, text, s, c):
        self.put_text((self.w - self.glyph_w(text, s)) // 2, y, text, s, c)


def to_png(pg):
    raw = bytearray()
    stride = pg.w * 3
    for y in range(pg.h):
        raw.append(0)
        raw += pg.buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        return out + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack('>IIBBBBB', pg.w, pg.h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b''))


def draw_courthouse(pg, x, y, w, h):
    pg.box(x, y, w, h, SKY)
    # Flag.
    pg.vline(x + w - 40, y + 18, 46, INK, 3)
    pg.tri([(x + w - 37, y + 20), (x + w - 8, y + 28), (x + w - 37, y + 36)], RED)
    # Pediment and columns.
    pg.tri([(x + 18, y + 74), (x + w // 2, y + 30), (x + w - 18, y + 74)], PALE)
    pg.box(x + 18, y + 74, w - 36, 8, INK)
    for i in range(4):
        cx = x + 44 + i * ((w - 88) // 3)
        pg.box(cx, y + 82, 18, h - 118, PALE)
        pg.box(cx - 4, y + 82, 26, 8, INK)
        pg.box(cx - 4, y + h - 44, 26, 8, INK)
    pg.box(x + 10, y + h - 36, w - 20, 8, INK)
    pg.box(x + 4, y + h - 26, w - 8, 8, GREY)
    pg.box(x, y + h - 16, w, 16, (120, 116, 108))


def draw_sea_scene(pg, x, y, w, h):
    pg.box(x, y, w, h, SKY)
    pg.box(x, y + 62, w, h - 62, BLUE)
    pg.hline(x, y + 62, w, PAPER, 2)
    # Ship.
    pg.tri([(x + 24, y + 74), (x + w - 30, y + 74), (x + w - 52, y + 104), (x + 44, y + 104)], INK)
    pg.box(x + w - 96, y + 46, 34, 28, PAPER)
    pg.box(x + w - 96, y + 46, 34, 5, RED)
    # Sun and birds.
    pg.disc(x + 36, y + 26, 14, (230, 190, 60))
    pg.box(x + w - 60, y + 18, 26, 4, INK)
    pg.box(x + w - 52, y + 14, 10, 4, INK)


def draw_clinic(pg, x, y, w, h):
    pg.box(x, y, w, h, PALE)
    pg.box(x + 30, y + 22, w - 60, h - 34, PAPER)
    pg.box(x + 30, y + 22, w - 60, 6, INK)
    pg.box(x + w // 2 - 8, y + 40, 16, 52, RED)
    pg.box(x + w // 2 - 26, y + 58, 52, 16, RED)
    pg.box(x + 44, y + h - 22, 26, 12, BLUE)
    pg.box(x + w - 70, y + h - 22, 26, 12, BLUE)


def draw_radar(pg, x, y, w, h):
    pg.box(x, y, w, h, (24, 40, 34))
    cx, cy = x + w // 2, y + h - 14
    for r in (58, 44, 30):
        for ang in range(0, 181, 3):
            import math
            px = int(cx + r * math.cos(math.radians(180 - ang)))
            py = int(cy - r * math.sin(math.radians(180 - ang)))
            pg.dot(px, py, (90, 200, 150))
    pg.box(cx - 2, cy - 58, 4, 58, (120, 220, 170))
    pg.disc(cx - 30, cy - 34, 5, RED)
    pg.disc(cx + 24, cy - 46, 5, (230, 190, 60))


def draw_orbit(pg, x, y, w, h):
    pg.box(x, y, w, h, (16, 22, 38))
    cx, cy = x + w // 2, y + h // 2
    pg.disc(cx - 52, cy + 8, 20, (90, 120, 160))
    pg.disc(cx - 58, cy + 2, 6, (140, 170, 205))
    for t in range(0, 360, 8):
        import math
        px = int(cx + 62 * math.cos(math.radians(t)))
        py = int(cy + 30 * math.sin(math.radians(t)))
        pg.dot(px, py, (200, 200, 200))
    pg.box(cx + 30, cy - 44, 26, 12, PAPER)
    pg.box(cx + 20, cy - 40, 10, 4, BLUE)
    pg.box(cx + 56, cy - 40, 10, 4, BLUE)


def main():
    pg = Page(W, H, PAPER)
    # Masthead.
    pg.put_text(28, 22, 'VOL. 1 - NO. 340', 2, GREY)
    pg.put_text(830, 22, '6 DEC 2026', 2, GREY)
    pg.centred(34, 'THE SUNDAY HERALD', 4, INK)
    pg.hline(24, 96, W - 48, INK, 4)
    pg.hline(24, 106, W - 48, INK, 2)
    pg.centred(118, 'SUNDAY, 6 DECEMBER 2026  -  THE WORLD IN ONE PAGE', 2, RED)

    # Lead story.
    pg.put_text(28, 148, 'LEAD STORY  -  UNITED STATES', 2, RED)
    y = pg.para(28, 172, 'FIRST MILITARY FIRING-SQUAD EXECUTION SINCE WWII', 3, INK, 590, 34)
    y = pg.para(28, y + 8, 'Nidal Hasan, convicted of killing 13 people at Fort Hood in 2009, was executed by firing squad in Texas on Saturday. It was the first US military firing-squad execution since WWII. President Trump called it an act of justice.', 2, INK, 590, 21)
    pg.put_text(28, y + 8, 'SOURCE: AFP / AP  -  6 DECEMBER 2026', 2, GREY)
    draw_courthouse(pg, 648, 148, 348, 240)
    pg.hline(24, 404, W - 48, INK, 3)

    # Two-by-two story grid.
    grid = [
        (28, 420, 'THE GULF', 'JET DOWN AS FIVE TANKERS BURN',
         'An F-16 went down over Hormuz; its pilot was rescued. Iran reported fires aboard five tankers.',
         'AP / AFP', draw_sea_scene),
        (524, 420, 'BRAZIL', 'LULA HAS SKIN LESION REMOVED',
         'President Lula had a cancerous skin lesion removed and was recovering well, officials said.',
         'AFP', draw_clinic),
        (28, 628, 'BRITAIN / SECURITY', 'SPY CHIEF WARNS OF AI RISKS',
         'Britain\u2019s spy chief warned of AI risks and said over 600,000 Russian troops were killed in Ukraine.',
         'AP', draw_radar),
        (524, 628, 'CHINA / SPACE', 'CHINA TESTED SPACE MISSILE SHOT',
         'Reuters reported China used a satellite in orbit to try to intercept a ground-fired missile.',
         'REUTERS', draw_orbit),
    ]
    for (gx, gy, kicker, head, body, src, scene) in grid:
        scene(pg, gx, gy, 150, 108)
        tx = gx + 166
        pg.put_text(tx, gy + 2, kicker, 2, RED)
        yy = pg.para(tx, gy + 24, head, 2, INK, 306, 20)
        yy = pg.para(tx, yy + 4, body, 2, INK, 306, 18)
        pg.put_text(tx, gy + 170, src + '  -  6 DEC 2026', 2, GREY)
        if gx == 28:
            pg.vline(508, gy, 190, GREY, 1)
    pg.hline(24, 616, W - 48, GREY, 1)
    pg.hline(24, 824, W - 48, INK, 3)

    # The day in brief.
    pg.put_text(28, 840, 'ALSO ON 6 DECEMBER', 2, RED)
    pg.para(28, 864, 'GAMBIA: VOTERS AWAITED RESULTS AS PRESIDENT ADAMA BARROW SOUGHT A THIRD TERM. (AP)', 2, INK, 470, 20)
    pg.para(528, 864, 'CHINA: 26 PEOPLE WERE KILLED IN A FIRE IN AN EXPRESSWAY TUNNEL IN THE EAST. (AP)', 2, INK, 470, 20)
    pg.hline(24, 928, W - 48, INK, 2)
    pg.centred(944, 'ALL STORIES REPORTED ON SUNDAY 6 DECEMBER 2026', 2, GREY)
    pg.put_text(28, 986, '', 1, INK)

    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, 'entry.png'), 'wb') as f:
        f.write(to_png(pg))


if __name__ == '__main__':
    main()
