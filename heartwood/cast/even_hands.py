"""Evens out how the skin of the hands hangs on its bones, so that no single point stands out of a bent finger.
Usage: python3 cast/even_hands.py web/folk.bin   (writes the file anew; running it again changes almost nothing)"""
import sys
import numpy as np

path = sys.argv[1]
f = np.fromfile(path, '<f4').copy()
N = int(f[0])

def dense(P):
    b, w = P[:, 3].astype(np.uint32), P[:, 4].astype(np.uint32)
    D, row = np.zeros((len(P), 64)), np.arange(len(P))
    W = [w % 256 / 255, w // 256 % 256 / 255, w // 65536 / 255]
    s = np.maximum(sum(W), 1)
    W = [x / s for x in W] + [np.maximum(1 - sum(W), 0)]
    for x, y in zip([b % 64, b // 64 % 64, b // 4096 % 64, b // 262144], W):
        np.add.at(D, (row, x), y)
    return D

for who in range(N):
    a, b = int(f[1 + who]), int(f[2 + who])
    d = f[a:b]
    nv, nq = int(d[0]), int(d[1])
    P = d[91:91 + nv * 8].reshape(nv, 8)
    Q = d[91 + nv * 8:91 + nv * 8 + nq * 4].reshape(nq, 4).astype(int)
    D = dense(P)
    E = np.unique(np.sort(np.vstack([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1), axis=0)
    E = np.vstack([E, E[:, ::-1]])
    n = np.maximum(np.bincount(E[:, 0], minlength=nv), 1)[:, None]
    hand = (np.floor(P[:, 5]) == 0) & (D[:, 33:61].sum(1) > 0.02)
    if hand.sum() == 0:
        continue
    was = D.copy()
    for _ in range(4):
        M = np.zeros_like(D)
        np.add.at(M, E[:, 0], D[E[:, 1]])
        D[hand] += 0.6 * (M / n - D)[hand]
    # Points of the skin itself that stand out by more than a hair are laid back too.
    p = P[:, :3].astype(np.float64)
    M = np.zeros_like(p)
    np.add.at(M, E[:, 0], p[E[:, 1]])
    off = M / n - p
    far = np.linalg.norm(off, axis=1)
    out = hand & (far > 0.0009)
    p[out] += 0.7 * off[out]
    P[:, :3] = p
    for i in np.nonzero(hand)[0]:
        k = np.argsort(-D[i])[:4]
        w = D[i, k] / D[i, k].sum()
        q = np.round(w * 255).astype(int)
        q[0] += 255 - q.sum()
        P[i, 3] = int(k[0]) + int(k[1]) * 64 + int(k[2]) * 4096 + int(k[3]) * 262144
        P[i, 4] = int(q[0]) + int(q[1]) * 256 + int(q[2]) * 65536
    print(who, 'points', int(hand.sum()), 'laid back', int(out.sum()), 'largest change', round(float(np.abs(D - was).sum(1).max() / 2), 3))
f.tofile(path)
