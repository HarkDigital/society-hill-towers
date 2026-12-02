"""Round 277 (the phone plan of Dec 2, Batch 1 item 3; Mike, Nov 30: sharper and more realistic on a phone): anisotropic
filtering, as sampler state alone. No shader text and no program changes, so nothing here reads a shader.

Three changes, every one through anisoSet(texture, name, the level now, the level before):
- a phone's water, venue art and shopfront picture and mask go to 8 (they were held at 4 or 2); the lamp pools are apart
  (below);
- every facade mask takes its picture's level (the house fronts', the tower tiles', the street floors', the town atlas's:
  they sat at 1 beside pictures at 8);
- the ground plane (the streets' textures, the ground art, the flat and the pitched roofs' atlases) goes from 8 to 16.
?aniso=old, read once at boot, puts every level back. The trees', the people's and the pins' atlases never come through
the helper.

What is held here:
- every call of the helper in the page is one of the named sites, with the levels it should hand over;
- the page's own helper, cut out and run under Node for a phone and a computer at every hardware limit, gives the new
  levels by default and, under ?aniso=old, the levels the page had before the round (LEVELS' first pair: read from main's
  source at Round 276, each site's own expression);
- three sets a texture's anisotropy only when it uploads it, and a render target's only when it makes its framebuffers:
  a front set's mask takes its level before either picture loads, and the ASTC loader never touches the level, so a twin
  keeps what its site set;
- the probe lists what came through, lets go of what the page let go of, and is attached with its own statement.

The review of Round 277 added:
- the lamp pools. Their level had never reached the GPU: it was set after the status check that first binds the
  half-float target, and three sets a target's parameters at that bind alone. From none to 8 is not the step the plan
  priced and it changes nothing an eye finds on a phone's map, so it is not on: the page's own lines, run against a model
  of three's target set-up, leave the half-float map with no anisotropy on a phone and a computer, as Round 276's lines
  do, and set it before the bind only under ?aniso=pools (the hatch still wins). The 8-bit fallback's map, which always
  took its level, is a phone's 8 now;
- anisoLive(arm[, only]) sets the GPU's levels while the page runs, for a cost trial on a device. An arm is a boot:
  'old' is the GPU as ?aniso=old boots it, 'new' as the page boots with neither flag, 'pools' as ?aniso=pools boots it,
  texture for texture and from whichever of the three the page booted as, through three's own binding and one
  texParameterf each, with no other GL call and no upload.
"""
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

try:
    from .test_app_art import strip_comments, calls, args
except ImportError:
    from test_app_art import strip_comments, calls, args

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / 'app.js').read_text()
CODE = strip_comments(SRC)

# every call of the helper: the name as the page writes it, the level now, the level before, and how many sites
CALLS = {
    "'street ' + name": ('16', '8', 1),                                           # streetTex: the lane wear, the concrete, the steel, the ballast, the lots
    "'water waves'": ('isTouch ? 8 : Infinity', 'isTouch ? 4 : Infinity', 1),     # makeWaveSlopes: a computer's is the hardware's limit
    "'water ' + name": ('8', 'isTouch ? 4 : 8', 1),                               # the pier deck and the white water
    "'pitched roofs'": ('16', '8', 1),
    "'venue ' + name": ('8', 'isTouch ? 2 : 8', 1),                               # the walls, the seats, the turf, the clay
    "'fronts ' + FR_SETS[s] + ' mask'": ('map.anisotropy', '1', 1),
    "'shopfront map'": ('8', 'isTouch ? 4 : 8', 1),
    "'shopfront mask'": ('isTouch ? 8 : 4', '4', 1),                              # a computer's stays 4 (the spec raised a phone's)
    "'tile ' + kind + ' mask'": ('aniso', '1', 1),
    "'street floor ' + b + ' mask'": ('aniso', '1', 1),
    "srgb ? 'town map' : 'town mask'": ('aniso', 'srgb ? aniso : 1', 1),
    "'ground ' + name": ('16', '8', 3),                                           # the lawn and the meadow, the streets' three, vegTex
    "'ground flat roofs'": ('16', '8', 1),
    "'ground yard'": ('16', '8', 1),
    "'ground painted lawn'": ('16', '8', 1),
    "'lamp pools'": ('8', 'isTouch ? 4 : 8', 2),                                  # before the status check (?aniso=pools), and after the 8-bit fallback
}
# the one call with a fifth argument: the level the GPU holds of a half-float target the status check has already bound,
# in the round's state as in Round 276's (none, which is 1), whatever the texture itself asks for
POOLS_HELD = 'N.half ? 1 : 0'
# each texture's level before Round 277 and now, as (a phone, a computer), where the hardware offers 16; a lesser limit
# clamps every one. The names are the page's, with X, K, B and S standing for a caller's name, a kind, a base and a set
LEVELS = {
    'street X': ((8, 8), (16, 16)),
    'water waves': ((4, 16), (8, 16)),
    'water X': ((4, 8), (8, 8)),
    'pitched roofs': ((8, 8), (16, 16)),
    'venue X': ((2, 8), (8, 8)),
    'fronts S mask': ((1, 1), (8, 8)),
    'shopfront map': ((4, 8), (8, 8)),
    'shopfront mask': ((4, 4), (8, 4)),
    'tile K mask': ((1, 1), (8, 8)),
    'street floor B mask': ((1, 1), (8, 8)),
    'town map': ((8, 8), (8, 8)),
    'town mask': ((1, 1), (8, 8)),
    'ground X': ((8, 8), (16, 16)),
    'ground flat roofs': ((8, 8), (16, 16)),
    'ground yard': ((8, 8), (16, 16)),
    'ground painted lawn': ((8, 8), (16, 16)),
    'lamp pools': ((4, 8), (8, 8)),
}


def cut(s, a, b):
    i = s.index(a)
    return s[i:s.index(b, i)]


def helper():
    """The flag, the registry, the helper and the probe, as the page has them."""
    return cut(SRC, '  const ANISO_OLD = ', '  // ---- the realistic streets')


def site_calls():
    """Every call of anisoSet in the page's code (comments out), as [texture, name, now, was]; the definition is not one."""
    out = [args(c) for c in calls(CODE, 'anisoSet')]
    return [a for a in out if a != ['tex', 'name', 'now', 'was', 'held']]


class Sites(unittest.TestCase):
    def test_the_flag_is_read_once_at_boot(self):
        self.assertIn("  const ANISO_OLD = /[?&]aniso=old\\b/.test(location.search);\n", SRC)
        self.assertEqual(CODE.count('aniso=old'), 1)
        # the helper alone reads the flag (its own line, the pools' constant, the boot's arm, the registry, the level and
        # the probe); the one place whose ORDER it decides, the lamp pools, reads the constant made of it
        self.assertEqual(len(re.findall(r'\bANISO_OLD\b', CODE)), 6)
        self.assertEqual(len(re.findall(r'\bANISO_OLD\b', strip_comments(helper()))), 6)
        self.assertIn("  const ANISO_BOOT = ANISO_OLD ? 'old' : ANISO_POOLS ? 'pools' : 'new';\n", SRC)
        near = strip_comments(cut(SRC, '  function lampNearUpdate() {', '  function lampLightPatch('))
        self.assertNotIn('ANISO_OLD', near)
        # the lamp pools' opt-in, read once beside it, and the hatch wins over it
        self.assertIn("  const ANISO_POOLS = !ANISO_OLD && /[?&]aniso=pools\\b/.test(location.search);\n", SRC)
        self.assertEqual(CODE.count('aniso=pools'), 1)
        self.assertEqual(CODE.count('[?&]aniso='), 2)   # the two reads of the address: no call and no frame tests it again
        self.assertEqual(len(re.findall(r'\bANISO_POOLS\b', CODE)), 5)
        self.assertEqual(len(re.findall(r'\bANISO_POOLS\b', near)), 1)

    def test_every_call_is_a_named_site_with_its_levels(self):
        got = {}
        fifth = []
        for a in site_calls():
            self.assertIn(len(a), (4, 5), a)
            if len(a) == 5:
                fifth.append((a[1], a[4]))
            got.setdefault(a[1], []).append((a[2], a[3]))
        self.assertEqual(fifth, [("'lamp pools'", POOLS_HELD)])
        self.assertEqual(set(got), set(CALLS))
        for name, (now, was, n) in CALLS.items():
            self.assertEqual(got[name], [(now, was)] * n, name)

    def test_the_callers_name_their_textures(self):
        s = SRC
        for call in ("streetTex(im, false, 'lane wear')", "streetTex(im, true, 'concrete')", "streetTex(im, true, 'steel')", "streetTex(im, false, 'ballast')",
                     "streetTex(im, false, 'lot')", "mk(im, 'pier deck')", "mk(im, 'foam')", "venArtTex(ims[0], false, 'walls')", "venArtTex(ims[1], true, 'seats')",
                     "venArtTex(ims[2], true, 'grass')", "venArtTex(ims[3], true, 'clay')", "tex(a, 'lawn')", "tex(b, 'meadow')", "tex(ims[0], 'asphalt')",
                     "tex(ims[1], 'concrete')", "tex(ims[2], 'bricks')", "vegTex(im, true, true, 'park macro')", "vegTex(im, true, true, 'alley')",
                     "vegTex(im, true, true, 'riprap')", "vegTex(S.im, true, true, 'lying snow')", "vegTex(im, true, true, 'canopy ' + want)"):
            self.assertEqual(s.count(call), 1, call)
        # no caller left without a name (a texture named 'ground undefined' would hide another in the probe's list)
        for fn, n in (('streetTex', 3), ('venArtTex', 3), ('vegTex', 4)):
            for a in calls(CODE, fn):
                if a.startswith('im, mirror') or a.startswith('im, repeat') or a.startswith('im, srgb'):
                    continue   # the definition
                self.assertEqual(len(args(a)), n, fn + '(' + a + ')')

    def test_each_site_sets_its_level_through_the_helper_alone(self):
        s = CODE
        bodies = {
            'streetTex': cut(s, '  const streetTex = (im, mirror, name) => {', '\n  };'),
            'makeWaveSlopes': cut(s, '  function makeWaveSlopes(', '\n  }\n'),
            'waterArtLoad': cut(s, '  function waterArtLoad() {', '\n  }\n'),
            'venArtTex': cut(s, '  function venArtTex(', '\n  }\n'),
            'sfTextures': cut(s, '  function sfTextures(im, mk) {', '\n  }\n'),
            'lampNearUpdate': cut(s, '  function lampNearUpdate() {', '  function lampLightPatch('),
            'loadGroundArt': cut(s, '  function loadGroundArt() {', '  let tuftTex = null'),
            'vegTex': cut(s, '  function vegTex(', '\n  }\n'),
        }
        for name, b in bodies.items():
            self.assertIn('anisoSet(', b, name)
            self.assertNotRegex(b, r'\.anisotropy\s*=[^=]', name)
            self.assertNotIn('getMaxAnisotropy', b, name)
        # a mask beside its picture: the picture's own level is the site's as before, the mask's the helper's
        fr = cut(s, '  function frontSetRes(s) {', '  function frontGlobals() {')
        self.assertEqual(re.findall(r'(\w+)\.anisotropy\s*=[^=]', fr), ['map'])
        clad = cut(s, "  step('Cladding the towers'", "  step('Mirroring the city'")
        self.assertEqual(re.findall(r'(\w+)\.anisotropy\s*=[^=]', clad), ['map'])
        self.assertIn("const mask = anisoSet(tex(mk, true), 'tile ' + kind + ' mask', aniso, 1);", clad)
        lay = cut(s, '  async function skinBasesLay(tex, aniso, fetched) {', '\n  }\n')
        self.assertEqual(re.findall(r'(\w+)\.anisotropy\s*=[^=]', lay), ['map'])
        self.assertIn("const mask = anisoSet(tex(mk, !isTouch), 'street floor ' + b + ' mask', aniso, 1);", lay)
        town = cut(s, '  async function townLay(aniso, got) {', '  function townProbe() {')
        self.assertNotRegex(town, r'\.anisotropy\s*=[^=]')
        self.assertIn("if (srgb) t.encoding = THREE.sRGBEncoding;\n        anisoSet(t, srgb ? 'town map' : 'town mask', aniso, srgb ? aniso : 1);", town)
        # the pitched roofs' atlas and the painted lawn: their makers' 8 stands for the makers' other callers (the walls' and
        # the snow's atlases at 4; the leaf sprite, a tree card's), and the caller raises its own
        self.assertIn("U.uPitchArt.value = anisoSet(wallArtTex(im, 8), 'pitched roofs', 16, 8);", s)
        self.assertIn("return anisoSet(texOf(c, true), 'ground painted lawn', 16, 8);", cut(s, '  function paintGrassTex(W) {', '  function paintTuftTex('))
        self.assertIn('const t = texOf(c, true); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;', cut(s, '  function paintLeafTex(W) {', '\n  }\n'))
        self.assertIn('U.uWallArt.value = wallArtTex(im, 4);', s)
        self.assertIn('const t = wallArtTex(im, 4); t.wrapS = t.wrapT = THREE.RepeatWrapping;', s)

    def test_the_level_is_set_before_the_first_upload(self):
        # the lamp pools: three makes a target's framebuffers the first time it is bound and sets its texture's parameters
        # only then, so ?aniso=pools sets the level before the status check binds the half-float target; the call after
        # the check is the 8-bit fallback's (a new target, not yet bound) and otherwise the place it always was (Pools,
        # below, runs these lines)
        near = cut(SRC, '  function lampNearUpdate() {', '  function lampLightPatch(')
        first = "      if (ANISO_POOLS) anisoSet(N.rt.texture, 'lamp pools', 8, isTouch ? 4 : 8);\n"
        last = "      anisoSet(N.rt.texture, 'lamp pools', 8, isTouch ? 4 : 8, " + POOLS_HELD + ");\n"
        self.assertLess(near.index('N.rt = mk(N.half);'), near.index(first))
        self.assertLess(near.index(first), near.index('renderer.setRenderTarget(N.rt);'))
        self.assertLess(near.index('if (!done) { N.rt.dispose(); N.half = false; N.rt = mk(false); }'), near.index(last))
        self.assertLess(near.index(last), near.index('U.uLampNear.value = N.rt.texture;'))
        self.assertEqual(near.count('setRenderTarget(N.rt)'), 2)   # the check's, and the draw's (after the level, either way)
        # a front set's mask before either picture is asked for
        fr = cut(SRC, '  function frontSetRes(s) {', '  function frontGlobals() {')
        self.assertLess(fr.index("anisoSet(mask, 'fronts ' + FR_SETS[s] + ' mask', map.anisotropy, 1);"), fr.index('Promise.all(AS ? [loadA('))
        self.assertLess(fr.index('map.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy() || 1);'), fr.index("anisoSet(mask, 'fronts '"))
        # an ASTC twin keeps the level its site set: the loader fills the Texture in place and never touches it
        astc = cut(SRC, '  function artAstc(src, tex) {', '\n  }\n')
        self.assertNotIn('anisotropy', astc)
        self.assertIn('tex.minFilter = THREE.LinearMipmapLinearFilter;', astc)   # trilinear, or three would skip the anisotropy
        # and no call hides behind a comment on a line that makes a texture (tests/test_astc.py holds the general rule)
        for line in SRC.split('\n'):
            if 'anisoSet(' in line and '//' in line and not line.lstrip().startswith('//'):
                self.assertNotIn('anisoSet(', line.split('//', 1)[1], line.strip())

    def test_the_probe_is_attached_with_its_own_statement(self):
        frame = cut(SRC, '  function facadeFrame() {', '\n  }\n')
        self.assertIn('if (window.__dbg && !window.__dbg.aniso) window.__dbg.aniso = anisoProbe;', frame)
        self.assertEqual(SRC.count('window.__dbg.aniso'), 2)
        big = cut(SRC, '      window.__dbg = {', '\n')
        self.assertNotIn('aniso', big)   # the one line nine branches of this round would collide on


@unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
class Levels(unittest.TestCase):
    def node(self, js):
        r = subprocess.run(['node', '-e', js], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        return json.loads(r.stdout)

    def test_the_new_levels_and_the_hatch(self):
        rows = sorted({(a[1], a[2], a[3]) for a in site_calls()})
        self.assertEqual(len(rows), len(CALLS))
        js = '''
const out = [];
for (const cap of [16, 8, 4, 2, 0]) for (const search of ['', '?aniso=old', '?dev=1&aniso=old&dpr=1.6', '?aniso=older', '?xaniso=old']) for (const isTouch of [true, false]) {
  const location = { search }, renderer = { capabilities: { getMaxAnisotropy: () => cap } };
  ''' + helper() + '''
  for (const srgb of [true, false]) {
    const aniso = Math.min(8, cap || 1), map = { anisotropy: aniso }, name = 'X', kind = 'K', b = 'B', FR_SETS = ['S'], s = 0;
    const rows = [''' + ', '.join('[() => (%s), () => (%s), () => (%s)]' % r for r in rows) + '''];
    for (const [nm, now, was] of rows) { const t = anisoSet({}, nm(), now(), was()); out.push([cap, search, isTouch, nm(), t.anisotropy]); }
  }
  out.push([cap, search, isTouch, '#', ANISO.tex.size, ANISO.old, ANISO.cap]);
}
console.log(JSON.stringify(out));
'''
        got = self.node(js)
        seen = set()
        for row in got:
            cap, search, touch, name = row[:4]
            old = 'aniso=old' in search and 'older' not in search and 'xaniso' not in search
            if name == '#':
                self.assertEqual(row[4:], [len(LEVELS), old, cap or 1], row)   # one entry a name, the flag, the limit (1 with no extension)
                continue
            before, now = LEVELS[name]
            want = min((before if old else now)[0 if touch else 1], cap or 1)
            self.assertEqual(row[4], want, row)
            seen.add(name)
        self.assertEqual(seen, set(LEVELS))

    def test_the_probe_lists_what_came_through_and_lets_go(self):
        js = '''
const location = { search: '' }, isTouch = true;
const renderer = { capabilities: { getMaxAnisotropy: () => 16 }, properties: { get: (t) => t.props } };
class WeakRef { constructor(t) { this.t = t; } deref() { return this.t.gone ? undefined : this.t; } }
''' + helper() + '''
const up = { props: { __webglTexture: {}, __currentAnisotropy: 16 } }, mask = { props: { __webglTexture: {}, __currentAnisotropy: 8 } };
const fresh = { props: {} }, plain = { props: { __webglTexture: {} } }, dropped = { props: {} };
anisoSet(up, 'ground lawn', 16, 8); anisoSet(mask, 'fronts row mask', 8, 1); anisoSet(fresh, 'venue walls', 8, 2);
anisoSet(plain, 'water waves', 1, 1); anisoSet(dropped, 'fronts shop mask', 8, 1);
const a = anisoProbe();
dropped.gone = true;
const b = anisoProbe();
anisoSet(mask, 'fronts row mask', 8, 1);   // a set made again takes its name's place
console.log(JSON.stringify({ a, b, size: ANISO.tex.size }));
'''
        o = self.node(js)
        self.assertEqual({k: o['a'][k] for k in ('old', 'cap', 'touch', 'n')}, {'old': False, 'cap': 16, 'touch': True, 'n': 5})
        by = {e['name']: e for e in o['a']['list']}
        self.assertEqual(by['ground lawn'], {'name': 'ground lawn', 'a': 16, 'was': 8, 'gpu': 16})
        self.assertEqual(by['fronts row mask'], {'name': 'fronts row mask', 'a': 8, 'was': 1, 'gpu': 8})
        self.assertEqual(by['venue walls']['gpu'], None)    # not uploaded yet
        self.assertEqual(by['water waves']['gpu'], 1)       # uploaded with no anisotropy set
        self.assertEqual(o['b']['n'], 4)                    # the dropped set's mask is gone from the list, and from the registry
        self.assertNotIn('fronts shop mask', [e['name'] for e in o['b']['list']])
        self.assertEqual(o['size'], 4)


# Round 276's own order in lampNearUpdate, word for word: the level assigned AFTER the status check had bound the target
ROUND_276_POOLS = """
      N.rt = mk(N.half);
      if (N.half) {
        const r0 = renderer.getRenderTarget(), gl = renderer.getContext();
        renderer.setRenderTarget(N.rt);
        const done = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE;
        renderer.setRenderTarget(r0);
        if (!done) { N.rt.dispose(); N.half = false; N.rt = mk(false); }
      }
      N.store = N.half ? 1 : 0.12;
      N.rt.texture.anisotropy = Math.min(isTouch ? 4 : 8, renderer.capabilities.getMaxAnisotropy());   // a pool seen down the street stays a pool
"""

# a model of what three r149 does with a texture's anisotropy (setTextureParameters, read from the vendored build): it is
# handed to the GPU when the texture is uploaded, or for a render target's texture when the target is first bound, only
# under a filter that blends the mips, and only when the level is over 1 or one was handed before. The context refuses
# every call but the two a live flip may make, and those outside the live phase
MODEL = r"""
const THREE = { NearestFilter: 1003, NearestMipmapLinearFilter: 1005, LinearFilter: 1006, LinearMipmapLinearFilter: 1008 };
function world(cap, search, isTouch, half, pools276) {
  const location = { search };
  const setParams = (t) => {
    if (cap <= 0 || t.magFilter === THREE.NearestFilter) return;
    if (t.minFilter !== THREE.NearestMipmapLinearFilter && t.minFilter !== THREE.LinearMipmapLinearFilter) return;
    if (t.anisotropy > 1 || t.props.__currentAnisotropy) { t.props.__webglTexture.level = Math.min(t.anisotropy, cap); t.props.__currentAnisotropy = t.anisotropy; }
  };
  const upload = (t) => { if (!t.props.__webglTexture) t.props.__webglTexture = { level: 1 }; setParams(t); };
  const tex = (min) => ({ anisotropy: 1, minFilter: min || THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, props: {} });
  let phase = 'boot', bound = null, target = null;
  const glCalls = [];
  const gl = new Proxy({ TEXTURE_2D: 3553, FRAMEBUFFER: 36160, FRAMEBUFFER_COMPLETE: 36053,
    checkFramebufferStatus: () => { if (phase !== 'boot') throw new Error('a status check outside the boot'); return target && target.half && half === 'ok' ? 36053 : 0; },
    texParameterf: (type, pname, v) => { if (phase !== 'live' || type !== 3553 || pname !== 34046 || !bound) throw new Error('texParameterf out of place'); bound.level = v; glCalls.push('param'); } },
    { get(o, k) { if (k in o) return o[k]; throw new Error('gl.' + String(k) + ' is not a call this may make'); } });
  const renderer = { capabilities: { isWebGL2: true, getMaxAnisotropy: () => cap }, properties: { get: (t) => t.props },
    extensions: { has: (n) => (n === 'EXT_texture_filter_anisotropic' ? cap > 0 : half !== 'none'), get: (n) => { if (n !== 'EXT_texture_filter_anisotropic' || cap <= 0) throw new Error('extension ' + n); return { TEXTURE_MAX_ANISOTROPY_EXT: 34046 }; } },
    getContext: () => gl, getRenderTarget: () => target,
    setRenderTarget: (rt) => { target = rt; if (rt && !rt.made) { rt.made = true; upload(rt.texture); } },
    state: { bindTexture: (type, w) => { if (phase !== 'live' || type !== 3553 || !w) throw new Error('bindTexture out of place'); bound = w; glCalls.push('bind'); }, unbindTexture: () => { bound = null; glCalls.push('unbind'); } } };
  //HELPER//
  const made = {};
  const site = (nm, now, was) => { const t = tex(); anisoSet(t, nm, now, was); made[nm] = t; };
  { const aniso = Math.min(8, cap || 1), map = { anisotropy: aniso }, name = 'X', kind = 'K', b = 'B', FR_SETS = ['S'], s = 0;
    for (const srgb of [true, false]) { //ROWS// } }
  // the lamp pools, by the page's own lines (or Round 276's), then the draw's bind
  const N = { half: half !== 'none', rt: null }, mk = (h) => ({ half: h, texture: tex(), made: false, dispose() { this.texture.props = {}; } });
  if (pools276) { //POOLS276// } else { //POOLS// }
  renderer.setRenderTarget(N.rt); renderer.setRenderTarget(null);
  made['lamp pools'] = N.rt.texture;
  // the pictures and maps come up
  const late = tex(), flat = tex(THREE.LinearFilter);
  anisoSet(late, 'venue late', 8, isTouch ? 2 : 8); anisoSet(flat, 'ground flat', 16, 8);   // one not uploaded yet, one that blends no mips
  for (const nm in made) if (nm !== 'lamp pools') upload(made[nm]);
  upload(flat); made['ground flat'] = flat;
  const gpu = () => { const o = {}; for (const nm in made) o[nm] = made[nm].props.__webglTexture.level; return o; };
  const js = () => { const o = {}; for (const nm in made) o[nm] = made[nm].anisotropy; o['venue late'] = late.anisotropy; return o; };
  return { gpu, js, late, upload, glCalls, live: (f) => { phase = 'live'; try { return f(anisoLive, anisoProbe); } finally { phase = 'boot'; } }, pools: pools276 ? null : ANISO_POOLS, half: N.half };
}
"""


def model(body):
    """MODEL with the page's helper, every site's call (the town's two names from its one line) and the lamp pools' lines."""
    rows = sorted({(a[1], a[2], a[3]) for a in site_calls() if a[1] != "'lamp pools'"})
    calls_js = ' '.join('if (srgb || %s) site(%s, %s, %s);' % ('true' if 'srgb' in r[0] else 'false', r[0], r[1], r[2]) for r in rows)
    near = cut(SRC, '  function lampNearUpdate() {', '  function lampLightPatch(')
    pools = near[near.index('      N.rt = mk(N.half);'):near.index('      N.cam = new THREE.OrthographicCamera')]
    js = MODEL.replace('//HELPER//', helper()).replace('//ROWS//', calls_js).replace('//POOLS276//', ROUND_276_POOLS).replace('//POOLS//', pools)
    return js + body


@unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
class Pools(unittest.TestCase):
    """The lamp pools' level on the GPU, by the page's own lines against the model of three's target set-up."""
    def node(self, js):
        r = subprocess.run(['node', '-e', js], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-3000:])
        return json.loads(r.stdout)

    def test_round_276s_unless_asked_for(self):
        got = self.node(model("""
const out = [];
for (const cap of [16, 8, 4, 2, 0]) for (const isTouch of [true, false]) for (const half of ['ok', 'fails', 'none']) {
  const W = { now: world(cap, '?dev=1', isTouch, half, false), old: world(cap, '?dev=1&aniso=old', isTouch, half, false), ask: world(cap, '?aniso=pools&dev=1', isTouch, half, false),
    both: world(cap, '?aniso=pools&aniso=old', isTouch, half, false), near: world(cap, '?aniso=poolside&xaniso=pools', isTouch, half, false), was: world(cap, '', isTouch, half, true) };
  const row = { cap, isTouch, half, stillHalf: W.now.half };
  for (const k in W) { row[k] = W[k].gpu()['lamp pools']; row[k + 'Js'] = W[k].js()['lamp pools']; row[k + 'On'] = W[k].pools; }
  out.push(row);
}
console.log(JSON.stringify(out));
"""))
        self.assertEqual(len(got), 30)
        for r in got:
            cap, touch, half = r['cap'], r['isTouch'], r['half']
            lim = lambda v: min(v, cap) if cap > 0 else 1
            self.assertEqual(r['stillHalf'], half == 'ok', r)
            self.assertEqual([r[k + 'On'] for k in ('now', 'old', 'ask', 'both', 'near')], [False, False, True, False, False], r)
            # Round 276: the half-float map never had a level (the check bound it first); the 8-bit map had the device's own
            self.assertEqual(r['was'], 1 if half == 'ok' else lim(4 if touch else 8), r)
            # under ?aniso=old the GPU holds what Round 276's lines gave it, whatever else is asked for
            self.assertEqual((r['old'], r['both']), (r['was'], r['was']), r)
            # by default the half-float map is read exactly as Round 276 read it, on a phone and on a computer; the 8-bit
            # map, which always took its level, is a phone's 8 now
            self.assertEqual(r['now'], 1 if half == 'ok' else lim(8), r)
            self.assertEqual(r['near'], r['now'], r)
            if half == 'ok' or not touch:
                self.assertEqual(r['now'], r['was'], r)
            # ?aniso=pools: the level is set before the bind, and the GPU holds 8 whichever map it is
            self.assertEqual(r['ask'], lim(8), r)
            # and the level the page keeps on the texture is the device's own either way (what the probe's `a` reads)
            self.assertEqual((r['nowJs'], r['askJs']), (min(8, cap or 1),) * 2, r)
            self.assertEqual(r['oldJs'], min(4 if touch else 8, cap or 1), r)
            if cap > 0:
                self.assertEqual(r['oldJs'], r['wasJs'], r)


@unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
class Live(unittest.TestCase):
    """anisoLive: the GPU's levels set while the page runs, for a cost trial's switch."""
    def node(self, js):
        r = subprocess.run(['node', '-e', js], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-3000:])
        return json.loads(r.stdout)

    def test_an_arm_is_a_boot(self):
        got = self.node(model("""
const BOOT = { old: '?aniso=old', new: '', pools: '?aniso=pools' }, out = [];
for (const cap of [16, 8, 4, 2]) for (const isTouch of [true, false]) for (const half of ['ok', 'fails', 'none']) {
  const ref = {}; for (const k in BOOT) ref[k] = world(cap, BOOT[k], isTouch, half, false).gpu();
  const row = { cap, isTouch, half, ref, arms: {}, walk: {} };
  // every arm from every boot, each on a page of its own
  for (const from in BOOT) for (const arm in BOOT) { const w = world(cap, BOOT[from], isTouch, half, false); const n = w.live((f) => f(arm)); row.arms[from + '>' + arm] = { n, gpu: w.gpu(), calls: w.glCalls.splice(0) }; }
  // and one page walked through them all, there and back
  for (const from in BOOT) { const w = world(cap, BOOT[from], isTouch, half, false), seq = [];
    for (const arm of ['old', 'old', 'pools', 'new', 'old', 'new', 'pools', from]) { const n = w.live((f) => f(arm)); seq.push([arm, n, JSON.stringify(w.gpu()) === JSON.stringify(ref[arm])]); }
    row.walk[from] = { seq, calls: w.glCalls.filter((c) => c === 'param').length }; }
  out.push(row);
}
console.log(JSON.stringify(out));
"""))
        self.assertEqual(len(got), 24)
        for r in got:
            tag = (r['cap'], r['isTouch'], r['half'])
            cap, touch = r['cap'], r['isTouch']
            ref = r['ref']
            for key, a in r['arms'].items():
                frm, arm = key.split('>')
                self.assertEqual(a['gpu'], ref[arm], (tag, key))                      # the GPU as that boot leaves it, texture for texture
                differ = sorted(k for k in ref[frm] if ref[frm][k] != ref[arm][k])
                self.assertEqual(a['n'], len(differ), (tag, key))                     # one call a texture whose level differs, and no other
                self.assertEqual(a['calls'], ['bind', 'param'] * a['n'] + (['unbind'] if a['n'] else []), (tag, key))
            for frm, w in r['walk'].items():
                self.assertTrue(all(ok for _, _, ok in w['seq']), (tag, frm, w['seq']))
                self.assertEqual(w['seq'][1][1], 0, (tag, frm))                       # asked again, nothing to do
                self.assertEqual(sum(n for _, n, _ in w['seq']), w['calls'], (tag, frm))
            # what the arms differ by. 'pools' against 'new': the one texture, and only where its map is the half-float one
            moved = ['lamp pools'] if r['half'] == 'ok' and cap > 1 else []
            self.assertEqual(sorted(k for k in ref['new'] if ref['new'][k] != ref['pools'][k]), moved, tag)
            if cap >= 16:
                # 'new' against 'old' where the hardware offers 16: the masks and the ground plane on every device, and on a
                # phone the water, the venues and the shopfronts as well; the lamp pools only where the map is the 8-bit one
                names = {'fronts S mask', 'tile K mask', 'street floor B mask', 'town mask', 'street X', 'ground X', 'ground flat roofs', 'ground yard', 'ground painted lawn', 'pitched roofs'}
                if touch:
                    names |= {'water waves', 'water X', 'venue X', 'shopfront map', 'shopfront mask'}
                    if r['half'] != 'ok':
                        names.add('lamp pools')
                self.assertEqual({k for k in ref['new'] if ref['new'][k] != ref['old'][k]}, names, tag)
            # one that blends no mips is handed nothing by three, and nothing by any arm
            self.assertEqual({a['gpu']['ground flat'] for a in r['arms'].values()}, {1}, tag)

    def test_a_texture_that_comes_up_during_an_arm(self):
        got = self.node(model("""
const out = [];
for (const cap of [16, 4]) for (const isTouch of [true, false]) {
  const w = world(cap, '', isTouch, 'ok', false), hatch = world(cap, '?aniso=old', isTouch, 'ok', false);
  w.live((f) => f('old')); const oldJs = w.js();
  w.upload(w.late); const lateOld = w.late.props.__webglTexture.level;
  const n = w.live((f) => f('new')), lateNew = w.late.props.__webglTexture.level, backJs = w.js();
  out.push({ cap, isTouch, lateOld, lateNew, oldJs, backJs, hatchJs: hatch.js(), bootJs: world(cap, '', isTouch, 'ok', false).js() });
}
console.log(JSON.stringify(out));
"""))
        for r in got:
            cap, touch = r['cap'], r['isTouch']
            # three uploads it at the arm's level, and it goes back with the rest
            self.assertEqual((r['lateOld'], r['lateNew']), (min(2 if touch else 8, cap), min(8, cap)), r)
            # because the levels the page keeps on its textures follow the arm; a bound half-float target's own is never
            # read again by three, and stays the device's
            for k in r['oldJs']:
                if k == 'lamp pools':
                    self.assertEqual(r['oldJs'][k], r['bootJs'][k], k)
                elif k != 'ground flat':
                    self.assertEqual(r['oldJs'][k], r['hatchJs'][k], k)
            self.assertEqual(r['backJs'], r['bootJs'])

    def test_a_part_alone_and_the_probe(self):
        got = self.node(model("""
const w = world(16, '', true, 'ok', false), boot = w.gpu();
const row = (p) => p.list.find((e) => e.name === 'lamp pools');
const p0 = w.live((f, probe) => probe());
const n = w.live((f) => f('pools')), part = w.gpu(), calls = w.glCalls.splice(0);
const p1 = w.live((f, probe) => probe());
const p2 = w.live((f, probe) => probe('new')), back = w.gpu();
const p3 = w.live((f, probe) => probe('old', 'mask')), masks = w.gpu();
const p4 = w.live((f, probe) => probe('old', /^(street|ground|pitched)/)), both = w.gpu();
const p5 = w.live((f, probe) => probe('new', 'mask'));
const p6 = w.live((f, probe) => probe('new'));
const p7 = w.live((f, probe) => probe('older'));
const names = (g) => Object.keys(boot).filter((k) => boot[k] !== g[k]).sort();
const h = world(16, '?aniso=old', true, 'ok', false), h0 = h.live((f, probe) => probe()), h1 = h.live((f, probe) => probe('new')), h2 = h.live((f, probe) => probe('old'));
const q = world(16, '?aniso=pools', false, 'ok', false), q0 = q.live((f, probe) => probe()), q1 = q.live((f, probe) => probe('new'));
console.log(JSON.stringify({ n, calls, moved: names(part), part: part['lamp pools'], back: back['lamp pools'],
  p0: { boot: p0.boot, live: p0.live, flipped: p0.flipped, pools: p0.pools, row: row(p0) }, p1: { live: p1.live, flipped: p1.flipped, row: row(p1) }, p2: { live: p2.live, flipped: p2.flipped, row: row(p2) },
  p3: { live: p3.live, flipped: p3.flipped, moved: names(masks) }, p4: { live: p4.live, flipped: p4.flipped, moved: names(both) }, p5: { live: p5.live, flipped: p5.flipped },
  p6: { live: p6.live, flipped: p6.flipped }, p7: { live: p7.live, flipped: p7.flipped }, same: JSON.stringify(w.gpu()) === JSON.stringify(boot),
  h: [h0.boot, h0.old, h0.live, row(h0), h1.flipped, h1.live, h2.flipped, h2.live], q: [q0.boot, q0.pools, q0.live, row(q0), q1.flipped, q1.live, row(q1)] }));
"""))
        # the probe: the pools' row says what the GPU holds (gpu) and held before the round (had), whatever `was` says;
        # as booted it holds none, as Round 276's did
        self.assertEqual(got['p0'], {'boot': 'new', 'live': 0, 'flipped': None, 'pools': False, 'row': {'name': 'lamp pools', 'a': 8, 'was': 4, 'gpu': 1, 'had': 1}})
        self.assertEqual((got['n'], got['calls'], got['moved']), (1, ['bind', 'param', 'unbind'], ['lamp pools']))
        self.assertEqual((got['part'], got['back']), (8, 1))
        self.assertEqual(got['p1'], {'live': 1, 'flipped': None, 'row': {'name': 'lamp pools', 'a': 8, 'was': 4, 'gpu': 8, 'had': 1}})
        self.assertEqual(got['p2'], {'live': 0, 'flipped': 1, 'row': {'name': 'lamp pools', 'a': 8, 'was': 4, 'gpu': 1, 'had': 1}})
        # a part by a word in its name, or by a pattern: the masks alone, then the ground plane with them
        masks = ['fronts S mask', 'shopfront mask', 'street floor B mask', 'tile K mask', 'town mask']
        ground = ['ground X', 'ground flat roofs', 'ground painted lawn', 'ground yard', 'pitched roofs', 'street X']
        self.assertEqual(got['p3'], {'live': 5, 'flipped': 5, 'moved': masks})
        self.assertEqual(got['p4'], {'live': 11, 'flipped': 6, 'moved': sorted(masks + ground)})
        self.assertEqual(got['p5'], {'live': 6, 'flipped': 5})
        self.assertEqual(got['p6'], {'live': 0, 'flipped': 6})
        self.assertEqual(got['p7'], {'live': 0, 'flipped': None})   # an arm it does not know sets nothing
        self.assertTrue(got['same'])
        # from the hatch's boot the round's levels can be tried and put back: 15 calls for the 15 textures on the GPU whose
        # level the round moved, and a 16th held off its boot's level, the one not uploaded yet (not the town's picture,
        # which the round left alone, nor the bound target, nor the one that blends no mips)
        self.assertEqual(got['h'], ['old', True, 0, {'name': 'lamp pools', 'a': 4, 'was': 4, 'gpu': 1, 'had': 1}, 15, 16, 15, 0])
        # and a page booted with ?aniso=pools holds the pools' 8 (a computer's here), which 'new' takes away
        self.assertEqual(got['q'], ['pools', True, 0, {'name': 'lamp pools', 'a': 8, 'was': 8, 'gpu': 8, 'had': 1}, 1, 1, {'name': 'lamp pools', 'a': 8, 'was': 8, 'gpu': 1, 'had': 1}])

    def test_nothing_without_the_extension(self):
        got = self.node(model("""
const out = [];
for (const search of ['', '?aniso=pools', '?aniso=old']) for (const isTouch of [true, false]) {
  const w = world(0, search, isTouch, 'ok', false), boot = w.gpu();
  const n = [w.live((f) => f('old')), w.live((f) => f('new')), w.live((f) => f('pools')), w.live((f) => f('old', /pools/))];
  out.push({ n, calls: w.glCalls.length, same: JSON.stringify(w.gpu()) === JSON.stringify(boot) });
}
console.log(JSON.stringify(out));
"""))
        self.assertEqual(len(got), 6)
        for r in got:
            self.assertEqual(r, {'n': [0, 0, 0, 0], 'calls': 0, 'same': True})

    def test_it_is_sampler_state_alone(self):
        live = strip_comments(cut(SRC, '  function anisoLive(arm, only) {', '\n  }\n'))
        # three's own binding (its cache stays true), one parameter a texture, and nothing that uploads, compiles or waits
        self.assertEqual(live.count('renderer.state.bindTexture(gl.TEXTURE_2D, p.__webglTexture);'), 1)
        self.assertEqual(live.count('gl.texParameterf(gl.TEXTURE_2D, ext.TEXTURE_MAX_ANISOTROPY_EXT, a);'), 1)
        self.assertEqual(live.count('if (n) renderer.state.unbindTexture();'), 1)
        self.assertEqual(re.findall(r'\bgl\.(\w+)\(', live), ['texParameterf'])
        for word in ('needsUpdate', 'resetState', 'getParameter', 'getError', 'finish', 'readPixels', 'fenceSync', 'clientWaitSync', 'getExtension', 'dispose', 'version'):
            self.assertNotIn(word, live, word)
        self.assertIn("if (!X.has('EXT_texture_filter_anisotropic')) return 0;", live)
        # three's rule in its own terms: no anisotropy for a texture that does not blend its mips
        self.assertIn('if (t.magFilter === THREE.NearestFilter || (t.minFilter !== THREE.LinearMipmapLinearFilter && t.minFilter !== THREE.NearestMipmapLinearFilter)) continue;', live)
        three = (ROOT / 'three.min.js').read_text()
        self.assertEqual(three.count('__currentAnisotropy'), 2)   # where three checks it and where it writes it: one statement
        self.assertIn('.anisotropy>1||', three)
        # nothing in the page calls it but the probe and the cost trial's two switches (the merge: ABTRIAL's `aniso` and
        # `anisopools`, the callers it was written for), each of which puts the boot's own levels back
        self.assertEqual(len(calls(CODE, 'anisoLive')), 6)   # the definition, the probe's, and two a switch
        self.assertIn("    aniso: { live: () => ANISO.cap > 1, off() { anisoLive(ANISO_BOOT === 'old' ? 'new' : 'old'); }, on() { anisoLive(ANISO_BOOT); } },", SRC)
        self.assertIn("off() { anisoLive('pools'); }, on() { anisoLive('new'); } },", SRC)
        self.assertIn("const flipped = arm === 'old' || arm === 'new' || arm === 'pools' ? anisoLive(arm,", cut(SRC, '  function anisoProbe(arm, only) {', '\n  }\n'))


if __name__ == '__main__':
    unittest.main()
