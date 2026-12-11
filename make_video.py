#!/usr/bin/env python3
"""Astral Age - original 80s New Age space-magic pilot, drawn frame by frame.

Usage: python3 make_video.py [A|B|C|D|E|F] [output.mp4]
Variant A: indigo / magenta / cyan.  Variant B: teal / gold / deep purple,
larger lead character.  Variant C: deep indigo, hot magenta, electric cyan
and gold.  D-L are palette studies; G is the shipped cut, with the
guardian stag and stair gate kept fully in frame.
Everything (art + synth pad) is generated here.  Eight shots of 7.5 seconds
make the one minute the title promises.
"""
import math, os, random, subprocess, sys, wave
from array import array
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, DUR = 720, 1280, 12, 60
SCENE = DUR / 8
PALETTES = {
    "A": dict(sky1=(10, 6, 48), sky2=(58, 10, 92), neb1=(255, 43, 214),
              neb2=(0, 229, 255), neb3=(124, 58, 237), gold=(255, 205, 84),
              cloak=(76, 29, 149), cloak2=(13, 148, 136), accent=(0, 229, 255),
              pink=(255, 92, 168), ground=(16, 8, 44), char=1.08),
    "B": dict(sky1=(2, 32, 40), sky2=(38, 8, 66), neb1=(20, 220, 190),
              neb2=(255, 190, 60), neb3=(112, 40, 180), gold=(255, 214, 110),
              cloak=(13, 110, 110), cloak2=(88, 28, 135), accent=(255, 214, 110),
              pink=(64, 224, 208), ground=(4, 26, 34), char=1.28),
    "C": dict(sky1=(8, 4, 42), sky2=(66, 12, 104), neb1=(255, 43, 214),
              neb2=(0, 229, 255), neb3=(139, 92, 246), gold=(255, 205, 84),
              cloak=(88, 28, 160), cloak2=(10, 160, 150), accent=(0, 229, 255),
              pink=(255, 92, 168), ground=(14, 6, 40), char=1.14),
    "D": dict(sky1=(16, 6, 54), sky2=(92, 20, 110), neb1=(255, 120, 200),
              neb2=(120, 200, 255), neb3=(180, 120, 255), gold=(255, 220, 130),
              cloak=(110, 50, 180), cloak2=(30, 170, 160), accent=(140, 220, 255),
              pink=(255, 140, 190), ground=(22, 10, 52), char=1.14),
    "E": dict(sky1=(4, 10, 44), sky2=(30, 16, 92), neb1=(0, 200, 255),
              neb2=(255, 180, 60), neb3=(90, 60, 220), gold=(255, 200, 90),
              cloak=(40, 40, 150), cloak2=(180, 90, 30), accent=(255, 190, 70),
              pink=(255, 110, 90), ground=(8, 8, 38), char=1.22),
    "F": dict(sky1=(12, 4, 36), sky2=(48, 8, 84), neb1=(255, 43, 160),
              neb2=(60, 255, 200), neb3=(110, 50, 200), gold=(255, 215, 110),
              cloak=(70, 24, 140), cloak2=(16, 140, 120), accent=(60, 255, 200),
              pink=(255, 80, 150), ground=(12, 6, 34), char=1.02),
    # V5 studies: same improved staging, six colour/lead-size takes.
    "G": dict(sky1=(6, 3, 40), sky2=(72, 10, 108), neb1=(255, 43, 214),
              neb2=(0, 240, 255), neb3=(150, 90, 255), gold=(255, 210, 90),
              cloak=(92, 30, 170), cloak2=(8, 175, 160), accent=(0, 240, 255),
              pink=(255, 92, 175), ground=(12, 5, 38), char=1.02),
    "H": dict(sky1=(4, 18, 46), sky2=(80, 14, 96), neb1=(255, 90, 200),
              neb2=(80, 230, 255), neb3=(120, 70, 240), gold=(255, 220, 130),
              cloak=(70, 40, 165), cloak2=(0, 150, 145), accent=(120, 235, 255),
              pink=(255, 120, 185), ground=(8, 10, 40), char=0.96),
    "I": dict(sky1=(14, 4, 44), sky2=(96, 22, 110), neb1=(255, 60, 170),
              neb2=(60, 255, 215), neb3=(170, 100, 255), gold=(255, 205, 84),
              cloak=(110, 36, 175), cloak2=(16, 165, 140), accent=(60, 255, 215),
              pink=(255, 85, 160), ground=(18, 7, 44), char=1.08),
    "J": dict(sky1=(2, 10, 42), sky2=(44, 20, 104), neb1=(0, 215, 255),
              neb2=(255, 185, 70), neb3=(100, 80, 235), gold=(255, 205, 95),
              cloak=(46, 52, 165), cloak2=(190, 95, 35), accent=(255, 200, 90),
              pink=(255, 115, 95), ground=(6, 8, 38), char=1.0),
    "K": dict(sky1=(10, 5, 52), sky2=(60, 8, 92), neb1=(255, 43, 214),
              neb2=(0, 229, 255), neb3=(124, 58, 237), gold=(255, 225, 150),
              cloak=(76, 29, 149), cloak2=(13, 165, 150), accent=(0, 229, 255),
              pink=(255, 92, 168), ground=(14, 7, 42), char=0.92),
    "L": dict(sky1=(8, 4, 38), sky2=(88, 16, 120), neb1=(255, 70, 220),
              neb2=(40, 245, 235), neb3=(160, 80, 255), gold=(255, 215, 110),
              cloak=(100, 28, 180), cloak2=(10, 180, 155), accent=(40, 245, 235),
              pink=(255, 100, 190), ground=(13, 5, 40), char=1.12),
}
FONT_PATHS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]

def font(size):
    for p in FONT_PATHS:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size=size)

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def gradient(pal, w=W + 80, h=H + 140):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        c = lerp(pal["sky1"], pal["sky2"], min(1, t * 1.6)) if t < 0.62 \
            else lerp(pal["sky2"], pal["ground"], (t - 0.62) / 0.38)
        d.line([(0, y), (w, y)], fill=c)
    return img

def nebula(img, pal, seed, blobs=26):
    rng = random.Random(seed)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cols = [pal["neb1"], pal["neb2"], pal["neb3"]]
    for i in range(blobs):
        cx, cy = rng.uniform(0, img.width), rng.uniform(0, img.height * 0.78)
        r = rng.uniform(70, 300)
        c = cols[i % 3]
        d.ellipse([cx - r, cy - r * 0.55, cx + r, cy + r * 0.55],
                  fill=c + (rng.randint(28, 62),))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
              layer.filter(ImageFilter.GaussianBlur(55))).convert("RGB"), (0, 0))
    return img

def stars(d, seed, n=260, w=W + 80, h=int(H * 0.85), t=0.0):
    rng = random.Random(seed)
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        r = rng.choice([1, 1, 1.6, 2.4, 3.2])
        tw = 0.65 + 0.35 * math.sin(t * 3 + rng.uniform(0, 6.28))
        v = int(rng.randint(150, 255) * tw)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(v, v, min(255, v + 20)))
        if r > 3:
            d.line([(x - 9, y), (x + 9, y)], fill=(v, v, 255), width=1)
            d.line([(x, y - 9), (x, y + 9)], fill=(v, v, 255), width=1)

def glow(img, cx, cy, r, color, alpha=110):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse([cx - r, cy - r, cx + r, cy + r],
                                  fill=color + (alpha,))
    base = img.convert("RGBA")
    img.paste(Image.alpha_composite(base, layer.filter(
        ImageFilter.GaussianBlur(r * 0.45))).convert("RGB"), (0, 0))

def grid_horizon(d, pal, horizon=1010):
    for i in range(-10, 11):
        d.line([(W / 2 + i * 34, horizon), (W / 2 + i * 150, H)],
               fill=pal["accent"], width=2)
    for i in range(7):
        y = horizon + (i * i) * 6 + i * 8
        if y < H:
            d.line([(0, y), (W, y)], fill=pal["pink"], width=2)
    d.line([(0, horizon), (W, horizon)], fill=pal["gold"], width=3)

def aurora(img, pal, t=0.0, y0=210):
    """Flowing New Age aurora ribbons across the upper sky."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for band, col in enumerate([pal["accent"], pal["pink"], pal["neb3"]]):
        pts = []
        for x in range(-40, W + 41, 40):
            y = y0 + band * 46 + math.sin(x / 150 + t * 0.8 + band) * 42
            pts.append((x, y))
        d.line(pts, fill=col + (175 - band * 35,), width=34 - band * 7)
    img.paste(Image.alpha_composite(img.convert("RGBA"),
              layer.filter(ImageFilter.GaussianBlur(16))).convert("RGB"), (0, 0))

def crystal_cluster(d, pal, cx, base, s=1.0, flip=1):
    """Foreground crystal shards framing the shot."""
    for dx, hgt, col in [(-52, 150, pal["neb3"]), (0, 230, pal["accent"]),
                         (48, 120, pal["pink"])]:
        x = cx + flip * dx * s
        d.polygon([(x, base - hgt * s), (x + 30 * s, base),
                   (x - 30 * s, base)], fill=col + (235,),
                  outline=(255, 255, 255))
        d.polygon([(x, base - hgt * s), (x + 30 * s, base), (x, base)],
                  fill=(255, 255, 255, 120))

def crescent(d, pal, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=pal["gold"] + (255,))
    d.ellipse([cx - r * 0.25, cy - r * 0.95, cx + r * 1.65, cy + r * 0.95],
              fill=(22, 10, 62, 255))

def vignette(img):
    layer = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(layer)
    d.ellipse([-W * 0.35, -H * 0.18, W * 1.35, H * 1.12], fill=255)
    layer = layer.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new("RGB", img.size, (4, 2, 18))
    return Image.composite(img, dark, layer)

def chrome_text(img, text, cy, size, pal):
    f = font(size)
    mask = Image.new("L", (W, size * 2), 0)
    md = ImageDraw.Draw(mask)
    box = md.textbbox((0, 0), text, font=f, stroke_width=3)
    tw = box[2] - box[0]
    md.text(((W - tw) / 2 - box[0], size * 0.35), text, font=f, fill=255,
            stroke_width=3, stroke_fill=255)
    grad = Image.new("RGB", mask.size)
    gd = ImageDraw.Draw(grad)
    stops = [(255, 255, 255), pal["accent"], (30, 20, 90), pal["pink"],
             pal["gold"], (255, 255, 255)]
    for y in range(mask.height):
        t = y / mask.height * (len(stops) - 1)
        i = min(len(stops) - 2, int(t))
        gd.line([(0, y), (W, y)], fill=lerp(stops[i], stops[i + 1], t - i))
    # dark outline pass, then chrome fill
    shadow = Image.new("RGB", mask.size, (8, 2, 30))
    img.paste(shadow, (0, int(cy - size * 0.35) + 6), mask)
    img.paste(grad, (0, int(cy - size * 0.35)), mask)

def centred(d, text, cy, size, fill, spacing=0):
    f = font(size)
    box = d.textbbox((0, 0), text, font=f)
    x = (W - (box[2] - box[0])) / 2 - box[0]
    d.text((x + 3, cy + 3), text, font=f, fill=(6, 2, 24),
           stroke_width=5, stroke_fill=(6, 2, 24))
    d.text((x, cy), text, font=f, fill=fill,
           stroke_width=2, stroke_fill=(20, 8, 54))

def gate(img, pal, cx=430, cy=560, r=300):
    glow(img, cx, cy, r * 1.05, pal["neb2"], 80)
    d = ImageDraw.Draw(img)
    for rr, col, wd in [(r, pal["gold"], 14), (r - 34, pal["accent"], 6),
                        (r - 62, pal["pink"], 4)]:
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col, width=wd)
    for i in range(24):  # rune ticks on the ring
        a = i * math.pi / 12
        x1, y1 = cx + math.cos(a) * (r - 50), cy + math.sin(a) * (r - 50)
        x2, y2 = cx + math.cos(a) * (r - 18), cy + math.sin(a) * (r - 18)
        d.line([(x1, y1), (x2, y2)], fill=(255, 255, 255), width=5)
    for sx in (cx - r - 46, cx + r + 46):  # pillars
        d.polygon([(sx - 34, cy + r + 190), (sx - 20, cy - 40),
                   (sx + 20, cy - 40), (sx + 34, cy + r + 190)],
                  fill=(24, 14, 58), outline=pal["gold"])
        d.polygon([(sx, cy - 150), (sx - 30, cy - 40), (sx + 30, cy - 40)],
                  fill=pal["accent"])

def traveller(img, pal, cx, base, h, t=0.0, flip=1):
    """Hooded star-traveller: big cloak, glowing eyes, crystal staff."""
    bob = math.sin(t * 2.2) * 6
    top = base - h + bob
    d = ImageDraw.Draw(img, "RGBA")
    glow(img, cx + flip * h * 0.34, top + h * 0.16, h * 0.20, pal["accent"], 120)
    d = ImageDraw.Draw(img, "RGBA")
    w2 = h * 0.34
    # flowing scarf
    wave = math.sin(t * 3) * h * 0.03
    d.polygon([(cx, top + h * 0.26), (cx - flip * w2 * 1.55, top + h * 0.27 + wave),
               (cx - flip * w2 * 1.95, top + h * 0.36 + wave),
               (cx - flip * w2 * 1.45, top + h * 0.40 + wave),
               (cx - flip * w2 * 1.70, top + h * 0.47 + wave),
               (cx - flip * w2 * 1.05, top + h * 0.43 + wave),
               (cx, top + h * 0.40)], fill=pal["pink"] + (235,),
              outline=pal["gold"])
    # cloak
    d.polygon([(cx, top + h * 0.10), (cx - w2 * 0.72, top + h * 0.42),
               (cx - w2, base + bob), (cx - w2 * 0.3, base - h * 0.03 + bob),
               (cx + w2 * 0.35, base + bob), (cx + w2 * 0.95, base - h * 0.02 + bob),
               (cx + w2 * 0.66, top + h * 0.40)], fill=pal["cloak"] + (255,))
    d.polygon([(cx, top + h * 0.10), (cx + w2 * 0.66, top + h * 0.40),
               (cx + w2 * 0.95, base - h * 0.02 + bob), (cx + w2 * 0.30, base + bob)],
              fill=pal["cloak2"] + (200,))
    # cloak stars + gold trim
    rng = random.Random(7)
    for _ in range(26):
        x = cx + rng.uniform(-w2 * 0.8, w2 * 0.8)
        y = top + rng.uniform(h * 0.45, h * 0.95)
        r = rng.uniform(2, 5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=pal["gold"] + (255,))
    d.line([(cx - w2, base + bob), (cx + w2 * 0.95, base - h * 0.02 + bob)],
           fill=pal["gold"], width=max(3, int(h * 0.012)))
    # cloak fold lines, diagonal sash and star satchel
    for fx in (-0.55, -0.22, 0.22, 0.55):
        d.line([(cx + fx * w2 * 0.55, top + h * 0.46),
                (cx + fx * w2, base - h * 0.03 + bob)],
               fill=(255, 255, 255, 70), width=max(2, int(h * 0.008)))
    d.polygon([(cx - w2 * 0.62, top + h * 0.52), (cx + w2 * 0.55, top + h * 0.64),
               (cx + w2 * 0.50, top + h * 0.675), (cx - w2 * 0.66, top + h * 0.555)],
              fill=pal["pink"] + (255,), outline=pal["gold"])
    sx2, sy2 = cx - flip * w2 * 0.52, top + h * 0.70
    d.rounded_rectangle([sx2 - h * 0.075, sy2, sx2 + h * 0.075, sy2 + h * 0.13],
                        radius=int(h * 0.03), fill=(24, 14, 58, 255),
                        outline=pal["accent"], width=max(2, int(h * 0.008)))
    d.polygon([(sx2, sy2 + h * 0.025), (sx2 + h * 0.035, sy2 + h * 0.065),
               (sx2, sy2 + h * 0.105), (sx2 - h * 0.035, sy2 + h * 0.065)],
              fill=pal["accent"] + (255,))
    # hood + shadow face + eyes
    hr = h * 0.185
    d.polygon([(cx - hr * 0.9, top + hr * 0.7), (cx + hr * 0.35, top - hr * 0.55),
               (cx + hr * 0.95, top + hr * 0.7)], fill=pal["cloak2"] + (255,))
    d.ellipse([cx - hr, top, cx + hr, top + hr * 2.15], fill=pal["cloak2"] + (255,),
              outline=pal["gold"], width=max(3, int(h * 0.01)))
    d.ellipse([cx - hr * 0.68, top + hr * 0.34, cx + hr * 0.68, top + hr * 1.72],
              fill=(8, 4, 26, 255), outline=pal["pink"],
              width=max(2, int(h * 0.008)))
    for i in range(12):  # tiny rune ticks inside the hood rim
        a = i * math.pi / 6
        x1 = cx + math.cos(a) * hr * 0.82
        y1 = top + hr * 1.03 + math.sin(a) * hr * 0.88
        x2 = cx + math.cos(a) * hr * 0.94
        y2 = top + hr * 1.03 + math.sin(a) * hr * 1.0
        d.line([(x1, y1), (x2, y2)], fill=(255, 255, 255, 220),
               width=max(2, int(h * 0.006)))
    for ex in (-0.30, 0.30):
        ey = top + hr * 1.0
        d.ellipse([cx + ex * hr - hr * 0.11, ey - hr * 0.07,
                   cx + ex * hr + hr * 0.11, ey + hr * 0.07],
                  fill=pal["accent"] + (255,))
    # gold crescent pendant below the shadow face
    py = top + hr * 2.05
    d.pieslice([cx - hr * 0.34, py, cx + hr * 0.34, py + hr * 0.68], 300, 240,
               fill=pal["gold"] + (255,))
    # staff + crystal
    sx = cx + flip * w2 * 1.02
    d.line([(sx, base + bob), (sx - flip * h * 0.05, top + h * 0.10)],
           fill=(120, 72, 30), width=max(5, int(h * 0.018)))
    kx, ky, kr = sx - flip * h * 0.05, top + h * 0.07, h * 0.085
    d.polygon([(kx, ky - kr * 1.5), (kx + kr, ky), (kx, ky + kr * 1.5),
               (kx - kr, ky)], fill=pal["accent"] + (255,), outline=(255, 255, 255))
    d.polygon([(kx, ky - kr * 1.5), (kx + kr, ky), (kx, ky)],
              fill=(255, 255, 255, 220))

def deer(img, pal, cx, base, h, t=0.0):
    """Cosmic guardian stag with galaxy antlers."""
    d = ImageDraw.Draw(img, "RGBA")
    col = (10, 60, 72, 255) if pal["char"] > 1 else (28, 16, 74, 255)
    body_y = base - h * 0.52
    for lx in (-0.30, -0.18, 0.20, 0.32):  # legs
        d.line([(cx + lx * h, body_y), (cx + lx * h * 1.08, base)],
               fill=col, width=int(h * 0.055))
    d.ellipse([cx - h * 0.42, body_y - h * 0.20, cx + h * 0.42, body_y + h * 0.18],
              fill=col, outline=pal["accent"], width=4)
    rng = random.Random(11)  # starfield coat
    for _ in range(70):
        x, y = cx + rng.uniform(-0.38, 0.38) * h, body_y + rng.uniform(-0.16, 0.14) * h
        r = rng.uniform(1.5, 4.5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 230))
    hx, hy = cx + h * 0.46, body_y - h * 0.42  # neck + head
    d.line([(cx + h * 0.30, body_y - h * 0.08), (hx, hy + h * 0.10)],
           fill=col, width=int(h * 0.13))
    d.polygon([(hx - h * 0.10, hy - h * 0.08), (hx + h * 0.20, hy + h * 0.02),
               (hx + h * 0.16, hy + h * 0.13), (hx - h * 0.06, hy + h * 0.14)],
              fill=col, outline=pal["gold"])
    d.ellipse([hx + h * 0.02, hy, hx + h * 0.07, hy + h * 0.05],
              fill=pal["gold"] + (255,))
    for sgn in (-1, 1):  # branching antlers holding stars
        bx, by = hx - h * 0.02, hy - h * 0.06
        for k in range(4):
            a = -math.pi / 2 + sgn * (0.25 + k * 0.28)
            ex, ey = bx + math.cos(a) * h * 0.34, by + math.sin(a) * h * 0.34
            d.line([(bx, by), (ex, ey)], fill=pal["gold"], width=max(3, int(h * 0.014)))
            for j in (0.45, 0.75):
                mx, my = bx + (ex - bx) * j, by + (ey - by) * j
                d.line([(mx, my), (mx + sgn * h * 0.10, my - h * 0.12)],
                       fill=pal["gold"], width=max(2, int(h * 0.009)))
            r = h * 0.022
            d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=pal["pink"] + (255,))

def background(scene, pal):
    img = nebula(gradient(pal), pal, seed=100 + scene)
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, 200 + scene)
    ox, oy = 40, 70  # crop margin; scene art in final-frame coords + offset
    def shift(fn, *a, **k):
        fn(*a, **k)
    if scene in (0, 7):
        pass  # gate drawn per-frame (pulse) on cropped frame
    elif scene == 1:  # crystal comet ship
        glow(img, 400 + ox, 520 + oy, 260, pal["neb1"], 90)
        d = ImageDraw.Draw(img, "RGBA")
        for i in range(9):  # comet tail
            y = 560 + oy + i * 26
            d.line([(40 + ox, y + 190), (330 + ox, 540 + oy + i * 8)],
                   fill=(pal["accent"] if i % 2 else pal["pink"]) + (200 - i * 16,),
                   width=10 - i)
    elif scene == 2:  # ringed planet
        glow(img, 360 + ox, 470 + oy, 330, pal["neb3"], 90)
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy, r = 360 + ox, 470 + oy, 215
        # shaded sphere: soft airbrushed bands, lit from upper left,
        # dark terminator lower right, bright rim -- not flat stripes
        for i in range(90):
            yy = cy - r + i * (2 * r / 89)
            half = math.sqrt(max(0, r * r - (yy - cy) ** 2))
            band = 0.5 + 0.5 * math.sin(i / 89 * math.pi * 7)
            base = lerp(pal["neb3"], pal["pink"], band * 0.75)
            base = lerp(base, pal["accent"], max(0.0, 0.55 - i / 89) * 0.8)
            for seg in range(24):
                x1 = cx - half + 2 * half * seg / 24
                x2 = cx - half + 2 * half * (seg + 1) / 24
                lit = 1.0 - 0.62 * max(0.0, (seg / 24 - 0.35)) \
                    - 0.30 * max(0.0, i / 89 - 0.55)
                c = tuple(max(0, min(255, int(v * lit))) for v in base)
                d.line([(x1, yy), (x2 + 1, yy)], fill=c + (255,),
                       width=int(2 * r / 89) + 2)
        d.arc([cx - r, cy - r, cx + r, cy + r], 95, 285,
              fill=(255, 255, 255, 255), width=5)
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  outline=(255, 220, 160, 200), width=2)
        for rr, col in [(330, pal["gold"]), (385, pal["accent"]), (440, pal["pink"])]:
            d.arc([cx - rr, cy - rr * 0.30, cx + rr, cy + rr * 0.30], 0, 360,
                  fill=col + (255,), width=9)
    elif scene == 5:  # portal storm swirl
        glow(img, 360 + ox, 560 + oy, 340, pal["neb1"], 100)
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(46):
            a0 = k * 0.42
            r0 = 30 + k * 7.5
            pts = [(360 + ox + math.cos(a0 + j * 0.09) * (r0 + j * 3),
                    560 + oy + math.sin(a0 + j * 0.09) * (r0 + j * 3) * 1.25)
                   for j in range(9)]
            d.line(pts, fill=[pal["accent"], pal["pink"], pal["gold"]][k % 3] + (230,),
                   width=6)
    return img

def scene_frame(scene, p, t, pal, bgs):
    """p = progress 0..1 inside the 7.5-second scene."""
    bg = bgs[scene]
    zoom = 1.0 + 0.05 * p
    cw, ch = int(W / zoom), int(H / zoom)
    x0 = int((bg.width - cw) / 2 + math.sin(p * math.pi) * 18)
    y0 = int((bg.height - ch) / 2 - p * 26)
    img = bg.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, 900 + scene, n=70, w=W, h=int(H * 0.8), t=t)
    cs = pal["char"]
    if scene == 0:
        aurora(img, pal, t, 250)
        gate(img, pal, cx=410, cy=560, r=295)
        grid_horizon(ImageDraw.Draw(img, "RGBA"), pal, 1030)
        traveller(img, pal, 285, 1205, int(600 * cs), t)
        d = ImageDraw.Draw(img, "RGBA")
        crystal_cluster(d, pal, 52, 1280, 0.85)
        crystal_cluster(d, pal, 672, 1280, 0.7, flip=-1)
        chrome_text(img, "ASTRAL AGE", 96, 80, pal)
        centred(ImageDraw.Draw(img), "ONE MINUTE OF STAR MAGIC",
                196, 30, (255, 255, 255))
    elif scene == 1:
        sx = 150 + p * 400
        sy = 560 - p * 150 + math.sin(t * 2) * 14
        glow(img, sx, sy, 220, pal["accent"], 120)
        d = ImageDraw.Draw(img, "RGBA")
        crescent(d, pal, 620, 210, 44)
        for i in range(9):  # comet trail streaming behind the ship
            y = sy - 70 + i * 22
            d.line([(sx - 360, y + 120), (sx - 130, y)],
                   fill=(pal["accent"] if i % 2 else pal["pink"]) + (215 - i * 18,),
                   width=11 - i)
        # crystal comet ship: long faceted prow, glass dome, twin sails
        d.polygon([(sx + 240, sy + 6), (sx + 60, sy - 88), (sx - 170, sy - 52),
                   (sx - 110, sy + 78), (sx + 90, sy + 66)],
                  fill=pal["accent"] + (255,), outline=(255, 255, 255))
        d.polygon([(sx + 240, sy + 6), (sx + 60, sy - 88), (sx + 20, sy + 16)],
                  fill=(255, 255, 255, 230))
        d.polygon([(sx - 170, sy - 52), (sx - 110, sy + 78), (sx + 20, sy + 16)],
                  fill=pal["neb3"] + (235,))
        d.pieslice([sx - 30, sy - 150, sx + 110, sy - 10], 180, 360,
                   fill=(190, 240, 255, 235), outline=pal["gold"], width=5)
        d.ellipse([sx + 22, sy - 112, sx + 58, sy - 76], fill=pal["pink"] + (255,))
        d.polygon([(sx - 60, sy - 70), (sx - 84, sy - 300), (sx + 52, sy - 92)],
                  fill=pal["pink"] + (240,), outline=pal["gold"])
        d.polygon([(sx - 90, sy + 58), (sx - 150, sy + 250), (sx + 10, sy + 72)],
                  fill=pal["neb3"] + (240,), outline=pal["gold"])
        for px in (-90, -30, 30):  # lit portholes along the hull
            d.ellipse([sx + px, sy + 18, sx + px + 26, sy + 44],
                      fill=pal["gold"] + (255,), outline=(255, 255, 255), width=3)
        # planet horizon + lead watching from a crystal cliff
        d.ellipse([-260, 1040, 980, 1590], fill=(24, 12, 66, 255),
                  outline=pal["accent"], width=5)
        d.arc([-260, 1040, 980, 1590], 180, 360, fill=pal["pink"] + (255,), width=8)
        traveller(img, pal, 190, 1180, int(470 * cs), t)
        d = ImageDraw.Draw(img, "RGBA")
        crystal_cluster(d, pal, 640, 1280, 0.8, flip=-1)
        crystal_cluster(d, pal, 470, 1280, 0.5)
        centred(d, "THE CRYSTAL COMET", 1200, 44, (255, 255, 255))
    elif scene == 2:
        # floating temple islands
        for cx, cy, s in [(165, 880, 1.05), (430, 1030, 1.25), (615, 800, 0.72)]:
            bob = math.sin(t * 1.6 + cx) * 10
            d.polygon([(cx - 130 * s, cy + bob), (cx + 130 * s, cy + bob),
                       (cx + 40 * s, cy + 130 * s + bob), (cx - 40 * s, cy + 130 * s + bob)],
                      fill=(30, 18, 70, 255), outline=pal["accent"])
            for k in range(-2, 3):
                px = cx + k * 44 * s
                d.rectangle([px - 9 * s, cy - 120 * s + bob, px + 9 * s, cy + bob],
                            fill=(240, 230, 255, 255))
            d.polygon([(cx - 135 * s, cy - 120 * s + bob), (cx + 135 * s, cy - 120 * s + bob),
                       (cx, cy - 205 * s + bob)], fill=pal["gold"] + (255,))
            glow(img, cx, cy - 150 * s + bob, 60 * s, pal["pink"], 90)
            d = ImageDraw.Draw(img, "RGBA")
            for wx in (-70, 0, 70):  # light waterfalls off each island
                d.line([(cx + wx * s, cy + 90 * s + bob),
                        (cx + wx * s * 0.6, cy + 300 * s + bob)],
                       fill=pal["accent"] + (150,), width=int(7 * s))
        d.arc([110, 740, 540, 980], 15, 165, fill=pal["gold"] + (255,), width=7)
        traveller(img, pal, 580, 1140, int(400 * cs), t)
        d = ImageDraw.Draw(img, "RGBA")
        crystal_cluster(d, pal, 60, 1280, 0.8)
        crystal_cluster(d, pal, 665, 1280, 0.65, flip=-1)
        centred(d, "TEMPLES OF THE RING", 118, 42, (255, 255, 255))
    elif scene == 3:
        aurora(img, pal, t, 230)
        glow(img, 470, 560, 300, pal["neb2"], 80)
        crescent(ImageDraw.Draw(img, "RGBA"), pal, 82, 320, 48)
        grid_horizon(ImageDraw.Draw(img, "RGBA"), pal, 1060)
        deer(img, pal, 425, 1065, 395, t)
        traveller(img, pal, 150, 1185, int(475 * cs), t)
        crystal_cluster(ImageDraw.Draw(img, "RGBA"), pal, 675, 1280, 0.6, flip=-1)
        centred(ImageDraw.Draw(img), "THE STAR GUARDIAN", 130, 46, (255, 255, 255))
    elif scene == 4:
        cx, cy = 360, 700
        glow(img, cx, cy, 330, pal["neb1"], 95)
        d = ImageDraw.Draw(img, "RGBA")
        for rr, col, wd in [(335, pal["gold"], 10), (285, pal["accent"], 6),
                            (235, pal["pink"], 5)]:
            d.ellipse([cx - rr, cy - rr * 0.42, cx + rr, cy + rr * 0.42],
                      outline=col + (255,), width=wd)
        for i in range(18):  # rotating runes
            a = i * math.pi / 9 + t * 0.7
            x, y = cx + math.cos(a) * 276, cy + math.sin(a) * 276 * 0.42
            d.line([(x - 12, y - 16), (x + 12, y + 16)], fill=(255, 255, 255), width=5)
            d.line([(x + 12, y - 16), (x - 12, y + 16)], fill=pal["gold"], width=4)
        for i in range(9):  # light pillars
            x = 90 + i * 68
            hgt = 260 + 130 * math.sin(t * 3 + i * 1.3) ** 2
            d.line([(x, cy), (x, cy - hgt)], fill=pal["accent"] + (190,), width=7)
        for i in range(8):  # floating crystals orbiting the ritual
            a = i * math.pi / 4 + t * 0.5
            x, y = cx + math.cos(a) * 300, 560 + math.sin(a) * 210
            s = 34 + (i % 3) * 10
            d.polygon([(x, y - s), (x + s * 0.55, y), (x, y + s),
                       (x - s * 0.55, y)],
                      fill=[pal["accent"], pal["pink"], pal["gold"]][i % 3] + (255,),
                      outline=(255, 255, 255))
        traveller(img, pal, cx, 1080, int(560 * cs), t)
        d = ImageDraw.Draw(img, "RGBA")
        crystal_cluster(d, pal, 55, 1280, 0.75)
        crystal_cluster(d, pal, 668, 1280, 0.75, flip=-1)
        centred(ImageDraw.Draw(img), "THE RUNE RITUAL", 130, 48, (255, 255, 255))
    elif scene == 5:
        d = ImageDraw.Draw(img, "RGBA")
        for i in range(26):  # storm shards
            rng = random.Random(i * 31 + int(t * 2))
            x, y = rng.uniform(0, W), rng.uniform(120, 1050)
            s = rng.uniform(12, 42)
            d.polygon([(x, y - s), (x + s * 0.5, y), (x, y + s), (x - s * 0.5, y)],
                      fill=[pal["accent"], pal["pink"], pal["gold"]][i % 3] + (235,))
        grid_horizon(d, pal, 1120)
        traveller(img, pal, 360, 1225, int(545 * cs), t)
        d = ImageDraw.Draw(img, "RGBA")
        crystal_cluster(d, pal, 55, 1280, 0.85)
        crystal_cluster(d, pal, 668, 1280, 0.85, flip=-1)
        centred(ImageDraw.Draw(img), "THE PORTAL STORM", 120, 48, (255, 255, 255))
    elif scene == 6:
        aurora(img, pal, t, 210)
        gate(img, pal, cx=360, cy=360, r=245)
        d = ImageDraw.Draw(img, "RGBA")
        for i in range(9):  # stairs of light, perspective treads
            y = 1180 - i * 82
            wdt = 560 - i * 42
            col = pal["gold"] if i % 2 else pal["accent"]
            d.polygon([((W - wdt) / 2, y + 26), ((W + wdt) / 2, y + 26),
                       ((W + wdt) / 2 - 34, y), ((W - wdt) / 2 + 34, y)],
                      fill=col + (255,), outline=(255, 255, 255, 255))
            d.line([((W - wdt) / 2 + 34, y), ((W + wdt) / 2 - 34, y)],
                   fill=(255, 255, 255, 255), width=4)
        traveller(img, pal, 360, 985 - p * 110, int(445 * cs), t)
        d = ImageDraw.Draw(img, "RGBA")
        crystal_cluster(d, pal, 58, 1280, 0.9)
        crystal_cluster(d, pal, 665, 1280, 0.9, flip=-1)
        centred(ImageDraw.Draw(img), "THE STAIR OF LIGHT", 90, 44, (255, 255, 255))
    else:
        aurora(img, pal, t, 240)
        gate(img, pal, cx=360, cy=545, r=305)
        grid_horizon(ImageDraw.Draw(img, "RGBA"), pal, 1050)
        deer(img, pal, 535, 1085, 255, t)
        traveller(img, pal, 285, 1155, int(610 * cs), t)
        d = ImageDraw.Draw(img, "RGBA")
        crystal_cluster(d, pal, 52, 1280, 0.8)
        crystal_cluster(d, pal, 672, 1280, 0.65, flip=-1)
        chrome_text(img, "ASTRAL AGE", 105, 82, pal)
        centred(ImageDraw.Draw(img), "ONE MINUTE OF STAR MAGIC", 205, 30,
                (255, 255, 255))
        centred(ImageDraw.Draw(img), "E P I S O D E   O N E", 1185, 38, pal["gold"])
    return vignette(img)

def frame_at(t, pal, bgs):
    scene = min(7, int(t // SCENE))
    p = (t - scene * SCENE) / SCENE
    img = scene_frame(scene, p, t, pal, bgs)
    if p > 0.92 and scene < 7:  # crossfade into next shot
        nxt = scene_frame(scene + 1, 0.0, t, pal, bgs)
        img = Image.blend(img, nxt, (p - 0.92) / 0.08)
    return img

def write_audio(path):
    """Original New Age pad + arpeggio, synthesised sine partials."""
    sr = 22050
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63],
              [196.0, 246.94, 293.66], [164.81, 220.0, 329.63]]
    samples = array("h")
    for n in range(sr * DUR):
        t = n / sr
        chord = chords[int(t // SCENE) % 4]
        v = sum(math.sin(2 * math.pi * f * t) * 0.16 +
                math.sin(2 * math.pi * f * 2 * t) * 0.05 for f in chord)
        step = int(t * 2) % 6
        arp_f = chord[step % 3] * (2 if step >= 3 else 1) * 2
        env = math.exp(-((t * 2) % 1) * 3.5)
        v += math.sin(2 * math.pi * arp_f * t) * 0.14 * env
        v *= min(1.0, t / 1.5, (DUR - t) / 2.0)
        samples.append(int(max(-1, min(1, v)) * 26000))
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(samples.tobytes())

def main():
    variant = (sys.argv[1] if len(sys.argv) > 1 else "C").upper()
    out = sys.argv[2] if len(sys.argv) > 2 else "video.mp4"
    pal = PALETTES[variant]
    bgs = [background(s, pal) for s in range(8)]
    audio = out + ".wav"
    write_audio(audio)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", audio,
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
           "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k",
           "-shortest", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(FPS * DUR):
        proc.stdin.write(frame_at(i / FPS, pal, bgs).tobytes())
    proc.stdin.close(); proc.wait()
    os.remove(audio)
    print(out)

if __name__ == "__main__":
    main()
