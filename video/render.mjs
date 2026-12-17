// Draw frames of video/index.html in headless Chrome and save them as JPEG files.
//   node video/render.mjs OUTDIR FPS            every frame
//   node video/render.mjs OUTDIR at 3.2,17,40   only these moments (for checking)
import {spawn} from 'node:child_process'; import {mkdirSync, writeFileSync, mkdtempSync} from 'node:fs'; import {tmpdir} from 'node:os'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const [out, mode, list] = process.argv.slice(2), here = path.dirname(new URL(import.meta.url).pathname); mkdirSync(out, {recursive: true});
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--remote-debugging-port=0', '--no-first-run', '--allow-file-access-from-files', `--user-data-dir=${mkdtempSync(path.join(tmpdir(), 'vid-'))}`, 'about:blank']);
const port = await new Promise((ok, no) => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/127\.0\.0\.1:(\d+)/); if (m) ok(m[1]); }); setTimeout(() => no(new Error('Chrome did not start: ' + s)), 20000); });
try {
  const tab = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x => x.type === 'page'), ws = new WebSocket(tab.webSocketDebuggerUrl); await new Promise(ok => ws.onopen = ok);
  let id = 0; const wait = new Map(); ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { wait.get(m.id)(m); wait.delete(m.id); } };
  const send = (method, params = {}) => new Promise(ok => { wait.set(++id, ok); ws.send(JSON.stringify({id, method, params})); });
  const js = async s => { const r = (await send('Runtime.evaluate', {expression: s, returnByValue: true, awaitPromise: true})).result; if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
  await send('Page.enable'); await send('Page.navigate', {url: pathToFileURL(path.join(here, process.env.PAGE || 'index.html')).href + '#render'});
  for (let k = 0; k < 50 && !(await js('typeof window.renderFrame === "function"')); k++) await new Promise(r => setTimeout(r, 100));
  const total = await js('TIMES.total'), times = mode === 'at' ? list.split(',').map(Number) : [...Array(Math.round(total * +mode)).keys()].map(i => i / +mode);
  const [part, parts] = (process.env.PART || '0/1').split('/').map(Number);      // PART=0/6 ... 5/6 shares the work
  for (let i = part; i < times.length; i += parts) { const b = await js(`renderFrame(${times[i]}); cv.toDataURL('image/jpeg', 0.95).slice(23)`); writeFileSync(path.join(out, mode === 'at' ? `t${times[i].toFixed(2).padStart(6, '0')}.jpg` : `${String(i).padStart(6, '0')}.jpg`), Buffer.from(b, 'base64')); }
  console.log(`${times.length} frames, video length ${total} s`); ws.close();
} finally { chrome.kill(); }
