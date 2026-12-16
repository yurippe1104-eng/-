# 嘘くさい実売 第2弾：疑いのコメントに「嘘くせぇんだよ」で返す（文字だけ・同じ曲）
# 使い方: python3 嘘くさい2_コメント返し_make_reel.py board | video
import importlib.util, os, sys, math, subprocess
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('m', HERE + '/嘘くさい_ブラック版_make_reel.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
W, H, WH, RD, GR, GAP, TOP, BOTTOM, B = m.W, m.H, m.WH, m.RD, m.GR, m.GAP, m.TOP, m.BOTTOM, m.B
brush, place, daan, stack_heights = m.brush, m.place, m.daan, m.stack_heights
T2, T3, T4, T5, T6, T7, END, L4c, LEAD = m.T2, m.T3, m.T4, m.T5, m.T6, m.T7, m.END, m.L4c, m.LEAD
OUT = m.ROOT + '/company/videos/嘘くさい2_コメント返し.mp4'
OUT_M = m.ROOT + '/company/videos/嘘くさい2_コメント返し_曲入り.mp4'

# コメント画像：名前とアイコンはぼかす
cm = Image.open(m.ROOT + '/company/data/嘘くさいリール2/コメント.jpg').convert('RGB')
cm = m.blur_box(cm, (15, 15, 130, 120), 22); cm = m.blur_box(cm, (130, 20, 600, 95), 22)
cm = cm.crop((0, 0, cm.width, 720))   # 下のボタンは入れない
COMMENT = m.bframe(cm, 940, 700, border=6)
COMMENT_BIG = m.bframe(cm, 980, 1000, border=6)   # 読めるように大きく


# ---- コメントの文を切り抜いて大きく見せる（社長の希望）----
cm_raw = Image.open(m.ROOT + '/company/data/嘘くさいリール2/コメント.jpg').convert('RGB')
def piece(*boxes):
    """切り抜いた部分を横につなげて1行にする"""
    ims = [cm_raw.crop(b) for b in boxes]; h = max(i.height for i in ims)
    out = Image.new('RGB', (sum(i.width for i in ims), h), (255, 255, 255)); x = 0
    for i in ims: out.paste(i, (x, 0)); x += i.width
    return out
def clip_card(rows, maxw=900):
    """切り抜いた行を白いカードに積む（幅いっぱいまで拡大）"""
    sc = min(2.3, min(maxw / r.width for r in rows))
    rs = [r.resize((int(r.width * sc), int(r.height * sc)), Image.LANCZOS) for r in rows]
    pad = 40; w = max(r.width for r in rs) + pad * 2; h = sum(r.height for r in rs) + pad * 2 + 10 * (len(rs) - 1)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=(255, 255, 255, 255))
    y = pad
    for r in rs: out.paste(r, ((w - r.width) // 2, y)); y += r.height + 10
    return out
CLIP_SCHOOL = clip_card([piece((140, 280, 380, 324)), piece((380, 280, 733, 324)), piece((733, 280, 1050, 324), (140, 336, 262, 380))])
CLIP_CARD = clip_card([piece((140, 512, 422, 562)), piece((422, 512, 694, 562)), piece((694, 512, 966, 562))])
CLIP_GUTS = clip_card([piece((140, 630, 462, 688)), piece((462, 630, 735, 688)), piece((735, 630, 1035, 688))])
CLIP_KAKEI = clip_card([piece((972, 512, 1050, 562), (140, 570, 340, 622)), piece((340, 570, 576, 622)), piece((576, 570, 790, 622))])


# ---- コメント全体に赤で線・枠（強調したいところ）。順番に引かれていく ----
CM_CROP = (130, 95, 1090, 700)                      # 文字のところだけ切り抜いて大きく
MARKS = [  # (種類, x0, y0, x1, y1, 出る時間) 座標は元の画像
    ('line', 146, 160, 1069, 196, 0.25), ('line', 146, 220, 565, 256, 0.45),   # 小学生の子供2人と…大変だと思うんだけど
    ('box', 146, 276, 1046, 321, 0.85), ('box', 142, 337, 255, 379, 0.95),     # お金がないのにスクール通えたのかな？（枠）
    ('line', 694, 400, 1045, 436, 1.35), ('line', 149, 461, 683, 496, 1.55),   # 妊娠中、出産後にスクール行ってる時間あるのか
    ('line', 148, 520, 1042, 556, 1.95), ('line', 146, 580, 785, 616, 2.15),   # カードで使える…家計はどうなってるんだろうか
    ('line', 148, 639, 1021, 675, 2.55),                                        # ガッツがあるとか…
]
def comment_marked(t, maxw=980, maxh=1000):
    im = cm.copy().convert('RGB'); d = ImageDraw.Draw(im)
    for kind, x0, y0, x1, y1, st in MARKS:
        if t < st: continue
        k = min(1, (t - st) / 0.25); xe = x0 + (x1 - x0) * k
        if kind == 'line': d.line((x0, y1 + 5, xe, y1 + 5), fill=RD, width=7)
        elif k > 0: d.rounded_rectangle((x0 - 6, y0 - 6, x1 + 6, y1 + 6), 8, outline=RD, width=6)
    return m.bframe(im.crop(CM_CROP), maxw, maxh, border=6)

def L(t, s=110, c=WH, sh=7): return brush([(t, s, c)], sh=sh)
def G(t, s=80): return brush([(t, s, GR)], shadow=None)
s0 = G('こんなコメント来た…', 86)
s1 = G('…わかる。そう思うよね', 86)
q1 = [L('お金ないのに', 120), L('スクール代は？', 130)]
a1 = [L('人生 変えたかったから', 110), brush([('払った', 230, RD)], sh=10)]
q2 = [L('カードで使えるお金も', 100), L('ほとんどないらしい…？', 100)]
q3 = [L('家計どうなってんの？', 110)]
a2 = [L('カード？', 120), L('持ってるに', 130), brush([('決まってんじゃん', 150, RD)], sh=8), L('仕入れに 使ってないだけ', 100)]
a3 = [L('家計？', 120), L('ご心配なく', 120), brush([('月利30万', 190, RD)], sh=10), L('せどりで 稼いでます', 100)]   # 家計の答え（案A・社長確認中）
e1 = [L('そう。', 110), brush([('覚悟の次元', 170, RD)], sh=9)]
e2 = [L('3児ママでも', 130), brush([('やる人はやる', 160, RD)], sh=9)]

RIB2 = m.ribbon_b([('本気で', 66), ('人生変えたい人は', 72), ('フォローしてね', 72)])   # 最後の帯 A案（社長）

def stack_at(cv, items, t, starts, style='drop', top=TOP, bottom=BOTTOM, gap=GAP * 2):
    y = (top + bottom) / 2 - (stack_heights(items) + (gap - GAP) * (len(items) - 1)) / 2
    for it, st in zip(items, starts):
        place(cv, it, W / 2, y, t, st, style); y += it.height + gap

C1 = T4 + 3 * B        # カードの答えが出る所（約7.0秒）
C2 = C1 + 4.6 * B      # 家計の切り抜きが出る所（約9.1秒）

def frame_core(t):
    cv = m.BG.copy(); shk = None
    u = t - LEAD
    if u < T2:                         # コメントは同じ大きさ・同じ場所のまま。上の文字だけ切り替える
        top_h = max(s0.height, s1.height)
        if t < LEAD: place(cv, s0, W / 2, TOP + (top_h - s0.height) / 2, t, 0, 'none')
        else: place(cv, s1, W / 2, TOP + (top_h - s1.height) / 2, u, 0, 'flip')   # 歌詞「嘘くせぇんだよ」は出さない（社長）
        y = TOP + top_h + GAP * 2
        cb = comment_marked(t); place(cv, cb, W / 2, y + (BOTTOM - y - cb.height) / 2, t, 0, 'none')
    elif u < T3:                       # コメントの切り抜き：お金がないのにスクール通えたのかな？
        stack_at(cv, [CLIP_SCHOOL], u, [T2], 'bon')
    elif u < T4:                       # 嘘くせぇんだよ② → 人生変えたかったから払った
        stack_at(cv, a1, u, [T3, T3 + B], 'bon')
        if u >= T3 + B: shk = u - T3 - B
        m.flash_red(cv, u - T3)
    elif u < C1:                       # コメントの切り抜き：カードで使えるお金もほとんどないらしいので
        stack_at(cv, [CLIP_CARD], u, [T4], 'bon')
    elif u < C2:                       # すぐ答える：カード？持ってるに決まってんじゃん 仕入れに使ってないだけ
        stack_at(cv, a2, u, [C1, C1 + B, C1 + B + 0.15, C1 + 3 * B], 'bon')
        if u >= C1 + B: shk = u - C1 - B
    elif u < T5:                       # コメントの切り抜き：この方の家計はどうなってるんだろうか
        stack_at(cv, [CLIP_KAKEI], u, [C2], 'bon')
    elif u < T6:                       # 嘘くせぇんだよ③ → 家計の答え
        stack_at(cv, a3, u, [T5, T5 + B, T5 + 2 * B, T5 + 4 * B], 'bon')
        if u >= T5 + 2 * B: shk = u - T5 - 2 * B
        m.flash_red(cv, u - T5)
    elif u < T7:                       # コメント「ガッツがあるとかそういう次元ではない気がする」→ そう。覚悟の次元
        if u < T6 + 2 * B: stack_at(cv, [CLIP_GUTS], u, [T6], 'bon')
        else: stack_at(cv, e1, u, [T6 + 2 * B, T6 + 3 * B], 'bon'); shk = u - T6 - 3 * B
    elif u < END:                      # 嘘みたいでしょ？ 人生、変えたかったの
        stack_at(cv, e2, u, [T7, T7 + 2 * B], 'bon')
    else:                              # フォロー（C案）
        p = u - END; y = 650
        place(cv, RIB2, W / 2, y, u, END, 'drop')
        sc = 1 + 0.07 * max(0, math.sin(p * 2 * math.pi / (2 * B))) if p > 0.4 else 1
        place(cv, m.BTN, W / 2, y + RIB2.height + 60, u, END + 0.25, 'bon', zoom=sc)
    if shk is not None and 0 <= shk < 0.3:
        a = 22 * (1 - shk / 0.3); dx = int(a * math.sin(shk * 90)); dy = int(a * math.cos(shk * 70))
        out = m.BG.copy(); out.alpha_composite(cv.crop((max(0, -dx), max(0, -dy), W - max(0, dx), H - max(0, dy))), (max(0, dx), max(0, dy))); cv = out
    return cv

def frame(t):
    cv = frame_core(t).convert('RGBA'); m.draw_pip(cv, t); return cv.convert('RGB')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'board'
    O = LEAD
    if mode == 'board':
        pts = [(0.7, 'コメント 0秒〜'), (O + 1.7, 'わかる（線が全部出た所）'), (O + 3.2, 'スクール代は？'), (O + 5.3, '払った'),
               (O + 6.5, 'カードのお金も'), (O + 8.6, 'カード？ すぐ答える'), (O + 9.9, '家計は？'), (O + 12.8, '家計の答え 10.4秒〜'),
               (O + 15.0, 'ガッツの次元'), (O + 16.3, '覚悟の次元'), (O + 18.9, 'やる人はやる'), (O + 21.5, 'フォロー')]
        tw, th, cols = 360, 640, 5; rows = (len(pts) + cols - 1) // cols
        bd = Image.new('RGB', (tw * cols + 20 * (cols + 1), (th + 70) * rows + 20), (250, 250, 250)); dd = ImageDraw.Draw(bd)
        for i, (t, lab) in enumerate(pts):
            x = 20 + (i % cols) * (tw + 20); y = 20 + (i // cols) * (th + 70)
            bd.paste(frame(t).resize((tw, th)), (x, y + 50)); dd.text((x, y + 5), lab, font=m.F(30, True), fill=(60, 60, 60))
        out = m.ROOT + '/company/videos/嘘くさい2_コメント返し_絵コンテ.png'; bd.save(out); print(out)
    else:
        pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(m.FPS), '-i', '-',
                               '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
        for i in range(int(m.TOTAL * m.FPS)): pr.stdin.write(frame(i / m.FPS).tobytes())
        pr.stdin.close(); pr.wait()
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT, '-ss', '12.565', '-i', m.PIP_SRC, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-af', 'afade=t=out:st=23.6:d=0.75', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT_M], check=True)
        print(OUT_M)
