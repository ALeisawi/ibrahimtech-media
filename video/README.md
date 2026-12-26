# Video pipeline (rebuild after container reset)
1. Write `tts/jobs/<name>.txt`, push → Action makes `tts/out/<name>/voice.mp3 + fa.json` (key in repo secret).
2. `video/<name>/page.html` (render(t), `__CUES__`) + `cues_spec.json` (word or [word, afterSec]).
3. `cd video && python3 tools/cues.py <name>` → built.html
4. Preview: `node tools/render.js <name>/built.html --frames /tmp/pv 0.1 5 10`
5. Final: `node tools/render.js <name>/built.html out.mp4 ../tts/out/<name>/voice.mp3`
Needs: Cairo font in ~/.fonts (raw.githubusercontent google/fonts ofl/cairo), Chrome at /usr/bin/google-chrome, playwright.
