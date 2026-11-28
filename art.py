"""paints every site-only image into site/img/ with the shared ms paint kit (aliased, wobbly mouse lines):
hero duggy (2 boil frames), logo boil frames, frames/buttons (9-slice), lines, dividers, scribbles, icons,
cursor, click-holes, pop-out duggy layers, nuggets, tool icons, meme-maker scenes, dirt texture.
imports C:/Users/Dooms/duggy-coin/paint read-only. run: python art.py"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, "C:/Users/Dooms/duggy-coin/paint")
from draw import DIRT, INK, WHITE, BROWN, DARK, SNOUT, PINK, P, blob, canvas  # noqa: E402
from kit import (GOLD, GOLD_HI, GRASS, HOLE, RED, SKY, SOIL, YELLOW, chart_down, full, ground, hole,  # noqa: E402
                 layer, nugget, paint_text, clip_below)
from make import Mouse  # noqa: E402

OUT = Path(__file__).resolve().parent / "img"
OUT.mkdir(exist_ok=True)
WOOD = (150, 98, 52)
STEEL = (160, 160, 168)
GREY = (192, 192, 192)
KEY = (255, 0, 255)


def save(im, name, colors=64):
    """flat ms paint colours -> palette png (small files, same pixels)."""
    if im.mode == "RGBA":
        a = im.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
        rgb = im.convert("RGB")
        q = rgb.quantize(colors=colors, method=Image.MEDIANCUT, dither=Image.NONE)
        pal = q.getpalette()[: colors * 3]
        # reserve an index for transparency
        idx = min(len(pal) // 3, 255)
        q.putpalette(pal + [0, 0, 0] * (256 - len(pal) // 3))
        q.paste(idx, mask=Image.eval(a, lambda v: 255 - v))
        q.save(OUT / name, optimize=True, transparency=idx)
    else:
        im.convert("RGB").quantize(colors=colors, method=Image.MEDIANCUT, dither=Image.NONE).save(OUT / name, optimize=True)


def keyed(m):
    """RGB image painted on KEY magenta -> RGBA with magenta removed (keeps white eyes/specks)."""
    im = m.image.convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][:3] == KEY:
                px[x, y] = (0, 0, 0, 0)
    return im


def crop_alpha(im, pad=4):
    l, t, r, b = im.getbbox()
    return im.crop((max(0, l - pad), max(0, t - pad), min(im.width, r + pad), min(im.height, b + pad)))


def pickaxe(m, x, y, s=1.0, ang=-0.5):
    def rot(pts):
        c, sn = math.cos(ang), math.sin(ang)
        return [(round(x + (a * c - b * sn) * s), round(y + (a * sn + b * c) * s)) for a, b in pts]
    m.shape(rot([(-10, 0), (10, 0), (12, -260), (-8, -260)]), WOOD)
    m.shape(rot([(-120, -230), (-60, -262), (0, -275), (60, -262), (120, -230), (60, -245), (0, -250), (-60, -245)]), STEEL)


def sign(m, x, y, text, s=1.0):
    m.shape(P([(-8, 0), (8, 0), (8, -150), (-8, -150)], x, y, s), WOOD)
    m.shape(P([(-110, -250), (110, -246), (106, -140), (-106, -144)], x, y, s), (235, 205, 160))
    paint_text(m, (round(x), round(y - 236 * s)), text, round(64 * s), bold=True, center=True)


# ------------------------------------------------------------------------------------------ hero
def hero_frame(seed):
    W, H = 1100, 900
    m = Mouse((W, H), seed)
    m.image.paste(KEY, (0, 0, W, H))
    cx, cy, rx, ry, s = 520, 700, 260, 70, 0.62
    hole(m, cx, cy, rx, ry, seed=41, back_only=True)
    lay = layer((W, H), seed + 5)
    full(lay, cx - 510 * s, cy + 1180 * s * 0.42 - 1180 * s, s, arms="up")
    cut = clip_below(lay.image, cy + ry * 0.1)
    m.image.paste(cut, (0, 0), cut)
    m.draw = ImageDraw.Draw(m.image)
    hole(m, cx, cy, rx, ry, seed=41, front_only=True)
    pickaxe(m, 880, 640, 0.9, ang=0.45)
    sign(m, 170, 620, "GOLD?", 0.9)
    for i, (x, y, r) in enumerate([(820, 800, 30), (300, 820, 22), (900, 850, 18)]):
        nugget(m, x, y, r, seed=60 + i)
    m.leftovers([(400, 300), (640, 260), (520, 520), (780, 700)])
    return keyed(m)


def hero():
    a, b = hero_frame(11), hero_frame(12)
    box = a.getbbox()
    box = (box[0] - 20, box[1] - 20, box[2] + 20, box[3] + 20)
    save(a.crop(box), "hero-a.png")
    save(b.crop(box), "hero-b.png")
    print("hero", a.crop(box).size)


# ------------------------------------------------------------------------------------------ logo boil
def logo_frame(seed, size=210):
    rnd = random.Random(seed)
    W, H = 1300, 340
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x = 30
    for ch in "DUGGY":
        m = layer((300, 340), seed + ord(ch))
        w, h = paint_text(m, (10, 40), ch, size, fill=BROWN, bold=True, stroke=9)
        letter = m.image.crop((0, 0, w + 20, 340)).rotate(rnd.uniform(-4, 4), resample=Image.NEAREST, expand=False)
        im.paste(letter, (x + rnd.randint(-3, 3), rnd.randint(-5, 5)), letter)
        x += w - 14
    return im


def logo():
    a, b = logo_frame(1), logo_frame(2)
    l1, t1, r1, b1 = a.getbbox()
    l2, t2, r2, b2 = b.getbbox()
    box = (min(l1, l2) - 4, min(t1, t2) - 4, max(r1, r2) + 4, max(b1, b2) + 4)
    save(a.crop(box), "logo-a.png", 16)
    save(b.crop(box), "logo-b.png", 16)
    print("logo", a.crop(box).size)


# ------------------------------------------------------------------------------------------ frames / ui
def rect_pts(x0, y0, x1, y1, step=30):
    pts = []
    for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        n = max(1, round(math.hypot(bx - ax, by - ay) / step))
        pts += [(ax + (bx - ax) * i / n, ay + (by - ay) * i / n) for i in range(n)]
    return pts


def frame(name, fill, size=120, sh=7, width=4, seed=0, line=INK, shadow=True):
    m = layer((size, size), seed)
    inset = 4
    end = size - inset - (sh if shadow else 0)
    if shadow:
        m.draw.polygon(m.points(rect_pts(inset + sh, inset + sh, end + sh, end + sh) + [(inset + sh, inset + sh)], 1), fill=INK)
    pts = m.points(rect_pts(inset, inset, end, end) + [(inset, inset)], 1.4)
    m.draw.polygon(pts, fill=fill)
    m.stroke(pts, line, width)
    save(m.image, name, 16)


def lines():
    # horizontal + vertical hand lines (tile seamlessly: ends at the same height)
    m = layer((600, 12), 5)
    pts = m.points([(-6, 6), (606, 6)], 1.5)
    m.stroke(pts, INK, 4)
    save(m.image, "line-h.png", 4)
    m = layer((12, 600), 6)
    pts = m.points([(6, -6), (6, 606)], 1.5)
    m.stroke(pts, INK, 4)
    save(m.image, "line-v.png", 4)
    # gold marker scribble for headings
    m = layer((620, 44), 7)
    for k, y in enumerate((20, 27)):
        pts = m.points([(8 + k * 14, y), (300, y - 4 + k * 5), (610 - k * 20, y + 2)], 3)
        m.stroke(pts, GOLD, 11)
    save(m.image, "scribble.png", 8)
    # title bar buttons
    m = layer((96, 30), 8)
    for i, g in enumerate(("_", "o", "x")):
        x = 2 + i * 31
        m.shape([(x, 2), (x + 28, 2), (x + 28, 27), (x, 27)], GREY, width=3)
        if g == "_":
            m.line([(x + 8, 20), (x + 20, 20)], width=4, wobble=0.5)
        elif g == "o":
            m.line([(x + 8, 8), (x + 20, 8), (x + 20, 20), (x + 8, 20), (x + 8, 8)], width=3, wobble=0.5)
        else:
            m.line([(x + 8, 8), (x + 20, 21)], width=4, wobble=0.5)
            m.line([(x + 20, 8), (x + 8, 21)], width=4, wobble=0.5)
    save(m.image, "tb-btns.png", 8)


def divider():
    """repeat-x ground strip: dirt piles on top of a soil band with little holes + gold specks."""
    W, H = 900, 96
    m = layer((W, H), 9)
    rnd = random.Random(9)
    for cx in (120, 470, 760):
        rx = rnd.randint(44, 74)
        m.shape(P(blob(cx, 52, rx, 30, n=14, lump=0.1, seed=cx)), SOIL, width=4)
    m.shape([(-12, 50), (W + 12, 50), (W + 12, 86), (-12, 86)], SOIL, width=5)
    for cx in (300, 640, 40):
        m.shape(P(blob(cx, 68, 30, 8, n=12, lump=0.06, seed=cx)), HOLE, width=3)
    for _ in range(16):
        x, y = rnd.randint(0, W - 10), rnd.randint(56, 80)
        m.spot(x, y, rnd.randint(4, 7), rnd.randint(3, 5))
    for _ in range(8):
        x, y = rnd.randint(10, W - 10), rnd.randint(56, 80)
        m.draw.rectangle((x, y, x + 4, y + 3), fill=GOLD_HI)
    save(m.image.crop((4, 0, W - 4, H)), "divider.png", 16)


# ------------------------------------------------------------------------------------------ icons
def icon(name, paint, size=128, out=64, seed=None):
    m = layer((size, size), seed if seed is not None else sum(map(ord, name)))
    paint(m)
    im = m.image.resize((out, out), Image.NEAREST)
    save(im, f"ic-{name}.png", 24)


def icons():
    def shovel(m):
        m.shape([(58, 8), (70, 8), (70, 78), (58, 78)], WOOD)
        m.shape([(46, 6), (82, 6), (82, 18), (46, 18)], WOOD)
        m.shape([(36, 76), (92, 76), (88, 104), (64, 122), (40, 104)], STEEL)

    def pick(m):
        pickaxe(m, 40, 118, 0.4, ang=0.6)

    def gold(m):
        nugget(m, 64, 70, 38, seed=4)

    def scroll(m):
        m.shape([(22, 20), (100, 20), (108, 104), (30, 108)], (240, 228, 190))
        m.shape(P(blob(22, 64, 12, 46, n=10, lump=0.05, seed=2)), (220, 200, 150))
        for y in (40, 58, 76, 92):
            m.line([(42, y), (92, y + 2)], width=3, wobble=1)

    def bubble(m):
        m.shape(P(blob(64, 54, 54, 40, n=16, lump=0.05, seed=3)) , WHITE)
        m.shape([(40, 86), (58, 92), (30, 118)], WHITE)
        for x in (44, 64, 84):
            m.spot(x - 4, 50, 8, 8)

    def picture(m):
        m.shape([(10, 18), (118, 14), (120, 110), (8, 112)], SKY)
        m.shape([(10, 80), (118, 76), (120, 110), (8, 112)], GRASS)
        m.shape(P(blob(64, 62, 22, 22, n=12, lump=0.05, seed=5)), BROWN)
        m.spot(55, 56, 5, 6)
        m.spot(68, 56, 5, 6)

    def green(m):
        m.shape([(8, 16), (120, 12), (122, 112), (6, 114)], (240, 224, 214))
        paint_text(m, (16, 18), ">", 84, fill=(120, 153, 34), bold=True)
        m.line([(60, 66), (110, 64)], fill=(120, 153, 34), width=6)

    def sticker(m):
        m.shape([(16, 16), (110, 14), (112, 80), (78, 112), (14, 112)], WHITE)
        m.shape([(112, 80), (78, 112), (84, 84)], GREY)
        m.shape(P(blob(56, 58, 24, 24, n=12, lump=0.05, seed=8)), BROWN)
        m.spot(48, 52, 5, 6)
        m.spot(62, 52, 5, 6)

    def film(m):
        m.shape([(8, 26), (120, 22), (122, 106), (6, 108)], (40, 40, 40))
        for x in range(14, 116, 20):
            m.draw.rectangle((x, 30, x + 9, 38), fill=WHITE)
            m.draw.rectangle((x, 92, x + 9, 100), fill=WHITE)
        m.shape([(48, 48), (86, 66), (48, 84)], GOLD)

    def brush(m):  # ms paint pencil
        m.shape([(96, 10), (118, 32), (46, 104), (24, 82)], YELLOW)
        m.shape([(24, 82), (46, 104), (12, 118)], (240, 200, 150))
        m.shape([(12, 118), (18, 108), (22, 114)], INK, width=3)
        m.shape([(96, 10), (118, 32), (110, 40), (88, 18)], PINK)

    def coin(m):
        m.shape(P(blob(64, 64, 52, 52, n=20, lump=0.03, seed=9)), GOLD)
        m.shape(P(blob(64, 64, 36, 36, n=16, lump=0.04, seed=10)), GOLD_HI, width=3)
        paint_text(m, (64, 30), "D", 52, bold=True, center=True)

    def sound_on(m):
        m.shape([(14, 48), (38, 48), (68, 20), (68, 108), (38, 80), (14, 80)], GREY)
        m.line([(84, 44), (96, 64), (84, 84)], width=5)
        m.line([(98, 30), (116, 64), (98, 98)], width=5)

    def sound_off(m):
        m.shape([(14, 48), (38, 48), (68, 20), (68, 108), (38, 80), (14, 80)], GREY)
        m.line([(82, 46), (114, 82)], fill=RED, width=7)
        m.line([(114, 46), (82, 82)], fill=RED, width=7)

    def paw(m):
        m.shape(P(blob(64, 80, 30, 24, n=10, lump=0.08, seed=2)), BROWN)
        for cx, cy in ((30, 42), (52, 28), (78, 28), (100, 44)):
            m.shape(P(blob(cx, cy, 12, 14, n=8, lump=0.1, seed=cx)), BROWN)

    def bucket(m):
        m.shape([(20, 34), (108, 34), (96, 118), (32, 118)], SOIL)
        m.shape(P(blob(64, 32, 46, 14, n=12, lump=0.05, seed=3)), DIRT)

    def comics(m):
        for i in range(3):
            x = 6 + i * 40
            m.shape([(x, 30), (x + 36, 28), (x + 38, 100), (x, 102)], WHITE if i != 1 else SKY, width=4)
        m.shape(P(blob(64, 70, 12, 12, n=10, lump=0.06, seed=4)), BROWN, width=3)
        m.shape(P(blob(104, 74, 12, 8, n=10, lump=0.06, seed=5)), HOLE, width=3)

    def reels(m):
        m.shape([(34, 6), (94, 6), (96, 122), (32, 122)], (40, 40, 40))
        m.shape([(40, 18), (88, 18), (88, 108), (40, 108)], SKY, width=3)
        m.shape([(54, 46), (80, 62), (54, 78)], GOLD, width=3)

    for n, f in (("shovel", shovel), ("pick", pick), ("gold", gold), ("lore", scroll), ("words", bubble), ("memes", picture),
                 ("green", green), ("sticker", sticker), ("film", film), ("brush", brush), ("coin", coin),
                 ("sound-on", sound_on), ("sound-off", sound_off), ("paw", paw), ("refill", bucket),
                 ("comics", comics), ("reels", reels)):
        icon(n, f)


def cursor():
    m = layer((64, 64), 77)
    m.shape([(40, 4), (48, 12), (24, 38), (18, 32)], WOOD, width=3)
    m.shape([(18, 30), (30, 42), (16, 58), (4, 60), (6, 46)], STEEL, width=3)
    save(m.image.resize((32, 32), Image.NEAREST), "cursor-shovel.png", 8)


def holes():
    for i, (rx, ry) in enumerate(((44, 14), (36, 11), (52, 16))):
        m = layer((rx * 4, ry * 6), 90 + i)
        cx, cy = rx * 2, ry * 3
        hole(m, cx, cy, rx, ry, seed=90 + i, pile=False)
        save(crop_alpha(m.image), f"hole-{i + 1}.png", 8)


def pop():
    """duggy pops out of a hole: back (rim + pit), duggy (2 boil frames, no tongue), tongue, front lip. all 800x410 frames."""
    W, H = 800, 410
    cx, cy, rx, ry, s = 400, 300, 230, 60, 0.5
    m = layer((W, H), 120)
    hole(m, cx, cy, rx, ry, seed=120, back_only=True, pile=False)
    save(m.image, "pop-back.png", 16)
    m = layer((W, H), 121)
    hole(m, cx, cy, rx, ry, seed=120, front_only=True)
    save(m.image, "pop-front.png", 16)
    x0, y0 = cx - 510 * s, cy + 1180 * s * 0.45 - 1180 * s
    for k in "ab":
        d = layer((W, H), 130 + ord(k))
        full(d, x0, y0, s, arms="up", tongue=False)
        save(d.image, f"pop-duggy-{k}.png", 32)
    t = layer((W, H), 140)
    t.shape(P([(486, 626), (530, 622), (548, 650), (544, 690), (516, 702), (492, 688), (482, 656)], x0, y0, s), PINK)
    t.line(P([(515, 640), (516, 676)], x0, y0, s), width=2, wobble=1)
    save(t.image, "pop-tongue.png", 8)
    tx, ty = P([(512, 624)], x0, y0, s)[0]
    print(f"pop tongue pivot: {tx / W * 100:.2f}% {ty / H * 100:.2f}%  hole line y {(cy + ry * 0.1) / H * 100:.2f}%")


def nuggets():
    for i, r in enumerate((38, 30, 46)):
        m = layer((140, 120), 300 + i)
        nugget(m, 70, 60, r, seed=300 + i * 7)
        save(crop_alpha(m.image, 2), f"nugget-{i + 1}.png", 16)


def tools():
    def tool(name, paint):
        m = layer((96, 96), sum(map(ord, name)))
        paint(m)
        save(m.image.resize((40, 40), Image.NEAREST), f"tool-{name}.png", 16)

    def paw(m):
        m.shape(P(blob(48, 58, 22, 18, n=10, lump=0.08, seed=2)), BROWN, width=5)
        for cx, cy in ((26, 30), (42, 22), (58, 22), (72, 32)):
            m.shape(P(blob(cx, cy, 8, 9, n=8, lump=0.1, seed=cx)), BROWN, width=4)

    def pick(m):
        pickaxe(m, 30, 88, 0.3, ang=0.6)

    def shovel(m):
        m.shape([(46, 8), (54, 8), (54, 58), (46, 58)], WOOD, width=4)
        m.shape([(30, 56), (70, 56), (68, 80), (50, 92), (32, 80)], STEEL, width=4)

    def bucket(m):
        m.shape([(18, 30), (78, 30), (70, 88), (26, 88)], SOIL, width=5)
        m.shape(P(blob(48, 28, 32, 10, n=10, lump=0.05, seed=3)), DIRT, width=4)

    tool("paw", paw)
    tool("pick", pick)
    tool("shovel", shovel)
    tool("refill", bucket)


def backgrounds():
    S = (1000, 1000)
    out = {}
    m = canvas(S, 1)
    out["white"] = m.image
    m = canvas(S, 2, bg=SKY)
    ground(m, 700)
    m.leftovers([(120, 300), (700, 160), (860, 520)])
    out["field"] = m.image
    m = canvas(S, 3, bg=SKY)
    cols = [GRASS, (183, 120, 82), (150, 98, 62), (120, 78, 44), (88, 52, 26), (60, 36, 20)]
    for i, c in enumerate(cols):
        y = 200 + i * 135
        m.shape([(-10, y), (1010, y + random.Random(i).randint(-8, 8)), (1010, 1010), (-10, 1010)], c)
    out["layers"] = m.image
    m = canvas(S, 4)
    chart_down(m, 60, 120, 940, 900, n=10, seed=8, width=12)
    out["digday"] = m.image
    m = canvas(S, 5, bg=(60, 36, 20))
    m.shape(P(blob(500, 560, 420, 380, n=24, lump=0.05, seed=9)), HOLE)
    m.shape([(80, 1010), (80, 250), (130, 250), (130, 1010)], WOOD)
    m.shape([(870, 1010), (870, 250), (920, 250), (920, 1010)], WOOD)
    m.shape([(40, 210), (960, 200), (960, 270), (40, 280)], WOOD)
    rnd = random.Random(12)
    for k in range(9):
        nugget(m, rnd.randint(180, 820), rnd.randint(360, 900), rnd.randint(22, 40), seed=k)
    out["mine"] = m.image
    m = canvas(S, 6, bg=YELLOW)
    rnd = random.Random(13)
    for k in range(7):
        m.shape(P(blob(rnd.randint(80, 920), rnd.randint(80, 920), rnd.randint(50, 110), rnd.randint(40, 90),
                       n=12, lump=0.15, seed=k)), GOLD, width=4)
    m.leftovers([(rnd.randint(0, 990), rnd.randint(0, 990)) for _ in range(12)])
    out["gold"] = m.image
    m = canvas(S, 7, bg=RED)
    out["red"] = m.image
    for k, im in out.items():
        save(im, f"bg-{k}.png", 32)
        save(im.resize((96, 96), Image.NEAREST), f"bg-{k}-t.png", 32)


def dirt_tile():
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
    save(im, "dirt.png", 16)


def ui():
    frame("frame.png", WHITE, seed=1)
    frame("frame-gold.png", GOLD_HI, seed=2)
    frame("frame-thin.png", WHITE, size=60, sh=0, width=3, seed=3, shadow=False)
    frame("btn.png", WHITE, size=72, sh=5, seed=4)
    frame("btn-gold.png", GOLD, size=72, sh=5, seed=5)
    frame("btn-hi.png", GOLD_HI, size=72, sh=5, seed=6)
    frame("btn-down.png", GOLD_HI, size=72, sh=0, seed=7, shadow=False)
    frame("btn-off.png", (235, 235, 235), size=72, sh=5, seed=8, line=(150, 150, 150))


if __name__ == "__main__":
    for p in OUT.glob("*.png"):
        p.unlink()
    hero()
    logo()
    ui()
    lines()
    divider()
    icons()
    cursor()
    holes()
    pop()
    nuggets()
    tools()
    backgrounds()
    dirt_tile()
    total = sum(p.stat().st_size for p in OUT.glob("*.png"))
    print(f"ok {len(list(OUT.glob('*.png')))} files, {total / 1024:.0f} KB")
