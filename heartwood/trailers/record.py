"""Records the trailers' voices and music. The key is read from a curl settings file named in VOICE_API, never from here.

    VOICE_API=/path/api.conf python trailers/record.py voices | music [trailer ...]"""
import sys, os, json, re, subprocess, base64
from concurrent.futures import ThreadPoolExecutor
from scripts import TRAILERS
here = os.path.dirname(os.path.abspath(__file__)); site = 'https://api.caimex.ai/v1/audio/'
def curl(*a, wait=100): return subprocess.run(['curl', '-sS', '-m', str(wait), '-K', os.environ['VOICE_API'], *a], capture_output=True, text=True).stdout
NUMBERS = {'11': 'eleven', '30': 'thirty', '40': 'forty', '10': 'ten', '9': 'nine', '8': 'eight'}
def words(s): return [NUMBERS.get(w, w) for w in re.findall(r"[a-z0-9]+", re.sub(r"'", '', s.lower()))]
def long(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 0)
def say(job):
    name, i, (at, who, how, text) = job; voice = TRAILERS[name]['cast'][who]; f = f'{here}/voice/{name}/{i:02d}-{who}.wav'
    if os.path.exists(f): return f'{name} {i:02d} kept'
    os.makedirs(os.path.dirname(f), exist_ok=True); heard = ''
    for go in range(4):
        code = curl('-H', 'Content-Type: application/json', '-o', f + '.part', '-w', '%{http_code}', '-d', json.dumps(dict(model='gemini-3.8-flash-tts', voice=voice, input=text, instructions=how)), site + 'speech')
        if code != '200': heard = 'HTTP ' + code; continue
        try: heard = json.loads(curl('-F', 'model=gemini-3.5-transcribe', '-F', f'file=@{f}.part;type=audio/wav', site + 'transcriptions'))['text']
        except Exception as e: heard = repr(e); continue
        if words(heard) == words(text) and long(f + '.part') < 2.4 + 0.62 * len(words(text)):
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'wav', '-i', f + '.part', '-af', 'silenceremove=start_periods=1:start_threshold=-48dB,areverse,silenceremove=start_periods=1:start_threshold=-48dB,areverse,loudnorm=I=-18:TP=-1.5', '-ar', '48000', '-ac', '1', f]); os.remove(f + '.part')
            return f'{name} {i:02d} {who} ok {long(f):.1f}s try {go+1}'
    return f'{name} {i:02d} {who} FAILED {long(f + ".part"):.1f}s heard: {heard[:120]}'
def score(name):
    f = f'{here}/music/{name}.mp3'; os.makedirs(os.path.dirname(f), exist_ok=True)
    if os.path.exists(f) and os.path.getsize(f) > 100000: return name + ' music kept'
    for model in ('lyria-4', 'lyria-4', 'lyria-3.5'):
        r = curl('-H', 'Content-Type: application/json', '-d', json.dumps(dict(model=model, prompt=TRAILERS[name]['music'])), site + 'music', wait=300)
        try: tune = base64.b64decode(json.loads(r)['data'][0]['b64_json']); open(f, 'wb').write(tune)
        except Exception: print(name, model, r[:160], flush=True); continue
        return f'{name} {model} {long(f):.1f}s'
    return name + ' music FAILED'
if __name__ == '__main__':
    pick = sys.argv[2:] or list(TRAILERS)
    with ThreadPoolExecutor(1 if sys.argv[1] == 'music' else 6) as p:
        jobs = p.map(score, pick) if sys.argv[1] == 'music' else p.map(say, [(n, i, l) for n in pick for i, l in enumerate(TRAILERS[n]['lines'])])
        for r in jobs: print(r, flush=True)
