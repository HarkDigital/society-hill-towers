"""Round 277 (the phone plan's item 15; verdicts E4 and E6): the phone's HUD.

A phone held sideways is about 956 px wide, so it never matched the max-width 640 blocks that carried the 44 px finger
targets, and on it a placard's kicker and status pill stood at 8 and 7.5 px. One block at the foot of style.css, under
`@media (pointer: coarse)` and the class the page sets unless `?hud=old` (`body.hud2`), puts a floor under the type
(numerals and prose 10 px, tracked capitals 9), brings the 44 px targets to landscape, gives the card's X and a placard's X
an unseen 44 by 44 box without growing the glyph, and draws the panels' edges and rules as hairlines. Nothing above the
block changed, so the hatch is the sheet as it was. On a touch device the labels and the card land on whole device pixels
(`lblAt`, `hudPx`, by `DEV_DPR`; a computer keeps the tenth of a pixel), and the capture tool takes the phone's device ratio
(`--dsf`).

The sheet is read as text, the way test_input_zoom.py reads it; `lblAt` is cut from app.js and run under Node."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
RENDER = ROOT.parent / '.claude' / 'skills' / 'philly3d-capture' / 'scripts' / 'render.mjs'
MARK = "/* ---------- the phone's HUD (Round 277"


def specificity(sel):
    sel = re.sub(r'::[\w-]+', ' x', sel)                       # a pseudo-element counts as a type
    ids = len(re.findall(r'#[\w-]+', sel))
    cls = len(re.findall(r'\.[\w-]+|\[[^\]]+\]|:(?!:)[\w-]+(?:\([^)]*\))?', sel))
    els = len(re.findall(r'(?:^|[\s>+~])([a-z][\w-]*)', sel))
    return (ids, cls, els)


def rules(css, media=''):
    """(media, selector, body) for every style rule, the selector lists split, @media walked into."""
    out, i = [], 0
    while True:
        m = re.compile(r'([^{}]+)\{').search(css, i)
        if not m:
            return out
        depth, j = 1, m.end()
        while depth:
            depth += {'{': 1, '}': -1}.get(css[j], 0)
            j += 1
        head, body = ' '.join(m.group(1).split()), css[m.end():j - 1]
        if head.startswith('@media'):
            out += rules(body, (media + ' ' + head).strip())
        elif not head.startswith('@'):
            out += [(media, s.strip(), body) for s in head.split(',')]
        i = j


def sizes(body):
    """Every font size a rule's body sets, px (font-size, and the size in a font shorthand)."""
    out = []
    for m in re.finditer(r'(?:^|;)\s*font(-size)?\s*:\s*([^;]+)', body):
        v = m.group(2) if m.group(1) else m.group(2).split('/')[0]
        out += [float(x) for x in re.findall(r'(?<![\w.-])(\d+(?:\.\d+)?)px', v)]
    return out


# every font size under 10 px the sheet above the block declares, and what becomes of it on a phone:
#   a selector of the block that raises it; 'caps', tracked capitals at 9 px or more, which stay; or why no phone shows it
SMALL = {
    ('', '.lbl.score.pn.tch .ps'): 'body.hud2 .lbl.score.pn .ps',
    ('', '.lbl.score.pn.tch .src'): 'body.hud2 .lbl.score.pn .src',
    ('', '.lbl.score.pn.tch .pk'): 'body.hud2 .lbl.score.pn .pk',
    ('', '.lbl.score.pn .ps'): 'body.hud2 .lbl.score.pn .ps',
    ('', '.lbl.score.pn .src'): 'body.hud2 .lbl.score.pn .src',
    ('', '.lbl.score.pn .pk'): 'body.hud2 .lbl.score.pn .pk',
    ('', '.lbl.score.pn.tch .pd'): 'body.hud2 .lbl.score.pn.tch .pd',
    ('', '.lbl.score.pn.tch .cm'): 'body.hud2 .lbl.score.pn.tch .cm',
    ('', '.lbl.concert .src'): 'body.hud2 .lbl.concert .src',
    ('', '.lbl.score.pn .cm a'): 'body.hud2 .lbl.score.pn .cm a',
    ('', '.brandtag'): 'body.hud2 .brandtag',
    ('', '#layerspanel .lrow .lcount'): 'body.hud2 #layerspanel .lrow .lcount',
    ('', '#layerspanel .lrow kbd'): 'body.hud2 #layerspanel .lrow kbd',
    ('', '#timeSun .timefact > span'): 'body.hud2 #timeSun .timefact > span',
    ('', '.destcopy small'): 'body.hud2 .destcopy small',
    ('', '.sectionhead span:last-child'): 'body.hud2 .sectionhead span:last-child',
    ('', '#veil .loading'): 'body.hud2 #veil .loading',
    ('', '#guide .kicker'): 'caps', ('', '.lbl.score.pn .cn'): 'caps', ('', '#about .kicker'): 'caps',
    ('', '#about .spec td:first-child'): 'caps', ('', '#sharepanel .sharenote'): 'caps',
    ('', '#searchpanel .kicker'): 'caps', ('', '#layerspanel .kicker'): 'caps', ('', '#timepanel .kicker'): 'caps', ('', '#sharepanel .kicker'): 'caps',
    ('', '#viewClock'): 'hidden on a coarse pointer',
    ('', '.welcomehint'): 'no such element',
    ('@media (max-width: 420px)', '#guide .kicker'): 'behind the rotate gate',
}
CAPS9 = {'body.hud2 .lbl.score.pn .cm a', 'body.hud2 .brandtag'}        # the block's own tracked capitals: 9 px, not 10


class HudPhone(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.css = (ROOT / 'style.css').read_text()
        cls.app = (ROOT / 'app.js').read_text()
        cls.tpl = (ROOT / 'template.html').read_text()
        strip = lambda s: re.sub(r'url\(data:[^)]*\)', 'url(d)', re.sub(r'/\*.*?\*/', '', s, flags=re.S))
        # the block: from its banner through the close of the one @media it opens (whatever a later round lays after it)
        i = cls.css.index(MARK)
        j = cls.css.index('@media (pointer: coarse) {', i)
        depth, k = 1, cls.css.index('{', j) + 1
        while depth:
            depth += {'{': 1, '}': -1}.get(cls.css[k], 0)
            k += 1
        cls.raw = cls.css[i:k]
        cls.head = strip(cls.css[:i] + cls.css[k:])
        cls.block = strip(cls.raw)
        cls.base = rules(cls.head)
        cls.hud = rules(cls.block)

    def test_the_block_hangs_on_the_class_and_the_pointer(self):
        self.assertEqual(self.css.count(MARK), 1)
        # one @media (pointer: coarse) block under the banner
        self.assertRegex(self.block.strip(), r'(?s)^@media \(pointer: coarse\) \{.*\}$')
        self.assertEqual(len(re.findall(r'@media', self.block)), 1)
        self.assertGreaterEqual(len(self.hud), 30)                   # the type, the targets and the hairlines, a selector each
        for media, sel, _ in self.hud:
            self.assertEqual(media, '@media (pointer: coarse)')
            self.assertTrue(sel.startswith('body.hud2 '), sel)       # every rule, so ?hud=old is the sheet above and nothing else
        self.assertNotIn('hud2', self.head)
        # what the hatch and a narrow window with a mouse still read: the max-width 640 rules stand as they were
        for old in ('#bar .iconbtn { min-width: 44px; min-height: 44px; }', '#vehinfoX { min-width: 44px; min-height: 44px; right: 0; top: 0; }',
                    '#compass { width: 44px; height: 44px; }', '#timepanel .mini { min-height: 44px; }', '#layerspanel .lrow, #layerspanel .mini { min-height: 44px; }'):
            self.assertIn(old, self.head, old)
        # (the search field's 16 px rule is still the only one of its kind: test_input_zoom.py reads every coarse block)
        self.assertNotIn('16px', self.block)

    def test_the_type_floor(self):
        small = {}
        for media, sel, body in self.base:
            for px in sizes(body):
                if px < 10:
                    small.setdefault((media, sel), []).append(px)
        self.assertEqual(set(small), set(SMALL), 'a font size under 10 px joins the table: raise it on a phone or say why not')
        hud = {}
        for _, sel, body in self.hud:
            for px in sizes(body):
                hud[sel] = px
        for (media, sel), fate in SMALL.items():
            decl = [b for m, s, b in self.base if s == sel]
            if fate == 'caps':
                self.assertGreaterEqual(min(small[(media, sel)]), 9, sel)
                self.assertTrue(any('text-transform: uppercase' in b for b in decl), sel + ': tracked capitals are capitals')
                self.assertTrue(any(re.search(r'letter-spacing: 0\.\d+em', b) for b in decl), sel + ': and tracked')
            elif fate.startswith('body.hud2 '):
                self.assertIn(fate, hud, fate)
                self.assertGreaterEqual(hud[fate], 9 if fate in CAPS9 else 10, fate)
                self.assertGreater(specificity(fate), specificity(sel), fate + ' must out-rank ' + sel)
        # nothing in the block under 9, and 9 only for its tracked capitals, which the sheet above sets in capitals
        for sel, px in hud.items():
            self.assertGreaterEqual(px, 9 if sel in CAPS9 else 10, sel)
        for sel in CAPS9:
            base = sel[len('body.hud2 '):]
            self.assertTrue(any('text-transform: uppercase' in b for m, s, b in self.base if s == base), base)
        # why the three that are not raised are never read on a phone
        self.assertRegex(self.head, r'@media \(pointer: coarse\) \{[^@]*#viewcontext \{ display: none; \}')
        self.assertNotIn('welcomehint', self.tpl + self.app)
        self.assertIn('@media (pointer: coarse) and (orientation: portrait) and (max-width: 820px) {\n  #rotate { display: flex; }', self.css)
        # a placard's kicker row is eased as it grows (0.15em and 0.14em before), and the source line is a sentence: at 10 px
        # of tracked capitals it stood larger than the venue's name over it (9 px) and set the card's width by itself
        self.assertIn('body.hud2 .lbl.score.pn .pk { font-size: 10px; letter-spacing: 0.1em; }', self.raw)
        self.assertIn('body.hud2 .lbl.score.pn .ps { font-size: 10px; letter-spacing: 0.08em; }', self.raw)
        self.assertIn('body.hud2 .lbl.score.pn .src { font-size: 10px; letter-spacing: 0.04em; text-transform: none; }', self.raw)
        self.assertIn('<div class="src">Listed by Ticketmaster</div>', self.app)      # the words are a sentence in the markup too
        # the body rows were 11 px or more and the block leaves them alone
        last = {}
        for media, sel, body in self.base:
            if not media:
                for px in sizes(body):
                    last[sel] = px
        for row in ('#layerspanel .lrow', '#vehinfo .vmeta', '.panelnote', '#searchOut .srow', '#vehinfo .vnear', '#vehinfo .vdest'):
            self.assertGreaterEqual(last[row], 11, row)
            self.assertNotIn('body.hud2 ' + row, hud)

    def test_the_targets(self):
        b = self.raw
        self.assertIn('body.hud2 #bar .iconbtn { min-width: 44px; }', b)
        self.assertIn('body.hud2 #layerspanel .mini { min-height: 44px; }', b)
        # the two X's: an unseen box takes the tap, the glyph and its place untouched
        self.assertIn("body.hud2 #vehinfoX::before, body.hud2 .lbl .lx::before { content: ''; position: absolute; width: 44px; height: 44px; }", b)
        self.assertIn('body.hud2 #vehinfoX::before { top: -1px; right: -1px; }', b)                 # the card's own upper right corner (its X stands 1 px in)
        self.assertIn('body.hud2 .lbl .lx::before { left: 50%; top: 50%; margin: -22px 0 0 -22px; }', b)   # centred on a placard's X
        for _, sel, body in self.hud:
            if 'vehinfoX' in sel or '.lx' in sel:
                self.assertTrue(sel.endswith('::before'), sel + ': only the hit area, never the X itself')
                self.assertNotRegex(body, r'background|border|color|font')
        self.assertRegex(self.head, r'#vehinfoX \{[^}]*position: absolute;[^}]*right: 1px; top: 1px;')
        self.assertRegex(self.head, r'\.lbl\.score \.lx \{ position: absolute;')
        # the round's review: the card's box lies over the end of the card's first line or two (the text's column ends 24 px from
        # the card's edge, the box 44), and what is pressed there keeps its own tap: a link and a button of the card's body stand
        # over the box. The X itself is never raised (its box would rise with it and cover them again)
        self.assertIn('body.hud2 #vehinfoBody a, body.hud2 #vehinfoBody button { position: relative; z-index: 1; }', b)
        for _, sel, body in self.hud:
            if 'vehinfoX' in sel:
                self.assertNotIn('z-index', body, sel)
        self.assertNotRegex(self.head, r'#vehinfoX[^{]*\{[^}]*z-index')
        self.assertRegex(self.head, r'#vehinfo \{ padding: 16px 24px 16px 16px;')
        self.assertIn('<div id="vehinfo" class="panel" hidden>\n  <button id="vehinfoX" title="Dismiss">&times;</button>\n  <div id="vehinfoBody"></div>', self.tpl)
        # every pressed thing a card's body holds is one or the other: the near me rows are buttons, the cards' links are links
        self.assertIn('<button type="button" class="vnear" data-k="', self.app)
        self.assertIn('<a class="vlink" href="', self.app)
        # where the block gives a control a floor it never takes one away: every min it sets is 44
        for _, sel, body in self.hud:
            for v in re.findall(r'min-(?:width|height): (\d+)px', body):
                self.assertEqual(v, '44', sel)
        # and the sheet above already holds the rest of a phone's bar and panels at 44 on a coarse pointer
        self.assertIn('#bar .iconbtn, .panelclose, #searchpanel .mini, #timepanel .mini, #sharepanel .mini, #guide .gbtn { min-height: 44px; }', self.css)
        self.assertRegex(self.head, r'#layerspanel \.lrow \{ min-height: 44px;')
        self.assertRegex(self.head, r'#compass \{[^}]*width: 50px; height: 50px;')

    def test_the_hairlines(self):
        thin = [(sel, body) for _, sel, body in self.hud if 'border' in body]
        self.assertEqual(len(thin), 12)
        for sel, body in thin:
            self.assertRegex(body.strip(), r'^border(-top|-bottom|-left)?-width: 0\.5px;$', sel)   # a width and nothing else: the colour and the style stay the sheet's
        sels = {sel[len('body.hud2 '):] for sel, _ in thin}
        self.assertEqual(sels, {'.panel', '#about', '#layerspanel .lrow', '#layerspanel .lfoot', '#layerspanel .gfx', '.sectionhead', '#timepanel .presets',
                                '.lightcontrols', '#guide .gnav', '#about .credits', '#about .spec td', '.seg button + button'})   # the panels' edges and the rules between rows
        # every one of them is a line the sheet above draws 1px wide in --line (a rule that names no such line would do nothing)
        drawn = {}
        for media, sel, body in self.base:
            if re.search(r'border(-top|-bottom|-left)?: 1px solid var\(--line\)', body):
                drawn[sel] = body
        for sel in sels:
            self.assertIn(sel, drawn, sel)
        # what is pressed keeps its weight (an outline is a control's shape, and a picked chip's bronze outline its state), and so
        # do the fields and switches in --line-strong, the labels and placards over the city and the flight's own controls
        for keep in ('.panelclose', '#guide .close', '#guide .gbtn', '#guide .pick', '#layerspanel .mini', '#timepanel .mini', '#searchOut .srow', '.destination',
                     '.lbl', '#flyctl button', '.pad', '#stick', '#layerspanel .gfxseg', '#searchpanel input', '.lbl.score.pn', '.lbl.score .lx'):
            self.assertNotIn(keep, sels)

    def test_the_class_is_set_before_the_first_paint_and_kept(self):
        flag = r"/[?&]hud=old\b/.test(location.search)"
        # the template: the body's first child, before anything is painted
        m = re.search(r'<body>\n(?:<!--.*?-->\n)?<script>(.*?)</script>', self.tpl, re.S)
        self.assertIsNotNone(m, 'the first thing in the body')
        self.assertEqual(m.group(1), "if (!" + flag + ") document.body.classList.add('hud2');")
        self.assertLess(self.tpl.index(m.group(1)), self.tpl.index('<div id="appUI"'))
        # app.js: the flag read once into a const, the class kept true by it
        self.assertEqual(self.app.count('const HUD_NEW = !' + flag + ', HUD_SNAP = HUD_NEW && isTouch;'), 1)
        self.assertEqual(self.app.count('[?&]hud=old'), 1)
        self.assertEqual(self.app.count("document.body.classList.toggle('hud2', HUD_NEW);"), 1)
        self.assertEqual(self.app.count("'hud2'"), 1)
        for q, new in (('', True), ('?dev=1', True), ('?hud=old', False), ('?dev=1&hud=old', False), ('?hud=old&dev=1', False), ('?hud=older', True), ('?xhud=old', True), ('?hud=new', True)):
            self.assertEqual(not re.search(r'[?&]hud=old\b', q), new, q)

    def test_no_label_is_placed_to_a_tenth_of_a_pixel_any_more(self):
        a = self.app
        # the five places that wrote toFixed(1) px: four labels through lblAt, the card through hudPx (still its one write)
        self.assertEqual(a.count('lblAt('), 5)                                    # its definition and the landmark tags, the search mark, the scores, the concerts
        self.assertIn('      lblAt(l.el, x, y);', a)
        self.assertIn('    lblAt(searchMark.el, (_ssv.x * 0.5 + 0.5) * window.innerWidth, (-_ssv.y * 0.5 + 0.5) * window.innerHeight);', a)
        self.assertIn('      lblAt(el, (_scv.x * 0.5 + 0.5) * window.innerWidth, (-_scv.y * 0.5 + 0.5) * window.innerHeight - lift);', a)
        self.assertIn('      lblAt(s.el, (_ccv.x * 0.5 + 0.5) * window.innerWidth, (-_ccv.y * 0.5 + 0.5) * window.innerHeight - lift);', a)
        self.assertIn("    vehinfoEl.style.transform = 'translate(' + hudPx(x) + 'px,' + hudPx(y) + 'px)';", a)
        self.assertEqual(len(re.findall(r"style\.transform = [^\n;]*toFixed\(1\)", a)), 1)   # the hatch's own line in lblAt, and no other
        self.assertEqual(a.count("translate(-50%,-100%) translate("), 2)          # lblAt's two branches, nobody else's
        # by the display's own ratio, read once at boot (in the app the window's figure follows the render ratio, Round 204)
        self.assertIn('const hudPx = HUD_SNAP ? (v) => Math.round(v * DEV_DPR) / DEV_DPR : (v) => v.toFixed(1);', a)
        # a label's box is kept whatever it measured: an empty one too, with the count of placings until it is asked again
        self.assertIn('b = el._box = r.width > 0 ? [r.width / 2, r.height, lblGen] : [0, 0, lblGen, LBL_AGAIN]; }', a)
        self.assertIn('  const LBL_AGAIN = 30;', a)
        self.assertLess(a.index('const DEV_DPR = '), a.index('const hudPx = '))
        self.assertLess(a.index('const isTouch = '), a.index('const HUD_NEW = '))

    @unittest.skipUnless(shutil.which('node'), 'Node.js unavailable')
    def test_labels_land_on_device_pixels_under_node(self):
        a = self.app
        cut = a[a.index('  const HUD_NEW = '):a.index('  let labelsOn = false;')]
        script = r'''
const out = {};
function run(search, DEV_DPR, isTouch = true) {
  const location = { search }, toggled = [], ready = { then(f) { this.f = f; return { catch() {} }; } };
  const document = { body: { classList: { toggle: (c, on) => toggled.push([c, on]) } }, fonts: { ready } };
''' + cut + r'''
  let measures = 0;
  const label = (w, h) => ({ style: {}, getBoundingClientRect: () => { measures++; return { width: w, height: h }; } });
  const res = { toggled, worst: 0, drift: 0, strings: [] };
  let seed = 7; const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
  const els = [label(87.359375, 20.5), label(143.578125, 57.890625), label(160, 64), label(101.015625, 23)];
  for (let k = 0; k < 400; k++) {
    const el = els[k % els.length], x = rnd() * 956, y = rnd() * 440;
    lblAt(el, x, y);
    const m = /^translate\(-50%,-100%\) translate\(([-\d.e]+)px,([-\d.e]+)px\)$/.exec(el.style.transform);
    if (!m) { res.bad = el.style.transform; break; }
    const r = el.getBoundingClientRect(); measures--;
    const left = +m[1] - r.width / 2, top = +m[2] - r.height;                     // where the label's box starts on the screen
    res.worst = Math.max(res.worst, Math.abs(left * DEV_DPR - Math.round(left * DEV_DPR)), Math.abs(top * DEV_DPR - Math.round(top * DEV_DPR)));
    res.drift = Math.max(res.drift, Math.abs(+m[1] - x) * DEV_DPR, Math.abs(+m[2] - y) * DEV_DPR);   // how far the anchor moved, device px
    if (k < 2) res.strings.push([x, y, el.style.transform]);
  }
  res.measures = measures;                                                         // once a label, not once a frame
  if (ready.f) { ready.f(); lblAt(els[0], 10, 10); lblAt(els[0], 11, 11); res.afterFace = measures; }   // the embedded face landed: measured once more
  // a label the page has not laid out has no box: it is placed by its anchor and asked again only every 30th time it is
  // placed, never every time (the round's review: asked every time, a label hidden with display: none would cost a forced
  // layout a frame); once it is laid out it is measured within thirty placings, and never again
  let asks = 0, laidOut = false;
  const hidden = { style: {}, getBoundingClientRect: () => { asks++; return laidOut ? { width: 87.359375, height: 20.5 } : { width: 0, height: 0 }; } };
  lblAt(hidden, 100.26, 50.74); res.unmeasured = hidden.style.transform;
  for (let k = 1; k < 100; k++) lblAt(hidden, 100.26, 50.74);
  res.unmeasuredAsks = asks; res.unmeasuredStill = hidden.style.transform;
  laidOut = true; let placings = 0;
  while (placings < 100 && !(hidden._box && hidden._box[0] > 0)) { lblAt(hidden, 100.26, 50.74); placings++; }
  res.laidOutAfter = placings; const asked = asks;
  for (let k = 0; k < 100; k++) lblAt(hidden, 100.26, 50.74);
  res.laidOutAsks = [asked, asks];
  { const m = /translate\(([-\d.e]+)px,([-\d.e]+)px\)$/.exec(hidden.style.transform), left = +m[1] - 87.359375 / 2, top = +m[2] - 20.5;
    res.laidOutOff = Math.max(Math.abs(left * DEV_DPR - Math.round(left * DEV_DPR)), Math.abs(top * DEV_DPR - Math.round(top * DEV_DPR))); }
  res.card = [hudPx(100.26), hudPx(50.74), typeof hudPx(1.26)];
  return res;
}
out.x3 = run('?dev=1', 3); out.x2 = run('', 2); out.x1 = run('', 1); out.android = run('', 2.625); out.old = run('?dev=1&hud=old', 3);
out.desk = run('?dev=1', 2, false);
console.log(JSON.stringify(out));
'''
        r = subprocess.run(['node', '-e', script], capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        o = json.loads(r.stdout)
        for k in ('x3', 'x2', 'x1', 'android'):
            v = o[k]
            self.assertNotIn('bad', v, k)
            self.assertEqual(v['toggled'], [['hud2', True]], k)
            self.assertLess(v['worst'], 1e-6, k)                 # the box starts on a whole device pixel, whatever its width
            self.assertLessEqual(v['drift'], 0.5 + 1e-6, k)      # and the anchor is never more than half a device pixel from where it was asked
            self.assertEqual(v['measures'], 4, k)                # each label measured once
            self.assertEqual(v['afterFace'], 5, k)               # and once more when the face landed (the first of them, twice asked)
            self.assertEqual(v['unmeasuredAsks'], 4, k)          # a label with no box: asked at the 1st, 31st, 61st and 91st of a hundred placings, not at every one
            self.assertEqual(v['unmeasured'], v['unmeasuredStill'], k)   # and placed by its anchor meanwhile
            self.assertEqual(v['laidOutAfter'], 21, k)           # laid out, it is measured at the next asking (within thirty placings)
            self.assertEqual(v['laidOutAsks'], [5, 5], k)        # once, and never again
            self.assertLess(v['laidOutOff'], 1e-6, k)            # and its box starts on a whole device pixel from then on
        self.assertEqual(o['x1']['unmeasured'], 'translate(-50%,-100%) translate(100px,51px)')   # by its anchor, on the grid
        self.assertEqual(o['x3']['card'][2], 'number')
        self.assertAlmostEqual(o['x3']['card'][0] * 3, round(o['x3']['card'][0] * 3), places=9)
        self.assertEqual(o['x1']['card'][:2], [100, 51])
        # the hatch, and a computer: the string as it was, to a tenth of a CSS pixel, and no measure (the class follows the
        # flag alone: off under the hatch, on on a computer, where no rule of the block applies without a coarse pointer)
        for k, cls in (('old', False), ('desk', True)):
            old = o[k]
            self.assertEqual(old['toggled'], [['hud2', cls]], k)
            self.assertEqual(old['measures'], 0, k)
            for x, y, s in old['strings']:
                self.assertEqual(s, 'translate(-50%,-100%) translate(' + '%.1f' % x + 'px,' + '%.1f' % y + 'px)', k)
            self.assertEqual(old['card'], ['100.3', '50.7', 'string'], k)
            self.assertEqual(old['unmeasured'], 'translate(-50%,-100%) translate(100.3px,50.7px)', k)
            self.assertEqual(old['laidOutAsks'], [0, 0], k)                       # never measured, laid out or not

    @unittest.skipUnless(RENDER.exists(), 'no capture skill in this checkout')
    def test_the_capture_tool_takes_the_phones_device_ratio(self):
        s = RENDER.read_text()
        self.assertIn('//   --dsf <k> (Round 277)', s)                                         # documented in its header
        self.assertIn("DSF_GIVEN = args.includes('--dsf'), DSF = DSF_GIVEN ? +opt('dsf') : 1.25;", s)   # 1.25 unless given
        # given, the browser itself runs at that scale (an emulated ratio lays a 0.5px border as 1 CSS px); left out, the emulated 1.25 as before
        self.assertIn("if (TOUCH && DSF_GIVEN) flags.push('--force-device-scale-factor=' + DSF);", s)
        self.assertIn('deviceScaleFactor: DSF_GIVEN ? 0 : DSF, mobile: true', s)
        self.assertIn("deviceScaleFactor: 1, mobile: false", s)                              # a computer's path untouched
        if shutil.which('node'):
            bad = subprocess.run(['node', str(RENDER), '--touch', '--dsf', '9'], capture_output=True, text=True, timeout=30)
            self.assertEqual(bad.returncode, 2)
            self.assertIn('--dsf takes a ratio from 0.5 to 4', bad.stderr)
            ok = subprocess.run(['node', str(RENDER), '--touch', '--dsf', '3'], capture_output=True, text=True, timeout=30)   # no page named: the usage line, before any browser starts
            self.assertEqual(ok.returncode, 2)
            self.assertIn('usage: node render.mjs', ok.stderr)
            self.assertNotIn('--dsf takes', ok.stderr)


if __name__ == '__main__':
    unittest.main()
