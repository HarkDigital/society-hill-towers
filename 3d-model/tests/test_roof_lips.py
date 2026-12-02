"""Round 278 (Mike, Nov 30: "Plan a bunch of items that can make it look sharper and more realistic on a phone"; the
plan's Batch 1 item 7, verdict D2 a and c): the rooftop kit's parapet lips on a full-tier phone's big flat roofs, and
every unit of the kit growing in at its ring's edge, both behind ?roofkit=old.

The lips' block and the lay run under Node, cut from app.js with stubs for the page round them: the lip rule (a big
roof that is no row, 5 m up or more, its footprint and its box over 400 m2, in the lay's bigger-roof branch; since the
review its mask is not asked), the lips' own geometry (one a wall, wholly inside the footprint, its outer face 5 mm in,
clear of every wall of the ring and its holes), the store (the ring and the walls that took a lip, drawn again at the
lay to the same lips), the growing in's law and how put and putL apply it, the upload of only the instances laid, the
hatch (today's kit exactly: no lip kind, every matrix as it was and the whole buffers sent), the tier and touch gates,
the cost trial's switch and its late registration, and that the shared kit program's text does not change for the new
kind."""
from pathlib import Path
import json
import math
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / 'app.js').read_text()
NODE = shutil.which('node')


def cut(src, a, b):
    i = src.index(a)
    return src[i:src.index(b, i)]


BLOCK = cut(SRC, '  const DECK_AREAS = ', '  function updateRoofKit(now) {')
HELP = ''.join(l + '\n' for l in SRC.split('\n') if l.startswith('  function hash01(n) {') or l.startswith('  function clamp(v, a, b) {'))
HELP += cut(SRC, '  function pointInPoly(', '  function polyCentroid(') + cut(SRC, '  function flushInst(', '  // the flight and ship cards')
ABARM = cut(SRC, '  function abArm(names, by, force) {', '  const abNote = ')
BOOT_ARM = "    if (AB_ASK && AB_ASK[1]) abArm(AB_ASK[1].split(','), 'url');\n"

HARNESS = r'''
const BLOCK = %(block)s, HELP = %(help)s, ABARM = %(abarm)s, BOOT_ARM = %(boot)s;
const STRIDE = 11;
const mesh = (cap) => ({ instanceMatrix: { array: new Float32Array(cap * 16), count: cap, needsUpdate: false, updateRange: { offset: 0, count: -1 } }, count: 0, visible: true });
function signedArea2(p) { let a = 0; for (let i = 0, j = p.length - 1; i < p.length; j = i++) a += p[j][0] * p[i][1] - p[i][0] * p[j][1]; return a / 2; }
// one load of the block: o.search, o.touch, o.lite, o.real; o.ask and o.st for the cost trial's arming
function boot(o) {
  o = o || {};
  const ROOF_KIT = { buf: new Float32Array(STRIDE * 64), n: 0 };
  const touch = o.touch !== false;
  const ROOFKIT = { r: touch ? 260 : 420, cell: 160, cells: new Map(), meshes: [], at: 0, laid: 0, off: 0 };
  const camera = { position: { x: 0, y: o.y == null ? 100 : o.y, z: 0 } };
  const PERF = {}, AB_SWITCH = { null: {} }, ABTRIAL = { st: 0, by: '' };
  const ask = o.ask == null ? null : /[?&]abtrial=([\w,]*)/.exec('?abtrial=' + o.ask);
  const f = new Function('location', 'REAL', 'isTouch', 'LITE', 'ROOF_KIT_STRIDE', 'ROOF_KIT', 'ROOFKIT', 'camera', 'PERF', 'AB_SWITCH', 'ABTRIAL_ON', 'AB_ASK', 'ABTRIAL', 'roofKitOn',
    HELP + ABARM + (o.bootArm ? BOOT_ARM : '') + (o.st ? 'Object.assign(ABTRIAL, ' + JSON.stringify(o.st) + ');\n' : '') + 'const armed0 = { st: ABTRIAL.st, queue: (ABTRIAL.queue || []).slice() };\n' + BLOCK +
    '\nreturn { armed0, ROOFKIT_OLD, ROOF_LIPS, ROOF_LIP, ROOF_LIP_CAP, ROOF_LIP_AREA, ROOF_LIP_IN, KIT_GROW, LIPS, KIT_STAT, roofLipSegs, roofLipClear, roofLipTake, roofLipFind, roofLipRing, roofLipTrim, kitGrowAt, roofKitLay };');
  const S = f({ search: o.search || '' }, o.real !== false, touch, !!o.lite, STRIDE, ROOF_KIT, ROOFKIT, camera, PERF, AB_SWITCH, o.abOn !== false, ask, ABTRIAL, () => true);
  const caps = [400, 200, 300, 400, 100, 60, 30, 300];
  if (S.ROOF_LIPS) caps.push(S.ROOF_LIP_CAP);
  for (const c of caps) ROOFKIT.meshes.push(mesh(c));
  // a note as roofKitNote writes it: [cx, cz, top, ax, az, hl, hs, seed, lo, hi, row]; poly (a ring in the scene's frame),
  // the building's height h over its base (20 m unless given), its footprint's own area, its holes and far go to the lips'
  // take the way roofClutter hands them on, where the lips are on
  const note = (cx, cz, hl, hs, opt) => {
    opt = opt || {};
    const ni = ROOF_KIT.n, F = 0xffffff;
    ROOF_KIT.buf.set([cx, cz, opt.top == null ? 20 : opt.top, 1, 0, hl, hs, opt.seed == null ? ni * 7.13 + 1 : opt.seed, opt.lo == null ? F : opt.lo, opt.hi == null ? F : opt.hi, opt.row ? 1 : 0], ni * STRIDE);
    ROOF_KIT.n++;
    const k = Math.floor(cx / ROOFKIT.cell) + ':' + Math.floor(cz / ROOFKIT.cell);
    ROOFKIT.cells.set(k, Int32Array.from([...(ROOFKIT.cells.get(k) || []), ni]));
    const poly = opt.poly || [[cx - hl, cz - hs], [cx + hl, cz - hs], [cx + hl, cz + hs], [cx - hl, cz + hs]];
    if (S.ROOF_LIPS) S.roofLipTake(ni, { hl, hs }, poly, opt.h == null ? 20 : opt.h, opt.area == null ? Math.abs(signedArea2(poly)) : opt.area, opt.holes || null, !!opt.far);
    return ni;
  };
  // every laid instance of every kind: its matrix's sixteen numbers
  const laid = () => ROOFKIT.meshes.map((m) => { const o2 = []; for (let i = 0; i < m.count; i++) o2.push(Array.from(m.instanceMatrix.array.subarray(i * 16, i * 16 + 16))); return o2; });
  // what the last lay sent the GPU, a kind each: [needsUpdate, the range's offset, its count] (the flags cleared after)
  const sent = () => ROOFKIT.meshes.map((m) => { const im = m.instanceMatrix, r = [im.needsUpdate, im.updateRange.offset, im.updateRange.count]; im.needsUpdate = false; im.updateRange.count = -1; return r; });
  return { S, ROOF_KIT, ROOFKIT, camera, PERF, AB_SWITCH, ABTRIAL, note, laid, sent };
}
const out = {};
%(body)s
console.log(JSON.stringify(out));
'''


def run(tc, body):
    if not NODE:
        tc.skipTest('node is not installed')
    js = HARNESS % {'block': json.dumps(BLOCK), 'help': json.dumps(HELP), 'abarm': json.dumps(ABARM), 'boot': json.dumps(BOOT_ARM), 'body': body}
    r = subprocess.run(['node', '-e', js], capture_output=True, text=True, timeout=60)
    tc.assertEqual(r.returncode, 0, r.stderr[-1500:])
    return json.loads(r.stdout)


def grow(d, R):
    r0 = 0.85 * R
    if d <= r0:
        return 1.0
    t = min(1.0, (d - r0) / (R - r0))
    return 1 - t * t * (3 - 2 * t)


def inside(px, pz, poly):
    c = False
    for i in range(len(poly)):
        x1, z1 = poly[i]; x2, z2 = poly[(i + 1) % len(poly)]
        if (z1 > pz) != (z2 > pz) and px < (x2 - x1) * (pz - z1) / (z2 - z1) + x1:
            c = not c
    return c


def seg_dist(px, pz, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px - a[0]) * dx + (pz - a[1]) * dz) / (dx * dx + dz * dz)))
    return math.hypot(px - a[0] - t * dx, pz - a[1] - t * dz)


def lip_corners(g):
    # a lip's footprint as putL lays it: its x along (cos turn, -sin turn) times its length, its z across, 0.25 m thick
    x, z, rot, ln = g
    ux, uz = math.cos(rot), -math.sin(rot)
    px, pz = -uz, ux
    return [(x + ux * a * ln / 2 + px * b * 0.125, z + uz * a * ln / 2 + pz * b * 0.125) for a in (-1, 1) for b in (-1, 1)]


class TheFlags(unittest.TestCase):
    """read once at boot; the lips a full-tier phone's under REAL, the growing in every device's, the hatch both off"""

    def test_gates(self):
        o = run(self, '''
for (const [name, opt] of Object.entries({ phone: {}, pc: { touch: false }, lite: { lite: true }, plain: { real: false },
    old: { search: '?roofkit=old' }, oldPc: { search: '?dev=1&roofkit=old', touch: false }, older: { search: '?roofkit=older' } })) {
  const b = boot(opt);
  // the store's arrays as the load makes them (the lip kind's own mesh is the step's, pinned by its text below: the
  // harness's meshes are its own)
  out[name] = { lips: b.S.ROOF_LIPS, grow: b.S.KIT_GROW, old: b.S.ROOFKIT_OLD, store: ['ring', 'ni', 'at', 'keep'].map((k) => b.S.LIPS[k].length) };
}''')
        self.assertEqual(o['phone'], {'lips': True, 'grow': True, 'old': False, 'store': [2 * 32768, 4096, 4096, 4096]})
        for k in ('pc', 'lite', 'plain'):   # a computer bakes its own lips; a lighter phone takes no new megabytes
            self.assertEqual(o[k], {'lips': False, 'grow': True, 'old': False, 'store': [0, 0, 0, 0]}, k)
        for k in ('old', 'oldPc'):
            self.assertEqual(o[k], {'lips': False, 'grow': False, 'old': True, 'store': [0, 0, 0, 0]}, k)
        self.assertEqual(o['older'], o['phone'], 'only roofkit=old is the hatch')

    def test_read_once_and_in_place(self):
        self.assertEqual(SRC.count('[?&]roofkit='), 1)
        self.assertEqual(len(re.findall(r'\bROOFKIT_OLD\s*=', SRC)), 1)
        self.assertIn("  const ROOFKIT_OLD = /[?&]roofkit=old\\b/.test(location.search);\n", SRC)
        self.assertIn('  const ROOF_LIPS = REAL && isTouch && !LITE && !ROOFKIT_OLD, ROOF_LIP = 8, ROOF_LIP_CAP = 2500, ', SRC)
        self.assertIn('  const KIT_GROW = !ROOFKIT_OLD, KIT_GROW_IN = 0.85, ', SRC)
        # the step builds the lip kind only with the lips, last, after the coping (kind 7), inside REAL
        step = cut(SRC, "  step('Fitting out the rooftops',", '    const kitDetail = (k) => ')
        i = step.index('kinds.push({ cap: isTouch ? 3000 : 14000, parts: cope });')
        j = step.index('      if (ROOF_LIPS) kinds.push({ cap: ROOF_LIP_CAP, parts: [part(new THREE.BoxGeometry(1, 0.45, 0.25).translate(0, 0.205, 0), ROOF_LIP_HEX)] });')
        self.assertLess(i, j)
        self.assertLess(j, step.index('\n    }\n', j) + 1)
        self.assertEqual(re.sub(r'//.*', '', step).count('ROOF_LIPS'), 1)
        # the store is cut to its use once the notes are all in, after the cells and before the kinds
        st = cut(SRC, "  step('Fitting out the rooftops',", '    const kinds = [')
        self.assertLess(st.index('ROOFKIT.cells = new Map('), st.index('    roofLipTrim();'))
        self.assertEqual(SRC.count('roofLipTrim();'), 1)
        # roofClutter hands on a note only with the lips, right after taking it, before a computer's boxes
        body = cut(SRC, '  function roofClutter(', '  // ---- pitched roofs for the packed tiers')
        k = body.index('    if (ROOF_LIPS && ROOF_KIT.n > lipN) roofLipTake(ROOF_KIT.n - 1, ax, poly, h, area, holes, far);')
        self.assertLess(body.index('roofKitNote(ob, ax, base + h,'), k)
        self.assertLess(k, body.index('if (isTouch || h < 5) return;'))
        self.assertEqual(body.count('roofLipTake('), 1)


class TheLipRule(unittest.TestCase):
    def test_which_roofs_take_lips(self):
        o = run(self, '''
const b = boot(), P = b.S.LIPS, F = 0xffffff;
const ell = [[200, 0], [230, 0], [230, 12], [214, 12], [214, 28], [200, 28]];   // an L: 30 by 28 m, its box only half roof
const cases = {
  big: b.note(0, 0, 15, 10),                          // 600 m2, full, no row: the bigger-roof branch
  row: b.note(100, 0, 15, 10, { row: true }),          // a row's roof never
  lo: b.note(300, 0, 15, 10, { lo: F - 1 }),           // a mask with cells off: since the review, lipped all the same
  hi: b.note(400, 0, 15, 10, { hi: F - 4096 }),
  ell: b.note(215, 14, 15, 14, { poly: ell, lo: 0x0fff0f, hi: 0xff0fff }),
  low: b.note(500, 0, 15, 10, { h: 4.9 }),             // under 5 m up: a computer bakes no lip there, nor does a phone
  five: b.note(550, 0, 15, 10, { h: 5 }),
  thin: b.note(600, 0, 15, 10, { area: 400 }),         // a footprint of 400 m2 in a bigger box: over 400 only, as a computer's
  small: b.note(700, 0, 10, 9.95),                     // 398 m2: under the area (and no strip: hs over 9)
  strip: b.note(800, 0, 25, 8),                        // a strip of rowhouses (800 m2) never
  edge: b.note(900, 0, 10, 10),                        // 400 m2 exactly: over 400 only
  far: b.note(1000, 0, 15, 10, { far: true }),         // the far ring's and the towns' loop: no lip, as a computer's (the merge), and counted
};
const many = []; for (let i = 0; i < 25; i++) { const a = 2 * Math.PI * i / 25; many.push([1100 + 14 * Math.cos(a), 14 * Math.sin(a)]); }
cases.many = b.note(1100, 0, 14, 14, { poly: many }); // a ring of more than 24 corners: noted, but no lips (roofClutter's own limit)
out.took = Object.fromEntries(Object.entries(cases).map(([k, ni]) => { const r = b.S.roofLipFind(ni); return [k, r < 0 ? 0 : b.S.roofLipRing(r).length]; }));
out.store = { roofs: P.roofs, lips: P.lips, nv: P.nv, far: P.far, skipped: P.skipped, cut: P.cut, ni: Array.from(P.ni.subarray(0, P.roofs)) };
out.cases = cases;''')
        self.assertEqual(o['took'], {'big': 4, 'row': 0, 'lo': 4, 'hi': 4, 'ell': 6, 'low': 0, 'five': 4, 'thin': 0, 'small': 0, 'strip': 0,
                                     'edge': 0, 'far': 0, 'many': 0})
        c = o['cases']
        self.assertEqual(o['store'], {'roofs': 5, 'lips': 22, 'nv': 22, 'far': 1, 'skipped': 1, 'cut': 0,
                                      'ni': sorted(c[k] for k in ('big', 'lo', 'hi', 'ell', 'five'))})
        self.assertEqual(o['store']['ni'], sorted(o['store']['ni']), 'the lip roofs in note order, for the halving')

    def test_the_lay_takes_the_same_rule(self):
        lay = cut(SRC, '  function roofKitLay() {', '  function updateRoofKit(now) {')
        big = lay[lay.index('        } else {   // a bigger roof'):]
        self.assertIn('          if (LIP >= 0 && !row && area > ROOF_LIP_AREA) {', big)
        self.assertIn('if (lr >= 0) for (const g of roofLipRing(lr)) putL(LIP, g[0], y, g[1], g[2], g[3]);', big)
        self.assertIn('    const LIP = ROOF_LIPS && M.length > ROOF_LIP ? ROOF_LIP : -1;', lay)
        self.assertNotIn('full &&', big[big.index('Round 278'):])
        take = cut(SRC, '  function roofLipTake(', '\n  }\n')
        self.assertIn("if (B[o + 10] > 0.5 || h < 5 || !(area > ROOF_LIP_AREA) || 4 * hl * hs <= ROOF_LIP_AREA) return;", take)
        self.assertIn('if ((2 * hl > 14 && hs >= 3 && hs <= 9) || hl * hs * 4 < 220) return;', take)
        self.assertNotIn('0xffffff', take, 'the mask decides nothing (the review)')
        # the lay's own branch tests, the ones the take repeats
        self.assertIn('        if (2 * hl > 14 && hs >= 3 && hs <= 9) {   // a strip of rowhouses', lay)
        self.assertIn('        } else if (hl * hs * 4 < 220) {   // a single house', lay)
        # a computer's own lip, whose rule the take follows: 5 m up, its footprint over 400 m2, 24 corners at most
        clutter = cut(SRC, '  function roofClutter(', '  // ---- pitched roofs for the packed tiers')
        self.assertIn('    if (isTouch || h < 5) return;', clutter)
        self.assertIn("if (!far && area > 400 && poly.length <= 24) add(poly, top - 0.05, top + 0.45, darkHex, ST_COPING, [insetRing(poly, 0.35)]);", clutter)

    def test_the_store(self):
        # the ring kept from the note's centre and the walls that took a lip, drawn again at the lay to the same lips;
        # the halving finds every lip roof and nothing else; the trim cuts every array to its use
        o = run(self, '''
const b = boot(), P = b.S.LIPS, took = [], ids = [];
const rings = [
  [[0, 0], [30, 0], [30, 20], [0, 20]],
  [[100.35, -0.3], [129.7, 0.2], [130.3, 19.65], [99.8, 20.35]],
  [[200, 0], [230, 0], [230, 12], [214, 12], [214, 28], [200, 28]],
  [[9000.1, 3000.3], [9031.7, 3000.9], [9031.2, 3022.4], [9015.6, 3022.1], [9015.3, 3040.8], [8999.4, 3040.2]],
];
for (const r of rings) {
  const xs = r.map((p) => p[0]), zs = r.map((p) => p[1]), cx = (Math.min(...xs) + Math.max(...xs)) / 2, cz = (Math.min(...zs) + Math.max(...zs)) / 2;
  b.note(cx, cz, 4, 4, { top: 3 });                   // a small roof between: never a lip roof
  ids.push(b.note(cx, cz, (Math.max(...xs) - Math.min(...xs)) / 2, (Math.max(...zs) - Math.min(...zs)) / 2, { poly: r }));
  took.push(b.S.roofLipSegs(r));
}
out.again = ids.map((ni, i) => { const r = b.S.roofLipFind(ni), g = b.S.roofLipRing(r); return { r, keep: P.keep[r], keep0: took[i].keep, n: g.length, d: Math.max(...g.map((q, j) => Math.max(Math.hypot(q[0] - took[i][j][0], q[1] - took[i][j][1]), Math.abs(q[2] - took[i][j][2]), Math.abs(q[3] - took[i][j][3])))) }; });
out.miss = [0, 2, 4, 6, 99].map((ni) => b.S.roofLipFind(ni));
b.S.roofLipTrim();
out.trim = ['ring', 'ni', 'at', 'keep'].map((k) => P[k].length);
out.nv = P.nv; out.roofs = P.roofs; out.again2 = ids.map((ni) => b.S.roofLipRing(b.S.roofLipFind(ni)).length);''')
        for i, a in enumerate(o['again']):
            self.assertEqual(a['r'], i)
            self.assertEqual(a['keep'], a['keep0'])
            self.assertGreaterEqual(a['n'], 4)
            self.assertLess(a['d'], 1e-4, 'drawn again from the kept ring: within a tenth of a millimetre, even 9 km out')
        self.assertEqual(o['miss'], [-1] * 5)
        self.assertEqual(o['trim'], [2 * o['nv'], 4, 4, 4])
        self.assertEqual(o['nv'], 4 + 4 + 6 + 6)
        self.assertEqual(o['again2'], [a['n'] for a in o['again']])


class TheLipsGeometry(unittest.TestCase):
    """one lip a wall of the footprint, its centre line ROOF_LIP_IN inside, every corner inside the ring and 5 mm clear"""

    RINGS = {
        'rect_ccw': [[0, 0], [30, 0], [30, 20], [0, 20]],
        'rect_cw': [[0, 0], [0, 20], [30, 20], [30, 0]],
        'turned': [[10 * math.cos(0.3) - 0 * math.sin(0.3), 10 * math.sin(0.3)], [40 * math.cos(0.3), 40 * math.sin(0.3)],
                   [40 * math.cos(0.3) - 25 * math.sin(0.3), 40 * math.sin(0.3) + 25 * math.cos(0.3)],
                   [10 * math.cos(0.3) - 25 * math.sin(0.3), 10 * math.sin(0.3) + 25 * math.cos(0.3)]],
        'ell': [[0, 0], [30, 0], [30, 12], [14, 12], [14, 28], [0, 28]],
        'acute': [[0, 0], [40, 0], [8, 22]],
        'obtuse': [[0, 0], [30, 0], [36, 10], [30, 20], [0, 20]],
        # a rectangle only to its packer's 0.7 m grid, its corners off by up to 0.35 m (the city's footprints)
        'grid': [[0.35, -0.3], [29.7, 0.2], [30.3, 19.65], [-0.2, 20.35]],
        'straight': [[0, 0], [15, 0.6], [30, 0], [30, 20], [0, 20]],
    }

    def test_every_lip_inside_its_ring(self):
        o = run(self, 'const b = boot(); out.segs = ' + json.dumps(self.RINGS) + ';\nfor (const k in out.segs) out.segs[k] = b.S.roofLipSegs(out.segs[k]);')
        segs = o['segs']
        for name, ring in self.RINGS.items():
            got = segs[name]
            self.assertTrue(got, name)
            for g in got:
                self.assertGreaterEqual(g[3], 0.5, name)
                for (cx, cz) in lip_corners(g):
                    self.assertTrue(inside(cx, cz, ring), '%s: a corner outside the wall' % name)
                    clear = min(seg_dist(cx, cz, ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring)))
                    self.assertGreater(clear, 0.0045, '%s: a corner %.4f m from a wall' % (name, clear))
        # four walls, four lips, either winding; each 0.13 m inside its own wall and 1 cm short (5 mm a corner)
        for name in ('rect_ccw', 'rect_cw', 'turned', 'grid'):
            self.assertEqual(len(segs[name]), 4, name)
        r = sorted(segs['rect_ccw'], key=lambda g: (round(g[1], 3), round(g[0], 3)))
        self.assertEqual(sorted(round(g[3], 4) for g in r), [19.99, 19.99, 29.99, 29.99])
        for g in r:
            ring = self.RINGS['rect_ccw']
            self.assertAlmostEqual(min(seg_dist(g[0], g[1], ring[i], ring[(i + 1) % 4]) for i in range(4)), 0.13, places=6)
        cw = sorted([round(g[0], 6), round(g[1], 6), round(g[3], 6)] for g in segs['rect_cw'])
        ccw = sorted([round(g[0], 6), round(g[1], 6), round(g[3], 6)] for g in segs['rect_ccw'])
        self.assertEqual(cw, ccw, 'the winding does not move a lip')
        # an L: six walls, six lips; at the reflex corner the two run on past it into the roof and cover it between them
        self.assertEqual(len(segs['ell']), 6)
        self.assertEqual(sorted(round(g[3], 3) for g in segs['ell']), sorted([29.99, 11.99, 16 - 0.005 + 0.255, 16 - 0.005 + 0.255, 13.99, 27.99]))
        # within 5 degrees of straight (here 4.6 degrees, the wall kinked inward at 15 m) two lips just meet, untrimmed
        # there; the corner at the origin is 87.7 degrees, trimmed by the inner face's rule
        th = math.pi / 2 - math.atan2(0.6, 15)
        tr = (0.005 + 0.255 * math.cos(th)) / math.sin(th)
        st = sorted(round(g[3], 6) for g in segs['straight'])
        self.assertEqual(st[:2], [round(math.hypot(15, 0.6) - tr, 6)] * 2)

    # Round 278's review: with the mask no longer asked, footprints that are not their box come to the lips. Each of these
    # carried a lip across a wall two corners away or outside the ring before the guard (roofLipClear): an arm of roof
    # narrower than a lip, and four footprints of the shipped blobs (wide.b64's with walls under half a metre at a corner,
    # 1 cm outside; a core building's, 4 mm; city.b64's that doubles back over itself, 27 cm; outskirts.b64's, 36 cm), and a
    # courtyard 20 cm from the outer wall, under the lip's inner face
    GUARDED = {
        'arm': [[0, 0], [30, 0], [30, 20], [15.2, 20], [15.2, 25], [15.0, 25], [15.0, 20], [0, 20]],
        'wide': [[-959, 4714], [-959, 4714.6], [-903.6, 4723.8], [-903.4, 4722.2], [-882.2, 4725.8], [-887.6, 4757.6], [-883.2, 4758.2],
                 [-885, 4768.8], [-916.6, 4763.6], [-927.6, 4828.4], [-933.2, 4827.6], [-935, 4838.2], [-981.8, 4830.2], [-980, 4820],
                 [-985.2, 4819], [-969.2, 4724.8], [-964.2, 4725.6], [-962.2, 4714], [-961.8, 4714.2], [-961.6, 4713.2], [-958.8, 4713.8]],
        'core': [[-601.85, 537.12], [-599.3, 537.67], [-579.58, 541.86], [-579.03, 541.98], [-582.52, 558.35], [-577.96, 559.31],
                 [-549.84, 565.27], [-549.73, 565.3], [-556.46, 574.79], [-568.48, 572.23], [-602.69, 564.91], [-615.05, 562.27],
                 [-608.85, 535.63]],
        'city': [[-7378, 3654], [-7383.6, 3659.6], [-7381.5, 3661.7], [-7374.5, 3655.4], [-7362.6, 3667.3], [-7354.2, 3659.6],
                 [-7357.7, 3655.4], [-7352.1, 3650.5], [-7355.6, 3647], [-7340.9, 3634.4], [-7348.6, 3625.3], [-7361.2, 3636.5],
                 [-7353.5, 3644.9], [-7357, 3648.4], [-7361.2, 3644.2], [-7366.1, 3648.4], [-7370.3, 3643.5], [-7373.8, 3646.3],
                 [-7375.2, 3644.9], [-7380.8, 3649.8]],
        'towns': [[1859, 8641], [1859, 8646], [1877, 8645], [1878, 8651], [1892, 8650], [1892, 8644], [1872, 8646], [1869, 8620],
                  [1875, 8620], [1874, 8614], [1858, 8616]],
    }
    COURT = ([[0, 0], [40, 0], [40, 30], [0, 30]], [[[0.2, 10], [10, 10], [10, 20], [0.2, 20]]])

    def test_every_lip_clear_of_every_wall(self):
        o = run(self, 'const b = boot(), rings = ' + json.dumps(self.GUARDED) + ', court = ' + json.dumps(self.COURT) + ''';
out.segs = {}; out.cut = {};
for (const k in rings) { const c0 = b.S.LIPS.cut; out.segs[k] = b.S.roofLipSegs(rings[k]); out.cut[k] = b.S.LIPS.cut - c0; }
{ const c0 = b.S.LIPS.cut; out.segs.court = b.S.roofLipSegs(court[0], court[1]); out.cut.court = b.S.LIPS.cut - c0; out.open = b.S.roofLipSegs(court[0]).length; }
out.keep = Object.fromEntries(Object.entries(out.segs).map(([k, g]) => [k, g.keep]));''')
        rings = dict(self.GUARDED, court=self.COURT[0])
        for name, ring in rings.items():
            walls = [(ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring))]
            if name == 'court':
                h = self.COURT[1][0]
                walls += [(h[i], h[(i + 1) % len(h)]) for i in range(len(h))]
            got = o['segs'][name]
            self.assertTrue(got, name)
            self.assertGreater(o['cut'][name], 0, '%s: the guard left a lip out' % name)
            for g in got:
                x, z, rot, ln = g
                ux, uz = math.cos(rot), -math.sin(rot)
                px, pz = -uz, ux
                k = max(2, int(math.ceil(ln / 0.25)))
                for j in range(k + 1):
                    for v in (-0.125, 0, 0.125):
                        u = -ln / 2 + ln * j / k
                        qx, qz = x + ux * u + px * v, z + uz * u + pz * v
                        self.assertTrue(inside(qx, qz, ring), '%s: a lip outside the ring' % name)
                        if name == 'court':
                            self.assertFalse(inside(qx, qz, self.COURT[1][0]), 'a lip in the courtyard')
                        self.assertGreater(min(seg_dist(qx, qz, a, b) for a, b in walls), 0.0029, name)
            # the walls that took a lip, a bit each, one per lip
            self.assertEqual(bin(o['keep'][name]).count('1'), len(got), name)
        # the courtyard 20 cm from the west wall cuts that wall's lip; without its hole the wall takes one
        self.assertEqual(o['open'], 4)
        self.assertEqual(len(o['segs']['court']), 3)

    def test_too_many_corners_or_too_few(self):
        o = run(self, '''const b = boot(), ring = []; for (let i = 0; i < 25; i++) ring.push([20 * Math.cos(i / 4), 20 * Math.sin(i / 4)]);
out.n25 = b.S.roofLipSegs(ring).length; out.n24 = b.S.roofLipSegs(ring.slice(0, 24)).length; out.n2 = b.S.roofLipSegs([[0, 0], [5, 0]]).length;
out.tiny = b.S.roofLipSegs([[0, 0], [0.45, 0], [0.45, 0.45], [0, 0.45]]).length;
out.small = b.S.roofLipSegs([[0, 0], [0.6, 0], [0.6, 0.6], [0, 0.6]]).length;
out.sliver = b.S.roofLipSegs([[0, 0], [0.8, 0], [0.4, 0.1]]).length;''')
        self.assertEqual(o['n25'], 0)
        self.assertGreater(o['n24'], 0)
        self.assertEqual(o['n2'], 0)
        self.assertEqual(o['tiny'], 0, 'a wall under half a metre takes none')
        self.assertEqual(o['small'], 4, 'a 0.6 m wall less its two 5 mm trims is still over half a metre')
        self.assertEqual(o['sliver'], 0, 'a wall its acute corners trim under half a metre takes none')


class GrowingIn(unittest.TestCase):
    """every unit at 1 - smoothstep(0.85 R, R, d) of its size, d across the ground; a hundredth or less not laid"""

    def test_the_law(self):
        o = run(self, '''const b = boot(); out.v = [];
for (const R of [260, 420]) for (const f of [0, 0.5, 0.85, 0.86, 0.9, 0.925, 0.95, 0.99, 1, 1.2]) out.v.push([R, f, b.S.kitGrowAt(f * R, R)]);''')
        for R, f, g in o['v']:
            self.assertAlmostEqual(g, grow(f * R, R), places=12)
        by = {(R, f): g for R, f, g in o['v']}
        for R in (260, 420):
            self.assertEqual(by[(R, 0.85)], 1); self.assertEqual(by[(R, 0)], 1)
            self.assertEqual(by[(R, 1)], 0); self.assertEqual(by[(R, 1.2)], 0)
            self.assertAlmostEqual(by[(R, 0.925)], 0.5, places=12)
            seq = [by[(R, f)] for f in (0.85, 0.86, 0.9, 0.925, 0.95, 0.99, 1)]
            self.assertEqual(seq, sorted(seq, reverse=True))

    LAY = r'''
const b = boot(OPT), cx = 0, cz = 0;
// big roofs (lips on a full-tier phone) and rows (their copings) inside the ring, in its band and past it; R is 260 on a
// phone (its band 221 to 260 m) and 420 on a computer (357 to 420 m)
for (const [d, a] of [[60, 0.2], [150, 2.1], [230, 1.0], [242, 3.9], [252, 5.0], [258.5, 0.7], [300, 1.3], [380, 0.4], [405, 1.7], [418, 2.9]]) b.note(Math.cos(a) * d, Math.sin(a) * d, 15, 10);
for (const [d, a] of [[90, 0.9], [236, 2.6], [248, 4.4]]) b.note(Math.cos(a) * d, Math.sin(a) * d, 20, 5, { row: true });
b.S.roofKitLay();
out.R = b.ROOFKIT.r; out.laid = b.laid(); out.stat = Object.assign({}, b.S.KIT_STAT); out.counts = b.ROOFKIT.meshes.map((m) => m.count);
'''

    def lay(self, **opt):
        return run(self, self.LAY.replace('OPT', json.dumps(opt)))

    def test_put_and_putl_scale(self):
        o = self.lay()
        R = o['R']
        self.assertEqual(R, 260)
        n_band = 0
        for kind, inst in enumerate(o['laid']):
            for e in inst:
                d = math.hypot(e[12], e[14])
                self.assertLessEqual(d, R)
                g = grow(d, R)
                self.assertGreaterEqual(g, 0.01, 'a unit under a hundredth of its size is not laid')
                if g < 1:
                    n_band += 1
                self.assertAlmostEqual(e[5], g, places=5)
                if kind in (7, 8):   # putL: the length stays, the height and thickness take the share
                    self.assertAlmostEqual(math.hypot(e[8], e[10]), g, places=5)
                    self.assertGreater(math.hypot(e[0], e[2]), 0.5)
                else:                # put: the whole unit
                    self.assertAlmostEqual(math.hypot(e[0], e[2]), g, places=5)
                    self.assertAlmostEqual(math.hypot(e[8], e[10]), g, places=5)
        self.assertGreater(n_band, 10)
        self.assertEqual(o['stat']['grown'], n_band)
        self.assertGreater(o['stat']['skip'], 0, 'the roof at 258.5 m has units past 0.99 of the band')
        # the lips: four on each big roof whose centre is inside R, with each lip's own share
        self.assertGreater(o['counts'][8], 12)
        self.assertEqual(o['stat']['lips'], o['counts'][8])
        self.assertTrue(any(e[5] < 1 for e in o['laid'][8]))
        self.assertTrue(any(e[5] == 1 for e in o['laid'][8]))
        self.assertTrue(any(e[5] < 1 for e in o['laid'][7]), 'a row in the band takes its copings smaller')

    def test_a_relay_follows_the_eye(self):
        # the lay is drawn again every 30 m or 1.5 s (updateRoofKit): each lay scales by the eye it is laid from, and
        # its counts are that lay's own
        o = run(self, self.LAY.replace('OPT', '{}') + '''
const s1 = out.stat, l1 = out.laid;
b.camera.position.x = 30 * Math.cos(1.0); b.camera.position.z = 30 * Math.sin(1.0);   // 30 m toward the 230 m roof
b.S.roofKitLay();
out.eye = [b.camera.position.x, b.camera.position.z]; out.laid2 = b.laid(); out.stat2 = Object.assign({}, b.S.KIT_STAT);''')
        ex, ez = o['eye']
        n = 0
        for inst in o['laid2']:
            for e in inst:
                self.assertAlmostEqual(e[5], grow(math.hypot(e[12] - ex, e[14] - ez), 260), places=5); n += 1
        self.assertGreater(n, 50)
        self.assertEqual(o['stat2']['lays'], 2)
        self.assertEqual(o['stat2']['grown'], sum(1 for inst in o['laid2'] for e in inst if e[5] < 1))
        # the 230 m roof's lips were in the band from the first eye and are whole from the second
        near = lambda L, x0, z0: [e for e in L[8] if math.hypot(e[12] - 230 * math.cos(1.0), e[14] - 230 * math.sin(1.0)) < 20]
        self.assertTrue(near(o['laid'], 0, 0) and all(e[5] < 1 for e in near(o['laid'], 0, 0)))
        self.assertTrue(near(o['laid2'], ex, ez) and all(e[5] == 1 for e in near(o['laid2'], ex, ez)))

    def test_a_computer_grows_in_too(self):
        o = self.lay(touch=False)
        self.assertEqual(o['R'], 420)
        self.assertEqual(len(o['counts']), 8)
        for inst in o['laid']:
            for e in inst:
                self.assertAlmostEqual(e[5], grow(math.hypot(e[12], e[14]), 420), places=5)
        self.assertGreater(o['stat']['grown'], 0)   # the roofs at 380 to 418 m are in a computer's band
        self.assertGreater(o['stat']['skip'], 0)

    def test_only_the_laid_instances_are_sent(self):
        # the review: each kind sends the GPU only the instances the lay laid (flushInst: a range of 16 floats an instance)
        # and a kind with none laid sends nothing; ?roofkit=old sends every kind's whole buffer at every lay, as before
        o = run(self, self.LAY.replace('OPT', '{}') + 'out.sent = b.sent(); b.S.roofKitLay(); out.sent2 = b.sent(); b.camera.position.x = 5000; b.S.roofKitLay(); out.sent3 = b.sent(); out.counts3 = b.ROOFKIT.meshes.map((m) => m.count);')
        h = run(self, self.LAY.replace('OPT', json.dumps({'search': '?roofkit=old'})) + 'out.sent = b.sent();')
        for sent in (o['sent'], o['sent2']):
            for k, (flag, off, cnt) in enumerate(sent):
                n = o['counts'][k]
                self.assertEqual([flag, off, cnt], [True, 0, 16 * n] if n else [False, 0, -1], 'kind %d' % k)
        self.assertEqual(o['counts3'], [0] * 9, 'an eye with no roof in reach')
        self.assertEqual(o['sent3'], [[False, 0, -1]] * 9, 'a kind with none laid draws nothing and sends nothing')
        self.assertEqual(h['sent'], [[True, 0, -1]] * 8)
        lay = cut(SRC, '  function roofKitLay() {', '  function updateRoofKit(now) {')
        self.assertIn('for (let k = 0; k < M.length; k++) { M[k].count = cnt[k]; if (ROOFKIT_OLD) M[k].instanceMatrix.needsUpdate = true; else flushInst(M[k], -1); }', lay)

    def test_the_hatch_is_todays_kit(self):
        old, new = self.lay(search='?roofkit=old'), self.lay()
        self.assertEqual(len(old['counts']), 8, 'no lip kind')
        self.assertEqual(old['stat']['grown'], 0); self.assertEqual(old['stat']['skip'], 0); self.assertEqual(old['stat']['lips'], 0)
        for inst in old['laid']:
            for e in inst:
                self.assertEqual(e[5], 1)
        # inside 0.85 R the default lays exactly the hatch's matrices; past it the hatch lays every unit whole. That holds
        # while no kind reaches its cap: a unit left out at the ring's edge frees a slot, so where a kind's cap binds the
        # default can lay a nearer unit the hatch could not (here no cap binds)
        for k in range(8):
            a = [e for e in old['laid'][k] if math.hypot(e[12], e[14]) <= 0.85 * 260]
            b = [e for e in new['laid'][k] if math.hypot(e[12], e[14]) <= 0.85 * 260]
            self.assertEqual(a, b, 'kind %d' % k)
        self.assertGreaterEqual(sum(old['counts'][:8]), sum(new['counts'][:8]))
        self.assertTrue(all(n < c for n, c in zip(old['counts'], [400, 200, 300, 400, 100, 60, 30, 300])), 'no cap binds')

    def test_a_lighter_phone_grows_in_without_lips(self):
        o = self.lay(lite=True)
        self.assertEqual(len(o['counts']), 8)
        self.assertGreater(o['stat']['grown'], 0)
        self.assertEqual(o['stat']['lips'], 0)

    def test_the_ring_is_unchanged(self):
        # part b of the verdict (a wider ring) is not this round's: ROOFKIT.r stays as it was
        self.assertIn('  const ROOFKIT = { r: isTouch ? 260 : 420, cell: 160, ', SRC)


class TheProgram(unittest.TestCase):
    """the lip draws no detail of its own: the shared program's text is the same with it"""

    def test_shared_text_unchanged(self):
        if not NODE:
            self.skipTest('node is not installed')
        step = cut(SRC, '    const kitDetail = (k) => REAL ? [', '    // the realism pass (the review: in snow every coping')
        js = 'const REAL = true;\nlet kinds = new Array(8);\n' + step + '\nconst a = kitDetailShared(); kinds = new Array(9); const b = kitDetailShared();\nconsole.log(JSON.stringify({ same: a === b, n: a.length, k8: KIT_SHARED(8) }));'
        r = subprocess.run(['node', '-e', js], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        o = json.loads(r.stdout)
        self.assertTrue(o['same'])
        self.assertTrue(o['k8'], 'the lip shares the kit program')
        self.assertGreater(o['n'], 500)
        self.assertNotIn('k === 8', step)


class TheCostTrial(unittest.TestCase):
    def test_the_switch(self):
        o = run(self, '''
const b = boot(), sw = b.AB_SWITCH.lips, M = b.ROOFKIT.meshes;
out.live0 = sw.live(); M[8].count = 3; out.live1 = sw.live();
sw.off(); out.off = M[8].visible; sw.on(); out.on = M[8].visible;
const h = boot({ search: '?roofkit=old' }); out.hatch = h.AB_SWITCH.lips.live();
const p = boot({ touch: false }); out.pc = p.AB_SWITCH.lips.live();''')
        self.assertEqual(o, {'live0': False, 'live1': True, 'off': False, 'on': True, 'hatch': False, 'pc': False})
        line = [l for l in SRC.split('\n') if l.startswith('  AB_SWITCH.lips = {')]
        self.assertEqual(len(line), 1, 'its own statement')
        self.assertIsNone(re.search(r'\blips\s*:', cut(SRC, '  const AB_SWITCH = {', '\n  };\n')), 'registered after the registry, not in it')
        # a switch compiles and uploads nothing
        self.assertNotIn('needsUpdate', line[0]); self.assertNotIn('dispose', line[0]); self.assertNotIn('material', line[0])

    def test_a_late_registration_is_armed(self):
        # the boot's ?abtrial arm runs long before this block (abArm keeps only the names it finds), so the block arms the
        # link's whole list again once the lips are registered, and only from the address
        o = run(self, '''
const r = (opt) => { const b = boot(Object.assign({ bootArm: true }, opt)); return { before: b.S.armed0, st: b.ABTRIAL.st, by: b.ABTRIAL.by, queue: b.ABTRIAL.queue || [] }; };
out.lips = r({ ask: 'lips' });
out.both = r({ ask: 'null,lips' });
out.nolips = r({ ask: 'null' });
out.running = r({ ask: 'lips', st: { st: 2, by: 'url', queue: ['x'] } });
out.press = r({ ask: 'lips', st: { st: 1, by: 'press', queue: ['null'] } });
out.off = r({ ask: '0' });''')
        self.assertEqual(o['lips']['before'], {'st': 0, 'queue': []}, 'the boot arm alone did not see it')
        self.assertEqual([o['lips'][k] for k in ('st', 'by', 'queue')], [1, 'url', ['lips']])
        self.assertEqual(o['both']['before'], {'st': 1, 'queue': ['null']})
        self.assertEqual(o['both']['queue'], ['null', 'lips'])
        self.assertEqual(o['nolips']['queue'], ['null'])
        self.assertEqual(o['running']['st'], 2); self.assertEqual(o['running']['queue'], ['x'])
        self.assertEqual(o['press']['by'], 'press'); self.assertEqual(o['press']['queue'], ['null'])
        self.assertEqual(o['off']['st'], 0)
        # the boot's own arm is the line this test replays
        self.assertIn(BOOT_ARM, SRC)


class TheProbe(unittest.TestCase):
    def test_perf_roof_lips(self):
        o = run(self, '''
const b = boot(); b.note(0, 0, 15, 10); b.note(40, 30, 12, 12); b.S.roofKitLay();
out.state = b.PERF.roofLips(); out.near = b.PERF.roofLips(0, 0, 30);
const h = boot({ search: '?roofkit=old' }); out.hatch = h.PERF.roofLips();''')
        s = o['state']
        self.assertEqual([s['old'], s['on'], s['grow'], s['r']], [False, True, True, 260])
        self.assertEqual(s['store']['roofs'], 2); self.assertEqual(s['store']['lips'], 8)
        self.assertEqual(s['mesh']['count'], 8); self.assertEqual(s['mesh']['cap'], 2500); self.assertTrue(s['mesh']['visible'])
        self.assertEqual(s['lips'], 8); self.assertEqual(s['lays'], 1)
        self.assertEqual([r['lips'] for r in o['near']], [4])
        self.assertEqual(o['near'][0]['box'], [30, 20])
        self.assertEqual([o['hatch']['old'], o['hatch']['on'], o['hatch']['grow'], o['hatch']['mesh']], [True, False, False, None])


class NoNewWordsOnScreen(unittest.TestCase):
    def test_style(self):
        block = cut(SRC, '  // Round 278 (Mike, Nov 30: sharper and more realistic on a phone;', '  function roofKitLay() {')
        self.assertNotIn('—', block); self.assertNotIn('·', block)
        self.assertNotIn('getError', block); self.assertNotIn('readPixels', block)


if __name__ == '__main__':
    unittest.main()
