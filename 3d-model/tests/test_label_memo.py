"""Round 276 (Stage 5, Mike: "Yes, go ahead"): the street lettering's fit kept on the device. The page's wiring: the build's
own id from build.py, the key (build, device kind, tier, Graphics choice), the query allow-list, the read before 'Laying out
the ground', the sampled street index, the check that refits every LMEMO_SAMPLE-th name to the bit, the write on a launch
that fitted, the beacon fields and the privacy policy's sentence. The run itself (miss and write, hit at 13 ms with the same
PERF.streetLabels.hash, a tampered record caught and dropped, a fresh fit after it) is a four-load headless check in one
browser profile on both paths (devlog Round 276)."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / 'app.js').read_text()
BUILD = (ROOT / 'build.py').read_text()


class LabelMemo(unittest.TestCase):
    def test_build_id(self):
        self.assertIn('const("BUILD_ID", json.dumps(_bid.hexdigest()[:16]))', BUILD)
        self.assertIn('for _blob in (three, app, rebuilds, *(js for _, js in DATA_PARTS)):', BUILD)
        # it goes in after every data part it hashes and before the parts are written out
        self.assertLess(BUILD.index('const("BUILD_ID"'), BUILD.index('data_total = sum('))

    def test_key_and_allow_list(self):
        self.assertIn("[BUILD_ID, isTouch ? 't' : 'd', TIER, GFX.pick || ''].join('|')", SRC)
        # Round 277: credit joined. ?credit=0 keeps a DOM chip off the screen and the city under it is the same city; off
        # the list, a load with that hatch lost its kept fit (lm 0), which no hatch may cost. A flag belongs here only
        # if no street's lettering can differ under it (tests/test_credit_chip.py runs this line for the hatch)
        # the merge: Round 277's other flags joined by the same rule, none of them anything a label is fitted to
        # Round 278: its six hatches joined too (the air's colours, the trees, the walkers' feet and reach, the roof kit, the pace)
        # Round 279: landing too (the phone routing's preview and the landing page's way back in: where a load goes, not what it draws)
        # Round 282: pinwhole (the pins' gate: when a pin shows, never where a street's name is lettered)
        # Round 284: pinline (the line past which no building hides a pin: the same)
        self.assertIn("/^(dev|dpr|gfx|cold|coldms|probe|probe4|credit|abtrial|aniso|bshgrid|buslamps|cloudsh|dprnight|hud|lampnear|pinslop|sfslot|shot|shradius|airgrade|forest|peoplefeet|peoplereach|roofkit|streetpace|landing|pinwhole|pinline)(=|$)/", SRC)
        # Round 279: a link's campaign tags and the click identifiers other services add, in any case, on a second test of their
        # own (they shape nothing; the page takes them off the address: tests/test_measure_events.py)
        self.assertIn("      || /^(utm_[a-z_]+|fbclid|gclid|dclid|gbraid|wbraid|msclkid|ttclid|twclid|igshid|yclid|mc_cid|mc_eid|_gl)(=|$)/i.test(kv));", SRC)
        self.assertIn("!/[?&]memo=0\\b/.test(location.search)", SRC)

    def test_read_before_the_ground(self):
        b = SRC[SRC.index('  async function build() {'):]
        self.assertLess(b.index('await lmemoRead();'), b.index('for (const s of buildSteps)'))
        self.assertIn('initStreetSurfaces(LMEMO.hit ? LMEMO_SAMPLE : 1);', SRC)
        self.assertIn("if ((i/5) % sample) continue;", SRC)
        self.assertEqual(int(re.search(r'const LMEMO_SAMPLE = (\d+)', SRC).group(1)), 50)

    def test_check_and_write(self):
        self.assertIn('same = H.pos[o] === v[k][0] && H.pos[o + 1] === v[k][2] && H.pos[o + 2] === v[k][1];', SRC)
        self.assertIn("if (LMEMO.bad) { LMEMO.lm = 3; lmemoDrop(); }", SRC)
        self.assertIn("lmemoWrite({ k: LMEMO.key, n: NP, pos: P, uv: U, idx: I, first, stats: keep });", SRC)
        self.assertIn("lf: L.fit, lm: M.lm, lq: M.lq }", SRC)

    def test_privacy_policy_names_it(self):
        self.assertIn("a copy of the street names' layout the app worked out the last time it started", (ROOT / 'privacy.html').read_text())


if __name__ == '__main__':
    unittest.main()
