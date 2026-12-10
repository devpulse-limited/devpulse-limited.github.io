#!/usr/bin/env python3
"""Turns raw captures from the game into the images in ../assets. Run it only when the art changes.

    python3 make_assets.py <captures dir> <path to the game's godot folder>

The captures come from the game's own screenshot mode, run muted, one process at a time (see ../README.md). The
captures dir holds p/ (804 x 1748), l/ (1704 x 786) and one folder per level for the scenes that reuse a file name.
If the captures dir also holds hero-play.mp4 and hero-play-poster.png (see the README), they are copied in as the
hero clip. Needs Pillow. Writes assets.json, which build.py reads for image sizes.
"""
import json, pathlib, shutil, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

SRC, GAME = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / "assets"
IMG = OUT / "images"
IMG.mkdir(parents=True, exist_ok=True)
sizes = {}


def save(im, name, quality=80):
    im = im.convert("RGB")
    path = IMG / name
    if name.endswith(".webp"):
        im.save(path, "WEBP", quality=quality, method=6)
    else:
        im.save(path, quality=quality, optimize=True, progressive=True)
    sizes[name] = [im.width, im.height, path.stat().st_size]


def shot(src, name, width, box=None, quality=80):
    im = Image.open(SRC / src)
    if box:
        im = im.crop(box)
    save(im.resize((width, round(im.height * width / im.width)), Image.LANCZOS), name, quality)


# Portrait and landscape screenshots.
P = {"shot-play": "p/play_a.png", "shot-overtime": "reel3/p22_510.png", "shot-boss": "p_boss5/boss_fight.png", "shot-copier": "p_boss15/boss_fight.png",
     "shot-ceo": "p/boss_fight.png", "shot-pads": "p_q_pads/pads.png", "shot-shop": "p/shop.png", "shot-start": "p_play4/play_a.png", "shot-end": "p/end.png"}
for name, src in P.items():
    shot(src, name + ".webp", 540)
# The folders with a q in the name were captured with --reel-quiet, so no teaching caption sits over the picture.
L = {"land-hr": "l/boss_fight.png", "land-play": "l_quiet/play_a.png", "land-manager": "l_boss5/boss_fight.png", "land-overtime": "l_q_over/overwound.png"}
for name, src in L.items():
    shot(src, name + ".webp", 1100)
# The four areas of the office.
for key, name in {"fort": "cubicle-farm", "canyon": "bean-counters", "bed": "boardroom", "yard": "mail-room"}.items():
    shot(f"l_q_zones/zone_{key}.png", f"area-{name}.webp", 1100)
# The four office guns in use, 4 by 5, each a frame of the hero clip's recordings (reel3/, 1080 x 2349).
for name, (src, top) in {"hole-punch": ("p04_336", 100), "toner-rockets": ("p19_330", 100), "cd-rom": ("p08_222", 100), "correction-fluid": ("p16_345", 230)}.items():
    shot(f"reel3/{src}.png", f"gun-{name}.webp", 560, (0, top, 1080, top + 1350))
# The Shop in landscape, which shows the coin count, the four groups and the first cards at once, and the list of
# missions cut tight from the pause screen. Both are bright, so they lead their guides.
shot("l/shop.png", "fig-shop.webp", 1100)
shot("p/pause.png", "fig-missions.webp", 756, (24, 700, 780, 925), 86)
# Comic strip panels, 4 by 5.
shot("p_play4/play_a.png", "panel-waves.webp", 640, (0, 0, 804, 1005))
shot("p_q_pads/pads.png", "panel-pads.webp", 640, (0, 60, 804, 1065))
shot("p_boss5/boss_fight.png", "panel-boss.webp", 640, (0, 0, 804, 1005))
# The ten staff. Each is captured alone on a flat key colour by the portraits scene (see the README), cut out, cropped to
# the head and shoulders and set on their own tint with halftone dots, so the ten read as ten people at a glance.
# File names use the names players see. build.py reads the tints from assets.json.
STAFF = {"tock": ("dave", "#ffd21f"), "zip": ("tingting", "#ff8fb8"), "brick": ("lars", "#74c6ff"), "rivet": ("rosa", "#ff7a66"), "cog": ("safiyah", "#7fe39a"),
         "fan": ("tyrone", "#b9a4ff"), "coil": ("jose", "#ffa94d"), "pip": ("hamish", "#c8f04a"), "gear": ("karen", "#4fd8c8"), "bolt": ("pooja", "#f3a6ff")}


def cut_out(path):
    """The capture with the key colour made clear. Returns the figure and the box it fills."""
    im = Image.open(path).convert("RGB")
    r, g, b = im.split()
    # the key is pure magenta and its shadow on the floor is a paler pink: both are high in red and blue and low in green
    key = ImageChops.multiply(ImageChops.multiply(r.point(lambda v: 255 if v > 170 else 0), b.point(lambda v: 255 if v > 140 else 0)), g.point(lambda v: 255 if v < 150 else 0))
    alpha = ImageChops.invert(key).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(.8))
    out = im.convert("RGBA")
    out.putalpha(alpha)
    return out, alpha.point(lambda v: 255 if v > 128 else 0).getbbox()


def halftone(size, base, dot, angle):
    """A flat tint with dots that grow towards one corner."""
    im = Image.new("RGB", (size, size), base)
    d = ImageDraw.Draw(im)
    step = size // 24
    for j in range(-1, 26):
        for i in range(-1, 26):
            x, y = i * step + (step // 2 if j % 2 else 0), j * step
            t = (x * angle[0] + y * angle[1]) / size + (0 if angle[0] + angle[1] > 0 else 1) * (abs(angle[0]) + abs(angle[1]))
            rad = step * .62 * max(0.0, min(1.0, t / (abs(angle[0]) + abs(angle[1])))) ** 1.3
            if rad > .6:
                d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=dot)
    return im


def shade(hex_, k):
    c = [int(hex_[i:i + 2], 16) for i in (1, 3, 5)]
    return tuple(round(v * k) for v in c)


ANGLES = [(1, 1), (-1, 1), (1, -1), (-1, -1), (0, 1), (1, 0), (-1, 0), (0, -1), (1, 1), (-1, 1)]
portraits = {}
tints = {}
for n, (key, (name, tint)) in enumerate(STAFF.items()):
    fig, box = cut_out(SRC / f"p_portraits/portrait_{key}.png")
    # the pink floor shadow sits under the feet, so the box is taken from the head down to the hands only
    side = round((box[2] - box[0]) * 1.06)
    cx = (box[0] + box[2]) // 2
    top = box[1] - round(side * .07)
    fig = fig.crop((cx - side // 2, top, cx - side // 2 + side, top + side)).resize((720, 720), Image.LANCZOS)
    card = halftone(720, tint, shade(tint, .78), ANGLES[n])
    shadow = Image.new("RGBA", (720, 720), (20, 18, 28, 255))
    shadow.putalpha(fig.getchannel("A"))
    card.paste(shadow, (14, 14), shadow)
    card.paste(fig, (0, 0), fig)
    portraits[key] = card
    tints[name] = tint
    save(card.resize((480, 480), Image.LANCZOS), f"staff-{name}.webp", 84)
# The five bosses and the rest of the floor, from the line up scene.
for i, key in enumerate(["boss", "saw", "chest", "mother", "king"]):
    shot(f"p/cast_{key}.png", f"boss-{i + 1}.webp", 360, (62, 490, 742, 1170), 82)
FOES = {"dice": "intern", "chomp": "copier", "bear": "coffee-machine", "doll": "middle-manager", "tank": "filing-tank", "block": "security-guard", "jack": "human-resources", "top": "office-chair", "music": "conference-phone"}
for key, name in FOES.items():
    shot(f"p/cast_{key}.png", f"foe-{name}.webp", 220, (142, 650, 662, 1170), 80)

# One of the staff you fight for the top of the privacy, terms and support pages, from the same line up scene taken in
# a wider window (p_castbig/, 1600 x 1748) so the picture is sharp at twice the size it is shown.
for key, name, box in (("music", "privacy", (340, 640, 1300, 1360)), ("tank", "terms", (380, 620, 1180, 1220)), ("jack", "support", (400, 500, 1280, 1160))):
    shot(f"p_castbig/cast_{key}.png", f"art-{name}.webp", 640, box, 82)

# Figures for the general guides.
shot("l_zones/zone_yard.png", "fig-two-sticks.webp", 1100, (0, 262, 1704, 786))
shot("reel/p16_325.png", "fig-kite.webp", 560, (0, 400, 844, 1455))
shot("reel/p16_700.png", "fig-two-pads.webp", 560, (0, 330, 844, 1385))
both = Image.new("RGB", (1400, 640), "#fff4d6")
bd = ImageDraw.Draw(both)
tall = Image.open(SRC / "reel/p19_318.png").convert("RGB").resize((262, 570), Image.LANCZOS)
wide = Image.open(SRC / "l_quiet/play_b.png").convert("RGB").resize((1010, 466), Image.LANCZOS)
for im_, (x, y) in ((tall, (40, 35)), (wide, (350, 87))):
    bd.rectangle((x + 4, y + 4, x + im_.width + 13, y + im_.height + 13), fill="#14121c")
    bd.rectangle((x - 5, y - 5, x + im_.width + 4, y + im_.height + 4), fill="#14121c")
    both.paste(im_, (x, y))
save(both, "fig-both-ways.webp", 80)

# The app icon.
icon = Image.open(GAME / "icon.png").convert("RGB")
for size, name in ((512, "app-icon-512.png"), (192, "app-icon-192.png"), (96, "app-icon-96.png"), (180, "apple-touch-icon.png"), (64, "favicon.png")):
    icon.resize((size, size), Image.LANCZOS).quantize(255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(OUT / name, optimize=True)
icon.resize((512, 512), Image.LANCZOS).save(OUT / "app-icon.png", optimize=True)

# The social preview, 1200 x 630: the landscape title screen in a panel, over a yellow caption band.
ink, yellow, bone, blue = "#14121c", "#ffd21f", "#fffdf4", "#1560c8"
card = Image.new("RGB", (1200, 630), yellow)
d = ImageDraw.Draw(card)
for y in range(0, 630, 12):
    for x in range((y // 12 % 2) * 6, 1200, 12):
        r = 2.6 * max(0, 1 - x / 900)
        if r > .4:
            d.ellipse((x - r, y - r, x + r, y + r), fill="#f0b400")
title = Image.open(SRC / "l/menu.png").crop((0, 0, 1704, 570))
title = title.resize((1140, round(570 * 1140 / 1704)), Image.LANCZOS)
d.rectangle((38, 34, 38 + 1140 + 8, 34 + title.height + 8), fill=ink)
d.rectangle((30, 26, 30 + 1140 + 8, 26 + title.height + 8), fill=ink)
card.paste(title, (34, 30))
bangers = str(OUT / "fonts" / "Bangers-Regular.ttf")
f1, f2 = ImageFont.truetype(bangers, 76), ImageFont.truetype(bangers, 46)
y = 30 + title.height + 34
t1 = "A COMIC BOOK TWIN STICK SHOOTER"
d.text((40, y), t1, font=f1, fill=blue, stroke_width=4, stroke_fill=ink)
w2 = d.textlength("COMING SOON TO IPHONE AND ANDROID", font=f2)
d.rectangle((40 + 6, y + 98 + 6, 40 + w2 + 28 + 6, y + 98 + 62 + 6), fill=ink)
d.rectangle((40, y + 98, 40 + w2 + 28, y + 98 + 62), fill=bone, outline=ink, width=4)
d.text((54, y + 98 + 6), "COMING SOON TO IPHONE AND ANDROID", font=f2, fill=ink)
ic = icon.resize((150, 150), Image.LANCZOS)
d.rectangle((1010, y + 6, 1010 + 158 + 6, y + 6 + 158 + 6), fill=ink)
card.paste(ic, (1014, y + 10))
save(card, "social-preview.jpg", 86)


# One picture per guide: a 16 by 9 thumbnail for its card and the top of its page, and a 1200 x 630 card for sharing with
# its title on. The key is the guide's short name, build.py maps slugs to it. Every crop sits on its subject and stops
# short of the HUD, so no thumbnail shows half a line of text. Stills in reel/ are frames of the hero clip's recordings
# (844 x 1835, see the README), named by clip and frame.
def line_up():
    """All ten staff in two rows of five, for the characters guide."""
    im = Image.new("RGB", (1280, 720), "#14121c")
    for i, key in enumerate(["tock", "zip", "brick", "cog", "gear", "fan", "coil", "bolt", "rivet", "pip"]):
        tile = portraits[key].crop((104, 0, 616, 720)).resize((256, 360), Image.LANCZOS)
        im.paste(tile, ((i % 5) * 256, (i // 5) * 360))
    d_ = ImageDraw.Draw(im)
    for x in range(256, 1280, 256):
        d_.rectangle((x - 3, 0, x + 2, 720), fill="#14121c")
    d_.rectangle((0, 357, 1280, 362), fill="#14121c")
    return im


def line_up_card():
    """One row of five for the sharing card, which is wider and shorter than the thumbnail."""
    im = Image.new("RGB", (1200, 450), "#14121c")
    for i, key in enumerate(["tock", "zip", "brick", "cog", "gear"]):
        im.paste(portraits[key].crop((120, 0, 600, 720)).resize((300, 450), Image.LANCZOS).crop((30, 0, 270, 450)), (i * 240, 0))
    d_ = ImageDraw.Draw(im)
    for x in range(240, 1200, 240):
        d_.rectangle((x - 3, 0, x + 2, 450), fill="#14121c")
    return im


def shop_cards():
    """The first row of Shop cards and the coin count, whole, on a yellow field."""
    src = Image.open(SRC / "l/shop.png").convert("RGB")
    im = halftone(1280, "#ffd21f", "#f0b400", (1, 1)).crop((0, 280, 1280, 1000))
    d_ = ImageDraw.Draw(im)
    row = src.crop((420, 36, 1634, 392))
    row = row.resize((1180, round(row.height * 1180 / row.width)), Image.LANCZOS)
    x, y = 50, 250
    d_.rectangle((x + 6, y + 6, x + row.width + 16, y + row.height + 16), fill="#14121c")
    d_.rectangle((x - 6, y - 6, x + row.width + 5, y + row.height + 5), fill="#14121c")
    im.paste(row, (x, y))
    coins = src.crop((84, 120, 332, 204))
    coins = coins.resize((coins.width * 3 // 2, coins.height * 3 // 2), Image.LANCZOS)
    im.paste(coins, (454, 84))
    return im


def frame(src, box):
    return lambda: Image.open(SRC / src).convert("RGB").crop(box)


def strip(src, y):
    """A 16 by 9 slice of a portrait still, the full width of the screen."""
    return frame(src, (0, y, 844, y + 475))


GUIDE_ART = {
    "beginner-tips": (strip("reel/p04_120.png", 480), "BEGINNER TIPS"),
    "characters": (line_up, "WHICH STAFF TO PLAY"),
    "boss-guide": (strip("reel/b05_150.png", 335), "HOW TO BEAT EVERY BOSS"),
    "best-upgrades": (strip("reel/p16_700.png", 400), "THE BEST UPGRADES"),
    "coins-and-shop": (shop_cards, "COINS AND THE SHOP"),
    "overtime": (strip("reel/p24_255.png", 500), "HOW OVERTIME WORKS"),
    "weapons": (strip("reel/p04_345.png", 300), "THE FOUR OFFICE GUNS"),
    "enemies": (strip("reel/p22_470.png", 395), "EVERY ENEMY AND HOW TO BEAT IT"),
    "missions": (frame("l_pause/pause.png", (284, 75, 1413, 710)), "EVERY MISSION AND WHAT IT PAYS"),
    "areas": (frame("l_zones/zone_bed.png", (345, 215, 1360, 786)), "THE FOUR AREAS OF THE OFFICE"),
    "twin-stick": (strip("reel/p19_318.png", 640), "GET BETTER AT TWIN STICK SHOOTERS"),
    "what-is": (strip("reel/p14_250.png", 470), "WHAT IS A TWIN STICK SHOOTER"),
    "touch-controls": (frame("l_quiet/play_b.png", (370, 236, 1312, 766)), "PORTRAIT OR LANDSCAPE"),
    "kiting": (strip("reel/p16_325.png", 640), "HOW TO KITE ENEMIES"),
    "choosing-upgrades": (strip("reel/p08_210.png", 520), "HOW TO CHOOSE UPGRADES"),
}
bangers = str(OUT / "fonts" / "Bangers-Regular.ttf")
ink, yellow, bone, blue = "#14121c", "#ffd21f", "#fffdf4", "#1560c8"
for key, (make, words) in GUIDE_ART.items():
    im = make()
    save(im.resize((720, 405), Image.LANCZOS), f"thumb-{key}.webp", 78)
    card = Image.new("RGB", (1200, 630), yellow)
    d = ImageDraw.Draw(card)
    top = line_up_card() if key == "characters" else im.resize((1200, 675), Image.LANCZOS).crop((0, 112, 1200, 562))
    card.paste(top, (0, 0))
    d.rectangle((0, 450, 1200, 458), fill=ink)
    size = 84
    while ImageFont.truetype(bangers, size).getlength(words) > 960:
        size -= 4
    f1, f2 = ImageFont.truetype(bangers, size), ImageFont.truetype(bangers, 38)
    d.text((40, 476 + (84 - size) // 2), words, font=f1, fill=blue, stroke_width=4, stroke_fill=ink)
    d.text((42, 572), "OFFICE MELTDOWN GUIDES", font=f2, fill=ink)
    ic = Image.open(GAME / "icon.png").convert("RGB").resize((120, 120), Image.LANCZOS)
    d.rectangle((1040, 484, 1040 + 128 + 5, 484 + 128 + 5), fill=ink)
    card.paste(ic, (1044, 488))
    save(card, f"og-{key}.jpg", 84)

# The hero clip and its poster, made with ffmpeg from a recording of the game (see the README).
if (SRC / "hero-play.mp4").exists():
    VID = OUT / "video"
    VID.mkdir(exist_ok=True)
    shutil.copyfile(SRC / "hero-play.mp4", VID / "hero-play.mp4")
    poster = Image.open(SRC / "hero-play-poster.png")
    save(poster, "hero-play-poster.webp", 82)
    sizes["hero-play.mp4"] = [poster.width, poster.height, (VID / "hero-play.mp4").stat().st_size]
    # the smaller AV1 copy, if one was made, is offered first to the phones that can play it
    if (SRC / "hero-play-av1.webm").exists():
        shutil.copyfile(SRC / "hero-play-av1.webm", VID / "hero-play-av1.webm")
        sizes["hero-play-av1.webm"] = [poster.width, poster.height, (VID / "hero-play-av1.webm").stat().st_size]
    elif (VID / "hero-play-av1.webm").exists():
        (VID / "hero-play-av1.webm").unlink()

sizes["tints"] = tints
(HERE / "assets.json").write_text(json.dumps(sizes, indent=1))
print(sum(s[2] for k, s in sizes.items() if k != "tints") // 1024, "KB in", len(sizes) - 1, "files")
f = ImageFont.truetype(bangers, 40)
print("Bangers has e acute:", f.getmask("é").getbbox() != f.getmask("￿").getbbox(), f.getmask("É").getbbox())
