"""Round 279, the clean feed profile (the phone-and-profit plan's F1, its free half): nothing the page or the app runs
contacts a feed whose terms bind the product to non-commercial use, and nothing it draws is another party's mark.

- Lightning: no Blitzortung.org strike feed, no lightning.json; the bolts come from the live weather's own thunderstorm
  (WMO 95 to 99, or the Weather Service's TS or thunderstorm alert), as ?wx=storm draws them.
- Ships: no aisstream.io socket and no key anywhere in the source or the page; the layer reads ONE source constant
  (SHIP_FEED), never a URL flag. Round 279 emptied it (the layer out of the panel, the first-run picker and the keys);
  Round 280 (Mike, Dec 3: not removed until something else is in place) points it at our own relay's ais.json again,
  the key on the server alone, until a licensed source replaces it.
- The vehicles' badge is a bus or a trolley the page draws, never SEPTA's logo (and the El stations' signs the same).
- The score card draws no ESPN team logo; the ESPN scoreboard fetch stays (its paid swap is another round).
- No public CORS proxy (allorigins, codetabs, corsproxy).
- Indego stays on its own published station feed (the end of www.rideindego.com/stations/json/'s redirects).

Text checks on app.js, the rebuilds, the chrome and the built page. A comment may tell the history; code may not
contact it, so comments are stripped before the contact checks (the key is checked everywhere, comments included).
"""
import hashlib
import json
import re
import shutil
import subprocess
import unittest

try:
    from . import _common as C
except ImportError:
    import _common as C

# sha256 of the aisstream.io key Rounds 30 to 278 carried in app.js: the test names its hash, never the key
OLD_AIS_KEY_SHA = 'cfe3360d4044d59094dd7c763373a6038de56e167302a5ce38136fb9e03d001c'
GONE = ('blitzortung', 'aisstream', 'lightning.json', 'espncdn', 'allorigins', 'codetabs', 'corsproxy',
        'websocket', 'wss:', 'thingproxy', 'cors-anywhere')


# The weather's targets under Node (the review's storm_probe.py): applyWx, the presets and WXFX through wxSetTargets and
# wxLapse cut from app.js over stubs. Each case: a weather report, then the NWS facts (fresh unless said), then the storm.
STORM_HARNESS = r"""
const out = {};
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const WX = { cover: 0.22, high: undefined, nwsCover: 0, nwsT: 0, windX: 0, windZ: 0 };
const SNOW_LIES = false, smoothstep01 = (t) => t;
const waterU = { uWAmp: { value: 0 }, uWDir: { value: { set() {} } } };
const wxWind = { set() {} };
const mkWx = new Function('WX', 'clamp', 'waterU', 'wxWind', 'refreshTimeUI', 'AQI',
  'let lastEnvEl = 0;\n' + __APPLY__ + '\n' + __PRESETS__ + '\n' + __TARGETS__ + '\nreturn { applyWx, WX_PRESETS, WXFX, wxSetTargets, wxLapse };');
const S = mkWx(WX, clamp, waterU, wxWind, () => {}, { ok: false });
const F = S.WXFX;
const cur = (code, precip) => ({ current: { cloud_cover: 90, weather_code: code, precipitation: precip, temperature_2m: 70 } });
function nws(o) { Object.assign(WX, { tsObs: false, tsWarn: false, tsWatch: false }, o, { nwsT: performance.now() }); S.wxSetTargets(); }
const look = () => ({ storm: F.storm, gap: F.boltGap.slice(), gloom: +F.tGloom.toFixed(3), rain: +F.tRain.toFixed(3) });
S.applyWx(cur(51, 0.1)); nws({}); out.drizzle = look();
nws({ tsWatch: true }); out.watch_drizzle = look();
S.applyWx(cur(61, 0.5)); nws({ tsWatch: true }); out.watch_light_rain = look();
S.applyWx(cur(3, 0.4)); nws({ tsWatch: true }); out.watch_sprinkle = look();
S.applyWx(cur(63, 2.5)); nws({ tsWatch: true }); out.watch_moderate = look();
S.applyWx(cur(1, 0)); nws({ tsWarn: true }); out.warn_dry = look();
S.applyWx(cur(3, 0)); nws({ tsObs: true }); out.obs = look();
S.applyWx(cur(95, 1)); nws({}); out.wmo95 = look();
// a warning, then the feed goes quiet: 25 minutes on, no new report, the frame's lapse check makes the targets again
S.applyWx(cur(1, 0)); nws({ tsWarn: true });
const t = performance.now();
out.lapse_soon = { ran: S.wxLapse(t), storm: F.storm };   // fresh and asked within the minute: nothing to do
WX.nwsT = performance.now() - 25 * 60000;
out.stale_before = F.storm;
out.lapse_stale = { ran: S.wxLapse(t + 1000), storm: F.storm, gap: F.boltGap.slice() };
console.log(JSON.stringify(out));
"""


def storm_cases(tc, app):
    if not shutil.which('node'):
        tc.skipTest('Node.js unavailable')
    cut = lambda a, b: app[app.index(a):app.index(b, app.index(a))]
    script = (STORM_HARNESS.replace('__APPLY__', json.dumps(cut('  function applyWx(js) {', '  const wxCanFetch')))
              .replace('__PRESETS__', json.dumps(cut('  const WX_PRESETS = {', '  const wxForced')))
              .replace('__TARGETS__', json.dumps(cut('  const WXFX = {', '  // ---- weather on surfaces'))))
    r = subprocess.run(['node', '-e', script], capture_output=True, text=True, timeout=60)
    tc.assertEqual(r.returncode, 0, r.stderr[:2000])
    return json.loads(r.stdout)


def code_only(text):
    """Lines of JS with their // comments cut: a whole comment line goes, and a trailing comment is cut at the
    project's '   // ' (two or more spaces before it); good enough for this file's style, never for a parser."""
    out = []
    for line in text.split('\n'):
        t = line.strip()
        if t.startswith('//') or t.startswith('/*') or t.startswith('*'):
            continue
        m = re.search(r'\s{2,}//\s', line)
        out.append(line[:m.start()] if m else line)
    return '\n'.join(out)


def region(s, start, end):
    a = s.index(start)
    return s[a:s.index(end, a)]


class FeedsClean(unittest.TestCase):
    # the texts here run to megabytes: a failure names the needle, never prints the haystack
    def has(self, needle, hay, msg=None):
        self.assertTrue(needle in hay, msg or repr(needle) + ' is missing')

    def lacks(self, needle, hay, msg=None):
        self.assertFalse(needle in hay, msg or repr(needle) + ' is still there')

    @classmethod
    def setUpClass(cls):
        cls.app = C.path('app.js').read_text(encoding='utf-8')
        cls.code = code_only(cls.app)
        cls.tpl = C.path('template.html').read_text(encoding='utf-8')
        cls.css = C.path('style.css').read_text(encoding='utf-8')
        cls.about = C.path('about_body.html').read_text(encoding='utf-8')
        cls.privacy = C.path('privacy.html').read_text(encoding='utf-8')
        cls.rebuilds = {p.name: p.read_text(encoding='utf-8') for p in sorted(C.path('rebuilds').glob('*.js'))}
        page = C.path('society-hill-towers.html')
        cls.page = page.read_text(encoding='utf-8') if page.exists() else None

    def test_no_retired_feed_is_contacted(self):
        for word in GONE:
            self.assertFalse(word in self.code.lower(), word + ' in app.js code')
            for name, src in self.rebuilds.items():
                self.assertFalse(word in code_only(src).lower(), word + ' in rebuilds/' + name)
            self.assertFalse(word in self.tpl.lower(), word + ' in template.html')
        for name in ('LIGHTNING_URL', 'ltnPoll', 'LTN', 'AIS_RELAY', 'AIS_KEY', 'shipConnect', 'shipRelease', 'FLIGHT_HOSTS', 'FLIGHT_TGT'):
            self.assertIsNone(re.search(r'\b%s\b' % name, self.code), name)
        self.lacks('new WebSocket', self.app)
        self.lacks('APIKey', self.app)
        if self.page is not None:
            for word in ('philly3d.com/lightning.json', 'stream.aisstream.io', 'api.allorigins.win',
                         'api.codetabs.com', 'corsproxy.io', 'a.espncdn.com', 'new WebSocket'):
                self.assertFalse(word in self.page, word + ' in the built page: run build.py')   # never print the page

    def test_no_key_anywhere(self):
        for label, text in [('app.js', self.app), ('template.html', self.tpl)] + list(self.rebuilds.items()) + (
                [('the built page', self.page)] if self.page is not None else []):
            for tok in set(re.findall(r'\b[0-9a-f]{40}\b', text)):
                self.assertFalse(hashlib.sha256(tok.encode()).hexdigest() == OLD_AIS_KEY_SHA, 'the aisstream key in ' + label)

    def test_ships_behind_one_source_constant(self):
        s = self.app
        # Round 280: our own relay (the key on the server alone) until a licensed source replaces it; '' hides the layer
        self.has("  const SHIP_FEED = 'https://philly3d.com/ais.json';\n", s, 'the ships read our own relay, never aisstream itself')
        self.has('  const SHIPS_LIVE = !!SHIP_FEED;\n', s)
        self.assertEqual(len(re.findall(r'\bSHIP_FEED\s*=', s)), 1, 'SHIP_FEED is set in one place, never from the URL')
        self.assertIsNone(re.search(r'[?&]ships=|ships=\\b|\[\?&\]ships', s), 'no URL flag turns the ships on')
        self.has('const SHIPS = { on: SHIPS_LIVE,', s)
        poll = region(s, '  function shipRelayPoll(now) {', '\n  }\n')
        self.has('if (!SHIP_FEED || !septaCanFetch', poll)
        self.has('fetch(SHIP_FEED, ', poll)
        self.has("else if (k === 'h' && SHIPS_LIVE) toggleShips();", s, 'no H key while the ships are hidden')
        self.has('ships: SHIPS_LIVE,', region(s, '  const LAYER_DEFAULTS = {', '};'))
        self.has("if ('ships' in f) SHIPS.on = SHIPS_LIVE && !!f.ships;", s, "a link's ships bit parses and does nothing")
        self.has("keys.filter((k) => SHIPS_LIVE || k !== 'ships')", s, 'no ships chip in the first-run picker')
        self.has("if (btnShips && !SHIPS_LIVE) btnShips.style.display = 'none';", s, 'no ships row in the Layers panel')
        tog = region(s, '  function toggleShips() {', '\n  }\n')
        self.has('if (!SHIPS_LIVE || !septaCanFetch) return;', tog)
        # the ferry is a ship on the same feed: it hides with the layer
        self.has('const v = SHIPS.on ? shipMap.get(FERRY_MMSI) : null;', s)
        # the guide's copy names no ships while they are hidden
        guide = region(s, '  const GUIDE_SLIDES', '\n  ];')
        self.has("SHIPS_LIVE ? ['Flights and ships'", guide)
        # with the relay named, the About panel credits the ships' feed and the privacy policy names them (Round 280)
        self.has('Live ships: AIS via aisstream.io.', self.about)
        self.has('flight and ship tracking', self.privacy)
        self.has('flights and ships', self.privacy)

    def test_lightning_from_the_weather(self):
        s = self.app
        self.has('F.storm = wmoStorm || nwsStorm;', s)
        self.has('const nwsStorm = nwsBolts || watchStorm;', s)
        self.has('const wmoStorm = c >= 95 && c <= 99, nwsBolts = nwsFresh && (WX.tsObs || WX.tsWarn);', s)
        self.has('const watchStorm = nwsFresh && WX.tsWatch && rainI >= 0.6,', s)
        self.has('if (F.storm && !BOLTS_OFF.on) {', s, 'the bolts follow the thunderstorm, ?bolts=0 their hatch')
        self.has('WXFX.boltN++', s)
        self.has('    storm: { cloud_cover: 100', s)   # ?wx=storm's preset, which brings the storm in
        about = self.about.lower()
        self.lacks('blitzortung', about)
        self.lacks('real strikes', about)
        self.lacks('blitzortung', C.path('privacy.html').read_text(encoding='utf-8').lower())
        lic = (C.REPO / 'DATA-LICENSE.md').read_text(encoding='utf-8')
        self.lacks('ops/lightning_relay.py` on philly3d.com keeps', lic)

    def test_no_septa_logo_drawn(self):
        for label, text in [('app.js', self.app), ('template.html', self.tpl), ('style.css', self.css)] + list(self.rebuilds.items()):
            self.lacks('M441.775,14.666', text, "SEPTA's logo path in " + label)
            self.lacks('lseptalogo', text, label)
            self.lacks('SEPTA.svg', code_only(text), label)
        badge = region(self.app, '  function septaBadgeTexture() {', '\n  }\n')
        self.lacks('Path2D', badge)
        self.has('cv.width = 256; cv.height = 320;', badge, "the old badge's canvas: no megabyte added on any tier")
        self.has("v.kind === 'trolley' ? _sqBT : _sqB", self.app, 'a trolley shows its own cell')
        el = self.rebuilds['elst.js']
        self.lacks('the two arrows of the S', el)
        self.lacks('the SEPTA mark', el)
        self.lacks('SEPTA logo', self.about)

    def test_no_espn_logo(self):
        s = self.code
        self.lacks('espncdn', s)
        self.lacks('g.logo', s)
        self.lacks('logo:', region(s, '  function scoresSet(games) {', '  const EVENT_PIN_R = 1609.34;'))
        self.lacks('.lbl.score .logo', self.css)
        self.has("} else el.innerHTML = '<span class=\"txt\"><span class=\"live\"></span>'", s)
        self.has('SCORE_URL', s, 'the scoreboard fetch stays until its paid swap')

    def test_bolts_only_in_a_thunderstorm(self):
        o = storm_cases(self, self.app)
        thick, sparse = [2600, 9000], [7000, 18000]
        self.assertFalse(o['drizzle']['storm'])
        # a watch over drizzle, light rain or a sprinkle brings the gloom at most, never the bolts (the review: a watch over
        # code 51 drew bolts every 7 to 25 s)
        for k in ('watch_drizzle', 'watch_light_rain', 'watch_sprinkle'):
            self.assertFalse(o[k]['storm'], k)
        self.assertGreater(o['watch_drizzle']['gloom'], o['drizzle']['gloom'], 'a watch over rain still darkens the sky')
        self.assertEqual(o['watch_drizzle']['rain'], o['drizzle']['rain'], 'a watch alone does not make it rain harder')
        # a watch over moderate rain is a storm, its bolts sparse; a warning, observed thunder or WMO 95 to 99 thick
        self.assertTrue(o['watch_moderate']['storm'])
        self.assertEqual(o['watch_moderate']['gap'], sparse)
        for k in ('warn_dry', 'obs', 'wmo95'):
            self.assertTrue(o[k]['storm'], k)
            self.assertEqual(o[k]['gap'], thick, k)

    def test_a_stale_report_lapses(self):
        o = storm_cases(self, self.app)
        self.assertEqual(o['lapse_soon'], {'ran': False, 'storm': True})
        self.assertTrue(o['stale_before'], 'the targets stand until something makes them again')
        self.assertEqual(o['lapse_stale']['ran'], True)
        self.assertFalse(o['lapse_stale']['storm'], 'NWS facts 25 minutes old with no new report: no storm')
        self.assertIn('    wxLapse(now);', region(self.app, '  function updateWeatherFX(now, dt) {', '\n  }\n'), 'the frame asks')

    def test_about_names_the_rule(self):
        about = re.sub(r'\s+', ' ', self.about)
        self.has('Lightning flashes only in a thunderstorm: while Open-Meteo reports one;', about)
        self.has('or a severe thunderstorm or tornado warning stands for the city;', about)
        self.has('stands over moderate or heavier rain, drizzle or showers as Open-Meteo reports them.', about)

    def test_descriptions_claim_no_ships_or_agency(self):
        tpl = self.tpl
        metas = re.findall(r'<meta (?:name|property)="(?:description|og:description|twitter:description|og:title|twitter:title|og:image:alt)" content="([^"]*)"', tpl)
        self.assertEqual(len(metas), 6)
        for m in metas:
            self.assertNotRegex(m, r'(?i)\bships?\b|SEPTA', m)
        want = 'More than a quarter million buildings, most at their measured height, with live buses, trolleys, trains and flights, under the real sun and weather.'
        self.assertEqual(sum(want in m for m in metas), 3)
        build = C.path('build.py').read_text(encoding='utf-8')
        desc = re.search(r'"description": "([^"]*)"', build).group(1)
        self.assertNotRegex(desc, r'(?i)\bships?\b|SEPTA')
        self.has('more than a quarter million buildings, most at their measured height, with live buses, trolleys, trains and flights', desc)
        man = C.path('manifest.webmanifest')
        if man.exists():
            d = json.loads(man.read_text(encoding='utf-8'))
            self.assertEqual(d['description'], desc, 'the manifest is build.py\'s: run build.py')

    def test_prefs_keep_no_ships_flag(self):
        w = region(self.app, '  function writePrefs() {', '\n  }\n')
        self.has('if (!SHIPS_LIVE) delete o.ships;', w)
        self.assertLess(w.index('delete o.ships'), w.index('keepSet(PREFS_KEY'))
        self.lacks('SEPTA_BLUE', self.app)
        self.lacks('SEPTA_RED', self.app)

    def test_indego_feed(self):
        self.has("  const INDEGO_URL = 'https://bts-status.bicycletransit.workers.dev/phl';\n", self.app)


if __name__ == '__main__':
    unittest.main()
