"""セカスト姉さんの口パク用の絵（丸いアイコン）を作る。使い方: python3 make_avatar.py 元のスクリーンショット"""
import sys, os
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
S = 4  # なめらかに描くための倍率
im = Image.open(sys.argv[1]).convert('RGB')
k = im.width / 924
face = im.crop([int(v * k) for v in (300, 205, 630, 535)]).resize((990, 990), Image.LANCZOS)

def closed(src):
    skin = src.getpixel((496, 608))
    m = Image.new('L', src.size, 0)
    ImageDraw.Draw(m).polygon([(424, 628), (440, 619), (496, 615), (552, 619), (568, 628), (562, 648),
                               (545, 690), (520, 717), (475, 717), (447, 690), (430, 648)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(2))
    out = Image.composite(Image.new('RGB', src.size, skin), src, m)
    big = out.resize((990 * S, 990 * S), Image.LANCZOS)
    d = ImageDraw.Draw(big)
    def curve(x0, x1, y, sag, w, col):
        for i in range(601):
            t = i / 600
            x = x0 + (x1 - x0) * t
            yy = y + sag * 4 * t * (1 - t)
            r = w * (0.35 + 0.65 * (4 * t * (1 - t)) ** 0.6) / 2
            d.ellipse([(x - r) * S, (yy - r) * S, (x + r) * S, (yy + r) * S], fill=col)
    curve(446, 546, 644, 17, 5.5, (30, 22, 24))
    curve(481, 511, 684, 5, 4, (150, 105, 90))
    return big.resize((990, 990), Image.LANCZOS)

def icon(src):
    c, r = (495, 480), 428
    sq = src.crop((c[0] - r, c[1] - r, c[0] + r, c[1] + r)).resize((940, 940), Image.LANCZOS)
    mask = Image.new('L', (940 * S, 940 * S), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 940 * S - 1, 940 * S - 1], fill=255)
    ring = Image.new('RGBA', (1000 * S, 1000 * S), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse([0, 0, 1000 * S - 1, 1000 * S - 1], fill=(216, 84, 128, 255))
    ring = ring.resize((1000, 1000), Image.LANCZOS)
    ring.paste(sq, (30, 30), mask.resize((940, 940), Image.LANCZOS))
    return ring

INK = (30, 22, 24)
BROW = (62, 42, 42)

def patch(img, poly, col):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    return Image.composite(Image.new('RGB', img.size, col), img, m.filter(ImageFilter.GaussianBlur(1.2)))

def base():
    """眉と口を消した顔"""
    b = closed(face)
    b = patch(b, [(440, 635), (552, 635), (552, 700), (440, 700)], face.getpixel((496, 608)))
    b = patch(b, [(368, 393), (400, 393), (430, 398), (453, 418), (452, 429), (430, 426), (400, 418), (360, 411)], face.getpixel((420, 385)))
    return patch(b, [(532, 430), (531, 417), (550, 401), (575, 393), (592, 393), (600, 410), (570, 419), (545, 429)], face.getpixel((560, 385)))

def bez(p0, p1, p2, n=400):
    for i in range(n + 1):
        t = i / n
        yield t, tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for a, b, c in zip(p0, p1, p2))

def stroke(d, p0, p1, p2, w, col, taper=0.3):
    for t, (x, y) in bez(p0, p1, p2):
        r = w * (taper + (1 - taper) * (4 * t * (1 - t)) ** 0.6) / 2
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=col)

def mouth(d, top, bottom, x0, x1, y, tongue=True):
    """開いた口。top/bottom は口のまん中の、上と下のふくらみ"""
    c = (x0 + x1) / 2
    up = [q for _, q in bez((x0, y), (c, y + top * 2), (x1, y))]
    lo = [q for _, q in bez((x1, y), (c, y + bottom * 2), (x0, y))]
    m = Image.new('L', (990 * S, 990 * S), 0)
    ImageDraw.Draw(m).polygon([(a * S, b * S) for a, b in up + lo], fill=255)
    fill = Image.new('RGB', m.size, (70, 22, 28))
    if tongue:
        w = (x1 - x0) * .36
        ImageDraw.Draw(fill).ellipse([(c - w) * S, (y + bottom * .45) * S, (c + w) * S, (y + bottom * 1.6) * S], fill=(240, 150, 135))
    d._image.paste(fill, (0, 0), m)
    stroke(d, (x0, y), (c, y + top * 2), (x1, y), 4.5, INK, .8)
    stroke(d, (x0, y), (c, y + bottom * 2), (x1, y), 4.5, INK, .8)

def drop(d, x, y, r):
    """しずく（涙・汗）"""
    for g, col in ((2.5, (60, 120, 190)), (0, (150, 212, 250))):
        R = r + g
        d.polygon([(x * S, (y - r * 2.3 - g * 2) * S), ((x - R * .93) * S, (y - R * .4) * S), ((x + R * .93) * S, (y - R * .4) * S)], fill=col)
        d.ellipse([(x - R) * S, (y - R) * S, (x + R) * S, (y + R) * S], fill=col)
    d.ellipse([(x - r * .5) * S, (y - r * .1) * S, (x - r * .1) * S, (y + r * .5) * S], fill=(255, 255, 255))

def expression(kind, is_open):
    big = base().resize((990 * S, 990 * S), Image.LANCZOS)
    d = ImageDraw.Draw(big)
    if kind in ('困った顔', '泣いた顔'):
        stroke(d, (370, 419), (408, 410), (444, 388), 10, BROW)
        stroke(d, (540, 388), (570, 408), (597, 417), 10, BROW)
    elif kind == '怒った顔':
        stroke(d, (372, 396), (415, 402), (456, 434), 13, BROW)
        stroke(d, (534, 434), (565, 404), (594, 396), 13, BROW)
    else:
        stroke(d, (380, 383), (412, 358), (446, 382), 10, BROW)
        stroke(d, (542, 382), (566, 360), (586, 376), 10, BROW)
    if kind == '困った顔':
        mouth(d, -6, 16, 470, 522, 662) if is_open else (stroke(d, (462, 664), (478, 646), (496, 662), 5, INK, .6), stroke(d, (496, 662), (512, 678), (530, 658), 5, INK, .6))
        drop(d, 655, 395, 15)
    elif kind == '泣いた顔':
        mouth(d, -16, 30, 452, 540, 664) if is_open else stroke(d, (458, 676), (496, 640), (534, 676), 5.5, INK, .5)
        for x, y, r in ((372, 566, 13), (404, 602, 10), (618, 566, 13), (588, 602, 10)):
            drop(d, x, y, r)
    elif kind == '怒った顔':
        mouth(d, -20, 14, 450, 542, 672) if is_open else stroke(d, (454, 678), (496, 638), (538, 678), 6.5, INK, .5)
        x, y = 640, 215
        for w, col in ((17, (255, 255, 255)), (9, (222, 30, 45))):
            for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                stroke(d, (x + sx * 9, y + sy * 36), (x + sx * 9, y + sy * 9), (x + sx * 36, y + sy * 9), w, col, 1)
    else:
        mouth(d, -20, 28, 466, 526, 664) if is_open else mouth(d, -8, 9, 484, 508, 668, False)
    return big.resize((990, 990), Image.LANCZOS)

if __name__ == '__main__':
    icon(face).save(os.path.join(HERE, 'セカスト姉さん_口を開けた絵.png'))
    icon(closed(face)).save(os.path.join(HERE, 'セカスト姉さん_口を閉じた絵.png'))
    for kind in ('びっくり顔', '困った顔', '泣いた顔', '怒った顔'):
        for o, name in ((False, '口閉じ'), (True, '口開け')):
            icon(expression(kind, o)).save(os.path.join(HERE, f'セカスト姉さん_{kind}_{name}.png'))
