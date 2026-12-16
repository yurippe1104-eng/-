# 嘘くさいリール（曲：嘘クセぇんだよ / 溝口UG を YouTube の 1:00.4 から入れる）
# 使い方: python3 嘘くさい_make_reel.py board | video
import sys, math, os, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../../..')
D = ROOT + '/company/data/嘘くさいリール/'
FONT = ROOT + '/company/字体帳/fonts/NotoSansJP-Black_ja.ttf'
FONTB = ROOT + '/company/字体帳/fonts/NotoSansJP-Bold_ja.ttf'
OUT = ROOT + '/company/videos/嘘くさい_ブラック版.mp4'
BRUSH = ROOT + '/company/字体帳/fonts/ReggaeOne-Regular.ttf'  # カクカクした字（社長の希望・白で）
W, H, FPS = 1080, 1920, 30
RED, DPINK, PINK, TXT, WHITE = (225, 20, 50), (235, 70, 130), (255, 140, 180), (95, 60, 75), (255, 255, 255)
TOP, BOTTOM = 300, 1600          # 文字と絵はこの間（端に置かない）
GAP = 30

def F(sz, bold=False): return ImageFont.truetype(FONTB if bold else FONT, sz)

def rich(parts, stroke=10):
    """parts=[(文字,大きさ,色)] を1行に。下の線をそろえる。余白なしで切り取る"""
    fonts = [F(s) for _, s, _ in parts]
    asc = max(f.getmetrics()[0] for f in fonts)
    wid = sum(f.getlength(t) for (t, _, _), f in zip(parts, fonts)) + stroke * 2
    im = Image.new('RGBA', (int(wid) + 20, asc + 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = stroke + 10
    for (t, s, c), f in zip(parts, fonts):
        d.text((x, asc + stroke), t, font=f, fill=c, anchor='ls', stroke_width=stroke, stroke_fill=WHITE)
        x += f.getlength(t)
    return im.crop(im.getbbox())

def L(t, s=84, c=TXT): return rich([(t, s, c)])

def polka(c_top=(255, 244, 248), c_bot=(255, 214, 228)):
    g = np.linspace(0, 1, H)[:, None]
    arr = np.array(c_top) * (1 - g) + np.array(c_bot) * g
    im = Image.fromarray(np.repeat(arr[:, None, :], W, 1).astype(np.uint8).reshape(H, W, 3))
    d = ImageDraw.Draw(im)
    for row, y in enumerate(range(-40, H + 80, 110)):
        for x in range(-40 + (55 if row % 2 else 0), W + 80, 110):
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=WHITE)
    return im.convert('RGBA')
BG = polka()

def framed(img, maxw, maxh, border=14):
    img = img.convert('RGB'); r = min(maxw / img.width, maxh / img.height)
    img = img.resize((int(img.width * r), int(img.height * r)), Image.LANCZOS)
    out = Image.new('RGBA', (img.width + border * 2, img.height + border * 2), WHITE + (255,))
    out.paste(img, (border, border))
    m = Image.new('L', out.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, out.width - 1, out.height - 1), 36, fill=255)
    out.putalpha(m); return out

def vivid(img, k=1.25):
    from PIL import ImageEnhance
    return ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(k)).enhance(1.05)

def blur_box(img, box, r=18):
    img = img.copy(); reg = img.crop(box).filter(ImageFilter.GaussianBlur(r)); img.paste(reg, box[:2]); return img

# ---- 素材 ----
kitty_shop = blur_box(vivid(Image.open(D + 'キティ_仕入れ.jpg')), (465, 650, 610, 775), 14).crop((200, 240, 1060, 900))  # 値札（お店の文字）をぼかす
kitty_sold = vivid(Image.open(D + 'キティ_売れた.jpg')).crop((96, 15, 977, 760))
pika_sold = vivid(Image.open(D + 'ピカチュウ_売れた.jpg')).crop((88, 10, 893, 710))
pika_shop = vivid(Image.open(D + 'ピカチュウ_仕入れ.jpg')).crop((0, 0, 1170, 1050))
# 売れた画面は、下の検索ボタン・枚数表示が入らないように切り取る
kitty_face = vivid(Image.open(D + 'キティ_売れた.jpg')).crop((150, 20, 760, 880))
pika_face = vivid(Image.open(D + 'ピカチュウ_売れた.jpg')).crop((150, 20, 860, 790))

# ---- 動き ----
def ease_back(p):
    p = min(max(p, 0), 1); c = 1.9; return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2
def ease_out(p): p = min(max(p, 0), 1); return 1 - (1 - p) ** 3

def place(cv, im, cx, y, t, t0, style='drop', zoom=1.0):
    """im の上端を y に、中心を cx に。t0 から登場"""
    if t < t0: return
    p = (t - t0)
    sc, dy, a = zoom, 0, 1.0
    if style == 'drop':          # 上から落ちてポヨン
        dy = -(1 - ease_back(p / 0.30)) * 260; a = min(1, p / 0.08)
    elif style == 'bon':         # ボーン（大きく出てドンッ）
        k = p / 0.18
        sc = zoom * (1.0 + 0.6 * (1 - ease_out(k))) if k < 1 else zoom * (1 + 0.04 * math.sin((p - 0.18) * 40) * math.exp(-(p - 0.18) * 14))
    elif style == 'flip':        # パタッと縦にめくれる
        k = ease_out(p / 0.22); sc = zoom
        if k < 1:
            im = im.resize((im.width, max(1, int(im.height * k))))
    if sc != 1.0:
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
        y = y - (im.height - im.height / sc) / 2
    if a < 1:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    cv.alpha_composite(im, (int(cx - im.width / 2), int(y + dy)))

def stack_heights(items): return sum(i.height for i in items) + GAP * (len(items) - 1)

def photo_area(top_items, bottom_items):
    y0 = TOP + (stack_heights(top_items) + GAP * 2 if top_items else 0)
    y1 = BOTTOM - (stack_heights(bottom_items) + GAP * 2 if bottom_items else 0)
    return y0, y1

def slow_zoom(img, p, z0, z1, cx=0.5, cy=0.5):
    z = z0 + (z1 - z0) * ease_out(p)
    w, h = img.width / z, img.height / z
    x = (img.width - w) * cx; y = (img.height - h) * cy
    return img.crop((int(x), int(y), int(x + w), int(y + h)))

CONF = [(random.Random(i).uniform(80, W - 80), random.Random(i + 99).uniform(-300, 0), random.Random(i + 7).choice([RED, PINK, (255, 200, 40), (90, 190, 255), (120, 210, 120)]), random.Random(i + 3).uniform(500, 900)) for i in range(60)]
def confetti(cv, p):
    if p > 1.6: return
    d = ImageDraw.Draw(cv)
    for i, (x, y, c, v) in enumerate(CONF):
        yy = y + v * p; xx = x + 40 * math.sin(p * 6 + i)
        if TOP - 100 < yy < BOTTOM + 100:
            d.rectangle((xx, yy, xx + 18, yy + 10), fill=c)

def flash(cv, p, dur=0.12):
    if 0 <= p < dur:
        cv.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(200 * (1 - p / dur)))))



# ---- 売れた画面（全体）：金額まで見せる。商品名は「キティ」「ピカチュウ」以外をぼかす ----
def soldfull(fn, crop, blurs, price_box):
    im = vivid(Image.open(D + fn), 1.1)
    for b in blurs: im = blur_box(im, b, 16)
    x0, y0 = crop[:2]
    return im.crop(crop), (price_box[0] - x0, price_box[1] - y0, price_box[2] - x0, price_box[3] - y0)
kitty_full, kitty_pb = soldfull('キティ_売れた.jpg', (30, 15, 1000, 1523),
    [(40, 1135, 469, 1210), (622, 1135, 1040, 1210), (40, 1208, 820, 1285)], (30, 1430, 400, 1523))
pika_full, pika_pb = soldfull('ピカチュウ_売れた.jpg', (30, 10, 910, 1393),
    [(36, 1035, 495, 1102), (730, 1035, 950, 1102), (36, 1100, 665, 1165)], (30, 1300, 360, 1393))

def sold_full_img(img, pb, maxw, maxh, t, t0, tz, info_y, info_x1):
    """売れた画面。t0 で金額を赤枠で囲みドクン、tz から「商品名〜金額」の部分へグッと寄る（横幅はそのまま）"""
    im = img.convert('RGB').copy()
    if t >= t0:
        d = ImageDraw.Draw(im); k = t - t0
        pad = 8 + (14 * math.sin(min(k, 0.4) / 0.4 * math.pi) if k < 0.4 else 0)
        d.rounded_rectangle((pb[0] - pad + 10, pb[1] - pad, pb[2] + pad, pb[3] + pad), 16, outline=RD, width=12)
    if t >= tz:
        k = ease_out((t - tz) / 0.35); y0 = info_y * k; x1 = im.width + (info_x1 - im.width) * k
        im = im.crop((0, int(y0), int(x1), im.height))
    return bframe(im, maxw, maxh)

# ================= ブラック版 =================
INK = (14, 13, 13)
def black_bg():
    rng = np.random.default_rng(3)
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
    base = 30 * np.clip(v, 0, 1)[..., None] + rng.normal(0, 4, (H, W, 1))
    arr = np.clip(np.concatenate([base + 2, base, base], 2), 0, 255).astype(np.uint8)
    return Image.fromarray(arr).convert('RGBA')
BG = black_bg()

def BF(sz): return ImageFont.truetype(BRUSH, sz)
def brush(parts, shadow=(70, 0, 8), sh=7, thick=0):
    """筆の字。parts=[(文字,大きさ,色)]。後ろに赤黒い影をずらして置く"""
    fonts = [BF(s) for _, s, _ in parts]
    asc = max(f.getmetrics()[0] for f in fonts)
    wid = sum(f.getlength(t) for (t, _, _), f in zip(parts, fonts))
    im = Image.new('RGBA', (int(wid) + 80, asc + 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for off, colfn in ((sh, lambda c: shadow), (0, lambda c: c)):
        x = 30
        for (t, s, c), f in zip(parts, fonts):
            if shadow is not None or off == 0:
                d.text((x + off, asc + 30 + off), t, font=f, fill=colfn(c), anchor='ls', stroke_width=thick, stroke_fill=colfn(c))
            x += f.getlength(t)
    im = im.crop(im.getbbox())
    if im.width > MAXW:
        im = im.resize((MAXW, int(im.height * MAXW / im.width)), Image.LANCZOS)
    return im
MAXW = 900

WH, RD, GR = (255, 255, 255), (232, 28, 40), (255, 255, 255)
def lyric(t, s=92): return brush([('「' + t + '」', s, GR)], shadow=None, thick=0)

def bframe(img, maxw, maxh, border=6):
    img = img.convert('RGB'); r = min(maxw / img.width, maxh / img.height)
    img = img.resize((int(img.width * r), int(img.height * r)), Image.LANCZOS)
    out = Image.new('RGBA', (img.width + border * 2, img.height + border * 2), WH + (255,))
    out.paste(img, (border, border)); return out

def shake(cv, p, amp=26, dur=0.3):
    if 0 <= p < dur:
        a = amp * (1 - p / dur); dx = int(a * math.sin(p * 90)); dy = int(a * math.cos(p * 70))
        out = BG.copy(); out.alpha_composite(cv, (0, 0)) if False else None
        moved = Image.new('RGBA', (W, H)); moved.paste(cv, (dx, dy)); out.alpha_composite(moved); return out
    return cv

def daan(cv, im, cx, y, t, t0):
    """ダーン：特大から一気に落ちてドン"""
    if t < t0: return
    p = t - t0; k = p / 0.13
    sc = 2.6 - 1.6 * ease_out(k) if k < 1 else 1.0
    a = min(1, p / 0.06)
    if sc != 1.0:
        im2 = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    else: im2 = im
    if a < 1:
        im2 = im2.copy(); im2.putalpha(im2.getchannel('A').point(lambda v: int(v * a)))
    cv.alpha_composite(im2, (int(cx - im2.width / 2), int(y + im.height / 2 - im2.height / 2)))

def flash_red(cv, p, dur=0.14):
    if 0 <= p < dur:
        cv.alpha_composite(Image.new('RGBA', (W, H), (255, 240, 240, int(170 * (1 - p / dur)))))

B = 0.4645
T1, T2, T3, T4, T5, T6, T7, END = 0.0, 1.89, 3.60, 5.51, 10.40, 14.57, 16.43, 19.21
L4b, L4c = 6.64, 8.44          # 「包んだところで」「中身がねぇなら」
TOTAL = END + 8 * B + 1.45   # 約24.4秒（3本目の録画で曲が1:25まである）

USO_BIG = [brush([('嘘くせぇ', 250, WH)], sh=10), brush([('んだよ', 250, WH)], sh=10)]
USO_MID = [brush([('嘘くせぇんだよ', 150, WH)], sh=8)]
h1 = brush([('自分の実売データ 見てたら…', 66, GR)], shadow=None, thick=0)
l2 = lyric('その夢も その涙も'); l4 = [lyric('綺麗な言葉で'), lyric('包んだところで'), lyric('中身がねぇなら')]
p2 = [brush([('330円', 180, RD), ('で', 90, WH)], sh=6), brush([('買ったキティが', 90, WH)], sh=5)]
p3 = brush([('5,980円', 180, RD), ('で売れた', 90, WH)], sh=6)
p4 = [brush([('1,430円', 180, RD), ('の', 90, WH)], sh=6), brush([('ピカチュウが', 90, WH)], sh=5)]
p5 = brush([('8,700円', 180, RD), ('で売れた', 90, WH)], sh=6)
t5 = brush([('…わたしが一番信じてない', 80, GR)], shadow=None, thick=0)
s6a = brush([('でも、全部', 110, WH)]); s6b = brush([('本当に', 130, WH), ('売れた', 160, RD), ('のよ', 130, WH)], sh=8)
s7a = brush([('嘘みたいでしょ？', 140, WH)], sh=8); s7b = brush([('わたしも最初は', 96, GR)], shadow=None, thick=0); s7c = brush([('そう思ってた', 96, GR)], shadow=None, thick=0)

def ribbon_b(lines=None, heart=False):  # ハートは入れない（社長 2026-12-16）
    im = Image.new('RGBA', (980, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((30, 30, 950, 370), fill=(170, 10, 25))
    rng = random.Random(5)
    for x in range(30, 951, 6):   # 筆でぬったような端
        d.rectangle((x, 30 - rng.randint(0, 18), x + 6, 30), fill=(170, 10, 25)); d.rectangle((x, 370, x + 6, 370 + rng.randint(0, 18)), fill=(170, 10, 25))
    y = 62
    lines = lines or END_LINES
    for t, sz in lines:
        d.text((490, y), t, font=BF(sz), fill=WH, anchor='mt', stroke_width=1, stroke_fill=WH); y += sz + 36
    if not heart: return im
    lt, ls = lines[-1]; hx = 490 + BF(ls).getlength(lt) / 2 + 16; hy = y - ls - 36 + 26; r = 15
    d.ellipse((hx, hy, hx + 2 * r, hy + 2 * r), fill=WH); d.ellipse((hx + 2 * r - 4, hy, hx + 4 * r - 4, hy + 2 * r), fill=WH)
    d.polygon([(hx + 1, hy + r + 6), (hx + 4 * r - 5, hy + r + 6), (hx + 2 * r - 2, hy + 3.4 * r)], fill=WH)
    return im
END_OPTS = {
    'A': [('フォローすると', 62), ('嘘くさいけど本当に', 66), ('売れるものがわかるよ', 70)],
    'B': [('嘘くさいと思った人ほど', 64), ('フォローして', 64), ('確かめてね', 76)],
    'C': [('フォローすると', 62), ('まだまだ出てくるよ', 66), ('嘘くさい実売', 80)],
}
END_LINES = END_OPTS[os.environ.get('END', 'C')]  # C案に決定（社長 2026-12-16）
RIB = ribbon_b()
def button_b():
    im = Image.new('RGBA', (700, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 20, 690, 180), 30, fill=(110, 0, 10)); d.rounded_rectangle((10, 6, 690, 166), 30, fill=RD)
    d.text((350, 86), '今すぐフォロー！', font=BF(84), fill=WH, anchor='mm', stroke_width=1, stroke_fill=WH); return im
BTN = button_b()

def sold_scene(cv, t, t0, price, extra=None, extra_t=None):
    y0 = TOP
    for i, u in enumerate(USO_MID):
        daan(cv, u, W / 2, y0, t, t0 + i * 0.12); y0 += u.height + GAP
    y0 += GAP
    bot = [price] + ([extra] if extra is not None else [])
    y1 = BOTTOM - stack_heights(bot) - GAP * 2
    return y0, y1


# ---- 曲のMVを右上に小さく（「♪この曲で」）。曲と同じ時間で動く ----
PIP_SRC = ROOT + '/company/data/嘘くさいリール/曲_画面録画_0054-0125.mp4'
PIP_START = 12.565      # 録画の中の「腹」の位置
PIP_DIR = '/tmp/claude-0/s/060083454882/scratchpad/uso3/pip'
def ensure_pip():
    if not os.path.isdir(PIP_DIR) or len(os.listdir(PIP_DIR)) < 700:
        os.makedirs(PIP_DIR, exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(PIP_START), '-t', '25', '-i', PIP_SRC,
                        '-vf', 'fps=30,crop=592:333:0:72,scale=360:202', '-q:v', '3', PIP_DIR + '/%04d.jpg'], check=True)
PIP_LABEL = None
def draw_pip(cv, t):
    global PIP_LABEL
    ensure_pip()
    i = min(int(t * 30) + 1, len(os.listdir(PIP_DIR)))
    im = Image.open(f'{PIP_DIR}/{i:04d}.jpg').convert('RGB')
    fr = Image.new('RGBA', (im.width + 8, im.height + 8), WH + (255,)); fr.paste(im, (4, 4))
    x = W - 70 - fr.width; y = 80
    cv.alpha_composite(fr, (x, y))
    if PIP_LABEL is None:
        PIP_LABEL = brush([('♪この曲で', 52, WH)], shadow=None)
    cv.alpha_composite(PIP_LABEL, (x - PIP_LABEL.width - 20, y + fr.height // 2 - PIP_LABEL.height // 2))

LEAD = 1.45   # 「腹くくってんだよ」の「腹」（YouTube 0:59.0）から曲を入れる。そこから「嘘くせぇんだよ」まで
l0 = [brush([('自分の実売データ', 120, WH)], sh=6), brush([('見てたら…', 120, WH)], sh=6)]  # 歌詞「腹くくってんだよ」は出さない（社長）
def frame(t):
    cv = frame_core(t).convert('RGBA'); draw_pip(cv, t); return cv.convert('RGB')

def frame_core(t):
    if t >= LEAD: return frame_main(t - LEAD)
    cv = BG.copy()       # 腹くくってんだよ：文字と商品を先に見せておき、嘘くせぇんだよでダーン
    y = TOP + h1.height + GAP * 2
    hb = sum(u.height for u in USO_BIG) + GAP
    hl = l0[0].height + GAP + l0[1].height; yy = y + (hb - hl) / 2
    for q in l0: place(cv, q, W / 2, yy, t, 0.0, 'none'); yy += q.height + GAP
    y += hb + GAP
    hh = min(BOTTOM - y, 520); a = bframe(kitty_sold, 430, hh); b = bframe(pika_sold, 430, hh)
    place(cv, a, W / 2 - 225, y + (BOTTOM - y - a.height) / 2, t, 0.0, 'none')
    place(cv, b, W / 2 + 225, y + (BOTTOM - y - b.height) / 2, t, 0.0, 'none')
    return cv.convert('RGB')

def frame_main(t):
    cv = BG.copy(); shk = None
    if t < T2:      # 嘘くせぇんだよ①
        y = TOP; place(cv, h1, W / 2, y, t, 0.0, 'none'); y += h1.height + GAP * 2
        for i, u in enumerate(USO_BIG):
            daan(cv, u, W / 2, y, t, 0.0 + i * 0.12); y += u.height + GAP
        y += GAP; hh = min(BOTTOM - y, 520); a = bframe(kitty_sold, 430, hh); b = bframe(pika_sold, 430, hh)
        place(cv, a, W / 2 - 225, y + (BOTTOM - y - a.height) / 2, t, 0.0, 'none')
        place(cv, b, W / 2 + 225, y + (BOTTOM - y - b.height) / 2, t, 0.0, 'none')
        shk = t
    elif t < T3:    # その夢も その涙も ＋ キティ仕入れ
        p = t - T2; y = TOP
        place(cv, l2, W / 2, y, t, T2, 'flip'); y += l2.height + GAP * 2
        for i, q in enumerate(p2): place(cv, q, W / 2, y, t, T2 + 0.1 + i * 0.08, 'drop'); y += q.height + GAP
        y += GAP
        img = bframe(slow_zoom(kitty_shop, p / (T3 - T2), 1.0, 1.3, 0.52, 0.45), 940, BOTTOM - y)
        place(cv, img, W / 2, y + (BOTTOM - y - img.height) / 2, t, T2, 'bon')
    elif t < T4:    # 嘘くせぇんだよ② ＋ キティ売れた
        p = t - T3; y0 = TOP + USO_MID[0].height + GAP * 2; daan(cv, USO_MID[0], W / 2, TOP, t, T3)
        img = sold_full_img(kitty_full, kitty_pb, 940, BOTTOM - y0, t, T3 + 1 * B, T3 + 2 * B, 1095, 640)
        place(cv, img, W / 2, y0 + (BOTTOM - y0 - img.height) / 2, t, T3 + 0.05, 'bon')
        flash_red(cv, p); shk = p
    elif t < L4c:   # 綺麗な言葉で／包んだところで ＋ ピカチュウ仕入れ
        p = t - T4; y = TOP
        li = 0 if t < L4b else 1; lt = [T4, L4b][li]
        place(cv, l4[li], W / 2, y, t, lt, 'flip'); y += max(x.height for x in l4) + GAP * 2
        for i, q in enumerate(p4): place(cv, q, W / 2, y, t, T4 + 0.1 + i * 0.08, 'drop'); y += q.height + GAP
        y += GAP
        img = bframe(slow_zoom(pika_shop, p / (L4c - T4), 1.0, 1.35, 0.47, 0.5), 940, BOTTOM - y)
        place(cv, img, W / 2, y + (BOTTOM - y - img.height) / 2, t, T4, 'bon')
    elif t < T6:    # 「中身がねぇなら」で売れた画面 → 嘘くせぇぇんだよ③でダーン
        p = t - T5; top_h = max(USO_MID[0].height, l4[2].height)
        if t < T5: place(cv, l4[2], W / 2, TOP + (top_h - l4[2].height) / 2, t, L4c, 'flip')
        else: daan(cv, USO_MID[0], W / 2, TOP + (top_h - USO_MID[0].height) / 2, t, T5)
        y0 = TOP + top_h + GAP * 2; y1 = BOTTOM - t5.height - GAP * 2
        img = sold_full_img(pika_full, pika_pb, 940, y1 - y0, t, T5 + 1 * B, T5 + 2 * B, 1005, 720)
        place(cv, img, W / 2, y0 + (y1 - y0 - img.height) / 2, t, L4c, 'bon')
        place(cv, t5, W / 2, BOTTOM - t5.height, t, T5 + 5 * B, 'flip')
        if t >= T5: flash_red(cv, p); shk = p
    elif t < T7:    # でも、全部 本当に売れたのよ
        y = TOP; place(cv, s6a, W / 2, y, t, T6, 'drop'); y += s6a.height + GAP
        daan(cv, s6b, W / 2, y, t, T6 + 2 * B); y += s6b.height + GAP * 2
        hh = BOTTOM - y
        a = sold_full_img(kitty_full, kitty_pb, 470, hh, t, T6, 999, 0, 0); b = sold_full_img(pika_full, pika_pb, 470, hh, t, T6, 999, 0, 0)
        place(cv, a, W / 2 - 245, y + (hh - a.height) / 2, t, T6, 'bon')
        place(cv, b, W / 2 + 245, y + (hh - b.height) / 2, t, T6 + 0.12, 'bon')
        if t >= T6 + 2 * B: shk = t - T6 - 2 * B
    elif t < END:   # 嘘みたいでしょ？ わたしも最初はそう思ってた
        hs = stack_heights([s7a, s7b, s7c]) + GAP * 2; y = (TOP + BOTTOM) / 2 - hs / 2
        place(cv, s7a, W / 2, y, t, T7, 'drop'); y += s7a.height + GAP * 3
        place(cv, s7b, W / 2, y, t, T7 + 2 * B, 'flip'); y += s7b.height + GAP
        place(cv, s7c, W / 2, y, t, T7 + 2 * B + 0.15, 'flip')
    else:           # フォロー
        p = t - END; y = 650
        place(cv, RIB, W / 2, y, t, END, 'drop')
        sc = 1 + 0.07 * max(0, math.sin(p * 2 * math.pi / (2 * B))) if p > 0.4 else 1
        place(cv, BTN, W / 2, y + RIB.height + 60, t, END + 0.25, 'bon', zoom=sc)
    if shk is not None and 0 <= shk < 0.3:
        a = 22 * (1 - shk / 0.3); dx = int(a * math.sin(shk * 90)); dy = int(a * math.cos(shk * 70))
        out = BG.copy(); out.alpha_composite(cv.crop((max(0, -dx), max(0, -dy), W - max(0, dx), H - max(0, dy))), (max(0, dx), max(0, dy))); cv = out
    return cv.convert('RGB')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'board'
    if mode == 'board':
        O = LEAD
        pts = [(0.7, '自分の実売データ見てたら 0秒〜'), (O + 1.6, '嘘くせぇんだよ1 1.5秒〜'), (O + 3.3, 'その夢も 3.3秒〜'), (O + 4.2, '嘘くせぇんだよ2 5.1秒〜'),
               (O + 5.4, '金額に寄る'), (O + 9.3, '中身がねぇなら 9.9秒〜'), (O + 10.7, '嘘くせぇんだよ3 11.9秒〜'), (O + 12.2, '金額に寄る'),
               (O + 14.2, '一番信じてない'), (O + 16.2, '本当に売れたのよ 16.0秒〜'), (O + 18.9, '最後の一言 17.9秒〜'), (O + 21.5, 'フォロー 20.7秒〜')]
        tw, th = 360, 640; cols = 5
        rows = (len(pts) + cols - 1) // cols
        bd = Image.new('RGB', (tw * cols + 20 * (cols + 1), (th + 70) * rows + 20), (250, 250, 250)); dd = ImageDraw.Draw(bd)
        for i, (t, lab) in enumerate(pts):
            x = 20 + (i % cols) * (tw + 20); y = 20 + (i // cols) * (th + 70)
            bd.paste(frame(t).resize((tw, th)), (x, y + 50)); dd.text((x, y + 5), lab, font=F(30, True), fill=(60, 60, 60))
        out = ROOT + '/company/videos/嘘くさい_ブラック版_絵コンテ.png'; os.makedirs(os.path.dirname(out), exist_ok=True); bd.save(out); print(out)
    else:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * FPS)):
            pr.stdin.write(frame(i / FPS).tobytes())
        pr.stdin.close(); pr.wait(); print(OUT)
