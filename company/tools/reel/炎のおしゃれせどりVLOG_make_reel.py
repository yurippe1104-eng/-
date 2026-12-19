# 試作：「間違えて せどりアプリに課金したので おしゃれせどりVLOGを作ってみました」
# 今までのリールの映像を切り出し、全部の場面に大げさな炎＋ローマ字の名前をつける面白系リール。
# 使い方: python3 炎のおしゃれせどりVLOG_make_reel.py [board]
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS = 1080, 1920, 30
V = '/home/user/-/company/videos/'
OUT = V + '面白系_炎のおしゃれせどりVLOG_試作.mp4'
SERIF = '/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf'
JP = '/home/user/-/company/字体帳/fonts/NotoSansJP-Black_ja.ttf'
END_SRC = (V + 'ペコちゃんでシャインマスカット代稼いでみた_20秒.mp4', 17.8)   # いつものフォロー画面

# ---------- 素材の切り出し ----------
def grab(name, t, y0=0.0, y1=0.6, n=1, step=1 / FPS):
    """動画 name の t 秒から n コマ。下のテロップが入らないよう y0〜y1 の高さだけ使って 9:16 に広げる"""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', V + name + '.mp4', '-frames:v', str(n),
                          '-vf', f'fps={1/step}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    sw, sh = 1080, 1920
    frs = np.frombuffer(raw, np.uint8).reshape(-1, sh, sw, 3)
    out = []
    for f in frs:
        im = Image.fromarray(f).crop((0, int(sh * y0), sw, int(sh * y1)))
        s = max(W / im.width, H / im.height)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        l, t_ = (im.width - W) // 2, (im.height - H) // 2
        out.append(im.crop((l, t_, l + W, t_ + H)))
    return out

def clip(name, t, dur, y0=0.0, y1=0.6, slow=1.0):
    """dur 秒ぶんの動き（slow<1 でゆっくり）。足りなければ最後のコマで止める"""
    n = int(dur * FPS)
    frs = grab(name, t, y0, y1, n=max(2, int(n * slow) + 1))
    return [frs[min(len(frs) - 1, int(i * slow))] for i in range(n)]

# ---------- 炎 ----------
rng = np.random.default_rng(7)
FW, FH = W // 2, H // 2          # 炎は半分の大きさで計算して広げる（速くするため）

def tex(h, w, octaves=5, stretch=3):
    out = np.zeros((h, w))
    for o in range(octaves):
        s = 2 ** (o + 2)
        g = rng.random((max(2, s * h // (w * stretch)) + 2, s + 2))
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += np.asarray(im, float) / 255 / (2 ** o)
    return out / out.max()

T1 = tex(FH * 3, FW)                 # 縦長（上に流して炎がゆらめく）
T2 = tex(FH * 3, FW, stretch=1)
YY = np.arange(FH)[:, None] / FH * H; XX = np.arange(FW)[None, :] / FW * W

def fire(fi, cy, ry, strength):
    o1 = (fi * 14) % (FH * 2); o2 = (fi * 9) % (FH * 2)
    n = T1[FH * 2 - o1: FH * 3 - o1] if o1 else T1[FH * 2:]
    n2 = T2[FH * 2 - o2: FH * 3 - o2] if o2 else T2[FH * 2:]
    n = n[:FH]; n2 = n2[:FH]
    d = ((XX - W / 2) / (W * 0.78)) ** 2 + ((YY - cy) / (ry * 1.3)) ** 2
    up = np.clip((cy - YY) / (ry * 4), 0, 1)
    core = np.clip(1.15 - d - up * 0.6, 0, 1) * (0.25 + 1.2 * n * n2 ** 0.7)
    edge = np.clip(1.0 - ((YY - H * 0.5) / (H * 0.62)) ** 2, 0, 1) * n ** 2.6 * 0.9
    m = np.clip((core + edge) * 1.45 * strength - 0.3, 0, 1)
    rgb = np.dstack([np.clip(m * 2.8, 0, 1), np.clip(m * 1.9 - 0.45, 0, 1), np.clip(m * 2.6 - 2.1, 0, 1)])
    a = np.clip(m * 1.6, 0, 1)
    rgba = (np.dstack([rgb, a]) * 255).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA').resize((W, H), Image.BILINEAR)

# ---------- 文字 ----------
def text_layer(lines, font, fill, glow, gap=20):
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    boxes = [d0.textbbox((0, 0), s, font=font, stroke_width=4) for s in lines]
    tw = max(b[2] - b[0] for b in boxes) + 120
    th = sum(b[3] - b[1] for b in boxes) + gap * (len(lines) - 1) + 120
    gl = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); tx = gl.copy()
    y = 60
    for s, b in zip(lines, boxes):
        x = (tw - (b[2] - b[0])) // 2 - b[0]
        ImageDraw.Draw(gl).text((x, y - b[1]), s, font=font, fill=glow + (255,), stroke_width=16, stroke_fill=glow + (255,))
        ImageDraw.Draw(tx).text((x, y - b[1]), s, font=font, fill=fill + (255,), stroke_width=4, stroke_fill=(255, 225, 130, 255))
        y += b[3] - b[1] + gap
    gl = gl.filter(ImageFilter.GaussianBlur(20))
    out = Image.alpha_composite(gl, gl); return Image.alpha_composite(out, tx)

def en(word, size=200):   # 英語（ローマ字）：斜めの明朝っぽい字・こげ茶の赤
    return text_layer([word], ImageFont.truetype(SERIF, size), (105, 8, 8), (255, 150, 20))

def jp(lines, size=100):  # 日本語：太いゴシックを炎の色で
    return text_layer(lines, ImageFont.truetype(JP, size), (255, 242, 130), (255, 55, 0), gap=28)

def num(lines, size=130):  # 最後の真面目な数字：赤
    return text_layer(lines, ImageFont.truetype(JP, size), (230, 20, 30), (255, 255, 255), gap=30)

# ---------- 場面 ----------
def dim(frs, k=0.55, blur=0):
    out = []
    for f in frs:
        if blur: f = f.filter(ImageFilter.GaussianBlur(blur))
        out.append(ImageEnhance.Brightness(f).enhance(k))
    return out

def black(dur):
    return [Image.new('RGB', (W, H), (10, 6, 4))] * int(dur * FPS)

def scenes():
    k, p, pk, sm = 'キティ_オフハウス330円_リール', 'プラズマクラスター_2090円_リール', 'ピカチュウ_ブックオフ1430円_リール', 'シャインマスカット代稼いでみた'
    return [
        # (背景のコマ, 文字, 炎の中心y, 炎の強さ)
        (dim(clip(k, 1.2, 1.4), 0.5, 8), jp(['間違えて', 'せどりアプリに']), 860, 1.0),
        (dim(clip(pk, 2.3, 1.2), 0.45, 8), jp(['課金したので']), 860, 1.0),
        (black(1.0), jp(['この度……'], 90), 860, 0.6),
        (dim(clip(sm, 4.2, 1.6), 0.5, 6), jp(['おしゃれ', 'せどりVLOGを', '作ってみました'], 92), 860, 1.0),
        (clip(k, 1.5, 1.0, slow=0.7), en('Junk'), 860, 1.0),
        (clip(k, 11.0, 1.0, slow=0.7), en('Kitty'), 860, 1.0),
        (clip(pk, 4.2, 1.0, slow=0.7), en('Pikachu'), 860, 1.0),
        (clip(pk, 9.4, 1.0, 0.0, 0.62, slow=0.7), en('Aka Tag', 180), 860, 1.0),
        (clip(sm, 4.8, 1.0, slow=0.7), en('Peko-chan', 165), 860, 1.0),
        (clip(sm, 21.0, 1.2, 0.24, 0.56, slow=0.7), en('Shine Muscat', 140), 860, 1.2),
        (clip(p, 3.0, 1.2, 0.2, 0.62, slow=0.7), en('Denkyu?', 190), 860, 1.1),
        (clip(p, 14.5, 1.0, 0.05, 0.55), en('Ureta!!', 200), 860, 1.2),
        (black(2.2), num(['2,090円', '↓', '12,800円'], 140), 860, 0.0),
        (black(1.5), jp(['ちなみに', '課金は 間違いです'], 90), 860, 0.8),
    ]

def ease_pop(dt):
    """ドンッと大きく出て縮む（0.18秒）"""
    if dt < 0: return None
    if dt < 0.18: return 1.6 - 0.6 * (dt / 0.18) ** 0.6
    return 1.0

def compose(bg, tl, fi, dt, cy, strength):
    fr = bg.convert('RGBA')
    if strength > 0:
        burst = 1.0 + 0.6 * max(0, 1 - dt / 0.3)             # 出た瞬間はボッと強く
        fr = Image.alpha_composite(fr, fire(fi, cy, 210, strength * burst))
    sc = ease_pop(dt)
    if sc:
        el = tl.resize((int(tl.width * sc), int(tl.height * sc)), Image.LANCZOS)
        if el.width > W - 60:
            r = (W - 60) / el.width; el = el.resize((int(el.width * r), int(el.height * r)), Image.LANCZOS)
        shake = int(18 * max(0, 1 - dt / 0.25)) * (1 if fi % 2 else -1)   # ドンッと揺れる
        fr.alpha_composite(el, ((W - el.width) // 2 + shake, cy - el.height // 2))
    fr = fr.convert('RGB')
    if dt < 0.08:   # 白く光る
        fr = Image.blend(fr, Image.new('RGB', (W, H), (255, 240, 200)), 0.55 * (1 - dt / 0.08))
    return fr

def end_frames():
    f, t = END_SRC
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', f, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    return [Image.fromarray(a) for a in np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)]

def main():
    sc = scenes()
    if len(sys.argv) > 1 and sys.argv[1] == 'board':
        tw, th = 216, 384
        board = Image.new('RGB', (tw * 7 + 8 * 8, th * 2 + 24), 'white')
        for i, (bgs, tl, cy, st) in enumerate(sc):
            im = compose(bgs[len(bgs) // 2], tl, 40 + i * 5, 0.5, cy, st)
            board.paste(im.resize((tw, th)), (8 + (i % 7) * (tw + 8), 8 + (i // 7) * (th + 8)))
        board.save(V + '絵コンテ_面白系_炎のおしゃれせどりVLOG_試作.jpg', quality=90); return
    SILENT = OUT.replace('.mp4', '_音なし.mp4')
    if not (len(sys.argv) > 1 and sys.argv[1] == 'sound'):   # sound: 映像はそのまま、音だけ作り直す
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'medium',
                              '-movflags', '+faststart', SILENT], stdin=subprocess.PIPE)
        fi = 0
        for bgs, tl, cy, st in sc:
            for j, bg in enumerate(bgs):
                p.stdin.write(compose(bg, tl, fi, j / FPS, cy, st).tobytes()); fi += 1
        for fr in end_frames():
            p.stdin.write(fr.tobytes()); fi += 1
        p.stdin.close(); p.wait()
    make_sound(sc, SILENT)

def make_sound(sc, silent):
    """文字が出るたびに炎のバホーン。数字の場面はドンッ。炎の場面の後ろはずっとパチパチ"""
    import importlib.util, os
    spec = importlib.util.spec_from_file_location('fx', os.path.join(os.path.dirname(os.path.abspath(__file__)), '炎の効果音.py'))
    fx = importlib.util.module_from_spec(spec); spec.loader.exec_module(fx)
    total = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', silent],
                                 capture_output=True, text=True).stdout)
    t = 0.0; events = []; beds = []
    big = fx.bahoon(1.3, 1.3); norm = fx.bahoon(1.0, 1.0); small = fx.bahoon(0.8, 0.7); d = fx.don()
    for i, (bgs, tl, cy, st) in enumerate(sc):
        dur = len(bgs) / FPS
        if st == 0:
            events.append((t, d, 1.0))
        else:
            snd = big if (i == 0 or st >= 1.1) else (small if st < 0.9 else norm)
            events.append((t, snd, 0.95 if snd is big else 0.8))
            beds.append((t, t + dur, 0.16))
        t += dur
    wav = silent.replace('.mp4', '.wav')
    fx.save_wav(wav, fx.mix(events, total, beds))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-shortest', '-movflags', '+faststart', OUT], check=True)
    os.remove(wav); print(OUT, total, 'sec')

main()
