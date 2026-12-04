"""The App Store screenshots (Round 281, the phone plan's F7): six views, rendered for the 6.9-inch iPhone (2868 by 1320)
and the 13-inch iPad (2752 by 2064), both in landscape, the app's only orientation.

    python3 app/store/make_screenshots.py --dir <a folder holding society-hill-towers.html and its art/> [--out app/store/screenshots]

Each is the page on its touch path through the capture skill's render.mjs, the composited page (the HUD and the cards over the
canvas) at the device's own pixel ratio, with the city drawn at 1.6, the ratio a phone's Auto rests at: never a ratio the
device does not draw (render.mjs's header). The page must be staged outside Dropbox (CLAUDE.md, the laptop caveat), and the
weather is pinned (cirrus) so the sky does not follow today's. The two night views come first, so the page's first frame seeds
the skyline lights of their date (Oct 22, 2026: pink on BOMA's calendar), and the near me card shows the live buses and trains
of the moment it runs. The listing's rules hold in the pictures too: no ship, no team, no agency's mark, no card that names one
(so the Rail Stations layer is off in every view: an L station's pin wears SEPTA Metro's line bullet; the near me card's
station row reads the stations' list, not the layer).
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
RENDER = ROOT / '.claude' / 'skills' / 'philly3d-capture' / 'scripts' / 'render.mjs'

DEVICES = {   # name: (CSS width, CSS height, device pixel ratio): the screen in landscape
    'iphone-6.9': (956, 440, 3),
    'ipad-13': (1376, 1032, 2),
}
ORBIT, CITY_HALL = [-1138.2, 318.6, -337.2], [-1603, 78, -802]   # the entry orbit's south-east pose (poses.md)
BRIDGE = {'iphone-6.9': ([880, 90, -520], 0.15, -0.06), 'ipad-13': ([960, 125, -120], 0.12, -0.07)}   # the iPad's 4:3 needs it farther

TIDY = ("const d = document.getElementById('devhud'); if (d) d.style.display = 'none';"
        " for (const id of ['btnMarkers', 'btnArt', 'btnStations']) { const el = document.getElementById(id); if (el && el.classList.contains('on')) el.click(); }"
        " if (__dbg.credit) __dbg.credit('fold');")
SPIN = "for (let i = 0; i < 90; i++) { __dbg.frameOnce(); await new Promise((r) => setTimeout(r, 40)); }"


def layer(btn, on):
    return f"{{ const b = document.getElementById('{btn}'); if (b && b.classList.contains('on') !== {str(on).lower()}) b.click(); }}"


def repose(x, y, z, yaw, pitch):   # after a glide: place the eye so the card stands clear of the bar
    return f"__dbg.goFly({x}, {y}, {z}, {yaw}, {pitch}); " + SPIN


def poses(device):
    bp, byaw, bpitch = BRIDGE[device]
    near = ("(async () => { " + layer('btnFlights', True) + " __dbg.locateAt(39.9496, -75.1503, 10); " + SPIN
            + " await new Promise((r) => setTimeout(r, 5000)); " + repose(-474, 150, -60, 0, -0.12) + " return 1; })()")
    marker = ("(async () => { " + layer('btnMarkers', True) + " document.getElementById('btnSearch').click();"
              " const inp = document.getElementById('searchInput'); inp.value = 'Common Sense'; inp.dispatchEvent(new Event('input'));"
              " inp.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true })); " + SPIN
              + repose(-145, 110, 880, 0, -0.08) + " return 1; })()")
    return [
        {'name': '02-bridge-night', 'pos': bp, 'yaw': byaw, 'pitch': bpitch, 'clock': [2026, 10, 22, 1290], 'js': '(() => { ' + TIDY + ' return 1; })()'},
        {'name': '06-cityhall-night', 'pos': ORBIT, 'look': CITY_HALL, 'clock': [2026, 10, 22, 1290], 'js': '(() => { ' + layer('btnFlights', False) + ' return 1; })()'},
        {'name': '01-cityhall-day', 'pos': ORBIT, 'look': CITY_HALL, 'clock': [2026, 10, 22, 900], 'js': '(() => { ' + layer('btnFlights', True) + ' return 1; })()'},
        {'name': '03-spruce-street', 'pos': [60, 16, 120], 'yaw': -1.6, 'pitch': -0.1, 'clock': [2026, 10, 22, 1000]},
        {'name': '04-near-me', 'pos': [-600, 200, 200], 'look': [-750, 0, -300], 'clock': [2026, 12, 4, 750], 'js': near},
        {'name': '05-marker-card', 'pos': [-300, 120, 700], 'look': [-145, 0, 560], 'clock': [2026, 10, 22, 930], 'js': marker},
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True, help='a staged folder with society-hill-towers.html and art/')
    ap.add_argument('--out', default=str(ROOT / 'app' / 'store' / 'screenshots'))
    ap.add_argument('--only', choices=sorted(DEVICES), help='one device')
    a = ap.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix='p3d-store-'))
    runs = []
    for dev, (w, h, dsf) in DEVICES.items():
        if a.only and dev != a.only:
            continue
        pf, raw = tmp / (dev + '.json'), tmp / dev
        raw.mkdir()
        pf.write_text(json.dumps(poses(dev), indent=1))
        cmd = ['node', str(RENDER), '--dir', a.dir, '--page', 'society-hill-towers.html', '--poses', str(pf), '--out', str(raw),
               '--query', 'dev=1&dpr=1.6&wx=cirrus', '--touch', '--w', str(w), '--h', str(h), '--dsf', str(dsf), '--dom', '--png']
        runs.append((dev, w * dsf, h * dsf, raw, subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
    bad = False
    for dev, W, H, raw, p in runs:
        log = p.communicate()[0]
        try:
            rep = json.loads(log[log.index('{'):log.rindex('}') + 1])
        except ValueError:
            print(dev, 'render failed:\n' + log[-2000:]); bad = True; continue
        if rep.get('failed') or any(s.get('error') for s in rep['shots']):
            print(dev, 'failed steps or shots:', rep.get('failed'), [s for s in rep['shots'] if s.get('error')]); bad = True
        dest = Path(a.out) / dev
        dest.mkdir(parents=True, exist_ok=True)
        for s in rep['shots']:
            if not s.get('file'):
                continue
            im = Image.open(s['file']).convert('RGB')   # the App Store refuses an alpha channel
            if im.size != (W, H):
                print(dev, s['name'], 'is', im.size, 'not', (W, H)); bad = True; continue
            im.save(dest / (s['name'] + '.jpg'), quality=92, optimize=True)
            print(dev, s['name'], im.size, os.path.getsize(dest / (s['name'] + '.jpg')) // 1024, 'KB')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
