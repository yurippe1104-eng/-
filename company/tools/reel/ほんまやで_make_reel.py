# 替え歌リール「ほんまやで」（A案：パート編・曲の歌に合わせた版）— PVっぽい色（暗い暖色のステージ＋光る輪＋パステル）
# 使い方: python3 ほんまやで_make_reel.py board   → 絵コンテ
#         python3 ほんまやで_make_reel.py         → 動画（無音版。SONG と REC0 が決まれば曲入り版も）
import sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FD = '/home/user/-/company/字体帳/fonts/'
F_B, F_K = FD + 'NotoSansJP-Bold_ja.ttf', FD + 'NotoSansJP-Black_ja.ttf'
F_TK = FD + 'ReggaeOne-Regular.ttf'  # ツッコミ用のカクカクした字（なんでやねん）
OUT = '/home/user/-/company/videos/ほんまやで_替え歌_パート編.mp4'
OUT_M = '/home/user/-/company/videos/ほんまやで_替え歌_パート編_曲入り.mp4'
BOARD = '/home/user/-/company/videos/ほんまやで_替え歌_パート編_絵コンテ.png'
SONG = '/home/user/-/company/data/ほんまやで/曲_画面録画_0051-0134.mp4'  # YouTube 0:51〜1:34（録画の秒数＋37＝YouTubeの秒数）
SONG = '/home/user/-/company/data/ほんまやで/曲_画面録画2_1355.mp4'  # 2026-12-19 社長が送ってくれた新しい音源（これを使う）
SONG_SS = 8.47   # 新しい音源で、前の録画の REC0 にあたる秒（音を合わせて確認ずみ）
REC0 = 17.9    # 録画の何秒から曲を使うか（YouTube 約0:54.9。最初の「ほんまやで」が動画の1.7秒目に来る）

# PVの色
CREAM, SALMON, MUSTARD, MINT = (250, 236, 210), (245, 150, 125), (255, 205, 70), (120, 205, 190)
GOLD = (245, 190, 50)
DARK = (22, 8, 2)
ORANGE, BROWN, NUMRED = (240, 140, 40), (55, 25, 10), (255, 80, 45)
TOP, BOTTOM, SIDE = 300, 1600, 100

BEAT = 0.4225          # 録画から測ったテンポ（約142）
BAR = BEAT * 4
# 曲の中で決めゼリフを歌っている時間（録画の秒数。歌の聞き取り＋拍から測定・±0.1秒）
#   19.58 ほんまやで／23.33 ほんまやで／26.64 なんでやねん／33.12 ほんまやで／36.70 ほんまやで／46.30 しらんけど（完成動画で聞き直して調整）
REC_END = 51.0   # 録画のここまで使う（しらんけどの のばしのあと、フォローの帯）
END_REC = 48.6   # フォローの帯が出る時間

# 種類: m=ふつう(クリーム) s=小さい n=数字(赤橙) N=特大の数字
STYLE = {'m': (F_K, 150, CREAM, 12, BROWN, True, 3), 's': (F_K, 112, CREAM, 10, BROWN, True, 2), 'k': (F_K, 180, MUSTARD, 14, BROWN, True, 4), 'n': (F_K, 200, NUMRED, 14, BROWN, True, 4), 'N': (F_K, 300, NUMRED, 18, BROWN, True, 6),
         'R': (F_TK, 210, NUMRED, 16, BROWN, True, 5), 'P': (F_K, 250, GOLD, 16, BROWN, True, 5), 'J': (F_K, 340, (255, 238, 80), 22, BROWN, True, 14), 'G': (F_K, 190, GOLD, 14, BROWN, True, 4), 'Z': (F_K, 340, GOLD, 10, BROWN, True, 2), 'Y': (F_K, 300, GOLD, 10, BROWN, True, 2), 'W': (F_K, 210, (255, 255, 255), 16, BROWN, True, 5), 'A': (F_K, 330, GOLD, 10, BROWN, True, 2, -0.04)}
STRETCH = {'A': 1.35}   # 縦にのばす（54,000円：縦長＋ぎゅっと）
TILT = {}  # カクッと傾ける
# 画面: (始まり=動画の秒, 'kick' か 'rows', 中身)
#   決めゼリフは歌った瞬間に、それだけを特大でパーン。説明は次の画面で大きく
H1, H2, H3, H4, H5, H6 = [x - REC0 for x in (19.58, 23.33, 26.64, 33.12, 36.70, 46.30)]
L7 = 40.16 - REC0
A1, A2 = 43.54 - REC0, 44.60 - REC0   # 歌で「愛してる」を歌う2回（録画の秒数から）
SCREENS = [
    (0.0, 'rows', [([('月', 'm'), ('5万', 'n'), ('なら', 'm')], 0.0), ([('パートの方が', 'm')], 0.25), ([('絶対', 'Z')], 0.7), ([('ええ', 'Z')], 1.1)]),
    (H1, 'kick', ('ほんま\nやで', MUSTARD)),
    (H1 + 0.85, 'rows', [([('時給', 'm'), ('1,500円', 'n'), ('の', 'm')], 0.0), ([('パート', 'G'), ('で', 'm')], 0.3), ([('1日', 'm'), ('3', 'N'), ('時間', 'm'), ('・', 's'), ('週', 'm'), ('3', 'N'), ('日', 'm')], 0.9), ([('働いたら', 'm')], 1.5)]),
    (H2, 'kick', ('ほんま\nやで', MUSTARD)),
    (H2 + 0.85, 'rows', [([('4週で', 'm'), ('36', 'N'), ('時間', 'm')], 0.0), ([('54,000円', 'A')], 0.5)]),
    (H3, 'kick', ('なんで\nやねん', SALMON)),
    (H3 + 0.95, 'rows', [([('独学せどりで', 'm'), ('5万', 'n'), ('なら', 'm')], 0.0), ([('利益', 'm'), ('3,000円', 'n'), ('を', 'm')], 0.4), ([('17個', 'Y')], 0.9)]),
    (H3 + 3.75, 'rows', [([('36', 'n'), ('時間', 'm'), ('なら', 'm')], 0.0), ([('2', 'N'), ('時間に', 'm'), ('1', 'N'), ('個', 'm')], 0.4), ([('見つけなあかん', 'R')], 1.0)]),
    (H4, 'kick', ('ほんま\nやで', MUSTARD)),
    (H4 + 0.85, 'rows', [([('1日', 'm'), ('1', 'n'), ('個', 'm'), ('見つけても', 'm')], 0.0), ([('36,000円', 'N')], 0.45), ([('にしか ならへん', 'm')], 1.0)]),
    (H5, 'kick', ('ほんま\nやで', MUSTARD)),
    (H5 + 0.85, 'rows', [([('月', 'm'), ('5万', 'n'), ('でいいなら', 'm')], 0.0), ([('パートで', 'm')], 0.35), ([('十分', 'Z')], 0.8)]),
    (L7, 'rows', [([('どっちが', 'm')], 0.0), ([('正解とか', 'm')], 0.2), ([('ないねん', 'R')], 0.6)]),
    (A1 - 1.64, 'rows', [([('せどりを選ぶなら', 'm')], 0.0), ([('ひとりで', 'm'), ('遠回り', 'R')], 0.3), ([('せんでな', 'k')], 0.6)]),
    (A1, 'rows', [([('ひとりで悩んで', 'm')], 0.0), ([('大変な思い', 'R')], A2 - A1), ([('せんでええよ', 'm')], 45.46 - 43.54)]),   # 歌の「愛してる」2回に合わせる
    (H6, 'kick', ('しらんぷり\nせえへんで', MINT, 'しらん')),               # 歌の「しらん」に合わせて
    (H6 + 0.55, 'kick', ('しらんぷり\nせえへんで', MINT, None, 'kick2')),  # 「けど」のところで ひっくり返す
]
T0 = REC0
TOTAL = REC_END - REC0
T_END = END_REC - REC0


def text_img(t, path, size, color, stroke=10, sc=BROWN, shadow=True, bold=0, track=None):
    f = ImageFont.truetype(path, size)
    sw = stroke + bold
    ow = sw + max(8, size // 22)        # いちばん外の濃い縁（背景から字を浮かせる）
    cw = sw + max(4, size // 45)        # 金色の字は、茶色の外に白っぽい縁も
    sp = int(size * (0.10 if track is None else track)) if color == GOLD else 0   # 金色は字と字のあいだを少しあける
    xs, x = [], 0
    for ch in t:
        xs.append(x); x += f.getlength(ch) + sp
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    b = d0.textbbox((0, 0), t, font=f, stroke_width=ow)
    off = int(size * 0.07) if shadow else 0
    wid = int(x - sp) + 2 * ow + 8 + off
    im = Image.new('RGBA', (wid, b[3] - b[1] + 8 + off), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    oy = 4 - b[1]
    ox = 4 + ow

    def each(dx, dy, fill, w, sfill, dr=d):
        if sp:
            for ch, cx in zip(t, xs):
                dr.text((ox + cx + dx, oy + dy), ch, font=f, fill=fill, stroke_width=w, stroke_fill=sfill)
        else:
            dr.text((ox + dx, oy + dy), t, font=f, fill=fill, stroke_width=w, stroke_fill=sfill)
    if shadow:  # レトロな影（ずらした濃い茶色）
        each(off, off, DARK, ow, DARK)
    each(0, 0, DARK, ow, DARK)
    if color == GOLD:
        each(0, 0, CREAM, cw, CREAM)
    each(0, 0, color, sw, sc)
    if bold:  # 字そのものを太く
        each(0, 0, color, bold, color)
    if color == GOLD:  # 金色：上が明るく下が濃いグラデーション
        mk = Image.new('L', im.size, 0)
        each(0, 0, 255, bold, 255, ImageDraw.Draw(mk))
        g = np.linspace(0, 1, im.height)[:, None, None]
        top, mid, bot = np.array([255, 245, 190]), np.array([245, 190, 50]), np.array([190, 120, 20])
        col = np.where(g < 0.5, top + (mid - top) * g * 2, mid + (bot - mid) * (g - 0.5) * 2)
        grad = Image.fromarray(np.broadcast_to(col, (im.height, im.width, 3)).astype(np.uint8)).convert('RGBA')
        im.paste(grad, (0, 0), mk)
    return im


def line_img(parts):
    ims = []
    for t, k in parts:
        i = text_img(t, *STYLE[k])
        if k in TILT:
            i = i.rotate(TILT[k], expand=True, resample=Image.BICUBIC)
        if k in STRETCH:
            i = i.resize((i.width, int(i.height * STRETCH[k])), Image.LANCZOS)
        ims.append(i)
    gap = 10
    w = sum(i.width for i in ims) + gap * (len(ims) - 1)
    h = max(i.height for i in ims)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    x = 0
    for i in ims:
        im.alpha_composite(i, (x, h - i.height)); x += i.width + gap
    mw = W - (70 if any(k in STRETCH for _, k in parts) else 2 * 70)
    if im.width > mw:
        r = mw / im.width
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    return im


def kicker_img(t, color, kind=None, big=False, show=None, stretch=1.2):
    if kind == 'tsukkomi':  # カクカクの字＋ななめ＝ツッコミ
        mk = lambda x: text_img(x, F_TK, 400 if big else 230, color, stroke=24 if big else 18, sc=BROWN, bold=9 if big else 0)
        ls = [mk(x) for x in t.split('\n')]
        im = Image.new('RGBA', (max(l.width for l in ls) + 40, sum(l.height for l in ls) - 50), (0, 0, 0, 0))
        sl = [mk(x) if x else None for x in show.split('\n')] if show is not None else ls  # show＝一部だけ見せる（同じ位置）
        y = 0
        for i, l in enumerate(ls):  # 行ごとに真ん中そろえ（やで を ほんま の真ん中に）
            if i < len(sl) and sl[i] is not None:
                im.alpha_composite(sl[i], ((im.width - l.width) // 2, y))
            y += l.height - 50
        sh = 0.08 if big else 0.12
        im = im.transform((im.width + int(im.height * sh), im.height), Image.AFFINE,
                          (1, sh, -im.height * sh, 0, 1, 0), resample=Image.BICUBIC)
        im = im.rotate(2 if big else 3, expand=True, resample=Image.BICUBIC)
    else:
        im = text_img(t, F_K, 190, color, stroke=16, sc=BROWN)
    mw = W - 110 if big else W - 2 * SIDE  # 決めゼリフは大きく（端に少し余白）
    if big and stretch != 1:  # 縦に少しのばす
        im = im.resize((im.width, int(im.height * stretch)), Image.LANCZOS)
    if im.width > mw:
        r = mw / im.width
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    return im


# ---------- 背景：暗い暖色のステージ＋光る輪＋ぼけた光 ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
CX, CY = W / 2, 980
R = np.sqrt((xx - CX) ** 2 + ((yy - CY) * 0.92) ** 2)
BASE = np.stack([28 + 0 * R, 16 + 0 * R, 10 + 0 * R], -1)
vig = np.clip(1.15 - ((xx - CX) / W) ** 2 * 1.2 - ((yy - H * 0.5) / H) ** 2 * 1.6, 0.35, 1)[..., None]
rng = np.random.default_rng(3)
BOKEH = []
for _ in range(38):
    c = [(255, 170, 70), (255, 200, 120), (90, 200, 230)][rng.choice(3, p=[.55, .3, .15])]
    BOKEH.append((rng.uniform(0, W), rng.uniform(0, H), rng.uniform(18, 60), c, rng.uniform(0, 6.28)))
GRAIN = rng.normal(0, 4, (H, W, 1)).astype(np.float32)


def background(t):
    pulse = 0.75 + 0.25 * max(0, math.cos((t % BEAT) / BEAT * math.pi * 0.5))  # 拍ごとに少し明るく
    ph = t * 120  # 輪がゆっくり外へ流れる
    ring = (np.cos((R - ph) / 26 * math.pi) * 0.5 + 0.5) ** 6
    ring *= np.clip(1 - np.abs(R - 560) / 520, 0, 1) * pulse
    glow = np.exp(-R / 520)[..., None]
    img = BASE + ring[..., None] * np.array([255, 150, 50]) * 0.85 + glow * np.array([70, 35, 10])
    img = img * vig + GRAIN
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for x, y, r, c, p in BOKEH:
        a = int(70 + 50 * math.sin(t * 2 + p))
        d.ellipse((x - r, y - r, x + r, y + r), fill=c + (a,))
    lay = lay.filter(ImageFilter.GaussianBlur(6))
    im = im.convert('RGBA'); im.alpha_composite(lay)
    # 文字の後ろを少し暗くして読みやすく
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((SIDE - 40, 520, W - SIDE + 40, 1440), fill=(20, 8, 2, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(70)))
    return im


# ---------- キラキラ（パートの字のまわりで星がまたたく） ----------
def sparkle(im, x0, y0, w, h, t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for j in range(10):  # 字にかぶらないよう、まわりのふちに
        u = (j * 0.37) % 1.0
        side = j % 4
        fx, fy = [(-0.05, u), (1.05, u), (u, -0.12), (u, 1.08)][side]
        x, y = x0 + fx * w, y0 + fy * h
        r = (30 + 20 * (j % 3)) * max(0, math.sin(t * 7 + j * 1.3)) ** 2
        if r < 3:
            continue
        a = r * 0.22
        d.polygon([(x, y - r), (x + a, y - a), (x + r, y), (x + a, y + a), (x, y + r), (x - a, y + a), (x - r, y), (x - a, y - a)], fill=(255, 250, 220, 255))
        d.ellipse((x - a * 1.4, y - a * 1.4, x + a * 1.4, y + a * 1.4), fill=(255, 255, 255, 255))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8))); im.alpha_composite(lay)


# ---------- 部品 ----------
PRE = []
for st, kind, c in SCREENS:
    if kind == 'kick':
        ki = kicker_img(c[0], c[1], 'tsukkomi', big=True, show=c[2] if len(c) > 2 else None)
        PRE.append((st, kind if len(c) < 4 else c[3], ki, (TOP + BOTTOM) // 2 - ki.height // 2))
    else:
        imgs = [(line_img(p), b, (any(k in ('P', 'G', 'Z', 'Y', 'A') for _, k in p), any(k in ('Z', 'Y', 'A') for _, k in p))) for p, b in c]
        gap = 36
        hh = sum(i.height for i, _, _ in imgs) + gap * (len(imgs) - 1)
        y = TOP + ((BOTTOM - TOP) - hh) // 2
        ys = []
        for i, _, _ in imgs:
            ys.append(y); y += i.height + gap
        PRE.append((st, kind, imgs, ys))


def band(t, size=64):
    ti = text_img(t, F_K, size, BROWN, stroke=0, shadow=False)
    im = Image.new('RGBA', (ti.width + 80, ti.height + 44), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=MUSTARD + (255,))
    im.alpha_composite(ti, (40, 22))
    return im


def end_card():  # 帯：どっちを選んでもええ／自分で決めるのが／大事やで
    f = ImageFont.truetype(F_K, 88); tx = 'どっちを選んでもええ'   # 字はふちなしでくっきり
    bb = ImageDraw.Draw(Image.new('RGB', (1, 1))).textbbox((0, 0), tx, font=f)
    b0 = Image.new('RGBA', (bb[2] - bb[0] + 80, bb[3] - bb[1] + 48), (0, 0, 0, 0))
    d0 = ImageDraw.Draw(b0)
    d0.rounded_rectangle((0, 0, b0.width - 1, b0.height - 1), radius=b0.height // 2, fill=MUSTARD + (255,))
    d0.text((40 - bb[0], 24 - bb[1]), tx, font=f, fill=DARK + (255,))   # 白い枠＋外に濃い縁で読みやすく
    pw, dw = 12, 8
    b = Image.new('RGBA', (b0.width + 2 * (pw + dw), b0.height + 2 * (pw + dw)), (0, 0, 0, 0))
    db = ImageDraw.Draw(b)
    db.rounded_rectangle((0, 0, b.width - 1, b.height - 1), radius=b.height // 2, fill=DARK + (255,))
    db.rounded_rectangle((dw, dw, b.width - 1 - dw, b.height - 1 - dw), radius=(b.height - 2 * dw) // 2, fill=(255, 255, 255, 255))
    b.alpha_composite(b0, (pw + dw, pw + dw))
    g = text_img('自分', F_K, 175, GOLD, stroke=10, sc=BROWN, bold=2, track=0.04)   # 「自分」だけ金色
    r = text_img('で決めるのが', *STYLE['m'])
    t1 = Image.new('RGBA', (g.width + r.width - 30, max(g.height, r.height)), (0, 0, 0, 0))
    t1.alpha_composite(r, (g.width - 30, t1.height - r.height)); t1.alpha_composite(g, (0, t1.height - g.height))
    if t1.width > W - 140:
        k = (W - 140) / t1.width; t1 = t1.resize((W - 140, int(t1.height * k)), Image.LANCZOS)
    t2 = text_img('大事やで', F_K, 160, CREAM, stroke=7, bold=0)  # 「事」がつぶれないよう線を細く
    im = Image.new('RGBA', (max(b.width, t1.width, t2.width), b.height + 40 + t1.height + 10 + t2.height), (0, 0, 0, 0))
    im.alpha_composite(b, ((im.width - b.width) // 2, 0))
    im.alpha_composite(t1, ((im.width - t1.width) // 2, b.height + 40))
    im.alpha_composite(t2, ((im.width - t2.width) // 2, b.height + 40 + t1.height + 10))
    return im


END_BAND = end_card()


# ---------- 最初の画面：「せどり、パートに惨敗」＋炎のバコーン ----------
COVER = True
FW, FH = 270, 480   # 炎は小さく計算して大きくのばす
_rng = np.random.default_rng(11)
def _oct(sh, sw):
    a = _rng.random((sh, sw)).astype(np.float32)
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((FW, FH * 4), Image.BICUBIC), np.float32) / 255
FIRE_TEX = 0.5 * _oct(FH * 4 // 60, FW // 22) + 0.3 * _oct(FH * 4 // 24, FW // 9) + 0.2 * _oct(FH * 4 // 9, FW // 4)  # 縦長のゆらぎ＝炎の舌
_fy, _fx = np.mgrid[0:FH, 0:FW].astype(np.float32)
FIRE_STOPS = np.array([[0, 0, 0], [140, 12, 0], [225, 60, 0], [255, 130, 15], [255, 190, 50], [255, 235, 140]], np.float32)

def fire_layer(t, power, cy):
    off = int((FH * 3) - (t * 260) % (FH * 3))          # 下から上へ流れる
    n = FIRE_TEX[off:off + FH]
    n = np.roll(n, int(6 * math.sin(t * 3)), axis=1)
    bottom = np.clip((_fy / FH - 0.05) / 0.7, 0, 1) ** 0.9           # 下ほど強い
    side = np.clip(np.abs(_fx / FW - 0.5) * 2 - 0.55, 0, 1) * 1.6   # 左右のふちも燃える
    ring = np.exp(-(((_fx - FW / 2) / (FW * 0.55)) ** 2 + ((_fy - cy * FH / H) / (FH * 0.22)) ** 2))  # 惨敗のまわり
    mask = np.clip(bottom * 0.85 + ring * 0.8 + side, 0, 1.0) * power
    thr = 1 - 0.8 * mask
    v = np.clip((n - thr) / 0.32, 0, 1) ** 1.3
    col = fire_colors(v)
    rgba = np.dstack([col, np.clip(v * 420, 0, 255)]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA').resize((W, H), Image.BICUBIC)

def _fit(i, mw=W - 60):
    if i.width > mw:
        r = mw / i.width
        i = i.resize((int(i.width * r), int(i.height * r)), Image.LANCZOS)
    return i
CV1 = line_img([('せどり', 'W')]); CV1 = CV1.resize((int(CV1.width * 0.96), int(CV1.height * 0.96)), Image.LANCZOS)
CV2 = _fit(line_img([('パートに', 'Z')])); CV2 = CV2.resize((int(CV2.width * 0.94), int(CV2.height * 0.94)), Image.LANCZOS)
def _sanpai():   # 惨敗：カクカクの字。1文字ずつ離して、線を細めにして字がつぶれないように
    cs = [text_img(c, F_TK, 420, NUMRED, stroke=14, sc=BROWN, bold=2) for c in '惨敗']
    gap = 30
    im = Image.new('RGBA', (sum(c.width for c in cs) + gap, max(c.height for c in cs)), (0, 0, 0, 0))
    x = 0
    for c in cs:
        im.alpha_composite(c, (x, 0)); x += c.width + gap
    sh = 0.08
    im = im.transform((im.width + int(im.height * sh), im.height), Image.AFFINE, (1, sh, -im.height * sh, 0, 1, 0), resample=Image.BICUBIC)
    im = im.rotate(2, expand=True, resample=Image.BICUBIC)
    return im.resize((900, int(im.height * 900 / im.width)), Image.LANCZOS)
CV3 = _sanpai()
_p = Image.new('RGBA', (CV3.width + 160, CV3.height + 160), (0, 0, 0, 0)); _p.alpha_composite(CV3, (80, 80)); CV3 = _p  # 光がはみ出せるよう余白
_a3 = CV3.getchannel('A').point(lambda v: 255 if v > 40 else 0)
_rim = Image.new('RGBA', CV3.size, (255, 250, 235, 255)); _rim.putalpha(_a3.filter(ImageFilter.MaxFilter(17)))
_glw = Image.new('RGBA', CV3.size, (20, 5, 0, 255)); _glw.putalpha(_a3.filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(30)))
CV3F = Image.new('RGBA', CV3.size, (0, 0, 0, 0)); CV3F.alpha_composite(_glw); CV3F.alpha_composite(_glw); CV3F.alpha_composite(_rim); CV3F.alpha_composite(CV3)
_hh = CV1.height + CV2.height + CV3.height - 120
CY1 = (H - _hh) // 2; CY2 = CY1 + CV1.height + 20; CY3 = CY2 + CV2.height + 20 - 80
_sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(_sh).rounded_rectangle((40, CY1 - 40, W - 40, CY3 + CV3F.height - 60), radius=200, fill=(25, 8, 0, 175))
TEXT_SHADE = _sh.filter(ImageFilter.GaussianBlur(60))
CV_T = (0.05, 0.42, 0.8)   # せどり、→ パートに → 惨敗　それぞれ炎がバカーン
CV_LV = (0.55, 0.7, 0.9)    # 炎の強さ（だんだん大きく）
CV_C = (CY1 + CV1.height // 2, CY2 + CV2.height // 2, CY3 + CV3.height // 2)
_rr = np.random.default_rng(21)
RAYS = [(_rr.uniform(0, 2 * math.pi), _rr.uniform(0.5, 1.0), _rr.uniform(0.004, 0.012)) for _ in range(90)]


def fire_colors(v):
    idx = np.clip(v, 0, 1) * (len(FIRE_STOPS) - 1)
    i0 = np.floor(idx).astype(int); i1 = np.minimum(i0 + 1, len(FIRE_STOPS) - 1); fr = (idx - i0)[..., None]
    return FIRE_STOPS[i0] * (1 - fr) + FIRE_STOPS[i1] * fr


# 放射状の炎のもよう（角度方向に細かく、半径方向に長い＝真ん中から外へ伸びる炎の筋）
def _polar_noise(na=720, nr=512, seed=9):
    g = np.random.default_rng(seed)
    wn = g.standard_normal((na, nr))
    fa = np.fft.fftfreq(na)[:, None]; fr = np.fft.fftfreq(nr)[None, :]
    filt = np.exp(-(fa / 0.10) ** 2 - (fr / 0.006) ** 2) + 0.35 * np.exp(-(fa / 0.25) ** 2 - (fr / 0.02) ** 2)
    x = np.real(np.fft.ifft2(np.fft.fft2(wn) * filt))
    x = (x - x.mean()) / x.std()
    return np.clip(0.5 + x * 0.22, 0, 1).astype(np.float32)
PNOISE = _polar_noise()
_rr2 = np.random.default_rng(31)
SPARK = [(_rr2.uniform(0, 2 * math.pi), _rr2.uniform(0.3, 1.0)) for _ in range(160)]


# ---- CapCutの炎みたいな爆発：①真ん中から炎の輪（ドーナツ）がバッと広がる ②画面いっぱいの炎 ③すけながら消える ----
BW, BH = 540, 960
_by, _bx = np.mgrid[0:BH, 0:BW].astype(np.float32)


def _noise(h, w, cells_h, cells_w, seed):
    g = np.random.default_rng(seed)
    a = g.random((max(2, cells_h), max(2, cells_w))).astype(np.float32)
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255


def _wispy(w=360, h=640 * 3):
    """ゆらゆらした炎のもよう（ゆがませたノイズ）"""
    n = 0.5 * _noise(h, w, h // 70, w // 40, 1) + 0.3 * _noise(h, w, h // 28, w // 16, 2) + 0.2 * _noise(h, w, h // 10, w // 6, 3)
    wx = _noise(h, w, h // 120, w // 60, 4) - 0.5
    wy = _noise(h, w, h // 120, w // 60, 5) - 0.5
    yy, xx = np.mgrid[0:h, 0:w]
    yi = np.clip(yy + (wy * 160).astype(int), 0, h - 1)
    xi = np.clip(xx + (wx * 90).astype(int), 0, w - 1)
    n = n[yi, xi]
    return np.clip((n - 0.3) / 0.45, 0, 1).astype(np.float32)
WISPY = _wispy()


def fire_screen(t, power):
    """画面いっぱいの炎（色の重ね方は「スクリーン」＝下の字がすけて見える）。0〜1の色の配列を返す"""
    h = WISPY.shape[0] // 3
    off = int((h * 2) - (t * 520) % (h * 2))
    n = WISPY[off:off + h]
    v = np.clip(n * (0.6 + 0.8 * power) - (1 - power) * 0.7, 0, 1)
    col = fire_colors(np.clip(v * 0.9, 0, 0.92)) / 255 * np.clip(v * 1.6, 0, 1)[..., None]
    return np.asarray(Image.fromarray((col * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255


def screen_blend(im, f):
    base = np.asarray(im.convert('RGB'), np.float32) / 255
    out = 1 - (1 - base) * (1 - f)
    return Image.fromarray((out * 255).astype(np.uint8)).convert('RGBA')


def blast(im, cx, cy, k, big, t):
    """①炎の輪（ドーナツ）：真ん中に小さな暗い穴、まわりは明るい黄色〜オレンジ、外へ一気に広がる"""
    if k < 0 or k > 0.38:
        return im
    sx, sy = BW / W, BH / H
    dx, dy = (_bx - cx * sx) / sx, (_by - cy * sy) / sy
    r = np.sqrt(dx * dx + dy * dy)
    ang = (np.arctan2(dy, dx) + math.pi) / (2 * math.pi)
    na, nr = PNOISE.shape
    n = PNOISE[(ang * na).astype(int) % na, ((r * 0.6 - k * 1500) % nr).astype(int)]
    R = (2100 if big else 1700) * min(1.0, (k / 0.22)) ** 0.7 + 80
    edge = R * (1 + 0.18 * (n - 0.5))                        # ふちがギザギザに燃える
    inside = 1 / (1 + np.exp((r - edge) / 30))
    hole = np.clip((r - (45 + 120 * k)) / 90, 0, 1)            # 真ん中の小さい穴
    bright = 0.55 + 0.45 * np.clip(1 - r / (R + 1), 0, 1)       # 真ん中ほど明るい黄色
    fade = 1.0 if k < 0.2 else max(0.0, 1 - (k - 0.2) / 0.18)
    v = np.clip((0.35 + 0.75 * n) * inside * hole * bright * 1.35, 0, 1) * fade
    col = fire_colors(np.clip(v, 0, 0.97)) / 255 * np.clip(v * 1.5, 0, 1)[..., None]
    f = np.asarray(Image.fromarray((col * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    return screen_blend(im, f)


def cover_frame(t):
    im = background(t)
    shake = 0
    pw = 0.0   # ②画面いっぱいの炎：輪が広がりきったら燃えて、③すけながら消えていく
    for n, (st, lv) in enumerate(zip(CV_T, CV_LV)):
        k = t - st
        if k >= 0.12:
            pw = max(pw, lv * min(1.0, (k - 0.12) / 0.1) * math.exp(-max(0.0, k - 0.25) / (0.35 if n < 2 else 0.6)))
    if pw > 0.02:
        im = screen_blend(im, fire_screen(t, pw))
    for n, st in enumerate(CV_T):
        im = blast(im, W // 2, CV_C[n], t - st, n == 2, t)
    if t >= CV_T[0]:   # 字のうしろを暗くして、炎の上でも読みやすく
        im.alpha_composite(TEXT_SHADE)
    imgs = (CV1, CV2, CV3F)
    ys = (CY1, CY2, CY3)
    for n, (img, st, y0) in enumerate(zip(imgs, CV_T, ys)):
        a = t - st
        if a < 0:
            continue
        if a < 0.08:
            sc = (2.0 if n < 2 else 2.6) - (1.0 if n < 2 else 1.75) * a / 0.08
        else:
            sc = 1.0 + 0.15 * math.cos((a - 0.08) * 34) * math.exp(-(a - 0.08) * 8)
        l2 = img.resize((int(img.width * sc), int(img.height * sc)), Image.LANCZOS)
        im.alpha_composite(l2, ((W - l2.width) // 2, y0 + (img.height - l2.height) // 2))
        if n == 1:
            sparkle(im, (W - img.width) // 2, y0, img.width, img.height, t)
    for n, st in enumerate(CV_T):   # 爆発の最初の一瞬は字の上にもボワッとかぶせる
        k = t - st
        if 0 <= k < 0.07:   # 輪が字の上もバッと通りすぎる
            im = blast(im, W // 2, CV_C[n], k, n == 2, t)
        if 0 <= k < 0.15:
            fl = Image.new('RGBA', (W, H), (255, 240, 200, int((110 if n < 2 else 170) * (1 - k / 0.15))))
            im.alpha_composite(fl)
        if 0 <= k < 0.4:
            shake = int((20 if n < 2 else 36) * math.sin(k * 80) * (0.4 - k) / 0.4)
    if shake:
        im = im.transform(im.size, Image.AFFINE, (1, 0, 0, 0, 1, shake))
    return im.convert('RGB')


def make_sfx(path, total, times, sr=44100):
    """真ん中からババーンの音（自分で作った音。人の音源は使わない）
    ヒュッ（ためる）→ バ・バーン（2回たたく＋低いドーン）→ ゴォォ（炎）＋響き"""
    n = int(total * sr)
    out = np.zeros(n, np.float32)
    g = np.random.default_rng(3)
    def lp(x, k):
        return np.convolve(x, np.ones(k) / k, 'same')
    def bp(x, k1, k2):
        return lp(x, k1) - lp(x, k2)
    def hit(L, big):
        tt = np.arange(L) / sr
        nz = g.standard_normal(L).astype(np.float32)
        punch = bp(nz, 6, 60) * np.exp(-tt / 0.06) * 3.0                 # バンッ（中音の破裂）
        sub = np.sin(2 * np.pi * (120 * tt - 70 * tt ** 2)) * np.exp(-tt / (0.5 if big else 0.18)) * (2.0 if big else 0.9)  # ドーン
        crack = nz * np.exp(-tt / 0.015) * 1.0
        return punch + sub + crack
    for i, t0 in enumerate(times):
        L = int(2.2 * sr)
        tt = np.arange(L) / sr
        x = np.zeros(L + int(0.25 * sr), np.float32)
        o = int(0.25 * sr)                       # ここが爆発の瞬間
        riser = lp(g.standard_normal(o).astype(np.float32), 5) * np.linspace(0, 1, o) ** 3 * 0.9   # ヒュッ
        x[:o] += riser
        h1 = int(0.07 * sr)                      # バ（1回目）
        x[o - h1:o - h1 + int(0.3 * sr)] += hit(int(0.3 * sr), False)
        x[o:o + L] += hit(L, True)                # バーン（2回目・大きい）
        roar = lp(g.standard_normal(L).astype(np.float32), 30) * np.exp(-tt / 0.8) * 5.0   # ゴォォ
        x[o:o + L] += roar
        # 響き（広いところで鳴ったように）
        ir = g.standard_normal(int(0.6 * sr)).astype(np.float32) * np.exp(-np.arange(int(0.6 * sr)) / sr / 0.18) * 0.02
        x = x + np.convolve(x, ir)[:len(x)]
        x *= (0.8 if i < len(times) - 1 else 1.0)
        a = int(t0 * sr) - o
        s0 = max(0, -a); a = max(0, a)
        e = min(n, a + len(x) - s0)
        out[a:e] += x[s0:s0 + e - a]
    out = np.tanh(out / (np.abs(out).max() + 1e-6) * 2.5)
    out = out / (np.abs(out).max() + 1e-6) * 0.98
    import wave
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((out * 32767).astype(np.int16).tobytes())


def frame(t):
    if COVER and t < H1:
        return cover_frame(t)
    im = background(t)
    shake = 0
    if t >= T_END:
        k = t - T_END
        sc = 1 + 0.6 * max(0, 1 - k / 0.25) ** 2
        b2 = END_BAND.resize((int(END_BAND.width * sc), int(END_BAND.height * sc)), Image.LANCZOS)
        im.alpha_composite(b2, ((W - b2.width) // 2, 900 - b2.height // 2))
        return im.convert('RGB')
    cur = [x for x in PRE if x[0] <= t][-1]
    k = t - cur[0]
    if cur[1] in ('kick', 'kick2'):  # 決めゼリフだけを特大でパーン＋ドンッ＋ブルブル
        ki, ky = cur[2], cur[3]
        if cur[1] == 'kick2':
            sc = 1.0 + 0.12 * max(0, 1 - k / 0.15)   # 続きの字がくっついて、ドンッ
        elif k < 0.08:
            sc = 0.3 + 0.95 * (k / 0.08)          # 真ん中からボーンと飛び出して
        else:
            sc = 1.0 + 0.08 * max(0.0, 1 - (k - 0.08) / 0.12)  # すっと止まる（揺らさない）
        k2 = ki.resize((max(1, int(ki.width * sc)), max(1, int(ki.height * sc))), Image.LANCZOS)
        bx = by = 0   # 揺らさない（目が疲れるので）
        im.alpha_composite(k2, ((W - k2.width) // 2 + bx, ky + (ki.height - k2.height) // 2 + by))
        if cur[1] == 'kick' and 0.06 <= k < 0.24:  # 白く光る
            fl = Image.new('RGBA', (W, H), (255, 245, 220, int(150 * (1 - (k - 0.06) / 0.18))))
            im.alpha_composite(fl)
        pass  # 画面のゆれもなし
    else:
        for (li, b, sp), y in zip(cur[2], cur[3]):
            a = k - b
            if a < 0:
                continue
            boom = sp[1]
            sc = 1 + (1.4 if boom else 0.5) * max(0, 1 - a / (0.15 if boom else 0.2)) ** 2  # ボーン（絶対・ええは強め）
            l2 = li.resize((int(li.width * sc), int(li.height * sc)), Image.LANCZOS)
            im.alpha_composite(l2, ((W - l2.width) // 2, y + (li.height - l2.height) // 2))
            if boom and 0.15 <= a < 0.4:
                shake = int(22 * math.sin(a * 80) * (0.4 - a) / 0.25)
            if sp[0]:  # キラキラ
                sparkle(im, (W - li.width) // 2, y, li.width, li.height, t)
    if shake:
        im = im.transform(im.size, Image.AFFINE, (1, 0, 0, 0, 1, shake))
    return im.convert('RGB')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'board':
        ends = [x[0] for x in PRE[1:]] + [T_END]
        times = [e - 0.1 for e in ends] + [T_END + 0.6]
        labels = [f'{i + 1}. {PRE[i][0]:.1f}秒〜' for i in range(len(PRE))] + [f'{len(PRE) + 1}. 最後']
        tw, th = 324, 576
        cols = 5
        rws = math.ceil(len(times) / cols)
        bd = Image.new('RGB', (cols * (tw + 20) + 20, rws * (th + 80) + 20), (255, 255, 255))
        dd = ImageDraw.Draw(bd)
        lf = ImageFont.truetype(F_B, 30)
        for i, (t, lb) in enumerate(zip(times, labels)):
            x, y0 = 20 + (i % cols) * (tw + 20), (i // cols) * (th + 80)
            bd.paste(frame(t).resize((tw, th), Image.LANCZOS), (x, y0 + 60))
            dd.text((x, y0 + 14), lb, font=lf, fill=(60, 60, 60))
        bd.save(BOARD); print(BOARD)
    else:
        n = int(TOTAL * FPS)
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest',
                              '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '26', '-preset', 'slow', '-c:a', 'aac', OUT], stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait(); print(OUT)
        if SONG:
            import tempfile, os
            sfx = os.path.join(tempfile.gettempdir(), 'honmayade_sfx.wav')
            make_sfx(sfx, TOTAL, CV_T if COVER else [])
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT, '-ss', str(SONG_SS), '-t', str(TOTAL), '-i', SONG, '-i', sfx,
                            '-filter_complex', f'[1:a]volume=\'if(lt(t,2.6),1.6,if(lt(t,3.4),1.6-0.6*(t-2.6)/0.8,1))\':eval=frame,afade=t=out:st={TOTAL - 0.8}:d=0.8[s];[2:a]volume=1.1[x];[s][x]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]',
                            '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT_M], check=True)
            print(OUT_M)
        # 曲なし版にも爆発の音だけ入れる
        import tempfile, os
        sfx = os.path.join(tempfile.gettempdir(), 'honmayade_sfx.wav')
        make_sfx(sfx, TOTAL, CV_T if COVER else [])
        tmp = OUT[:-4] + '_tmp.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT, '-i', sfx, '-filter_complex', '[1:a]volume=2.2,alimiter=limit=0.95[a]',
                        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(TOTAL), tmp], check=True)
        os.replace(tmp, OUT); print(OUT, '（爆発音入り）')
