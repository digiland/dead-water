"""Sets the recorded laughter to the beats of the shoulders in the picture: out/laughs -> trailers/voice/<name>/laugh-<who>.wav

    python trailers/record.py laughs savannah && python trailers/laugh.py

Each recording is cut in the quiet between two pulses. A piece keeps its sound and its pitch, only the pauses change."""
import os, subprocess, wave
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); RATE = 48000
# The take; when the file begins, in seconds of the trailer; where the take is only breath; (where a pulse is loudest in the take, when it is due, how loud).
SET = {
    'savannah': {
        'father': ('father-0', 60.18, (.02, .14), [(.761, 60.32, 1.0), (.986, 60.54, .90), (1.215, 60.76, .95), (1.428, 60.96, 1.1)]),
        'son': ('son-0', 59.74, (.02, .09), [(.134, 59.88, .85), (.288, 60.10, 1.0), (.451, 60.32, .80), (.618, 60.54, .62), (.801, 60.76, .48), (.959, 60.95, .30)])},
}
LOUD = {'father': -17.0, 'son': -21.0}
# How far the breath before each pulse lies under it.
UNDER = 0.16


def read(f):
    b = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(RATE), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).astype(float)


def quiet(x, a, b):
    """The stillest moment between two pulses."""
    a, b = int(a * RATE), int(b * RATE); e = np.convolve(x[a:b] ** 2, np.ones(480), 'same'); return a + 240 + int(e[240:-240].argmin())


for name, who_ in SET.items():
    for who, (take, start, air, pulses) in who_.items():
        x = read(f'{here}/../out/laughs/{name}-{take}.wav'); out = np.zeros(int(1.5 * RATE)); at = [p[0] for p in pulses]
        ends = [quiet(x, at[0] - .13, at[0] - .02) if at[0] > .5 else 0] + [quiet(x, a, b) for a, b in zip(at, at[1:])] + [min(int((at[-1] + .16) * RATE), len(x))]
        for (peak, due, loud), a, b in zip(pulses, ends, ends[1:]):
            y = x[a:b] * loud; k = min(240, len(y) // 4); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k)
            i = int(round((due - start - peak) * RATE)) + a; out[i:i + len(y)] += y
        # The h before each ha: his own breath, swelling into the pulse.
        h = x[int(air[0] * RATE):int(air[1] * RATE)]; h = np.concatenate([h, h[::-1]])[:int(.115 * RATE)]; h = h / np.sqrt(np.mean(h ** 2)); u = np.linspace(0, 1, len(h))
        for peak, due, loud in pulses[1:]:
            i = int((due - start - .02) * RATE); near = np.sqrt(np.mean(out[i:i + 1920] ** 2)); a = i - len(h) + 480; out[a:a + len(h)] += h * near * UNDER * np.sin(np.pi * u ** 1.6)
        out = out[:np.flatnonzero(abs(out) > 1e-4)[-1] + 1]
        # The loudest twentieth of a second at the set level.
        e = np.sqrt(np.convolve(out ** 2, np.ones(2400) / 2400, 'same').max()); out *= 10 ** (LOUD[who] / 20) / e
        f = f'{here}/voice/{name}/laugh-{who}.wav'
        with wave.open(f, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes((np.clip(out, -1, 1) * 32767).round().astype('<i2').tobytes())
        print(os.path.basename(f), f'{len(out) / RATE:.2f} s, from {start}, peak {20 * np.log10(abs(out).max()):.1f} dB')
