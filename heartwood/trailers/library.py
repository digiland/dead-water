"""Sounds kept for later: what people call out while the world runs, efforts, music for places still to be built; and the
narration of the short reel that explains the engine. Records whatever is missing.

    VOICE_API=/path/api.conf python trailers/library.py reel | calls | efforts | music"""
import json, os, subprocess, sys, base64
from concurrent.futures import ThreadPoolExecutor
import extratime as E, record as R
here = os.path.dirname(os.path.abspath(__file__))
WHO = {**E.CAST, 'guide': 'Sadaltager', 'guide2': 'Vindemiatrix'}
KIND = {'fan': 'A booming, joyful market man, East African accent', 'boy': E.BOY, 'dad': E.DAD, 'man': E.MAN, 'red': E.RED, 'blue': E.BLUE, 'nine': E.NINE, 'van': E.VAN, 'cafe': E.CAFE, 'doc': E.DOC}
CALLS = {'hello': ('greeting a neighbour in the street', 'Good evening!'), 'bye': ('leaving, friendly', 'See you tomorrow.'), 'sorry': ('has just bumped into somebody', 'Oh, sorry!'), 'mind': ('somebody is in the way, mild', 'Excuse me, please.'),
  'watch': ('a sudden loud warning', 'Watch out!'), 'stop': ('shouting, alarmed', 'Stop! Stop!'), 'hurt': ('worried, to somebody who fell', 'Are you all right?'), 'fine': ('getting up again, a little embarrassed', 'I am fine. I am fine.'), 'thanks': ('warm', 'Thank you so much.'),
  'here': ('handing something over', 'Here you are.'), 'much': ('asking a price', 'How much is this?'), 'rain': ('looking up, the first drops', 'Oh no. Rain.'), 'dark': ('the lights have just gone out, uneasy', 'What happened to the lights?'), 'wow': ('amazed, quietly', 'Would you look at that.'),
  'wait': ('calling after somebody, running', 'Wait for me!'), 'yes': ('agreeing, simple', 'Yes. Of course.'), 'no': ('refusing, simple', 'No. Not today.')}
EFFORTS = {'lift': ('one short grunt of lifting something heavy, no words', 'Hnngh!'), 'fall': ('the breath knocked out by a fall, no words', 'Oof!'), 'gasp': ('one sharp frightened gasp, no words', 'Hah!'), 'sigh': ('one long tired sigh, no words', 'Haaah.'), 'hum': ('humming softly while working, no words', 'Mm mm mmm, mm mmm.'), 'breath': ('panting after a run, no words', 'Hah, hah, hah, hah.')}
REEL = [
  ('slow, warm, certain', 'There was no camera on this street.'), ('plain, unhurried', 'There is no street.'),
  ('plain, unhurried, explaining to a room of busy people', 'Every wall, every lamp and every drop of rain is worked out by one engine. Our own.'),
  ('explaining, step by step', 'It begins with a skeleton, and with the recorded movement of real people.'), ('explaining, step by step', 'Then muscle and skin. Then cloth, that hangs, folds and gets wet.'),
  ('explaining, step by step', 'Then everything is given its weight. A foot that stands does not slide. A hand closes on a thing, and stops at its surface.'), ('explaining, step by step', 'Then light, from the sun, the sky, the windows and the lamps.'),
  ('a little brighter', 'This is the same street, running live. The people decide for themselves.'), ('a little brighter', 'Step into the road, and the cars stop for you.'),
  ('leaning in', 'When you like what you see, keep it. Then draw it again, at the quality of film.'), ('plain, satisfied', 'One scene. Two uses. Nothing built twice.'),
  ('warm', 'A city. A desert. A savannah. A rainforest. A temple. One engine.'), ('plain', 'Change the hour, the weather or the coat, and draw it again. Nobody has to go back to the set.'),
  ('honest, matter of fact', 'It is not finished. Close faces and busy hands still take the most work, and you will see where.'), ('honest, forward looking', 'But every fault we mend is mended in every film.'), ('quiet, proud', 'This is Extra Time. Ten minutes, on one street.')]
MOOD = 'instrumental, no vocals, film score. '
MUSIC = {
  'reel': MOOD + 'Two minutes. Confident and modern, for a film that shows how pictures are made: one soft piano note and a low pulse, a new instrument enters every fifteen seconds as if something is being built layer by layer, opening into warm full strings and drums at one minute twenty, ending on the single piano note.',
  'morning-street': MOOD + 'Two minutes, even throughout so that it can repeat. A town waking up: soft guitar, light hand percussion, vibraphone.', 'night-city': MOOD + 'Two minutes, even throughout. A city at night: warm electric piano, slow brushed drums, distant saxophone.',
  'harbour': MOOD + 'Two minutes. The sea and a small harbour: accordion, low strings, gentle rocking rhythm, wide and salty.', 'snow': MOOD + 'Two minutes. First snow in the mountains: glassy bells, high quiet strings, a lone horn, great stillness.',
  'train': MOOD + 'Two minutes. A long train journey: a steady rolling rhythm of muted strings and brushes, hopeful piano, passing landscapes.', 'storm': MOOD + 'Two minutes. A storm that builds and breaks: low drones, rumbling drums, rising brass, then sudden calm with one cello.',
  'hide': MOOD + 'Two minutes. Hiding and not being found: heartbeat bass, plucked strings, long tense silences, no jump scares.', 'fight': MOOD + 'Two minutes. A fight between equals: big drums, low strings, sharp stops, no guitar.',
  'loss': MOOD + 'Two minutes. Saying goodbye: solo cello and felt piano, simple, dignified, a little light at the end.', 'feast': MOOD + 'Two minutes. A street party: hand drums, brass, clapping, accordion, laughter in the music, growing faster.',
  'wonder': MOOD + 'Two minutes. Seeing something enormous and gentle for the first time: low choir-like pads, slow strings, a single flute.', 'work': MOOD + 'Two minutes, even throughout. People building something together: work rhythm of wood and metal percussion, bass, whistling flute.'}


def say(job):
    f, voice, how, text, heed = job
    if os.path.exists(f): return None
    os.makedirs(os.path.dirname(f), exist_ok=True); why = ''
    for go in range(4):
        code = R.curl('-H', 'Content-Type: application/json', '-o', f + '.part', '-w', '%{http_code}', '-d', json.dumps(dict(model='gemini-3.8-flash-tts', voice=voice, input=text, instructions=how)), R.site + 'speech')
        if code != '200': why = 'HTTP ' + code; continue
        if heed:
            try: why = json.loads(R.curl('-F', 'model=gemini-3.5-transcribe', '-F', f'file=@{f}.part;type=audio/wav', R.site + 'transcriptions'))['text']
            except Exception as e: why = repr(e); continue
            if R.words(why) != R.words(text): continue
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'wav', '-i', f + '.part', '-af', 'silenceremove=start_periods=1:start_threshold=-48dB,areverse,silenceremove=start_periods=1:start_threshold=-48dB,areverse,loudnorm=I=-18:TP=-1.5', '-ar', '48000', '-ac', '1', f]); os.remove(f + '.part'); return None
    return f'{os.path.basename(f)} FAILED: {why[:90]}'


def tune(name):
    f = f'{here}/music/later/{name}.mp3'; os.makedirs(os.path.dirname(f), exist_ok=True)
    if os.path.exists(f) and os.path.getsize(f) > 100000: return None
    why = ''
    for model in ('lyria-4', 'lyria-4', 'lyria-3.5'):
        why = R.curl('-H', 'Content-Type: application/json', '-d', json.dumps(dict(model=model, prompt=MUSIC[name])), R.site + 'music', wait=300)
        try: b = base64.b64decode(json.loads(why)['data'][0]['b64_json'])
        except Exception: continue
        open(f, 'wb').write(b); return None
    return f'{name} FAILED: {why[:120]}'


def jobs(what):
    v = here + '/voice/'
    if what == 'reel': return [(f'{v}reel/{i:02d}-{g}.wav', WHO[g], 'A narrator, natural, never like an advertisement, ' + how, text, True) for g in ('guide', 'guide2') for i, (how, text) in enumerate(REEL)]
    if what == 'calls': return [(f'{v}calls/{w}-{k}.wav', WHO[w], f'{KIND[w]}, {how}', text, True) for w in KIND for k, (how, text) in CALLS.items()]
    return [(f'{v}efforts/{w}-{k}.wav', WHO[w], f'{KIND[w]}, {how}', text, False) for w in KIND for k, (how, text) in EFFORTS.items()]


if __name__ == '__main__':
    for what in sys.argv[1:]:
        with ThreadPoolExecutor(2 if what == 'music' else 8) as p: bad = [r for r in (p.map(tune, MUSIC) if what == 'music' else p.map(say, jobs(what))) if r]
        print(what, len(MUSIC) if what == 'music' else len(jobs(what)), 'wanted,', len(bad), 'failed', *bad, sep='\n  ', flush=True)
