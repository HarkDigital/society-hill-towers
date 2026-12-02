"""Round 278: the street pace (the phone plan's Batch 1 item 13, its verdict D11; Mike, Nov 30: "Plan a bunch of items that
can make it look sharper and more realistic on a phone").

The flight had no slowdown near the ground and its floor was the DEM plus 2.5 m, so a phone's slowest speed at the pavement
was 27 m/s and the eye could not stand at a person's height. The page's own code is cut from app.js and run under Node:
- THE LAW: with h the eye's height over the drawn ground, k = clamp(h / 12, 0.1, 1) scales only the stick's 0.3 floor and
  the keyboard's base (flyThrottle); a full stick, the shift boost, the wheel's 10 to 500 and flyAltK are untouched;
- THE FLOOR: the drawn ground (eyeGround: the mesh, easing to siteY over the water and the mesh's last 2 m above it, the
  Schuylkill's bank roads, and the built floors noted by eyeDeckNote, eased in from their edges) plus 1.7 m, the water + 2
  under it, and over a parked row the lift parkEyeLift gives (a smooth hump, never a step), asked only while the eye stands
  under the highest lifted eye the car table gives plus 0.35 m, and eased in time (liftEase, the review: a car laid under a
  still eye raises it at 1.5 m/s, never in a frame; a moving eye rides the hump exactly as it lies; it falls at once);
- THE CARS: a moving car whose box comes within reach of the eye dissolves through car.alpha (carEyeK) and comes back;
- ?streetpace=0 is the old law, the old floor, no deck, no lift and no dissolve, to the expression.
"""
import json
import math
from pathlib import Path
import re
import unittest

try:
    from .test_recovery import run_node, cut          # python3 -m unittest tests.test_street_pace
except ImportError:
    from test_recovery import run_node, cut           # python3 -m unittest discover -s tests

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / 'app.js').read_text()
PACE = cut(SRC, '  // ---- the street pace (Round 278', '  // the probe: the reads the floor is made of')
APPLY = cut(SRC, '  function applyFly(dt) {', '\n  }\n', inclusive=True)
PARK = cut(SRC, '  const BUS_DODGE_AHEAD = 3, BUS_DODGE_LONG = 4, PARKED_HIT_CELL = 20;', '  // the widest gap between a box')
BANK = cut(SRC, '  const BANK_BAND = 40, BANK_BLEND = 30;', '  // the bank floor (Round 85')
CAREYE = cut(SRC, '  const CAR_EYE_IN=', '  // the realism pass: past CAR_LOD_D')
ADVANCE = cut(SRC, '  function trafficAdvance(now,dt) {', '  // per vertex of a run: 1 where it runs in a tunnel')
CARS = cut(SRC, '  const CAR_K = ', '  const CAR_OFFW = ')

WORLD = r'''
const location = { search: SEARCH };
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const REAL = true;
const TERRAIN = { water: -7.34 };
let MESH = (x, z) => 10, SITE = (x, z) => 9, LAND = (x, z) => null, LIFT = (x, z) => 0;
const groundMeshY = (x, z) => MESH(x, z), siteY = (x, z) => SITE(x, z), groundMeshLandY = (x, z) => LAND(x, z), parkEyeLift = (x, z) => LIFT(x, z);
let LIM = { top: 1.4324, slope: 1.4324 * 1.25 };   // parkLiftTop at CAR_K 0.88 (a van's lift; tests below read the real one)
const parkLiftTop = () => LIM;
let schEdges = null, schNear = null;
function pointInPoly(x, y, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = pts[i][0], yi = pts[i][1], xj = pts[j][0], yj = pts[j][1];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}
function segDist(px, pz, ax, az, bx, bz) {
  const dx = bx - ax, dz = bz - az, L2 = dx * dx + dz * dz;
  const t = L2 > 0 ? clamp(((px - ax) * dx + (pz - az) * dz) / L2, 0, 1) : 0;
  return Math.hypot(px - ax - dx * t, pz - az - dz * t);
}
const R = (v) => Math.round(v * 10000) / 10000;
'''


# the stubs below change the ground under one point, which the page's never does: FRESH forgets eyeGroundAt's last read and
# the floor's last point, lift and table
FRESH = "\nconst FRESH = () => { STREET.gx = NaN; STREET.px = null; STREET.py = -Infinity; STREET.lift = 0; STREET.lim = null; };\n"


def node(tc, body, search=''):
    return run_node(tc, WORLD.replace('SEARCH', json.dumps(search)) + PACE + FRESH + body)


class TheLaw(unittest.TestCase):
    def test_k_by_height(self):
        o = node(self, 'console.log(JSON.stringify([0, 1.7, 6, 12, 50, -3].map((h) => R(streetPaceK(h)))));')
        self.assertEqual(o, [0.1, round(1.7 / 12, 4), 0.5, 1, 1, 0.1])

    def test_the_stick_and_the_keyboard(self):
        o = node(self, r'''
const out = {};
for (const h of [0, 1.7, 6, 12, 50]) {
  const k = streetPaceK(h);
  out[h] = { stick: [0.01, 0.05, 0.3, 1, 2.4, 3].map((s) => R(flyThrottle(s, true, k))), keys: R(flyThrottle(0, false, k)) };
}
console.log(JSON.stringify(out));
''')
        k17 = 1.7 / 12
        # the stick's floor is 0.3 k: a reach under it is lifted to it, a reach over it is the reach (to 2.4, as before)
        self.assertEqual(o['1.7'], {'stick': [round(0.3 * k17, 4), 0.05, 0.3, 1, 2.4, 2.4], 'keys': round(k17, 4)})
        self.assertEqual(o['0'], {'stick': [0.03, 0.05, 0.3, 1, 2.4, 2.4], 'keys': 0.1})
        self.assertEqual(o['6'], {'stick': [0.15, 0.15, 0.3, 1, 2.4, 2.4], 'keys': 0.5})
        for h in ('12', '50'):   # from 12 m up nothing changes
            self.assertEqual(o[h], {'stick': [0.3, 0.3, 0.3, 1, 2.4, 2.4], 'keys': 1})
        # what that is at fly.speed 90: the keyboard 12.75 m/s at the floor (1.4 at the wheel's 10, 40.8 with shift's 3.2), the
        # lightest stick 3.8 where it was 27
        self.assertAlmostEqual(90 * k17, 12.75, places=2)
        self.assertAlmostEqual(10 * k17, 1.42, places=2)
        self.assertAlmostEqual(90 * 3.2 * k17, 40.8, places=1)
        self.assertAlmostEqual(90 * 0.3 * k17, 3.825, places=3)

    def test_only_the_floor_and_the_base_are_scaled(self):
        # the shift boost, the full stick, the wheel and flyAltK are where they were, and k is read from the eye's ground
        self.assertIn("const boost = walk.keys['shift'] ? 3.2 : 1;", APPLY)
        self.assertIn('const k = STREET_PACE ? streetPaceK(fly.pos.y - Math.max(eyeGroundAt(fly.pos.x, fly.pos.z), TERRAIN.water)) : 1;', APPLY)
        self.assertIn('const jm = flyThrottle(Math.hypot(joy.x, joy.y), joy.active, k);', APPLY)
        self.assertIn('wish.normalize().multiplyScalar(fly.speed * boost * jm * flyAltK());', APPLY)
        self.assertIn('const FLY_ALT_REF = 80, FLY_ALT_MAX = 6;', SRC)
        self.assertIn('const STREET_EYE = 1.7, STREET_PACE_H = 12, STREET_PACE_MIN = 0.1, FLY_STICK_MIN = 0.3, FLY_STICK_MAX = 2.4;', PACE)
        self.assertEqual(APPLY.count('flyFloorY('), 1)
        self.assertIn('const floorY = flyFloorY(fly.pos.x, fly.pos.y, fly.pos.z, dt);', APPLY)
        self.assertIn('fly.pos.y = clamp(fly.pos.y, floorY, 1600);', APPLY)

    def test_the_hatch_is_the_old_law_and_floor(self):
        """?streetpace=0: k is 1, so flyThrottle is the old jm to the bit, and the floor is the old expression."""
        o = node(self, r'''
const old = (s, a) => (a ? Math.max(0.3, Math.min(2.4, s)) : 1);   // Round 277's jm
const oldFloor = (x, z) => Math.max(siteY(x, z, 'ground') + 2.5, TERRAIN.water + 2);   // and its floor
let same = 0, n = 0;
for (let i = 0; i <= 400; i++) for (const a of [true, false]) { const s = i / 100; n++; if (flyThrottle(s, a, 1) === old(s, a)) same++; }
const floors = [];
for (const [m, st] of [[10, 9], [-8, -6], [null, 3], [40, 2]]) { MESH = () => m; SITE = () => st; LIFT = () => 0.9; floors.push([flyFloorY(5, st + 1, 5), oldFloor(5, 5)]); }
eyeDeckNote([[0, 0], [10, 0], [10, 10], [0, 10]], 99);
console.log(JSON.stringify({ on: STREET_PACE, same, n, floors, decks: STREET.decks.length }));
''', search='?dev=1&streetpace=0')
        self.assertFalse(o['on'])
        self.assertEqual(o['same'], o['n'])
        for new, old in o['floors']:
            self.assertEqual(new, old)
        self.assertEqual(o['decks'], 0, 'the hatch notes no deck')
        # and the flag is read once, at boot, into a const, and the page's other flags do not trip it
        self.assertEqual(SRC.count(r'streetpace=0\b/.test('), 1)
        self.assertIn(r"const STREET_PACE = !/[?&]streetpace=0\b/.test(location.search);", PACE)
        o2 = node(self, 'console.log(JSON.stringify([STREET_PACE]));', search='?pace=0&streetpace=01&xstreetpace=0')
        self.assertEqual(o2, [True])


class TheFloor(unittest.TestCase):
    def test_the_drawn_ground_and_the_water(self):
        o = node(self, r'''
const W = TERRAIN.water, out = {};
MESH = () => 10; SITE = () => 12.5; out.mesh = [R(eyeGround(0, 0)), R(flyFloorY(0, 11, 0))];   // the drawn mesh, not the DEM
MESH = () => null; SITE = () => 3; FRESH(); out.core = [R(eyeGround(0, 0)), R(flyFloorY(0, 4, 0))];   // no mesh (the core): siteY
MESH = () => W - 1; SITE = () => W + 2.3; out.water = R(eyeGround(0, 0));                       // over the water: siteY (the bulkhead)
const ease = [];
for (let g = W - 1; g <= W + 4; g += 0.05) { MESH = () => g; ease.push(eyeGround(0, 0)); }
let step = 0, under = 0, dip = Infinity; for (let i = 1; i < ease.length; i++) { step = Math.max(step, Math.abs(ease[i] - ease[i - 1])); under = Math.max(under, W - 1 + 0.05 * i - ease[i]); dip = Math.min(dip, ease[i]); }
out.ease = { step: R(step), under: R(under), dip: R(dip - W), first: R(ease[0]), last: R(ease.at(-1)) };
MESH = () => W - 3; SITE = () => W - 3; FRESH(); out.floorWater = R(flyFloorY(0, 0, 0));        // never under the water + 2
// the Schuylkill's banks: the bank roads stand on the DEM (groundMeshLandY), over the carved slope
schEdges = () => [10, 0]; schNear = () => true; MESH = () => -4; SITE = () => -1; LAND = () => -0.5; out.bank = R(eyeGround(0, 0));
LAND = () => null; out.bankWater = R(eyeGround(0, 0));
schNear = () => false; out.bankFar = R(eyeGround(0, 0));   // no river edge in reach: the mesh, without asking the bank roads
schEdges = null; schNear = null; LAND = () => 0;
console.log(JSON.stringify(out));
''')
        self.assertEqual(o['mesh'], [10, 11.7])
        self.assertEqual(o['core'], [3, 4.7])
        self.assertEqual(o['water'], round(-7.34 + 2.3, 4))
        self.assertLessEqual(o['ease']['under'], 1e-4, 'never under the drawn mesh')
        self.assertGreater(o['ease']['dip'], 2.0, 'through the band the ground dips at most 0.3 m under the bulkhead (2.3 over the water)')
        self.assertLess(o['ease']['step'], 0.1, 'no step: every 5 cm of mesh moves the ground by less than 10 cm')
        self.assertEqual(o['ease']['last'], round(-7.34 + 4, 4), 'above the band it is the mesh alone')
        self.assertEqual(o['floorWater'], round(-7.34 + 2, 4))
        self.assertEqual(o['bank'], -0.5)
        self.assertEqual(o['bankWater'], -1, 'inside the carve the DEM, as siteY gives it')
        self.assertEqual(o['bankFar'], -4)

    def test_the_decks(self):
        """A built floor: in full on it, eased over EYE_DECK_EASE outside its edge, never a step; one laid on the ground
        (y null) stands its lift over siteY; a deck under the ground changes nothing."""
        o = node(self, r'''
MESH = () => 0; SITE = () => 0;
eyeDeckNote([[0, 0], [20, 0], [20, 20], [0, 20]], 3);
eyeDeckNote([[100, 0], [120, 0], [120, 20], [100, 20]], null, 1.2);
eyeDeckNote([[200, 0], [220, 0], [220, 20], [200, 20]], -5);
const at = (x) => R(eyeGround(x, 10));
const walk = []; for (let x = -4; x <= 4; x += 0.01) walk.push(eyeGround(x, 10));
FRESH();
let step = 0; for (let i = 1; i < walk.length; i++) step = Math.max(step, Math.abs(walk[i] - walk[i - 1]));
console.log(JSON.stringify({ on: at(10), edge: at(0), half: at(-1.25), off: at(-2.5), far: at(-30), step: R(step), pier: at(110), pierFloor: R(flyFloorY(110, 2, 10)), under: at(210), n: STREET.decks.length }));
''')
        self.assertEqual(o['n'], 3)
        self.assertEqual((o['on'], o['edge']), (3, 3))
        self.assertEqual(o['half'], 1.5)
        self.assertEqual((o['off'], o['far']), (0, 0))
        self.assertLess(o['step'], 0.03, 'a ramp of 2.5 m: at most 3 cm a centimetre walked')
        self.assertEqual(o['pier'], 1.2)
        self.assertEqual(o['pierFloor'], 2.9)
        self.assertEqual(o['under'], 0)

    def test_the_parked_lift_is_asked_only_low(self):
        """Asked while the eye stands under the highest lifted eye the table gives plus STREET_LIFT_AIR (3.48 m at CAR_K
        0.88, a van's lifted eye 3.13), so an eye lifted over any car is still asked and never drops off it."""
        o = node(self, r'''
MESH = () => 10; SITE = () => 10; LIFT = () => 1.4;
console.log(JSON.stringify([R(flyFloorY(0, 11.7, 0)), R(STREET.lift), R(flyFloorY(0, 13.48, 0)), R(flyFloorY(0, 13.49, 0)), R(STREET.lift), R(flyFloorY(0, 40, 0)),
  R(STREET_EYE + LIM.top + STREET_LIFT_AIR)]));
''')
        self.assertEqual(o, [13.1, 1.4, 13.1, 11.7, 0, 11.7, 3.4824])
        self.assertIn('const EYE_DECK_EASE = 2.5, STREET_LIFT_AIR = 0.35, PARK_LIFT_RATE = 1.5;', PACE)
        self.assertIn('const want = y - g < STREET_EYE + L.top + STREET_LIFT_AIR ? parkEyeLift(x, z) : 0;', PACE)
        self.assertNotIn('STREET_LIFT_H', SRC, 'the review: no fixed threshold a ?carscale can outgrow')

    def test_the_table_sets_the_threshold_and_the_slope(self):
        """parkLiftTop reads the car table as drawn: at every ?carscale the highest lifted eye stands under the threshold
        (the review: at a fixed 3.5 m a scale over 1.03 lifted a van's eye past it, and the descend key saw-toothed it)."""
        out = {}
        for k in ('', '?carscale=1', '?carscale=1.2', '?carscale=0.5'):
            out[k] = run_node(self, ParkedRows.WORLD.replace("location = { search: '' }", 'location = { search: %s }' % json.dumps(k)) + CARS + PARK + r'''
const L = parkLiftTop(), R = (v) => Math.round(v * 10000) / 10000;
let eye = 0; for (const M of CAR_MODELS) eye = Math.max(eye, M.h + PARK_EYE_CLR);
console.log(JSON.stringify({ top: R(L.top), slope: R(L.slope), eye: R(eye), van: R(CAR_MODELS[5].h) }));
''')
        self.assertEqual(out[''], {'top': 1.4324, 'slope': 1.7905, 'eye': 3.1324, 'van': 2.1824})
        self.assertEqual(out['?carscale=1.2']['top'], round(2.48 * 1.2 + 0.95 - 1.7, 4))
        for k, v in out.items():
            self.assertAlmostEqual(v['eye'], 1.7 + v['top'], places=4)
            self.assertLess(v['eye'], 1.7 + v['top'] + 0.35, k)   # the lifted eye is always asked
            self.assertAlmostEqual(v['slope'], v['top'] * 1.5 / 1.2, places=3)

    def test_the_decks_noted_in_the_page(self):
        # the Art Museum's (tests/test_collide_museum.py holds them), every wet pier's deck, a core pier on land, a wide one
        self.assertIn('    eyeDeckNote(poly, yD);', SRC)
        self.assertIn("        eyeDeckNote(a.poly, siteY(pcx, pcz, 'ground') + 1.4);", SRC)
        self.assertIn('PIER_RINGS.push({ poly, y: null, lift: 1.2 }); eyeDeckNote(poly, null, 1.2); }', SRC)
        self.assertEqual(SRC.count('eyeDeckNote('), 8, 'the definition, four at the museum, the wet piers and two kinds of dry pier')


class LiftInTime(unittest.TestCase):
    """The review of Round 278: the parked lift was smooth across the street but not in time. PARKED_HIT is laid again at
    the hour, at a new game, on every hour a time-lapse crosses and, on a phone, as its cap drops or brings back cars, so a
    car could appear under a still eye and lift it 1.43 m in one frame. flyFloorY now eases it (liftEase): it falls at
    once, rises at once only as far as the eye already stands, and past that no faster than the eye's own move explains
    plus 1.5 m/s. The real parkEyeLift and parkLiftTop over the real car table, the eye clamped to the floor as applyFly
    clamps it, with no gravity."""
    def world(self, search=''):
        w = WORLD.replace('SEARCH', json.dumps(search)).replace(', parkEyeLift = (x, z) => LIFT(x, z)', '')
        w = w.replace('let LIM = { top: 1.4324, slope: 1.4324 * 1.25 };', '').replace('const parkLiftTop = () => LIM;', '')
        return w + 'const PARKED = { on: true, ready: true }, TRAFFIC = { on: true, hold: false };\n' + CARS + PACE + FRESH + PARK

    def test_a_car_laid_under_a_still_eye(self):
        o = run_node(self, self.world() + r'''
MESH = () => 0; SITE = () => 0;
const dt = 1 / 30; let y = 1.7;
const frame = () => { const f = flyFloorY(0, y, 0, dt); y = Math.max(y, f); };
for (let i = 0; i < 10; i++) frame();
const before = y;
parkedHitAdd(PARKED_HIT, 0.5, 0.3, 0.2, 5);   // a van laid under the still eye: a re-lay at the hour
const at = parkEyeLift(0, 0);                  // what the floor took in one frame before the review
let rise = 0, full = null;
for (let i = 0; i < 60; i++) { const y0 = y; frame(); rise = Math.max(rise, y - y0); if (full === null && Math.abs(y - (1.7 + at)) < 1e-9) full = +((i + 1) * dt).toFixed(3); }
const top = y;
PARKED_HIT.clear(); frame(); const gone = { lift: STREET.lift, y };       // the car taken away: the lift falls at once, the eye stays
parkedHitAdd(PARKED_HIT, 0.5, 0.3, 0.2, 5); const y1 = y; frame();         // and laid again under the eye where the lift left it
const again = { lift: STREET.lift, moved: y - y1 };
// a car laid beside a still eye at the old floor: the part of its lift the eye stands over is taken at once and moves nothing
PARKED_HIT.clear(); y = 2.3; frame(); parkedHitAdd(PARKED_HIT, 0, 0, 0, 1); const y2 = y; frame();
console.log(JSON.stringify({ before, at, rise, full, top, gone, again, room: { lift: STREET.lift, moved: y - y2, want: parkEyeLift(0, 0) } }));
''')
        self.assertEqual(o['before'], 1.7)
        self.assertAlmostEqual(o['at'], 1.4324, places=4)
        self.assertLessEqual(o['rise'], 1.5 / 30 + 1e-9, 'never more than 1.5 m/s with the eye still')
        self.assertTrue(0.9 <= o['full'] <= 1.0, 'a van\'s 1.43 m over about a second: %s' % o['full'])
        self.assertAlmostEqual(o['top'], 1.7 + o['at'], places=9)
        self.assertEqual(o['gone']['lift'], 0)
        self.assertAlmostEqual(o['gone']['y'], o['top'], places=9, msg='no gravity: the eye stays where the lift left it')
        self.assertAlmostEqual(o['again']['lift'], o['at'], places=9)
        self.assertEqual(o['again']['moved'], 0)
        self.assertEqual(o['room']['moved'], 0, 'a sedan under an eye 2.3 m up: its 0.51 m lift is room the eye already has')
        self.assertAlmostEqual(o['room']['lift'], o['room']['want'], places=9)

    def test_a_moving_eye_rides_the_hump_as_it_lies(self):
        """The ease never holds a moving eye back: across a row of vans and sedans, at the lightest stick, the keyboard and
        shift, at 30 and 60 frames, the lift as applied is the lift as it lies at every frame."""
        o = run_node(self, self.world() + r'''
MESH = () => 0; SITE = () => 0;
for (let i = 0; i < 8; i++) parkedHitAdd(PARKED_HIT, 6 * i, 3, 0.05 * i, i & 1 ? 5 : 1);
const out = [];
for (const v of [3.8, 12.75, 40.8]) for (const dt of [1 / 30, 1 / 60]) {
  FRESH(); let x = -6, z = -2, y = 1.7, worst = 0, peak = 0;
  for (let t = 0; t < 4; t += dt) {
    x += v * dt * 0.97; z += v * dt * 0.25;
    const f = flyFloorY(x, y, z, dt); y = f;   // the descend key held: the eye rides the floor
    worst = Math.max(worst, Math.abs(STREET.lift - parkEyeLift(x, z))); peak = Math.max(peak, STREET.lift);
  }
  out.push([v, Math.round(1 / dt), worst, Math.round(peak * 1000) / 1000]);
}
console.log(JSON.stringify(out));
''')
        for v, fps, worst, peak in o:
            self.assertLess(worst, 1e-9, '%s m/s at %d frames: the lift lagged by %s' % (v, fps, worst))
            self.assertGreater(peak, 1.4, 'the path crosses a van')

    def test_descending_onto_a_van(self):
        """The descend key over a van stops the eye on its lifted floor without a push up, and held on, holds it there:
        no saw-tooth at any ?carscale (the review: a fixed 3.5 m threshold let a van's eye at 1.2 bob 0.4 m)."""
        out = {}
        for k in ('', '?carscale=1.2'):
            out[k] = run_node(self, self.world(k) + r'''
MESH = () => 0; SITE = () => 0;
parkedHitAdd(PARKED_HIT, 0, 0, 0, 5);
const dt = 1 / 30, want = parkEyeLift(0, 0); let y = 6, up = 0, wobble = 0;
for (let i = 0; i < 40; i++) { const y0 = y; y -= 22 * dt; y = Math.max(y, flyFloorY(0, y, 0, dt)); up = Math.max(up, y - y0); }
const rest = y;
for (let i = 0; i < 60; i++) { y -= 22 * dt; y = Math.max(y, flyFloorY(0, y, 0, dt)); wobble = Math.max(wobble, Math.abs(y - rest)); }
console.log(JSON.stringify({ want, rest, up, wobble }));
''')
        for k, v in out.items():
            self.assertLessEqual(v['up'], 0, k + ': the eye is never pushed up on its way down')
            self.assertAlmostEqual(v['rest'], 1.7 + v['want'], places=9)
            self.assertEqual(v['wobble'], 0, k)
        self.assertGreater(out['?carscale=1.2']['rest'], 3.5, 'the scale the fixed threshold missed')

    def test_the_ground_is_read_once_a_frame(self):
        """eyeGroundAt: a moving frame reads the ground once (k at the last frame's floor point), a still one never."""
        o = node(self, r'''
let reads = 0; MESH = () => { reads++; return 0; }; SITE = () => 0;
let x = 0; flyFloorY(x, 1.7, 0, 1 / 30); reads = 0;
for (let i = 0; i < 30; i++) { eyeGroundAt(x, 0); x += 0.4; flyFloorY(x, 1.7, 0, 1 / 30); }
const moving = reads; reads = 0;
for (let i = 0; i < 30; i++) flyFloorY(x, 1.7, 0, 1 / 30);
console.log(JSON.stringify({ moving, still: reads }));
''')
        self.assertEqual(o, {'moving': 30, 'still': 0})

    def test_the_bank_roads_are_asked_only_near_the_river(self):
        """schNear first: where no river edge is in schEdges' reach (it answers [80, 0] there) the page's groundMeshLandY
        answers the mesh, so asking only near the river changes no answer: the real groundMeshLandY, the gate and the old
        test over 4,000 points, a third of them near the river."""
        def run(pace):
            w = WORLD.replace('SEARCH', '""').replace(', groundMeshLandY = (x, z) => LAND(x, z)', '')
            return run_node(self, w + BANK + pace + r'''
let seed = 11; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
MESH = (x, z) => (x > 900 ? null : -9 + 20 * Math.abs(Math.sin(x * 0.013 + z * 0.007))); SITE = (x, z) => -6 + 12 * Math.abs(Math.cos(x * 0.011 - z * 0.005));
const near = (x, z) => Math.abs(z - 200) < 120;
schNear = near; schEdges = (x, z) => (near(x, z) ? [Math.min(80, Math.abs(z - 200)), 1] : [80, 0]);
const out = []; for (let i = 0; i < 4000; i++) { const x = rnd() * 1000, z = rnd() * 600; out.push(eyeGround(x, z)); }
console.log(JSON.stringify(out));
''')
        gate = 'if (g > TERRAIN.water + 0.85 && schNear && schNear(x, z)) {'
        self.assertEqual(PACE.count(gate), 1)
        self.assertEqual(run(PACE), run(PACE.replace(gate, 'if (g > TERRAIN.water + 0.85 && schEdges) {')))

    def test_the_wiring(self):
        self.assertIn('    STREET.lift = liftEase(STREET.lift, want, Math.max(y, STREET.py) - g - STREET_EYE, moved, dt || 0, L.slope);', PACE)
        self.assertIn('    STREET.px = x; STREET.pz = z; STREET.py = Math.max(y, floor);', PACE)
        self.assertIn('    return Math.min(want, Math.max(cur + slope * moved + PARK_LIFT_RATE * dt, room));', PACE)
        self.assertIn('    return { top, slope: top * 1.5 / (PARK_EYE_OUT - PARK_EYE_IN) };', PARK)


class NearPlane(unittest.TestCase):
    def test_the_reach_the_constants_cover(self):
        """The near plane is 0.75 m (log depth and reversed Z) at fov 58: its farthest corner and its deepest point under
        the eye bound what a car may come within or a lift must clear."""
        near, half = 0.75, math.radians(29)
        corner = lambda aspect: near * math.sqrt(1 + math.tan(half) ** 2 * (1 + aspect ** 2))
        deepest = near / math.cos(half)
        self.assertAlmostEqual(corner(956 / 440), 1.2455, places=3)
        self.assertLess(corner(21 / 9), 1.3)
        self.assertAlmostEqual(deepest, 0.8575, places=3)
        self.assertIn('const PARK_EYE_CLR = 0.95, PARK_EYE_IN = 1.3, PARK_EYE_OUT = 2.5;', PARK)
        self.assertIn('const CAR_EYE_IN=1.3,CAR_EYE_OUT=2.5;', CAREYE)
        self.assertIn('const camera = new THREE.PerspectiveCamera(58, window.innerWidth / window.innerHeight, window.__useLogDepth || ZREV.on ? 0.75 : 1.0, 26000);', SRC)
        # the slope a 1.7 m eye stands over with the near plane clear: the ground 1.7 m under, the plane's lowest point
        # reaching 0.86 m down and 1.25 m out
        self.assertGreater(math.degrees(math.atan((1.7 - deepest) / 0.9)), 43)


class Cars(unittest.TestCase):
    WORLD = r'''
const smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const location = { search: '' }, REAL = true, STREET_EYE = 1.7;
'''

    def test_a_moving_car_dissolves_at_the_eye(self):
        o = run_node(self, self.WORLD + CARS + CAREYE + r'''
const R = (v) => Math.round(v * 1000) / 1000, M = CAR_MODELS[1];
const car = (x, z, h, y) => ({ px: x, pz: z, py: y || 0, heading: h || 0, kind: 1 });
const out = {
  inside: carEyeK(car(0, 0), 0, 1.7, 0),
  front: [1.3, 1.9, 2.5, 3].map((g) => R(carEyeK(car(0, 0), M.l / 2 + g, 1, 0))),
  side: R(carEyeK(car(0, 0), 0, 1, M.w / 2 + 1.9)),
  turned: R(carEyeK(car(0, 0, Math.PI / 2), 0, 1, -(M.l / 2 + 1.9))),   // heading pi/2 points the car to -z
  turnedSide: R(carEyeK(car(0, 0, Math.PI / 2), M.l / 2 + 1.9, 1, 0)),
  over: R(carEyeK(car(0, 0), 0, M.h + 2.5, 0)), overLow: R(carEyeK(car(0, 0), 0, M.h + 1.0, 0)),
  far: carEyeK(car(0, 0), 8.1, 1.7, 0),
};
console.log(JSON.stringify(out));
''')
        self.assertEqual(o['inside'], 0)
        self.assertEqual(o['front'], [0, 0.5, 1, 1])
        self.assertEqual(o['side'], 0.5)
        self.assertEqual(o['turned'], 0.5)
        self.assertEqual(o['turnedSide'], 1, 'the side of a turned car is half its width off, not half its length')
        self.assertEqual(o['over'], 1, 'an eye 2.5 m or more over a roof never dissolves it')
        self.assertLess(o['overLow'], 1)
        self.assertEqual(o['far'], 1)

    def test_the_advance_takes_it_and_the_hatch_is_the_old_line(self):
        self.assertIn('const busR2 = BUS_OB.n ? (NEAR_R + 60) ** 2 : 0, cpx = camera.position.x, cpz = camera.position.z, cpy = camera.position.y;', ADVANCE)
        lines = ('      const ek=STREET_PACE?carEyeK(car,cpx,cpy,cpz):1;',
                 '      if(ek<car.alpha)car.alpha=ek;',
                 '      car.alpha+=clamp(Math.min(life,ek)-car.alpha,-dt,car.un||car.eye?dt*3:dt*.85);',
                 '      car.un=under||(car.un&&car.alpha<1);',
                 '      if(STREET_PACE)car.eye=ek<1||(car.eye&&car.alpha<1);')
        at = [ADVANCE.index(x) for x in lines]
        self.assertEqual(at, sorted(at))
        self.assertEqual(ADVANCE.count('car.alpha+='), 1)
        # under the hatch ek is 1 and car.eye never set: the new lines are Round 277's car.alpha line, to the bit
        o = run_node(self, self.WORLD + r'''
let seed = 7; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
let same = 0, n = 0;
for (let i = 0; i < 20000; i++) {
  const life = rnd() < 0.3 ? 0 : rnd() < 0.5 ? 1 : rnd(), a0 = rnd(), un = rnd() < 0.3, dt = rnd() * 0.1;
  const A = { alpha: a0, un }, B = { alpha: a0, un };
  A.alpha += clamp(life - A.alpha, -dt, A.un ? dt * 3 : dt * .85);
  const ek = 1; if (ek < B.alpha) B.alpha = ek;
  B.alpha += clamp(Math.min(life, ek) - B.alpha, -dt, B.un || B.eye ? dt * 3 : dt * .85);
  n++; if (A.alpha === B.alpha) same++;
}
console.log(JSON.stringify({ same, n }));
''')
        self.assertEqual(o['same'], o['n'])

    def test_a_dissolved_car_comes_back(self):
        """The advance's own lines, the car driving past a still eye at 10 m/s: gone while it is at the eye, back at the
        tunnel's quick rate once it has passed (car.eye), never a frame of the eye inside it."""
        alpha = cut(ADVANCE, '      const ek=STREET_PACE?carEyeK(car,cpx,cpy,cpz):1;', '\n    }\n  }')
        o = run_node(self, self.WORLD + CARS + CAREYE + 'const STREET_PACE = true;\n' + r'''
const M = CAR_MODELS[1], car = { px: -40, pz: 0, py: 0, heading: 0, kind: 1, alpha: 1, un: false }, cpx = 0, cpy = 1.7, cpz = 0, dt = 1 / 30, life = 1, under = false;
let worstIn = 0, gone = null, back = null, t = 0;
for (let f = 0; f < 300; f++, t += dt) {
  car.px += 10 * dt;
''' + alpha + r'''
  const u = Math.max(0, Math.abs(cpx - car.px) - M.l / 2), v = Math.max(0, Math.abs(cpz - car.pz) - M.w / 2), gap = Math.hypot(u, v, cpy - M.h);   // to the box, the roof under the eye included
  if (gap < 1.3) worstIn = Math.max(worstIn, car.alpha);
  if (gone === null && car.alpha === 0) gone = +t.toFixed(2);
  if (gone !== null && back === null && car.alpha === 1) back = +t.toFixed(2);
}
console.log(JSON.stringify({ worstIn, gone, back, eye: !!car.eye }));
''')
        self.assertEqual(o['worstIn'], 0, 'within the near plane\'s reach the car is never drawn')
        self.assertIsNotNone(o['gone'])
        self.assertIsNotNone(o['back'])
        self.assertLess(o['back'] - o['gone'], 1.5, 'it passes in about a second and is whole again')
        self.assertFalse(o['eye'])


class ParkedRows(unittest.TestCase):
    WORLD = r'''
const smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const location = { search: '' }, REAL = true, STREET_EYE = 1.7;
const PARKED = { on: true, ready: true }, TRAFFIC = { on: true, hold: false };
'''

    def test_the_lift(self):
        o = run_node(self, self.WORLD + CARS + PARK + r'''
const R = (v) => Math.round(v * 1000) / 1000, van = CAR_MODELS[5], sedan = CAR_MODELS[1];
parkedHitAdd(PARKED_HIT, 0, 0, 0, 5);                 // a van along x at the origin
parkedHitAdd(PARKED_HIT, 40, 0, Math.PI / 2, 1);      // a sedan along z at x 40
const out = {
  vanOn: R(parkEyeLift(0, 0)), vanWant: R(van.h + 0.95 - 1.7), vanTop: R(van.h),
  side: [1.3, 1.9, 2.5].map((g) => R(parkEyeLift(0, van.w / 2 + g))),
  end: R(parkEyeLift(van.l / 2 + 1.3, 0)),
  sedanOn: R(parkEyeLift(40, 0)), sedanWant: R(sedan.h + 0.95 - 1.7), sedanSide: R(parkEyeLift(40 + sedan.w / 2 + 1.3, 0)),
  cell: R(parkEyeLift(19.9, 0)),
};
const line = []; for (let z = -6; z <= 6; z += 0.01) line.push(parkEyeLift(0, z));
let step = 0; for (let i = 1; i < line.length; i++) step = Math.max(step, Math.abs(line[i] - line[i - 1]));
out.step = R(step);
TRAFFIC.on = false; out.off = parkEyeLift(0, 0); TRAFFIC.on = true;
TRAFFIC.hold = true; out.hold = parkEyeLift(0, 0); TRAFFIC.hold = false;
PARKED.on = false; out.parkedOff = parkEyeLift(0, 0);
console.log(JSON.stringify(out));
''')
        self.assertEqual(o['vanOn'], o['vanWant'])
        self.assertAlmostEqual(o['vanOn'] + 1.7 - o['vanTop'], 0.95, places=2, msg='the eye 0.95 m over the roof, past the near plane\'s 0.86')
        self.assertEqual(o['side'], [o['vanWant'], round(o['vanWant'] / 2, 3), 0])
        self.assertEqual(o['end'], o['vanWant'])
        self.assertEqual(o['sedanOn'], o['sedanWant'])
        self.assertEqual(o['sedanSide'], o['sedanWant'], 'a turned car is measured along its own heading')
        self.assertEqual(o['cell'], 0)
        self.assertLess(o['step'], 0.03, 'a smooth hump: at most 3 cm a centimetre walked across the row')
        self.assertEqual((o['off'], o['hold'], o['parkedOff']), (0, 0, 0), 'nothing where the cars are not drawn')


if __name__ == '__main__':
    unittest.main()
