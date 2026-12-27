"""The sound of the toy car clip (films/toycar.txt): a small motor, wheels on a rug, blocks that fall, a child's breath and laugh, a room by day.
The motor follows the same sums as `toy_run` in src/eng_made.blood and the sticks written in the film; the knocks are read from web/falls.bin,
so what is heard is what is seen. The laugh is the boy's from the savannah, raised to a small child's voice.
    python3 trailers/toycar.py            writes trailers/mix/toycar.m4a"""
import os, re, subprocess, tempfile, wave
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly
R = 48000; LONG = 10.0; N = int(R * LONG); T = np.arange(N) / R
here = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(5)
def step(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def band(x, lo, hi, k=2): return sosfilt(butter(k, [lo / (R / 2), hi / (R / 2)], 'band', output='sos'), x)
def low(x, f, k=2): return sosfilt(butter(k, f / (R / 2), output='sos'), x)
def put(x, at, y, g=1.0):
    i = int(at * R); n = min(len(y), N - i)
    if 0 <= i and n > 0: x[i:i + n] += y[:n] * g

# The sticks, and what the car makes of them.
film = open(f'{here}/../films/toycar.txt').read()
rows = [tuple(map(float, m)) for m in re.findall(r'^\s*toy \w+ (\S+) gas=(\S+) steer=(\S+)', film, re.M)]
at = np.array([r[0] for r in rows])
def between(j, t):
    i = np.clip(np.searchsorted(at, t, 'right') - 1, 0, len(at) - 2); u = np.clip((t - at[i]) / (at[i + 1] - at[i]), 0, 1); v = np.array([r[j] for r in rows]); return v[i] + (v[i + 1] - v[i]) * u * u * (3 - 2 * u)
h = 1 / 240; steps = np.arange(int(LONG / h) + 1) * h; gas = between(1, steps); steer = between(2, steps); v = 0; speed = []; push_ = []
for g in gas: p = np.clip((g * 1.25 - v) * (5 if g == 0 else 9), -4.2, 4.2); v += p * h; speed.append(v); push_.append(p)
speed = np.interp(T, steps, speed); gas = np.interp(T, steps, gas); steer = np.interp(T, steps, steer)

# The motor whines with its turns and growls under load; the wheels hiss on the pile.
turns = 90 + 520 * np.abs(speed); ph = 2 * np.pi * np.cumsum(turns * (1 + .006 * np.sin(T * 37))) / R
buzz = sum(np.sin(ph * k) * a for k, a in ((1, .30), (2, .55), (3, .30), (5, .22), (8, .16), (13, .07)))
going = step(.02, .35, np.abs(speed)); load = .45 + .9 * np.clip(np.abs(gas), 0, 1)
motor = low(buzz + band(rng.standard_normal(N), 1800, 5200) * .25 * (1 + np.sin(ph * 2)), 5200) * going * load * .085
rug = band(rng.standard_normal(N), 350, 2600) * np.abs(speed) * .06
servo = band(np.sign(np.sin(2 * np.pi * 410 * T)) * .4, 700, 3000) * np.clip(np.abs(np.gradient(steer, 1 / R)) * .35, 0, 1) * .10
car = motor + rug + servo

# The knocks: wherever a block's speed changes at once.
b = np.fromfile(f'{here}/../web/falls.bin', np.float32); a, n, m, rate = b[1 + 40:5 + 40]; a, n, m = int(a), int(n), int(m)
x = b[a:a + n * m * 7].reshape(m, n, 7)[:, 2:, :3].astype(float); vel = np.diff(x, axis=0) * rate; jump = np.linalg.norm(np.diff(vel, axis=0), axis=2)
knocks = np.zeros(N); count = 0
for i in range(jump.shape[1]):
    last = -9
    for f in np.flatnonzero(jump[:, i] > .22):
        if f - last < 4: continue
        last = f; s = min(jump[f, i], 2.2); n_ = int(.16 * R); e = np.arange(n_) / R; k = 1 + .10 * np.sin(i * 2.4) + rng.uniform(-.02, .02)
        soft = x[f + 1, i, 1] < .045 and abs(vel[f, i, 1]) > .3
        wood = sum(np.sin(2 * np.pi * q * k * e + i) * np.exp(-e * d) * g for q, d, g in ((980, 62, 1), (1730, 90, .7), (2890, 130, .45), (4600, 190, .25)))
        click = band(rng.standard_normal(n_), 1500, 7500) * np.exp(-e * 420) * .9; thud = np.sin(2 * np.pi * 128 * e) * np.exp(-e * 38)
        put(knocks, (f + 1) / rate + rng.uniform(0, .008), (thud * .9 + wood * .25) if soft else (wood + click), .42 * s ** .7); count += 1

# The child: a breath of wonder when it moves, another at the crash, then the laugh.
def breath(long, lo, hi, up): e = np.arange(int(long * R)) / R; return band(rng.standard_normal(len(e)), lo, hi) * np.sin(np.pi * np.clip(e / long, 0, 1) ** up)
child = np.zeros(N); put(child, 1.45, breath(.34, 900, 4200, 1.6), .055); put(child, 5.02, breath(.42, 900, 4600, 1.8), .085)
f = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{here}/voice/savannah/laugh-son.wav', '-f', 'f32le', '-ac', '1', '-ar', str(R), '-'], capture_output=True, check=True).stdout
laugh = np.frombuffer(f, np.float32).astype(float); laugh /= np.abs(laugh).max()
for when, up, g in ((7.02, (25, 34), .30), (8.10, (25, 33), .36), (9.12, (25, 35), .27)): put(child, when, resample_poly(laugh, *up), g)

# The room: its size heard in everything, a little air, a bird beyond the window.
def room(y, seed):
    g = np.random.default_rng(seed); n_ = int(.34 * R); e = np.arange(n_) / R; ir = low(g.standard_normal(n_) * np.exp(-e * 17), 5200); ir /= np.sqrt((ir ** 2).sum())
    return np.fft.irfft(np.fft.rfft(y, 2 * N) * np.fft.rfft(ir, 2 * N))[:N]
air = low(rng.standard_normal(N), 240, 1) * .010; bird = np.zeros(N)
for when, f0 in ((.5, 2900), (.72, 3150), (2.5, 2800), (8.9, 3000), (9.15, 2850)):
    e = np.arange(int(.13 * R)) / R; put(bird, when, np.sin(2 * np.pi * np.cumsum(f0 * (1 + .12 * np.sin(e * 90))) / R) * np.sin(np.pi * e / .13), .012)
bird = low(bird, 3600)
side = np.interp(T, [0, 3.2, 3.21, 5, 6.59, 6.6, 10], [-.05, .15, -.5, .2, .2, .35, .35]); hit = .25
near = np.interp(T, [0, 3.19, 3.21, 6.59, 6.61, 10], [.75, .75, 1, 1, .55, .55])
out = []
for ear, s in ((0, -1), (1, 1)): out.append(car * near * (1 + s * side) * .8 + knocks * near * (1 + s * hit) + child * (1 - s * .12) + room(car * .7 * near + knocks + child, 20 + ear) * .22 + air + bird * (1 + s * .5))
y = np.stack(out, 1) * step(0, .15, T)[:, None] * step(LONG, LONG - .25, T)[:, None]; y = np.tanh(y * 1.3) / 1.3; y *= .8 / np.abs(y).max()
if __name__ == '__main__':
    to = f'{here}/mix/toycar.m4a'
    with tempfile.TemporaryDirectory() as d:
        w = wave.open(f'{d}/a.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((y * 32767).astype('<i2').tobytes()); w.close()
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{d}/a.wav', '-af', 'loudnorm=I=-18:TP=-1.5', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', to], check=True)
    print(to, f'{count} knocks, fastest {speed.max():.2f} m/s')
