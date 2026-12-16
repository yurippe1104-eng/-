# 嘘くさいリール（曲：嘘クセぇんだよ / 溝口UG を YouTube の 1:00.4 から入れる）
# 使い方: python3 嘘くさい_make_reel.py board | video
import sys, math, os, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../../..')
D = ROOT + '/company/data/嘘くさいリール/'
FONT = ROOT + '/company/字体帳/fonts/NotoSansJP-Black_ja.ttf'
FONTB = ROOT + '/company/字体帳/fonts/NotoSansJP-Bold_ja.ttf'
OUT = ROOT + '/company/videos/嘘くさい_自分の利益商品.mp4'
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

# ---- 場面の切り替え（曲の拍に合わせる。1拍 約0.465秒）----
B = 0.4645
T1, T2, T3, T4, T5, T6, T7, END = 0.0, 1.89, 3.60, 5.51, 10.40, 14.57, 16.43, 19.21
TOTAL = END + 8 * B   # 約22.9秒

# 文字（先に作っておく）
s1a = L('自分の利益商品'); s1b = L('見てたら…'); s1c = rich([('嘘くせぇ〜', 190, RED)], 14)
s2a = rich([('330円', 180, RED), ('で', 84, TXT)]); s2b = L('買ったキティが')
s3a = rich([('5,980円', 190, RED)], 14); s3b = L('で売れた'); s3c = rich([('嘘くせぇ〜ｗ', 110, DPINK)])
s4a = rich([('1,430円', 180, RED), ('の', 84, TXT)]); s4b = L('ピカチュウが'); s4c = rich([('しかも ', 70, TXT), ('初代の当時物', 84, DPINK)])
s5a = rich([('8,700円', 190, RED)], 14); s5b = L('で売れた'); s5c = rich([('いや盛ってるでしょｗ', 96, DPINK)]); s5d = rich([('…わたしが一番信じてない', 84, DPINK)])
s6a = L('でも、全部', 96); s6b = rich([('ほんとに', 110, TXT), ('売れた', 130, RED), ('の', 110, TXT)])
s7a = rich([('嘘みたいでしょ？', 120, DPINK)], 12); s7b = L('わたしも最初は', 90); s7c = L('そう思ってた', 90)

def ribbon():
    lines = [('フォローすると', 58), ('スキマ時間で ごほうび代を稼ぐ', 58), ('ヒントが届くよ', 70)]
    im = Image.new('RGBA', (980, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 60), (70, 60), (70, 340), (0, 340), (40, 200)], fill=(220, 60, 120))
    d.polygon([(980, 60), (910, 60), (910, 340), (980, 340), (940, 200)], fill=(220, 60, 120))
    d.rounded_rectangle((40, 30, 940, 370), 40, fill=DPINK)
    y = 60
    for t, s in lines:
        f = F(s); d.text((490, y), t, font=f, fill=WHITE, anchor='mt'); y += s + 40
    # ハート（字体にないので絵で描く）
    f = F(70); hx = 490 + f.getlength('ヒントが届くよ') / 2 + 18; hy = y - 70 - 40 + 22; r = 15
    d.ellipse((hx, hy, hx + 2 * r, hy + 2 * r), fill=WHITE); d.ellipse((hx + 2 * r - 4, hy, hx + 4 * r - 4, hy + 2 * r), fill=WHITE)
    d.polygon([(hx + 1, hy + r + 6), (hx + 4 * r - 5, hy + r + 6), (hx + 2 * r - 2, hy + 3.4 * r)], fill=WHITE)
    return im
RIB = ribbon()
def button():
    im = Image.new('RGBA', (700, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 20, 690, 180), 80, fill=(150, 10, 30)); d.rounded_rectangle((10, 6, 690, 166), 80, fill=RED)
    d.text((350, 86), '今すぐフォロー！', font=F(80), fill=WHITE, anchor='mm'); return im
BTN = button()

def frame(t):
    cv = BG.copy()
    if t < T2:      # つかみ：文字は0.55秒までに全部出す
        tops = [s1a, s1b, s1c]; y = TOP
        place(cv, s1a, W / 2, y, t, 0.0, 'none'); y += s1a.height + GAP
        place(cv, s1b, W / 2, y, t, 0.0, 'none'); y += s1b.height + GAP
        place(cv, s1c, W / 2, y, t, 0.55 - 0.18, 'bon'); y += s1c.height + GAP * 2
        hh = min(BOTTOM - y, 560); a = framed(kitty_sold, 440, hh); b = framed(pika_sold, 440, hh)
        place(cv, a, W / 2 - 230, y + (hh - a.height) / 2, t, 0.0, 'none')
        place(cv, b, W / 2 + 230, y + (hh - b.height) / 2, t, 0.0, 'none')
    elif t < T3:    # キティの仕入れ
        p = t - T2; y = TOP
        place(cv, s2a, W / 2, y, t, T2, 'drop'); y += s2a.height + GAP
        place(cv, s2b, W / 2, y, t, T2 + 0.08, 'drop'); y += s2b.height + GAP * 2
        img = framed(slow_zoom(kitty_shop, p / (T3 - T2), 1.0, 1.3, 0.52, 0.45), 940, BOTTOM - y)
        place(cv, img, W / 2, y + (BOTTOM - y - img.height) / 2, t, T2, 'bon')
    elif t < T4:    # キティ売れた（嘘くせぇんだよ②）
        p = t - T3; y0, y1 = photo_area([s3a, s3b], [s3c])
        img = framed(kitty_sold, 900, y1 - y0)
        place(cv, img, W / 2, y0 + (y1 - y0 - img.height) / 2, t, T3, 'bon')
        y = TOP; place(cv, s3a, W / 2, y, t, T3, 'bon'); y += s3a.height + GAP
        place(cv, s3b, W / 2, y, t, T3 + 0.1, 'drop')
        place(cv, s3c, W / 2, BOTTOM - s3c.height, t, T3 + 2 * B, 'drop')
        confetti(cv, p); flash(cv, p)
    elif t < T5:    # ピカチュウの仕入れ（棚の全体からグーッと寄る）
        p = t - T4; y = TOP
        place(cv, s4a, W / 2, y, t, T4, 'drop'); y += s4a.height + GAP
        place(cv, s4b, W / 2, y, t, T4 + 0.08, 'drop'); y += s4b.height + GAP * 2
        y1 = BOTTOM - s4c.height - GAP * 2
        img = framed(slow_zoom(pika_shop, p / (T5 - T4), 1.0, 1.35, 0.47, 0.5), 940, y1 - y)
        place(cv, img, W / 2, y + (y1 - y - img.height) / 2, t, T4, 'bon')
        place(cv, s4c, W / 2, BOTTOM - s4c.height, t, T4 + 5 * B, 'flip')
    elif t < T6:    # ピカチュウ売れた（嘘くせぇぇんだよ③）
        p = t - T5; y0, y1 = photo_area([s5a, s5b], [s5c])
        img = framed(pika_sold, 900, y1 - y0)
        place(cv, img, W / 2, y0 + (y1 - y0 - img.height) / 2, t, T5, 'bon')
        y = TOP; place(cv, s5a, W / 2, y, t, T5, 'bon'); y += s5a.height + GAP
        place(cv, s5b, W / 2, y, t, T5 + 0.1, 'drop')
        if t < T5 + 6 * B: place(cv, s5c, W / 2, BOTTOM - s5c.height, t, T5 + 3 * B, 'drop')
        else: place(cv, s5d, W / 2, BOTTOM - s5c.height + (s5c.height - s5d.height) / 2, t, T5 + 6 * B, 'flip')
        confetti(cv, p); flash(cv, p)
    elif t < T7:    # でも全部ほんとに売れたの
        y = TOP; place(cv, s6a, W / 2, y, t, T6, 'drop'); y += s6a.height + GAP
        place(cv, s6b, W / 2, y, t, T6 + B, 'bon'); y += s6b.height + GAP * 2
        hh = BOTTOM - y; a = framed(kitty_sold, 450, hh); b = framed(pika_sold, 450, hh)
        place(cv, a, W / 2 - 240, y + (hh - a.height) / 2, t, T6, 'bon')
        place(cv, b, W / 2 + 240, y + (hh - b.height) / 2, t, T6 + 0.12, 'bon')
    elif t < END:   # 最後の一言（A案）
        hs = stack_heights([s7a, s7b, s7c]) + GAP * 2; y = (TOP + BOTTOM) / 2 - hs / 2
        place(cv, s7a, W / 2, y, t, T7, 'drop'); y += s7a.height + GAP * 3
        place(cv, s7b, W / 2, y, t, T7 + 2 * B, 'drop'); y += s7b.height + GAP
        place(cv, s7c, W / 2, y, t, T7 + 2 * B + 0.1, 'drop')
    else:           # フォロー
        p = t - END; y = 650
        place(cv, RIB, W / 2, y, t, END, 'drop')
        sc = 1 + 0.07 * max(0, math.sin(p * 2 * math.pi / (2 * B))) if p > 0.4 else 1
        place(cv, BTN, W / 2, y + RIB.height + 60, t, END + 0.25, 'bon', zoom=sc)
    return cv.convert('RGB')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'board'
    if mode == 'board':
        pts = [(1.6, 'つかみ 0秒〜'), (3.3, 'キティ仕入れ 1.9秒〜'), (5.2, 'キティ売れた 3.6秒〜'), (6.8, 'ピカ仕入れ 5.5秒〜'), (9.5, 'しかも初代'),
               (12.0, 'ピカ売れた 10.4秒〜'), (14.2, '一番信じてない'), (16.2, 'でも全部 14.6秒〜'), (18.9, '最後の一言 16.4秒〜'), (21.5, 'フォロー 19.2秒〜')]
        tw, th = 360, 640; cols = 5
        bd = Image.new('RGB', (tw * cols + 20 * (cols + 1), (th + 70) * 2 + 20), (250, 250, 250)); dd = ImageDraw.Draw(bd)
        for i, (t, lab) in enumerate(pts):
            x = 20 + (i % cols) * (tw + 20); y = 20 + (i // cols) * (th + 70)
            bd.paste(frame(t).resize((tw, th)), (x, y + 50)); dd.text((x, y + 5), lab, font=F(30, True), fill=(60, 60, 60))
        out = ROOT + '/company/videos/嘘くさい_絵コンテ.png'; os.makedirs(os.path.dirname(out), exist_ok=True); bd.save(out); print(out)
    else:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * FPS)):
            pr.stdin.write(frame(i / FPS).tobytes())
        pr.stdin.close(); pr.wait(); print(OUT)
