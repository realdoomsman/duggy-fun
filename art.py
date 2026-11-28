"""paints the site-only images into site/img/ (hero scene, nuggets, tool icons, meme-maker backgrounds).
uses the shared ms paint kit in C:/Users/Dooms/duggy-coin/paint (read-only import). run: python art.py"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, "C:/Users/Dooms/duggy-coin/paint")
from draw import P, blob, canvas, INK, WHITE  # noqa: E402
from kit import (GOLD, GOLD_HI, GRASS, HOLE, RED, SKY, SOIL, YELLOW, chart_down, full, ground, hole,  # noqa: E402
                 in_hole, layer, nugget, paint_text)
from draw import DIRT  # noqa: E402

OUT = Path(__file__).resolve().parent / "img"
OUT.mkdir(exist_ok=True)
WOOD = (150, 98, 52)
STEEL = (160, 160, 168)


def pickaxe(m, x, y, s=1.0, ang=-0.5):
    """crude pickaxe: wooden handle + grey head, rotated by ang around (x, y) = handle bottom."""
    def rot(pts):
        c, sn = math.cos(ang), math.sin(ang)
        return [(round(x + (a * c - b * sn) * s), round(y + (a * sn + b * c) * s)) for a, b in pts]
    m.shape(rot([(-10, 0), (10, 0), (12, -260), (-8, -260)]), WOOD)
    m.shape(rot([(-120, -230), (-60, -262), (0, -275), (60, -262), (120, -230), (60, -245), (0, -250), (-60, -245)]), STEEL)


def sign(m, x, y, text, s=1.0):
    m.shape(P([(-8, 0), (8, 0), (8, -150), (-8, -150)], x, y, s), WOOD)
    m.shape(P([(-110, -250), (110, -246), (106, -140), (-106, -144)], x, y, s), (235, 205, 160))
    paint_text(m, (round(x), round(y - 236 * s)), text, round(64 * s), bold=True, center=True)


def hero():
    """duggy waist-deep in his hole, pickaxe in the dirt pile, a few nuggets, a GOLD? sign. white bg."""
    W, H = 1100, 900
    base = Image.new("RGB", (W, H), WHITE)
    m = in_hole(base, 520, 700, 260, 70, 0.62, seed=41, depth=0.42, arms="up")
    pickaxe(m, 880, 640, 0.9, ang=0.45)
    sign(m, 170, 620, "GOLD?", 0.9)
    for i, (cx, cy, r) in enumerate([(820, 800, 30), (300, 820, 22), (900, 850, 18)]):
        nugget(m, cx, cy, r, seed=60 + i)
    m.leftovers([(400, 300), (640, 260), (520, 520), (780, 700)])
    im = m.image
    l, t, r, b = Image.eval(im.convert("L"), lambda v: 255 - v).point(lambda v: 255 if v > 8 else 0).getbbox()
    im.crop((max(0, l - 30), max(0, t - 30), min(W, r + 30), min(H, b + 30))).save(OUT / "hero-duggy.png", optimize=True)


def nuggets():
    for i, r in enumerate((38, 30, 46)):
        m = layer((140, 120), 300 + i)
        nugget(m, 70, 60, r, seed=300 + i * 7)
        im = m.image
        im.crop(im.getbbox()).save(OUT / f"nugget-{i + 1}.png", optimize=True)


def icon(name, paint, size=96, out=40):
    """paint big, shrink with NEAREST so it stays chunky/aliased."""
    m = layer((size, size), hash(name) & 0xffff)
    paint(m)
    m.image.resize((out, out), Image.NEAREST).save(OUT / f"tool-{name}.png", optimize=True)


def icons():
    def paw(m):
        m.shape(P(blob(48, 58, 22, 18, n=10, lump=0.08, seed=2)), (181, 131, 90), width=5)
        for cx, cy in ((26, 30), (42, 22), (58, 22), (72, 32)):
            m.shape(P(blob(cx, cy, 8, 9, n=8, lump=0.1, seed=cx)), (181, 131, 90), width=4)

    def pick(m):
        pickaxe(m, 30, 88, 0.3, ang=0.6)

    def shovel(m):
        m.shape([(46, 8), (54, 8), (54, 58), (46, 58)], WOOD, width=4)
        m.shape([(30, 56), (70, 56), (68, 80), (50, 92), (32, 80)], STEEL, width=4)

    def bucket(m):
        m.shape([(18, 30), (78, 30), (70, 88), (26, 88)], SOIL, width=5)
        m.shape(P(blob(48, 28, 32, 10, n=10, lump=0.05, seed=3)), DIRT, width=4)

    icon("paw", paw)
    icon("pick", pick)
    icon("shovel", shovel)
    icon("refill", bucket)


def backgrounds():
    S = (1000, 1000)
    # plain white
    m = canvas(S, 1)
    m.image.save(OUT / "bg-white.png", optimize=True)
    # sky + grass
    m = canvas(S, 2, bg=SKY)
    ground(m, 700)
    m.leftovers([(120, 300), (700, 160), (860, 520)])
    m.image.save(OUT / "bg-field.png", optimize=True)
    # dirt layers (cross section)
    m = canvas(S, 3, bg=SKY)
    cols = [GRASS, (183, 120, 82), (150, 98, 62), (120, 78, 44), (88, 52, 26), (60, 36, 20)]
    for i, c in enumerate(cols):
        y = 200 + i * 135
        m.shape([(-10, y), (1010, y + random.Random(i).randint(-8, 8)), (1010, 1010), (-10, 1010)], c)
    m.image.save(OUT / "bg-layers.png", optimize=True)
    # dig day: red chart going down off a white board
    m = canvas(S, 4)
    chart_down(m, 60, 120, 940, 900, n=10, seed=8, width=12)
    m.image.save(OUT / "bg-digday.png", optimize=True)
    # the mine: dark tunnel with gold specks + support beams
    m = canvas(S, 5, bg=(60, 36, 20))
    m.shape(P(blob(500, 560, 420, 380, n=24, lump=0.05, seed=9)), HOLE)
    m.shape([(80, 1010), (80, 250), (130, 250), (130, 1010)], WOOD)
    m.shape([(870, 1010), (870, 250), (920, 250), (920, 1010)], WOOD)
    m.shape([(40, 210), (960, 200), (960, 270), (40, 280)], WOOD)
    rnd = random.Random(12)
    for k in range(9):
        nugget(m, rnd.randint(180, 820), rnd.randint(360, 900), rnd.randint(22, 40), seed=k)
    m.image.save(OUT / "bg-mine.png", optimize=True)
    # gold: yellow with orange blotches
    m = canvas(S, 6, bg=YELLOW)
    rnd = random.Random(13)
    for k in range(7):
        m.shape(P(blob(rnd.randint(80, 920), rnd.randint(80, 920), rnd.randint(50, 110), rnd.randint(40, 90),
                       n=12, lump=0.15, seed=k)), GOLD, width=4)
    m.leftovers([(rnd.randint(0, 990), rnd.randint(0, 990)) for _ in range(12)])
    m.image.save(OUT / "bg-gold.png", optimize=True)
    # red day: flat red
    m = canvas(S, 7, bg=RED)
    m.image.save(OUT / "bg-red.png", optimize=True)
    # little thumbs for the picker
    for p in OUT.glob("bg-*.png"):
        if p.stem.endswith("-t"):
            continue
        Image.open(p).resize((96, 96), Image.NEAREST).save(OUT / f"{p.stem}-t.png", optimize=True)


def dirt_tile():
    """tileable-ish soil texture for the hero dirt layer (drawn on the canvas as a pattern)."""
    W = 240
    im = Image.new("RGB", (W, W), (120, 78, 44))
    d = ImageDraw.Draw(im)
    rnd = random.Random(21)
    for _ in range(90):
        x, y = rnd.randrange(W), rnd.randrange(W)
        c = rnd.choice([(88, 52, 26), (100, 64, 34), (140, 94, 56), (70, 42, 22)])
        w, h = rnd.randint(3, 10), rnd.randint(2, 7)
        for ox in (-W, 0, W):
            for oy in (-W, 0, W):
                d.rectangle((x + ox, y + oy, x + ox + w, y + oy + h), fill=c)
    for _ in range(14):
        x, y = rnd.randrange(W), rnd.randrange(W)
        d.rectangle((x, y, x + 2, y + 2), fill=(0, 0, 0))
    im.save(OUT / "dirt.png", optimize=True)


if __name__ == "__main__":
    hero()
    nuggets()
    icons()
    backgrounds()
    dirt_tile()
    print("ok", sorted(p.name for p in OUT.iterdir() if p.is_file()))
