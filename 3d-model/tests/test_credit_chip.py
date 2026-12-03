"""Round 277 (the Dec 2 plan's F2): the on-screen credit that folds away.

OpenStreetMap's attribution guideline wants the credit on the map itself, readable without a tap; it may fold away after
about five seconds or at the first interaction. Since Round 87 the credit had lived only in the About panel (Mike's call
then; he approved this change with the plan). So #creditchip (never the old #osmcredit, which stays gone) shows from
Enter in the bottom left corner, clear of the thumb pads: "Map data (c) OpenStreetMap" with the name linked as the About
panel links it, "Trains: Amtraker" only while the Trains layer is on, and a Credits word that opens the About panel. It
folds five seconds after the veil's fade or at the first touch, click, scroll or key, fades, and leaves the tab order.
While the first-run guide is up it waits behind the cards and its five seconds start when the guide closes; nothing folds
it in the 0.7 s a view takes to open (a double tap on Enter). ?credit=0 never shows it, and a copied link never carries
that flag; the hatch costs the load nothing else (the review: the flag is on the street lettering memo's allow-list, so
a load with it still reads its kept fit). The About panel says the map databases derived from OpenStreetMap are
available under the Open Database License on request.

The markup, the style and the wiring are read as text; the chip's own block is cut from app.js and run under Node
against a small stand-in for the page."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / 'app.js').read_text()
TPL = (ROOT / 'template.html').read_text()
CSS = (ROOT / 'style.css').read_text()
ABOUT = (ROOT / 'about_body.html').read_text()
BAD = ('—', '–', '·', '‧', '∙', '⋅', '·', '•')   # no em dash, en dash, middot or any of its look-alikes
OSM = 'https://www.openstreetmap.org/copyright'


def cut(a, b, text=SRC):
    i = text.index(a)
    return text[i:text.index(b, i + len(a))]


CHIP = re.search(r'<div id="creditchip".*?</div>', TPL, re.S).group(0)
BLOCK = cut('  const CREDIT_ON = ', '\n  // ---------------------------------------------------------------- live flights')
NOTES = cut('  // ---- the on-screen credit (Round 277', '  const CREDIT_ON = ')
MEMO = cut('  const LMEMO_ON = ', '\n  const LMEMO = {')   # Round 276's switch for the street lettering's kept fit: one statement, its query allow-list on the second line


class Read(HTMLParser):
    """Every string of a fragment a person reads or hears: (kind, text), and the tags with their attributes."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.strings, self.tags = [], []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        for k, v in attrs:
            if v and k in ('title', 'aria-label', 'alt', 'placeholder'):
                self.strings.append((tag + '@' + k, v))

    def handle_data(self, data):
        if data.strip():
            self.strings.append(('text', data.strip()))


def read(fragment):
    p = Read()
    p.feed(fragment)
    p.close()
    return p


def rule(selector, text=CSS):
    """The declarations of the first rule whose selector is exactly this one, as a dict."""
    m = re.search(r'(?m)^' + re.escape(selector) + r' \{([^}]*)\}', text)
    assert m, selector
    return {k.strip(): v.strip() for k, v in (d.split(':', 1) for d in m.group(1).split(';') if ':' in d)}


class Markup(unittest.TestCase):
    def test_the_chip_is_in_the_page_with_the_openstreetmap_link(self):
        self.assertEqual(TPL.count('id="creditchip"'), 1)
        self.assertTrue(CHIP.startswith('<div id="creditchip" role="note" aria-label="Map credits" hidden>'), 'hidden until Enter shows it')
        p = read(CHIP)
        links = [a for t, a in p.tags if t == 'a']
        self.assertEqual(len(links), 2)
        # the name is linked the way the About panel links it: a new tab on the web, the device's browser from the app
        self.assertEqual(links[0], {'href': OSM, 'target': '_blank', 'rel': 'noopener'})
        self.assertIn('<a href="' + OSM + '" target="_blank" rel="noopener">OpenStreetMap</a>', CHIP)
        about = TPL[TPL.index('<div id="about"'):]
        self.assertIn('<a href="' + OSM + '" target="_blank" rel="noopener">OpenStreetMap</a>', about, 'the About panel keeps its own')
        self.assertEqual(links[1], {'href': '#', 'id': 'creditMore', 'title': 'Data and credits'})
        self.assertEqual([t for k, t in p.strings if k == 'text'], ['Map data ©', 'OpenStreetMap', 'Trains: Amtraker', 'Credits'])
        self.assertIn('<span id="creditTrains" hidden>Trains: Amtraker</span>', CHIP, 'the trains\' credit is off until the layer says otherwise')

    def test_it_is_inside_the_page_that_enter_opens_and_first_in_its_tab_order(self):
        ui = TPL[TPL.index('<div id="appUI" inert>'):TPL.index('<div id="veil"')]
        self.assertIn(CHIP, ui, 'inert with the rest of the page until Enter')
        self.assertLess(ui.index('<canvas id="gl"'), ui.index(CHIP))
        # measured with real keys (Round 277): from the Enter button, at the page's end, one Tab goes out to the browser's
        # own controls and the next comes back in at the page's first link, which is the chip's while it shows
        before = ui[:ui.index(CHIP)]
        self.assertEqual(re.findall(r'<(?:button|a|input|select)\b', before), [], 'nothing a Tab stops at stands before it')

    def test_its_strings_carry_no_em_dash_or_middot(self):
        found = read(CHIP).strings
        self.assertEqual([k for k, _ in found], ['div@aria-label', 'text', 'text', 'text', 'a@title', 'text'])
        for kind, text in found:
            for ch in BAD:
                self.assertNotIn(ch, text, kind)
        for ent in ('&mdash;', '&ndash;', '&middot;', '&bull;', '&#8212;', '&#183;', '&#x2014;', '&#xb7;'):
            self.assertNotIn(ent, CHIP.lower())

    def test_the_old_credit_line_stays_gone(self):
        for name, text in (('template.html', TPL), ('style.css', CSS), ('app.js', SRC.replace(NOTES, ''))):
            self.assertNotIn('osmcredit', text, name)
        self.assertEqual(NOTES.count('#osmcredit'), 1, 'named once, in the notes, as what this is not')


class About(unittest.TestCase):
    def test_the_open_database_license_offer(self):
        text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', ABOUT))
        want = 'The map databases this page carries that are derived from OpenStreetMap are available under the Open Database License on request.'
        self.assertEqual(text.count(want), 1)
        for ch in BAD:
            self.assertNotIn(ch, want)
        self.assertIn('<p id="aboutOdbl">', ABOUT)
        # the panel's formal credits still open with OpenStreetMap, linked, and the policy link still stands above them
        panel = TPL[TPL.index('<div id="about"'):]
        self.assertLess(panel.index('{{ABOUT_BODY}}'), panel.index('id="aboutPrivacy"'))
        self.assertLess(panel.index('id="aboutPrivacy"'), panel.index('<div class="credits">'))
        self.assertIn('Building footprints and streets &copy; <a href="' + OSM + '" target="_blank" rel="noopener">OpenStreetMap</a> contributors (ODbL).', panel)


class Style(unittest.TestCase):
    def test_the_chip_takes_no_tap_only_its_links_while_it_shows(self):
        chip = rule('#creditchip')
        self.assertEqual(chip['pointer-events'], 'none')
        self.assertEqual(chip['position'], 'fixed')
        self.assertEqual(chip['opacity'], '0')
        self.assertEqual(chip['transition'], 'opacity 0.4s ease')
        self.assertEqual(rule('#creditchip.on'), {'opacity': '1'})
        self.assertEqual(rule('#creditchip a')['pointer-events'], 'none', 'a fading chip takes no tap')
        self.assertEqual(rule('#creditchip.on a'), {'pointer-events': 'auto'})
        # every other pointer-events in its rules is one of those three
        mine = re.findall(r'(?m)^(#creditchip[^{]*)\{([^}]*)\}', CSS)
        self.assertEqual(sorted(s.strip() for s, body in mine if 'pointer-events' in body), ['#creditchip', '#creditchip a', '#creditchip.on a'])

    def test_it_is_under_every_panel_and_the_veil(self):
        z = int(rule('#creditchip')['z-index'])
        for sel in ('#timepanel', '#searchpanel', '#layerspanel', '#sharepanel', '#about', '#guide', '#veil'):
            self.assertLess(z, int(rule(sel)['z-index']), sel)
        self.assertGreater(z, int(rule('.pad')['z-index']))
        self.assertEqual(z, int(rule('#hint')['z-index']))

    def test_it_is_clear_of_the_thumb_pads_on_a_touch_device(self):
        pad, px = rule('.pad'), lambda v: float(re.fullmatch(r'(-?[\d.]+)px', v).group(1))
        pad_far = px(rule('#padL')['left']) + px(pad['width'])            # the Move pad's inner edge: 22 + 108
        self.assertEqual(px(rule('#padL')['left']), px(rule('#padR')['right']))
        touch = rule('#creditchip.touch')
        left = px(touch['left'])
        self.assertGreaterEqual(left, pad_far + 12, 'beside the Move pad, never on it')
        m = re.fullmatch(r'calc\(100vw - ([\d.]+)px\)', touch['max-width'])
        self.assertGreaterEqual(float(m.group(1)) - left, pad_far + 12, 'and as clear of the Look pad at its widest')
        # level with the pads' foot, and never under the home indicator, whatever its safe area is
        self.assertEqual(touch['bottom'], 'max(' + pad['bottom'] + ', env(safe-area-inset-bottom, 0px))')
        self.assertEqual(rule('#creditchip')['flex-wrap'], 'wrap', 'a narrow phone wraps the parts, it never runs under the Look pad')
        # .touch out-ranks the small-window rules below (an id and a class against an id), and names all three they set
        self.assertEqual(sorted(touch), ['bottom', 'left', 'max-width'])
        self.assertIn("    creditEl.classList.toggle('touch', isTouch);", BLOCK)

    def test_a_computer_stands_it_over_the_hint_and_a_small_window_clear_of_the_view_card(self):
        chip, px = rule('#creditchip'), lambda v: float(re.fullmatch(r'(-?[\d.]+)px', v).group(1))
        hint = re.search(r'(?m)^#hint \{ border: 1px solid var\(--line\);[^}]*\}', CSS).group(0)      # the atlas restyle, the one in force
        hb, hl = float(re.search(r'bottom: ([\d.]+)px', hint).group(1)), float(re.search(r'left: ([\d.]+)px', hint).group(1))
        pad_v = float(re.search(r'padding: ([\d.]+)px', hint).group(1))
        hint_top = hb + 2 * pad_v + 13 + 2                                  # one 10 px line (13 px tall, measured), the padding, the border: 57
        self.assertEqual(px(chip['left']), hl, 'on the hint\'s own left edge')
        self.assertGreaterEqual(px(chip['bottom']), hint_top + 6)
        # a narrow window drops the hint (and the brand) but keeps the view card along the bottom: the chip stands over it
        narrow = '@media (max-width: 680px) { #creditchip { left: 12px; bottom: 70px; max-width: calc(100vw - 24px); } }'
        short = '@media (max-height: 540px) { #creditchip { left: 12px; bottom: 14px; max-width: calc(100vw - 24px); } }'
        self.assertIn(narrow, CSS)
        self.assertIn(short, CSS)
        self.assertLess(CSS.index(narrow), CSS.index(short), 'a window both narrow and short shows neither: the short rule has the last word')
        self.assertLess(CSS.index('\n#creditchip {'), CSS.index(narrow))
        q = CSS[CSS.index('@media (max-width: 680px) {\n  #brand { display: none; }'):]
        q = q[:q.index('\n}\n')]
        self.assertIn('#hint { display: none; }', q)
        card = re.search(r'#viewcontext \{ right: 12px; bottom: ([\d.]+)px; padding: ([\d.]+)px 12px; \}', q)
        card_top = float(card.group(1)) + 2 * float(card.group(2)) + 29 + 2    # its two lines (29 px, measured), the padding, the border: 63
        self.assertGreaterEqual(70, card_top + 6)
        # a short window (and every phone held sideways) shows neither the hint nor the card
        q = CSS[CSS.index('@media (max-height: 540px) {\n  #brand { top: 12px; }'):]
        self.assertIn('#hint, #viewcontext { display: none; }', q[:q.index('\n}\n')])

    def test_the_parts_are_set_apart_by_a_hairline(self):
        self.assertEqual(rule('#creditchip > span + span'), {'padding-left': '11px', 'border-left': '1px solid var(--line-strong)'})
        self.assertEqual(CHIP.count('<span'), 3)
        for sel, body in re.findall(r'(?m)^(#creditchip[^{]*)\{([^}]*)\}', CSS):
            self.assertNotIn('content:', body, sel)                          # no separator character is ever drawn


HARNESS = r'''
const location = { search: SEARCH };
const isTouch = TOUCH;
let now = 1000;
const performance = { now: () => now };
const timers = []; let tid = 0;
const setTimeout = (fn, ms) => { timers.push({ id: ++tid, fn, at: now + (ms || 0) }); return tid; };
const clearTimeout = (id) => { const i = timers.findIndex((t) => t.id === id); if (i >= 0) timers.splice(i, 1); };
const advance = (ms) => {   // the timers due in the next ms run in order, each at its own moment
  const end = now + ms;
  for (;;) { timers.sort((a, b) => a.at - b.at || a.id - b.id); const t = timers[0]; if (!t || t.at > end) break; timers.shift(); now = t.at; t.fn(); }
  now = end;
};
function node(id, kids) {
  const cls = new Set(), attrs = {}, on = {};
  const e = { nodeType: 1, id: id || '', hidden: false, inert: false, hover: false, parent: null, children: kids || [], on, attrs, cls,
    classList: { add: (c) => cls.add(c), remove: (c) => cls.delete(c), contains: (c) => cls.has(c), toggle: (c, f) => { if (f) cls.add(c); else cls.delete(c); } },
    setAttribute: (k, v) => { attrs[k] = String(v); }, removeAttribute: (k) => { delete attrs[k]; },
    get offsetWidth() { e.flushed = [...cls].join(' ') + (e.hidden ? ' hidden' : ''); return 200; },   // what stood when the style was flushed
    matches: (s) => (s === ':hover' ? e.hover : false),
    contains: (o) => { if (!o || o.nodeType !== 1) throw new TypeError('contains: not a Node'); for (let q = o; q; q = q.parent) if (q === e) return true; return false; },
    closest: (s) => { for (let q = e; q; q = q.parent) if (q.tag === s) return q; return null; },
    addEventListener: (t, fn) => { (on[t] = on[t] || []).push(fn); },
    getBoundingClientRect: () => ({ left: 144, top: 387, width: 300, height: 31 }),
    blur: () => { if (document.activeElement === e) { document.activeElement = body; blurred.push(e.id); } } };
  for (const k of e.children) k.parent = e;
  return e;
}
const blurred = [];
const osm = node('osm'); osm.tag = 'a'; osm.textContent = 'OpenStreetMap';
const s1 = node('', [osm]); s1.textContent = 'Map data (c) OpenStreetMap';
const trains = node('creditTrains'); trains.hidden = true; trains.textContent = 'Trains: Amtraker';
const more = node('creditMore'); more.tag = 'a'; more.textContent = 'Credits';
const s3 = node('', [more]); s3.textContent = 'Credits';
const chip = HAS_CHIP ? node('creditchip', [s1, trains, s3]) : null; if (chip) chip.hidden = true;
const body = node('body'), canvas = node('gl');
const document = { activeElement: body, getElementById: (id) => (id === 'creditchip' ? chip : id === 'creditTrains' ? (chip ? trains : null) : null) };
const getComputedStyle = (el) => ({ opacity: el.cls.has('on') ? '1' : '0' });
const wl = [];   // the window's listeners: [type, fn, capture, passive]
const window = { __dbg: DBG,
  addEventListener: (t, fn, o) => { wl.push([t, fn, !!(o && o.capture), !!(o && o.passive)]); },
  removeEventListener: (t, fn, o) => { const i = wl.findIndex((l) => l[0] === t && l[1] === fn && l[2] === !!(o && o.capture)); if (i >= 0) wl.splice(i, 1); } };
const fire = (type, o) => { const e = Object.assign({ type, target: canvas }, o || {}); for (const l of wl.slice()) if (l[0] === type) l[1](e); return e; };
const veilCls = new Set(), veil = { classList: { contains: (c) => veilCls.has(c) } };
const enterL = [], btnEnter = { addEventListener: (t, fn) => { if (t === 'click') enterL.push(fn); } };
const enter = (gate) => { for (const fn of enterL) fn(); if (!gate) veilCls.add('hidden'); advance(0); };   // the chip's listener first, then the page's handler hides the veil
const GUIDE = { open: false }, AMTRAK = { on: true };
let septaCanFetch = true, aboutOpened = 0;
function openAbout() { aboutOpened++; }
BLOCK
const click = (el) => { const e = { target: el, prevented: false, preventDefault() { e.prevented = true; } }; for (const fn of (chip.on.click || [])) fn(e); return e; };
const st = () => ({ state: CREDIT.state, why: CREDIT.why, on: chip ? chip.cls.has('on') : null, hidden: chip ? chip.hidden : null, inert: chip ? chip.inert : null,
  aria: chip ? chip.attrs['aria-hidden'] || '' : null, touch: chip ? chip.cls.has('touch') : null, trains: !trains.hidden, listeners: wl.map((l) => l[0]).join(','), timers: timers.length });
const out = {};
'''


def run(body, search='', touch=False, has_chip=True, dbg='undefined'):
    h = HARNESS.replace('SEARCH', json.dumps(search)).replace('TOUCH', 'true' if touch else 'false').replace('HAS_CHIP', 'true' if has_chip else 'false').replace('DBG', dbg)
    i = h.rindex('\nBLOCK\n')
    script = h[:i] + '\n' + BLOCK + '\n' + h[i + len('\nBLOCK\n'):] + body + '\nconsole.log(JSON.stringify(out));'
    r = subprocess.run(['node', '-e', script], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise AssertionError(r.stderr[-3000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


SHOWN = {'state': 'shown', 'why': '', 'on': True, 'hidden': False, 'inert': False, 'aria': '', 'touch': False, 'trains': True,
         'listeners': 'pointerdown,wheel,keydown', 'timers': 1}


def folded(why, **more):
    return dict({'state': 'folded', 'why': why, 'on': False, 'hidden': False, 'inert': True, 'aria': 'true', 'touch': False, 'trains': True,
                 'listeners': '', 'timers': 1}, **more)


@unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
class Behaviour(unittest.TestCase):
    def test_enter_shows_it_and_five_seconds_of_clear_view_fold_it(self):
        r = run(r'''
out.boot = st(); out.enterListeners = enterL.length;
enter();
out.shown = st(); out.flushed = chip.flushed; out.left = creditProbe().left;
advance(5699); out.before = st();
advance(1); out.at = st(); out.opt = [CREDIT_OPT.capture, CREDIT_OPT.passive];
advance(449); out.fading = st();
advance(1); out.gone = st();
advance(60000); out.later = st();
''')
        self.assertEqual(r['boot'], {'state': 'off', 'why': '', 'on': False, 'hidden': True, 'inert': False, 'aria': '', 'touch': False, 'trains': False, 'listeners': '', 'timers': 0})
        self.assertEqual(r['enterListeners'], 1)
        self.assertEqual(r['shown'], SHOWN)
        self.assertEqual(r['flushed'], '', 'unhidden and still clear when the style is flushed, so the fade in runs')
        self.assertEqual(r['left'], 5700, 'five seconds after the veil\'s 0.7 s fade')
        self.assertEqual(r['before'], SHOWN)
        self.assertEqual(r['at'], folded('time'))
        self.assertEqual(r['opt'], [True, True], 'the capture phase, and passive: a wheel listener must never hold a scroll')
        self.assertEqual(r['fading'], folded('time'), 'still fading')
        gone = folded('time', hidden=True, timers=0)
        self.assertEqual(r['gone'], gone, 'out of the page when the fade has ended')
        self.assertEqual(r['later'], gone)

    def test_the_first_touch_click_scroll_or_key_folds_it(self):
        for kind, ev, why in (('pointerdown', '{}', 'touch'), ('wheel', '{}', 'scroll'), ('keydown', '{ key: "w" }', 'key'), ('keydown', '{ key: "Escape" }', 'key'),
                              ('keydown', '{ key: " " }', 'key'), ('keydown', '{ key: "ArrowUp" }', 'key')):
            r = run('enter(); advance(900); fire(%s, %s); out.a = st(); fire(%s, %s); out.b = st();' % (json.dumps(kind), ev, json.dumps(kind), ev))
            self.assertEqual(r['a'], folded(why), kind + ' ' + ev)
            self.assertEqual(r['b'], folded(why), 'once: the listeners came off at the fold')

    def test_tab_and_the_bare_modifiers_do_not_fold_it(self):
        r = run(r'''
enter(); advance(800);                                           // past the opening, so it is these keys' own rule that holds
for (const key of ['Tab', 'Shift', 'Control', 'Alt', 'Meta']) fire('keydown', { key });
out.kept = st();
document.activeElement = osm; advance(4900); out.focused = st(); out.leftFocused = creditProbe().left;   // the clock runs out with the focus in it
advance(3000); out.stillFocused = st();
fire('keydown', { key: 'Enter', target: osm }); out.itsOwnKey = st();
document.activeElement = body; advance(1000); out.left = st();
''')
        self.assertEqual(r['kept'], SHOWN, 'they are how a keyboard reaches its links')
        self.assertEqual(r['focused'], SHOWN)
        self.assertEqual(r['leftFocused'], 1000, 'asked again in a second')
        self.assertEqual(r['stillFocused'], SHOWN)
        self.assertEqual(r['itsOwnKey'], SHOWN, 'Enter on its own link is the link\'s')
        self.assertEqual(r['left'], folded('time'))

    def test_the_pointer_resting_on_it_holds_the_clock(self):
        r = run(r'''
enter(); chip.hover = true; advance(9000); out.hover = st();
fire('pointerdown', { target: osm }); out.itsOwnTap = st();
chip.hover = false; advance(1000); out.off = st();
''')
        self.assertEqual(r['hover'], SHOWN)
        self.assertEqual(r['itsOwnTap'], SHOWN, 'a tap on its own link is the link\'s, or the fold would swallow the click')
        self.assertEqual(r['off'], folded('time'))

    def test_a_target_that_is_no_element_is_no_trouble(self):
        r = run("enter(); advance(800); fire('keydown', { key: 'w', target: window }); out.a = st();")
        self.assertEqual(r['a'], folded('key'))

    def test_nothing_folds_it_while_the_view_is_still_opening(self):
        # the second tap of a double tap on Enter lands on the city 150 to 300 ms on, under the fading veil
        r = run(r'''
enter(); advance(150); fire('pointerdown', {}); out.doubleTap = st();
advance(300); fire('keydown', { key: 'w' }); fire('wheel', {}); out.early = st();
advance(249); fire('pointerdown', {}); out.at699 = st();
advance(1); fire('pointerdown', {}); out.at700 = st();
''')
        self.assertEqual(r['doubleTap'], SHOWN, 'it must not fold a credit nobody has seen')
        self.assertEqual(r['early'], SHOWN)
        self.assertEqual(r['at699'], SHOWN)
        self.assertEqual(r['at700'], folded('touch'), 'the veil has faded: the next touch is a touch on the city')
        # left alone after the double tap it still folds on its clock
        r = run("enter(); advance(150); fire('pointerdown', {}); advance(5549); out.a = st(); advance(1); out.b = st();")
        self.assertEqual((r['a'], r['b']), (SHOWN, folded('time')))
        # the same after the guide's last button: its second tap is not yet a touch on the city
        r = run(r'''
enter(); advance(900); GUIDE.open = true; advance(8000); GUIDE.open = false; creditResume();
advance(200); fire('pointerdown', {}); out.doubleTap = st(); advance(500); fire('pointerdown', {}); out.after = st();
''')
        self.assertEqual(r['doubleTap'], SHOWN)
        self.assertEqual(r['after'], folded('touch'))
        # a probe's own time folds at once (a capture's way)
        r = run("enter(); advance(6500); creditProbe('show', 60000); fire('pointerdown', {}); out.a = st().why; creditProbe('show'); fire('pointerdown', {}); out.b = st().state;")
        self.assertEqual((r['a'], r['b']), ('touch', 'shown'))

    def test_a_key_held_since_before_does_not_fold_it(self):
        r = run(r'''
enter(); advance(900);
fire('keydown', { key: 'Enter', repeat: true }); fire('keydown', { key: 'w', repeat: true }); out.repeats = st();
fire('keydown', { key: 'w' }); out.press = st();
''')
        self.assertEqual(r['repeats'], SHOWN, 'the Enter key still down from the Enter button, or a W held through it')
        self.assertEqual(r['press'], folded('key'))

    def test_the_links(self):
        r = run(r'''
enter(); advance(200);
const e1 = click(more); out.credits = { prevented: e1.prevented, about: aboutOpened, now: st() };
advance(0); out.creditsAfter = st();
creditShow(); advance(200);
document.activeElement = osm;
const e2 = click(osm); out.osm = { prevented: e2.prevented, about: aboutOpened, now: st() };
advance(0); out.osmAfter = st(); out.blurred = blurred;
creditShow(); const e3 = click(s1); advance(0); out.plain = { prevented: e3.prevented, now: st().state };
''')
        self.assertEqual(r['credits'], {'prevented': True, 'about': 1, 'now': dict(SHOWN, timers=2)}, 'the Credits word opens the About panel')
        self.assertEqual(r['creditsAfter'], folded('link'))
        self.assertEqual(r['osm']['prevented'], False, 'the OpenStreetMap link opens by itself, as the About panel\'s does')
        self.assertEqual(r['osm']['about'], 1)
        self.assertEqual(r['osm']['now']['state'], 'shown', 'folded a task later, so the link\'s own opening is never cut short')
        self.assertEqual(r['osmAfter'], folded('link', timers=1))
        self.assertEqual(r['blurred'], ['osm'], 'the focus leaves a folded chip')
        self.assertEqual(r['plain'], {'prevented': False, 'now': 'shown'}, 'its words are no button')

    def test_it_waits_behind_the_first_run_guide(self):
        r = run(r'''
enter(); advance(900); GUIDE.open = true;                       // the first visit: the guide opens 900 ms after Enter
fire('pointerdown', {}); fire('keydown', { key: 'ArrowRight' }); fire('wheel', {}); out.inputs = st();
advance(30000); out.long = st();                                // the picker is read for half a minute
fire('pointerdown', {}); out.doneDown = st();                   // the tap on Done: the guide is still up at pointerdown
GUIDE.open = false; creditResume(); out.closed = st(); out.left = creditProbe().left;
advance(4999); out.before = st(); advance(1); out.after = st();
''')
        self.assertEqual(r['inputs'], SHOWN, 'the guide\'s own taps and keys are not the city\'s')
        self.assertEqual(r['long'], dict(SHOWN, timers=0), 'the clock ran out behind the cards and folded nothing')
        self.assertEqual(r['doneDown'], dict(SHOWN, timers=0))
        self.assertEqual(r['closed'], SHOWN)
        self.assertEqual(r['left'], 5000, 'five seconds over a clear map, from the guide\'s closing')
        self.assertEqual(r['before'], SHOWN)
        self.assertEqual(r['after'], folded('time'))
        # a guide closed inside the first window starts the five seconds again; a touch on the city then folds it
        r = run("enter(); advance(900); GUIDE.open = true; advance(2000); GUIDE.open = false; creditResume(); out.left = creditProbe().left; advance(800); fire('pointerdown', {}); out.a = st();")
        self.assertEqual(r['left'], 5000)
        self.assertEqual(r['a'], folded('touch'))
        # the ? button's guide, long after the fold, wakes nothing
        r = run("enter(); advance(7000); GUIDE.open = true; GUIDE.open = false; creditResume(); out.a = st(); advance(9000); out.b = st();")
        self.assertEqual(r['a'], folded('time', hidden=True, timers=0))
        self.assertEqual(r['b'], r['a'])

    def test_the_trains_credit_follows_the_layer(self):
        r = run(r'''
AMTRAK.on = false; enter(); out.off = st().trains;
AMTRAK.on = true; creditSync(); out.on = st().trains;                 // syncAmtrakBtn calls it at every change
septaCanFetch = false; creditSync(); out.noFeed = st().trains;        // a walled-off embed draws no live train
septaCanFetch = true; AMTRAK.on = false; creditSync(); out.offAgain = st().trains;
out.text = creditProbe().text; AMTRAK.on = true; creditSync(); out.textOn = creditProbe().text;
''')
        self.assertEqual((r['off'], r['on'], r['noFeed'], r['offAgain']), (False, True, False, False))
        self.assertEqual(r['text'], 'Map data (c) OpenStreetMap, Credits')
        self.assertEqual(r['textOn'], 'Map data (c) OpenStreetMap, Trains: Amtraker, Credits')

    def test_a_touch_device_wears_the_touch_class(self):
        self.assertEqual(run('enter(); out.a = st();', touch=True)['a'], dict(SHOWN, touch=True))
        self.assertEqual(run('enter(); out.a = st();', touch=False)['a'], SHOWN)

    def test_the_recovery_gates_tap_is_not_enter(self):
        r = run('enter(true); out.gate = st(); advance(40000); out.wait = st(); enter(); out.entered = st();')
        self.assertEqual(r['gate']['state'], 'off')
        self.assertEqual(r['gate']['hidden'], True)
        self.assertEqual(r['wait']['state'], 'off')
        self.assertEqual(r['entered'], SHOWN)
        # and only the first Enter shows it: a second click on the button could never bring a folded chip back
        r = run("enter(); advance(800); fire('pointerdown', {}); advance(1000); enter(); out.a = st();")
        self.assertEqual(r['a'], folded('touch', hidden=True, timers=0))

    def test_the_hatch_never_shows_it(self):
        for q in ('?credit=0', '?dev=1&credit=0', '?credit=0&dpr=1.6'):
            r = run("out.on = CREDIT_ON; enter(); out.a = st(); out.show = creditShow(); out.probe = creditProbe('show', 9000).state; advance(20000); out.b = st();", search=q)
            off = {'state': 'off', 'why': '', 'on': False, 'hidden': True, 'inert': False, 'aria': '', 'touch': False, 'trains': False, 'listeners': '', 'timers': 0}
            self.assertEqual((r['on'], r['a'], r['show'], r['probe'], r['b']), (False, off, False, 'off', off), q)
        for q in ('', '?dev=1', '?credit=1', '?credit=00', '?uncredit=0', '?discredit=0&dev=1'):
            self.assertTrue(run('out.on = CREDIT_ON;', search=q)['on'], q)
        self.assertEqual(SRC.count('[?&]credit=0'), 1, 'the flag is read in one place, once, at boot')
        self.assertIn("  const CREDIT_ON = !/[?&]credit=0\\b/.test(location.search);\n", BLOCK)
        self.assertEqual(BLOCK.count('location.'), 1)

    def test_the_hatch_costs_the_load_nothing_else(self):
        # The review (Round 277). The street lettering's kept fit (Round 276) is read only by a load whose query carries
        # nothing off its allow-list, and credit was off it: a load with the hatch fitted every street's lettering
        # afresh (lm 0), the same picture and a slower build than the page the hatch is there to give back. Here the
        # page's own statement is run for each query: the hatch reads the kept fit exactly where a plain load does
        self.assertTrue(MEMO.startswith('  const LMEMO_ON = ') and MEMO.rstrip().endswith(';'), 'the cut is the whole statement')
        self.assertIn("location.search.replace(/^\\?/, '').split('&').every((kv) => !kv || /^(", MEMO)
        qs = ['', '?credit=0', '?dev=1&credit=0', '?credit=0&dpr=1.6', '?credit=0&gfx=sharper&probe4=0', '?credit=1', '?credit',
              '?credit=0&memo=0', '?credit=0&wx=snow', '?real=0&credit=0', '?credits=0', '?uncredit=0', '?creditx=0', '?wx=snow']
        script = ("const BUILD_ID = 'b', indexedDB = {};\nconst on = (search) => { const location = { search };\n"
                  + MEMO.replace('  const LMEMO_ON = ', '  return ', 1) + '\n};\nconsole.log(JSON.stringify(' + json.dumps(qs) + '.map(on)));')
        r = subprocess.run(['node', '-e', script], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        got = dict(zip(qs, json.loads(r.stdout.strip().splitlines()[-1])))
        self.assertTrue(got[''], 'a plain load keeps its fit: the page as it was')
        self.assertEqual(got['?credit=0'], got[''], 'and so does a load with the hatch')
        for q in qs[1:7]:
            self.assertTrue(got[q], q + ': the chip is DOM, the city under it is the same city')
        for q in qs[7:]:
            self.assertFalse(got[q], q + ': ?memo=0, a flag that shapes the city and a name that is not the flag still refuse')

    def test_a_page_without_the_chip_does_nothing(self):
        r = run('enter(); out.a = [CREDIT.state, wl.length, timers.length, creditShow()]; creditFold("x"); creditResume(); creditSync(); out.p = creditProbe();', has_chip=False)
        self.assertEqual(r['a'], ['off', 0, 0, False])
        self.assertEqual(r['p']['box'], None)

    def test_the_probe_shows_and_folds_it_for_a_capture(self):
        r = run(r'''
enter(); out.attached = typeof window.__dbg.credit; out.p0 = window.__dbg.credit();
advance(800); fire('pointerdown', {}); advance(1000);
out.show = window.__dbg.credit('show', 60000); advance(59999); out.held = st(); advance(1); out.timed = st();
out.again = window.__dbg.credit('show'); out.fold = window.__dbg.credit('fold');
''', dbg='{}')
        self.assertEqual(r['attached'], 'function')
        self.assertEqual({k: r['p0'][k] for k in ('on', 'state', 'why', 'shows', 'left', 'trains', 'touch', 'hidden', 'inert', 'opacity', 'box')},
                         {'on': True, 'state': 'shown', 'why': '', 'shows': 1, 'left': 5700, 'trains': True, 'touch': False, 'hidden': False, 'inert': False, 'opacity': 1, 'box': [144, 387, 300, 31]})
        self.assertEqual((r['show']['state'], r['show']['left'], r['show']['shows']), ('shown', 60000, 2))
        self.assertEqual(r['held'], SHOWN)
        self.assertEqual(r['timed'], folded('time'))
        self.assertEqual((r['again']['state'], r['again']['left']), ('shown', 5700))
        self.assertEqual((r['fold']['state'], r['fold']['why'], r['fold']['inert']), ('folded', 'probe', True))
        # without ?dev there is no __dbg and nothing is attached
        self.assertEqual(run('enter(); out.a = typeof window.__dbg;')['a'], 'undefined')


class Wiring(unittest.TestCase):
    def test_enter_shows_it_from_a_listener_of_its_own(self):
        self.assertEqual(SRC.count("  btnEnter.addEventListener('click', creditEnter);\n"), 1)
        enter = cut("  btnEnter.addEventListener('click', () => {\n    btnEnter.blur();", '\n  });\n')
        self.assertNotIn('credit', enter.lower(), 'the Enter handler itself is not edited for it')
        # registered ahead of the handler, so it runs first, with the veil still up: it must look again a task later
        self.assertLess(SRC.index("btnEnter.addEventListener('click', creditEnter);"), SRC.index("  btnEnter.addEventListener('click', () => {\n    btnEnter.blur();"))
        f = cut('  function creditEnter() {', '\n  }\n')
        self.assertIn("    setTimeout(() => {\n", f)
        self.assertIn("      if (veil.classList.contains('hidden') && CREDIT.state === 'off') creditShow();\n    }, 0);", f)
        # the neighbours' cuts still find the handlers they mean (the first listener of each shape in the file)
        self.assertNotIn("btnEnter.addEventListener('click', () =>", BLOCK)
        self.assertLess(SRC.index("btnEnter.addEventListener('click', creditEnter);"), SRC.index('  async function build() {'))

    def test_the_layer_and_the_guide_tell_it(self):
        self.assertIn("  function syncAmtrakBtn() { syncLayerBtn(document.getElementById('btnAmtrak'), AMTRAK.on); creditSync(); }", SRC)
        self.assertEqual(SRC.count('creditSync()'), 3)                       # its definition, the layer's sync, the show
        g = cut('  function closeGuide() {', '\n  }\n')
        self.assertIn('    if (!guideEl || !GUIDE.open) return;\n    GUIDE.open = false;\n', g)
        self.assertTrue(g.rstrip().split('\n')[-1].startswith('    creditResume();'), 'the last thing the closing guide does')
        self.assertEqual(SRC.count('creditResume()'), 2)
        self.assertIn("  function creditResume() { if (CREDIT.state === 'shown') { CREDIT.from = performance.now() + CREDIT_VEIL_MS; creditArm(CREDIT_MS); } }", BLOCK)

    def test_the_numbers(self):
        self.assertIn('  const CREDIT_MS = 5000, CREDIT_VEIL_MS = 700, CREDIT_FADE_MS = 400;', BLOCK)
        self.assertIn("  const CREDIT_EVENTS = ['pointerdown', 'wheel', 'keydown'], CREDIT_OPT = { capture: true, passive: true };", BLOCK)
        # the veil's fade and the chip's own are style.css's
        self.assertIn('transition: opacity 0.7s ease;', CSS[CSS.index('\n#veil {'):CSS.index('\n#veil.hidden')])
        self.assertIn('transition: opacity 0.4s ease;', re.search(r'(?m)^#creditchip \{[^}]*\}', CSS).group(0))

    def test_nothing_runs_per_frame_and_nothing_touches_the_gpu(self):
        frame = cut('  function frame(now, once) {', '\n  setHint();')
        self.assertNotIn('credit', frame.lower())
        code = '\n'.join(l.split('   //')[0] for l in BLOCK.split('\n') if not l.lstrip().startswith('//'))
        for bad in ('renderer', 'gl.', 'THREE', 'onBeforeCompile', 'customProgramCacheKey', 'requestAnimationFrame', 'setInterval', 'localStorage', 'keepSet', 'beacon('):
            self.assertNotIn(bad, code, bad)
        self.assertEqual(code.count('window.addEventListener('), 1)
        self.assertEqual(code.count('window.removeEventListener('), 1)

    def test_no_string_of_its_code_carries_a_dash_or_middot(self):
        code = '\n'.join(l.split('   //')[0] for l in BLOCK.split('\n') if not l.lstrip().startswith('//'))
        for ch in BAD:
            self.assertNotIn(ch, code)

    def test_a_copied_link_never_carries_the_hatch(self):
        q = cut('  const shareQuery = () => {', '\n  };\n')
        self.assertIn("location.search.replace(/[?&](?:abtrial|credit|landing)=[^&#]*/g, '').replace(/[?&](?:cold|coldms|probe)=[^&#]*/g, '').replace(/[?&]gfx=[^&#]*/g, '').replace(/^&/, '?')", q)   # one strip with the cost trial's flag (the merge) and Round 279's landing flag
        strip = lambda x: re.sub(r'^&', '?', re.sub(r'[?&]gfx=[^&#]*', '', re.sub(r'[?&](?:cold|coldms|probe)=[^&#]*', '', re.sub(r'[?&](?:abtrial|credit|landing)=[^&#]*', '', x))))
        self.assertEqual([strip(x) for x in ('?credit=0', '?credit=0&dev=1', '?dev=1&credit=0', '?wx=snow&credit=0&gfx=auto&dev=1', '?dev=1', '?uncredit=0&discredit=1')],
                         ['', '?dev=1', '?dev=1', '?wx=snow&dev=1', '?dev=1', '?uncredit=0&discredit=1'])
        for fn in ('  function writePrefs() {', '  function layerFlags() {', '  function viewState('):
            self.assertNotIn('CREDIT', cut(fn, '\n  }\n'), fn.strip() + ' must not carry it')

    def test_save_a_picture_saves_the_canvas_alone(self):
        # measured in headless Chrome with the chip on the screen (Round 277): the handler drew the GL canvas and its own
        # stamp's two lines, and nothing else. Here, only that no road from the DOM into the picture is ever laid
        shot = cut("  const btnShot = document.getElementById('btnShot');", '\n  // --- where you are (Round 125')
        self.assertRegex(shot, r'drawImage\(canvas\b|readPixels|readRenderTargetPixels', 'the picture is the GL canvas')
        for dom in ('creditchip', 'creditEl', 'foreignObject', 'html2canvas', 'outerHTML', 'innerHTML', 'XMLSerializer'):
            self.assertNotIn(dom, shot, 'the chip is DOM and no DOM is drawn into the picture')
        self.assertNotIn('<canvas', CHIP)


if __name__ == '__main__':
    unittest.main()
