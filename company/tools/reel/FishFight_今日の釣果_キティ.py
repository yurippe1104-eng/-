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
s_l1 = [T([('ジャンクの海の', 150, WH)]), T([('大物探し', 210, YE)])]   # 社長 2026-12-16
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


# ================= 原曲のPVの「雰囲気」に寄せる（水そう・線画の白・黒地に魚の群れ・墨の大きな字）=================
from PIL import ImageFont
rng3 = random.Random(11)
def seaweed(d, x0, y0, h, col, wdt=5, ph=0.0):
    for k in range(3):
        pts = [(x0 + k * 34 + 26 * math.sin(i / 6 + k + ph), y0 - i * h / 40) for i in range(41)]
        d.line(pts, fill=col, width=wdt)
def bubbles_col(d, x, t, col, n=12):
    for i in range(n):
        yy = (H - ((t * 260 + i * 140) % H)); r = 6 + (i % 4) * 4
        d.ellipse((x - r + 8 * math.sin(i + t * 3), yy - r, x + r + 8 * math.sin(i + t * 3), yy + r), outline=col, width=3)
GRAVEL = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); gd = ImageDraw.Draw(GRAVEL)
for _ in range(2600):
    x, y = rng3.uniform(0, W), rng3.uniform(30, 260); r = rng3.uniform(5, 11); v = rng3.randint(150, 235)
    gd.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=(v - 40, v - 20, v, 255))
def tank(t):
    """暗い部屋の水そう"""
    yy = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array([40, 70, 170]) * (1 - yy) + np.array([20, 30, 110]) * yy) * np.ones((1, W, 1))
    cv = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(cv, 'RGBA')
    cv.alpha_composite(GRAVEL, (0, H - 260))
    seaweed(d, 40, H - 180, 620, (40, 120, 70, 255), 10, t); seaweed(d, W - 150, H - 160, 520, (40, 120, 70, 255), 10, t + 1)
    bubbles_col(d, W - 90, t, (220, 235, 255, 200), 14)
    d.rectangle((0, 0, W - 1, H - 1), outline=(10, 12, 30, 255), width=28)       # 水そうのふち
    d.rectangle((28, 28, W - 29, 60), fill=(170, 190, 255, 60))                 # 水面の光
    return cv
def white_sketch(t):
    """白地に線画の水草と泡＋水色の帯"""
    cv = Image.new('RGBA', (W, H), (250, 250, 250, 255)); d = ImageDraw.Draw(cv, 'RGBA')
    d.rectangle((W * 0.22, 0, W * 0.78, H * 0.62), fill=(140, 225, 220, 255))
    seaweed(d, 30, H - 120, 700, (60, 60, 60, 255), 4, t); seaweed(d, W - 140, H - 100, 560, (60, 60, 60, 255), 4, t + 2)
    for i in range(18):
        x = W - 70 + 30 * math.sin(i); y = (H - ((t * 200 + i * 110) % H)); r = 10 + (i % 3) * 6
        d.ellipse((x - r, y - r, x + r, y + r), outline=(60, 60, 60, 255), width=3)
    return cv
def black_sketch(t):
    """黒地に白い線画の水草と泡"""
    cv = Image.new('RGBA', (W, H), (8, 8, 10, 255)); d = ImageDraw.Draw(cv, 'RGBA')
    seaweed(d, 30, H - 100, 760, (200, 200, 200, 255), 3, t); bubbles_col(d, W - 80, t, (220, 220, 220, 255), 16)
    d.line([(W - 260, H - 120), (W - 140, H - 260), (W - 30, H - 120)], fill=(200, 200, 200, 255), width=3)   # 線画のお城の岩
    return cv

# キティの「魚」：青い魚の体に、キティの顔を入れる
def kitty_fish(size=260, flip=False):
    face = m.kitty_face.crop((110, 110, 490, 490)).resize((int(size * 0.62),) * 2, Image.LANCZOS)
    mk = Image.new('L', face.size, 0); ImageDraw.Draw(mk).ellipse((0, 0, face.width - 1, face.height - 1), fill=255)
    w, h = size, int(size * 0.72); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(w * 0.70, h * 0.5), (w * 0.99, h * 0.12), (w * 0.93, h * 0.5), (w * 0.99, h * 0.88)], fill=(60, 150, 220, 255), outline=(20, 60, 110), width=4)
    d.ellipse((w * 0.02, h * 0.06, w * 0.80, h * 0.94), fill=(110, 190, 240, 255), outline=(20, 60, 110), width=5)
    d.polygon([(w * 0.35, h * 0.08), (w * 0.50, -2), (w * 0.60, h * 0.10)], fill=(60, 150, 220, 255))
    im.paste(face, (int(w * 0.10), int(h * 0.5 - face.height / 2)), mk)
    d.ellipse((w * 0.10, h * 0.5 - face.height / 2, w * 0.10 + face.width, h * 0.5 + face.height / 2), outline=(255, 255, 255), width=6)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
KFISH = kitty_fish(290)
def school(cv, t, t_in, n_rows=3):
    """魚の群れ（キティ魚）が左から泳いでくる。拍ごとに列が増える"""
    for r in range(n_rows):
        for c in range(3):
            if t < t_in[r]: continue
            p = min(1, (t - t_in[r]) / 0.25)
            x = 190 + c * 300 + (r % 2) * 110 - (1 - m.ease_out(p)) * 700 + 14 * math.sin(t * 6 + r + c)
            y = 600 + r * 260 + 10 * math.sin(t * 5 + c)
            cv.alpha_composite(KFISH, (int(x - KFISH.width / 2), int(y)))
INK = ImageFont.truetype(m.ROOT + '/company/字体帳/fonts/YujiSyuku-Regular.ttf', 760)
def ink_kanji(ch='釣'):
    im = Image.new('RGBA', (900, 900), (0, 0, 0, 0)); ImageDraw.Draw(im).text((450, 450), ch, font=INK, fill=(10, 10, 10), anchor='mm')
    return im.crop(im.getbbox())
KANJI = ink_kanji()
SEAL = Image.new('RGBA', (110, 110), (0, 0, 0, 0)); ImageDraw.Draw(SEAL).ellipse((4, 4, 106, 106), fill=(215, 30, 30))

# ---- もっとPVに寄せる（社長 2026-12-16「もっと似せていい」）----
def fish_hood(size=300):
    """キティの顔に、魚のかぶりもの（青い魚の頭）をかぶせる"""
    face = m.kitty_face.crop((110, 110, 490, 490)).resize((int(size * 0.56),) * 2, Image.LANCZOS)
    mk = Image.new('L', face.size, 0); ImageDraw.Draw(mk).ellipse((0, 0, face.width - 1, face.height - 1), fill=255)
    w, h = size, int(size * 1.15); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((w * 0.04, 0, w * 0.96, h * 0.92), fill=(120, 200, 235, 255), outline=(30, 80, 130), width=6)       # 魚の頭
    d.ellipse((w * 0.12, h * 0.05, w * 0.88, h * 0.40), fill=(80, 165, 215, 255))                                  # 背中の色
    d.polygon([(w * 0.40, h * 0.02), (w * 0.50, -h * 0.02), (w * 0.62, h * 0.03)], fill=(60, 140, 200, 255))
    for ex in (0.27, 0.73):                                                                                         # 魚の目
        d.ellipse((w * ex - 26, h * 0.20 - 26, w * ex + 26, h * 0.20 + 26), fill=(255, 255, 255), outline=(30, 80, 130), width=4)
        d.ellipse((w * ex - 11, h * 0.20 - 8, w * ex + 11, h * 0.20 + 14), fill=(15, 15, 20))
    fx, fy = int(w / 2 - face.width / 2), int(h * 0.30)
    d.ellipse((fx - 10, fy - 10, fx + face.width + 10, fy + face.height + 10), fill=(235, 240, 245), outline=(30, 80, 130), width=5)
    im.paste(face, (fx, fy), mk)
    return im
HOOD = fish_hood(300)

# ================= 大人数のダンス（PVの「しま模様シャツ＋魚のかぶりもの」で並んで踊る場面）=================
NAVY2, GRAY = (40, 50, 110, 255), (120, 125, 135, 255)
def _limb(d, pts, col, wd):
    d.line(pts, fill=col, width=wd, joint='curve')
    for x, y in pts: d.ellipse((x - wd / 2, y - wd / 2, x + wd / 2, y + wd / 2), fill=col)
def _stripe_limb(d, pts, wd):
    _limb(d, pts, (245, 245, 250, 255), wd); _limb(d, pts, NAVY2, int(wd * 0.55))
# ポーズ：(左腕の ひじ,手), (右腕の ひじ,手), 足の開き, 体の上下
POSES = [
    (((-95, 40), (-170, -40)), ((95, 40), (170, -40)), 60, 0),     # 両手を上げて ひらひら
    (((-100, 90), (-60, 150)), ((110, 20), (200, -60)), 90, 18),   # 右手を ななめ上へ
    (((-90, 100), (-170, 150)), ((90, 100), (170, 150)), 110, 30), # ひざを曲げて 両手を横
    (((-110, 20), (-200, -60)), ((100, 90), (60, 150)), 90, 18),   # 左手を ななめ上へ
]
def dancer(pi):
    la, ra, leg, dy = POSES[pi]
    w, h = 460, 760; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, sy = w // 2, 300 + dy                     # 肩の高さ
    hip = sy + 210
    _limb(d, [(cx - 34, hip), (cx - leg, hip + 140), (cx - leg + 10, h - 30)], GRAY, 58)   # ズボン
    _limb(d, [(cx + 34, hip), (cx + leg, hip + 140), (cx + leg - 10, h - 30)], GRAY, 58)
    for sx in (-1, 1): d.ellipse((cx + sx * (leg - 10) - 40, h - 52, cx + sx * (leg - 10) + 40, h - 14), fill=(30, 30, 35, 255))
    d.rounded_rectangle((cx - 82, sy - 10, cx + 82, hip + 30), 34, fill=(245, 245, 250, 255))   # しま模様のシャツ
    for k in range(7): d.rectangle((cx - 82, sy + 4 + k * 34, cx + 82, sy + 20 + k * 34), fill=NAVY2)
    for sx, (e, hd) in ((-1, la), (1, ra)):
        _stripe_limb(d, [(cx + sx * 70, sy + 18), (cx + e[0], sy + e[1]), (cx + hd[0], sy + hd[1])], 44)
        d.ellipse((cx + hd[0] - 20, sy + hd[1] - 20, cx + hd[0] + 20, sy + hd[1] + 20), fill=(255, 255, 255, 255), outline=(60, 60, 60, 255), width=3)
    hd_ = HOOD.resize((230, 265), Image.LANCZOS); im.alpha_composite(hd_, (cx - 115, sy - 255))
    return im
DANCERS = [dancer(i) for i in range(len(POSES))]
DSIZE = {}
def dsprite(pi, sc):
    k = (pi, round(sc, 2))
    if k not in DSIZE: DSIZE[k] = DANCERS[pi].resize((int(460 * sc), int(760 * sc)), Image.LANCZOS)
    return DSIZE[k]
BEAT = 0.453
ROWS = [(0.30, 8, 1130), (0.42, 7, 1320), (0.58, 6, 1560), (0.80, 4, 1900)]   # (大きさ, 人数, 足の位置)
def crowd(cv, t, t0, rows=ROWS, shift=0):
    """みんなで同じ振りを、拍に合わせて踊る（後ろの列から順に少し遅れて）"""
    for ri, (sc, n, fy) in enumerate(rows):
        b = int(max(0, t - t0 - ri * 0.06) / BEAT)
        pi = b % len(POSES); sp = dsprite(pi, sc)
        span = W * (0.62 + 0.38 * ri / 3)
        for i in range(n):
            x = W / 2 - span / 2 + span * (i + 0.5) / n + (span / n / 2 if ri % 2 else 0) * 0 + shift
            hop = -int(22 * sc * abs(math.sin((t - t0) / BEAT * math.pi)))
            cv.alpha_composite(sp, (int(x - sp.width / 2), int(fy - sp.height + hop)))
def tank_far(t):
    """真っ暗な部屋に、光る水そうが1つ。そこへ寄っていく"""
    cv = Image.new('RGBA', (W, H), (6, 8, 18, 255))
    k = m.ease_out(t / 0.9); tw = int(520 + 520 * k); th = int(tw * 0.62)
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).rectangle((W / 2 - tw / 2 - 40, H / 2 - th / 2 - 60, W / 2 + tw / 2 + 40, H / 2 + th / 2), fill=(90, 110, 255, 90))
    cv.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
    tk = tank(t).resize((tw, th)); cv.alpha_composite(tk, (int(W / 2 - tw / 2), int(H / 2 - th / 2)))
    hs = HOOD.resize((int(tw / 5), int(tw / 5 * 1.15)))
    for i in range(4): cv.alpha_composite(hs, (int(W / 2 - tw / 2 + tw * (0.12 + i * 0.2)), int(H / 2 + th / 2 - hs.height - th * 0.12)))
    d = ImageDraw.Draw(cv); d.rectangle((W / 2 - tw / 2 - 10, H / 2 + th / 2, W / 2 + tw / 2 + 10, H / 2 + th / 2 + 40), fill=(20, 20, 30))
    return cv
def counter(val, w=960):
    """白地のPVみたいな数字のカウンター（水色のラベル＋数字）"""
    f1 = ImageFont.truetype(m.FONT, 56); f2 = ImageFont.truetype(m.FONT, 100)
    im = Image.new('RGBA', (w, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 50, 360, 140), fill=(60, 200, 200)); d.text((180, 95), 'JUNK FIGHT', font=f1, fill=(255, 255, 255), anchor='mm')
    d.text((380, 95), f'{val:08d}', font=f2, fill=(20, 20, 20), anchor='lm')
    return im

def stack(cv, items, t, starts, style='bon', top=TOP + 170, bottom=BOTTOM, gap=GAP * 2):
    hs = sum(i.height for i in items) + gap * (len(items) - 1); y = top + (bottom - top - hs) / 2
    for it, st in zip(items, starts):
        place(cv, it, W / 2, y, t, st, style); y += it.height + gap

def frame(t):
    if t < L1: cv = tank_far(t)
    elif t < L2: cv = black_sketch(t)
    elif t < F1: cv = white_sketch(t)
    elif t < L3: cv = black_sketch(t)
    elif t < L4: cv = white_sketch(t)
    else: cv = tank(t)
    if t < L1:                                   # 暗い部屋の光る水そう（魚のかぶりものキティが4人）へ寄る
        stack(cv, [T([('今日の釣果', 170, YE)], sh=9)], t, [0.0], 'bon', top=TOP - 60, bottom=TOP + 200)
    elif t < L2:                                 # 白地の線画：大人数で踊る ＋ ジャンクの海の 大物探し
        crowd(cv, t, L1)
        stack(cv, s_l1, t, [L1, L1 + 1.26], top=TOP - 120, bottom=TOP + 420)
    elif t < F1:                                 # 墨の大きな「釣」→ ワゴンの底！＋仕入れ写真
        if t < L2 + 0.42:
            k = m.ease_out((t - L2) / 0.2); kj = KANJI.resize((int(KANJI.width * (1.6 - 0.6 * k)), int(KANJI.height * (1.6 - 0.6 * k))))
            crowd(cv, t, L1, rows=[(0.46, 6, H - 120)])
            cv.alpha_composite(kj, (int(W / 2 - kj.width / 2), int(H / 2 - kj.height / 2) - 100)); cv.alpha_composite(SEAL, (W // 2 + 260, H // 2 + 200))
        else: stack(cv, [s_l2, SHOP], t, [L2 + 0.42, L2 + 0.42], top=TOP)
    elif t < L3:                                 # 黒地：ヒット！ヒット！ヒット！ キティ魚の群れが1列ずつ
        stack(cv, [HIT], t, [F1], 'bon', top=TOP, bottom=TOP + 260)
        school(cv, t, [F1, F2, F3])
    elif t < L4:                                 # 白地：かぶりものキティ＋カウンター 330
        stack(cv, [s_l3a, s_l3b, HOOD.resize((380, 437)), counter(330)], t, [L3, L3 + 0.84, L3, L3], top=TOP - 40)
    elif t < INST:                               # 水そう：売れたら → カウンターが 330 → 5,980 に回る → 売れた画面
        k = min(1, max(0, (t - L4 - 0.84) / 0.6)); val = int(330 + (5980 - 330) * m.ease_out(k))
        sold = m.sold_full_img(m.kitty_full, m.kitty_pb, 520, 600, t, L4 + 1.5, 999, 0, 0)
        stack(cv, [s_l4a, counter(val), s_l4b, sold], t, [L4, L4, L4 + 1.26, L4 + 1.5], top=TOP - 60, gap=GAP)
        for i in range(4): cv.alpha_composite(HOOD.resize((150, 172)), (60 + i * 250, H - 260))
    else:                                        # 水そう：本日の魚拓 ＋ フォロー
        g = GYO if t < INST + 3.2 else GYO.resize((int(GYO.width * 0.78), int(GYO.height * 0.78)), Image.LANCZOS)
        if t < INST + 3.2: stack(cv, [g], t, [INST], 'drop', top=TOP - 60)
        else: stack(cv, [g, FOLLOW, FOLLOW2], t, [INST, INST + 3.2, INST + 3.5], 'bon', top=TOP - 80, gap=GAP)
    return cv.convert('RGB')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'board'
    if mode == 'board':
        pts = [(0.5, '今日の釣果 0秒〜'), (3.5, '大物探し 0.9秒〜'), (4.4, '墨の「釣」 4.2秒〜'), (5.6, 'ワゴンの底'), (6.3, 'ヒット 6.1秒〜'),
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
