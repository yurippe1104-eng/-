import subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
U = '/root/.claude/uploads/9d075f31-d237-53b4-b8b2-c8963c2f70e1/'
import sys
VAR = sys.argv[1] if len(sys.argv) > 1 else 'A'
OUT = {'A': '/home/user/-/company/videos/ペコちゃんでシャインマスカット代稼いでみた.mp4',
       'B': '/home/user/-/company/videos/ちいかわわらしべ長者_第1話.mp4',
       'C': '/home/user/-/company/videos/交換シリーズ_おうちにちいかわない_版.mp4'}[VAR]
MARU = 'noto-700.ttf'
NAVY, BLUE, RED = (24, 40, 110), (40, 110, 230), (225, 20, 50)
PINK, DPINK, TXT = (255, 140, 180), (235, 70, 130), (95, 60, 75)

def heart(d, cx, cy, s, fill):
    r = s * 0.3
    d.ellipse((cx - 2 * r, cy - r * 1.4, cx, cy + r * 0.6), fill=fill)
    d.ellipse((cx, cy - r * 1.4, cx + 2 * r, cy + r * 0.6), fill=fill)
    d.polygon([(cx - 1.95 * r, cy - 0.1 * r), (cx + 1.95 * r, cy - 0.1 * r), (cx, cy + 2.1 * r)], fill=fill)

def sparkle(d, cx, cy, s, fill):
    d.polygon([(cx, cy - s), (cx + s * .25, cy - s * .25), (cx + s, cy), (cx + s * .25, cy + s * .25), (cx, cy + s), (cx - s * .25, cy + s * .25), (cx - s, cy), (cx - s * .25, cy - s * .25)], fill=fill)



def load(p):
    return Image.open(p).convert('RGB')


def fit_with_blur_bg(img):
    """縦長画面に収め、余白はぼかした同じ写真で埋める"""
    bg = img.copy()
    s = max(W / bg.width, H / bg.height)
    bg = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1))
    l, t = (bg.width - W) // 2, (bg.height - H) // 2
    bg = bg.crop((l, t, l + W, t + H)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new('RGB', (W, H), (0, 0, 0)), 0.25)
    s = min(W / img.width, H / img.height)
    fg = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    return bg


def rich_bubble(lines, size=60):
    fs = ImageFont.truetype('noto-700.ttf', size)
    fb = ImageFont.truetype('noto-900.ttf', int(size * 2.3))
    fm = ImageFont.truetype('noto-900.ttf', int(size * 1.3))
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    rows = []
    for ln in lines:
        parts = [(ln, 's')] if isinstance(ln, str) else ln
        segs_ = []
        for t, kd in parts:
            fo = fb if kd in ('b', 'p') else (fm if kd == 'm' else fs)
            bb = d0.textbbox((0, 0), t, font=fo, anchor='ls')
            segs_.append((t, kd, fo, bb))
        w = sum(b[2] - b[0] for *_, b in segs_) + 12 * (len(segs_) - 1)
        asc = max(-b[1] for *_, b in segs_); desc = max(b[3] for *_, b in segs_)
        rows.append((segs_, w, asc, desc))
    gap = int(size * 0.3)
    bw = min(W - 60, max(r[1] for r in rows) + 120)
    bh = sum(r[2] + r[3] for r in rows) + gap * (len(rows) - 1) + 90
    im = Image.new('RGBA', (bw + 30, bh + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 18, bw + 12, bh + 18), radius=46, fill=(0, 0, 0, 70))
    d.rounded_rectangle((6, 6, bw + 6, bh + 6), radius=56, fill=(255, 255, 255, 250), outline=PINK, width=9)
    y = 6 + 45
    for segs_, w, asc, desc in rows:
        x = 6 + (bw - w) / 2; y += asc
        for t, kd, fo, b in segs_:
            if kd == 'm':
                d.text((x - b[0], y), t, font=fo, fill=TXT, anchor='ls')
            elif kd == 'p':
                d.text((x - b[0], y), t, font=fo, fill=DPINK, anchor='ls', stroke_width=3, stroke_fill=(255, 255, 255))
            elif kd == 'b':
                d.text((x - b[0], y), t, font=fo, fill=RED, anchor='ls', stroke_width=3, stroke_fill=(255, 255, 255))
            else:
                d.text((x - b[0], y), t, font=fo, fill=TXT, anchor='ls')
            x += b[2] - b[0] + 12
        y += desc + gap
    return im

def bubble(lines, size=70, accent=None):
    """aiboのときと同じ、白い吹き出しのテロップ（accent の行は赤で大きく）"""
    f = ImageFont.truetype(MARU, size)
    fa = ImageFont.truetype(MARU, int(size * 1.35))
    fn = ImageFont.truetype('noto-900.ttf', int(size * 1.75))
    import re as _re
    fonts = [fn if _re.search(r'[0-9]', t) else (fa if i == accent else f) for i, t in enumerate(lines)]
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    sizes = [d0.textbbox((0, 0), t, font=fo) for t, fo in zip(lines, fonts)]
    tw = max(b[2] - b[0] for b in sizes)
    lh = [b[3] - b[1] for b in sizes]
    gap = int(size * 0.35)
    bw = min(W - 60, tw + 110)
    bh = sum(lh) + gap * (len(lines) - 1) + 90
    im = Image.new('RGBA', (bw + 30, bh + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 18, bw + 12, bh + 18), radius=46, fill=(0, 0, 0, 70))
    d.rounded_rectangle((6, 6, bw + 6, bh + 6), radius=56, fill=(255, 255, 255, 250),
                        outline=PINK, width=9)
    d.rounded_rectangle((20, 20, bw - 8, bh - 8), radius=44, outline=(255, 215, 230), width=3)
    y = 6 + 45
    for t, fo, b, h_ in zip(lines, fonts, sizes, lh):
        x = 6 + (bw - (b[2] - b[0])) // 2 - b[0]
        if fo is fn:
            d.text((x, y - b[1]), t, font=fo, fill=RED, stroke_width=3, stroke_fill=(255, 255, 255))
        else:
            d.text((x, y - b[1]), t, font=fo, fill=DPINK if fo is fa else TXT)
        y += h_ + gap
    sparkle(d, bw - 4, 22, 30, (255, 190, 0))
    sparkle(d, 30, bh - 4, 18, (255, 225, 120))
    return im


def endcard():
    im = Image.new('RGB', (W, H))
    g = np.linspace(0, 1, H)[:, None]
    arr = (np.array([70, 150, 255]) * (1 - g) + np.array([20, 70, 200]) * g)
    im = Image.fromarray(np.repeat(arr[:, None, :], W, 1).astype(np.uint8).reshape(H, W, 3))
    d = ImageDraw.Draw(im)
    for i in range(0, 360, 12):
        a = np.deg2rad(i)
        d.polygon([(W / 2, 700), (W / 2 + 2000 * np.cos(a), 700 + 2000 * np.sin(a)),
                   (W / 2 + 2000 * np.cos(a + 0.09), 700 + 2000 * np.sin(a + 0.09))],
                  fill=(255, 255, 255))
    im = Image.blend(im, Image.fromarray(np.repeat(arr[:, None, :], W, 1).astype(np.uint8).reshape(H, W, 3)), 0.85)
    return im



DELA = 'noto-900.ttf'

def big_text(text, size, grad=((255, 255, 235), (255, 225, 50), (255, 160, 0)), outline=(215, 40, 40)):
    f = ImageFont.truetype(DELA, size)
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    b = d0.textbbox((0, 0), text, font=f, stroke_width=int(size * 0.16))
    w, h = b[2] - b[0] + 20, b[3] - b[1] + 30
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    o = (10 - b[0], 10 - b[1])
    d = ImageDraw.Draw(im)
    d.text((o[0] + 4, o[1] + 10), text, font=f, fill=(0, 0, 0, 90), stroke_width=int(size * .16), stroke_fill=(0, 0, 0, 90))
    d.text(o, text, font=f, fill=(255, 255, 255, 255), stroke_width=int(size * .16), stroke_fill=(255, 255, 255, 255))
    d.text(o, text, font=f, fill=outline, stroke_width=int(size * .09), stroke_fill=outline)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).text(o, text, font=f, fill=255)
    g = np.linspace(0, 1, h)[:, None]
    c0, c1, c2 = [np.array(c, float) for c in grad]
    col = np.where(g < .5, c0 + (c1 - c0) * (g / .5), c1 + (c2 - c1) * ((g - .5) / .5))
    gi = Image.fromarray(np.repeat(col[:, None, :], w, 1).reshape(h, w, 3).astype(np.uint8))
    im.paste(gi, (0, 0), m)
    return im

def pill(text, size, bg, fg, pad=(60, 26), icon=False):
    f = ImageFont.truetype(MARU, size)
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    b = d0.textbbox((0, 0), text, font=f)
    iw = int(size * 1.2) if icon else 0
    w, h = b[2] - b[0] + pad[0] * 2 + iw, b[3] - b[1] + pad[1] * 2
    im = Image.new('RGBA', (w + 20, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 16, w + 8, h + 16), radius=h // 2, fill=(0, 0, 0, 80))
    d.rounded_rectangle((4, 4, w + 4, h + 4), radius=h // 2, fill=bg, outline=(255, 255, 255), width=6)
    x = 4 + pad[0]
    if icon:
        cy = 4 + h // 2; r = size * .48
        d.rounded_rectangle((x, cy - r, x + r * 2.1, cy + r * .8), radius=int(r * .5), fill=fg)
        d.polygon([(x + r * .5, cy + r * .7), (x + r * .3, cy + r * 1.25), (x + r * 1.0, cy + r * .75)], fill=fg)
        for k in range(3):
            d.ellipse((x + r * (.45 + .6 * k) - 5, cy - r * .1 - 5, x + r * (.45 + .6 * k) + 5, cy - r * .1 + 5), fill=bg)
        x += iw
    d.text((x - b[0], 4 + pad[1] - b[1]), text, font=f, fill=fg)
    return im

def pop(t, t0, dur=0.35):
    k = (t - t0) / dur
    if k <= 0: return 0.0
    if k >= 1: return 1.0
    c = 1.70158; k -= 1
    return 1 + (c + 1) * k ** 3 + c * k ** 2   # ease-out-back

def place(fr, el, cx, cy, sc):
    if sc <= 0.01: return
    e = el.resize((max(1, int(el.width * sc)), max(1, int(el.height * sc))), Image.LANCZOS)
    if sc < 1:
        a = np.array(e); a[..., 3] = (a[..., 3] * min(1, sc)).astype(np.uint8); e = Image.fromarray(a)
    fr.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))

def ray_bg(c_top=(70, 150, 255), c_bot=(15, 60, 190), center=(W / 2, 760)):
    g = np.linspace(0, 1, H)[:, None]
    arr = np.array(c_top) * (1 - g) + np.array(c_bot) * g
    base = Image.fromarray(np.repeat(arr[:, None, :], W, 1).astype(np.uint8).reshape(H, W, 3))
    rays = base.copy(); d = ImageDraw.Draw(rays)
    for i in range(0, 360, 12):
        a = np.deg2rad(i)
        d.polygon([center, (center[0] + 2500 * np.cos(a), center[1] + 2500 * np.sin(a)),
                   (center[0] + 2500 * np.cos(a + .1), center[1] + 2500 * np.sin(a + .1))], fill=(255, 255, 255))
    return Image.blend(rays, base, .86)

def polka(c_top=(255, 244, 248), c_bot=(255, 214, 228)):
    g = np.linspace(0, 1, H)[:, None]
    arr = np.array(c_top) * (1 - g) + np.array(c_bot) * g
    im = Image.fromarray(np.repeat(arr[:, None, :], W, 1).astype(np.uint8).reshape(H, W, 3))
    d = ImageDraw.Draw(im)
    for row, y in enumerate(range(-40, H + 80, 110)):
        for x in range(-40 + (55 if row % 2 else 0), W + 80, 110):
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 255, 255))
    return im

PROFIT_BG = polka()
CARD_ROWS = [('販売価格', '2,780円', TXT), ('仕入れ', '−330円', RED), ('送料', '−160円', RED), ('手数料（10%）', '−278円', RED)]
TITLE_P = pill('今回の利益は…？', 62, RED, (255, 255, 255))
LABEL_P = pill('利益', 62, (255, 255, 255), RED, pad=(70, 18))
STAMP = None

def make_stamp():
    im = Image.new('RGBA', (360, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 350, 350), fill=(255, 255, 255, 245), outline=RED, width=14)
    d.ellipse((34, 34, 326, 326), outline=PINK, width=4)
    f1 = ImageFont.truetype(MARU, 54); f2 = ImageFont.truetype(DELA, 96)
    d.text((180, 120), '利益率', font=f1, fill=RED, anchor='mm')
    d.text((180, 220), '72%', font=f2, fill=RED, anchor='mm')
    return im.rotate(-12, resample=Image.BICUBIC)
STAMP = make_stamp()

def profit_frame(t):
    fr = PROFIT_BG.copy().convert('RGBA')
    place(fr, TITLE_P, W / 2, 330, pop(t, 0.0))
    # white card
    card_s = pop(t, 0.15)
    if card_s > 0:
        card = Image.new('RGBA', (900, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
        d.rounded_rectangle((0, 0, 899, 559), radius=48, fill=(255, 255, 255, 250), outline=PINK, width=8)
        f = ImageFont.truetype(MARU, 54)
        fv = ImageFont.truetype('noto-900.ttf', 66)
        for i, (lab, val, col) in enumerate(CARD_ROWS):
            a = min(1, max(0, (t - (0.35 + 0.28 * i)) / 0.2))
            if a <= 0: continue
            y = 80 + i * 118
            c = tuple(int(255 + (cc - 255) * a) for cc in col)
            cl = tuple(int(255 + (cc - 255) * a) for cc in (130, 100, 115))
            d.text((60, y), lab, font=f, fill=cl, anchor='lm')
            d.text((840, y), val, font=fv, fill=c, anchor='rm')
            if i < 3:
                d.line((60, y + 59, 840, y + 59), fill=(225, 225, 232), width=3)
        place(fr, card, W / 2, 780, card_s)
    # profit number count-up
    k = min(1, max(0, (t - 1.45) / 0.75))
    if t > 1.35:
        place(fr, LABEL_P, W / 2, 1165, pop(t, 1.35))
        val = int(round(2012 * (1 - (1 - k) ** 3)))
        dt = t - 1.45
        if dt >= 0:
            sc = 2.2 - 1.2 * min(1, dt / 0.12)
            sh = 18 * np.exp(-(dt - 0.12) * 16) * np.sin((dt - 0.12) * 80) if dt > 0.12 else 0
            place(fr, big_text('2,012円', 210), W / 2 + sh, 1380, sc)
            if 0.12 < dt < 0.2:
                fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(160 * (1 - (dt - 0.12) / 0.08)))))
    if t > 2.3:
        place(fr, STAMP, 880, 1150, pop(t, 2.3, .3) * 0.85)
    return fr.convert('RGB')

def float_hearts(fr, t, seed=0):
    d = ImageDraw.Draw(fr); rng = np.random.default_rng(seed)
    for k in range(9):
        x = rng.uniform(60, W - 60); sp = rng.uniform(60, 120); ph = rng.uniform(0, H)
        y = (ph - t * sp) % (H + 100) - 50; sz = rng.uniform(28, 52)
        heart(d, x + 15 * np.sin(t * 2 + k), y, sz, (255, 150, 190, 210) if k % 2 else (255, 255, 255, 230))

def aha_frame(t):
    i = min(len(VF) - 1, int(t * 7))
    fr = VF[i].convert('RGBA')
    place(fr, AHA_1, W / 2, 330, pop(t, 0.0))
    place(fr, AHA_2, W / 2, 1500, pop(t, 1.6) * (1 + 0.04 * np.sin(max(0, t - 1.9) * 8)))
    place(fr, AHA_3, W / 2, 1150, pop(t, 0.6))
    place(fr, AHA_4, W / 2, 1310, pop(t, 0.85) * (1 + 0.05 * np.sin(max(0, t - 1.4) * 9)))
    return fr.convert('RGB')

def _view(z, cx, cy):
    cw, ch = W / z, H / z
    l = min(max(cx - cw / 2, 0), W - cw); tp = min(max(cy - ch / 2, 0), H - ch)
    return shelf.resize((W, H), Image.BICUBIC, box=(l, tp, l + cw, tp + ch))

def place_xy(fr, el, cx, cy, sx, sy, rot=0):
    if sx <= 0.01 or sy <= 0.01: return
    e = el.resize((max(1, int(el.width * sx)), max(1, int(el.height * sy))), Image.LANCZOS)
    if abs(rot) > 0.1: e = e.rotate(rot, resample=Image.BICUBIC, expand=True)
    fr.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))

def boing(dt, land=0.0):
    """ボーン：大きく出て、ドンッと止まる（ぷるぷるしない）"""
    if dt < 0: return 0, 0, 0
    if dt < 0.12:
        k = dt / 0.12; sc = 1.9 - 0.9 * k
        return sc, sc, 0
    d = dt - 0.12
    sh = 1 + 0.06 * np.exp(-d * 30) * np.cos(d * 60)
    return sh, sh, 0

def _arrow():
    w, h = 200, 150
    im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(10 + w * .3, 10), (10 + w * .7, 10), (10 + w * .7, 10 + h * .45), (10 + w, 10 + h * .45), (10 + w / 2, 10 + h), (10, 10 + h * .45), (10 + w * .3, 10 + h * .45)]
    d.polygon(pts, fill=(255, 255, 255)); 
    inner = [(x + (w / 2 + 10 - x) * 0.18, y + (h * .5 + 10 - y) * 0.18) for x, y in pts]
    d.polygon(inner, fill=RED)
    return im
ARROW = _arrow()

def open_frame_A(t):
    fr = OPEN_BG.copy().convert('RGBA')
    def vh(im):
        bb = im.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox(); return bb[1], bb[3]
    def put(el, cy, sc=1.0):
        if sc <= 0.01: return
        e = el.resize((int(el.width * sc), int(el.height * sc)), Image.LANCZOS) if sc != 1 else el
        y0, y1 = vh(e); fr.alpha_composite(e, (int(W / 2 - e.width / 2), int(cy - (y0 + y1) / 2)))
    def slamsc(t0, big=1.25):
        dt = t - t0
        if dt < 0: return 0
        return big - (big - 1) * min(1, dt / 0.12)
    put(OC_P, 260, slamsc(0.0, 1.4))
    put(OC_SA, 520, slamsc(0.9))
    put(OC_SB, 735, slamsc(1.0))
    cy, sc = 1075, 0.68
    if t >= 0.15:
        if t < 0.7: place(fr, TRIO, W / 2, cy, sc * min(1, (t - 0.15) / 0.12))
        elif t < 0.95:
            k = (t - 0.7) / 0.25; el = TRIO if k < 0.5 else HAAGEN; sx = abs(1 - 2 * k)
            e = el.resize((max(2, int(el.width * sc * sx)), int(el.height * sc)), Image.LANCZOS)
            fr.alpha_composite(e, (int(W / 2 - e.width / 2), int(cy - e.height / 2)))
        else: place(fr, HAAGEN, W / 2, cy, sc)
    put(OC_K, 1460, slamsc(0.1, 1.4))
    return fr.convert('RGB')

def open_frame(t):
    return open_frame_A(t)
    fr = OPEN_BG.copy().convert('RGBA')
    shake = 10 * np.sin(t * 60) * max(0, 1 - t / 0.3)
    place(fr, O_TOP, W / 2 + shake, 200, 1.4 - 0.4 * min(1, t / 0.15))
    if VAR == 'B':
        place(fr, O_BIG, W / 2, 360, pop(t, 0.05, .22))
    # ちいかわがビヨーン
    sx, sy, oy = boing(t - 0.05)
    place_xy(fr, TRIO, W / 2, (620 if VAR == 'B' else 560) + oy, sx * 0.8, sy * 0.8)
    # ハーゲンダッツがビヨーン（落ちてきてつぶれて、ぷるぷる）
    sx, sy, oy = boing(t - 0.4)
    place_xy(fr, HAAGEN, W / 2, 1080 + oy, sx * 0.95, sy * 0.95)
    if 0.58 < t < 0.66:
        fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(140 * (1 - (t - 0.58) / 0.08)))))
    if VAR != 'B':
        place(fr, O_BIG, W / 2, 1400, pop(t, 0.7, .22))
        place(fr, O_BIG2, W / 2, 1560, pop(t, 0.8, .22))
    else:
        place(fr, O_BIG2, W / 2, 1450, pop(t, 0.7, .22))
    if 0.7 <= t <= 1.5:
        d = ImageDraw.Draw(fr)
        for dx, dy, d0 in [(-470, 900, .7), (470, 880, .82), (440, 1240, .95), (-440, 1260, 1.05)]:
            a_ = (t - d0) / .45
            if 0 <= a_ <= 1: sparkle(d, W / 2 + dx, dy, 50 * np.sin(np.pi * a_), (255, 220, 60))
    return fr.convert('RGB')

def talk_bubble(name, text, bg, fg, tail_left=True):
    fn = ImageFont.truetype('noto-700.ttf', 44); ft = ImageFont.truetype('noto-900.ttf', 66)
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    lines = text.split('\n')
    bbs = [d0.textbbox((0, 0), l, font=ft) for l in lines]
    tw = max(b[2] - b[0] for b in bbs); th = sum(b[3] - b[1] for b in bbs) + 18 * (len(lines) - 1)
    bw, bh = tw + 100, th + 150
    im = Image.new('RGBA', (bw + 40, bh + 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tx = 90 if tail_left else bw - 90
    d.rounded_rectangle((14, 20, bw + 14, bh + 20), radius=50, fill=(0, 0, 0, 70))
    d.polygon([(tx - 40, bh - 5), (tx + 40, bh - 5), (tx + (-30 if tail_left else 30), bh + 75)], fill=bg)
    d.rounded_rectangle((6, 6, bw + 6, bh + 6), radius=50, fill=bg, outline=(255, 255, 255), width=8)
    nb = d.textbbox((0, 0), name, font=fn)
    d.rounded_rectangle((40, -2 + 8, 40 + nb[2] - nb[0] + 40, 8 + nb[3] - nb[1] + 22), radius=22, fill=(255, 255, 255))
    d.text((60, 14 - nb[1]), name, font=fn, fill=bg)
    y = 6 + 90
    for l, b in zip(lines, bbs):
        d.text((6 + (bw - (b[2] - b[0])) / 2 - b[0], y - b[1]), l, font=ft, fill=fg)
        y += b[3] - b[1] + 18
    return im

KID_B = talk_bubble('子ども', 'ママ〜、\nシャインマスカット\n食べたい！', (255, 120, 170), (255, 255, 255), True)
MOM_B = talk_bubble('ママ', 'よっしゃ！\nママに任せろ！', (255, 215, 60), (110, 60, 20), False)

def talk_frame(t):
    i = min(len(VF) - 1, int(t * 6))
    fr = VF[i].convert('RGBA')
    fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 40)))
    if t >= 0.1:                                   # 値札をボーン
        dt = t - 0.1
        sc = 2.0 - 1.0 * min(1, dt / 0.12)
        sh = 22 * np.exp(-(dt - 0.12) * 14) * np.sin((dt - 0.12) * 80) if dt > 0.12 else 0
        place(fr, PTAG, W / 2 + sh, 430, sc)
    if t >= 0.5:
        k = (t - 0.5) / 0.35
        sc = max(0.01, _back(k)) * 0.92; rot = 8 * np.sin(t * 6) * 0.4
        e = KID_B.resize((int(KID_B.width * sc), int(KID_B.height * sc)), Image.LANCZOS).rotate(rot, resample=Image.BICUBIC, expand=True)
        fr.alpha_composite(e, (int(370 - e.width / 2), int(880 - e.height / 2)))
    if t >= 1.8:
        dt = t - 1.8
        sc = (2.0 - 1.0 * min(1, dt / 0.12)) * 0.92
        sh = 20 * np.exp(-(dt - 0.12) * 14) * np.sin((dt - 0.12) * 80) if dt > 0.12 else 0
        e = MOM_B.resize((int(MOM_B.width * sc), int(MOM_B.height * sc)), Image.LANCZOS)
        fr.alpha_composite(e, (int(W - 350 - e.width / 2 + sh), int(1330 - e.height / 2)))
    return fr.convert('RGB')

_ENDB = None
def _now_btn():
    tx = big_text('今すぐフォロー！', 96, grad=((255, 255, 255), (255, 255, 255), (255, 240, 245)), outline=(190, 0, 30))
    w, h = tx.width + 120, 190
    im = Image.new('RGBA', (w + 20, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 22, w + 10, h + 22), radius=h // 2, fill=(150, 0, 20))
    d.rounded_rectangle((0, 0, w, h), radius=h // 2, fill=(235, 25, 55), outline=(255, 255, 255), width=10)
    im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(h / 2 - tx.height / 2)))
    return im
def _tap():
    im = Image.new('RGBA', (160, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((55, 10, 95, 120), radius=20, fill=(255, 225, 200), outline=(120, 70, 50), width=5)
    d.rounded_rectangle((30, 80, 140, 190), radius=40, fill=(255, 225, 200), outline=(120, 70, 50), width=5)
    for x in (60, 95): d.line([(x, 90), (x, 120)], fill=(200, 150, 120), width=4)
    return im.rotate(20, expand=True, resample=Image.BICUBIC)
NOW_BTN = None; TAP = None
def end_frame(t):
    global _ENDB
    global NOW_BTN, TAP
    if _ENDB is None:
        _ENDB = Image.open('end_B.png').convert('RGBA'); NOW_BTN = fitw(_now_btn(), W - 160); TAP = _tap()
    fr = END_BG.copy().convert('RGBA')
    float_hearts(fr, t, 1)
    if t < 2.2:   # みんなのおうちにも ペコちゃん眠ってない？
        place(fr, END_FACE, W / 2, 470, pop(t, 0.0))
        place(fr, END_T1, W / 2, 790, pop(t, 0.15))
        place(fr, END_T2, W / 2, 960, pop(t, 0.3))
        place(fr, END_PILL, W / 2, 1160 + 8 * np.sin(t * 5), pop(t, 0.5))
        return fr.convert('RGB')
    k = min(1, (t - 2.2) / 0.25)   # フォローすると〜ヒントが届くよ
    e = _ENDB.copy(); a_ = np.array(e); a_[..., 3] = (a_[..., 3] * k).astype(np.uint8)
    fr.alpha_composite(Image.fromarray(a_))
    dt = t - 2.5
    if dt > 0:   # 今すぐフォロー ボタン（ドクドク）＋指でタップ
        sc = (1.8 - 0.8 * min(1, dt / 0.12)) * (1 + 0.06 * np.sin(max(0, dt - 0.2) * 9))
        place(fr, NOW_BTN, W / 2, 1470, sc)
        if dt > 0.4:
            k2 = (dt - 0.4) % 0.8 / 0.8
            hy = 1570 - 30 * np.sin(k2 * np.pi)
            place(fr, TAP, W / 2 + 230, hy, 1.0)
    return fr.convert('RGB')


# ---- 表紙の「売れた〇〇円」をポンと弾ませる（シリーズ共通） ----
def find_sold_pill(cover_img):
    """表紙の右下にある赤い「売れた」の枠を自動で見つけて切り抜く"""
    im = cv2.cvtColor(np.array(cover_img), cv2.COLOR_RGB2BGR)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); Hh, Ss, Vv = [c.astype(int) for c in cv2.split(hsv)]
    red = (((Hh < 8) | (Hh > 172)) & (Ss > 150) & (Vv > 120)).astype(np.uint8)
    red[:int(H * 0.78)] = 0; red[:, :int(W * 0.5)] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(red, 8)
    if n < 2: return None
    i = 1 + np.argmax(st[1:, 4])
    m = (lab == i).astype(np.uint8)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    f = np.zeros_like(m); cv2.drawContours(f, cnts, -1, 1, -1)
    f = cv2.dilate(f, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    x, y, w, h = cv2.boundingRect(f)
    rgba = np.dstack([np.array(cover_img), cv2.GaussianBlur(f * 255, (5, 5), 0)])
    return Image.fromarray(rgba[y:y + h, x:x + w].astype(np.uint8), 'RGBA'), (x + w / 2, y + h / 2)

def cover_pop(fr, t):
    """0.3秒でポンッと大きくなって戻り、キラッと光る"""
    if SOLD_PILL is None: return fr
    pill, (cx, cy) = SOLD_PILL
    k = (t - 0.30) / 0.45
    sc = 1 + 0.20 * np.sin(np.pi * k) if 0 <= k <= 1 else 1.0
    if sc > 1.001:
        e = pill.resize((int(pill.width * sc), int(pill.height * sc)), Image.LANCZOS)
        cx = min(cx, W - e.width / 2 - 6)
        sh = Image.new('RGBA', e.size, (0, 0, 0, 0)); sh.putalpha(e.split()[3].point(lambda v: v * 0.35))
        fr.alpha_composite(sh, (int(cx - e.width / 2) + 6, int(cy - e.height / 2) + 12))
        fr.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))
    if 0.45 <= t <= 1.4:
        d = ImageDraw.Draw(fr); pw, ph = pill.size
        for j, (dx, dy, d0) in enumerate([(-0.42, -0.45, 0.45), (0.46, -0.30, 0.6), (0.40, 0.48, 0.75)]):
            a = (t - d0) / 0.5
            if 0 <= a <= 1:
                sparkle(d, cx + dx * pw, cy + dy * ph, 46 * np.sin(np.pi * a), (255, 240, 120))
    return fr

def fitw(im, mw=W - 70):
    return im if im.width <= mw else im.resize((mw, int(im.height * mw / im.width)), Image.LANCZOS)

# ---- 素材 ----
cover = Image.new('RGB', (W, H))
SOLD_PILL = None
from PIL import ImageEnhance
def yummy(im):
    im = ImageEnhance.Color(im).enhance(1.55)
    im = ImageEnhance.Contrast(im).enhance(1.15)
    im = ImageEnhance.Brightness(im).enhance(1.06)
    return ImageEnhance.Sharpness(im).enhance(1.3)
VF = [yummy(Image.open(f'vf/{i:03d}.jpg').convert('RGB')) for i in range(1, 30)]
shelf = fit_with_blur_bg(load('bag.jpg'))
close_src = load('bag.jpg')
close = shelf
bintag = shelf
three_src = load('peko_rows.jpg')
three = fit_with_blur_bg(three_src)
bin2 = shelf
tagc_src = load('bag.jpg')
tagc = tagc_src.resize((W, W)).crop((0, 0, W, W))
_tw = Image.new('RGB', (W, H), 'white'); _tw.paste(tagc, (0, (H - W) // 2)); tagc = _tw
sold = fit_with_blur_bg(load('sold.jpg'))
calc = fit_with_blur_bg(load('calc.jpg'))
end = endcard()
END_BG = polka()
END_T1 = fitw(big_text('みんなのおうちにも', 100, grad=((255, 255, 255), (245, 245, 245), (220, 220, 220)), outline=TXT))
END_T2 = fitw(big_text('ペコちゃん眠ってない？', 115, grad=((255, 248, 252), (255, 160, 200), (235, 60, 130)), outline=(200, 30, 100)))
END_PILL = pill('コメントで教えてね', 56, (255, 255, 255), RED, icon=True)
_f = three_src.crop((330, 0, 680, 350)).resize((380, 380), Image.LANCZOS)
_m = Image.new('L', (380, 380), 0); ImageDraw.Draw(_m).ellipse((0, 0, 379, 379), fill=255)
END_FACE = Image.new('RGBA', (420, 420), (0, 0, 0, 0)); _d = ImageDraw.Draw(END_FACE)
_d.ellipse((0, 0, 419, 419), fill=PINK); _d.ellipse((10, 10, 409, 409), fill=(255, 255, 255)); END_FACE.paste(_f, (20, 20), _m)
END_FOLLOW = pill('フォローして次の「〇〇代」も見てね', 46, RED, (255, 255, 255), pad=(50, 24))
_nf = ImageFont.truetype(MARU, 48)
END_NAME = Image.new('RGBA', (600, 90), (0, 0, 0, 0))
ImageDraw.Draw(END_NAME).text((300, 45), 'ジャンク姉さん', font=_nf, fill=(255, 255, 255), anchor='mm', stroke_width=5, stroke_fill=(215, 40, 40))
def fitw(im, mw=W - 70):
    return im if im.width <= mw else im.resize((mw, int(im.height * mw / im.width)), Image.LANCZOS)
def store_card(path, box, width=960):
    im = Image.open(path).convert('RGB').crop(box)
    im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    pad = 12
    card = Image.new('RGBA', (im.width + pad * 2 + 20, im.height + pad * 2 + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((10, 16, im.width + pad * 2 + 10, im.height + pad * 2 + 16), radius=34, fill=(0, 0, 0, 90))
    d.rounded_rectangle((0, 0, im.width + pad * 2, im.height + pad * 2), radius=34, fill=(255, 255, 255, 255))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=24, fill=255)
    card.paste(im, (pad, pad), m)
    return card
from PIL import ImageEnhance as _IE
from PIL import ImageEnhance as _IE
TRIO = None
def _card(im, width=900):
    im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    c = Image.new('RGBA', (im.width + 40, im.height + 46), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((14, 22, im.width + 34, im.height + 42), radius=40, fill=(0, 0, 0, 90))
    d.rounded_rectangle((0, 0, im.width + 20, im.height + 20), radius=40, fill=(255, 255, 255))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=30, fill=255)
    c.paste(im, (10, 10), m); return c
TRIO = _card(_IE.Color(Image.open('peko_rows.jpg').convert('RGB')).enhance(1.3), 900)
PTAG = _card(Image.open('mtag_cut.png').convert('RGB'), 800)
HAAGEN = _card(yummy(Image.open('vf/015.jpg').convert('RGB').crop((80, 600, 1080, 1300))), 900)
_pk = dict(grad=((255, 248, 252), (255, 160, 200), (235, 60, 130)), outline=(200, 30, 100))
_rd = dict(grad=((255, 235, 235), (240, 30, 50), (190, 0, 20)), outline=(255, 255, 255))
if VAR == 'A':
    L1 = fitw(big_text('ペコちゃんで', 115, **_pk), W - 200)
    L2 = fitw(big_text('シャインマスカット代', 175, grad=((240, 255, 220), (150, 210, 60), (70, 150, 30)), outline=(40, 90, 20)), W - 80)
    L3 = fitw(big_text('稼いでみた！', 115, **_rd), W - 200)
    O_TOP = pill('ちいかわのぬいぐるみで', 66, (255, 255, 255), TXT, pad=(56, 18))
    O_BIG = fitw(big_text('ハーゲンダッツ', 150, **_rd)); O_BIG2 = fitw(big_text('買いました！', 130, **_pk))
elif VAR == 'B':
    L1 = fitw(big_text('ちいかわ わらしべ長者', 85, **_pk), W - 200)
    L2 = fitw(big_text('330円のちいかわが', 127, **_rd), W - 170)
    L3 = fitw(big_text('ハーゲンダッツに！', 97, grad=((255, 255, 255), (250, 250, 250), (230, 230, 230)), outline=TXT), W - 200)
    O_TOP = pill('ちいかわ わらしべ長者', 60, RED, (255, 255, 255), pad=(56, 18))
    O_BIG = fitw(big_text('330円のちいかわが', 120, **_pk)); O_BIG2 = fitw(big_text('ハーゲンダッツに！', 130, **_rd))
else:
    L1 = fitw(big_text('おうちに眠ってない？', 89, grad=((255, 255, 255), (250, 250, 250), (230, 230, 230)), outline=TXT), W - 200)
    L2 = fitw(big_text('ちいかわのぬいぐるみ', 127, **_pk), W - 170)
    L3 = fitw(big_text('おやつ代になるかも！', 93, **_rd), W - 200)
    O_TOP = fitw(big_text('おうちに眠ってない？', 110, grad=((255, 255, 255), (245, 245, 245), (220, 220, 220)), outline=TXT))
    O_BIG = fitw(big_text('ちいかわのぬいぐるみ', 120, **_pk)); O_BIG2 = fitw(big_text('おやつ代になるかも！', 120, **_rd))
def _vis_h(im):
    bb = im.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()
    return (bb[1], bb[3]) if bb else (0, im.height)
def _layout():
    TOP, BOTTOM, GAP = 235, 1650, 6
    ys = []; y = TOP
    for el in (L1, L2, L3):
        t0, t1 = _vis_h(el); h = t1 - t0
        ys.append(y + h / 2 - (t0 + t1) / 2 + el.height / 2); y += h + GAP
    text_bottom = y + 6
    arrow = ARROW.resize((int(ARROW.width * 0.5), int(ARROW.height * 0.42)), Image.LANCZOS)
    for ts in [0.84 - 0.02 * i for i in range(20)]:
        hs = ts * 1.0
        th = TRIO.height * ts; hh = HAAGEN.height * hs
        total = th + 2 + arrow.height + 2 + hh
        if text_bottom + total <= BOTTOM: break
    yt = text_bottom + th / 2
    ya = text_bottom + th + 2 + arrow.height / 2
    yh = text_bottom + th + 2 + arrow.height + 2 + hh / 2
    print('layout', round(ts,2), round(hs,2), int(text_bottom), int(yh + hh / 2))
    return ys + [yt, ya, yh], ts, hs, arrow
LY, TS, HS, ARROW_S = None, None, None, None
OPEN_BG = polka()
AHA_1 = fitw(big_text('ペコちゃんのおかげで', 115, grad=((255, 255, 255), (245, 245, 245), (220, 220, 220)), outline=TXT))
AHA_2 = pill('シャインマスカット代 回収成功！', 54, RED, (255, 255, 255), pad=(50, 18))
AHA_3 = fitw(big_text('シャインマスカット', 140, grad=((240, 255, 220), (150, 210, 60), (70, 150, 30)), outline=(40, 90, 20)))
AHA_4 = fitw(big_text('買えちゃいました！', 140, grad=((255, 235, 235), (240, 30, 50), (190, 0, 20)), outline=(255, 255, 255)))

# 写真の上での注目点（画面座標）: ズームの中心
def to_screen(src_size, pt):
    sw, sh = src_size
    s = min(W / sw, H / sh)
    return ((W - sw * s) / 2 + pt[0] * s, (H - sh * s) / 2 + pt[1] * s)

shelf_c = to_screen((1170, 1517), (560, 900))      # 袋のペコちゃん
tag_c = to_screen((1170, 791), (585, 260))         # 3つの値札
three_c = to_screen((1170, 791), (585, 450))
bin2_c = to_screen((1170, 1517), (560, 700))
price_c = to_screen((1170, 1517), (810, 290))
limit_c = (W / 2 + (160 - 300) * W / 600, H / 2 + (140 - 300) * W / 600)
sold_c = to_screen((1050, 1684), (525, 500))
calc_c = to_screen((1170, 1620), (585, 1300))

T_Y = 1180  # テロップの縦位置（画面の真ん中より少し下。Instagramの文字やボタンに隠れない）

# (開始秒, 終了秒, 画像, ズーム開始, ズーム終了, 中心開始, 中心終了, テロップ)

# ---- テロップの出し方を場面ごとに変える ----
def _back(k):
    k = min(max(k, 0), 1); c = 1.70158; k -= 1
    return 1 + (c + 1) * k ** 3 + c * k ** 2

def animate_caption(fr, tel, dt, ty, style):
    x, y, sc, rot, alpha = W / 2, ty, 1.0, 0.0, 1.0
    if style == 'left':                       # 左からスッと入る
        k = _back(dt / 0.3); x = -tel.width / 2 + (W / 2 + tel.width / 2) * k
    elif style == 'right':                    # 右からスッと入る
        k = _back(dt / 0.3); x = W + tel.width / 2 - (W / 2 + tel.width / 2) * k
    elif style == 'flip':                     # パタッと縦にめくれて出る
        k = _back(dt / 0.3)
        im0 = tel.resize((tel.width, max(1, int(tel.height * max(0.02, k)))), Image.LANCZOS)
        if dt < 0.12:
            a_ = np.array(im0); a_[..., 3] = (a_[..., 3] * dt / 0.12).astype(np.uint8); im0 = Image.fromarray(a_)
        fr.alpha_composite(im0, (int(W / 2 - im0.width / 2), int(ty - im0.height / 2)))
        return
    elif style == 'slam':                     # 大きくバーンと落ちてきて揺れる
        k = min(1, dt / 0.16); sc = 1.8 - 0.8 * k
        if dt > 0.16: x += 14 * np.exp(-(dt - 0.16) * 18) * np.sin((dt - 0.16) * 80)
    elif style == 'drop':                     # 上から落ちてポヨンと弾む
        k = min(1, dt / 0.45)
        y = ty - 500 * (1 - k) ** 2 * abs(np.cos(k * np.pi * 1.5)) if k < 1 else ty
    elif style == 'tilt':                     # くるっと回りながらポンッ
        k = _back(dt / 0.35); sc = max(0.01, k); rot = -18 * (1 - min(1, dt / 0.35))
    else:                                     # ふわっとポンッ
        sc = max(0.01, _back(dt / 0.3))
    if dt < 0.12: alpha = dt / 0.12
    # 出たあとに、ときどき「ドクン」と強調
    if style in ('slam', 'pop') and 0.9 < dt < 1.2:
        sc *= 1 + 0.06 * np.sin((dt - 0.9) / 0.3 * np.pi)
    im = tel
    if abs(sc - 1) > 0.005: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    if abs(rot) > 0.1: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = np.array(im); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); im = Image.fromarray(a)
    fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

segs = [
    (0.0, 3.5, 'OPEN'),
    (3.5, 7.0, 'TALK'),
    (7.0, 9.3, bin2, 1.0, 1.15, (W/2, H/2), (W/2, H/2),
        rich_bubble([[('ということで', 's')], [('リサイクルショップへ！', 'm')]], 60), 1420),
    (9.3, 11.6, shelf, 1.1, 1.6, (W/2, H/2), shelf_c,
        rich_bubble([[('おっ！', 's')], [('ペコちゃん', 'p')], [('大量発見！', 'p')]], 54), 1420),
    (11.6, 14.0, shelf, 1.6, 2.2, price_c, price_c,
        rich_bubble([[('なんと これ全部で', 's')], [('330円！', 'b')]], 58), 1420),
    (14.0, 17.0, three, 1.35, 1.35, (W/2 - 160, H/2), (W/2 + 160, H/2),
        rich_bubble(['実は昔のペコちゃん', [('コレクターさんに', 'p')], [('人気なんです！', 'p')]], 48), 1420),
    (17.0, 19.5, sold, 1.0, 1.1, (W/2, H/2), sold_c,
        rich_bubble([[('26個まとめて', 'm')], [('2,780円', 'b')], [('売れました！', 'm')]], 72), 1420),
    (19.5, 23.0, 'PROFIT'),
    (23.0, 27.0, 'AHA'),
    (27.0, 33.0, 'END'),
]
LY, TS, HS, ARROW_S = _layout()
_GR = dict(grad=((240, 255, 220), (150, 210, 60), (60, 140, 20)), outline=(30, 80, 10))
OC_P = fitw(big_text('ペコちゃんで', 120, **_pk), W - 200)
OC_K = fitw(big_text('稼いでみた！', 120, **_rd), W - 200)
OC_SA = fitw(big_text('シャイン', 260, **_GR), W - 80)
OC_SB = fitw(big_text('マスカット代', 260, **_GR), W - 80)
_tb = LY[3] - TRIO.height * TS / 2
_avail = 1620 - _tb
OPEN_SC = min(_avail * 0.92 / max(TRIO.height, HAAGEN.height), (W - 100) / max(TRIO.width, HAAGEN.width))
OPEN_CY = _tb + _avail / 2
TOTAL = 33.0
STYLES = ['drop', 'slam', 'slam', 'flip', 'slam']
CAP_STYLE = {sg[0]: STYLES[i % len(STYLES)] for i, sg in enumerate([g for g in segs if len(g) > 7 and g[7] is not None])}
XF = 0.18  # 切り替えのクロスフェード秒

def ease(t):
    return 0.5 - 0.5 * np.cos(np.pi * min(max(t, 0), 1))

def render_seg(seg, t, no_tel=False):
    if seg[2] == 'PROFIT': return np.array(profit_frame(t - seg[0]))
    if seg[2] == 'TALK': return np.array(talk_frame(t - seg[0]))
    if seg[2] == 'END': return np.array(end_frame(t - seg[0]))
    if seg[2] == 'OPEN': return np.array(open_frame(t - seg[0]))
    if seg[2] == 'AHA': return np.array(aha_frame(t - seg[0]))
    s0, s1, img, z0, z1, c0, c1, tel = seg[:8]
    ty = seg[8] if len(seg) > 8 else T_Y
    p = ease((t - s0) / (s1 - s0))
    z = z0 + (z1 - z0) * p
    cx = c0[0] + (c1[0] - c0[0]) * p
    cy = c0[1] + (c1[1] - c0[1]) * p
    cw, ch = W / z, H / z
    l = min(max(cx - cw / 2, 0), W - cw)
    tp = min(max(cy - ch / 2, 0), H - ch)
    fr = img.resize((W, H), Image.BICUBIC, box=(l, tp, l + cw, tp + ch))
    if seg[2] is sold and not no_tel:
        fr = fr.convert('RGBA'); d = ImageDraw.Draw(fr); rng = np.random.default_rng(7)
        for j in range(40):
            x0 = rng.uniform(0, W); sp = rng.uniform(500, 900); ph = rng.uniform(0, 0.6)
            y = -50 + (t - s0 - ph) * sp
            if 0 < y < H:
                c = [(255, 120, 170), (255, 210, 60), (120, 200, 255), (255, 255, 255)][j % 4]
                xx = x0 + 30 * np.sin((t - s0) * 6 + j)
                d.rectangle((xx, y, xx + 16, y + 26), fill=c)
        fr = fr.convert('RGB')
    if tel is not None and not no_tel:
        fr = fr.convert('RGBA')
        animate_caption(fr, tel, t - s0, ty, CAP_STYLE.get(s0, 'pop'))
        fr = fr.convert('RGB')
    if seg[2] is end:
        d = ImageDraw.Draw(fr)
        f = ImageFont.truetype(MARU, 54)
        d.text((W / 2, 1560), 'ジャンク姉さん', font=f, fill=(255, 255, 255), anchor='mm',
               stroke_width=4, stroke_fill=NAVY)
    return np.array(fr)

import os
if len(sys.argv) > 2 and sys.argv[2] == 'follow':
    def vh(im):
        bb = im.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox(); return bb[1], bb[3]
    def stack(fr, items, top):
        y = top
        for el, gap in items:
            y0, y1 = vh(el); fr.alpha_composite(el, (int(W / 2 - el.width / 2), int(y - y0))); y += (y1 - y0) + gap
        return y
    BR = (95, 60, 75)
    def base():
        fr = END_BG.copy().convert('RGBA'); float_hearts(fr, 0.8, 1)
        place(fr, END_FACE, W / 2, 330, 0.8); return fr
    A1 = pill('フォローすると', 58, (255, 255, 255), BR, pad=(50, 16))
    A2 = fitw(big_text('スキマ時間で', 110, grad=((255, 255, 255), (245, 245, 245), (220, 220, 220)), outline=BR), W - 200)
    A3 = fitw(big_text('ごほうび代を稼ぐ', 120, **_pk), W - 140)
    def vA():   # 黄色のキラキラ「ヒントが届くよ！」
        fr = base()
        H4 = fitw(big_text('ヒントが届くよ！', 150, grad=((255, 255, 230), (255, 225, 40), (255, 150, 0)), outline=(200, 40, 40)), W - 100)
        y = stack(fr, [(A1, 30), (A2, 24), (A3, 40), (H4, 0)], 560)
        d = ImageDraw.Draw(fr)
        for x, yy, sz in [(90, y - 140, 46), (W - 90, y - 170, 40), (W - 130, y - 20, 30), (120, y - 10, 28)]: sparkle(d, x, yy, sz, (255, 210, 40))
        return fr
    def vB():   # ピンクのリボン帯の中に白文字 ＋ ハート
        fr = base()
        y = stack(fr, [(A1, 30), (A2, 24), (A3, 50)], 560)
        rb = Image.new('RGBA', (W - 60, 210), (0, 0, 0, 0)); d = ImageDraw.Draw(rb)
        d.polygon([(0, 30), (60, 105), (0, 180), (140, 180), (140, 30)], fill=(200, 40, 110))
        d.polygon([(W - 60, 30), (W - 120, 105), (W - 60, 180), (W - 200, 180), (W - 200, 30)], fill=(200, 40, 110))
        d.rounded_rectangle((70, 10, W - 130, 200), radius=30, fill=(240, 70, 140), outline=(255, 255, 255), width=8)
        tx = fitw(big_text('ヒントが届くよ', 112, grad=((255, 255, 255), (255, 255, 255), (255, 235, 245)), outline=(180, 20, 90)), W - 360)
        rx = int((W - 60) / 2 - (tx.width + 90) / 2)
        rb.alpha_composite(tx, (rx, int(105 - tx.height / 2)))
        heart(d, rx + tx.width + 45, 100, 92, (255, 255, 255)); heart(d, rx + tx.width + 45, 100, 66, (255, 90, 150))
        fr.alpha_composite(rb, (30, int(y)))
        d2 = ImageDraw.Draw(fr)
        for x, yy, sz in [(110, y - 30, 60), (W - 110, y - 40, 50), (W - 150, y + 250, 40)]: heart(d2, x, yy, sz, (255, 110, 160))
        return fr
    def vC():   # 封筒（メール）が届くイメージ ＋ 赤文字
        fr = base()
        y = stack(fr, [(A1, 30), (A2, 24), (A3, 40)], 560)
        env = Image.new('RGBA', (240, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(env)
        d.rounded_rectangle((0, 0, 239, 169), radius=20, fill=(255, 255, 255), outline=(240, 70, 140), width=8)
        d.line([(10, 12), (120, 95), (230, 12)], fill=(240, 70, 140), width=8); heart(d, 120, 120, 40, (240, 70, 140))
        env = env.rotate(-10, expand=True, resample=Image.BICUBIC)
        H4 = fitw(big_text('ヒントが届くよ！', 140, grad=((255, 235, 235), (240, 30, 50), (190, 0, 20)), outline=(255, 255, 255)), W - 300)
        y0, y1 = vh(H4)
        fr.alpha_composite(env, (60, int(y - 10)))
        fr.alpha_composite(H4, (int(W / 2 + 110 - H4.width / 2), int(y + 40 - y0)))
        return fr
    def vD():   # 吹き出し（ふきだし型）で「ヒントが届くよ〜！」
        fr = base()
        y = stack(fr, [(A1, 30), (A2, 24), (A3, 50)], 560)
        bw, bh = W - 140, 230
        bb = Image.new('RGBA', (bw + 20, bh + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(bb)
        d.ellipse((0, 0, bw, bh), fill=(255, 245, 120), outline=(255, 170, 0), width=10)
        d.polygon([(bw * .55, bh - 20), (bw * .7, bh - 20), (bw * .78, bh + 60)], fill=(255, 245, 120))
        tx = fitw(big_text('ヒントが届くよ〜！', 110, grad=((255, 140, 40), (240, 70, 0), (200, 40, 0)), outline=(255, 255, 255)), bw - 120)
        bb.alpha_composite(tx, (int(bw / 2 - tx.width / 2), int(bh / 2 - tx.height / 2)))
        fr.alpha_composite(bb, (70, int(y)))
        return fr
    def vE():   # 3色の段組み・「届くよ」だけ特大＋ハートの「！」
        fr = base()
        y = stack(fr, [(A1, 30), (A2, 24), (A3, 40)], 560)
        h1 = big_text('ヒントが', 90, grad=((255, 255, 255), (245, 245, 245), (220, 220, 220)), outline=BR)
        h2 = big_text('届くよ', 150, grad=((255, 235, 245), (255, 110, 170), (220, 40, 120)), outline=(255, 255, 255))
        y0a, y1a = vh(h1); y0b, y1b = vh(h2)
        tot = h1.width + h2.width + 110
        if tot > W - 80:
            r = (W - 80) / tot; h1 = h1.resize((int(h1.width * r), int(h1.height * r))); h2 = h2.resize((int(h2.width * r), int(h2.height * r))); y0a, y1a = vh(h1); y0b, y1b = vh(h2); tot = W - 80
        x = W / 2 - tot / 2
        fr.alpha_composite(h1, (int(x), int(y + (y1b - y0b) - (y1a - y0a) - y0a)))
        fr.alpha_composite(h2, (int(x + h1.width - 10), int(y - y0b)))
        d = ImageDraw.Draw(fr); hx = x + h1.width + h2.width + 40; hy = y + (y1b - y0b) * 0.45
        heart(d, hx, hy, 110, (240, 50, 120)); heart(d, hx, hy, 80, (255, 130, 180))
        return fr
    tw, th = 300, 533
    opts = [('A', vA, '黄色のキラキラ'), ('B', vB, 'ピンクのリボン帯＋ハート'), ('C', vC, '手紙が届くイメージ＋赤文字'), ('D', vD, '黄色いふきだし'), ('E', vE, '「届くよ」だけ特大＋ハート')]
    bd = Image.new('RGB', (tw * 5 + 60, th + 170), (250, 246, 248)); dd = ImageDraw.Draw(bd)
    ft = ImageFont.truetype('noto-900.ttf', 36); fs = ImageFont.truetype('noto-700.ttf', 20)
    dd.text((20, 20), '最後の一文 5案（フォローすると スキマ時間で ごほうび代を稼ぐ ヒントが届くよ）', font=ft, fill=(60, 40, 50))
    for i, (nm, fn_, desc) in enumerate(opts):
        x = 10 + i * (tw + 10)
        bd.paste(fn_().convert('RGB').resize((tw, th)), (x, 80))
        dd.text((x + 4, 80 + th + 8), f'{nm}案', font=ImageFont.truetype('noto-900.ttf', 28), fill=(200, 40, 100))
        dd.text((x + 4, 80 + th + 48), desc, font=fs, fill=(90, 70, 80))
    o = '/home/user/-/company/videos/絵コンテ_最後の一文5案.jpg'; bd.save(o, quality=92); print(o)
    vB().save('end_B.png'); sys.exit()
if len(sys.argv) > 2 and sys.argv[2] == 'opts':
    GR = dict(grad=((240, 255, 220), (150, 210, 60), (60, 140, 20)), outline=(30, 80, 10))
    P1 = fitw(big_text('ペコちゃんで', 120, **_pk), W - 200)
    K1 = fitw(big_text('稼いでみた！', 120, **_rd), W - 200)
    SM1 = fitw(big_text('シャインマスカット代', 200, **GR), W - 60)
    SMa = fitw(big_text('シャイン', 260, **GR), W - 80)
    SMb = fitw(big_text('マスカット代', 260, **GR), W - 80)
    def vh(im):
        bb = im.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox(); return bb[1], bb[3]
    def put(fr, el, cy, sc=1.0):
        if sc <= 0.01: return
        e = el.resize((int(el.width * sc), int(el.height * sc)), Image.LANCZOS) if sc != 1 else el
        y0, y1 = vh(e); fr.alpha_composite(e, (int(W / 2 - e.width / 2), int(cy - (y0 + y1) / 2)))
    def slamsc(t, t0, big=2.4):
        dt = t - t0
        if dt < 0: return 0
        return big - (big - 1) * min(1, dt / 0.12)
    def img(fr, t, cy, sc):
        # ペコちゃん → くるっと → シャインマスカット
        if t < 0.15: return
        if t < 0.7: place(fr, TRIO, W / 2, cy, sc * max(0.01, min(1, (t - 0.15) / 0.12) * 1))
        elif t < 0.95:
            k = (t - 0.7) / 0.25; el = TRIO if k < 0.5 else HAAGEN; sx = abs(1 - 2 * k)
            e = el.resize((max(2, int(el.width * sc * sx)), int(el.height * sc)), Image.LANCZOS)
            fr.alpha_composite(e, (int(W / 2 - e.width / 2), int(cy - e.height / 2)))
        else: place(fr, HAAGEN, W / 2, cy, sc)
    def vA(t):   # 上：ペコちゃんで／真ん中：写真／下：稼いでみた！ → 上にシャインマスカット代がボン
        fr = OPEN_BG.copy().convert('RGBA')
        put(fr, P1, 300, slamsc(t, 0.0, 1.4))
        img(fr, t, 910, 0.86)
        put(fr, K1, 1340, slamsc(t, 0.1, 1.4))
        put(fr, SM1, 475, slamsc(t, 1.0, 1.35))
        return fr
    def vB(t):   # 写真が上、ペコちゃんで＋稼いでみた！が下 → 真ん中にシャインマスカット代 2行でドーン
        fr = OPEN_BG.copy().convert('RGBA')
        put(fr, P1, 300, slamsc(t, 0.0, 1.4))
        img(fr, t, 650, 0.72)
        put(fr, SMa, 1020, slamsc(t, 1.0, 1.25))
        put(fr, SMb, 1235, slamsc(t, 1.1, 1.25))
        put(fr, K1, 1460, slamsc(t, 0.1, 1.4))
        return fr
    def vC(t):   # ペコちゃんで／稼いでみた！を先に出して、シャインマスカット代 2行を画面いっぱいに → 写真は小さく下に
        fr = OPEN_BG.copy().convert('RGBA')
        put(fr, P1, 290, slamsc(t, 0.0, 1.4))
        put(fr, SMa, 475, slamsc(t, 0.9, 1.25))
        put(fr, SMb, 690, slamsc(t, 1.0, 1.25))
        img(fr, t, 1085, 0.64)
        put(fr, K1, 1460, slamsc(t, 0.1, 1.4))
        return fr
    tw, th = 270, 480
    times = [0.3, 0.8, 1.1, 2.5]
    names = [('A', vA, 'シャインマスカット代を上にボン（1行）'), ('B', vB, '写真の下にシャインマスカット代を2行でドーン'), ('C', vC, 'シャインマスカット代を画面いっぱい2行、写真は小さく')]
    bd = Image.new('RGB', (tw * 4 + 50 + 20, (th + 90) * 3 + 110), (250, 246, 248)); dd = ImageDraw.Draw(bd)
    ft = ImageFont.truetype('noto-900.ttf', 38); fs = ImageFont.truetype('noto-700.ttf', 24)
    dd.text((20, 25), '最初の画面 3案（シャインマスカット代を あとからボン）', font=ft, fill=(60, 40, 50))
    for r, (nm, fn_, desc) in enumerate(names):
        y = 100 + r * (th + 90)
        dd.text((20, y), f'{nm}案：{desc}', font=fs, fill=(200, 40, 100))
        for c, tt in enumerate(times):
            im_ = fn_(tt).convert('RGB').resize((tw, th))
            x = 20 + c * (tw + 10); bd.paste(im_, (x, y + 36))
            dd.text((x + 4, y + 36 + th + 4), f'{tt}秒', font=fs, fill=(150, 120, 130))
    o = '/home/user/-/company/videos/絵コンテ_最初の画面3案_ペコちゃん.jpg'
    bd.save(o, quality=92); print(o); sys.exit()
if len(sys.argv) > 2 and sys.argv[2] == 'talk':
    o = '/home/user/-/company/videos/絵コンテ_親子の掛け合い_値札入り.jpg'
    talk_frame(3.0).save(o, quality=92); print(o); sys.exit()
if len(sys.argv) > 2 and sys.argv[2] == 'thumb':
    tout = OUT.replace('/videos/', '/thumbnails/表紙_').replace('.mp4', '.png')
    im_ = open_frame_A(3.0); im_.save(tout); im_.crop((0, 240, W, 1680)).save(tout.replace('.png', '_一覧の見え方.png')); print(tout); sys.exit()
if len(sys.argv) > 2 and sys.argv[2] == 'opts':
    GR = dict(grad=((240, 255, 220), (150, 210, 60), (60, 140, 20)), outline=(30, 80, 10))
    P1 = fitw(big_text('ペコちゃんで', 120, **_pk), W - 200)
    K1 = fitw(big_text('稼いでみた！', 120, **_rd), W - 200)
    SM1 = fitw(big_text('シャインマスカット代', 200, **GR), W - 60)
    SMa = fitw(big_text('シャイン', 260, **GR), W - 80)
    SMb = fitw(big_text('マスカット代', 260, **GR), W - 80)
    def vh(im):
        bb = im.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox(); return bb[1], bb[3]
    def put(fr, el, cy, sc=1.0):
        if sc <= 0.01: return
        e = el.resize((int(el.width * sc), int(el.height * sc)), Image.LANCZOS) if sc != 1 else el
        y0, y1 = vh(e); fr.alpha_composite(e, (int(W / 2 - e.width / 2), int(cy - (y0 + y1) / 2)))
    def slamsc(t, t0, big=2.4):
        dt = t - t0
        if dt < 0: return 0
        return big - (big - 1) * min(1, dt / 0.12)
    def img(fr, t, cy, sc):
        # ペコちゃん → くるっと → シャインマスカット
        if t < 0.15: return
        if t < 0.7: place(fr, TRIO, W / 2, cy, sc * max(0.01, min(1, (t - 0.15) / 0.12) * 1))
        elif t < 0.95:
            k = (t - 0.7) / 0.25; el = TRIO if k < 0.5 else HAAGEN; sx = abs(1 - 2 * k)
            e = el.resize((max(2, int(el.width * sc * sx)), int(el.height * sc)), Image.LANCZOS)
            fr.alpha_composite(e, (int(W / 2 - e.width / 2), int(cy - e.height / 2)))
        else: place(fr, HAAGEN, W / 2, cy, sc)
    def vA(t):   # 上：ペコちゃんで／真ん中：写真／下：稼いでみた！ → 上にシャインマスカット代がボン
        fr = OPEN_BG.copy().convert('RGBA')
        put(fr, P1, 300, slamsc(t, 0.0, 1.4))
        img(fr, t, 910, 0.86)
        put(fr, K1, 1340, slamsc(t, 0.1, 1.4))
        put(fr, SM1, 475, slamsc(t, 1.0, 1.35))
        return fr
    def vB(t):   # 写真が上、ペコちゃんで＋稼いでみた！が下 → 真ん中にシャインマスカット代 2行でドーン
        fr = OPEN_BG.copy().convert('RGBA')
        put(fr, P1, 300, slamsc(t, 0.0, 1.4))
        img(fr, t, 650, 0.72)
        put(fr, SMa, 1020, slamsc(t, 1.0, 1.25))
        put(fr, SMb, 1235, slamsc(t, 1.1, 1.25))
        put(fr, K1, 1460, slamsc(t, 0.1, 1.4))
        return fr
    def vC(t):   # ペコちゃんで／稼いでみた！を先に出して、シャインマスカット代 2行を画面いっぱいに → 写真は小さく下に
        fr = OPEN_BG.copy().convert('RGBA')
        put(fr, P1, 290, slamsc(t, 0.0, 1.4))
        put(fr, SMa, 475, slamsc(t, 0.9, 1.25))
        put(fr, SMb, 690, slamsc(t, 1.0, 1.25))
        img(fr, t, 1085, 0.64)
        put(fr, K1, 1460, slamsc(t, 0.1, 1.4))
        return fr
    tw, th = 270, 480
    times = [0.3, 0.8, 1.1, 2.5]
    names = [('A', vA, 'シャインマスカット代を上にボン（1行）'), ('B', vB, '写真の下にシャインマスカット代を2行でドーン'), ('C', vC, 'シャインマスカット代を画面いっぱい2行、写真は小さく')]
    bd = Image.new('RGB', (tw * 4 + 50 + 20, (th + 90) * 3 + 110), (250, 246, 248)); dd = ImageDraw.Draw(bd)
    ft = ImageFont.truetype('noto-900.ttf', 38); fs = ImageFont.truetype('noto-700.ttf', 24)
    dd.text((20, 25), '最初の画面 3案（シャインマスカット代を あとからボン）', font=ft, fill=(60, 40, 50))
    for r, (nm, fn_, desc) in enumerate(names):
        y = 100 + r * (th + 90)
        dd.text((20, y), f'{nm}案：{desc}', font=fs, fill=(200, 40, 100))
        for c, tt in enumerate(times):
            im_ = fn_(tt).convert('RGB').resize((tw, th))
            x = 20 + c * (tw + 10); bd.paste(im_, (x, y + 36))
            dd.text((x + 4, y + 36 + th + 4), f'{tt}秒', font=fs, fill=(150, 120, 130))
    o = '/home/user/-/company/videos/絵コンテ_最初の画面3案_ペコちゃん.jpg'
    bd.save(o, quality=92); print(o); sys.exit()
if len(sys.argv) > 2 and sys.argv[2] == 'talk':
    o = '/home/user/-/company/videos/絵コンテ_親子の掛け合い_値札入り.jpg'
    talk_frame(3.0).save(o, quality=92); print(o); sys.exit()
if len(sys.argv) > 2 and sys.argv[2] == 'thumb':
    fr = OPEN_BG.copy().convert('RGBA')
    t1 = fitw(big_text('ペコちゃんで', 130, **_pk), W - 260)
    t2 = fitw(big_text('シャインマスカット代', 180, grad=((240, 255, 220), (150, 210, 60), (70, 150, 30)), outline=(40, 90, 20)), W - 80)
    t3 = fitw(big_text('稼いでみた！', 130, **_rd), W - 260)
    def vh(im):
        bb = im.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox(); return bb[1], bb[3]
    def put(el, top, sc=1.0):
        e = el.resize((int(el.width * sc), int(el.height * sc)), Image.LANCZOS) if sc != 1 else el
        y0, y1 = vh(e); fr.alpha_composite(e, (int(W / 2 - e.width / 2), int(top - y0))); return top + (y1 - y0)
    ar = ARROW.resize((int(ARROW.width * 0.5), int(ARROW.height * 0.4)), Image.LANCZOS)
    def hgt(im, sc=1.0):
        y0, y1 = vh(im); return (y1 - y0) * sc
    fixed = hgt(t1) + hgt(t2) + hgt(t3) + ar.height + 6 + 10 + 6 + 6
    for k in [1 - 0.01 * i for i in range(60)]:
        if 250 + fixed + hgt(TRIO, 0.95 * k) + hgt(HAAGEN, 0.95 * k) <= 1675: break
    y = put(t1, 250) + 6
    y = put(t2, y) + 10
    y = put(TRIO, y, 0.95 * k) + 6
    fr.alpha_composite(ar, (int(W / 2 - ar.width / 2), int(y))); y += ar.height + 6
    y = put(HAAGEN, y, 0.95 * k) + 6
    y = put(t3, y)
    tout = OUT.replace('/videos/', '/thumbnails/表紙_').replace('.mp4', '.png')
    im_ = fr.convert('RGB'); im_.save(tout); im_.crop((0, 240, W, 1680)).save(tout.replace('.png', '_一覧の見え方.png')); print(tout, y); sys.exit()
if len(sys.argv) > 2 and sys.argv[2] == 'board':
    picks = [(0.0, 3.5, 2.0), (3.5, 7.0, 6.5)] + [(sg[0], sg[1], sg[0] + (sg[1] - sg[0]) * 0.7) for sg in segs[2:]]
    names = ['1. つかみ', '2. 親子の掛け合い', '3. 仕入れ開始', '4. 商品発見', '5. 仕入れ価格', '6. 売れる理由', '7. 販売結果', '8. 利益発表', '9. ミッション達成', '10. コメント誘導']
    tw, th = 300, 533
    bd = Image.new('RGB', (tw * 5 + 60, (th + 80) * 2 + 120), (250, 246, 248)); dd = ImageDraw.Draw(bd)
    ft = ImageFont.truetype('noto-900.ttf', 40); fs = ImageFont.truetype('noto-700.ttf', 22)
    dd.text((30, 30), '絵コンテ：' + {'A': 'ペコちゃんで、シャインマスカット代、稼いでみた！', 'B': 'ちいかわ わらしべ長者', 'C': 'おうちに眠ってない？ ちいかわ'}[VAR], font=ft, fill=(60, 40, 50))
    for i, (s0_, s1_, tt) in enumerate(picks):
        im_ = Image.fromarray(render_seg(segs[i], tt)).resize((tw, th))
        x = 10 + (i % 5) * (tw + 10); y = 110 + (i // 5) * (th + 80)
        bd.paste(im_, (x, y))
        dd.text((x + 4, y + th + 8), f'{names[i]}', font=fs, fill=(60, 40, 50))
        dd.text((x + 4, y + th + 40), f'{s0_:.1f}〜{s1_:.1f}秒', font=fs, fill=(150, 120, 130))
    bout = OUT.replace('/videos/', '/videos/絵コンテ_').replace('.mp4', '.jpg')
    bd.save(bout, quality=92); print(bout); sys.exit()
os.makedirs(os.path.dirname(OUT), exist_ok=True)
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                         '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                         '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo',
                         '-shortest', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                         '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
                         '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
n = int(TOTAL * FPS)
for i in range(n):
    t = i / FPS
    idx = next(k for k, s in enumerate(segs) if s[0] <= t < s[1] or k == len(segs) - 1)
    fr = render_seg(segs[idx], t).astype(np.float32)
    s0 = segs[idx][0]
    if idx > 0 and t - s0 < XF:
        a = (t - s0) / XF
        prev = render_seg(segs[idx - 1], t, no_tel=True).astype(np.float32)
        fr = prev * (1 - a) + fr * a
    proc.stdin.write(fr.astype(np.uint8).tobytes())
proc.stdin.close(); proc.wait()
print(OUT)
