"""Lays each trailer's voices over its music, which steps back while anyone speaks: trailers/mix/<name>.m4a

    python trailers/mix.py [trailer ...]"""
import os, sys, subprocess, glob
from scripts import TRAILERS
here = os.path.dirname(os.path.abspath(__file__))
for name in sys.argv[1:] or TRAILERS:
    lines = TRAILERS[name]['lines']; files = [glob.glob(f'{here}/voice/{name}/{i:02d}-*.wav')[0] for i in range(len(lines))]
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{here}/music/{name}.mp3']
    for f in files: cmd += ['-i', f]
    g = ['[0]aresample=48000,loudnorm=I=-19:TP=-2,aresample=48000,apad,atrim=0:120,afade=t=out:st=118:d=2[m]']
    for i, l in enumerate(lines): g.append(f'[{i+1}]aresample=48000,adelay={int(l[0]*1000)}:all=1[v{i}]')
    g.append(''.join(f'[v{i}]' for i in range(len(lines))) + f'amix=inputs={len(lines)}:duration=longest:normalize=0,volume=1.6,apad,atrim=0:120,pan=stereo|c0=c0|c1=c0,asplit[v][k]')
    g.append('[m][k]sidechaincompress=threshold=0.02:ratio=5:attack=60:release=600[d];[d][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[o]')
    os.makedirs(f'{here}/mix', exist_ok=True)
    subprocess.run(cmd + ['-filter_complex', ';'.join(g), '-map', '[o]', '-t', '120', '-c:a', 'aac', '-b:a', '224k', f'{here}/mix/{name}.m4a'], check=True); print(name, 'mixed')
