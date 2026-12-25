"""Picks recorded hand actions and packs them for the engine as web/takes.bin.

Source: MOVMUS-UJI (Roda-Sales, Jarque-Bou, Bayarri-Porcar, Gracia-Ibanez), Zenodo 14227751, CC BY 4.0; see data/NOTICES.md.
For each action the most typical of the 26 people is taken: the one nearest to everyone's middle, moment for moment, with nothing missing.
Usage: python3 -I cast/hand_takes.py angles.npz web/takes.bin

File, all 32-bit floats: how many actions; then for each 16 numbers (task, where it starts, frames, frames a second, hands, how many parts,
up to 8 part starts in seconds, 2 spare); then the frames: 18 angles of the right hand, 18 of the left, in degrees, all nought for a
hand flat on a table: thumb root bend and spread, thumb knuckle, thumb tip; first finger knuckle, spread, middle joint; middle finger knuckle,
middle joint; ring knuckle, spread, middle joint; arch; little knuckle, spread, middle joint; wrist bend and tilt."""
import sys
import numpy as np

z = np.load(sys.argv[1])
P, T, E, AT, A = z['p'], z['t'], z['e'], z['at'], z['a']
WANT = [102, 103, 173, 174, 175, 302, 307, 310, 311, 317, 319, 325, 327, 328, 329, 330, 331, 333, 335, 336, 338, 341, 344, 345, 350, 109, 145, 153, 154, 155] + [int(x) for x in sys.argv[3:]]
RATE = 30

def fill(x):
    ok = np.isfinite(x)
    return np.zeros_like(x) if not ok.any() else np.interp(np.arange(len(x)), np.nonzero(ok)[0], x[ok])

heads, frames, at = [], [], 0
for task in WANT:
    parts = sorted(set(E[T == task]))
    takes = {}
    for who in np.unique(P[T == task]):
        rows = [np.nonzero((T == task) & (P == who) & (E == e))[0] for e in parts]
        if any(len(r) != 1 for r in rows):
            continue
        seg = [A[AT[r[0]]:AT[r[0] + 1]] for r in rows]
        if any(len(s) < 15 for s in seg):
            continue
        gap = [seg[i + 1][0, 0] - seg[i][-1, 0] for i in range(len(seg) - 1)]
        if gap and (max(gap) > .3 or min(gap) < -.05):
            continue
        takes[who] = seg
    if len(takes) < 3:
        print(task, 'left out: whole takes', len(takes)); continue
    use = [1 + i for i in range(36) if i != 12]
    lost = {w: np.mean([~np.isfinite(s[:, use]) for x in s_ for s in [x]][0]) for w, s_ in takes.items()}
    def norm(s_):
        return np.concatenate([np.stack([np.interp(np.linspace(0, len(s) - 1, 20), np.arange(len(s)), fill(s[:, c])) for c in use], 1) for s in s_])
    N = {w: norm(s) for w, s in takes.items()}
    mid = np.median(np.stack(list(N.values())), 0)
    dur = np.median([sum(len(x) for x in s) for s in takes.values()])
    def far(w):
        bad = max(np.mean(~np.isfinite(s[:, use]), 0).max() for s in takes[w])
        return np.sqrt(np.mean((N[w] - mid) ** 2)) + 40 * abs(np.log(sum(len(x) for x in takes[w]) / dur)) / 4 + 400 * bad
    best = min(takes, key=far)
    seg = takes[best]
    t0 = seg[0][0, 0]
    X = np.concatenate(seg)
    t = X[:, 0] - t0
    n = int(t[-1] * RATE) + 1
    k = np.ones(4) / 4
    out = np.zeros((n, 36))
    for c in range(36):
        v = fill(X[:, 1 + c])
        v = np.convolve(np.pad(v, (2, 1), 'edge'), k, 'valid')[:len(t)]
        out[:, c] = np.interp(np.arange(n) / RATE, t, v)
    starts = [s[0, 0] - t0 for s in seg][:8]
    hands = 1 + int(np.abs(X[:, 19:]).max() > 0)
    heads.append([task, at, n, RATE, hands, len(starts)] + starts + [0] * (8 - len(starts)) + [0, 0])
    frames.append(out); at += n
    jump = np.abs(np.diff(out, axis=0)).max() * RATE
    print(task, 'person', best, 'of', len(takes), 'off the middle', round(float(far(best)), 1), 's', round(n / RATE, 1), 'hands', hands, 'parts', [round(float(x), 2) for x in starts], 'fastest deg/s', round(float(jump)))
H = np.array(heads)
np.concatenate([[len(heads)], H.ravel(), np.concatenate(frames).ravel()]).astype('<f4').tofile(sys.argv[2])
