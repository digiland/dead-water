"""EXTRA TIME to listen to before it is drawn: every line at its place over the music, and a check that no line leaves its shot or touches the next.

    python trailers/listen.py OUT.m4a"""
import glob, os, subprocess, sys, wave
import extratime as E
here = os.path.dirname(os.path.abspath(__file__)); total = sum(s[0] for s in E.SHOTS); bad = 0
def long(f):
    with wave.open(f) as w: return w.getnframes() / w.getframerate()
at, i, voice = 0, 0, []
for secs, seen, said in E.SHOTS:
    last = 0
    for t, who, _, text in said:
        f = f'{here}/voice/extratime/{i:02d}-{who}.wav'; d = long(f)
        if t < last + 0.2 or t + d > secs - 0.15: print(f'{at + t:6.1f} {who}: {t:.1f}-{t + d:.1f} of {secs}: {text}'); bad += 1
        last = t + d; voice.append((f, at + t)); i += 1
    at += secs
starts, a = [], 0
for _, shots in E.ACTS: starts.append(a); a += sum(s[0] for s in shots)
print(total, 's;', len(voice), 'lines;', bad, 'do not fit;', 'speech', round(100 * sum(long(f) for f, _ in voice) / total), '%')
if len(sys.argv) > 1:
    ends = starts[1:] + [total]; tunes = sorted(E.MUSIC); args, parts = [], []
    for n, (f, t) in enumerate(voice): args += ['-i', f]; parts.append(f'[{n}]adelay={int(t * 1000)}:all=1[v{n}]')
    for n, k in enumerate(tunes): args += ['-i', f'{here}/music/extratime-{k}.mp3']; d = ends[n] - starts[n]; parts.append(f'[{len(voice) + n}]aresample=48000,pan=mono|c0=.5*c0+.5*c1,atrim=0:{d},afade=t=out:st={max(0, d - 3)}:d=3,volume=0.5,adelay={starts[n] * 1000}:all=1[m{n}]')
    parts += [''.join(f'[v{n}]' for n in range(len(voice))) + f'amix={len(voice)}:normalize=0,apad=whole_dur={total},asplit[v][key]', ''.join(f'[m{n}]' for n in range(len(tunes))) + f'amix={len(tunes)}:normalize=0,apad=whole_dur={total}[m]', '[m][key]sidechaincompress=threshold=0.02:ratio=6:attack=60:release=700[low]', f'[low][v]amix=2:normalize=0,loudnorm=I=-16:TP=-1.5,atrim=0:{total}[o]']
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *args, '-filter_complex', ';'.join(parts), '-map', '[o]', '-ar', '48000', '-c:a', 'aac', '-b:a', '160k', sys.argv[1]], check=True)
sys.exit(bad > 0)
