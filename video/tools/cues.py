# usage: python3 cues.py vdir   -> reads tts fa.json + vdir/cues_spec.json, writes vdir/built.html from vdir/page.html (__CUES__)
import json, sys, re, os
v = sys.argv[1]; name = os.path.basename(v.rstrip('/'))
fa = json.load(open(f'../tts/out/{name}/fa.json'))
W = [(re.sub(r'[^\w]', '', w['text']), w['start'], w['end']) for w in fa['words'] if w['text'].strip()]
spec = json.load(open(f'{v}/cues_spec.json')); C = {}
for k, s in spec.items():
    word, after = (s if isinstance(s, list) else [s, 0])
    m = [x for x in W if word in x[0] and x[1] >= after]
    if not m: sys.exit(f'cue {k}: "{word}" not found after {after}')
    C[k] = round(m[0][1], 3)
C['fin'] = round(W[-1][2], 3)
open(f'{v}/cues.json', 'w').write(json.dumps(C, ensure_ascii=False, indent=0))
open(f'{v}/built.html', 'w').write(open(f'{v}/page.html').read().replace('__CUES__', json.dumps(C)))
print(C)
