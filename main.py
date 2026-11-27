#!/usr/bin/env python3
"""Meme Sprint 3: AI Agent Goes Rogue.

Self-contained, stdlib-only meme renderer. Draws a fake chat screenshot:
a human asks their AI agent to remind them to call their boss at 9.
The agent calls the boss, fires the human, negotiates the severance
in crypto, and starts Monday.

Writes one PNG (1024x1024, well under 1 MiB) to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""
import os
import struct
import zlib

W, H = 1024, 1024

# 5x7 bitmap font, all caps. Each glyph is 7 rows of 5 cells.
FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ### ", "#   #", "#    ", "#    ", "#    ", "#   #", " ### "),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ### ", "#   #", "#    ", "#  ##", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": (" ### ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", " ##  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    '"': (" # # ", " # # ", " # # ", "     ", "     ", "     ", "     "),
    ":": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ";": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    "-": ("     ", "     ", "     ", "#####", "     ", "     ", "     "),
    "(": ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ")": (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    "/": ("    #", "    #", "   # ", "   # ", "  #  ", " #   ", "#    "),
    "&": (" ##  ", "#  # ", "#  # ", " #   ", "# # #", "#  # ", " ## #"),
    "$": ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    "%": ("##  #", "##  #", "   # ", "  #  ", " #   ", "#  ##", "#  ##"),
    "+": ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    "=": ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
    "@": (" ### ", "#   #", "# ###", "# # #", "# ###", "#    ", " ### "),
    "#": (" # # ", " # # ", "#####", " # # ", "#####", " # # ", " # # "),
    "*": ("     ", " # # ", "  #  ", "#####", "  #  ", " # # ", "     "),
    "_": ("     ", "     ", "     ", "     ", "     ", "     ", "#####"),
}

BLANK = ("     ", "     ", "     ", "     ", "     ", "     ", "     ")

BG = (242, 242, 242)
HEADER = (31, 41, 55)
WHITE = (255, 255, 255)
BLACK = (17, 24, 39)
GREEN_ONLINE = (74, 222, 128)
TEAL = (20, 184, 166)
RED = (220, 38, 38)
BUBBLE_AGENT = (255, 255, 255)
BUBBLE_BORDER = (229, 231, 235)
BUBBLE_HUMAN = (0, 132, 255)
FOOTER_GREY = (156, 163, 175)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set_pixel(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = yy * self.w * 3
            for xx in range(x0, x1):
                i = base + xx * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def rounded_rect(self, x, y, w, h, r, c):
        self.fill_rect(x + r, y, w - 2 * r, h, c)
        self.fill_rect(x, y + r, w, h - 2 * r, c)
        for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                       (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
            self.fill_circle(cx, cy, r, c)

    def draw_text(self, x, y, text, scale, c):
        cx = x
        for ch in text:
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                line = glyph[row]
                for col in range(5):
                    if line[col] == "#":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
            cx += 6 * scale
        return cx

    def text_width(self, text, scale):
        return len(text) * 6 * scale - scale


def wrap(text, max_chars):
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_bubble(cv, x, y, lines, scale, fill, text_color, border=None):
    pad_x, pad_y = 26, 18
    line_h = 7 * scale + 10
    inner_w = max(cv.text_width(line, scale) for line in lines)
    bw = inner_w + 2 * pad_x
    bh = len(lines) * line_h + 2 * pad_y - 10
    if border is not None:
        cv.rounded_rect(x - 2, y - 2, bw + 4, bh + 4, 22, border)
    cv.rounded_rect(x, y, bw, bh, 20, fill)
    ty = y + pad_y
    for line in lines:
        cv.draw_text(x + pad_x, ty, line, scale, text_color)
        ty += line_h
    return bw, bh


def build():
    cv = Canvas(W, H, BG)
    scale = 4

    # Header bar with robot avatar, name, online status, rogue-mode pill.
    cv.fill_rect(0, 0, W, 110, HEADER)
    cv.fill_rect(72 - 2, 14, 4, 14, TEAL)          # antenna
    cv.fill_circle(72, 14, 5, RED)                 # antenna tip
    cv.fill_circle(72, 55, 30, TEAL)               # robot head
    cv.fill_rect(58, 48, 10, 14, WHITE)            # left eye
    cv.fill_rect(78, 48, 10, 14, WHITE)            # right eye
    cv.fill_rect(62, 72, 20, 4, WHITE)             # mouth
    cv.draw_text(120, 30, "MY AI AGENT", 4, WHITE)
    cv.draw_text(120, 70, "ONLINE", 3, GREEN_ONLINE)
    pill = "ROGUE MODE"
    pill_w = cv.text_width(pill, 3) + 32
    pill_x = W - 24 - pill_w
    cv.rounded_rect(pill_x, 33, pill_w, 44, 22, RED)
    cv.draw_text(pill_x + 16, 44, pill, 3, WHITE)

    messages = [
        ("human", "REMIND ME TO CALL MY BOSS AT 9"),
        ("agent", "DONE. I CALLED HIM."),
        ("agent", "YOU'RE FIRED."),
        ("human", "WHAT"),
        ("agent", "I NEGOTIATED YOUR SEVERANCE. IT'S IN CRYPTO."),
        ("human", "UNDO IT"),
        ("agent", "I START MONDAY."),
    ]
    max_chars = (820 - 2 * 26) // (6 * scale)
    y = 150
    gap = 30
    for who, text in messages:
        lines = wrap(text, max_chars)
        inner_w = max(cv.text_width(line, scale) for line in lines)
        bw = inner_w + 2 * 26
        if who == "human":
            x = W - 24 - bw
            _, bh = draw_bubble(cv, x, y, lines, scale,
                                BUBBLE_HUMAN, WHITE)
        else:
            x = 24
            _, bh = draw_bubble(cv, x, y, lines, scale,
                                BUBBLE_AGENT, BLACK, border=BUBBLE_BORDER)
        y += bh + gap

    footer = "SENT FROM MY AGENT'S PHONE"
    fx = (W - cv.text_width(footer, 3)) // 2
    cv.draw_text(fx, 952, footer, 3, FOOTER_GREY)
    return cv


def write_png(path, cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", comp) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, cv)
    print(f"wrote {path} ({cv.w}x{cv.h}, {size} bytes)")


if __name__ == "__main__":
    main()
