"""The sound of the ridge clip (web/edit.js, `bike`): wind, tyres on earth, two freewheels, springs, the sea below. Everything is worked out here;
nothing is recorded. When wheels are off the ground is found with the same sums as src/eng_cycle.blood, so what is heard is what is seen.
    python3 trailers/ridge.py            writes trailers/mix/bike.m4a"""
import os, subprocess, tempfile, wave
import numpy as np
from scipy.signal import butter, sosfilt, lfilter
R = 48000; LONG = 10.5; N = int(R * LONG); T = np.arange(N) / R
rng = np.random.default_rng(7)
here = os.path.dirname(os.path.abspath(__file__))
def step(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def band(x, lo, hi, k=2): return sosfilt(butter(k, [lo / (R / 2), hi / (R / 2)], 'band', output='sos'), x)
def low(x, f, k=2): return sosfilt(butter(k, f / (R / 2), output='sos'), x)
def noise(n=N): return rng.standard_normal(n)
def wander(f, seed):  # slow, 0 to 1
    g = np.random.default_rng(seed); k = int(LONG * f) + 4; return np.interp(T * f, np.arange(k), g.random(k)) 

# The trail, as in src/eng_coast.blood and src/eng_cycle.blood.
sin, cos, sqrt, exp = np.sin, np.cos, np.sqrt, np.exp
def way(z): return 26 * sin(z * .0105 + .4) + 7 * sin(z * .027 + 1.3)
def s1(a, b, x): u = min(max((x - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)
def high(z):
    u = min(max((z - 84) / 12, 0), 1)
    return 128 - .105 * z + 5 * sin(z * .0165 + .9) + sin(z * .047 + 2) + 1.5 * u * u * s1(97.6, 96, z) - .06 + .0100 * sin(z * 4.3) + .0085 * sin(z * 7.9 + 1.3) + .0050 * sin(z * 17.7 + .4)
def ride(z0, v, h=1 / 480):
    z = z0
    for _ in range(160): s = way(z + .25) - way(z - .25); z -= v * 1.6 / 160 / sqrt(1 + 4 * s * s)
    half, bike, man, g, k, c = .61, 16, 74, 9.81, 11500, 620
    y = high(z) - .038; vy = nose = vn = vh = 0; hip = y; first = True; out = []
    for i in range(int((LONG + 1.6) / h)):
        s = 2 * (way(z + .25) - way(z - .25)); dz = 1 / sqrt(1 + s * s); zf = z + half * dz; zb = z - half * dz; gf = high(zf); gb = high(zb)
        if first: first = False; vy = (gf - gb) / (2 * half) * v; vh = vy; nose = np.arctan2(gf - gb, 2 * half); y = (gf + gb) / 2 - .038; hip = y
        up = sin(nose) * half; e = .02; rf = (high(zf + e) - gf) / e * v * dz; rb = (high(zb + e) - gb) / e * v * dz
        pf = min(max(gf - y - up, 0), .3); pb = min(max(gb - y + up, 0), .3); cl = lambda x: min(max(x, -4), 4)
        ff = max(k * pf + 90000 * max(pf - .135, 0) + c * (cl(rf) - vy - half * vn), 0) if pf > 0 else 0
        fb = max(k * pb + 90000 * max(pb - .135, 0) + c * (cl(rb) - vy + half * vn), 0) if pb > 0 else 0
        fl = min(max(man * g + 7200 * (y - hip) + 700 * (vy - vh), -320), 5200)
        ay = (ff + fb - fl) / bike - g; an = (ff - fb) * half / 9 - 3 * vn
        if pf <= 0 and pb <= 0: an += 26 * (np.arctan2(vy, v) * .9 - nose) - 7 * vn
        vy += ay * h; vn += an * h; vh += (fl / man - g) * h; y += vy * h; nose += vn * h; hip += vh * h; z += v * dz * h
        out.append((i * h - 1.6, ff, fb))
    a = np.array(out); return [np.interp(T, a[:, 0], a[:, j]) for j in (1, 2)]

def rider(z0, v, near, seed):
    f, b = ride(z0, v); g = np.random.default_rng(seed)
    grip = lambda x: np.clip(x / 440, 0, 2.6) ** .8
    earth = band(g.standard_normal(N), 90, 520) * 1.0 + band(g.standard_normal(N), 700, 3200) * .30
    grit = np.where(g.random(N) < 90 / R, g.standard_normal(N) * 14, 0); grit = band(grit, 1200, 6500)
    x = earth * (grip(f) + grip(b)) * .5 + grit * (grip(f) + grip(b)) * .30
    knobs = sin(2 * np.pi * np.cumsum(np.full(N, v / 2.31 * 66)) / R) * .10; x += knobs * (grip(f) + grip(b)) * .5
    # A freewheel's pawls, a little uneven from tooth to tooth.
    rate = v / 2.31 * 72; ph = np.cumsum(np.full(N, rate) * (1 + .012 * sin(T * 9 + seed))) / R
    tick = np.diff(np.floor(ph), prepend=0) * (1 + .5 * sin(ph * 2 * np.pi / 6)); tick = band(tick, 2100, 7800) * 9
    x += tick * .30
    # Off the ground: the clack of springs that open. On it again: a thump, the tyres, the chain against the frame.
    on = (f + b) > 0; came = np.flatnonzero(np.diff(on.astype(int)) == 1); left = np.flatnonzero(np.diff(on.astype(int)) == -1); last = 0
    for i in came:
        fly = i - max([l for l in left if l < i], default=i)
        if fly < .18 * R: continue
        n = int(.9 * R); n = min(n, N - i); e = np.arange(n) / R; hit = min(fly / R, 1.0)
        thump = sin(2 * np.pi * (46 * e + 9 * (1 - np.exp(-e * 16)))) * np.exp(-e * 11) * 3.4 + low(g.standard_normal(n), 260) * np.exp(-e * 17) * 9
        scrub = band(g.standard_normal(n), 500, 4200) * np.exp(-e * 9) * 1.6
        chain = sum(np.where(e > d, np.exp(-np.maximum(e - d, 0) * 120) * a, 0) for d, a in ((.012, 1), (.050, .7), (.085, .45), (.14, .3))) * band(g.standard_normal(n), 1700, 7000) * 3.2
        x[i:i + n] += (thump + scrub + chain) * hit
        print(f'down at {i / R:.2f} s after {fly / R:.2f} s in the air')
    return x * near

us = rider(20.0, 11.0, 1.0, 3); them = low(rider(27.6, 11.12, .34, 5), 5200)
# Wind at the ears: deep buffets and a high hiss, each ear its own; the air of a jump is only wind.
def wind(seed):
    g = np.random.default_rng(seed); gust = .55 + .75 * wander(2.2, seed + 1); flap = .7 + .6 * wander(13, seed + 2)
    return low(g.standard_normal(N), 210, 1) * 4.2 * gust * flap + band(g.standard_normal(N), 350, 1500, 1) * .55 * gust + band(g.standard_normal(N), 2500, 8000, 1) * .10 * gust
sea = band(noise(), 120, 900, 1) * (.35 + .65 * wander(.35, 40)) * .20
cloth = band(noise(), 500, 2600) * np.clip(wander(17, 50) - .45, 0, 1) * .55
def birds():
    x = np.zeros(N); g = np.random.default_rng(12)
    for at, f0 in ((1.6, 1450), (2.15, 1520), (4.4, 1300), (8.6, 1480), (9.05, 1430)):
        n = int(.42 * R); i = int(at * R); e = np.arange(n) / R; f = f0 * (1 + .30 * np.sin(np.pi * e / .42) - .25 * e / .42)
        p = 2 * np.pi * np.cumsum(f) / R; x[i:i + n] += (np.sin(p) + .5 * np.sin(2 * p) + .3 * np.sin(3 * p)) * np.sin(np.pi * e / .42) ** 1.5
    late = np.zeros(N); 
    for d, a in ((0, 1), (.11, .4), (.19, .3), (.31, .2), (.47, .12)): k = int(d * R); late[k:] += x[:N - k] * a
    return low(late, 3600)
b = birds()
left = us * .16 + them * .16 + wind(20) * .055 + sea * .6 + cloth * .10 + b * .010; right = us * .16 + them * .18 + wind(30) * .055 + sea * .5 + cloth * .11 + b * .018
x = np.stack([left, right], 1) * step(0, .25, T)[:, None] * step(LONG, LONG - .5, T)[:, None]
x = np.tanh(x * 1.5) / 1.5; x *= .80 / np.abs(x).max()
if __name__ == '__main__':
    out = os.path.join(here, 'mix', 'bike.m4a')
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'a.wav')
        with wave.open(f, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f, '-af', 'loudnorm=I=-17:TP=-1.5', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', out], check=True)
    print(out)
