# 嘘くさい第2弾（コメント返し）の表紙（カバー）案。プロフィール一覧（3:4）で切れないよう、上下240pxの内側に入れる
import importlib.util, os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['x', 'none']
spec = importlib.util.spec_from_file_location('r', HERE + '/嘘くさい2_コメント返し_make_reel.py'); r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
m = r.m; W, H, WH, RD, GAP = m.W, m.H, m.WH, m.RD, m.GAP
OUTD = m.ROOT + '/company/videos/'
T0, T1 = 300, 1620

def stack(cv, items, top=T0, bottom=T1, gap=GAP * 2):
    hs = sum(i.height for i in items) + gap * (len(items) - 1); y = top + (bottom - top - hs) / 2
    for i in items:
        cv.alpha_composite(i, (int(W / 2 - i.width / 2), int(y))); y += i.height + gap

CM = r.comment_marked(99, maxw=980, maxh=760).convert('RGBA')   # 赤線が全部入ったコメント（アカウントはぼかし）

def cover_A():   # 嘘くせぇコメント ＋ コメント（第1弾の「嘘くせぇ 実売」とそろえる）
    cv = m.BG.copy()
    stack(cv, [m.brush([('嘘くせぇ', 210, WH)], sh=10), m.brush([('コメント', 210, RD)], sh=10), CM]); return cv
def cover_B():   # 家計どうなってんの？ → せどりで稼いでます
    cv = m.BG.copy()
    stack(cv, [r.CLIP_KAKEI, m.brush([('家計？', 150, WH)], sh=8), m.brush([('せどりで', 200, RD)], sh=10), m.brush([('稼いでます', 200, RD)], sh=10)]); return cv
def cover_C():   # こんなコメント来た… ＋ コメント
    cv = m.BG.copy()
    stack(cv, [m.brush([('こんなコメント', 150, WH)], sh=8), m.brush([('来た…', 200, RD)], sh=10), CM]); return cv
def cover_D():   # 3児ママがスクール？ ＋ 切り抜き
    cv = m.BG.copy()
    stack(cv, [r.CLIP_SCHOOL, m.brush([('3児ママが', 160, WH)], sh=8), m.brush([('スクール？', 200, RD)], sh=10), m.brush([('払ったよ', 150, WH)], sh=8)]); return cv

covers = {'A': cover_A(), 'B': cover_B(), 'C': cover_C(), 'D': cover_D()}
tw, th = 432, 768
bd = Image.new('RGB', (tw * 4 + 100, th * 2 + 140), (245, 245, 245)); d = ImageDraw.Draw(bd); f = m.F(34, True)
for i, (k, cv) in enumerate(covers.items()):
    cv.convert('RGB').save(OUTD + f'嘘くさい2_カバー{k}.png')
    x = 20 + i * (tw + 20)
    d.text((x, 10), f'{k}案（9:16）', font=f, fill=(40, 40, 40)); bd.paste(cv.convert('RGB').resize((tw, th)), (x, 60))
    g = cv.convert('RGB').crop((0, 240, W, H - 240)).resize((tw, int(tw * 4 / 3)))
    d.text((x, th + 70), f'{k}案 一覧（3:4）', font=f, fill=(40, 40, 40)); bd.paste(g, (x, th + 120))
bd = bd.crop((0, 0, bd.width, th + 130 + int(tw * 4 / 3)))
bd.save(OUTD + '嘘くさい2_カバー案.png'); print(OUTD + '嘘くさい2_カバー案.png')
