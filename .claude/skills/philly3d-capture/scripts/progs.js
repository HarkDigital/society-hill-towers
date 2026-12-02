// The linked programs' fingerprint (Round 277): an --eval file for render.mjs.
//
//   node render.mjs --dir <folder> --page society-hill-towers.html --poses <poses.json> --out <dir> --eval progs.js ...
//
// It answers "did any shader text change?" for a round that must change none. After the last pose it hashes the final
// text of every linked program's two shaders (gl.getShaderSource) and three's cacheKey into one fingerprint a run:
//   n       the programs linked; src the fingerprint of the shader texts alone; key the same with the cache keys
//   glError a pending GL error (0 is none); failed PERF.failed (must be empty); rows one line a program
// Read src against main's from the same poses file on the same path (phone or computer): it must be equal. key may
// differ while src is equal where the order of first use moved (three numbers a custom shader by first use), which is
// harmless: diff the rows to see which two swapped. consts, tier, aniso, credit and gpuMB ride along where the build
// has them, so one run also shows a round's constants and the page's GPU megabytes.
(() => {
  // the linked programs by their final shader texts and cache keys, one fingerprint a run; a pending GL error; PERF.failed
  const d = window.__dbg, r = d.renderer, gl = r.getContext();
  const fnv = (s) => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; } return ('0000000' + h.toString(16)).slice(-8); };
  const rows = r.info.programs.map((p) => {
    let vs = '', fs = '';
    try { vs = gl.getShaderSource(p.vertexShader) || ''; fs = gl.getShaderSource(p.fragmentShader) || ''; } catch (e) { vs = 'ERR'; }
    return (p.name || p.type || '?') + ':' + fnv(vs) + ':' + fnv(fs) + ':' + fnv(String(p.cacheKey));
  }).sort();
  const err = gl.getError();
  const out = { n: rows.length, key: fnv(rows.join('|')), src: fnv(rows.map((x) => x.split(':').slice(0, 3).join(':')).join('|')), glError: err, failed: (d.PERF && d.PERF.failed) || [], rows };
  try { out.consts = d.PERF.consts(); } catch (e) { out.consts = 'none'; }
  try { out.tier = d.perf().tier; } catch (e) {}
  try { out.aniso = (() => { const a = d.aniso(); return Array.isArray(a) ? a.length : (a && a.n) || typeof a; })(); } catch (e) { out.aniso = 'none'; }
  try { out.credit = d.credit(); } catch (e) { out.credit = 'none'; }
  try { out.gpuMB = Math.round(d.gpuMem().total / 1048576 * 10) / 10; } catch (e) {}
  return JSON.stringify(out);
})()
