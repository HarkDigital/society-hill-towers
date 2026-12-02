// Save a Picture's own output, headless (Round 277). The button's picture is not the canvas: where no post pipeline
// composites the frame (every phone, a computer under ?bloom=0) it is 2 by 2 tiles of it, twice the canvas each way.
// This loads a staged build as render.mjs does (its own headless Chrome on the Mac's GPU, rAF held, one of the machine's
// three render slots) and at each pose takes the page's picture through __dbg.PERF.shot at ONE frame clock, three ways:
//   <pose>-single.png  the single frame ({ n: 1 })
//   <pose>-tiled.png   the picture as the button makes it (tiles where the page tiles)
//   <pose>-truth.png   one real frame of twice the size: three's pixel ratio doubled for that one picture
// A second call at the same clock steps nothing, so the three show one moment and shot_seam.py can compare them to the
// pixel. It also prints, for the tiled picture, what was drawn round it: the pins' images, the near and far lamp maps,
// the shadow passes, every render (a tiled picture's own count, `draws`, must read 5: four tiles and the frame put back).
//
// usage: node shot.mjs --dir <folder holding the page and its art/> --page society-hill-towers.html --poses <poses.json>
//                      --out <outdir> [--query "dev=1&dpr=1&rkcheck=0&wx=clear&astc=1"] [--touch] [--w 956] [--h 440] [--frames 24]
//   poses.json: render.mjs's poses ({ name, pos, yaw, pitch | look, clock, js }), and per pose: "frames" (how many to draw
//     first), "each" (js before every one of them: __dbg.flightTest() holds the test aircraft), "before" (js right before
//     the tiled picture: a step of the eye), "post" (js after it, its value printed), "pull" (names of window globals the
//     pose's js left as data URLs, saved as <pose>-<name>.png), "extra" ([{ name, before, opts, after }]: more pictures of
//     the same moment).
//   --touch   a phone (touch points, mobile metrics): use --w 956 --h 440; dpr=1.6 in the query gives Mike's 1529 by 704
//             canvas and a 3058 by 1408 picture. For the truth picture use a ratio that keeps the sizes whole (1 or 1.25:
//             1.6 makes 1529 against 3059).
//   --no-truth   skip the real frame of twice the size (a ratio it cannot match, or a build whose buffers cannot double)
//   --click   also press the real button: prints what the share sheet or the download was handed (the file's name, type
//             and bytes, the picture's canvas before and after) and saves that picture as <pose>-click.png
//   --no-probe   the button alone (a build from before Round 277 has no probe: use it with --click for a before and after
//             on the same frames)
//   --eval <file.js>   an expression run after the last pose, its value printed
// The live layers that move between two pictures are switched off (transit, Indego, traffic, flights, ships: a pose's js
// can turn one back on) and the walkers' second is pinned (they move by the real clock, between two calls too).
import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync, readFileSync, mkdirSync, rmSync, statSync, createReadStream, existsSync } from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import http from 'node:http';
import net from 'node:net';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const has = (k) => args.includes('--' + k);
const W = +opt('w', 956), H = +opt('h', 440), FR = +opt('frames', 24), TOUCH = has('touch');
if (!opt('dir') || !opt('poses') || !opt('out')) { console.error('usage: node shot.mjs --dir <folder> --page <file> --poses <poses.json> --out <outdir> [--query ...] [--touch]'); process.exit(2); }
const freePort = () => new Promise((res) => { const sv = net.createServer(); sv.listen(0, '127.0.0.1', () => { const p = sv.address().port; sv.close(() => res(p)); }); });
const root = path.resolve(opt('dir')), page = opt('page', 'society-hill-towers.html'), outdir = opt('out');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.css': 'text/css', '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json' };
const server = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]), f = path.join(root, u);
  if (!f.startsWith(root) || !existsSync(f) || !statSync(f).isFile()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); createReadStream(f).pipe(res);
});
const sp = await freePort();
await new Promise((r) => server.listen(sp, '127.0.0.1', r));
let url = 'http://127.0.0.1:' + sp + '/' + page + '?' + opt('query', 'dev=1&dpr=1&rkcheck=0&wx=clear' + (TOUCH ? '&astc=1' : ''));
// a slot: three renders at once on this machine, as render.mjs counts them (a long run keeps its slot's date fresh)
const SLOTS = 3, slotBase = path.join(os.tmpdir(), 'p3d-render-slot-');
let slot = null;
for (let tries = 0; slot === null; tries++) {
  for (let k = 0; k < SLOTS && slot === null; k++) {
    const d = slotBase + k;
    try { mkdirSync(d); slot = d; } catch (e) { try { if (Date.now() - statSync(d).mtimeMs > 20 * 60000) rmSync(d, { recursive: true, force: true }); } catch (e2) {} }
  }
  if (slot === null) { if (tries % 30 === 0) console.error('waiting for a render slot'); await new Promise((r) => setTimeout(r, 2000)); }
}
const releaseSlot = () => { try { rmSync(slot, { recursive: true, force: true }); } catch (e) {} };
process.on('exit', releaseSlot);
const keepSlot = setInterval(() => { try { writeFileSync(path.join(slot, 'alive'), String(Date.now())); } catch (e) {} }, 60000);
const port = await freePort();
const poses = JSON.parse(readFileSync(opt('poses'), 'utf8'));
{ const c = (poses[0] && poses[0].clock) || [2026, 10, 12, 780]; url += '#t=' + (c[0] * 10000 + c[1] * 100 + c[2]) + ',' + c[3]; }   // the first frame under the first pose's clock
mkdirSync(outdir, { recursive: true });
const udd = mkdtempSync(path.join(os.tmpdir(), 'p3d-render-'));
const flags = ['--headless=new', '--remote-debugging-port=' + port, '--user-data-dir=' + udd, '--no-first-run', '--no-default-browser-check',
  '--window-size=' + W + ',' + H, '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--use-angle=metal', '--enable-webgl'];
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', [...flags, 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let ver = null;
for (let i = 0; i < 150 && !ver; i++) { await sleep(200); try { ver = await (await fetch('http://127.0.0.1:' + port + '/json/version')).json(); } catch (e) {} }
if (!ver) { console.error('chrome did not start'); releaseSlot(); process.exit(1); }
const ws = new WebSocket(ver.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r, { once: true }));
let id = 0; const pending = new Map();
const consoleErr = [];   // the page's warnings and errors (a shader that fails to compile says so only here)
ws.addEventListener('message', (ev) => { const m = JSON.parse(ev.data);
  if (m.method === 'Runtime.consoleAPICalled' && (m.params.type === 'error' || m.params.type === 'warning') && consoleErr.length < 40)
    consoleErr.push(m.params.type + ': ' + m.params.args.map((a) => (a.value !== undefined ? String(a.value) : a.description || '')).join(' ').slice(0, 1500));
  if (m.method === 'Runtime.exceptionThrown' && consoleErr.length < 40) consoleErr.push('exception: ' + String((m.params.exceptionDetails.exception && m.params.exceptionDetails.exception.description) || m.params.exceptionDetails.text).slice(0, 1500));
  if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result); } });
const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
const S = (m, p) => send(m, p, sessionId);
await S('Runtime.enable'); await S('Page.enable');
if (TOUCH) {
  await S('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
  await S('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1.25, mobile: true });
} else await S('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
// rAF held: frames are driven by __dbg.frameOnce, so a picture is exactly the frames this tool drew
await S('Page.addScriptToEvaluateOnNewDocument', { source: 'window.__held = []; window.requestAnimationFrame = (cb) => { window.__held.push(cb); return 0; };' +
  "try { localStorage.setItem('philly3d.guide', '1'); } catch (e) {}" });
const ev = async (expr) => { const r = await S('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true }); return r.exceptionDetails ? { __err: (r.exceptionDetails.exception && r.exceptionDetails.exception.description) || r.exceptionDetails.text } : r.result.value; };
const t0 = Date.now();
await S('Page.navigate', { url });
let ready = false;
while (Date.now() - t0 < 20 * 60000) {
  await sleep(500);
  const st = await ev("(() => { const b = document.getElementById('btnEnter'); return !!(b && !b.disabled && window.__dbg && window.__dbg.goFly); })()");
  if (st === true) { ready = true; break; }
}
if (!ready) { console.error('page never became ready'); chrome.kill(); server.close(); process.exit(1); }
const buildSecs = Math.round((Date.now() - t0) / 1000);
await ev("for (const id of ['btnGuideClose', 'btnEnter']) { const el = document.getElementById(id); if (el) el.click(); } for (const id of ['btnTransit', 'btnIndego', 'btnTraffic', 'btnFlights', 'btnShips']) { const el = document.getElementById(id); if (el && el.classList.contains('on')) el.click(); } 1");
await ev('(() => { try { __dbg.peopleAt(1000); } catch (e) {} return 1; })()');
// a data URL the page holds on window[name], pulled in slices (a 3058 by 1408 PNG is megabytes of base64) and saved
const pull = async (name, file) => {
  const len = await ev(`(window.${name} || '').length`);
  if (typeof len !== 'number' || !len) return false;
  let u = '';
  for (let a = 0; a < len; a += 1 << 20) u += await ev(`window.${name}.slice(${a}, ${a + (1 << 20)})`);
  await ev(`window.${name} = null; 1`);
  writeFileSync(file, Buffer.from(u.split(',')[1], 'base64'));
  return true;
};
// one picture through the probe: its facts, and its PNG to the file
const shot = async (o, file) => {
  const facts = await ev(`(() => { const r = __dbg.PERF.shot(${JSON.stringify(Object.assign({ url: true }, o))}); if (!r) return null; window.__shotUrl = r.url; delete r.url; return r; })()`);
  if (!facts || facts.__err) return facts;
  if (await pull('__shotUrl', file)) facts.file = path.basename(file);
  return facts;
};
const HAS_PROBE = !has('no-probe') && await ev('!!(__dbg.PERF && __dbg.PERF.shot)');
// every shadow pass three actually draws, counted from here on (the pass returns at once when no map is due)
await ev('(() => { const sm = __dbg.renderer.shadowMap, r0 = sm.render; window.__shN = 0; sm.render = function (l, s, c) { if (this.enabled && (this.autoUpdate || this.needsUpdate) && l.length) window.__shN++; return r0.call(this, l, s, c); }; return 1; })()');
const COUNT = '(() => { const d = __dbg, P = d.PIN_OCC; return { pinImgs: P.renders, pinNear: P.rendersNear, lampFar: d.lampMap().renders, lampNear: d.doorLamps().nearRenders, shadow: window.__shN || 0, frames: d.renderer.info.render.frame, zrev: d.zbuf().renders, presents: d.zbuf().presents }; })()';
const VIEWPORT = '(() => { const v = __dbg.renderer.getViewport(new (__dbg.PIN_GATE.info.value.constructor)()); return [v.x, v.y, v.z, v.w]; })()';
const out = [];
for (const p of poses) {
  const t1 = Date.now(), clock = p.clock || [2026, 10, 12, 780], rec = { name: p.name };
  let yaw = p.yaw, pitch = p.pitch;
  if (p.look) { const dx = p.look[0] - p.pos[0], dy = p.look[1] - p.pos[1], dz = p.look[2] - p.pos[2]; yaw = Math.atan2(dx, -dz); pitch = Math.atan2(dy, Math.hypot(dx, dz)); }
  await ev(`__dbg.setClock(${clock.join(',')}); __dbg.goFly(${p.pos.join(',')}, ${yaw}, ${pitch}); 1`);
  if (p.js) { const r = await ev(p.js); if (r && r.__err) console.error('pose js: ' + r.__err); }
  // frames with a task between them, so asynchronous loads (art, readbacks) land
  for (let i = 0; i < (p.frames || FR); i++) { if (p.each) await ev(p.each); await ev('__dbg.frameOnce(); 1'); await sleep(i < 4 ? 250 : 60); }
  const now = await ev('performance.now()');   // the one frame clock of this pose's pictures
  if (HAS_PROBE) {
    rec.single = await shot({ n: 1, now }, path.join(outdir, p.name + '-single.png'));
    if (p.before) rec.before = await ev(p.before);
    const c0 = await ev(COUNT);
    rec.tiled = await shot({ now }, path.join(outdir, p.name + '-tiled.png'));
    const c1 = await ev(COUNT);
    rec.delta = {}; for (const k in c0) rec.delta[k] = c1[k] - c0[k];
    rec.viewport = await ev(VIEWPORT);   // three's own, back as it was: [0, 0, the CSS width, the CSS height]
    rec.cloud = await ev('(() => { const c = __dbg.zbuf().cloud; return { mode: c.mode, rects: c.rects, box: c.box }; })()');
    rec.gate = await ev('(() => { const g = __dbg.pinGate(); return { now: g.now, frame: g.frame, aNewer: g.aNewer, B: g.B && g.B.frame, A: g.A && g.A.frame }; })()');
    if (!has('no-truth')) {
      const r = await ev('__dbg.renderer.getPixelRatio()');
      await ev(`__dbg.renderer.setPixelRatio(${2 * r}); 1`);
      rec.truth = await shot({ n: 1, now }, path.join(outdir, p.name + '-truth.png'));
      await ev(`__dbg.renderer.setPixelRatio(${r}); __dbg.frameOnce(); 1`);
    }
    for (const x of p.extra || []) {
      if (x.before) { const r = await ev(x.before); if (r && r.__err) console.error('extra before: ' + r.__err); }
      rec[x.name] = await shot(Object.assign({ now }, x.opts || {}), path.join(outdir, p.name + '-' + x.name + '.png'));
      if (x.after) await ev(x.after);
    }
  }
  if (p.post) rec.post = await ev(p.post);
  for (const k of p.pull || []) await pull(k, path.join(outdir, p.name + '-' + k.replace(/^__/, '') + '.png'));
  if (has('click')) {   // the real button: what the page hands the share sheet or the download, and the picture itself
    rec.click = await ev(`(async () => {
      const got = {}, blob0 = HTMLCanvasElement.prototype.toBlob, share0 = navigator.share, can0 = navigator.canShare, a0 = HTMLAnchorElement.prototype.click;
      if (${TOUCH}) { navigator.canShare = () => true; navigator.share = (d) => { got.shared = d.files && d.files[0] ? { name: d.files[0].name, type: d.files[0].type, bytes: d.files[0].size } : null; return Promise.resolve(); }; }
      HTMLAnchorElement.prototype.click = function () { got.download = this.download; };
      HTMLCanvasElement.prototype.toBlob = function (cb, type) { const cv = this; got.canvas = [cv.width, cv.height]; window.__shotUrl = cv.toDataURL('image/png'); return blob0.call(cv, (b) => { cb(b); got.after = [cv.width, cv.height]; got.blob = b ? b.size : 0; }, type); };
      document.getElementById('btnShot').click();
      for (let i = 0; i < 400 && got.blob === undefined; i++) await new Promise((r) => setTimeout(r, 50));
      HTMLCanvasElement.prototype.toBlob = blob0; navigator.share = share0; navigator.canShare = can0; HTMLAnchorElement.prototype.click = a0;
      return got;
    })()`);
    await pull('__shotUrl', path.join(outdir, p.name + '-click.png'));
  }
  rec.ms = Date.now() - t1;
  out.push(rec);
}
const failed = await ev('__dbg.PERF.failed');
const evalOut = opt('eval') ? await ev(readFileSync(opt('eval'), 'utf8')) : undefined;
console.log(JSON.stringify({ url, buildSecs, failed, console: consoleErr, eval: evalOut, shots: out }, null, 1));
clearInterval(keepSlot);
ws.close(); chrome.kill(); server.close();
try { rmSync(udd, { recursive: true, force: true }); } catch (e) {}
process.exit(0);
