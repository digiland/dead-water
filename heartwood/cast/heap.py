# python3 cast/heap.py cx cz floor many reach seed [x,z,r ...] : lets balls fall round (cx, cz) until they lie, and writes the rows of a film for them. x,z,r: legs and posts they must stay out of.
import sys, numpy as np
cx, cz, fl, n, reach, seed = [float(v) for v in sys.argv[1:7]]; n = int(n)
posts = [[float(v) for v in a.split(',')] for a in sys.argv[7:]]
g = np.random.default_rng(int(seed))
kinds = [('football', .11), ('oldball', .105), ('football', .11), ('118', .10), ('football', .11), ('oldball', .105), ('117', .13), ('football', .11), ('119', .06)]
k = [kinds[i % len(kinds)] for i in range(n)]; r = np.array([a[1] for a in k])
a = g.uniform(0, 6.283, n); d = reach * np.sqrt(g.uniform(.02, 1, n))
p = np.stack([cx + d * np.cos(a), fl + .3 + .05 * np.arange(n), cz + d * np.sin(a)], 1); v = np.zeros_like(p)
for step in range(5000):
    old = p.copy(); v[:, 1] -= 9.8 / 240; v *= .992; p = p + v / 240
    for _ in range(6):
        e = p[:, None] - p[None]; l = np.sqrt((e ** 2).sum(2)) + np.eye(n); over = np.maximum(r[:, None] + r[None] - l, 0) * (1 - np.eye(n))
        p += (e / l[..., None] * over[..., None] * .5 * .9).sum(1) / np.maximum((over > 0).sum(1), 1)[:, None] ** .5
        for x, z, q in posts:
            e = p[:, [0, 2]] - [x, z]; l = np.sqrt((e ** 2).sum(1)) + 1e-9; o = np.maximum(q + r - l, 0); p[:, [0, 2]] += e / l[:, None] * o[:, None]
        e = p[:, [0, 2]] - [cx, cz]; l = np.sqrt((e ** 2).sum(1)) + 1e-9; o = np.maximum(l - reach, 0) * .02; p[:, [0, 2]] -= e / l[:, None] * o[:, None]
        p[:, 1] = np.maximum(p[:, 1], fl + r)
    v = (p - old) * 240
    if step > 2500: v *= .97
e = p[:, None] - p[None]; l = np.sqrt((e ** 2).sum(2)) + 9 * np.eye(n)
print('# laid by cast/heap.py: highest %.2f, deepest into another %.1f mm, still moving %.1f mm/s' % (p[:, 1].max() - fl, 1000 * (r[:, None] + r[None] - l).max(), 1000 * np.abs(v).max()))
for i in range(n): print(f'thing kb{i} {k[i][0]} size={k[i][1]}\nplace kb{i} 0 {p[i,0]:.3f},{p[i,1]:.3f},{p[i,2]:.3f} pitch={g.uniform(0,6):.1f} roll={g.uniform(0,6):.1f}')
