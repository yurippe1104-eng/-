# 「間違えて課金したので おしゃれせどりVLOG 作ってみました」の見本（絵コンテ）を作る
# 使い方: python3 炎のおしゃれVLOG_見本.py <素材フォルダ> <出力jpg>
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
SERIF = '/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf'
JP = '/home/user/-/company/字体帳/fonts/NotoSansJP-Black_ja.ttf'
rng = np.random.default_rng(3)

def noise(h, w, octaves=5):
    out = np.zeros((h, w))
    for o in range(octaves):
        s = 2 ** (o + 2)
        g = rng.random((s * h // w + 2, s + 2))
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += np.asarray(im, float) / 255 / (2 ** o)
    return out / out.max()

def fire_layer(cy, ry, strength=1.0):
    """文字のまわりにメラメラの炎（上に向かって伸びる）"""
    # 縦に引きのばしたノイズ＝上に伸びる炎の舌
    n = np.asarray(Image.fromarray((noise(H // 3, W) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), float) / 255
    n2 = noise(H, W)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    d = ((x - W / 2) / (W * 0.75)) ** 2 + ((y - cy) / (ry * 1.3)) ** 2
    up = np.clip((cy - y) / (ry * 4), 0, 1)
    core = np.clip(1.3 - d - up * 0.5, 0, 1) * (0.35 + 1.1 * n * n2 ** 0.5)
    edge = np.clip(0.9 - ((y - H * 0.5) / (H * 0.6)) ** 2, 0, 1) * n ** 2.2 * 0.9   # 画面全体のうすい炎
    m = np.clip((core + edge) * 1.7 * strength - 0.3, 0, 1)
    r = np.clip(m * 3.0, 0, 1); g = np.clip(m * 2.0 - 0.45, 0, 1); b = np.clip(m * 3 - 2.2, 0, 1)
    rgb = (np.dstack([r, g, b]) * 255).astype(np.uint8)
    a = (np.clip(m * 1.6, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(np.dstack([rgb, a]), 'RGBA')

def fire_text(base, text, cy, font, fill=(110, 10, 10), glow=(255, 150, 20)):
    base = base.convert('RGBA')
    base = Image.alpha_composite(base, fire_layer(cy, 260))
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    l, t, r, b = d0.textbbox((0, 0), text, font=font)
    x = (W - (r - l)) // 2 - l; y = cy - (b - t) // 2 - t
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).text((x, y), text, font=font, fill=glow + (255,), stroke_width=14, stroke_fill=glow + (255,))
    gl = gl.filter(ImageFilter.GaussianBlur(18))
    base = Image.alpha_composite(base, gl); base = Image.alpha_composite(base, gl)
    tx = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(tx).text((x, y), text, font=font, fill=fill + (255,), stroke_width=3, stroke_fill=(255, 220, 120, 255))
    return Image.alpha_composite(base, tx).convert('RGB')

def fill(im):
    s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)))
    return im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))

def top_part(path, frac=0.6):
    im = Image.open(path).convert('RGB')
    return fill(im.crop((0, 0, im.width, int(im.height * frac))))

src = sys.argv[1]; out = sys.argv[2]
kitty = top_part(f'{src}/キティ_オフハウス330円_リール.png')
_pl = Image.open(f'{src}/プラズマクラスター_2090円_リール.png').convert('RGB')
plasma = fill(_pl.crop((0, int(_pl.height * 0.2), _pl.width, int(_pl.height * 0.62))))
pika = top_part(f'{src}/ピカチュウ_ブックオフ1430円_リール.png')
dark = Image.new('RGB', (W, H), (20, 12, 8))

big = ImageFont.truetype(SERIF, 190); mid = ImageFont.truetype(SERIF, 150)
jp = ImageFont.truetype(JP, 96)
panels = [
    ('1. 0〜2秒', fire_text(kitty.filter(ImageFilter.GaussianBlur(6)), 'せどりアプリに', 820, jp, fill=(255, 240, 120), glow=(255, 60, 0))),
    ('2. 2〜4秒', fire_text(dark, '課金したので', 820, jp, fill=(255, 240, 120), glow=(255, 60, 0))),
    ('3. Kitty', fire_text(kitty, 'Kitty', 820, big)),
    ('4. Pikachu', fire_text(pika, 'Pikachu', 820, big)),
    ('5. オチ', fire_text(plasma, 'Denkyu?', 820, mid)),
]
tw, th = 360, 640
board = Image.new('RGB', (tw * len(panels) + 20 * (len(panels) + 1), th + 110), 'white')
d = ImageDraw.Draw(board); lf = ImageFont.truetype(JP, 34)
for i, (lab, im) in enumerate(panels):
    x = 20 + i * (tw + 20)
    board.paste(im.resize((tw, th)), (x, 80))
    d.text((x, 22), lab, font=lf, fill=(60, 40, 30))
board.save(out, quality=92)
print(out)
