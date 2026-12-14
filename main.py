#!/usr/bin/env python3
"""Loaf Achieved — a flour-dusted kitchen robot proudly hoisting a lopsided sourdough.

Draws a single 1024x1024 PNG programmatically with Pillow (supersampled 2x
for smooth edges) and writes it to /output/entry.png, falling back to
./output/entry.png when /output is not writable.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
S = 2  # supersample factor


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def blob(draw, cx, cy, rx, ry, wobble, seed, fill, outline=None, width=1, lean=0.0):
    """A soft organic blob: radius modulated by a few sine harmonics."""
    rnd = random.Random(seed)
    phases = [rnd.uniform(0, math.tau) for _ in range(3)]
    points = []
    for i in range(90):
        a = math.tau * i / 90
        r = 1.0 + wobble * (
            0.55 * math.sin(2 * a + phases[0])
            + 0.30 * math.sin(3 * a + phases[1])
            + 0.15 * math.sin(5 * a + phases[2])
        )
        x = cx + rx * r * math.cos(a) + lean * (cy - (cy + ry * r * math.sin(a))) * 0.01
        y = cy + ry * r * math.sin(a)
        points.append((x, y))
    draw.polygon(pts(points), fill=fill, outline=outline, width=sc(width) if outline else 1)
    return points


def thick_line(draw, p0, p1, width, fill):
    draw.line(pts([p0, p1]), fill=fill, width=sc(width))
    for p in (p0, p1):
        r = width / 2
        draw.ellipse(box(p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=fill)


def soft_ellipse(base, cx, cy, rx, ry, color, blur=18):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=color)
    layer = layer.filter(ImageFilter.GaussianBlur(sc(blur)))
    base.alpha_composite(layer)


def draw_scene():
    img = Image.new("RGBA", (W * S, H * S), (255, 240, 214, 255))
    d = ImageDraw.Draw(img)

    # ---- warm kitchen background: vertical gradient -----------------------
    top, mid, bot = (255, 243, 214), (253, 214, 160), (240, 170, 108)
    for y in range(H):
        t = y / H
        c = lerp(top, mid, t * 2) if t < 0.5 else lerp(mid, bot, (t - 0.5) * 2)
        d.line([(0, sc(y)), (W * S, sc(y) + S)], fill=c + (255,), width=S)

    # sun glow, upper left
    soft_ellipse(img, 215, 215, 300, 300, (255, 226, 150, 120), blur=60)
    d = ImageDraw.Draw(img)

    # ---- arched window (left) ---------------------------------------------
    d.rounded_rectangle(box(78, 118, 318, 470), radius=sc(120), fill=(255, 250, 230, 255),
                        outline=(196, 128, 74, 255), width=sc(10))
    # window interior clipped to the arch so hills cannot spill out
    win = Image.new("RGBA", img.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(win)
    wd.rectangle(box(90, 130, 310, 460), fill=(186, 226, 232, 255))
    wd.ellipse(box(215, 175, 275, 235), fill=(255, 214, 110, 255))
    blob(wd, 150, 470, 130, 62, 0.05, 7, (150, 205, 150, 255))
    blob(wd, 275, 478, 120, 70, 0.05, 8, (122, 190, 138, 255))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(box(100, 140, 296, 448), radius=sc(98), fill=255)
    img.paste(win, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.line(pts([(198, 148), (198, 448)]), fill=(255, 250, 230, 255), width=sc(9))
    d.line(pts([(104, 300), (292, 300)]), fill=(255, 250, 230, 255), width=sc(9))
    d.rounded_rectangle(box(64, 458, 332, 486), radius=sc(12), fill=(196, 128, 74, 255))
    # little plant on the sill
    d.polygon(pts([(128, 458), (168, 458), (160, 424), (136, 424)]), fill=(206, 106, 74, 255))
    for ang, ln in ((-0.7, 34), (-0.25, 44), (0.25, 42), (0.7, 32)):
        ex, ey = 148 + ln * math.sin(ang), 426 - ln * math.cos(ang)
        thick_line(d, (148, 428), (ex, ey), 7, (92, 164, 102, 255))
        d.ellipse(box(ex - 11, ey - 11, ex + 11, ey + 11), fill=(110, 184, 116, 255))

    # ---- shelf with jars (right) ------------------------------------------
    d.rounded_rectangle(box(712, 300, 962, 326), radius=sc(10), fill=(176, 112, 64, 255))
    jars = [(738, 214, 792, 300, (244, 196, 120)), (806, 196, 868, 300, (250, 238, 214)),
            (882, 226, 940, 300, (222, 158, 110))]
    for x0, y0, x1, y1, fill in jars:
        d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(14), fill=fill + (255,),
                            outline=(176, 112, 64, 255), width=sc(4))
        d.rounded_rectangle(box(x0 - 3, y0 - 16, x1 + 3, y0 + 2), radius=sc(8),
                            fill=(146, 90, 52, 255))
        d.ellipse(box(x0 + 10, y0 + 22, x0 + 26, y1 - 30), fill=(255, 255, 255, 90))
    # hanging utensils under shelf
    for hx in (770, 845, 915):
        d.line(pts([(hx, 326), (hx, 368)]), fill=(150, 100, 60, 255), width=sc(5))
    d.ellipse(box(750, 366, 790, 412), outline=(150, 100, 60, 255), width=sc(6))   # whisk-ish ring
    d.rounded_rectangle(box(828, 366, 862, 420), radius=sc(16), fill=(214, 150, 92, 255))  # spoon
    d.ellipse(box(896, 364, 934, 404), fill=(190, 120, 70, 255))                  # ladle cup

    # bunting across the top
    bunt_cols = [(232, 122, 96), (246, 184, 96), (140, 196, 150), (120, 178, 210), (238, 150, 170)]
    for i in range(9):
        x = 360 + i * 38
        sag = 26 * math.sin(math.pi * i / 8)
        d.polygon(pts([(x, 52 + sag), (x + 34, 56 + sag), (x + 17, 96 + sag)]),
                  fill=bunt_cols[i % len(bunt_cols)] + (255,))
    d.arc(box(350, -30, 712, 130), start=15, end=165, fill=(170, 110, 66, 255), width=sc(4))

    # ---- floor / counter ----------------------------------------------------
    d.rectangle(box(0, 872, W, H), fill=(214, 144, 92, 255))
    d.rectangle(box(0, 856, W, 886), fill=(238, 180, 122, 255))
    for x in range(60, W, 150):
        d.line(pts([(x, 900), (x - 40, H)]), fill=(198, 128, 80, 255), width=sc(5))
    soft_ellipse(img, 512, 920, 300, 42, (120, 64, 30, 110), blur=22)
    d = ImageDraw.Draw(img)

    # flour sack slumped on the counter (left) — the opponent, defeated
    sack = [(112, 902), (104, 806), (128, 778), (208, 778), (232, 806), (224, 902)]
    d.polygon(pts(sack), fill=(246, 232, 202, 255))
    d.line(pts(sack + [sack[0]]), fill=(196, 162, 116, 255), width=sc(5), joint="curve")
    d.polygon(pts([(122, 806), (214, 806), (204, 772), (132, 772)]), fill=(232, 212, 174, 255),
              outline=(196, 162, 116, 255))  # folded-open top
    blob(d, 168, 786, 40, 16, 0.18, 22, (255, 252, 244, 255))  # flour heaped in the opening
    d.ellipse(box(140, 828, 196, 884), outline=(206, 150, 96, 255), width=sc(5))  # plain label ring
    blob(d, 168, 856, 20, 15, 0.2, 23, (255, 252, 244, 230))
    soft_ellipse(img, 190, 902, 120, 20, (255, 252, 244, 200), blur=10)
    # rolling pin (right)
    d = ImageDraw.Draw(img)
    thick_line(d, (800, 878), (946, 844), 36, (222, 168, 108, 255))
    thick_line(d, (782, 890), (812, 882), 16, (176, 112, 64, 255))
    thick_line(d, (942, 854), (972, 846), 16, (176, 112, 64, 255))
    soft_ellipse(img, 880, 862, 56, 10, (255, 252, 244, 120), blur=8)
    d = ImageDraw.Draw(img)

    # ---- robot arms (behind board, raised high) ----------------------------
    metal_dark = (96, 116, 128, 255)
    metal = (168, 196, 206, 255)
    # left arm: shoulder -> elbow -> hand under board left end
    thick_line(d, (392, 712), (300, 560), 46, metal_dark)
    thick_line(d, (392, 712), (300, 560), 34, metal)
    thick_line(d, (300, 560), (292, 402), 46, metal_dark)
    thick_line(d, (300, 560), (292, 402), 34, metal)
    # right arm
    thick_line(d, (632, 712), (724, 560), 46, metal_dark)
    thick_line(d, (632, 712), (724, 560), 34, metal)
    thick_line(d, (724, 560), (732, 402), 46, metal_dark)
    thick_line(d, (724, 560), (732, 402), 34, metal)
    for ex, ey in ((300, 560), (724, 560)):  # elbow joints
        d.ellipse(box(ex - 30, ey - 30, ex + 30, ey + 30), fill=metal_dark)
        d.ellipse(box(ex - 18, ey - 18, ex + 18, ey + 18), fill=(214, 232, 238, 255))

    # ---- robot body ----------------------------------------------------------
    blob(d, 512, 782, 168, 148, 0.015, 31, (140, 182, 196, 255), outline=metal_dark, width=6)
    # belly panel
    d.ellipse(box(442, 742, 582, 880), fill=(196, 222, 230, 255), outline=metal_dark, width=sc(4))
    for i, c in enumerate([(238, 122, 96), (246, 196, 92), (120, 196, 150)]):
        cx = 478 + i * 34
        d.ellipse(box(cx - 11, 772 - 11, cx + 11, 772 + 11), fill=c + (255,), outline=metal_dark, width=sc(3))
    # feet
    for fx in (430, 594):
        d.rounded_rectangle(box(fx - 52, 900, fx + 52, 938), radius=sc(20), fill=metal_dark)
        d.rounded_rectangle(box(fx - 52, 900, fx + 52, 920), radius=sc(16), fill=metal)

    # ---- apron (flour-dusted) ------------------------------------------------
    apron = [(430, 668), (594, 668), (640, 880), (384, 880)]
    d.polygon(pts(apron), fill=(252, 246, 232, 255), outline=(214, 188, 150, 255))
    d.line(pts(apron + [apron[0]]), fill=(214, 188, 150, 255), width=sc(5), joint="curve")
    # apron straps + bow
    thick_line(d, (452, 668), (486, 620), 16, (252, 246, 232, 255))
    thick_line(d, (572, 668), (538, 620), 16, (252, 246, 232, 255))
    # pocket with a tiny heart
    d.rounded_rectangle(box(466, 792, 558, 862), radius=sc(14), fill=(250, 238, 216, 255),
                        outline=(214, 188, 150, 255), width=sc(4))
    hx, hy, hr = 512, 822, 17
    d.ellipse(box(hx - hr, hy - hr, hx, hy + 4), fill=(232, 110, 110, 255))
    d.ellipse(box(hx, hy - hr, hx + hr, hy + 4), fill=(232, 110, 110, 255))
    d.polygon(pts([(hx - hr + 2, hy - 2), (hx + hr - 2, hy - 2), (hx, hy + hr + 6)]),
              fill=(232, 110, 110, 255))
    # big flour patches on apron + a handprint smear
    blob(d, 452, 736, 38, 26, 0.22, 41, (255, 255, 255, 215))
    blob(d, 584, 850, 34, 22, 0.22, 42, (255, 255, 255, 205))
    blob(d, 545, 712, 30, 22, 0.25, 43, (255, 255, 255, 210))

    # ---- head ------------------------------------------------------------------
    # ear caps
    for ex in (348, 676):
        d.rounded_rectangle(box(ex - 26, 540, ex + 26, 616), radius=sc(22), fill=metal_dark)
        d.ellipse(box(ex - 13, 564, ex + 13, 590), fill=(246, 196, 92, 255))
    blob(d, 512, 556, 172, 150, 0.012, 51, (178, 210, 220, 255), outline=metal_dark, width=6)
    # face screen
    d.rounded_rectangle(box(392, 468, 632, 648), radius=sc(84), fill=(52, 68, 84, 255))
    d.rounded_rectangle(box(392, 468, 632, 648), radius=sc(84), outline=(120, 150, 164, 255), width=sc(5))
    # antenna with flour puff on top
    thick_line(d, (512, 412), (512, 362), 12, metal_dark)
    blob(d, 512, 344, 34, 28, 0.28, 52, (255, 255, 255, 255))
    d.ellipse(box(500, 330, 524, 354), fill=(255, 255, 255, 255))

    # rosy cheeks (on the screen, soft)
    soft_ellipse(img, 440, 592, 30, 18, (255, 140, 140, 150), blur=10)
    soft_ellipse(img, 584, 592, 30, 18, (255, 140, 140, 150), blur=10)
    d = ImageDraw.Draw(img)

    # glowing eyes: left wide & hopeful, right squinting with pride
    soft_ellipse(img, 466, 548, 44, 44, (110, 230, 235, 160), blur=16)
    d = ImageDraw.Draw(img)
    d.ellipse(box(466 - 27, 548 - 32, 466 + 27, 548 + 32), fill=(150, 240, 245, 255))
    d.ellipse(box(466 - 13, 548 - 16, 466 + 13, 548 + 16), fill=(240, 255, 255, 255))
    d.ellipse(box(452, 524, 470, 542), fill=(255, 255, 255, 255))  # sparkle
    # squint: happy arc, thick and glowing
    soft_ellipse(img, 560, 548, 40, 26, (110, 230, 235, 140), blur=14)
    d = ImageDraw.Draw(img)
    d.arc(box(560 - 34, 548 - 30, 560 + 34, 548 + 34), start=200, end=340,
          fill=(150, 240, 245, 255), width=sc(15))
    # proud little open smile
    d.pieslice(box(512 - 34, 576 - 26, 512 + 34, 576 + 40), start=15, end=165,
               fill=(255, 214, 170, 255))
    d.arc(box(512 - 34, 576 - 26, 512 + 34, 576 + 40), start=15, end=165,
          fill=(150, 240, 245, 255), width=sc(7))
    # raised proud brows
    d.arc(box(466 - 36, 492 - 22, 466 + 36, 492 + 26), start=205, end=335,
          fill=(150, 240, 245, 255), width=sc(9))
    d.arc(box(560 - 36, 492 - 22, 560 + 36, 492 + 26), start=205, end=335,
          fill=(150, 240, 245, 255), width=sc(9))

    # flour dust on the head: big patch top-left, smear on cheek edge
    blob(d, 420, 440, 48, 24, 0.25, 61, (255, 255, 255, 235))
    blob(d, 618, 470, 40, 26, 0.25, 62, (255, 255, 255, 225))
    blob(d, 392, 600, 18, 32, 0.25, 63, (255, 255, 255, 190))

    # ---- board + lopsided loaf (hoisted overhead, tilting) -------------------
    # board shadow on head
    soft_ellipse(img, 512, 420, 210, 26, (90, 60, 40, 80), blur=14)
    d = ImageDraw.Draw(img)
    # tilted board: left end higher, right end dipping under the loaf's weight
    board = [(252, 368), (772, 404), (764, 440), (244, 404)]
    d.polygon(pts(board), fill=(206, 150, 94, 255), outline=(160, 104, 56, 255))
    d.line(pts(board + [board[0]]), fill=(160, 104, 56, 255), width=sc(6), joint="curve")
    d.line(pts([(268, 386), (752, 420)]), fill=(226, 172, 116, 255), width=sc(7))
    # hands gripping board ends
    for hx, hy in ((292, 398), (732, 424)):
        d.ellipse(box(hx - 34, hy - 26, hx + 34, hy + 30), fill=metal, outline=metal_dark, width=sc(5))
        for fi in range(3):
            fx = hx - 20 + fi * 20
            d.arc(box(fx - 11, hy - 30, fx + 11, hy + 6), start=180, end=360,
                  fill=metal_dark, width=sc(6))
        blob(d, hx, hy + 8, 24, 14, 0.3, 70 + hx, (255, 255, 255, 215))  # floury hands

    # the loaf: big, golden, sagging to the right like it may slide off
    loaf_pts = []
    cx, cy, rx, ry = 518, 288, 216, 122
    for i in range(110):
        a = math.tau * i / 110
        # flatten the bottom, bulge + droop on the right side
        droop = 52 * max(0.0, math.cos(a)) ** 2 * (0.4 + 0.6 * max(0.0, math.sin(a)))
        sag = 16 * math.sin(a) if math.sin(a) > 0 else 0
        x = cx + rx * math.cos(a) + 34 * max(0.0, -math.sin(a)) - 18 * max(0.0, math.sin(a)) * max(0.0, math.cos(a))  # lean: top tips right
        y = cy + ry * math.sin(a) + droop + sag
        if y > 398:  # sit on the tilted board
            y = 398 - (x - 252) * -0.07
            y = min(y, 392 + (x - 300) * 0.055)
        loaf_pts.append((x, y))
    d.polygon(pts(loaf_pts), fill=(222, 152, 76, 255))
    d.line(pts(loaf_pts + [loaf_pts[0]]), fill=(172, 104, 44, 255), width=sc(7), joint="curve")
    # baked shading: darker base, golden crown highlight
    soft_ellipse(img, 540, 382, 200, 34, (160, 92, 36, 130), blur=16)
    soft_ellipse(img, 470, 228, 150, 52, (250, 196, 116, 170), blur=20)
    d = ImageDraw.Draw(img)
    # flour dusting on the crust
    blob(d, 448, 226, 58, 22, 0.2, 81, (255, 250, 238, 150))
    blob(d, 618, 258, 40, 17, 0.2, 82, (255, 250, 238, 130))
    # scoring slashes (cream, opening along the lean)
    for sx, sy, ln in ((404, 268, 56), (502, 240, 64), (600, 262, 56)):
        thick_line(d, (sx - ln // 2, sy + 12), (sx + ln // 2, sy - 12), 15, (255, 238, 204, 255))
        thick_line(d, (sx - ln // 2, sy + 12), (sx + ln // 2, sy - 12), 6, (238, 202, 146, 255))
    # a crumb about to escape at the sagging right tip
    d.ellipse(box(748, 352, 772, 376), fill=(222, 152, 76, 255), outline=(172, 104, 44, 255), width=sc(3))

    # steam curls of fresh bread
    for sx, phase in ((420, 0.0), (540, 1.6), (650, 3.1)):
        curl = [(sx + 13 * math.sin(phase + t * 2.4), 172 - t * 44) for t in
                [i / 24 for i in range(25)]]
        d.line(pts(curl), fill=(255, 255, 255, 150), width=sc(8), joint="curve")

    # ---- flour specks everywhere (the fight's aftermath) ----------------------
    rnd = random.Random(20261214)
    for _ in range(190):
        # denser around robot + loaf
        if rnd.random() < 0.72:
            x = rnd.gauss(512, 240)
            y = rnd.gauss(520, 280)
        else:
            x, y = rnd.uniform(20, W - 20), rnd.uniform(20, H - 20)
        x, y = max(6, min(W - 6, x)), max(6, min(H - 6, y))
        r = rnd.uniform(1.3, 3.8)
        a = rnd.randint(80, 210)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 255, 255, a))
    # a few flour handprints drifting on the counter
    blob(d, 330, 918, 30, 13, 0.3, 91, (255, 252, 244, 190))
    blob(d, 700, 928, 36, 14, 0.3, 92, (255, 252, 244, 180))

    # gentle vignette
    vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-260, -260, W + 260, H + 260), outline=(120, 60, 20, 90), width=sc(190))
    vig = vig.filter(ImageFilter.GaussianBlur(sc(70)))
    img.alpha_composite(vig)

    return img.convert("RGB").resize((W, H), Image.LANCZOS)


def main():
    img = draw_scene()
    out = "/output/entry.png"
    try:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        img.save(out, "PNG", optimize=True)
    except OSError:
        out = os.path.join(".", "output", "entry.png")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        img.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    assert img.size == (1024, 1024), img.size
    assert size <= 1024 * 1024, size
    print(f"wrote {out}: {img.size[0]}x{img.size[1]}, {size} bytes (<= 1 MiB OK)")


if __name__ == "__main__":
    main()
