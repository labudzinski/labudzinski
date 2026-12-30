#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Labudzinski.com — multicolour ANSI/ASCII New Year 2027 terminal card.

No third-party dependencies. Uses only terminal text and ANSI 256-colour codes.
Recommended terminal size: 170 columns x 70 rows.

Run:
    python3 newyear_2027_dominik_final.py

Options:
    --width 180   Render at a chosen width (minimum 150).
    --plain       Disable ANSI colours (useful for inspection).
    --no-clear    Do not clear the terminal before drawing.
"""
from __future__ import annotations

import argparse
import shutil
import sys

RESET = "\x1b[0m"
CLEAR = "\x1b[2J\x1b[H"
HIDE_CURSOR = "\x1b[?25l"
SHOW_CURSOR = "\x1b[?25h"

PALETTE = {
    "white": 255, "silver": 250, "dim": 240,
    "red": 196, "orange": 208, "gold": 220, "yellow": 226,
    "green": 46, "spring": 118, "cyan": 51, "ice": 159,
    "blue": 39, "deepblue": 27, "violet": 129,
    "magenta": 201, "pink": 213,
}

FONT = {
    'A': ('01110','10001','10001','11111','10001','10001','10001'),
    'B': ('11110','10001','10001','11110','10001','10001','11110'),
    'C': ('01111','10000','10000','10000','10000','10000','01111'),
    'D': ('11110','10001','10001','10001','10001','10001','11110'),
    'E': ('11111','10000','10000','11110','10000','10000','11111'),
    'F': ('11111','10000','10000','11110','10000','10000','10000'),
    'G': ('01111','10000','10000','10111','10001','10001','01111'),
    'H': ('10001','10001','10001','11111','10001','10001','10001'),
    'I': ('11111','00100','00100','00100','00100','00100','11111'),
    'J': ('00111','00010','00010','00010','10010','10010','01100'),
    'K': ('10001','10010','10100','11000','10100','10010','10001'),
    'L': ('10000','10000','10000','10000','10000','10000','11111'),
    'M': ('10001','11011','10101','10101','10001','10001','10001'),
    'N': ('10001','11001','11001','10101','10011','10011','10001'),
    'O': ('01110','10001','10001','10001','10001','10001','01110'),
    'P': ('11110','10001','10001','11110','10000','10000','10000'),
    'Q': ('01110','10001','10001','10001','10101','10010','01101'),
    'R': ('11110','10001','10001','11110','10100','10010','10001'),
    'S': ('01111','10000','10000','01110','00001','00001','11110'),
    'T': ('11111','00100','00100','00100','00100','00100','00100'),
    'U': ('10001','10001','10001','10001','10001','10001','01110'),
    'V': ('10001','10001','10001','10001','10001','01010','00100'),
    'W': ('10001','10001','10001','10101','10101','10101','01010'),
    'X': ('10001','10001','01010','00100','01010','10001','10001'),
    'Y': ('10001','10001','01010','00100','00100','00100','00100'),
    'Z': ('11111','00001','00010','00100','01000','10000','11111'),
}

DIGITS = {
    '0': ('01110','11011','11011','11011','11011','11011','01110'),
    '1': ('00100','01100','00100','00100','00100','00100','01110'),
    '2': ('01110','11011','00011','00110','01100','11000','11111'),
    '3': ('11110','00011','00011','01110','00011','00011','11110'),
    '4': ('00011','00111','01011','10011','11111','00011','00011'),
    '5': ('11111','11000','11000','11110','00011','00011','11110'),
    '6': ('00111','01100','11000','11110','11011','11011','01110'),
    '7': ('11111','00011','00110','00110','01100','01100','01100'),
    '8': ('01110','11011','11011','01110','11011','11011','01110'),
    '9': ('01110','11011','11011','01111','00011','00110','11100'),
}

RAINBOW = ["ice", "cyan", "blue", "violet", "magenta", "pink", "gold", "orange"]


def ansi(style: str | None) -> str:
    if style is None:
        return ""
    code = PALETTE[style]
    return f"\x1b[38;5;{code}m" if style == "dim" else f"\x1b[1;38;5;{code}m"


class Canvas:
    def __init__(self, width: int):
        self.width = width
        self.rows: list[list[tuple[str, str | None]]] = []

    def new_row(self) -> int:
        self.rows.append([(" ", None) for _ in range(self.width)])
        return len(self.rows) - 1

    def put(self, x: int, y: int, text: str, style: str | None = None) -> None:
        if not 0 <= y < len(self.rows):
            return
        for offset, char in enumerate(text):
            xx = x + offset
            if 0 <= xx < self.width:
                self.rows[y][xx] = (char, style)

    def render(self, color: bool = True) -> str:
        rendered = []
        for row in self.rows:
            pieces = []
            active = None
            for char, style in row:
                if color and style != active:
                    if active is not None:
                        pieces.append(RESET)
                    if style is not None:
                        pieces.append(ansi(style))
                    active = style
                pieces.append(char)
            if color and active is not None:
                pieces.append(RESET)
            rendered.append("".join(pieces).rstrip())
        return "\n".join(rendered)


def hline(c: Canvas, char: str = "-") -> None:
    y = c.new_row()
    c.put(0, y, "+" + char * (c.width - 2) + "+", "dim")


def framed_row(c: Canvas) -> int:
    y = c.new_row()
    c.put(0, y, "|", "dim")
    c.put(c.width - 1, y, "|", "dim")
    return y


def draw_block_text(c: Canvas, x: int, y: int, text: str,
                    styles: list[str], scale_x: int = 2, scale_y: int = 2) -> int:
    """Draw crisp block lettering from a 5x7 bitmap font using literal characters."""
    cursor = x
    letter_index = 0
    for char in text:
        if char == " ":
            cursor += 4 * scale_x
            continue
        glyph = FONT.get(char) or DIGITS.get(char)
        if glyph is None:
            continue
        style = styles[letter_index % len(styles)]
        for gy, pattern in enumerate(glyph):
            for gx, bit in enumerate(pattern):
                if bit == "1":
                    c.put(cursor + gx * scale_x, y + gy * scale_y,
                          "#" * scale_x, style)
                    if scale_y == 2:
                        c.put(cursor + gx * scale_x, y + gy * scale_y + 1,
                              "#" * scale_x, style)
        cursor += 6 * scale_x
        letter_index += 1
    return cursor - x - scale_x


def line_points(x0: int, y0: int, x1: int, y1: int):
    """Integer Bresenham line; every plotted point is a terminal character cell."""
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    error = dx + dy
    while True:
        yield x0, y0
        if x0 == x1 and y0 == y1:
            break
        twice = 2 * error
        if twice >= dy:
            error += dy
            x0 += sx
        if twice <= dx:
            error += dx
            y0 += sy


def draw_firework(c: Canvas, cx: int, cy: int, rx: int, ry: int,
                  palette: list[str], phase: int = 0) -> None:
    """Layered ANSI firework burst made entirely from terminal characters."""
    import math

    rays = 24
    glyphs = ".:+*x#"
    for index in range(rays):
        angle = (2 * math.pi * index / rays) + (phase * 0.035)
        length_factor = 0.78 if index % 4 == 1 else (0.9 if index % 5 == 2 else 1.0)
        ex = cx + round(math.cos(angle) * rx * length_factor)
        ey = cy + round(math.sin(angle) * ry * length_factor)
        points = list(line_points(cx, cy, ex, ey))
        ray_style = palette[(index + phase) % len(palette)]
        for step, (px, py) in enumerate(points[1:], start=1):
            if step == len(points) - 1:
                glyph = "*" if index % 3 else "+"
                style = "white" if index % 4 == 0 else palette[(index + phase + 1) % len(palette)]
            else:
                glyph = glyphs[min(len(glyphs) - 1, step * len(glyphs) // max(2, len(points)))]
                style = ray_style if step % 2 else palette[(index + phase + 2) % len(palette)]
            c.put(px, py, glyph, style)

    # A bright, multi-layered core and small sparks between the rays.
    c.put(cx, cy, "@", "white")
    c.put(cx - 1, cy, "*", "gold")
    c.put(cx + 1, cy, "*", "gold")
    for index in range(32):
        angle = 2 * math.pi * (index + 0.5) / 32
        px = cx + round(math.cos(angle) * rx * 0.62)
        py = cy + round(math.sin(angle) * ry * 0.62)
        if index % 2 == 0:
            c.put(px, py, "." if index % 4 else "+", palette[(index + phase) % len(palette)])


def draw_spark_field(c: Canvas, x0: int, x1: int, y0: int, y1: int) -> None:
    points = [
        (5, 5, ".", "ice"), (13, 17, "+", "gold"), (29, 4, "*", "cyan"),
        (44, 14, ".", "pink"), (58, 3, "+", "violet"), (71, 20, ".", "green"),
        (92, 3, "*", "gold"), (108, 16, ".", "ice"), (124, 5, "+", "magenta"),
        (145, 18, ".", "cyan"), (158, 7, "*", "orange"),
    ]
    for x, y, glyph, style in points:
        xx, yy = x0 + x, y0 + y
        if x0 < xx < x1 and y0 < yy < y1:
            c.put(xx, yy, glyph, style)


def compose(width: int) -> Canvas:
    c = Canvas(width)
    hline(c, "-")

    # Simple, bold masthead — no secondary slogan or extra copy.
    header_top = len(c.rows)
    for _ in range(9):
        framed_row(c)
    brand = "LABUDZINSKI"
    suffix = ".COM"
    brand_width = (len(brand) * 6 - 1) + 4 + (len(suffix) * 6 - 1)
    start_x = max(2, (width - brand_width) // 2)
    draw_block_text(c, start_x, header_top + 1, brand,
                    ["white", "white", "ice", "cyan", "blue", "violet", "magenta", "pink", "gold", "orange", "orange"], 1, 1)
    draw_block_text(c, start_x + len(brand) * 6 - 1 + 4, header_top + 1,
                    suffix, ["orange", "red", "magenta", "pink"], 1, 1)
    hline(c, "=")

    # Main stage: celebratory fireworks replace the Santa portrait entirely.
    stage_top = len(c.rows)
    stage_height = 51
    for _ in range(stage_height):
        framed_row(c)

    # Fireworks are drawn first; the clean central lettering is layered over them.
    draw_firework(c, 20, stage_top + 12, 12, 6,
                  ["cyan", "blue", "violet", "magenta", "pink"], 0)
    draw_firework(c, width - 21, stage_top + 12, 12, 6,
                  ["gold", "orange", "red", "pink", "magenta"], 2)
    draw_firework(c, 27, stage_top + 38, 13, 6,
                  ["green", "cyan", "ice", "blue", "violet"], 1)
    draw_firework(c, width - 28, stage_top + 38, 13, 6,
                  ["magenta", "violet", "blue", "cyan", "ice"], 3)
    draw_spark_field(c, 1, width - 1, stage_top, stage_top + stage_height)

    # The only greeting text: HAPPY / NEW YEAR / 2027.
    happy_width = (len("HAPPY") * 12) - 2
    new_year_width = (len("NEW") * 12 - 2) + 16 + (len("YEAR") * 12 - 2)
    year_width = 4 * 12 - 2
    happy_x = (width - happy_width) // 2
    new_year_x = (width - new_year_width) // 2
    year_x = (width - year_width) // 2

    draw_block_text(c, happy_x, stage_top + 5, "HAPPY",
                    ["white", "ice", "cyan", "blue", "violet"], 2, 2)
    draw_block_text(c, new_year_x, stage_top + 20, "NEW YEAR",
                    ["magenta", "pink", "red", "orange", "gold", "yellow", "green"], 2, 2)
    draw_block_text(c, year_x, stage_top + 35, "2027",
                    ["cyan", "violet", "magenta", "gold"], 2, 2)

    hline(c, "=")
    y = framed_row(c)
    c.put(2, y, "[dominik@labudzinski ~]$ ", "cyan")
    c.put(26, y, "█", "white")
    hline(c, "-")
    return c


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Labudzinski.com — ANSI/ASCII Happy New Year 2027 terminal card"
    )
    parser.add_argument("--plain", action="store_true", help="disable ANSI colours")
    parser.add_argument("--width", type=int, help="render at a chosen width (minimum 150)")
    parser.add_argument("--no-clear", action="store_true", help="do not clear terminal first")
    args = parser.parse_args()

    terminal = shutil.get_terminal_size((170, 70))
    width = args.width or min(terminal.columns, 200)
    if width < 150:
        print("Terminal jest za wąski. Ustaw co najmniej 150 kolumn; zalecane 170–190.")
        return 2

    canvas = compose(width)
    output = canvas.render(color=not args.plain)
    if len(canvas.rows) > terminal.lines and not args.width:
        print(
            f"Terminal ma {terminal.lines} wierszy, a grafika wymaga {len(canvas.rows)}. "
            "Zwiększ wysokość terminala.",
            file=sys.stderr,
        )
        return 2

    if not args.plain and sys.stdout.isatty():
        try:
            if not args.no_clear:
                sys.stdout.write(CLEAR)
            sys.stdout.write(HIDE_CURSOR + output + "\n")
            sys.stdout.flush()
            input("\nNaciśnij Enter, aby zakończyć... ")
        except (EOFError, KeyboardInterrupt):
            pass
        finally:
            sys.stdout.write(RESET + SHOW_CURSOR + "\n")
            sys.stdout.flush()
    else:
        sys.stdout.write(output + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
