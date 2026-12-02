"""Round 256 (Stage 4, the ASTC art): the house fronts' GPU-ready twins (bake_astc.py, astc_art.json) and the page's
loader behind ?astc=h4|h8|f8. Every twin is the page's own container with a whole mip chain of the right block counts, of
the picture it stands for at the size it says; the loader is a phone's only, off unless asked for, and falls back to the
webp; the GPU byte table knows the two block sizes.

Round 278 (the phone plan's C8 and C9; Mike, Nov 30: "Plan a bunch of items that can make it look sharper and more
realistic on a phone"): the walking people's three half atlases take twins too, their colour premultiplied at every
level (the container's flag 2), and the page draws a twin wherever astcOn can answer yes, a website phone as well as the
app; ?astc=0 still refuses, a computer and a phone without the extension are as before."""
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import unittest

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MAN = json.loads((ROOT / 'astc_art.json').read_text())
FRONTS = json.loads((ROOT / 'fronts.json').read_text())
PEOPLE = json.loads((ROOT / 'people_art.json').read_text())
NODE = shutil.which('node')


def read(rel):
    b = (ROOT / rel).read_bytes()
    assert b[:4] == b'P3DA', rel
    bw, bh, n, flags = b[4], b[5], b[6], b[7]
    w, h = struct.unpack('<II', b[8:16])
    o, levels = 16, []
    for _ in range(n):
        ln = struct.unpack('<I', b[o:o + 4])[0]
        o += 4
        levels.append(ln)
        o += ln
    return {'bw': bw, 'bh': bh, 'n': n, 'srgb': flags & 1, 'premul': flags & 2, 'w': w, 'h': h, 'levels': levels, 'end': o, 'size': len(b)}


def gl_chain(w, h, blk):
    """GL's chain: each side halved (at least 1) down to 1 by 1, each level ceil(w/b) * ceil(h/b) blocks of 16 bytes."""
    want = []
    while True:
        want.append(-(-w // blk) * -(-h // blk) * 16)
        if w == 1 and h == 1:
            return want
        w, h = max(1, w // 2), max(1, h // 2)


class Twins(unittest.TestCase):
    def test_every_front_set_has_its_four(self):
        self.assertEqual(set(MAN['fronts']), set(FRONTS['sets']))
        for name, rec in MAN['fronts'].items():
            self.assertEqual(set(rec), {'h4', 'm4'}, name)   # Round 257: Mike's pick, the half picture and mask at 4x4
            for k, rel in rec.items():
                self.assertRegex(rel, r'^art/astc-fronts/%s-%s\.[0-9a-f]{10}\.astc$' % (re.escape(name), k))

    def test_the_container_and_its_mips(self):
        src = {'h4': ('imgHalf', 4, 1), 'm4': ('maskHalf', 4, 0)}
        for name, rec in MAN['fronts'].items():
            S = FRONTS['sets'][name]
            for k, rel in rec.items():
                key, blk, srgb = src[k]
                t = read(rel)
                w, h = Image.open(ROOT / S[key]).size
                self.assertEqual((t['bw'], t['bh'], t['w'], t['h'], t['srgb']), (blk, blk, w, h, srgb), rel)
                self.assertEqual(t['end'], t['size'], rel + ': nothing after the last level')
                # GL's chain: each side halved (at least 1) down to 1 by 1, each level ceil(w/b) * ceil(h/b) blocks of 16 bytes
                lw, lh, want = w, h, []
                while True:
                    want.append(-(-lw // blk) * -(-lh // blk) * 16)
                    if lw == 1 and lh == 1:
                        break
                    lw, lh = max(1, lw // 2), max(1, lh // 2)
                self.assertEqual(t['levels'], want, rel)

    def test_the_bytes_a_texture_holds(self):
        # a half front set, picture and mask, against today's RGBA8 with mips (the plan's 7.5 MiB)
        S = FRONTS['sets']['federal']
        r = MAN['fronts']['federal']
        rgba = sum(Image.open(ROOT / S[k]).size[0] * Image.open(ROOT / S[k]).size[1] * 4 * 4 / 3 for k in ('imgHalf', 'maskHalf'))
        gpu = lambda *ks: sum(sum(read(r[k])['levels']) for k in ks)
        self.assertAlmostEqual(gpu('h4', 'm4') / rgba, 0.25, delta=0.01)


class People(unittest.TestCase):
    """Round 278 (C8): the people's half atlases, one twin a wardrobe, keyed by the path the page asks for on a phone."""

    def test_each_wardrobe_has_its_twin(self):
        self.assertEqual(sorted(PEOPLE['wardrobes']), ['cold', 'cool', 'warm'])
        for ward, W in PEOPLE['wardrobes'].items():
            A = W['atlas']
            rel = MAN['twins'][A['imgHalf']]   # keyed by artSrc(A.img, A.imgHalf)'s answer on a phone, the half
            self.assertRegex(rel, r'^art/astc-people/people-%s-half\.[0-9a-f]{10}\.astc$' % ward)
            self.assertNotIn(A['img'], MAN['twins'], 'a computer draws the full picture, which has no twin')
            t = read(rel)
            w, h = Image.open(ROOT / A['imgHalf']).size
            # the half picture's own size, so the cells (peopleCells, uPK.z) land on the same texels; linear (the card's
            # shader decodes the colour itself) and premultiplied (the page premultiplies the webp as it uploads it)
            self.assertEqual((t['bw'], t['bh'], t['w'], t['h'], t['srgb'], t['premul']), (4, 4, w, h, 0, 2), rel)
            self.assertEqual((w, h), (A['w'] // 2, A['h'] // 2))
            self.assertEqual(t['levels'], gl_chain(w, h, 4), rel)
            self.assertEqual(t['end'], t['size'], rel)
            # a quarter of the RGBA8 atlas with mips: 3.1 MB on the GPU against 12.5
            self.assertAlmostEqual(sum(t['levels']) / (w * h * 4 * 4 / 3), 0.25, delta=0.002)

    def test_only_the_people_are_premultiplied(self):
        mine = {MAN['twins'][W['atlas']['imgHalf']] for W in PEOPLE['wardrobes'].values()}
        every = set(MAN['twins'].values()) | {p for r in MAN['fronts'].values() for p in r.values()}
        self.assertGreater(len(every), 150)
        for rel in every:
            self.assertEqual(read(rel)['premul'], 2 if rel in mine else 0, rel)

    def test_the_bake_premultiplies_every_level(self):
        # bake_astc.chain with premul: the base is the colour times alpha (the browser's premultiplied upload) and every
        # level the mean of premultiplied values (GL's mips of that upload), never the straight colour's mean; an sRGB
        # picture cannot be premultiplied here
        sys.path.insert(0, str(ROOT))
        try:
            import bake_astc
        finally:
            sys.path.remove(str(ROOT))
        a = np.zeros((4, 8, 4), np.uint8)
        a[..., :3] = (200, 100, 50)
        a[:, 4:, :3] = (10, 220, 90)
        a[..., 3] = np.array([0, 255, 64, 191, 255, 0, 128, 32], np.uint8)[None, :]
        im = Image.fromarray(a)
        straight, pre = bake_astc.chain(im, False), bake_astc.chain(im, False, True)
        self.assertEqual([lv.shape[:2] for lv in pre], [(4, 8), (2, 4), (1, 2), (1, 1)])
        p0 = np.round(a[..., :3].astype(np.float64) * a[..., 3:4] / 255)
        self.assertTrue(np.array_equal(pre[0][..., :3], p0.astype(np.uint8)))
        self.assertTrue(np.array_equal(pre[0][..., 3], a[..., 3]))
        f = a.astype(np.float64) / 255
        f[..., :3] *= f[..., 3:4]
        m1 = (f[0::2, 0::2] + f[0::2, 1::2] + f[1::2, 0::2] + f[1::2, 1::2]) / 4
        self.assertTrue(np.array_equal(pre[1], np.round(m1 * 255).astype(np.uint8)))
        self.assertTrue(np.array_equal(pre[1][..., 3], straight[1][..., 3]), 'the alpha is averaged as it always was')
        self.assertFalse(np.array_equal(pre[1][..., :3], straight[1][..., :3]))
        # the first 2 by 2: a clear column beside a solid one. Premultiplied, the mean is half the solid colour at half
        # coverage, which the card's shader divides back to the solid colour (tx.rgb / tx.a); the straight chain keeps the
        # colour whole at half coverage, which that division would draw twice as bright
        self.assertEqual(pre[1][0, 0].tolist(), [100, 50, 25, 128])
        self.assertEqual(straight[1][0, 0].tolist(), [200, 100, 50, 128])
        with self.assertRaises(SystemExit):
            bake_astc.chain(im, True, True)
        with self.assertRaises(SystemExit):
            bake_astc.chain(im.convert('RGB'), False, True)

    def test_the_app_carries_them(self):
        self.assertIn("'astc-people'", (ROOT.parent / 'app' / 'scripts' / 'art-touch.mjs').read_text())


def cut(s, a, b):
    i = s.index(a)
    return s[i:s.index(b, i)]


@unittest.skipUnless(NODE, 'node is not installed')
class Pick(unittest.TestCase):
    """Round 278 (C9): the page's own ASTC_PICK, ASTC_SF and astcOn lines, cut out and run under Node for every kind of device."""

    @classmethod
    def setUpClass(cls):
        s = (ROOT / 'app.js').read_text()
        body = cut(s, '  const ASTC_PICK = ', '  const ASTC = { loads')
        js = r'''
const IN = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const out = {};
for (const [name, c] of Object.entries(IN.cases)) {
  let asked = 0;
  const gl = { getExtension: (n) => { asked++; return n === 'WEBGL_compressed_texture_astc' && c.ext ? {} : null; } };
  const renderer = { capabilities: { isWebGL2: c.gl2 }, getContext: () => gl };
  const f = new Function('location', 'IN_APP', 'isTouch', 'ASTC_ART', 'renderer', IN.body + '\n  return [ASTC_PICK, astcOn(), astcOn(), ASTC_SF];');
  const [pick, on, again, sf] = f({ search: c.q }, c.app, c.touch, c.art ? { twins: {} } : null, renderer);
  out[name] = { pick, on, again, asked, sf: sf && on };
}
console.log(JSON.stringify(out));
'''
        base = {'q': '', 'app': False, 'touch': True, 'gl2': True, 'ext': True, 'art': True}
        cls.cases = {
            'website phone': {},
            'website phone ?astc=0': {'q': '?astc=0'},
            'website phone ?astc=1': {'q': '?dev=1&astc=1'},
            'website phone ?astc=h4': {'q': '?astc=h4'},
            'app': {'app': True},
            'app ?astc=0': {'app': True, 'q': '?astc=0'},
            'computer': {'touch': False},
            'computer ?astc=1': {'touch': False, 'q': '?astc=1'},
            'phone on WebGL 1': {'gl2': False},
            'phone without the extension': {'ext': False},
            'no manifest': {'art': False},
        }
        r = subprocess.run([NODE, '-e', js], input=json.dumps({'body': body, 'cases': {k: {**base, **v} for k, v in cls.cases.items()}}),
                           capture_output=True, text=True, timeout=60)
        assert r.returncode == 0, r.stderr
        cls.r = json.loads(r.stdout)

    def test_every_phone_that_can_takes_the_twins(self):
        r = self.r
        for k in ('website phone', 'website phone ?astc=1', 'website phone ?astc=h4', 'app'):
            self.assertEqual((r[k]['pick'], r[k]['on'], r[k]['again']), ('h4', True, True), k)
            self.assertEqual(r[k]['asked'], 1, 'the extension is asked for once: ' + k)

    def test_the_storefronts_pair_only_where_it_is_local_or_asked_for(self):
        # the review of C9: the one pair a build step waits for with a deadline (the storefronts', SF_ART_WAIT) is a twin in
        # the app and under ?astc=1 or h4 (the app's path on the website); a website phone keeps the webp there, measured at
        # 1 Mbps: the 3.5 MB of twins came 41.5 s after the request and the step dressed the old boxes
        r = self.r
        for k in ('app', 'website phone ?astc=1', 'website phone ?astc=h4'):
            self.assertTrue(r[k]['sf'], k)
        for k in ('website phone', 'website phone ?astc=0', 'app ?astc=0', 'computer', 'computer ?astc=1', 'phone on WebGL 1',
                  'phone without the extension', 'no manifest'):
            self.assertFalse(r[k]['sf'], k)
        s = (ROOT / 'app.js').read_text()
        pre = cut(s, '  function sfArtPrefetch() {', '  function sfArtLoad() {')
        self.assertIn("    const tw = (src) => (ASTC_SF && astcOn() && ASTC_ART.twins ? ASTC_ART.twins[src] : '');", pre)
        self.assertEqual(s.count('ASTC_SF'), 3)   # made once, read only by the storefronts' prefetch (and named in its comment)

    def test_the_rest_are_as_before(self):
        r = self.r
        for k in ('website phone ?astc=0', 'app ?astc=0'):
            self.assertEqual((r[k]['pick'], r[k]['on'], r[k]['asked']), ('', False, 0), k)
        # a computer, a phone on WebGL 1 and a page without the manifest never ask for the extension; a phone without it asks once
        for k in ('computer', 'computer ?astc=1', 'phone on WebGL 1', 'no manifest'):
            self.assertEqual((r[k]['on'], r[k]['again'], r[k]['asked']), (False, False, 0), k)
        self.assertEqual((r['phone without the extension']['on'], r['phone without the extension']['asked']), (False, 1))


@unittest.skipUnless(NODE, 'node is not installed')
class PeopleLoad(unittest.TestCase):
    """Round 278 (C8): the page's own peopleAtlasLoad, cut out and run under Node, handed a twin as artAstc fills one and the
    half picture as artImage answers it: the twin keeps its own mips and colour, the picture is set up as before, and both
    put the cells on the same texels."""

    @classmethod
    def setUpClass(cls):
        s = (ROOT / 'app.js').read_text()
        cls.fn = s[s.index('  function peopleAtlasLoad(ward) {'):]
        cls.fn = cls.fn[:cls.fn.index('\n  }\n') + 4]
        js = r'''
const IN = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const THREE = { LinearMipmapLinearFilter: 1008, LinearFilter: 1006, Texture: class {
  constructor(image) { this.isTexture = true; this.image = image; this.premultiplyAlpha = false; this.generateMipmaps = true; this.minFilter = 1008; this.anisotropy = 1; this.disposed = 0; }
  dispose() { this.disposed++; } } };
// artAstc's own fill of a twin (the half atlas's 4x4 chain), and the decoded half picture
const twin = () => { const t = new THREE.Texture(); t.isCompressedTexture = true; t.image = { width: 1728, height: 1360 }; t.mipmaps = IN.levels.map((n) => ({ data: { byteLength: n } }));
  t.generateMipmaps = false; t.minFilter = 1008; t.flipY = false; t.needsUpdate = true; return t; };
(async () => {
  const out = {};
  for (const arm of ['twin', 'picture', 'none']) {
    const old = new THREE.Texture({ width: 1, height: 1 });
    const PPL = { uTex: { value: old }, uPK: { value: { z: 0 } }, loading: false, failed: 0, retryAt: 0 };
    const asked = [];
    const artPic = (src) => { asked.push(src); return Promise.resolve(arm === 'twin' ? twin() : arm === 'picture' ? { width: 1728, height: 1360 } : null); };
    const isTouch = true, artSrc = (full, half) => (isTouch && half ? half : full);
    const f = new Function('THREE', 'PPL', 'PEOPLE_ART', 'artPic', 'artSrc', 'renderer', 'anisoOf', 'freeTexOnUpload', 'peopleCells', 'PEOPLE_SHARP', 'performance',
      IN.fn + '\n  return peopleAtlasLoad;')(THREE, PPL, IN.art, artPic, artSrc, { capabilities: { isWebGL2: true } }, (n) => n, (t) => { t.freed = true; return t; }, (w) => 'cells ' + w, false, { now: () => 0 });
    f('cool');
    await new Promise((r) => setTimeout(r, 0));
    const t = PPL.uTex.value;
    out[arm] = { asked, loading: PPL.loading, failed: PPL.failed, oldDisposed: old.disposed, same: t === old, figs: PPL.figs || null, z: PPL.uPK.value.z, atlas: PPL.atlas || null,
      tex: t === old ? null : { premul: t.premultiplyAlpha, gen: t.generateMipmaps, min: t.minFilter, aniso: t.anisotropy, freed: !!t.freed, compressed: !!t.isCompressedTexture } };
  }
  console.log(JSON.stringify(out));
})().catch((e) => { console.error(e); process.exit(1); });
'''
        tw = read(MAN['twins'][PEOPLE['wardrobes']['cool']['atlas']['imgHalf']])
        r = subprocess.run([NODE, '-e', js], input=json.dumps({'fn': cls.fn, 'art': PEOPLE, 'levels': tw['levels']}), capture_output=True, text=True, timeout=60)
        assert r.returncode == 0, r.stderr
        cls.r = json.loads(r.stdout)
        cls.levels = tw['levels']

    def test_the_twin_keeps_its_own_mips_and_colour(self):
        T = self.r['twin']
        self.assertEqual(T['asked'], [PEOPLE['wardrobes']['cool']['atlas']['imgHalf']], 'a phone asks for the half, whose twin artPic finds')
        self.assertEqual(T['tex'], {'premul': False, 'gen': False, 'min': 1008, 'aniso': 4, 'freed': True, 'compressed': True})
        self.assertEqual(T['atlas'], {'ward': 'cool', 'w': 1728, 'h': 1360, 'bytes': sum(self.levels), 'sharp': False, 'half': True, 'astc': True})
        self.assertEqual((T['oldDisposed'], T['loading'], T['failed'], T['figs']), (1, False, 0, 'cells cool'))

    def test_the_picture_is_set_up_as_before(self):
        P = self.r['picture']
        self.assertEqual(P['tex'], {'premul': True, 'gen': True, 'min': 1008, 'aniso': 4, 'freed': True, 'compressed': False})
        self.assertEqual(P['atlas'], {'ward': 'cool', 'w': 1728, 'h': 1360, 'bytes': round(1728 * 1360 * 4 * 4 / 3), 'sharp': False, 'half': True, 'astc': False})
        self.assertEqual(P['oldDisposed'], 1)

    def test_the_cells_land_on_the_same_texels(self):
        self.assertEqual(self.r['twin']['z'], self.r['picture']['z'])
        self.assertGreater(self.r['twin']['z'], 100)

    def test_nothing_came(self):
        N = self.r['none']
        self.assertEqual((N['same'], N['oldDisposed'], N['failed'], N['atlas']), (True, 0, 1, None))

    def test_the_source(self):
        f = self.fn
        self.assertIn('    artPic(artSrc(A.img, A.imgHalf)).then((im) => {\n', f)
        self.assertNotIn('artImage(', f)
        # premultiplyAlpha and generateMipmaps are the picture's alone (a twin brings its own premultiplied colour and mips)
        pic = f[f.index('      if (!tw) {\n'):]
        pic = pic[:pic.index('\n      }\n')]
        for t in ('t.premultiplyAlpha = true;', 't.generateMipmaps = mips;'):
            self.assertIn(t, pic)
            self.assertEqual(f.count(t), 1)


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = (ROOT / 'app.js').read_text()

    def test_every_phone_with_the_extension_a_phone_only(self):
        s = self.src
        # Round 257 (Mike's pick, "4x4, half size"): on in the app, a website phone only with ?astc=1, ?astc=0 refuses.
        # Round 278 (the phone plan's C9, the Dec 2 plan's F3): h4 wherever astcOn can answer yes, the website too
        self.assertIn("const ASTC_PICK = /[?&]astc=0\\b/.test(location.search) ? '' : 'h4';", s)
        on = s[s.index('  const astcOn = () => {'):s.index('  const ASTC = { loads')]
        self.assertIn("if (!ASTC_PICK || !isTouch || typeof ASTC_ART === 'undefined' || !ASTC_ART || !renderer.capabilities.isWebGL2) return false;", on)
        self.assertIn("getExtension('WEBGL_compressed_texture_astc')", on)

    def test_the_twin_fills_the_texture_in_place_and_lets_its_blocks_go(self):
        s = self.src
        i = s.index('  function artAstc(src, tex) {')
        body = s[i:s.index('\n  }\n', i)]
        for t in ('tex.isCompressedTexture = true;', 'tex.flipY = false; tex.generateMipmaps = false;',
                  'THREE.RGBA_ASTC_4x4_Format : THREE.RGBA_ASTC_8x8_Format'):
            self.assertIn(t, body)
        # Round 259: the texture keeps its site's encoding (the container's flag only told the bake how to average the mips)
        self.assertNotIn('encoding', body)
        self.assertIn("if (tex.isCompressedTexture) { tex.mipmaps = []; return; }", s)
        # the fronts take the twin when there is one and the webp otherwise, or when the twin does not come
        self.assertIn('Promise.all(AS ? [loadA(AS[ASTC_PICK], map, S.img, S.imgHalf), loadA(AS.m4, mask, S.mask, S.maskHalf)] : [load(S.img, S.imgHalf, map), load(S.mask, S.maskHalf, mask)])', s)

    def test_artPic_and_artInto(self):
        s = self.src
        pic = s[s.index('  function artPic(src) {'):s.index('  const picTex = ')]
        # a picture the page measures is decoded beside its twin and measured as it always was (Round 260: a baked mean moved
        # the lawn's tone 4 to 6 per cent); the twin's mean is kept once taken, the picture let go
        self.assertIn('if (ASTC_ART.measured && ASTC_ART.measured.indexOf(src) >= 0) {', pic)
        self.assertIn('Promise.all([artAstc(tw, t), artImage(src)])', pic)
        lm = s[s.index('  function linMean(src) {'):]
        lm = lm[:lm.index('\n  }\n')]
        self.assertIn('if (!U.mean && U.pic) { U.mean = linMean(U.pic); U.pic = null; }', lm)
        into = s[s.index('  function artInto(src, tex) {'):]
        into = into[:into.index('\n  }\n')]
        self.assertIn('return tw ? artAstc(tw, tex).then((ok) => (ok ? tex.image : pic())) : pic();', into)
        # every site that makes its own mips leaves a twin's alone
        for t in ('t.generateMipmaps = !t.isCompressedTexture;', 't.generateMipmaps = mips !== false && !t.isCompressedTexture;'):
            self.assertIn(t, s)

    def test_the_measured_pictures_and_the_alpha(self):
        self.assertEqual(MAN['measured'], sorted(MAN['measured']))
        G = json.loads((ROOT / 'ground_art.json').read_text())
        self.assertEqual(set(MAN['measured']), {G[k] for k in ('lawnHalf', 'meadowHalf', 'yardHalf', 'asphaltHalf', 'concreteHalf', 'bricksHalf')})
        for p in MAN['measured']:
            self.assertIn(p, MAN['twins'])
        # a picture with alpha keeps it (the tile masks carry each window's place in its storey there, tsMask.a: Round 259
        # flattened it and Round 260 put it back)
        F = json.loads((ROOT / 'fronts.json').read_text())
        for T in F['tiles'].values():
            b = (ROOT / MAN['twins'][T['mask']]).read_bytes()
            self.assertEqual(b[:4], b'P3DA')
        self.assertIn("a = np.asarray(im.convert('RGBA' if alpha else 'RGB'))", (ROOT / 'bake_astc.py').read_text())

    def test_no_texture_setup_hides_in_a_comment(self):
        # Rounds 260 and 261: a comment dropped into the middle of a line swallowed the rest of it twice (streetTex lost its wrap,
        # encoding and upload; sfTextures its upload, which drew every shopfront black on the picture path). Read with the
        # comments stripped, each maker still sets what it set before
        try:
            from .test_app_art import strip_comments
        except ImportError:
            from test_app_art import strip_comments
        code = strip_comments(self.src)
        def body(start):
            i = code.index(start)
            return code[i:code.index('\n  }', i)] if start.startswith('  function') else code[i:code.index('\n  };', i)]
        st = body('  const streetTex = (im, mirror, name) => {')   # Round 277: each street texture named for __dbg.aniso()
        for t in ('t.wrapS = t.wrapT = mirror ? THREE.MirroredRepeatWrapping : THREE.RepeatWrapping;', 't.encoding = THREE.sRGBEncoding;', 't.needsUpdate = true;'):
            self.assertIn(t, st)
        sf = body('  function sfTextures(im, mk) {')
        for t in ('map.encoding = THREE.sRGBEncoding;', 'map.needsUpdate = true;', 'mask.needsUpdate = true;'):
            self.assertIn(t, sf)
        # and no line that makes a texture from a picture or a twin carries code after its comment
        for line in self.src.split('\n'):
            if ('picTex(' in line or 'artInto(' in line) and '//' in line:
                tail = line.split('//', 1)[1]
                self.assertNotRegex(tail, r'\b\w+\.(needsUpdate|wrapS|encoding|anisotropy|minFilter|generateMipmaps) = ', line.strip())

    def test_the_run_beacons_say_how_many_came(self):
        self.assertIn("if (as) o.as = as; }   // Round 257", self.src)
        b = (ROOT.parent / '.claude' / 'skills' / 'philly3d-capture' / 'scripts' / 'beacons.py').read_text()
        self.assertRegex(b, r"RUN2 = \([^)]*'as'\)")

    def test_the_byte_table_knows_the_blocks(self):
        self.assertIn('0x93B0: 1, 0x93D0: 1, 0x93B7: 0.25, 0x93D7: 0.25 };', self.src)

    def test_the_build_inlines_and_guards_the_manifest(self):
        b = (ROOT / 'build.py').read_text()
        self.assertIn('const("ASTC_ART", text_of("astc_art.json", "null"))', b)
        self.assertIn('"astc_art.json"):', b)


if __name__ == '__main__':
    unittest.main()
