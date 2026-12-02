// The finger slop against a tap on the badge (Round 277): an --eval file for render.mjs, on the phone path.
//
//   node render.mjs --dir <folder> --page society-hill-towers.html --poses <any one pose> --out <dir> --frames 6
//     --query "dev=1&dpr=1.6&rkcheck=0&wx=clear&astc=1" --touch --w 956 --h 440 --eval pin_taps.js
//
// At 54 eyes in the core (nine spots, 24 and 14 m over the ground, six headings each) every marker pin the page shows
// takes two real taps on the canvas, pointer events as a finger makes them: one on its badge, and one 8 CSS px off the
// badge's right edge, where the slop's own answer (__dbg.PERF.pinSlop) names this pin and no other badge lies under
// either tap. The tap on the badge opens the marker's card, and the tap beside it must open the same card.
//
// total.tested is the pins a tap on the badge opened; total.took those whose near miss opened the same card;
// total.refused those whose near miss opened a building's card, a tree's, a ship's or nothing; total.other those that
// opened another marker's. refused and other must both read 0: the slop shows a pin exactly where a direct hit does
// (pickPinHit: its fade at a half or more and the gate's own images clear at its tip, never the tap's ray). Round 277's
// first cut put the tap's ray to the tip as well and read 23 of 35 taken, 11 refused and 1 other, every one a pin 220
// to 780 m off that the page drew with something on the exact line to its tip (a pin carrying aPinVis is drawn whole
// over any nearer building, Round 127, on the gate's answer, which clears a tip by the nine image pixels round it).
// poses[].cases lists each failure: the pin's rectangle, the tap, the distance and both cards.
//
// The property lookups a missed tap would send are held (no request leaves for them), and the pins' depth image is read
// synchronously while it runs (pinAsync(false)), so every answer is to the eye the tap is made from. The counts move by
// a pin or two between runs (a live aircraft's badge under a tap takes that pin out of the test); the zeros do not.
(async () => {
  const d = __dbg, out = { poses: [], notes: [] };
  if (!d || !d.PERF || !d.PERF.pinSlop) return JSON.stringify({ notes: ['no __dbg.PERF.pinSlop: a build from before Round 277, or no ?dev'] });
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  // frames with no gap over a second between them: a pin not drawn for a second rises from nothing again (pinRise)
  const steady = async (ms) => { const t0 = performance.now(); while (performance.now() - t0 < ms) { d.frameOnce(); await wait(45); } };
  const canvas = d.renderer.domElement, body = document.getElementById('vehinfoBody'), card = document.getElementById('vehinfo'), X = document.getElementById('vehinfoX');
  const W = innerWidth, H = innerHeight;
  const of = window.fetch; let held = 0;
  window.fetch = (u, o) => { if (/carto\.com/.test(String((u && u.url) || u))) { held++; return Promise.reject(new Error('held by the probe')); } return of(u, o); };
  let markerPin = null; d.scene.traverse((o) => { if (o.isInstancedMesh && o.userData.markerPin) markerPin = o; });
  if (!markerPin) { window.fetch = of; return JSON.stringify({ notes: ['no marker pins: the Historical Markers layer is off or not built yet'] }); }
  const M4 = d.camera.matrixWorld.constructor, V3 = d.camera.position.constructor, _m = new M4(), _v = new V3();
  const tipOf = (i) => { markerPin.getMatrixAt(i, _m); return _v.setFromMatrixPosition(_m).applyMatrix4(markerPin.matrixWorld).clone(); };
  const tap = (x, y) => { for (const t of ['pointerdown', 'pointerup']) canvas.dispatchEvent(new PointerEvent(t, { clientX: x, clientY: y, pointerType: 'touch', pointerId: 7, isPrimary: true, bubbles: true })); };
  const what = () => (card.hidden ? null : ((body.querySelector('.vroute') || {}).textContent || '?') + ' | ' + ((body.querySelector('.vdest') || {}).textContent || ''));
  const shut = () => { if (!card.hidden) X.click(); };
  const P0 = d.PERF.pinSlop();
  out.flags = { body: document.body.className, slop: [P0.px, P0.on], w: W, h: H, dpr: devicePixelRatio, query: location.search };
  if (!P0.on) out.notes.push('the slop is off here (a computer, or ?pinslop=0): every near miss falls through, as it should');
  d.pinAsync(false);
  d.setClock(2026, 10, 12, 780);
  const spots = [[60, 120, 24], [-200, 300, 24], [300, 400, 24], [0, -100, 24], [-300, 600, 24], [200, 700, 24], [60, 120, 14], [-200, 300, 14], [300, 400, 14]];
  const yaws = [0, 1.047, 2.094, 3.142, 4.189, 5.236];
  const tot = { tested: 0, took: 0, refused: 0, other: 0 };
  for (const [sx, sz, up] of spots) for (const yaw of yaws) {
    const gy = d.ground(sx, sz);
    d.goFly(sx, gy + up, sz, yaw, -0.08);
    await steady(yaw === 0 ? 2600 : 1600);
    const P = d.PERF.pinSlop();
    const mine = P.pins.filter((q) => q.k === 'markerPin' && q.vis >= 0.5 && q.rect[0] > 30 && q.rect[2] < W - 60 && q.rect[1] > 30 && q.rect[3] < H - 30);
    const rec = { at: [sx, +(gy + up).toFixed(1), sz, yaw], pins: P.pins.length, shown: mine.length, tested: 0, took: 0, cases: [] };
    for (const q of mine.slice(0, 18)) {
      const r = q.rect, x = r[2] + 8, y = (r[1] + r[3]) / 2, bx = (r[0] + r[2]) / 2, by = r[1] + (r[3] - r[1]) * 0.3;
      const inAny = (px, py) => P.pins.some((o) => o !== q && px >= o.rect[0] - 1 && px <= o.rect[2] + 1 && py >= o.rect[1] - 1 && py <= o.rect[3] + 1);
      if (inAny(x, y) || inAny(bx, by)) continue;   // another badge under either tap: its own direct hit, not this pin's
      const says = d.PERF.pinSlop(x, y).h;
      if (!says || says.k !== 'markerPin' || says.i !== q.i) continue;   // the slop's own answer there must be this pin
      shut(); tap(bx, by); const direct = what();
      shut(); d.frameOnce(); await wait(25);
      if (!direct || !/^PHMC/.test(direct)) continue;   // the badge itself took no tap (a clear corner of its picture, a solid in front)
      tap(x, y); const slop = what();
      shut(); d.frameOnce(); await wait(25);
      rec.tested++;
      if (slop === direct) rec.took++;
      else rec.cases.push({ i: q.i, vis: q.vis, rect: r, tapAt: [+x.toFixed(1), +y.toFixed(1)], dist: Math.round(d.camera.position.distanceTo(tipOf(q.i))), direct, slop });
    }
    tot.tested += rec.tested; tot.took += rec.took;
    for (const c of rec.cases) { if (c.slop && /^PHMC/.test(c.slop)) tot.other++; else tot.refused++; }
    out.poses.push(rec);
  }
  out.total = tot; out.heldLookups = held;
  window.fetch = of;
  d.pinAsync(true);
  return JSON.stringify(out);
})()
