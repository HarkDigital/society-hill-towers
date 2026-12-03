"""Round 279 (F4 of the Dec 2 plan, measurement inside the privacy policy): Google Analytics events on the website, the share
links' campaign tags, and the visit bucket on the ready beacon.

The page's own statements run under Node, cut from app.js: the host constants (IN_APP, ON_SITE, DEV_LOCAL, BEACON), the
loader and the block that takes the campaign tags off the address, gaEvent with its gates and filters, gaCard, gaLayers,
shareTag, the visit count and the label memo's allow-list. What they must hold:
- an event goes only where the loader runs (philly3d.com, never the app, never another host), and on a local dev host
  under ?dev=1 only into a window.gtag a test put there;
- no event can carry free text, a number, a coordinate or a name: fixed event names, fixed parameter names, short
  lowercase words as values, and page_location the load's address without its hash (the view's coordinates);
- the campaign tags stay on the address until gtag.js has run the config call (whose automatic page view reads the
  address itself: a page_location handed to config does not reach it, measured), then come off, so the page view is
  counted with them and the address a person copies or reloads is clean; anywhere without the loader they come off at once;
- the locate event reports no geography (found, declined or failed), and the near me card, which opens only inside the city,
  sends no card_open, nor does any card opened from its rows (gaQuiet);
- no kind of card names a single thing (Glory's business card is a building, the one ferry a ship);
- no click on a link reaches gtag.js's own listeners (Enhanced measurement's outbound clicks and file downloads would send the
  link's address): gaLinkQuiet, the first listener on the window in the capture phase, stops it and leaves its default alone;
- the click identifiers other services add (fbclid, gclid and the rest) leave the address before anything reads it and never
  ride a copied link;
- the visit count is the website's only (the app and every other host count nothing, keep nothing and send no vc), and
  goes out as one of five buckets (1, 2, 3, 6, 21), never the count;
- a load from a shared link keeps the street lettering's kept fit (the allow-list takes utm_* and the click identifiers, in
  any case)."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / 'app.js').read_text()
BEACONS_PY = ROOT.parent / '.claude' / 'skills' / 'philly3d-capture' / 'scripts' / 'beacons.py'


def cut(start, end, inclusive=False):
    i = SRC.index(start)
    j = SRC.index(end, i)
    return SRC[i:j + (len(end) if inclusive else 0)]


HEAD = cut('  const IN_APP = ', '  // ---- Google Analytics (Round 164')
GA = cut("  const GA_ID = '", '  const beaconSeen')
GA_LAYERS = cut('  function gaLayers() {', '\n  }\n', inclusive=True)
SHARE_TAG = cut('  function shareTag(q, medium) {', '\n  }\n', inclusive=True)
VIS = cut('  const VISIT_KEY = ', '  // ---- the Graphics choice (Round 168')
MEMO = cut('  const LMEMO_ON = ', '\n  const LMEMO = {')
GUARD = cut('  function gaLinkQuiet(e) {', '\n  }\n', inclusive=True)
NEAR_RENDER = cut('  function nearCardRender(st) {', '\n  }\n', inclusive=True)
NEAR_CLICK = cut("  vehinfoBody.addEventListener('click', (e) => {\n    const b = e.target.closest && e.target.closest('.vnear');", '\n  });\n', inclusive=True)
CLICK_IDS = ['fbclid', 'gclid', 'dclid', 'gbraid', 'wbraid', 'msclkid', 'ttclid', 'twclid', 'igshid', 'yclid', 'mc_cid', 'mc_eid', '_gl']


def card_line(fn_head):
    """The gaCard line of a card renderer, as it stands."""
    body = cut(fn_head, '\n  }\n')
    return re.search(r'^    (gaCard\(.*?\);)', body, re.M).group(1)

SITE = {'ua': 'Mozilla/5.0 (Macintosh)', 'protocol': 'https:', 'hostname': 'philly3d.com', 'origin': 'https://philly3d.com', 'pathname': '/'}
APP_IOS = {'ua': 'Mozilla/5.0 (iPhone) Philly3DApp', 'protocol': 'capacitor:', 'hostname': 'localhost', 'origin': 'capacitor://localhost', 'pathname': '/'}
APP_ANDROID = {'ua': 'Mozilla/5.0 (Linux; Android 15) Philly3DApp', 'protocol': 'https:', 'hostname': 'localhost', 'origin': 'https://localhost', 'pathname': '/'}
DEV = {'ua': 'Mozilla/5.0 (Macintosh)', 'protocol': 'http:', 'hostname': 'localhost', 'origin': 'http://localhost:8917', 'pathname': '/society-hill-towers.html'}
ELSEWHERE = {'ua': 'Mozilla/5.0 (Macintosh)', 'protocol': 'https:', 'hostname': 'example.org', 'origin': 'https://example.org', 'pathname': '/philly/'}

# one load a call: the host's constants, the loader, the strip and the helpers, in a function of their own, then the
# scenario's body (a direct eval, which sees the block's bindings). seq records the dataLayer's pushes and the strip in order
RUN = r'''
const out = [];
function load(o) {
  const seq = [], rs = [], scripts = [], sent = [], els = [], timers = [];
  const setTimeout = (f, ms) => { timers.push([f, ms]); return timers.length; };
  const gtagRun = () => { for (const a of dl) if (a[0] === 'get') a[3](); };   // gtag.js has downloaded and run the queue
  const navigator = { userAgent: o.ua };
  const location = { protocol: o.protocol, hostname: o.hostname, origin: o.origin, pathname: o.pathname, search: o.search || '', hash: o.hash || '' };
  const history = { state: null, replaceState(s, t, u) {
    seq.push('strip'); rs.push(u);
    const m = u.match(/^([^?#]*)(\?[^#]*)?(#.*)?$/); location.pathname = m[1]; location.search = m[2] || ''; location.hash = m[3] || '';
  } };
  const document = { createElement: () => { const el = {}; els.push(el); return el; }, head: { appendChild(el) { seq.push('script'); scripts.push(el.src); } } };
  const dl = [], listeners = [];
  const window = { addEventListener(t, f, c) { listeners.push([t, f, c]); } };
  if (o.stub) window.gtag = (...a) => { if (o.stub === 'throw') throw new Error('x'); sent.push(a); };
  else window.dataLayer = { push(a) { a = Array.from(a); seq.push(a[0] === 'event' ? 'event:' + a[1] : a[0]); dl.push(a); } };
  let FL = { septa: true, indego: false, markers: false, art: false };
  const LAYER_KEYS = ['septa', 'indego', 'markers', 'art'];
  function layerFlags() { return { ...FL }; }
HEAD
GA
GA_LAYERS
  const r = eval(o.body || 'null');
  const events = o.stub ? sent.filter((a) => a[0] === 'event') : dl.filter((a) => a[0] === 'event');
  out.push({ r, seq, rs, scripts, dl, events: events.map((a) => [a[1], a[2]]), search: location.search, hash: location.hash, GA_PAGE,
    on: GA_EV.on, dev: GA_EV.dev, gtag: typeof window.gtag, IN_APP, ON_SITE, DEV_LOCAL, timers: timers.map((t) => t[1]), onerror: els.map((e) => typeof e.onerror),
    listen: listeners.map((l) => [l[0], l[1].name, l[2]]) });
}
'''.replace('HEAD', HEAD).replace('GA_LAYERS', GA_LAYERS).replace('GA\n', GA + '\n')


def loads(tc, scenarios):
    if not shutil.which('node'):
        tc.skipTest('Node.js unavailable')
    script = RUN + ''.join('load(%s);\n' % json.dumps(s) for s in scenarios) + 'console.log(JSON.stringify(out));'
    r = subprocess.run(['node', '-e', script], capture_output=True, text=True, timeout=60)
    tc.assertEqual(r.returncode, 0, r.stderr[-3000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def node(tc, script):
    if not shutil.which('node'):
        tc.skipTest('Node.js unavailable')
    r = subprocess.run(['node', '-e', script], capture_output=True, text=True, timeout=60)
    tc.assertEqual(r.returncode, 0, r.stderr[-3000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def calls(fn):
    """The argument text of every call of fn in app.js's code (never its definition or a comment): each is on one line."""
    out = []
    for line in SRC.splitlines():
        if line.lstrip().startswith('//') or 'function ' + fn + '(' in line:
            continue
        code = re.split(r'\s//\s', line)[0]
        out += re.findall(r'\b' + fn + r'\(([^;]*?)\);', code)
    return out


def at(host, **kw):
    d = dict(host)
    d.update(kw)
    return d


ALL = ("gaEvent('share_open'); gaEvent('share', { method: 'copy' }); gaEvent('screenshot', { method: 'download' }); "
       "gaCard('bus', {}); gaEvent('search'); gaPick('marker', 'auto'); gaEvent('locate', { result: 'found' }); "
       "GA_EV.layers = layerFlags(); FL.markers = true; gaLayers(); 0")


class Hosts(unittest.TestCase):
    def test_events_go_only_where_the_loader_runs(self):
        o = loads(self, [at(SITE, body=ALL), at(at(SITE, hostname='www.philly3d.com'), body=ALL),
                         at(APP_IOS, body=ALL, stub=True), at(APP_ANDROID, body=ALL, stub=True),
                         at(DEV, body=ALL, stub=True), at(ELSEWHERE, body=ALL, stub=True), at(ELSEWHERE, search='?dev=1', body=ALL, stub=True),
                         at(DEV, search='?dev=1', body=ALL, stub=True), at(DEV, search='?dev=1', body=ALL)])
        site, www, ios, android, dev, other, other_dev, dev1, dev1_bare = o
        names = ['share_open', 'share', 'screenshot', 'card_open', 'search', 'select_content', 'locate', 'layer_toggle']
        for s in (site, www):
            self.assertTrue(s['on'] and s['ON_SITE'] and not s['IN_APP'])
            self.assertEqual([e[0] for e in s['events']], names)
            self.assertEqual(s['scripts'], ['https://www.googletagmanager.com/gtag/js?id=G-7VC7EP3YK2'])
            self.assertEqual(s['listen'], [['click', 'gaLinkQuiet', True], ['auxclick', 'gaLinkQuiet', True]], 'the link guard, in the capture phase')
        for s, why in ((ios, 'the iOS app'), (android, "the Android app's https localhost"), (dev, 'a dev host without ?dev=1'),
                       (other, 'another host'), (other_dev, 'another host under ?dev=1'), (dev1_bare, 'a dev host with no gtag of its own')):
            self.assertFalse(s['on'], why)
            self.assertEqual(s['events'], [], why + ' sends nothing, even into a window.gtag that is there')
            self.assertEqual(s['scripts'], [], why + ' loads no gtag.js')
            self.assertEqual(s['dl'], [], why + ' pushes nothing onto a dataLayer')
            if s is not dev1_bare:
                self.assertEqual(s['listen'], [], why + ' takes no click (the app is untouched)')
        self.assertTrue(ios['IN_APP'] and android['IN_APP'])
        # a local dev host under ?dev=1 sends into the stub a test put there, and only there
        self.assertTrue(dev1['dev'] and dev1['DEV_LOCAL'] and not dev1['on'])
        self.assertEqual([e[0] for e in dev1['events']], names)
        self.assertEqual(dev1['scripts'], [])
        for s in (dev1, dev1_bare):
            self.assertEqual(s['listen'], [['click', 'gaLinkQuiet', True], ['auxclick', 'gaLinkQuiet', True]], 'a dev host under ?dev=1 too, so it can be checked')

    def test_the_gate_reads_the_hosts_and_nothing_else(self):
        self.assertIn('const GA_EV = { on: !!(GA_ID && ON_SITE), dev: DEV_LOCAL && /[?&]dev=1\\b/.test(location.search),', GA)
        self.assertIn("if (!GA_EV.on && !(GA_EV.dev && typeof window.gtag === 'function')) return false;", GA)
        self.assertEqual(GA.count("window.gtag('event'"), 1, 'gaEvent is the one sender')
        self.assertEqual(SRC.count("gtag('event'"), 1)
        self.assertEqual(SRC.count('window.gtag('), GA.count('window.gtag('), 'every gtag call is in the loader or gaEvent')

    def test_it_never_throws_or_waits(self):
        o = loads(self, [at(DEV, search='?dev=1', stub='throw', body="[gaEvent('share', { method: 'copy' }), gaEvent('search')]"),
                         at(SITE, body="GA_EV.max = 3; [1, 2, 3, 4, 5].map(() => gaEvent('search'))")])
        self.assertEqual(o[0]['r'], [False, False], 'a gtag that throws costs the page nothing')
        self.assertEqual(o[1]['r'], [True, True, True, False, False], 'at most GA_EV.max a load')
        self.assertEqual(re.search(r'max: (\d+)', GA).group(1), '400')
        self.assertNotIn('await', GA)
        self.assertNotIn('fetch(', GA)


class Params(unittest.TestCase):
    def test_no_event_carries_text_numbers_or_coordinates(self):
        body = r'''[
          gaEvent('search', { search_term: 'society hill towers' }),
          gaEvent('card_open', { content_type: 'Elfreth Alley' }),
          gaEvent('card_open', { content_type: '39.94547,-75.14475' }),
          gaEvent('card_open', { content_type: 39.94547 }),
          gaEvent('select_content', { content_type: 'marker', method: 'tap', item_id: 'marker', page_location: 'https://philly3d.com/#p=1,2,3' }),
          gaEvent('locate', { result: 'found', lat: '39', lon: '75' }),
          gaEvent('layer_toggle', { layer: 'septa', state: 'on', value: 'on' }),
          gaEvent('purchase', { method: 'copy' }),
          gaEvent('page_view'),
          gaEvent('share', { method: 'a'.repeat(33) }),
          gaEvent('share', { method: 'Copy' }),
        ]'''
        s = loads(self, [at(SITE, search='?dpr=1', hash='#p=-1603.0,-802.0,40.0', body=body)])[0]
        self.assertEqual(s['r'], [True, True, True, True, True, True, True, False, False, True, True])
        loc = {'page_location': 'https://philly3d.com/?dpr=1'}
        self.assertEqual(s['events'], [
            ['search', loc], ['card_open', loc], ['card_open', loc], ['card_open', loc],
            ['select_content', dict(loc, content_type='marker', method='tap')],
            ['locate', dict(loc, result='found')],
            ['layer_toggle', dict(loc, layer='septa', state='on')],
            ['share', loc], ['share', loc]])
        for name, p in s['events']:
            self.assertNotIn('#', p['page_location'], "never the hash, which is the view's coordinates")

    def test_every_call_site_sends_fixed_words(self):
        events = set(re.search(r"const GA_EVENTS = new Set\(\[([^\]]*)\]\)", GA).group(1).replace("'", '').replace(' ', '').split(','))
        params = set(re.search(r"const GA_PARAMS = new Set\(\[([^\]]*)\]\)", GA).group(1).replace("'", '').replace(' ', '').split(','))
        self.assertEqual(events, {'share_open', 'share', 'screenshot', 'card_open', 'search', 'select_content', 'locate', 'layer_toggle'})
        self.assertEqual(params, {'method', 'content_type', 'result', 'layer', 'state'})
        lit = r"'[a-z][a-z0-9_]*'"
        word = r"(?:%s|\w+ \? %s : %s)" % (lit, lit, lit)
        helpers = {"'card_open', { content_type: kind }", "'select_content', { content_type: kind, method }", "'locate', { result }",
                   "'layer_toggle', { layer: k, state: f[k] ? 'on' : 'off' }"}
        sites = calls('gaEvent')
        self.assertGreaterEqual(len(sites), 11)
        seen = set()
        for a in sites:
            seen.add(a.split(',')[0].strip("'"))
            if a in helpers:
                continue   # the helpers: their arguments are checked at their own call sites below
            m = re.fullmatch(r"'(\w+)'(?:, \{ (\w+): (%s) \})?" % word, a)
            self.assertIsNotNone(m, 'a gaEvent call with something other than a fixed word: ' + a)
            self.assertIn(m.group(1), events)
            if m.group(2):
                self.assertIn(m.group(2), params)
        self.assertEqual(seen, events, 'every event has a sender, and every sender an event')
        # gaCard's kind: a word, or a choice between words; gaPick's kind a word or a KIND_LABEL key (e.kind)
        cards = calls('gaCard')
        self.assertEqual(len(cards), 17, 'every card renderer but the near me card, one call each')
        near = cut('  function nearCardRender(st) {', '\n  }\n')
        self.assertNotIn('gaCard(', near, 'the near me card opens only inside the city: its card_open would say where you are')
        self.assertNotIn('near_me', SRC)
        for a in cards:
            self.assertRegex(a, r"^(%s|[\w.]+ === '\w+' \? '\w+' : (%s|[\w.]+ === '\w+' \? '\w+' : '\w+')), [\w.]+$" % (lit, lit))
        # no kind names one thing: Glory's card (the one business) is a building, the RiverLink ferry a ship
        kinds = set(re.findall(r"'([a-z_]+)'", ' '.join(re.sub(r"=== '\w+'", '', a) for a in cards)))
        self.assertEqual(kinds, {'museum_ship', 'tree', 'bus', 'trolley', 'building', 'indego', 'plane', 'ship', 'amtrak', 'patco', 'closure',
                                 'market', 'marker', 'art', 'subway_station', 'bus_stop', 'rail_station', 'relief_center', 'library', 'rec_center'})
        self.assertIn("    gaCard('building', st);", SRC)
        self.assertIn("    gaCard('ship', p);   // Round 279: the one ferry", SRC)
        picks = calls('gaPick')
        self.assertEqual(len(picks), 7)
        for a in picks:
            self.assertRegex(a, r"^('(address|route|destination)'|e\.kind|hits\[0\]\.kind), '(auto|tap)'$")
        kinds = re.search(r'const KIND_LABEL = \{(.*?)\};', SRC, re.S).group(1)
        for k in re.findall(r'(\w+): ', kinds):
            self.assertRegex(k, r'^[a-z][a-z0-9_]{0,31}$', 'a search kind gaEvent would drop')
        locs = calls('gaLocate')
        self.assertEqual(sorted(locs), sorted(["'found'", "'found'", "denied ? 'declined' : 'failed'", "'failed'", "err && err.code === 1 ? 'declined' : 'failed'"]))
        # a found position is found wherever it lies: the event never says inside or outside the city
        for fn in ('gaEvent', 'gaCard', 'gaPick', 'gaLocate'):
            for a in calls(fn):
                self.assertNotRegex(a, r"'(inside|outside)'", fn + '(' + a + ')')
        loc = cut('  function locateMe() {', '\n  }\n')
        self.assertEqual(loc.count("locateFix(pos.coords.latitude, pos.coords.longitude, pos.coords.accuracy || 0);\n"), 2, 'its answer is not read for the event')

    def test_nothing_opened_from_the_near_me_card_is_counted(self):
        """Every row of the near me card, run through the card's own click handler: no event. The same actions run straight
        send one card_open each (so the harness would see them), and a quiet card's refresh stays quiet."""
        stubs = r"""
var ALERTS = { sitesKind: 'cool' }, pickedNear = null, cardHold = false, clickFn = null;
var vehinfoEl = { hidden: true }, vehinfoBody = { innerHTML: '', addEventListener(t, f) { if (t === 'click') clickFn = f; } };
function septaEsc(t) { return String(t); }
function nearDist(m) { return m + ' m'; }
function railClock(t) { return t; }
function nearGo() { }
function siteY() { return 0; }
function openCivicCard(rec) { CIVIC }
function openStopCard(rec) { const st = { rec }; STOP }
function indegoCard(st) { INDEGO }
function closureCard(rec) { CLOSURE }
function marketCard(m) { MARKET }
""".replace('CIVIC', card_line('  function civicCard(rec) {')).replace('STOP', card_line('  function stopCard(st) {')) \
            .replace('INDEGO', card_line('  function indegoCard(st) {')).replace('CLOSURE', card_line('  function closureCard(rec) {')) \
            .replace('MARKET', card_line('  function marketCard(m) {'))
        scenario = r"""
const st = { x: 0, z: 0, y: 0, alerts: [], site: { x: 1, z: 1, name: 'A center', addr: '', hours: '', d: 100 },
  bus: [{ rec: { kind: 'bus', n: 'Stop A', x: 1, z: 1 }, d: 50, rows: [] }, { rec: { kind: 'bus', n: 'Stop B', x: 2, z: 2 }, d: 60, rows: [] }],
  rail: { rec: { kind: 'rail', n: 'Station', x: 3, z: 3 }, d: 900, rows: [] },
  bikes: [{ st: { name: 'Dock', x: 4, z: 4, bikes: 3, docksOpen: 5 }, d: 300 }],
  closures: [{ r: { addr: 'Pine St', o: 3, mx: 5, mz: 5 }, d: 200 }],
  markets: [{ m: { n: 'Market', x: 6, z: 6 }, d: 400 }],
  lib: { r: { kind: 'lib', n: 'Library', x: 7, z: 7 }, d: 800 } };
pickedNear = st; nearCardRender(st);
const ev = () => sent.filter((a) => a[0] === 'event').length;
const quiet = [];
for (let k = 0; k < st.acts.length; k++) {
  GA_EV.card = undefined; pickedNear = st; const n0 = ev();
  clickFn({ target: { closest: (sel) => (sel === '.vnear' ? { dataset: { k: String(k) } } : null) } });
  quiet.push(ev() - n0);
}
const after = GA_EV.quiet, n1 = ev();
indegoCard(st.bikes[0].st);   // a refresh of a card a row opened (the last one shown was the library's, so open the dock's first)
GA_EV.card = undefined; pickedNear = st; clickFn({ target: { closest: () => ({ dataset: { k: '4' } }) } }); indegoCard(st.bikes[0].st);
const refresh = ev() - n1 - 1;
const loud = [];
for (let k = 0; k < st.acts.length; k++) { GA_EV.card = undefined; const n0 = ev(); st.acts[k](); loud.push(sent.filter((a) => a[0] === 'event').slice(n0).map((a) => a[2].content_type)); }
({ quiet, after, refresh, loud, rows: st.acts.length })
"""
        s = loads(self, [at(DEV, search='?dev=1', stub=True, body=stubs + NEAR_RENDER + NEAR_CLICK + scenario)])[0]
        r = s['r']
        self.assertEqual(r['rows'], 8, 'a center, two stops, a station, a dock, a closure, a market, a library')
        self.assertEqual(r['quiet'], [0] * 8, 'no row sends anything')
        self.assertFalse(r['after'], 'the quiet ends with the row')
        self.assertEqual(r['refresh'], 0, "a quiet card's refresh stays quiet")
        self.assertEqual(r['loud'], [['relief_center'], ['bus_stop'], ['bus_stop'], ['rail_station'], ['indego'], ['closure'], ['market'], ['library']])
        self.assertIn('    if (act) gaQuiet(act);', NEAR_CLICK)
        self.assertIn('    if (!GA_EV.quiet) gaEvent(\'card_open\', { content_type: kind });', GA)
        # the near me card replaces whatever card was open: opening that one again is counted again
        self.assertIn('    pickedNear = st; nearCardRender(st); vehinfoEl.hidden = false;\n    GA_EV.card = undefined;', SRC)

    def test_search_sends_neither_the_words_nor_the_answer(self):
        sub = cut('  function searchSubmit() {', '\n  }\n')
        self.assertIn("    if (!qy || searchBusy) return;\n    gaEvent('search');", sub)
        for fn in ('gaEvent', 'gaCard', 'gaPick', 'gaLocate'):
            for a in calls(fn):
                for bad in ('qy', 'searchInput', 'display_name', 'textContent', '.name', '.lat', '.lon', '.addr', 'coords', 'camera', 'position'):
                    self.assertNotIn(bad, a, fn + '(' + a + ')')

    def test_cards_count_once_and_layers_count_changes(self):
        body = r'''const a = {}, b = {};
          gaCard('bus', a); gaCard('bus', a); gaCard('bus', b); GA_EV.card = undefined; gaCard('bus', b);
          gaLayers();
          FL.septa = false; gaLayers();
          GA_EV.layers = layerFlags();
          FL.septa = false; gaLayers(); gaLayers();
          FL.markers = true; FL.art = true; gaLayers();
          FL.art = false; gaLayers(); 0'''
        s = loads(self, [at(SITE, body=body)])[0]
        ev = [[n, {k: v for k, v in p.items() if k != 'page_location'}] for n, p in s['events']]
        self.assertEqual(ev[:3], [['card_open', {'content_type': 'bus'}]] * 3, "a card's refresh is no new card; a closed one forgets its record")
        # a sync with no layers taken yet only takes them (the city opening takes them: prefsReady)
        self.assertEqual(ev[3:], [['layer_toggle', {'layer': 'septa', 'state': 'off'}], ['layer_toggle', {'layer': 'markers', 'state': 'on'}],
                                  ['layer_toggle', {'layer': 'art', 'state': 'on'}], ['layer_toggle', {'layer': 'art', 'state': 'off'}]])
        # the wiring: the layers are taken as the city opens, every row's sync asks, and a closed card forgets its record
        self.assertIn('    prefsReady = true;   // the init syncs inside the build steps must not write the blob\n    GA_EV.layers = layerFlags();', SRC)
        self.assertIn("    if (!prefsReady) return;   // the init syncs run before the seed and must not clobber the blob\n    gaLayers();", SRC)
        self.assertIn("new MutationObserver(() => { if (vehinfoEl.hidden) GA_EV.card = undefined; }).observe(vehinfoEl, { attributes: true, attributeFilter: ['hidden'] });", SRC)


class Campaign(unittest.TestCase):
    def test_the_page_view_holds_the_tags_and_the_address_loses_them(self):
        tagged = dict(search='?utm_source=share&utm_medium=copy&dpr=1', hash='#p=-1603.0,-802.0,40.0&t=720')
        o = loads(self, [at(SITE, body="const b = location.search; gtagRun(); gaEvent('share_open'); b", **tagged),
                         at(SITE, body='location.search', **tagged),
                         at(SITE, search='?utm_source=reddit&utm_medium=social&utm_campaign=launch&fbclid=IwAR0x', body='els[0].onerror(); 0'),
                         at(SITE, body='timers[0][0](); 0', **tagged),
                         at(SITE, body="gtagRun(); gtagRun(); els[0].onerror(); timers[0][0](); 0", **tagged),
                         at(SITE, search='?UTM_SOURCE=qr&utm_medium=print', hash='#p=1,2,3', body='gtagRun(); 0'),
                         at(SITE, search='?dpr=1', hash='#p=1,2,3', body='gtagRun(); 0'),
                         at(DEV, search='?dev=1&utm_source=share&utm_medium=native&utm_content=app', hash='#p=1,2,3'),
                         at(APP_IOS, search='?utm_source=share&utm_medium=copy')])
        run, waiting, error, timer, once, upper, plain, dev, app = o
        # the loader as it was, then the get call, then the script: the strip waits for gtag.js to run the config
        self.assertEqual(run['seq'], ['consent', 'js', 'set', 'config', 'get', 'script', 'strip', 'event:share_open'])
        self.assertEqual(run['dl'][3], ['config', 'G-7VC7EP3YK2'], 'the config call as it was before Round 279')
        self.assertEqual(run['dl'][4][:3], ['get', 'G-7VC7EP3YK2', 'session_id'])
        self.assertEqual(run['r'], '?utm_source=share&utm_medium=copy&dpr=1', 'the tags are there while the config call waits')
        self.assertEqual((run['rs'], run['search'], run['hash']), (['/?dpr=1#p=-1603.0,-802.0,40.0&t=720'], '?dpr=1', '#p=-1603.0,-802.0,40.0&t=720'), 'the view stays')
        self.assertEqual(run['events'], [['share_open', {'page_location': 'https://philly3d.com/?dpr=1'}]], 'an event carries the address without them')
        self.assertEqual((run['timers'], run['onerror']), ([20000], ['function']))
        self.assertEqual((waiting['r'], waiting['rs']), ('?utm_source=share&utm_medium=copy&dpr=1', []), 'nothing comes off before gtag.js answers')
        self.assertEqual((error['rs'], error['search']), (['/?utm_source=reddit&utm_medium=social&utm_campaign=launch', '/'], ''),
                         'the click id at once, then a gtag.js that does not load: the tags at once')
        self.assertEqual(error['seq'][:2], ['strip', 'consent'], 'the click id is gone before the loader runs')
        self.assertEqual(timer['rs'], ['/?dpr=1#p=-1603.0,-802.0,40.0&t=720'], 'a gtag.js that never answers: off after CAMPAIGN_WAIT')
        self.assertEqual(len(once['rs']), 1, 'once')
        self.assertEqual((upper['rs'], upper['search']), (['/#p=1,2,3'], ''))
        self.assertEqual((plain['rs'], plain['seq'][-1]), ([], 'script'), 'no tags, no history write')
        # every other host takes them off at once (a dev load under ?dev=1 still reads its flag after), and loads nothing
        self.assertEqual((dev['rs'], dev['search'], dev['dev'], dev['scripts'], dev['timers']), (['/society-hill-towers.html?dev=1#p=1,2,3'], '?dev=1', True, [], []))
        self.assertEqual(dev['GA_PAGE'], 'http://localhost:8917/society-hill-towers.html?dev=1')
        self.assertEqual((app['rs'], app['dl'], app['scripts']), (['/'], [], []))

    def test_click_identifiers_leave_before_the_config(self):
        ids = '&'.join(('%s=%d' % (k.upper() if i % 3 == 0 else k, i)) if i % 4 else k for i, k in enumerate(CLICK_IDS))
        q = '?dpr=1&' + ids + '&utm_source=share&utm_medium=copy&gclidx=1&xfbclid=2&_glx=3'
        o = loads(self, [at(SITE, search=q, hash='#p=1,2,3', body="const b = location.search; gtagRun(); b"),
                         at(SITE, search='?fbclid=IwAR0x', body="const b = location.search; gtagRun(); b"),
                         at(APP_IOS, search='?gclid=1&utm_source=x'), at(ELSEWHERE, search='?MSCLKID=1&lights=x')])
        site, only, app, other = o
        self.assertEqual(site['seq'][:2], ['strip', 'consent'], 'before the loader: gtag.js never reads them')
        self.assertEqual(site['r'], '?dpr=1&utm_source=share&utm_medium=copy&gclidx=1&xfbclid=2&_glx=3', 'every identifier, bare or valued, in any case; the tags wait')
        self.assertEqual((site['search'], site['hash']), ('?dpr=1&gclidx=1&xfbclid=2&_glx=3', '#p=1,2,3'))
        self.assertEqual(site['GA_PAGE'], 'https://philly3d.com/?dpr=1&gclidx=1&xfbclid=2&_glx=3')
        self.assertEqual(len(site['rs']), 2)
        self.assertEqual((only['r'], only['rs'], only['seq'][-1]), ('', ['/'], 'script'), 'nothing left for the strip after the config')
        self.assertEqual(app['rs'], ['/?utm_source=x', '/'])
        self.assertEqual(other['rs'], ['/philly/?lights=x'])
        self.assertIn('  const CLICK_ID = /^(?:' + '|'.join(CLICK_IDS) + ')(?:=|$)/i;', GA)
        self.assertLess(GA.index('  addrStrip((p) => CLICK_ID.test(p));'), GA.index("    window.gtag('config', GA_ID);"))

    def test_the_order_in_the_source(self):
        i_cfg = GA.index("    window.gtag('config', GA_ID);\n")
        i_get = GA.index("    window.gtag('get', GA_ID, 'session_id', campaignStrip);")
        i_err = GA.index('    ga.onerror = campaignStrip;\n    setTimeout(campaignStrip, CAMPAIGN_WAIT);\n    document.head.appendChild(ga);\n  } else campaignStrip();\n')
        self.assertLess(i_cfg, i_get)
        self.assertLess(i_get, i_err)
        self.assertLess(GA.index("window.addEventListener('click', gaLinkQuiet, true); window.addEventListener('auxclick', gaLinkQuiet, true);"), i_err,
                        'the link guard is on the window before gtag.js can load, so it runs first')
        self.assertIn('CAMPAIGN_WAIT = 20000;', GA)
        self.assertIn("      if (keep.length < all.length) history.replaceState(history.state, '', location.pathname + (keep.length ? '?' + keep.join('&') : '') + location.hash);", GA)
        self.assertNotIn('page_location', ''.join(l.split('//')[0] for l in GA[:i_err].splitlines() if not l.lstrip().startswith('//')), 'the loader hands gtag no address: it reads its own')
        self.assertIn('      const p = { page_location: GA_PAGE };', GA)
        self.assertNotIn('history.pushState', SRC)
        # the strip is the only write to the query; the view's own writes keep it
        self.assertEqual(SRC.count('history.replaceState('), 3)
        self.assertIn("    try { history.replaceState(null, '', '#' + s); } catch (e) { }", SRC)

    def test_shared_links_carry_their_tags(self):
        script = ('let IN_APP = false;\n' + SHARE_TAG + '\nconst o = [shareTag("", "copy"), shareTag("", "native"), shareTag("?lights=eagles", "copy"),'
                  ' shareTag("?utm_source=reddit&utm_medium=social&lights=x", "native"), shareTag("?lights=x&fbclid=Iw&bands=1", "copy")];'
                  ' IN_APP = true; o.push(shareTag("", "copy"), shareTag("?lights=x", "native"));'
                  ' IN_APP = false; o.push(shareTag("?GCLID=1&lights=x&utm_source&_gl=1*a*_ga*MTI&bands=1&msclkid", "copy"), shareTag("?utm_Medium", "copy"),'
                  ' shareTag("?gclidx=1&xutm_source=2&lights=x", "copy"), shareTag("?' + '&'.join(CLICK_IDS) + '", "native"));'
                  ' console.log(JSON.stringify(o));')
        self.assertEqual(node(self, script), [
            '?utm_source=share&utm_medium=copy', '?utm_source=share&utm_medium=native', '?lights=eagles&utm_source=share&utm_medium=copy',
            '?lights=x&utm_source=share&utm_medium=native', '?lights=x&bands=1&utm_source=share&utm_medium=copy',
            '?utm_source=share&utm_medium=copy&utm_content=app', '?lights=x&utm_source=share&utm_medium=native&utm_content=app',
            '?lights=x&bands=1&utm_source=share&utm_medium=copy', '?utm_source=share&utm_medium=copy',
            '?gclidx=1&xutm_source=2&lights=x&utm_source=share&utm_medium=copy', '?utm_source=share&utm_medium=native'])
        self.assertIn("  function shareLink(medium) { return SITE_URL + shareTag('', medium || 'copy') + '#' + viewState(true); }", SRC)
        self.assertIn("    const url = SITE_URL + shareTag(shareQuery(), 'copy') + '#' + viewState(true);", SRC)
        self.assertIn("    const u = shareLink('copy');\n    shareUrlEl.value = u;\n    gaEvent('share', { method: 'copy' });", SRC)
        self.assertIn("      const u = shareLink('native');", SRC)
        self.assertIn(".then(() => { gaEvent('share', { method: 'native' }); }, () => { });", SRC)

    def test_a_shared_link_keeps_the_kept_fit(self):
        qs = ['', '?utm_source=share&utm_medium=copy', '?utm_source=share&utm_medium=native&utm_content=app', '?fbclid=IwAR0x',
              '?dev=1&utm_source=qr&utm_medium=print&utm_campaign=poster', '?UTM_SOURCE=qr&Utm_Medium=print', '?GCLID=1&_gl=1*a&igshid',
              '?' + '&'.join(k + '=1' for k in CLICK_IDS),
              '?utm_source=share&wx=snow', '?utm=1', '?utmx_source=1', '?utm_source=share&memo=0', '?gclidx=1', '?_glx=1']
        script = ("const BUILD_ID = 'b', indexedDB = {};\nconst on = (search) => { const location = { search };\n"
                  + MEMO.replace('  const LMEMO_ON = ', '  return ', 1) + '\n};\nconsole.log(JSON.stringify(' + json.dumps(qs) + '.map(on)));')
        got = dict(zip(qs, node(self, script)))
        for q in qs[:8]:
            self.assertTrue(got[q], q)
        for q in qs[8:]:
            self.assertFalse(got[q], q)
        self.assertIn('      || /^(utm_[a-z_]+|' + '|'.join(CLICK_IDS) + ')(=|$)/i.test(kv));', MEMO)


class Links(unittest.TestCase):
    def test_no_click_on_a_link_reaches_another_listener(self):
        body = r"""
var folds = []; var creditFold = (w) => folds.push(w);
const guard = {}; for (const l of listeners) guard[l[0]] = l[1];
const link = (href, chip) => ({ getAttribute: () => href, closest: (sel) => (sel === '#creditchip' && chip ? {} : null) });
const run = (type, a) => {
  const e = { type, stopped: 0, prevented: 0, target: { closest: (sel) => (sel === 'a[href], area[href]' ? a : null) },
    stopImmediatePropagation() { this.stopped++; }, stopPropagation() { this.stopped += 10; }, preventDefault() { this.prevented++; } };
  guard[type](e); return [e.stopped, e.prevented];
};
const r = [run('click', link('https://property.phila.gov/?p=888888888')), run('auxclick', link('https://property.phila.gov/?p=888888888')),
  run('click', link('https://www.phmc.state.pa.us/portal/communities/pa-heritage/x.pdf')), run('click', link('blob:https://philly3d.com/0f2c')),
  run('click', link('https://philly3d.com/privacy.html')), run('click', link('#')), run('click', null),
  run('click', link('https://www.openstreetmap.org/copyright', true))];
const n0 = folds.length; for (const t of timers) if (t[1] === 0) t[0]();
({ r, folds, n0 })
"""
        s = loads(self, [at(SITE, body=body)])[0]['r']
        self.assertEqual(s['r'], [[1, 0], [1, 0], [1, 0], [1, 0], [1, 0], [0, 0], [0, 0], [1, 0]],
                         'every link but an in-page one stopped before any other listener, and none of their defaults prevented')
        self.assertEqual((s['n0'], s['folds']), (0, ['link']), "the credit chip's OpenStreetMap link still folds it, a task later")
        self.assertNotIn('preventDefault', GUARD, 'the browser opens the link as it always did')
        self.assertIn('e.stopImmediatePropagation();', GUARD)

    def test_the_page_feeds_neither_site_search_nor_form_tracking(self):
        # Enhanced measurement's site search reads q, s, search, query and keyword from the address; the page writes its hash
        # (updateHash), the campaign strip, and the skyline theme's lights and bands (and ?zbuf=log on a failed float depth)
        for q in ('q', 's', 'search', 'query', 'keyword'):
            self.assertNotRegex(SRC, r"searchParams\.(set|append)\('%s'" % q)
        self.assertEqual(re.findall(r"searchParams\.(?:set|append)\('(\w+)'", SRC), ['zbuf', 'lights', 'bands'])
        share = cut('  const shareQuery = () => {', '\n  };\n')
        self.assertIn("for (const k of ['lights', 'bands'])", share)
        for f in ('template.html', 'about_body.html', 'app.js', 'privacy.html'):
            t = (ROOT / f).read_text()
            self.assertNotRegex(t, r"<form\b|createElement\(['\"]form", f + ' has no form for form tracking')


class Visits(unittest.TestCase):
    def run_visits(self, body, site='true', broken=False):
        script = (("const store = new Map(), writes = [];\nconst localStorage = { getItem: (k) => (store.has(k) ? store.get(k) : null), "
                   "setItem: (k, v) => { if (BROKEN) throw new Error('quota'); writes.push(k); store.set(k, String(v)); } };\n"
                   "function keepSet() { throw new Error('the visit count is no kept choice'); }\n"
                   "const ON_SITE = %s, BROKEN = %s;\n" % (site, 'true' if broken else 'false'))
                  + VIS + '\nconst out = (() => { ' + body + ' })();\nconsole.log(JSON.stringify({ out, store: [...store], writes }));')
        return node(self, script)

    def test_the_buckets(self):
        o = self.run_visits('return [0, 1, 2, 3, 4, 5, 6, 19, 20, 21, 22, 500, 99999].map(visitBucket);')
        self.assertEqual(o['out'], ['', 1, 2, 3, 3, 3, 6, 6, 6, 21, 21, 21, 21])

    def test_the_count_and_its_window(self):
        M = 60000
        o = self.run_visits('const T = 1.8e12, r = []; '
                            'r.push(visitCount(T)); r.push(visitCount(T + 5 * %d)); r.push(visitCount(T + 29 * %d)); '   # a reload inside the window
                            'r.push(visitCount(T + 31 * %d)); '                                                           # a new visit
                            'for (let i = 2; i <= 25; i++) r.push(visitCount(T + i * 1440 * %d)); '                        # a visit a day
                            'r.push(visitCount(T - 1e9)); return r;' % (M, M, M, M))
        r = o['out']
        self.assertEqual(r[:4], [1, 1, 1, 2])
        self.assertEqual(r[4:9], [3, 3, 3, 6, 6], 'the third to the seventh')
        self.assertEqual(r[-2], 21)
        self.assertEqual(r[-1], 21, 'a clock set back counts a new visit, never a smaller bucket')
        (key, val), = o['store']
        self.assertEqual(key, 'philly3d.visits')
        v = json.loads(val)
        self.assertEqual(set(v), {'n', 't'}, 'the count and when the visit began, nothing else')
        self.assertEqual(len(o['writes']), 1 + 1 + 24 + 1, 'a write a counted visit, none for a reload inside the window')

    def test_the_website_only(self):
        o = self.run_visits('return visitCount(1.8e12);', site='false')
        self.assertEqual((o['out'], o['store'], o['writes']), ('', [], []), 'the app and every other host: nothing counted, kept or sent')
        self.assertEqual(self.run_visits('return visitCount(1.8e12);', broken=True)['out'], '', 'storage refused: nothing known')
        o = self.run_visits("store.set('philly3d.visits', '{oops'); return visitCount(1.8e12);")
        self.assertEqual(o['out'], 1, 'a broken record starts again')
        self.assertIn("    if (!ON_SITE) return '';\n", VIS)
        self.assertNotIn('keepSet', VIS)
        self.assertNotIn('philly3d.visits', re.search(r'const KEPT_KEYS = \[[^\]]*\]', SRC).group(0), 'no copy in the app')

    def test_the_beacon_and_the_reader(self):
        self.assertIn("      { const vc = f(() => VISIT.b); if (vc) o.vc = vc; }", SRC)
        self.assertIn("wn: LINK.err + MEAS.err, ix: f(() => PROBE4.ix) };   // Round 255: ix, the IndexedDB probe\n", SRC)
        b = SRC[SRC.index('  async function build() {'):]
        self.assertLess(b.index('VISIT.b = visitCount(Date.now());'), b.index("beacon('ready'"))
        py = BEACONS_PY.read_text()
        self.assertIn("READY2 += ('vc',)", py)
        self.assertIn("VISITS = {'1': 'first', '2': 'second', '3': '3-5', '6': '6-20', '21': '21+'}", py)
        # the app declares no product interaction, and nothing it sends needs one
        pm = ROOT.parent / 'app' / 'ios' / 'App' / 'App' / 'PrivacyInfo.xcprivacy'
        if pm.exists():
            self.assertNotIn('ProductInteraction', pm.read_text())


class Policy(unittest.TestCase):
    def test_the_privacy_policy_says_so(self):
        t = re.sub(r'\s+', ' ', (ROOT / 'privacy.html').read_text())
        for s in ('It also records which features you use, never what you type or where you are',
                  'the kind of card you opened (a bus, a building or a historical marker, for example) but not which one',
                  'that you searched and the kind of result you chose but not your words',
                  'the page takes tags like this out of the address bar as soon as the visit has been counted.',
                  'Identifiers that other services add to links, such as fbclid or gclid, are taken out before Google Analytics reads the address, and a link copied or sent from Philly3D never carries them.',
                  'Links you follow from the model are not reported.',
                  'but not which one, and nothing opened from the list of what is near you,',
                  'on the website a count of your visits from this browser and when the last one began',
                  'except that the website reports the count of visits as a rough range',
                  'On the website, the report sent when the model has loaded also says roughly how many times this browser has visited: the first time, the second, three to five, six to twenty, or more than twenty, never the exact number.',
                  'On the website, Google Analytics counts only that the button was used and whether a position was found.',
                  'and that you used the locate button and whether it found a position.',
                  'Your location never leaves your device.',
                  'The Philly3D apps for iPhone, iPad and Android do not include Google Analytics.'):
            self.assertIn(s, t)
        for bad in ('—', '–', '·', 'first of these reports', 'inside Philadelphia', 'outside it'):
            self.assertNotIn(bad, t)


if __name__ == '__main__':
    unittest.main()
