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

icon(face).save(os.path.join(HERE, 'セカスト姉さん_口を開けた絵.png'))
icon(closed(face)).save(os.path.join(HERE, 'セカスト姉さん_口を閉じた絵.png'))
