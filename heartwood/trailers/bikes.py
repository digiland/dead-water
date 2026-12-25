# The sound of the motorbikes' funeral (shots 596 and 597): rain on umbrellas, a bell, engines that speak and cry. All of it is worked out here.
# python3 trailers/bikes.py OUT.wav. The beats are those of src/bikes.blood (RITE_WORDS, RITE_SOBS).
import sys, wave
import numpy as np
R = 48000; T = 5.0; N = int(R * T); t = np.arange(N) / R; rng = np.random.default_rng(7)
WORDS = [(0.10, 0.16, 0.8), (0.30, 0.14, 0.6), (0.48, 0.26, 1.0), (0.92, 0.12, 0.6), (1.08, 0.14, 0.7), (1.26, 0.32, 1.0), (1.78, 0.13, 0.7), (1.95, 0.30, 0.9), (2.45, 0.45, 0.6), (3.10, 0.20, 0.7), (3.36, 0.24, 0.8), (3.75, 0.40, 0.6), (4.40, 0.35, 0.5)]
SOBS = [2.86, 3.12, 3.36, 3.86, 4.42]
CUT = 2.75

def step(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def band(x, lo, hi, k=2):
    f = np.fft.rfftfreq(len(x), 1 / R); g = 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * k)) / np.sqrt(1 + (f / hi) ** (2 * k)); return np.fft.irfft(np.fft.rfft(x) * g, len(x))
def ring(x, f, q):
    # One resonance whose pitch may move: a leaky turning number.
    y = np.zeros(len(x)); a = 0j; r = np.exp(-np.pi * f / q / R); w = np.exp(2j * np.pi * f / R)
    m = r * w
    for i in range(len(x)): a = a * m[i] + x[i]; y[i] = a.imag
    return y * (1 - r)
def engine(rate, much, uneven, rough, seed):
    # Pulses of an engine: `rate` firings a second. Two cylinders in a V do not fire evenly.
    g = np.random.default_rng(seed); x = np.zeros(N); ph = 0.0; k = 0; due = 1.0; size = 1.0
    for i in range(N):
        ph += rate[i] / R
        if ph >= due:
            ph -= due; k += 1; due = 1 + uneven * (1 if k % 2 else -1) + g.normal() * rough * .10; size = 1 + g.normal() * rough
            n = min(int(R * .006), N - i); x[i:i + n] += size * much[i] * np.sin(np.pi * np.linspace(0, 1, n)) * np.exp(-np.linspace(0, 3, n)) * (1 + .5 * g.normal(size=n))
    return x

# Rain: a soft wide hiss, and drops on tight cloth.
hiss = band(rng.normal(size=N), 500, 6500, 1); hiss *= .012 / hiss.std(); low = band(rng.normal(size=N), 90, 420, 2); low *= .012 / low.std()
cloth = np.zeros(N)
for _ in range(int(150 * T)):
    i = rng.integers(0, N - 2400); n = 2400; e = np.arange(n) / R; f = rng.uniform(210, 620)
    cloth[i:i + n] += rng.uniform(.1, 1) ** 2 * np.sin(2 * np.pi * f * e * (1 - 2.0 * e)) * np.exp(-e * rng.uniform(90, 190))
cloth = band(cloth, 160, 2600, 1) * .060
near = 1 + .5 * step(CUT - .02, CUT + .02, t)
rain = hiss + low + cloth * near
# The old one: a slow big twin, whose pipe opens and closes like a mouth.
voice = np.zeros(N); pitch = np.full(N, 15.0)
for n, (a, l, k) in enumerate(WORDS):
    e = k * step(a - .02, a + .05, t) * (1 - step(a + l - .05, a + l + .06, t)); voice = np.maximum(voice, e)
    pitch += e * (17 + 9 * np.sin(n * 2.3) - 12 * step(a, a + l, t))
x = engine(pitch, .20 + voice, .19, .22, 3)
f1 = 190 + 330 * voice + 60 * np.sin(2 * np.pi * 3.1 * t); f2 = 640 + 720 * np.interp(t, [w[0] + w[1] / 2 for w in WORDS], [(.2 + .8 * ((i * 37) % 11) / 10) for i in range(len(WORDS))])
parts = [(ring(x, f1, 5.0), .8), (ring(x, f2, 6.0), 1.0), (ring(x, 2 * f2 + 500, 6.0), .35), (band(x, 45, 170), .55)]
old = sum(p / np.sqrt((p ** 2).mean()) * k for p, k in parts); old = np.tanh(old * .55)  # a small speaker has to carry it too
old *= .46 / np.abs(old).max(); old *= 1 - .62 * step(CUT - .02, CUT + .02, t)
# The scooter: a small two-stroke. Each sob goes up quickly, breaks, and slides down.
much = np.zeros(N); rate = np.full(N, 46.0)
for i, b in enumerate(SOBS):
    e = step(b - .05, b + .03, t) * (1 - step(b + .10, b + (.30 if i < 3 else .55), t)); much = np.maximum(much, e * (.75 + .25 * (i % 2)))
    rate += e * (130 + 25 * i - 95 * step(b, b + .45, t)) * (1 + .07 * np.sin(2 * np.pi * 11 * t))
y = engine(rate, .10 * step(CUT - .1, CUT, t) + much, 0, .16, 5)
small = ring(y, 560 + 620 * much, 6.0) + ring(y, 1750 + 500 * much, 8.0) * .55 + band(y, 200, 900) * .3
small *= .48 / np.abs(small).max()
# Everybody else ticks over, far down.
idle = sum(band(engine(np.full(N, r), np.full(N, .5), .15, .2, 20 + i), 40, 260) * .5 for i, r in enumerate([11.3, 12.7, 14.1])); idle *= .040 / np.abs(idle).max()
# A bell far off, and a low held chord under it that opens when the umbrella comes over.
bell = np.zeros(N)
for r, k, d in [(.5, .6, .5), (1, 1, .8), (1.19, .7, 1.1), (1.5, .4, 1.5), (2, .6, 1.7), (2.74, .3, 2.6), (3.76, .2, 3.6)]: bell += k * np.sin(2 * np.pi * 174.6 * r * t) * np.exp(-t * d)
bell = band(bell * step(0, .006, t), 60, 2200) * .034
chord = np.zeros(N)
for f, a, b in [(87.31, 1, 1), (130.81, .7, .7), (207.65, .6, 0), (220.0, 0, .7), (261.63, .3, .6), (349.23, 0, .4)]:
    k = a + (b - a) * step(3.6, 4.2, t)
    for d in (-.35, 0, .4): chord += k * sum(np.sin(2 * np.pi * (f + d) * h * t + h * d * 9 + .004 * h * f / 5 * np.sin(2 * np.pi * 5.2 * t)) / h ** 1.7 for h in range(1, 7))
chord = band(chord, 60, 1500, 1); chord *= .065 / np.abs(chord).max(); chord *= .5 + .5 * step(0, 3.8, t)
# Cloth and a wet shackle as the umbrella moves.
move = step(3.45, 3.75, t) * (1 - step(3.95, 4.3, t)); rustle = band(rng.normal(size=N), 700, 3800, 1) * move * .012
def room(x, s):
    g = np.random.default_rng(s); n = int(R * .9); h = g.normal(size=n) * np.exp(-np.arange(n) / R * 6.5); h[:int(R * .012)] = 0; h /= np.sqrt((h ** 2).sum()); m = len(x) + n
    return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[:len(x)]
if len(sys.argv) > 2:
    for a, b, v, n in ((0.48, 0.74, old, 'the old one'), (3.12, 3.34, small, 'the scooter')):
        i = slice(int(a * R), int(b * R)); q = lambda z: 10 * np.log10((band(z[i], 400, 3000) ** 2).mean()); print(n, 'over the rain, 400 to 3000 Hz: %.1f dB' % (q(v) - q(rain + bell + chord)))
out = []
for s, side in ((0, 1), (1, -1)):
    dry = old * (1 + .10 * side * (-1)) + small * (1 + .14 * side) + idle
    w = np.roll(rain, 911 * s) * 1.0 + dry + rustle * (1 + .3 * side) + bell + chord + .16 * room(old + small, 40 + s) + .35 * room(bell, 50 + s)
    out.append(w)
o = np.stack(out, 1) * (step(0, .10, t) * (1 - step(4.72, 5.0, t)))[:, None]; o = np.tanh(o / np.abs(o).max() * 1.15) * .80
with wave.open(sys.argv[1], 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(R); f.writeframes((o * 32767).astype('<i2').tobytes())
