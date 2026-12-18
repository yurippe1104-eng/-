# 嘘くさい実売 第2弾：疑いのコメントに「嘘くせぇんだよ」で返す（文字だけ・同じ曲）
# 使い方: python3 嘘くさい2_コメント返し_make_reel.py board | video
import importlib.util, os, sys, math, subprocess
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('m', HERE + '/嘘くさい_ブラック版_make_reel.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
W, H, WH, RD, GR, GAP, TOP, BOTTOM, B = m.W, m.H, m.WH, m.RD, m.GR, m.GAP, m.TOP, m.BOTTOM, m.B
brush, place, daan, stack_heights = m.brush, m.place, m.daan, m.stack_heights
T2, T3, T4, T5, T6, T7, END, L4c, LEAD = m.T2, m.T3, m.T4, m.T5, m.T6, m.T7, m.END, m.L4c, m.LEAD
# ---- 曲：「お前嘘臭ぇんだよスギ」（17秒のショート）をそのまま使う（社長 2026-12-16）----
SONG_SRC = m.ROOT + '/company/data/嘘くさいリール2/曲_お前嘘臭ぇんだよスギ_画面録画.mp4'
SONG_START = 6.30          # 録画の中で曲が始まる所
SONG_END = 16.5            # 曲の長さ（約16.5秒）
LOOP = 16.5                # 曲と右上の動画を2回くり返して約33秒にする（社長 2026-12-16）
TOTAL = 27.6               # 約28秒（時間・カードの答えを少し長く）。曲の2回目は途中で終わってOK（社長 2026-12-16）
m.PIP_DIR = '/tmp/claude-0/s/060083454882/scratchpad/sugi/pip'
def _ensure_pip():
    if not os.path.isdir(m.PIP_DIR) or len(os.listdir(m.PIP_DIR)) < 480:
        os.makedirs(m.PIP_DIR, exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(SONG_START), '-t', '16.6', '-i', SONG_SRC,
                        '-vf', 'fps=30,crop=592:322:0:80,scale=360:196', '-q:v', '3', m.PIP_DIR + '/%04d.jpg'], check=True)
m.ensure_pip = _ensure_pip
# 曲の拍（約136BPM、1拍0.45秒）
BT = [0.14, 0.6, 1.07, 1.51, 1.95, 2.41, 2.86, 3.32, 3.76, 4.23, 4.67, 5.11, 5.57, 6.01, 6.46, 6.92, 7.36, 7.83, 8.27, 8.73,
      9.17, 9.64, 10.08, 10.52, 10.98, 11.42, 11.89, 12.33, 12.79, 13.24, 13.68, 14.14, 14.58, 15.05, 15.49]
B2 = 0.453
S1V = os.environ.get('S1', '図星')   # 2つ目の文：言い返せない / 図星（社長 2026-12-16 2パターン作る）
ENDV = os.environ.get('END2', 'E')   # 最後の画面：C＝ママでもできるか確かめたい人は / E＝私にできたならあなたにもできる（社長 2026-12-16 両方作る）
OUT = m.ROOT + f'/company/videos/嘘くさい2_コメント返し_{ENDV}.mp4'
OUT_M = m.ROOT + '/company/videos/嘘くさい2_コメント返し_曲入り_完成.mp4'

# コメント画像：名前とアイコンはぼかす
cm = Image.open(m.ROOT + '/company/data/嘘くさいリール2/コメント.jpg').convert('RGB')
cm = m.blur_box(cm, (15, 15, 130, 120), 22); cm = m.blur_box(cm, (130, 20, 388, 95), 22)   # アイコンと名前だけぼかす（「1時間前」は見せる）
cm = cm.crop((0, 0, cm.width, 720))   # 下のボタンは入れない
COMMENT = m.bframe(cm, 940, 700, border=6)
COMMENT_BIG = m.bframe(cm, 980, 1000, border=6)   # 読めるように大きく


# ---- コメントの文を切り抜いて大きく見せる（社長の希望）----
cm_raw = Image.open(m.ROOT + '/company/data/嘘くさいリール2/コメント.jpg').convert('RGB')
LINE_TOP = [160, 219, 279, 339, 399, 459, 519, 579, 639]   # コメントの各行の文字の上の位置（行がずれないように同じ高さで切る）
def piece(*segs):
    """(x0, 行番号, x1) の切り抜きを横につなげて1行にする。余白は詰めて、高さはそろえる"""
    import numpy as np
    ims = []
    for x0, k, x1 in segs:
        t = LINE_TOP[k]; im = cm_raw.crop((x0, t - 10, x1, t + 48))
        cols = np.where((np.asarray(im.convert('L')) < 150).any(0))[0]
        ims.append(im.crop((max(0, cols[0] - 2), 0, min(im.width, cols[-1] + 3), im.height)))
    gap = 3; out = Image.new('RGB', (sum(i.width for i in ims) + gap * (len(ims) - 1), ims[0].height), (255, 255, 255)); x = 0
    for i in ims: out.paste(i, (x, 0)); x += i.width + gap
    return out
def clip_card(rows, maxw=920):
    """切り抜いた行を白いカードに積む（幅いっぱいまで拡大）"""
    sc = min(2.3, min(maxw / r.width for r in rows))
    rs = [r.resize((int(r.width * sc), int(r.height * sc)), Image.LANCZOS) for r in rows]
    pad = 40; w = max(r.width for r in rs) + pad * 2; h = sum(r.height for r in rs) + pad * 2 + 10 * (len(rs) - 1)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=(255, 255, 255, 255))
    y = pad
    for r in rs: out.paste(r, ((w - r.width) // 2, y)); y += r.height + 10
    return out
# 行の切り方は社長の指定（2026-12-16）。画像の切り抜きだと小さくなるので、同じ文を文字で書き直して大きく見せる
def text_card(lines, maxw=1000, maxsz=80):
    pad = 44; sz = maxsz
    while sz > 30 and max(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(l, font=m.F(sz)) for l in lines) > maxw - pad * 2: sz -= 2
    f = m.F(sz); lh = int(sz * 1.45)
    tw = max(int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(l, font=f)) for l in lines)
    w = tw + pad * 2; h = lh * len(lines) + pad * 2 - int(sz * 0.3)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=(255, 255, 255, 255))
    for k, l in enumerate(lines):
        lw = d.textlength(l, font=f); d.text(((w - lw) / 2, pad + k * lh), l, font=f, fill=(20, 20, 20))
    return out
def real_card(rows, maxw=1000):
    """本物のコメント画面の見た目：ぼかしたアイコン・名前の下に、本物の文字を切り抜いて社長指定の行で並べる"""
    head = cm.crop((0, 0, 560, 100)); lh = 58
    w = max(head.width, 140 + max(r.width for r in rows) + 40); h = 100 + lh * len(rows) + 30
    im = Image.new('RGB', (w, h), (255, 255, 255)); im.paste(head, (0, 0))
    for k, r in enumerate(rows): im.paste(r, (140, 100 + k * lh + (lh - r.height) // 2))
    sc = min(1.6, maxw / w); im = im.resize((int(w * sc), int(h * sc)), Image.LANCZOS)
    out = Image.new('RGBA', im.size, (0, 0, 0, 0)); mk = Image.new('L', im.size, 0)
    ImageDraw.Draw(mk).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 26, fill=255); out.paste(im, (0, 0), mk)
    return out
CLIP_SCHOOL = clip_card([piece((140, 2, 733)), piece((733, 2, 1060), (140, 3, 270))])   # しかもお金がないと言ってるのに／スクール通えたのかな？
CLIP_NINSHIN = clip_card([piece((690, 4, 1006)), piece((1007, 4, 1060), (140, 5, 690))])   # 妊娠中、出産後に／スクール行ってる時間あるのか…
CLIP_CARD = clip_card([piece((140, 6, 536)), piece((536, 6, 966))])                          # カードで使えるお金も／ほとんどないらしいので
CLIP_KAKEI = clip_card([piece((972, 6, 1060), (140, 7, 790))])                               # この方の家計はどうなってるんだろうか。（1行）
CLIP_GUTS = clip_card([piece((140, 8, 458)), piece((459, 8, 1060))])                         # ガッツがあるとか／そういう次元ではない気がする。


# ---- コメント全体に赤で線・枠（強調したいところ）。順番に引かれていく ----
CM_CROP = (0, 0, 1140, 705)                         # 実際に来たコメントそのまま（アカウントはぼかし）
MARKS = [  # (種類, x0, y0, x1, y1, 出る時間) 座標は元の画像
    ('line', 146, 160, 1069, 196, 0.20), ('line', 146, 220, 565, 256, 0.35),   # 小学生の子供2人と…大変だと思うんだけど
    ('line', 146, 285, 1046, 316, 0.66), ('line', 146, 343, 255, 375, 0.82),   # お金がないのにスクール通えたのかな？（枠→線に 社長）
    ('line', 694, 400, 1045, 436, 1.05), ('line', 149, 461, 683, 496, 1.21),   # 妊娠中、出産後にスクール行ってる時間あるのか
    ('line', 148, 520, 1042, 556, 1.52), ('line', 146, 580, 785, 616, 1.68),   # カードで使える…家計はどうなってるんだろうか
    ('line', 148, 639, 1021, 675, 1.99),                                        # ガッツがあるとか…
]
def comment_marked(t, maxw=1000, maxh=1000):
    im = cm.copy().convert('RGB'); d = ImageDraw.Draw(im)
    for kind, x0, y0, x1, y1, st in MARKS:
        if t < st: continue
        k = min(1, (t - st) / 0.25); xe = x0 + (x1 - x0) * k
        if kind == 'line': d.line((x0, y1 + 9, xe, y1 + 9), fill=RD, width=8)   # 線は太めで見やすく
        elif k > 0: d.rounded_rectangle((x0 - 6, y0 - 6, x1 + 6, y1 + 6), 8, outline=RD, width=6)
    return m.bframe(im.crop(CM_CROP), maxw, maxh, border=6)

def L(t, s=110, c=WH, sh=7): return brush([(t, s, c)], sh=sh)
def G(t, s=80): return brush([(t, s, GR)], shadow=None)
s0 = G('こんなコメント来た…', 86)   # コメントの上に出す（社長 2026-12-16 戻す）
s1 = G({'言い返せない': '…言い返せない', '図星': '全部 図星です…'}[S1V], 86)
q1 = [L('お金ないのに', 120), L('スクール代は？', 130)]
a1 = [L('人生 変えたかったから', 110), brush([('払った', 230, RD)], sh=10)]
q2 = [L('カードで使えるお金も', 100), L('ほとんどないらしい…？', 100)]
q3 = [L('家計どうなってんの？', 110)]
a2 = [L('カード？', 120), L('持ってるに', 130), brush([('決まってんじゃん', 150, RD)], sh=8), L('仕入れに 使ってないだけ', 100)]
a3 = [L('家計？', 130), brush([('せどりで', 170, RD)], sh=10), brush([('稼いでます', 170, RD)], sh=10)]   # 家計の答え（社長決定）
a4 = [L('スクールは', 110), L('3人目の ずっと前', 110), L('それに 時間は', 110), brush([('作るもの', 200, RD)], sh=10)]   # 妊娠中・出産後の時間の答え（B案 社長 2026-12-16）
e1 = [L('そう。', 110), brush([('覚悟の次元', 170, RD)], sh=9)]
e2 = [L('3児ママでも', 130), brush([('やる人はやる', 160, RD)], sh=9)]

def big_ribbon(lines):
    """最後の帯：「本気で人生変えたい人はフォローしてね」を大きく（社長 2026-12-16）"""
    import random
    hh = 64 + sum(sz + 40 for _, sz in lines) + 24
    im = Image.new('RGBA', (1040, hh + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((20, 30, 1020, 30 + hh), fill=(170, 10, 25)); rng = random.Random(5)
    for x in range(20, 1021, 6):
        d.rectangle((x, 30 - rng.randint(0, 18), x + 6, 30), fill=(170, 10, 25)); d.rectangle((x, 30 + hh, x + 6, 30 + hh + rng.randint(0, 18)), fill=(170, 10, 25))
    y = 30 + 50
    for t, sz in lines:
        d.text((520, y), t, font=m.BF(sz), fill=WH, anchor='mt', stroke_width=1, stroke_fill=WH); y += sz + 40
    return im
RIB2 = big_ribbon([('フォローしてね', 120)])

END_ITEMS = {
    'C': [L('ママでも', 130), brush([('できるか', 180, RD)], sh=10), L('確かめたい人は', 110), None],
    'E': [L('私にできたなら', 120), L('あなたにも', 140), brush([('できる', 230, RD)], sh=10), None],
}
for v in END_ITEMS.values(): v[-1] = RIB2
def stack_at(cv, items, t, starts, style='drop', top=TOP, bottom=BOTTOM, gap=GAP * 2):
    y = (top + bottom) / 2 - (stack_heights(items) + (gap - GAP) * (len(items) - 1)) / 2
    for it, st in zip(items, starts):
        place(cv, it, W / 2, y, t, st, style); y += it.height + gap

G = BT + [15.95] + [LOOP + b for b in BT] + [LOOP + 15.95]   # 2回分の拍（0〜71）

def qa(cv, u, clip, t_clip, ans, t_ans, flash_at=None, shake_at=None):
    """上にコメントの切り抜き、下に答え。同じ画面で見せる（17秒に収めるため）"""
    stack_at(cv, [clip] + ans, u, [t_clip] + t_ans, 'bon', gap=GAP * 3)
    if flash_at is not None: m.flash_red(cv, u - flash_at)
    return (u - shake_at) if shake_at is not None and u >= shake_at else None

def frame_core(t):
    cv = m.BG.copy(); shk = None
    u = t
    if u < G[5]:                       # 「こんなコメント来た…」＋コメント。赤線が順番に出る
        cb = comment_marked(u * 1.25)
        y0 = (TOP + BOTTOM) / 2 - (s0.height + GAP * 3 + cb.height) / 2
        place(cv, s0, W / 2, y0, u, 0, 'none')
        place(cv, cb, W / 2, y0 + s0.height + GAP * 3, u, 0, 'none')
    elif u < G[12]:                    # お金がないのにスクール通えたのかな？ → 人生変えたかったから払った
        shk = qa(cv, u, CLIP_SCHOOL, G[5], a1, [G[7], G[8]], flash_at=G[8], shake_at=G[8])
    elif u < G[22]:                    # 妊娠中、出産後にスクール行ってる時間あるのか → スクールは3人目のずっと前 それに時間は作るもの（文が長いので長め 社長）
        shk = qa(cv, u, CLIP_NINSHIN, G[12], a4, [G[14], G[15], G[17], G[18]], flash_at=G[18], shake_at=G[18])
    elif u < G[32]:                    # カードで使えるお金もほとんどないらしいので → カード？持ってるに決まってんじゃん 仕入れに使ってないだけ（長め 社長）
        shk = qa(cv, u, CLIP_CARD, G[22], a2, [G[24], G[25], G[25] + 0.15, G[27]], shake_at=G[25])
    elif u < G[39]:                    # この方の家計はどうなってるんだろうか → 家計？せどりで稼いでます
        shk = qa(cv, u, CLIP_KAKEI, G[32], a3, [G[34], G[35], G[36]], flash_at=G[35], shake_at=G[35])
    elif u < G[46]:                    # ガッツがあるとか…次元ではない → そう。覚悟の次元
        shk = qa(cv, u, CLIP_GUTS, G[39], e1, [G[41], G[42]], flash_at=G[42], shake_at=G[42])
    elif u < G[51]:                    # 3児ママでも やる人はやる
        stack_at(cv, e2, u, [G[46], G[47]], 'bon')
    else:                              # 本気で人生変えたい人はフォローしてね
        items = END_ITEMS[ENDV]
        stack_at(cv, items, u, [G[51] + k * 0.15 for k in range(len(items))], 'bon', gap=GAP * 3)   # 「今すぐフォロー！」は出さない
    if shk is not None and 0 <= shk < 0.3:
        a = 22 * (1 - shk / 0.3); dx = int(a * math.sin(shk * 90)); dy = int(a * math.cos(shk * 70))
        out = m.BG.copy(); out.alpha_composite(cv.crop((max(0, -dx), max(0, -dy), W - max(0, dx), H - max(0, dy))), (max(0, dx), max(0, dy))); cv = out
    return cv

def frame(t):
    cv = frame_core(t).convert('RGBA'); m.draw_pip(cv, t % LOOP); return cv.convert('RGB')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'board'
    O = LEAD
    if mode == 'board':
        pts = [(0.8, 'コメント 0秒〜'), (2.2, 'コメント（線が出た所）'), (3.0, 'スクール代は？ 2.4秒〜'), (5.0, '払った'),
               (6.2, '妊娠中の時間は？ 5.6秒〜'), (9.8, '時間は作るもの'), (10.5, 'カードのお金も 10.1秒〜'), (14.2, '仕入れに使ってないだけ'),
               (15.2, '家計は？ 14.6秒〜'), (17.9, '家計の答え'), (18.8, 'ガッツの次元 18.2秒〜'), (20.6, '覚悟の次元'),
               (22.8, 'やる人はやる 21.4秒〜'), (26.5, '最後 23.4秒〜')]
        tw, th, cols = 360, 640, 5; rows = (len(pts) + cols - 1) // cols
        bd = Image.new('RGB', (tw * cols + 20 * (cols + 1), (th + 70) * rows + 20), (250, 250, 250)); dd = ImageDraw.Draw(bd)
        for i, (t, lab) in enumerate(pts):
            x = 20 + (i % cols) * (tw + 20); y = 20 + (i // cols) * (th + 70)
            bd.paste(frame(t).resize((tw, th)), (x, y + 50)); dd.text((x, y + 5), lab, font=m.F(30, True), fill=(60, 60, 60))
        out = m.ROOT + f'/company/videos/嘘くさい2_コメント返し_絵コンテ_最後{ENDV}.png'; bd.save(out); print(out)
    else:
        pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(m.FPS), '-i', '-',
                               '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * m.FPS)): pr.stdin.write(frame(i / m.FPS).tobytes())
        pr.stdin.close(); pr.wait()
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT, '-ss', str(SONG_START), '-t', str(SONG_END), '-i', SONG_SRC, '-ss', str(SONG_START), '-t', str(SONG_END), '-i', SONG_SRC,
                        '-filter_complex', f'[1:a][2:a]concat=n=2:v=0:a=1,afade=t=out:st={TOTAL - 1.0}:d=1.0[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '192k', '-t', str(TOTAL), OUT_M], check=True)
        print(OUT_M)
