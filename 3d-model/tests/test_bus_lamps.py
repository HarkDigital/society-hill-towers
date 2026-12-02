"""Round 277 (the phone plan's first batch, item 11): the live SEPTA buses and trolleys carry head and tail lamps.

The Nov 10 research's STREET-6 named them and Round 252 left them unbuilt: at night a live bus was the one dark vehicle in a
lit street, every car round it carrying four lamp points. Now every drawn bus and trolley writes two head lamps and two tail
lamps into a lamp-point set of its own (BUS_LAMPS, vLampPoints in its small-lens mode), on its front and rear faces where its
livery paints them, each seen only from the side it faces, lit by the lamps' photocell.

What is held here:

  * the four lamps of a vehicle at a known place and yaw (busLampSpots, cut from app.js and run under Node), and that at
    every yaw each lamp stands BUS_LAMP_OUT proud of its own end of the body, inside that end's face, facing out of it
    ("no floating orbs", Mike's Round 205 complaint, is this);
  * the places are the livery's own lamps: the transit atlas is bright at the head lamps and red at the tail lamps;
  * the wiring, read from the source: on by default, ?buslamps=0 read once at boot, the set made behind the veil in the
    fleet's own step and drawn empty until Enter lights so its program links there, a lamp only for a vehicle whose body is
    drawn (after the tunnel, off-map, route filter, half-mile and road-tunnel returns), no lamp by day, none with the layer
    off, no tier gate and never the cars' set (CARLAMP is the traffic's and absent at tier 2);
  * no program: the bus lamps add no shader text, no material hook and no cache key; the lamp points keep one source.
"""
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / 'app.js').read_text()


def cut(a, b):
    i = SRC.index(a)
    return SRC[i:SRC.index(b, i)]


def code(text):
    """The text without its comments (a block's code lines, for what it must not mention)."""
    return '\n'.join(re.sub(r'\s+//.*$', '', ln) for ln in text.split('\n') if not ln.lstrip().startswith('//'))


BLOCK = cut("  // ---- the SEPTA buses' and trolleys' lamps (Round 277", '  // ---- the airliner (the realism pass;')
TRANSIT = cut('  function updateTransit(now, dt) {', '  // ---------------------------------------------------------------- layers panel')
FLEET = cut("  step('Rolling out the SEPTA fleet', () => {", '  // ---------------------------------------------------------------- live Indego bike share')

HARNESS = r"""
%(kind)s
%(lamps)s
const out = { at: BUS_LAMP_AT, proud: BUS_LAMP_OUT, cap: BUS_LAMP_CAP, kinds: SEPTA_KIND, cases: [] };
for (const [kind, x, y, z, yaw] of %(cases)s) out.cases.push(Array.from(busLampSpots(kind, x, y, z, yaw, new Float64Array(20))));
console.log(JSON.stringify(out));
"""

# a bus heading east and one heading north at a known place, then both kinds round the compass at places across the city
CASES = [['bus', 100, 12, -50, 0], ['bus', 100, 12, -50, math.pi / 2]]
for i in range(24):
    for kind in ('bus', 'trolley'):
        CASES.append([kind, -1667 + 731.5 * i, 5.55 + 0.37 * i, -390 - 517.25 * i, -math.pi + i * math.pi / 12 + (0.013 if kind == 'bus' else 0.21)])


@unittest.skipUnless(shutil.which('node'), 'Node unavailable')
class Spots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        text = HARNESS % {
            'kind': cut('  const SEPTA_KIND = {', '  const SEPTA_TINT = '),
            'lamps': cut('  const BUS_LAMP_CAP = ', "  // a drawn vehicle's four lamps at the photocell's k"),
            'cases': json.dumps(CASES),
        }
        run = subprocess.run(['node', '-e', text], capture_output=True, text=True, timeout=60)
        if run.returncode:
            raise AssertionError(run.stderr or run.stdout)
        cls.r = json.loads(run.stdout)

    def lamps(self, i):
        q = self.r['cases'][i]
        return [q[k * 5:k * 5 + 5] for k in range(4)]

    def test_a_bus_heading_east(self):
        # 12.2 m long, 2.6 wide, 3.1 high: heads 6.15 m ahead of its middle, 0.988 m either side, 0.837 m over its base;
        # tails 6.15 m behind, 1.131 m either side, 1.674 m up. East is +x and its right is south, +z
        h0, h1, t0, t1 = self.lamps(0)
        for got, want in ((h0, [106.15, 12.837, -49.012, 1, 0]), (h1, [106.15, 12.837, -50.988, 1, 0]),
                          (t0, [93.85, 13.674, -48.869, -1, 0]), (t1, [93.85, 13.674, -51.131, -1, 0])):
            for a, b in zip(got, want):
                self.assertAlmostEqual(a, b, places=9)

    def test_a_bus_heading_north(self):
        # yaw pi / 2 is north, -z (rotY 0 is +x): the heads 6.15 m north of its middle, its right hand to the east
        h0, h1, t0, t1 = self.lamps(1)
        for got, want in ((h0, [100.988, 12.837, -56.15, 0, -1]), (h1, [99.012, 12.837, -56.15, 0, -1]),
                          (t0, [101.131, 13.674, -43.85, 0, 1]), (t1, [98.869, 13.674, -43.85, 0, 1])):
            for a, b in zip(got, want):
                self.assertAlmostEqual(a, b, places=9)

    def test_every_lamp_is_on_its_face_at_every_yaw(self):
        proud = self.r['proud']
        self.assertTrue(0.02 <= proud <= 0.1, proud)   # clear of the face's own depth, never an orb ahead of the body
        for case, q in zip(CASES, self.r['cases']):
            kind, x, y, z, yaw = case
            S, A = self.r['kinds'][kind], self.r['at'][kind]
            c, s = math.cos(yaw), math.sin(yaw)
            for k in range(4):
                px, py, pz, fx, fz = q[k * 5:k * 5 + 5]
                tail, side = k > 1, -1 if k & 1 else 1
                # into the body's own frame, the inverse of the instance's turn about y (three's: x' = x c + z s, z' = -x s + z c)
                dx, dz = px - x, pz - z
                lx, lz, ly = dx * c - dz * s, dx * s + dz * c, py - y
                end = -1 if tail else 1
                self.assertAlmostEqual(lx, end * (S['l'] / 2 + proud), places=6, msg=(case, k))   # on the end's plane, a hair proud
                self.assertAlmostEqual(lz, side * S['w'] * (A['tz'] if tail else A['hz']), places=6, msg=(case, k))
                self.assertAlmostEqual(ly, S['h'] * (A['ty'] if tail else A['hy']), places=6, msg=(case, k))
                self.assertLess(abs(lz), S['w'] / 2 - 0.12, (case, k))        # inside the face, not past its edge
                self.assertTrue(0.5 < ly < S['h'] - 0.5, (case, k))           # and neither at the road nor on the roof
                # it faces out of its own end: a unit vector along the body's axis, away from the body's middle
                self.assertAlmostEqual(math.hypot(fx, fz), 1, places=9)
                self.assertAlmostEqual(fx, end * c, places=9)
                self.assertAlmostEqual(fz, -end * s, places=9)
                self.assertGreater(fx * dx + fz * dz, S['l'] / 2, (case, k))

    def test_the_pairs_mirror_and_the_cap_is_small(self):
        self.assertEqual(set(self.r['at']), set(self.r['kinds']))   # a row for every kind the fleet draws: a kind without one would throw in the frame
        for A in self.r['at'].values():
            for f in ('hy', 'hz', 'ty', 'tz'):
                self.assertTrue(0.2 < A[f] < 0.6, (f, A))
        # four points a vehicle, three attributes of 3, 4 and 2 floats: under the plan's 0.05 MB
        self.assertLess(self.r['cap'] * 4 * (3 + 4 + 2) * 4, 0.05 * 1048576)
        self.assertGreaterEqual(self.r['cap'], 200)   # the half mile round Broad and Walnut held 10 to 25 on a weekday noon


class Livery(unittest.TestCase):
    """BUS_LAMP_AT was measured on the transit atlas: a new livery picture must be measured again."""

    def test_the_lamps_sit_on_the_painted_lamps(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest('PIL unavailable')
        man = json.loads((ROOT / 'vehicle_art.json').read_text())['transit']
        if not (ROOT / man['atlas']).exists():
            self.skipTest('the transit atlas is absent')
        at = json.loads(re.sub(r'(\w+):', r'"\1":', re.search(r'const BUS_LAMP_AT = (\{.*?\});', SRC).group(1)))
        kinds = {k['id']: k for k in man['kinds']}
        self.assertEqual(kinds['trolley']['rear'], kinds['trolley']['front'])   # its rear wears its front view, so its tails take the heads' places
        self.assertEqual((at['trolley']['ty'], at['trolley']['tz']), (at['trolley']['hy'], at['trolley']['hz']))
        for key, rad in (('atlas', 2), ('atlasHalf', 1)):   # the computer's picture and the phone's half
            im = Image.open(ROOT / man[key]).convert('RGB')
            W, H = im.size

            def mean(rect, u, v):   # u across the view, v up from its foot (vehLoft's end views fill the whole face)
                x, y = (rect[0] + u * (rect[2] - rect[0])) * W, (rect[3] - v * (rect[3] - rect[1])) * H
                px = [im.getpixel((int(x) + i, int(y) + j)) for i in range(-rad, rad + 1) for j in range(-rad, rad + 1)]
                return [sum(p[c] for p in px) / len(px) / 255 for c in range(3)]
            for side in (-1, 1):
                r, g, b = mean(kinds['bus']['front'], 0.5 + side * at['bus']['hz'], at['bus']['hy'])
                self.assertGreater(min(r, g, b), 0.5, (key, side))                # a lens, not the blue band beside it
                self.assertLess(max(r, g, b) - min(r, g, b), 0.12, (key, side))
                r, g, b = mean(kinds['bus']['rear'], 0.5 + side * at['bus']['tz'], at['bus']['ty'])
                self.assertTrue(r > 0.6 and r > 3 * g and r > 3 * b, (key, side, r, g, b))   # the upper red lamp of each stack
                for dv in (-0.033, 0.033):   # the trolley's lamp stands between its housing's two lenses
                    r, g, b = mean(kinds['trolley']['front'], 0.5 + side * at['trolley']['hz'], at['trolley']['hy'] + dv)
                    self.assertGreater(min(r, g, b), 0.6, (key, side, dv))


class Wiring(unittest.TestCase):
    def test_on_by_default_with_one_read_of_the_hatch(self):
        self.assertIn("const BUS_LAMPS_ON = !/[?&]buslamps=0\\b/.test(location.search);", SRC)
        self.assertEqual(len(re.findall(r'\[\?&\]buslamps', SRC)), 1)   # read once at boot, never per frame

    def test_made_behind_the_veil_in_the_fleets_step(self):
        self.assertIn('if (BUS_LAMPS_ON && septaArt) { BUS_LAMPS = vLampPoints(BUS_LAMP_CAP * 4, true); BUS_LAMPS.pts.visible = false; }', FLEET)
        self.assertLess(FLEET.index('BUS_LAMPS = vLampPoints('), FLEET.index('septaReady = true;'))
        self.assertEqual(SRC.count('BUS_LAMPS = vLampPoints('), 1)   # nowhere else, and never lazily in a frame
        # drawn empty until the Enter button lights: r149 sets a drawn object's program before it counts its vertices
        end = cut('  function busLampsEnd() {', '  // __dbg.busLamps():')
        self.assertIn('L.end();\n    if (!ENTER.lit) L.pts.visible = true;', end)
        three = (ROOT / 'three.min.js').read_text()
        body = three[three.index('this.renderBufferDirect=function'):]
        self.assertLess(body.index('.useProgram('), body.index('drawRange'))   # the program first, the draw range after

    def test_a_lamp_only_where_the_body_is_drawn(self):
        put = TRANSIT.index('busLampPut(')
        for gate in ("if (v.ug) return;", "if (v.off) return;", "if (SEPTA.filter && v.route !== SEPTA.filter) return;", "if (!nearCam(", "if (v.tun) return;", "if (si < 1600) {", "septaSolid.setMatrixAt(si, _sm);"):
            self.assertLess(TRANSIT.index(gate), put, gate)
        self.assertLess(put, TRANSIT.index('septaPickS[si++] = v;'))
        self.assertEqual(TRANSIT.count('busLampPut('), 1)
        # the same place and turn the instance's matrix takes
        self.assertIn('_sq.setFromAxisAngle(_sup, v.yaw);\n        _sp.set(v.dx, v.gy + 0.22, v.dz);', TRANSIT)
        self.assertIn('if (lampK > 0.02) busLampPut(v.kind, v.dx, v.gy + 0.22, v.dz, v.yaw, lampK, si);', TRANSIT)

    def test_the_photocell_and_the_layer(self):
        self.assertIn('const lampK = BUS_LAMPS ? lampUniform.value : 0;', TRANSIT)   # the lamps' own switch, not the sun's horizon
        off = TRANSIT[TRANSIT.index('if (!SEPTA.on) {'):]
        off = off[:off.index('return;')]
        self.assertIn('busLampsEnd();', off)                # the layer off: the set ends empty
        self.assertEqual(TRANSIT.count('busLampsEnd();'), 2)
        self.assertLess(TRANSIT.index('septaSolid.count = si;'), TRANSIT.rindex('busLampsEnd();'))

    def test_every_tier_and_never_the_cars_set(self):
        c = code(BLOCK) + code(FLEET[FLEET.index('groupCity.add(septaBadge);'):FLEET.index('septaReady = true;')])
        for word in ('TIER', 'LITE', 'isTouch', 'CARLAMP', 'carLamp', 'TRAFFIC'):
            self.assertNotIn(word, c, word)
        self.assertIn('BUS_LAMPS.pts', c)

    def test_no_new_program(self):
        c = code(BLOCK)
        for word in ('ShaderMaterial', 'onBeforeCompile', 'customProgramCacheKey', 'gl_', 'uniform ', 'varying ', '#include', 'new THREE.Points'):
            self.assertNotIn(word, c, word)
        # the lamp points keep one source, and the small-lens mode is a uniform of it
        self.assertEqual(SRC.count("uniforms: { uFocal: { value: 700 }, uSmall: { value: small ? 1 : 0 }, uNightL: nightUniform },"), 1)
        self.assertEqual(SRC.count('function vLampPoints(cap, small) {'), 1)
        # no synchronous GL call either
        for word in ('getError', 'readPixels', 'fenceSync', '.finish('):
            self.assertNotIn(word, c, word)

    def test_the_cars_colours_and_sizes(self):
        # the cars' head lamp is (1, 0.9, 0.74) at 6 on 0.75 m and their tail (1, 0.035, 0.012) at 3.4, lit at 0.8 of the photocell, on 0.6 m
        self.assertIn("vCol = mix(vec3(1.0, 0.9, 0.74) * 6.0, vec3(1.0, 0.035, 0.012) * (3.4 + 4.0 * brake), tail);", SRC)
        self.assertIn("float on = mix(uNight, max(uNight * 0.8, brake * 0.7), tail);", SRC)
        self.assertIn("float ns = uFocal * (0.75 - 0.15 * tail) / d;", SRC)
        put = cut('  function busLampPut(kind, x, y, z, yaw, k, si) {', '  // the frame\'s lamps to the GPU')
        head = [float(v) for v in re.search(r'if \(o < 10\) L\.putFacing\(q\[o\], q\[o \+ 1\], q\[o \+ 2\], ([0-9.]+) \* k, ([0-9.]+) \* k, ([0-9.]+) \* k, ([0-9.]+),', put).groups()]
        tail = [float(v) for v in re.search(r'else L\.putFacing\(q\[o\], q\[o \+ 1\], q\[o \+ 2\], ([0-9.]+) \* k, ([0-9.]+) \* k, ([0-9.]+) \* k, ([0-9.]+),', put).groups()]
        for got, want in zip(head, [6, 5.4, 4.44, 0.75]):
            self.assertAlmostEqual(got, want, places=6)
        for got, want in zip(tail, [3.4 * 0.8, 3.4 * 0.8 * 0.035, 3.4 * 0.8 * 0.012, 0.6]):
            self.assertAlmostEqual(got, want, delta=want * 0.01)
        self.assertIn('if (L.n + 4 > L.cap) return;', put)   # a vehicle's four lamps or none

    def test_the_probe_is_attached_late(self):
        self.assertIn('if (window.__dbg && !window.__dbg.busLamps) window.__dbg.busLamps = busLampsProbe;', TRANSIT)
        self.assertNotIn('busLamps:', SRC)   # not a key of the big debug object
        # the test bus takes its route's kind, so a trolley can be held for the check
        self.assertIn("septaUpsert('v' + id, septaKindOf(route) || 'bus', route,", SRC)


if __name__ == '__main__':
    unittest.main()
