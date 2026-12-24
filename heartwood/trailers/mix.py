"""Lays each trailer's voices over its effects and music, which step back while anyone speaks: trailers/mix/<name>.m4a

    ./make.sh effects            # writes out/fx-<name>.wav
    python trailers/mix.py [trailer ...]"""
import os, re, sys, subprocess, glob
from concurrent.futures import ThreadPoolExecutor
from scripts import TRAILERS
here = os.path.dirname(os.path.abspath(__file__))
# These speak over a radio, or a microphone in a loud cockpit.
RADIO = {'city': ('dispatch', 'chief'), 'desert': ('pilot',)}
RADIO_SOUND = 'highpass=f=380,lowpass=f=3100,volume=7dB,asoftclip=type=tanh:threshold=0.55,equalizer=f=1700:t=q:w=1.2:g=4,volume=-3dB,'
# How far the music and the effects sit from their own natural level.
MUSIC, EFFECTS = -20, 1.0
# The limiter's ceiling to begin with, and the highest peak in dB the finished file may have. Packing it as AAC lifts the peaks again.
CEILING, PEAK = 0.76, -1.6


def peak(f):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'aformat=sample_fmts=fltp,astats=measure_perchannel=none', '-f', 'null', '-'], check=True, capture_output=True, text=True).stderr
    return float(re.search(r'Peak level dB: (\S+)', out)[1])


def mix(name):
    lines = TRAILERS[name]['lines']; files = [glob.glob(f'{here}/voice/{name}/{i:02d}-*.wav')[0] for i in range(len(lines))]
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{here}/music/{name}.mp3', '-i', f'{here}/../out/fx-{name}.wav']
    for f in files: cmd += ['-i', f]
    g = [f'[0]aresample=48000,loudnorm=I={MUSIC}:TP=-2,aresample=48000,apad,atrim=0:120,afade=t=out:st=118:d=2[m]', f'[1]aresample=48000,volume={EFFECTS},apad,atrim=0:120[x]']
    for i, l in enumerate(lines):
        g.append(f'[{i+2}]aresample=48000,{RADIO_SOUND if l[1] in RADIO.get(name, ()) else ""}adelay={int(l[0]*1000)}:all=1[v{i}]')
    g.append(''.join(f'[v{i}]' for i in range(len(lines))) + f'amix=inputs={len(lines)}:duration=longest:normalize=0,volume=1.6,apad,atrim=0:120,pan=stereo|c0=c0|c1=c0,asplit=3[v][k][j]')
    g.append('[m][k]sidechaincompress=threshold=0.02:ratio=5:attack=60:release=600[d];[x][j]sidechaincompress=threshold=0.03:ratio=3.5:attack=40:release=450[e]')
    g.append('[d][e][v]amix=inputs=3:duration=first:normalize=0,alimiter=limit=CEILING:level=false:latency=1[o]')
    os.makedirs(f'{here}/mix', exist_ok=True)
    to, limit = f'{here}/mix/{name}.m4a', CEILING
    for _ in range(5):
        subprocess.run(cmd + ['-filter_complex', ';'.join(g).replace('CEILING', f'{limit:.3f}'), '-map', '[o]', '-t', '120', '-c:a', 'aac', '-b:a', '224k', to], check=True)
        high = peak(to)
        if high <= PEAK: break
        limit *= 10 ** ((PEAK - 0.1 - high) / 20)
    return f'{name} mixed, peak {high:.2f} dB, limiter at {limit:.3f}'


if __name__ == '__main__':
    with ThreadPoolExecutor(2) as p:
        for r in p.map(mix, sys.argv[1:] or TRAILERS): print(r)
