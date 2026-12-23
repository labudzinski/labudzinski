#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Labudzinski.com — holiday ANSI terminal card.

The Santa portrait is embedded as character data (ASCII glyphs + ANSI colors).
No image files, Pillow, or third-party packages are used at runtime.
Python 3.9+. Recommended terminal: 160 columns x 70 rows, UTF-8 + ANSI.
Run: python3 christmas_terminal_dominik.py
Options: --plain, --width N, --no-clear.
"""
from __future__ import annotations

import argparse
import shutil
import sys
import textwrap

RESET = "\x1b[0m"
WHITE = "\x1b[97m"
RED = "\x1b[91m"
DIM = "\x1b[90m"
BOLD = "\x1b[1m"
CLEAR = "\x1b[2J\x1b[H"
HIDE_CURSOR = "\x1b[?25l"
SHOW_CURSOR = "\x1b[?25h"

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00110", "00110"),
}

SANTA_CHARS = (
    '                                                                                ',
    '                             +############                                      ',
    '         #               ######################+                                ',
    '      +++#+++         #######       ++############+              ++##+          ',
    '       ####+       #####++##    #####################            ++#+#          ',
    '      #  # +#    +###   #### #######   +##########+#####           +            ',
    '         +      ###+   +### ##+     +#####+    #####+++##+                      ',
    '                ###    ###+      #####    ################+               +     ',
    '    ++         ####   ###+      ##   +#######################+         +  #  +  ',
    '    ++      +######+ ##       ##+  ############################        +++#+++  ',
    '          ######### +#     ###+ +###################+++++#######       +++#+++  ',
    '        +#+###+###+      ###  +##############++   +++#++    +####      +  #  +  ',
    '        ###### ###     +#+ +####+#########    ++###########+  +##               ',
    '         ####+ ##    ##  +###++########+   +#################+ ##               ',
    '        #####  ##       +++##########+   ++###################+ +      +        ',
    '  ++   #####+  #+     ++####+#######     ##++++++++++++###+#+##+++     #+       ',
    '      +#####   #    +#####+#######    ++##             +++     + +#             ',
    '      #####+  ##  +++++++######+   +##++++             +##     +  #             ',
    '      #+##+  ##  +   +######+   ++     + ++           + ####     #         +#   ',
    '      # +#  #+   +  ###+     +###+   ++###++     +++++#######   ++         ++   ',
    '      + ++         ##+    +###### ++  ++###########+ +#+     +++                ',
    '     ++++ +       ##    ####+### +##+   ++#####+++++######+#+###                ',
    '   ##########     #+  ###   +## +###+#         +##########+#####  +#            ',
    ' +############     #+ +   +##++####+######++##########++    +#######    ++      ',
    ' #############      +++#####++####++##+###########++    +##+   +##+   +#+##+    ',
    ' ##+#######++#   +++#####+ +####+ ####++  +++++    +#####++#++        #+  ##    ',
    '  ##++++++#+#     ###+++  ####  +#######++     +####++####+######++   #+  +#+   ',
    '   +++++++ +             ###+ +####+########+###+#################+  ##   ##    ',
    '                  ++++    #+ +###++#####+######+##############++##+ ##   +#+    ',
    '             ++########## ++  ## ####+ ######++#################++ ##     +     ',
    '            +++########+++    #++## ++####+++####++#+###########  ############  ',
    '  +#      #################+    +#  ####++#####+###++#########+ #######++ ++### ',
    '        #####++ ##############+  #  ####+##+ +####+######++##+ ####  +###++   + ',
    '      +##+          + ##########    ## +##  ############++##+ ###++############ ',
    '     ###              +  +#######+  ## +##  #+###+++###+++++ +##+#####+++    +# ',
    '   ##      +#####++   +     +##+###+ +   #+   ##+ ###+  ###++######++#######++  ',
    '  #+   ###+++   +  ++ ####    +#+  ##     ++  +## ## +###+ #######+#####++##### ',
    '    +##   +##            ###    ##              +   +#### ##########+ +##+   +  ',
    '   ##+  +##########        ##+   +#+         ####+++####+ # ##+#++    +######+  ',
    ' +#   +################+     ##    #     ####### #######  # +#++          ++#+  ',
    '     +##+ ++######+#######+    ++      ###### ## #######  ++  +        +++ +    ',
    '    ##            +###########      ###+#### ##+ ########  ++    ++++#+         ',
    '   ##  +      #####+#######+ ++# ####++####  ##  #####+##+       #      ++##    ',
    '  ++  +     +###   ####     +#+#####  ####   ### ##+######      ##      #####   ',
)

SANTA_COLORS = (
    '                                                                                ',
    '                             RRRRRRRRRRRRR                                      ',
    '         W               RRRRRRRRRRRRRRRRRRRRRRR                                ',
    '      WWWWWWW         RRRRRRR       RRRRRRRRRRRRRRR              WWWWW          ',
    '       WWWWW       RRRRRRRRR    RRRRRRRRRRRRRRRRRRRRR            WWWWW          ',
    '      W  W WW    RRRR   RRRR RRRRRRR   RRRRRRRRRRRRRRRRR           W            ',
    '         W      RRRR   RRRR RRR     RRRRRRR    WWWWWWRRRRR                      ',
    '                RRR    RRRR      RRRRR    WWWWWWWWWWWWWWWWR               W     ',
    '    WW         RRRR   RRRR      RR   WWWWWWWWWWWWWWWWWWWWWWWWW         W  W  W  ',
    '    WW      RRRRRRRR RR       RRR  WWWWWWWWWWWWWWWWWWWWWWWWWWWW        WWWWWWW  ',
    '          RRRRRRRRR RR     RRRR WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW       WWWWWWW  ',
    '        RRRRRRRRRRR      RRR  WWWWWWWWWWWWWWWWW   WWWWWW    WWWWW      W  W  W  ',
    '        RRRRRR RRR     RRR WWWWWWWWWWWWWWW    WWWWWWWWWWWWWW  WWW               ',
    '         RRRRR RR    RR  WWWWWWWWWWWWWWW   WWWWWWWWWWWWWWWWWWW WW               ',
    '        RRRRR  RR       WWWWWWWWWWWWWW   WWWWWWWWWWWWWWWWWWWWWW W      W        ',
    '  WW   RRRRRR  RR     WWWWWWWWWWWWWW     WWWWWWWWWWWWWWWWWWWWWWWWW     WW       ',
    '      RRRRRR   R    WWWWWWWWWWWWWW    WWWW             WWW     W WW             ',
    '      RRRRRR  RR  WWWWWWWWWWWWWW   WWWWWWW             WWW     W  W             ',
    '      RRRRR  RR  W   WWWWWWWW   WW     W WW           W WWWW     W         WW   ',
    '      R RR  RR   W  WWWW     WWWWW   WWWWWWW     WWWWWWWWWWWW   WW         WW   ',
    '      R RR         WWW    WWWWWWW WW  WWWWWWWWWWWWWW WWW     WWW                ',
    '     WWWR R       WW    WWWWWWWW WWWW   WWWWWWWWWWWWWWWWWWWWWWWW                ',
    '   WWWWWWWWWW     WW  WWW   WWW WWWWWW         WWWWWWWWWWWWWWWWW  WW            ',
    ' WWWWWWWWWWWWW     WW W   WWWWWWWWWWWWWWWWWWWWWWWWWWWWWW    WWWWWWWW    WW      ',
    ' WWWWWWWWWWWWW      WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW    WWWW   WWWW   WWWWWW    ',
    ' WWWWWWWWWWWWW   WWWWWWWWW WWWWWW WWWWWW  WWWWW    WWWWWWWWWWW        WW  WW    ',
    '  WWWWWWWWWWW     WWWWWW  WWWW  WWWWWWWWWW     WWWWWWWWWWWWWWWWWWWW   WW  WWW   ',
    '   WWWWWWW W             WWWW WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW  WW   WW    ',
    '                  RRRR    WW WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW WW   WWW    ',
    '             RRRRRRRRRRRR RW  WW WWWWW WWWWWWWWWWWWWWWWWWWWWWWWWWW WW     W     ',
    '            RRRRRRRRRRRRRR    WWWWW WWWWWWWWWWWWWWWWWWWWWWWWWWWW  WWWWWWWWWWWW  ',
    '  WW      RRRRRRRRRRRRRRRRRR    WW  WWWWWWWWWWWWWWWWWWWWWWWWWWW WWWWWWWWW WWWWW ',
    '        RRRRRRR RRRRRRRRRRRRRRR  W  WWWWWWWW WWWWWWWWWWWWWWWWW WWWW  WWWWWW   W ',
    '      RRRR          R RRRRRRRRRR    WW WWW  WWWWWWWWWWWWWWWWW WWWWWWWWWWWWWWWWW ',
    '     RRR              R  RRRRRRRRR  WW WWW  WWWWWWWWWWWWWWWW WWWWWWWWWWWW    WW ',
    '   RR      RRRRRRRR   R     RRRRRRRR W   WW   WWW WWWW  WWWWWWWWWWWWWWWWWWWWWW  ',
    '  RR   RRRRRR   R  RR RRRR    RRR  RR     WW  WWW WW WWWWW WWWWWWWWWWWWWWWWWWWW ',
    '    RRR   RRR            RRR    RR              W   WWWWW WWWWWWWWWWW WWWW   W  ',
    '   RRR  RRRRRRRRRRR        RRR   RRR         RRRRRRWWWWWW W WWWWWW    WWWWWWWW  ',
    ' RR   RRRRRRRRRRRRRRRRRR     RR    R     RRRRRRR WWWWWWW  W WWWW          WWWW  ',
    '     RRRR RRRRRRRRRRRRRRRRR    RR      RRRRRR RR WWWWWWW  WW  W        WWW W    ',
    '    RR            RRRRRRRRRRRR      RRRRRRRR RRR WWWWWWWW  WW    WWWWWW         ',
    '   RR  R      RRRRRRRRRRRRRR RRR RRRRRRRRRR  RR  WWWWWWWWW       W      RRRR    ',
    '  RR  R     RRRR   RRRR     RRRRRRRR  RRRR   RRR WWWWWWWWW      WW      RRRRR   ',
)


WISHES = (
    "Na 2027 rok mam jedno, nieco egoistyczne życzenie. Chciałbym mieć zdecydowanie mniej pracy przy DataLeakTracker.org.",
    "Chciałbym, żeby dane pozostawały w bazach danych, systemy były bezpieczne, a ludzie odpowiedzialni za ich bezpieczeństwo nie musieli płacić za to własnym zdrowiem i relacjami rodzinnymi.",
    "Moim koleżankom i kolegom z pracy, klientom, przyjaciołom, znajomym i całej branży IT życzę spokojnych Świąt. Spędźcie je z ludźmi, z którymi chcecie być i choć przez kilka dni zapomnijcie o pracy i o tym wszystkim co spędza nam sen z powiek.",
    "Oby nadchodzący nowy rok nie wpisał się w przepowiednie filozofów IT i był zwyczajnie bardziej spokojny i bezpieczny.",
)

class Canvas:
    def __init__(self, width: int):
        self.width = width
        self.rows: list[list[tuple[str, str | None]]] = []

    def new_row(self) -> int:
        self.rows.append([(" ", None) for _ in range(self.width)])
        return len(self.rows) - 1

    def put(self, x: int, y: int, text: str, style: str | None = None):
        if not (0 <= y < len(self.rows)):
            return
        for i, char in enumerate(text):
            xx = x + i
            if 0 <= xx < self.width:
                self.rows[y][xx] = (char, style)

    def block_text(self, x: int, y: int, text: str, style: str) -> int:
        cursor = x
        accents = {"Ł": ("L", (2, 3, "/")), "Ś": ("S", (2, -1, "'")), "Ą": ("A", (3, 7, ","))}
        for char in text:
            base, accent = accents.get(char, (char, None))
            glyph = FONT.get(base, FONT["!"])
            for gy, pattern in enumerate(glyph):
                for gx, bit in enumerate(pattern):
                    if bit == "1":
                        self.put(cursor + gx, y + gy, "#", style)
            if accent:
                ax, ay, mark = accent
                self.put(cursor + ax, y + ay, mark, style)
            cursor += 6
        return cursor - x - 1

    def render(self, color: bool = True) -> str:
        codes = {"white": WHITE, "red": RED, "dim": DIM, "bold": BOLD}
        output = []
        for row in self.rows:
            parts = []
            active = None
            for char, style in row:
                if color and style != active:
                    if active is not None:
                        parts.append(RESET)
                    if style is not None:
                        parts.append(codes[style])
                    active = style
                parts.append(char)
            if color and active is not None:
                parts.append(RESET)
            output.append("".join(parts).rstrip())
        return "\n".join(output)


def border(c: Canvas, char: str = "-"):
    y = c.new_row()
    c.put(0, y, "+" + char * (c.width - 2) + "+", "dim")


def frame_row(c: Canvas, text: str = "", style: str = "white"):
    y = c.new_row()
    c.put(0, y, "|", "dim")
    c.put(1, y, text[:c.width - 2], style)
    c.put(c.width - 1, y, "|", "dim")
    return y


def draw_santa(c: Canvas, x: int, y: int):
    for dy, (chars, color_row) in enumerate(zip(SANTA_CHARS, SANTA_COLORS)):
        for dx, (char, color) in enumerate(zip(chars, color_row)):
            if char == " " or color == " ":
                continue
            c.put(x + dx, y + dy, char, "red" if color == "R" else "white")


def compose(width: int) -> Canvas:
    c = Canvas(width)
    border(c, "-")

    # Large centered masthead, white LABUDZINSKI and red .COM.
    brand, suffix = "LABUDZINSKI", ".COM"
    brand_w, suffix_w = len(brand) * 6 - 1, len(suffix) * 6 - 1
    start = (width - (brand_w + suffix_w + 4)) // 2
    header_y = len(c.rows)
    for _ in range(7):
        frame_row(c)
    c.block_text(start, header_y, brand, "white")
    c.block_text(start + brand_w + 4, header_y, suffix, "red")

    tagline = "//  UNIX  /  SECURITY  /  UNDERGROUND IT  //"
    frame_row(c, " " * ((width - len(tagline)) // 2 - 1) + tagline, "dim")
    border(c, "=")

    # Left: 80x44 character portrait. Right: large two-line holiday greeting.
    panel_top = len(c.rows)
    panel_height = len(SANTA_CHARS)
    left_width = 83
    divider_x = left_width + 1
    right_x = divider_x + 3
    right_width = width - right_x - 2
    for _ in range(panel_height):
        frame_row(c)
    santa_x = 2
    draw_santa(c, santa_x, panel_top)
    for y in range(panel_top, panel_top + panel_height):
        c.put(divider_x, y, "|", "dim")

    g1, g2 = "WESOŁYCH", "ŚWIĄT!"
    g1w, g2w = len(g1) * 6 - 1, len(g2) * 6 - 1
    title_y = panel_top + 10
    c.block_text(right_x + max(0, (right_width - g1w) // 2), title_y, g1, "white")
    c.block_text(right_x + max(0, (right_width - g2w) // 2), title_y + 9, g2, "red")
    small1 = "*  SPOKOJNYCH ŚWIĄT  *"
    small2 = "Mniej incydentów. Więcej życia."
    c.put(right_x + max(0, (right_width - len(small1)) // 2), title_y + 20, small1, "dim")
    c.put(right_x + max(0, (right_width - len(small2)) // 2), title_y + 22, small2, "white")
    border(c, "=")

    # Complete, unedited greeting text. Paragraphs use the full terminal width.
    text_width = width - 8
    for index, paragraph in enumerate(WISHES):
        for line in textwrap.wrap(paragraph, width=text_width,
                                  break_long_words=False, break_on_hyphens=False):
            frame_row(c, "   " + line)
        if index != len(WISHES) - 1:
            frame_row(c, "")

    frame_row(c, "")
    frame_row(c, "   Wesołych Świąt!", "red")
    border(c, "=")
    frame_row(c, "   [dominik@labudzinski ~]$ █")
    border(c, "-")
    return c


def main() -> int:
    parser = argparse.ArgumentParser(description="Labudzinski.com ANSI/ASCII Christmas terminal card")
    parser.add_argument("--plain", action="store_true", help="disable ANSI colors")
    parser.add_argument("--width", type=int, help="render at a chosen width")
    parser.add_argument("--no-clear", action="store_true", help="do not clear terminal first")
    args = parser.parse_args()

    terminal = shutil.get_terminal_size((160, 70))
    width = args.width or min(terminal.columns, 200)
    if width < 155:
        print("Terminal jest za wąski. Ustaw co najmniej 155 kolumn; zalecane 170–190.")
        return 2

    canvas = compose(width)
    result = canvas.render(color=not args.plain)
    if not args.plain and sys.stdout.isatty():
        try:
            if not args.no_clear:
                sys.stdout.write(CLEAR)
            sys.stdout.write(HIDE_CURSOR + result + "\n")
            sys.stdout.flush()
            input("\nNaciśnij Enter, aby zakończyć... ")
        except (EOFError, KeyboardInterrupt):
            pass
        finally:
            sys.stdout.write(RESET + SHOW_CURSOR + "\n")
            sys.stdout.flush()
    else:
        sys.stdout.write(result + "\n")

    if len(canvas.rows) > terminal.lines and not args.width:
        print(f"Uwaga: grafika ma {len(canvas.rows)} wierszy; terminal ma {terminal.lines}. Zwiększ jego wysokość.", file=sys.stderr)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
