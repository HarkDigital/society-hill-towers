"""Round 277 (Step 0 of the Dec 2 phone plan): ABTRIAL, the opt-in A-B-A cost trial.

An iPhone has no GPU timer and WebKit's fenceSync blocks, so what a look costs on Mike's phone can only be read as the
change in the frame interval between alternating windows, with the pace lifted and the ratio pinned. The machine is cut
from app.js and run under Node with the page's own resolution controller, its pace block and frame()'s own lines (the pace
gate, the perf ring, the controller's windows, the pace's medians), against a modelled device whose frame costs what the
switches say:

- the windows alternate (a null pair that flips nothing, then A B A B A B A B A), a flip lands between two frames, and the
  held value is held on every B frame at the draw and on no other;
- a trial's frames are drawn at every refresh and reach none of the page's statistics: not the pace's counters, the perf
  ring, the controller's windows and sums, the pace's medians, the JavaScript split, nor the stall counters;
- it prices a switch (the arms' means, the JavaScript apart), the null pair reads a drift, the mean drops the slowest fifth;
- a touch stops it before the control it was meant for hears it, and everything goes back as it was;
- a switch with nothing to switch is skipped; a `move` switch rocks the eye and leaves it where it stood;
- the ways in: the address, the long press on the Graphics label, the probe; ?abtrial=0 takes them away;
- the crumb is marked while it runs, and the boot block (through tests/test_recovery.py's harness) reads a marked crumb as
  no death; the beacon field's name, its characters and the capture skill's reader;
- the review's two: a trial that did not finish says why on the wire (name.x, the reason's letter, the queue's seconds:
  every letter is reached through the machine below) and its queue's beacon goes whether or not anything was measured;
  and wk says how the screen's wake lock answered (none here, no answer, granted, refused). The deaths counted before a
  death in a trial carry.
"""
import importlib.util
import json
from pathlib import Path
import re
import unittest

try:
    from .test_recovery import boot_script, run_node, cut          # python3 -m unittest tests.test_abtrial
except ImportError:
    from test_recovery import boot_script, run_node, cut           # python3 -m unittest discover -s tests

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / 'app.js').read_text()
BEACONS_PY = ROOT.parent / '.claude' / 'skills' / 'philly3d-capture' / 'scripts' / 'beacons.py'
BAD = ('—', '–', '·')   # no em dash, en dash or middot in a user-facing string

AB_START = '  // ---- Round 277 (Step 0 of the Dec 2 phone plan, "read before spending"): ABTRIAL'
AB = cut(SRC, AB_START, '  // the installed app (PWA) opens its window')
i = SRC.index('  const DPR = { cap: renderer.getPixelRatio()')
LITERAL = SRC[i:SRC.index('\n', i)]
CONTROLLER = cut(SRC, '  const DPR_SLOW = ', '  renderer.setSize(window.innerWidth, window.innerHeight);')
PACE = cut(SRC, '  const GFX_PERF = {', AB_START)
FRAME = cut(SRC, '  function frame(now, once) {', '\n  }\n')
HEAD = cut(FRAME, '    let paceActive = true;', '    if (introSpin && !interacted)')
TAIL = cut(FRAME, '    if (ab) abFrame(rawMs, tPre - tFrame, performance.now() - tPre);', '    // Round 167: what the steps staged after the last flushUploads')
i = SRC.index('  const bootMark = (step, ctx) => {')
BOOTMARK = SRC[i:SRC.index('\n', i)]
i = SRC.index('      { const ab = f(() => abField());')
FACTS = SRC[i:SRC.index('\n', i)]   # measFacts' own line for the run beacons: ab, and wk beside it

# the page's world, as far as the machine and frame()'s lines read it: a scripted clock, the listeners, the timers, the
# camera, and a device whose frame costs what its switches say (W: the work of a drawn frame, ms)
HARNESS = r'''
let CLOCK = 0;
const performance = { now: () => CLOCK };
const isTouch = @@TOUCH@@;
const location = { search: @@SEARCH@@ };
const winL = {}, docL = {}, labL = {};
const window = { addEventListener: (t, f) => { (winL[t] = winL[t] || []).push(f); } };
const labStyle = {}, LABEL = @@LABEL@@ ? { addEventListener: (t, f) => { (labL[t] = labL[t] || []).push(f); }, style: { setProperty: (k, v) => { labStyle[k] = v; } } } : null;
const document = { hidden: false, visibilityState: 'visible', addEventListener: (t, f) => { (docL[t] = docL[t] || []).push(f); }, getElementById: (id) => (id === 'gfxLabel' ? LABEL : null) };
const fire = (L, t, e) => { for (const f of (L[t] || []).slice()) f(e || { preventDefault() {} }); };
let TID = 0; const TIMERS = new Map();
const setTimeout = (f, ms) => { TIMERS.set(++TID, { f, at: CLOCK + ms }); return TID; }, clearTimeout = (id) => { TIMERS.delete(id); };
const runTimers = () => { for (const [id, q] of [...TIMERS]) if (q.at <= CLOCK) { TIMERS.delete(id); q.f(); } };
class V3 { constructor(x = 0, y = 0, z = 0) { this.x = x; this.y = y; this.z = z; } set(x, y, z) { this.x = x; this.y = y; this.z = z; return this; } copy(v) { return this.set(v.x, v.y, v.z); }
  distanceToSquared(v) { return (this.x - v.x) ** 2 + (this.y - v.y) ** 2 + (this.z - v.z) ** 2; } addScaledVector(v, s) { this.x += v.x * s; this.y += v.y * s; this.z += v.z * s; return this; } }
class Q4 { constructor(x = 0, y = 0, z = 0, w = 1) { this.x = x; this.y = y; this.z = z; this.w = w; } copy(q) { this.x = q.x; this.y = q.y; this.z = q.z; this.w = q.w; return this; } dot(q) { return this.x * q.x + this.y * q.y + this.z * q.z + this.w * q.w; } }
const THREE = { Vector3: V3, Quaternion: Q4 };
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const renderer = { ratio: isTouch ? 1.25 : 1.75, sets: 0, getPixelRatio() { return this.ratio; }, setPixelRatio(r) { this.ratio = r; this.sets++; } };
const DEV_DPR = isTouch ? 3 : 2;
const GFX = { pick: 'auto', hooks: [] };
@@LITERAL@@
if (@@DPRPIN@@) DPR.pinned = true;   // ?dpr
function applyDPR(r) { DPR.cur = r; renderer.setPixelRatio(r); }
@@CONTROLLER@@
@@PACE@@
// the boot block's two lines the machine leans on, the crumb's writer the page's own
const store = new Map(), localStorage = { getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => { store.set(k, String(v)); }, removeItem: (k) => { store.delete(k); } };
const BOOT_KEY = 'philly3d.boot', bootFails = 0, LITE = false, TIER = 0; let bootHeld = false;
const ABTRIAL = { run: false };
@@BOOTMARK@@
const crumb = () => JSON.parse(localStorage.getItem(BOOT_KEY) || 'null');
// what the machine reads of the page
const PERF = { ring: new Float32Array(600), ri: 0, rn: 0, enterT: 0, failed: [] };
const MEAS = { away: false, counted: 0, js: 0 };
function measFrame(rawMs, once) { if (once || !DPR.live) return; if (document.hidden || MEAS.away) { MEAS.away = document.hidden; return; } MEAS.counted++; }   // the page's own rule: time away counts nothing
function measJs() { MEAS.js++; }
const lapse = { on: false }; let glDead = false, frameNo = 0, last = 0, devHud = null, devHudT = 0;
// the visitor has flown once (the attract circle is over) unless a test says otherwise
const MODE = { ORBIT: 0, WALK: 1, FLY: 2 }; let mode = MODE.FLY, introSpin = false, interacted = true, orbitSpin = false;
const modeLog = [], glideCancel = () => { modeLog.push('glide'); }, setMode = (m, noLock) => { modeLog.push([m, !!noLock]); mode = m; introSpin = false; orbitSpin = false; };
const gpuFrame = () => {}, pinOccPoll = () => {}, perfLine = () => '';
const notices = [], FAULT = { notice: false }, notice = (text, ms) => { if (FAULT.notice) throw new Error('boom'); notices.push([text, ms]); };
// a wake lock that answers at once (WAKE.grant), later (WAKE.later holds the answer) or refuses
const WAKE = { asked: 0, held: 0, released: 0, grant: true, later: null };
const wakeSentinel = () => { WAKE.held++; return { release: () => { WAKE.held--; WAKE.released++; return { catch() {} }; } }; };
const navigator = { wakeLock: { request: (kind) => { WAKE.asked++; WAKE.kind = kind; return { then: (ok, no) => { if (WAKE.grant === 'later') WAKE.later = () => ok(wakeSentinel()); else if (WAKE.grant) ok(wakeSentinel()); else no(new Error('NotAllowedError')); } }; } } };
let panelOpen = true, panelsClosed = 0; const closePanels = () => { if (panelOpen) { panelOpen = false; panelsClosed++; } };   // a panel stands open until the machine lets it go
const sent = [], beacon = (st, x) => { sent.push([st, x]); };
const perfStats = () => ({ p50: 41, p95: 60, calls: 900, tris: 8000000, dpr: DPR.cur }), runFacts = () => ({ dcn: 0 }), gputBeacon = () => ({});
const measFacts = (st) => { const o = { stl: '0.0.0.0.0' }, f = (fn) => { try { return fn(); } catch (e) { return ''; } };
@@FACTS@@
  return o; };
const SHADE = { v: 0.5 };   // the swept shadow's strength as vegUpdate writes it each frame (0 at night)
const canU = { uCanSun: { value: { w: 0 } } };
const PEOPLE_ON = true, PEOPLE = { live: true }, PPL = { n: 12 }, NEAR = { people: true };
const PIN_OCC_MOVE_EVERY = 1, PIN_OCC = { moveEvery: 1, lastFrame: -9, pv: new V3(1e9, 0, 0), images: 0 }, PIN_MESHES = [{ visible: true, count: 6 }];
const TRAFFIC = { on: true, n: 300 }; let trafficReady = true, trafficNextRecon = 5;
const ANISO = { cap: 16 }, ANISO_ARMS = [], anisoLive = (arm) => { ANISO_ARMS.push(arm); return 0; }; let ANISO_BOOT = 'new';   // the merge: the round's own sampler levels as a switch
const lampMapU = { uLampOn: { value: 0 }, uLampReal: { value: { x: 1 } } };
const EYE = new V3(-1500, 350, -700), camera = { position: new V3().copy(EYE), quaternion: new Q4(0, 0.6, 0, 0.8), getWorldDirection: (t) => t.set(0, 0, -1) };
@@AB@@
// the device: a drawn frame's work in ms, by what is on; its JavaScript before the draw and the draw call's own CPU
const M = Object.assign({ base: 41, bsh: 2, people: 3, traffic: 5, pin: 6, jp: 12, jr: 9, jpTraffic: 2, jitter: 0, drift: 0, q: 0 }, @@MODEL@@);
let seed = @@SEED@@; const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const log = [];   // every drawn frame: [ab, the switch, the window, B, the shade at the draw, people, traffic, the pins' cadence, a pin image drawn, the eye's offset, ms since the frame before]
let DRAWN = false, WORK = 0, HUD = null;
function frame(now, once) {
  DRAWN = false;
@@HEAD@@
  DRAWN = true;
  // the page's steps: the controller sets the eye, vegUpdate writes the shade, the traffic and the walkers fill or do not
  camera.position.copy(EYE); canU.uCanSun.value.w = SHADE.v;
  PPL.n = PEOPLE.live && NEAR.people ? 12 : 0; TRAFFIC.n = TRAFFIC.on && !TRAFFIC.hold ? 300 : 0;   // (trafficStep's own branch)
  const name = ABTRIAL.name, w = ABTRIAL.w, B = ABTRIAL.B;
  if (ab) abHold();
  // the pins' cadence (pinOccDue): an image when the eye has moved since the frame before, every moveEvery frames
  const moving = camera.position.distanceToSquared(PIN_OCC.pv) > 1e-4; PIN_OCC.pv.copy(camera.position);
  const img = moving && frameNo - PIN_OCC.lastFrame >= PIN_OCC.moveEvery;
  if (img) { PIN_OCC.lastFrame = frameNo; PIN_OCC.images++; }
  WORK = (M.base + (canU.uCanSun.value.w > 0.001 ? M.bsh : 0) + (PPL.n ? M.people : 0) + (TRAFFIC.n ? M.traffic : 0) + (img ? M.pin : 0) + M.drift * now / 1000) * (1 + M.jitter * (rnd() * 2 - 1));
  CLOCK += M.jp + (TRAFFIC.n ? M.jpTraffic : 0);
  const tj2 = 0, tj3 = 0, tj4 = 0, tPre = performance.now();
  CLOCK += M.jr;
  log.push([ab ? 1 : 0, name, w, B ? 1 : 0, canU.uCanSun.value.w, PEOPLE.live ? 1 : 0, TRAFFIC.n ? 1 : 0, PIN_OCC.moveEvery, img ? 1 : 0, +(EYE.z - camera.position.z).toFixed(3), +rawMs.toFixed(3)]);
@@TAIL@@
}
// the display: with M.q a refresh every q ms, and a drawn frame's next refresh the first after its work is done; without it an
// ideal one, whose next frame comes the moment the work is done (a skipped refresh is a millisecond). The page has been open 9 s
const R = M.q || 1;
let T = 9000;
function run(ms, each) {
  const end = T + ms;
  while (T < end) {
    CLOCK = T; runTimers();
    if (each) each(T);
    CLOCK = T;
    frame(T, false);
    T = !DRAWN ? T + R : M.q ? Math.max(T + R, Math.ceil((T + WORK) / R - 1e-9) * R) : T + WORK;
  }
}
const enter = () => { PERF.enterT = T; DPR.live = true; dprMode(); PACE.lastInput = T; DPR.tw = 0; DPR.tt = 0; DPR.i = 0; DPR.ring.fill(0); DPR.hist = []; DPR.since = -1; };   // the Enter handler's own lines
const stats = () => ({ rn: PERF.rn, ri: PERF.ri, tt: DPR.tt, tw: DPR.tw, i: DPR.i, hist: DPR.hist.length, seen: DPR.seen.join(), tri: DPR.tri.join(), cur: DPR.cur, refreshes: PACE.refreshes, drawn: PACE.drawn, liveMs: PACE.liveMs, idleMs: PACE.idleMs, pn: PACE.pn, counted: MEAS.counted, js: MEAS.js });
const trialFrames = () => log.filter((e) => e[0]);
const out = {};
bootMark('running', 's40,r1.25');
@@BODY@@
console.log(JSON.stringify(out));
'''


def sim(tc, body, touch=True, search='', label=True, model=None, seed=7, dprpin=False, head=None):
    s = HARNESS
    for k, v in {'@@TOUCH@@': 'true' if touch else 'false', '@@SEARCH@@': json.dumps(search), '@@LABEL@@': 'true' if label else 'false', '@@LITERAL@@': LITERAL,
                 '@@DPRPIN@@': 'true' if dprpin else 'false', '@@CONTROLLER@@': CONTROLLER, '@@PACE@@': PACE, '@@BOOTMARK@@': BOOTMARK, '@@FACTS@@': FACTS, '@@AB@@': AB, '@@HEAD@@': head or HEAD, '@@TAIL@@': TAIL,
                 '@@MODEL@@': json.dumps(model or {}), '@@SEED@@': str(seed), '@@BODY@@': body}.items():
        s = s.replace(k, v)
    return run_node(tc, s)


WINDOW = 44          # AB_SKIP + AB_WIN
WINDOWS = 11         # AB_NULL + AB_ARMS
FIELD = r'[a-z0-9]+(?:\.-?\d+){8}'
STOP = r'[a-z0-9]+\.x%s\.(\d+)'   # a trial that did not finish: its name, x and the reason's letter, the queue's whole seconds


class Machine(unittest.TestCase):
    def test_the_constants(self):
        self.assertIn('const AB_WIN = 40, AB_SKIP = 4, AB_NULL = 2, AB_ARMS = 9;', AB, 'nine alternating windows of 40 drawn frames after a null pair')
        self.assertIn('const AB_AFTER = 20000, AB_QUIET = 3000, AB_ARMED_MAX = 90000;', AB, 'Enter plus 20 s and a still eye')
        self.assertIn("const ABTRIAL_QUEUE = ['null', 'forest', 'lips', 'aniso', 'pinmove', 'bsh', 'people', 'traffic'];", AB)
        for name in ('null', 'bsh', 'people', 'pinmove', 'traffic', 'aniso', 'anisopools'):
            self.assertRegex(AB, r'\n    %s: \{' % name, name + ' is a registered switch, a line of its own')

    def test_inert_unless_started(self):
        o = sim(self, r'''
run(5000); enter(); run(60000);
out.st = ABTRIAL.st; out.run = ABTRIAL.run; out.alloc = ABTRIAL.g; out.ab = trialFrames().length; out.frames = log.length; out.notices = notices.length; out.sent = sent.length;
out.probe = PERF.abtrial(); out.pinned = DPR.pinned; out.crumb = crumb().ctx;
out.listeners = { win: Object.keys(winL).sort(), label: Object.keys(labL).sort() }; out.labStyle = labStyle;
''')
        self.assertEqual((o['st'], o['run'], o['alloc'], o['ab'], o['notices'], o['sent']), (0, False, None, 0, 0, 0), 'no queue armed: no trial frame, nothing allocated, not a word')
        self.assertGreater(o['frames'], 300)
        self.assertEqual(o['probe']['on'], True)
        self.assertEqual((o['probe']['st'], o['probe']['ab'], o['probe']['trials'], o['probe']['wk']), (0, '', 0, -1), 'and the wake lock never asked for')
        self.assertEqual(o['probe']['switches'], ['null', 'bsh', 'people', 'pinmove', 'traffic', 'aniso', 'anisopools'])
        self.assertEqual((o['pinned'], o['crumb']), (False, 's40,r1.25'))
        self.assertEqual(o['listeners']['label'], ['contextmenu', 'pointercancel', 'pointerdown', 'pointerleave', 'pointermove', 'pointerup'])
        self.assertEqual(o['labStyle'], {'-webkit-user-select': 'none', 'user-select': 'none', '-webkit-touch-callout': 'none'}, 'a held finger selects nothing on the word')

    def test_the_windows_alternate(self):
        o = sim(self, r'''
enter(); run(120000);
const tf = trialFrames();
out.panel = [panelOpen, panelsClosed];
out.n = tf.length; out.first = log.findIndex((e) => e[0]);
out.names = [...new Set(tf.map((e) => e[1]))];
// per window: its frames, its B flag, the shade at the draw
out.win = []; for (let w = 0; w < 11; w++) { const f = tf.filter((e) => e[2] === w); out.win.push([f.length, [...new Set(f.map((e) => e[3]))].join(), [...new Set(f.map((e) => e[4]))].join()]); }
// the frames around the trial: paced before and after it, every refresh inside it
const k0 = out.first, k1 = k0 + tf.length;
out.gapBefore = log.slice(k0 - 5, k0).map((e) => e[10]); out.gapIn = [Math.min(...tf.slice(1).map((e) => e[10])), Math.max(...tf.slice(1).map((e) => e[10]))]; out.gapAfter = log.slice(k1 + 1, k1 + 5).map((e) => e[10]);
out.after = { st: ABTRIAL.st, run: ABTRIAL.run, shade: log[log.length - 1][4], ab: PERF.abtrial().ab, notices, last: ABTRIAL.last.win.length };
''', search='?dev=1&abtrial=bsh', model={'q': 16.667})
        self.assertEqual(o['n'], WINDOW * WINDOWS, '11 windows of 4 + 40 frames')
        self.assertEqual(o['panel'], [False, 1], 'a queue from the address closes an open panel as it starts')
        self.assertEqual(o['names'], ['bsh'])
        want = [[WINDOW, b, '0' if b == '1' else '0.5'] for b in ('0', '0', '0', '1', '0', '1', '0', '1', '0', '1', '0')]
        self.assertEqual(o['win'], want, 'a null pair, then A B A B A B A B A; the shade held at 0 on every B frame at the draw and on no other')
        # a still phone draws 12 times a second (every fifth refresh); the trial draws at the first refresh its work allows
        # (51 ms: the fourth, 66.7 ms; 49 ms with the shade held: the third, 50 ms)
        for g in o['gapBefore'] + o['gapAfter']:
            self.assertAlmostEqual(g, 83.3, delta=0.1)
        self.assertAlmostEqual(o['gapIn'][0], 50, delta=0.1)
        self.assertAlmostEqual(o['gapIn'][1], 66.7, delta=0.1)
        a = o['after']
        self.assertEqual((a['st'], a['run'], a['shade'], a['last']), (0, False, 0.5, WINDOWS))
        self.assertRegex(a['ab'], '^' + FIELD + '$')
        self.assertEqual([n[0] for n in a['notices']], ['Measuring, hold still', 'Measured, thank you'])

    def test_it_waits_for_enter_plus_20_s_and_a_still_eye(self):
        o = sim(self, r'''
run(8000); out.beforeEnter = ABTRIAL.st;
enter();
// the eye keeps moving until 30 s after Enter, and a key is pressed 2 s after it stops
run(60000, (t) => { if (t - PERF.enterT < 30000) { EYE.x += 0.5; out.stop = t; } if (!out.key && t - PERF.enterT >= 32000) { out.key = t; fire(winL, 'keydown'); } });
const k = log.findIndex((e) => e[0]);
out.at = log.slice(0, k + 1).reduce((s, e) => s + e[10], 0);
''', search='?abtrial=null', model={'q': 16.667})
        self.assertEqual(o['beforeEnter'], 1, 'armed from the address, and nothing more before Enter')
        self.assertGreater(o['key'], o['stop'] + 1900)
        self.assertGreaterEqual(o['at'], o['key'] + 3000 - 1, 'three quiet seconds after the last input, not only after the eye stopped')
        self.assertLess(o['at'], o['key'] + 3000 + 120)
        o = sim(self, r'''
enter(); run(40000);
const k = log.findIndex((e) => e[0]);
out.at = log.slice(0, k + 1).reduce((s, e) => s + e[10], 0) - PERF.enterT;
''', search='?abtrial=null', model={'q': 16.667})
        self.assertGreaterEqual(o['at'], 20000, 'a phone left alone from Enter: 20 s, never sooner')
        self.assertLess(o['at'], 20200)

    def test_the_attract_circle_ends_when_the_queues_time_comes(self):
        # nobody has touched the city: it circles City Hall for good, and a still eye would never come
        o = sim(self, r'''
mode = MODE.ORBIT; introSpin = true; interacted = false;
enter();
run(60000, () => { if (mode === MODE.ORBIT && introSpin) { EYE.x += 0.5; out.circled = T - PERF.enterT; } });
const k = log.findIndex((e) => e[0]);
out.at = log.slice(0, k + 1).reduce((s, e) => s + e[10], 0) - PERF.enterT;
out.modeLog = modeLog; out.state = [mode, introSpin, interacted]; out.trials = PERF.abtrial().trials;
''', search='?abtrial=null', model={'q': 16.667})
        self.assertEqual(o['modeLog'], ['glide', [2, True]], 'flight from where the circle is, as a first touch takes it, and no pointer lock')
        self.assertEqual(o['state'], [2, False, True])
        self.assertGreaterEqual(o['circled'], 20000 - 100)
        self.assertLess(o['circled'], 20000 + 100, 'it circled until Enter plus 20 s')
        self.assertGreaterEqual(o['at'], o['circled'] + 3000 - 1, 'and the quiet is counted from there')
        self.assertLess(o['at'], o['circled'] + 3000 + 200)
        self.assertEqual(o['trials'], 1)

    def test_its_frames_reach_no_statistic(self):
        body = r'''
const snap = () => ({ s: stats(), ring: Array.from(PERF.ring).join(), win: Array.from(DPR.ring).join() });
enter(); run(10000); out.s0 = stats(); out.pin0 = DPR.pinned;
// pre: the page's figures as the last frame before the trial left them; end: as its last frame left them
run(70000, () => { if (ABTRIAL.st === 1) out.pre = snap(); else if (ABTRIAL.run) { if (!out.mid) out.mid = { pinned: DPR.pinned, crumb: crumb().ctx }; } else if (out.pre && !out.end) { out.end = snap(); out.endState = { pinned: DPR.pinned, crumb: crumb().ctx, away: [DPR.away, MEAS.away] }; } });
out.n = trialFrames().length; out.done = PERF.abtrial().trials;
// the phone is picked up again: its frames count from here
run(4000, () => { fire(winL, 'pointermove'); EYE.x += 0.5; });
out.s1 = stats(); out.away1 = [DPR.away, MEAS.away];
'''
        for touch in (True, False):
            o = sim(self, body, touch=touch, search='?abtrial=null', model={'q': 16.667})
            self.assertEqual((o['n'], o['done']), (WINDOW * WINDOWS, 1), touch)
            self.assertFalse(o['pin0'])
            self.assertEqual(o['mid'], {'pinned': True, 'crumb': 's40,r1.25,ab1'}, 'the ratio pinned and the crumb marked while it runs')
            # across the trial's 484 frames nothing of the page's moved: the pace's counters, the perf ring, the controller's
            # window, sums, rungs and trials, the pace's medians, the stall counters and the JavaScript split
            self.assertEqual(o['pre'], o['end'], touch)
            self.assertEqual(o['endState'], {'pinned': False, 'crumb': 's40,r1.25', 'away': [True, True]}, 'the pin and the crumb as they were, and the page told it was away')
            self.assertEqual(o['away1'], [False, False], 'which the controller and the stall counters each took at their next frame')
            s0, pre, s1 = o['s0'], o['pre']['s'], o['s1']
            if touch:   # a phone: the pace's gate counted every refresh before the trial, and none of its frames
                self.assertGreater(pre['refreshes'], s0['refreshes'] + 200)
                self.assertGreater(s1['refreshes'], pre['refreshes'])
                self.assertGreater(s1['pn'], pre['pn'], 'the medians take frames again')
            else:       # a computer: every frame before the trial reached the ring and the controller's sums, and none of its frames
                self.assertGreater(pre['rn'], s0['rn'] + 100)
                self.assertGreater(pre['tt'], s0['tt'])
                self.assertGreater(s1['tt'], pre['tt'])
            self.assertGreater(s1['rn'], pre['rn'], 'the perf ring takes frames again')
            self.assertGreater(s1['counted'], pre['counted'])
            self.assertGreater(s1['js'], pre['js'])

    def test_a_frame_loop_that_would_have_counted_them(self):
        # the same computer with the guard taken out of frame()'s own line: the perf ring takes every one of the trial's
        # frames, which is what the guard is for
        head = HEAD.replace('const paceJudge = !ab && (', 'const paceJudge = (')
        self.assertNotEqual(head, HEAD)
        o = sim(self, r'''
enter(); run(70000, () => { if (ABTRIAL.st === 1) out.pre = stats(); else if (ABTRIAL.run) out.last = stats(); });
out.d = out.last.rn - out.pre.rn;
''', touch=False, search='?abtrial=null', model={'q': 16.667}, head=head)
        self.assertGreater(o['d'], 400)

    def test_it_prices_a_switch(self):
        # an ideal display (no refresh to wait for): the arms' means are the device's own figures
        o = sim(self, r'''
enter(); run(200000);
out.ab = PERF.abtrial().ab; out.last = ABTRIAL.last; out.sent = sent; out.trials = PERF.abtrial().trials;
''', search='?abtrial=null,bsh,traffic')
        null, bsh, traffic = [e.split('.') for e in o['ab'].split('_')]
        self.assertRegex(o['ab'], '^' + FIELD + '_' + FIELD + '_' + FIELD + '$')
        self.assertEqual(o['trials'], 3)
        # the device: 41 ms and the shade's 2, the walkers' 3 and the traffic's 5 are on in A; 12 ms of JavaScript and 2 more with the traffic; 9 in the draw call
        self.assertEqual(null, ['null', '510', '510', '0', '0', '140', '140', '90', '90'])
        self.assertEqual(bsh, ['bsh', '510', '490', '0', '0', '140', '140', '90', '90'], 'the shade held at 0 is 2.0 ms cheaper')
        self.assertEqual(traffic, ['traffic', '510', '460', '0', '0', '140', '120', '90', '90'], 'the traffic off is 5.0 ms cheaper, 2.0 of it JavaScript')
        self.assertEqual(o['last']['name'], 'traffic')
        self.assertEqual(len(o['last']['win']), WINDOWS)
        # one beacon as the queue ends, with what it measured and the session's run figures
        self.assertEqual(len(o['sent']), 1)
        st, x = o['sent'][0]
        self.assertEqual(st, 'abtrial1')
        self.assertEqual(x['ab'], o['ab'])
        self.assertEqual(x['wk'], 2, 'and how the wake lock answered beside it: granted')
        for k in ('p50', 'p95', 'calls', 'tris', 'dpr', 'mode', 'dpt', 'dpm', 'dpf', 'jp', 'jr', 'fg', 'stl'):
            self.assertIn(k, x, k)

    def test_a_drift_falls_on_both_arms(self):
        # the phone warms: every second of the trial costs 0.05 ms more. The arms' difference keeps the switch's 2.0 ms (a
        # steady drift cancels in A B A), and the null pair reads the drift itself, about a window's worth
        o = sim(self, r'''
enter(); run(120000);
out.ab = PERF.abtrial().ab; out.win = ABTRIAL.last.win;
''', search='?abtrial=bsh', model={'drift': 0.05})
        name, a, b, nul, spread = o['ab'].split('.')[:5]
        self.assertAlmostEqual((int(a) - int(b)) / 10, 2.0, delta=0.15)
        self.assertGreater(int(nul), 0)
        self.assertAlmostEqual(int(nul) / 10, 0.05 * 44 * 0.05, delta=0.1)   # 44 frames of about 50 ms at 0.05 ms a second
        self.assertLessEqual(int(spread), 1, 'the four local differences agree')
        self.assertGreater(o['win'][10], o['win'][2] + 0.5, 'the last A window is dearer than the first')

    def test_on_a_60_hz_display_with_jitter(self):
        # a display that waits for its refresh shows the work rounded up to it, and the work jitters (here 15% a frame,
        # about 7 ms): one trial of nine windows reads nothing as under 3 ms and a 6 ms switch as 3 to 12, over the truth
        # where the jitter is narrower than a refresh (the block's comment). The figures printed are this model's, not a
        # phone's; the JavaScript's parts are read off the clock and are exact whatever the display
        res = []
        for seed in (3, 7, 11, 23):
            o = sim(self, r'''
enter(); run(160000);
out.ab = PERF.abtrial().ab;
''', search='?abtrial=null,traffic', model={'q': 16.667, 'jitter': 0.15, 'traffic': 6}, seed=seed)
            null, traffic = [[int(v) / 10 for v in e.split('.')[1:]] for e in o['ab'].split('_')]
            res.append((round(null[0] - null[1], 1), null[2], null[3], round(traffic[0] - traffic[1], 1), traffic[3]))
            self.assertLess(abs(null[0] - null[1]), 3, seed)
            self.assertGreater(traffic[0] - traffic[1], 3, seed)
            self.assertLess(traffic[0] - traffic[1], 12, seed)
            self.assertEqual((traffic[4] - traffic[5], traffic[6] - traffic[7]), (2.0, 0.0), 'jp and jr')
        print('\n    a 60 Hz display, 15%% jitter, four seeds (null A-B, null pair, null spread, a 6.0 ms switch A-B, its spread): %s' % res)

    def test_the_mean_drops_the_slowest_fifth(self):
        o = sim(self, r'''
enter(); run(21000);
ABTRIAL.tmp = new Float32Array(40);
const a = new Float32Array(40).fill(30); for (let k = 0; k < 8; k++) a[k * 5] = 300;   // eight hitches in a window of forty
out.eight = abTrim(a);
a[1] = 300; out.nine = +abTrim(a).toFixed(3);                                          // a ninth is no longer the fifth
out.order = Array.from(a.slice(0, 6));                                                 // the window itself is left as it was
// one stall inside a trial is the trimmed fifth's, and no window keeps it
let hit = 0; const base = M.base;
run(60000, () => { if (ABTRIAL.run && ABTRIAL.w === 4 && ABTRIAL.f === 20 && !hit) { hit = 1; M.base = 900; } else M.base = base; });
out.ab = PERF.abtrial().ab; out.win = ABTRIAL.last.win;
''', search='?abtrial=bsh')
        self.assertEqual(o['eight'], 30)
        self.assertAlmostEqual(o['nine'], (31 * 30 + 300) / 32, places=2)
        self.assertEqual(o['order'], [300, 300, 30, 30, 30, 300])
        self.assertEqual(o['ab'].split('.')[:5], ['bsh', '510', '490', '0', '0'])

    def test_a_touch_stops_it_and_puts_everything_back(self):
        o = sim(self, r'''
enter(); run(21000);
// a control's own handler, registered after the machine's: what it finds when the touch reaches it
winL.pointerdown.push(() => { HUD = { layer: TRAFFIC.on, held: !!TRAFFIC.hold, recon: trafficNextRecon, run: ABTRIAL.run, pinned: DPR.pinned, crumb: crumb().ctx }; });
let fired = 0;
run(60000, () => { if (!fired && ABTRIAL.run && ABTRIAL.name === 'traffic' && ABTRIAL.B && ABTRIAL.f === 10) { fired = 1; out.mid = { layer: TRAFFIC.on, held: !!TRAFFIC.hold, cars: TRAFFIC.n, w: ABTRIAL.w, pinned: DPR.pinned, crumb: crumb().ctx }; fire(winL, 'pointerdown'); } });
out.hud = HUD; out.probe = PERF.abtrial(); out.notices = notices.map((n) => n[0]); out.sent = sent.map((s) => [s[0], s[1].ab]);
out.frames = trialFrames().length; out.lastFrame = log[log.length - 1].slice(0, 9); out.pace = [PACE.on, PACE.fps];
// and the same touch with the ratio pinned from the address (?dpr): the pin stays
''', search='?abtrial=null,traffic,bsh')
        self.assertEqual(o['mid'], {'layer': True, 'held': True, 'cars': 0, 'w': 3, 'pinned': True, 'crumb': 's40,r1.25,ab1'}, 'the cars held, the layer\'s own flag never touched')
        self.assertEqual(o['hud'], {'layer': True, 'held': False, 'recon': 0, 'run': False, 'pinned': False, 'crumb': 's40,r1.25'}, 'the control hears the touch with everything back')
        p = o['probe']
        self.assertEqual((p['st'], p['why'], p['aborts'], p['trials'], p['queue'], p['B']), (0, 'touch', 1, 1, [], False))
        m = re.match('^' + FIELD + '_' + STOP % 't' + '$', p['ab'])
        self.assertTrue(m, 'the finished trial, and the one that was stopped, by a touch: ' + p['ab'])
        # the null trial's 484 frames of 51 ms, then three windows of the traffic's and ten frames of its first B (46 ms)
        self.assertEqual(int(m.group(1)), round((626 * 51 - 10 * 5) / 1000), 'and the seconds the queue had run')
        self.assertEqual(o['notices'], ['Measuring, hold still', 'Measurement stopped'])
        self.assertEqual(o['sent'], [['abtrial1', p['ab']]], 'what was measured before the touch still goes, the stop with it')
        self.assertEqual(o['frames'], WINDOW * WINDOWS + 3 * WINDOW + 10, 'the null trial whole, then the traffic trial to the tenth frame of its first B window')
        self.assertEqual(o['lastFrame'], [0, '', 0, 0, 0.5, 1, 1, 1, 0], 'and the frames after it are the page\'s own')
        self.assertEqual(o['pace'], [True, 30])

    def test_every_other_way_it_ends(self):
        # each way, the letter it leaves on the wire (the review: a phone has no console, and a bare bsh.x read alike for an
        # Auto-Lock's hide, a stray touch and a 4 s frame) and the seconds the queue had run: three windows of 51 ms frames
        # and ten of the first B window's 49, 7.2 s; the gap is seen a 5 s frame later
        for how, want, letter, secs in (("fire(winL, 'touchstart')", 'touch', 't', 7), ("fire(winL, 'wheel')", 'touch', 't', 7), ("fire(winL, 'keydown')", 'touch', 't', 7), ("fire(winL, 'resize')", 'resize', 'r', 7),
                                        ("document.hidden = true; fire(docL, 'visibilitychange'); document.hidden = false", 'hidden', 'h', 7), ("GFX.pick = 'sharper'; for (const f of GFX.hooks) f('sharper')", 'gfx', 'f', 7),
                                        ('EYE.x += 0.5', 'moved', 'm', 7), ('camera.quaternion.copy(new Q4(0, 0.7071, 0, 0.7071))', 'moved', 'm', 7), ('M.base = 5000', 'gap', 'g', 12), ("PERF.abtrial(false)", 'dbg', 'd', 7)):
            o = sim(self, r'''
enter(); run(21000);
let fired = 0; const base = M.base;
run(30000, () => { if (!fired && ABTRIAL.run && ABTRIAL.B && ABTRIAL.f === 10) { fired = 1; %s; } });
out.p = PERF.abtrial(); out.shade = log[log.length - 1][4]; out.pinned = DPR.pinned; out.top = DPR.top; out.fps = PACE.fps; out.crumb = crumb().ctx; out.last = log[log.length - 1][0];
out.sent = sent.map((s) => [s[0], s[1].ab, s[1].wk]);
''' % how, search='?abtrial=bsh')
            p = o['p']
            self.assertEqual((p['st'], p['why'], o['shade'], o['pinned'], o['crumb'], o['last']), (0, want, 0.5, False, 's40,r1.25', 0), how)
            m = re.match('^' + STOP % letter + '$', p['ab'])
            self.assertTrue(m, '%s: bsh.x%s and its seconds, not %s' % (how, letter, p['ab']))
            self.assertEqual((m.group(0).split('.')[0], int(m.group(1))), ('bsh', secs), how)
            self.assertEqual(o['sent'], [['abtrial1', p['ab'], 2]], 'nothing was measured and the stop goes all the same, with the wake lock\'s answer: ' + how)
            if want == 'gfx':   # the choice made meanwhile is applied once the pin is off (dprMode returned at it)
                self.assertEqual(o['top'], 2.0)

    def test_a_switch_that_throws_ends_its_trial(self):
        o = sim(self, r'''
AB_SWITCH.bad = { off() { TRAFFIC.on = false; throw new Error('off'); }, on() { TRAFFIC.on = true; } };
AB_SWITCH.worse = { hold() { throw new Error('hold'); } };
enter(); PERF.abtrial('bad,null'); run(60000);
out.bad = { p: PERF.abtrial(), traffic: TRAFFIC.on, pinned: DPR.pinned, failed: PERF.failed.slice(), notices: notices.map((n) => n[0]) };
PERF.abtrial('worse', true); run(30000);
out.worse = { why: PERF.abtrial().why, ab: PERF.abtrial().ab, pinned: DPR.pinned, last: log[log.length - 1][0] };
''')
        b = o['bad']
        self.assertEqual((b['p']['st'], b['p']['why'], b['traffic'], b['pinned'], b['failed']), (0, 'threw', True, False, []), 'its on() is still asked, and the queue ends')
        self.assertRegex(b['p']['ab'], '^' + STOP % 'e' + '$', 'the switch\'s own code threw: e')
        self.assertEqual(b['notices'], ['Measuring, hold still', 'Measurement stopped'])
        w = o['worse']
        self.assertEqual((w['why'], w['pinned'], w['last']), ('threw', False, 0))
        self.assertRegex(w['ab'], '^' + STOP % 'e' + '_' + STOP % 'e' + '$')
        self.assertEqual([e.split('.')[0] for e in w['ab'].split('_')], ['bad', 'worse'])

    def test_a_fault_of_its_own_never_costs_the_page_a_frame(self):
        # the line under the bar throws as a queue starts; then a window's array goes missing mid-trial
        o = sim(self, r'''
enter(); FAULT.notice = true; run(30000);
out.begin = { p: PERF.abtrial(), pinned: DPR.pinned, run: ABTRIAL.run, failed: PERF.failed.slice(), frames: log.length, trial: trialFrames().length, said: notices.map((n) => n[0]), sent: sent.map((s) => [s[0], s[1].ab, s[1].wk]) };
FAULT.notice = false; fire(winL, 'pointerdown'); PERF.abtrial('traffic', true);
let cut = 0; const n0 = log.length;
run(30000, () => { if (!cut && ABTRIAL.run && ABTRIAL.B && ABTRIAL.f === 10) { cut = 1; ABTRIAL.g = null; } });
out.mid = { p: PERF.abtrial(), pinned: DPR.pinned, run: ABTRIAL.run, traffic: !TRAFFIC.hold, failed: PERF.failed.slice(), after: log.length - n0, last: log[log.length - 1].slice(0, 7), away: DPR.away, said: notices.map((n) => n[0]), sent: sent.map((s) => s[0]) };
''', search='?abtrial=null')
        b = o['begin']
        self.assertEqual((b['p']['st'], b['p']['why'], b['pinned'], b['run'], b['failed'], b['trial']), (0, 'failed', False, False, ['abtrial'], 0))
        self.assertGreater(b['frames'], 200, 'the page drew on')
        # the review: a phone prints no PERF.failed, so the fault is a stop on the wire like any other (the trial that was
        # next, b, no second run) and the queue's beacon goes; the line that threw is asked once more and may throw again
        self.assertEqual((b['p']['ab'], b['said'], b['sent']), ('null.xb.0', [], [['abtrial1', 'null.xb.0', 2]]))
        m = o['mid']
        self.assertEqual((m['p']['st'], m['p']['why'], m['pinned'], m['run'], m['traffic'], m['failed']), (0, 'failed', False, False, True, ['abtrial', 'abtrial']), 'the switch and the pin back')
        self.assertGreater(m['after'], 150)
        self.assertEqual(m['last'], [0, '', 0, 0, 0.5, 1, 1])
        self.assertRegex(m['p']['ab'], r'^null\.xb\.0_' + STOP % 'b' + '$', 'the trial it broke in')
        self.assertEqual((b['p']['aborts'], m['p']['aborts']), (1, 2), 'each a stop in the probe\'s count')
        self.assertEqual(m['p']['ab'].split('_')[1].split('.')[0], 'traffic')
        self.assertEqual(m['said'], ['Measuring, hold still', 'Measurement stopped'], 'and the line no longer reads Measuring for ten minutes')
        self.assertEqual(m['sent'], ['abtrial1', 'abtrial2'])

    def test_the_screen_is_kept_awake_through_a_queue(self):
        # ... and the review: whether it was is on the wire (wk, beside ab), because the lock had only ever been seen granted
        # in headless Chrome: -1 never asked (nothing sent), 0 no wake lock here, 1 asked and not answered, 2 granted, 3 refused
        o = sim(self, r'''
const wk = () => ABTRIAL.wk, lastSent = () => { const s = sent[sent.length - 1]; return [s[0], s[1].ab.split('_').pop(), s[1].wk]; };
enter(); run(19000); out.armed = { ...WAKE, wk: wk() };
run(2000, () => { if (ABTRIAL.run && !out.running) out.running = { ...WAKE, wk: wk() }; });
run(40000); out.done = { ...WAKE, st: ABTRIAL.st, wk: wk(), sent: lastSent() };
// a long press holds it from the arming, through the wait
fire(labL, 'pointerdown', { clientX: 100, clientY: 50 }); run(1600); fire(labL, 'pointerup'); out.press = { ...WAKE, st: ABTRIAL.st, wk: wk() };
run(6000); fire(winL, 'pointerdown'); out.touched = { ...WAKE, st: ABTRIAL.st, wk: wk() };
// one granted after the queue has ended is let go at once, and the wire keeps what was true while the queue ran: no answer
WAKE.grant = 'later'; PERF.abtrial('null', true); run(200); out.pending = wk(); fire(winL, 'keydown'); WAKE.later(); out.late = { ...WAKE, later: null, st: ABTRIAL.st, wake: ABTRIAL.wake, wk: wk(), sent: lastSent() };
// an answer that comes for an ask whose queue has ended, while the next queue's own ask is still out, holds nothing and writes nothing
PERF.abtrial('null', true); run(200); const first = WAKE.later; fire(winL, 'keydown');
PERF.abtrial('null', true); run(200); const second = WAKE.later; first(); out.stale = { held: WAKE.held, wk: wk(), run: ABTRIAL.run };
second(); out.own = { held: WAKE.held, wk: wk() }; fire(winL, 'keydown'); out.ownEnd = { held: WAKE.held, wk: wk() };
// a refusal changes nothing but the report
WAKE.grant = false; PERF.abtrial('null', true); run(40000); out.refused = { held: WAKE.held, trials: PERF.abtrial().trials, wake: ABTRIAL.wake, wk: wk(), sent: lastSent() };
// nor does a browser with no wake lock at all
delete navigator.wakeLock; const asked = WAKE.asked; PERF.abtrial('null', true); run(40000); out.none = { asked: WAKE.asked - asked, trials: PERF.abtrial().trials, wk: wk(), sent: lastSent() };
out.sends = sent.length;
''', search='?abtrial=null')
        self.assertEqual((o['armed']['asked'], o['armed']['held'], o['armed']['wk']), (0, 0, -1), 'a queue from the address asks as it starts, not as it arms')
        self.assertEqual((o['running']['asked'], o['running']['held'], o['running']['kind'], o['running']['wk']), (1, 1, 'screen', 2))
        self.assertEqual((o['done']['held'], o['done']['released'], o['done']['st'], o['done']['wk']), (0, 1, 0, 2), 'let go as the queue ends, and granted is what the wire keeps')
        self.assertEqual((o['done']['sent'][0], o['done']['sent'][2]), ('abtrial1', 2))
        self.assertEqual((o['press']['asked'], o['press']['held'], o['press']['st'], o['press']['wk']), (2, 1, 1, 2), 'a long press holds it from its arming')
        self.assertEqual((o['touched']['held'], o['touched']['released'], o['touched']['st']), (0, 2, 0))
        self.assertEqual(o['pending'], 1, 'asked, no answer yet')
        self.assertEqual((o['late']['held'], o['late']['st'], o['late']['wake'], o['late']['wk']), (0, 0, None, 1), 'granted after the end: let go at once, and no answer is what the queue had')
        self.assertRegex(o['late']['sent'][1], '^' + STOP % 't' + '$')
        self.assertEqual(o['late']['sent'][2], 1)
        self.assertEqual(o['stale'], {'held': 0, 'wk': 1, 'run': True}, 'the first queue\'s late answer is let go and leaves the second queue\'s ask as it stands')
        self.assertEqual((o['own'], o['ownEnd']), ({'held': 1, 'wk': 2}, {'held': 0, 'wk': 2}), 'the second queue\'s own answer is the one it holds')
        self.assertEqual({k: o['refused'][k] for k in ('held', 'trials', 'wake', 'wk')}, {'held': 0, 'trials': 2, 'wake': None, 'wk': 3}, 'refused: the queue runs all the same, and says so')
        self.assertRegex(o['refused']['sent'][1], '^' + FIELD + '$')
        self.assertEqual(o['refused']['sent'][2], 3)
        self.assertEqual({k: o['none'][k] for k in ('asked', 'trials', 'wk')}, {'asked': 0, 'trials': 3, 'wk': 0}, 'no wake lock in this browser: nothing asked, and 0 on the wire')
        self.assertEqual(o['none']['sent'][2], 0)
        self.assertEqual(o['sends'], 7, 'every one of those queues sent its beacon, stopped or whole')

    def test_a_pin_from_the_address_stays(self):
        o = sim(self, r'''
enter(); run(21000);
let fired = 0;
run(30000, () => { if (!fired && ABTRIAL.run && ABTRIAL.f === 10) { fired = 1; out.mid = DPR.pinned; fire(winL, 'pointerdown'); } });
out.after = DPR.pinned; out.why = PERF.abtrial().why;
''', search='?abtrial=null&dpr=1.5', dprpin=True)
        self.assertEqual((o['mid'], o['after'], o['why']), (True, True, 'touch'))

    def test_a_ladder_trial_left_open_is_abandoned_first(self):
        o = sim(self, r'''
enter(); run(19000);
dprGap(T); const k = DPR.k; DPR.trial = { dn: true, from: k, to: k + 1, a: [40, 40, 40], na: 3, b: [], settle: 1, back: false }; dprGo(k + 1);   // a step down under trial as the phone is put down
out.before = { cur: DPR.cur, trial: !!DPR.trial };
run(30000, () => { if (ABTRIAL.run && !out.at) out.at = { cur: DPR.cur, trial: !!DPR.trial, pinned: DPR.pinned }; });
out.n = trialFrames().length;
''', search='?abtrial=null')
        self.assertEqual(o['before'], {'cur': 1.0, 'trial': True})
        self.assertEqual(o['at'], {'cur': 1.25, 'trial': False, 'pinned': True}, 'back on the rung before, and only then pinned')
        self.assertGreater(o['n'], 0)

    def test_a_switch_with_nothing_to_switch_is_skipped(self):
        o = sim(self, r'''
enter(); NEAR.people = false; SHADE.v = 0;   // from the air, at night: no walker is drawn and the shade is 0
run(120000);
out.p = PERF.abtrial(); out.names = [...new Set(trialFrames().map((e) => e[1]))]; out.n = trialFrames().length; out.sent = sent.length; out.notices = notices.map((n) => n[0]);
''', search='?abtrial=people,bsh,null,people')
        self.assertRegex(o['p']['ab'], r'^people\.v_bsh\.v_' + FIELD + r'_people\.v$')
        self.assertEqual((o['names'], o['n'], o['p']['trials'], o['sent']), (['null'], WINDOW * WINDOWS, 1, 1))
        # a queue with nothing to measure says so and changes nothing
        o = sim(self, r'''
enter(); NEAR.people = false; run(40000);
out.p = PERF.abtrial(); out.n = trialFrames().length; out.sent = sent.length; out.pinned = DPR.pinned; out.notices = notices.map((n) => n[0]);
''', search='?abtrial=people')
        self.assertEqual((o['p']['ab'], o['p']['st'], o['n'], o['sent'], o['pinned']), ('people.v', 0, 0, 0, False))
        self.assertEqual(o['notices'], ['Measuring, hold still', 'Measured, thank you'])

    def test_a_move_switch_rocks_the_eye(self):
        o = sim(self, r'''
enter(); run(19000); const img0 = PIN_OCC.images;
run(60000);
const tf = trialFrames();
out.rock = [...new Set(tf.map((e) => e[9]))].sort(); out.every = []; out.images = [];
for (let w = 0; w < 11; w++) { const f = tf.filter((e) => e[2] === w); out.every.push([...new Set(f.map((e) => e[7]))].join()); out.images.push(f.filter((e) => e[8]).length); }
out.ab = PERF.abtrial().ab; out.still = img0; out.after = { every: PIN_OCC.moveEvery, eye: [camera.position.x, camera.position.y, camera.position.z], rock: log[log.length - 1][9], img: log.slice(-20).filter((e) => e[8]).length };
''', search='?abtrial=pinmove')
        self.assertEqual(o['still'], 1, 'a still eye draws no pin image: one as the eye was first seen')
        self.assertEqual(o['rock'], [0, 0.03], '3 cm along the line of sight on every other frame')
        self.assertEqual(o['every'], ['1', '1', '1', '2', '1', '2', '1', '2', '1', '2', '1'], 'every frame against every 2nd')
        for w, n in enumerate(o['images']):
            self.assertIn(n, (WINDOW // 2,) if w in (3, 5, 7, 9) else (WINDOW, WINDOW - 1) if w == 0 else (WINDOW,), w)
        a, b = [int(v) / 10 for v in o['ab'].split('.')[1:3]]
        # half of the image's 6 ms is 3.0. The mean without the slowest fifth drops 8 of a B window's 20 dear frames, so it
        # reads 3.75: a cost that falls on every other frame reads up to a quarter over (the block's comment says so)
        self.assertAlmostEqual(a - b, 3.75, delta=0.1)
        self.assertEqual(o['after']['every'], 1)
        # whatever the cadence stood at is what comes back, and B is the other one: a page opened with ?pinmove=2 tries 1
        o2 = sim(self, r'''
PIN_OCC.moveEvery = 2; enter(); run(80000);
const tf = trialFrames(); out.every = []; for (let w = 0; w < 11; w++) out.every.push([...new Set(tf.filter((e) => e[2] === w).map((e) => e[7]))].join());
out.after = PIN_OCC.moveEvery;
''', search='?abtrial=pinmove')
        self.assertEqual(o2['every'], ['2', '2', '2', '1', '2', '1', '2', '1', '2', '1', '2'])
        self.assertEqual(o2['after'], 2)
        self.assertEqual(o['after']['eye'], [-1500, 350, -700])
        self.assertEqual(o['after']['rock'], 0, 'the eye is the page\'s again')
        self.assertLessEqual(o['after']['img'], 1, 'one image at most as it settles, then none')

    def test_the_anisotropy_is_switched_through_its_own_live_call(self):
        # the merge: A is the page as it booted and B the other set of sampler levels; every window ends on the boot's own,
        # and a page booted with ?aniso=old is put back to old, never to the round's levels
        o = sim(self, r'''
enter(); run(60000);
out.arms = ANISO_ARMS.slice(); out.ab = PERF.abtrial().ab;
''', search='?abtrial=aniso')
        self.assertEqual(o['arms'], ['old', 'new'] * 4, 'four B windows of the nine, each put back')
        self.assertRegex(o['ab'], '^aniso' + FIELD[len('[a-z0-9]+'):] + '$')
        o = sim(self, r'''
ANISO_BOOT = 'old'; enter(); run(60000);
out.arms = ANISO_ARMS.slice();
''', search='?abtrial=aniso')
        self.assertEqual(o['arms'], ['new', 'old'] * 4)
        # no anisotropy to set, nothing to switch; and the pools' own trial is a night's (the lamps on) on a plain boot
        o = sim(self, r'''
ANISO.cap = 1; enter(); run(60000);
out.ab = PERF.abtrial().ab; out.arms = ANISO_ARMS.slice();
''', search='?abtrial=aniso,anisopools')
        self.assertEqual((o['ab'], o['arms']), ('aniso.v_anisopools.v', []))
        o = sim(self, r'''
lampMapU.uLampOn.value = 1; enter(); run(60000);
out.arms = ANISO_ARMS.slice();
''', search='?abtrial=anisopools')
        self.assertEqual(o['arms'], ['pools', 'new'] * 4)

    def test_the_long_press(self):
        o = sim(self, r'''
enter(); run(25000);
const press = (ms, move) => { fire(winL, 'pointerdown'); fire(labL, 'pointerdown', { clientX: 100, clientY: 50 }); if (move) fire(labL, 'pointermove', { clientX: 100 + move, clientY: 50 }); run(ms); fire(labL, 'pointerup'); };
press(1000); out.short = ABTRIAL.st;
press(1700, 12); out.slid = ABTRIAL.st;
fire(labL, 'pointerdown', { clientX: 100, clientY: 50 }); run(400); fire(labL, 'pointerleave'); run(2000); out.left = ABTRIAL.st;
out.panelBefore = panelOpen;
press(1700, 4); out.held = { st: ABTRIAL.st, by: ABTRIAL.by, queue: ABTRIAL.queue.slice(), notices: notices.map((n) => n[0]), panel: panelOpen };
run(2600); out.quiet = ABTRIAL.run; run(500); out.running = ABTRIAL.run;
run(200000);
out.p = PERF.abtrial(); out.notices = notices.map((n) => n[0]); out.sent = sent.length;
''')
        self.assertEqual((o['short'], o['slid'], o['left']), (0, 0, 0), 'a second, a slide of 12 px and a finger that left arm nothing')
        self.assertTrue(o['panelBefore'], 'a press that arms nothing leaves the panel alone')
        self.assertEqual(o['held'], {'st': 1, 'by': 'press', 'queue': ['null', 'aniso', 'pinmove', 'bsh', 'people', 'traffic'], 'notices': ['Measuring, hold still'], 'panel': False},
                         'armed, the panel let go (it would cover the line) and the line said')
        self.assertEqual((o['quiet'], o['running']), (False, True), 'three quiet seconds after it armed')
        self.assertEqual(o['p']['trials'], 6)
        self.assertRegex(o['p']['ab'], '^' + '_'.join([FIELD] * 6) + '$')
        self.assertEqual([e.split('.')[0] for e in o['p']['ab'].split('_')], ['null', 'aniso', 'pinmove', 'bsh', 'people', 'traffic'])
        self.assertEqual(o['notices'], ['Measuring, hold still', 'Measured, thank you'])
        self.assertEqual(o['sent'], 1)

    def test_a_press_that_never_finds_a_still_eye_gives_up(self):
        o = sim(self, r'''
enter(); run(25000);
fire(labL, 'pointerdown', { clientX: 100, clientY: 50 }); run(1600); fire(labL, 'pointerup'); out.armed = ABTRIAL.st;
run(95000, () => { EYE.x += 0.5; });
out.p = PERF.abtrial(); out.notices = notices.map((n) => n[0]); out.frames = trialFrames().length; out.pinned = DPR.pinned;
out.sent = sent.map((s) => [s[0], s[1].ab, s[1].wk]); out.held = WAKE.held;
''')
        self.assertEqual(o['armed'], 1)
        self.assertEqual((o['p']['st'], o['p']['why'], o['frames'], o['pinned']), (0, 'waited', 0, False))
        self.assertEqual(o['notices'], ['Measuring, hold still', 'Measurement stopped'])
        # the review: on a phone that was 'Measurement stopped' and nothing more. The trial that was next is noted w with
        # the seconds the queue stood armed, and its beacon goes though no frame of it was drawn
        self.assertEqual((o['p']['ab'], o['p']['aborts']), ('null.xw.90', 1))
        self.assertEqual((o['sent'], o['held']), ([['abtrial1', 'null.xw.90', 2]], 0))

    def test_abtrial_0_takes_the_ways_in_away(self):
        o = sim(self, r'''
enter(); run(25000);
out.listeners = { win: Object.keys(winL).filter((k) => k === 'resize').length, label: Object.keys(labL).length, style: Object.keys(labStyle).length };
out.armed = PERF.abtrial('bsh,null', true); run(10000);
out.frames = trialFrames().length; out.st = ABTRIAL.st;
''', search='?abtrial=0')
        self.assertEqual(o['listeners'], {'win': 0, 'label': 0, 'style': 0}, 'no long press, no listener, the word as it was')
        self.assertEqual((o['armed']['on'], o['armed']['st'], o['frames'], o['st']), (False, 0, 0, 0))

    def test_the_address_and_the_probe(self):
        o = sim(self, r'''
out.armed = { st: ABTRIAL.st, by: ABTRIAL.by, queue: ABTRIAL.queue.slice() };
enter(); run(200000);
out.names = PERF.abtrial().ab.split('_').map((e) => e.split('.')[0]);
// the probe arms, and with true it does not wait for the 3 quiet seconds
fire(winL, 'pointerdown'); const t0 = T;
PERF.abtrial('bsh,nothing', true); out.forced = { st: ABTRIAL.st, queue: ABTRIAL.queue.slice() };
run(100); out.at = ABTRIAL.run;
out.none = PERF.abtrial('nothing,either').st;
''', search='?dev=1&abtrial=bsh,nope,null&wx=clear')
        self.assertEqual(o['armed'], {'st': 1, 'by': 'url', 'queue': ['bsh', 'null']}, 'a name that is no switch is left out')
        self.assertEqual(o['names'], ['bsh', 'null'])
        self.assertEqual(o['forced'], {'st': 1, 'queue': ['bsh']})
        self.assertTrue(o['at'])
        self.assertEqual(o['none'], 2, 'no switch named: the running queue is left alone')

    def test_no_gl_call_and_no_flag_read_twice(self):
        code = '\n'.join(ln.split('   //')[0] for ln in AB.split('\n') if not ln.lstrip().startswith('//'))
        for bad in ('getContext', 'gl.', 'readPixels', 'fenceSync', 'getError', 'finish(', 'renderer.', 'onBeforeCompile', 'customProgramCacheKey', 'ShaderMaterial', 'needsUpdate'):
            self.assertNotIn(bad, code, 'the trial makes no GL call, compiles nothing and uploads nothing')
        self.assertEqual(SRC.count('[?&]abtrial=('), 1, 'the flag is read in one place, once')
        self.assertEqual(code.count('location.search'), 1)
        self.assertNotIn('localStorage.setItem', code)
        self.assertNotIn('keepSet', code, 'nothing of it is saved')
        said = sorted(set(re.findall(r"'(Meas[^']+)'", code)))
        self.assertEqual(said, ['Measured, thank you', 'Measurement stopped', 'Measuring, hold still'], 'the three lines #notice says')
        self.assertEqual(code.count('notice('), 5)   # the two starts, the two ends, and the fault's (guarded)
        self.assertIn("    try { notice('Measurement stopped', 5000); } catch (e) {", code, 'the fault\'s line can never cost the page a frame')
        self.assertEqual(code.count('closePanels()'), 2)
        for text in said:
            for bad in BAD:
                self.assertNotIn(bad, text)


class Wiring(unittest.TestCase):
    def test_the_frame(self):
        f = FRAME
        order = ['    let paceActive = true;', '    const ab = !once && ABTRIAL.st > 0 && abStep(now);', '    if (!once && PACE.on && DPR.live && !ab) {', '    last = now;', '    measFrame(rawMs, once);',
                 '    const paceJudge = !ab && (!PACE.on || (paceActive && PACE.prevActive));', '    if (!once && rawMs < 500 && paceJudge) { PERF.ring',
                 '    else if (!once && !DPR.pinned && DPR.live && paceJudge) {', '    applyLighting();', '    vegUpdate(now);', '    updateLabels();\n    if (ab) abHold();', '    updateHash(now);\n    const tj4 = performance.now();\n    pinOccUpdate(dt);',
                 '    if (POST.on) renderPost(scene, camera); else renderer.render(scene, camera);', '    if (ab) abFrame(rawMs, tPre - tFrame, performance.now() - tPre);', '    else if (!once && DPR.live) {', '      measJs(tFrame, tj1, tj2, tj3, tj4, tPre);']
        at = [f.index(x) for x in order]
        self.assertEqual(at, sorted(at), 'the hold after every step that writes a uniform and before the pins\' image and the draw; the frame\'s figures to the trial in place of the medians')
        self.assertEqual(f.count('abStep('), 1)
        self.assertEqual(f.count('abHold('), 1)
        self.assertEqual(f.count('abFrame('), 1)
        # the page's own rule for time away is what keeps the stall counters and the landing gaps clean (abStep sets MEAS.away
        # before measFrame runs): measFrame returns on it before it counts anything
        m = cut(SRC, '  function measFrame(rawMs, once) {', '\n  }\n')
        gate = '    if (document.hidden || M.away) { M.away = document.hidden; S.prg = prg; M.landed = false; return; }'
        self.assertIn(gate, m)
        self.assertLess(m.index(gate), m.index('if (rawMs >= 250)'))
        self.assertIn('    if (A.st === 2) { MEAS.away = true; return true; }', AB)
        # and the controller's own rule is what forgets the stretch as a queue ends
        self.assertIn('DPR.pinned = A.keep.pinned; DPR.away = true; MEAS.away = true; PACE.lastDraw = performance.now();', AB)
        self.assertIn('if (!once && !DPR.pinned && DPR.live && (document.hidden || DPR.away || rawMs >= DPR_AWAY)) { if (!document.hidden) DPR.away = false; dprGap(now); }', f)

    def test_the_block_stands_after_the_pace_and_before_nothing_it_needs_at_boot(self):
        s = SRC
        self.assertLess(s.index('  function paceBeacon() {'), s.index(AB_START))
        self.assertLess(s.index('  const ABTRIAL = { run: false };'), s.index('  const bootMark = (step, ctx) => {'), 'declared before the crumb\'s writer, which reads it')
        self.assertLess(s.index('  const bootMark = (step, ctx) => {'), s.index("  bootMark('start');"))
        self.assertEqual(s.count('const ABTRIAL = '), 1)
        self.assertIn('  Object.assign(ABTRIAL, { st: 0,', AB)
        self.assertIn('  PERF.abtrial = abProbe;', AB, 'the probe hangs on PERF (__dbg.PERF.abtrial), not in the __dbg literal')
        # the traffic's hold is the layer's own branch of trafficStep, the layer's flag left alone (the address, the share
        # card and the saved layers read TRAFFIC.on)
        self.assertIn('    if(!TRAFFIC.on||TRAFFIC.hold){for(const f of trafficFleet){', s)
        self.assertIn('off() { TRAFFIC.hold = true; }, on() { TRAFFIC.hold = false; trafficNextRecon = 0; }', AB)
        self.assertNotIn('TRAFFIC.on =', AB)

    def test_a_copied_link_never_carries_it(self):
        q = cut(SRC, '  const shareQuery = () => {', '\n  };\n')
        self.assertIn("location.search.replace(/[?&](?:abtrial|credit|landing)=[^&#]*/g, '').replace(/[?&](?:cold|coldms|probe)=[^&#]*/g, '')", q)   # one strip with the credit chip's hatch (the merge) and Round 279's landing flag
        strip = lambda x: re.sub(r'^&', '?', re.sub(r'[?&](?:abtrial|credit|landing)=[^&#]*', '', x))
        self.assertEqual([strip(x) for x in ('?abtrial=bsh', '?abtrial=bsh,null&dev=1', '?dev=1&abtrial=0', '?wx=snow&abtrial=null&dev=1', '?dev=1', '?crabtrial=1')],
                         ['', '?dev=1', '?dev=1', '?wx=snow&dev=1', '?dev=1', '?crabtrial=1'])

    def test_the_label_is_the_templates_own(self):
        self.assertIn('<span class="gfxlabel" id="gfxLabel">Graphics</span>', (ROOT / 'template.html').read_text(), 'the label itself is as it was')
        self.assertIn("const lab = document.getElementById('gfxLabel');", AB)
        self.assertIn("for (const k of ['-webkit-user-select', 'user-select', '-webkit-touch-callout']) lab.style.setProperty(k, 'none');", AB)


class Crumb(unittest.TestCase):
    """A death in a trial never counts toward the crash tiers: the boot block under tests/test_recovery.py's harness."""

    def loads(self, body):
        return run_node(self, boot_script(SRC, body))

    def test_the_mark(self):
        o = self.loads(r'''
reset(); let S = load();
S.bootMark('running', 's40,r1.60'); out.plain = saved().boot;
S.ABTRIAL.run = true; S.bootMark('running', 's45,r1.60'); out.marked = saved().boot.ctx; S.bootMark('ctxlost'); out.lost = saved().boot.ctx;
S.ABTRIAL.run = false; S.bootMark('running', 's50,r1.60'); out.after = saved().boot.ctx;
out.flag = S.bootTrial;
''')
        self.assertEqual(set(o['plain']), {'step', 't', 'fails', 'lite', 'tier', 'ctx'}, 'a crumb outside a trial is what it was')
        self.assertEqual(o['plain']['ctx'], 's40,r1.60')
        self.assertEqual((o['marked'], o['lost'], o['after']), ('s45,r1.60,ab1', ',ab1', 's50,r1.60'))
        self.assertFalse(o['flag'])

    def test_a_death_in_a_trial_is_no_death(self):
        o = self.loads(r'''
const CTX = 's95,r1.60,t-,n0,c-1,v33,d1.0,m45,ga,i1,gb770';
// the full city killed while a trial ran: nothing is counted, nothing is saved, no gate
reset(); crumb('running', 30, { ctx: CTX + ',ab1' }); let S = load(); out.trial = pick(S); out.trialFlag = S.bootTrial; out.trialSaved = saved();
// the same death without a trial: a tier lighter until a clean session, behind the gate (Round 168's rule, as it was)
reset(); crumb('running', 30, { ctx: CTX }); S = load(); out.plain = pick(S); out.plainSaved = saved();
// a context lost during a trial: its crumb is marked too
reset(); crumb('ctxlost', 30, { ctx: ',ab1' }); out.lost = pick(load());
// a second death in a trial within the fortnight is not the sticky second death either, and leaves the run log alone
reset(); LS.setItem('philly3d.tierrun', JSON.stringify({ 0: Date.now() - 86400000 })); crumb('running', 30, { ctx: CTX + ',ab1' }); out.again = pick(load()); out.againSaved = saved();
// on a lighter city: the tier it had is kept, not raised
reset(); LS.setItem('philly3d.tiersoft', JSON.stringify({ tier: 1, t: Date.now() })); crumb('running', 30, { lite: true, tier: 1, ctx: CTX + ',ab1' }); out.soft = pick(load());
// the whole way: a load, a trial under way, the context lost in front, the reload
reset(); S = load({ perf: { ready: 12000 } }); S.ABTRIAL.run = true; S.bootMark('running', CTX); S.lose(); S.unload(); out.wholeCrumb = saved().boot; out.whole = pick(load()); out.wholeSaved = saved();
// a mark anywhere but the end is a context that only looks like one
reset(); crumb('running', 30, { ctx: 'ab1,' + CTX }); out.notEnd = load().bootTrial;
''')
        t = o['trial']
        self.assertTrue(o['trialFlag'])
        self.assertEqual((t['died'], t['stick'], t['fails'], t['tier'], t['gate'], t['why']), (False, False, 0, 0, False, ''))
        s = o['trialSaved']
        self.assertEqual((s['tier'], s['lite'], s['soft'], s['run']), (None, None, None, None), 'no tier, no fortnight flag, no soft tier, no run log')
        p = o['plain']
        self.assertEqual((p['died'], p['tier'], p['gate'], p['why']), (True, 1, True, 'cr'))
        self.assertEqual(o['plainSaved']['soft']['tier'], 1)
        self.assertEqual((o['lost']['died'], o['lost']['tier'], o['lost']['gate']), (False, 0, False))
        self.assertEqual((o['again']['died'], o['again']['stick'], o['again']['tier']), (False, False, 0))
        self.assertEqual(list(o['againSaved']['run']), ['0'])
        self.assertIsNone(o['againSaved']['tier'])
        self.assertEqual((o['soft']['died'], o['soft']['tier'], o['soft']['why']), (False, 1, 'r'))
        self.assertEqual((o['wholeCrumb']['step'], o['wholeCrumb']['ctx']), ('ctxlost', ',ab1'))
        w = o['whole']
        # the loss itself still reloads this tab lighter (sessionStorage, this tab only: the page's own guard); nothing is saved
        self.assertEqual((w['died'], w['gate'], w['fails'], w['why']), (False, False, 0, 'x'))
        self.assertEqual((o['wholeSaved']['tier'], o['wholeSaved']['lite'], o['wholeSaved']['soft'], o['wholeSaved']['run']), (None, None, None, None))
        self.assertFalse(o['notEnd'])

    def test_the_deaths_before_it_carry(self):
        # the review: 'no death' also meant 'forget the earlier deaths'. A phone with one death behind it that is killed in
        # a trial keeps that one (as a crumb left at the gate keeps its count), so the next real death is the second in a row
        o = self.loads(r'''
const CTX = 's95,r1.60,t-,n0,c-1,v33,d1.0,m45,ga,i1,gb770';
reset(); crumb('running', 30, { ctx: CTX + ',ab1', fails: 1 }); let S = load(); out.kept = pick(S);
// its own crumbs carry the count, so the next death while running is the second in a row: tier 2
S.bootMark('running', CTX); out.crumbFails = saved().boot.fails; out.next = pick(load());
// the same two sessions with no death before them: the death after the trial is a first death
reset(); crumb('running', 30, { ctx: CTX + ',ab1' }); S = load(); S.bootMark('running', CTX); out.first = pick(load());
// a marked crumb past the three minutes a running crumb is fresh for carries nothing, as a death's own crumb would not
reset(); crumb('running', 600, { ctx: CTX + ',ab1', fails: 1 }); out.stale = pick(load());
// and a real death is counted as it always was
reset(); crumb('running', 30, { ctx: CTX, fails: 1 }); out.real = pick(load());
''')
        k = o['kept']
        self.assertEqual((k['died'], k['fails'], k['tier'], k['gate'], k['why']), (False, 1, 0, False, ''), 'no death, no tier, no gate: only the count is kept')
        self.assertEqual(o['crumbFails'], 1)
        self.assertEqual((o['next']['died'], o['next']['fails'], o['next']['tier']), (True, 2, 2))
        self.assertEqual((o['first']['died'], o['first']['fails'], o['first']['tier']), (True, 1, 1))
        self.assertEqual((o['stale']['died'], o['stale']['fails']), (False, 0))
        self.assertEqual((o['real']['died'], o['real']['fails']), (True, 2))

    def test_the_rule_reads(self):
        s = SRC
        self.assertIn("const bootTrial = !!(bootPrev && typeof bootPrev.ctx === 'string' && /,ab1$/.test(bootPrev.ctx));", s)
        self.assertIn('const bootFails = bootDied ? (bootPrev.fails || 0) + 1 : bootAtGate || (bootTrial && bootAge < (bootShort ? 3 * 60000 : 30 * 60000)) ? bootPrev.fails || 0 : 0;', s)
        self.assertIn('const bootDied = !!(bootPrev && bootPrev.step && !bootAtGate && !bootTrial && bootAge < (bootShort ? 3 * 60000 : 30 * 60000));', s)
        self.assertIn("if (bootHeld) return; if (ABTRIAL.run) ctx = (ctx || '') + ',ab1'; try {", s)
        # the next load's beacons carry the crumb's context as pc, 80 characters of it: the mark must fit behind bootCtx's longest
        longest = 's99999,r2.00,td,n999,c9999,v33,d1.0,m999,ga,i1,gb9999,ab1'
        self.assertLessEqual(len(longest), 80)
        self.assertEqual(re.sub(r'[^\w.,:-]', '', longest), longest, 'and survives pc\'s characters')


class Beacon(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location('beacons_py', BEACONS_PY)
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)

    def test_the_field(self):
        facts = cut(SRC, '  function measFacts(st) {', '\n  }\n')
        line = "      { const ab = f(() => abField()); if (ab) { o.ab = ab; const wk = f(() => abWk()); if (wk !== '') o.wk = wk; } }"
        self.assertIn(line, facts)
        self.assertTrue(FACTS.startswith(line), 'the line the machine above ran its beacons through')
        run = facts[facts.index("    if (st === 'perf' || st === 'settled' || st === 'late') {"):]
        self.assertIn(line, run, 'on the perf, settled and late beacons')
        self.assertIn("const abField = () => ABTRIAL.done.join('_');", AB)
        self.assertIn("abNote([o.name, t(o.a), t(o.b), t(o.nul), t(o.spread), t(o.jpA), t(o.jpB), t(o.jrA), t(o.jrB)].join('.'));", AB, 'switch.A.B.null.spread, then the JavaScript per arm')
        self.assertIn('t = (v) => Math.round(v * 10)', AB, 'tenths of a millisecond')
        self.assertIn('ab', self.m.RUN2)
        self.assertIn('wk', self.m.RUN2)
        self.assertIn("const abWk = () => (ABTRIAL.wk < 0 ? '' : ABTRIAL.wk);", AB, 'nothing until a queue has asked, then one digit')
        # at its longest (twelve trials, every number wide) the field is a few hundred characters of a run beacon and
        # nothing a query escapes
        worst = '_'.join(['pinmove.' + '.'.join(['-9999'] * 8)] * 12)
        self.assertLess(len(worst), 700)
        self.assertRegex(worst, r'^[A-Za-z0-9._-]*$')
        self.assertIn('const AB_ROCK = 0.03, AB_KEEP = 12, AB_SENDS = 8;', AB)

    def test_every_stop_has_its_letter(self):
        # a trial that did not finish: name.x, the reason's letter, the queue's whole seconds. Every reason the machine
        # ends a queue for has a letter of its own, and the reader's table is the page's turned round
        self.assertIn("    abNote(name + '.x' + (AB_WHY[why] || '') + '.' + Math.round((performance.now() - (A.st === 2 ? A.runT : A.armT)) / 1000));", AB)
        code = '\n'.join(ln.split('   //')[0] for ln in AB.split('\n') if not ln.lstrip().startswith('//'))
        js = dict(re.findall(r"(\w+): '(\w)'", re.search(r'const AB_WHY = \{([^}]*)\};', code).group(1)))
        self.assertEqual(js, {'touch': 't', 'hidden': 'h', 'moved': 'm', 'gap': 'g', 'resize': 'r', 'gfx': 'f', 'threw': 'e', 'dbg': 'd', 'waited': 'w', 'failed': 'b'})
        self.assertEqual(len(set(js.values())), len(js), 'no two reasons share a letter')
        self.assertNotIn('v', js.values(), 'v is a switch with nothing to switch')
        self.assertEqual(set(re.findall(r"abEnd\('(\w+)'\)", code)) | set(re.findall(r"abStop\(\w+, '(\w+)'\)", code)), set(js), 'every reason the machine names, and none it does not')
        self.assertEqual(self.m.AB_WHY, {v: k for k, v in js.items()})
        self.assertEqual(code.count('abStop('), 4, 'its own line, a stopped trial, a wait given up, the machine\'s own fault')
        self.assertEqual(code.count("abNote(A.name + '.x')"), 0)
        # a stopped queue has news for its beacon whether or not it measured anything, and the three ends all send
        self.assertIn('    A.fresh++; A.aborts++;', cut(AB, '  function abStop(name, why) {', '\n  }\n'))
        self.assertEqual(code.count('abSend();'), 3)
        # at its longest a stop is a name, three characters and a session's seconds
        self.assertRegex('pinmove.xh.86400', '^' + STOP % 'h' + '$')

    def test_the_reader_decodes_it(self):
        d = self.m.decode('ab', 'null.412.413.-3.6.151.150.203.204_bsh.431.412.2.5.150.150.221.203_people.v_traffic.x')
        self.assertEqual(d[0], {'switch': 'null', 'a_ms': 41.2, 'b_ms': 41.3, 'null_ms': -0.3, 'spread_ms': 0.6, 'jp_a_ms': 15.1, 'jp_b_ms': 15.0, 'jr_a_ms': 20.3, 'jr_b_ms': 20.4, 'a_minus_b_ms': -0.1})
        self.assertEqual((d[1]['switch'], d[1]['a_minus_b_ms'], d[1]['null_ms'], d[1]['spread_ms']), ('bsh', 1.9, 0.2, 0.5))
        self.assertEqual(d[2:], [{'switch': 'people', 'state': 'nothing-to-switch'}, {'switch': 'traffic', 'state': 'stopped'}])
        self.assertEqual(self.m.decode('ab', ''), '')
        self.assertNotIn('flat', d[0])
        # every window alike to a tenth (headless Chrome's own animation frames on this Mac): the display paced both arms
        flat = self.m.decode('ab', 'traffic.167.167.0.0.5.2.26.25')[0]
        self.assertEqual((flat['flat'], flat['a_minus_b_ms'], flat['jp_a_ms'] - flat['jp_b_ms']), (True, 0.0, 0.3))
        # the spec's five parts alone still read (a line from a build that sends no JavaScript split)
        self.assertEqual(self.m.decode('ab', 'bsh.431.412.2.5'), [{'switch': 'bsh', 'a_ms': 43.1, 'b_ms': 41.2, 'null_ms': 0.2, 'spread_ms': 0.5, 'a_minus_b_ms': 1.9}])

    def test_the_reader_says_why_a_trial_stopped(self):
        # the review: one case a letter. The page's own word for the reason and the seconds the queue had run
        for letter, word in (('t', 'touch'), ('h', 'hidden'), ('m', 'moved'), ('g', 'gap'), ('r', 'resize'), ('f', 'gfx'), ('e', 'threw'), ('d', 'dbg'), ('w', 'waited'), ('b', 'failed')):
            self.assertEqual(self.m.decode('ab', 'null.x%s.27' % letter), [{'switch': 'null', 'state': 'stopped', 'why': word, 'after_s': 27}], letter)
        self.assertEqual(len(self.m.AB_WHY), 10)
        # a phone whose queue the Auto-Lock hid inside its second trial, as the first run may well read
        d = self.m.decode('ab', 'null.412.413.-3.6.151.150.203.204_pinmove.xh.27')
        self.assertEqual((d[0]['switch'], d[0]['a_ms']), ('null', 41.2))
        self.assertEqual(d[1], {'switch': 'pinmove', 'state': 'stopped', 'why': 'hidden', 'after_s': 27})
        # a bare x (a reason the page gave no letter), a letter with no seconds, and a letter this reader does not know
        self.assertEqual(self.m.decode('ab', 'traffic.x_bsh.xh_null.xq.3'), [{'switch': 'traffic', 'state': 'stopped'}, {'switch': 'bsh', 'state': 'stopped', 'why': 'hidden'}, {'switch': 'null', 'state': 'stopped', 'why': 'q', 'after_s': 3}])
        self.assertEqual(self.m.decode('ab', 'people.v'), [{'switch': 'people', 'state': 'nothing-to-switch'}])
        # wk, the wake lock's answer
        self.assertEqual([self.m.decode('wk', v) for v in ('0', '1', '2', '3')], ['no-wake-lock-here', 'asked-no-answer', 'granted', 'refused'])
        self.assertEqual((self.m.decode('wk', ''), self.m.decode('wk', '9')), ('', '9'))

    def test_a_log_prints_it(self):
        import io
        import sys
        import tempfile
        import urllib.parse
        from contextlib import redirect_stdout
        ua = 'Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 Philly3DApp'
        line = lambda **q: '9.9.9.9 - - [02/Dec/2026:16:00:00 +0000] "POST /b?%s HTTP/2.0" 204 0 "-" "%s"\n' % (urllib.parse.urlencode(q), ua)
        log = ''.join([
            line(st='step:Raising the outer districts', t=9000, tch=1, tier=0, ms=6000),
            line(st='ready', t=14000, tch=1, tier=0, ms=13500),
            line(st='enter', t=20000, tch=1, tier=0, ms=20000),
            line(st='perf', t=80000, tch=1, tier=0, p50=41, jp='15.1', jr='20.3'),
            line(st='abtrial1', t=150000, tch=1, tier=0, p50=41, ab='null.412.413.-3.6.151.150.203.204_bsh.431.412.2.5.150.150.221.203'),
            line(st='settled', t=200000, tch=1, tier=0, p50=41, ab='null.412.413.-3.6.151.150.203.204_bsh.431.412.2.5.150.150.221.203', wk=2),
            # a second queue, which the phone's own lock hid 27 s in with the wake lock refused: its beacon says so by itself
            line(st='abtrial2', t=400000, tch=1, tier=0, p50=41, ab='null.412.413.-3.6.151.150.203.204_bsh.431.412.2.5.150.150.221.203_null.xh.27', wk=3),
        ])
        with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as f:
            f.write(log)
        argv, buf = sys.argv, io.StringIO()
        try:
            sys.argv = ['beacons.py', f.name, '--all']
            with redirect_stdout(buf):
                self.m.main()
        finally:
            sys.argv = argv
            Path(f.name).unlink()
        out = buf.getvalue()
        self.assertIn("abtrial1, round two: {'ab': [{'switch': 'null', 'a_ms': 41.2, 'b_ms': 41.3, 'null_ms': -0.3, 'spread_ms': 0.6,", out)
        self.assertIn("settled, round two: {'ab': [{'switch': 'null',", out)
        self.assertIn("{'switch': 'bsh', 'a_ms': 43.1, 'b_ms': 41.2, 'null_ms': 0.2, 'spread_ms': 0.5, 'jp_a_ms': 15.0, 'jp_b_ms': 15.0, 'jr_a_ms': 22.1, 'jr_b_ms': 20.3, 'a_minus_b_ms': 1.9}", out)
        self.assertNotIn("perf, round two: {'ab'", out, 'a beacon before any trial carries none')
        self.assertIn("'jr_b_ms': 20.3, 'a_minus_b_ms': 1.9}], 'wk': 'granted'}", out)
        self.assertIn("abtrial2, round two: {'ab': [", out)
        self.assertIn("{'switch': 'null', 'state': 'stopped', 'why': 'hidden', 'after_s': 27}], 'wk': 'refused'}", out)


if __name__ == '__main__':
    unittest.main()
