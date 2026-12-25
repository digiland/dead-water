"""Turns spoken lines into mouth movements: finds when each sound of each line is made, and writes src/lines.blood.

    pip install pocketsphinx numpy
    python speech/align.py            # reads speech/lines.json: [{"shot": 7, "wav": "...", "text": "..."}]
"""
import json, os, re, subprocess
from pocketsphinx import Decoder

here = os.path.dirname(os.path.abspath(__file__))
# The mouth shapes, in the order `shape` in src/speech.blood knows them.
SHAPES = [['SIL', '+NSN+', '+SPN+'], ['P', 'B', 'M'], ['F', 'V'], ['TH', 'DH'], ['T', 'D', 'N', 'S', 'Z', 'L'], ['K', 'G', 'NG', 'HH'],
          ['CH', 'SH', 'JH', 'ZH'], ['R', 'ER'], ['W', 'UW', 'UH', 'OY'], ['OW', 'AO'], ['AA', 'AE', 'AY', 'AW'], ['AH'], ['EH', 'EY'], ['IY', 'IH', 'Y']]
SHAPE = {p: i for i, s in enumerate(SHAPES) for p in s}


def sounds(wav, text, beam=1e-48):
    pcm = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', wav, '-ar', '16000', '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout
    words = re.sub(r"[^a-z' ]", ' ', text.lower()).split()
    d = Decoder(samprate=16000, bestpath=False, loglevel='FATAL', beam=beam, pbeam=beam, wbeam=beam * 1e19)
    missing = [w for w in words if d.lookup_word(w) is None]
    if missing:
        raise SystemExit(f'not in the dictionary, spell them another way: {missing}')
    d.set_align_text(' '.join(words))
    for again in (False, True):
        if again:
            try:
                d.set_alignment()
            except RuntimeError:
                # The recogniser lost its way: let it look less narrowly.
                if beam > 1e-300: return sounds(wav, text, beam * 1e-40)
                raise SystemExit(f'cannot follow {wav}: {text}')
        d.start_utt(); d.process_raw(pcm, full_utt=True); d.end_utt()
    return [(p.start / 100, p.duration / 100, SHAPE[p.name]) for w in d.get_alignment() for p in w]


out = ['namespace wood', '', '// Made by speech/align.py. When each sound of a spoken line begins, how long it lasts, and which mouth shape makes it.', '',
       'pub fn line(shot: u32) -> Vec<f32> {', '    match shot {']
for q in json.load(open(f'{here}/lines.json')):
    s = sounds(os.path.join(here, q['wav']), q['text'])
    out += [f"        // {q['text']}", f"        {q['shot']} => [" + ', '.join(f'{a:.2f}, {b:.2f}, {c}.0' for a, b, c in s) + '],']
    print(q['shot'], len(s), 'sounds')
# The trailers' lines are numbered from ten times the trailer's first shot: city 3000, desert 4000 and so on.
import glob, sys
sys.path.insert(0, f'{here}/../trailers')
from scripts import TRAILERS, FIRST
for name, first in FIRST.items():
    for i, (_, who, _, text) in enumerate(TRAILERS[name]['lines']):
        s = sounds(glob.glob(f'{here}/../trailers/voice/{name}/{i:02d}-*.wav')[0], text)
        out += [f'        // {who}: {text}', f'        {first * 10 + i} => [' + ', '.join(f'{a:.2f}, {b:.2f}, {c}.0' for a, b, c in s) + '],']
    print(name, i + 1, 'lines')
# EXTRA TIME's lines are 10000 and on.
from extratime import lines
for i, (_, who, _, text) in enumerate(lines()):
    s = sounds(f'{here}/../trailers/voice/extratime/{i:02d}-{who}.wav', text)
    out += [f'        // {who}: {text}', f'        {10000 + i} => [' + ', '.join(f'{a:.2f}, {b:.2f}, {c}.0' for a, b, c in s) + '],']
print('extratime', i + 1, 'lines')
out += ['        _ => [],', '    }', '}', '']
open(f'{here}/../src/lines.blood', 'w').write('\n'.join(out))
