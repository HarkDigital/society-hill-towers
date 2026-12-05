"""Round 281 (the phone plan's F7, the App Store pack): the support page.

The App Store asks every listing for a Support URL that reaches a way to contact the developer. support.html is served at
https://philly3d.com/support.html beside the privacy policy (deploy_philly3d.sh ships it and checks the live copy), says how
to fly the city and what to do when it is slow, and gives support@philly3d.com (Round 283, Mike, Dec 5: a support mailbox of
its own) with the privacy policy's address for privacy questions. Its promises about
location must match the policy's, and it names no ships, no agency's mark and no team (the listing's own rule)."""
import html
from pathlib import Path
import re
import unittest

MODEL = Path(__file__).resolve().parents[1]


def text_of(page):
    t = re.sub(r'<style.*?</style>', '', page, flags=re.S)
    return html.unescape(re.sub(r'<[^>]+>', ' ', t))


class Support(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = (MODEL / 'support.html').read_text()
        cls.policy = (MODEL / 'privacy.html').read_text()

    def test_it_gives_a_way_to_reach_us(self):
        mails = set(re.findall(r'mailto:([\w.+-]+@[\w.-]+)', self.page))
        self.assertEqual(mails, {'support@philly3d.com', 'privacy@philly3d.com'})   # no other address, and no personal one
        self.assertIn('id="supportMail" href="mailto:support@philly3d.com"', self.page)   # the first one a person reads
        self.assertIn('mailto:privacy@philly3d.com', self.policy)                     # privacy questions: the policy's own
        self.assertIn('href="privacy.html"', self.page)

    def test_house_style(self):
        t = text_of(self.page)
        self.assertNotIn('—', t)                      # no em dash in what a person reads
        self.assertNotIn('·', t)
        self.assertIn('Last updated', t)
        for word in ('ship', 'SEPTA', 'Eagles', 'Phillies', 'Flyers', 'Sixers', 'Rocky', 'ESPN', 'Ticketmaster'):
            self.assertNotIn(word, t, word)
        self.assertIn('never sent anywhere', t)            # the policy's promise: the location never leaves the device
        self.assertIn('Your location never leaves your device.', text_of(self.policy))

    def test_the_deploy_ships_and_checks_it(self):
        d = (MODEL / 'deploy_philly3d.sh').read_text()
        self.assertIn('cp support.html "$TMP/"', d)
        self.assertIn('"$TMP/support.html"', d)
        self.assertIn('the live support.html does not match this one', d)


if __name__ == '__main__':
    unittest.main()
