import math
import sys

import cairocffi as cairo

W = 1600
H = 2560
OUT = sys.argv[1]

GOLD = (0.93, 0.66, 0.26)
PALE = (0.98, 0.90, 0.74)
INK_TOP = (0.07, 0.06, 0.09)
INK_BOT = (0.20, 0.11, 0.06)

SUN_X = W / 2
SUN_Y = 900
SUN_R = 230
RAYS = 48
RING_STEP = 62
RINGS = 6

surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
cr = cairo.Context(surf)

bg = cairo.LinearGradient(0, 0, 0, H)
bg.add_color_stop_rgb(0, *INK_TOP)
bg.add_color_stop_rgb(1, *INK_BOT)
cr.set_source(bg)
cr.paint()

glow = cairo.RadialGradient(SUN_X, SUN_Y, SUN_R * 0.5, SUN_X, SUN_Y, SUN_R * 4.2)
glow.add_color_stop_rgba(0, *GOLD, 0.45)
glow.add_color_stop_rgba(1, *GOLD, 0.0)
cr.set_source(glow)
cr.paint()

cr.set_line_cap(cairo.LINE_CAP_ROUND)
for i in range(RAYS):
    a = 2 * math.pi * i / RAYS
    long_ray = i % 2 == 0
    r0 = SUN_R + 40
    r1 = SUN_R + (230 if long_ray else 130)
    cr.set_source_rgba(*GOLD, 0.85 if long_ray else 0.5)
    cr.set_line_width(7 if long_ray else 4)
    cr.move_to(SUN_X + r0 * math.cos(a), SUN_Y + r0 * math.sin(a))
    cr.line_to(SUN_X + r1 * math.cos(a), SUN_Y + r1 * math.sin(a))
    cr.stroke()

for k in range(1, RINGS + 1):
    cr.set_source_rgba(*PALE, 0.10 / k + 0.03)
    cr.set_line_width(2)
    cr.arc(SUN_X, SUN_Y, SUN_R + 260 + k * RING_STEP, 0, 2 * math.pi)
    cr.stroke()

disk = cairo.RadialGradient(SUN_X - 60, SUN_Y - 70, 20, SUN_X, SUN_Y, SUN_R)
disk.add_color_stop_rgb(0, 1.0, 0.95, 0.80)
disk.add_color_stop_rgb(0.55, *GOLD)
disk.add_color_stop_rgb(1, 0.78, 0.42, 0.12)
cr.set_source(disk)
cr.arc(SUN_X, SUN_Y, SUN_R, 0, 2 * math.pi)
cr.fill()

cr.set_source_rgb(0.20, 0.11, 0.06)
cr.select_font_face("Crimson Text", cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD)
cr.set_font_size(250)
glyph = "Aa"
xb, yb, ew, eh, _, _ = cr.text_extents(glyph)
cr.move_to(SUN_X - ew / 2 - xb, SUN_Y - eh / 2 - yb)
cr.show_text(glyph)


def centered(text, y, size, face="Crimson Text", slant=cairo.FONT_SLANT_NORMAL,
             weight=cairo.FONT_WEIGHT_NORMAL, rgba=(*PALE, 1.0), spacing=0.0):
    cr.select_font_face(face, slant, weight)
    cr.set_font_size(size)
    widths = [cr.text_extents(c)[4] for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = W / 2 - total / 2
    cr.set_source_rgba(*rgba)
    for c, w in zip(text, widths):
        cr.move_to(x, y)
        cr.show_text(c)
        x += w + spacing


centered("SOLARIUN", 1660, 200, weight=cairo.FONT_WEIGHT_BOLD, rgba=(*PALE, 1.0), spacing=26)
centered("DICTIONARY  v2", 1800, 84, rgba=(*GOLD, 1.0), spacing=40)

cr.set_source_rgba(*GOLD, 0.7)
cr.set_line_width(3)
cr.move_to(W / 2 - 300, 1880)
cr.line_to(W / 2 + 300, 1880)
cr.stroke()

centered("English  →  Português (Brasil)", 1990, 76, slant=cairo.FONT_SLANT_ITALIC)
centered("pronúncia · significados · traduções", 2110, 54, rgba=(*PALE, 0.75))
centered("Open English WordNet 2026 · Wiktionary · OpenWordnet-PT", 2420, 40,
         face="Fira Sans", rgba=(*PALE, 0.55))

surf.write_to_png(OUT)
