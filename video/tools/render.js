// usage: node render.js page.html out.mp4 voice.mp3 [fps]   |  node render.js page.html --frames dir t1 t2 ...
// page must define window.DUR and window.render(t). Chrome: /usr/bin/google-chrome
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const fs = require('fs'); const path = require('path');
(async () => {
  const [page, out, ...rest] = process.argv.slice(2);
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--font-render-hinting=none'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(page)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  const DUR = await p.evaluate(() => window.DUR);
  if (out === '--frames') {
    const dir = rest[0]; fs.mkdirSync(dir, { recursive: true });
    for (const t of rest.slice(1)) { await p.evaluate(t => window.render(+t), t); await p.screenshot({ path: `${dir}/f_${t}.jpg`, type: 'jpeg', quality: 80 }); }
    await b.close(); return;
  }
  const voice = rest[0], fps = +(rest[1] || 30), N = Math.ceil(DUR * fps);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-', '-i', voice,
    '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-preset', 'veryfast', '-tune', 'animation', '-profile:v', 'high',
    '-b:v', '12M', '-minrate', '12M', '-maxrate', '12M', '-bufsize', '24M', '-x264-params', 'nal-hrd=cbr', '-g', '30', '-pix_fmt', 'yuv420p',
    '-af', `loudnorm=I=-14:TP=-1.5:LRA=11,apad=whole_dur=${DUR}`, '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', String(DUR), '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < N; i++) {
    await p.evaluate(t => window.render(t), i / fps);
    const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close(); console.log('done', out, DUR.toFixed(2) + 's', N, 'frames');
})();
