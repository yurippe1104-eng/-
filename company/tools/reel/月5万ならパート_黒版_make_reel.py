# 「月5万円でいいなら、パートの方がいいです」リール 黒版（衝撃の事実ふう・暗い感じ）
# 使い方: python3 月5万ならパート_黒版_make_reel.py board  → 絵コンテ
#         python3 月5万ならパート_黒版_make_reel.py        → 動画
import sys, subprocess, math
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FD = '/home/user/-/company/字体帳/fonts/'
F_B = FD + 'NotoSansJP-Bold_ja.ttf'
F_K = FD + 'NotoSansJP-Black_ja.ttf'
OUT = '/home/user/-/company/videos/月5万ならパートの方がいい_黒版.mp4'
BOARD = '/home/user/-/company/videos/月5万ならパートの方がいい_黒版_絵コンテ.png'

BROWN, RED, PINK, WHITE = (225, 225, 225), (255, 35, 35), (255, 255, 255), (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (150, 150, 150)
# 文字を置いてよい範囲（端に置かない・Instagramのボタンに重ねない）
TOP, BOTTOM, SIDE = 300, 1600, 100

# 種類: s=小さい茶 m=中くらいの茶 p=ピンク b=赤い数字 h=特大の赤い数字
STYLE = {'s': (F_B, 66, BROWN), 'm': (F_K, 84, BROWN), 'p': (F_K, 104, PINK),
         'b': (F_K, 130, RED), 'h': (F_K, 210, RED),
         'M': (F_K, 112, BROWN), 'P': (F_K, 140, PINK), 'r': (F_K, 72, RED)}  # M・P＝つかみ用の大きい字
BOOM = ('b', 'h')

# 場面: (開始, 終わり, [(行の中身, 出る時間(場面の頭から))])
#   行の中身 = [(文字, 種類), ...]
SCENES = [
    (0.0, 2.3, [([('衝撃の事実', 'r')], 0.0), ([('月5万円で', 'M')], 0.15), ([('いいなら', 'M')], 0.25),
                ([('パートの方が', 'P')], 0.4), ([('いいです', 'P')], 0.5)]),
    (2.3, 5.3, [([('時給', 's'), ('1,500円', 'b')], 0.0),
                ([('×', 's'), ('午前だけ', 'm'), ('3時間', 'm')], 0.5),
                ([('×', 's'), ('週', 'm'), ('3', 'b'), ('日', 'm')], 1.0)]),
    (5.3, 8.1, [([('4週で', 'm')], 0.0), ([('54,000円', 'h')], 0.25),
                ([('月5万円こえ！', 'p')], 0.8)]),
    (8.1, 10.6, [([('しかも', 's')], 0.0), ([('午後は', 'm')], 0.15),
                 ([('子どもと過ごせる', 'p')], 0.4)]),
    (10.6, 14.1, [([('独学せどりで', 'm')], 0.0), ([('5万円', 'b'), ('稼ぐなら', 'm')], 0.3),
                  ([('9時〜15時 × 週4日', 's')], 1.0), ([('＝', 's'), ('96時間', 'b')], 1.5)]),
    (14.1, 16.9, [([('時給にすると', 'm')], 0.0), ([('約520円', 'h')], 0.3)]),
    (16.9, 19.7, [([('しかも', 's')], 0.0), ([('ガソリン代・梱包の時間は', 'm')], 0.2),
                  ([('入ってません', 'p')], 0.6)]),
    (19.7, 22.5, [([('月5万円でいいなら', 'm')], 0.0), ([('パートで', 'P')], 0.35),
                  ([('十分です', 'P')], 0.5)]),
    (22.5, 25.7, [([('それでも', 's')], 0.0), ([('“自分でやってみたい”なら', 'm')], 0.3),
                  ([('確かめてから', 'p')], 0.9), ([('決めてね', 'p')], 1.05)]),
]
END = (25.7, 29.2)
QUESTION = (2.3, 12.3, 'あなたのパートの時給は？ コメントで教えてね')
NOTE = (2.3, 22.5, '時給1,500円・4週で計算')
TOTAL = END[1]


def font(path, size):
    return ImageFont.truetype(path, size)


def heart_img(size, color, stroke=8):
    s2 = size + stroke * 2
    im = Image.new('RGBA', (s2, s2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    def hp(d, cx, cy, r, fill):
        d.ellipse((cx - 2 * r, cy - 1.4 * r, cx, cy + 0.6 * r), fill=fill)
        d.ellipse((cx, cy - 1.4 * r, cx + 2 * r, cy + 0.6 * r), fill=fill)
        d.polygon([(cx - 1.95 * r, cy - 0.1 * r), (cx + 1.95 * r, cy - 0.1 * r), (cx, cy + 2.1 * r)], fill=fill)
    c = s2 / 2
    hp(d, c, c - size * 0.05, size * 0.3 + stroke * 0.5, WHITE)
    hp(d, c, c - size * 0.05, size * 0.3, color)
    return im


def text_img(t, path, size, color, stroke=8):
    if t.endswith('♡'):
        a = text_img(t[:-1], path, size, color, stroke) if t[:-1] else None
        h = heart_img(int(size * 0.8), color, stroke)
        if a is None:
            return h
        im = Image.new('RGBA', (a.width + h.width + 4, max(a.height, h.height)), (0, 0, 0, 0))
        im.alpha_composite(a, (0, im.height - a.height))
        im.alpha_composite(h, (a.width + 4, (im.height - h.height) // 2 + int(size * 0.06)))
        return im
    f = font(path, size)
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    b = d0.textbbox((0, 0), t, font=f, stroke_width=stroke)
    im = Image.new('RGBA', (b[2] - b[0] + 4, b[3] - b[1] + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2 - b[0], 2 - b[1]), t, font=f, fill=color,
                            stroke_width=stroke, stroke_fill=BLACK)
    return im


def line_img(parts):
    """1行を作る。数字は大きく赤、説明は小さく茶色。下をそろえる"""
    ims = []
    for t, k in parts:
        p, s, c = STYLE[k]
        ims.append(text_img(t, p, s, c))
    gap = 14
    w = sum(i.width for i in ims) + gap * (len(ims) - 1)
    h = max(i.height for i in ims)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    x = 0
    for i in ims:
        im.alpha_composite(i, (x, h - i.height))
        x += i.width + gap
    maxw = W - 2 * SIDE - 80
    if im.width > maxw:  # 横にはみ出すときは小さくする
        r = maxw / im.width
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    return im


def background():
    import numpy as np
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.6)) ** 2)
    v = np.clip(34 - 30 * dist, 4, 34)
    rng = np.random.default_rng(1)
    v = v + rng.normal(0, 3, v.shape)  # ざらっとした質感
    arr = np.clip(np.stack([v, v, v * 1.05], -1), 0, 255).astype('uint8')
    return Image.fromarray(arr)


def background_old():
    im = Image.new('RGB', (W, H), (255, 236, 243))
    d = ImageDraw.Draw(im)
    for yy in range(0, H + 120, 120):
        off = 60 if (yy // 120) % 2 else 0
        for xx in range(-60, W + 120, 120):
            d.ellipse((xx + off - 16, yy - 16, xx + off + 16, yy + 16), fill=(255, 212, 228))
    return im


def card(w, h):
    im = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 18, w + 12, h + 18), radius=56, fill=(0, 0, 0, 50))
    d.rounded_rectangle((6, 6, w + 6, h + 6), radius=40, fill=(22, 22, 24, 235),
                        outline=(90, 0, 0), width=4)
    return im


def band(t, size=46):
    ti = text_img(t, F_B, size, WHITE, stroke=0)
    im = Image.new('RGBA', (ti.width + 70, ti.height + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1),
                                         radius=im.height // 2, fill=(140, 0, 0, 255))
    im.alpha_composite(ti, (35, 20))
    return im


def ease_back(x):
    x = max(0.0, min(1.0, x))
    c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


# ---------- 部品を先に作る ----------
BG = background()
PRE = []
for s0, s1, rows in SCENES:
    imgs = [(line_img(parts), t, parts[-1][1] in BOOM or any(k == 'h' for _, k in parts)) for parts, t in rows]
    gap = 34
    hh = sum(i.height for i, _, _ in imgs) + gap * (len(imgs) - 1)
    cw = W - 2 * SIDE
    ch = hh + 140
    cy0 = TOP + 210 + ((BOTTOM - 120) - (TOP + 210) - ch) // 2  # 上の質問の帯と下の注意の間の真ん中
    ys, y = [], cy0 + 70
    for i, _, _ in imgs:
        ys.append(y)
        y += i.height + gap
    PRE.append((s0, s1, imgs, ys, card(cw, ch), cy0))
Q_IM = band(QUESTION[2])
N_IM = text_img(NOTE[2], F_B, 38, GRAY, stroke=6)


def end_frame(t):
    im = BG.copy().convert('RGBA')
    k = t - END[0]
    rib = band('フォローして ゆっくり考えてね', 64)
    im.alpha_composite(rib, ((W - rib.width) // 2, 720))
    # 「今すぐフォロー！」ボタン（ドクドク）
    s = 1.0 + 0.06 * max(0, math.sin(k * 2 * math.pi * 1.4))
    bt = text_img('今すぐフォロー！', F_K, 80, WHITE, stroke=0)
    bw, bh = bt.width + 140, bt.height + 80
    btn = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    ImageDraw.Draw(btn).rounded_rectangle((0, 0, bw - 1, bh - 1), radius=bh // 2, fill=RED + (255,))
    btn.alpha_composite(bt, (70, 40))
    btn = btn.resize((int(bw * s), int(bh * s)), Image.LANCZOS)
    im.alpha_composite(btn, ((W - btn.width) // 2, 1000 - btn.height // 2))
    return im.convert('RGB')


def frame(t):
    if t >= END[0]:
        return end_frame(t)
    im = BG.copy().convert('RGBA')
    if QUESTION[0] <= t < QUESTION[1]:
        im.alpha_composite(Q_IM, ((W - Q_IM.width) // 2, TOP))
    if NOTE[0] <= t < NOTE[1]:
        im.alpha_composite(N_IM, ((W - N_IM.width) // 2, BOTTOM - 70))
    for s0, s1, imgs, ys, cd, cy0 in PRE:
        if not (s0 <= t < s1):
            continue
        k = t - s0
        cs = 0.92 + 0.08 * min(1, k / 0.15)
        c2 = cd.resize((int(cd.width * cs), int(cd.height * cs)), Image.LANCZOS)
        im.alpha_composite(c2, ((W - c2.width) // 2, cy0 + (cd.height - c2.height) // 2))
        for (li, t0, boom), y in zip(imgs, ys):
            a = k - t0
            if a < 0:
                continue
            if boom:  # ボーン：大きく出てドンッと止まる
                sc = 1.0 + 0.7 * max(0, 1 - a / 0.22) ** 2
                l2 = li.resize((int(li.width * sc), int(li.height * sc)), Image.LANCZOS)
                im.alpha_composite(l2, ((W - l2.width) // 2, y + (li.height - l2.height) // 2))
            else:  # 上から落ちてポヨン
                dy = int(-110 * (1 - ease_back(a / 0.3)))
                im.alpha_composite(li, ((W - li.width) // 2, y + dy))
    sh = 0
    for s0, s1, imgs, ys, cd, cy0 in PRE:
        if s0 <= t < s1:
            for li, t0, boom in imgs:
                a = t - s0 - t0
                if boom and 0.18 <= a < 0.36:
                    sh = int(14 * math.sin(a * 90) * (0.36 - a) / 0.18)
    if sh:
        im = im.transform(im.size, Image.AFFINE, (1, 0, 0, 0, 1, sh))
    return im.convert('RGB')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'board':
        times = [s1 - 0.05 for s0, s1, *_ in SCENES] + [END[0] + 0.3]
        labels = [f'{s0:.1f}〜{s1:.1f}秒' for s0, s1, _ in SCENES] + [f'{END[0]:.1f}〜{END[1]:.1f}秒']
        tw, th = 324, 576
        cols = 5
        rows = math.ceil(len(times) / cols)
        bd = Image.new('RGB', (cols * (tw + 20) + 20, rows * (th + 80) + 20), (255, 255, 255))
        dd = ImageDraw.Draw(bd)
        lf = font(F_B, 30)
        for i, (t, lb) in enumerate(zip(times, labels)):
            x, y = 20 + (i % cols) * (tw + 20), 20 + (i // cols) * (th + 80)
            bd.paste(frame(t).resize((tw, th), Image.LANCZOS), (x, y + 50))
            dd.text((x, y + 8), f'{i + 1}. {lb}', font=lf, fill=(60, 60, 60))
        bd.save(BOARD)
        print(BOARD)
    else:
        n = int(TOTAL * FPS)
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                              '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                              '-pix_fmt', 'yuv420p', '-crf', '18', OUT], stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait()
        print(OUT)
