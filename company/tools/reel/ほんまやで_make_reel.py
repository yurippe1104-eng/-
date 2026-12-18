# 替え歌リール「ほんまやで」（A案：パート編）— PVっぽい色（暗い暖色のステージ＋光る輪＋パステル）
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
REC0 = 17.042  # 録画の何秒から曲を使うか（試し：YouTube 約0:54.0 の小節の頭から。社長に確認してずらす）

# PVの色
CREAM, SALMON, MUSTARD, MINT = (250, 236, 210), (245, 150, 125), (255, 205, 70), (120, 205, 190)
ORANGE, BROWN, NUMRED = (240, 140, 40), (55, 25, 10), (255, 80, 45)
TOP, BOTTOM, SIDE = 300, 1600, 100

BEAT = 0.4225          # 録画から測ったテンポ（約142）
BAR = BEAT * 4
KICK_BEAT = 4          # 決めゼリフが出る拍（「ほんまやで」の位置がわかったら合わせる）
PAIR_BEATS = 8

# 種類: m=ふつう(クリーム) s=小さい n=数字(赤橙) N=特大の数字
STYLE = {'m': (F_K, 100, CREAM), 's': (F_K, 76, CREAM), 'n': (F_K, 128, NUMRED), 'N': (F_K, 200, NUMRED)}
PAIRS = [
    ([([('月', 'm'), ('5万', 'n'), ('でええなら', 'm')], 0), ([('パートでええやん', 'm')], 2)], 'ほんま\nやで！', MUSTARD, 'tsukkomi'),
    ([([('独学で', 'm'), ('5万', 'n')], 0), ([('時給にしたら', 's')], 1.5), ([('520円', 'N')], 2.5)], 'なんで\nやねん！', SALMON, 'tsukkomi'),
    ([([('午前だけパートで', 'm')], 0), ([('5万', 'n'), ('こえるで', 'm')], 2)], 'ほんま\nやで！', MUSTARD, 'tsukkomi'),
    ([([('それでもやってみたい', 'm')], 0), ([('あんた向いてるかもな', 'm')], 2)], 'しらん\nけど！', MINT, 'tsukkomi'),
]
T_END = len(PAIRS) * PAIR_BEATS * BEAT
TOTAL = T_END + 3.2


def text_img(t, path, size, color, stroke=10, sc=BROWN, shadow=True):
    f = ImageFont.truetype(path, size)
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    b = d0.textbbox((0, 0), t, font=f, stroke_width=stroke)
    off = int(size * 0.07) if shadow else 0
    im = Image.new('RGBA', (b[2] - b[0] + 8 + off, b[3] - b[1] + 8 + off), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if shadow:  # レトロな影（ずらした茶色）
        d.text((4 - b[0] + off, 4 - b[1] + off), t, font=f, fill=BROWN, stroke_width=stroke, stroke_fill=BROWN)
    d.text((4 - b[0], 4 - b[1]), t, font=f, fill=color, stroke_width=stroke, stroke_fill=sc)
    return im


def line_img(parts):
    ims = [text_img(t, *STYLE[k]) for t, k in parts]
    gap = 10
    w = sum(i.width for i in ims) + gap * (len(ims) - 1)
    h = max(i.height for i in ims)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    x = 0
    for i in ims:
        im.alpha_composite(i, (x, h - i.height)); x += i.width + gap
    mw = W - 2 * SIDE
    if im.width > mw:
        r = mw / im.width
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    return im


def kicker_img(t, color, kind=None):
    if kind == 'tsukkomi':  # カクカクの字＋ななめ＝ツッコミ
        ls = [text_img(x, F_TK, 230, color, stroke=18, sc=BROWN) for x in t.split('\n')]
        im = Image.new('RGBA', (max(l.width for l in ls) + 60, sum(l.height for l in ls) - 30), (0, 0, 0, 0))
        y = 0
        for i, l in enumerate(ls):  # 2行目は少し右にずらして勢いを出す
            im.alpha_composite(l, (i * 60, y)); y += l.height - 30
        sh = 0.22
        im = im.transform((im.width + int(im.height * sh), im.height), Image.AFFINE,
                          (1, sh, -im.height * sh, 0, 1, 0), resample=Image.BICUBIC)
        im = im.rotate(4, expand=True, resample=Image.BICUBIC)
    else:
        im = text_img(t, F_K, 190, color, stroke=16, sc=BROWN)
    mw = W - 2 * SIDE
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


# ---------- 部品 ----------
PRE = []
for rows, kick, kc, *kind in PAIRS:
    imgs = [(line_img(p), b) for p, b in rows]
    ki = kicker_img(kick, kc, kind[0] if kind else None)
    gap = 30
    hh = sum(i.height for i, _ in imgs) + gap * (len(imgs) - 1) + 60 + ki.height
    y = TOP + ((BOTTOM - TOP) - hh) // 2
    ys = []
    for i, _ in imgs:
        ys.append(y); y += i.height + gap
    PRE.append((imgs, ys, ki, y + 30))


def band(t, size=64):
    ti = text_img(t, F_K, size, BROWN, stroke=0, shadow=False)
    im = Image.new('RGBA', (ti.width + 80, ti.height + 44), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=MUSTARD + (255,))
    im.alpha_composite(ti, (40, 22))
    return im


END_BAND = band('フォローして ゆっくり考えてね')


def frame(t):
    im = background(t)
    shake = 0
    if t >= T_END:
        k = t - T_END
        s = 1 + 0.6 * max(0, 1 - k / 0.25) ** 2
        b2 = END_BAND.resize((int(END_BAND.width * s), int(END_BAND.height * s)), Image.LANCZOS)
        im.alpha_composite(b2, ((W - b2.width) // 2, 900 - b2.height // 2))
        return im.convert('RGB')
    pi = int(t // (PAIR_BEATS * BEAT))
    k = t - pi * PAIR_BEATS * BEAT
    imgs, ys, ki, ky = PRE[pi]
    for (li, b), y in zip(imgs, ys):
        a = k - b * BEAT
        if a < 0:
            continue
        if any(ch.isdigit() for ch in ''):
            pass
        sc = 1 + 0.5 * max(0, 1 - a / 0.2) ** 2  # ボーン
        l2 = li.resize((int(li.width * sc), int(li.height * sc)), Image.LANCZOS)
        im.alpha_composite(l2, ((W - l2.width) // 2, y + (li.height - l2.height) // 2))
    a = k - KICK_BEAT * BEAT
    if a >= 0:  # 決めゼリフ：特大でポン＋ドンッと揺れる
        sc = 1 + 0.9 * max(0, 1 - a / 0.18) ** 2
        k2 = ki.resize((int(ki.width * sc), int(ki.height * sc)), Image.LANCZOS)
        im.alpha_composite(k2, ((W - k2.width) // 2, ky + (ki.height - k2.height) // 2))
        if 0.15 <= a < 0.35:
            shake = int(16 * math.sin(a * 90) * (0.35 - a) / 0.2)
    if shake:
        im = im.transform(im.size, Image.AFFINE, (1, 0, 0, 0, 1, shake))
    return im.convert('RGB')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'board':
        times = [i * PAIR_BEATS * BEAT + (KICK_BEAT + 2) * BEAT for i in range(len(PAIRS))] + [T_END + 0.6]
        labels = [f'{i + 1}. 決めゼリフ' for i in range(len(PAIRS))] + ['5. 最後']
        tw, th = 324, 576
        bd = Image.new('RGB', (len(times) * (tw + 20) + 20, th + 80), (255, 255, 255))
        dd = ImageDraw.Draw(bd)
        lf = ImageFont.truetype(F_B, 30)
        for i, (t, lb) in enumerate(zip(times, labels)):
            x = 20 + i * (tw + 20)
            bd.paste(frame(t).resize((tw, th), Image.LANCZOS), (x, 60))
            dd.text((x, 14), lb, font=lf, fill=(60, 60, 60))
        bd.save(BOARD); print(BOARD)
    else:
        n = int(TOTAL * FPS)
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest',
                              '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-c:a', 'aac', OUT], stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait(); print(OUT)
        if SONG:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT, '-ss', str(REC0), '-t', str(TOTAL), '-i', SONG,
                            '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'afade=t=out:st={TOTAL - 0.8}:d=0.8',
                            '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT_M], check=True)
            print(OUT_M)
