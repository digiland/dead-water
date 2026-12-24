"""Measures the trailer scripts against .claude/skills/screenplay-craft: speech lengths, who talks, where lines fall, clashes.

    python trailers/check.py [trailer ...]"""
import glob, os, statistics, sys, wave
from scripts import TRAILERS, places
here = os.path.dirname(os.path.abspath(__file__))


def seconds(f):
    with wave.open(f) as w:
        return w.getnframes() / w.getframerate()


bad = 0
for name in sys.argv[1:] or TRAILERS:
    v = TRAILERS[name]; long = sum(s for s, _ in v['shots']); lines = v['lines']; spot = list(places(name)); ends = []; talk = 0; share = {}
    count = [len(l[3].split()) for l in lines]
    for i, (at, who, _, text) in enumerate(lines):
        f = glob.glob(f'{here}/voice/{name}/{i:02d}-*.wav'); d = seconds(f[0]) if f else count[i] * 0.4
        ends.append(at + d); talk += d; share[who] = share.get(who, 0) + 1
    print(f'\n{name}: {long} s, {len(lines)} lines, median {statistics.median(count):g} words, longest {max(count)}, speech fills {100 * talk / long:.0f}%')
    print('  who talks: ' + ', '.join(f'{w} {n}' for w, n in sorted(share.items(), key=lambda q: -q[1])))
    for i, l in enumerate(lines):
        note = []
        if i + 1 < len(lines) and ends[i] > lines[i + 1][0]: note.append('RUNS INTO THE NEXT LINE'); bad += 1
        if ends[i] > long: note.append('RUNS PAST THE END'); bad += 1
        if count[i] > 14: note.append(f'long: {count[i]} words')
        print(f'  {100 * l[0] / long:3.0f}%  {l[0]:5.1f}-{ends[i]:5.1f}  shot {spot[i][2]}  {l[1]:<11} {l[3]}' + (f'   << {", ".join(note)}' if note else ''))
sys.exit(1 if bad else 0)
