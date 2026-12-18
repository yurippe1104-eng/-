# 嘘くさい第2弾の表紙（文字だけ・コメントの画像なし）。社長 2026-12-16：「正直 痛いとこ突かれた」と「全部 図星です」の2パターン
import importlib.util, os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['x', 'none']
spec = importlib.util.spec_from_file_location('r', HERE + '/嘘くさい2_コメント返し_make_reel.py'); r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
m = r.m; W, H, WH, RD, GAP = m.W, m.H, m.WH, m.RD, m.GAP
OUTD = m.ROOT + '/company/videos/'
def stack(cv, items, top=300, bottom=1620, gap=GAP * 2):
    hs = sum(i.height for i in items) + gap * (len(items) - 1); y = top + (bottom - top - hs) / 2
    for i in items: cv.alpha_composite(i, (int(W / 2 - i.width / 2), int(y))); y += i.height + gap
B = m.brush
covers = {
    '痛いとこ': [B([('正直', 170, WH)], sh=9), B([('痛いとこ', 230, RD)], sh=11), B([('突かれた…', 200, WH)], sh=10)],
    '図星': [B([('全部', 190, WH)], sh=9), B([('図星', 300, RD)], sh=12), B([('です…', 200, WH)], sh=10)],
}
tw, th = 432, 768
bd = Image.new('RGB', (20 + len(covers) * (tw + 20), th * 2 + 140), (245, 245, 245)); d = ImageDraw.Draw(bd); f = m.F(34, True)
for i, (k, items) in enumerate(covers.items()):
    cv = m.BG.copy(); stack(cv, items); cv = cv.convert('RGB'); cv.save(OUTD + f'嘘くさい2_表紙_{k}.png')
    x = 20 + i * (tw + 20)
    d.text((x, 10), f'{k}（9:16）', font=f, fill=(40, 40, 40)); bd.paste(cv.resize((tw, th)), (x, 60))
    d.text((x, th + 70), f'{k} 一覧（3:4）', font=f, fill=(40, 40, 40)); bd.paste(cv.crop((0, 240, W, H - 240)).resize((tw, int(tw * 4 / 3))), (x, th + 120))
bd = bd.crop((0, 0, bd.width, th + 130 + int(tw * 4 / 3))); bd.save(OUTD + '嘘くさい2_表紙_見比べ.png'); print('ok')
