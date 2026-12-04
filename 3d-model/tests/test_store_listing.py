"""Round 281 (the phone plan's F7): the App Store listing, app/store/listing.json.

Every field within Apple's limits (the name and subtitle 30 characters, the promotional text 170, the keywords 100 bytes,
the description and the review notes 4,000), and the listing's own rules from the plan (Dec 2): no team, no agency's or
company's mark, no ships (Round 279's descriptions name none), no em dash or middot, the same location promise the
privacy policy and Info.plist make, and URLs that are the pages the deploy ships."""
import json
from pathlib import Path
import plistlib
import re
import unittest

MODEL = Path(__file__).resolve().parents[1]
ROOT = MODEL.parent
LISTING = ROOT / 'app' / 'store' / 'listing.json'

MARKS = ('SEPTA', 'Eagles', 'Phillies', 'Flyers', 'Sixers', '76ers', 'Union', 'Rocky', 'ESPN', 'Ticketmaster', 'Indego',
         'Amtrak', 'PATCO', 'Comcast', 'Xfinity', 'Lincoln Financial', 'Citizens Bank', 'Wells Fargo', 'aisstream', 'AISHub')


class Listing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.loads(LISTING.read_text())
        cls.ai, cls.v, cls.r = cls.d['appInfo'], cls.d['version'], cls.d['review']
        cls.texts = {'name': cls.ai['name'], 'subtitle': cls.ai['subtitle'], 'promotionalText': cls.v['promotionalText'],
                     'description': cls.v['description'], 'keywords': cls.v['keywords'], 'notes': cls.r['notes']}

    def test_apples_limits(self):
        self.assertLessEqual(len(self.ai['name']), 30)
        self.assertLessEqual(len(self.ai['subtitle']), 30)
        self.assertLessEqual(len(self.v['promotionalText']), 170)
        self.assertLessEqual(len(self.v['keywords'].encode()), 100)
        self.assertLessEqual(len(self.v['description']), 4000)
        self.assertLessEqual(len(self.r['notes']), 4000)
        self.assertNotRegex(self.v['keywords'], r',\s')            # spaces after commas spend the 100 bytes
        words = self.v['keywords'].split(',')
        self.assertEqual(len(words), len(set(words)))
        for w in words:                                             # the name and subtitle are indexed already
            self.assertNotIn(w.lower(), (self.ai['name'] + ' ' + self.ai['subtitle']).lower().split())

    def test_the_listings_rules(self):
        for k, t in self.texts.items():
            self.assertNotIn('—', t, k)
            self.assertNotIn('·', t, k)
            for m in MARKS:
                self.assertIsNone(re.search(r'\b' + re.escape(m) + r'\b', t), (k, m))
            self.assertIsNone(re.search(r'\bships?\b|\bvessels?\b|\bboats?\b', t, re.I), k)
        for k, t in self.texts.items():                              # Round 279's counted claim: most, not every, building
            self.assertEqual(t.count('measured height'), t.count('most at their measured height'), k)
            self.assertNotRegex(t, r'(?i)every building', k)
        self.assertEqual(self.ai['name'], 'Philly3D')
        self.assertIn('not affiliated with the City of Philadelphia or any transit agency', self.v['description'])
        self.assertIn('OpenStreetMap contributors', self.v['description'])

    def test_the_location_promise_matches(self):
        self.assertIn('Your location never leaves your device.', self.v['description'])
        self.assertIn('Your location never leaves your device.', (MODEL / 'privacy.html').read_text())
        info = plistlib.loads((ROOT / 'app' / 'ios' / 'App' / 'App' / 'Info.plist').read_bytes())
        self.assertIn('never stored or sent anywhere', info['NSLocationWhenInUseUsageDescription'])
        self.assertIn('It is never stored or sent.', self.r['notes'])

    def test_the_urls_are_pages_we_ship(self):
        d = (MODEL / 'deploy_philly3d.sh').read_text()
        for url in (self.ai['privacyPolicyUrl'], self.v['supportUrl']):
            m = re.fullmatch(r'https://philly3d\.com/(\w+\.html)', url)
            self.assertTrue(m, url)
            self.assertTrue((MODEL / m.group(1)).exists(), url)
            self.assertIn('cp ' + m.group(1) + ' "$TMP/"', d)
        self.assertEqual(self.v['marketingUrl'], 'https://philly3d.com/')

    def test_categories_and_review(self):
        self.assertEqual(self.ai['primaryCategory'], 'NAVIGATION')
        self.assertEqual(self.ai['secondaryCategory'], 'TRAVEL')
        self.assertIs(self.r['demoAccountRequired'], False)
        self.assertNotRegex(json.dumps(self.d), r'[\w.+-]+@(?!philly3d\.com)[\w-]+\.\w+')   # no personal address in the repo


if __name__ == '__main__':
    unittest.main()
