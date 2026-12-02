"""Round 278 (air): the air in the city's grade, the phone plan's Batch 1 item 10 (the verifiers' B11, stage A).

Where the grade lives in the tone chunk (no post pipeline under REAL: every phone, and a computer under ?bloom=0) it
reaches only what three tone maps, and the fog is mixed after it in display colour, so the air, the dome's horizon and the
lights in the air kept their full saturation over a city at 0.84. applyLighting now grades them every frame (airBase,
airGradeFrame) as the chunk grades a surface: in linear light, the chunk's saturation, its contrast about mid grey and its
split tone, then display colour again; the skyglow and the lamps' light in the air (lights added in display colour) by the
saturation on themselves; each in the dome and in the fog alike. The probes (refreshEnv's dome, the city's probe) and the
wet streets' mirror keep the raw colours. ?airgrade=0 keeps today's colours exactly.

Checked here: the flag is read once at boot and gates on the chunk itself; the colour function against the chunk's own
GLSL lines (their literals read from the chunk's text) and the saturation step's own properties (a grey stays that grey,
the luma is kept); and, under Node with a Color of three's own semantics, applyLighting's fog lines, realSky's colour
block and airGradeFrame as the page has them, against realSky's block run on a base graded first: the two agree, the raw
colours kept are exactly the ungraded run's, and with the gate off nothing changes. No shader text is touched.
"""
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
APP = (ROOT / 'app.js').read_text()


def cut(start, end, src=APP):
    a = src.index(start)
    return src[a:src.index(end, a)]


def line(start):
    a = APP.index(start)
    return APP[a:APP.index('\n', a)]


def node(js):
    r = subprocess.run(['node', '-e', js], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise AssertionError(r.stderr[-3000:])
    return json.loads(r.stdout)


# the chunk as the page writes it, and the Round 278 block after it (the flag, the gate, the colour functions)
CHUNK = cut('  if (!POST.on && REAL) {\n    const stub', '  // Round 278 (the phone plan')
AIRDEF = cut('  const AIR_SAT = ', '  const ACES_GLSL = [')
FRAME = cut("  // Round 278: the air in the city's grade (AIRG, beside the tone chunk)", '  function applyLighting() {')
LIGHT = cut('  function applyLighting() {', '  // --- time panel')
REALSKY = cut('  function realSky(', '\n  }\n')

# a Color with three r149's semantics for what these lines call (legacy colour management: set(hex) is the bytes over 255;
# sub stops each channel at 0, add and lerp do not)
COLOR_JS = r'''
class Color {
  constructor(r, g, b) { this.r = 1; this.g = 1; this.b = 1; if (r !== undefined) { if (g === undefined) this.set(r); else this.setRGB(r, g, b); } }
  set(h) { if (h && h.isColor) return this.copy(h); h = Math.floor(h); this.r = (h >> 16 & 255) / 255; this.g = (h >> 8 & 255) / 255; this.b = (h & 255) / 255; return this; }
  setRGB(r, g, b) { this.r = r; this.g = g; this.b = b; return this; }
  copy(c) { this.r = c.r; this.g = c.g; this.b = c.b; return this; }
  clone() { return new Color().copy(this); }
  add(c) { this.r += c.r; this.g += c.g; this.b += c.b; return this; }
  sub(c) { this.r = Math.max(0, this.r - c.r); this.g = Math.max(0, this.g - c.g); this.b = Math.max(0, this.b - c.b); return this; }
  multiplyScalar(s) { this.r *= s; this.g *= s; this.b *= s; return this; }
  lerp(c, a) { this.r += (c.r - this.r) * a; this.g += (c.g - this.g) * a; this.b += (c.b - this.b) * a; return this; }
  toArray() { return [this.r, this.g, this.b]; }
  getHexString() { return [this.r, this.g, this.b].map((v) => ('0' + Math.round(Math.min(Math.max(v, 0), 1) * 255).toString(16)).slice(-2)).join(''); }
}
Color.prototype.isColor = true;
class Vector4 { constructor(x = 0, y = 0, z = 0, w = 1) { this.x = x; this.y = y; this.z = z; this.w = w; } set(x, y, z, w) { this.x = x; this.y = y; this.z = z; this.w = w; return this; } }
const THREE = { Color, Vector4, CustomToneMapping: 5, ACESFilmicToneMapping: 4, NoToneMapping: 0 };
'''


def chunk_numbers():
    """the chunk's own literals, from its GLSL lines: the saturation, the contrast's pivot and power, the split's six"""
    sat = float(re.search(r"c = mix\( vec3\( L \), c, ([0-9.]+) \);", CHUNK).group(1))
    pv, pw, pv2 = re.search(r"c = pow\( max\( c, vec3\( 0\.0 \) \) \* \( 1\.0 / ([0-9.]+) \), vec3\( ([0-9.]+) \) \) \* ([0-9.]+);", CHUNK).groups()
    m = re.search(r"c \*= mix\( vec3\( ([0-9., ]+) \), vec3\( 1\.0 \), smoothstep\( ([0-9.]+), ([0-9.]+), L \) \) \* mix\( vec3\( 1\.0 \), vec3\( ([0-9., ]+) \), smoothstep\( ([0-9.]+), ([0-9.]+), L \) \);", CHUNK)
    lo = [float(v) for v in m.group(1).split(',')]
    hi = [float(v) for v in m.group(4).split(',')]
    return {'sat': sat, 'pivot': float(pv), 'pow': float(pw), 'pivot2': float(pv2), 'lo': lo, 'lo0': float(m.group(2)), 'lo1': float(m.group(3)),
            'hi': hi, 'hi0': float(m.group(5)), 'hi1': float(m.group(6))}


def chunk_grade(rgb, sat_only=False):
    """the chunk's lines after ACES, in Python, on a display colour decoded to linear light, encoded again"""
    n = chunk_numbers()
    dec = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    enc = lambda v: v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
    ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(max((x - a) / (b - a), 0), 1))
    c = [dec(v) for v in rgb]
    L = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    c = [L + n['sat'] * (v - L) for v in c]
    if not sat_only:
        c = [(max(v, 0) / n['pivot']) ** n['pow'] * n['pivot2'] for v in c]
        t0, t1 = ss(n['lo0'], n['lo1'], L), ss(n['hi0'], n['hi1'], L)
        c = [v * (n['lo'][i] + (1 - n['lo'][i]) * t0) * (1 + (n['hi'][i] - 1) * t1) for i, v in enumerate(c)]
        c = [min(max(v, 0), 1) for v in c]
    return [enc(v) for v in c]


class Flag(unittest.TestCase):
    def test_read_once_at_boot(self):
        hits = [l for l in APP.splitlines() if '[?&]airgrade=0' in re.sub(r'//.*$', '', l)]
        self.assertEqual(len(hits), 1)
        self.assertTrue(hits[0].startswith('  const AIRG = { on: '), hits[0][:80])
        self.assertNotIn('—', AIRDEF)
        self.assertNotIn('·', AIRDEF)

    def test_the_gate_is_the_chunk(self):
        # on exactly where the chunk was installed: the renderer tone maps through CustomToneMapping, set only under
        # !POST.on && REAL; the hatch turns it off
        self.assertIn('  const AIRG = { on: renderer.toneMapping === THREE.CustomToneMapping && !/[?&]airgrade=0\\b/.test(location.search), live: false, n: 0,', APP)
        self.assertEqual(APP.count('renderer.toneMapping = THREE.CustomToneMapping;'), 1)
        self.assertIn('  if (!POST.on && REAL) {', CHUNK)
        # the chunk's text is as Round 188 wrote it
        self.assertIn("        '  c = mix( vec3( L ), c, 0.84 );',", CHUNK)
        self.assertIn("        '  c = pow( max( c, vec3( 0.0 ) ) * ( 1.0 / 0.18 ), vec3( 1.05 ) ) * 0.18;',", CHUNK)

    @unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
    def test_the_gate_on_each_device(self):
        stub = "'vec3 CustomToneMapping( vec3 color ) { return color; }'"
        js = COLOR_JS + '''
const out = {};
for (const [name, post, real] of [['phone', false, true], ['phone real0', false, false], ['computer', true, true], ['computer bloom0', false, true], ['computer real0 bloom0', false, false]])
  for (const q of ['', '?airgrade=0', '?dev=1&airgrade=0&dpr=1.6', '?airgrade=00', '?airgrade=1']) {
    out[name + q] = (() => {
      THREE.ShaderChunk = { tonemapping_pars_fragment: 'x\\n' + %s + '\\ny' };
      const location = { search: q }, POST = { on: post }, REAL = real, renderer = { toneMapping: post ? THREE.NoToneMapping : THREE.ACESFilmicToneMapping };
      %s
      %s
      return AIRG.on;
    })();
  }
console.log(JSON.stringify(out));''' % (stub, CHUNK, AIRDEF)
        r = node(js)
        for q in ('', '?airgrade=00', '?airgrade=1'):
            self.assertTrue(r['phone' + q], q)
            self.assertTrue(r['computer bloom0' + q], q)    # a computer without the post pipeline grades as a phone does
            self.assertFalse(r['computer' + q], q)          # the composite grades a computer's air already
            self.assertFalse(r['phone real0' + q], q)
            self.assertFalse(r['computer real0 bloom0' + q], q)
        for q in ('?airgrade=0', '?dev=1&airgrade=0&dpr=1.6'):
            self.assertEqual([v for k, v in r.items() if k.endswith(q)], [False] * 5, q)


@unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
class Colour(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cases = [[0.71, 0.8, 0.843], [0.204, 0.482, 0.663], [0.0, 0.0, 1.0], [0.1, 0.2, 0.9], [0.898, 0.686, 0.537], [0.11, 0.137, 0.173],
                 [0.231, 0.196, 0.173], [0.72, 0.6, 0.45], [0.5, 0.5, 0.5], [0.02, 0.02, 0.02], [0.0, 0.0, 0.0], [1.0, 1.0, 1.0], [0.75, 0.78, 0.8]]
        cls.cases = cases
        js = COLOR_JS + 'const renderer = { toneMapping: 5 }, location = { search: "" };\n' + AIRDEF + '''
const C = %s, run = (f) => C.map((c) => { const k = new THREE.Color(c[0], c[1], c[2]); f(k); return [k.r, k.g, k.b]; });
console.log(JSON.stringify({ full: run((k) => airGrade(k)), sat: run((k) => airGrade(k, AIR_SAT, false)), add: run((k) => airGradeAdd(k)),
  none: run((k) => airGrade(k, 1, false)), consts: [AIR_SAT, AIR_CON] }));''' % json.dumps(cases)
        cls.r = node(js)

    def test_the_constants_are_the_chunks(self):
        n = chunk_numbers()
        self.assertEqual(self.r['consts'], [n['sat'], n['pow']])
        self.assertEqual((n['pivot'], n['pivot2']), (0.18, 0.18))
        # the JavaScript's own split and contrast lines carry the chunk's numbers
        self.assertIn("const airTone = (v, k) => Math.min(Math.max(Math.pow(Math.max(v, 0) / 0.18, AIR_CON) * 0.18 * k, 0), 1);", AIRDEF)
        self.assertIn('const lo = airStep(0, 0.10, L), hi = airStep(0.17, 1, L);', AIRDEF)
        self.assertIn('R = airTone(R, (0.95 + 0.05 * lo) * (1 + 0.035 * hi)); G = airTone(G, 1 + 0.012 * hi); B = airTone(B, (1.14 - 0.14 * lo) * (1 - 0.033 * hi));', AIRDEF)
        self.assertEqual((n['lo'], n['hi'], n['lo0'], n['lo1'], n['hi0'], n['hi1']), ([0.95, 1.0, 1.14], [1.035, 1.012, 0.967], 0.0, 0.1, 0.17, 1.0))

    def test_the_grade_is_the_chunks(self):
        # every colour, a saturated blue among them, lands where the chunk's own lines put a surface of that colour
        for c, got in zip(self.cases, self.r['full']):
            want = chunk_grade(c)
            for a, b in zip(got, want):
                self.assertAlmostEqual(a, b, 9, (c, got, want))
        for c, got in zip(self.cases, self.r['sat']):
            for a, b in zip(got, chunk_grade(c, sat_only=True)):
                self.assertAlmostEqual(a, b, 9, c)

    def test_the_saturation_keeps_a_grey_and_the_luma(self):
        dec = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
        luma = lambda c: 0.2126 * dec(c[0]) + 0.7152 * dec(c[1]) + 0.0722 * dec(c[2])
        for c, got in zip(self.cases, self.r['sat']):
            self.assertAlmostEqual(luma(got), luma(c), 12, c)
            if c[0] == c[1] == c[2]:
                for v in got:
                    self.assertAlmostEqual(v, c[0], 12, c)          # a grey stays that grey
        # a saturated blue goes 16% of the way to its grey in linear light, no more
        blue = self.r['sat'][2]
        self.assertAlmostEqual(dec(blue[2]), 0.0722 + 0.84 * (1 - 0.0722), 12)
        self.assertAlmostEqual(dec(blue[0]), 0.0722 * 0.16, 12)
        # s of 1 and no tone is the identity, to the round trip's precision
        for c, got in zip(self.cases, self.r['none']):
            for a, b in zip(got, c):
                self.assertAlmostEqual(a, b, 12)

    def test_an_added_light(self):
        for c, got in zip(self.cases, self.r['add']):
            L = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
            self.assertAlmostEqual(0.2126 * got[0] + 0.7152 * got[1] + 0.0722 * got[2], L, 12)
            for a, b in zip(got, c):
                self.assertAlmostEqual(a, L + 0.84 * (b - L), 12)
                self.assertGreaterEqual(a, 0)                         # a light never goes negative (fogAPGlow's max(_, 0) stands)


# the frame under Node: applyLighting's fog lines (the base and the weather), realSky's colour block, airGradeFrame, each as
# the page has them, run twice: with the gate on, and with it off on a base graded first (the reference)
SIM = COLOR_JS + r'''
const renderer = { toneMapping: 5 }, location = { search: '' };
__AIRDEF__
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const window = {};
const POST = { on: false }, postU = { uExposure: { value: 1 } }, pUndoColor = () => { throw new Error('no pre-image without the post pipeline'); };
const AP = { on: true };
const scene = { fog: { color: new THREE.Color() } };
const U = { cHorizon: { value: new THREE.Color() }, cZenith: { value: new THREE.Color() }, uGlow: { value: new THREE.Color() }, uTwilight: { value: 0 }, uSunVis: { value: 1 },
  cSun: { value: new THREE.Color() }, uSun: { value: { x: 0.3, y: 0.5, z: 0.8 } }, uSkyFog: { value: new THREE.Vector4() }, uSkyFogC: { value: new THREE.Color() }, uSkyGlowC: { value: new THREE.Color() } };
const skyMat = { uniforms: U };
const apU = { fogAPAnti: { value: new THREE.Color() }, fogAPSunC: { value: new THREE.Color() }, fogAPSun: { value: new THREE.Vector4() }, fogAPGlow: { value: new THREE.Vector4() } };
const _apA = new THREE.Color(), _apS = new THREE.Color(), _apG = new THREE.Color(), _apX = new THREE.Color(), _apY = new THREE.Color(), glowD = new THREE.Color(), _c2 = new THREE.Color();
const lampUniform = { value: 0 };
let WXFX, dayF, night, cover;
__FRAME__
function fogLines(ch) {
  __FOGLINES__
}
function skyBlock(F, cz) {
  const Vd = 45000, Vc0 = 45000, H = 1200, ye = 300, b = 3.912 / 45000, bl = 0;
  __BLOCK__
}
// one frame of the air: the horizon, the fog's base under the weather, the skyglow, realSky's block, then the grade (on),
// or the reference: the base and the skyglow graded first and the block run on them (ref)
function frame(p, mode) {
  WXFX = p.F; dayF = p.dayF; night = p.night; cover = p.cover; lampUniform.value = p.lamp;
  U.uTwilight.value = p.twi; U.cSun.value.setRGB(...p.sun); U.uSunVis.value = p.sunVis;
  const ch = new THREE.Color(...p.ch), cz = new THREE.Color(...p.cz);
  U.cHorizon.value.copy(ch); U.cZenith.value.copy(cz);
  AIRG.on = mode === 'on'; AIRG.live = false;
  fogLines(ch);
  U.uGlow.value.setRGB(0.16, 0.105, 0.065).multiplyScalar(p.glowK);
  if (mode === 'ref') { airGrade(scene.fog.color); airGradeAdd(U.uGlow.value); }
  if (AP.on) skyBlock(p.F, cz);
  if (mode === 'ref') airGrade(U.cHorizon.value);
  if (mode === 'ref' && AP.on) {
    airGradeAdd(U.uSkyGlowC.value);
    const G = apU.fogAPGlow.value, L = 0.2126 * G.x + 0.7152 * G.y + 0.0722 * G.z;
    G.x = L + AIR_SAT * (G.x - L); G.y = L + AIR_SAT * (G.y - L); G.z = L + AIR_SAT * (G.z - L);
  }
  if (AIRG.on) airGradeFrame();
  const g = apU.fogAPGlow.value;
  return { horizon: U.cHorizon.value.toArray(), fog: scene.fog.color.toArray(), anti: apU.fogAPAnti.value.toArray(), sun: apU.fogAPSunC.value.toArray(),
    veil: U.uSkyFogC.value.toArray(), lamps: U.uSkyGlowC.value.toArray(), glow: U.uGlow.value.toArray(), apGlow: [g.x, g.y, g.z],
    raw: { horizon: AIRG.h.toArray(), fog: AIRG.f.toArray(), anti: AIRG.a.toArray(), sun: AIRG.s.toArray(), veil: AIRG.k.toArray(), lamps: AIRG.q.toArray(), glow: AIRG.g.toArray() },
    live: AIRG.live, rk: AIRG.r, tk: AIRG.t };
}
const W0 = { rain: 0, snow: 0, fog: 0, gloom: 0, snowFall: 0, hazeTint: 0 };
const P = {
  noon: { F: W0, dayF: 1, night: 0, cover: 0.08, lamp: 0, twi: 0, sun: [1, 0.97, 0.9], sunVis: 1, ch: [0.71, 0.8, 0.843], cz: [0.204, 0.482, 0.663], glowK: 0 },
  dusk: { F: W0, dayF: 0.45, night: 0.3, cover: 0.2, lamp: 0.6, twi: 0.7, sun: [1, 0.54, 0.25], sunVis: 0.6, ch: [0.898, 0.686, 0.537], cz: [0.24, 0.33, 0.48], glowK: 0.15 },
  night: { F: W0, dayF: 0, night: 1, cover: 0.3, lamp: 1, twi: 0, sun: [1, 0.54, 0.25], sunVis: 0, ch: [0.15, 0.15, 0.16], cz: [0.03, 0.05, 0.1], glowK: 0.56 },
  rain: { F: Object.assign({}, W0, { rain: 0.8, gloom: 0.3 }), dayF: 0.9, night: 0, cover: 0.95, lamp: 0, twi: 0, sun: [1, 0.97, 0.9], sunVis: 1, ch: [0.62, 0.65, 0.68], cz: [0.45, 0.5, 0.55], glowK: 0 },
  fognight: { F: Object.assign({}, W0, { fog: 0.9 }), dayF: 0, night: 1, cover: 0.9, lamp: 1, twi: 0, sun: [1, 0.54, 0.25], sunVis: 0, ch: [0.2, 0.17, 0.15], cz: [0.12, 0.1, 0.09], glowK: 0.4 },
  smoke: { F: Object.assign({}, W0, { hazeTint: 0.8 }), dayF: 1, night: 0, cover: 0.1, lamp: 0, twi: 0, sun: [1, 0.8, 0.6], sunVis: 1, ch: [0.75, 0.7, 0.62], cz: [0.5, 0.55, 0.6], glowK: 0 },
};
const out = {};
for (const k of Object.keys(P)) out[k] = { off: frame(P[k], 'off'), on: frame(P[k], 'on'), ref: frame(P[k], 'ref') };
AP.on = false;
for (const k of ['noon', 'night']) out[k + '-ap0'] = { off: frame(P[k], 'off'), on: frame(P[k], 'on'), ref: frame(P[k], 'ref') };
console.log(JSON.stringify(out));
'''


@unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
class Frame(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fog = cut('    scene.fog.color.copy(ch);\n', '    // night air is shorter', LIGHT)
        block = REALSKY[REALSKY.index('    const fogD = scene.fog.color;\n'):]
        frame = FRAME.replace("    if (window.__dbg && !window.__dbg.airGrade) window.__dbg.airGrade = airProbe;\n", '')
        js = SIM.replace('__AIRDEF__', AIRDEF).replace('__FRAME__', frame).replace('__FOGLINES__', fog).replace('__BLOCK__', block)
        cls.r = node(js)

    def close(self, a, b, places=10, msg=None):
        for x, y in zip(a, b):
            self.assertAlmostEqual(x, y, places, msg)

    def test_the_grade_is_realskys_on_a_graded_base(self):
        for k, v in self.r.items():
            for f in ('horizon', 'fog', 'anti', 'sun', 'veil', 'lamps', 'glow', 'apGlow'):
                self.close(v['on'][f], v['ref'][f], 10, (k, f, v['on'][f], v['ref'][f]))

    def test_the_raw_colours_kept_are_the_ungraded_frames(self):
        for k, v in self.r.items():
            self.assertTrue(v['on']['live'], k)
            for f in ('horizon', 'fog', 'anti', 'sun', 'veil', 'lamps', 'glow'):
                self.assertEqual(v['on']['raw'][f], v['off'][f], (k, f))   # to the bit

    def test_the_gate_off_changes_nothing(self):
        # with the gate off the frame is the page before the round: the shares realSky records are its own values
        for k, v in self.r.items():
            self.assertFalse(v['off']['live'], k)
        n = self.r['rain']['off']
        self.assertEqual(n['rk'], 0.35 * 0.8)
        self.assertEqual(self.r['dusk']['off']['tk'], 0.7 * 0.65)

    def test_it_grades(self):
        # the noon horizon is less blue and as bright or brighter (the contrast lifts a bright colour), the zenith is not
        # touched, the smoke's tan and the rain's grey survive, a night's skyglow is graded on its own
        noon = self.r['noon']
        off, on = noon['off'], noon['on']
        chroma = lambda c: max(c) - min(c)
        self.assertLess(chroma(on['horizon']), chroma(off['horizon']))
        self.assertLess(chroma(on['fog']), chroma(off['fog']))
        sm = self.r['smoke']
        self.assertGreater(sm['on']['fog'][0], sm['on']['fog'][2] + 0.05)   # still tan
        rn = self.r['rain']
        self.assertLess(chroma(rn['on']['fog']), 0.08)
        nt = self.r['night']
        self.assertLess(chroma(nt['on']['glow']), chroma(nt['off']['glow']))
        self.assertLess(chroma(nt['on']['apGlow']), chroma(nt['off']['apGlow']))
        # without the aerial perspective (?ap=0) the fog is the base graded, alone
        ap0 = self.r['noon-ap0']
        self.close(ap0['on']['fog'], ap0['ref']['fog'])
        self.assertEqual(ap0['on']['anti'], ap0['off']['anti'])


class Readers(unittest.TestCase):
    """every reader of a graded colour keeps the colour it must have"""

    def test_applylighting_runs_it(self):
        self.assertIn('    if (AIRG.on) airBase();   // Round 278', LIGHT)
        self.assertIn('    if (AIRG.on) airGradeFrame();   // Round 278', LIGHT)
        a, b, c, d = (LIGHT.index(s) for s in ("scene.fog.color.lerp(_c2.set(0xa88a62)", 'if (AIRG.on) airBase();', 'if (REAL) realSky(', 'if (AIRG.on) airGradeFrame();'))
        self.assertTrue(a < b < c < d)
        # before the probe's bake (refreshEnv reads the raw colours this frame kept) and after the only writers
        self.assertLess(d, LIGHT.index('refreshEnv(); }'))
        self.assertEqual(len(re.findall(r'cHorizon\.value\.copy\(', APP)), 1 + APP.count('E.cHorizon.value.copy(AIRG.h)'))
        self.assertEqual(APP.count('AIRG.live = true'), 1)
        self.assertIn('AIRG.live = true', FRAME)

    def test_realsky_records_its_shares_as_it_mixes(self):
        self.assertIn("fogD.lerp(_apY.setRGB(0.55, 0.58, 0.61).multiplyScalar(0.15 + 0.85 * dayF), AIRG.r = 0.35 * F.rain);", REALSKY)
        self.assertIn('_apA.copy(fogD).lerp(_apX, AIRG.t = U.uTwilight.value * 0.65);', REALSKY)
        # the only lerps of the fog's colour and of the air away from the sun are those two (a new one needs its share)
        self.assertEqual(REALSKY.count('fogD.lerp('), 1)
        self.assertEqual(REALSKY.count('_apA.copy(fogD)'), 1)
        self.assertEqual(REALSKY.count('fogD.add('), 1)
        self.assertIn('_apS.copy(fogD).add(', REALSKY)

    def test_the_probes_take_the_raw_colours(self):
        env = cut('  function refreshEnv() {', '\n  }\n')
        self.assertIn('    if (AIRG.live) { const E = envSky.material.uniforms; E.cHorizon.value.copy(AIRG.h); E.uGlow.value.copy(AIRG.g); E.uSkyFogC.value.copy(AIRG.k); E.uSkyGlowC.value.copy(AIRG.q); }', env)
        self.assertLess(env.index("for (const k of ['uGlow', 'uSkyFogC', 'uSkyGlowC'])"), env.index('if (AIRG.live)'))
        # the city's probe: lent the raw horizon, fog and air for the bake and the tick, from outside the bake's text
        lend = cut('  // Round 278: and under the air\'s grade (AIRG) the bake', '\n  }\n')
        self.assertIn('const live = [skyMat.uniforms.cHorizon.value, scene.fog.color, apU.fogAPAnti.value, apU.fogAPSunC.value], raw = [AIRG.h, AIRG.f, AIRG.a, AIRG.s];', lend)
        self.assertIn('cityEnvBake = airLend(cityEnvBake); cityEnvTick = airLend(cityEnvTick);', lend)
        self.assertNotIn('AIRG', cut('  function cityEnvBake(only) {', '\n  }\n'))
        self.assertLess(APP.index("{ const bake0 = cityEnvBake; cityEnvBake = function (only)"), APP.index('cityEnvBake = airLend(cityEnvBake)'))
        self.assertLess(APP.index('cityEnvBake = airLend(cityEnvBake)'), APP.index('bake: cityEnvBake, cityEnv: CITYENV'))
        # the proxy reads exactly these four of the air's colours
        f = cut('  const CITYENV_GLSL_F = `', '`;')
        self.assertIn('uniform vec3 fogAPSunC, fogAPAnti;', f)
        self.assertNotIn('fogAPGlow', f)
        bake = cut('  function cityEnvBake(only) {', '\n  }\n')
        self.assertIn('U.uHorizon.value.copy(skyMat.uniforms.cHorizon.value).convertSRGBToLinear();', bake)
        self.assertIn('if (scene.fog) U.uAir.value.copy(scene.fog.color); else U.uAir.value.copy(U.uHorizon.value);', bake)
        # the wet streets' mirror takes the raw horizon; the water copies the frame's own raw horizon before any grade
        self.assertIn('pUndoColor(wxWetU.uWxSkyH.value.copy(AIRG.live ? AIRG.h : skyMat.uniforms.cHorizon.value), postU.uExposure.value);', APP)
        self.assertIn('    waterU.uWaterHorizon.value.copy(ch).convertSRGBToLinear();', LIGHT)

    def test_the_streaks_take_the_graded_horizon(self):
        # the rain, the snow and the shells draw display colour to the screen untouched by the chunk: the horizon as drawn
        self.assertIn('rainU.uCol.value.copy(skyMat.uniforms.cHorizon.value).lerp(', APP)
        self.assertIn('snowU.uCol.value.copy(skyMat.uniforms.cHorizon.value);', APP)
        self.assertIn("'  gl_FragColor = vec4(uPost > 0.5 ? vC : pToSRGB(pACES(vC, uExposure)), a);\\n' +", APP)

    def test_no_shader_text(self):
        # the round's lines carry no GLSL: nothing between the chunk and ACES_GLSL is a shader string
        self.assertNotIn("'", re.sub(r'//.*$', '', AIRDEF, flags=re.M).replace("'philly3d", ''))
        for s in (FRAME, AIRDEF):
            self.assertNotIn('onBeforeCompile', s)
            self.assertNotIn('customProgramCacheKey', s)
            self.assertNotIn('ShaderChunk', s)


if __name__ == '__main__':
    unittest.main()
