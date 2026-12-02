"""Round 166: the resolution controller lowers the ratio only where lowering it buys time.

Mike, from the TestFlight app: "The graphics are looking pretty pixelated. Are we able to spruce those up while maintaining
performance?" Every phone beacon since Sep 25 had ended at the floor (0.72) with frames of 17 to 75 ms at 8 to 10.7 M
triangles: held back by geometry, so every step down cost sharpness and bought nothing. dprJudge makes each step an A-B-A
trial. The DPR literal, the controller and frame()'s hook are cut from app.js and run under Node, frame by frame, against
modelled devices: a frame's ms as a function of the ratio r, the time t and the ms since the last change c, optionally
paced by the display (q: 16.67 at 60 Hz, 33.33 in Low Power Mode) with jitter.

Round 277: on a paced phone a step down must also reach the pace, or the sharper rung stays (DPR_REACH; ?dprnight=old is
the rule as it was). The harness's location carries the page's link, so a hatch is read by the page's own line."""
import json
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]

HARNESS = r'''
const isTouch = @@TOUCH@@;
const location = { search: '' };
const document = { hidden: false };
const renderer = { getPixelRatio: () => (isTouch ? 1.25 : 1.75) };
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
@@LITERAL@@
function applyDPR(r) { DPR.cur = r; }
@@BLOCK@@
function hook(rawMs, now) { const once = false;
@@HOOK@@
}
let seed = @@SEED@@; const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
DPR.live = true;
if (@@START@@) dprGo(@@START@@);
const T = @@SECONDS@@ * 1000, Q = @@Q@@, J = @@JITTER@@, GAPS = @@GAPS@@;
let now = 0, below = 0, total = 0, changes = 0, prev = DPR.cur, lastCh = 0, gi = 0, scale = 1;
const trace = [];
while (now < T) {
  if (gi < GAPS.length && now >= GAPS[gi][0]) { const g = GAPS[gi++]; now += g[1]; scale = g[2]; if (g[3]) DPR.away = true; hook(g[1], now); continue; }   // g[3]: the page was hidden (visibilitychange)
  const r = DPR.cur, t = now, c = now - lastCh;
  const work = Math.max(4, (@@MODEL@@) * scale);
  let ms = Q ? Math.ceil(work / Q - 1e-9) * Q : work;
  ms *= 1 + J * (rnd() * 2 - 1);
  now += ms; total += ms; if (DPR.cur < DPR.cap - 1e-6) below += ms;
  hook(ms, now);
  if (DPR.cur !== prev) { changes++; prev = DPR.cur; lastCh = now; trace.push([Math.round(now), +DPR.cur.toFixed(3)]); }
}
const late = trace.filter((e) => e[0] > 60000).length;
console.log(JSON.stringify({ end: +DPR.cur.toFixed(3), levels: DPR.levels.map((x) => +x.toFixed(3)), below: below / total, changes,
  lateRate: late / Math.max(1e-9, (T - 60000) / 60000), trials: DPR.tri, trace, beacon: dprBeacon(), reach: { ...DPR_REACH } }));
'''


class DprController(unittest.TestCase):
    # Round 204: a phone's floor is 1.0 (its ladder 1.25, 1.0) and it never probes the floor. The controller's own logic is
    # still tested on the four-rung ladder it had (0.72 floor), which this prelude puts back; the phone's own tests run without it
    LADDER4 = 'DPR.min = 0.72; dprInit(); DPR.live = true;'

    @classmethod
    def setUpClass(cls):
        if not shutil.which('node'):
            raise unittest.SkipTest('Node.js unavailable')
        src = (ROOT / 'app.js').read_text()
        cls.src = src
        i = src.index('  const DPR = { cap: renderer.getPixelRatio()')
        cls.literal = src[i:src.index('\n', i)]
        cls.block = src[src.index('  const DPR_SLOW = '):src.index('  renderer.setSize(window.innerWidth, window.innerHeight);')]
        h = src.index('    if (!once && !DPR.pinned && DPR.live && (document.hidden || DPR.away || rawMs >= DPR_AWAY)) { if (!document.hidden) DPR.away = false; dprGap(now); }')   # Round 168: a paced phone judges only its active frames
        cls.hook = 'const paceJudge = true;\n' + src[h:src.index('    if (introSpin && !interacted)', h)]

    def sim(self, model, seconds=600, touch=True, start=0, q=0, jitter=0.0, gaps=(), seed=7, hook=None, pre='', search='', block=None):
        script = HARNESS.replace('DPR.live = true;', 'DPR.live = true;\n' + pre)   # (as test_pace.py's prelude)
        script = script.replace("const location = { search: '' };", '' if search is None else 'const location = { search: %s };' % json.dumps(search))   # Round 277: the page's link, for a hatch (None: a harness with no link at all)
        for k, v in {'@@TOUCH@@': 'true' if touch else 'false', '@@LITERAL@@': self.literal, '@@BLOCK@@': block or self.block, '@@HOOK@@': hook or self.hook,
                     '@@SEED@@': str(seed), '@@START@@': str(start), '@@SECONDS@@': str(seconds), '@@MODEL@@': model,
                     '@@Q@@': str(q), '@@JITTER@@': str(jitter), '@@GAPS@@': json.dumps([list(g) for g in gaps])}.items():
            script = script.replace(k, v)
        r = subprocess.run(['node', '-e', script], capture_output=True, text=True, timeout=180)
        self.assertEqual(r.returncode, 0, r.stderr[-3000:])
        return json.loads(r.stdout)

    def test_the_ladder(self):
        self.assertEqual(self.sim('10', seconds=1)['levels'], [1.25, 1.0])
        self.assertEqual(self.sim('10', seconds=1, pre=self.LADDER4)['levels'], [1.25, 1.0, 0.8, 0.72])
        self.assertEqual(self.sim('10', seconds=1, touch=False)['levels'], [1.75, 1.488, 1.264, 1.075, 0.9])

    def test_held_back_by_geometry_it_stays_sharp(self):
        # Mike's iPhone: ~29 ms whatever the ratio. The old controller sank to 0.72 and stayed
        for kw in ({}, {'q': 16.667, 'jitter': 0.03}, {'jitter': 0.25}):
            o = self.sim('29', **kw)
            self.assertEqual(o['end'], 1.25, kw)
            self.assertLess(o['below'], 0.03, kw)              # under 3% of ten minutes below the cap
            self.assertEqual(o['trials'][0], 0, kw)             # no step down is ever kept
            self.assertLessEqual(o['trials'][1], 7, kw)         # the holds double: a handful of trials in 10 minutes
            self.assertLessEqual(o['lateRate'], 1.0, kw)        # after the first minute, at most one change a minute

    def test_held_back_by_pixels_it_steps_down(self):
        # the fill is the cost: 42 ms at 1.25, 30 at 1.0, 22.1 at 0.8, 19.4 at 0.72
        o = self.sim('8 + 22 * r * r', pre=self.LADDER4)
        self.assertLessEqual(o['end'], 0.8)
        self.assertGreater(o['below'], 0.9)
        o = self.sim('8 + 22 * r * r')                          # Round 204: a phone stops at its floor, 1.0
        self.assertEqual(o['end'], 1.0)
        # paced at 60 Hz the same device draws 50 ms at 1.25 and 33.3 at every rung below: it stops at 1.0, where the gain stops
        o = self.sim('8 + 22 * r * r', q=16.667, jitter=0.03)
        self.assertEqual(o['end'], 1.0)
        self.assertGreater(o['below'], 0.9)

    def test_a_fast_or_comfortable_device_never_moves(self):
        for m, kw in (('6 + 4 * r * r', {}), ('6 + 4 * r * r', {'q': 16.667}), ('14 + 4 * r * r', {}), ('12', {'q': 16.667, 'jitter': 0.03})):
            self.assertEqual(self.sim(m, **kw)['changes'], 0, (m, kw))

    def test_partly_fill_bound_settles_where_the_gain_stops(self):
        # 32.5 ms at 1.25, 28 at 1.0 (14% faster: kept), 25.1 at 0.8 (10%: not worth it)
        o = self.sim('20 + 8 * r * r')
        self.assertEqual(o['end'], 1.0)
        self.assertEqual(o['trials'][2], 0)                    # no step back up is kept: 1.25 costs more than 8%
        self.assertLessEqual(o['changes'], 30)
        self.assertLessEqual(o['lateRate'], 2.5)

    def test_it_climbs_back_from_a_wrong_low(self):
        # started at the floor on a geometry-bound phone: back at the cap within a minute, and it stays
        for kw in ({}, {'q': 16.667, 'jitter': 0.03}):
            o = self.sim('29', seconds=180, start=3, pre=self.LADDER4, **kw)
            back = next(t for t, r in o['trace'] if r == 1.25)
            self.assertLess(back, 60000, kw)
            self.assertEqual(o['end'], 1.25, kw)
            self.assertLessEqual(sum(1 for t, r in o['trace'] if t > back and r < 1.0), 1, kw)   # at most the one floor probe

    def test_headroom_on_a_60_hz_display_climbs_back(self):
        # a pixel-bound heavy half minute, then a light view: a 60 Hz display never shows a frame under 16.7 ms, so headroom
        # is judged against the display's own interval (the old 13 ms rule left this phone at 0.72 for good)
        o = self.sim('t < 30000 ? 8 + 24 * r * r : 8', seconds=120, q=16.667, jitter=0.03)
        self.assertLess(min(r for t, r in o['trace']), 1.25)   # it did step down in the heavy part
        self.assertEqual(o['end'], 1.25)
        self.assertLess(next(t for t, r in o['trace'] if r == 1.25 and t > 30000), 80000)

    def test_a_gain_only_at_the_floor_is_found(self):
        # paced at 60 Hz, one rung down buys nothing (33.3 ms either way) and the floor halves the frame: the first refusal
        # from the cap tries the floor, keeps it, and the up trials then climb back to the highest rung that holds 60 fps
        o = self.sim('3 + 9 * r * r', q=16.667, jitter=0.03, touch=False)   # a desktop: 33.3 down to 1.264, 16.7 below
        self.assertEqual(o['end'], 1.075)

    def test_a_phone_never_jumps_to_the_floor(self):
        # Round 204 (Mike: "when flying around at night there is a sharp decline in image quality occasionally"): the same
        # device on a phone, even on the old four-rung ladder, refuses the one rung that buys nothing and never probes the floor
        for pre in ('', self.LADDER4):
            o = self.sim('4 + 13 * r * r', q=16.667, jitter=0.03, pre=pre)
            self.assertEqual(o['end'], 1.25, pre)
            self.assertGreaterEqual(min([r for t, r in o['trace']] or [1.25]), 1.0, (pre, o['trace']))
            self.assertEqual(o['trials'][0], 0, pre)

    def test_a_refused_step_waits_for_a_changed_load(self):
        # a geometry-bound phone: after the first refusal (and the floor probe) nothing is retried at the same load until
        # DPR_HOLD_MAX, so there are no trial dips every few minutes
        o = self.sim('29', seconds=300, q=16.667, jitter=0.03)
        self.assertLessEqual(o['trials'][1], 2)
        self.assertLessEqual(o['changes'], 4)

    def test_a_short_spike_is_not_the_device(self):
        self.assertEqual(self.sim('(t % 3000) < 450 ? 40 : 18')['changes'], 0)

    def test_a_drifting_view_does_not_sink_a_geometry_bound_phone(self):
        # the view's cost swings 30% on an 8 s turn: A-B-A keeps the swing from reading as the ratio's doing
        for sd in (7, 11, 23):
            o = self.sim('29 * (1 + 0.3 * Math.sin(t / 1300))', q=16.667, jitter=0.03, seed=sd)
            self.assertLess(o['below'], 0.12, sd)
            self.assertLessEqual(o['lateRate'], 1.0, sd)

    def test_no_hunting_near_the_budget(self):
        # a pixel-bound phone whose view swings 35% over ~45 s at 60 Hz, so the best rung really does change with the view: it
        # may follow the load, but trials are spaced (DPR_GAP) and a reversal holds longer each time, so it does not flip every
        # few seconds (the first design made 5.9 changes a minute here, the reviewers' old-design runs 5.6 to 8.4)
        for sd in (3, 7, 11):
            o = self.sim('(8 + 22 * r * r) * (1 + 0.35 * Math.sin(t / 7000))', q=16.667, jitter=0.05, seed=sd)
            self.assertLessEqual(o['lateRate'], 3.0, (sd, o['lateRate'], o['trials']))
            # and it does shed resolution when the view is heavy (Round 204: only to the phone's floor, 1.0; 0.99 of the time below
            # the cap on the old four-rung ladder, 0.26 on the phone's two, sharpness over smoothness)
            self.assertGreater(o['below'], 0.2, sd)

    def test_the_app_in_the_background_mid_trial(self):
        # a trial under way when the app goes to the background for a minute, and the phone comes back cooler: the trial is
        # abandoned, not judged across the gap, and the geometry-bound phone stays at the cap
        o = self.sim('29', gaps=[(1600, 60000, 0.55)], q=16.667, jitter=0.03)
        self.assertEqual(o['end'], 1.25)
        self.assertLess(o['below'], 0.05)

    def test_the_page_hidden_mid_trial(self):
        # Round 192: a two-second absence the page reported (visibilitychange): abandoned like the minute in the background
        o = self.sim('29', gaps=[(1600, 2000, 0.55, 1)], q=16.667, jitter=0.03)
        self.assertEqual(o['end'], 1.25)
        self.assertLess(o['below'], 0.05)

    # Round 192: a frame of 250 ms or more is a slow frame. Mike's Mac at 1.75 (beacons: p50 100 ms, p95 133 to 433 ms) never
    # stepped down, because every such frame abandoned the trial; a Mac's frames, fill-bound, with a tail of 300 ms frames
    STRUGGLING_MAC = '(30 + 23 * r * r) * ((t % 1000) < 180 ? 3.2 : 1)'
    OLD_HOOK_LINE = '    if (!once && !DPR.pinned && DPR.live && (rawMs >= 250 || document.hidden)) dprGap(now);'

    def test_a_struggling_mac_steps_down(self):
        o = self.sim(self.STRUGGLING_MAC, seconds=300, touch=False, jitter=0.05)
        self.assertLessEqual(o['end'], 1.3, o['trace'])
        self.assertGreater(o['trials'][0], 0)                 # steps down kept
        # the old rule, every frame of 250 ms or more a gap, never moved it: the defect this round fixes
        i = self.hook.index('    if (!once && !DPR.pinned')
        old = self.hook[:i] + self.OLD_HOOK_LINE + self.hook[self.hook.index('\n', i):]
        o2 = self.sim(self.STRUGGLING_MAC, seconds=300, touch=False, jitter=0.05, hook=old)
        self.assertEqual(o2['end'], 1.75)
        self.assertEqual(o2['changes'], 0)

    def test_a_mac_with_rare_long_frames_stays_sharp(self):
        # fast enough (12 ms), a 400 ms hitch every 10 s (a shader compile, an upload): the slowest fifth leaves them out
        o = self.sim('(t % 10000) < 400 ? 400 : 12', seconds=300, touch=False, jitter=0.03)
        self.assertEqual(o['end'], 1.75)
        self.assertEqual(o['changes'], 0)

    # the second review: the 250 ms rule is the Mac's fix, but frame() runs it on a paced phone too, whose first flight
    # compiles programs in clusters of about a second (four frames of 250 to 330 ms). A geometry-bound phone paced at 30
    # (dprPace: 'slow' is 43 ms) must not step down for them, under the new rule or the old; and a fill-bound one, which
    # needs the step anyway, takes it during the hitches where the old rule waited until they were over
    PACED_HITCH_CLUSTERS = ('(t > 3000 && t < 4300) || (t > 8000 && t < 9300) || (t > 15000 && t < 16300) || (t > 25000 && t < 26300) '
                            '|| (t > 40000 && t < 41300) ? 280 : @@')
    PACED_HITCH_DENSE = '(t < 30000 && (t % 2500) < 1100) ? 280 : @@'

    def test_a_paced_phone_through_first_flight_hitches(self):
        i = self.hook.index('    if (!once && !DPR.pinned')
        old = self.hook[:i] + self.OLD_HOOK_LINE + self.hook[self.hook.index('\n', i):]
        for shape in (self.PACED_HITCH_CLUSTERS, self.PACED_HITCH_DENSE):
            for hook in (None, old):
                o = self.sim(shape.replace('@@', '29'), seconds=180, q=33.333, jitter=0.03, hook=hook, pre='dprPace(30);')
                self.assertEqual((o['end'], o['changes'], o['trials'][0]), (1.25, 0, 0), (shape, hook is None, o['trace']))
        new = self.sim(self.PACED_HITCH_DENSE.replace('@@', '8 + 22 * r * r'), seconds=180, q=33.333, jitter=0.03, pre='dprPace(30);')
        was = self.sim(self.PACED_HITCH_DENSE.replace('@@', '8 + 22 * r * r'), seconds=180, q=33.333, jitter=0.03, hook=old, pre='dprPace(30);')
        self.assertEqual((new['end'], was['end']), (1.0, 1.0))
        self.assertLess(new['trace'][0][0], 30000)            # stepped during the hitches
        self.assertGreater(was['trace'][0][0], 30000)         # the old rule: only once they were over

    def test_low_power_mode_stays_sharp(self):
        # iOS's Low Power Mode paces the page at 30 Hz: no rung can buy anything, so it keeps the cap
        o = self.sim('14', q=33.333, jitter=0.02)
        self.assertEqual(o['end'], 1.25)
        self.assertLess(o['below'], 0.05)

    def test_a_load_that_turns_pixel_bound_is_answered(self):
        # geometry-bound for 400 s (the holds have grown), then the fill becomes the cost (night, weather, heat): the
        # hold earned under the lighter load gives way, and it steps down within seconds, not minutes
        o = self.sim('t < 400000 ? 29 : 8 + 30 * r * r', seconds=480)
        first = next(t for t, r in o['trace'] if t > 400000 and r < 1.25)
        self.assertLess(first - 400000, 15000)
        self.assertEqual(o['end'], 1.0)                        # Round 204: the phone's floor

    # ---- Round 277 (the phone plan Mike approved on Dec 2, 2026, Batch 1 item 1; his words in Round 204: "when flying around at
    # night there is a sharp decline in image quality occasionally"): a paced phone keeps a step down only when the lower rung
    # reaches the pace (dprMean of the trial's windows at or under DPR_BUDGET.slow, 43.3 ms at a 30 pace) as well as buying its
    # 12%. His night beacons read dpf 160:74.125:60: the step bought 19% of the frame, cost 39% of the pixels, and neither rung
    # held 30 frames a second. AUTO3 is Auto's ladder on a 3x phone (1.6, 1.25, 1.0), paced at 30 (dprPace(30) is what
    # paceApply calls where PACE.on), standing on its top rung; AUTO3_START the same on the rung Enter leaves it on. NIGHT is
    # that night (74 ms at 1.6, 60 at 1.25, 52 at 1.0), never under the pace's own 33.3 ms. q: 0 the work's own time, 16.667
    # a 60 Hz display (83.3 and 66.7 ms), 33.333 as test_pace.py's. HATCH is ?dprnight=old; OLD_KEEP the keep line as it was
    AUTO3 = 'DPR.top = 1.6; dprInit(); DPR.live = true; dprPace(30); dprGo(0);'
    AUTO3_START = 'DPR.top = 1.6; dprInit(); DPR.live = true; dprPace(30);'
    SHARPER = 'DPR.cur = 1.6; DPR.top = 2.0; DPR.min = 1.0; dprInit(); DPR.live = true; dprPace(30);'
    NIGHT = 'Math.max(33.3, 38.07 + 14.035 * r * r)'
    NIGHT_SWING = 'Math.max(33.3, (38.07 + 14.035 * r * r) * (1 + 0.2 * Math.sin(t / 7000)))'   # 59 to 89 ms at 1.6 on a 44 s turn
    REACHES = 'Math.max(33.3, 19.336 + 10.025 * r * r)'      # 45 ms at 1.6, 35 at 1.25: the lower rung holds the pace
    URGENT = 'Math.max(33.3, t < 10000 ? 42.4 + 1.0 * r * r : 30 + 19.53 * r * r)'   # 45 ms either rung, then 80 at 1.6 and 60.5 at 1.25
    FLOOR_ONLY = 'Math.max(33.3, 27.2 + 12.8 * r * r)'       # 60 ms at 1.6, 47 at 1.25, 40 at 1.0
    NIGHT_ENTRY = 'Math.max(33.3, 30 + 19.2 * r * r)'        # 79 ms at 1.6, 60 at 1.25, 49 at 1.0
    HATCH = '?dev=1&dprnight=old'
    OLD_KEEP = '      const keep = t.dn ? Math.max(...t.b) <= loA * (1 - DPR_GAIN) : dprMean(t.b) <= Math.max(DPR_KEEP_UP * DPR_BUDGET.slow, hiA * (1 + DPR_COST));'
    NEW_KEEP = '      const keep = t.dn ? !miss && Math.max(...t.b) <= loA * (1 - DPR_GAIN) : dprMean(t.b) <= Math.max(DPR_KEEP_UP * DPR_BUDGET.slow, hiA * (1 + DPR_COST));'

    @staticmethod
    def run_of(o):   # what the controller did, without the rule's own counter
        return {k: o[k] for k in ('end', 'levels', 'below', 'changes', 'lateRate', 'trials', 'trace', 'beacon')}

    def old_block(self):   # the controller with the keep line as it was before Round 277 (as OLD_HOOK_LINE is the hook's)
        self.assertEqual(self.block.count(self.NEW_KEEP), 1)
        return self.block.replace(self.NEW_KEEP, self.OLD_KEEP)

    def test_a_night_that_misses_the_pace_on_both_rungs_stays_sharp(self):
        for q in (0, 16.667, 33.333):
            o = self.sim(self.NIGHT, q=q, jitter=0.03, pre=self.AUTO3)
            self.assertEqual(o['levels'], [1.6, 1.25, 1.0], q)
            self.assertEqual(o['end'], 1.6, (q, o['trace']))
            self.assertEqual(o['trials'][0], 0, q)                 # no step down is kept
            self.assertGreaterEqual(o['reach']['n'], 1, q)         # and the pace is why: the step did buy its 12%
            self.assertLessEqual(o['reach']['n'], o['trials'][1], q)
            # 74 ms is over 'urgent' (two paced frames, 66.7 ms), so the step is tried at once; the refusal then holds it as
            # any refused step down is held: one trial's dip about every five minutes (DPR_HOLD_MAX), never one every 20 s
            self.assertLessEqual(o['trials'][1], 2, q)
            self.assertLessEqual(o['lateRate'], 0.5, q)
            dips = [t for t, r in o['trace'] if r == 1.25]
            self.assertGreater(dips[1] - dips[0], 300000, (q, dips))
            self.assertEqual(o['beacon']['dpl'], '1.25', q)        # the trial's own dip, never the floor
            self.assertGreaterEqual(float(o['beacon']['dpm']), 1.59, q)
            # the old rule kept the step
            was = self.sim(self.NIGHT, q=q, jitter=0.03, pre=self.AUTO3, search=self.HATCH)
            self.assertLessEqual(was['end'], 1.25, q)
            self.assertGreaterEqual(was['trials'][0], 1, q)
            self.assertLess(float(was['beacon']['dpm']), 1.4, q)
            self.assertEqual(was['reach'], {'on': False, 'paced': True, 'n': 0}, q)
        # what the perf beacons will say on the device: no step down kept and two undone (dpt), the time-weighted ratio at the
        # top (dpm), the lowest ratio tried the trial's (dpl), and the frame at each rung (dpf: 1.25 bought 12% and missed 43)
        b = self.sim(self.NIGHT, jitter=0.03, pre=self.AUTO3)['beacon']
        self.assertEqual((b['dpt'], b['dpm'], b['dpl']), ('0.2.0.0', '1.60', '1.25'))
        self.assertRegex(b['dpf'], r'^160:7[2-5]\.125:(59|60|61)\.100:0$')
        b = self.sim(self.NIGHT, jitter=0.03, pre=self.AUTO3, search=self.HATCH)['beacon']   # and what they said before: down to the floor
        self.assertEqual((b['dpt'].split('.')[0], b['dpl']), ('2', '1.00'))
        self.assertLess(float(b['dpm']), 1.1)

    def test_a_step_down_that_reaches_the_pace_is_still_kept(self):
        # 45 ms at 1.6 and 35 at 1.25 (50 and 41.7 ms on a 120 Hz display): the lower rung holds the pace, so the step is kept
        # within seconds, exactly as it was
        for q in (0, 8.3333):
            o = self.sim(self.REACHES, q=q, jitter=0.03, pre=self.AUTO3)
            self.assertEqual((o['end'], o['trials'][0], o['reach']['n']), (1.25, 1, 0), (q, o['trace']))
            self.assertLess(next(t for t, r in o['trace'][2:] if r == 1.25), 10000, q)   # the trial, the look back, then the kept step
            self.assertLess(float(o['beacon']['dpm']), 1.3, q)
            self.assertEqual(self.run_of(o), self.run_of(self.sim(self.REACHES, q=q, jitter=0.03, pre=self.AUTO3, search=self.HATCH)), q)

    def test_the_urgent_path_tries_but_does_not_keep_a_step_that_misses_the_pace(self):
        # a refusal for no gain at 45 ms starts the 20 s gap and the hold; at 10 s the night falls: 80 ms at 1.6, over 'urgent'
        # and far over the refused load, 60.5 at 1.25. The urgent path opens its trial inside the gap as it always did, and
        # the step that still misses the pace is not kept
        for q in (0, 16.667):
            o = self.sim(self.URGENT, seconds=120, q=q, jitter=0.03, pre=self.AUTO3)
            dips = [t for t, r in o['trace'] if r == 1.25]
            self.assertEqual(len(dips), 2, (q, o['trace']))
            self.assertTrue(10000 < dips[1] < 20000, (q, dips))    # inside DPR_GAP of the first verdict
            self.assertEqual((o['end'], o['trials'], o['reach']['n']), (1.6, [0, 2, 0, 0], 1), q)
            was = self.sim(self.URGENT, seconds=120, q=q, jitter=0.03, pre=self.AUTO3, search=self.HATCH)
            self.assertEqual(was['trace'][:4], o['trace'][:4], q)  # the same two trials: only the second verdict differs
            self.assertLessEqual(was['end'], 1.25, q)

    def test_a_swinging_night_view_keeps_the_sharper_rung(self):
        # the night's cost swings 20% on a 44 s turn: no step down is kept, the trials stay rare (each refusal's hold doubles)
        # and nearly all of ten minutes is drawn at 1.6, where the old rule walked down and tried the floor
        for sd in (3, 7, 11):
            o = self.sim(self.NIGHT_SWING, q=16.667, jitter=0.05, seed=sd, pre=self.AUTO3)
            self.assertEqual((o['end'], o['trials'][0]), (1.6, 0), (sd, o['trace']))
            self.assertLessEqual(o['trials'][1], 5, sd)
            self.assertLessEqual(o['lateRate'], 1.0, sd)
            self.assertGreaterEqual(float(o['beacon']['dpm']), 1.57, sd)
            was = self.sim(self.NIGHT_SWING, q=16.667, jitter=0.05, seed=sd, pre=self.AUTO3, search=self.HATCH)
            self.assertLess(float(was['beacon']['dpm']), 1.4, sd)
            self.assertEqual(was['beacon']['dpl'], '1.00', sd)
            self.assertGreater(was['changes'], 2 * o['changes'], sd)

    def test_entering_at_night_it_does_not_sink_to_the_floor(self):
        # Enter leaves Auto on 1.25. 79 ms at 1.6, 60 at 1.25, 49 at 1.0: the floor buys 18% and still misses the pace, so the
        # phone keeps 1.25 where the old rule rested at 1.0. It does not climb to 1.6 either: a step up's own rule (inside 85%
        # of the budget, or 8% dearer at most) is not this round's
        for q in (0, 16.667):
            o = self.sim(self.NIGHT_ENTRY, q=q, jitter=0.03, pre=self.AUTO3_START)
            self.assertEqual((o['end'], o['trials'][0], o['trials'][2]), (1.25, 0, 0), (q, o['trace']))
            self.assertGreaterEqual(o['reach']['n'], 1, q)
            self.assertEqual(self.sim(self.NIGHT_ENTRY, q=q, jitter=0.03, pre=self.AUTO3_START, search=self.HATCH)['end'], 1.0, q)

    def test_the_rung_between_has_to_reach_the_pace(self):
        # the rule's edge, as the plan words it (if both rungs miss the pace the sharper one stays): 60 ms at 1.6, 47 at 1.25,
        # 40 at 1.0. Only the floor holds the pace, a phone goes one rung at a time (Round 204: never a jump to the floor) and
        # the rung between misses it, so the phone keeps 1.6 where the old rule walked down to 1.0: sharpness over smoothness
        for q in (0, 16.667):
            o = self.sim(self.FLOOR_ONLY, q=q, jitter=0.03, pre=self.AUTO3)
            self.assertEqual((o['end'], o['trials'][0], o['beacon']['dpl']), (1.6, 0, '1.25'), (q, o['trace']))
        self.assertEqual(self.sim(self.FLOOR_ONLY, jitter=0.03, pre=self.AUTO3, search=self.HATCH)['end'], 1.0)

    def test_a_computer_is_judged_as_before(self):
        # the rule is the pace's: unpaced (a computer, and this harness's touch device without dprPace) a step down is kept
        # on its 12% alone, however far the frame still is over the fixed 22 ms. Run for run against the old keep line
        old = self.old_block()
        for kw in ({'model': self.STRUGGLING_MAC, 'seconds': 300, 'touch': False, 'jitter': 0.05},
                   {'model': '8 + 22 * r * r', 'touch': False},
                   {'model': '3 + 9 * r * r', 'q': 16.667, 'jitter': 0.03, 'touch': False},
                   {'model': '8 + 22 * r * r'}, {'model': '8 + 22 * r * r', 'pre': self.LADDER4}):
            o, was = self.sim(**kw), self.sim(block=old, **kw)
            self.assertEqual(self.run_of(o), self.run_of(was), kw)
            self.assertEqual(o['reach'], {'on': True, 'paced': False, 'n': 0}, kw)
            self.assertGreater(o['trials'][0], 0, kw)             # and each of them does keep a step down
        # the Mac's kept steps end on a rung still far over its fixed budget (100 ms at 1.75, 49 at the floor): kept on their
        # 12% alone, which is what a paced phone no longer does
        o = self.sim(self.STRUGGLING_MAC, seconds=300, touch=False, jitter=0.05)
        seen = dict(e.split(':') for e in o['beacon']['dpf'].split('.'))
        self.assertGreater(float(seen[str(round(o['end'] * 100))]), 22)

    def test_the_hatch_is_the_old_rule(self):
        # ?dprnight=old against the keep line as it was, on every paced device above and test_pace.py's night: change for change
        old = self.old_block()
        paced = [{'model': self.NIGHT, 'q': q, 'jitter': 0.03, 'pre': self.AUTO3} for q in (0, 16.667, 33.333)] + [
            {'model': self.NIGHT_SWING, 'q': 16.667, 'jitter': 0.05, 'seed': 3, 'pre': self.AUTO3},
            {'model': self.NIGHT_ENTRY, 'jitter': 0.03, 'pre': self.AUTO3_START},
            {'model': self.NIGHT, 'jitter': 0.03, 'pre': self.SHARPER},
            {'model': self.REACHES, 'jitter': 0.03, 'pre': self.AUTO3},
            {'model': self.URGENT, 'seconds': 120, 'jitter': 0.03, 'pre': self.AUTO3},
            {'model': self.FLOOR_ONLY, 'jitter': 0.03, 'pre': self.AUTO3},
            {'model': '9 + 20 * r * r', 'q': 33.333, 'jitter': 0.03, 'seed': 5, 'pre': self.AUTO3_START}]
        differ = 0
        for kw in paced:
            hatch, was, now = self.sim(search=self.HATCH, **kw), self.sim(block=old, **kw), self.sim(**kw)
            self.assertEqual(self.run_of(hatch), self.run_of(was), kw)
            self.assertEqual(hatch['reach'], {'on': False, 'paced': True, 'n': 0}, kw)
            differ += self.run_of(now) != self.run_of(was)
        self.assertGreaterEqual(differ, 7)                         # and the comparison has teeth: the new rule runs most of them another way
        # the flag is read as the file reads its others: only this spelling, whole, turns the rule off
        for search, on in (('', True), ('?dprnight=old', False), ('?dev=1&dprnight=old&wx=clear', False), ('?dprnight=older', True),
                           ('?dprnight=new', True), ('?xdprnight=old', True), ('?dprnight=', True),
                           (None, True)):                          # a harness that holds no link at all runs the rule, as the page does
            self.assertEqual(self.sim('10', seconds=1, search=search)['reach']['on'], on, search)

    def test_sharper_at_night_keeps_its_rung(self):
        # Sharper's ladder (2.0, 1.6, 1.28, 1.0) from the rung Enter leaves it on: 1.28 buys 17% and misses the pace, so 1.6 stays
        o = self.sim(self.NIGHT, jitter=0.03, pre=self.SHARPER)
        self.assertEqual((o['levels'], o['end'], o['trials'][0]), ([2.0, 1.6, 1.28, 1.0], 1.6, 0), o['trace'])
        self.assertEqual(o['beacon']['dpl'], '1.28')

    def test_the_pace_rule_is_wired_to_the_pace(self):
        s = self.src
        self.assertEqual(s.count('dprnight=old\\b/'), 1)                       # the hatch is read once, at boot
        self.assertIn("  const DPR_REACH = { on: typeof location === 'undefined' || !/[?&]dprnight=old\\b/.test(location.search), paced: false, n: 0 };", s)
        dp = s[s.index('  function dprPace(fps) {'):]
        dp = dp[:dp.index('\n  }\n')]
        self.assertIn('DPR_REACH.paced = fps > 0;', dp)                        # paced is whatever dprPace was last handed,
        self.assertIn('dprPace(PACE.on ? g.fps : 0);', s)                      # which is PACE.on: a phone
        j = s[s.index('  function dprJudge(v, lo, now) {'):]
        j = j[:j.index('\n  }\n')]
        miss = 'const miss = t.dn && DPR_REACH.on && DPR_REACH.paced && Math.max(...t.b) <= loA * (1 - DPR_GAIN) && dprMean(t.b) > DPR_BUDGET.slow;'
        self.assertIn(miss, j)
        self.assertLess(j.index(miss), j.index(self.NEW_KEEP))
        self.assertNotIn(self.OLD_KEEP, s)
        # a refusal by the pace takes the one path every refused step down takes: the doubling hold and the load it was refused at
        self.assertEqual(j.count('D.holdDn[t.from] = now + D.waitDn[t.from]; D.waitDn[t.from] = Math.min(DPR_HOLD_MAX, D.waitDn[t.from] * 2); D.rejBase[t.from] = loA; D.rejT[t.from] = now;'), 1)
        self.assertIn('  PERF.dprReach = DPR_REACH;', s)                       # ?dev: __dbg.PERF.dprReach
        self.assertNotIn('DPR_REACH', s[s.index('  function dprBeacon() {'):s.index('  renderer.setSize(window.innerWidth, window.innerHeight);')])   # no new beacon field: dpt, dpm, dpl and dpf show it

    def test_the_beacon_says_what_happened(self):
        # a geometry-bound phone that makes 60 fps in lighter views (frames of 16.7 and 33.3 ms)
        o = self.sim('(t % 4000) < 1500 ? 14 : 29', seconds=60, q=16.667, jitter=0.03)
        b = o['beacon']
        self.assertEqual(set(b), {'dpt', 'dpm', 'dpl', 'dpv', 'dpf'})
        self.assertRegex(b['dpt'], r'^\d+\.\d+\.\d+\.\d+$')
        self.assertRegex(b['dpf'], r'^125:\d+\.100:\d+$')    # Round 204: the phone's two rungs
        self.assertIn(b['dpl'], ('1.00', '1.25'))             # the lowest ratio tried: never under the floor
        self.assertGreater(float(b['dpm']), 1.2)              # the time-weighted ratio: nearly all of it at the cap
        self.assertAlmostEqual(float(b['dpv']), 16.7, delta=1.0)   # it found the display's 60 Hz

    def test_wiring(self):
        s = self.src
        self.assertIn('else if (!once && !DPR.pinned && DPR.live && paceJudge) {', s)
        self.assertIn('if (!once && !DPR.pinned && DPR.live && (document.hidden || DPR.away || rawMs >= DPR_AWAY)) { if (!document.hidden) DPR.away = false; dprGap(now); }', s)   # review: a gap resets the controller whatever the pace judges
        self.assertIn('if (!once && !DPR.pinned && DPR.live && (document.hidden || DPR.away || rawMs >= DPR_AWAY)) { if (!document.hidden) DPR.away = false; dprGap(now); }', s)
        self.assertEqual(s.count('dprJudge(sum / n, DPR.tmp[o + 1], now);'), 1)
        self.assertNotIn('DPR.fast', s)
        self.assertIn('const DPR_CAP = isTouch ? 1.25 : 1.75;', s)          # the cap, and so the load's peak, unchanged
        self.assertIn('min: isTouch ? 1.0 : 0.9', s)
        # Round 204: the phone's floor is 1.0 on every Graphics choice, no floor probe on a phone, the display's ratio read once
        self.assertIn("smoother: { fps: 60, top: 1.0, min: 1.0,", s)
        self.assertIn("auto: { fps: 30, top: 1.6, min: 1.0,", s)
        self.assertIn('if (!isTouch && t.from === 0 && t.to < last && !D.floorProbed) {', s)
        self.assertIn('const DEV_DPR = window.devicePixelRatio || 1;', s)
        self.assertIn('const g = gfxPerf(), dev = DEV_DPR;', s)
        self.assertEqual(s.count('window.devicePixelRatio'), 3)   # DEV_DPR, the beacon's display field and the comment
        enter = s[s.index("  btnEnter.addEventListener('click', () => {"):]
        enter = enter[:enter.index('\n  });\n')]
        self.assertLess(enter.index('if (gateGo) { gateGo(); return; }'), enter.index('DPR.live = true;'))
        self.assertIn("beacon('perf', {", enter)
        self.assertIn("beacon('settled', {", enter)                        # 'settled', not 'perf3': st=perf& stays one sample a session
        self.assertEqual(enter.count('...dprBeacon()'), 3)                     # perf, settled and (Round 168) late


if __name__ == '__main__':
    unittest.main()
