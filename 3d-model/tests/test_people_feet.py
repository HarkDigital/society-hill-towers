"""Round 278 (people2; Mike, Nov 30: "Plan a bunch of items that can make it look sharper and more realistic on a phone").

The walkers' feet and reach, the page's own people section under Node (tests/_people_node.py) on the real traffic.b64 and
people_walk.b64, with the drawn surface a test lays (surfTopY's stand-in):
  - FEET: a trail holds the top of the surface drawn under its line (peopleKnots): on a tilted ground, on bare flat
    ground and on a rolling ground with 20 cm kerbs in a checkerboard, every walker stands within its spread's cross fall
    over the surface and never more than 3 mm under it, and only beside a kerb (within the walker's lateral spread and
    the 3 cm a jump is found to) more than 2 cm over; the added points lie on the walk line itself, so the walkers'
    paths in plan are Round 227's to the millimetre; ?peoplefeet=old keeps the line's own points on furnY.
  - REACH: a phone's reach is min(220, max(80, 1.6 h)) of the eye's height h over the ground, a computer's 150 m, and
    ?peoplereach=old keeps 80 m; __dbg.PERF.peopleReach sets the factor at run time.
  - NEAREST: where the cap bites, the walkers kept are the nearest (Round 227 kept the first in the grid's order, which
    ?peoplereach=old keeps), with no allocation a call.
  - BUDGET: a trace that would carry a fill past PEOPLE.traceMs by the traces' running mean (traceAvg) waits for the
    next fill, the fill's first trace always running; ?peoplefeet=old keeps Round 227's check after the trace alone; a
    trace that made the flats grid (its fallback) keeps that time out of the mean.
  - LITE (the review): a LITE build thins to 1 cm under and 3 cm over, about 1.2 times Round 227's points a trail (its
    feet stand 2 cm over the line, test_people_draw.py).
  - READERS (the review): the surface readers themselves, no stand-in: an outer sidewalk ring read by its own triangles
    against the mesh swGeometry builds, nothing where no ring is drawn, the flats' highest lift, the core's walks, and
    the switches that keep FLATS and WALK.up empty under ?people=0, tier 2, ?peoplefeet=old and a harness with no location."""
import sys
import unittest
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _people_node as pn   # noqa: E402

FEET = r'''
const hill = (x, z) => 0.3 * (9 * Math.sin(x / 610) * Math.cos(z / 740) + 4 * Math.sin((x + z) / 233)) + 0.0015 * z;
const kerb = (x, z) => (((Math.floor(x / 37) + Math.floor(z / 41)) & 1) ? 0.2 : 0);
const edge = (x, z) => Math.min(Math.abs(x - 37 * Math.round(x / 37)), Math.abs(z - 41 * Math.round(z / 41)));
const GROUND = { slope: (x, z) => 0.012 * x - 0.008 * z + 3, flat: () => 0, kerb: (x, z) => hill(x, z) + kerb(x, z) };
const POSE = [[-1603, -802], [-2000, -330], [-1700, 2600]];
const o = {};
for (const name of Object.keys(GROUND)) {
  const g = GROUND[name], A = make({ surfY: g, furnY: g }), B = make({ surfY: g, furnY: g, search: '?people=1&peoplefeet=old' });
  A.boot(); B.boot();
  for (const X of [A, B]) { X.clock.d = 14; X.clock.minutes = 13 * 60; X.peoplePin(5000000); }
  const out = new Float32Array(600 * 8);
  let n = 0, below = 0, over = 0, nearEdge = 0, lo = Infinity, hi = -Infinity, overAll = 0;
  for (const [px, pz] of POSE) {
    const m = settle(A, out, px, g(px, pz) + 2, pz); settle(B, out.subarray(0), px, g(px, pz) + 2, pz); settle(A, out, px, g(px, pz) + 2, pz);
    const k = A.peopleFill(out, px, g(px, pz) + 2, pz);
    for (let i = 0; i < k; i++) {
      const x = out[i * 8], y = out[i * 8 + 1], z = out[i * 8 + 2], dy = y - g(x, z), near = name === 'kerb' && edge(x, z) < 0.4;
      n++; lo = Math.min(lo, dy); hi = Math.max(hi, dy);
      if (dy < -0.003) below++;
      if (dy > 0.02) { overAll++; if (!near) over++; }
      if (near) nearEdge++;
    }
  }
  // the paths in plan: every trail both pages traced holds the same line, the feet's points on it
  const byKey = new Map(); for (const T of B.PEOPLE.trails) byKey.set(T.seed + ':' + T.len.toFixed(2), T);
  let pairs = 0, offLine = 0, lost = 0, sameSlots = 0, ptsA = 0, ptsB = 0;
  for (const T of A.PEOPLE.trails) {
    const U = byKey.get(T.seed + ':' + T.len.toFixed(2)); if (!U) continue;
    pairs++; ptsA += T.xs.length; ptsB += U.xs.length;
    if (T.n === U.n && T.closed === U.closed && T.P === U.P) sameSlots++;
    for (let j = 0; j < T.xs.length; j++) {
      const s = T.cum[j]; let q = 0; while (q < U.cum.length - 2 && U.cum[q + 1] < s) q++;
      const l = U.cum[q + 1] - U.cum[q] || 1, u = (s - U.cum[q]) / l, x = U.xs[q] + (U.xs[q + 1] - U.xs[q]) * u, z = U.zs[q] + (U.zs[q + 1] - U.zs[q]) * u;
      if (Math.hypot(x - T.xs[j], z - T.zs[j]) > 0.002) offLine++;
    }
    for (let j = 0; j < U.xs.length; j++) { let f = false; for (let q = 0; q < T.xs.length && !f; q++) f = Math.abs(T.cum[q] - U.cum[j]) < 0.002 && Math.hypot(T.xs[q] - U.xs[j], T.zs[q] - U.zs[j]) < 0.002; if (!f) lost++; }
  }
  const d = A.peopleDbg();
  o[name] = { n, below, over, overAll, nearEdge, lo: +lo.toFixed(4), hi: +hi.toFixed(4), pairs, trailsA: A.PEOPLE.trails.length, trailsB: B.PEOPLE.trails.length, offLine, lost, sameSlots, ptsA, ptsB, feet: d.feet, feetOld: B.peopleDbg().feet };
}
console.log(JSON.stringify(o));
'''

REACH = r'''
const o = { law: {}, old: {}, desk: {}, tuned: {} }, out = new Float32Array(600 * 8), [px, pz] = [-1603, -802];
const T = make({ touch: true }); T.boot(); T.clock.d = 14; T.clock.minutes = 13 * 60; T.peoplePin(5000000);
const H = [2, 30, 50, 55, 59];
for (const h of H) { T.peopleFill(out, px, h, pz); o.law[h] = T.PEOPLE.lastR; }
o.dbg = T.peopleDbg().reach;
T.PERF.peopleReach(4); for (const h of [30, 50]) { T.peopleFill(out, px, h, pz); o.tuned[h] = T.PEOPLE.lastR; }
o.tuneRead = T.PERF.peopleReach(); T.PERF.peopleReach(null); o.tuneBack = [T.PEOPLE.reachK, T.PEOPLE.rMax];
const O = make({ touch: true, search: '?people=1&peoplereach=old' }); O.boot(); O.peoplePin(5000000);
for (const h of H) { O.peopleFill(out, px, h, pz); o.old[h] = O.PEOPLE.lastR; }
o.oldDbg = O.peopleDbg().reach;
const D = make({}); D.boot(); D.peoplePin(5000000);
for (const h of [2, 50]) { D.peopleFill(out, px, h, pz); o.desk[h] = D.PEOPLE.lastR; }
console.log(JSON.stringify(o));
'''

NEAR = r'''
const o = {}, [px, pz] = [-1603, -802], ey = 2;
for (const [name, search] of [['near', '?people=1'], ['old', '?people=1&peoplereach=old']]) {
  const A = make({ search }); A.boot(); A.clock.d = 14; A.clock.minutes = 13 * 60; A.peoplePin(5000000);
  const full = new Float32Array(600 * 8), cut = new Float32Array(600 * 8), CAP = 25;
  settle(A, full, px, ey, pz);
  A.PEOPLE.rk = 1; const nf = A.peopleFill(full, px, ey, pz, 150, 600);
  A.PEOPLE.rk = 1; const nc = A.peopleFill(cut, px, ey, pz, 150, CAP);
  const dist = (b, i) => Math.hypot(b[i * 8] - px, b[i * 8 + 1] - ey, b[i * 8 + 2] - pz);
  const all = []; for (let i = 0; i < nf; i++) all.push(dist(full, i)); all.sort((a, b) => a - b);
  const kept = []; for (let i = 0; i < nc; i++) kept.push(dist(cut, i)); kept.sort((a, b) => a - b);
  let nearest = true; for (let i = 0; i < nc; i++) if (Math.abs(kept[i] - all[i]) > 1e-3) nearest = false;
  let firstCome = true; for (let i = 0; i < nc; i++) for (let k = 0; k < 8; k++) if (Math.abs(cut[i * 8 + k] - full[i * 8 + k]) > 1e-6) firstCome = false;
  o[name] = { nf, nc, nearest, firstCome, rk: A.PEOPLE.rk, inside: A.PEOPLE.lastIn, farKept: +kept[nc - 1].toFixed(2), farAll: +all[nf - 1].toFixed(2) };
  if (name === 'near' && global.gc) {
    global.gc(); global.gc(); const h0 = process.memoryUsage().heapUsed;
    for (let i = 0; i < 20000; i++) { A.PEOPLE.rk = 1; A.peoplePin(5000000 + i / 30); A.peopleFill(cut, px + (i % 50) * 0.2, ey, pz, 150, CAP); }
    global.gc(); global.gc(); o.heapGrowth = process.memoryUsage().heapUsed - h0;
  }
}
console.log(JSON.stringify(o));
'''

BUDGET = r'''
const o = {}, out = new Float32Array(600 * 8), [px, pz] = [-1603, -802];
for (const [name, search] of [['feet', '?people=1'], ['old', '?people=1&peoplefeet=old']]) {
  const A = make({ search }); A.boot(); A.clock.d = 14; A.clock.minutes = 13 * 60; A.peoplePin(5000000);
  A.PEOPLE.traceMs = 1e6; A.PEOPLE.traceAvg = 1e9;   // a budget no trace's own time reaches, and a mean that says every trace would
  const t0 = A.PEOPLE.stat.traced;
  A.peopleFill(out, px, 2, pz);
  const first = A.PEOPLE.stat.traced - t0, pend = A.PEOPLE.stat.pending;
  A.peopleFill(out, px, 2, pz);
  const second = A.PEOPLE.stat.traced - t0 - first, avg0 = A.PEOPLE.traceAvg;
  A.PEOPLE.traceAvg = 0; A.PEOPLE.traceMs = 1.0;
  for (let i = 0; i < 40; i++) A.peopleFill(out, px + i * 3, 2, pz);
  o[name] = { first, second, pend, avg0, avg: A.PEOPLE.traceAvg };
}
// the review: a trace that made the flats grid (flatGrid's fallback, 11.6 ms on the Mac's phone path) keeps that time out of the
// mean; the fill's one trace here reads a surface whose first read takes 30 ms, which made the grid or did not
for (const made of [true, false]) {
  const flats = { builds: 0 }; let first = true;
  const A = make({ flats, surfY: () => { if (first) { first = false; if (made) flats.builds++; const t = performance.now(); while (performance.now() - t < 30) {} } return 0; } });
  A.boot(); A.clock.d = 14; A.clock.minutes = 13 * 60; A.peoplePin(5000000);
  A.PEOPLE.traceMs = 1e-9; A.PEOPLE.traceAvg = 0;   // one trace a fill
  A.peopleFill(out, px, 2, pz);
  o[made ? 'grid' : 'slow'] = { builds: flats.builds, avg: A.PEOPLE.traceAvg, traced: A.PEOPLE.stat.traced };
}
console.log(JSON.stringify(o));
'''


# Round 278, the review (rule 3, no bytes for the lighter tiers): a LITE build's only surface is the drawn ground's facets (and the
# core's walks), so it thins to 1 cm under and 3 cm over: its trails hold about 1.2 times Round 227's points (1.75 at the full
# build's 2 mm and 8 mm), and a sole keeps 1 cm over the ground (a LITE build's feet stand 2 cm over the line, PPL.feetUp:
# tests/test_people_draw.py)
LITE_FEET = r'''
const dem = (x, z) => 0.3 * (9 * Math.sin(x / 610) * Math.cos(z / 740) + 4 * Math.sin((x + z) / 233)) + 0.0015 * z + 0.4 * Math.sin(x / 37) * Math.cos(z / 29);
const CG = 25, facet = (x, z) => { const i = Math.floor(x / CG), j = Math.floor(z / CG), u = x / CG - i, v = z / CG - j, a = dem(i * CG, j * CG), b = dem((i + 1) * CG, j * CG), c = dem(i * CG, (j + 1) * CG), d = dem((i + 1) * CG, (j + 1) * CG); return u + v <= 1 ? a + (b - a) * u + (c - a) * v : d + (c - d) * (1 - u) + (b - d) * (1 - v); };
const o = {}, out = new Float32Array(600 * 8);
for (const [name, opt] of [['full', {}], ['lite', { lite: true, touch: true }], ['old', { lite: true, touch: true, search: '?people=1&peoplefeet=old' }]]) {
  const A = make({ surfY: facet, furnY: facet, ...opt }); A.boot(); A.clock.d = 14; A.clock.minutes = 13 * 60; A.peoplePin(5000000);
  let n = 0, lo = Infinity, hi = -Infinity, over3 = 0;
  for (const [px, pz] of [[-1603, -802], [-2000, -330], [-1700, 2600], [-6400, -1000]]) {
    let c = 0; do { A.peopleFill(out, px, facet(px, pz) + 2, pz, 150, 600); c++; } while (A.PEOPLE.stat.pending && c < 2000);   // every trail in reach traced
    const k = A.peopleFill(out, px, facet(px, pz) + 2, pz, 150, 600);
    for (let i = 0; i < k; i++) { const dy = out[i * 8 + 1] - facet(out[i * 8], out[i * 8 + 2]); n++; lo = Math.min(lo, dy); hi = Math.max(hi, dy); if (dy > 0.03) over3++; }
  }
  let pts = 0; for (const T of A.PEOPLE.trails) pts += T.xs.length;
  o[name] = { trails: A.PEOPLE.trails.length, per: pts / A.PEOPLE.trails.length, n, lo, hi, over3, tol: [A.PEOPLE.feetLo, A.PEOPLE.feetHi] };
}
console.log(JSON.stringify(o));
'''


@unittest.skipUnless(pn.have(), 'Node.js, traffic.b64 or people_walk.b64 unavailable')
class Lite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.o = pn.node(LITE_FEET)

    def test_a_lite_build_thins_harder(self):
        f, l, o = self.o['full'], self.o['lite'], self.o['old']
        print('\n  points a trail on faceted ground: %.2f full, %.2f LITE, %.2f under ?peoplefeet=old; LITE feet %.4f to %.4f over it'
              % (f['per'], l['per'], o['per'], l['lo'], l['hi']))
        self.assertEqual((f['tol'], l['tol']), ([0.002, 0.008], [0.01, 0.03]))
        self.assertEqual(l['trails'], o['trails'])
        self.assertGreater(l['n'], 200)
        self.assertLess(l['per'], 1.3 * o['per'])          # about 1.2 times Round 227's points
        self.assertLess(l['per'], 0.8 * f['per'])
        self.assertGreaterEqual(l['lo'], -0.0101)          # the line never more than 1 cm under: the drawing's 2 cm keeps a sole 1 cm over
        self.assertLess(l['hi'], 0.04)
        self.assertGreaterEqual(f['lo'], -0.003)            # the full build's 2 mm, as Feet holds it

# Round 278, the review: the surface readers themselves, the page's own text under Node (no stand-in for surfTopY): the flats
# registry (flatNote, flatGrid, flatUpAt), an outer sidewalk ring read by its own triangles (swRingFaces, sidewalkTopY) against
# the very mesh swGeometry builds from them, the core's walks (walkNote, walkLift, walkTopY), surfTopY over all of them, and the
# switches that keep every byte of it away from ?people=0, tier 2, ?peoplefeet=old and a harness with no location at all
READERS = r"""
(() => {   // its own scope: _people_node's harness, which pn.node runs first, has its own make, cut and helpers
const fs = require('fs'), path = require('path'), ROOT = process.env.PP_ROOT;
const THREE = require(path.join(ROOT, 'three.min.js'));
const src = fs.readFileSync(path.join(ROOT, 'app.js'), 'utf8');
const cut = (a, b) => { const i = src.indexOf(a); if (i < 0) throw new Error('app.js lacks ' + a); const j = src.indexOf(b, i + a.length); if (j < 0) throw new Error('app.js lacks ' + b); return src.slice(i, j); };
const line = (a) => cut(a, '\n') + '\n';
const helpers = line('  function hash01(n) {') + line('  function clamp(v, a, b) {') + cut('  function pointInPoly(x, y, pts) {', '  function polyCentroid(pts) {') + cut('  class IdxBuf {', '  // a byte colour stream on a 4-byte stride');
const flats = cut('  const PEOPLE_FEET = typeof location', "  // the road loops' read:");
const sw = cut("  // one ring's triangles as swGeometry lays them", '  function swAdd(c, g, staged) {') + cut('  const SW_TOP = {', "  step('Paving the sidewalks'");
const walks = cut('  const GRASS_KERB = ', '  let grassMesh = null');
// a drawn ground of 25 m triangles over a rolling height (the folds a sidewalk ring's long earcut triangles must follow)
const dem = (x, z) => 0.02 * x - 0.01 * z + 0.6 * Math.sin(x / 31) * Math.cos(z / 23) + 0.3 * Math.sin((x + z) / 11);
const CG = 25, facet = (x, z) => { const i = Math.floor(x / CG), j = Math.floor(z / CG), u = x / CG - i, v = z / CG - j, a = dem(i * CG, j * CG), b = dem((i + 1) * CG, j * CG), c = dem(i * CG, (j + 1) * CG), d = dem((i + 1) * CG, (j + 1) * CG); return u + v <= 1 ? a + (b - a) * u + (c - a) * v : d + (c - d) * (1 - u) + (b - d) * (1 - v); };
function make(OPT) {
  const decl = OPT.noLocation ? '' : 'const location = { search: OPT.search === undefined ? "?people=1" : OPT.search }, TIER2 = !!OPT.tier2, LITE = !!OPT.lite || TIER2;';
  const body = decl + helpers + `
const SIDEWALK_UP = 0.205, SIDEWALK_HIT = 50, PERF = {}, coreRoadGround = null, _gc4 = [0, 0, 0, 0], freeOnUpload = () => {};
const groundMeshY = OPT.ground, siteY = (x, z, kind) => kind === 'road' ? OPT.ground(x, z) + 0.12 : OPT.ground(x, z) - 0.3;   // the site's ground under the drawn mesh, its road over it
const inCore = (x, z) => x > 1000 && x < 1400 && z > 1000 && z < 1400, streetInside = () => null, sidewalkAt = () => false;
const SW = { v: null, off: null, bb: null, n: 0, cols: { 5: [200, 200, 200] }, hit0: null, hitIx: null, hx0: 0, hz0: 0, hnx: 0, hnz: 0, tris: 0, verts: 0, split: 0, built: 0 };
${flats}
${sw}
${walks}
// one ring (0.2 m units) laid as 'Paving the sidewalks' indexes it: its offset, box and a one-cell hit grid
function ring(pts) {
  const v = [pts.length, 5, Math.round(pts[0][0] * 5), Math.round(pts[0][1] * 5)];
  for (let k = 1; k < pts.length; k++) v.push(Math.round(pts[k][0] * 5) - Math.round(pts[k - 1][0] * 5), Math.round(pts[k][1] * 5) - Math.round(pts[k - 1][1] * 5));
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (const q of pts) { x0 = Math.min(x0, Math.round(q[0] * 5) * 0.2); x1 = Math.max(x1, Math.round(q[0] * 5) * 0.2); z0 = Math.min(z0, Math.round(q[1] * 5) * 0.2); z1 = Math.max(z1, Math.round(q[1] * 5) * 0.2); }
  const hnx = Math.floor((x1 - x0) / SIDEWALK_HIT) + 1, hnz = Math.floor((z1 - z0) / SIDEWALK_HIT) + 1, hit0 = new Int32Array(hnx * hnz + 1);
  for (let c = 0; c < hnx * hnz; c++) hit0[c + 1] = c + 1;
  Object.assign(SW, { v: Int16Array.from(v), off: Int32Array.from([0]), bb: Float32Array.from([x0, x1, z0, z1]), n: 1, hit0, hitIx: new Int32Array(hnx * hnz), hx0: x0, hz0: z0, hnx, hnz });
}
return { FLATS, WALK, SW, SW_TOP, FEET_ON, PEOPLE_FEET, flatNote, flatGrid, flatUpAt, sidewalkTopY, swGeometry, walkNote, walkLift, walkTopY, surfTopY, groundDrawnY, ring, PERF };`;
  return new Function('OPT', 'THREE', body)(OPT, THREE);
}
const o = {};
// the switches: who keeps a flat or a walk's lift
for (const [name, opt] of [['on', {}], ['lite', { lite: true }], ['tier2', { tier2: true }], ['people0', { search: '?people=0' }], ['hatch', { search: '?people=1&peoplefeet=old' }], ['node', { noLocation: true }]]) {
  const R = make({ ground: facet, ...opt });
  R.flatNote([[0, 0], [10, 0], [10, 10], [0, 10]], 0.05); R.walkNote([[0, 0], [20, 0]], 1.5, 0.2);
  o[name] = { feet: R.FEET_ON, flatsOn: R.FLATS.on, flats: R.FLATS.n, walkUp: R.WALK.up ? R.WALK.up.length : 0, walks: R.WALK.n };
}
// a sidewalk ring by its own triangles: an L 64 m by 46 m, 3.6 m wide, on the folded ground (its long earcut triangles split
// where they would dip under it), read every 0.37 m against the triangles of the mesh swGeometry builds, the highest that holds
// the point; off the ring and with no ring laid (a LITE build, ?real=0: the step never sets hitIx) it reads nothing
{
  const R = make({ ground: facet });
  R.ring([[-17, 12], [47, 12], [47, 15.6], [-13.4, 15.6], [-13.4, 58], [-17, 58]]);
  const g = R.swGeometry([0]), P = g.attributes.position.array, I = g.index.array;
  const meshY = (x, z) => { let y = NaN; for (let t = 0; t < I.length; t += 3) { const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3, d = (P[b + 2] - P[c + 2]) * (P[a] - P[c]) + (P[c] - P[b]) * (P[a + 2] - P[c + 2]); if (Math.abs(d) < 1e-9) continue;
    const l1 = ((P[b + 2] - P[c + 2]) * (x - P[c]) + (P[c] - P[b]) * (z - P[c + 2])) / d, l2 = ((P[c + 2] - P[a + 2]) * (x - P[c]) + (P[a] - P[c]) * (z - P[c + 2])) / d, l3 = 1 - l1 - l2;
    if (l1 < -1e-6 || l2 < -1e-6 || l3 < -1e-6) continue; const h = l1 * P[a + 1] + l2 * P[b + 1] + l3 * P[c + 1]; if (!(h <= y)) y = h; } return y; };
  let inside = 0, off = 0, offNaN = 0, err = 0, overGround = Infinity, overGroundMax = -Infinity, missed = 0;
  for (let x = -20; x <= 50; x += 0.37) for (let z = 9; z <= 61; z += 0.37) {
    const m = meshY(x, z), s = R.sidewalkTopY(x, z);
    if (Number.isNaN(m)) { off++; if (Number.isNaN(s)) offNaN++; continue; }
    if (Number.isNaN(s)) { missed++; continue; }
    inside++; err = Math.max(err, Math.abs(s - m));
    const top = R.surfTopY(x, z) - facet(x, z); overGround = Math.min(overGround, top); overGroundMax = Math.max(overGroundMax, top);
  }
  o.ring = { tris: I.length / 3, split: R.SW.split, inside, missed, off, offNaN, err, overGround, overGroundMax, kept: R.SW_TOP.tris.size, made: R.SW_TOP.made };
  // a walk with no sidewalk drawn: the ring's index let go, as a LITE build never sets it
  R.SW.hitIx = null;
  o.noRing = { sw: R.sidewalkTopY(0, 13), top: R.surfTopY(0, 13) - facet(0, 13), ground: R.groundDrawnY(0, 13) - facet(0, 13) };
}
// the flats: nested rings give the higher lift wherever both hold the point, a ring laid after the grid makes it again
{
  const R = make({ ground: facet });
  R.flatNote([[100, 100], [200, 100], [200, 200], [100, 200]], 0.055);   // a lot
  R.flatNote([[120, 120], [140, 120], [140, 140], [120, 140]], 0.09);    // a sheet laid higher inside it
  R.flatNote([[150, 150], [170, 150], [170, 170], [150, 170]], 0.03);    // one laid lower inside it
  R.flatGrid(); const b0 = R.FLATS.builds;
  o.flats = { outer: R.flatUpAt(110, 110), higher: R.flatUpAt(130, 130), lower: R.flatUpAt(160, 160), out: R.flatUpAt(90, 110), far: R.flatUpAt(5000, 5000),
    top: R.surfTopY(130, 130) - facet(130, 130), builds0: b0 };
  R.flatNote([[300, 300], [320, 300], [320, 320], [300, 320]], 0.07);
  o.flats.late = R.flatUpAt(310, 310); o.flats.builds1 = R.FLATS.builds; R.flatUpAt(311, 311); o.flats.builds2 = R.FLATS.builds;
}
// the core's walks: a walk's own lift over the higher of the drawn ground and the site's road, only where it lies and only in the core
{
  const R = make({ ground: facet }), run = [[1100, 1100], [1100, 1150], [1130, 1150]], up = R.walkLift(run, 0.14);
  R.walkNote(run, 1.5, up); R.walkNote([[1200, 1200], [1250, 1200]], 2, undefined);   // one whose lift the page does not know
  const at = (x, z) => R.walkTopY(x, z) - Math.max(facet(x, z), facet(x, z) + 0.12);
  o.walk = { up, on: at(1100, 1120), corner: at(1115, 1150.5), edge: at(1101.4, 1120), off: R.walkTopY(1101.6, 1120), unknown: R.walkTopY(1220, 1200), outCore: (() => { const Q = make({ ground: facet }); Q.walkNote([[0, 0], [50, 0]], 1.5, 0.2); return Q.walkTopY(10, 0); })(),
    top: R.surfTopY(1100, 1120) - facet(1100, 1120) };
}
console.log(JSON.stringify(o));
})();
"""


@unittest.skipUnless(pn.have(), 'Node.js, traffic.b64 or people_walk.b64 unavailable')
class Readers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.o = pn.node(READERS)

    def test_the_switches(self):
        o = self.o
        self.assertEqual(o['on'], {'feet': True, 'flatsOn': True, 'flats': 1, 'walkUp': 4096, 'walks': 1})
        self.assertEqual(o['lite'], {'feet': True, 'flatsOn': False, 'flats': 0, 'walkUp': 4096, 'walks': 1})   # a LITE build keeps no flats, the core's walks' lifts only
        for name in ('tier2', 'people0', 'hatch', 'node'):   # nothing at all: no ring noted, no lift kept
            self.assertEqual(o[name], {'feet': False, 'flatsOn': False, 'flats': 0, 'walkUp': 0, 'walks': 1}, name)

    def test_a_sidewalk_ring_reads_its_own_mesh(self):
        t = self.o['ring']
        print('\n  sidewalk ring: %d triangles (%d split), %d reads on it, worst %.2e m off the mesh; %d of %d off it read nothing'
              % (t['tris'], t['split'], t['inside'], t['err'], t['offNaN'], t['off']))
        self.assertGreater(t['split'], 0)                 # the folded ground split some of its long triangles
        self.assertGreater(t['inside'], 2000)
        self.assertEqual(t['missed'], 0)                  # every point the mesh covers reads it
        self.assertLess(t['err'], 2e-4)                   # the drawn sidewalk's own height (Float32)
        self.assertEqual(t['offNaN'], t['off'])           # nothing where no ring is drawn
        self.assertGreater(t['overGround'], 0.205 - 0.6)  # over the folded ground: SIDEWALK_UP at its points, its triangles between
        self.assertGreater(t['overGroundMax'], 0.2)
        self.assertEqual((t['kept'], t['made']), (1, 1))  # one ring, triangulated once

    def test_a_walk_with_no_sidewalk_drawn(self):
        t = self.o['noRing']
        self.assertIsNone(t['sw'])                        # NaN (JSON null): no ring index, as a LITE build or ?real=0 leaves it
        self.assertAlmostEqual(t['top'], 0, places=6)     # the drawn ground itself
        self.assertAlmostEqual(t['ground'], 0, places=6)

    def test_the_flats_take_the_highest(self):
        t = self.o['flats']
        self.assertAlmostEqual(t['outer'], 0.055, places=6)
        self.assertAlmostEqual(t['higher'], 0.09, places=6)
        self.assertAlmostEqual(t['lower'], 0.055, places=6)   # a lower sheet inside a lot: the lot's lift, the higher
        self.assertEqual((t['out'], t['far']), (0, 0))
        self.assertAlmostEqual(t['top'], 0.09, places=5)
        self.assertEqual(t['builds0'], 1)
        self.assertAlmostEqual(t['late'], 0.07, places=6)      # a ring laid after the grid: made again at the first read, once
        self.assertEqual((t['builds1'], t['builds2']), (2, 2))

    def test_the_core_walks(self):
        t = self.o['walk']
        self.assertGreaterEqual(t['up'], 0.14)
        self.assertLess(t['up'], 0.2)                     # the ribbon's lift and its jitter
        self.assertAlmostEqual(t['on'], t['up'], places=5)
        self.assertAlmostEqual(t['corner'], t['up'], places=5)
        self.assertAlmostEqual(t['edge'], t['up'], places=5)   # 1.4 m off the line of a 3 m walk: on it
        self.assertIsNone(t['off'])                       # 1.6 m off: beside it
        self.assertIsNone(t['unknown'])                   # a walk whose lift the page does not know reads nothing
        self.assertIsNone(t['outCore'])
        self.assertAlmostEqual(t['top'], t['up'] + 0.12, places=5)

@unittest.skipUnless(pn.have(), 'Node.js, traffic.b64 or people_walk.b64 unavailable')
class Budget(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.o = pn.node(BUDGET)

    def test_a_trace_waits_when_its_mean_would_pass_the_budget(self):
        t = self.o['feet']
        self.assertEqual((t['first'], t['second']), (1, 1))   # the fill's first trace runs, the rest wait
        self.assertGreater(t['pend'], 0)
        self.assertGreater(t['avg'], 0)                       # the mean is the traces' own time
        self.assertLess(t['avg'], 1.0)
        self.assertLess(t['avg0'], 1e9)

    def test_a_trace_that_made_the_grid_keeps_out_of_the_mean(self):
        g, w = self.o['grid'], self.o['slow']
        self.assertEqual((g['builds'], g['traced'], w['traced']), (1, 1, 1))
        self.assertEqual(g['avg'], 0)                         # the grid's 30 ms left out
        self.assertGreater(w['avg'], 2.5)                     # a slow trace that made nothing counts (0.1 of its 30 ms)

    def test_the_hatch_checks_after_the_trace(self):
        t = self.o['old']
        self.assertGreater(t['first'], 1)
        self.assertEqual(t['pend'], 0)
        self.assertEqual(t['avg0'], 1e9)                      # never written
        self.assertEqual(t['avg'], 0)


@unittest.skipUnless(pn.have(), 'Node.js, traffic.b64 or people_walk.b64 unavailable')
class Feet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.o = pn.node(FEET)

    def test_on_the_surface_never_under_it(self):
        for name in ('slope', 'flat', 'kerb'):
            t = self.o[name]
            print('\n  feet on %s: %d walkers, dy %.4f to %.4f, %d over 2 cm (%d beside a kerb), points %d against %d, %.3f ms a trail'
                  % (name, t['n'], t['lo'], t['hi'], t['overAll'], t['nearEdge'], t['ptsA'], t['ptsB'], t['feet']['msTrail']))
            self.assertGreater(t['n'], 200, name)
            self.assertEqual(t['below'], 0, name)       # never more than 3 mm under the surface
            self.assertEqual(t['over'], 0, name)        # and within 2 cm over it (the drawing adds 1 cm) but beside a kerb
            self.assertTrue(t['feet']['on'], name)
            self.assertFalse(t['feetOld']['on'], name)
        self.assertLess(self.o['flat']['hi'], 0.001)    # on flat bare ground, on it
        self.assertLess(self.o['slope']['hi'], 0.012)   # a 1.4% fall across the line: the spread's high side, never more
        self.assertGreater(self.o['kerb']['nearEdge'], 0)

    def test_the_paths_in_plan_are_round_227s(self):
        for name in ('slope', 'flat', 'kerb'):
            t = self.o[name]
            self.assertEqual(t['trailsA'], t['trailsB'], name)
            self.assertEqual(t['pairs'], t['trailsA'], name)
            self.assertEqual(t['sameSlots'], t['pairs'], name)   # the same slots, period and way round
            self.assertEqual(t['offLine'], 0, name)              # every point on the old line
            self.assertEqual(t['lost'], 0, name)                 # and every old point kept
        self.assertEqual(self.o['flat']['ptsA'], self.o['flat']['ptsB'])   # flat ground: nothing to add
        self.assertGreater(self.o['kerb']['ptsA'], self.o['kerb']['ptsB'])
        self.assertLess(self.o['kerb']['ptsA'], 4 * self.o['kerb']['ptsB'])   # thinned: a few points a kerb and a fold


@unittest.skipUnless(pn.have(), 'Node.js, traffic.b64 or people_walk.b64 unavailable')
class Reach(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.o = pn.node(REACH)

    def test_a_phone_reaches_by_the_eyes_height(self):
        law = self.o['law']
        for h in (2, 30, 50, 55, 59):
            self.assertAlmostEqual(law[str(h)], min(220, max(80, 1.6 * h)), places=4, msg=h)
        self.assertEqual(law['55'], 88)
        self.assertTrue(self.o['dbg']['law'])
        self.assertEqual((self.o['dbg']['k'], self.o['dbg']['max']), (1.6, 220))

    def test_the_knob(self):
        self.assertEqual(self.o['tuned'], {'30': 120, '50': 200})
        self.assertEqual(self.o['tuneRead']['k'], 4)
        self.assertEqual(self.o['tuneBack'], [1.6, 220])

    def test_the_hatch_and_a_computer(self):
        self.assertEqual(set(self.o['old'].values()), {80})
        self.assertFalse(self.o['oldDbg']['law'])
        self.assertFalse(self.o['oldDbg']['nearest'])
        self.assertEqual(set(self.o['desk'].values()), {150})


@unittest.skipUnless(pn.have(), 'Node.js, traffic.b64 or people_walk.b64 unavailable')
class Nearest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.o = pn.node(NEAR, gc=True)

    def test_the_nearest_win_where_the_cap_bites(self):
        t = self.o['near']
        self.assertGreater(t['nf'], 100)
        self.assertEqual(t['nc'], 25)
        self.assertTrue(t['nearest'])
        self.assertLess(t['farKept'], t['farAll'])
        self.assertLess(t['rk'], 1)                     # and the circle still draws in
        self.assertEqual(t['inside'], t['nf'])

    def test_the_hatch_keeps_the_first_come(self):
        t = self.o['old']
        self.assertEqual(t['nc'], 25)
        self.assertTrue(t['firstCome'])
        self.assertFalse(t['nearest'])

    def test_no_allocation_a_call(self):
        self.assertLess(self.o['heapGrowth'], 300_000, self.o['heapGrowth'])


if __name__ == '__main__':
    unittest.main()
