"""Round 277 (consts): five small constants of the phone plan's Batch 1 (items 8, 9, 11 and 12), none of them a shader's
text: four on by default, each with its own hatch, and one tried and left off behind its flag.

1. No cloud's shadow under a cloudless sky, every device: the shade's strength (cloudShU.uCloudSh) times a ramp of the
   live cover from 0.003 to 0.03 under REAL, so a clear sky's strength is 0 and cloudShade returns before its noise.
   ?cloudsh=old.
2. A phone's canopy map on the collision grid's own 4 m: 4096 m over 1024 texels, where 4000 m beat against the swept
   building shadows' 4 m cells (Round 274). ?bshgrid=old.
3. A softer edge on a phone's near shadows: sun.shadow.radius 1.25 under three's plain PCF. ?shradius=1.
4. A phone's near lamp map tried at 512 px over its 400 m, and kept at 256: the round's captures showed no gain for its
   2.0 MB (the review). ?lampnear=512 draws it.
5. A phone's shop-name slots at the computer's 512 by 64, its four rows kept. ?sfslot=half.

Checked here: each constant and its hatch as the page writes them (the page's own lines run under Node for a phone and a
computer, with and without each flag), the canopy map's box against the sweep's cells for random eyes, the ramp's values,
that every flag is read once into a boot-time const, and that the readers the change leans on are as the round found them.
"""
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
APP = (ROOT / 'app.js').read_text()
FLAGS = ('cloudsh=old', 'bshgrid=old', 'shradius=', 'lampnear=512', 'sfslot=half')


def cut(start, end):
    a = APP.index(start)
    return APP[a:APP.index(end, a)]


def line(start):
    a = APP.index(start)
    return APP[a:APP.index('\n', a)]


def code(text):
    """the text less its // comments (a hard-coded size is looked for in what runs, not in what explains)"""
    return '\n'.join(re.sub(r'//.*$', '', l) for l in text.splitlines())


def node(js):
    r = subprocess.run(['node', '-e', js], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise AssertionError(r.stderr[-3000:])
    return json.loads(r.stdout)


# every device and query a constant is read under
COMBOS = ('const out = {}; for (const isTouch of [true, false]) for (const REAL of [true, false]) for (const q of QS) { const location = { search: q }; '
          'out[(isTouch ? "phone" : "computer") + q + (REAL ? "" : " real0")] = (() => { BODY })(); } console.log(JSON.stringify(out));')


def combos(queries, body):
    return node('const QS = ' + json.dumps(queries) + ';\n' + COMBOS.replace('BODY', body))


class Flags(unittest.TestCase):
    def test_each_flag_is_read_once_at_boot(self):
        # one regex a flag in the whole page, on a const at the page's top level (two spaces in): read once as the page
        # boots, never in a frame or a call
        for f in FLAGS:
            hits = [l for l in APP.splitlines() if '[?&]' + f in code(l)]
            self.assertEqual(len(hits), 1, f)
            self.assertTrue(hits[0].startswith('  const '), (f, hits[0][:80]))

    def test_no_dash_in_the_new_lines(self):
        for f in FLAGS:
            l = next(l for l in APP.splitlines() if '[?&]' + f in l)
            self.assertNotIn('—', l)
            self.assertNotIn('·', l)

    def test_one_probe_reports_all_five(self):
        p = cut('  PERF.consts = () => ({', '  function cloudShadowPatch(')
        for k in ('cloudSh: PERF.cloudSh()', 'canopy:', 'shRadius: sun.shadow.radius', 'lampNear: { size: LAMPNEAR.size', 'sfSlot: SF.slot ?'):
            self.assertIn(k, p)
        # the probes hang on PERF by their own statements: the __dbg literal is untouched
        dbg = line('      window.__dbg = {')
        self.assertNotIn('consts', dbg)
        self.assertNotIn('bshGrid', dbg)


class CloudShade(unittest.TestCase):
    def test_the_strength_takes_the_cover(self):
        self.assertIn("  const CLOUD_SH_OLD = /[?&]cloudsh=old\\b/.test(location.search);\n", APP)
        self.assertIn("  const cloudShRamp = () => (cloudShPin != null ? cloudShPin : REAL && !CLOUD_SH_OLD ? smooth(0.003, 0.03, WX.cover) : 1);\n", APP)
        # the probe's pin is nobody's but the probe's: declared null, written in PERF.cloudSh alone
        self.assertIn("  let cloudShPin = null;", APP)
        self.assertEqual(len(re.findall(r'cloudShPin\s*=[^=]', APP)), 2)
        light = cut('  function applyLighting() {', '  // --- time panel')
        self.assertIn("    cloudShU.uCloudSh.value = (REAL ? 1 : 0.85) * dayF * (1 - 0.5 * WXFX.gloom) * cloudShRamp();", light)
        self.assertEqual(len(re.findall(r'uCloudSh\.value\s*=', APP)), 1)   # one writer
        # the cover it reads is the one the sky draws its clouds by, and the sky draws none under the ramp's foot
        self.assertIn('skyMat.uniforms.uCloud.value = WX.cover;', light)
        self.assertIn("'  if (h > 0.01 && uCloud > 0.003) {\\n' +", APP)
        self.assertIn('if (uCloud < 0.003) discard;', APP)

    def test_the_shader_is_as_it_was(self):
        f = cut('  function cloudShadowPatch(shader, worldExpr) {', '  function wxSurfacePatch(shader) {')
        # the early return the ramp reaches, the threshold that shaded a cloudless sky, the strength as the last factor
        self.assertIn("'float cloudShade(vec2 wp){ if (uCloudSh <= 0.0) return 0.0; vec2 cp =", f)
        self.assertIn('float thr = 0.60 - clamp(uCloudCov, 0.0, 1.0) * 0.40; return', f)
        self.assertIn("' * uCloudSh; }',", f)
        self.assertNotIn('CLOUD_SH_OLD', f)
        self.assertNotIn('cloudShRamp', f)

    @unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
    def test_the_ramp_and_the_strength(self):
        ramp = line('  const cloudShRamp = ')
        strength = re.search(r'cloudShU\.uCloudSh\.value = ([^;]+);', APP).group(1)
        js = (line('  function clamp(v, a, b)') + '\n' + line('  const smooth = (a, b, x)') + '\n'
              + 'const WX = { cover: 0 }, WXFX = { gloom: 0 }; let REAL = true, CLOUD_SH_OLD = false, dayF = 1, cloudShPin = null;\n' + ramp + '\n'
              + 'const sh = (real, old, cover, day, gloom) => { REAL = real; CLOUD_SH_OLD = old; WX.cover = cover; dayF = day; WXFX.gloom = gloom; return ' + strength + '; };\n'
              + 'const covers = [0, 0.002, 0.003, 0.01, 0.0165, 0.02, 0.03, 0.06, 0.08, 0.22, 0.6, 1];\n'
              + 'console.log(JSON.stringify({ on: covers.map((c) => sh(true, false, c, 1, 0)), old: covers.map((c) => sh(true, true, c, 1, 0)),\n'
              + '  real0: covers.map((c) => sh(false, false, c, 1, 0)), night: sh(true, false, 0.5, 0, 0), gloom: [sh(true, false, 0.9, 0.8, 0.5), sh(true, true, 0.9, 0.8, 0.5)],\n'
              + '  same: covers.filter((c) => c >= 0.03).every((c) => [[1, 0], [0.63, 0.2], [0.31, 1]].every(([d, g]) => sh(true, false, c, d, g) === sh(true, true, c, d, g))),\n'
              + '  pin: (() => { cloudShPin = 1; const a = sh(true, false, 0, 1, 0); cloudShPin = 0; const b = sh(true, false, 0.5, 1, 0); cloudShPin = null; return [a, b, sh(true, false, 0, 1, 0)]; })() }));')
        r = node(js)
        on = r['on']
        self.assertEqual(on[:3], [0, 0, 0])                 # no cloud drawn (the sky's own 0.003): no shade, and the shader returns early
        self.assertEqual(on[6:], [1] * 6)                   # from 3% cover up, the strength as it was: the clear preset's 0.08, snowday's 0.06
        self.assertAlmostEqual(on[4], 0.5, 6)               # the ramp's middle
        self.assertTrue(all(a < b for a, b in zip(on[2:6], on[3:7])), on)   # and it only rises between
        self.assertEqual(r['old'], [1] * 12)                # ?cloudsh=old: blind to the cover, as before the round
        self.assertEqual(r['real0'], [0.85] * 12)           # ?real=0 keeps its own strength, cover or none
        self.assertEqual(r['night'], 0)
        self.assertEqual(r['gloom'][0], r['gloom'][1])      # a storm's deck is far over the ramp
        self.assertTrue(r['same'])                          # to the bit, not nearly
        self.assertEqual(r['pin'], [1, 0, 0])               # the probe's pin holds the ramp either way and lets it go

    def test_the_presets(self):
        # ?wx=clear carries 8% cover and the day after a storm 6%: both over the ramp's head, so neither changes; the
        # cirrus preset's deck is clear (its low and mid layers are 0), so it loses the phantom shade
        self.assertIn('clear: { cloud_cover: 8, weather_code: 0,', APP)
        self.assertIn('snowday: { cloud_cover: 6, weather_code: 0,', APP)
        self.assertIn('cirrus: { cloud_cover: 60, cloud_cover_low: 0, cloud_cover_mid: 0, cloud_cover_high: 60,', APP)


class CanopyGrid(unittest.TestCase):
    def test_the_span_and_its_hatch(self):
        self.assertIn("  const CANOPYMAP = { size: isTouch ? 1024 : 2048, span: isTouch ? (/[?&]bshgrid=old\\b/.test(location.search) ? 4000 : 4096) : 6000, rt: null,", APP)
        # the readers of the span and of the box, as the round found them: the camera, the step, the look-ahead's cap, the box
        upd = cut('  function canopyMapUpdate() {', '\n  }\n')
        self.assertIn('const S = CANOPYMAP.span;\n      CANOPYMAP.cam = new THREE.OrthographicCamera(-S / 2, S / 2, S / 2, -S / 2, 1, 4000);', upd)
        self.assertIn('const S = CANOPYMAP.span, step = S / 16;', upd)
        self.assertIn('canU.uCanBox.value.set(cx - S / 2, cz - S / 2, 1 / S, 1);', upd)
        self.assertEqual(APP.count('CANOPYMAP.span'), 2 + code(cut('  PERF.consts = () => ({', '  function cloudShadowPatch(')).count('CANOPYMAP.span')
                         + code(cut('  PERF.bshGrid = () => {', '\n  };\n')).count('CANOPYMAP.span'))
        self.assertEqual(len(re.findall(r'uCanBox\.value\.set\(', APP)), 1)
        # the shaders read the map through the box alone, the march in metres times the box's 1 / span
        self.assertIn("'  vec2 cuv = vec2((cwp.x - uCanBox.x) * uCanBox.z, 1.0 - (cwp.z - uCanBox.y) * uCanBox.z);',", APP)
        self.assertIn("'    vec2 so = uCanSun.xy * uCanBox.z * vec2(1.0, -1.0);',", APP)
        self.assertIn("'  vec2 buv = vec2((bp.x - uBshBox.x) * uBshBox.z, 1.0 - (bp.y - uBshBox.y) * uBshBox.z);',", APP)
        # and the sweep's window stands on HIT's cells
        self.assertIn('BSH.box.set(J.i0 * HIT_CELL, J.j0 * HIT_CELL, BSH_N * HIT_CELL, 1);', APP)
        self.assertIn('i0: Math.round(cx / HIT_CELL) - BSH_N / 2, j0: Math.round(cz / HIT_CELL) - BSH_N / 2,', APP)

    @unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
    def test_the_values(self):
        body = line('  const CANOPYMAP = {').replace('const CANOPYMAP = ', 'const C = ') + ' return [C.size, C.span];'
        r = combos(['', '?bshgrid=old', '?dev=1&bshgrid=old&dpr=1.6', '?bshgrid=older'], body)
        self.assertEqual(r['phone'], [1024, 4096])
        self.assertEqual(r['phone?bshgrid=old'], [1024, 4000])
        self.assertEqual(r['phone?dev=1&bshgrid=old&dpr=1.6'], [1024, 4000])
        self.assertEqual(r['phone?bshgrid=older'], [1024, 4096])
        for q in ('', '?bshgrid=old', '?dev=1&bshgrid=old&dpr=1.6'):
            self.assertEqual(r['computer' + q], [2048, 6000], q)   # a computer's map is no part of this

    @unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
    def test_every_texel_is_a_cell(self):
        # the page's own numbers and its own two centring rules (asserted above), for 400 random eyes and looks: the map's
        # box against the sweep's cells. At 4096 m every texel of the map is one cell of the sweep, edge on edge; at 4000 m
        # the texels drift across the cells and come back every 166.7 m, the beat the round removes
        cell = int(re.search(r'const HIT_CELL = (\d+),', APP).group(1))
        bn, snap = (int(v) for v in re.search(r'const BSH_N = (\d+), BSH_SNAP = (\d+),', APP).groups())
        self.assertEqual((cell, bn, snap), (4, 1536, 512))
        js = '''
const CELL = %d, BSH_N = %d, SNAP = %d, SIZE = 1024;
let seed = 11; const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
const run = (S) => {
  const step = S / 16, t = S / SIZE; let worst = 0, off = 0, n = 0;
  for (let k = 0; k < 400; k++) {
    const ex = (rnd() - 0.5) * 24000, ez = (rnd() - 0.5) * 30000, ey = rnd() * 900, a = rnd() * 6.2832;
    const ahead = Math.min(Math.max(ey * 2, 0), S * 0.25);
    const cx = Math.round((ex + Math.sin(a) * ahead) / step) * step, cz = Math.round((ez - Math.cos(a) * ahead) / step) * step;
    const bx = cx - S / 2, bz = cz - S / 2;                                             // uCanBox
    const sx = Math.round(ex / SNAP) * SNAP, sz = Math.round(ez / SNAP) * SNAP;
    const wx = (Math.round(sx / CELL) - BSH_N / 2) * CELL, wz = (Math.round(sz / CELL) - BSH_N / 2) * CELL;   // BSH.box
    for (const i of [0, 1, 317, 511, 512, 777, 1023]) for (const [b, w] of [[bx, wx], [bz, wz]]) {
      const c = b + (i + 0.5) * t, u = (c - w) / CELL - 0.5, d = Math.abs(u - Math.round(u));   // a texel's centre, in cells from a cell's centre
      n++; if (d > worst) worst = d; if (d > 1e-9) off++;
    }
  }
  return { texel: t, step, worst, off, n, beat: t === CELL ? null : CELL / Math.abs(CELL - t) * t };
};
console.log(JSON.stringify({ now: run(4096), old: run(4000) }));''' % (cell, bn, snap)
        r = node(js)
        self.assertEqual(r['now']['texel'], cell)
        self.assertEqual(r['now']['step'] % cell, 0)
        self.assertEqual((r['now']['worst'], r['now']['off']), (0, 0))        # every texel's centre is a cell's centre, exactly
        self.assertAlmostEqual(r['old']['texel'], 3.90625)
        self.assertGreater(r['old']['off'], r['old']['n'] * 0.9)              # the old map: nearly none
        self.assertGreater(r['old']['worst'], 0.45)                           # up to half a cell off
        self.assertAlmostEqual(r['old']['beat'], 166.67, 1)

    def test_a_probe_reads_the_map_against_the_sweep(self):
        p = cut('  PERF.bshGrid = () => {', '\n  };\n')
        self.assertIn('renderer.readRenderTargetPixels(CANOPYMAP.rt, h, h, N, N, b);', p)
        self.assertIn('if (!CANOPYMAP.rt || !BSH.out || !BSH.box.w || BSH.job || BSH.dirty) return { ready: false', p)   # never against a sweep in flight
        # a probe's read: nothing in a frame calls it
        self.assertEqual(APP.count('bshGrid'), 2)   # its comment and itself


class ShadowRadius(unittest.TestCase):
    def test_the_radius_and_its_hatch(self):
        self.assertIn("  const SH_RADIUS = (() => { const m = /[?&]shradius=([0-9.]+)/.exec(location.search), v = m ? +m[1] : NaN; return !isTouch ? 1 : v >= 0 ? Math.min(v, 4) : REAL ? 1.25 : 1; })();\n"
                      "  sun.shadow.radius = SH_RADIUS;\n", APP)
        self.assertEqual(len(re.findall(r'\bsun\.shadow\.radius\s*=', APP)), 1)   # set once, at boot; the far light's switch is its own
        # the fixed pair above it stays as tests/test_r8.py pins it
        self.assertIn('  sun.shadow.bias = -0.0004;\n  sun.shadow.normalBias = 1.4;\n', APP)

    def test_why_it_costs_nothing(self):
        # a phone's filter is three's plain PCF, whose taps stand the radius apart; a computer's soft filter has no radius
        self.assertIn('renderer.shadowMap.type = isTouch ? THREE.PCFShadowMap : THREE.PCFSoftShadowMap;', APP)
        three = (ROOT / 'three.min.js').read_text()
        pcf = three[three.index('#if defined( SHADOWMAP_TYPE_PCF )'):three.index('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )')]
        self.assertIn('float dx0 = - texelSize.x * shadowRadius;', pcf)
        self.assertEqual(pcf.count('texture2DCompare('), 17)
        soft = three[three.index('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )'):three.index('#elif defined( SHADOWMAP_TYPE_VSM )')]
        self.assertNotIn('shadowRadius', soft)

    @unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
    def test_the_values(self):
        body = line('  const SH_RADIUS = ').replace('const SH_RADIUS = ', 'return ')
        r = combos(['', '?shradius=1', '?dev=1&shradius=1.5&dpr=1.6', '?shradius=0', '?shradius=9', '?shradius=1.2.3', '?shradius=abc', '?shradius=1.5'], body)
        self.assertEqual(r['phone'], 1.25)
        self.assertEqual(r['phone?shradius=1'], 1)                    # three's default, a phone's edge as it was
        self.assertEqual(r['phone?dev=1&shradius=1.5&dpr=1.6'], 1.5)
        self.assertEqual(r['phone?shradius=0'], 0)
        self.assertEqual(r['phone?shradius=9'], 4)
        self.assertEqual(r['phone?shradius=1.2.3'], 1.25)             # not a number: the default
        self.assertEqual(r['phone?shradius=abc'], 1.25)
        self.assertEqual(r['phone real0'], 1)                         # ?real=0 is the old look whole
        self.assertEqual(r['phone?shradius=1.5 real0'], 1.5)          # (a number asked for is still tried)
        for k, v in r.items():
            if k.startswith('computer'):
                self.assertEqual(v, 1, k)


class NearLampMap(unittest.TestCase):
    def test_the_size_and_its_flag(self):
        # the round tried 512 px and the review kept 256 (no gain seen on the captures for 2.0 MB on every phone): a phone's
        # map is as it was before the round, and 512 px is drawn only where the flag asks for it
        self.assertIn("  const LAMPNEAR = { on: REAL, size: isTouch ? (/[?&]lampnear=512\\b/.test(location.search) ? 512 : 256) : 1024, span: isTouch ? 400 : 640, rt: null,", APP)
        self.assertIn('const LAMP_NEAR_EVERY = isTouch ? 250 : 0;', APP)   # still held while the eye only turns
        self.assertNotIn('lampnear=256', APP)                              # the first cut's hatch is gone with its default

    @unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
    def test_the_values(self):
        body = line('  const LAMPNEAR = {').replace('const LAMPNEAR = ', 'const N = ') + ' return [N.size, N.span, N.on];'
        r = combos(['', '?lampnear=512', '?dev=1&lampnear=512&dpr=1.6', '?lampnear=5120', '?lampnear=256', '?lampnear=1024'], body)
        self.assertEqual(r['phone'], [256, 400, True])                              # a phone's map as Round 276 drew it
        self.assertEqual(r['phone?lampnear=512'], [512, 400, True])
        self.assertEqual(r['phone?dev=1&lampnear=512&dpr=1.6'], [512, 400, True])
        self.assertEqual(r['phone?lampnear=5120'], [256, 400, True])                # the flag is 512 or nothing
        self.assertEqual(r['phone?lampnear=256'], [256, 400, True])
        self.assertEqual(r['phone?lampnear=1024'], [256, 400, True])
        for q in ('', '?lampnear=512', '?dev=1&lampnear=512&dpr=1.6', '?lampnear=256'):
            self.assertEqual(r['computer' + q], [1024, 640, True], q)               # a computer's map is no part of this
        self.assertEqual(r['phone real0'], [256, 400, False])                       # ?real=0 draws no near map at all

    def test_no_tier_reads_the_size(self):
        # Round 218 (Mike: the lamps are no tier's to drop): nothing between the two maps' constants reads a tier, the
        # Graphics choice or the pace, the size's line and its comment included (tests/test_phone_lamps.py holds the rest)
        block = cut('  const LAMPMAP = {', '  const LAMP_NEAR_EVERY')
        self.assertEqual(re.findall(r'\b(TIER2?|LITE|LITE_R|tierAuto|GFX|PACE|GFX_PERF)\b', block), [])

    def test_nothing_holds_a_size(self):
        # the target, the splats and the door lamps all follow LAMPNEAR: no 256 (or any map size) is written into what runs,
        # so the flag's 512 px is one line's change
        upd = cut('  function lampNearUpdate() {', '  function lampLightPatch(')
        dyn = cut('  function lampDynUpdate() {', '  function sfOpenAt(')
        for name, f in (('lampNearUpdate', upd), ('lampDynUpdate', dyn)):
            self.assertEqual(re.findall(r'(?<![\w.])(?:128|256|512|1024)(?![\w.])', code(f)), [], name)
        self.assertIn('new THREE.WebGLRenderTarget(N.size, N.size, {', upd)
        self.assertIn('mu.uNear.value = 1; mu.uPxPerM.value = N.size / S;', upd)
        self.assertIn('R2 = (N.span * 0.75) ** 2;', dyn)
        # the surfaces read it through its box (corner, 1 / span, gain): no texel size in any reader
        self.assertIn('U.uLampNearBox.value.set(cx - S / 2, cz - S / 2, 1 / S, LAMP_GAIN / N.store);', upd)
        self.assertNotIn('uLampNearTexel', APP)

    def test_why_256_px_holds_a_pool(self):
        # the plan's premise was a smear for want of texels. The page's own pool: the core (1 + (r / h)^2)^-1.5 falls to half
        # 0.77 of the head's height out, so under a post-top lantern's 4.1 m glass it is 6.3 m across at half its light,
        # four of a phone's 1.56 m texels (eight at 512 px), and under a door lamp's 2.6 m it is 4 m, two and a half (five);
        # a taller head's is wider. The surfaces read the map through a linear filter
        self.assertIn("vec2(0.5)) * 2.0 / vK; if (d >= 1.0) discard;\\n' +", APP)
        self.assertIn("float f = vN * (pow(1.0 + rh, -1.5) * exp(-rh * rh / uCut4) * (1.0 - d2 * d2) + uSh * exp(-2.2 * d2) * (1.0 - d2));", APP)
        self.assertIn("vH = position.y; vQ = aR / max(position.y, 2.5); vN = 1.0;", APP)                  # r / h, the head never under 2.5 m
        self.assertIn('const POLE_HEAD = { arm: COBRA_HEAD.x, y: COBRA_HEAD.y - COBRA_HEAD.ry, lantern: 4.1 };', APP)
        self.assertIn('add(x, 2.6, z, 5, 0.7, 0.434, 0.224); doors++;', APP)                              # a door lamp, 2.6 m up
        upd = cut('  function lampNearUpdate() {', '  function lampLightPatch(')
        self.assertIn('generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter });', upd)
        half = (2 ** (2 / 3) - 1) ** 0.5            # r / h where the core is half its peak
        self.assertAlmostEqual(half, 0.766, 3)
        lantern, door = 2 * half * 4.1, 2 * half * 2.6
        self.assertAlmostEqual(lantern, 6.28, 2)
        self.assertAlmostEqual(door, 3.99, 2)
        self.assertAlmostEqual(lantern / (400 / 256), 4.0, 1)
        self.assertAlmostEqual(lantern / (400 / 512), 8.0, 1)
        self.assertAlmostEqual(door / (400 / 256), 2.55, 2)
        self.assertAlmostEqual(door / (400 / 512), 5.1, 1)

    def test_the_megabytes(self):
        # half float RGBA with its mips: 8 bytes a texel and a third more. What 512 px would cost, on every phone
        mb = lambda n: n * n * 8 * 4 / 3 / 1048576
        self.assertAlmostEqual(mb(256), 0.67, 2)
        self.assertAlmostEqual(mb(512), 2.67, 2)
        self.assertAlmostEqual(mb(512) - mb(256), 2.0, 2)
        self.assertAlmostEqual(400 / 256, 1.56, 2)
        self.assertAlmostEqual(400 / 512, 0.78, 2)


class ShopNameSlots(unittest.TestCase):
    def test_the_slot_and_its_hatch(self):
        self.assertIn("  const SF_SLOT_HALF = isTouch && (LITE || /[?&]sfslot=half\\b/.test(location.search));\n  function sfNamesInit() {\n"
                      "    const cols = 4, rows = isTouch ? 4 : 8, SWp = SF_SLOT_HALF ? 256 : 512, SHp = SF_SLOT_HALF ? 32 : 64;\n", APP)
        # the grid the shader reads is as it was (a phone's four rows), and it is all the shader reads of the atlas's shape
        self.assertIn('uSfSlots: { value: new THREE.Vector2(4, isTouch ? 4 : 8) },', APP)
        init = cut('  function sfNamesInit(', '  function sfNamesRedraw(')
        self.assertIn('SF_U.uSfNames.value = tex; SF_U.uSfSlots.value.set(cols, rows);', init)
        hook = cut("  // ---- the storefronts' shopfronts (Round 189", '  // ---- the names (Round 189)')
        self.assertIn("'    float cov = textureGrad(uSfNames, su, sfDx * sk, sfDy * sk).r;',", hook)   # the one read, its place and its gradients in the grid's units
        self.assertEqual(hook.count('(uSfNames,'), 1)
        self.assertNotIn('textureSize(uSfNames', hook)
        for word in ('SWp', 'SHp', 'S.SW', 'S.SH'):
            self.assertNotIn(word, hook)
        # the slot's canvas and every copy follow the slot
        flush = cut('  function sfNamesFlush(max) {', '  function sfProbe(')
        self.assertIn('c.width = S.SW; c.height = S.SH;', flush)
        self.assertIn('renderer.copyTextureToTexture(_sfPos.set(col * S.SW, (S.rows - 1 - row) * S.SH), S.cell.tex, S.tex);', flush)
        self.assertIn('const W = S.SW, H = S.SH, pw = Math.min(W, H * asp), x0 = (W - pw) / 2;', cut('  function sfDrawName(', '  const _sfFr'))

    @unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
    def test_the_values(self):
        flag = line('  const SF_SLOT_HALF = ')
        dims = line('    const cols = 4, rows = isTouch ? 4 : 8, SWp = ')
        r = combos(['', '?sfslot=half', '?dev=1&sfslot=half&dpr=1.6', '?sfslot=halfway'], 'const LITE = false; ' + flag + dims + ' return [cols, rows, SWp, SHp, cols * SWp, rows * SHp];')
        # the merge: a phone on a lighter tier keeps the half slots whatever the address says (no megabytes for a tier a
        # phone fell to for want of memory), and a computer is never LITE
        lite = combos(['', '?sfslot=half'], 'const LITE = isTouch; ' + flag + dims + ' return [cols, rows, SWp, SHp, cols * SWp, rows * SHp];')
        for q in ('', '?sfslot=half'):
            self.assertEqual(lite['phone' + q], [4, 4, 256, 32, 1024, 128], q)
            self.assertEqual(lite['computer' + q], [4, 8, 512, 64, 2048, 512], q)
        self.assertEqual(r['phone'], [4, 4, 512, 64, 2048, 256])
        self.assertEqual(r['phone?sfslot=half'], [4, 4, 256, 32, 1024, 128])
        self.assertEqual(r['phone?dev=1&sfslot=half&dpr=1.6'], [4, 4, 256, 32, 1024, 128])
        self.assertEqual(r['phone?sfslot=halfway'], [4, 4, 512, 64, 2048, 256])
        for q in ('', '?sfslot=half', '?dev=1&sfslot=half&dpr=1.6'):
            self.assertEqual(r['computer' + q], [4, 8, 512, 64, 2048, 512], q)   # a computer's atlas is no part of this

    def test_the_megabytes(self):
        # red alone, a byte a texel, a third more with its mips: 0.70 MB where the half slots took 0.17
        mb = lambda w, h: w * h * 4 / 3 / 1048576
        self.assertAlmostEqual(mb(2048, 256), 0.67, 2)
        self.assertAlmostEqual(mb(2048, 256) - mb(1024, 128), 0.5, 2)


if __name__ == '__main__':
    unittest.main()
