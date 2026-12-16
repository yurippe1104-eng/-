# 「今日の釣果」シリーズ 試作：キティ（野猿 Fish Fight! のサビ YouTube 1:09〜1:30 に合わせる）
# 使い方: python3 FishFight_今日の釣果_キティ.py board | video
import importlib.util, os, sys, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('m', HERE + '/嘘くさい_ブラック版_make_reel.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
W, H, WH, RD, GAP, TOP, BOTTOM = m.W, m.H, m.WH, m.RD, m.GAP, m.TOP, m.BOTTOM
place = m.place
SONG = m.ROOT + '/company/data/FishFight/曲_画面録画_0020-0133.mp4'
REC0 = 52.0            # 録画の52.0秒 ＝ YouTube 1:09.0
TOTAL = 21.0
OUT = m.ROOT + '/company/videos/FishFight_今日の釣果_キティ.mp4'
OUT_M = m.ROOT + '/company/videos/FishFight_今日の釣果_キティ_曲入り.mp4'
# 歌の入る所（動画の秒数）
L1, L2, F1, F2, F3, L3, L4, INST = 0.92, 4.24, 6.10, 6.50, 6.90, 7.72, 10.60, 13.45
NAVY = (0, 28, 70); YE = (255, 214, 0)

# ---- 海の背景（泡がのぼる）----
def sea():
    yy = np.linspace(0, 1, H)[:, None, None]
    top = np.array([0, 120, 175]); bot = np.array([2, 22, 60])
    arr = (top * (1 - yy) + bot * yy) * np.ones((1, W, 1))
    xx = np.arange(W)[None, :, None]
    for cx, wdt in ((250, 90), (600, 130), (900, 70)):   # 上から差す光
        arr += 26 * np.exp(-((xx - cx - (np.arange(H)[:, None, None] * 0.25)) ** 2) / (2 * wdt ** 2)) * (1 - yy)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
SEA = sea()
rng = random.Random(7)
BUB = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(6, 22), rng.uniform(120, 260)) for _ in range(40)]
def bg(t):
    cv = SEA.copy(); d = ImageDraw.Draw(cv, 'RGBA')
    for x, y, r, v in BUB:
        yy = (y - v * t) % (H + 60) - 30; xx = x + 12 * math.sin(t * 2 + y)
        d.ellipse((xx - r, yy - r, xx + r, yy + r), outline=(255, 255, 255, 110), width=3)
    return cv

def T(parts, sh=8):
    """ゴシック体（太い）で大きく。紺のふち＋影（社長 2026-12-16）"""
    from PIL import ImageFont
    fonts = [ImageFont.truetype(m.FONT, int(sz * 1.15)) for _, sz, _ in parts]
    asc = max(f.getmetrics()[0] for f in fonts); wid = sum(f.getlength(t) for (t, _, _), f in zip(parts, fonts))
    im = Image.new('RGBA', (int(wid) + 120, asc + 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for off, sw, col in ((sh + 4, 14, NAVY), (0, 14, NAVY), (0, 0, None)):
        x = 50
        for (t, sz, c), f in zip(parts, fonts):
            d.text((x + off, asc + 40 + off), t, font=f, fill=col or c, anchor='ls', stroke_width=sw, stroke_fill=NAVY); x += f.getlength(t)
    im = im.crop(im.getbbox())
    if im.width > 980: im = im.resize((980, int(im.height * 980 / im.width)), Image.LANCZOS)
    return im
HEAD = T([('今日の釣果', 120, YE)], sh=7)
s_l1 = [T([('今日も', 150, WH)]), T([('棚の海へ', 170, WH)]), T([('出航だ！', 200, YE)])]
s_l2 = T([('ワゴンの底！', 160, WH)])
HIT = T([('ヒット！', 200, YE)], sh=9)
s_l3a = T([('330円', 260, RD)], sh=10); s_l3b = T([('の 小さな魚', 140, WH)])
s_l4a = T([('売れたら', 150, WH)]); s_l4b = T([('5,980円！', 230, RD)], sh=10)

# ---- 素材 ----
def framed(img, maxw, maxh, border=10): return m.bframe(img, maxw, maxh, border)
SHOP = framed(m.kitty_shop, 900, 760)
KITTY = m.kitty_shop.crop((260, 150, 700, 560))   # キティのアップ（値札はぼかし済み）

def gyotaku():
    """魚拓：和紙に売れた画面を貼って「大漁」のはんこ"""
    sold = m.sold_full_img(m.kitty_full, m.kitty_pb, 640, 900, 99, 0, 999, 0, 0)
    pw, ph = sold.width + 120, sold.height + 300
    rng2 = np.random.default_rng(1)
    paper = np.clip(np.array([246, 238, 220]) + rng2.normal(0, 5, (ph, pw, 1)), 0, 255).astype(np.uint8)
    p = Image.fromarray(paper).convert('RGBA'); d = ImageDraw.Draw(p)
    from PIL import ImageFont
    t = Image.new('RGBA', (700, 150), (0, 0, 0, 0)); ImageDraw.Draw(t).text((350, 75), '本日の魚拓', font=ImageFont.truetype(m.FONT, 100), fill=(25, 20, 20), anchor='mm'); t = t.crop(t.getbbox())
    p.alpha_composite(t, ((pw - t.width) // 2, 40))
    p.alpha_composite(sold, (60, 190))
    # 大漁のはんこ
    hk = Image.new('RGBA', (230, 230), (0, 0, 0, 0)); hd = ImageDraw.Draw(hk)
    hd.rounded_rectangle((8, 8, 222, 222), 24, outline=(205, 20, 30, 235), width=12)
    tt = m.brush([('大漁', 92, (205, 20, 30))], shadow=None); hk.alpha_composite(tt, ((230 - tt.width) // 2, (230 - tt.height) // 2))
    hk = hk.rotate(-12, expand=True, resample=Image.BICUBIC)
    p.alpha_composite(hk, (pw - hk.width + 10, ph - hk.height - 10))
    return p.rotate(2, expand=True, resample=Image.BICUBIC)
GYO = gyotaku()
FOLLOW = T([('次の釣果も', 120, WH)]); FOLLOW2 = T([('フォローして見てね', 110, YE)])

def stack(cv, items, t, starts, style='bon', top=TOP + 170, bottom=BOTTOM, gap=GAP * 2):
    hs = sum(i.height for i in items) + gap * (len(items) - 1); y = top + (bottom - top - hs) / 2
    for it, st in zip(items, starts):
        place(cv, it, W / 2, y, t, st, style); y += it.height + gap

def frame(t):
    cv = bg(t)
    if t < L4:
        place(cv, HEAD, W / 2, TOP - 40, t, 0, 'none')
    if t < L2:                                   # 今日も 棚の海へ 出航だ！
        stack(cv, s_l1, t, [0.0, L1, L1 + 1.3])
    elif t < F1:                                 # ワゴンの底！ → 仕入れた時の写真
        stack(cv, [s_l2, SHOP], t, [L2, L2 + 0.42])
    elif t < L3:                                 # ヒット！ヒット！ヒット！ キティがどんどん大きく
        k = 0 if t < F2 else (1 if t < F3 else 2)
        sc = [520, 660, 800][k]
        im = framed(KITTY, sc, sc)
        stack(cv, [HIT, im], t, [F1, [F1, F2, F3][k]], 'bon')
        m.flash_red(cv, t - [F1, F2, F3][k], 0.1) if False else None
    elif t < L4:                                 # 330円の 小さな魚
        stack(cv, [s_l3a, s_l3b, framed(KITTY, 560, 560)], t, [L3, L3 + 0.84, L3])
    elif t < INST:                               # 売れたら 5,980円！ → 売れた画面
        sold = m.sold_full_img(m.kitty_full, m.kitty_pb, 560, 700, t, L4 + 1.26, 999, 0, 0)
        stack(cv, [s_l4a, s_l4b, sold], t, [L4, L4 + 0.84, L4 + 0.42], top=TOP - 40)
    else:                                        # 本日の魚拓 ＋ フォロー
        g = GYO if t < INST + 3.2 else GYO.resize((int(GYO.width * 0.78), int(GYO.height * 0.78)), Image.LANCZOS)
        if t < INST + 3.2: stack(cv, [g], t, [INST], 'drop', top=TOP - 60)
        else: stack(cv, [g, FOLLOW, FOLLOW2], t, [INST, INST + 3.2, INST + 3.5], 'bon', top=TOP - 80, gap=GAP)
    return cv.convert('RGB')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'board'
    if mode == 'board':
        pts = [(0.5, '今日の釣果 0秒〜'), (3.5, '出航だ 0.9秒〜'), (5.6, 'ワゴンの底 4.2秒〜'), (6.3, 'ヒット 6.1秒〜'),
               (7.3, 'ヒット×3'), (9.5, '330円 7.7秒〜'), (12.6, '5,980円 10.6秒〜'), (15.5, '本日の魚拓 13.5秒〜'), (20.0, 'フォロー 16.7秒〜')]
        tw, th, cols = 360, 640, 5; rows = (len(pts) + cols - 1) // cols
        bd = Image.new('RGB', (tw * cols + 20 * (cols + 1), (th + 70) * rows + 20), (250, 250, 250)); dd = ImageDraw.Draw(bd)
        for i, (t, lab) in enumerate(pts):
            x = 20 + (i % cols) * (tw + 20); y = 20 + (i // cols) * (th + 70)
            bd.paste(frame(t).resize((tw, th)), (x, y + 50)); dd.text((x, y + 5), lab, font=m.F(30, True), fill=(60, 60, 60))
        out = m.ROOT + '/company/videos/FishFight_今日の釣果_キティ_絵コンテ.png'; bd.save(out); print(out)
    else:
        pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(m.FPS), '-i', '-',
                               '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * m.FPS)): pr.stdin.write(frame(i / m.FPS).tobytes())
        pr.stdin.close(); pr.wait()
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT, '-ss', str(REC0), '-t', str(TOTAL), '-i', SONG, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-af', f'afade=t=out:st={TOTAL - 0.8}:d=0.8', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT_M], check=True)
        print(OUT_M)
