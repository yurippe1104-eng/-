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
for i in (l1, l2, l3):
    im.alpha_composite(i, ((m.W - i.width) // 2, y)); y += i.height + gap
m.sparkle(im, (m.W - l2.width) // 2, (m.H - hh) // 2 + l1.height + gap, l2.width, l2.height, 0.35)
im.convert('RGB').save(OUT); print(OUT)
