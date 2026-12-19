# 炎の「バホーン」効果音・ドンッ・パチパチ（燃える音）を作る。外の音源は使わず、全部ここで作る。
import numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
rng = np.random.default_rng(11)

def _lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def _hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def _bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)

def _sweep_lp(x, f0, f1, chunk=512):
    """だんだんこもっていく（ボワッ → ォォン）"""
    out = np.zeros_like(x); n = len(x)
    for i in range(0, n, chunk):
        f = f0 * (f1 / f0) ** (i / n)
        out[i:i + chunk] = _lp(x[max(0, i - 2048):i + chunk], f)[-len(x[i:i + chunk]):]
    return out

def _reverb(x, sec=0.9, mix=0.25):
    ir = rng.standard_normal(int(SR * sec)) * np.exp(-np.linspace(0, 7, int(SR * sec)))
    wet = fftconvolve(x, _lp(ir, 5000))[:len(x)]
    wet /= np.abs(wet).max() + 1e-9
    return x + mix * wet * np.abs(x).max()

def bahoon(dur=1.1, power=1.0):
    """炎のバホーン：ボッ（空気の音）＋ドーン（低い音）＋パチパチ"""
    n = int(SR * dur); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    env = np.minimum(t / 0.012, 1) * np.exp(-t / (0.32 * power))
    whoosh = _sweep_lp(noise, 6000, 350) * env
    f = 75 * np.exp(-t * 2.2) + 38                       # 低い音が下がっていく
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.35) * np.minimum(t / 0.006, 1)
    crk = np.zeros(n)
    for _ in range(int(40 * power)):
        i = int(rng.uniform(0.03, dur * 0.85) * SR); L = int(rng.uniform(0.002, 0.008) * SR)
        crk[i:i + L] += rng.standard_normal(L) * np.exp(-np.linspace(0, 6, L)) * rng.uniform(0.3, 1)
    crk = _hp(crk, 1800) * np.exp(-t / 0.5)
    x = 1.0 * whoosh / (np.abs(whoosh).max() + 1e-9) + 0.9 * boom + 0.35 * crk
    return _reverb(x)

def don(dur=0.9):
    """数字の場面：ドンッ（炎なしの重い音）＋キラッ"""
    n = int(SR * dur); t = np.arange(n) / SR
    f = 110 * np.exp(-t * 9) + 45
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.28) * np.minimum(t / 0.003, 1)
    click = _bp(rng.standard_normal(n), 1500, 5000) * np.exp(-t / 0.02)
    ding = sum(np.sin(2 * np.pi * fr * t) * a for fr, a in [(1568, .5), (2093, .35), (3136, .2)]) * np.exp(-t / 0.35) * (t > 0.06)
    return _reverb(boom + 0.4 * click + 0.18 * ding, mix=0.3)

def crackle_bed(dur):
    """後ろでずっと燃えているパチパチ・ゴーッ"""
    n = int(SR * dur)
    roar = _lp(rng.standard_normal(n), 400) * 0.6
    roar *= 0.7 + 0.3 * np.interp(np.arange(n), np.linspace(0, n, 40), rng.random(40))
    crk = np.zeros(n)
    for _ in range(int(dur * 55)):
        i = rng.integers(0, max(1, n - 400)); L = int(rng.uniform(0.001, 0.006) * SR)
        crk[i:i + L] += rng.standard_normal(L) * np.exp(-np.linspace(0, 6, L)) * rng.uniform(0.2, 1)
    return roar / (np.abs(roar).max() + 1e-9) * 0.5 + _hp(crk, 1500) * 0.5

def mix(events, total, beds=()):
    """events: [(秒, 音の配列, 音量)], beds: [(はじめ秒, おわり秒, 音量)]"""
    out = np.zeros(int(SR * total) + SR)
    for t0, t1, vol in beds:
        b = crackle_bed(t1 - t0); i = int(t0 * SR)
        fade = np.minimum(1, np.minimum(np.arange(len(b)), np.arange(len(b))[::-1]) / (0.05 * SR))
        out[i:i + len(b)] += b * fade * vol
    for t0, snd, vol in events:
        i = int(t0 * SR); out[i:i + len(snd)] += snd[:len(out) - i] * vol
    out = out[:int(SR * total)]
    out = np.tanh(out / (np.abs(out).max() + 1e-9) * 1.6) * 0.89   # 音割れしないように丸める
    return out

def save_wav(path, x):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
