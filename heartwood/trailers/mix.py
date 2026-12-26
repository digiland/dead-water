"""Lays each trailer's voices over its effects and music, which step back while anyone speaks: trailers/mix/<name>.m4a

    ./make.sh effects            # writes out/fx-<name>.wav
    python trailers/mix.py [trailer ...]
    python trailers/mix.py extratime    # the film: its effects from trailers/events-extratime.txt, then its finished sound
    python trailers/mix.py presentation # the short film that shows the engine"""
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


# ---- EXTRA TIME, the film ----
RATE = 48000
# The music: in the film from, which piece, from and to in the piece, louder or softer by dB, seconds of fading in and out. Cut on the beat; where nothing stands, nothing plays.
CUES = [
    (0.0, 1, 2.0, 117.0, 0, 0.8, 3.0),            # the last claps fall as the man puts his notice up
    (115.94, 2, 11.28, 32.4, 0, 0.01, 0.3),       # after "finish it"; stops on her "oh no"
    (163.56, 2, 34.37, 50.88, 0, 0.02, 0.10),     # and off he runs
    (179.92, 3, 0.19, 55.60, -1, 0.02, 0.45),     # not in the room of number nine
    (241.00, 3, 76.36, 120.2, 0, 0.35, 0.5),      # rain from 247; its great low hit is the lamp post
    (309.90, 4, 0.90, 119.0, -3, 0.05, 3.0),       # the flat ball
    (439.50, 5, 0.95, 25.35, 0, 0.05, 1.2),       # the door opens
    (468.86, 5, 46.76, 73.4, 1, 0.02, 1.8),       # the balls; nothing under the name on the old one
    (503.55, 5, 75.55, 90.2, 0, 0.35, 0.5),       # "You never knocked."
    (526.50, 6, 0.90, 40.90, -1, 0.02, 0.03),     # the first car lights
    (566.50, 6, 28.90, 50.90, 0, 0.03, 0.12),     # five bars over again; its last stroke dies away as the ball comes to the bar of the goal
    (602.90, 6, 53.95, 68.96, 1, 0.02, 0.04),     # the window
    (617.91, 6, 68.96, 69.60, 1, 0.02, 0.55),     # one last stroke on the cut
    (618.25, 6, 82.75, 94.5, 2, 0.05, 3.5),       # dawn
]
# Slowed, the music is heard as through a wall: film from, to, how loud.
MUFFLED = [(17.0, 24.0, .65), (127.0, 131.9, 1.25), (198.0, 203.0, 1.25), (582.0, 588.5, 1.25)]
# How much louder or softer than they were made: the effects of each act.
ACTS, ACT_EFFECTS = (1000, 1016, 1027, 1047, 1063, 1075), (5, 6, 3, 8, 8, 4)
# Lines through the tin funnel.
FUNNEL = {0, 1, 2, 13, 18, 50, 53, 54}
# Said, but by nobody we see: shot, second, number of the line. All others come from the `says` rows of the film's text.
UNSEEN = [(1000, 2.6, 0), (1001, 4.0, 1)]
# Shouts: shot, second, file, dB, side, how far away (0 to 1).
SHOUTS = [
    (1001, .45, '12-blue', -10, .4, .7), (1001, 3.05, '04-red', -4, -.5, .7), (1001, 3.0, '05-blue', -3, .4, .7), (1001, 3.15, '08-doc', -5, .7, .8), (1001, 3.1, '07-cafe', -5, -.7, .8), (1001, 3.25, '06-van', -5, 0, .8),
    (1017, .2, '10-blue', -8, .4, .5), (1017, 3.75, '11-red', -5, -.5, .4), (1017, 4.75, '09-red', -8, .4, .5),
    (1020, 2.80, '01-red', -5, -.5, .4), (1020, 2.92, '02-blue', -5, .4, .4), (1020, 2.86, '03-cafe', -8, .7, .6), (1020, 3.02, '00-fan', -7, 0, .4),
    (1046, 4.55, '17-cafe', -9, .5, .9), (1047, 1.1, '18-red', -10, -.6, 1),
    (1058, .72, '21-van', 0, 0, .1), (1069, 4.4, '19-boy', -3, .1, .2),
    (1081, .3, '13-dad', -4, -.3, .3), (1081, .75, '14-van', -5, .5, .4), (1081, 1.3, '16-cafe', -6, .2, .4), (1081, 1.6, '15-doc', -6, -.6, .4),
    (1081, 3.0, '05-blue', -7, .4, .4), (1081, 3.05, '04-red', -7, -.4, .4), (1081, 3.15, '07-cafe', -8, .7, .5), (1081, 3.2, '08-doc', -8, -.7, .5), (1081, 3.3, '06-van', -7, .1, .4),
    (1081, 5.95, '07-cafe', -6, -.5, .5), (1081, 6.0, '08-doc', -6, .5, .5), (1081, 6.1, '06-van', -6, 0, .4),
    (1083, 1.65, '01-red', -8, -.4, .5), (1083, 1.68, '03-cafe', -9, .5, .6),
    (1085, 4.05, '04-red', -6, -.5, .4), (1085, 4.2, '05-blue', -5, .4, .4), (1085, 4.3, '07-cafe', -5, .7, .4), (1085, 4.5, '08-doc', -6, -.2, .4), (1085, 4.35, '06-van', -5, .1, .4),
    (1086, .1, '05-blue', -5, -.5, .4), (1086, .2, '04-red', -5, .3, .3), (1086, .4, '08-doc', -6, .6, .4), (1086, .6, '07-cafe', -6, -.7, .4), (1086, 1.0, '06-van', -5, .1, .4),
    (1086, 9.3, '20-dad', -6, -.1, .1), (1086, 9.6, '23-fan', -8, .5, .4), (1086, 9.75, '21-van', -8, -.6, .4)]
FILM_LOUD = -14.5


def sound(f, *more):
    return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, *more, '-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-'], check=True, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()


def loudness(x):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), check=True, capture_output=True).stderr.decode()
    return float(re.findall(r'I:\s+(\S+) LUFS', out)[-1])


def shape(x, curve):
    """Changes the tone: `curve` gives, for frequencies, how much of them stays."""
    n = len(x) + RATE // 4
    return np.fft.irfft(np.fft.rfft(x, n, axis=0) * curve(np.fft.rfftfreq(n, 1 / RATE))[:, None], n, axis=0)[:len(x)].astype(np.float32)


def between(lo, hi, steep=4):
    return lambda f: 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** steep) / np.sqrt(1 + (f / hi) ** steep)


def funnel(x):
    """A tin funnel at the mouth: some of the voice comes through it, with the ring of the tin."""
    ring = lambda f: between(420, 3600)(f) * (1 + 1.1 * np.exp(-((f - 1050) / 190) ** 2) + .8 * np.exp(-((f - 2150) / 260) ** 2))
    return .62 * x + .40 * np.tanh(2.2 * shape(x, ring)) / 1.5


def room(x, far, seed):
    """Walls some way off: a little of the voice comes back from them, and from far away it is duller."""
    r = np.random.default_rng(seed); n = int(.9 * RATE); t = np.arange(n) / RATE
    tail = r.normal(size=(n, 2)) * np.exp(-t * 7.5)[:, None] * np.minimum(t / .012, 1)[:, None]
    for at, g in ((.031, 5), (.047, -4), (.083, 3)): tail[int(at * RATE), :] += g
    tail /= np.sqrt((tail ** 2).sum(0)); m = len(x) + n
    back = np.fft.irfft(np.fft.rfft(shape(x, between(250, 3200, 2)), m, axis=0) * np.fft.rfft(tail, m, axis=0), m, axis=0)
    dry = np.zeros((m, 2), np.float32); dry[:len(x)] = shape(x, between(20 + 240 * far, 16000 - 11500 * far, 2)) if far > .15 else x
    return (dry * (1 - .55 * far) + back * (.055 + .62 * far)).astype(np.float32)


def steps_back(voice, db, attack, release):
    """How much is left of what lies under the voices: at most `db` less, a hundredth of a second at a time, and a moment before they begin."""
    w = RATE // 100; e = np.sqrt((voice[:len(voice) // w * w].reshape(-1, w * 2) ** 2).mean(1)); want = np.clip((20 * np.log10(e + 1e-6) + 40) / 16, 0, 1); want = np.append(want[8:], np.zeros(8))
    out, g = np.zeros(len(want)), 0.
    for i, a in enumerate(want): g += (a - g) * (1 - np.exp(-.01 / (attack if a > g else release))); out[i] = g
    return np.repeat(10 ** (-db * out / 20), w).astype(np.float32)


def film_text(name):
    start, lines, at, shot = {}, [], 0., None
    for l in open(f'{here}/../films/{name}.txt'):
        w = l.split('#')[0].split()
        if not w: continue
        if w[0] == 'shot': shot, slow = int(w[1]), float((re.search(r'slow=([\d.]+)', l) or [0, 1])[1]); start[shot] = at; at += float(w[2])
        elif w[0] == 'do': shot = None
        elif w[0] == 'says' and shot: lines.append((start[shot] + float(w[2]) / slow, int(w[3])))
    return start, sorted(lines + [(start[s] + t, i) for s, t, i in UNSEEN], key=lambda l: l[1]), at


def film_effects(name):
    """Builds the program of the effects, from a copy of its text whose beginning is that of the film, and lets it write one act after another."""
    out = f'{here}/../out'; d = f'{out}/sound-{name}.d'; os.makedirs(d + '/src', exist_ok=True)
    pack = open(f'{here}/../soundtrack/package.blood').read().replace('entry: "wood.main"', f'entry: "{name}.main"')
    for f, text in [('package.blood', pack), ('package.lock', open(f'{here}/../soundtrack/package.lock').read())] + [('src/' + os.path.basename(p), open(p).read()) for p in glob.glob(f'{here}/../soundtrack/src/*.blood')]: open(f'{d}/{f}', 'w').write(text)
    subprocess.run(['env', 'blood', 'build', '--release', f'{name}.main', '-o', f'../sound-{name}'], cwd=d, check=True, env={'BLOOD_CC': 'clang-20', **os.environ, 'PATH': os.environ['PATH'] + ':/opt/bloodtc'})
    subprocess.run(['rm', '-r', d], check=True)
    subprocess.run([f'./out/sound-{name}'], cwd=f'{here}/..', check=True)


def film_parts(name, start, lines, total):
    """The voices, the music and the effects, each as long as the film, and not yet out of each other's way."""
    n = int(total * RATE); voice, low, music = (np.zeros((n, 2), np.float32) for _ in range(3))
    def lay(to, x, at): i = round(at * RATE); x = x[:n - i]; to[i:i + len(x)] += x
    for t, i in lines:
        x = sound(glob.glob(f'{here}/voice/{name}/{i:02d}-*.wav')[0]); e = (x[:len(x) // 4800 * 4800].reshape(-1, 9600) ** 2).mean(1); x *= 10 ** (np.clip(-19.5 - 10 * np.log10(e[e > e.max() * .02].mean()), -2, 7) / 20)
        lay(voice, room(funnel(x) if i in FUNNEL else x, .06 if i in FUNNEL else 0, i), t)
    for k, (s, t, f, db, side, far) in enumerate(SHOUTS):
        x = room(sound(f'{here}/voice/{name}/crowd-{f}.wav'), far, 100 + k) * 10 ** ((db - 3) / 20); a = (side + 1) * np.pi / 4; x[:, 0] *= np.cos(a) * 1.41; x[:, 1] *= np.sin(a) * 1.41
        lay(low, x, start[s] + t)
    pieces = {}
    for at, i, a, b, db, up, down in CUES:
        if i not in pieces: x = sound(glob.glob(f'{here}/music/{name}-{i}-*.mp3')[0]); pieces = {i: x * 10 ** ((MUSIC - loudness(x)) / 20)}
        x = pieces[i][int(a * RATE):int(b * RATE)] * 10 ** (db / 20); t = np.arange(len(x)) / RATE; x *= (np.sin(np.clip(t / up, 0, 1) * np.pi / 2) * np.sin(np.clip((t[-1] - t) / down, 0, 1) * np.pi / 2))[:, None].astype(np.float32)
        lay(music, x, at)
    for a, b, g in MUFFLED:
        p, q = int((a - 1) * RATE), int((b + 1) * RATE); x = music[p:q]; t = np.arange(q - p) / RATE + a - 1; k = (np.clip((t - a) / .12, 0, 1) * np.clip((b - t) / .12, 0, 1))[:, None].astype(np.float32); music[p:q] = x * (1 - k) + g * shape(x, between(20, 420, 3)) * k
    effects = np.zeros((n, 2), np.float32)
    for k, s in enumerate(ACTS): lay(effects, sound(f'{here}/../out/fx-{name}-{k}.wav') * 10 ** (ACT_EFFECTS[k] / 20), start[s])
    return voice * 1.6, low * 1.6, music, effects


def film(name):
    start, lines, total = film_text(name)
    made, texts = glob.glob(f'{here}/../out/fx-{name}-*.wav'), [f'{here}/events-{name}.txt', f'{here}/../films/{name}.txt', f'{here}/../soundtrack/src/{name}.blood']
    if len(made) < len(ACTS) or min(map(os.path.getmtime, made)) < max(map(os.path.getmtime, texts)): film_effects(name)
    voice, shouts, music, effects = film_parts(name, start, lines, total)
    m, e = steps_back(voice, 11, .06, .6), steps_back(voice, 7, .04, .45); under = music * m[:, None] * steps_back(shouts, 5, .06, .5)[:, None] + (effects + shouts) * e[:, None]
    # How far every line stands over all that goes on beneath it.
    for t, i in lines:
        p, w = int(t * RATE), 4800; q = next((int(u * RATE) for u, j in lines if u > t), len(voice)); v = (voice[p:q][:(q - p) // w * w].reshape(-1, w * 2) ** 2).mean(1); b = (under[p:q][:(q - p) // w * w].reshape(-1, w * 2) ** 2).mean(1); on = v > v.max() * .03; print(f'{i}:{10 * np.log10(v[on].mean() / b[on].mean()):.0f}', end=' ')
    x = voice + under; del voice, music, effects, shouts, under
    x *= 10 ** ((FILM_LOUD - loudness(x)) / 20); pipe = ['-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', '-']
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', *pipe, '-af', f'alimiter=limit={CEILING}:level=false:latency=1', '-f', 'f32le', '-'], input=x.tobytes(), check=True, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
    to, back = f'{here}/mix/{name}.m4a', 0
    for _ in range(8):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *pipe, '-c:a', 'aac', '-b:a', '224k', to], input=x.tobytes(), check=True)
        high = peak(to)
        if high <= PEAK: break
        for at, by in peaks(to): p, q = max(0, int((at - .3) * RATE)), int((at + .3) * RATE); t = np.arange(p, min(q, len(x))) / RATE - at; x[p:q] *= (1 - (1 - 10 ** (-(by + .3) / 20)) * np.exp(-(t / .06) ** 2))[:, None].astype(np.float32); back += 1
    return f'\n{name} mixed, {len(x) / RATE:.2f} s, {loudness(sound(to)):.1f} LUFS, peak {high:.2f} dB, taken back at {back} spots'


# ---- The short film that shows the engine ----
# When each spoken line begins (trailers/library.py, REEL).
SPOKEN = [1.0, 7.3, 10.6, 19.0, 26.9, 31.0, 41.6, 48.0, 53.0, 57.0, 64.9, 68.9, 77.8, 84.2, 91.3, 95.8]

# Where a loud thing would fall on the end of a word: from, to, dB less (the horn on "street", the cupboard on "see").
HUSH = [(2.35, 3.5, 12), (57.3, 58.3, 12)]

def cuts(name):
    """The shots of a film in their order: which, how long, and from where in it."""
    text = open(f'{here}/../web/edit.js').read(); text = text[text.index(f'\n{name}: [') + len(name) + 3:]
    row = text.split('\n')[0]; row = row if '[[' in row else text[:text.index('\n],')]
    return [(int(a), float(b), float(c or 0)) for a, b, c in re.findall(r'\[(\d+), ([\d.]+)(?:, ([\d.]+))?', row)]


def reel():
    """Narrator and music, and under them what is heard in the shots it borrows from the films."""
    shots = cuts('presentation'); total = sum(s[1] for s in shots); n = int(total * RATE); voice, music, effects = (np.zeros((n, 2), np.float32) for _ in range(3))
    def lay(to, x, at): i = round(at * RATE); x = x[:n - i]; to[i:i + len(x)] += x
    # The fifth line loses its first four words (muscle is not what is shown there) and begins with the cloth.
    for i, t in enumerate(SPOKEN): lay(voice, sound(f'{here}/voice/reel/{i:02d}-guide.wav')[int(1.78 * RATE) if i == 4 else 0:], t)
    x = sound(f'{here}/music/later/reel.mp3')[:n]; x *= 10 ** ((MUSIC - loudness(x)) / 20); t = np.arange(len(x)) / RATE; x *= (np.clip(t / .6, 0, 1) * np.clip((total - t) / 3.5, 0, 1))[:, None].astype(np.float32); lay(music, x, 0)
    where = {}
    for name in ('city', 'desert', 'savannah', 'heartwood', 'ninja', 'extratime'):
        at = 0.
        for s, d, _ in cuts({'heartwood': 'stag', 'ninja': 'bells'}.get(name, name)): where.setdefault(s, (name, at)); at += d
    start = film_text('extratime')[0]; at = 0.
    for s, d, late in shots:
        # The street in the rain, where the shot has no sound of its own.
        name, a = where.get(s, ('extratime', start[1040])) if s >= 1000 or s in where else (None, 0); a += late if s in where else 0
        if s in (1101, 1103, 1104) or name is None: at += d; continue
        if name == 'extratime':
            k = max(i for i, b in enumerate(ACTS) if start[b] <= a); f, a, db = f'{here}/../out/fx-{name}-{k}.wav', a - start[ACTS[k]], ACT_EFFECTS[k]
        else: f, db = f'{here}/../out/fx-{name}.wav', 0
        x = sound(f, '-ss', f'{a}', '-t', f'{d}'); t = np.arange(len(x)) / RATE; x *= 10 ** (db / 20) * (np.clip(t / .05, 0, 1) * np.clip((t[-1] - t) / .12, 0, 1))[:, None].astype(np.float32); lay(effects, x, at); at += d
    for p, q, db in HUSH: t = np.arange(n) / RATE; k = np.clip((t - p) / .12, 0, 1) * np.clip((q - t) / .12, 0, 1); effects *= (10 ** (-db * k / 20))[:, None].astype(np.float32)
    x = voice * 1.7 + music * steps_back(voice, 9, .06, .6)[:, None] + effects * steps_back(voice, 9, .05, .4)[:, None]
    x *= 10 ** ((FILM_LOUD - loudness(x)) / 20); to = f'{here}/mix/presentation.m4a'
    for _ in range(6):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', '-', '-af', f'alimiter=limit={CEILING}:level=false:latency=1', '-c:a', 'aac', '-b:a', '224k', to], input=x.tobytes(), check=True); high = peak(to)
        if high <= PEAK: break
        for p, by in peaks(to): i = np.arange(max(0, int((p - .3) * RATE)), min(n, int((p + .3) * RATE))); x[i] *= (1 - (1 - 10 ** (-(by + .3) / 20)) * np.exp(-((i / RATE - p) / .06) ** 2))[:, None].astype(np.float32)
    return f'the reel mixed, {n / RATE:.2f} s, {loudness(sound(to)):.1f} LUFS, peak {high:.2f} dB'


if __name__ == '__main__':
    if sys.argv[1:] == ['presentation']: sys.exit(print(reel()))
    if sys.argv[1:] == ['extratime']: sys.exit(print(film('extratime')))
    with ThreadPoolExecutor(2) as p:
        for r in p.map(mix, sys.argv[1:] or TRAILERS): print(r)
