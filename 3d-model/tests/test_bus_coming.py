"""Round 281: a stop's coming buses list each bus once.

On Dec 4, 2026 SEPTA's stops/ endpoint answered with two GTFS releases at once (20261101 and 20261122), so every stop of
every route was listed twice and the near me card and the bus stop card showed every bus twice ("Route 21 to Columbus-Dock:
3 stops away" on two rows), which the App Store screenshots caught. busComing now reads the newest release already in force
on the trips' own service date and never lists one trip twice. This runs the page's own busComing in Node on that shape."""
import json
from pathlib import Path
import shutil
import subprocess
import unittest

MODEL = Path(__file__).resolve().parents[1]


def cut_bus_coming():
    src = (MODEL / 'app.js').read_text()
    a = src.index('  function busComing(rec) {')
    b = src.index('  function jsonpUrl(', a)
    return src[a:b]


def stops(release, seq_shift=0):
    return [{'route_id': '21', 'direction_id': 0, 'release_name': release, 'stop_id': sid, 'stop_sequence': seq + seq_shift}
            for sid, seq in (('100', 10), ('200', 20), ('300', 30))]


TRIPS = [
    {'route_id': '21', 'trip_id': 'A', 'vehicle_id': '1', 'direction_id': 0, 'trip_headsign': 'Columbus-Dock', 'lat': '39.95',
     'lon': '-75.15', 'delay': 2, 'next_stop_sequence': 17, 'trip_completion': '40', 'transit_date': '2026-12-04', 'status': 'ON-TIME'},
    {'route_id': '21', 'trip_id': 'B', 'vehicle_id': '2', 'direction_id': 0, 'trip_headsign': 'Columbus-Dock', 'lat': '39.95',
     'lon': '-75.16', 'delay': 0, 'next_stop_sequence': 12, 'trip_completion': '20', 'transit_date': '2026-12-04', 'status': 'ON-TIME'},
]


def run(stop_list, trips=TRIPS, stop_id='200'):
    harness = cut_bus_coming() + '''
const SEPTA_GEO = { lon0: -75.14475, lat0: 39.94547, mx: 85344, mz: 110574 };
const DATA = %s;
function routeStops(r) { return Promise.resolve(DATA.stops); }
function v2Get(q) { return Promise.resolve(DATA.trips); }
busComing({ r: '21', id: %s, x: 0, z: 0 }).then((rows) => console.log(JSON.stringify(rows)));
''' % (json.dumps({'stops': stop_list, 'trips': trips}), json.dumps(stop_id))
    out = subprocess.run(['node', '-e', harness], capture_output=True, text=True, timeout=30)
    if out.returncode:
        raise AssertionError(out.stderr)
    return json.loads(out.stdout)


@unittest.skipUnless(shutil.which('node'), 'node is needed to run the page code')
class BusComing(unittest.TestCase):
    def test_one_release_lists_each_bus_once(self):
        rows = run(stops('20261122'))
        self.assertEqual([(r['away'], r['route']) for r in rows], [(3, '21'), (8, '21')])

    def test_two_releases_at_once_list_each_bus_once(self):
        rows = run(stops('20261101') + stops('20261122'))
        self.assertEqual(len(rows), 2)
        self.assertEqual(sorted(r['away'] for r in rows), [3, 8])

    def test_the_release_in_force_is_read(self):
        # the old release numbers the stop 20, the release in force 25 (a stop added before it): the card counts from 25
        rows = run(stops('20261101') + stops('20261122', 5))
        self.assertEqual(sorted(r['away'] for r in rows), [8, 13])
        # a release that starts after the trips' service date is not in force yet
        rows = run(stops('20261122') + stops('20261220', 5))
        self.assertEqual(sorted(r['away'] for r in rows), [3, 8])

    def test_a_loop_counts_its_first_coming_visit(self):
        loop = stops('20261122') + [{'route_id': '21', 'direction_id': 0, 'release_name': '20261122', 'stop_id': '200', 'stop_sequence': 40}]
        rows = run(loop)
        self.assertEqual(sorted(r['away'] for r in rows), [3, 8])
        # a bus already past the first visit is still counted for the second
        past = [dict(TRIPS[0], next_stop_sequence=25)]
        self.assertEqual([r['away'] for r in run(loop, past)], [15])

    def test_no_answer_is_null(self):
        harness = cut_bus_coming() + '''
const SEPTA_GEO = { lon0: 0, lat0: 0, mx: 1, mz: 1 };
function routeStops(r) { return Promise.resolve(null); }
function v2Get(q) { return Promise.resolve(null); }
busComing({ r: '21', id: '200', x: 0, z: 0 }).then((rows) => console.log(JSON.stringify(rows)));
'''
        out = subprocess.run(['node', '-e', harness], capture_output=True, text=True, timeout=30)
        self.assertEqual(out.stdout.strip(), 'null')


if __name__ == '__main__':
    unittest.main()
