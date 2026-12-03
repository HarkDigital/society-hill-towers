// Round 279 (the phone plan's F3): the landing page's flyover, flown in the page by the capture skill's render.mjs as its
// --eval file (bake_landing.py runs it). The eye leaves the Delaware off Penn's Landing, crosses Independence Mall and
// Market East and comes in over the PSFS to City Hall, by day, on the COMPUTER path (a phone held upright shows the rotate
// gate). The canvas alone is saved, so no HUD and no DOM label is in it; the layers with pins are off before this runs
// (bake_landing.py's first pose), so no pin either.
//
// Each frame is drawn with the page's own frame function (the callback render.mjs holds in window.__held) at a frame clock
// of exactly 1/fps a step, so the water, the clouds and the cars move at their own speed however long a frame takes to
// draw, save and send here. Before the recording the whole path is flown once, so every picture and level of detail along
// it has landed (nothing pops in on the take). The path runs `blend` seconds past its end: frames_to_mp4.swift lays those
// over the first ones, so the loop has no cut. Frames are POSTed as JPEGs to window.__flySink (bake_landing.py's sink).
(async () => {
  const O = Object.assign({ fps: 30, seconds: 25, blend: 1, quality: 0.92, rehearse: true }, window.__flyOpts || {});
  if (!window.__flySink) throw new Error('no window.__flySink: run this through bake_landing.py');
  const D = window.__dbg, cv = D.renderer.domElement;
  // the path: a cubic Bezier in the scene frame (x east, z south, y up, metres), the eye's height rising from 180 to 320 m
  const P = [[800, 180, -250], [250, 220, 20], [-450, 290, -230], [-1000, 320, -580]];
  // what the eye looks at: a point under the skyline's middle, easing to City Hall's tower. The eye looks 13 to 18 degrees
  // down all the way, so the horizon stays in the frame's top third: on a phone the landing page's words cover the lower
  // half, and a level look (the first take's) left the half above them all sky until the last seconds
  const T0 = [-1850, -450, -830], T1 = [-1603, 105, -802];
  const bez = (s) => { const u = 1 - s; return [0, 1, 2].map((k) => u * u * u * P[0][k] + 3 * u * u * s * P[1][k] + 3 * u * s * s * P[2][k] + s * s * s * P[3][k]); };
  const ease = (s) => { const a = Math.min(Math.max(s, 0), 1); return a * a * (3 - 2 * a); };
  // equal steps along the curve (a Bezier's own parameter is not), measured to s = 1.2 so the blend's frames past the end
  // keep the same speed
  const K = 4000, sMax = 1.2, len = [0];
  let prev = bez(0);
  for (let i = 1; i <= K; i++) { const p = bez(i / K * sMax); len.push(len[i - 1] + Math.hypot(p[0] - prev[0], p[1] - prev[1], p[2] - prev[2])); prev = p; }
  const sAt = (d) => { let lo = 0, hi = K; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (len[m] < d) lo = m; else hi = m; } const f = (d - len[lo]) / Math.max(1e-9, len[hi] - len[lo]); return (lo + f) / K * sMax; };
  const total = len[Math.round(K / sMax)];   // the curve's length from s = 0 to 1
  const L = Math.round(O.seconds * O.fps), N = Math.round(O.blend * O.fps), M = L + N;
  const pose = (i) => {
    const s = sAt(total * i / L), p = bez(s), e = ease(s), t = [0, 1, 2].map((k) => T0[k] + (T1[k] - T0[k]) * e);
    const dx = t[0] - p[0], dy = t[1] - p[1], dz = t[2] - p[2];
    D.goFly(p[0], p[1], p[2], Math.atan2(dx, -dz), Math.atan2(dy, Math.hypot(dx, dz)));
  };
  const task = () => new Promise((r) => { const c = new MessageChannel(); c.port1.onmessage = () => r(); c.port2.postMessage(0); });
  const t0 = performance.now();
  if (O.rehearse) for (let i = 0; i < M; i++) { pose(i); D.frameOnce(); await task(); }
  pose(0);
  for (let i = 0; i < 40; i++) { D.frameOnce(); await task(); }
  // the page's own frame function, as requestAnimationFrame handed it over (render.mjs holds every callback)
  const held = window.__held || [];
  const F = held.filter((f) => typeof f === 'function' && f.name === 'frame').pop();
  if (!F) throw new Error('no held frame callback: is this render.mjs?');
  let clock = performance.now(), bytes = 0;
  const step = 1000 / O.fps, pad = (n) => String(n).padStart(4, '0');
  for (let i = 0; i < M; i++) {
    clock += step;
    pose(i);
    held.length = 0;
    F(clock);   // a frame drawn at the frame clock; it asks for the next one, which lands in window.__held and is dropped above
    const blob = await new Promise((res) => cv.toBlob(res, 'image/jpeg', O.quality));   // in the same task as the frame
    if (!blob) throw new Error('no blob at frame ' + i);
    bytes += blob.size;
    const r = await fetch(window.__flySink + '?name=f' + pad(i) + '.jpg', { method: 'POST', body: blob });
    if (!r.ok) throw new Error('the sink refused frame ' + i);
  }
  return { frames: M, loop: L, blend: N, fps: O.fps, w: cv.width, h: cv.height, pathM: Math.round(total), mps: Math.round(total / O.seconds), mb: +(bytes / 1e6).toFixed(1), secs: Math.round((performance.now() - t0) / 1000) };
})()
