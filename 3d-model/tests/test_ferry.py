"""The RiverLink ferry is M/V Freedom on its own AIS (Round 151 built the model on a timetable; Round 152, Mike: "this boat
is the riverlink so get rid of the riverlink schedule and label M/V Freedom as the Riverlink").

The Freedom broadcasts AIS as MMSI 368417620. The ships layer eases its fix but no longer draws it as a generic hull; the
ferry model and pin stand at the fix, and its card names it the RiverLink Ferry, M/V Freedom, with no timetable anywhere."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Ferry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = (ROOT / 'app.js').read_text()
        a = cls.s.index('  // ---- the RiverLink ferry, M/V Freedom, on its own AIS')
        cls.block = cls.s[a:cls.s.index('  function trainCard(p)', a)]

    def test_ais_drives_it(self):
        s, b = self.s, self.block
        self.assertIn('const FERRY_MMSI = 368417620;', b)
        self.assertIn('const v = SHIPS.on ? shipMap.get(FERRY_MMSI) : null;', b)
        self.assertIn('if (!v || v.dx === undefined) { ferryHide(); return; }', b)
        # the ships layer eases its fix but no longer draws it a second time
        self.assertIn('if (v.mmsi === FERRY_MMSI) continue;   // the RiverLink ferry draws as its own model (Round 152)', s)
        # the relay's ingest notes whether the heading is the ship's own compass (Round 279 took the socket's path out)
        self.assertEqual(s.count('v.th = '), 1)

    def test_no_timetable(self):
        for gone in ('FERRY_SEASON', 'FERRY_BASE', 'ferryDay', 'ferryState', 'ferryNowSec', 'riverlinkferry.com', 'Next Departure', 'No Sailings'):
            self.assertNotIn(gone, self.s, gone)
        self.assertNotIn('Timetable', self.block)   # PATCO's cards keep theirs; the ferry has none

    def test_card(self):
        b = self.block
        self.assertIn('<span class="vroute" style="background:\' + FERRY_BLUE + \';color:#fdfbf6">RiverLink Ferry</span>', b)
        self.assertIn('<span class="vdest">M/V Freedom</span>', b)
        self.assertIn("'Live Position (AIS), Fix '", b)
        self.assertIn('shipLink(v);', b)
        self.assertNotRegex(b, '[—·]')   # no em dashes or middots in what the card says

    def test_review_fixes(self):
        s, b = self.s, self.block
        # a moving fix is reckoned at most 30 s and never onto land; the ferry eases its own fix (SHIP_CAP can stop the ships loop first)
        self.assertIn('if (moving) { const a = Math.min(age, 30); tx += v.vx * a; tz += v.vz * a; if (!delawareAt(tx, tz)) { tx = v.fx; tz = v.fz; } }', b)
        self.assertIn('const p = FERRY.rec, x = FERRY.ex, z = FERRY.ez;', b)
        # the heading eases; the direction of travel is the course, not the bow
        self.assertIn('FERRY.ha += da * (1 - Math.exp(-dt / 1.2));', b)
        self.assertIn('mx = moving ? Math.sin(cg) : hx', b)
        # the relay's fix ages run on the server's clock; turning the trains layer off leaves the ferry's card alone
        self.assertIn('const nowP = performance.now(), nowS = sNow;', s)
        self.assertIn('else if (pickedTrain && !pickedTrain.ferry) { pickedTrain = null; vehinfoEl.hidden = true; }', s)

    def test_wiring(self):
        s = self.s
        self.assertIn('    updateFerry(now);   // Round 151\n', s)
        self.assertIn('function trainCard(p) { if (p.ferry) ferryCard(p);', s)
        self.assertIn('if (pickedTrain && !pickedTrain.patco && !pickedTrain.ferry) {', s)
        self.assertIn('if (yAct) targets.push(FERRY.mesh, FERRY.pin);', s)


if __name__ == '__main__':
    unittest.main()
