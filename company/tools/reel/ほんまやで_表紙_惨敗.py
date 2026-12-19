# 表紙（最初の画面）「せどり、パートに惨敗」— 文字をバーンと真ん中に大きく
import importlib.util, sys
from PIL import Image, ImageFont
sys.argv = ['x']
spec = importlib.util.spec_from_file_location('m', '/home/user/-/company/tools/reel/ほんまやで_make_reel.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
OUT = '/home/user/-/company/videos/ほんまやで_表紙_せどりパートに惨敗.png'

im = m.background(0.2)
def fit(i, mw=m.W - 60):
    if i.width > mw:
        r = mw / i.width
        i = i.resize((int(i.width * r), int(i.height * r)), Image.LANCZOS)
    return i
l1 = fit(m.line_img([('せどり、', 'k')]))
l2 = fit(m.line_img([('パートに', 'Z')]))
l3 = fit(m.kicker_img('惨敗', m.NUMRED, 'tsukkomi', big=True))
gap = 20
hh = l1.height + l2.height + l3.height + gap * 2
y = (m.H - hh) // 2
import math, numpy as np
from PIL import ImageDraw, ImageFilter
pos = []
for i in (l1, l2, l3):
    pos.append(((m.W - i.width) // 2, y)); y += i.height + gap
# 惨敗のうしろに 炎のバコーン（ギザギザの爆発＋集中線＋火の粉）
cx, cy = m.W // 2, pos[2][1] + l3.height // 2
fx = Image.new('RGBA', (m.W, m.H), (0, 0, 0, 0))
d = ImageDraw.Draw(fx)
rng = np.random.default_rng(5)
for a in np.linspace(0, 2 * math.pi, 64, endpoint=False):  # 集中線
    r0, r1 = 520, 1400
    w = rng.uniform(0.01, 0.03)
    d.polygon([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a - w), cy + r1 * math.sin(a - w)),
               (cx + r1 * math.cos(a + w), cy + r1 * math.sin(a + w))], fill=(255, 210, 120, 110))
def burst(R, jag, n, col, seed):
    g = np.random.default_rng(seed)
    pts = []
    for k in range(n * 2):
        a = k / (n * 2) * 2 * math.pi
        r = R * (1 + jag * g.uniform(0.6, 1.2)) if k % 2 == 0 else R * g.uniform(0.72, 0.85)
        pts.append((cx + r * math.cos(a), cy + r * 1.15 * math.sin(a)))
    d.polygon(pts, fill=col)
burst(540, 0.40, 22, (255, 90, 20, 255), 1)    # 外：赤オレンジの炎
burst(450, 0.34, 20, (255, 160, 30, 255), 2)   # 中：オレンジ
burst(360, 0.30, 18, (255, 235, 90, 255), 3)   # 内：黄色く光る
for _ in range(40):  # 火の粉
    a = rng.uniform(0, 2 * math.pi); r = rng.uniform(560, 820); s_ = rng.uniform(6, 16)
    x, y_ = cx + r * math.cos(a), cy + r * 1.1 * math.sin(a)
    d.ellipse((x - s_, y_ - s_, x + s_, y_ + s_), fill=(255, rng.integers(150, 230), 60, 230))
glow = fx.filter(ImageFilter.GaussianBlur(30))
im.alpha_composite(glow); im.alpha_composite(fx)
# 惨敗のまわりに白いふち（炎の上でも読めるように）
a3 = l3.getchannel('A').point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(31))
rim = Image.new('RGBA', l3.size, (255, 250, 235, 255)); rim.putalpha(a3)
pad = Image.new('RGBA', (m.W, m.H), (0, 0, 0, 0)); pad.alpha_composite(rim, pos[2])
im.alpha_composite(pad)
for i, p_ in zip((l1, l2, l3), pos):
    im.alpha_composite(i, p_)
m.sparkle(im, (m.W - l2.width) // 2, (m.H - hh) // 2 + l1.height + gap, l2.width, l2.height, 0.35)
im.convert('RGB').save(OUT); print(OUT)
