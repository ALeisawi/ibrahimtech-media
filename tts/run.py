"""Runs in GitHub Actions. For each tts/jobs/<name>.txt without tts/out/<name>/fa.json:
ElevenLabs TTS (voice 'Ibra', eleven_v4, latest pronunciation dictionary) + forced alignment."""
import os, json, glob, urllib.request, uuid
K = os.environ['ELEVENLABS_API_KEY']; B = 'https://api.elevenlabs.io'
def req(path, data=None, ctype='application/json', raw=False):
    r = urllib.request.Request(B + path, data=data, headers={'xi-api-key': K, 'Content-Type': ctype})
    with urllib.request.urlopen(r, timeout=180) as f:
        b = f.read(); return b if raw else json.loads(b)
voices = req('/v1/voices')['voices']
vid = next(v['voice_id'] for v in voices if v['name'].lower().startswith('ibra'))
try:
    ds = req('/v1/pronunciation-dictionaries/?page_size=30').get('pronunciation_dictionaries', [])
    ds.sort(key=lambda d: d.get('creation_time_unix', 0), reverse=True)
    locs = [{'pronunciation_dictionary_id': ds[0]['id'], 'version_id': ds[0]['latest_version_id']}] if ds else []
except Exception as e:
    print('dict lookup failed', type(e).__name__); locs = []
log = []
for p in sorted(glob.glob('tts/jobs/*.txt')):
    name = os.path.basename(p)[:-4]; out = f'tts/out/{name}'
    if os.path.exists(f'{out}/fa.json'): continue
    os.makedirs(out, exist_ok=True); text = open(p, encoding='utf-8').read().strip()
    body = {'text': text, 'model_id': 'eleven_v4'}
    if locs: body['pronunciation_dictionary_locators'] = locs
    mp3 = req(f'/v1/text-to-speech/{vid}?output_format=mp3_44100_128', json.dumps(body).encode(), raw=True)
    open(f'{out}/voice.mp3', 'wb').write(mp3)
    bd = uuid.uuid4().hex
    parts = [f'--{bd}\r\nContent-Disposition: form-data; name="text"\r\n\r\n{text}\r\n'.encode(),
             f'--{bd}\r\nContent-Disposition: form-data; name="file"; filename="voice.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode(), mp3,
             f'\r\n--{bd}--\r\n'.encode()]
    fa = req('/v1/forced-alignment', b''.join(parts), f'multipart/form-data; boundary={bd}')
    json.dump(fa, open(f'{out}/fa.json', 'w'), ensure_ascii=False)
    log.append(f'{name}: ok ({len(mp3)} bytes, dict={bool(locs)})')
open('tts/last_log.txt', 'w').write('\n'.join(log) or 'nothing to do')
print('\n'.join(log))
