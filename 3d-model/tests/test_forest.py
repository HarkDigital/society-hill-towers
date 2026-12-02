"""Round 278 (forest, the Dec 2 phone plan's Batch 1 item 6): every street tree planted on a full-tier phone, and its price.

Since Round 87 a touch device skipped every odd inventory index outside the core, so a phone drew half the street trees a
computer draws. The skip now stands only for a phone at a lighter tier (LITE) or under ?forest=half (FOREST_HALF, read once).
The cost trial's switch `forest` (ABTRIAL) draws the old half on a full-tier phone: the trees the old skip would have dropped
are marked by kept index (FOREST.half) and laid last in every tree mesh (halfLast, a stable partition before any instance is
written), and the switch sets each mesh's drawn count between the two (forestCut). Checked here:

- the flag reads as specified, once; the skip line is gated on it and nothing else of the inventory loop moved;
- the inventory loop under Node (cut from app.js, its filters stubbed): a computer and a full-tier phone keep the same trees
  in the same order, so the same numbering; a lighter tier's phone and the hatch keep exactly what the old line kept; the
  marks are the full phone's trees less the old half's, at their kept indices, and nothing is marked or allocated elsewhere;
- the cards' lay under Node with the real three: every mesh's matrices and aLS follow its partitioned list instance for
  instance, the list is a stable partition, each mesh's two counts are right, forestCut(true) then (false) sets and restores
  every count and the tap's mask; a computer (no marks) lays every list in its own order and registers nothing;
- the trial: the address arms `forest` though its line runs after the address's own arm, a whole trial flips every count by
  its windows and puts it back, and a forest out of view (or none) is skipped as name.v;
- the wiring: the tap passes over the trees B leaves undrawn, the lowpoly crowns take the partition, and nothing here makes a
  GL call, compiles or uploads;
- the review's saving: the cards' matrices and aLS let their arrays go at upload (dropUploadedArray, after every instance is
  written and the sphere fitted), and the switch and live() need neither.
"""
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

try:
    from .test_abtrial import sim, AB_START, FIELD   # python3 -m unittest tests.test_forest
except ImportError:
    from test_abtrial import sim, AB_START, FIELD    # python3 -m unittest discover -s tests

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / 'app.js').read_text()
THREE = json.dumps(str(ROOT / 'three.min.js'))


def cut(start, end, src=SRC):
    a = src.index(start)
    return src[a:src.index(end, a)]


def node(tc, script):
    if not shutil.which('node'):
        tc.skipTest('Node.js unavailable')
    r = subprocess.run(['node', '-e', script], capture_output=True, text=True, timeout=120)
    tc.assertEqual(r.returncode, 0, r.stderr)
    return json.loads(r.stdout)


FLAG_LINE = "  const FOREST_HALF = isTouch && (LITE || /[?&]forest=half\\b/.test(location.search));"
TOP = cut('  const FOREST_HALF = ', "  step('Planting the street trees', () => {")
STEP = cut("  step('Planting the street trees',", '  function plantProceduralTrees() {')
LOOP = cut('    let pushedT = 0, droppedT = 0;', '    const nInv = n;', STEP)
PART = cut('    const halfLast = ', '    // ---- the trees as cards (TREE_ART)', STEP)
LAY = cut('      const lay = (idx, shadows) => {', '      const core = [], wide = [], outer = [];', STEP)
FOREST_FNS = cut('  const FOREST = {', '  AB_SWITCH.forest = ', TOP)
HASH = cut('  function hash01(n) {', '\n') + '\n'
DROP = cut('  function dropUploadedArray() {', '\n') + '\n'
SKIP_NEW = '      if (!core && FOREST_HALF && (i & 1)) continue;'
SKIP_OLD = '      if (!core && isTouch && (i & 1)) continue;          // touch keeps half the forest'


class Flag(unittest.TestCase):
    def test_read_once_as_specified(self):
        self.assertEqual(SRC.count(FLAG_LINE), 1)
        self.assertEqual(SRC.count('[?&]forest='), 1, 'the hatch is read in one place, once')
        out = {}
        for touch in (True, False):
            for lite in (True, False):
                for q in ('', '?forest=half', '?dev=1&forest=half', '?forest=half&dev=1', '?forest=halfx', '?xforest=half', '?forest=all'):
                    js = 'const isTouch=%s, LITE=%s, location={search:%s};\n%s\nconsole.log(JSON.stringify(FOREST_HALF))' % (
                        'true' if touch else 'false', 'true' if lite else 'false', json.dumps(q), FLAG_LINE)
                    r = subprocess.run(['node', '-e', js], capture_output=True, text=True, timeout=20) if shutil.which('node') else None
                    if r is None:
                        self.skipTest('Node.js unavailable')
                    self.assertEqual(r.returncode, 0, r.stderr)
                    out[(touch, lite, q)] = json.loads(r.stdout)
        for (touch, lite, q), v in out.items():
            want = touch and (lite or q in ('?forest=half', '?dev=1&forest=half', '?forest=half&dev=1'))
            self.assertEqual(v, want, (touch, lite, q))

    def test_the_skip_is_gated_and_nothing_else_moved(self):
        self.assertIn(SKIP_NEW, LOOP)
        self.assertNotIn('isTouch && (i & 1)', SRC, 'the old ungated skip is gone')
        self.assertLess(LOOP.index('if (outer && TIER2) continue;'), LOOP.index(SKIP_NEW), 'the tier-2 line stands, above it')
        self.assertEqual(LOOP.count('continue;'), 9, 'no new reason to skip a surveyed tree')
        keep = cut('    const keepTree = (x, z, dbh, ni, core, outer) => {', '    const nearKept = ', STEP)
        for word in ('HALF', 'FOREST', 'isTouch'):
            self.assertNotIn(word, keep, 'keepTree is untouched (CLAUDE.md: never leave a tree out of it for a new reason)')
        self.assertIn('const HALF = isTouch && !FOREST_HALF ? new Uint8Array(X.length) : null;', LOOP, 'marks only on a full-tier phone')


# the inventory loop under Node: trees on a grid, the core x >= 0, the wide box x > -1000; deterministic filters stand in for
# water, buildings, roads and the street push; keepTree records the inventory index (passed as the species slot) and drops some
LOOP_HARNESS = r'''
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
function run(isTouch, TIER2, FOREST_HALF, body) {
  const nAll = 3000, TQ = 1, v = new Int16Array(nAll * 4);
  for (let i = 0; i < nAll; i++) { v[i * 4] = -2500 + (i % 100) * 30; v[i * 4 + 1] = Math.floor(i / 100) * 30; v[i * 4 + 2] = 5 + (i % 40); v[i * 4 + 3] = i; }
  const h = (x, z, k) => (((x * 73856093) ^ (z * 19349663) ^ k) >>> 0) % 13;
  const inCore = (x, z) => x >= 0, inWide = (x, z) => x > -1000;
  const inWater = (x, z) => (h(x, z, 1) === 0 ? 0 : -5);
  const insideBuilding = (x, z) => h(x, z, 2) === 0, nearBuildingEdge = (x, z) => h(x, z, 3) === 0, nearRoad = (x, z) => h(x, z, 4) === 0, bermHit = (x, z) => false;
  const STREET_PUSH = true, septaSnapRoad = () => false;
  const streetPush = (x, z) => { const k = h(x, z, 5); return k === 0 ? false : k === 1 ? [x + 0.5, z] : null; };
  const X = new Float32Array(nAll + 512), FOREST = { half: null, nHalf: 0 }, KEPT = [];
  let n = 0;
  const keepTree = (x, z, dbh, ni, core, outer) => { if (ni % 9 === 4) return; KEPT.push(ni); n++; };
  eval(body);
  return { kept: KEPT, half: FOREST.half ? Array.from(FOREST.half.subarray(0, n)) : null, nHalf: FOREST.nHalf, n };
}
'''


class Loop(unittest.TestCase):
    def test_who_plants_what(self):
        old = LOOP.replace(SKIP_NEW, SKIP_OLD.split('          //')[0])
        self.assertNotEqual(old, LOOP)
        o = node(self, LOOP_HARNESS + 'const L = %s, O = %s;\n' % (json.dumps(LOOP), json.dumps(old)) + r'''
const out = {
  computer: run(false, false, false, L), phone: run(true, false, false, L), lighter: run(true, false, true, L), hatch: run(true, false, true, L),
  tier2: run(true, true, true, L),
  oldComputer: run(false, false, false, O), oldPhone: run(true, false, false, O), oldTier2: run(true, true, false, O),
};
console.log(JSON.stringify(out));
''')
        comp, phone, lighter, tier2 = o['computer'], o['phone'], o['lighter'], o['tier2']
        self.assertEqual(comp['kept'], o['oldComputer']['kept'], 'a computer plants as it did')
        self.assertEqual(phone['kept'], comp['kept'], 'a full-tier phone plants the computer\'s trees in its order: the same numbering')
        self.assertEqual(lighter['kept'], o['oldPhone']['kept'], 'a lighter tier\'s phone plants exactly the old half')
        self.assertEqual(o['hatch']['kept'], o['oldPhone']['kept'], 'and so does ?forest=half')
        self.assertEqual(tier2['kept'], o['oldTier2']['kept'], 'and tier 2, past the wide box nothing')
        self.assertGreater(len(comp['kept']), len(lighter['kept']) * 1.3)
        for k in ('computer', 'lighter', 'hatch', 'tier2'):
            self.assertIsNone(o[k]['half'], k + ': nothing marked, nothing allocated')
            self.assertEqual(o[k]['nHalf'], 0)
        # the marks: by kept index, exactly the full phone's trees that the old half lacks, every one odd and outside the core
        marked = [ni for ni, m in zip(phone['kept'], phone['half']) if m]
        unmarked = [ni for ni, m in zip(phone['kept'], phone['half']) if not m]
        self.assertEqual(unmarked, o['oldPhone']['kept'], 'the unmarked trees, in kept order, are the old half to the tree')
        self.assertEqual(sorted(marked), sorted(set(phone['kept']) - set(o['oldPhone']['kept'])))
        self.assertEqual(phone['nHalf'], len(marked))
        self.assertTrue(all(ni & 1 for ni in marked))
        self.assertTrue(all(-2500 + (ni % 100) * 30 < 0 for ni in marked), 'outside the core (x < 0 here)')


LAY_HARNESS = r'''
const THREE = require(THREE_PATH);
const V3 = THREE.Vector3, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
HASH
DROP
let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const n = 2400, X = new Float32Array(n), Z = new Float32Array(n), GY = new Float32Array(n), CY = new Float32Array(n), CR = new Float32Array(n);
const DBH = new Uint8Array(n), NI = new Int16Array(n), LOOK = new Uint8Array(n), CORE = new Uint8Array(n);
for (let i = 0; i < n; i++) { X[i] = rnd() * 4000 - 2000; Z[i] = rnd() * 4000 - 2000; GY[i] = rnd() * 10; CR[i] = 1.3 + rnd() * 5; CY[i] = GY[i] + 3 + rnd() * 6; DBH[i] = 1 + Math.floor(rnd() * 40); NI[i] = Math.floor(rnd() * 20) - 1; LOOK[i] = Math.floor(rnd() * 8); CORE[i] = i < 300 ? 1 : 0; }
const TREE_NAMES = { g: Array.from({ length: 20 }, (_, k) => k % 5) }, TREE_STYLE = Array.from({ length: 5 }, (_, k) => [0, 0, 0, 1 + k * 0.1, 1.2 - k * 0.05, 1, 0]);
const pl = 3;
const cardG = new THREE.PlaneGeometry(1, 1); cardG.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.9, 0), 1.4);
const mat = new THREE.MeshBasicMaterial(), dmat = new THREE.MeshDepthMaterial();
const m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), v1 = new V3(), v2 = new V3();
const groupCity = new THREE.Group(), treeMeshes = [], TREEART = { meshes: [], n: 0 };
let treeInv = { cut: null }, pickedTree = null;
const camera = new THREE.PerspectiveCamera(60, 2, 1, 30000); camera.position.set(0, 3000, 0); camera.lookAt(0, 0, 0); camera.updateMatrixWorld();
FOREST_FNS
function lists(HALF) {   // the step's lists: the core's (no marks), then chunks in a scrambled order, one all marked, one empty
  const ls = [[], [], [], [], [], [], []];
  for (let i = 0; i < n; i++) ls[CORE[i] ? 0 : 1 + ((i * 7) % 5)].push(i);
  for (let c = 1; c < 6; c++) ls[c].sort((a, b) => ((a * 2654435761) >>> 0) % 1000 - ((b * 2654435761) >>> 0) % 1000 || a - b);
  if (HALF) { ls[5] = ls[5].filter((i) => HALF[i]); }
  return ls;
}
function plant(HALF) {
  FOREST.meshes.length = 0; FOREST.half = HALF; treeMeshes.length = 0; TREEART.meshes.length = 0; TREEART.n = 0;
  PART
  LAY
  const ls = lists(HALF), before = ls.map((l) => l.slice());
  for (const l of ls) lay(l, false);
  const meshes = TREEART.meshes, built = ls.filter((l) => l.length);
  const res = { meshes: meshes.length, registered: FOREST.meshes.length, bad: [], counts: [] };
  meshes.forEach((m, j) => {
    const L = built[j], B = before.filter((l) => l.length)[j], e = m.instanceMatrix.array, a = m.geometry.attributes.aLS.array;
    if (m.count !== L.length || m.instanceMatrix.count !== L.length) res.bad.push(['count', j]);
    for (let k = 0; k < L.length; k++) {
      const i = L[k];
      if (Math.abs(e[k * 16 + 12] - X[i]) > 1e-3 || Math.abs(e[k * 16 + 13] - GY[i]) > 1e-3 || Math.abs(e[k * 16 + 14] - Z[i]) > 1e-3) res.bad.push(['place', j, k]);
      if (a[k * 2] !== LOOK[i] || Math.abs(a[k * 2 + 1] - Math.fround(hash01(i * 3.17 + 0.41))) > 1e-6) res.bad.push(['aLS', j, k]);
    }
    const keepWant = HALF ? B.filter((i) => !HALF[i]) : B, tailWant = HALF ? B.filter((i) => HALF[i]) : [];
    if (JSON.stringify(L) !== JSON.stringify(keepWant.concat(tailWant))) res.bad.push(['order', j]);
    const f = m.userData.forest;
    if (tailWant.length ? !(f && f[0] === keepWant.length && f[1] === L.length && FOREST.meshes.includes(m)) : (f || FOREST.meshes.includes(m))) res.bad.push(['note', j, f]);
    res.counts.push([keepWant.length, L.length]);
  });
  const now = () => meshes.map((m) => m.count);
  res.full = now();
  forestCut(true); res.B = now(); res.cutB = treeInv.cut === HALF && FOREST.cut;
  forestCut(false); res.A = now(); res.cutA = treeInv.cut === null && !FOREST.cut;
  forestCut(true); forestCut(true); res.BB = now(); forestCut(false); res.AA = now();
  res.live = forestLive();
  // the upload (the review): three calls each attribute's onUpload once the GPU holds it; the cards' matrices and aLS let
  // their arrays go, and the switch, which sets counts alone, still flips every count both ways and back
  for (const m of meshes) { m.instanceMatrix.onUploadCallback(); m.geometry.attributes.aLS.onUploadCallback(); }
  res.dropped = meshes.length > 0 && meshes.every((m) => m.instanceMatrix.array === null && m.geometry.attributes.aLS.array === null);
  forestCut(true); res.Bup = now(); forestCut(false); res.Aup = now(); res.liveUp = forestLive();
  return res;
}
const HALF = new Uint8Array(n); for (let i = 300; i < n; i++) HALF[i] = rnd() < 0.5 ? 1 : 0;
const phone = plant(HALF), computer = plant(null);
console.log(JSON.stringify({ phone, computer }));
'''


class Partition(unittest.TestCase):
    def test_the_cards_keep_every_stream_in_step_and_the_switch_restores_every_count(self):
        script = (LAY_HARNESS.replace('THREE_PATH', THREE).replace('HASH', HASH).replace('DROP', DROP).replace('FOREST_FNS', FOREST_FNS)
                  .replace('  PART\n', PART).replace('  LAY\n', LAY))
        o = node(self, script)
        p, c = o['phone'], o['computer']
        self.assertEqual(p['bad'], [], 'matrices, aLS and the list follow one another instance for instance; the two counts are noted')
        self.assertEqual(p['meshes'], 6, 'six lists with trees (one is empty)')
        self.assertEqual(p['registered'], 5, 'every mesh but the core\'s holds marked trees (one holds nothing else)')
        keep = [k for k, _ in p['counts']]
        full = [a for _, a in p['counts']]
        self.assertEqual(p['full'], full)
        self.assertEqual(p['B'], keep, 'B: each mesh draws its old half, the core\'s whole')
        self.assertIn(0, keep, 'a mesh of marked trees alone draws nothing in B')
        self.assertTrue(p['cutB'], 'and the tap passes over the marked')
        self.assertEqual(p['A'], full, 'A: every count back')
        self.assertTrue(p['cutA'])
        self.assertEqual((p['BB'], p['AA']), (keep, full), 'twice is once')
        self.assertTrue(p['live'], 'in view from above')
        # once uploaded (the review): the arrays are gone on every mesh, and the switch still flips every count and back
        self.assertTrue(p['dropped'], 'every card mesh lets its matrices and aLS go at upload')
        self.assertEqual((p['Bup'], p['Aup']), (keep, full), 'the switch needs no array')
        self.assertTrue(p['liveUp'], 'nor does live(): the sphere was fitted before the upload')
        # a computer: no marks, so every list keeps its own order and nothing is registered or switched
        self.assertEqual(c['bad'], [])
        self.assertEqual(c['registered'], 0)
        self.assertEqual(c['B'], c['full'])
        self.assertFalse(c['live'], 'nothing to switch')
        self.assertTrue(c['dropped'], 'a computer\'s cards let theirs go too: a saving reaches every device')


# the trial machine of tests/test_abtrial.py with this round's block after it, as the page runs them: the AB block first
# (where ?abtrial is armed), the forest's block thousands of lines later
TRIAL_PRE = r'''
let treeInv = null, pickedTree = null;
THREE.Frustum = class { setFromProjectionMatrix() { return this; } intersectsObject(o) { return !!o.inView; } };
THREE.Matrix4 = class { multiplyMatrices() { return this; } };
camera.projectionMatrix = {}; camera.matrixWorldInverse = {};
'''
TRIAL_MESHES = r'''
const TM = [[40, 100, true], [10, 30, true], [0, 25, false], [7, 9, false]].map(([k, a, v]) => ({ count: a, parent: {}, visible: true, inView: v, userData: { forest: [k, a] } }));
if (!@@NONE@@) { FOREST.meshes.push(...TM); FOREST.half = new Uint8Array(4); treeInv = { n: 4, cut: null }; }
'''


class Trial(unittest.TestCase):
    def run_trial(self, search, none=False, view=True, extra='', ms=60000):
        body = (TRIAL_PRE + TOP + TRIAL_MESHES.replace('@@NONE@@', 'true' if none else 'false') +
                ('' if view else 'for (const m of TM) m.inView = false;\n') + extra + r'''
out.armed = { st: ABTRIAL.st, by: ABTRIAL.by, queue: ABTRIAL.queue.slice() };
enter();
const bad = []; let bN = 0, aN = 0;
run(@@MS@@, () => {
  if (ABTRIAL.run && ABTRIAL.name === 'forest') {
    const w = ABTRIAL.B ? 0 : 1;
    for (const m of TM) if (m.count !== m.userData.forest[w]) bad.push([ABTRIAL.w, ABTRIAL.B, m.count]);
    if (ABTRIAL.B) bN++; else aN++;
    if (treeInv && (treeInv.cut !== (ABTRIAL.B ? FOREST.half : null))) bad.push(['cut', ABTRIAL.w]);
  } else if (!ABTRIAL.run) for (const m of TM) if (m.count !== m.userData.forest[1]) bad.push(['idle', m.count]);
});
out.ab = PERF.abtrial().ab; out.bad = bad.slice(0, 5); out.nbad = bad.length; out.bN = bN; out.aN = aN; out.counts = TM.map((m) => m.count);
out.cut = FOREST.cut; out.tcut = treeInv ? treeInv.cut : 'none'; out.switches = PERF.abtrial().switches;
''').replace('@@MS@@', str(ms))
        return sim(self, body, search=search)

    def test_the_address_arms_it_and_a_trial_flips_every_count_and_puts_it_back(self):
        o = self.run_trial('?abtrial=forest')
        self.assertEqual(o['armed'], {'st': 1, 'by': 'url', 'queue': ['forest']}, 'armed again once the name is a switch')
        self.assertRegex(o['ab'], '^forest' + FIELD[len('[a-z0-9]+'):] + '$')
        self.assertEqual(o['nbad'], 0, o['bad'])
        self.assertEqual(o['bN'], 4 * 44, 'four B windows of 44 frames')
        self.assertEqual(o['counts'], [100, 30, 25, 9], 'every count back at the end')
        self.assertEqual((o['cut'], o['tcut']), (False, None))
        self.assertIn('forest', o['switches'])

    def test_its_place_in_a_queue(self):
        o = self.run_trial('?abtrial=null,forest,bsh&wx=clear', ms=200000)
        self.assertEqual(o['armed']['queue'], ['null', 'forest', 'bsh'])
        self.assertEqual([e.split('.')[0] for e in o['ab'].split('_')], ['null', 'forest', 'bsh'])
        self.assertEqual(o['nbad'], 0, o['bad'])
        o = self.run_trial('?abtrial=bsh')
        self.assertEqual(o['armed']['queue'], ['bsh'], 'a queue that does not name it is left alone')
        self.assertEqual(o['bN'], 0)
        o = self.run_trial('?abtrial=0&forest=x')
        self.assertEqual((o['armed']['st'], o['ab']), (0, ''), '?abtrial=0 takes it away with the rest')

    def test_nothing_in_view_or_nothing_marked_is_skipped(self):
        self.assertEqual(self.run_trial('?abtrial=forest', view=False)['ab'], 'forest.v')
        o = self.run_trial('?abtrial=forest', none=True)
        self.assertEqual(o['ab'], 'forest.v', 'a computer, a lighter tier or the hatch: nothing to switch')
        self.assertEqual(o['tcut'], 'none')

    def test_a_touch_puts_it_back(self):
        o = self.run_trial('?abtrial=forest', extra=r'''
let fired = 0;
const run0 = run;
run = (ms, each) => run0(ms, (t) => { if (each) each(t); if (!fired && ABTRIAL.run && ABTRIAL.B && ABTRIAL.f === 10) { fired = 1; fire(winL, 'pointerdown'); out.afterTouch = TM.map((m) => m.count); } });
''')
        self.assertEqual(o['afterTouch'], [100, 30, 25, 9], 'the touch\'s own handler meets every tree drawn')
        self.assertRegex(o['ab'], r'^forest\.xt\.\d+$')


class Wiring(unittest.TestCase):
    def test_the_switch_is_registered_beside_its_code(self):
        reg = '  AB_SWITCH.forest = { live: forestLive, off() { forestCut(true); }, on() { forestCut(false); } };'
        self.assertEqual(SRC.count(reg), 1)
        self.assertLess(SRC.index(AB_START), SRC.index(reg), 'after the machine, which arms the address first')
        self.assertLess(SRC.index(reg), SRC.index("  step('Planting the street trees',"))
        rearm = "  if (AB_ASK && AB_ASK[1] && AB_ASK[1].split(',').includes('forest')) abArm(AB_ASK[1].split(','), 'url');"
        self.assertEqual(SRC.count(rearm), 1)
        self.assertLess(SRC.index(reg), SRC.index(rearm))
        # the machine itself is as it was: the one line in it that names forest is the long press's queue (the lead's, at the merge)
        machine = cut(AB_START, '  // the installed app (PWA) opens its window').split('\n')
        self.assertEqual([ln.split('   //')[0] for ln in machine if 'forest' in ln],
                         ["  const ABTRIAL_QUEUE = ['null', 'forest', 'lips', 'aniso', 'pinmove', 'bsh', 'people', 'traffic'];"])

    def test_compiles_nothing_and_uploads_nothing(self):
        code = '\n'.join(ln.split('   //')[0] for ln in (TOP + PART).split('\n') if not ln.lstrip().startswith('//'))
        for bad in ('gl.', 'getContext', 'readPixels', 'fenceSync', 'getError', 'finish(', 'renderer.', 'onBeforeCompile', 'customProgramCacheKey', 'ShaderMaterial', 'needsUpdate', 'location.search.', 'setMatrixAt'):
            self.assertNotIn(bad, code)
        self.assertEqual(code.count('location.search'), 1)
        sw = cut('  function forestCut(cut) {', '  function forestLive() {')
        self.assertEqual(re.findall(r'(\w+(?:\.\w+)*) =(?!=)', sw), ['FOREST.cut', 'im.count', 'treeInv.cut'], 'the switch writes counts and the tap\'s mask, nothing else')

    def test_every_mesh_built_from_the_lists_is_partitioned_before_it_is_posed(self):
        self.assertLess(LAY.index('if (HALF) halfLast(idx);'), LAY.index('setMatrixAt('))
        self.assertLess(LAY.index('setMatrixAt('), LAY.index('if (HALF) forestNote(im, idx);'))
        low = STEP[STEP.index('    } else {\n      // Round 278: the crowns'):]
        part = 'if (HALF) for (const L of [buckets.cones, buckets.vases, buckets.pyrs].concat(buckets.wide, buckets.tWide, buckets.outer)) halfLast(L);'
        self.assertIn(part, low)
        self.assertLess(low.index(part), low.index('setMatrixAt('))
        paint = cut('      const paint = (mesh, idx, canopy, full) => {', '      // core: trunks', STEP)
        self.assertIn('if (HALF) forestNote(mesh, idx);', paint)
        self.assertIn('if (HALF) forestNote(cones, ki);', low)
        # the core's own lists (trunks, crowns, their lumps) hold no marked tree: a mark is never in the core
        self.assertIn('if (HALF && n > n0 && !core && (i & 1)) { HALF[n0] = 1; nHalf++; }', LOOP)
        self.assertEqual(STEP.count('new THREE.InstancedMesh('), 2, 'no new mesh')

    def test_the_cards_let_their_arrays_go_at_upload_and_nothing_reads_them_after(self):
        # Round 278 (the forest's review): 72 bytes a tree of typed arrays stood for the page's life (7.5 MB with every
        # tree planted on a full-tier phone); the cards are posed once, so the arrays go once the GPU holds them
        drop = '        im.instanceMatrix.onUpload(dropUploadedArray); g2.attributes.aLS.onUpload(dropUploadedArray);'
        self.assertEqual(LAY.count(drop), 1)
        self.assertLess(LAY.rindex('setMatrixAt('), LAY.index(drop), 'after every instance is written')
        self.assertLess(LAY.index("g2.setAttribute('aLS'"), LAY.index(drop))
        self.assertEqual(SRC.count('  function dropUploadedArray() { this.array = null; }'), 1, 'the shared callback, never an inline one (Round 158)')
        # the sphere is fitted in the step, and the step itself uploads nothing (no flush, no render): the arrays are there
        self.assertIn('fitInstSphere(im, crown ? CROWN_GROW : 1, crown ? CROWN_SLACK : 0, 2);', STEP)
        for bad in ('flushUploads(', 'renderer.render(', 'renderer.compile('):
            self.assertNotIn(bad, STEP)
        # nothing reads a card's arrays after: aLS is named only where one is made (the cards', the wood field's own) and
        # where the cards' goes, no tree list is read for its matrices, and the dev pick's instance read is guarded
        self.assertEqual(len(re.findall(r"\.aLS\b|'aLS'", SRC)), 3, re.findall(r".{60}(?:\.aLS\b|'aLS').{20}", SRC))
        for m in re.finditer(r'instanceMatrix\.array', SRC):   # the 300 characters before each read (the probe line holds both, apart)
            self.assertNotRegex(SRC[max(0, m.start() - 300):m.start()], r'TREE_MESHES|TREEART\.meshes|treeMeshes|treeCard', 'a tree list read for its matrices')
        pick = [ln for ln in SRC.split('\n') if 'o.isInstancedMesh && b[1] >= 0' in ln]
        self.assertEqual(len(pick), 1)
        self.assertIn('o.instanceMatrix.array)', pick[0], 'the dev pick reads an instance only where its array stands')

    def test_the_tap_passes_over_what_b_leaves_undrawn(self):
        tap = SRC[SRC.index("  canvas.addEventListener('pointerup', (e) => {"):]
        tap = tap[tap.index('    if (treeInv) {'):tap.index('    if (!vpLockReq && bldgPick(cx, cy)) return;')]
        self.assertEqual(tap.count('if (treeInv.hid[ti] || (treeInv.cut && treeInv.cut[ti])) continue;'), 2)
        self.assertNotIn('instanceId', tap, 'a tree is found by its record, never by an instance')
        self.assertIn('treeInv = { x: X, z: Z, gy: GY, cr: CR, cy: CY, dbh: DBH, ni: NI, n, hid: HID, hidden: hidN, cut: null };', STEP)


if __name__ == '__main__':
    unittest.main()
