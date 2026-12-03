"""Round 279 (the phone plan's F3, market:growth rank 1): the landing page and the phone routing.

landing.html is a light static page (a 25 s portrait flyover, a headline, the App Store button and "Open the 3D city")
that a website phone or a phone in an app's own browser is sent to by the city page's FIRST script (template.html), which
stays off until the App Store listing exists: LANDING_ON is false, in one place, and ?landing=1 previews it. These hold:
- the budget: the page, its video and its poster under build.py's LANDING_MAX, itself under the plan's 3 MB; the video is
  a 20 to 30 s portrait H.264 file with its index first and no sound track;
- no request leaves the site but Google's tag, by app.js's rule (GA_ID && ON_SITE, run here on both sides) plus one of the
  landing page's own, never with ?dev=1;
- the routing: off by default, the switch in one place, the first script ahead of every blob (the hud2 class script is the
  second), never the app, the installed web app, a computer, a tablet or another host, the query and hash carried to the
  landing page and back again, and the real referrer (origin and path) handed on to Google's config and cleared;
- the film: never started, fetched or counted while the stylesheet hides it, a refused autoplay leaves the big play button
  and counts nothing until a tap, and no play button shows without JavaScript;
- build.py's check and the deploy's grep, run on pages of their own: every art/landing/ reference, whatever its extension;
- bake_landing.py rewrites the page before it prunes the old pair;
- the flag is on the label memo's allow-list and Copy Link strips it;
- no em dash or middot in what it says; the OpenStreetMap credit and the privacy policy are on it;
- the deploy ships it and checks it, and its art, live; the app never carries the video (art-touch.mjs's SITE_ONLY)."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import art_files  # noqa: E402
from test_ui_separators import BANNED, Strings  # noqa: E402

NODE = shutil.which('node')
LANDING = ROOT / 'landing.html'
OSM_LINK = '<a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>'
PHONE_UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 19_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/19.1 Mobile/15E148 Safari/604.1'
DESK_UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36'


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def landing_art(html=None):
    """Every art/landing/ reference, quoted or not, whatever its extension (build.py's own rule)."""
    return sorted(set(re.findall(r"art/landing/[^\s\"'<>()]+", html if html is not None else LANDING.read_text())))


def build_block():
    """build.py's landing check as it stands, from LANDING_MAX to the </script> check: it reads only re, sys, ROOT, path_of."""
    b = read('build.py')
    return b[b.index('LANDING_MAX = '):b.index('# </script> inside embedded JS strings')]


def run_build_check(html, art=None, cap=None):
    """build.py's block against a landing page of its own in a scratch folder: (None, bytes, art) or (the FATAL, None, None)."""
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / 'art' / 'landing').mkdir(parents=True)
        for p in (art if art is not None else landing_art()):
            if (ROOT / p).exists():
                shutil.copy(ROOT / p, root / p)
        (root / 'landing.html').write_text(html, encoding='utf-8')
        src = build_block()
        if cap is not None:
            src = re.sub(r'^LANDING_MAX = [\d_]+$', 'LANDING_MAX = %d' % cap, src, count=1, flags=re.M)
        ns = {'re': re, 'sys': sys, 'ROOT': root, 'path_of': lambda n: (root / n) if (root / n).exists() else None}
        try:
            exec(compile(src, 'build.py (landing check)', 'exec'), ns)
        except SystemExit as e:
            return str(e), None, None
        return None, ns['LANDING_BYTES'], ns['_landing_art']


def deploy_grep(html):
    """The deploy's own LANDING_ART line, run by /bin/sh over a page of its own."""
    line = re.search(r"^LANDING_ART=\$\(grep .*\)$", read('deploy_philly3d.sh'), re.M).group(0)
    with tempfile.TemporaryDirectory() as d:
        Path(d, 'landing.html').write_text(html, encoding='utf-8')
        r = subprocess.run(['/bin/sh', '-c', line + '\nprintf "%s\\n" $LANDING_ART'], capture_output=True, text=True, env=dict(os.environ, TMP=d), timeout=30)
        assert r.returncode == 0, r.stderr
        return sorted(x for x in r.stdout.split('\n') if x)


def landing_max():
    return int(re.search(r'^LANDING_MAX = ([\d_]+)$', read('build.py'), re.M).group(1).replace('_', ''))


def routing_script(text):
    """template.html's first script, the phone routing, as JavaScript."""
    m = re.search(r'<script>(\(function \(\) \{\n  var LANDING_ON = (?:false|true);.*?\}\)\(\);)</script>', text, re.S)
    assert m, 'no routing script'
    return m.group(1)


def landing_script(text):
    m = re.search(r'<script>(\(function \(\) \{\n  // The two store listings.*?\}\)\(\);)</script>', text, re.S)
    assert m, 'no landing script'
    return m.group(1)


def mp4_boxes(b, start=0, end=None):
    end = len(b) if end is None else end
    out, i = [], start
    while i + 8 <= end:
        size, kind = struct.unpack('>I4s', b[i:i + 8])
        head = 8
        if size == 1:
            size, head = struct.unpack('>Q', b[i + 8:i + 16])[0], 16
        elif size == 0:
            size = end - i
        out.append((kind.decode('latin-1'), i, i + head, i + size))
        i += size
    return out


class Budget(unittest.TestCase):
    def test_the_page_its_video_and_poster_fit(self):
        cap = landing_max()
        self.assertLessEqual(cap, 3_000_000, 'the plan: a light page under 3 MB, Google\'s tag included')
        art = landing_art()
        self.assertEqual(sorted(p.rsplit('.', 1)[1] for p in art), ['jpg', 'mp4'], 'one flyover and one poster')
        sizes = {p: (ROOT / p).stat().st_size for p in art}
        total = LANDING.stat().st_size + sum(sizes.values())
        self.assertLessEqual(total, cap, 'landing.html with its art is %d bytes, over LANDING_MAX %d' % (total, cap))
        mp4 = [p for p in art if p.endswith('.mp4')][0]
        self.assertGreater(sizes[mp4], 500_000, 'the flyover is a real video')
        self.assertLess(LANDING.stat().st_size, 120_000, 'the page itself stays light (the font is most of it)')
        # bake_landing.py and build.py read one budget
        import bake_landing
        self.assertEqual(bake_landing.landing_max(), cap)

    def test_the_video_is_a_portrait_loop_of_20_to_30_seconds_with_its_index_first(self):
        mp4 = [p for p in landing_art() if p.endswith('.mp4')][0]
        b = (ROOT / mp4).read_bytes()
        top = mp4_boxes(b)
        kinds = [k for k, *_ in top]
        self.assertEqual(kinds[0], 'ftyp')
        self.assertLess(kinds.index('moov'), kinds.index('mdat'), 'the index (moov) first, so a browser plays before the file is in')
        _, _, ms, me = top[kinds.index('moov')]
        inner = mp4_boxes(b, ms, me)
        mvhd = [x for x in inner if x[0] == 'mvhd'][0]
        ver = b[mvhd[2]]
        if ver == 1:
            scale, dur = struct.unpack('>IQ', b[mvhd[2] + 20:mvhd[2] + 32])
        else:
            scale, dur = struct.unpack('>II', b[mvhd[2] + 12:mvhd[2] + 20])
        secs = dur / scale
        self.assertTrue(20 <= secs <= 30, secs)
        traks = [x for x in inner if x[0] == 'trak']
        self.assertEqual(len(traks), 1, 'one video track and no sound: it plays muted')
        tkhd = [x for x in mp4_boxes(b, traks[0][2], traks[0][3]) if x[0] == 'tkhd'][0]
        off = tkhd[2] + (88 if b[tkhd[2]] == 1 else 76)   # the 16.16 width and height close the box, after the matrix
        w, h = (v >> 16 for v in struct.unpack('>II', b[off:off + 8]))
        self.assertLess(w, h, 'portrait')
        self.assertEqual((w, h), (720, 1280))
        self.assertIn(b'avc1', b[ms:me], 'H.264, which every phone browser plays')
        self.assertNotIn(b'soun', b[ms:me])

    def test_both_files_are_named_by_their_hash_and_the_bake_can_rewrite_them(self):
        html = LANDING.read_text()
        for p in landing_art(html):
            m = re.fullmatch(r'art/landing/(flyover|poster)\.([0-9a-f]{10})\.(mp4|jpg)', p)
            self.assertTrue(m, p)
            self.assertEqual(hashlib.sha256((ROOT / p).read_bytes()).hexdigest()[:10], m.group(2), p)
        bake = read('bake_landing.py')
        for rx in (r"art/landing/flyover\.[0-9a-f]{10}\.mp4", r"art/landing/poster\.[0-9a-f]{10}\.jpg"):
            self.assertIn("r'%s'" % rx, bake)
            self.assertEqual(len(re.findall(rx, html)), 1, rx)
        # the deploy's own check accepts the two kinds of file, and refuses a name that is not the bytes' hash
        with tempfile.TemporaryDirectory() as t:
            k = Path(t) / 'landing'
            k.mkdir()
            data = b'not really a video'
            (k / ('flyover.%s.mp4' % hashlib.sha256(data).hexdigest()[:10])).write_bytes(data)
            (k / ('poster.%s.jpg' % hashlib.sha256(data + b'!').hexdigest()[:10])).write_bytes(data + b'!')
            self.assertEqual(art_files.unhashed(t), [])
            (k / 'flyover.0123456789.mp4').write_bytes(data)
            self.assertEqual(art_files.unhashed(t), ['landing/flyover.0123456789.mp4'])

    def test_build_holds_it_to_the_budget_and_the_art(self):
        """build.py's own block, run against pages of its own (the review's cases among them)."""
        html = LANDING.read_text()
        art = landing_art(html)
        poster = [a for a in art if a.endswith('.jpg')][0]
        flyover = [a for a in art if a.endswith('.mp4')][0]
        err, size, seen = run_build_check(html)
        self.assertIsNone(err)
        self.assertEqual(seen, art)
        self.assertEqual(size, LANDING.stat().st_size + sum((ROOT / a).stat().st_size for a in art))
        self.assertEqual(read('build.py').count('_landing_p = path_of("landing.html")'), 1, 'the block runs in the build itself')
        refused = {
            # a missing file whatever its extension, quoted or not, in a second source or a style
            'the poster as a missing webp': html.replace(poster, 'art/landing/poster.0123456789.webp'),
            'a missing jpg': html.replace(poster, 'art/landing/poster.0123456789.jpg'),
            'a second source, missing': html.replace('<source src="%s"' % flyover, '<source src="art/landing/flyover.0123456789.webm" type="video/webm"><source src="%s"' % flyover),
            'an unquoted missing source': html.replace('<source src="%s"' % flyover, '<source src=art/landing/flyover.0123456789.mp4><source src="%s"' % flyover),
            'a missing picture in the style': html.replace('</style>', '.x { background: url(art/landing/sky.0123456789.png); }\n</style>'),
        }
        for name, page in refused.items():
            err, _, _ = run_build_check(page)
            self.assertRegex(err or '', r'^FATAL: landing\.html names 1 missing file\(s\), first art/landing/', name)
        # a file that is there but not named by its hash: the deploy's grep would never check it live
        err, _, _ = run_build_check(html.replace(poster, 'art/landing/poster.jpg'), art=art + ['art/landing/poster.jpg'])
        self.assertIn('art/landing/poster.jpg, which is not an art file named by its hash', err or '')
        self.assertIn('names no flyover', run_build_check(html.replace(flyover, poster))[0] or '')
        self.assertIn('{{PLACEHOLDER}}', run_build_check(html.replace('</title>', '{{TITLE}}</title>'))[0] or '')
        self.assertIn('over LANDING_MAX', run_build_check(html, cap=size - 1)[0] or '')
        self.assertIsNone(run_build_check(html, cap=size)[0])
        # an unquoted reference to a file that is there counts toward the budget as a quoted one does
        err, size2, seen2 = run_build_check(html.replace('src="%s"' % flyover, 'src=%s' % flyover))
        self.assertEqual((err, seen2, size2), (None, art, size - 2))


class Requests(unittest.TestCase):
    """Nothing on the landing page reaches another host but Google's tag."""

    def test_every_load_is_the_sites_own(self):
        html = LANDING.read_text()
        loads = re.findall(r'\s(?:src|poster|srcset|data)="([^"]*)"', html)
        self.assertGreaterEqual(len(loads), 2)
        for u in loads:
            self.assertFalse(re.match(r'(?i)([a-z][a-z0-9+.-]*:|//)', u), u)
        for rel, href in re.findall(r'<link rel="([^"]+)"[^>]*href="([^"]*)"', html):
            if rel == 'canonical':
                self.assertEqual(href, 'https://philly3d.com/landing.html')
                continue
            self.assertFalse(re.match(r'(?i)([a-z][a-z0-9+.-]*:|//)', href), (rel, href))
        style = re.search(r'<style>(.*?)</style>', html, re.S).group(1)
        for u in re.findall(r'url\(([^)]*)\)', style):
            self.assertTrue(u.startswith('data:font/woff2;base64,'), u[:60])
        self.assertNotIn('@import', style)
        self.assertNotIn('fonts.googleapis', html)
        js = landing_script(html)
        self.assertEqual(re.findall(r'https?://[^\s\'"]+', js), ['https://www.googletagmanager.com/gtag/js?id='])
        for call in ('fetch(', 'XMLHttpRequest', 'sendBeacon', 'WebSocket', 'EventSource', 'import(', 'new Image', 'iframe'):
            self.assertNotIn(call, js)
        # the outside links are links: the credit (a new tab) and, one day, the store listings
        self.assertEqual(re.findall(r'<a [^>]*href="(https?://[^"]+)"', html), ['https://www.openstreetmap.org/copyright'])

    def test_the_analytics_rule_is_app_js_own_plus_never_with_dev(self):
        """app.js's rule (GA_ID && ON_SITE) and one more of the landing page's own: never with ?dev=1."""
        app, js = read('app.js'), landing_script(LANDING.read_text())
        self.assertEqual(app.count('if (GA_ID && ON_SITE) {'), 1)
        self.assertEqual(js.count("var GA = !!(GA_ID && ON_SITE && !/[?&]dev=1(&|$)/.test(location.search));"), 1)
        self.assertEqual(js.count('if (GA) {'), 1)
        for line in ("const IN_APP = /Philly3DApp/.test(navigator.userAgent) || location.protocol === 'capacitor:' || (location.protocol === 'https:' && location.hostname === 'localhost');",
                     "const ON_SITE = !IN_APP && /(^|\\.)philly3d\\.com$/.test(location.hostname);"):
            self.assertIn(line, app)
        self.assertIn("var IN_APP = /Philly3DApp/.test(ua) || location.protocol === 'capacitor:' || (location.protocol === 'https:' && location.hostname === 'localhost');", js)
        self.assertIn("var ON_SITE = !IN_APP && /(^|\\.)philly3d\\.com$/.test(location.hostname);", js)
        self.assertEqual(re.search(r"const GA_ID = '([^']+)';", app).group(1), re.search(r"var GA_ID = '([^']+)';", js).group(1))
        for call in ("gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });",
                     "gtag('set', { allow_google_signals: false, allow_ad_personalization_signals: false });"):
            self.assertIn(call, app)
            self.assertIn(call, js)


def node(js, payload):
    r = subprocess.run([NODE, '-e', js], input=json.dumps(payload), capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


ROUTE_JS = r"""
const vm = require('node:vm');
const { src, cases } = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const out = cases.map((c) => {
  let replaced = null, stopped = false;
  const store = new Map(c.stored == null ? [] : [['philly3d.ref', c.stored]]);
  const ctx = {
    location: { search: c.search || '', hash: c.hash || '', hostname: c.host, protocol: c.proto || 'https:', replace(u) { replaced = u; } },
    navigator: Object.assign({ userAgent: c.ua, maxTouchPoints: c.touch ? 5 : 0 }, c.standalone ? { standalone: true } : {}),
    screen: { width: c.w, height: c.h },
    document: { documentElement: { style: {} }, referrer: c.referrer || '' },
    sessionStorage: c.noStorage ? null : { setItem(k, v) { store.set(k, String(v)); }, getItem(k) { return store.has(k) ? store.get(k) : null; }, removeItem(k) { store.delete(k); } },
  };
  if (c.noStorage) Object.defineProperty(ctx, 'sessionStorage', { get() { throw new Error('SecurityError'); } });
  ctx.window = ctx;
  ctx.matchMedia = (q) => ({ matches: (q === '(pointer: coarse)' && !!c.coarse) || (q === '(display-mode: standalone)' && !!c.displayStandalone) });
  ctx.stop = () => { stopped = true; };
  vm.runInNewContext(src.replace('var LANDING_ON = false;', 'var LANDING_ON = ' + !!c.on + ';'), ctx);
  const r = { replaced, stopped, bg: ctx.document.documentElement.style.background || null };
  if (c.withRef) r.ref = store.has('philly3d.ref') ? store.get('philly3d.ref') : null;
  return r;
});
process.stdout.write(JSON.stringify(out));
"""

LANDING_JS = r"""
const vm = require('node:vm');
const { src, cases } = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const tick = () => new Promise((r) => setImmediate(r));
(async () => {
  const out = [];
  for (const c of cases) {
    const els = {}, added = [], body = new Set(['paused']);
    const calls = { play: 0, pause: 0 };
    let tap = false;
    const classes = (set) => ({ add(k) { set.add(k); }, remove(k) { set.delete(k); }, toggle(k, on) { (on === undefined ? !set.has(k) : on) ? set.add(k) : set.delete(k); }, contains(k) { return set.has(k); } });
    const el = (id) => els[id] || (els[id] = { id, hidden: ['store', 'play', 'vbtn'].includes(id), href: id === 'open' ? './?landing=0' : '#', className: id === 'open' ? 'btn main' : '',
      attrs: id === 'vbtn' ? { 'aria-label': 'Play the flyover' } : {}, on: {}, paused: true, muted: false, preload: 'none', cls: new Set(), get classList() { return classes(this.cls); },
      setAttribute(k, v) { this.attrs[k] = v; }, getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; },
      addEventListener(t, f) { (this.on[t] = this.on[t] || []).push(f); }, fire(t) { (this.on[t] || []).forEach((f) => f({ button: 0, preventDefault() {} })); },
      // a browser that refuses to start a film without a tap (iOS in Low Power Mode) when the case says so
      play() { calls.play++; if (c.refuse && !tap) return Promise.reject(new Error('NotAllowedError')); this.paused = false; this.fire('playing'); return Promise.resolve(); },
      pause() { calls.pause++; if (!this.paused) { this.paused = true; this.fire('pause'); } } });
    const stored = new Map(c.stored == null ? [] : [['philly3d.ref', c.stored]]);
    const hideMq = { media: c.hideQuery, matches: !!c.hidden, fns: [], addEventListener(t, f) { if (t === 'change') this.fns.push(f); } };
    const ctx = {
      location: { search: c.search || '', hash: c.hash || '', hostname: c.host, host: c.host, protocol: c.proto || 'https:', href: '' },
      navigator: { userAgent: c.ua, maxTouchPoints: c.touch ? 5 : 0, connection: c.saveData ? { saveData: true } : undefined },
      document: { getElementById: el, referrer: c.referrer || '', body: { classList: classes(body) },
        createElement: (t) => ({ tag: t }), head: { appendChild: (s) => added.push(s.src) } },
      sessionStorage: { getItem(k) { return stored.has(k) ? stored.get(k) : null; }, removeItem(k) { stored.delete(k); }, setItem(k, v) { stored.set(k, String(v)); } },
      setTimeout: () => 0, Promise,
    };
    ctx.window = ctx;
    ctx.matchMedia = (q) => q === c.hideQuery ? hideMq : { matches: q === '(prefers-reduced-motion: reduce)' && !!c.reduced };
    let s = src;
    if (c.store) s = s.replace("var APP_STORE_URL = '';", "var APP_STORE_URL = " + JSON.stringify(c.store) + ";");
    vm.runInNewContext(s, ctx);
    await tick();
    const v = el('fly'), steps = [];
    const snap = (step) => ({ step, playing: !v.paused, paused: body.has('paused'), blocked: el('film').cls.has('blocked'), preload: v.preload, play: calls.play, pause: calls.pause,
      events: (ctx.dataLayer || []).map((a) => Array.from(a)).filter((a) => a[0] === 'event').map((a) => [a[1], a[2] || null]), label: el('vbtn').getAttribute('aria-label') });
    steps.push(snap('load'));
    for (const a of c.actions || []) {
      if (a === 'hide' || a === 'show') { hideMq.matches = a === 'hide'; hideMq.fns.forEach((f) => f({ matches: hideMq.matches })); }
      else { tap = true; el(a === 'tapBig' ? 'vbig' : 'vbtn').fire('click'); tap = false; }
      await tick();
      steps.push(snap(a));
    }
    const events = steps[steps.length - 1].events;
    out.push({ open: el('open').href, openClass: el('open').className, store: !el('store').hidden, storeHref: el('store').href, soon: !el('soon').hidden,
      gtag: added, events, playing: !v.paused, paused: body.has('paused'), steps, vbtnHidden: el('vbtn').hidden, vbtnAttrs: el('vbtn').attrs,
      config: (ctx.dataLayer || []).map((a) => Array.from(a)).filter((a) => a[0] === 'config').map((a) => a.slice(1)), stored: stored.has('philly3d.ref') ? stored.get('philly3d.ref') : null });
  }
  process.stdout.write(JSON.stringify(out));
})();
"""


@unittest.skipUnless(NODE, 'node is not installed')
class Routing(unittest.TestCase):
    """template.html's first script, run with every kind of visitor."""

    @classmethod
    def setUpClass(cls):
        cls.tpl = read('template.html')
        cls.src = routing_script(cls.tpl)

    def route(self, **c):
        base = dict(host='philly3d.com', ua=PHONE_UA, touch=True, coarse=True, w=390, h=844)
        base.update(c)
        return node(ROUTE_JS, {'src': self.src, 'cases': [base]})[0]

    def test_off_by_default_and_the_switch_in_one_place(self):
        self.assertEqual(self.tpl.count('var LANDING_ON = false;'), 1)
        for name in ('app.js', 'style.css', 'landing.html', 'about_body.html', 'build.py'):
            self.assertNotRegex(read(name), r'LANDING_ON\s*=', name)
        page = read('society-hill-towers.html')
        self.assertEqual(page.count('var LANDING_ON = false;'), 1, 'the built page carries the switch as it is, off')
        self.assertNotIn('LANDING_ON = true', page)
        # off: a phone on the site stays in the city
        self.assertEqual(self.route(), {'replaced': None, 'stopped': False, 'bg': None})

    def test_it_is_the_first_script_ahead_of_every_blob(self):
        t = self.tpl
        first = t.index('<script')
        self.assertEqual(first, t.index('<script>(function () {\n  var LANDING_ON'))
        for later in ('{{CSS}}', '{{FAVICON_SVG_B64}}', '{{APPLE_ICON_B64}}', '<title>', '<style>'):
            self.assertLess(first, t.index(later), later)
        page = read('society-hill-towers.html')
        end = page.index('})();</script>', page.index('var LANDING_ON')) + len('})();</script>')
        self.assertEqual(page.index('<script'), page.index('<script>(function () {\n  var LANDING_ON'))
        self.assertLess(end, 6000, 'a phone reads the routing in the first few KB of the 35 MB page')

    def test_a_phone_is_sent_with_its_query_and_hash(self):
        h = '#v=-1603,120,-802,0.5,-0.2&t=20261012,585'
        r = self.route(on=True, search='?lights=eagles', hash=h)
        self.assertEqual(r, {'replaced': 'landing.html?lights=eagles' + h, 'stopped': True, 'bg': '#161a1e'})
        self.assertEqual(self.route(on=True)['replaced'], 'landing.html')
        self.assertEqual(self.route(on=True, host='www.philly3d.com', hash='#x')['replaced'], 'landing.html#x')
        # the preview anywhere, the flag itself left behind wherever it stood
        for q, want in (('?landing=1', ''), ('?landing=1&dev=1', '?dev=1'), ('?dev=1&landing=1', '?dev=1'), ('?a=1&landing=1&b=2', '?a=1&b=2')):
            r = self.route(host='127.0.0.1', proto='http:', search=q, hash='#v=1')
            self.assertEqual(r['replaced'], 'landing.html' + want + '#v=1', q)
        # landscape is a phone too (the short side), and a phone in Instagram's browser
        self.assertEqual(self.route(on=True, w=844, h=390)['replaced'], 'landing.html')
        self.assertEqual(self.route(on=True, ua=PHONE_UA + ' Instagram 300.0.0.0', coarse=False)['replaced'], 'landing.html')

    def test_never_the_app_a_computer_a_tablet_or_another_host(self):
        never = (dict(ua=PHONE_UA + ' Philly3DApp'), dict(proto='capacitor:', host='localhost'), dict(host='localhost'),
                 dict(standalone=True), dict(displayStandalone=True),   # the installed web app opens the city it was installed from
                 dict(ua=DESK_UA, touch=False, coarse=False, w=1440, h=900), dict(w=820, h=1180), dict(w=1024, h=1366),
                 dict(ua=DESK_UA, touch=False, coarse=False, w=390, h=844), dict(w=0, h=0))
        # switched on: none of these, nor the way back in, nor another host
        for c in never + (dict(search='?landing=0'), dict(search='?dev=1&landing=0'), dict(host='example.org'),
                          dict(host='philly3d.com.example.org'), dict(host='127.0.0.1', proto='http:')):
            r = self.route(on=True, **c)
            self.assertEqual((r['replaced'], r['stopped']), (None, False), c)
        # previewed (on any host, which is what a preview is for): still never the app, a computer or a tablet
        for c in never:
            r = self.route(search='?landing=1', **c)
            self.assertEqual((r['replaced'], r['stopped']), (None, False), c)

    def test_the_real_referrer_is_kept_for_the_landing_page(self):
        """location.replace makes the landing page's referrer the city's own address, so the routing keeps the real one's
        origin and path (never a query or a fragment, never a scheme other than http and https) for the one step."""
        ref = lambda **c: self.route(on=True, withRef=True, **c)
        cases = (('https://www.reddit.com/r/philadelphia/comments/abc/?utm_source=share&uid=12345#top', 'https://www.reddit.com/r/philadelphia/comments/abc/'),
                 ('https://www.google.com/', 'https://www.google.com/'), ('https://t.co', 'https://t.co/'),
                 ('http://example.org/a/b?x=1', 'http://example.org/a/b'), ('https://example.org?only=query', 'https://example.org/'))
        for given, kept in cases:
            r = ref(referrer=given)
            self.assertEqual((r['replaced'], r['ref']), ('landing.html', kept), given)
        self.assertEqual(len(ref(referrer='https://example.org/' + 'a' * 900)['ref']), 512, 'held to 512 characters')
        # none, or not a web address: nothing kept, and a copy left from an earlier load in this tab is cleared
        for given in ('', 'android-app://com.google.android.gm/', 'about:blank', 'javascript:alert(1)'):
            r = ref(referrer=given, stored='https://stale.example.org/')
            self.assertEqual((r['replaced'], r['ref']), ('landing.html', None), given)
        # no storage at all (it throws): still routed, nothing kept
        r = self.route(on=True, noStorage=True, referrer='https://www.google.com/')
        self.assertEqual(r['replaced'], 'landing.html')
        # not routed: the store is not touched
        for c in (dict(), dict(on=True, search='?landing=0'), dict(on=True, standalone=True), dict(on=True, w=1024, h=1366)):
            r = self.route(withRef=True, referrer='https://www.google.com/', stored='https://kept.example.org/', **c)
            self.assertEqual((r['replaced'], r['ref']), (None, 'https://kept.example.org/'), c)

    def test_the_landing_page_comes_back_through_the_bypass(self):
        js = landing_script(LANDING.read_text())
        cases = [dict(host='philly3d.com', ua=PHONE_UA, touch=True, search='', hash=''),
                 dict(host='philly3d.com', ua=PHONE_UA, touch=True, search='?lights=eagles', hash='#v=-1603,120,-802&t=1'),
                 dict(host='127.0.0.1', proto='http:', ua=PHONE_UA, touch=True, search='?landing=1&dev=1', hash='#v=1')]
        out = node(LANDING_JS, {'src': js, 'cases': cases})
        self.assertEqual([o['open'] for o in out], ['./?landing=0', './?lights=eagles&landing=0#v=-1603,120,-802&t=1', './?dev=1&landing=0#v=1'])
        # and the round trip: what the landing page links back to is a load the routing leaves in the city
        for o in out:
            q, _, hsh = o['open'][1:].partition('#')
            r = self.route(on=True, search=q, hash='#' + hsh if hsh else '')
            self.assertEqual(r['replaced'], None, o['open'])


@unittest.skipUnless(NODE, 'node is not installed')
class LandingScript(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = landing_script(LANDING.read_text())
        cls.hide = re.search(r"var HIDE = '([^']+)';", cls.js).group(1)

    def run_cases(self, cases):
        return node(LANDING_JS, {'src': self.js, 'cases': [dict(c, hideQuery=self.hide) for c in cases]})

    def site(self, **c):
        return self.run_cases([dict(host='philly3d.com', ua=PHONE_UA, touch=True, **c)])[0]

    def test_the_script_hides_the_film_by_the_stylesheets_own_query(self):
        html = LANDING.read_text()
        css = re.search(r'@media ([^{]+) \{ \.film, \.film\.blocked ~ \.vbig \{ display: none; \}', html)
        self.assertTrue(css, 'the stylesheet hides the film (and the big play button) by one query')
        self.assertEqual(css.group(1).strip(), self.hide)

    def test_autoplay_refused_shows_the_big_button_and_counts_nothing_until_a_tap(self):
        o = self.site(refuse=True, actions=['tapBig'])
        load, tapped = o['steps']
        self.assertEqual((load['playing'], load['blocked'], load['paused'], load['play'], load['events']), (False, True, True, 1, []))
        self.assertEqual(load['preload'], 'auto', 'it tried')
        self.assertEqual((tapped['playing'], tapped['blocked'], tapped['paused']), (True, False, False))
        self.assertEqual(tapped['events'], [['video_play', {'start': 'tap'}]])
        self.assertEqual(tapped['label'], 'Pause the flyover')
        # a refused start is never tried again on its own: hidden and shown again, it waits for the tap
        o = self.site(refuse=True, actions=['hide', 'show'])
        self.assertEqual([(s['play'], s['blocked'], s['events']) for s in o['steps']], [(1, True, [])] * 3)

    def test_a_hidden_film_is_never_started_fetched_or_counted(self):
        o = self.site(hidden=True, actions=['show', 'hide', 'show'])
        load, shown, hidden, again = o['steps']
        self.assertEqual((load['play'], load['preload'], load['playing'], load['events']), (0, 'none', False, []), 'preload none: never fetched')
        self.assertEqual((shown['play'], shown['playing'], shown['events']), (1, True, [['video_play', {'start': 'auto'}]]))
        self.assertEqual((hidden['playing'], hidden['pause'], hidden['paused']), (False, 1, True))
        self.assertEqual((again['play'], again['playing']), (2, True))
        self.assertEqual(again['events'], [['video_play', {'start': 'auto'}]], 'counted once')
        # hidden for good: nothing
        o = self.site(hidden=True)
        self.assertEqual((o['steps'][0]['play'], o['events'], o['playing']), (0, [], False))
        # a tap while hidden cannot reach it (the buttons are hidden with it), and a start asked for then is refused
        o = self.site(hidden=True, actions=['tapSmall'])
        self.assertEqual((o['steps'][1]['play'], o['events']), (0, []))
        # what the reader asked for stands: paused by the reader, it stays paused when turned away and back
        o = self.site(actions=['tapSmall', 'hide', 'show'])
        self.assertEqual([(s['step'], s['playing']) for s in o['steps']], [('load', True), ('tapSmall', False), ('hide', False), ('show', False)])
        # still for reduced motion: shown again, it still waits for a tap
        o = self.site(reduced=True, hidden=True, actions=['show'])
        self.assertEqual((o['steps'][1]['play'], o['events']), (0, []))

    def test_the_small_button_is_the_scripts_and_says_what_it_does(self):
        html = LANDING.read_text()
        self.assertRegex(html, r'<button class="vbtn" id="vbtn" type="button" aria-label="Play the flyover" hidden>', 'no button that does nothing without JavaScript')
        self.assertNotIn('aria-pressed', html, 'one state: the label changes, nothing is pressed')
        o = self.site(actions=['tapSmall', 'tapSmall'])
        self.assertFalse(o['vbtnHidden'])
        self.assertEqual(sorted(o['vbtnAttrs']), ['aria-label'])
        self.assertEqual([s['label'] for s in o['steps']], ['Pause the flyover', 'Play the flyover', 'Pause the flyover'])
        # the big play button lives outside the film, so nothing over the film can cover it (the words are in main's stack)
        film = re.search(r'<figure class="film" id="film".*?</figure>', html, re.S).group(0)
        self.assertNotIn('id="vbig"', film)
        self.assertRegex(html, r'</figure>\s*<button class="vbig" id="vbig" type="button">')

    def test_the_referrer_the_routing_kept_goes_to_google_once(self):
        kept = 'https://www.reddit.com/r/philadelphia/'
        city = 'https://philly3d.com/?lights=eagles'
        o = self.site(stored=kept, referrer=city)
        self.assertEqual(o['config'], [['G-7VC7EP3YK2', {'page_referrer': kept}]])
        self.assertIsNone(o['stored'], 'cleared')
        # none kept (a visit with no referrer): Google's own reading, as before
        o = self.site(referrer=city)
        self.assertEqual(o['config'], [['G-7VC7EP3YK2']])
        # kept, but this load did not come from the city on this host (a later visit in the same tab): cleared, unused
        for ref in ('', 'https://www.google.com/', 'https://philly3d.com.example.org/', 'http://philly3d.com/'):
            o = self.site(stored=kept, referrer=ref)
            self.assertEqual((o['config'], o['stored']), ([['G-7VC7EP3YK2']], None), ref)
        # never a query, never another scheme
        for bad in ('https://x.example.org/?uid=1', 'javascript:alert(1)', 'android-app://com.google.android.gm/', 'https://x.example.org/#a'):
            o = self.site(stored=bad, referrer=city)
            self.assertEqual((o['config'], o['stored']), ([['G-7VC7EP3YK2']], None), bad)
        # not on the site (no Google): cleared all the same
        o = self.run_cases([dict(host='127.0.0.1', proto='http:', ua=PHONE_UA, touch=True, stored=kept, referrer='http://127.0.0.1/')])[0]
        self.assertEqual((o['config'], o['stored'], o['gtag']), ([], None, []))

    def test_what_the_routing_keeps_is_what_the_landing_page_takes(self):
        routing = routing_script(read('template.html'))
        given = 'https://www.facebook.com/groups/philly/posts/123?fbclid=XYZ'
        r = node(ROUTE_JS, {'src': routing, 'cases': [dict(on=True, host='philly3d.com', ua=PHONE_UA, touch=True, coarse=True, w=390, h=844,
                                                            search='?lights=eagles', referrer=given, withRef=True)]})[0]
        self.assertEqual(r['ref'], 'https://www.facebook.com/groups/philly/posts/123')
        o = self.site(stored=r['ref'], referrer='https://philly3d.com/?lights=eagles', search='?lights=eagles')
        self.assertEqual(o['config'], [['G-7VC7EP3YK2', {'page_referrer': 'https://www.facebook.com/groups/philly/posts/123'}]])

    def test_google_only_on_the_site(self):
        site, local, app, dev, www = self.run_cases([
            dict(host='philly3d.com', ua=PHONE_UA, touch=True), dict(host='127.0.0.1', proto='http:', ua=PHONE_UA, touch=True),
            dict(host='philly3d.com', ua=PHONE_UA + ' Philly3DApp', touch=True), dict(host='philly3d.com', ua=DESK_UA, search='?dev=1'),
            dict(host='www.philly3d.com', ua=DESK_UA)])
        self.assertEqual(site['gtag'], ['https://www.googletagmanager.com/gtag/js?id=G-7VC7EP3YK2'])
        self.assertEqual(www['gtag'], site['gtag'])
        for o in (local, app, dev):
            self.assertEqual((o['gtag'], o['events']), ([], []))
        # the flyover's first play is counted once, by how it started
        self.assertEqual(site['events'], [['video_play', {'start': 'auto'}]])
        self.assertTrue(site['playing'])
        self.assertFalse(site['paused'])

    def test_still_for_reduced_motion_and_saved_data(self):
        for c in (dict(reduced=True), dict(saveData=True)):
            o = self.run_cases([dict(host='philly3d.com', ua=PHONE_UA, touch=True, **c)])[0]
            self.assertFalse(o['playing'], c)
            self.assertTrue(o['paused'], c)
            self.assertEqual(o['events'], [], c)

    def test_the_store_button_waits_for_its_listing(self):
        html = LANDING.read_text()
        self.assertEqual(html.count("var APP_STORE_URL = '';"), 1, 'empty until the listing exists')
        self.assertRegex(html, r'<a class="btn main" id="store" href="#" hidden data-store="app_store">')
        self.assertIn('<p class="soon" id="soon"><b>The iPhone app is coming soon</b> to the App Store.</p>', html)
        now, then, android = self.run_cases([dict(host='philly3d.com', ua=PHONE_UA, touch=True),
                                             dict(host='philly3d.com', ua=PHONE_UA, touch=True, store='https://apps.apple.com/app/id0000000000'),
                                             dict(host='philly3d.com', ua='Mozilla/5.0 (Linux; Android 16) Mobile', touch=True, store='https://apps.apple.com/app/id0000000000')])
        self.assertEqual((now['store'], now['soon'], now['openClass']), (False, True, 'btn main'))
        self.assertEqual((then['store'], then['soon'], then['openClass'], then['storeHref']), (True, False, 'btn alt', 'https://apps.apple.com/app/id0000000000'))
        self.assertEqual((android['store'], android['soon']), (False, False))
        for call in ("follow(open, 'open_city');", "follow(store, 'store_click', { store: 'app_store' });",
                     "follow(play, 'store_click', { store: 'google_play' });", "track('video_play', { start: byTap ? 'tap' : 'auto' });"):
            self.assertIn(call, self.js)


class Words(unittest.TestCase):
    def test_no_em_dash_or_middot(self):
        p = Strings()
        p.feed(LANDING.read_text())
        p.close()
        self.assertGreater(len(p.out), 12)
        bad = [(line, kind, text, BANNED[ch]) for line, kind, text in p.out for ch in BANNED if ch in text]
        self.assertEqual(bad, [])
        # and none anywhere in the file, the script's words included
        text = LANDING.read_text()
        for ch in BANNED:
            self.assertNotIn(ch, text, BANNED[ch])
        for ent in ('&mdash;', '&middot;', '&#8212;', '&#183;', '&#x2014;', '&#xb7;'):
            self.assertNotIn(ent, text.lower())

    def test_no_agency_name_and_nothing_the_city_does_not_show_live(self):
        # Round 279's copy review: SEPTA's name stays out of marketing material (the legal verdict), and the live ships are
        # hidden this round (no licensed source), so the page names neither; what it names live is live in the model (the
        # SEPTA buses and trolleys, the Amtrak trains, the flights; PATCO and the subway run on timetables)
        p = Strings()
        p.feed(LANDING.read_text())
        p.close()
        said = ' '.join(t for _, _, t in p.out)
        self.assertNotRegex(said, r'(?i)septa|\bships?\b|\bferr(y|ies)\b|\bboats?\b|\bpatco\b')
        self.assertIn('More than a quarter million buildings, most at their measured height, with live buses, trolleys, trains and flights, under the real sun and weather.', said)

    def test_the_credit_and_the_privacy_policy(self):
        html = LANDING.read_text()
        self.assertIn('<span>Map data &copy; ' + OSM_LINK + '</span>', html)
        self.assertIn(OSM_LINK, read('template.html'), 'linked as the city links it')
        self.assertIn('<a href="privacy.html">Privacy</a>', html)
        foot = re.search(r'<footer class="foot">.*?</footer>', html, re.S).group(0)
        self.assertIn(OSM_LINK, foot)
        self.assertNotIn('hidden', foot)
        self.assertNotRegex(html, r'\.foot\s*\{[^}]*display:\s*none')

    def test_the_video_plays_muted_inline_looped_from_its_poster(self):
        html = LANDING.read_text()
        tag = re.search(r'<video [^>]*>', html).group(0)
        for a in (' muted', ' loop', ' playsinline', ' poster="art/landing/poster.'):
            self.assertIn(a, tag)
        self.assertIn('<source src="art/landing/flyover.', html)
        self.assertIn('type="video/mp4"', html)
        self.assertIn('id="vbtn" type="button" aria-label="Play the flyover"', html, 'a pause control (moving content over five seconds)')


class Bake(unittest.TestCase):
    """bake_landing.py's last step, run in a scratch folder: the page rewritten first, the old pair pruned only after."""

    def name_in(self, html):
        import io
        import contextlib
        import bake_landing
        keep = (art_files.HERE, art_files.ART, dict(art_files._written), bake_landing.LANDING)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'art' / 'landing').mkdir(parents=True)
            old = ['art/landing/flyover.1111111111.mp4', 'art/landing/poster.2222222222.jpg']
            for o in old:
                (root / o).write_bytes(b'old')
            (root / 'landing.html').write_text(html % tuple(old))
            (root / 'new.mp4').write_bytes(b'a new video')
            (root / 'new.jpg').write_bytes(b'a new poster')
            art_files.HERE, art_files.ART = str(root), str(root / 'art')
            art_files._written.clear()
            bake_landing.LANDING = str(root / 'landing.html')
            err = None
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    bake_landing.name(str(root / 'new.mp4'), str(root / 'new.jpg'))
            except SystemExit as e:
                err = str(e)
            finally:
                art_files.HERE, art_files.ART, bake_landing.LANDING = keep[0], keep[1], keep[3]
                art_files._written.clear()
                art_files._written.update(keep[2])
            files = sorted(str(f.relative_to(root)) for f in (root / 'art').rglob('*') if f.is_file())
            return err, (root / 'landing.html').read_text(), files, old

    def test_the_page_is_rewritten_before_the_old_pair_goes(self):
        # a page that names the flyover and no poster: the bake stops before it touches the page or the old files
        err, html, files, old = self.name_in('<video><source src="%s"></video>%.0s')
        self.assertIn('names no flyover or no poster', err or '')
        self.assertIn('nothing pruned', err)
        for o in old:
            self.assertIn(o, files, 'a page that could not be rewritten keeps the files around it')
        self.assertEqual(html, '<video><source src="%s"></video>' % old[0], 'the page as it was')
        # the good case: the page names the new pair and only the new pair is left
        err, html, files, old = self.name_in('<source src="%s"><video poster="%s">')
        self.assertIsNone(err)
        new = [f for f in files if f not in old]
        self.assertEqual(len(new), 2)
        self.assertEqual(files, sorted(new))
        for f in new:
            self.assertIn(f, html)
        b = read('bake_landing.py')
        body = b[b.index('def name('):b.index('def main(')]
        self.assertLess(body.index('os.replace(LANDING'), body.index("art_files.prune('landing')"))


class Deploy(unittest.TestCase):
    def test_it_ships_and_is_checked_live(self):
        d = read('deploy_philly3d.sh')
        for w in ('[ -s landing.html ] || fatal "missing landing.html"', 'cp landing.html "$TMP/"',
                  '[ "$(sha "$TMP/live-landing.html")" = "$(sha "$TMP/landing.html")" ] || fatal "the live landing.html does not match this one"',
                  '[ "$(sha "$TMP/live-art")" = "$(sha "$TMP/$p")" ] || fatal "the live $p does not match this one"'):
            self.assertEqual(d.count(w), 1, w)
        sync = d[d.index('rsync -az --delay-updates "$TMP/index.html"'):]
        sync = sync[:sync.index('"$HOST:$WEB/"')]
        self.assertIn('"$TMP/landing.html"', sync)
        self.assertLess(d.index('rsync -az --ignore-existing "$TMP/art/" "$HOST:$WEB/art/"'), d.index('rsync -az --delay-updates "$TMP/index.html"'),
                        'its art lands before the page')
        self.assertLess(d.index('cp landing.html "$TMP/"'), d.index('find "$TMP" -maxdepth 1 -type f -exec chmod 644 {} +'))
        # the live check names the same files build.py checked: the deploy's own line, run by /bin/sh
        html = LANDING.read_text()
        self.assertEqual(deploy_grep(html), landing_art(html))
        self.assertEqual(deploy_grep(html), run_build_check(html)[2])

    def test_the_deploys_grep_finds_whatever_the_build_check_passes(self):
        """build.py refuses an art/landing/ reference not named by its hash, so every page it passes is one whose every
        reference the deploy's grep finds, whatever the extension and the quoting."""
        html = LANDING.read_text()
        art = landing_art(html)
        flyover = [a for a in art if a.endswith('.mp4')][0]
        name = 'art/landing/sky.%s.png' % hashlib.sha256(b'a picture').hexdigest()[:10]
        pages = {'as shipped': html, 'unquoted': html.replace('src="%s"' % flyover, 'src=%s' % flyover),
                 'a png in the style': html.replace('</style>', '.x { background: url(%s); }\n</style>' % name),
                 'single quotes': html.replace('<source src="%s"' % flyover, "<source src='%s'" % flyover)}
        for label, page in pages.items():
            refs = landing_art(page)
            self.assertGreaterEqual(len(refs), 2, label)
            self.assertEqual(deploy_grep(page), refs, label)
            for r in refs:
                self.assertRegex(r, r'^art/landing/[a-z0-9-]+\.[0-9a-f]{10}\.[a-z0-9]+$', label)

    def test_nginx_serves_it_from_the_root(self):
        v = read('ops/philly3d.vhost.live')
        self.assertRegex(v, r'location / \{[^}]*try_files \$uri')


class App(unittest.TestCase):
    def test_the_app_never_carries_the_landing_art(self):
        t = (ROOT.parent / 'app' / 'scripts' / 'art-touch.mjs').read_text()
        self.assertIn("export const SITE_ONLY = new Set(['landing']);", t)
        c = (ROOT.parent / 'app' / 'scripts' / 'copy-web.mjs').read_text()
        self.assertIn("import { SITE_ONLY } from './art-touch.mjs';", c)
        self.assertIn(".filter((p) => !SITE_ONLY.has(p.split('/')[1]))", c)
        # the city page names none of it (artNamed reads the page), and the app's index.html is that page
        self.assertNotIn('art/landing/', read('society-hill-towers.html'))
        for name in ('app.js', 'template.html', 'style.css'):
            self.assertNotIn('art/landing/', read(name), name)

    @unittest.skipUnless(NODE, 'node is not installed')
    def test_copy_web_leaves_it_on_the_site(self):
        with tempfile.TemporaryDirectory() as d:
            src, www = Path(d) / 'src', Path(d) / 'www'
            (src / 'art' / 'k').mkdir(parents=True)
            (src / 'art' / 'landing').mkdir(parents=True)
            (src / 'society-hill-towers.html').write_text('<script>const X = {"img": "art/k/a.0123456789.webp"};</script>')
            (src / 'art/k/a.0123456789.webp').write_bytes(b'picture')
            (src / 'art/landing/flyover.1123456789.mp4').write_bytes(b'video')
            (src / 'art/landing/poster.2123456789.jpg').write_bytes(b'poster')
            env = dict(os.environ, SHT_APP_SRC=str(src), SHT_APP_WWW=str(www))
            r = subprocess.run([NODE, str(ROOT.parent / 'app' / 'scripts' / 'copy-web.mjs')], capture_output=True, text=True, timeout=120, env=env)
            self.assertEqual(r.returncode, 0, r.stderr)
            held = {str(f.relative_to(www)) for f in (www / 'art').rglob('*') if f.is_file()}
            self.assertEqual(held, {'art/k/a.0123456789.webp'})
            # any other kind the page does not name still stops the sync
            (src / 'art/k/b.3123456789.webp').write_bytes(b'stray')
            r = subprocess.run([NODE, str(ROOT.parent / 'app' / 'scripts' / 'copy-web.mjs')], capture_output=True, text=True, timeout=120, env=env)
            self.assertEqual(r.returncode, 1)
            self.assertIn('art/k/b.3123456789.webp', r.stderr)


class Flags(unittest.TestCase):
    def test_on_the_label_memos_allow_list(self):
        app = read('app.js')
        rx = re.search(r"every\(\(kv\) => !kv \|\| /\^\(([a-z0-9|]+)\)\(=\|\$\)/\.test\(kv\)", app).group(1).split('|')   # the merge: a second, case-blind test may follow
        self.assertIn('landing', rx)

    def test_copy_link_strips_it(self):
        app = read('app.js')
        line = re.search(r"if \(!IN_APP\) return (location\.search\.replace\(.*?\.replace\(/\^&/, '\?'\));", app).group(1)
        self.assertIn('(?:abtrial|credit|landing)', line)
        strip = lambda x: re.sub(r'^&', '?', re.sub(r'[?&]gfx=[^&#]*', '', re.sub(r'[?&](?:cold|coldms|probe)=[^&#]*', '', re.sub(r'[?&](?:abtrial|credit|landing)=[^&#]*', '', x))))
        self.assertEqual(strip('?landing=0'), '')
        self.assertEqual(strip('?landing=0&lights=eagles'), '?lights=eagles')
        self.assertEqual(strip('?lights=eagles&landing=1'), '?lights=eagles')
        self.assertEqual(strip('?landings=2'), '?landings=2')


if __name__ == '__main__':
    unittest.main()
