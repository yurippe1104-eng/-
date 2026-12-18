# 嘘くさいリールの表紙（カバー）案。プロフィール一覧（3:4）で切れないよう、上下240pxの内側に入れる
import importlib.util, os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('m', HERE + '/嘘くさい_ブラック版_make_reel.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
W, H, WH, RD, GAP = m.W, m.H, m.WH, m.RD, m.GAP
OUTD = m.ROOT + '/company/videos/'
T0, T1 = 300, 1620     # 3:4 の内側（上下240）＋少し余白

def stack(cv, items, top, bottom):
    hs = sum(i.height for i in items) + GAP * (len(items) - 1); y = top + (bottom - top - hs) / 2
    for i in items:
        cv.alpha_composite(i, (int(W / 2 - i.width / 2), int(y))); y += i.height + GAP

def pair(imgs, maxh, maxw=450, gap=24):
    fr = [m.sold_full_img(i, pb, maxw, maxh, 0, 0, 999, 0, 0) for i, pb in imgs]
    h = max(f.height for f in fr); out = Image.new('RGBA', (sum(f.width for f in fr) + gap, h), (0, 0, 0, 0))
    x = 0
    for f in fr: out.alpha_composite(f, (x, (h - f.height) // 2)); x += f.width + gap
    return out
K = (m.kitty_full, m.kitty_pb); P = (m.pika_full, m.pika_pb)

def cover_A():   # 嘘くせぇ実売 ＋ 実売画面2枚
    cv = m.BG.copy()
    t1 = m.brush([('嘘くせぇ', 230, WH)], sh=10); t2 = m.brush([('実売', 230, RD)], sh=10)
    stack(cv, [t1, t2, pair([K, P], 640)], T0, T1); return cv
def cover_B():   # 330円が5,980円？ ＋ キティの実売画面
    cv = m.BG.copy()
    a = m.brush([('330円', 200, RD), ('が', 100, WH)], sh=8); b = m.brush([('5,980円', 200, RD), ('？', 150, WH)], sh=8)
    c = m.brush([('嘘くせぇんだよ', 120, WH)], sh=7)
    img = m.sold_full_img(K[0], K[1], 760, 700, 0, 0, 999, 0, 0)   # キティの実売画面（金額まで）
    stack(cv, [a, b, img, c], T0, T1); return cv
def cover_C():   # こんな実売データ… 嘘くせぇ ＋ 金額2つ特大
    cv = m.BG.copy()
    a = m.brush([('こんな実売データ…', 90, WH)], shadow=None)
    b = m.brush([('嘘くせぇ', 220, WH)], sh=10)
    p1 = m.brush([('5,980円', 170, RD)], sh=7); p2 = m.brush([('8,700円', 170, RD)], sh=7)
    stack(cv, [a, b, pair([K, P], 520), p1.resize((p1.width * 3 // 4, p1.height * 3 // 4)) if False else m.brush([('5,980円', 120, RD), (' / ', 90, WH), ('8,700円', 120, RD)], sh=6)], T0, T1); return cv
def cover_D():   # 本当に売れたのよ（ブラック・シンプル）
    cv = m.BG.copy()
    a = m.brush([('嘘くさいけど', 120, WH)], sh=6); b = m.brush([('本当に', 150, WH), ('売れた', 190, RD)], sh=9)
    stack(cv, [a, b, pair([K, P], 700)], T0, T1); return cv

covers = {'A': cover_A(), 'B': cover_B(), 'C': cover_C(), 'D': cover_D()}
tw, th = 432, 768
bd = Image.new('RGB', (tw * 4 + 100, th * 2 + 140), (245, 245, 245)); d = ImageDraw.Draw(bd); f = m.F(34, True)
for i, (k, cv) in enumerate(covers.items()):
    cv.convert('RGB').save(OUTD + f'嘘くさい_カバー{k}.png')
    x = 20 + i * (tw + 20)
    d.text((x, 10), f'{k}案（9:16）', font=f, fill=(40, 40, 40)); bd.paste(cv.convert('RGB').resize((tw, th)), (x, 60))
    g = cv.convert('RGB').crop((0, 240, W, H - 240)).resize((tw, int(tw * 4 / 3)))   # 一覧の見え方
    d.text((x, th + 70), f'{k}案 一覧（3:4）', font=f, fill=(40, 40, 40)); bd.paste(g, (x, th + 120))
bd = bd.crop((0, 0, bd.width, th + 130 + int(tw * 4 / 3)))
bd.save(OUTD + '嘘くさい_カバー案.png'); print(OUTD + '嘘くさい_カバー案.png')
