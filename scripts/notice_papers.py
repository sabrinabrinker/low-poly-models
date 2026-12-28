"""The village notice board's papers, cork and carved name on one sheet, from real pictures of the game.

    uv run --offline --with pillow python scripts/notice_papers.py [OUT.png]

Pictures: references/noticeboard/*.jpg (taken in Studio) and games/cozy_bakery/ui/items (renders of the models).
PLACE is read by architecture/notice_board.py, which lays the papers on the board.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZE = 2048
PLACE = {  # name: x, y, width, height on the sheet; papers have 600 px to a stud
    "news": (0, 0, 672, 792), "petal": (690, 0, 504, 684), "couch": (1212, 0, 504, 636),
    "card": (0, 810, 696, 492), "map": (714, 702, 648, 530), "photo": (1380, 654, 552, 552),
    "note": (0, 1320, 468, 432), "cork": (1384, 1224, 648, 412), "sign": (0, 1780, 1400, 256),
    "blank": (500, 1330, 120, 120), "wood": (640, 1330, 400, 120),
}
OUT = os.path.join(HERE, "games/cozy_bakery/paint/NoticeBoard.png")


def main(out):
    from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

    fredoka = "/Applications/RobloxStudio.app/Contents/Resources/content/fonts/FredokaOne-Regular.ttf"
    hand = "/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf"
    F = lambda s, f=fredoka: ImageFont.truetype(f, s)
    INK, GREEN, ROSE, CREAM = "#5E4636", "#4F8468", "#C9677A", "#FFF8EA"
    rnd = random.Random(7)
    sheet = Image.new("RGB", (SIZE, SIZE), "#F3E7CF")

    def grainy(im, amount=7, blur=1.2):
        n = Image.effect_noise(im.size, 40).filter(ImageFilter.GaussianBlur(blur))
        n = n.point(lambda v: 128 + (v - 128) * amount / 12)
        return ImageChops.add(im, Image.merge("RGB", (n, n, n)), 1, -128)

    def paper(name, color, folds=()):
        """Used paper: fibres, slightly toned edges and soft folds."""
        w, h = PLACE[name][2:]
        im = grainy(Image.new("RGB", (w, h), color), 4)
        edge = Image.new("L", (w, h), 0)
        ImageDraw.Draw(edge).rectangle((16, 16, w - 17, h - 17), fill=255)
        edge = edge.filter(ImageFilter.GaussianBlur(16))
        im = Image.composite(im, Image.blend(im, Image.new("RGB", (w, h), "#CFA873"), 0.34), edge)
        for way, at in folds:
            lay = Image.new("L", (w, h), 0)
            d = ImageDraw.Draw(lay)
            p = int(at * (h if way == "h" else w))
            d.line((0, p, w, p) if way == "h" else (p, 0, p, h), fill=60, width=5)
            im.paste("#A98960", mask=lay.filter(ImageFilter.GaussianBlur(2)))
            lay = Image.new("L", (w, h), 0)
            ImageDraw.Draw(lay).line((0, p + 5, w, p + 5) if way == "h" else (p + 5, 0, p + 5, h), fill=110, width=3)
            im.paste("#FFFFFF", mask=lay.filter(ImageFilter.GaussianBlur(1)))
        return im

    def item(path, px):
        im = Image.open(os.path.join(HERE, "games/cozy_bakery/ui/items", path + ".png")).convert("RGBA")
        im = im.crop(im.getbbox())
        im.thumbnail((px, px), Image.LANCZOS)
        return im

    def put(im, thing, cx, foot):
        x, y = int(cx - thing.width / 2), int(foot - thing.height)
        sh = Image.new("L", im.size, 0)
        sh.paste(thing.getchannel("A").point(lambda v: v * 0.28), (x + 4, y + 6))
        im.paste("#7A5B40", mask=sh.filter(ImageFilter.GaussianBlur(5)))
        im.paste(thing, (x, y), thing)

    def photo(path, box, size, warm=1.0):
        im = Image.open(os.path.join(HERE, "references/noticeboard", path)).convert("RGB").crop(box).resize(size, Image.LANCZOS)
        im = ImageEnhance.Color(im).enhance(1.08)
        return ImageEnhance.Brightness(im).enhance(1.05 * warm)

    def rounded(im, box, r, picture):
        m = Image.new("L", (picture.width * 3, picture.height * 3), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), r * 3, fill=255)
        im.paste(picture, box, m.resize(picture.size, Image.LANCZOS))

    def text(d, xy, s, size, fill, font=fredoka, anchor="mm", room=None):
        f = F(size, font)
        while room and d.textlength(s, f) > room:
            size -= 1
            f = F(size, font)
        d.text(xy, s, fill=fill, font=f, anchor=anchor)

    def bloom(d, x, y, r, petal, heart="#F2CF73", n=6):
        for i in range(n):
            a = math.tau * i / n + 0.3
            cx, cy = x + r * 0.62 * math.cos(a), y + r * 0.62 * math.sin(a)
            d.ellipse((cx - r * 0.46, cy - r * 0.46, cx + r * 0.46, cy + r * 0.46), fill=petal)
        d.ellipse((x - r * 0.34, y - r * 0.34, x + r * 0.34, y + r * 0.34), fill=heart)

    def lay(name, im):
        x, y, w, h = PLACE[name]
        assert im.size == (w, h), name
        big = im.resize((w + 12, h + 12))  # the edge runs on, so no neighbour bleeds in when the picture is made smaller
        sheet.paste(big, (x - 6, y - 6))
        sheet.paste(im, (x, y))

    # ---- the announcement
    im = paper("news", "#FFF6E2", [("h", 0.5)])
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((28, 28, 643, 763), 30, outline="#8DB596", width=8)
    d.rounded_rectangle((70, 118, 602, 222), 40, fill="#8DB596")
    text(d, (336, 168), "Village News", 74, CREAM, room=480)
    text(d, (336, 292), "Welcome, neighbors!", 58, ROSE, room=560)
    for i, s in enumerate(("Sew a plushie,", "open your shop, and", "say hello at the market.")):
        text(d, (336, 372 + 58 * i), s, 47, INK, room=570)
    put(im, item("plushies/ClassicBear", 210), 215, 738)
    put(im, item("plushies/CreamBunny", 222), 336, 744)
    put(im, item("plushies/Duckling", 168), 462, 738)
    for x, y, c in ((92, 690, "#E9929F"), (128, 730, "#CFC0E7"), (580, 690, "#A9CFE6"), (546, 732, "#E9929F")):
        bloom(d, x, y, 24, c)
    lay("news", im)

    # ---- Petal & Pine
    im = paper("petal", "#FBE3E4", [("v", 0.5)])
    d = ImageDraw.Draw(im)
    rounded(im, (36, 92), 26, Image.new("RGB", (432, 372), "#FFFFFF"))
    rounded(im, (46, 102), 20, photo("petal_pine.jpg", (0, 190, 730, 814), (412, 352)))
    d.rounded_rectangle((26, 430, 478, 524), 40, fill=GREEN, outline=CREAM, width=6)
    text(d, (252, 476), "Petal & Pine", 64, CREAM, room=400)
    text(d, (252, 558), "Fresh flowers", 40, INK, room=236)
    text(d, (252, 602), "on Flower Hill", 36, GREEN, room=228)
    put(im, item("furniture/BerryFlowerpot", 116), 72, 668)
    put(im, item("furniture/FlowerVase", 128), 434, 668)
    for x, y, c in ((190, 648, "#E9929F"), (252, 652, "#FFFFFF"), (314, 648, "#CFC0E7")):
        bloom(d, x, y, 20, c)
    lay("petal", im)

    # ---- the couch
    im = paper("couch", "#DCEBDD", [("h", 0.52)])
    d = ImageDraw.Draw(im)
    text(d, (252, 124), "Cozy Corner", 62, GREEN, room=420)
    d.line((90, 164, 414, 164), fill="#E9929F", width=6)
    d.ellipse((42, 186, 462, 486), fill="#FFF6E2")
    put(im, item("furniture/PicnicCouch", 384), 252, 470)
    text(d, (252, 528), "Picnic for Two Couch", 42, INK, room=440)
    text(d, (252, 580), "Come and sit down!", 35, ROSE, room=400)
    lay("couch", im)

    # ---- the postcard
    im = paper("card", "#FFFDF4")
    d = ImageDraw.Draw(im)
    rounded(im, (26, 26), 14, photo("plushie.jpg", (60, 195, 1000, 837), (644, 440)))
    lay_ = Image.new("L", im.size, 0)
    ImageDraw.Draw(lay_).rounded_rectangle((26, 372, 669, 465), 14, fill=170)
    im.paste("#FFF8EA", mask=lay_)
    text(d, (348, 420), "Hugs from the village!", 60, ROSE, room=600)
    lay("card", im)

    # ---- the villagers' photograph
    im = paper("photo", "#FFFCF3")
    d = ImageDraw.Draw(im)
    im.paste(photo("villagers.jpg", (200, 320, 850, 858), (484, 400)), (34, 40))
    d.rectangle((34, 40, 517, 439), outline="#D9C6A4", width=3)
    text(d, (276, 494), "All of us, on a sunny day", 46, INK, hand, room=470)
    lay("photo", im)

    # ---- Pickles' note
    im = paper("note", "#FBEFB8", [("h", 0.36), ("v", 0.52)])
    d = ImageDraw.Draw(im)
    for y in range(112, 420, 56):
        d.line((22, y + 18, 446, y + 18), fill="#B9CFD6", width=3)
    for i, s in enumerate(("Mind the flowerbed.", "I happen to stand", "near it. That's all.")):
        text(d, (34 + 5 * (i % 2), 108 + 56 * i), s, 52, "#46566E", hand, "lm", 415)
    text(d, (432, 320), "Pickles", 60, "#46566E", hand, "rm")
    d.line((250, 356, 330, 350, 430, 358), fill="#46566E", width=4)
    bloom(d, 78, 356, 26, "#E9929F")
    d.line((78, 384, 82, 420), fill=GREEN, width=5)
    lay("note", im)

    # ---- the map, drawn from the real places (studs, seen from above, market up)
    im = paper("map", "#F6E6C2", [("v", 0.34), ("v", 0.67), ("h", 0.5)])
    K = 2
    big = im.resize((648 * K, 530 * K), Image.LANCZOS)
    d = ImageDraw.Draw(big)
    P = lambda x, z: ((x + 208) * 1.185 * K, (z + 226) * 1.32 * K)
    def blob(x0, z0, x1, z1, c, r=30):
        d.rounded_rectangle((*P(x0, z0), *P(x1, z1)), r * K, fill=c)
    blob(-86, -196, 92, -76, "#C9DBA6")
    blob(-72, 94, 72, 154, "#C9DBA6")
    blob(164, -72, 326, 92, "#C9DBA6")
    def road(pts, w):
        q = [P(*p) for p in pts]
        d.line(q, fill="#D9A979", width=w * K, joint="curve")
        for x, y in q:
            d.ellipse((x - w * K / 2, y - w * K / 2, x + w * K / 2, y + w * K / 2), fill="#D9A979")
    road([(-172, 18), (300, 18)], 19)
    road([(0, -128), (0, 104)], 17)
    road([(226, 18), (226, 58)], 13)
    road([(214, 18), (214, -20)], 13)
    d.line([P(-68 + 4 * i, 128 + 4 * math.sin(i * 0.5)) for i in range(35)], fill="#8FC3DC", width=16 * K, joint="curve")
    for s in (-1, 1):
        x, y = P(s * 26, 128)
        d.rounded_rectangle((x - 8 * K, y - 13 * K, x + 8 * K, y + 13 * K), 3 * K, fill="#A9744A")
    def house(x, z, roof, w=20, h=17):
        x, y = P(x, z)
        w, h = w * K, h * K
        d.rounded_rectangle((x - w * 0.8, y - h * 0.2, x + w * 0.8, y + h), 3 * K, fill="#FFF6E2")
        d.rectangle((x - w * 0.18, y + h * 0.35, x + w * 0.18, y + h), fill="#A9744A")
        d.polygon([(x - w * 1.08, y), (x, y - h), (x + w * 1.08, y)], fill=roof)
    for x in (-105, -35, 35, 105):
        house(x, -34, "#D67F6E")
        house(x, 62, "#D67F6E")
    house(-176, 6, "#8DB596", 23, 20)
    house(236, 62, "#4F8468", 23, 20)
    for x, z, c in ((-47, -108, "#8DB596"), (-52, -152, "#F2B45F"), (18, -168, "#E9929F"), (52, -122, "#A58FD0"), (66, -166, "#E58AA0")):
        X, Y = P(x, z)
        for i in range(4):
            d.pieslice((X - 17 * K, Y - 15 * K, X + 17 * K, Y + 15 * K), 180 + 45 * i, 225 + 45 * i, fill=c if i % 2 == 0 else "#FFF6E2")
        d.rectangle((X - 12 * K, Y, X + 12 * K, Y + 9 * K), fill="#C98F5B")
    X, Y = P(0, -130)
    d.ellipse((X - 11 * K, Y - 9 * K, X + 11 * K, Y + 9 * K), fill="#8FC3DC", outline="#FFF6E2", width=3 * K)
    for x, z in ((-140, -36), (150, -48), (140, 62), (-120, -110), (-104, -150), (110, -100), (128, -150), (178, 74), (300, 74), (190, -54), (300, -50), (-100, 120), (-68, -62), (70, 104)):
        X, Y = P(x, z)
        d.rectangle((X - 2 * K, Y, X + 2 * K, Y + 13 * K), fill="#A9744A")
        c = rnd.choice(("#86B45F", "#6FA357", "#F0A9BC"))
        for a, b, r in ((-6, 0, 8), (6, 0, 8), (0, -7, 9)):
            d.ellipse((X + (a - r) * K, Y + (b - r) * K, X + (a + r) * K, Y + (b + r) * K), fill=c)
    X, Y = P(270, -20)
    for i in range(7):
        bloom(d, X + (i % 4) * 15 * K - 10 * K, Y + (i // 4) * 15 * K, 6 * K, ("#E9929F", "#FFF6E2", "#CFC0E7")[i % 3])
    def label(s, x, z, size, c=INK):
        x, y = P(x, z)
        f = F(size * K)
        d.text((x, y), s, fill=c, font=f, anchor="mm", stroke_width=3 * K, stroke_fill="#FBF0D6")
    label("Market", 0, -92, 33)
    label("Brook", 108, 130, 33)
    label("Flower Hill", 246, 108, 33)
    label("Cozy", -166, 37, 26)
    label("Corner", -162, 56, 26)
    X, Y = P(-7, 36)
    d.ellipse((X - 8 * K, Y - 8 * K, X + 8 * K, Y + 8 * K), fill="#C9475E", outline="#FFF6E2", width=2 * K)
    im = big.resize((648, 530), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    text(d, (508, 62), "Our Village", 48, ROSE, room=250)
    d.ellipse((446, 474, 464, 492), fill="#C9475E", outline=CREAM, width=2)
    text(d, (472, 483), "You are here", 25, INK, anchor="lm")
    d.rounded_rectangle((8, 8, 639, 521), 16, outline="#C79A66", width=4)
    lay("map", im)

    # ---- cork: warm straw with small quiet crumbs
    w, h = PLACE["cork"][2:]
    im = Image.new("RGB", (w, h), "#DDB67F")
    d = ImageDraw.Draw(im)
    for _ in range(5200):
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(1.0, 3.4)
        d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=rnd.choice(("#D8B078", "#E3BE88", "#DAB37C", "#D5AC74", "#E1BB85", "#CFA46C")))
    lay("cork", grainy(im.filter(ImageFilter.GaussianBlur(0.8)), 5))

    # ---- wood, plain and with the carved name
    def wood(w, h):
        im = Image.new("RGB", (w, h), "#D3A06A")
        d = ImageDraw.Draw(im)
        for i in range(h // 7):
            y, p, k = i * 7 + rnd.uniform(-3, 3), rnd.uniform(0, 6), rnd.uniform(1.5, 5)
            d.line([(x, y + k * math.sin(x / 190 + p)) for x in range(0, w + 20, 20)], fill=rnd.choice(("#C9945D", "#DBAB76", "#CD9A63", "#D8A771")), width=rnd.choice((2, 3, 5)))
        return im.filter(ImageFilter.GaussianBlur(1.3))
    lay("wood", wood(400, 120))
    w, h = PLACE["sign"][2:]
    im = wood(w, h)
    cut = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(cut)
    text(d, (w / 2, h / 2 + 2), "Village Noticeboard", 138, 255, room=1070)
    for x in (88, w - 88):
        bloom(d, x, h / 2, 34, 255, 0, 6)
    d.rounded_rectangle((18, 18, w - 19, h - 19), 62, outline=255, width=7)
    shift = lambda m, dx, dy: ImageChops.offset(m, dx, dy)
    light = ImageChops.subtract(shift(cut, 0, 5), cut).filter(ImageFilter.GaussianBlur(1))
    im.paste("#F1CD9C", mask=light)  # the lower lip of each cut catches the light
    im.paste("#7A5233", mask=cut)
    deep = ImageChops.multiply(cut, ImageChops.invert(shift(cut, 0, 9)).filter(ImageFilter.GaussianBlur(3)))
    im.paste("#573820", mask=deep)
    lay("sign", im)
    lay("blank", grainy(Image.new("RGB", (120, 120), "#F6EAD0"), 4))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else OUT)
