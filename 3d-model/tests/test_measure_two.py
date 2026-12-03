"""Round 229, measurement round two (Stage 1 of the Nov 10 plan): the timers and beacon fields that decide the later stages.

Fields and timers only: nothing drawn changes and no shader text is touched. The block is cut from app.js and run under
Node against a scripted WebGL context whose calls advance a scripted clock, so every figure is checked to the millisecond:

- the link timers: a program's two compiles, its link and its first status query are timed apart, then its introspection
  and the texture calls; the wraps are INSTANCE wraps, call straight through, count their own faults and come off whole
  (the prototype's method shows through again); the cold verdict is the median's, over ten programs, so one slow first
  query after a batch of uploads does not make a load cold; only a cold load drains, once before each program's first
  shaderSource; a warm load's wraps come off at Ready and a cold load's after the one frame behind the unlit button;
- a program's tag is its material type and custom key, never the type alone, in letters, digits and dashes;
- the fences behind the flushes: never read in the task that made them, two bounds for one seen unsignalled; laid only
  on a computer in Chromium, the call timed, and never again in a load once one call has waited (the review: WebKit's
  fenceSync blocks until the GPU process has caught up, 0.3 to 2.7 s a load);
- the frame's counters: stalls only after Enter and never across time hidden, the gap after a pin landing paired with
  the frame before, the eye's height bands;
- the crumb every second after Ready: the same 'ready' step, inside the next load's pc cut, stopped by the clock before
  the running crumb takes over and for good when the page is left, and never written from a tab that is not in front;
- the geometry's bytes by family: noted before an upload frees the array, a shared buffer once;
- measFacts by checkpoint, its characters (a query escapes none of them), no URL, and the longest beacon's length;
- the wiring: where each call sits, a computer's lost context beaconed, the capture skill's beacons.py reading it all.

Round 277 (Step 0 of the Dec 2 plan, sharper and more real on a phone: read before spending), still fields and timers:
- cap gains f, h and l (a float target, a half-float target, a float texture filtered: from the list of extensions, never
  asked for) and the most anisotropy (Cap277);
- tf on the perf, settled and late beacons: a drawn frame's calls and triangles by family, from the main pass's render
  lists as three left them, one frame in 31, counted the way three r149 draws an item (DrawsByFamily);
- tt and cv on the settled beacon: the five largest textures of GPUMEM's own records, named by a walk of the scene, and
  the canvases textures still hold (Textures);
- pl's four more numbers and the finding behind them: the pins' own fence is laid on every WebGL 2 device, a phone too,
  so the fence, the read before it and the status polls are timed (PinFences).
The review of Round 277:
- pl's numbers are sums since the load, and the plan asked for a beacon's own window: beacons.py takes it, one run beacon
  less the one before it in the same load, and never across two loads (BeaconsPy);
- a mesh of several materials is counted group by group, and the walk's two sets follow lists that only grow, which a
  new writer of either list would break here first (DrawsByFamily).

Round 278 (the street pace, Batch 1 item 13 of the same plan): sl on the perf, settled and late beacons, the seconds the
eye spent under 30 m over the ground since Enter and its mean ground speed there in tenths of a m/s, counted every frame
after Enter that the page was in front, a jump adding its time and no ground (Frames.test_the_street_seconds); its seconds
are a sum since the load, so beacons.py takes its window too (BeaconsPy).
"""
import importlib.util
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import re
import sys
import tempfile
import unittest
import urllib.parse

try:
    from .test_recovery import run_node, cut          # python3 -m unittest tests.test_measure_two
except ImportError:
    from test_recovery import run_node, cut           # python3 -m unittest discover -s tests

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / 'app.js').read_text()
BLOCK = cut(SRC, '  // ---- Round 229, measurement round two (Stage 1 of the Nov 10 plan', '  // ---- reversed-Z depth (Round 192, from perf spike 1)')
BEACONS_PY = ROOT.parent / '.claude' / 'skills' / 'philly3d-capture' / 'scripts' / 'beacons.py'
BAD = ('—', '–', '·')   # no em dash, en dash or middot

# the block's world: a clock the fake context's calls advance, the page's state it reads, and the timers it sets
PRELUDE = r'''
let NOW = 1000;
const performance = { now: () => NOW };
const location = { search: SEARCH };
const PERF = { ready: 0 };
const HID = { n: 0, ms: 0, at: -1, bail: -1 };
const YLD = { n: 0, ms: 0, max: 0, afN: 0, afMs: 0, af: false };
const GPUMEM = { on: true, buf: 911 * 1048576, tex: 844 * 1048576, rb: 89 * 1048576 };
const winL = {}, docL = {};
const isTouch = __TOUCH__;
const window = { addEventListener: (t, f) => { (winL[t] = winL[t] || []).push(f); }, chrome: __CHROME__ };
let FOCUS = true, MW = 0;
const document = { hidden: false, visibilityState: 'visible', hasFocus: () => FOCUS, addEventListener: (t, f) => { (docL[t] = docL[t] || []).push(f); } };
class GL {
  constructor() { this.SYNC_GPU_COMMANDS_COMPLETE = 0x9117; this.SYNC_STATUS = 0x9114; this.SIGNALED = 0x9119; this.log = []; this.cost = {}; this.sig = new Set(); this.err = 0; this.fences = 0; this.deleted = 0; this.reads = 0;
    this.drawingBufferWidth = 2240; this.drawingBufferHeight = 1260; this.ext = ['WEBGL_compressed_texture_astc', 'EXT_texture_compression_bptc', 'WEBGL_compressed_texture_s3tc', 'KHR_parallel_shader_compile', 'OES_texture_float_linear']; this.asked = 0; }
  _c(name) { this.log.push(name); NOW += this.cost[name] || 0; }
  shaderSource() { this._c('shaderSource'); }
  compileShader() { this._c('compileShader'); }
  attachShader() { this._c('attachShader'); }
  linkProgram() { this._c('linkProgram'); }
  getProgramInfoLog() { this._c('getProgramInfoLog'); return 'the log'; }
  getProgramParameter(p, k) { this._c('getProgramParameter'); return k === 35714 ? true : 3; }
  getActiveUniform() { this._c('getActiveUniform'); return { name: 'u' }; }
  getUniformLocation() { this._c('getUniformLocation'); return {}; }
  getActiveAttrib() { this._c('getActiveAttrib'); return { name: 'a' }; }
  getAttribLocation() { this._c('getAttribLocation'); return 0; }
  texImage2D() { this._c('texImage2D'); return 'ti'; }
  texSubImage2D() { this._c('texSubImage2D'); }
  generateMipmap() { this._c('generateMipmap'); }
  getError() { this._c('getError'); const e = this.err; this.err = 0; return e; }
  fenceSync() { this._c('fenceSync'); return { id: ++this.fences }; }
  flush() { this._c('flush'); }
  getSyncParameter(s) { this.reads++; return this.sig.has(s) ? this.SIGNALED : 0x9118; }
  deleteSync() { this.deleted++; }
  getSupportedExtensions() { return this.ext; }
  getExtension() { this.asked++; return null; }
}
const gl = new GL();
// Round 277: the main pass's render lists as three leaves them (RL: a test pushes its items), three's own counts, and the most anisotropy
const RL = { opaque: [], transmissive: [], transparent: [] };
const renderer = { getContext: () => gl, info: { programs: [], render: { calls: 0, triangles: 0 } }, capabilities: { maxTextureSize: 16384, maxSamples: 4, getMaxAnisotropy: () => 16 }, renderLists: { get: () => RL } };
const sceneObjs = [];
const scene = { traverse: (f) => { for (const o of sceneObjs) f(o); }, updateMatrixWorld: () => { MW++; NOW += 0.25; } };
const outerMeshes = [], LANE_MATS = [];
let frameNo = 0;
const ENTER = { lit: false }, DPR = { live: false }, PIN_OCC = { landN: 0, landMs: 0 };
const camera = { position: { x: 0, y: 100, z: 0 } }, groundMeshY = () => 0, siteY = () => 0, TERRAIN = { water: -7.34 };
const crumbs = [], bootMark = (step, ctx) => crumbs.push([step, ctx]);
const timers = [], setInterval = (f) => { timers.push(f); return timers.length; }, clearInterval = (id) => { timers[id - 1] = null; };
// a program the way r149 makes one: two shaders compiled, attached vertex first, linked, the log read, the status, then the
// uniforms and the attributes (c the ms of each compile, l the link's, q the first status query's, i each later call's)
function program(c, l, q, i, noLog) {
  const v = { v: 1 }, f = { f: 1 }, p = { p: 1 };
  gl.cost = { compileShader: c, linkProgram: l, getProgramInfoLog: noLog ? 0 : q, getProgramParameter: noLog ? q : i, getActiveUniform: i, getUniformLocation: i, getActiveAttrib: i, getAttribLocation: i, getError: gl.cost.getError || 0 };
  gl.shaderSource(v, 'x'.repeat(300)); gl.compileShader(v); gl.shaderSource(f, 'y'.repeat(700)); gl.compileShader(f);
  gl.attachShader(p, v); gl.attachShader(p, f); gl.linkProgram(p);
  if (!noLog) gl.getProgramInfoLog(p);
  gl.getProgramParameter(p, 35714);
  gl.cost.getProgramParameter = i;
  gl.getProgramParameter(p, 35718);
  for (let k = 0; k < 3; k++) { gl.getActiveUniform(p, k); gl.getUniformLocation(p, 'u'); }
  gl.getProgramParameter(p, 35721); gl.getActiveAttrib(p, 0); gl.getAttribLocation(p, 'a');
  return p;
}
const R = (v) => Math.round(v * 100) / 100;
'''


def node(test, body, search='', touch=False, chrome=True):
    """The block under Node: a computer in Chromium unless told otherwise (touch: a phone; chrome=False: an engine with no
    window.chrome, WebKit or Firefox)."""
    pre = PRELUDE.replace('SEARCH', json.dumps(search)).replace('__TOUCH__', 'true' if touch else 'false').replace('__CHROME__', '{ runtime: {} }' if chrome else 'undefined')
    return run_node(test, pre + BLOCK + body)


def r149_key(custom, defines=(), raw=False):
    """A cache key the way r149 joins one: the shader id, the defines, the precision and the 24 values after it, the two
    masks and the encoding, then the custom key."""
    a = ['standard'] + list(defines)
    if not raw:
        a += ['highp', 3001, 0, '', 0, True, False, False, 0, 0, 2, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 4, 0, 0, 3201, 12345, 67890, 3001]
    a.append(custom)
    return ','.join('true' if x is True else 'false' if x is False else str(x) for x in a)


class LinkTimers(unittest.TestCase):
    def test_a_warm_load_is_timed_apart_and_never_drained(self):
        o = node(self, r'''
const own0 = Object.prototype.hasOwnProperty.call(gl, 'linkProgram'), names = LINK.names.slice();
const ps = [];
for (let k = 0; k < 12; k++) ps.push(program(1.5, 0.5, 4, 0.25));
const snap = { n: LINK.n, c: R(LINK.c), l: R(LINK.l), q: R(LINK.q), i: R(LINK.i), d: LINK.d, dn: LINK.dn, cold: LINK.cold, med: R(LINK.med), err: LINK.err, recs: LINK.recs.length };
const r0 = LINK.recs[0];
const rec0 = { c: R(r0.c), l: R(r0.l), q: R(r0.q), i: R(r0.i), vl: r0.vl, fl: r0.fl, si: r0.si, late: r0.late };
const ret = [gl.getProgramInfoLog(ps[0]), gl.getProgramParameter(ps[0], 35714), gl.texImage2D()];
gl.cost = { texImage2D: 6, texSubImage2D: 2, generateMipmap: 1 };
gl.texImage2D(); gl.texSubImage2D(); gl.generateMipmap();
const tex = [LINK.tn, R(LINK.tms)];
LINK.off();
console.log(JSON.stringify({ own0, names, snap, rec0, ret, tex, errors: gl.log.filter((n) => n === 'getError').length, on: LINK.on, left: LINK.names.length,
  own1: Object.keys(gl).filter((k) => typeof gl[k] === 'function'), proto: gl.linkProgram === GL.prototype.linkProgram && gl.texImage2D === GL.prototype.texImage2D }));
''')
        self.assertTrue(o['own0'], 'an instance wrap, laid on the real context')
        self.assertEqual(sorted(o['names']), sorted(['shaderSource', 'compileShader', 'attachShader', 'linkProgram', 'getProgramInfoLog', 'getProgramParameter', 'getActiveUniform',
                                                      'getUniformLocation', 'getActiveAttrib', 'getAttribLocation', 'texImage2D', 'texSubImage2D', 'generateMipmap']),
                         'the 3D pair is skipped where the context has none; no draw call is ever wrapped')
        s = o['snap']
        self.assertEqual((s['n'], s['recs']), (12, 12))
        self.assertEqual((s['c'], s['l'], s['q']), (36.0, 6.0, 48.0), 'two compiles of 1.5, a link of 0.5 and a first query of 4, by 12')
        # after the first query: LINK_STATUS, ACTIVE_UNIFORMS, three uniform pairs, ACTIVE_ATTRIBUTES and the attribute pair: 11 calls of 0.25
        self.assertEqual(s['i'], 33.0)
        self.assertEqual((s['cold'], s['med']), (0, 7.5), 'ten programs in, a median of 7.5 ms: warm')
        self.assertEqual((s['d'], s['dn'], o['errors']), (0, 0, 0), 'a warm load makes no getError call')
        self.assertEqual(o['rec0'], {'c': 3.0, 'l': 0.5, 'q': 4.0, 'i': 2.75, 'vl': 300, 'fl': 700, 'si': -1, 'late': False})
        self.assertEqual(o['ret'], ['the log', True, 'ti'], 'a wrap hands back what the context returned')
        self.assertEqual(o['tex'], [4, 9.0])
        self.assertEqual(s['err'], 0)
        # off: every wrap gone, the prototype's own methods showing through
        self.assertEqual((o['on'], o['left'], o['own1'], o['proto']), (False, 0, [], True))

    def test_the_cold_verdict_is_the_medians_and_only_cold_drains(self):
        o = node(self, r'''
const out = {};
// one slow first query (the uploads queued ahead of it), then quick ones: not a cold load
program(0, 0, 900, 0);
for (let k = 0; k < 11; k++) program(1, 1, 5, 0);
out.outlier = { cold: LINK.cold, med: R(LINK.med), dn: LINK.dn };
console.log(JSON.stringify(out));
''')
        self.assertEqual(o['outlier'], {'cold': 0, 'med': 8, 'dn': 0}, 'two compiles of 1, a link of 1 and a query of 5')
        o = node(self, r'''
const out = { early: [] };
gl.cost = { getError: 3 };
for (let k = 0; k < 9; k++) { program(10, 20, 90, 0); out.early.push(LINK.cold); }
program(10, 20, 90, 0);
out.at10 = { cold: LINK.cold, med: LINK.med, dn: LINK.dn };
gl.err = 1281;
program(10, 20, 90, 0); program(10, 20, 90, 0);
out.after = { cold: LINK.cold, dn: LINK.dn, d: LINK.d, de: LINK.de, q: LINK.q, n: LINK.n };
// the drain goes before the program's first shaderSource, once a program: never after its own compiles (its shader
// translation would be waited for in the drain) and never between the link and its first query
const i = gl.log.lastIndexOf('getError');
out.order = gl.log.slice(i, i + 9);
out.perProgram = gl.log.slice(gl.log.indexOf('getError')).filter((n) => n === 'getError' || n === 'linkProgram').join();
// a shader made and never linked does not cost the next program its drain, nor earn it two
gl.shaderSource({ lone: 1 }, 'z'); gl.compileShader({ lone: 1 });
const dn0 = LINK.dn; program(10, 20, 90, 0);
out.afterLone = LINK.dn - dn0;
// a quick program later does not make a cold load warm
for (let k = 0; k < 30; k++) program(0, 0, 1, 0);
out.latched = LINK.cold;
console.log(JSON.stringify(out));
''')
        self.assertEqual(o['early'], [-1] * 9, 'under ten programs there is no verdict')
        self.assertEqual(o['at10'], {'cold': 1, 'med': 130, 'dn': 0})
        self.assertEqual(o['after'], {'cold': 1, 'dn': 2, 'd': 6, 'de': 1, 'q': 12 * 90, 'n': 12}, 'the drain is timed apart, and an error it swallowed is counted')
        self.assertEqual(o['order'], ['getError', 'shaderSource', 'compileShader', 'shaderSource', 'compileShader', 'attachShader', 'attachShader', 'linkProgram', 'getProgramInfoLog'],
                         'the review: drained before the link, a cold program\'s own translation was waited for in the drain and its ms under-read a warm load\'s')
        self.assertEqual(o['perProgram'], 'getError,linkProgram,getError,linkProgram', 'one drain a program')
        self.assertEqual(o['afterLone'], 0, 'the lone shader took the drain; the program after it is drained by its own next first source')
        self.assertEqual(o['latched'], 1)
        # the line can be moved for a proof
        o = node(self, 'for (let k = 0; k < 10; k++) program(1, 1, 5, 0);\nconsole.log(JSON.stringify({ cold: LINK.cold, ms: COLD_MS, min: COLD_MIN }));', search='?dev=1&coldms=6')
        self.assertEqual(o, {'cold': 1, 'ms': 6, 'min': 10})
        self.assertIn("const COLD_MS = +(/[?&]coldms=(\\d+)/.exec(location.search) || [0, 60])[1], COLD_MIN = 10;", BLOCK)
        # the review: the line was 40, and a warm M2 Max under other work read a median of 37.6 to 45 ms in Chrome, cold with
        # nothing to compile. 45 is warm now; the fastest cold load the beacons hold (88 ms a program, about 70 at the median) is cold
        o = node(self, r'''
const out = {};
for (let k = 0; k < 12; k++) program(1, 1, 42, 0);   // two compiles of 1, a link of 1, a query of 42
out.busy = [LINK.cold, LINK.med, LINK.dn];
console.log(JSON.stringify(out));
''')
        self.assertEqual(o['busy'], [0, 45, 0])
        o = node(self, 'for (let k = 0; k < 12; k++) program(1, 1, 67, 0);\nconsole.log(JSON.stringify([LINK.cold, LINK.med, COLD_MS]));')
        self.assertEqual(o, [1, 70, 60])

    def test_where_the_wraps_come_off(self):
        """The review: a warm load's wraps come off at Ready, so nothing is installed on any path a warm load runs after its
        build; a cold load's stay through the one frame drawn behind the unlit button, so the enter beacon says what that
        frame linked on the loads the plan is about."""
        body = r'''
const own = () => Object.keys(gl).filter((k) => typeof gl[k] === 'function').length;
const out = { before: [LINK.on, own()] };
for (let k = 0; k < 12; k++) program(1, 1, Q, 0);
const progs = () => LINK.recs.map((r, k) => ({ program: r.p, name: 'MeshStandardMaterial', cacheKey: 'k' + k }));
renderer.info.programs = progs();
PERF.ready = 29000; NOW = 30000; measReady();
out.ready = [LINK.cold, LINK.on, own(), LINK.names.length, MEAS.ready.wr, gl.linkProgram === GL.prototype.linkProgram];
// the first frame links three more
for (let k = 0; k < 3; k++) program(1, 1, Q, 0);
renderer.info.programs = out.before[0] && LINK.on ? progs() : renderer.info.programs.concat([{}, {}, {}]);
out.frame = [LINK.recs.length, LINK.n];
measLit();
out.lit = [LINK.on, own(), MEAS.lit.prg, MEAS.lit.link.n];
PERF.lit = 31000;
out.enter = measFacts('enter');
console.log(JSON.stringify(out));
'''
        w = node(self, body.replace('Q', '5'))
        self.assertEqual(w['before'], [True, 13], 'thirteen of the fifteen names exist on this scripted context')
        self.assertEqual(w['ready'], [0, False, 0, 0, False, True], 'a warm load: every wrap off at Ready, the prototype\'s method showing through')
        self.assertEqual(w['frame'], [12, 12], 'and its first frame is not timed')
        self.assertEqual(w['lit'], [False, 0, 15, 12])
        self.assertEqual(w['enter'], {'cold': 0, 'f1p': 3, 'lit': 2000, 'eb': 0}, 'the count of programs still rides; no timer that was not running is reported as nought')
        c = node(self, body.replace('Q', '90'))
        self.assertEqual(c['ready'], [1, True, 13, 13, True, False], 'a cold load keeps them for the one frame behind the unlit button')
        self.assertEqual(c['frame'], [15, 15])
        self.assertEqual(c['lit'], [False, 0, 15, 15], 'and they come off as that frame ends')
        self.assertEqual(c['enter']['f1k'], '3.6.3.270.0.0')
        self.assertEqual(c['enter']['f1p'], 3)
        r = cut(BLOCK, '  function measReady() {', '\n  }\n')
        self.assertIn("      if (LINK.cold !== 1) LINK.off();", r)
        self.assertLess(r.index('link: linkSnap()'), r.index('if (LINK.cold !== 1) LINK.off();'), 'the sums are read before the wraps go')
        self.assertLess(r.index('if (LINK.cold !== 1) LINK.off();'), r.index('MEAS.ready.wr = LINK.on;'))

    def test_the_first_status_query_is_whichever_comes_first(self):
        # with checkShaderErrors off (a later round), three's first blocking call is getProgramParameter
        o = node(self, r'''
const p = program(2, 3, 50, 1, true), r = LINK.recs[0];
console.log(JSON.stringify({ c: r.c, l: r.l, q: r.q, i: r.i, n: LINK.n }));
''')
        self.assertEqual(o, {'c': 4, 'l': 3, 'q': 50, 'i': 10, 'n': 1})

    def test_a_wrap_that_faults_still_calls_through(self):
        o = node(self, r'''
const before = gl.log.length;
gl.shaderSource(null, 'x');   // a WeakMap refuses the key: the bookkeeping throws, the call does not
gl.compileShader(undefined);
const ret = gl.getProgramInfoLog({ never: 'attached' });   // a program the timers never saw
console.log(JSON.stringify({ err: LINK.err, calls: gl.log.slice(before), ret, n: LINK.n }));
''')
        self.assertEqual(o, {'err': 1, 'calls': ['shaderSource', 'compileShader', 'getProgramInfoLog'], 'ret': 'the log', 'n': 0})

    def test_the_wraps_text(self):
        f = cut(BLOCK, '  function linkInstall(gl) {', '\n  }\n', inclusive=True)
        # the call itself sits outside every try, and no draw call is named
        self.assertIn("        if (pre) { try { pre(this); } catch (e) { L.err++; } }\n        const t0 = performance.now(), out = o.apply(this, arguments);\n        try { fn(performance.now() - t0, arguments); } catch (e) { L.err++; }\n        return out;", f)
        for bad in ('drawElements', 'drawArrays', 'useProgram', 'uniform1', 'bindBuffer', 'bufferData'):
            self.assertNotIn(bad, f)
        self.assertIn("L.off = () => { for (const n of L.names) delete gl[n]; L.names.length = 0; L.on = false; };", f)
        self.assertNotIn('getExtension', BLOCK.replace('getExtension would ENABLE', ''), 'asking for the parallel-compile extension would change what is measured')
        # laid once, on the real context, before anything compiles: the block sits between the renderer and its first use
        self.assertEqual(SRC.count('linkInstall(renderer.getContext())'), 1)
        self.assertLess(SRC.index('    renderer = make(mode);'), SRC.index('linkInstall(renderer.getContext())'))
        self.assertLess(SRC.index('linkInstall(renderer.getContext())'), SRC.index('function zrevInstall(R) {'))
        self.assertLess(SRC.index('linkInstall(renderer.getContext())'), SRC.index('const scene = new THREE.Scene();'))


class Tags(unittest.TestCase):
    def test_the_key_and_the_tag(self):
        hook = "(sh, r) => { lanePatch(sh, fresh); prev(sh, r); }"
        keys = {
            'fabric': r149_key('fabric|wx'),
            'defines': r149_key('glass-sys|10111', defines=('STANDARD', '', 'USE_UV', '')),
            'plain': r149_key('onBeforeCompile(){}'),
            'hooked': r149_key(hook),
            'long': r149_key('lane|' + hook + hook),
            'raw': r149_key('onBeforeCompile(){}', defines=('X', 1), raw=True),
            'venue': r149_key('venue-texture-0.35'),
        }
        o = node(self, 'const K = ' + json.dumps(keys) + r''';
const out = {};
for (const k in K) out[k] = [progKey(K[k]), progTag(k === 'raw' ? 'RawShaderMaterial' : k === 'plain' ? 'MeshLambertMaterial' : 'MeshStandardMaterial', progKey(K[k]), 40126)];
out.type = [progTag('MeshDepthMaterial', 'fabric', 1), progTag('MeshToonMaterial', '', 9), progTag('ShaderMaterial', '', 14332), progTag(undefined, '', 0)];
out.same = progHash('abc') === progHash('abc') && progHash('abc') !== progHash('abd');
console.log(JSON.stringify(out));
''')
        self.assertEqual(o['fabric'], ['fabric|wx', 'Std-fabric-wx'])
        self.assertEqual(o['defines'], ['glass-sys|10111', 'Std-glass-sys-10111'], 'the defines before the precision do not move the key')
        self.assertEqual(o['plain'], ['', 'Lam-f40126'], 'no key of its own: the type and the fragment source length')
        self.assertEqual(o['hooked'][0], hook, 'a hook with commas in its source is taken whole')
        self.assertRegex(o['hooked'][1], r'^Std-h[0-9a-z]+$')
        self.assertRegex(o['long'][1], r'^Std-lane-h[0-9a-z]+$', 'a long key: its first safe characters and a hash of the whole')
        self.assertEqual(o['raw'], ['', 'Raw-f40126'])
        self.assertEqual(o['venue'], ['venue-texture-0.35', 'Std-venue-texture-0-35'])
        self.assertEqual(o['type'], ['Dep-fabric', 'Toon-f9', 'Sha-f14332', 'x-f0'])
        self.assertTrue(o['same'])
        for k, v in o.items():
            if k in ('type', 'same'):
                continue
            self.assertRegex(v[1], r'^[A-Za-z0-9-]{1,30}$', 'letters, digits and dashes: a tag holds no dot and no underscore')
            self.assertNotEqual(v[1], 'MeshStandardMaterial')

    def test_the_slowest_five_and_the_listing(self):
        o = node(self, r'''
const ps = [];
const ms = [5, 80, 20, 300, 7, 150, 60, 9];
for (const q of ms) ps.push(program(0, 0, q, 0));
const K = (c) => ['standard', 'highp', 3001, 0, '', 0, true, false, false, 0, 0, 2, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 4, 0, 0, 3201, 1, 2, 3001, c].join();
// three keeps a program's GL object as .program; one has been released since
renderer.info.programs = ps.map((p, k) => ({ program: p, name: 'MeshStandardMaterial', cacheKey: K('key' + k) })).filter((p, k) => k !== 5);
const top = linkTop(0, LINK.recs.length), late = linkTop(6, LINK.recs.length), list = PERF.programs();
console.log(JSON.stringify({ top, late, list: list.slice(0, 3).map((p) => [p.tag, p.ms, p.q, p.gone, p.key, p.fs]), n: list.length }));
''')
        self.assertEqual(o['top'], 'Std-key3.300_gone-f700.150_Std-key1.80_Std-key6.60_Std-key2.20')
        self.assertEqual(o['late'], 'Std-key6.60_Std-key7.9', 'a range: what the first frame linked')
        self.assertEqual(o['list'], [['Std-key3', 300, 300, False, 'key3', 700], ['gone-f700', 150, 150, True, '', 700], ['Std-key1', 80, 80, False, 'key1', 700]])
        self.assertEqual(o['n'], 8)


class BuildWaits(unittest.TestCase):
    def test_a_step_s_waits(self):
        o = node(self, r'''
const w = stepYield(7);
const step = MEAS.step;
YLD.n = 1; YLD.ms = 116.4;                 // the step's own yield
stepWaited(w);
YLD.n = 4; YLD.ms = 116.4 + 60.3;          // three more inside the step
stepDone(w);
const v = stepYield(9); YLD.n = 5; YLD.ms += 2; stepWaited(v); stepDone(v);   // a step with none inside
console.log(JSON.stringify({ step, gw: Array.from(MEAS.gw, (x) => x || 0), gi: MEAS.gi, now: MEAS.step }));
''')
        self.assertEqual(o, {'step': 7, 'gw': [0, 0, 0, 0, 0, 0, 0, 116, 0, 2], 'gi': ['7.3.60'], 'now': 9})

    def test_the_fences(self):
        o = node(self, r'''
const out = {};
MEAS.step = 10; renderer.info.programs = new Array(63);
NOW = 5000; flushNote(4000, 3);
out.flush = { list: MEAS.flushes.slice(), af: YLD.af, calls: gl.log.slice(-2), q: MEAS.fq.length, n: MEAS.fence.n };
const f0 = MEAS.fq[0].s;
// Ready in the same task: a fence no later task has polled is never read and counts for nothing
const m0 = { ...MEAS.fence }; const reads0 = gl.reads;
// (not called here: see the last case)  a later task finds it unsignalled, a later one still, then passed
NOW = 5001; fencePoll(false);
NOW = 5400; fencePoll(false);
out.pending = { q: MEAS.fq.length, reads: gl.reads - reads0, late: MEAS.fence.late };
gl.sig.add(f0); NOW = 6200; fencePoll(false);
out.late = { ...MEAS.fence, q: MEAS.fq.length, deleted: gl.deleted };
// one that has passed by its first poll is not late
MEAS.step = 11; NOW = 7000; flushNote(6900, 63); gl.sig.add(MEAS.fq[0].s); NOW = 7003; fencePoll(false);
out.quick = { ...MEAS.fence, q: MEAS.fq.length };
// at Ready: one seen unsignalled is pending (its lower bound counted), one never polled is neither
MEAS.step = 12; NOW = 8000; flushNote(7990, 63); NOW = 8050; fencePoll(false);
MEAS.step = 39; NOW = 9000; flushNote(8990, 63);
const r1 = gl.reads; NOW = 9100; fencePoll(true);
out.ready = { ...MEAS.fence, q: MEAS.fq.length, reads: gl.reads - r1, deleted: gl.deleted };
// at most eight in flight
for (let k = 0; k < 12; k++) flushNote(NOW, 63);
out.cap = [MEAS.fq.length, MEAS.fence.n, MEAS.flushes.length];
// a context that throws costs nothing but the count
gl.getSyncParameter = () => { throw new Error('lost'); }; fencePoll(false);
out.lost = [MEAS.fq.length, MEAS.err];
console.log(JSON.stringify(out));
''')
        self.assertEqual(o['flush'], {'list': [[10, 1000, 60]], 'af': True, 'calls': ['fenceSync', 'flush'], 'q': 1, 'n': 1})
        self.assertEqual(o['pending'], {'q': 1, 'reads': 2, 'late': 0})
        self.assertEqual(o['late'], {'n': 1, 'late': 1, 'lo': 400, 'hi': 1200, 'max': 400, 'at': 10, 'pend': 0, 'cms': 0, 'st': 0, 'q': 0, 'deleted': 1},
                         'last seen unsignalled 400 ms after the flush, first seen passed at 1,200')
        self.assertEqual((o['quick']['n'], o['quick']['late'], o['quick']['lo'], o['quick']['q']), (2, 1, 400, 0))
        self.assertEqual(o['ready'], {'n': 4, 'late': 1, 'lo': 400 + 1100, 'hi': 1200, 'max': 1100, 'at': 12, 'pend': 1, 'cms': 0, 'st': 0, 'q': 0, 'reads': 1, 'deleted': 4},
                         'Ready reads only the fence a later task had polled, and lets both go')
        self.assertEqual(o['cap'], [8, 12, 16])
        self.assertEqual(o['lost'], [0, 0], 'a read that throws drops the fence quietly')

    def test_no_fence_where_the_call_waits(self):
        """The review's must-fix. MEASURED in a WKWebView on this build: fenceSync waits there until the GPU process has
        worked through what the flush queued, 264 to 865 ms a load on a computer's path and 527 and 2,680 ms on the
        phone's, on warm loads, in no field. A fence is laid only on a computer in Chromium; the call is timed; and the
        first call that waits is the load's last."""
        none = r'''
gl.cost = { fenceSync: 772, flush: 1 };
MEAS.step = 12; renderer.info.programs = new Array(63);
const t0 = NOW;
for (let k = 0; k < 3; k++) { NOW += 1000; flushNote(NOW - 900, 60); }
fencePoll(false); NOW += 5; fencePoll(true);
console.log(JSON.stringify({ calls: gl.log.filter((n) => n === 'fenceSync' || n === 'flush').length, reads: gl.reads, fence: MEAS.fence, q: MEAS.fq.length, flushes: MEAS.flushes, af: YLD.af, waited: NOW - t0 - 3005, ok: FENCE_OK, err: MEAS.err }));
'''
        want = {'calls': 0, 'reads': 0, 'fence': {'n': 0, 'late': 0, 'lo': 0, 'hi': 0, 'max': 0, 'at': -1, 'pend': 0, 'cms': 0, 'st': 2}, 'q': 0,
                'flushes': [[12, 900, 3], [12, 900, 3], [12, 900, 3]], 'af': True, 'waited': 0, 'ok': False, 'err': 0}
        self.assertEqual(node(self, none, touch=True), want, 'a phone: no fenceSync, no flush, no poll, and the flush is still noted')
        self.assertEqual(node(self, none, chrome=False), want, 'a computer in WebKit or Firefox: the same')
        self.assertEqual(node(self, none, touch=True, chrome=False), want)
        o = node(self, r'''
const out = {};
MEAS.step = 10; renderer.info.programs = new Array(63);
// quick calls keep the instrument: each pair's ms is summed
gl.cost = { fenceSync: 0.5, flush: 0.25 };
NOW = 5000; flushNote(4000, 3); NOW = 6000; flushNote(5900, 63);
out.quick = { ...MEAS.fence, q: MEAS.fq.length, ok: FENCE_OK };
// one call that waits: it is timed, its fence is kept and still polled, and no other is laid in this load
gl.cost = { fenceSync: 73, flush: 0 };
NOW = 7000; flushNote(6900, 63);
out.slow = { ...MEAS.fence, q: MEAS.fq.length };
const calls = gl.log.filter((n) => n === 'fenceSync').length;
gl.cost = { fenceSync: 1608 }; const t = NOW;
for (let k = 0; k < 4; k++) flushNote(NOW - 10, 63);
out.after = { ...MEAS.fence, q: MEAS.fq.length, more: gl.log.filter((n) => n === 'fenceSync').length - calls, waited: NOW - t, flushes: MEAS.flushes.length };
for (const f of MEAS.fq) gl.sig.add(f.s);
NOW += 3; fencePoll(false);
out.polled = [MEAS.fq.length, gl.deleted];
console.log(JSON.stringify(out));
''')
        self.assertEqual((o['quick']['n'], o['quick']['cms'], o['quick']['st'], o['quick']['q'], o['quick']['ok']), (2, 1.5, 0, 2, True))
        self.assertEqual((o['slow']['n'], o['slow']['cms'], o['slow']['st'], o['slow']['q']), (3, 74.5, 1, 3), 'the slow call is counted and timed: on such an engine that number is the backlog')
        self.assertEqual((o['after']['n'], o['after']['cms'], o['after']['st'], o['after']['more'], o['after']['waited'], o['after']['flushes']), (3, 74.5, 1, 0, 0, 7))
        self.assertEqual(o['polled'], [0, 3], 'the fences already laid are still read and let go')
        # a WebGL 1 context has no fenceSync
        o = node(self, 'gl.fenceSync = undefined; flushNote(NOW - 5, 0); flushNote(NOW - 5, 0);\nconsole.log(JSON.stringify([MEAS.fence.st, MEAS.fence.n, MEAS.err, MEAS.flushes.length]));')
        self.assertEqual(o, [3, 0, 0, 2])
        # the text: the gate reads the device and the engine's own global, never the agent string, and the line is a few ms
        self.assertIn("  const FENCE_OK = !isTouch && typeof window.chrome === 'object' && !!window.chrome, FENCE_SLOW_MS = 4;", BLOCK)
        f = cut(BLOCK, '  function flushNote(tf, fp) {', '\n  }\n')
        self.assertLess(f.index('YLD.af = true;'), f.index('if (F.st !== 0) return;'), 'the flush is noted whether or not a fence follows')
        self.assertLess(f.index('if (F.st !== 0) return;'), f.index('gl.fenceSync('))
        self.assertEqual(BLOCK.count('fenceSync('), 1)
        self.assertIn('if (d >= FENCE_SLOW_MS) F.st = 1;', f)

    def test_yield_now_times_itself(self):
        line = cut(SRC, '  const YLD = PERF.yld = {', '\n', inclusive=True) + cut(SRC, '  const yieldNow = () => new Promise(r => {', '\n', inclusive=True)
        self.assertEqual(SRC.count('const yieldNow = '), 1)
        o = run_node(self, r'''
let NOW = 0; const performance = { now: () => NOW }, PERF = {}; let polls = 0; const fencePoll = (last) => { polls += last === false ? 1 : 100; };
const chans = []; class MessageChannel { constructor() { this.port1 = {}; this.port2 = { postMessage: () => chans.push(this) }; } }
LINE
(async () => {
  const fire = (ms) => { NOW += ms; chans.shift().port1.onmessage(); };
  let p = yieldNow(); fire(3); await p;
  YLD.af = true; p = yieldNow(); const cleared = YLD.af; fire(225); await p;
  p = yieldNow(); fire(1); await p;
  console.log(JSON.stringify({ YLD, polls, cleared }));
})();
'''.replace('LINE', line))
        self.assertEqual(o, {'YLD': {'n': 3, 'ms': 229, 'max': 225, 'afN': 1, 'afMs': 225, 'af': False}, 'polls': 3, 'cleared': False})


class Frames(unittest.TestCase):
    def test_stalls_gaps_and_the_eye(self):
        o = node(self, r'''
const out = {};
const F = (ms, once) => { frameNo++; measFrame(ms, once); };
renderer.info.programs = new Array(165);
// behind the veil: the first frame's gap is the whole build's and is not the worst; nothing counts before Enter
MEAS.ready = { link: linkSnap(), prg: 141 };
F(29000); F(700); F(40);
out.veil = { last: MEAS.lastMs, worst: MEAS.worstMs, stall: MEAS.stall.n, off: LINK.on };
DPR.live = true;   // Enter
F(16);
out.offAtEnter = [LINK.on, !!MEAS.lit, Object.keys(gl).filter((k) => typeof gl[k] === 'function').length];
F(300);                                         // a stall with no new program
F(16); renderer.info.programs = new Array(170); // five programs compile in this frame's draw...
F(1300);                                        // ...and the gap to the next frame is the stall they made
F(260, true);                                   // a probe's frameOnce is not a frame of the loop
out.stall = { ...MEAS.stall };
// hidden: the gap spent away is no stall, nor is the first frame back
document.hidden = true; for (const f of docL.visibilitychange) f();
document.hidden = false; F(45000); F(16);
out.away = MEAS.stall.n;
// a landing is made at a frame's start; its cost is in the gap to the NEXT frame
MEAS.fg = [0, 0, 0, 0];
F(16); PIN_OCC.landN = 1; F(16); F(40); F(16); PIN_OCC.landN = 2; F(18); F(60); F(600);
out.fg = MEAS.fg.slice();
// the eye's height every 8th frame, over the ground or the water
MEAS.eh = [0, 0, 0, 0];
const at = (y) => { camera.position.y = y; while (frameNo % 8 !== 7) F(16); F(16); };
at(5); at(100); at(100); at(500); at(900);
out.eh = MEAS.eh;
console.log(JSON.stringify(out));
''')
        self.assertEqual(o['veil'], {'last': 40, 'worst': 700, 'stall': 0, 'off': True})
        self.assertEqual(o['offAtEnter'], [False, True, 0], 'whatever happened to the first frame, the first frame after Enter finds no wrap')
        self.assertEqual(o['stall'], {'n': 2, 'ms': 1600, 'pn': 1, 'pms': 1300, 'max': 1300, 'prg': 170})
        self.assertEqual(o['away'], 2)
        self.assertEqual(o['fg'], [100, 2, 16 * 3 + 18, 4], 'the 40 and the 60 follow the two landing frames; 600 ms is a stall, not a gap')
        self.assertEqual(o['eh'], [1, 2, 1, 1])

    def test_the_street_seconds(self):
        """Round 278 (the street pace): every frame after Enter with the eye under 30 m over the ground adds its gap to sl's
        seconds, and the ground it covered from the frame before (also under 30 m) to its metres; a jump of 60 m or more adds
        its time and no ground, a gap of a second or more nothing, a frame hidden, a probe's frameOnce or one before Enter
        nothing, and a frame over 30 m ends the run (the next one under starts from where it is)."""
        o = node(self, r'''
const out = {};
const F = (ms, once) => { frameNo++; measFrame(ms, once); };
renderer.info.programs = new Array(165);
MEAS.ready = { link: linkSnap(), prg: 165 };
camera.position.y = 5; F(29000); F(40);                      // before Enter: nothing
DPR.live = true;
const at = (x, z, y, ms, once) => { camera.position.x = x; camera.position.z = z; camera.position.y = y; F(ms, once); };
at(0, 0, 5, 50);                                            // the first low frame: its time, no ground yet
at(3, 4, 5, 50); at(6, 8, 5, 50);                           // 5 m and 5 m
at(6, 8, 5, 30, true);                                      // a probe's frameOnce
at(106, 8, 5, 50);                                          // a search's jump: its time, no ground
at(106, 8, 5, 1500);                                        // a second and a half away from the page: nothing
at(110, 8, 31, 50);                                         // over 30 m: nothing, and the run ends
at(500, 8, 29.9, 50); at(500, 18, 29.9, 50);                // a new run: 10 m
document.hidden = true; for (const f of docL.visibilitychange) f();
at(520, 18, 2, 50);                                         // hidden: nothing
document.hidden = false; at(520, 28, 2, 50);                // the first frame back is the gap spent away: nothing
at(520, 38, 2, 50);                                         // then a new run: its time and no ground
out.sl = { ...MEAS.sl };
out.field = measFacts('perf').sl;
MEAS.sl.ms = 1000; MEAS.sl.m = 3600; out.cap = measFacts('late').sl;   // the review: 3,600 m in a second (SL_JUMP at 60 frames) sends four digits
MEAS.sl.ms = 0; MEAS.sl.m = 0; out.none = measFacts('late').sl;
console.log(JSON.stringify(out));
''')
        self.assertEqual(o['sl']['ms'], 50 * 7)
        self.assertEqual(o['sl']['m'], 20)
        self.assertEqual(o['field'], '0.571', 'whole seconds, then tenths of a m/s: 20 m in 0.35 s')
        self.assertEqual(o['none'], '0.0')
        self.assertEqual(o['cap'], '1.9999', 'the speed is held to four digits, 999.9 m/s')
        self.assertIn('const SL_H = 30, SL_JUMP = 60;', BLOCK)
        self.assertIn('      if (L.f === frameNo - 1) { const d = Math.hypot(cp.x - L.x, cp.z - L.z); if (d < SL_JUMP) L.m += d; }', BLOCK)

    def test_the_javascript_split_and_the_capture(self):
        o = node(self, r'''
measJs(100, 100.5, 103, 111, 118, 119); measJs(200, 200.5, 201, 202, 203, 209);
capNote(false, 3.5, { triangles: 2400000, calls: 150 }); capNote(true, 1.5, { triangles: 600000, calls: 50 }); capNote(false, 4, null);
console.log(JSON.stringify({ js: MEAS.js, n: MEAS.jsN, cap: MEAS.cap }));
''')
        self.assertEqual(o, {'js': [1, 3, 9, 8, 7], 'n': 2, 'cap': {'n': 3, 'ms': 9, 'tris': 3000000, 'calls': 200, 'near': 1}})


class Crumb(unittest.TestCase):
    def test_every_second_until_the_running_crumb(self):
        o = node(self, r'''
const out = {};
PERF.ready = 29000; frameNo = 1;
for (let k = 0; k < 12; k++) program(1, 1, 5, 0);
NOW = 30000; measReady();
out.ready = { prg: MEAS.ready.prg, n: MEAS.ready.link.n, hd: MEAS.ready.hd, hn: MEAS.ready.hn, med: MEAS.ready.med, top: MEAS.ready.top, on: MEAS.on, timers: timers.length, mw: MW };
const tick = timers[0];
NOW = 31000; tick();
PERF.enterT = 33500; ENTER.lit = true; frameNo = 130; MEAS.lastMs = 46.4; MEAS.worstMs = 1467.2; renderer.info.programs = new Array(193);
NOW = 36000; tick();
NOW = 49400; tick();
out.crumbs = crumbs.slice();
NOW = 49500; tick();   // by the clock: the running crumb is due at 20 s and must never be overwritten
out.stopped = [crumbs.length, timers[0] === null];
console.log(JSON.stringify(out));
''')
        self.assertEqual(o['ready'], {'prg': 0, 'n': 12, 'hd': 0, 'hn': 0, 'med': 8, 'top': '', 'on': '0.250', 'timers': 1, 'mw': 11},
                         'the matrix pass is the mean of ten after a first (the review: one pass is under the clock\'s step), in microseconds')
        self.assertEqual(o['crumbs'], [['ready', 'q1,e-1,f1,m0,w0,gb1844,b911,x844,r89,p0,l0'], ['ready', 'q6,e3,f130,m46,w1467,gb1844,b911,x844,r89,p193,l1'],
                                       ['ready', 'q19,e16,f130,m46,w1467,gb1844,b911,x844,r89,p193,l1']], 'q is the clock\'s seconds since Ready, not a count of ticks (a hidden tab ticks late)')
        self.assertEqual(o['stopped'], [3, True])
        for step, ctx in o['crumbs']:
            self.assertEqual(step, 'ready', "the same step: the next load's verdict is what it was")
            self.assertEqual(re.sub(r'[^\w.,:-]', '', ctx), ctx, "pc's own cleaning leaves it whole")
        # the worst the crumb can be still fits the next load's pc (80 characters)
        self.assertLessEqual(len('q19,e19,f99999,m99999,w599999,gb9999,b9999,x9999,r9999,p999,l1'), 80)

    def test_left_or_hidden(self):
        o = node(self, r'''
PERF.ready = 1; NOW = 2000; measReady();
NOW = 3000; timers[0]();
for (const f of winL.pagehide) f();   // the page is left: pagehide clears the crumb for good (bootClear), and nothing writes it back
NOW = 4000; if (timers[0]) timers[0]();
console.log(JSON.stringify({ n: crumbs.length, cleared: timers[0] === null }));
''')
        self.assertEqual(o, {'n': 1, 'cleared': True})
        # the review: only the tab in front writes, the running crumb's own rule. A second tab finishing its build in the
        # background wrote 'ready' every second for 19.5 s over the front tab's 'running'
        o = node(self, r'''
PERF.ready = 1; NOW = 2000; measReady();
const tick = timers[0], n = [];
NOW = 3000; tick(); n.push(crumbs.length);
document.visibilityState = 'hidden'; NOW = 4000; tick(); NOW = 5000; tick(); n.push(crumbs.length);
document.visibilityState = 'visible'; FOCUS = false; NOW = 6000; tick(); n.push(crumbs.length);   // visible beside the window in front
FOCUS = true; NOW = 7000; tick(); n.push(crumbs.length);
console.log(JSON.stringify({ n, alive: timers[0] !== null, last: crumbs[crumbs.length - 1][1].split(',')[0] }));
''')
        self.assertEqual(o, {'n': [1, 1, 1, 2], 'alive': True, 'last': 'q5'}, 'not written while hidden or unfocused; written again in front, by the clock')
        # the ready snapshot closes an open hide
        o = node(self, r'''
HID.n = 2; HID.ms = 4000; HID.at = 9000; HID.bail = 3100; PERF.ready = 1; NOW = 12500; measReady();
console.log(JSON.stringify([MEAS.ready.hd, MEAS.ready.hn]));
''')
        self.assertEqual(o, [7500, 2])

    def test_the_wiring(self):
        b = cut(SRC, '  async function build() {', '\n  }\n')
        self.assertIn("    bootMark('ready');\n    measReady();", b)
        self.assertLess(b.index('measReady();'), b.index("beacon('ready', { ms: PERF.ready, fail: failures, sf: SF.state });"), 'the ready beacon reads the snapshot')
        self.assertLess(b.index('measReady();'), b.index('}, 20000);'))
        # the running crumb's own timer is as it was
        self.assertIn('bootRun(); setInterval(bootRun, 5000);', b)
        r = cut(BLOCK, '  function measReady() {', '\n  }\n')
        self.assertIn("if (MEAS.left || performance.now() - t >= 19500) { clearInterval(id); return; }", r)
        self.assertIn("try { bootMark('ready', readyCtx()); } catch (e) { MEAS.err++; }", r)
        gate = "if (document.visibilityState !== 'visible' || !document.hasFocus()) return;"
        self.assertIn(gate, r)
        self.assertLess(r.index('clearInterval(id); return; }'), r.index(gate), 'the stop by the clock comes first: a hidden tab still stops at 19.5 s')
        self.assertLess(r.index(gate), r.index("bootMark('ready', readyCtx())"))
        self.assertIn("const bootRun = () => { if (document.visibilityState === 'visible' && document.hasFocus()) bootMark('running', bootCtx()); };", b, 'the rule it follows')
        self.assertIn("window.addEventListener('pagehide', () => { MEAS.left = true; });", BLOCK)
        # the hides before Ready, counted from the first line that can
        h = cut(SRC, '  const HID = PERF.hid = {', '\n  });\n', inclusive=True)
        self.assertIn("const HID = PERF.hid = { n: document.hidden ? 1 : 0, ms: 0, at: document.hidden ? performance.now() : -1, bail: -1 };", h)
        self.assertIn('if (PERF.ready) return;', h)
        o = run_node(self, r'''
let NOW = 100; const performance = { now: () => NOW }, PERF = { ready: 0 }; const L = []; const document = { hidden: false, addEventListener: (t, f) => L.push(f) };
HIDE
const go = (hidden, t) => { document.hidden = hidden; NOW = t; for (const f of L) f(); };
go(true, 3000); go(true, 3500); go(false, 5000); go(true, 8000); go(false, 9000); PERF.ready = 9500; go(true, 9600); go(false, 9900);
console.log(JSON.stringify(HID));
'''.replace('HIDE', h))
        self.assertEqual(o, {'n': 2, 'ms': 3000, 'at': -1, 'bail': 3000}, 'two hides, their time, the first one the bail; nothing after Ready')


class Families(unittest.TestCase):
    def test_bytes_by_family(self):
        o = node(self, r'''
const A = (n) => ({ array: new Uint8Array(n) });
const lane = { userData: { wxSurf: true } }, park = { userData: { wxSurf: true } }, wall = { userData: {} };
LANE_MATS.push(lane);
const shared = A(1000), ib = { array: new Uint8Array(640) };
const chunk = { geometry: { attributes: { position: A(1200), normal: { isInterleavedBufferAttribute: true, data: ib }, color: { isInterleavedBufferAttribute: true, data: ib } }, index: A(300) }, material: wall };
outerMeshes.push(chunk);
const road = { geometry: { attributes: { position: A(500) }, index: null }, material: [lane] };
const flat = { geometry: { attributes: { position: A(700) } }, material: park };
const trees = { isInstancedMesh: true, geometry: { attributes: { position: shared } }, material: wall, instanceMatrix: A(6400), instanceColor: null };
const posts = { isInstancedMesh: true, geometry: { attributes: { position: shared } }, material: wall, instanceMatrix: A(640), instanceColor: A(30) };
const other = { geometry: { attributes: { position: A(90) }, index: A(10) }, material: wall };
const group = { children: [] }, lost = { geometry: { attributes: { position: { array: null } } }, material: wall };
sceneObjs.push(group, chunk, road, flat, trees, posts, other);
const out = { noted: famWalk(false), sum: famWalk(true) };
// the upload frees the arrays: what was noted stands
for (const o of sceneObjs) if (o.geometry) { for (const k in o.geometry.attributes) { const a = o.geometry.attributes[k]; (a.data || a).array = null; } if (o.geometry.index) o.geometry.index.array = null; }
trees.instanceMatrix.array = null;
sceneObjs.push(lost);   // made and uploaded between two walks: never sized
out.freed = famWalk(true);
MEAS.fam = new WeakMap();
out.forgot = famWalk(true).slice(0, 6);
out.field = (MEAS.fam = new WeakMap(), sceneObjs.length = 0, sceneObjs.push({ geometry: { attributes: { position: A(481502620 / 4) } }, material: wall }), outerMeshes[0] = sceneObjs[0], famField());
out.probe = Object.keys(PERF.families());
console.log(JSON.stringify(out));
''')
        self.assertEqual(o['noted'], [0, 0, 0, 0, 0, 0], 'a noting walk sums nothing')
        self.assertEqual(o['sum'], [1200 + 640 + 300, 500, 700, 1000 + 6400 + 640 + 30, 100, 0], 'chunks, roads, flats, instanced, the rest; a shared buffer once')
        self.assertEqual(o['freed'], [2140, 500, 700, 8070, 100, 1])
        self.assertEqual(o['forgot'][5], 10, 'with nothing noted, each of the ten freed buffers is one never sized (the instance streams still here are sized)')
        self.assertEqual(o['field'], '115.0.0.0.0.0')
        self.assertEqual(o['probe'], ['chunks', 'roads', 'flats', 'instanced', 'rest', 'unknown', 'walkMs'])

    def test_noted_before_every_upload(self):
        f = cut(SRC, '  const flushUploads = (all) => {', '\n  };')
        self.assertIn('    try { famWalk(false); } catch (e) { /* a count, never the flush */ }', f)
        self.assertLess(f.index('packResident(groupCity);'), f.index('famWalk(false);'), 'after the pack: the bytes are the packed ones')
        self.assertLess(f.index('famWalk(false);'), f.index('renderer.render(scene, camera)'), 'before the render that uploads and frees')
        self.assertLess(f.index('const fp = renderer.info.programs.length;'), f.index('renderer.render(scene, camera)'))
        self.assertTrue(f.rstrip().endswith('flushNote(tf, fp);   // Round 229: this flush\'s step, ms and programs for the ready beacon\'s fll, and the fence behind it'))
        self.assertIn('      famWalk(false);\n', cut(BLOCK, '  function measReady() {', '\n  }\n'), 'and at Ready, for what the first frame uploads')


FACTS = r'''
const out = {};
out.none = [measFacts('boot'), measFacts('step:x'), measFacts('ready'), measFacts('err')];
out.bail0 = measFacts('bail');
for (let k = 0; k < 12; k++) program(10, 20, 90, 0.5);
const K = (c) => ['standard', 'highp', 3001, 0, '', 0, true, false, false, 0, 0, 2, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 4, 0, 0, 3201, 1, 2, 3001, c].join();
renderer.info.programs = LINK.recs.map((r, k) => ({ program: r.p, name: 'MeshStandardMaterial', cacheKey: K(k === 3 ? 'fabric|wx' : 'k' + k) }));
LINK.recs[3].q = 400; LINK.q += 310;
out.bail = measFacts('bail');
gl.cost = { texImage2D: 5 }; gl.texImage2D(); gl.texImage2D();
MEAS.gw = [4, 6, 116]; MEAS.gw[5] = 9; MEAS.gi = ['2.29.15', '5.3.9'];
MEAS.flushes = [[2, 1000, 30], [2, 757, 30], [5, 1301, 36]];
Object.assign(YLD, { n: 155, ms: 695.3, max: 224.6, afN: 14, afMs: 11.9 });
Object.assign(MEAS.fence, { n: 14, late: 3, lo: 410.2, hi: 1894.4, max: 371.9, at: 5, pend: 1, cms: 2.4, st: 0 });
HID.n = 1; HID.ms = 4200; HID.bail = 3100; MEAS.artNull = 2;
sceneObjs.push({ geometry: { attributes: { position: { array: new Uint8Array(3 * 1048576) } } }, material: { userData: {} } });
PERF.ready = 29209; NOW = 30000; measReady();
out.ready = measFacts('ready');
out.asked = gl.asked;
// the first frame links three more, then the button lights
gl.cost = {}; for (let k = 0; k < 3; k++) program(1, 1, 60 + k, 0);
renderer.info.programs = renderer.info.programs.concat(LINK.recs.slice(12).map((r, k) => ({ program: r.p, name: 'ShaderMaterial', cacheKey: K('wx-halo' + k) })));
gl.cost = { texSubImage2D: 4 }; gl.texSubImage2D();
PERF.lit = 31226; PERF.enterBy = 'timer';
out.enter = measFacts('enter');
out.off = [LINK.on, Object.keys(gl).filter((k) => typeof gl[k] === 'function').length];
Object.assign(MEAS.stall, { n: 3, ms: 2100.4, pn: 2, pms: 1800, max: 1300 });
PIN_OCC.landN = 40; PIN_OCC.landMs = 172.6;
PIN_OCC.fenceN = 31; PIN_OCC.fenceMs = 61.6; PIN_OCC.pollMs = 12.4; PIN_OCC.readMs = 4.5;   // Round 277: the pins' own fences, status polls and reads
// Round 277: two sampled frames of a chunk, a pulled wall and fifty tree cards, the second with a pin image drawn in it
{ const G3 = (n) => ({ drawRange: { start: 0, count: Infinity }, index: { count: n * 3 }, attributes: {} }), M0 = { userData: {} };
  const chunkO = { isMesh: true, userData: {}, geometry: G3(1200400) }, wallO = { isMesh: true, userData: { wallPull: true }, geometry: G3(1036600) }, treeO = { isMesh: true, isInstancedMesh: true, count: 50, userData: { treeCard: true }, geometry: G3(2000) };
  outerMeshes.push(chunkO, wallO);
  for (const o of [chunkO, wallO, treeO]) RL.opaque.push({ object: o, geometry: o.geometry, material: M0, group: null });
  renderer.info.render = { calls: 3, triangles: 2337000 };
  frameNo = 77; tfSample();
  frameNo = 78; capNote(false, 3, { triangles: 2307000, calls: 174 }); tfSample();
  RL.opaque.length = 0; outerMeshes.length = 0; }
Object.assign(MEAS.cap, { n: 6, ms: 21, tris: 14778000, calls: 888, near: 2 });
MEAS.eh = [1, 71, 7, 1]; MEAS.js = [4, 320, 1680, 360, 40]; MEAS.jsN = 400; MEAS.fg = [232, 4, 6400, 394]; MEAS.traf = 39.84;
Object.assign(MEAS.sl, { ms: 125400, m: 476.5 });   // Round 278: two minutes under 30 m at 3.8 m/s
out.perf = measFacts('perf'); out.late = Object.keys(measFacts('late')).join(); out.settled = Object.keys(measFacts('settled')).join();
console.log(JSON.stringify(out));
'''


class Facts(unittest.TestCase):
    _o = None

    @property
    def o(self):
        if Facts._o is None:
            Facts._o = node(self, FACTS)
        return Facts._o

    def test_by_checkpoint(self):
        o = self.o
        self.assertEqual(o['none'], [{}, {}, {}, {}], 'nothing for the other checkpoints, and nothing for ready before Ready')
        self.assertEqual(o['bail0'], {'cold': ''}, 'a bail before ten programs: the verdict is not in')
        self.assertEqual(o['bail'], {'cold': 1})
        r = o['ready']
        self.assertEqual(r['cold'], 1)
        self.assertEqual(r['lk'], '12.240.240.1390.66.0.130', 'programs, then ms: compile, link, first query, introspection, drain; the median program')
        self.assertEqual(r['l5'].split('_')[0], 'Std-fabric-wx.440')
        self.assertEqual(len(r['l5'].split('_')), 5)
        self.assertEqual(r['tu'], '2.10')
        self.assertEqual(r['fll'], '2.2.1757.60_5.1.1301.36', 'per step: flush renders, their ms, the programs they added')
        self.assertEqual(r['gw'], '4.6.116.0.0.9')
        self.assertEqual(r['gi'], '2.29.15_5.3.9')
        self.assertEqual(r['gy'], '155.695.225.14.12')
        self.assertEqual(r['gf'], '14.3.410.1894.372.5.1.2.0', 'and the ms the fence calls took, and the state')
        self.assertEqual((r['hd'], r['hn'], r['bl']), (4200, 1, 3100))
        self.assertEqual(r['cap'], 'abskl.16384.4.16', 'Round 277: l, a float texture filtered, and the most anisotropy after the samples')
        self.assertEqual(o['asked'], 0, 'the extensions are read from the list, never asked for')
        self.assertEqual(r['db'], '2240x1260')
        self.assertEqual(r['gbf'], '0.0.0.0.3.0')
        self.assertEqual(r['on'], '1.250')
        self.assertEqual((r['an'], r['wn']), (2, 0))
        e = o['enter']
        self.assertEqual(e, {'cold': 1, 'f1p': 3, 'f1k': '3.6.3.183.0.0', 'f1t': '1.4', 'f15': 'Sha-wx-halo2.65_Sha-wx-halo1.64_Sha-wx-halo0.63', 'lit': 2017, 'eb': 1})
        self.assertEqual(o['off'], [False, 0], 'composing the enter beacon takes the wraps off if the frame never did')
        p = o['perf']
        self.assertEqual(p, {'stl': '3.2100.2.1800.1300', 'prg': 15, 'db': '2240x1260', 'gbf': '0.0.0.0.3.0', 'pl': '40.173.31.62.12.5', 'pt': '6.2463.148.35.2', 'eh': '1.89.9.1',
                             'js': '0.8.42.9.1.400', 'fgl': '580.4.162.394', 'trm': 39.8, 'an': 2,
                             'tf': '1.1200_1.1037_0.0_1.100_0.0_87.1154_0.0_3.2337_2.0.0', 'sl': '125.38'})
        # Round 277: pl's third to sixth numbers are the pins' fences, their fenceSync ms, their status polls' ms and the ms
        # of their reads into the pack buffer; tf is the mean of the two sampled frames by family (the pins' image was
        # drawn in one of them: 174 calls and 2,307 thousand triangles, halved), three's own count, then the frames, the
        # walks that threw and a walk's microseconds
        self.assertEqual(o['late'], o['settled'], 'this world has no renderer.properties: the texture walk throws, and tt and cv cost only themselves (Textures holds the walk)')
        self.assertEqual(o['late'], ','.join(p.keys()))

    def test_nothing_a_query_escapes_and_no_url(self):
        # a colon or a comma costs three bytes in a query: the lists are dots and underscores
        for st in ('ready', 'enter', 'perf', 'bail'):
            for k, v in self.o[st].items():
                s = str(v)
                self.assertRegex(s, r'^[A-Za-z0-9._-]*$', '%s.%s = %r' % (st, k, v))
                self.assertEqual(urllib.parse.quote(s, safe='*-._'), s)
                self.assertNotIn('http', s.lower())
                self.assertNotIn('www', s.lower())
        # nothing personal is read: no GPU name, no address, no agent string
        for bad in ('UNMASKED', 'WEBGL_debug_renderer_info', 'userAgent', 'location.href', 'location.host', 'document.referrer', 'navigator.'):
            self.assertNotIn(bad, BLOCK)
        for bad in BAD:
            self.assertNotIn(bad, BLOCK)

    def test_the_longest_beacon_fits_the_request_line(self):
        """The ready beacon whole, composed by the page's own beacon(), readyFacts, gpuMemField and measFacts, at the worst
        this build could send: 48 steps that all flushed and all yielded inside, five 30-character tags, an 80-character
        crumb, every number at its widest. MEASURED on a headless load it is 1,050 bytes on a computer (1,157 when cold,
        with its five programs) and 1,049 on the phone path; nginx logs a request line of 8 KB."""
        both = cut(SRC, '  function beaconQuery(st, extra) {', '\n  }\n', inclusive=True)
        ready = cut(SRC, '  function readyFacts(safe) {', '\n  }\n', inclusive=True)
        i = SRC.index('  function gpuMemField() {')
        gmf = SRC[i:SRC.index('\n  }\n', i) + 5]
        o = node(self, r'''
const sent = [];
const BEACON = 'https://philly3d.com/b', beaconSeen = new Set(); let beaconErrs = 0;
window.devicePixelRatio = 3; window.matchMedia = () => ({ matches: true });
const navigator = { hardwareConcurrency: 16, deviceMemory: 8, standalone: true };
document.lastModified = '11/10/2026 20:00:00';
const NAV = { type: 'navigate', transferSize: 14200000, encodedBodySize: 13050000, decodedBodySize: 30440000, requestStart: 12.5, responseEnd: 16850.2, domInteractive: 17700.7, workerStart: 1, fetchStart: 15, responseStart: 16012 };
performance.getEntriesByType = (t) => (t === 'navigation' ? [NAV] : t === 'paint' ? [{ name: 'first-contentful-paint', startTime: 1234.6 }] : []);
const fetch = (url) => { sent.push(url); return { catch() {} }; };
BOTH
READY
GMF
const TIER = 2, LITE_WHY = 'cgtsxrupa';
const bootPrev = { step: 'Lettering the landmarks and the rest', ctx: 'q19,e19,f99999,m99999,w599999,gb9999,b9999,x9999,r9999,p999,l1' + 'x'.repeat(40) };
const zcField = () => 'rqca.1111.p0', pendingUpload = new Array(20), TSKIN = { ms: 12345 }, SF = { waitMs: 12345, preBlob: 1 };
Object.assign(GPUMEM, { peak: 2300 * 1048576, peakAt: 'Opening the Libr +199s', zrev: 136 * 1048576, att: () => 172 * 1048576 });
DPR.cur = 1.25;
const K = (c) => ['standard', 'highp', 3001, 0, '', 0, true, false, false, 0, 0, 2, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 4, 0, 0, 3201, 1, 2, 3001, c].join();
gl.cost = { getError: 99 };
for (let k = 0; k < 190; k++) program(4000, 9000, 30000, 100);
renderer.info.programs = LINK.recs.map((r, k) => ({ program: r.p, name: 'MeshStandardMaterial', cacheKey: K('venue-texture-rich-n-' + (100 + k)) }));   // 24 characters: the longest key that rides whole
PERF.steps = []; PERF.flush = { n: 99, ms: 99999.6, p0: 140, p1: 190 }; PERF.staged = () => ({ n: 20, bytes: 44040192, mb: 142.5 });
for (let i = 0; i < 48; i++) { PERF.steps.push(['step ' + i, 99000 + i]); MEAS.gw[i] = 21000 + i; MEAS.gi.push(i + '.999.' + (21000 + i)); MEAS.flushes.push([i, 57000 + i, 190]); }
Object.assign(YLD, { n: 9999, ms: 999999, max: 99999, afN: 999, afMs: 99999 });
Object.assign(MEAS.fence, { n: 999, late: 999, lo: 999999, hi: 999999, max: 99999, at: 47, pend: 8, cms: 99999, st: 3 });
HID.n = 99; HID.ms = 999999; HID.bail = 999999; MEAS.artNull = 999; LINK.err = 999;
const VISIT = { b: 21 };   // Round 279: the widest visit bucket
const COLD = { n: 999999 }; MEAS.pp = '5.1.' + new Array(12).fill(99999).join('.'); MEAS.ppk = 'Std-venue-texture-rich-n-12345';   // part two: a salted cold load that ran the link probe, every number at its widest
gl.ext = ['WEBGL_compressed_texture_astc', 'EXT_texture_compression_bptc', 'WEBGL_compressed_texture_s3tc', 'EXT_texture_compression_rgtc', 'WEBGL_compressed_texture_etc', 'WEBGL_compressed_texture_etc1', 'WEBKIT_WEBGL_compressed_texture_pvrtc', 'KHR_parallel_shader_compile', 'EXT_disjoint_timer_query_webgl2',
  'EXT_color_buffer_float', 'EXT_color_buffer_half_float', 'OES_texture_float_linear'];   // Round 277: every letter the page knows, and the widest anisotropy
for (let k = 0; k < 6; k++) sceneObjs.push({ isInstancedMesh: k === 3, geometry: { attributes: { position: { array: { byteLength: 9999 * 1048576 } } } }, material: { userData: { wxSurf: k === 2 } } });
outerMeshes.push(sceneObjs[0]); LANE_MATS.push(sceneObjs[1].material);
PERF.ready = 599999; NOW = 600000; measReady();
beacon('ready', { ms: 599999, fail: 48, sf: 'built' });
const q = Object.fromEntries(new URLSearchParams(sent[0].split('?')[1]));
console.log(JSON.stringify({ bytes: sent[0].length, q, keys: Object.keys(q).length }));
'''.replace('BOTH', both).replace('READY', ready).replace('GMF', gmf), touch=True)
        q = o['q']
        self.assertEqual(q['cold'], '1')
        self.assertEqual(q['gf'], '999.999.999999.999999.99999.47.8.99999.3')
        self.assertEqual(len(q['sp'].split(',')), 48)
        self.assertEqual(len(q['gw'].split('.')), 48)
        self.assertEqual(len(q['gi'].split('_')), 48)
        self.assertEqual(len(q['fll'].split('_')), 48)
        self.assertEqual(len(q['l5'].split('_')), 5)
        for e in q['l5'].split('_'):
            self.assertRegex(e, r'^Std-venue-texture-rich-n-\d{3}\.47000$')
        self.assertEqual(q['cap'], 'absre1pktfhl.16384.4.16')
        self.assertEqual(q['vc'], '21', 'Round 279: the visit bucket, never a count')
        self.assertEqual(q['gbf'], '9999.9999.9999.9999.19998.0')
        self.assertEqual(q['gbs'], '911.844.89.172')
        self.assertEqual(len(q['pc']), 80)
        self.assertEqual((q['cs'], len(q['pp'].split('.')), q['ppk']), ('999999', 14, 'Std-venue-texture-rich-n-12345'), "part two: the salt's field and the link probe's two")
        for k in ('ws', 'fs', 'rs', 'lk', 'tu', 'gy', 'gf', 'hd', 'hn', 'bl', 'db', 'on', 'an', 'wn', 'sp', 'prg', 'fl', 'flms', 'flp', 'pu', 'pub', 'gb', 'gbp', 'gbw', 'gbm'):
            self.assertIn(k, q)
        # part two: the bound was 3,072 before the link probe's two fields and the salt's (pp, ppk, cs: 3,135 with every number
        # of theirs at its widest too, on a load that is salted, cold and probed at once). Round 277: cap's three letters and
        # its anisotropy are six bytes more, the ready beacon's only new ones (tf, tt, cv and pl's new numbers ride the run
        # beacons: Textures.test_the_run_beacons_new_fields_at_their_widest). Round 279: vc, the visit bucket, six bytes at its
        # widest (&vc=21)
        self.assertLess(o['bytes'], 3200, 'the longest beacon at its worst, well under nginx\'s 8 KB request line: %d' % o['bytes'])
        print('\n    the ready beacon at its worst: %d bytes, %d fields' % (o['bytes'], o['keys']))

    def test_a_fact_that_throws_costs_only_itself(self):
        o = node(self, r'''
PERF.ready = 1; NOW = 2000; measReady();
renderer.getContext = () => { throw new Error('lost'); };
MEAS.caps = null;
const r = measFacts('ready'), p = measFacts('perf');
console.log(JSON.stringify({ cap: r.cap, db: r.db, gbf: r.gbf, lk: r.lk, pdb: p.db, stl: p.stl }));
''')
        self.assertEqual(o, {'cap': '', 'db': '', 'gbf': '0.0.0.0.0.0', 'lk': '0.0.0.0.0.0.0', 'pdb': '', 'stl': '0.0.0.0.0'})


class Wiring(unittest.TestCase):
    def test_the_beacon_spreads_the_facts(self):
        both = cut(SRC, '  function beaconQuery(st, extra) {', '\n  }\n', inclusive=True)
        a = "    if (st === 'ready') Object.assign(q, safe(() => readyFacts(safe), {}));"
        b = "    Object.assign(q, safe(() => measFacts(st), {}));"
        self.assertIn(b, both)
        self.assertLess(both.index(a), both.index(b))
        self.assertLess(both.index(b), both.index('if (extra) for (const k in extra)'), "a call's own fields still win")
        self.assertIn("ws: nv('workerStart'), fs: nv('fetchStart'), rs: nv('responseStart'),", both)

    def test_the_build_loop(self):
        b = cut(SRC, '  async function build() {', '\n  }\n')
        self.assertIn("      bootMark(s.msg);\n      const yw = stepYield(builtSteps - 1);", b)
        self.assertIn("      await yieldNow();\n      stepWaited(yw);\n      const t0 = performance.now();", b, "the step's ms still starts after its yield")
        self.assertIn("      PERF.steps.push([s.msg, Math.round(performance.now() - t0)]);\n      stepDone(yw);", b)

    def test_the_frame(self):
        f = cut(SRC, '  function frame(now, once) {', '\n  }\n')
        self.assertIn("    pinOccPoll();", f)
        i = f.index('    const tj1 = performance.now();')
        self.assertLess(f.index('    pinOccPoll();'), i)
        self.assertIn('    const tj1 = performance.now();   // Round 229: the marks that split the JavaScript before the draw (measJs)\n    measFrame(rawMs, once);', f)
        order = ['const tj1 = ', 'applyLighting();', 'const tj2 = performance.now();\n    updateTransit(now, dt);', 'updateTraffic(now, dt);', 'const tj3 = performance.now();',
                 'updateHash(now);\n    const tj4 = performance.now();\n    pinOccUpdate(dt);\n    const tPre = performance.now();', 'measJs(tFrame, tj1, tj2, tj3, tj4, tPre);', 'if (LINK.on || !MEAS.lit) measLit();', 'if (!ENTER.lit) enterTick();']
        at = [f.index(x) for x in order]
        self.assertEqual(at, sorted(at))
        # the third part ends with the traffic and, on the line after it, the walkers (Round 227, behind ?people=1): they
        # read the traffic's runs and its view, so their fill is timed with it and not with the steps after
        body = [ln.split('   //')[0] for ln in f.splitlines()]
        k = body.index('    updateTraffic(now, dt);')
        self.assertEqual(body[k + 1:k + 3], ['    if (PEOPLE_ON) peopleStep(now);', '    const tj3 = performance.now();'])
        self.assertEqual(f.count('measLit()'), 1)
        # a cold load's wraps come off before the button can light, on the line before it (a warm load's went at Ready, and
        # the frame's snapshot is taken either way)
        lines = [ln.split('   //')[0] for ln in f.rstrip().splitlines()]
        self.assertEqual(lines[-2:], ['    if (LINK.on || !MEAS.lit) measLit();', '    if (!ENTER.lit) enterTick();'])
        m = cut(BLOCK, '  function measLit() {', '\n  }\n')
        self.assertLess(m.index('LINK.off();'), m.index('if (MEAS.lit) return;'))

    def test_the_small_counters(self):
        self.assertIn("else { MEAS.artNull++; res(null); } }; im.src = src; };", cut(SRC, '  function artImage(src) {', '\n  }\n'))
        self.assertIn("if (!src) { res(null); return; }", cut(SRC, '  function artImage(src) {', '\n  }\n'), 'no source asked is not a load that failed')
        self.assertIn("const tr0=performance.now();trafficReconcile(now);const trMs=performance.now()-tr0;if(trMs>MEAS.traf)MEAS.traf=trMs;", SRC)
        self.assertEqual(SRC.count('trafficReconcile(now);'), 1)
        occ = cut(SRC, '  function occRender(rt, W, H, buf, noInstanced, cam = camera, read = null, noFlats = false) {', '\n  const occUnpack')
        self.assertIn("const r = renderer, hid = [], stood = [], tOcc = performance.now();", occ)
        cap = "    if (pinLab) capNote(pinLab === 'pinsnear', performance.now() - tOcc, r.info && r.info.render);"
        self.assertIn(cap, occ)
        self.assertLess(occ.index('r.render(scene, cam);'), occ.index(cap))
        self.assertLess(occ.index(cap), occ.index('if (read) out = read(); else r.readRenderTargetPixels'), "before the read: a synchronous read is pos's, not the capture's")

    def test_a_computer_s_lost_context_is_beaconed(self):
        h = cut(SRC, "  canvas.addEventListener('webglcontextlost', (e) => {", '\n  });\n')
        line = "    if (!isTouch) beacon('ctxlost', { f: document.visibilityState === 'visible' && performance.now() - shownAt > 5000 ? 1 : 0, ms: Math.round(performance.now()), d: 1, ar: PERF.ready ? 1 : 0, ae: PERF.enterT ? 1 : 0 });"
        self.assertIn(line, h)
        self.assertEqual(h.count("beacon('ctxlost'"), 3, "the phone's two, and the computer's")
        self.assertLess(h.index(line), h.index("el.style.display = 'flex';"))
        self.assertIn("Reload the page to continue exploring.", h, 'what the visitor is told is as it was')
        # run: a computer's loss makes no reload and one beacon
        ctx = cut(SRC, "  canvas.addEventListener('webglcontextlost', (e) => {", '\n  });\n', inclusive=True)
        o = run_node(self, r'''
const out = {};
for (const [touch, ready, enterT] of [[false, 29000, 33000], [false, 0, 0]]) {
  let lost = null; const beacons = [], el = { style: {}, firstElementChild: {} };
  const canvas = { addEventListener: (t, f) => { lost = f; } }, document = { visibilityState: 'visible', getElementById: () => el, addEventListener() {} };
  const performance = { now: () => 60000 }, PERF = { ready, enterT }, isTouch = touch, window = { removeEventListener() {} }, location = { reload: () => beacons.push('RELOAD') };
  const beacon = (st, x) => beacons.push([st, x]); let glDead = false, shownAt = 0, bootHeld = false; const bootClear = () => {}, bootMark = () => {}, sessionStorage = { getItem: () => null, setItem() {} };
  CTX
  lost({ preventDefault() {} });
  out[ready ? 'running' : 'building'] = { beacons, dead: glDead, shown: el.style.display, text: el.firstElementChild.innerHTML };
}
console.log(JSON.stringify(out));
'''.replace('CTX', ctx))
        self.assertEqual(o['running']['beacons'], [['ctxlost', {'f': 1, 'ms': 60000, 'd': 1, 'ar': 1, 'ae': 1}]])
        self.assertEqual(o['building']['beacons'], [['ctxlost', {'f': 1, 'ms': 60000, 'd': 1, 'ar': 0, 'ae': 0}]])
        self.assertEqual((o['running']['dead'], o['running']['shown']), (True, 'flex'))
        self.assertIn('Reload the page', o['running']['text'])


# Round 277 (Step 0 of the Dec 2 plan: read before spending). A render item the way three r149 keeps one, and the things
# the walk tells apart
WALK = r"""
const INF = Infinity, DR = (start, count) => ({ start, count });
const geo = (o) => Object.assign({ drawRange: DR(0, INF), index: null, attributes: {} }, o);
const mesh = (ud, g, extra) => Object.assign({ isMesh: true, userData: ud, geometry: g }, extra);
const put = (list, o, m, grp) => { RL[list].push({ object: o, geometry: o.geometry, material: m, group: grp || null }); return o; };
const plain = { userData: {} }, lane = { userData: { wxSurf: true } }, park = { userData: { wxSurf: true } }, wire = { userData: {}, wireframe: true };
const glass = { userData: {}, transparent: true, side: 2, forceSinglePass: false }, single = { userData: {}, transparent: true, side: 2, forceSinglePass: true };
const TREE_MESHES = [];
LANE_MATS.push(lane);
"""


class DrawsByFamily(unittest.TestCase):
    """tf: draw calls and triangles by family, from the main pass's render lists as three left them. The arithmetic is three's
    own (renderObject and renderBufferDirect, r149); on a real GPU the walk's sum is renderer.info to the triangle, which
    the headless runs check at many poses (PERF.tf(true).now.same)."""

    def test_an_item_is_counted_the_way_three_draws_it(self):
        o = node(self, WALK + r'''
const chunk = put('opaque', mesh({}, geo({ index: { count: 300 } })), plain);                                   // 1 call, 100 triangles
const wallM = put('opaque', mesh({ wallPull: true }, geo({ index: { count: 98298 }, drawRange: DR(0, 60) })), plain);   // a pulled wall mesh: the shared index, ten walls drawn
outerMeshes.push(chunk, wallM);
const multi = mesh({}, geo({ index: { count: 900 }, drawRange: DR(0, 600) }));                                   // two groups of one mesh, the second cut by the draw range
put('opaque', multi, plain, { start: 0, count: 300 }); put('opaque', multi, plain, { start: 300, count: 600 });
put('opaque', mesh({}, geo({ attributes: { position: { count: 900 } } })), lane);                                // a road, not indexed: 300
put('opaque', mesh({ tileSet: {} }, geo({ index: { count: 30 } })), plain);                                      // a tile: 10
put('opaque', mesh({}, geo({ index: { count: 60 } })), park);                                                    // a flat: 20
put('opaque', mesh({ treeCard: true }, geo({ index: { count: 6 } }), { isInstancedMesh: true, count: 500 }), plain);   // tree cards: one call, 1,000
TREE_MESHES.push(put('opaque', mesh({}, geo({ index: { count: 240 } }), { isInstancedMesh: true, count: 40 }), plain));   // the survey's crowns: 3,200
put('opaque', mesh({}, geo({ index: { count: 36 } }), { isInstancedMesh: true, count: 50 }), park);              // another instanced mesh, even on a weather-marked material: 600
put('opaque', mesh({}, geo({ index: { count: 36 } }), { isInstancedMesh: true, count: 0 }), plain);              // no instance: no call
put('opaque', mesh({}, geo({ index: { count: 12 }, isInstancedBufferGeometry: true, instanceCount: INF, _maxInstanceCount: 7 })), plain);   // seven instances of four triangles
put('opaque', mesh({}, geo({})), plain);                                                                         // nothing to draw and no end to it: three returns
put('opaque', mesh({}, geo({ index: { count: 30 }, drawRange: DR(60, 30) })), plain);                             // the range starts past the index: three returns
put('opaque', mesh({}, geo({ index: { count: 30 }, drawRange: DR(30, 30) })), plain);                             // an empty draw is still a call three issues
put('transparent', mesh({}, geo({ index: { count: 600 } })), glass);                                             // see-through and two-sided: the back, then the front
put('transparent', mesh({}, geo({ index: { count: 600 } })), single);                                            // told to draw once
put('transparent', { isSprite: true, userData: {}, geometry: geo({ index: { count: 6 } }) }, plain);             // a sprite: two triangles
put('transparent', { isPoints: true, userData: {}, geometry: geo({ attributes: { position: { count: 5000 } } }) }, plain);   // points: a call, no triangle
put('opaque', { isLine: true, userData: {}, geometry: geo({ attributes: { position: { count: 80 } } }) }, plain);            // a line: a call, no triangle
put('opaque', mesh({}, geo({ index: { count: 300 } })), wire);                                                   // a wireframe is lines
renderer.info.render = { calls: 19, triangles: 6080 };
const out = { before: tfField() };
frameNo = 5; capNote(true, 2, { triangles: 1900000, calls: 150 });
out.now = PERF.tf(true).now;
frameNo = 6;
out.next = PERF.tf(true).now.pins;
// anything that transmits makes three draw the opaque list once more
put('transmissive', mesh({}, geo({ index: { count: 3 } })), plain);
out.transmits = PERF.tf(true).now.chunks;
RL.transmissive.length = 0;
out.plain = tfThree();
console.log(JSON.stringify(out));
''')
        n = o['now']
        self.assertEqual(o['before'], '', 'nothing sampled, nothing sent')
        self.assertEqual(n['chunks'], [1, 100])
        self.assertEqual(n['walls'], [1, 20], 'the draw range, not the shared index')
        self.assertEqual(n['flats'], [3, 330], 'a lane material, a tile, a weather-marked flat')
        self.assertEqual(n['trees'], [2, 4200], 'every tree card and the survey\'s meshes')
        self.assertEqual(n['instanced'], [2, 628], 'instances by the mesh\'s count or the geometry\'s; a mesh with none is no call')
        self.assertEqual(n['rest'], [10, 802], 'two groups, an empty draw, a two-sided glass twice, a single pass, a sprite, points, a line, a wireframe')
        self.assertEqual(n['pins'], [150, 1900000], 'the pins\' image the same frame drew, by three\'s own count of it')
        self.assertEqual(o['next'], [0, 0], 'and none in a frame that drew none')
        self.assertEqual(n['items'], 21)
        self.assertEqual((n['three'], n['same']), ([19, 6080], True), 'the families less the pins add up to three\'s own count of the pass')
        self.assertEqual(o['transmits'], [2, 200])
        self.assertEqual(o['plain'], [19, 6080])

    def test_the_post_pipeline_s_own_counts(self):
        o = node(self, WALK + r'''
const POST = { on: true, calls: 640, tris: 7600000 };
renderer.info.render = { calls: 1, triangles: 2 };   // the last quad of the post chain
const a = tfThree();
POST.on = false;
console.log(JSON.stringify([a, tfThree()]));
''')
        self.assertEqual(o, [[640, 7600000], [1, 2]], "under the post pipeline the scene pass's own counts are the ones kept apart")

    def test_one_drawn_frame_in_31_after_the_frame_s_timers(self):
        o = node(self, WALK + r'''
const c = put('opaque', mesh({}, geo({ index: { count: 3000 } })), plain);
outerMeshes.push(c);
renderer.info.render = { calls: 1, triangles: 1000 };
const at = [];
for (let k = 1; k <= 100; k++) { frameNo = k; const n = TF.n; measJs(0, 1, 2, 3, 4, 5); if (TF.n > n) at.push(k); }
console.log(JSON.stringify({ at, every: TF_EVERY, field: tfField(), probe: PERF.tf(), jsN: MEAS.jsN }));
''')
        self.assertEqual(o['every'], 31)
        self.assertEqual(o['at'], [1, 32, 63, 94], 'the first frame after Enter, then every 31st: a prime, in step with no cadence of the frame')
        self.assertEqual(o['field'], '1.1_0.0_0.0_0.0_0.0_0.0_0.0_1.1_4.0.0')
        self.assertEqual(o['probe']['mean'], {'three': [1, 1000], 'chunks': [1, 1000], 'walls': [0, 0], 'flats': [0, 0], 'trees': [0, 0], 'instanced': [0, 0], 'pins': [0, 0], 'rest': [0, 0]})
        self.assertEqual((o['probe']['frames'], o['probe']['err'], o['jsN']), (4, 0, 100))
        # the wiring: measJs is called once a drawn frame after Enter, never for a frame a tool draws (once), after the draw
        # and after the frame's own timers are read, with no other render of the scene in between
        f = cut(SRC, '  function frame(now, once) {', '\n  }\n')
        draw, call = '    if (POST.on) renderPost(scene, camera); else renderer.render(scene, camera);\n', 'measJs(tFrame, tj1, tj2, tj3, tj4, tPre);'
        self.assertEqual((f.count(draw), f.count(call)), (1, 1))
        between = f[f.index(draw) + len(draw):f.index(call)]
        # (the merge: a cost trial's frame, ABTRIAL, goes to its own window in place of the medians, the split and the walk)
        self.assertTrue(between.startswith('    if (ZREV.sub) zrevPresent();\n    if (ab) abFrame(rawMs, tPre - tFrame, performance.now() - tPre);'), between[:120])
        self.assertIn('\n    else if (!once && DPR.live) {', between)
        self.assertEqual(between.count('\n'), 4, 'the present, the trial\'s line, the gate and the pace\'s own line: nothing else between the draw and the walk')
        self.assertNotIn('.render(', between)
        self.assertNotIn('occRender', between)
        self.assertIn('P.sub[i] = performance.now() - tPre;', between, 'jr is read before the walk')
        self.assertIn('MEAS.jsN++; if (TF.err < 3 && MEAS.jsN % TF_EVERY === 1) tfSample(); }', BLOCK)
        walk = cut(BLOCK, '  function tfWalk(w) {', '\n  }\n') + cut(BLOCK, '  function tfSample() {', '\n  }\n')
        for bad in ('gl.', 'getContext', 'getError', 'readPixels', 'fenceSync', 'finish('):
            self.assertNotIn(bad, walk, 'no GL call')

    def test_a_walk_that_throws_costs_only_itself(self):
        o = node(self, r'''
renderer.renderLists = undefined;
for (let k = 0; k < 400; k++) measJs(0, 1, 2, 3, 4, 5);
const p = measFacts('perf');
console.log(JSON.stringify({ n: TF.n, err: TF.err, meas: MEAS.err, tf: p.tf, js: p.js }));
''')
        self.assertEqual(o, {'n': 0, 'err': 3, 'meas': 0, 'tf': '0.0_0.0_0.0_0.0_0.0_0.0_0.0_0.0_0.3.0', 'js': '10.10.10.10.10.400'},
                         'three walks threw and no more were asked for; the beacon says so; nothing else moved')

    def test_a_family_is_decided_once_and_follows_new_chunks(self):
        o = node(self, WALK + r'''
const a = put('opaque', mesh({}, geo({ index: { count: 30 } })), plain);
renderer.info.render = { calls: 1, triangles: 10 };
const first = PERF.tf(true).now;
// a chunk made later joins the list of chunks: the set follows the list's length
const b = put('opaque', mesh({}, geo({ index: { count: 60 } })), plain);
outerMeshes.push(b);
const second = PERF.tf(true).now;
console.log(JSON.stringify({ first: [first.chunks, first.rest], second: [second.chunks, second.rest] }));
''')
        self.assertEqual(o, {'first': [[0, 0], [1, 10]], 'second': [[1, 20], [1, 10]]})

    def test_a_mesh_of_several_materials_is_counted_group_by_group(self):
        """The review of Round 277. The family was decided once a mesh, from the first item of it the walk met, so a mesh
        whose groups wear a flat's material and another's went whole to whichever the sort put first. Now the mesh
        settles it where the mesh can (a chunk, a pulled wall, a tree, an instanced mesh, a tile) and each group's own
        material where it cannot. (MEASURED on both paths: four meshes carry several materials, none straddles.)"""
        o = node(self, WALK + r'''
const both = mesh({}, geo({ index: { count: 900 } }));
put('opaque', both, plain, { start: 0, count: 300 }); put('opaque', both, lane, { start: 300, count: 600 });     // 100 to the rest, 200 to the flats
const flip = mesh({}, geo({ index: { count: 900 } }));
put('opaque', flip, park, { start: 0, count: 600 }); put('opaque', flip, plain, { start: 600, count: 300 });     // the flat's group first this time: 200 and 100
const chunk = mesh({}, geo({ index: { count: 600 } }));
outerMeshes.push(chunk);
put('opaque', chunk, plain, { start: 0, count: 300 }); put('opaque', chunk, lane, { start: 300, count: 300 });   // a chunk is a chunk whatever it wears: 200
put('opaque', mesh({ tileSet: {} }, geo({ index: { count: 60 } })), plain);                                      // and a tile a flat: 20
const bare = { userData: {} }; LANE_MATS.push(bare);
put('opaque', mesh({}, geo({ index: { count: 90 } })), bare);                                                    // a lane material with no weather mark: 30
renderer.info.render = { calls: 8, triangles: 850 };
const a = PERF.tf(true).now;
// a mesh given another material later is counted by the one its item wears now
const swap = put('opaque', mesh({}, geo({ index: { count: 30 } })), plain);
const b = PERF.tf(true).now;
RL.opaque[RL.opaque.length - 1].material = park;
const c = PERF.tf(true).now;
console.log(JSON.stringify({ a: [a.chunks, a.flats, a.rest, a.same], b: [b.flats, b.rest], c: [c.flats, c.rest], kept: [TF.fam.get(both), TF.fam.get(chunk), TF.mfam.get(lane), TF.mfam.get(plain)] }));
''')
        self.assertEqual(o['a'], [[2, 200], [4, 450], [2, 200], True], 'each group to its own material\'s family; the walk still adds up to three\'s count')
        self.assertEqual(o['b'], [[4, 450], [3, 210]])
        self.assertEqual(o['c'], [[5, 460], [2, 200]], 'the same mesh, now a flat')
        self.assertEqual(o['kept'], [-1, 0, 2, 6], 'kept by the mesh where the mesh settles it, by the material where it does not')

    def test_the_two_sets_follow_lists_that_only_grow(self):
        """tfWalk rebuilds its sets of chunks and trees when the chunks' list has another length or the trees' list is
        another array. That is exact while the chunks' list is only ever pushed to (addChunkMesh, as it adds the mesh to
        the scene) and the trees' list is assigned whole and never written in place. A new writer of either list fails
        here, so whoever adds one makes the walk follow it."""
        code = '\n'.join(ln.split('//')[0] for ln in SRC.splitlines())
        writes = lambda name: re.findall(r'\b' + name + r'\s*(?:\.(?:push|pop|shift|unshift|splice|sort|reverse|fill|copyWithin)\s*\(|\.length\s*=(?!=)|\[[^\]\n]*\]\s*=(?!=)|=(?!=))', code)
        self.assertEqual(writes('outerMeshes'), ['outerMeshes =', 'outerMeshes.push('], 'declared, and pushed to in one place')
        self.assertIn('    groupCity.add(m);\n    outerMeshes.push(m);\n', SRC, 'a chunk joins the list as it joins the scene: none is drawn before the list has it')
        self.assertEqual(writes('TREE_MESHES'), ['TREE_MESHES =', 'TREE_MESHES ='], 'declared empty, then assigned whole by the trees\' step')
        walk = cut(BLOCK, '  function tfWalk(w) {', '\n  }\n')
        self.assertIn('if (!T.outer || T.oN !== outerMeshes.length || T.tA !== trees || T.tN !== trees.length) {', walk)
        o = node(self, WALK.replace('const TREE_MESHES = [];', 'let TREE_MESHES = [];') + r'''
const t1 = put('opaque', mesh({}, geo({ index: { count: 30 } }), { isInstancedMesh: true, count: 2 }), plain);
const t2 = put('opaque', mesh({}, geo({ index: { count: 60 } }), { isInstancedMesh: true, count: 2 }), plain);
TREE_MESHES = [t1];
const first = PERF.tf(true).now;
TF.fam = new WeakMap();   // (a family is kept by the mesh: only the sets are asked about here)
TREE_MESHES = [t2];       // another array of the same length
const second = PERF.tf(true).now;
console.log(JSON.stringify({ first: [first.trees, first.instanced], second: [second.trees, second.instanced] }));
''')
        self.assertEqual(o, {'first': [[1, 20], [1, 40]], 'second': [[1, 40], [1, 20]]}, 'the trees\' set follows the array itself, not only its length')


class Textures(unittest.TestCase):
    """tt and cv on the settled beacon: GPUMEM's own records, largest first, named by a walk of the scene."""

    BODY = r'''
class TGL { constructor() { this.t2 = null; } getParameter(p) { return p === 0x8069 ? this.t2 : null; } bufferData() {} deleteBuffer() {} texImage2D() {} texStorage2D() {} generateMipmap() {} deleteTexture() {} framebufferTexture2D() {} renderbufferStorage() {} deleteRenderbuffer() {} }
GMI
gpuMemInstall(GPUMEM, [TGL], () => '');
const tg = new TGL(), T2 = 0x0DE1, RGBA8 = 0x8058, R8 = 0x8229, RGBA32F = 0x8814, DEPTH32F = 0x8CAC;
const glTex = (w, h, ifmt, levels) => { const t = {}; tg.t2 = t; tg.texStorage2D(T2, levels || 1, ifmt || RGBA8, w, h); return t; };
const props = new Map();
renderer.properties = { get: (o) => { let q = props.get(o); if (!q) props.set(o, q = {}); return q; } };
const tex = (gl, image) => { const t = { isTexture: true, image: image || null }; if (gl) renderer.properties.get(t).__webglTexture = gl; return t; };
const canvas = (w, h) => ({ width: w, height: h, getContext() {} });
const U = (o) => { const u = {}; for (const k in o) u[k] = { value: o[k] }; return u; };
const mat = (uniforms, extra) => { const m = Object.assign({ type: 'MeshStandardMaterial', userData: {} }, extra); renderer.properties.get(m).uniforms = uniforms; return m; };
const K = (c) => ['standard', 'highp', 3001, 0, '', 0, true, false, false, 0, 0, 2, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 4, 0, 0, 3201, 1, 2, 3001, c].join();
const shadow = tex(glTex(2048, 2048));                                   // a light's shadow map: 16 MB, a framebuffer's
tg.framebufferTexture2D(0x8D40, 0x8CE0, T2, renderer.properties.get(shadow).__webglTexture, 0);
const people = tex(glTex(1728, 1360, RGBA8, 11));                        // with mips: a third more
const names = tex(glTex(4096, 2244, R8, 13));                            // one channel
const badge = tex(glTex(2048, 1024, RGBA8, 12), canvas(2048, 1024));     // an atlas that is drawn again: its canvas is kept, 8 MB of it
const front = tex(glTex(1024, 1024, RGBA8, 11));
const wall0 = tex(glTex(1024, 48, RGBA32F)), wall1 = tex(glTex(1024, 16, RGBA32F));   // two pulled wall meshes' records
const depth = glTex(768, 352, DEPTH32F); tg.framebufferTexture2D(0x8D40, 0x8D00, T2, depth, 0);   // a depth texture no material reads
const loose = glTex(1536, 1536, R8);                                     // nobody names it and no framebuffer has it
const freed = tex(glTex(512, 512), canvas(0, 0));                        // a phone's canvas, let go at its upload
const small = tex(glTex(256, 320), canvas(256, 320));
const pinMat = mat(U({ map: badge, opacity: 1, diffuse: { r: 1 } }));
renderer.properties.get(pinMat).currentProgram = { name: 'MeshBasicMaterial', cacheKey: K('pinAnchor') };
const wallMat = mat(U({ uWallRec: wall1 }));                             // the shared uniform holds the last wall drawn
sceneObjs.push({ isLight: true, shadow: { map: { texture: shadow } }, userData: {} });
sceneObjs.push({ name: '', userData: {}, material: pinMat });            // one of three's slots on a mesh with no name: its program's tag
sceneObjs.push({ name: 'fronts-brick', userData: {}, material: mat(U({ map: front })) });   // a slot on a named mesh
sceneObjs.push({ userData: {}, material: [mat(U({ tPeople: people, directionalShadowMap: [shadow] })), mat(U({ alphaMap: names }))] });
sceneObjs.push({ userData: {}, material: mat(U({ uNames: names })) });   // the same texture through a uniform of the page's own
sceneObjs.push({ userData: { wallTex: wall0, wallPull: true, n: 7 }, material: wallMat });
sceneObjs.push({ userData: { wallTex: wall1, wallPull: true }, material: wallMat });
sceneObjs.push({ userData: {}, material: { type: 'ShaderMaterial', userData: {}, uniforms: U({ uOld: freed, tSmall: small, uNone: null, uNum: 3 }) } });   // never compiled: its own uniforms
const own = tex(glTex(64, 64)); own.name = 'lamp splat (own name)';      // a texture that carries a name keeps it, whatever reads it
sceneObjs.push({ name: 'a-mesh', userData: { held: own }, material: mat(U({ map: own, uSplat: own })) });
'''

    def run_body(self, tail, search=''):
        gmi = cut(SRC, '  function gpuMemInstall(G, classes, where) {', '  function gpuMemWhere() {')
        return node(self, self.BODY.replace('GMI', gmi) + tail, search=search)

    def test_the_five_largest_by_name_and_the_canvases_held(self):
        o = self.run_body(r'''
const out = { facts: texFacts(), settled: measFacts('settled'), perf: Object.keys(measFacts('perf')).join(), late: Object.keys(measFacts('late')).join() };
const T = PERF.textures();
out.named = T.named; out.count = T.textures; out.canvases = T.canvases;
console.log(JSON.stringify(out));
''')
        tt = 'shadowMap-2048x2048.160_tPeople-1728x1360.119_uNames-4096x2244.117_Bas-pinAnchor-map-2048x1024.106_fronts-brick-map-1024x1024.53'
        self.assertEqual(o['facts'], {'tt': tt, 'cv': '2.83.0'})
        # the light names its map before a material's uniform can; a uniform of the page's own wins over three's slot for the
        # same texture; a slot takes the mesh's name, or its program's tag where the mesh has none
        self.assertEqual((o['settled']['tt'], o['settled']['cv']), (tt, '2.83.0'), 'two canvases with pixels (the freed one is not counted), 8.3 MB, the walk\'s ms')
        self.assertNotIn('tt', o['perf'].split(','))
        self.assertNotIn('cv', o['late'].split(','))
        self.assertEqual(o['count'], 12)
        named = {r[0]: r[1:] for r in o['named']}
        self.assertEqual(named['wallTex'], [2, 1, '1024x48'], 'each pulled wall by its mesh\'s own key, before the shared uniform can name the last drawn')
        self.assertNotIn('uWallRec', named)
        self.assertEqual(named['rt'], [1, 1, '768x352'], 'a framebuffer\'s texture no scene material reads')
        self.assertEqual(named['tex'], [1, 2.3, '1536x1536'], 'and one nobody names')
        self.assertEqual(named['uOld'][0], 1, 'a material never compiled is read by its own uniforms')
        self.assertEqual(named['lamp-splat-own-name'][0], 1, "a texture's own name over a userData key, a uniform and a slot")
        for k in ('held', 'uSplat', 'a-mesh-map'):
            self.assertNotIn(k, named)
        self.assertEqual(o['canvases'], [[2048, 1024], [256, 320]])
        for e in tt.split('_'):
            self.assertRegex(e, r'^[A-Za-z0-9-]+\.\d+$')

    def test_without_the_accounting_and_what_a_query_escapes(self):
        o = self.run_body(r'''
GPUMEM.on = false;
const off = measFacts('settled');
GPUMEM.on = true;
// a name longer than the cut, with characters a query would escape
sceneObjs.push({ name: 'a mesh / with: odd_chars & a very long name that goes on and on', userData: {}, material: mat(U({ map: tex(glTex(4096, 4096)) })) });
const long = texFacts().tt.split('_')[0];
renderer.properties = undefined;
const gone = measFacts('settled');
console.log(JSON.stringify({ off: [off.tt === undefined, off.cv], long, gone: [gone.tt === undefined, gone.cv === undefined, gone.stl] }));
''')
        self.assertEqual(o['off'], [True, '2.83.0'], '?gpumem=0: no table, no tt; the canvases need none')
        self.assertEqual(o['long'], 'a-mesh-with-odd-chars-a-map-4096x4096.640', 'the mesh\'s name cut at 24, the slot kept whole, one dash for whatever a query would escape')
        self.assertEqual(o['gone'], [True, True, '0.0.0.0.0'], 'a walk that throws costs tt and cv and nothing else')

    def test_the_run_beacons_new_fields_at_their_widest(self):
        """tf, tt, cv and pl with every number at its widest and five names at the cut: what Round 277 can add to a settled
        beacon (tf and pl to perf and late). MEASURED headless on the phone path a settled beacon is 1,020 bytes whole and a
        perf beacon 834; nginx logs a request line of 8 KB."""
        o = self.run_body(r'''
for (let k = 0; k < 5; k++) sceneObjs.push({ name: 'a-very-long-mesh-name-number-' + k + '-that-is-cut', userData: {}, material: mat(U({ clearcoatRoughnessMap: tex(glTex(16384, 16384 - k, RGBA32F, 15)) })) });
TF.n = 9999; TF.err = 3; TF.ms = 99999; TF.tc = 99999 * 9999; TF.tt = 99999000 * 9999;
Object.assign(MEAS.sl, { ms: 99999.4e3, m: 99999 * 3600 });   // Round 278: 28 hours under 30 m at 3,600 m/s (SL_JUMP at 60 frames), held to 999.9
for (let i = 0; i < 14; i++) TF.sum[i] = (i & 1 ? 99999000 : 99999) * 9999;
Object.assign(PIN_OCC, { landN: 999999, landMs: 9999999, fenceN: 999999, fenceMs: 9999999, pollMs: 9999999, readMs: 9999999 });
const s = measFacts('settled'), q = { tf: s.tf, tt: s.tt, cv: s.cv, pl: s.pl, sl: s.sl };
console.log(JSON.stringify({ q, bytes: new URLSearchParams(q).toString().length }));
''')
        q = o['q']
        self.assertEqual(q['tf'], '_'.join(['99999.99999'] * 8) + '_9999.3.9998')
        self.assertEqual(q['pl'], '999999.9999999.999999.9999999.9999999.9999999')
        self.assertEqual(q['sl'], '99999.9999', 'Round 278: the street pace\'s seconds and speed at their widest')
        self.assertEqual(len(q['tt'].split('_')), 5)
        self.assertEqual(q['tt'].split('_')[0], 'a-very-long-mesh-name-nu-clearcoatRoughnessMap-16384x16384.54477')
        for k, v in q.items():
            self.assertRegex(v, r'^[A-Za-z0-9._-]+$', k)
            self.assertEqual(urllib.parse.quote(v, safe='*-._'), v, 'nothing a query escapes')
            self.assertNotIn('http', v.lower())
        self.assertLess(o['bytes'], 530, 'the five fields at their worst (Round 278: sl is 14 bytes with its name, its speed held to four digits, 511 in all): %d' % o['bytes'])
        print('\n    the run beacons\' new fields at their worst: %d bytes' % o['bytes'])

    def test_the_wiring(self):
        facts = cut(BLOCK, '  function measFacts(st) {', '\n  }\n')
        self.assertIn("      if (st === 'settled') { const T = f(texFacts); if (T) { if (T.tt) o.tt = T.tt; o.cv = T.cv; } }", facts)
        self.assertEqual(BLOCK.count('texFacts()'), 2, 'the definition and the probe: the beacon asks through f, once, at settled')
        names = cut(BLOCK, '  function texNames() {', '\n  }\n')
        for bad in ('getContext(', 'createElement', 'gl.'):
            self.assertNotIn(bad, names, 'no context is asked for and no GL call made')


class PinFences(unittest.TestCase):
    """pl's new numbers. The finding first: the pins' own fence is laid on every WebGL 2 device, a phone too (nothing like
    FENCE_OK gates it), as often as every PIN_OCC_READ_EVERY-th frame. Then the timers, round the calls as they were."""

    def test_the_fence_is_laid_on_a_phone_too(self):
        code = lambda t: '\n'.join(ln.split('//')[0] for ln in t.splitlines())
        occ = cut(SRC, '  const PIN_OCC_MOVE_EVERY = ', '  function pinOccMat() {')
        self.assertIn('const PIN_OCC_READ_EVERY = isTouch ? 4 : 2;', occ)
        cap = cut(SRC, "  function pinOccCapture(kind = 'full') {", '\n  }\n')
        self.assertIn('gl2 = renderer.capabilities.isWebGL2 && !A.off;', cap, 'the read behind a fence is taken wherever WebGL 2 is, whatever the device or the engine')
        self.assertIn('s.read = now || !gl2;', cap)
        read = cut(SRC, '  function pinOccRead() {', '\n  }\n')
        self.assertIn('if (A.sync || frameNo - A.at < PIN_OCC_READ_EVERY) return;', read)
        self.assertIn('if (pinOccIssue(s, ch.cpu.buf))', read)
        issue = cut(SRC, '  function pinOccIssue(s, dst) {', '\n  }\n')
        for word in ('isTouch', 'FENCE_OK', 'window.chrome'):
            for part in (cap, read, issue):
                self.assertNotIn(word, code(part))
        self.assertIn('    pinOccRead();\n', cut(SRC, '  function pinOccUpdate(dt = 1 / 60) {', '\n  }\n'), 'asked every frame a pin stands')
        self.assertIn("const FENCE_OK = !isTouch && typeof window.chrome === 'object' && !!window.chrome", BLOCK, "the build's own fences are the ones a phone never lays")

    def test_the_fence_and_the_polls_are_timed(self):
        issue = cut(SRC, '  function pinOccIssue(s, dst) {', '\n  }\n', inclusive=True)
        poll = cut(SRC, '  function pinOccPoll() {', '\n  }\n', inclusive=True)
        self.assertIn("      const tf0 = performance.now();\n      const f = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);\n      if (!f) throw new Error('no fence');\n      gl.flush();", issue)
        self.assertIn('      PIN_OCC.fenceN++; PIN_OCC.fenceMs += performance.now() - tf0;\n      A.sync = f; A.age = 0; A.issued++;', issue)
        self.assertIn('fenceN: 0, fenceMs: 0, pollMs: 0, readMs: 0,', cut(SRC, '  const PIN_OCC = {', '\n  const pinDepthClear'))
        self.assertIn('      const tr0 = performance.now();', issue)
        self.assertIn('      PIN_OCC.readMs += performance.now() - tr0;\n', issue)
        o = run_node(self, r'''
let NOW = 0; const performance = { now: () => NOW };
let frameNo = 10, signaled = false, dropped = 0, installed = 0;
const PIN_OCC = { w: 4, h: 2, syncN: 0, syncMs: 0, landN: 0, landMs: 0, fenceN: 0, fenceMs: 0, pollMs: 0, readMs: 0, fresh: false };
const PIN_ASYNC = { pbo: null, bytes: 0, sync: null, chan: null, slot: -1, at: -1e9, age: 0, off: false, issued: 0, landed: 0, dropped: 0, checked: false, tick: false };
const pinOccTick = { port2: { postMessage() {} } };
const calls = [];
const gl = { PIXEL_PACK_BUFFER: 1, STREAM_READ: 2, SYNC_GPU_COMMANDS_COMPLETE: 3, SYNC_STATUS: 4, SIGNALED: 5, NO_ERROR: 0,
  getError() { return 0; }, createBuffer() { return {}; }, deleteBuffer() {}, bindBuffer() {}, bufferData() {}, isContextLost() { return false; },
  fenceSync() { calls.push('fenceSync'); NOW += 7; return { f: 1 }; }, flush() { calls.push('flush'); NOW += 1; },
  getSyncParameter() { calls.push('poll'); NOW += 3; return signaled ? 5 : 6; }, deleteSync() {}, getBufferSubData() { calls.push('land'); NOW += 4; } };
const renderer = { getContext: () => gl, readRenderTargetPixels() { calls.push('read'); NOW += 2; } };
function pinOccDrop() { dropped++; }
function pinOccInstall() { installed++; }
ISSUE
POLL
const ch = { cpu: { buf: new Uint8Array(32) }, slots: [{ rt: {} }] }, out = {};
out.issued = pinOccIssue(ch.slots[0], ch.cpu.buf);
out.afterIssue = { fenceN: PIN_OCC.fenceN, fenceMs: PIN_OCC.fenceMs, readMs: PIN_OCC.readMs, sync: !!PIN_ASYNC.sync, syncN: PIN_OCC.syncN, calls: calls.join() };
PIN_ASYNC.chan = ch; PIN_ASYNC.slot = 0;
pinOccPoll(); pinOccPoll();
out.waiting = { pollMs: PIN_OCC.pollMs, landN: PIN_OCC.landN, installed };
signaled = true; pinOccPoll();
out.landed = { pollMs: PIN_OCC.pollMs, landN: PIN_OCC.landN, landMs: PIN_OCC.landMs, syncMs: PIN_OCC.syncMs, installed, fresh: PIN_OCC.fresh };
pinOccPoll();
out.idle = PIN_OCC.pollMs;
gl.fenceSync = () => { NOW += 7; return null; };
out.refused = pinOccIssue(ch.slots[0], ch.cpu.buf);
out.afterRefused = { fenceN: PIN_OCC.fenceN, fenceMs: PIN_OCC.fenceMs, readMs: PIN_OCC.readMs, syncN: PIN_OCC.syncN, off: PIN_ASYNC.off };
console.log(JSON.stringify(out));
'''.replace('ISSUE', issue).replace('POLL', poll))
        self.assertEqual(o['issued'], True)
        self.assertEqual(o['afterIssue'], {'fenceN': 1, 'fenceMs': 8, 'readMs': 2, 'sync': True, 'syncN': 0, 'calls': 'read,fenceSync,flush'}, 'the call and its flush, 7 and 1 ms; the read into the pack buffer apart, 2')
        self.assertEqual(o['waiting'], {'pollMs': 6, 'landN': 0, 'installed': 0}, 'two polls of a fence not yet passed, 3 ms each')
        self.assertEqual(o['landed'], {'pollMs': 9, 'landN': 1, 'landMs': 4, 'syncMs': 4, 'installed': 1, 'fresh': True}, 'the poll that finds it passed, then the landing as it always was')
        self.assertEqual(o['idle'], 9, 'no read in flight: no poll')
        self.assertEqual(o['refused'], False)
        self.assertEqual(o['afterRefused'], {'fenceN': 1, 'fenceMs': 8, 'readMs': 4, 'syncN': 2, 'off': True}, 'a fence the context refuses is no fence: the synchronous read it falls back to is counted as it always was')


class Cap277(unittest.TestCase):
    def test_the_float_letters_and_the_anisotropy(self):
        o = node(self, r'''
const out = {};
out.full = capField();
MEAS.caps = null; gl.ext = ['WEBKIT_EXT_color_buffer_float', 'EXT_color_buffer_half_float']; renderer.capabilities.getMaxAnisotropy = () => 0;
out.none = capField();
MEAS.caps = null; gl.ext = []; delete renderer.capabilities.getMaxAnisotropy;
out.bare = capField();
out.asked = gl.asked;
console.log(JSON.stringify(out));
''')
        self.assertEqual(o, {'full': 'abskl.16384.4.16', 'none': 'fh.16384.4.0', 'bare': '0.16384.4.0', 'asked': 0})
        c = cut(BLOCK, '  function capField() {', '\n  }\n')
        self.assertIn("['f', 'EXT_color_buffer_float'], ['h', 'EXT_color_buffer_half_float'], ['l', 'OES_texture_float_linear']];", c)
        self.assertNotIn('getExtension', c, 'read from the list, never asked for')
        self.assertNotIn('getParameter', c, "three's own cached answer for the anisotropy, not a GL read here")


class BeaconsPy(unittest.TestCase):
    """The capture skill's log reader learns every new field (--all)."""

    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location('beacons_py', BEACONS_PY)
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)

    def test_decode(self):
        d = self.m.decode
        self.assertEqual(d('lk', '144.0.1.3706.52.496.23'), {'programs': 144, 'compile_ms': 0, 'link_ms': 1, 'query_ms': 3706, 'intro_ms': 52, 'drain_ms': 496, 'median_ms': 23})
        self.assertEqual(d('fll', '10.5.2757.60_39.1.2534.40'), [{'step': 10, 'flushes': 5, 'ms': 2757, 'programs': 60}, {'step': 39, 'flushes': 1, 'ms': 2534, 'programs': 40}])
        self.assertEqual(d('l5', 'Std-fabric-wx.112_Sha-f14332.13'), [('Std-fabric-wx', 112), ('Sha-f14332', 13)])
        self.assertEqual(d('gw', '4.6.116.1.225'), {'steps': 5, 'ms': 352, 'longest': [(4, 225), (2, 116), (1, 6), (0, 4), (3, 1)]})
        self.assertEqual(d('cap', 'absk.16384.4'), {'formats': ['ASTC', 'BPTC', 'S3TC', 'parallel-compile'], 'max_texture': 16384, 'max_samples': 4})
        self.assertEqual(d('cap', '0.4096.4')['formats'], [])
        # Round 277: cap's three letters and its fourth number (a line from before them, above, still reads as it did)
        self.assertEqual(d('cap', 'aefhl.16384.4.16'), {'formats': ['ASTC', 'ETC2', 'float-target', 'half-float-target', 'float-linear'], 'max_texture': 16384, 'max_samples': 4, 'max_anisotropy': 16})
        # the pins' fences and polls after the landings; a line from before them still reads
        self.assertEqual(d('pl', '1116.5136.1116.29.5.31'), {'landings': 1116, 'ms': 5136, 'fences': 1116, 'fence_ms': 29, 'poll_ms': 5, 'read_ms': 31})
        self.assertEqual(d('pl', '40.173'), {'landings': 40, 'ms': 173})
        # draws by family: (calls, thousands of triangles) each, three's own count, then the tail
        self.assertEqual(d('tf', '126.1221_74.1045_128.2056_22.99_92.722_34.520_111.901_554.6045_157.0.69'),
                         {'chunks': (126, 1221), 'walls': (74, 1045), 'flats': (128, 2056), 'trees': (22, 99), 'instanced': (92, 722), 'pins': (34, 520), 'rest': (111, 901),
                          'three': (554, 6045), 'frames': 157, 'threw': 0, 'walk_us': 69})
        t = d('tf', '126.1221_74.1045_128.2056_22.99_92.722_34.520_111.901_554.6045_157.0.69')
        # (a real settled beacon's numbers, headless on the phone path: the families less the pins are the main pass, to the
        # rounding of six means)
        self.assertAlmostEqual(sum(t[k][0] for k in ('chunks', 'walls', 'flats', 'trees', 'instanced', 'rest')), t['three'][0], delta=3)
        self.assertAlmostEqual(sum(t[k][1] for k in ('chunks', 'walls', 'flats', 'trees', 'instanced', 'rest')), t['three'][1], delta=3)
        self.assertEqual(d('tf', ''), '')
        # the largest textures as (name, megabytes), the canvases still held
        self.assertEqual(d('tt', 'shadowMap-2048x2048.160_street-names-alphaMap-4096x2244.117_rt-768x1024.60'),
                         [('shadowMap-2048x2048', 16.0), ('street-names-alphaMap-4096x2244', 11.7), ('rt-768x1024', 6.0)])
        self.assertEqual(d('cv', '15.99.4'), {'canvases': 15, 'mb': 9.9, 'walk_ms': 4})
        for k in ('tf', 'tt', 'cv'):
            self.assertIn(k, self.m.RUN2)
        # Round 278: the street pace's seconds under 30 m and the mean ground speed there, with the speed in m/s
        self.assertEqual(d('sl', '125.38'), {'seconds': 125, 'speed_tenths': 38, 'speed_ms': 3.8})
        self.assertEqual(d('sl', '0.0'), {'seconds': 0, 'speed_tenths': 0, 'speed_ms': 0.0})
        self.assertIn('sl', self.m.RUN2)
        self.assertEqual(self.m.FIELDS['pl'], ('landings', 'ms', 'fences', 'fence_ms', 'poll_ms', 'read_ms'))
        self.assertEqual(d('gbs', '911.844.89.120'), {'buffers_mb': 911, 'textures_mb': 844, 'renderbuffers_mb': 89, 'attached_mb': 120})
        self.assertEqual(d('db', '2240x1260'), '2240x1260')
        self.assertEqual(d('gi', ''), '')
        # the fences: the review's two numbers, and a line from before them still reads
        self.assertEqual(d('gf', '14.14.16.1780.4.11.0.2.0'), {'fences': 14, 'late': 14, 'lo_ms': 16, 'hi_ms': 1780, 'longest_lo_ms': 4, 'step': 11, 'pending': 0, 'call_ms': 2, 'state': 'laid'})
        self.assertEqual(d('gf', '1.0.0.0.0.-1.0.73.1')['state'], 'stopped-at-a-slow-call')
        self.assertEqual(d('gf', '0.0.0.0.0.-1.0.0.2')['state'], 'never-laid-here')
        self.assertEqual(d('gf', '0.0.0.0.0.-1.0.0.3')['state'], 'no-fenceSync')
        self.assertEqual(d('gf', '14.3.410.1894.372.5.1'), {'fences': 14, 'late': 3, 'lo_ms': 410, 'hi_ms': 1894, 'longest_lo_ms': 372, 'step': 5, 'pending': 1})
        # the cold line cut again from the median program
        c = self.m.cold_of
        self.assertEqual([c({'cold': '1', 'lk': '144.0.1.4280.45.0.45'}), c({'cold': '0'}), c({}), c({'cold': ''})], ['cold', 'warm', '', ''], "the page's own flag")
        self.assertEqual(c({'cold': '1', 'lk': '144.0.1.4280.45.0.45'}, 60), 'warm', "a load the first cut's 40 ms called cold")
        self.assertEqual(c({'cold': '0', 'lk': '144.0.1.4280.45.0.74'}, 60), 'cold')
        self.assertEqual(c({'cold': '', 'lk': '4.0.0.9.0.0.2'}, 60), '', 'under ten programs there is no verdict to cut again')
        self.assertEqual(c({'cold': '1'}, 60), '')
        # every field measFacts sends is one the reader prints under --all
        facts = cut(BLOCK, '  function measFacts(st) {', '\n  }\n')
        sent = set(re.findall(r"[{,] (\w+): ", facts)) | set(re.findall(r"\bo\.(\w+) = ", facts))
        sent -= {'cold'} - set(self.m.READY2)
        known = set(self.m.READY2) | set(self.m.ENTER2) | set(self.m.RUN2)
        self.assertEqual(sent - known, set(), 'a field the page sends and beacons.py does not print')
        for k in ('lk', 'f1k', 'tu', 'f1t', 'gy', 'gf', 'gbs', 'gbf', 'on', 'stl', 'pl', 'pt', 'eh', 'js', 'fgl'):
            self.assertIn(k, self.m.FIELDS)

    def test_the_sums_since_the_load_as_a_beacon_s_own_window(self):
        """The review of Round 277. The plan asked for the fence's ms per beacon window and the page sends pl as sums
        since the load (the pins count from the first frame; a lost beacon then loses nothing), so the reader takes the
        window: a run beacon's numbers less those of the run beacon before it in the same load."""
        w = self.m.window
        self.assertEqual(self.m.SUMS, ('pl', 'sl'))
        for k in self.m.SUMS:
            self.assertIn(k, self.m.FIELDS)
            self.assertIn(k, self.m.RUN2)
        # the load's first run beacon: the window is the load so far, the numbers as they came, and what a call cost
        self.assertEqual(w('pl', '445.2067.446.18.2.9'),
                         {'landings': 445, 'ms': 2067, 'fences': 446, 'fence_ms': 18, 'poll_ms': 2, 'read_ms': 9, 'ms_a_landing': 4.64, 'ms_a_fence': 0.04, 'ms_a_read': 4.7})
        self.assertEqual(w('pl', '445.2067.446.18.2.9', ''), w('pl', '445.2067.446.18.2.9'))
        # the next: its own two minutes (headless Chrome's real numbers, the phone path)
        self.assertEqual(w('pl', '1116.5136.1116.29.5.31', '445.2067.446.18.2.9'),
                         {'landings': 671, 'ms': 3069, 'fences': 670, 'fence_ms': 11, 'poll_ms': 3, 'read_ms': 22, 'ms_a_landing': 4.57, 'ms_a_fence': 0.02, 'ms_a_read': 4.63})
        # an engine whose fenceSync waits shows in the window it waited in, however long the load has run
        slow = w('pl', '2000.9000.2000.4300.9.60', '1116.5136.1116.29.5.31')
        self.assertEqual((slow['fences'], slow['fence_ms'], slow['ms_a_fence']), (884, 4271, 4.83))
        # a sum that fell is another load's line: nothing may be subtracted
        self.assertIsNone(w('pl', '12.50.12.1.0.0', '445.2067.446.18.2.9'))
        # a line from before Round 277 has the landings alone, and a number the beacon before did not carry is left out
        self.assertEqual(w('pl', '40.172'), {'landings': 40, 'ms': 172, 'ms_a_landing': 4.3})
        self.assertEqual(w('pl', '100.400.100.5.1.2', '40.172'), {'landings': 60, 'ms': 228, 'ms_a_landing': 3.8})
        # nothing landed, nothing to divide by; nothing sent or nothing readable, nothing said
        self.assertEqual(w('pl', '0.0.0.0.0.0'), {'landings': 0, 'ms': 0, 'fences': 0, 'fence_ms': 0, 'poll_ms': 0, 'read_ms': 0, 'ms_a_landing': '', 'ms_a_fence': '', 'ms_a_read': ''})
        for bad in ('', None, 'a.b', '5.x'):
            self.assertIsNone(w('pl', bad))
        self.assertIsNone(w('pl', '5.20', 'a.b'))
        # Round 278: sl's seconds are a sum and its speed the mean over them: a window is its own seconds and the ground
        # covered in them over those seconds; a mean speed that falls is no fall of a sum
        self.assertEqual(w('sl', '125.38'), {'seconds': 125, 'speed_tenths': 38, 'speed_ms': 3.8})
        self.assertEqual(w('sl', '185.30', '125.38'), {'seconds': 60, 'speed_tenths': 13, 'speed_ms': 1.3})
        self.assertEqual(w('sl', '125.38', '125.38'), {'seconds': 0, 'speed_tenths': 0, 'speed_ms': 0.0})
        self.assertIsNone(w('sl', '5.30', '125.38'), 'seconds that fell: another load\'s line')
        # the review: within one load whole seconds and tenths can round the ground a little under 0; only the seconds
        # falling is another load, a ground under 0 reads 0, and no seconds read no speed
        self.assertEqual(w('sl', '125.37', '125.38'), {'seconds': 0, 'speed_tenths': 0, 'speed_ms': 0.0})
        self.assertEqual(w('sl', '126.37', '125.38'), {'seconds': 1, 'speed_tenths': 0, 'speed_ms': 0.0})
        self.assertIsNone(w('sl', '5'))
        # the page does send them as sums since the load, and says so where it composes them
        facts = cut(BLOCK, '  function measFacts(st) {', '\n  }\n')
        self.assertIn("pl: f(() => [PIN_OCC.landN, PIN_OCC.landMs, PIN_OCC.fenceN || 0, PIN_OCC.fenceMs || 0, PIN_OCC.pollMs || 0, PIN_OCC.readMs || 0].map(Math.round).join('.'))", facts)
        self.assertIn("SUMS SINCE THE LOAD", BLOCK)
        self.assertIn("SUMS SINCE THE LOAD", BEACONS_PY.read_text())

    def test_a_log(self):
        ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        def line(ip, **q):
            return '%s - - [10/Nov/2026:16:00:00 +0000] "POST /b?%s HTTP/2.0" 404 0 "-" "%s"\n' % (ip, urllib.parse.urlencode(q), ua)
        log = ''.join([
            # a cold computer: hidden once, its bail, then Ready, Enter and a perf line
            line('1.1.1.1', st='boot', t=900, tch=0, tier=0, cores=12, ms=400, pc='q6,e2,f41,m48,w900,gb871,b520,x260,r91,p165,l1', pv='ready'),
            line('1.1.1.1', st='bail', t=5000, tch=0, tier=0, step='Raising the Outer Districts', cold=''),
            line('1.1.1.1', st='step:Raising the outer districts', t=20000, tch=0, tier=0, ms=15000),
            line('1.1.1.1', st='ready', t=60000, tch=0, tier=0, ms=59000, cold=1, lk='144.0.1.48000.52.496.330', l5='Std-fabric-wx.812_Sha-f14332.640', fll='10.5.27570.60', gw='4.6.116', gf='14.3.410.1894.372.5.1',
                 hd=12000, hn=1, bl=5000, cap='bs.16384.8', db='1920x1080', gbs='911.844.89.120', gbf='459.177.92.28.153.0'),
            line('1.1.1.1', st='enter', t=70000, tch=0, tier=0, ms=70000, cold=1, f1p=24, f1k='27.0.0.9000.3.82', lit=9100, eb=0),
            line('1.1.1.1', st='perf', t=130000, tch=0, tier=0, p50=50, stl='3.2100.2.1800.1300', js='4.8.172.99.60.440', eh='0.87.13.0', trm='39.8', gbs='924.1153.99.144',
                 tf='126.1221_74.1045_128.2056_22.99_92.722_34.520_111.901_554.6045_157.0.69', pl='445.2067.446.18.2.9'),
            line('1.1.1.1', st='settled', t=250000, tch=0, tier=0, p50=50, tt='shadowMap-2048x2048.160_wallTex-1024x48.8', cv='15.99.4', pl='1116.5136.1116.29.5.31'),
            line('1.1.1.1', st='late', t=670000, tch=0, tier=0, p50=50, pl='1500.7000.1500.40.7.44'),
            # (another tab's line run into this load: its sums are smaller, which one load's never are)
            line('1.1.1.1', st='perf', t=700000, tch=0, tier=0, p50=50, pl='12.50.12.1.0.0'),
            # a warm one
            line('2.2.2.2', st='step:Raising the outer districts', t=9000, tch=0, tier=0, ms=6000),
            line('2.2.2.2', st='ready', t=26000, tch=0, tier=0, ms=25500, cold=0, lk='144.0.0.3231.51.0.9'),
            # a bail that no Ready followed, and a computer that lost its context
            line('3.3.3.3', st='bail', t=7000, tch=0, tier=0, step='Fitting Streets', cold=0),
            line('4.4.4.4', st='ctxlost', t=400000, tch=0, tier=0, f=1, d=1, ar=1, ae=1, gb=2176, gbs='924.1153.99.144'),
        ])
        with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as f:
            f.write(log)
        argv = sys.argv
        buf = io.StringIO()
        try:
            sys.argv = ['beacons.py', f.name, '--all']
            with redirect_stdout(buf):
                self.m.main()
        finally:
            sys.argv = argv
            Path(f.name).unlink()
        out = buf.getvalue()
        self.assertIn("bail at t=5000 step='Raising the Outer Districts' cold=: ready came later, at t=60000 (hidden 12000 ms in 1)", out)
        self.assertIn("bail at t=7000 step='Fitting Streets' cold=0: no ready followed", out)
        self.assertIn('ctxlost at t=400000 front=1 computer=1 after_ready=1 after_enter=1 gb=2176 gbs=924.1153.99.144', out)
        self.assertIn("'lk': {'programs': 144, 'compile_ms': 0, 'link_ms': 1, 'query_ms': 48000, 'intro_ms': 52, 'drain_ms': 496, 'median_ms': 330}", out)
        self.assertIn("'l5': [('Std-fabric-wx', 812), ('Sha-f14332', 640)]", out)
        self.assertIn("'cap': {'formats': ['BPTC', 'S3TC'], 'max_texture': 16384, 'max_samples': 8}", out)
        self.assertIn("last session's crumb (pc): q6,e2,f41,m48,w900,gb871,b520,x260,r91,p165,l1 at step ready", out)
        self.assertIn("enter, round two: {'cold': '1', 'f1p': '24', 'f1k': {'programs': 27, 'compile_ms': 0, 'link_ms': 0, 'query_ms': 9000, 'intro_ms': 3, 'drain_ms': 82}, 'lit': '9100', 'eb': '0'}", out)
        self.assertIn("'stl': {'stalls': 3, 'ms': 2100, 'with_programs': 2, 'with_programs_ms': 1800, 'longest_ms': 1300}", out)
        # Round 277: the run beacons' new fields, decoded on their own lines
        self.assertIn("'pl': {'landings': 445, 'ms': 2067, 'fences': 446, 'fence_ms': 18, 'poll_ms': 2, 'read_ms': 9}", out)
        self.assertIn("'tf': {'chunks': (126, 1221), 'walls': (74, 1045), 'flats': (128, 2056), 'trees': (22, 99), 'instanced': (92, 722), 'pins': (34, 520), 'rest': (111, 901), 'three': (554, 6045), 'frames': 157, 'threw': 0, 'walk_us': 69}", out)
        self.assertIn("settled, round two: {'pl': {'landings': 1116, 'ms': 5136, 'fences': 1116, 'fence_ms': 29, 'poll_ms': 5, 'read_ms': 31}, "
                      "'tt': [('shadowMap-2048x2048', 16.0), ('wallTex-1024x48', 0.8)], 'cv': {'canvases': 15, 'mb': 9.9, 'walk_ms': 4}}", out)
        # the review: pl is sums since the load, so each run beacon is followed by its own window, the first's being the
        # load so far (Ready was at t=60000), with what a call cost in it
        self.assertIn("perf, pl in its own window (the load so far, 70 s from Ready): {'landings': 445, 'ms': 2067, 'fences': 446, 'fence_ms': 18, 'poll_ms': 2, 'read_ms': 9, "
                      "'ms_a_landing': 4.64, 'ms_a_fence': 0.04, 'ms_a_read': 4.7}", out)
        self.assertIn("settled, pl in its own window (the 120 s since perf): {'landings': 671, 'ms': 3069, 'fences': 670, 'fence_ms': 11, 'poll_ms': 3, 'read_ms': 22, "
                      "'ms_a_landing': 4.57, 'ms_a_fence': 0.02, 'ms_a_read': 4.63}", out)
        self.assertIn("late, pl in its own window (the 420 s since settled): {'landings': 384, 'ms': 1864, 'fences': 384, 'fence_ms': 11, 'poll_ms': 2, 'read_ms': 13, "
                      "'ms_a_landing': 4.85, 'ms_a_fence': 0.03, 'ms_a_read': 4.92}", out)
        self.assertIn("perf, pl: a sum fell since late, which one load's never does (two loads' lines run together): nothing subtracted", out)
        self.assertEqual(out.count('in its own window'), 3)
        # cold and warm loads are reduced apart
        self.assertIn("('desk', 'Win', '0', 'cold') n= 1", out)
        self.assertIn("('desk', 'Win', '0', 'warm') n= 1", out)
        self.assertIn(' cold: t0=1000 ', out)
        # --coldms cuts the line again from the median program: at 400 the 330 ms load is warm too
        with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as f:
            f.write(log)
        buf = io.StringIO()
        try:
            sys.argv = ['beacons.py', f.name, '--coldms=400']
            with redirect_stdout(buf):
                self.m.main()
        finally:
            sys.argv = argv
            Path(f.name).unlink()
        self.assertIn("('desk', 'Win', '0', 'warm') n= 2", buf.getvalue())
        self.assertNotIn("'cold')", buf.getvalue())


if __name__ == '__main__':
    unittest.main()
