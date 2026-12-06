#!/usr/bin/env python3
"""Cutest puppy picture: a golden retriever puppy sitting in warm grass.

Pure standard library. Draws anti-aliased shapes into an RGB buffer and
encodes a 1024x1024 PNG by hand (zlib + struct). Deterministic, no network.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def blend(x, y, color, a):
    if a <= 0.0 or x < 0 or y < 0 or x >= W or y >= H:
        return
    if a > 1.0:
        a = 1.0
    i = (y * W + x) * 3
    ia = 1.0 - a
    buf[i] = int(buf[i] * ia + color[0] * a)
    buf[i + 1] = int(buf[i + 1] * ia + color[1] * a)
    buf[i + 2] = int(buf[i + 2] * ia + color[2] * a)


def background(top, bottom):
    for y in range(H):
        t = y / (H - 1)
        r = int(top[0] + (bottom[0] - top[0]) * t)
        g = int(top[1] + (bottom[1] - top[1]) * t)
        b = int(top[2] + (bottom[2] - top[2]) * t)
        buf[y * W * 3:(y + 1) * W * 3] = bytes((r, g, b)) * W


def ellipse(cx, cy, rx, ry, color, alpha=1.0, rot=0.0, soft=2.0):
    """Anti-aliased (optionally rotated) filled ellipse."""
    cr = math.cos(rot)
    sr = math.sin(rot)
    reach = max(rx, ry) + soft + 2
    x0 = max(0, int(cx - reach))
    x1 = min(W - 1, int(cx + reach))
    y0 = max(0, int(cy - reach))
    y1 = min(H - 1, int(cy + reach))
    edge = soft / min(rx, ry)
    for y in range(y0, y1 + 1):
        dy = y - cy
        for x in range(x0, x1 + 1):
            dx = x - cx
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            d = u * u + v * v
            if d >= 1.0 + edge:
                continue
            a = alpha if d <= 1.0 - edge else alpha * (1.0 + edge - d) / (2.0 * edge)
            blend(x, y, color, a)


def circle(cx, cy, r, color, alpha=1.0, soft=2.0):
    ellipse(cx, cy, r, r, color, alpha, 0.0, soft)


def ring(cx, cy, r, width, color, alpha=1.0, a0=0.0, a1=math.tau):
    """Arc stroke (angles in radians, 0 = +x, growing clockwise on screen)."""
    reach = r + width
    x0 = max(0, int(cx - reach))
    x1 = min(W - 1, int(cx + reach))
    y0 = max(0, int(cy - reach))
    y1 = min(H - 1, int(cy + reach))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if abs(d - r) > width / 2 + 1.5:
                continue
            ang = math.atan2(dy, dx)
            if ang < 0:
                ang += math.tau
            inside = a0 <= ang <= a1 if a0 <= a1 else (ang >= a0 or ang <= a1)
            if not inside:
                continue
            a = alpha * max(0.0, 1.0 - max(0.0, abs(d - r) - width / 2) / 1.5)
            blend(x, y, color, a)


def line(x0, y0, x1, y1, width, color, alpha=1.0):
    steps = int(math.hypot(x1 - x0, y1 - y0)) + 1
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color, alpha, 1.5)


def star(cx, cy, r, color, alpha=0.9):
    """Four-point sparkle."""
    ellipse(cx, cy, r, r * 0.28, color, alpha, 0.0, 2.0)
    ellipse(cx, cy, r * 0.28, r, color, alpha, 0.0, 2.0)
    circle(cx, cy, r * 0.22, color, alpha, 2.0)


def heart(cx, cy, s, color, alpha=0.9):
    circle(cx - s * 0.42, cy - s * 0.25, s * 0.48, color, alpha)
    circle(cx + s * 0.42, cy - s * 0.25, s * 0.48, color, alpha)
    for i in range(41):
        t = i / 40
        yy = cy - s * 0.15 + t * s * 1.15
        half = s * 0.88 * (1.0 - t) ** 0.8
        ellipse(cx, yy, max(half, 1.0), s * 0.16, color, alpha)


def save_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


# palette
CREAM = (255, 244, 220)
FUR = (244, 196, 120)
FUR_LIGHT = (250, 214, 152)
FUR_DARK = (214, 152, 78)
EAR = (206, 140, 70)
PINK = (250, 160, 165)
BROWN = (80, 52, 34)
GREEN = (140, 196, 110)
GREEN_DARK = (104, 168, 86)


def draw():
    background((255, 244, 205), (255, 222, 170))
    # sun glow top right + soft clouds
    for r, a in ((330, 0.14), (240, 0.16), (160, 0.18)):
        circle(858, 138, r, (255, 236, 170), a, 50)
    circle(858, 138, 76, (255, 222, 132), 0.55, 6)
    circle(858, 138, 58, (255, 214, 110), 1.0, 4)
    for cx, cy, s in ((180, 140, 1.0), (420, 96, 0.7), (660, 170, 0.55)):
        for dx, dy, r in ((-70, 8, 42), (0, -14, 56), (72, 8, 44), (0, 16, 50)):
            circle(cx + dx * s, cy + dy * s, r * s, (255, 252, 244), 0.85, 10)

    # rolling grass hills
    ellipse(180, 1060, 640, 330, (168, 214, 128), 1.0, 0, 4)
    ellipse(880, 1080, 620, 320, GREEN, 1.0, 0, 4)
    ellipse(512, 1120, 720, 300, (124, 188, 98), 1.0, 0, 4)
    ellipse(512, 940, 430, 120, (150, 205, 112), 0.8, 0, 20)   # lit patch

    # tail wagging out to the right
    tail_pts = []
    for i in range(51):
        t = i / 50
        tail_pts.append((720 + 190 * t, 850 - 150 * math.sin(t * math.pi * 0.72)))
    for x, y in tail_pts:
        circle(x, y, 46 - 14 * (x - 720) / 190, FUR, 1.0, 3)
    circle(tail_pts[-1][0], tail_pts[-1][1], 30, FUR_LIGHT, 1.0, 3)

    # sitting body
    ellipse(512, 720, 285, 255, FUR, 1.0, 0, 3)
    ellipse(512, 680, 262, 228, FUR_LIGHT, 0.55, 0, 28)
    ellipse(512, 765, 180, 185, CREAM, 1.0, 0, 3)              # chest/belly
    # haunches
    ellipse(292, 845, 118, 128, FUR, 1.0, 0.35, 3)
    ellipse(732, 845, 118, 128, FUR, 1.0, -0.35, 3)
    ellipse(292, 830, 92, 100, FUR_LIGHT, 0.5, 0.35, 16)
    ellipse(732, 830, 92, 100, FUR_LIGHT, 0.5, -0.35, 16)

    # big hind paws with toe beans
    for cx in (268, 756):
        ellipse(cx, 948, 108, 58, FUR_LIGHT, 1.0, 0, 3)
        ellipse(cx, 958, 44, 28, PINK, 0.85, 0, 3)
        for j in (-1, 0, 1):
            circle(cx + j * 52, 922, 15, PINK, 0.85, 2)

    # front legs + paws planted in front
    for cx in (428, 596):
        ellipse(cx, 828, 56, 128, FUR, 1.0, 0, 3)
        ellipse(cx, 818, 40, 112, FUR_LIGHT, 0.6, 0, 12)
        ellipse(cx, 948, 74, 44, FUR_LIGHT, 1.0, 0, 3)
        for j in (-1, 1):
            line(cx + j * 26, 922, cx + j * 26, 950, 6, FUR_DARK, 0.7)

    # floppy ears (behind head)
    for cx, rot in ((278, 0.22), (746, -0.22)):
        ellipse(cx, 452, 96, 205, EAR, 1.0, rot, 3)
        ellipse(cx + (14 if cx < 512 else -14), 470, 62, 165,
                (226, 166, 94), 0.85, rot, 8)
        ellipse(cx + (20 if cx < 512 else -20), 500, 36, 118,
                (240, 190, 128), 0.7, rot, 10)

    # head
    ellipse(512, 415, 272, 248, FUR, 1.0, 0, 3)
    ellipse(512, 382, 248, 220, FUR_LIGHT, 0.6, 0, 26)
    ellipse(512, 300, 150, 92, (252, 224, 170), 0.7, 0, 22)    # forehead light
    # head tuft
    ellipse(492, 176, 17, 36, FUR, 1.0, -0.4, 3)
    ellipse(528, 170, 17, 40, FUR, 1.0, 0.3, 3)

    # muzzle
    ellipse(512, 532, 164, 108, CREAM, 1.0, 0, 3)
    ellipse(512, 512, 128, 78, (255, 250, 236), 0.8, 0, 16)
    # blush + freckles
    ellipse(308, 522, 60, 33, PINK, 0.5, -0.15, 14)
    ellipse(716, 522, 60, 33, PINK, 0.5, 0.15, 14)
    for dx, dy in ((-92, 18), (-70, 34), (-112, 38), (92, 18), (70, 34), (112, 38)):
        circle(512 + dx, 512 + dy, 5, FUR_DARK, 0.55, 2)

    # huge round eyes
    for cx in (402, 622):
        circle(cx, 420, 58, (122, 78, 38), 1.0, 2)
        circle(cx, 420, 48, (70, 44, 26), 1.0, 2)
        circle(cx, 424, 38, (36, 24, 18), 1.0, 2)
        circle(cx - 15, 400, 16, (255, 255, 255), 0.98, 2)
        circle(cx + 17, 444, 8, (255, 255, 255), 0.9, 2)
        ring(cx, 412, 64, 7, BROWN, 0.7,
             math.radians(200), math.radians(340))
    # happy eyebrow dots
    ellipse(402, 332, 34, 13, CREAM, 0.9, -0.15, 4)
    ellipse(622, 332, 34, 13, CREAM, 0.9, 0.15, 4)

    # nose
    ellipse(512, 500, 42, 31, (84, 54, 40), 1.0, 0, 2)
    ellipse(497, 489, 14, 9, (168, 128, 104), 0.95, -0.4, 2)
    line(512, 530, 512, 546, 7, BROWN, 0.85)
    # open happy mouth with tongue out
    ellipse(512, 576, 66, 52, (146, 74, 74), 1.0, 0, 3)
    ellipse(512, 560, 58, 34, (120, 56, 58), 1.0, 0, 3)
    ellipse(512, 612, 42, 52, (250, 150, 160), 1.0, 0, 3)      # tongue
    ellipse(512, 596, 34, 38, (252, 172, 180), 0.9, 0, 8)
    line(512, 578, 512, 640, 5, (232, 116, 132), 0.8)
    ring(452, 548, 30, 7, BROWN, 0.8, math.radians(20), math.radians(140))
    ring(572, 548, 30, 7, BROWN, 0.8, math.radians(40), math.radians(160))

    # teal collar with heart tag (snug under the chin)
    ring(512, 548, 178, 27, (64, 160, 158), 1.0,
         math.radians(32), math.radians(148))
    ring(512, 548, 178, 9, (96, 186, 182), 0.8,
         math.radians(40), math.radians(140))
    heart(512, 742, 28, (250, 196, 84), 1.0)
    heart(512, 738, 20, (255, 214, 116), 1.0)

    # grass blades + flowers in front
    blades = [(90, 960), (150, 995), (215, 950), (845, 955), (905, 990),
              (950, 940), (60, 1010), (975, 1015), (360, 1005), (665, 1005)]
    for x, y in blades:
        for tilt in (-16, 0, 16):
            line(x, y, x + tilt, y - 52, 7, GREEN_DARK, 0.9)
    flowers = [(128, 905, (252, 150, 170)), (888, 898, (255, 255, 255)),
               (196, 1018, (255, 214, 110)), (822, 1012, (252, 150, 170)),
               (70, 860, (255, 214, 110)), (958, 852, (252, 175, 195))]
    for cx, cy, col in flowers:
        for k in range(5):
            ang = k * math.tau / 5 - math.pi / 2
            circle(cx + 15 * math.cos(ang), cy + 15 * math.sin(ang), 12, col, 0.95, 2)
        circle(cx, cy, 9, (250, 190, 70), 1.0, 2)

    # butterflies + sparkles + hearts
    for cx, cy, col in ((118, 322, (150, 180, 250)), (908, 356, (252, 160, 200))):
        ellipse(cx - 16, cy - 10, 20, 12, col, 0.9, -0.6, 3)
        ellipse(cx + 16, cy - 10, 20, 12, col, 0.9, 0.6, 3)
        ellipse(cx - 13, cy + 11, 15, 10, col, 0.75, 0.5, 3)
        ellipse(cx + 13, cy + 11, 15, 10, col, 0.75, -0.5, 3)
        ellipse(cx, cy, 5, 17, BROWN, 0.9, 0, 2)
    star(238, 262, 22, (255, 196, 84), 0.9)
    star(796, 288, 18, (255, 196, 84), 0.85)
    heart(150, 590, 26, (250, 150, 160), 0.75)
    heart(884, 612, 22, (250, 150, 160), 0.7)


def main():
    draw()
    try:
        path = "/output/entry.png"
        save_png(path)
    except OSError:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "output", "entry.png")
        save_png(path)
    with open(path, "rb") as fh:
        assert fh.read(8) == b"\x89PNG\r\n\x1a\n", "output is not a PNG"
    assert os.path.getsize(path) <= 1024 * 1024, "output over 1 MiB gate"


if __name__ == "__main__":
    main()
