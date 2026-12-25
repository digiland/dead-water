"""Lays each trailer's voices over its effects and music, which step back while anyone speaks: trailers/mix/<name>.m4a

    ./make.sh effects            # writes out/fx-<name>.wav
    python trailers/mix.py [trailer ...]"""
import os, re, sys, subprocess, glob
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from scripts import TRAILERS
here = os.path.dirname(os.path.abspath(__file__))
# These speak over a radio, or a microphone in a loud cockpit.
RADIO = {'city': ('dispatch', 'chief'), 'desert': ('pilot',)}
RADIO_SOUND = 'highpass=f=380,lowpass=f=3100,volume=7dB,asoftclip=type=tanh:threshold=0.55,equalizer=f=1700:t=q:w=1.2:g=4,volume=-3dB,'
# Laughter after a line: when each file begins.
LAUGHS = {'savannah': [(59.74, 'laugh-son'), (60.18, 'laugh-father')]}
# "I lied." comes out of the telephone on the dashboard: smaller still.
PHONE, SMALL = {('city', 3)}, 'highpass=f=520,lowpass=f=2900,equalizer=f=1150:t=q:w=1.6:g=3,'
# How far the music and the effects sit from their own natural level.
MUSIC, EFFECTS = -20, 1.0
# The limiter's ceiling, and the highest peak in dB the finished file may have. Packing it as AAC lifts the peaks again.
CEILING, PEAK = 0.76, -1.6


def peak(f):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'aformat=sample_fmts=fltp,astats=measure_perchannel=none', '-f', 'null', '-'], check=True, capture_output=True, text=True).stderr
    return float(re.search(r'Peak level dB: (\S+)', out)[1])


def peaks(f):
    """Every spot of the finished file that is over PEAK: when, and by how many dB."""
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-f', 'f32le', '-ar', '48000', '-ac', '2', '-'], check=True, capture_output=True).stdout, np.float32)
    x = np.abs(x[:len(x) // 9600 * 9600].reshape(-1, 9600)); high = 20 * np.log10(x.max(1) + 1e-9)
    return [((i * 9600 + int(x[i].argmax())) / 96000, high[i] - PEAK) for i in np.flatnonzero(high > PEAK)]


def mix(name):
    lines = TRAILERS[name]['lines']; files = [glob.glob(f'{here}/voice/{name}/{i:02d}-*.wav')[0] for i in range(len(lines))]
    laughs = LAUGHS.get(name, []); files += [f'{here}/voice/{name}/{l[1]}.wav' for l in laughs]; lines = lines + [(t, '', '', '') for t, _ in laughs]
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{here}/music/{name}.mp3', '-i', f'{here}/../out/fx-{name}.wav']
    for f in files: cmd += ['-i', f]
    g = [f'[0]aresample=48000,loudnorm=I={MUSIC}:TP=-2,aresample=48000,apad,atrim=0:120,afade=t=out:st=118:d=2[m]', f'[1]aresample=48000,volume={EFFECTS},apad,atrim=0:120[x]']
    for i, l in enumerate(lines):
        g.append(f'[{i+2}]aresample=48000,{SMALL if (name, i) in PHONE else ""}{RADIO_SOUND if l[1] in RADIO.get(name, ()) else ""}adelay={int(l[0]*1000)}:all=1[v{i}]')
    g.append(''.join(f'[v{i}]' for i in range(len(lines))) + f'amix=inputs={len(lines)}:duration=longest:normalize=0,volume=1.6,apad,atrim=0:120,pan=stereo|c0=c0|c1=c0,asplit=3[v][k][j]')
    g.append('[m][k]sidechaincompress=threshold=0.02:ratio=5:attack=60:release=600[d];[x][j]sidechaincompress=threshold=0.03:ratio=3.5:attack=40:release=450[e]')
    g.append('[d][e][v]amix=inputs=3:duration=first:normalize=0,alimiter=limit=CEILING:level=false:latency=1[o]')
    os.makedirs(f'{here}/mix', exist_ok=True)
    to, dips = f'{here}/mix/{name}.m4a', []
    # What the coder adds is taken off again only where it added it, a tenth of a second wide.
    for _ in range(8):
        dip = '*'.join(f'(1-{1 - 10 ** (-by / 20):.4f}*exp(-pow((t-{at:.3f})/0.06,2)))' for at, by in dips) or '1'
        graph = ';'.join(g).replace('CEILING', f"{CEILING:.3f}").replace('[o]', f",asetnsamples=240,volume='{dip}':eval=frame[o]")
        subprocess.run(cmd + ['-filter_complex', graph, '-map', '[o]', '-t', '120', '-c:a', 'aac', '-b:a', '224k', to], check=True)
        high = peak(to)
        if high <= PEAK: break
        dips += [(at, by + 0.3) for at, by in peaks(to)]
    return f'{name} mixed, peak {high:.2f} dB, taken back at {", ".join(f"{at:.2f} by {by:.1f}" for at, by in dips) or "no spot"}'


if __name__ == '__main__':
    with ThreadPoolExecutor(2) as p:
        for r in p.map(mix, sys.argv[1:] or TRAILERS): print(r)
