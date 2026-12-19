# 漫画の絵（1枚ずつ）に動きを付ける試作。絵は描き直さず「動かす・重ねる」だけ。
import math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
SRC = 'company/data/漫画_ぬいぐるみせどり北海道'
OUT = 'company/videos'
FPS, DUR = 30, 3.0
W, H = 1122, 1402

def ease_out_back(x, s=1.7):
    x -= 1; return x*x*((s+1)*x+s)+1

def paste_scaled(base, box, scale, angle=0, pivot=None):
    """box の部分を切り抜いて、中心（pivot）基準で拡大・回転して上に貼る"""
    x0,y0,x1,y1 = box
    crop = base.crop(box)
    cw, ch = crop.size
    nw, nh = max(1,int(cw*scale)), max(1,int(ch*scale))
    c = crop.resize((nw, nh), Image.LANCZOS).convert('RGBA')
    px, py = pivot if pivot else ((x0+x1)/2, (y0+y1)/2)
    vx, vy = ((x0+x1)/2 - px)*scale, ((y0+y1)/2 - py)*scale
    if angle:
        c = c.rotate(angle, resample=Image.BICUBIC, expand=True)
        r = math.radians(angle)  # PIL は反時計回り
        vx, vy = vx*math.cos(r) + vy*math.sin(r), -vx*math.sin(r) + vy*math.cos(r)
    ox = int(px + vx - c.width/2)
    oy = int(py + vy - c.height/2)
    base.alpha_composite(c, (ox, oy))

def bubble_land(img, box, t, start=0.0, dur=0.35):
    """吹き出しが大きい所からドンッと着地"""
    if t < start: return
    k = min(1, (t-start)/dur)
    if k >= 1: return
    s = 1 + 0.35*(1-ease_out_back(k, 2.2)) if k < 1 else 1
    s = max(1.0, s)
    paste_scaled(img, box, s)

class Snow:
    def __init__(self, n, area, seed=1, size=(3,9), speed=(120,260)):
        r = random.Random(seed); self.area = area
        x0,y0,x1,y1 = area
        self.p = [[r.uniform(x0,x1), r.uniform(y0,y1), r.uniform(*size), r.uniform(*speed), r.uniform(0,6.28)] for _ in range(n)]
    def draw(self, img, t):
        x0,y0,x1,y1 = self.area
        lay = Image.new('RGBA', img.size, (0,0,0,0)); d = ImageDraw.Draw(lay)
        for x,y,s,v,ph in self.p:
            yy = y0 + (y - y0 + v*t) % (y1-y0)
            xx = x + 18*math.sin(t*1.6+ph)
            d.ellipse([xx-s/2, yy-s/2, xx+s/2, yy+s/2], fill=(255,255,255,220))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.8)))

def sparkle(img, x, y, size, t, phase=0.0, color=(255,250,200)):
    """キラッ（4本の光）"""
    a = max(0, math.sin((t*3.2+phase)*math.pi))
    if a <= 0.02: return
    s = size*(0.5+0.5*a)
    lay = Image.new('RGBA', img.size, (0,0,0,0)); d = ImageDraw.Draw(lay)
    al = int(255*a)
    d.polygon([(x,y-s),(x+s*0.18,y-s*0.18),(x+s,y),(x+s*0.18,y+s*0.18),(x,y+s),(x-s*0.18,y+s*0.18),(x-s,y),(x-s*0.18,y-s*0.18)], fill=color+(al,))
    d.ellipse([x-s*0.2,y-s*0.2,x+s*0.2,y+s*0.2], fill=(255,255,255,al))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1)))

def steam(img, t, base=(110,1240)):
    lay = Image.new('RGBA', img.size, (0,0,0,0)); d = ImageDraw.Draw(lay)
    for i in range(7):
        k = ((t*0.6 + i/7) % 1)
        y = base[1] - k*260
        x = base[0] + 28*math.sin(k*7 + i) 
        r = 14 + k*30
        al = int(140*math.sin(k*math.pi))
        d.ellipse([x-r, y-r, x+r, y+r], fill=(255,255,255,al))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))

def flash(img, a):
    if a > 0: img.alpha_composite(Image.new('RGBA', img.size, (255,255,255,int(255*a))))

def camera(img, zoom, cx, cy, dx=0, dy=0, out=(1080,1350)):
    """ズームと揺れ（出力は4:5）"""
    cw, ch = W/zoom, H/zoom
    x0 = min(max(cx - cw/2, 0), W-cw) + dx
    y0 = min(max(cy - ch/2, 0), H-ch) + dy
    x0 = min(max(x0,0), W-cw); y0 = min(max(y0,0), H-ch)
    return img.crop((int(x0), int(y0), int(x0+cw), int(y0+ch))).resize(out, Image.LANCZOS)

# ---------- シーンごとの動き ----------
snow1 = Snow(90, (0,0,W,H), 1)
snow4 = Snow(90, (0,0,W,H), 4)
snow3 = Snow(25, (830,210,1122,560), 3, size=(2,6), speed=(60,120))

def scene1(src, t):  # 考えこむ：ゆっくり寄る＋雪＋吹き出しドンッ
    img = src.copy()
    bubble_land(img, (590,0,1122,620), t, 0.15)
    snow1.draw(img, t)
    sparkle(img, 1045, 545, 34, t, 0.3)  # 時計台の電光
    return camera(img, 1.0 + 0.07*t/DUR, 520, 600)

def scene2(src, t):  # 見つけた！：ドンッと寄る＋揺れ＋キラキラ＋値札ゆらゆら
    img = src.copy()
    ang = 7*math.sin(t*5.5)*math.exp(-t*0.6)
    paste_scaled(img, (722,1120,858,1300), 1.0, angle=ang, pivot=(790,1115))
    bubble_land(img, (700,0,1122,480), t, 0.1)
    for (x,y,ph) in [(500,700,0.0),(990,760,0.45),(560,1120,0.8),(960,1060,0.25)]:
        sparkle(img, x, y, 40, t, ph)
    k = min(1, t/0.25)
    zoom = 1.12 - 0.11*ease_out_back(k, 1.2)
    shake = 14*math.exp(-t*6)
    dx, dy = shake*math.sin(t*90), shake*math.cos(t*77)
    flash(img, max(0, 0.6 - t*4))
    return camera(img, max(1.0, zoom), 900, 600, dx, dy)

def scene3(src, t):  # やったー！：湯気＋窓の雪＋出品完了がドクン＋キラキラ
    img = src.copy()
    snow3.draw(img, t)
    steam(img, t)
    bubble_land(img, (500,0,930,560), t, 0.05)
    bubble_land(img, (670,560,890,860), t, 0.45, 0.3)
    pulse = 1 + 0.07*max(0, math.sin(t*2*math.pi*1.2))**3
    paste_scaled(img, (612,1190,1032,1270), pulse)
    for (x,y,ph) in [(700,880,0.0),(905,880,0.5),(695,975,0.3),(1000,1180,0.7),(640,1180,0.15)]:
        sparkle(img, x, y, 30, t, ph)
    bob = 6*math.sin(t*2*math.pi*1.0)  # こぶしに合わせて少し弾む
    return camera(img, 1.04 + 0.03*t/DUR, 560, 700, 0, bob)

def scene4(src, t):  # 北海道でもいける！：下から上へ見上げる＋雪＋北海道がポンポン
    img = src.copy()
    bubble_land(img, (540,0,1110,620), t, 0.2)
    k = (t*1.4) % 1
    s = 1 + 0.18*max(0, math.sin(k*math.pi))**2
    paste_scaled(img, (748,495,945,655), s)
    sparkle(img, 940, 520, 36, t, 0.2)
    sparkle(img, 780, 500, 26, t, 0.7)
    snow4.draw(img, t)
    cy = 760 - 120*(t/DUR)  # 上へゆっくり
    return camera(img, 1.04, 600, cy)

SCENES = [scene1, scene2, scene3, scene4]

def ffmpeg(path, size):
    return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
        '-s',f'{size[0]}x{size[1]}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',path], stdin=subprocess.PIPE)

def to_reel(frame):
    """4:5 の絵を 9:16（1080x1920）に。上下はぼかした同じ絵で埋める"""
    bg = frame.resize((1536,1920)).crop((228,0,1308,1920)).filter(ImageFilter.GaussianBlur(30))
    bg = Image.blend(bg, Image.new('RGB', bg.size, (20,20,40)), 0.35)
    bg.paste(frame, (0, 285)); return bg

if __name__ == '__main__':
    reel = ffmpeg(f'{OUT}/漫画アニメ_北海道ぬいぐるみせどり_4枚つなぎ_9x16.mp4', (1080,1920))
    for i, fn in enumerate(SCENES, 1):
        src = Image.open(f'{SRC}/シーン{i}.png').convert('RGBA')
        p = ffmpeg(f'{OUT}/漫画アニメ_シーン{i}.mp4', (1080,1350))
        for f in range(int(FPS*DUR)):
            fr = fn(src, f/FPS).convert('RGB')
            p.stdin.write(fr.tobytes()); reel.stdin.write(to_reel(fr).tobytes())
            if f == 45: fr.save(f'/tmp/claude-0/s/783669604462/scratchpad/check{i}.jpg')
        p.stdin.close(); p.wait(); print('シーン', i, 'できた')
    reel.stdin.close(); reel.wait()
