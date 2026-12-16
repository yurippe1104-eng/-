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

def L(t, s=110, c=WH, sh=7): return brush([(t, s, c)], sh=sh)
def G(t, s=80): return brush([(t, s, GR)], shadow=None)
s0 = G('こんなコメント来た…', 86)
s1 = G('…わかる。そう思うよね', 86)
q1 = [L('お金ないのに', 120), L('スクール代は？', 130)]
a1 = [L('人生 変えたかったから', 110), brush([('払った', 230, RD)], sh=10)]
q2 = [L('カードで使えるお金も', 100), L('ほとんどないらしい…？', 100)]
q3 = [L('家計どうなってんの？', 110)]
a2 = [L('カード？', 120), L('持ってるに', 130), brush([('決まってんじゃん', 150, RD)], sh=8), L('普段は 使ってないだけ', 100)]
e1 = [L('でも、全部', 110), brush([('ほんとの話', 170, RD)], sh=9)]
e2 = [L('嘘みたいでしょ？', 130), G('人生、変えたかったの', 96)]

def stack_at(cv, items, t, starts, style='drop', top=TOP, bottom=BOTTOM, gap=GAP * 2):
    y = (top + bottom) / 2 - (stack_heights(items) + (gap - GAP) * (len(items) - 1)) / 2
    for it, st in zip(items, starts):
        place(cv, it, W / 2, y, t, st, style); y += it.height + gap

def frame_core(t):
    cv = m.BG.copy(); shk = None
    if t < LEAD:                       # こんなコメント来た…
        y = TOP; place(cv, s0, W / 2, y, t, 0, 'none'); y += s0.height + GAP * 2
        place(cv, COMMENT, W / 2, y + (BOTTOM - y - COMMENT.height) / 2, t, 0, 'none')
        return cv
    u = t - LEAD
    if u < T2:                         # 嘘くせぇんだよ①
        y = TOP
        for i, q in enumerate(m.USO_BIG): daan(cv, q, W / 2, y, u, i * 0.12); y += q.height + GAP
        y += GAP; place(cv, s1, W / 2, y, u, 2 * B, 'flip'); y += s1.height + GAP * 2
        c = m.bframe(cm, 800, BOTTOM - y, border=6); place(cv, c, W / 2, y + (BOTTOM - y - c.height) / 2, u, 0, 'none')
        shk = u
    elif u < T3:                       # お金ないのに スクール代は？
        stack_at(cv, q1, u, [T2, T2 + 0.15])
    elif u < T4:                       # 嘘くせぇんだよ② → 人生変えたかったから払った
        y = TOP; daan(cv, m.USO_MID[0], W / 2, y, u, T3)
        stack_at(cv, a1, u, [T3 + B, T3 + 2 * B], top=TOP + m.USO_MID[0].height + GAP * 2)
        if u >= T3 + 2 * B: shk = u - T3 - 2 * B
        m.flash_red(cv, u - T3)
    elif u < L4c:                      # カードで使えるお金も ほとんどないらしい…？
        stack_at(cv, q2, u, [T4, T4 + 0.15])
    elif u < T5:                       # 家計どうなってんの？
        stack_at(cv, q3, u, [L4c])
    elif u < T6:                       # 嘘くせぇんだよ③ → カード？持ってるに決まってんじゃん
        y = TOP; daan(cv, m.USO_MID[0], W / 2, y, u, T5)
        stack_at(cv, a2, u, [T5 + B, T5 + 2 * B, T5 + 2 * B + 0.15, T5 + 5 * B], top=TOP + m.USO_MID[0].height + GAP * 2)
        if u >= T5 + 2 * B: shk = u - T5 - 2 * B
        m.flash_red(cv, u - T5)
    elif u < T7:                       # でも、全部 ほんとの話
        stack_at(cv, e1, u, [T6, T6 + 2 * B])
        if u >= T6 + 2 * B: shk = u - T6 - 2 * B
    elif u < END:                      # 嘘みたいでしょ？ 人生、変えたかったの
        stack_at(cv, e2, u, [T7, T7 + 2 * B])
    else:                              # フォロー（C案）
        p = u - END; y = 650
        place(cv, m.RIB, W / 2, y, u, END, 'drop')
        sc = 1 + 0.07 * max(0, math.sin(p * 2 * math.pi / (2 * B))) if p > 0.4 else 1
        place(cv, m.BTN, W / 2, y + m.RIB.height + 60, u, END + 0.25, 'bon', zoom=sc)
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
        pts = [(0.7, 'コメント 0秒〜'), (O + 1.5, '嘘くせぇんだよ1 1.5秒〜'), (O + 3.2, 'スクール代は？ 3.3秒〜'), (O + 5.3, '嘘くせぇんだよ2 5.1秒〜'),
               (O + 7.5, 'カードのお金も 7.0秒〜'), (O + 9.6, '家計は？ 9.9秒〜'), (O + 11.5, '嘘くせぇんだよ3 11.9秒〜'), (O + 13.9, '普段は使ってないだけ'),
               (O + 16.2, 'ほんとの話 16.0秒〜'), (O + 18.9, '最後の一言 17.9秒〜'), (O + 21.5, 'フォロー 20.7秒〜')]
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
