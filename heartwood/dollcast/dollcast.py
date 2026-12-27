"""Makes a ready-made figure fit to act: web/doll.bin, web/doll-colour.jpg, web/doll-normal.jpg (read by src/eng_doll.blood).

The toddler is the "Baby Toddler" of Grab3D (https://grab3d.com/models/characters/baby-character/), given to everybody under CC0. It comes as one closed skin with 24 bones and painted eyes.
Here the lids and the lips are cut open along their edges, real eyeballs and the inside of a mouth are put in, thumbs and fingers get joints, the hips are tied to the bones anew
so that it can sit, and the face learns its movements.

    python3 -I dollcast/dollcast.py FOLDER     the folder holds what unpack.py and fewer.mjs wrote"""
import sys, os, numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
F = sys.argv[1] + '/'; WEB = os.path.dirname(os.path.abspath(__file__)) + '/../web/'
d = np.load(F + 'raw.npz'); T = np.fromfile(F + 'ts.u32', '<u4').reshape(-1, 3).astype(int); use, T = np.unique(T, return_inverse=True); T = T.reshape(-1, 3)
P = d['POSITION'][use].astype(float); N = d['NORMAL'][use].astype(float); U = d['TEXCOORD_0'][use].astype(float); J = d['JOINTS_0'][use].astype(int); Wg = d['WEIGHTS_0'][use].astype(float)
NB = 34; W = np.zeros((len(P), NB)); np.add.at(W, (np.arange(len(P))[:, None], J), Wg); W /= W.sum(1, keepdims=True)
HIPS, LUP, LLO, LFO, LTO, RUP, RLO, RFO, RTO, SP2, SP1, SPI, LSH, LAR, LFA, LHA, NEC, HEA, HE, HF, RSH, RAR, RFA, RHA, EYL, EYR, LF1, LF2, LT1, LT2, RF1, RF2, RT1, RT2 = range(34)
def step(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
px = lambda x, y: (-.07 + np.asarray(x, float) * 1e-4, .765 - np.asarray(y, float) * 1e-4)

# ---- Finer round eyes and mouth ----
def weld(P): return np.unique(np.round(P * 1e6).astype(int), axis=0, return_inverse=True)[1].ravel()
def smooth_n(P, T):
    w = weld(P); n = np.zeros((w.max() + 1, 3)); t = w[T]; g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    for k in range(3): np.add.at(n, t[:, k], g)
    n = n[w]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
CX = .0035; EYES = [np.array([-.0288, .7075, .0690]), np.array([.0359, .7074, .0687])]; BALL = .0171
def near(P): return (P[:, 2] > .05) & ((((P[:, 0] + .0275) / .017) ** 2 + ((P[:, 1] - .7085) / .013) ** 2 < 1) | (((P[:, 0] - .0350) / .017) ** 2 + ((P[:, 1] - .7085) / .013) ** 2 < 1) | (((P[:, 0] - CX) / .034) ** 2 + ((P[:, 1] - .657) / .014) ** 2 < 1))
for _ in range(2):
    n = smooth_n(P, T); w = weld(P); m = near(P[T].mean(1)); E = {}
    for f in np.flatnonzero(m):
        for a, b in ((0, 1), (1, 2), (2, 0)): E[tuple(sorted((w[T[f, a]], w[T[f, b]])))] = 1
    new = {}; add = []; out = []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in new:
            q = (P[a] + P[b]) / 2; q = q + .6 * .5 * ((-(q - P[a]) @ n[a]) * n[a] + (-(q - P[b]) @ n[b]) * n[b]); new[k] = len(P) + len(add); add.append((q, (N[a] + N[b]) / 2, (U[a] + U[b]) / 2, (W[a] + W[b]) / 2))
        return new[k]
    for t in T:
        s = [tuple(sorted((w[t[a]], w[t[(a + 1) % 3]]))) in E for a in range(3)]; c = sum(s)
        if c == 0: out.append(t); continue
        if c == 3: a, b, e = mid(t[0], t[1]), mid(t[1], t[2]), mid(t[2], t[0]); out += [(t[0], a, e), (a, t[1], b), (e, b, t[2]), (a, b, e)]; continue
        k = s.index(True) if c == 1 else (s.index(False) + 1) % 3; a, b, e = t[k], t[(k + 1) % 3], t[(k + 2) % 3]
        if c == 1: q = mid(a, b); out += [(a, q, e), (q, b, e)]
        else: q, r = mid(a, b), mid(b, e); out += [(q, b, r), (a, q, r), (a, r, e)]
    T = np.array(out); P, N, U, W = (np.concatenate([o, np.array([x[i] for x in add])]) for i, o in enumerate((P, N, U, W)))
print('after refining', len(P), len(T))

# ---- The cuts ----
def ring(pts):
    x, y = px(*np.array(pts).T); p = np.stack([x, y], 1); p = np.r_[p, p[:1]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; c = CubicSpline(s, p, bc_type='periodic'); return c(np.linspace(0, s[-1], 400, endpoint=False))
RING = [ring([(264, 566), (280, 543), (303, 520), (333, 505), (366, 499), (400, 497), (440, 499), (470, 506), (500, 522), (519, 548), (526, 575), (515, 597), (490, 610), (455, 620), (415, 625), (375, 622), (335, 611), (300, 596), (275, 580)]),
        ring([(921, 582), (932, 560), (950, 536), (975, 514), (1005, 501), (1040, 497), (1075, 499), (1110, 506), (1140, 518), (1165, 534), (1184, 556), (1172, 582), (1145, 602), (1110, 617), (1070, 625), (1030, 624), (990, 619), (955, 610), (932, 598)])]
def inside(p, r): 
    a, b = r, np.roll(r, -1, 0); x, y = p[:, 0:1], p[:, 1:2]; c = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1] + 1e-15) + a[:, 0]); return c.sum(1) % 2 == 1
def far(p, r): k = cKDTree(np.concatenate([r + (np.roll(r, -1, 0) - r) * u for u in (0, .33, .66)])); l = k.query(p[:, :2])[0]; return np.where(inside(p, r), -l, l)
lx, ly = px(*np.array([(478, 1050), (500, 1056), (540, 1064), (570, 1071), (600, 1073), (650, 1070), (690, 1067), (735, 1068), (780, 1067), (820, 1067), (860, 1068), (900, 1067), (940, 1064), (965, 1056), (985, 1048)]).T); LINE = CubicSpline(lx, ly); line = lambda x: LINE(np.clip(x, lx[0], lx[-1]))
HALF = .0213; side = np.zeros(len(P), int)   # 1: on the upper lip's edge, -1 on the lower's
def cut(f, sel, keep_in):
    """Splits the chosen triangles where f is nought. Without `keep_in` what is below nought goes; else both stay, each with points of its own along the cut."""
    global P, N, U, W, T, side
    out = []; add = []; new = {}
    def at(a, b, s):
        k = (min(a, b), max(a, b), s)
        if k not in new: u = f[a] / (f[a] - f[b]); new[k] = len(P) + len(add); add.append([x[a] + (x[b] - x[a]) * u for x in (P, N, U, W)] + [s])
        return new[k]
    for i, t in enumerate(T):
        if not sel[i]: out.append(t); continue
        g = f[t]
        for s in ((1, -1) if keep_in else (1,)):
            h = g * s
            if (h <= 0).all(): continue
            if (h >= 0).all(): out.append(t); continue
            poly = []
            for a in range(3):
                b = (a + 1) % 3
                if h[a] >= 0: poly.append(t[a])
                if h[a] * h[b] < 0: poly.append(at(t[a], t[b], s))
            for a in range(1, len(poly) - 1): out.append((poly[0], poly[a], poly[a + 1]))
    T = np.array(out); n = [np.array([x[i] for x in add]) for i in range(4)]; side = np.r_[side, [x[4] for x in add] if keep_in else [0] * len(add)]; P, N, U, W = (np.concatenate(z) for z in zip((P, N, U, W), n)); return set(range(len(P) - len(add), len(P)))
snap = lambda f: np.where(abs(f) < 2e-5, 2e-5, f)
front = lambda: P[T][:, :, 2].min(1)
for e in (0, 1):
    f = snap(far(P, RING[e]) if 0 else np.where((abs(P[:, 0] - EYES[e][0]) < .02) & (abs(P[:, 1] - .7085) < .015) & (P[:, 2] > .05), far(P, RING[e]), 1.)); cut(f, front() > .05, False)
c = P[T].mean(1); f = snap(P[:, 1] - line(P[:, 0])); cut(f, (front() > .07) & (abs(P[T][:, :, 0] - CX).max(1) < HALF) & (abs(c[:, 1] - line(c[:, 0])) < .006), True)
print('after cutting', len(P), len(T), 'lip points', (side == 1).sum(), (side == -1).sum())

# ---- What moves with which bone ----
B = np.zeros((NB, 3)); import json; rig = json.load(open(F + 'rig.json')); inv = d['inv'].reshape(-1, 4, 4).transpose(0, 2, 1)
for i in range(24): B[i] = np.linalg.inv(inv[i])[:3, 3]
print('bones', [(n, b.round(3).tolist()) for n, b in zip(rig['names'], B) if n in ('Hips', 'LeftUpLeg', 'LeftHand', 'Head')])
x, y, z = P.T
# Hips: what bends when it sits is the groin; the belly stays where it is.
fold = np.zeros(len(P)); legs = W[:, LUP:RTO + 1].sum(1); body = W[:, [HIPS, SP2, SP1, SPI, NEC, LSH, RSH, LAR, RAR]].sum(1)
for s, up in ((1, LUP), (-1, RUP)):
    h = B[up]; out_ = np.array([s * .62, -.785]); l = (x - s * .004 - 0) * out_[0] + (y - .272) * out_[1] - .0; g = (x * s - .020) * .62 - (y - .300) * .785
    g += .35 * np.minimum(z - h[2], 0)   # behind, the seat goes with the hips further down
    k = step(-.030, .030, g) * step(-.012, .014, x * s) * step(.43, .39, y); own = np.arange(LUP, LTO + 1) + (0 if s == 1 else 4)
    low = step(.26, .22, y); old = W[:, own].copy(); W[:, own] = np.where(((y < .43) & (x * s > -.02) & (legs + W[:, HIPS] > .3))[:, None], 0, old)
    m = (y < .43) & (x * s > -.02) & (legs + W[:, HIPS] > .3); other = np.arange(LUP, LTO + 1) + (4 if s == 1 else 0)
    below = old[:, 1:] ; bs = below.sum(1); fold = np.where(m, np.maximum(fold, 0) + k, fold)
    W[m, up] = (k * (1 - np.clip(bs, 0, 1)))[m]; W[np.ix_(m, own[1:])] = (below * np.maximum(k, step(0, .5, bs))[:, None])[m]
up_ = np.stack([W[:, i] for i in range(NB)], 1); lsum = W[:, LUP:RTO + 1].sum(1); m = (y < .43) & (legs + W[:, HIPS] > .2); trunk = np.zeros((len(P), 2)); trunk[:, 1] = step(.34, .43, y); trunk[:, 0] = 1 - trunk[:, 1]
W[np.ix_(m, [HIPS, SP2])] = (trunk * np.clip(1 - lsum, 0, 1)[:, None])[m]; W[np.ix_(m, [SP1, SPI])] = 0; W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
# Hair, face and ears are one with the head.
hd = step(.600, .628, y) * np.where(z > .03, 1, step(.60, .64, y)) ; hd = np.where((abs(x) < .16) & (y > .59), np.maximum(hd, W[:, HEA]), 0); W *= (1 - hd)[:, None]; W[:, HEA] += hd - 0; W /= W.sum(1, keepdims=True)
# Which part of a hand belongs to the thumb: what is nearer to its tip than to the other fingers' when one walks along the skin.
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra, connected_components
def walk(seed):
    w = weld(P); k = w.max() + 1; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); m = (abs(P[e][:, :, 0]) > .215).all(1) & (P[e][:, :, 1] < .41).all(1); e = e[m]
    g = coo_matrix((np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1) + 1e-9, (w[e[:, 0]], w[e[:, 1]])), shape=(k, k)).tocsr(); g = g.maximum(g.T); l = dijkstra(g, indices=np.unique(w[seed]), min_only=True); return np.minimum(l[w], 1.)
def tips(s):
    w = weld(P); m = (P[:, 0] * s > .215) & (P[:, 1] < .340); e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); e = e[m[e].all(1)]; l = connected_components(coo_matrix((np.ones(len(e)), (w[e[:, 0]], w[e[:, 1]])), shape=(w.max() + 1,) * 2), directed=False)[1][w]
    t = np.flatnonzero(m & (l == l[np.argmin(np.where(m, np.linalg.norm(P - [s * .244, .330, .048], axis=1), 9))])); return t, np.setdiff1d(np.flatnonzero(m), t)
for i, s, ha, (f1, f2, t1, t2) in ((0, 1, LHA, (LF1, LF2, LT1, LT2)), (1, -1, RHA, (RF1, RF2, RT1, RT2))):
    m = (x * s > .222) & (y < .40); X = x * s; W[m] = np.where((step(.402, .388, y))[m, None] > 0, W[m], W[m])
    hand = np.where(m, step(.405, .390, y), 0); a_, b_ = tips(s); la, lb = walk(a_), walk(b_); print('thumb', len(a_), 'fingers', len(b_)); th = np.where(y < .340, la < 1e-6, step(-.002, .010, lb - la)) * step(.396, .366, y) * hand; dy = 0 if s == 1 else .004
    f = step(.362 + dy, .342 + dy, y) * hand * (1 - step(0, .5, th)); g = step(.333 + dy, .316 + dy, y); tt = step(.352, .340, y)
    W[m] *= (1 - np.clip(th + f, 0, 1))[m, None]; W[m, t1] = (th * (1 - tt))[m]; W[m, t2] = (th * tt)[m]; W[m, f1] = (f * (1 - g))[m]; W[m, f2] = (f * g)[m]
    B[f1] = (s * .2680, .352 + dy, .022); B[f2] = (s * .2730, .325 + dy, .022); B[t1] = (s * .2480, .374, .034); B[t2] = (s * .2450, .347, .043)
W /= W.sum(1, keepdims=True); B[EYL], B[EYR] = EYES[1], EYES[0]

# ---- The face's movements ----
G = lambda ex, ey, sx, sy: np.exp(-(ex / sx) ** 2 - (ey / sy) ** 2)
head = (z > .02) & (y > .60) & (y < .76) & (abs(x - CX) < .085); L = line(x); ux = (x - CX); u = np.clip(abs(ux) / HALF, 0, 1); sg = np.sign(ux)
under = np.where(side == 1, 0, np.where(side == -1, 1, (y < L - 1.9e-5) * 1.0)); below_ = np.maximum(L - y, 0)
jaw = under * step(.074, .040, abs(ux)) * step(-.005, .045, z) * np.where(abs(ux) < HALF, (1 - u ** 2.6) + u ** 2.6 * step(.0, .022, below_), step(.0, .022, below_ - .25 * (abs(ux) - HALF)))
D = {}
def rolled(q, w, deg): # about the joint of the jaw
    a = np.radians(deg) * w; r = q - np.array([0, .674, .012]); return np.stack([0 * a, np.cos(a) * r[:, 1] - np.sin(a) * r[:, 2] - r[:, 1], np.sin(a) * r[:, 1] + np.cos(a) * r[:, 2] - r[:, 2]], 1)
Z = np.zeros((len(P), 3)); H = head[:, None]
D['open'] = H * rolled(P, jaw, 15.); D['open'][:, 1] += head * (1 - under) * G(ux, y - L, .013, .006) * .0010; D['open'][:, 0] -= head * sg * .0016 * G(abs(ux) - HALF, y - L, .010, .012)
cor = G(abs(ux) - HALF - .001, y - L, .0115, .0125); che = G(abs(ux) - .036, y - .676, .017, .014); s_ = Z.copy()
s_[:, 0] = sg * (.0046 * cor + .0022 * che) + ux * .10 * G(ux, y - L, HALF, .008); s_[:, 1] = .0054 * cor + .0040 * che + .0014 * (1 - under) * G(ux, y - L, .012, .006); s_[:, 2] = -.0014 * cor + .0050 * che - .0012 * G(ux, y - L, .014, .008); D['smile'] = H * s_
b_ = Z.copy(); b_[:, 1] = .0062 * np.exp(-((y - .7275) / .0085) ** 2) * step(.004, .016, abs(ux)) * step(.066, .050, abs(ux)) + .0026 * np.exp(-((y - .741) / .009) ** 2) * step(.06, .04, abs(ux)); D['brow'] = H * b_
o_ = Z.copy(); o_[:, 0] = -sg * .0058 * G(abs(ux) - HALF, y - L, .011, .013); lip = G(ux, y - L, .013, .008); o_[:, 2] = .0030 * lip; o_[:, 1] = .0012 * lip * np.where(under > .5, -1, 1); D['round'] = H * o_
D['lid'] = Z.copy(); D['squint'] = Z.copy(); lid = np.zeros(len(P))
for e in (0, 1):
    r = RING[e]; k = np.argsort(r[:, 0]); a, b = r[:, 0].argmin(), r[:, 0].argmax(); lo_, hi_ = min(a, b), max(a, b); arcs = [r[lo_:hi_ + 1], np.r_[r[hi_:], r[:lo_ + 1]]]; arcs.sort(key=lambda q: -q[:, 1].mean())
    up, dn = (lambda q: (lambda X: np.interp(X, q[np.argsort(q[:, 0]), 0], q[np.argsort(q[:, 0]), 1])))(arcs[0]), (lambda q: (lambda X: np.interp(X, q[np.argsort(q[:, 0]), 0], q[np.argsort(q[:, 0]), 1])))(arcs[1])
    X = np.clip(x, r[:, 0].min(), r[:, 0].max()); m = head & (abs(x - EYES[e][0]) < .019) & (abs(y - .7085) < .022) & (z > .05); edge = step(.0055, 0, abs(x - X)); mid_ = (up(X) + dn(X)) / 2; hi = y > mid_; gap = up(X) - dn(X)
    wu = np.where(hi, step(.0088, .0014, y - up(X)), 0) * edge; wd = np.where(hi, 0, step(.0105, .0012, dn(X) - y)) * edge
    D['lid'][m, 1] += (-wu * (gap - .0008))[m]; D['squint'][m, 1] += (wd * gap * .34 - wu * gap * .10)[m]; lid[m] = (np.maximum(wu, wd) > .02)[m] * (e + 1)
    D['squint'][m, 2] += (.0010 * wd)[m]

# ---- Eyeballs, and the inside of the mouth ----
kind = np.zeros(len(P)); parts = []
def add(p, uv, w, k, quads, moves=None):
    global P, N, U, W, kind, T, lid, side
    o = len(P); n = len(p); P = np.r_[P, p]; N = np.r_[N, np.zeros((n, 3))]; U = np.r_[U, uv]; W = np.r_[W, w]; kind = np.r_[kind, np.full(n, k)]; lid = np.r_[lid, np.zeros(n)]; side = np.r_[side, np.zeros(n, int)]
    q = np.array(quads) + o; T = np.r_[T, q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    for s in D: D[s] = np.r_[D[s], moves[s] if moves and s in moves else np.zeros((n, 3))]
def one(n, b): w = np.zeros((n, NB)); w[:, b] = 1; return w
def grid(a, b): return [(i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j) for i in range(a - 1) for j in range(b - 1)]
for e, b in ((1, EYL), (0, EYR)):
    a, t = np.meshgrid(np.linspace(0, 1.45, 26), np.linspace(0, 2 * np.pi, 49), indexing='ij'); v = np.stack([np.sin(a) * np.cos(t), np.sin(a) * np.sin(t), np.cos(a)], -1).reshape(-1, 3); add(EYES[e] + v * (BALL - .00035), v[:, :2] / 1, one(len(v), b), 1, grid(26, 49))
def edge_of(s): i = np.flatnonzero(side == s); q = np.round(P[i] * 1e6).astype(int); _, k = np.unique(q, axis=0, return_index=True); i = i[k]; return i[np.argsort(P[i, 0])]
for s in (1, -1):
    e = edge_of(s); p = P[e]; rows = [(0, 0, 0, 1, 1.), (.0009, .0016, 0, 1, .85), (.0030, .0040, .02, .9, .55), (.0085, .0110, .10, .6, .25), (.0105, .0230, .25, .3, .10), (.0040, .0330, .5, .1, .03), (-.0005, .0350, .7, .1, .02)]; q = []; uv = []; mv = {k: [] for k in D}
    for dy, dz, inn, f, c in rows:
        r = p.copy(); r[:, 0] = CX + (r[:, 0] - CX) * (1 - inn); taper = np.sqrt(np.clip(1 - ((p[:, 0] - CX) / (HALF * 1.02)) ** 2, .02, 1)); r[:, 1] += s * dy * taper; r[:, 2] -= dz; q.append(r); uv.append(np.stack([np.full(len(r), c), np.zeros(len(r))], 1))
        for k in D: mv[k].append(D[k][e] * f)
    if s == -1:
        for i, (dy, dz, inn, f, c) in enumerate(rows): mv['open'][i] = rolled(q[i], np.clip(1 - np.clip(abs(p[:, 0] - CX) / HALF, 0, 1) ** 2.6, 0, 1) * (1 if i < 5 else (.5 if i == 5 else 0)), 15.)
    add(np.concatenate(q), np.concatenate(uv), one(len(e) * len(rows), HEA), 2, grid(len(rows), len(e)), {k: np.concatenate(v) for k, v in mv.items()})
def bead(c, r, n, tag, down): # a small thing with round corners
    a, t = np.meshgrid(np.linspace(0, np.pi, 11), np.linspace(0, 2 * np.pi, 21), indexing='ij'); v = np.stack([np.sin(a) * np.cos(t), np.cos(a), np.sin(a) * np.sin(t)], -1).reshape(-1, 3); v = np.sign(v) * abs(v) ** n; v /= np.maximum((abs(v) ** 4).sum(1, keepdims=True) ** .25, 1e-9) if n < 1 else 1; p = np.array(c) + v * r
    add(p, np.tile([tag, 0], (len(p), 1)), one(len(p), HEA), 2, grid(11, 21), {'open': rolled(p, np.ones(len(p)), 15.)} if down else {})
lz = P[edge_of(1)][len(edge_of(1)) // 2, 2]; ly0 = float(line(CX)); print('lips at', lz, ly0)
for i in (-1.5, -.5, .5, 1.5): t = i * .0052; bead((CX + t, ly0 + .0026, lz - .0052 - 9. * t * t), (.0024, .0027 if abs(i) < 1 else .0024, .0014), .7, 2, False)
for i in (-.5, .5): t = i * .0044; bead((CX + t, ly0 - .0036, lz - .0062 - 9. * t * t), (.0020, .0023, .0013), .7, 2, True)
bead((CX, ly0 - .0095, lz - .0200), (.0125, .0048, .0145), 1, 3, True)

# ---- Written down ----
N = smooth_n(P, T); w = weld(P + np.c_[kind, side, 0 * kind] * 10); 
order = np.argsort(-W, 1)[:, :4]; ww = np.take_along_axis(W, order, 1); ww /= ww.sum(1, keepdims=True); packed = order + np.minimum(ww, 1) * .998
E_ = P[T]; g = np.cross(E_[:, 1] - E_[:, 0], E_[:, 2] - E_[:, 0]); T = T[np.linalg.norm(g, axis=1) > 1e-12]
moved = np.zeros(len(P), bool)
for s in D: moved |= np.linalg.norm(D[s], axis=1) > 1e-6
soft = np.flatnonzero(moved[T].any(1)); fine = np.zeros(len(P), bool); fine[T[soft]] = True
same = w; first = np.full(w.max() + 1, -1); first[w[::-1]] = np.arange(len(P))[::-1]; out = []
V = np.c_[P, N, U, kind, packed, lid, first[w]].astype('<f4'); names = ['open', 'smile', 'brow', 'round', 'lid', 'squint']; body_ = [B.ravel(), V.ravel(), T.ravel().astype(float), np.flatnonzero(fine).astype(float), soft.astype(float)]
heads = [NB, len(P), len(T), fine.sum(), len(soft), len(names)]
for s in names: i = np.flatnonzero(np.linalg.norm(D[s], axis=1) > 1e-6); heads.append(len(i)); body_.append(np.c_[i, D[s][i]].ravel())
o = np.concatenate([np.array(heads, float)] + body_).astype('<f4'); o = np.r_[o, np.array([len(o), 777004], '<f4')].astype('<f4'); o.tofile(WEB + 'doll.bin'); print('points', len(P), 'faces', len(T), 'soft', fine.sum(), len(soft), heads, 'MB', o.nbytes / 1e6)
from PIL import Image
from PIL import ImageDraw
from scipy.ndimage import distance_transform_edt
# Between the pieces of the picture lies the colour of the nearest one, so that nothing dark comes through at their edges from afar.
S = 2048; m = Image.new('L', (S, S)); dr = ImageDraw.Draw(m)
for t in d['TEXCOORD_0'][d['tri']] * S: dr.polygon([tuple(p) for p in t], fill=255)
from scipy.ndimage import binary_erosion
full = np.asarray(m) > 0; i = distance_transform_edt(~binary_erosion(full), return_distances=False, return_indices=True); far_ = distance_transform_edt(~full) > 0
for a, b, c in (('rig_basecolor', 'doll-colour', 92), ('rig_normal', 'doll-normal', 90)):
    x = np.asarray(Image.open(F + a + '.jpg').convert('RGB')); Image.fromarray(np.where(far_[..., None], x[i[0], i[1]], x)).save(WEB + b + '.jpg', quality=c)
