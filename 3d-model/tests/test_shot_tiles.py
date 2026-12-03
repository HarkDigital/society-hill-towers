"""Round 277 (the Dec 2 plan's first phone batch, item 4): Save a Picture as 2 by 2 tiles.

The button saved the frame at the size it is drawn (1529 by 704 on Mike's iPhone at ratio 1.6). Where no post pipeline
composites the frame the picture is now SHOT_N by SHOT_N tiles of it: the frame is drawn once as before, then drawn again
once a tile with the whole picture's viewport laid over the drawing buffer and slid so the tile lies on it (the camera is
never touched), and once more at the end so the canvas shows the frame again.

What must hold, and is run here from app.js's own text under Node:
- the offsets: the tiles cover the picture once, nothing twice, right way up (a point of the view lands at the same place
  of the picture whichever tile draws it), and the viewport three is handed lands on whole pixels at any ratio;
- while a tile draws, everything the frame holds in pixels is SHOT_N times as large, the aircraft's rectangles in the cloud
  deck are the tile's, the river lights' dashes carry on from the tile below, and the soft gate's blend with the image
  before is off;
- the restore: after the tiles (and after a tile that throws) the viewport, every size, the rectangles, the blend and the
  river lights' clock are what they were, to the bit, and the last draw is the frame itself;
- nothing is stepped between tiles: frame() runs once a picture, and the tiles add SHOT_N squared and one renders;
- the single frame is kept under the post pipeline, over SHOT_MAX_PX, past the largest viewport the context takes (its
  own limit, each way, asked once beside the renderer: never the texture limit alone) and under ?shot=1x, where the pins'
  cadence is left alone too;
- tiles are asked for before the frame is drawn, by nothing that frame can change, and only a frame asked for them is
  tiled: a resize that lands in the picture's own frame leaves tiles of the new drawing buffer, drawn from a complete
  image of the pins at their own eye;
- the flag is read once, at boot; the picture's canvas is let go once its file is made; the block changes no program."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / 'app.js').read_text()
A, B = '  const SHOT_N = /[?&]shot=1x\\b/.test(location.search) ? 1 : 2;', '\n  // --- where you are (Round 125'
BLOCK = SRC[SRC.index(A):SRC.index(B, SRC.index(A))]
# the largest viewport the context takes, asked once beside the renderer (Round 277's review): the one line
VP_LINE = SRC[SRC.index('\n  const SHOT_VP = ') + 1:].split('\n', 1)[0]


def node(script):
    r = subprocess.run(['node', '-e', script], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise AssertionError(r.stderr[-4000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


# the page round the block: three's renderer as far as the block reads it (a viewport kept in CSS pixels and floored
# times the ratio, a frame count that every render adds to), the scene's sprites, the uniforms held by name, the cloud
# deck's rectangles, the pins' gate, a 2D canvas that records what it is handed
HARNESS = r'''
const CFG = __CFG__;
const location = { search: CFG.search || '' };
class V4 { constructor(x = 0, y = 0, z = 0, w = 0) { this.x = x; this.y = y; this.z = z; this.w = w; this.isVector4 = true; }
  set(x, y, z, w) { this.x = x; this.y = y; this.z = z; this.w = w; return this; } copy(v) { return this.set(v.x, v.y, v.z, v.w); } clone() { return new V4(this.x, this.y, this.z, this.w); } arr() { return [this.x, this.y, this.z, this.w]; } }
const THREE = { Vector4: V4 };
const POST = { on: !!CFG.post }, ZREV = { sub: CFG.sub !== false }, PERF = {};
const SHOT_VP = CFG.maxVp || [16384, 16384];   // the largest viewport the context said it takes (asked at boot, beside the renderer)
let glDead = !!CFG.dead;
const log = [], warns = [];
console.warn = (...a) => warns.push(a.join(' '));
const R = CFG.ratio, CW = CFG.cssW, CH = CFG.cssH;
const canvas = { width: Math.floor(CW * R), height: Math.floor(CH * R), id: 'gl' };
// the sprites on the scene: two Points share one PointsMaterial, one holds a lamp program's focal length, one neither
const glow = { isPointsMaterial: true, size: R }, bulbs = { isPointsMaterial: true, size: 6 * R }, lamps = { uniforms: { uFocal: { value: 700.5 } } }, snowMat = { uniforms: { uSize: { value: 3 } } };
const objs = [{ isPoints: true, material: glow }, { isPoints: true, material: glow }, { isPoints: true, material: bulbs }, { isPoints: true, material: lamps }, { isPoints: true, material: snowMat }, { isMesh: true, material: { size: 9, uniforms: { uFocal: { value: 1 } } } }];
const scene = { traverse: (f) => objs.forEach(f) }, camera = { view: null };
const njLampU = { uNjBuf: { value: 0 } }, olLampU = { uOlBuf: { value: 0 } }, moU = { uMoRes: { value: 0 }, uMoView: { value: { x: 0, y: 0 } } };
const TREEART = { uResH: { value: 0 } }, PPL = { uPK: { value: { x: 0.03, y: 0, z: 256, w: 0 } } }, POLE_REAL = { glareU: { value: { x: 0, y: 0.8 } } };
const rainU = { uRes: { value: { x: 0, y: 0 } }, uWide: { value: 0 } }, snowU = { uSize: { value: 0 } };
const CLOUDZ = { n: (CFG.rects || []).length, box: new V4(), rects: Array.from({ length: 16 }, () => new V4(-1, -1, -1, -1)) };
const PIN_GATE = { prev: { value: new V4(945.5, 1, 0, 0) } }, PIN_OCC = { lastFrame: 77 };
const waterTime = { value: 812.5 }, MIRL = { mat: CFG.noMir ? null : { uniforms: { uOpacity: { value: 0.8 }, uTime: waterTime } } };
const sizes = () => ({ glow: glow.size, bulbs: bulbs.size, focal: lamps.uniforms.uFocal.value, mesh: objs[5].material.size, nj: njLampU.uNjBuf.value, ol: olLampU.uOlBuf.value, moRes: moU.uMoRes.value, moView: [moU.uMoView.value.x, moU.uMoView.value.y],
  tree: TREEART.uResH.value, ppl: [PPL.uPK.value.x, PPL.uPK.value.y, PPL.uPK.value.z], glare: [POLE_REAL.glareU.value.x, POLE_REAL.glareU.value.y], res: [rainU.uRes.value.x, rainU.uRes.value.y], wide: rainU.uWide.value, snow: snowU.uSize.value });
const state = () => ({ vp: renderer.px(), sizes: sizes(), blend: PIN_GATE.prev.value.x, box: CLOUDZ.box.arr(), rects: CLOUDZ.rects.slice(0, CLOUDZ.n).map((q) => q.arr()),
  mir: MIRL.mat ? [MIRL.mat.uniforms.uTime.value, MIRL.mat.uniforms.uTime === waterTime, waterTime.value] : null });
let renders = 0;
const renderer = { _vp: new V4(0, 0, CW, CH), capabilities: { maxTextureSize: CFG.maxTex || 16384 }, info: { render: { frame: 1000 } },
  getPixelRatio: () => R, getViewport(t) { return t.copy(this._vp); },
  setViewport(x, y, z, w) { if (x && x.isVector4) this._vp.copy(x); else this._vp.set(x, y, z, w); log.push(['viewport']); },
  px() { const v = this._vp; return [Math.floor(v.x * R), Math.floor(v.y * R), Math.floor(v.z * R), Math.floor(v.w * R)]; },   // three: the viewport times the ratio, floored
  render(sc, cam) { this.info.render.frame++; renders++; if (CFG.throwAt === renders) throw new Error('lost'); log.push(['render', sc === scene && cam === camera, state()]); } };
function zrevPresent() { log.push(['present']); }
// the frame: it sets what a real frame's steps set, from the renderer (so the tiles' sizes must be laid after it)
function frame(now, once) {
  log.push(['frame', now, once, PIN_OCC.lastFrame]);
  // a resize that lands in this frame (fitView, frame()'s first line: three's setSize lays the canvas and the viewport anew)
  if (CFG.resize) { canvas.width = Math.floor(CFG.resize[0] * R); canvas.height = Math.floor(CFG.resize[1] * R); renderer._vp.set(0, 0, CFG.resize[0], CFG.resize[1]); }
  if (CFG.postIn !== undefined) POST.on = !!CFG.postIn;   // the post pipeline taken up or let go inside the frame (never today: POST.on is set once at boot)
  const h = canvas.height, w = canvas.width;
  njLampU.uNjBuf.value = h; olLampU.uOlBuf.value = h; moU.uMoRes.value = h; moU.uMoView.value.x = w; moU.uMoView.value.y = h; TREEART.uResH.value = h; PPL.uPK.value.y = h;
  POLE_REAL.glareU.value.x = 0.5 * h / Math.tan(29 * Math.PI / 180); rainU.uRes.value.x = w; rainU.uRes.value.y = h; rainU.uWide.value = Math.sqrt(Math.max(1, R)); snowU.uSize.value = 2.5;
  lamps.uniforms.uFocal.value = h / (2 * Math.tan(29 * Math.PI / 180));
  CLOUDZ.n = (CFG.rects || []).length;
  (CFG.rects || []).forEach((q, i) => CLOUDZ.rects[i].set(q[0], q[1], q[2], q[3]));
  if (CFG.box) CLOUDZ.box.set(CFG.box[0], CFG.box[1], CFG.box[2], CFG.box[3]);
  PIN_OCC.lastFrame = 78;
  renderer.render(scene, camera); zrevPresent();
}
const made = [];
const document = { body: { appendChild: (a) => log.push(['append', a.download]) }, createElement(tag) {
  if (tag === 'a') return { click() { log.push(['download', this.download, this.href]); }, remove() {} };
  const cv = { width: 0, height: 0, draws: [], fonts: [], texts: [], rects: [], getContext() { return CFG.ctxMax && cv.width * cv.height > CFG.ctxMax ? null : g; }, toDataURL: (t) => 'data:' + t + ';' + cv.width + 'x' + cv.height,
    toBlob(cb, type) { cv.blobType = type; cv.cb = cb; } };
  const g = { drawImage(src, dx, dy) { cv.draws.push([src.id, dx, dy, cv.width, cv.height]); log.push(['draw', dx, dy]); }, measureText: (t) => ({ width: 10 * t.length }), fillRect(x, y, w, h) { cv.rects.push([x, y, w, h]); }, fillText(t, x, y) { cv.texts.push([t, x, y, g.font]); } };
  made.push(cv); return cv; } };
const clock = { minutes: 1290, y: 2026, m: 11, d: 30 }, clockDateStr = () => '2026-11-30', timeClockEl = { textContent: '9:30 PM EST (Live)' };
const veil = { classList: { contains: () => !CFG.veil } }, isTouch = CFG.touch !== false;
let onClick = null;
const btnShot = { addEventListener: (ev, f) => { onClick = f; } };
const shared = [];
class File { constructor(parts, name, o) { this.name = name; this.type = o.type; this.size = parts[0].size; } }
const navigator = CFG.noShare ? {} : { canShare: () => true, share: (d) => { shared.push([d.files[0].name, d.files[0].type, d.title]); return Promise.resolve(); } };
const URL = { createObjectURL: () => 'blob:x', revokeObjectURL: () => {} }, setTimeout = () => 0;
const performance = { now: () => 5000.25 };
const gaEvent = () => false;   // Round 279: Save a Picture's analytics event (tests/test_measure_events.py)
__BLOCK__
const out = { n: SHOT_N, max: SHOT_MAX_PX };
'''


def run(cfg, body):
    base = dict(ratio=1.6, cssW=956, cssH=440)
    base.update(cfg)
    return node(HARNESS.replace('__CFG__', json.dumps(base)).replace('__BLOCK__', BLOCK) + body + '\nconsole.log(JSON.stringify(out));')


@unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
class Tiles(unittest.TestCase):
    def test_the_offsets_cover_the_picture_once_and_the_right_way_up(self):
        r = run({}, r'''
out.t = shotTiles(1529, 704, 2); out.t3 = shotTiles(7, 5, 3);
// a point of the view, by its NDC: where each tile's viewport puts it on the buffer (GL: y up), and so in the picture
const place = (w, h, n, nx, ny) => { const hits = []; for (const t of shotTiles(w, h, n)) { const px = t.vx + (nx + 1) / 2 * t.vw, py = t.vy + (ny + 1) / 2 * t.vh; if (px >= 0 && px < w && py >= 0 && py < h) hits.push([t.dx + px, t.dy + (h - py)]); } return hits; };
out.bad = 0; out.n = 0;
for (const [w, h, n] of [[1529, 704, 2], [956, 440, 2], [1195, 550, 2], [7, 5, 3]]) for (let i = 0; i < 400; i++) {
  const nx = -1 + 2 * ((i * 0.61803) % 1), ny = -1 + 2 * ((i * 0.41421) % 1), hits = place(w, h, n, nx, ny);
  out.n++;
  // one tile, and the place a single frame of n times the size would put it (a canvas's y runs down)
  if (hits.length !== 1 || Math.abs(hits[0][0] - (nx + 1) / 2 * n * w) > 1e-9 || Math.abs(hits[0][1] - (1 - ny) / 2 * n * h) > 1e-9) out.bad++;
}
''')
        self.assertEqual(r['t'], [
            {'vx': 0, 'vy': -704, 'vw': 3058, 'vh': 1408, 'dx': 0, 'dy': 0},            # the picture's upper left: the view's top half is the viewport's upper half, slid down a buffer
            {'vx': -1529, 'vy': -704, 'vw': 3058, 'vh': 1408, 'dx': 1529, 'dy': 0},
            {'vx': 0, 'vy': 0, 'vw': 3058, 'vh': 1408, 'dx': 0, 'dy': 704},
            {'vx': -1529, 'vy': 0, 'vw': 3058, 'vh': 1408, 'dx': 1529, 'dy': 704}])
        self.assertEqual(len(r['t3']), 9)
        self.assertEqual(sorted((t['dx'], t['dy']) for t in r['t3']), sorted((x * 7, y * 5) for x in range(3) for y in range(3)))
        self.assertEqual((r['bad'], r['n']), (0, 1600), 'every point of the view lands once, where one frame of twice the size would put it')

    def test_a_tiled_picture_draws_the_frame_once_and_each_tile_scaled(self):
        r = run({'rects': [[470, 250, 490, 270], [10, 600, 30, 640]], 'box': [10, 250, 480, 390]}, r'''
const before = state(), f0 = renderer.info.render.frame;
const cv = shotPicture();
out.cv = [cv.width, cv.height]; out.draws = cv.draws; out.last = SHOT.last; out.frames = renderer.info.render.frame - f0;
out.log = log.map((q) => q[0]).join(' ');
out.frame = log.filter((q) => q[0] === 'frame');
out.tiles = log.filter((q) => q[0] === 'render').map((q) => q[2]);
out.own = log.filter((q) => q[0] === 'render').every((q) => q[1]);
out.before = before; out.after = state(); out.lastFrame = PIN_OCC.lastFrame;
''')
        W, H = 1529, 704
        self.assertEqual(r['cv'], [2 * W, 2 * H])
        self.assertEqual(r['last'], {'w': 3058, 'h': 1408, 'n': 2, 'ms': 0, 'draws': 5})
        # the frame once (its own render and present), then for each tile the viewport, a render, a present and the read,
        # then the viewport back and the frame's own picture drawn again
        self.assertEqual(r['log'], 'frame render present ' + 'viewport render present draw ' * 4 + 'viewport render present')
        self.assertEqual(r['frames'], 6, 'the frame, four tiles and the frame put back: nothing else rendered')
        self.assertTrue(r['own'])
        self.assertEqual(len(r['frame']), 1)
        self.assertEqual(r['frame'][0][1:3], [5000.25, True], 'the once path at one clock')
        self.assertEqual(r['frame'][0][3], -1e9, 'the frame that starts the tiles draws the pins a complete image (over the cadence\'s 120 frames)')
        self.assertEqual(r['draws'], [['gl', 0, 0, 3058, 1408], ['gl', W, 0, 3058, 1408], ['gl', 0, H, 3058, 1408], ['gl', W, H, 3058, 1408]])
        t = r['tiles']
        self.assertEqual(len(t), 6)
        self.assertEqual([q['vp'] for q in t], [[0, 0, W, H], [0, -H, 2 * W, 2 * H], [-W, -H, 2 * W, 2 * H], [0, 0, 2 * W, 2 * H], [-W, 0, 2 * W, 2 * H], [0, 0, W, H]])
        one, two = t[0]['sizes'], t[1]['sizes']
        for k, v in one.items():
            if k == 'mesh':
                self.assertEqual(two[k], v, 'a mesh is not a sprite')
            elif k == 'ppl':
                self.assertEqual(two[k], [v[0], 2 * v[1], v[2]], 'the frame height alone, never the bob or the cell')
            elif k == 'glare':
                self.assertEqual(two[k], [2 * v[0], v[1]], 'the pixels a metre, never the sprite\'s metres')
            elif isinstance(v, list):
                self.assertEqual(two[k], [2 * q for q in v], k)
            else:
                self.assertEqual(two[k], 2 * v, k)
        self.assertEqual(one['glow'], 1.6)
        for q in t[1:5]:
            self.assertEqual(q['sizes'], two, 'every tile at the same sizes')
            self.assertEqual(q['blend'], 0, 'no blend with the image before while a tile draws')
        self.assertEqual(t[5]['sizes'], one, 'the frame put back is drawn at its own sizes')
        self.assertEqual(t[5]['blend'], 945.5)
        # the rectangles: the picture's pixels less the tile's corner (the tile at the picture's lower left holds GL's origin)
        self.assertEqual(t[3]['rects'], [[940, 500, 980, 540], [20, 1200, 60, 1280]])
        self.assertEqual(t[1]['rects'], [[940, 500 - H, 980, 540 - H], [20, 1200 - H, 60, 1280 - H]])
        self.assertEqual(t[2]['rects'], [[940 - W, 500 - H, 980 - W, 540 - H], [20 - W, 1200 - H, 60 - W, 1280 - H]])
        # the scissor round them, cut to the buffer: [10, 250, 480, 390] is x 20..980, y 500..1280 of the picture
        self.assertEqual(t[3]['box'], [20, 500, 960, 204])      # lower left tile: y 500 to the buffer's top, 704
        self.assertEqual(t[1]['box'], [20, 0, 960, 576])        # upper left: y 704..1280 of the picture is 0..576 of this tile
        self.assertEqual(t[2]['box'][2], 0, 'nothing of them in the upper right tile: an empty scissor')
        self.assertEqual(t[4]['box'][2], 0)
        self.assertEqual(t[5]['rects'], [[470, 250, 490, 270], [10, 600, 30, 640]])
        # the river lights' dashes run by the buffer's rows (gl_FragCoord.y * 0.9 - uTime * 4.0): the upper tiles' rows start
        # 704 up the picture, 0.9 * 704 of phase, taken in a clock of the material's own; the water's clock never moves
        self.assertEqual([q['mir'][2] for q in t], [812.5] * 6)
        self.assertEqual([q['mir'][1] for q in t], [True, False, False, False, False, True])
        for q, rows in zip(t[1:5], (H, H, 0, 0)):
            self.assertAlmostEqual(-4.0 * q['mir'][0], 0.9 * rows - 4.0 * 812.5, places=6)   # the tile's row 0 reads the phase of the picture's row `rows`
        self.assertEqual(t[5]['box'], [10, 250, 480, 390])
        self.assertEqual(r['after'], dict(r['tiles'][0], vp=[0, 0, W, H]), 'everything as the frame left it')

    def test_the_viewport_lands_on_whole_pixels_at_any_ratio(self):
        for ratio, cw, ch in ((1.6, 956, 440), (1.25, 956, 440), (2.0, 956, 440), (1.0, 740, 360), (1.3, 932, 430), (0.72, 844, 390), (1.75, 1280, 800), (3, 393, 852), (1.953125, 667, 375)):
            r = run({'ratio': ratio, 'cssW': cw, 'cssH': ch}, r'''
const cv = shotPicture();
out.w = canvas.width; out.h = canvas.height; out.cv = cv ? [cv.width, cv.height] : null; out.n = SHOT.last.n;
out.vps = log.filter((q) => q[0] === 'render').map((q) => q[2].vp);
''')
            w, h = r['w'], r['h']
            if r['n'] == 1:
                self.assertGreater(4 * w * h, 3840 * 2160)
                continue
            self.assertEqual(r['vps'], [[0, 0, w, h], [0, -h, 2 * w, 2 * h], [-w, -h, 2 * w, 2 * h], [0, 0, 2 * w, 2 * h], [-w, 0, 2 * w, 2 * h], [0, 0, w, h]], (ratio, cw, ch))
            self.assertEqual(r['cv'], [2 * w, 2 * h])

    def test_a_tile_that_throws_leaves_everything_as_it_was_and_the_single_frame(self):
        r = run({'throwAt': 4, 'rects': [[470, 250, 490, 270]], 'box': [470, 250, 20, 20]}, r'''
let st0 = null;
const frame0 = frame;
const cv = shotPicture();
out.cv = [cv.width, cv.height]; out.draws = cv.draws; out.last = SHOT.last; out.warns = warns;
const rs = log.filter((q) => q[0] === 'render');
out.first = rs[0][2]; out.lastRender = rs[rs.length - 1][2]; out.after = state(); out.renders = rs.length;
out.log = log.map((q) => q[0]).join(' ');
''')
        self.assertEqual(r['cv'], [1529, 704])
        self.assertEqual(r['last']['n'], 1)
        self.assertEqual(r['draws'][-1], ['gl', 0, 0, 1529, 704], 'the single frame, from the canvas the last draw put right')
        self.assertEqual(len(r['warns']), 1)
        self.assertTrue(r['warns'][0].startswith('shot: lost'))
        self.assertEqual(r['after'], r['first'])
        self.assertEqual(r['lastRender'], r['first'], 'the last draw is the frame itself: its viewport, its sizes, its rectangles, its blend')
        self.assertTrue(r['log'].endswith('viewport render present draw'))

    def test_the_single_frame_is_kept_where_tiles_cannot_be_whole(self):
        body = r'''
const cv = shotPicture();
out.cv = cv && [cv.width, cv.height]; out.draws = cv && cv.draws; out.last = SHOT.last; out.grid = shotGrid(canvas.width, canvas.height);
out.log = log.map((q) => q[0]).join(' '); out.frame = log.filter((q) => q[0] === 'frame')[0]; out.sizes = sizes(); out.blend = PIN_GATE.prev.value.x;
'''
        single = 'frame render present draw'
        # the hatch: the picture as it was, and the pins' cadence left alone
        r = run({'search': '?dev=1&shot=1x'}, body)
        self.assertEqual((r['n'], r['grid'], r['cv'], r['log']), (1, 1, [1529, 704], single))
        self.assertEqual(r['draws'], [['gl', 0, 0, 1529, 704]])
        self.assertEqual(r['frame'][3], 77, 'no image forced')
        self.assertEqual(r['last'], {'w': 1529, 'h': 704, 'n': 1, 'ms': 0, 'draws': 0})
        # a computer's post pipeline composites each frame from its own pixels
        r = run({'post': True, 'touch': False}, body)
        self.assertEqual((r['n'], r['grid'], r['cv'], r['log'], r['frame'][3]), (2, 1, [1529, 704], single, 77))
        # a picture over SHOT_MAX_PX (a tablet at ratio 2): the single frame, and its complete image of the pins all the same
        # (asked for before the frame, by nothing the frame can change: see the resize test)
        r = run({'ratio': 2, 'cssW': 1194, 'cssH': 834}, body)
        self.assertEqual((r['grid'], r['cv'], r['log'], r['frame'][3]), (1, [2388, 1668], single, -1e9))
        # a picture past the largest viewport the context takes, either way (the review: gl.viewport cuts a larger one down
        # with no error, and the tiles would come out squeezed). The picture here is 3058 by 1408: a pixel short either way
        # keeps the single frame, the exact size tiles, and a context that would not say (0 by 0) keeps the single frame
        for vp in ([3057, 16384], [16384, 1407], [3057, 1407], [2048, 2048], [0, 0]):
            r = run({'maxVp': vp}, body)
            self.assertEqual((r['grid'], r['cv'], r['log'], r['last']['n']), (1, [1529, 704], single, 1), vp)
        for vp in ([3058, 1408], [3058, 16384], [16384, 1408], [8192, 8192]):
            r = run({'maxVp': vp}, body)
            self.assertEqual((r['grid'], r['cv'], r['last']['n']), (2, [3058, 1408], 2), vp)
        # the width against the limit's width and the height against its height, never the longer side against both
        r = run({'ratio': 1, 'cssW': 600, 'cssH': 1300, 'maxVp': [2600, 1200]}, body)   # 1200 by 2600 as tiles: too tall
        self.assertEqual((r['grid'], r['cv'], r['log']), (1, [600, 1300], single))
        r = run({'ratio': 1, 'cssW': 600, 'cssH': 1300, 'maxVp': [1200, 2600]}, body)
        self.assertEqual((r['grid'], r['cv']), (2, [1200, 2600]))
        # and the texture limit beside it: where a driver's two limits differ, the smaller keeps the single frame
        r = run({'maxTex': 2048}, body)
        self.assertEqual((r['grid'], r['cv'], r['log']), (1, [1529, 704], single))
        # Mike's iPhone at Auto's 1.6 and at Sharper's 2.0 both tile
        self.assertEqual(run({}, body)['cv'], [3058, 1408])
        self.assertEqual(run({'ratio': 2}, body)['cv'], [3824, 1760])
        # a device that has no 2D canvas of the tiled size keeps the single frame; one that has none at all, no picture
        r = run({'ctxMax': 2000000}, body)
        self.assertEqual((r['grid'], r['cv'], r['log'], r['last']['n']), (2, [1529, 704], single, 1))
        self.assertIsNone(run({'ctxMax': 1000}, body)['cv'])
        # a lost context draws nothing: no picture
        self.assertIsNone(run({'dead': True}, body)['cv'])

    def test_tiles_are_asked_for_before_the_frame_and_laid_on_the_buffer_it_leaves(self):
        # the review: the size decided twice, before the frame (the pins' complete image) and after it (the tiles), and a
        # frame that changed the drawing buffer between the two (a resize landing in it: fitView is frame()'s first line)
        # could tile a frame whose image was never asked for. Now the asking is by nothing the frame can change
        body = r'''
out.grid0 = shotGrid(canvas.width, canvas.height);
const cv = shotPicture();
out.cv = cv && [cv.width, cv.height]; out.last = SHOT.last; out.frame = log.filter((q) => q[0] === 'frame')[0]; out.grid1 = shotGrid(canvas.width, canvas.height);
out.log = log.map((q) => q[0]).join(' '); out.vps = log.filter((q) => q[0] === 'render').map((q) => q[2].vp); out.after = state();
out.draws = cv && cv.draws; out.first = log.filter((q) => q[0] === 'render')[0][2];
'''
        single = 'frame render present draw'
        tiled = 'frame render present ' + 'viewport render present draw ' * 4 + 'viewport render present'
        vps = lambda w, h: [[0, 0, w, h], [0, -h, 2 * w, 2 * h], [-w, -h, 2 * w, 2 * h], [0, 0, 2 * w, 2 * h], [-w, 0, 2 * w, 2 * h], [0, 0, w, h]]
        # a tablet whose picture is too large for tiles (1910 by 1334 at ratio 1.6: 10.2 M pixels as tiles), and a resize in
        # the picture's own frame that brings it under (1248 by 1334): no before, yes after. The image was asked for all
        # the same, and the tiles are the new buffer's
        r = run({'cssW': 1194, 'cssH': 834, 'resize': [780, 834]}, body)
        self.assertEqual((r['grid0'], r['grid1']), (1, 2))
        self.assertEqual(r['frame'][3], -1e9, 'asked before the frame, whatever the size was then')
        self.assertEqual((r['cv'], r['last']['n'], r['last']['draws'], r['log']), ([2496, 2668], 2, 5, tiled))
        self.assertEqual(r['vps'], vps(1248, 1334))
        self.assertEqual(r['draws'], [['gl', 0, 0, 2496, 2668], ['gl', 1248, 0, 2496, 2668], ['gl', 0, 1334, 2496, 2668], ['gl', 1248, 1334, 2496, 2668]])
        self.assertEqual(r['after'], r['first'], 'everything back as the frame left it, on the new buffer')
        # the other way (yes before, no after): the single frame of the larger buffer, its image asked for
        r = run({'cssW': 780, 'cssH': 834, 'resize': [1194, 834]}, body)
        self.assertEqual((r['grid0'], r['grid1'], r['frame'][3]), (2, 1, -1e9))
        self.assertEqual((r['cv'], r['last']['n'], r['log']), ([1910, 1334], 1, single))
        # a phone whose window changes under the tap (956 by 440 to 956 by 400, a browser's bar): tiles of the new buffer
        r = run({'resize': [956, 400]}, body)
        self.assertEqual((r['grid0'], r['grid1'], r['frame'][3]), (2, 2, -1e9))
        self.assertEqual((r['cv'], r['last']['n'], r['log']), ([3058, 1280], 2, tiled))
        self.assertEqual(r['vps'], vps(1529, 640))
        self.assertEqual(r['after']['vp'], [0, 0, 1529, 640])
        # a canvas the frame left with no size: no picture
        self.assertIsNone(run({'resize': [956, 0]}, 'const cv = shotPicture(); out.cv = cv && [cv.width, cv.height];')['cv'])
        # and only a frame asked for tiles is tiled. POST.on is set once at boot today, so this cannot happen yet: were the
        # pipeline ever let go inside the frame, the size and the pipeline would say yes after it, the frame was never asked
        # for the image, and the picture is the single frame
        r = run({'post': True, 'postIn': False}, body)
        self.assertEqual((r['grid0'], r['grid1'], r['frame'][3]), (1, 2, 77))
        self.assertEqual((r['cv'], r['last']['n'], r['log']), ([1529, 704], 1, single))
        r = run({'postIn': True}, body)                          # taken up inside the frame: asked, and the single frame
        self.assertEqual((r['grid0'], r['grid1'], r['frame'][3]), (2, 1, -1e9))
        self.assertEqual((r['cv'], r['last']['n'], r['log']), ([1529, 704], 1, single))

    def test_the_stamp_is_sized_by_the_picture(self):
        body = r'''
const cv = shotPicture();
out.fonts = cv.texts.map((q) => q[3]); out.texts = cv.texts.map((q) => q.slice(0, 3)); out.rect = cv.rects[0];
'''
        r = run({}, body)                                        # 1408 tall: s = 1408 / 900
        s = 1408 / 900
        self.assertEqual(r['fonts'][0][:8], '600 %dpx' % round(21 * s))
        self.assertEqual(r['fonts'][1][:8], '500 %dpx' % round(12 * s))
        self.assertEqual(r['texts'][0][0], 'philly3d.com')
        self.assertEqual(r['texts'][1][0], '2026-11-30, 9:30 PM EST')
        self.assertAlmostEqual(r['rect'][1], 1408 - 16 * s - 56 * s)
        self.assertAlmostEqual(r['rect'][3], 56 * s)
        r = run({'search': '?shot=1x'}, body)                    # 704 tall: never under 1, as before
        self.assertEqual(r['fonts'][0][:8], '600 21px')
        self.assertEqual(r['rect'], [16, 704 - 16 - 56, 2 * 16 + 230, 56])

    def test_the_button_hands_on_one_file_and_lets_the_canvas_go(self):
        body = r'''
onClick();
const cv = made[0];
out.asked = [cv.width, cv.height, cv.blobType];
cv.cb({ size: 4321 });
out.after = [cv.width, cv.height]; out.shared = shared; out.downloads = log.filter((q) => q[0] === 'download');
'''
        r = run({}, body)
        self.assertEqual(r['asked'], [3058, 1408, 'image/png'])
        self.assertEqual(r['after'], [0, 0], 'the picture\'s canvas is let go once its file is made')
        self.assertEqual(r['shared'], [['philly3d-2026-11-30-2130.png', 'image/png', 'Philly3D']])
        self.assertEqual(r['downloads'], [])
        r = run({'touch': False, 'post': True}, body)            # a computer: the download, the single frame
        self.assertEqual(r['asked'], [1529, 704, 'image/png'])
        self.assertEqual(r['after'], [0, 0])
        self.assertEqual(r['shared'], [])
        self.assertEqual(r['downloads'], [['download', 'philly3d-2026-11-30-2130.png', 'blob:x']])
        r = run({'veil': True}, 'onClick(); out.made = made.length; out.log = log.length;')
        self.assertEqual((r['made'], r['log']), (0, 0), 'behind the veil the button does nothing')

    def test_the_probe_reports_a_picture_and_keeps_none(self):
        r = run({}, r'''
const a = PERF.shot(), b = PERF.shot({ n: 1, now: 123, url: true });
out.a = a; out.b = b; out.left = made.map((cv) => [cv.width, cv.height]); out.frames = log.filter((q) => q[0] === 'frame').map((q) => q.slice(1, 4));
''')
        self.assertEqual(r['a'], {'grid': 2, 'post': False, 'hatch': False, 'vp': [16384, 16384], 'w': 3058, 'h': 1408, 'n': 2, 'ms': 0, 'draws': 5})
        self.assertEqual(r['b'], {'grid': 2, 'post': False, 'hatch': False, 'vp': [16384, 16384], 'w': 1529, 'h': 704, 'n': 1, 'ms': 0, 'draws': 0, 'url': 'data:image/png;1529x704'})
        self.assertEqual(r['left'], [[0, 0], [0, 0]])
        self.assertEqual(r['frames'], [[5000.25, True, -1e9], [123, True, 78]], 'the single frame asked for forces no image; its clock is the one given')
        # the limit is the page's own copy: a caller cannot write through the probe
        r = run({'maxVp': [8192, 4096]}, 'const a = PERF.shot(); a.vp[0] = 1; out.vp = PERF.shot().vp; out.same = a.vp === SHOT_VP;')
        self.assertEqual((r['vp'], r['same']), ([8192, 4096], False))


class Source(unittest.TestCase):
    def test_the_flag_is_read_once_at_boot(self):
        self.assertEqual(SRC.count('shot=1x\\b/'), 1)
        self.assertEqual(SRC.count('location.search', SRC.index(A), SRC.index(B, SRC.index(A))), 1, 'never asked again by a picture')
        self.assertTrue(BLOCK.startswith(A + '   // tiles a side, read once here'))
        self.assertIn('const SHOT_MAX_PX = 3840 * 2160;', BLOCK)

    def test_the_viewport_limit_is_asked_once_beside_the_renderer(self):
        # the review: shotGrid tested the texture limit and called it the viewport's. The viewport's own limit is asked of
        # the context once, where the context is new and nothing is queued behind the question, never by a picture (the
        # block makes no GL call: the test below), and each side is held against its own number
        line = VP_LINE
        self.assertEqual(SRC.count('\n  const SHOT_VP = '), 1)
        self.assertEqual(SRC.count('MAX_VIEWPORT_DIMS)'), 1, 'asked in one place')
        self.assertIn('gl.getParameter(gl.MAX_VIEWPORT_DIMS)', line)
        self.assertTrue(line.startswith('  const SHOT_VP = (() => { try {') and line.endswith('} catch (e) { return [0, 0]; } })();'), 'a context that will not say keeps the single frame')
        i = SRC.index('\n  const SHOT_VP = ')
        self.assertLess(SRC.index("    document.getElementById('nogl').style.display = 'flex';"), i, 'after the renderer is made (a page with no context has left)')
        self.assertLess(i, SRC.index('\n  const ZREV = { on: false'), 'before the page makes anything of its own on the context')
        self.assertLess(i, SRC.index(A), 'and long before the block that reads it')
        self.assertNotIn('SHOT_VP =', BLOCK)
        grid = BLOCK[BLOCK.index('  const shotGrid = '):BLOCK.index('  function shotTiles(')]
        self.assertIn('w * SHOT_N <= SHOT_VP[0] && h * SHOT_N <= SHOT_VP[1]', grid)
        self.assertIn('Math.max(w, h) * SHOT_N <= (renderer.capabilities.maxTextureSize || 4096)', grid, 'the texture limit stays as a second bound')

    @unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
    def test_the_viewport_limit_is_what_the_context_says(self):
        # the line itself, run on contexts that answer as a browser does (an Int32Array of two), that answer nothing (a
        # lost context's null), that answer short, and that throw
        cases = ['new Int32Array([16384, 16384])', 'new Int32Array([8192, 4096])', '[32767, 32767]', 'null', 'new Int32Array([4096])', '[]', 'undefined', '[NaN, 8192]']
        script = 'let asked = 0; const out = [];\nconst mk = (v) => ({ getContext: () => ({ MAX_VIEWPORT_DIMS: 0x0D3A, getParameter: (p) => { if (p !== 0x0D3A) throw new Error("asked " + p); asked++; return v; } }) });\n'
        for c in cases:
            script += '{ const renderer = mk(%s);\n%s\nout.push(SHOT_VP); }\n' % (c, VP_LINE)
        script += '{ const renderer = { getContext: () => { throw new Error("lost"); } };\n%s\nout.push(SHOT_VP); }\n' % VP_LINE
        script += '{ const renderer = { getContext: () => null };\n%s\nout.push(SHOT_VP); }\n' % VP_LINE
        script += 'console.log(JSON.stringify({ out, asked, arrays: out.every((q) => Array.isArray(q) && q.length === 2) }));'
        r = node(script)
        self.assertEqual(r['out'], [[16384, 16384], [8192, 4096], [32767, 32767], [0, 0], [0, 0], [0, 0], [0, 0], [0, 8192], [0, 0], [0, 0]])
        self.assertEqual(r['asked'], len(cases), 'one question a context')
        self.assertTrue(r['arrays'], 'plain arrays of two numbers, whatever the context handed back')

    def test_the_block_changes_no_program_and_adds_no_gl_call(self):
        for word in ('onBeforeCompile', 'customProgramCacheKey', 'needsUpdate', 'ShaderMaterial', 'fragmentShader', 'vertexShader', 'setViewOffset', 'setPixelRatio', 'setSize(',
                     'getContext(\'webgl', 'readPixels', 'readRenderTargetPixels', 'getError', 'fenceSync', '.finish(', 'getParameter'):
            self.assertNotIn(word, BLOCK, word)
        self.assertEqual(BLOCK.count('renderer.setViewport('), 2, 'a tile\'s, and the frame\'s own back')
        # the tiles go through the draw alone: frame() once a picture
        self.assertEqual(len(re.findall(r'(?<![\w.])frame\((?!\))', BLOCK)), 1)
        self.assertIn('function shotDraw() { renderer.render(scene, camera); if (ZREV.sub) zrevPresent(); }', BLOCK)
        # and frame() itself is as it was: its draw, then the phone's present
        f = SRC[SRC.index('  function frame(now, once) {'):]
        f = f[:f.index('\n  }\n')]
        self.assertIn('    if (POST.on) renderPost(scene, camera); else renderer.render(scene, camera);\n    if (ZREV.sub) zrevPresent();\n', f,
                      'frame() draws another way now: shotDraw, which draws a tile as frame() draws where no post pipeline composites, must follow it')
        self.assertIsNone(re.search(r'\bSHOT\b', f), 'a picture never reaches into frame(): the tiles are draws alone')

    def test_the_sizes_it_scales_are_the_ones_the_page_sets_from_the_drawing_buffer(self):
        # every place app.js hands a program the drawing buffer's size or the pixel ratio, by the name shotScale doubles
        for setter, held in (('njLampU.uNjBuf.value = renderer.getDrawingBufferSize(', "mul(njLampU.uNjBuf, 'value')"),
                             ('olLampU.uOlBuf.value = renderer.getDrawingBufferSize(', "mul(olLampU.uOlBuf, 'value')"),
                             ('moU.uMoRes.value = renderer.domElement.height', "mul(moU.uMoRes, 'value')"),
                             ('moU.uMoView.value.set(renderer.domElement.width', "mul(moU.uMoView.value, 'x'); mul(moU.uMoView.value, 'y')"),
                             ('TREEART.uResH.value = renderer.domElement.height', "mul(TREEART.uResH, 'value')"),
                             ('D.uPK.value.y = renderer.domElement.height', "mul(PPL.uPK.value, 'y')"),
                             ('u.x = 0.5 * renderer.getDrawingBufferSize(_v2lamp).y', "mul(POLE_REAL.glareU.value, 'x')"),
                             ('rainU.uRes.value.copy(renderer.getDrawingBufferSize(', "mul(rainU.uRes.value, 'x'); mul(rainU.uRes.value, 'y')"),
                             ('rainU.uWide.value = Math.sqrt(Math.max(1, renderer.getPixelRatio()))', "mul(rainU.uWide, 'value')"),
                             ('CARLAMP.u.uFocal.value = (renderer.domElement.height', "mul(m.uniforms.uFocal, 'value')"),
                             ('mat.uniforms.uFocal.value = (renderer.domElement.height', "mul(m.uniforms.uFocal, 'value')")):
            self.assertIn(setter, SRC, setter)
            self.assertIn(held, BLOCK, held)
        # and no other: a new value a program is handed from the drawing buffer's size or the pixel ratio joins shotScale
        # (a uniform's value, a material's size or a vector's component set straight from the renderer's)
        rest = SRC.replace(BLOCK, '')
        found = set(re.findall(r'([\w.]+\.(?:value|size|[xyzw]))\s*=\s*[^;\n=]*?renderer\.(?:domElement\.(?:height|width)|getDrawingBufferSize\(|getPixelRatio\(\))', rest))
        found |= set(re.findall(r'([\w.]+\.value)\.(?:copy|set)\(\s*renderer\.(?:domElement\.(?:height|width)|getDrawingBufferSize\()', rest))
        self.assertEqual(sorted(found), sorted([
            'njLampU.uNjBuf.value', 'olLampU.uOlBuf.value', 'moU.uMoRes.value', 'moU.uMoView.value', 'TREEART.uResH.value', 'D.uPK.value.y', 'rainU.uRes.value', 'rainU.uWide.value',
            'u.x',                                               # POLE_REAL.glareU's pixels a metre
            'CARLAMP.u.uFocal.value', 'mat.uniforms.uFocal.value',   # the lamp points' programs: found on the scene by their uFocal
            'S.bulbMat.size']),                                  # a PointsMaterial: found on the scene
            'a value handed to a program from the drawing buffer\'s size or the pixel ratio: add it to shotScale (app.js) and to this list')


if __name__ == '__main__':
    unittest.main()
