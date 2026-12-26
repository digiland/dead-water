"""Gives everyone's hands the proportions of real ones, and joints where real joints are.

The base body's fingers part too far out and their knuckles turn too near the tips: stubby fingers that fold in the wrong place. Here the
fingers grow out of a shorter palm, the knuckle joints go back into the hand, the thumb gets its whole first bone, and the skin is hung on the
bones anew: on the back it turns over the knuckle, on the palm side at the crease where the finger begins.
Usage: python3 cast/real_hands.py web/folk.bin out.bin      (once, on a file that has not been through it)"""
import sys
import numpy as np

src, dst = sys.argv[1:3]
F = np.fromfile(src, '<f4').copy()
FIN = 33

def dense(P):
    b, w = P[:, 3].astype(np.uint32), P[:, 4].astype(np.uint32)
    D, row = np.zeros((len(P), 64)), np.arange(len(P))
    W = [w % 256 / 255, w // 256 % 256 / 255, w // 65536 / 255]
    s = np.maximum(sum(W), 1)
    W = [x / s for x in W] + [np.maximum(1 - sum(W), 0)]
    for x, y in zip([b % 64, b // 64 % 64, b // 4096 % 64, b // 262144], W):
        np.add.at(D, (row, x), y)
    return D

def pack(P, D, rows):
    for i in rows:
        k = np.argsort(-D[i])[:4]
        q = np.round(D[i, k] / D[i, k].sum() * 255).astype(int)
        q[0] += 255 - q.sum()
        P[i, 3] = int(k[0]) + int(k[1]) * 64 + int(k[2]) * 4096 + int(k[3]) * 262144
        P[i, 4] = int(q[0]) + int(q[1]) * 256 + int(q[2]) * 65536

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def pchip(xs, ys, x):
    """A smooth curve through points that never swings past them."""
    xs, ys = np.array(xs, float), np.array(ys, float)
    h, d = np.diff(xs), np.diff(ys) / np.diff(xs)
    m = np.zeros_like(xs)
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    x = np.clip(x, xs[0], xs[-1])
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
    t = (x - xs[i]) / h[i]
    return (2*t**3 - 3*t**2 + 1) * ys[i] + (t**3 - 2*t**2 + t) * h[i] * m[i] + (-2*t**3 + 3*t**2) * ys[i + 1] + (t**3 - t**2) * h[i] * m[i + 1]

def along(p, line):
    """Where each point is along a bent line (in its length), how far from it, and the line's own direction there. Its zero is the second corner."""
    seg = np.diff(line, axis=0)
    long = np.linalg.norm(seg, axis=1)
    start = np.concatenate([[0], np.cumsum(long)]) - long[0]
    best = np.full(len(p), 1e9)
    s, way, foot = np.zeros(len(p)), np.zeros((len(p), 3)), np.zeros((len(p), 3))
    for i in range(len(seg)):
        u = seg[i] / long[i]
        t = (p - line[i]) @ u
        lo = -1e9 if i == 0 else 0
        hi = 1e9 if i == len(seg) - 1 else long[i]
        t = np.clip(t, lo, hi)
        q = line[i] + t[:, None] * u
        r = np.linalg.norm(p - q, axis=1)
        k = r < best
        best[k], s[k], way[k], foot[k] = r[k], (start[i] + t)[k], u, q[k]
    return s, best, way, foot

def at(line, s):
    seg = np.diff(line, axis=0)
    long = np.linalg.norm(seg, axis=1)
    start = np.concatenate([[0], np.cumsum(long)]) - long[0]
    i = int(np.clip(np.searchsorted(start, s) - 1, 0, len(seg) - 1))
    return line[i] + seg[i] / long[i] * (s - start[i])

for who in range(int(F[0])):
    a, b = int(F[1 + who]), int(F[2 + who])
    d = F[a:b]
    nv, nq = int(d[0]), int(d[1])
    P = d[91:91 + nv * 8].reshape(nv, 8)
    J = d[91 + nv * 8 + nq * 4 + int(d[2]) * 8 + int(d[3]) * 4 + int(d[4]) * 12:][:120].reshape(2, 5, 4, 3)
    D = dense(P)
    skin = np.floor(P[:, 5]) == 0
    others = (~skin) & (D[:, FIN:FIN + 28].sum(1) > 0.05)
    for side in range(2):
        sg = 1. if side == 0 else -1.
        wrist = d[8 + (10 + side * 9) * 3:][:3].astype(float)
        HAND, B = 13 + side * 6, FIN + side * 14
        j = J[side].astype(float)
        ax = j[2, 0] - wrist
        ax /= np.linalg.norm(ax)
        ay = j[1, 0] - j[4, 0]
        ay -= ax * (ay @ ax)
        ay /= np.linalg.norm(ay)
        A = np.stack([ax, ay, np.cross(ax, ay) * sg])
        mine = D[:, B:B + 14].sum(1) + D[:, HAND]
        v = np.nonzero(skin & (mine > .02))[0]
        q = (P[v, :3].astype(float) - wrist) @ A.T
        g = (j - wrist) @ A.T
        L = q[:, 0].max()
        w = D[v]
        own = np.stack([w[:, B + f * 3:B + min(f * 3 + 3, 14)].sum(1) for f in range(5)], 1)
        lines, S, R, W, T = [], [], [], [], []
        for f in range(1, 5):
            base = np.array([.10 * L, g[f, 0, 1] * .45, 0.])
            tip = g[f, 3] + (g[f, 3] - g[f, 2]) / np.linalg.norm(g[f, 3] - g[f, 2]) * .02 * L
            line = np.stack([base, g[f, 0], g[f, 1], g[f, 2], tip])
            lines.append(line)
            s, r, way, foot = along(q, line)
            S.append(s); R.append(r); W.append(way); T.append(foot)
        S, R = np.stack(S, 1), np.stack(R, 1)
        # Whose a point is: beyond the parting that of the finger it already goes with, in the palm that of whichever is near.
        near = np.exp(-(R / (.050 * L)) ** 2 * .5) + 1e-9
        near /= near.sum(1)[:, None]
        k = ss(.25, .80, own[:, 1:].sum(1))[:, None]
        G = own[:, 1:] / np.maximum(own[:, 1:].sum(1), 1e-6)[:, None] * k + near * (1 - k)
        G /= np.maximum(G.sum(1), 1e-9)[:, None]
        thumb = np.clip(own[:, 0] * 1.3, 0, 1)
        move = np.zeros_like(q)
        new = g.copy()
        size = [None, .93, 1., .95, .78]
        curves = []
        for f in range(1, 5):
            z = size[f]
            l1, l2, l3 = [np.linalg.norm(g[f, i + 1] - g[f, i]) / L for i in range(3)]
            part = .072 * (1 if f < 4 else .75)
            end = l1 + l2 + l3 + .02
            # Real lengths: first bone .240, second .143, and so to the tip, as parts of the hand's length.
            real = [.236 * z, .143 * z]
            back = [end - .118 * z - real[1] - real[0], end - .118 * z - real[1], end - .118 * z]
            xs = [-.40, -.30, part, l1, l1 + l2, end, end + .2]
            ys = [0, 0, back[0] + .066 * z - part, back[1] - l1, back[2] - l1 - l2, 0, 0]
            curves.append((xs, ys, back))
            step = pchip(xs, ys, S[:, f - 1] / L) * L
            move += (G[:, f - 1] * step)[:, None] * W[f - 1]
            for i in (1, 2):
                s0 = [l1, l1 + l2][i - 1]
                new[f, i] = at(lines[f - 1], (s0 + ys[2 + i]) * L)
            new[f, 0] = at(lines[f - 1], back[0] * L)
        q2 = q + move * (1 - thumb)[:, None]
        # The thumb's first bone reaches to the root of the hand.
        new[0, 0] = np.array([.115 * L, .125 * L, .035 * L])
        # The skin on its bones anew.
        N = np.zeros((len(v), 14))
        hand = np.ones(len(v))
        for f in range(1, 5):
            base = np.array([.10 * L, new[f, 0, 1] * .45, 0.])
            tip = lines[f - 1][-1]
            line = np.stack([base, new[f, 0], new[f, 1], new[f, 2], tip])
            s, r, way, foot = along(q2, line)
            up = (q2 - foot)
            up -= way * (up * way).sum(1)[:, None]
            z = np.array([0, 0, 1.])
            pn = z - way * (way @ z)[:, None]
            pn /= np.linalg.norm(pn, axis=1)[:, None]
            palm = ss(-.6, .7, (up * pn).sum(1) / np.maximum(np.linalg.norm(up, axis=1), .004 * L))
            c1 = np.linalg.norm(new[f, 1] - new[f, 0])
            c2 = c1 + np.linalg.norm(new[f, 2] - new[f, 1])
            k0 = ss((-.030 + .050 * palm) * L, (.040 + .045 * palm) * L, s)
            k1 = ss(c1 - (.030 - .004 * palm) * L, c1 + (.030 - .004 * palm) * L, s)
            k2 = ss(c2 - (.024 - .003 * palm) * L, c2 + (.024 - .003 * palm) * L, s)
            m = G[:, f - 1]
            N[:, f * 3] += m * (k0 - k0 * k1)
            if f < 4:
                N[:, f * 3 + 1] += m * (k0 * k1 - k0 * k1 * k2)
                N[:, f * 3 + 2] += m * k0 * k1 * k2
            else:
                N[:, 13] += m * k0 * k1
        N *= (1 - thumb)[:, None]
        # Thumb: what it had, and more of the ball of the hand over its longer first bone.
        t0 = w[:, B:B + 3]
        line = np.stack([new[0, 0] * np.array([.6, .6, .6]), new[0, 0], new[0, 1], new[0, 2], new[0, 3]])
        s, r, way, foot = along(q2, line)
        c1 = np.linalg.norm(new[0, 1] - new[0, 0])
        ball = ss(.05 * c1, .95 * c1, s) * (1 - ss(.10 * L, .19 * L, r)) * ss(-.02 * L, .06 * L, q2[:, 1] - .02 * L + .5 * q2[:, 2])
        ball = np.where(s < c1 * 1.02, ball, 0)
        have = t0.sum(1)
        N[:, 0] = t0[:, 0] + np.maximum(ball * .85 - have, 0) * (1 - N[:, 3:].sum(1))
        N[:, 1:3] = t0[:, 1:]
        tot = N.sum(1)
        N /= np.maximum(tot, 1)[:, None]
        # What belonged to the hand and its fingers is shared out anew; the forearm keeps its part.
        whole = w[:, HAND] + w[:, B:B + 14].sum(1)
        D[v, B:B + 14] = N * whole[:, None]
        D[v, HAND] = whole * (1 - N.sum(1))
        P[v, :3] = q2 @ A + wrist
        J[side] = (new @ A + wrist)
        # No single point may stand out.
        Q = d[91 + nv * 8:91 + nv * 8 + nq * 4].reshape(nq, 4).astype(int)
        if side == 0:
            E = np.unique(np.sort(np.vstack([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1), axis=0)
            E = np.vstack([E, E[:, ::-1]])
            n = np.maximum(np.bincount(E[:, 0], minlength=nv), 1)[:, None]
        for it in range(6 if nv < 90000 else 14):
            M = np.zeros_like(D)
            np.add.at(M, E[:, 0], D[E[:, 1]])
            D[v] += .6 * (M / n - D)[v]
            if it < (2 if nv < 90000 else 6):
                p = P[:, :3].astype(float)
                M = np.zeros_like(p)
                np.add.at(M, E[:, 0], p[E[:, 1]])
                keep = v[(q2[:, 0] < .93 * L) & (q2[:, 0] > .05 * L) & (thumb < .5)]
                P[keep, :3] = p[keep] + .35 * (M / n - p)[keep]
        pack(P, D, v)
        # Nails: past the last joint the finger's own measure, unused there, tells how far inside the nail a point is (5 is its edge, 7 its middle).
        for f in range(5):
            a0, e0 = new[f, 2], new[f, 3]
            m = D[v, B + min(f * 3 + 2, 13)] > .5
            x = (P[v[m], :3] - wrist) @ A.T
            u = e0 - a0
            l = np.linalg.norm(u)
            u /= l
            up = np.array([0, 0, -1.]) if f else np.array([0, 1., -.35])
            up -= u * (up @ u)
            up /= np.linalg.norm(up)
            w = np.cross(u, up)
            r = x - a0
            s, h, y = r @ u, r @ up, r @ w
            end = s.max()
            near = (s > end - .45 * l) & (s < end - .10 * l)
            c, half = (y[near].max() + y[near].min()) / 2, (y[near].max() - y[near].min()) / 2
            mid, tall = end - (.36 if f else .38) * l, (.30 if f else .33) * l
            g = 1 - (np.abs((s - mid) / tall) ** 2.6 + np.abs((y - c) / (.80 * half)) ** 2.6) ** (1 / 2.6)
            top = h > np.median(h[near]) + .10 * half
            k = top & (g > -.9)
            i = v[m][k]
            P[i, 7] = np.maximum(P[i, 7], 5 + 2 * g[k])
        if side == 0:
            print(who, 'hand', round(L * 1000), 'knuckles', (new[1:, 0, 0] / L).round(3), 'first bones', [round(float(np.linalg.norm(new[f, 1] - new[f, 0]) / L), 3) for f in range(5)], 'other things on it', int(others.sum()))
F.tofile(dst)
