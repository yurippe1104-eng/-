# 5番「54,000円」を縦長・ぎゅっと・大きくした候補を並べる
import importlib.util, sys
from PIL import Image, ImageDraw, ImageFont
sys.argv = ['x']
spec = importlib.util.spec_from_file_location('m', '/home/user/-/company/tools/reel/ほんまやで_make_reel.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
OUT = '/home/user/-/company/videos/ほんまやで_54000円_候補コンテ.png'

def num(text, size, track, stretch, maxw):
    i = m.text_img(text, m.F_K, size, m.GOLD, stroke=10, sc=m.BROWN, bold=2, track=track)
    i = i.resize((i.width, int(i.height * stretch)), Image.LANCZOS)
    if i.width > maxw:
        r = maxw / i.width; i = i.resize((maxw, int(i.height * r)), Image.LANCZOS)
    return i

def screen(parts, gap=10):
    im = m.background(1.0)
    top = m.line_img([('4週で', 'm'), ('36', 'N'), ('時間', 'm')])
    hh = top.height + 30 + max(p.height for p in parts)
    y = (m.H - hh) // 2
    im.alpha_composite(top, ((m.W - top.width) // 2, y))
    y2 = y + top.height + 30
    w = sum(p.width for p in parts) + gap * (len(parts) - 1)
    x = (m.W - w) // 2
    bot = y2 + max(p.height for p in parts)
    for p in parts:   # 下そろえ
        im.alpha_composite(p, (x, bot - p.height)); x += p.width + gap
    m.sparkle(im, (m.W - w) // 2, y2, w, bot - y2, 0.35)
    return im.convert('RGB')

cands = [
    ('今', [num('54,000円', 300, None, 1.0, m.W - 140)]),
    ('A 縦長＋ぎゅっと', [num('54,000円', 330, -0.04, 1.35, m.W - 70)]),
    ('B もっと縦長', [num('54,000円', 330, -0.06, 1.7, m.W - 60)]),
    ('C 円は小さめ', [num('54,000', 360, -0.05, 1.5, m.W - 330), num('円', 200, 0, 1.3, 400)]),
    ('D 2段', None),
]
# D：数字を1段目いっぱい、円を下に
def screen_d():
    im = m.background(1.0)
    top = m.line_img([('4週で', 'm'), ('36', 'N'), ('時間', 'm')])
    n = num('54,000', 380, -0.05, 1.6, m.W - 60)
    en = num('円', 240, 0, 1.2, 400)
    hh = top.height + 20 + n.height + en.height - 20
    y = (m.H - hh) // 2
    im.alpha_composite(top, ((m.W - top.width) // 2, y)); y += top.height + 20
    im.alpha_composite(n, ((m.W - n.width) // 2, y)); m.sparkle(im, (m.W - n.width) // 2, y, n.width, n.height, 0.35); y += n.height - 20
    im.alpha_composite(en, ((m.W - en.width) // 2, y))
    return im.convert('RGB')

tw, th = 360, 640
f = ImageFont.truetype(m.F_B, 30)
bd = Image.new('RGB', (len(cands) * (tw + 20) + 20, th + 80), (255, 255, 255))
d = ImageDraw.Draw(bd)
for i, (lab, parts) in enumerate(cands):
    fr = screen_d() if parts is None else screen(parts)
    x = 20 + i * (tw + 20)
    bd.paste(fr.resize((tw, th), Image.LANCZOS), (x, 66)); d.text((x, 16), lab, font=f, fill=(60, 60, 60))
bd.save(OUT); print(OUT)
