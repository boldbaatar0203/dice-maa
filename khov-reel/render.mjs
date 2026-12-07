import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('/opt/node-tools/node_modules/playwright');
import { spawn, execSync } from 'node:child_process';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const root = path.dirname(new URL(import.meta.url).pathname);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const srv = http.createServer((q, s) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); return s.end(); } s.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); s.end(d); }); }).listen(8771);
const mode = process.argv[2] || 'stills';
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
page.on('console', m => console.log('page:', m.text())); page.on('pageerror', e => console.log('ERR', e.message));
await page.goto('http://localhost:8771/' + (process.env.SCENE || 'scene.html') + ''); await page.waitForFunction(() => window.ready, null, { timeout: 120000 });
const grab = async t => { const d = await page.evaluate(t => { renderAt(t); return document.querySelector('canvas').toDataURL('image/jpeg', 0.95); }, t);
  return Buffer.from(d.split(',')[1], 'base64'); };
fs.mkdirSync(path.join(root, 'out'), { recursive: true });
if (mode === 'stills') {
  const ST = process.env.TIMES ? process.env.TIMES.split(',').map(Number) : await page.evaluate(() => STARTS.map((s, i) => s + (i === 0 ? 3 : 2.5)));
  fs.writeFileSync(path.join(root, 'out/meta.json'), JSON.stringify(await page.evaluate(() => ({ TOTAL, IMPACTS, CUTS: STARTS.slice(1), SFX: window.SFX || [] }))));
  for (const t of ST) { fs.writeFileSync(path.join(root, `out/${process.env.PREFIX || 'still'}_${String(t.toFixed(1)).padStart(5, '0')}s.png`), await grab(t)); console.log('still', t); }
} else {
  const fps = Number(process.env.FPS || 60), n = Math.round(await page.evaluate(() => TOTAL) * fps);
  const ff = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'slow', '-movflags', '+faststart', path.join(root, 'out/' + (process.env.OUT || 'khov_reel.mp4') + '')], { stdio: ['pipe', 'ignore', 'inherit'] });
  for (let i = 0; i < n; i++) { const b = await grab(i / fps); if (!ff.stdin.write(b)) await new Promise(r => ff.stdin.once('drain', r)); if (i % 30 === 0) console.log('frame', i); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
}
await browser.close(); srv.close();
