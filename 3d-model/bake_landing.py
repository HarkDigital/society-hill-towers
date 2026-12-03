#!/usr/bin/env python3
"""The landing page's flyover (Round 279, the phone plan's F3): a 25 s portrait video of the city and its poster, for
landing.html, the light page a phone is sent to (template.html's first script, LANDING_ON).

Three steps, all on this Mac and nothing downloaded:
1. Fly: the built page is staged in a scratch folder (the page copied, art/ linked beside it) and the capture skill's
   render.mjs loads it on the COMPUTER path at a portrait 720 by 1280 window drawn at 1.5 times (a phone held upright
   would show the rotate gate), by day under a pinned clear sky, the walkers left out and every layer with a pin turned off,
   then runs tools/landing_flyover.js in the page: the path flown once to load it, then flown again a frame at a time at a
   1/30 s frame clock, each frame POSTed as a JPEG to a sink this script runs.
2. Encode: tools/frames_to_mp4.swift (compiled here with swiftc -O) takes the 1080 by 1920 frames down to 720 by 1280
   (that is the supersampling), lays the last second over the first so the loop has no cut, and writes H.264 with the index
   first, and the poster (the video's first frame).
3. Name: both files go under art/landing/ named by their content's hash (art_files.write_bytes), landing.html's two paths
   are rewritten, and only then are the old ones pruned. The deploy ships art/ before the page; the app never carries
   these (app/scripts/art-touch.mjs, SITE_ONLY).

    python3 bake_landing.py                        # fly, encode, name (about two minutes)
    python3 bake_landing.py --keep /tmp/frames     # the same, keeping the flown frames
    python3 bake_landing.py --frames /tmp/frames   # encode and name frames flown before (try another --kbps)

The budget: landing.html, the video and the poster stay under build.py's LANDING_MAX (2.85 MB: 3 MB less what Google's tag
adds on the site); build.py refuses a landing page over it, and this prints where the three stand against it."""
import argparse
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import art_files  # noqa: E402

RENDER = os.path.join(HERE, '..', '.claude', 'skills', 'philly3d-capture', 'scripts', 'render.mjs')
FLY = os.path.join(HERE, 'tools', 'landing_flyover.js')
ENC = os.path.join(HERE, 'tools', 'frames_to_mp4.swift')
LANDING = os.path.join(HERE, 'landing.html')
W, H, DPR = 720, 1280, 1.5
FPS, BLEND = 30, 1
KBPS = 690   # 25 s at 690 kbps lands near 2.2 MB
POSTER_Q = 0.35   # ImageIO's JPEG quality: 0.72 made a 334 KB poster, 0.5 a 200 KB one
QUERY = 'dev=1&dpr=%g&wx=clear&rkcheck=0&people=0' % DPR
CLOCK = [2026, 10, 12, 585]   # 9:45 on a clear October morning: the sun behind the eye's left shoulder all the way in
FIRST = {'pos': [800, 180, -250], 'look': [-1850, -450, -830]}   # landing_flyover.js's first pose (it poses every frame itself)
PIN_LAYERS = ['btnFlights', 'btnShips', 'btnAmtrak', 'btnConcerts', 'btnClosures', 'btnMarkers', 'btnArt', 'btnStations',
              'btnCivic', 'btnStops', 'btnStreets']   # render.mjs turns the SEPTA vehicles and Indego off itself
FRAME_NAME = re.compile(r'f\d{4}\.jpg')


def landing_max():
    with open(os.path.join(HERE, 'build.py')) as f:
        m = re.search(r'^LANDING_MAX = ([\d_]+)', f.read(), re.M)
    return int(m.group(1).replace('_', '')) if m else None


def sink(folder):
    """A capture sink on a free port: POST /cap?name=f0000.jpg writes the body into folder. Returns (server, port)."""
    class Handler(http.server.BaseHTTPRequestHandler):
        def _cors(self):
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Headers', '*')
            self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')

        def do_OPTIONS(self):
            self.send_response(204)
            self._cors()
            self.end_headers()

        def do_POST(self):
            q = self.path.split('name=', 1)[-1]
            n = int(self.headers.get('Content-Length', 0))
            data = self.rfile.read(n)
            if not FRAME_NAME.fullmatch(q):
                self.send_response(400)
                self._cors()
                self.end_headers()
                return
            with open(os.path.join(folder, q), 'wb') as f:
                f.write(data)
            self.send_response(200)
            self._cors()
            self.end_headers()
            self.wfile.write(b'ok')

        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def fly(tmp, frames, page):
    stage = os.path.join(tmp, 'stage')
    os.makedirs(stage)
    shutil.copyfile(page, os.path.join(stage, 'society-hill-towers.html'))
    os.symlink(os.path.join(HERE, 'art'), os.path.join(stage, 'art'))
    srv, port = sink(frames)
    off = ', '.join("'%s'" % b for b in PIN_LAYERS)
    js = ("window.__flySink = 'http://127.0.0.1:%d/cap'; for (const id of [%s]) { const el = document.getElementById(id); "
          "if (el && el.classList.contains('on')) el.click(); } 1") % (port, off)
    poses = os.path.join(tmp, 'poses.json')
    with open(poses, 'w') as f:
        json.dump([dict(FIRST, name='first', clock=CLOCK, js=js)], f)
    cmd = ['node', RENDER, '--dir', stage, '--page', 'society-hill-towers.html', '--poses', poses, '--out', os.path.join(tmp, 'still'),
           '--query', QUERY, '--w', str(W), '--h', str(H), '--frames', '30', '--eval', FLY]
    print('flying: ' + ' '.join(cmd[:2]) + ' ...', flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
    srv.shutdown()
    if r.returncode != 0:
        sys.exit('bake_landing: render.mjs failed:\n' + r.stderr[-3000:])
    out = json.loads(r.stdout)
    ev = out.get('eval') or {}
    if not isinstance(ev, dict) or '__err' in ev or not ev.get('frames'):
        sys.exit('bake_landing: the flyover did not run: %s\n%s' % (ev, json.dumps(out.get('console'))[:2000]))
    if out.get('failed'):
        sys.exit('bake_landing: the page reports failed steps: %s' % out['failed'])
    got = sorted(f for f in os.listdir(frames) if FRAME_NAME.fullmatch(f))
    if len(got) != ev['frames']:
        sys.exit('bake_landing: %d frames reached the sink of the %d flown' % (len(got), ev['frames']))
    print('flown: %s (built in %ss)' % (json.dumps(ev), out.get('buildSecs')), flush=True)
    return ev


def encode(tmp, frames, kbps):
    exe = os.path.join(tmp, 'frames_to_mp4')
    subprocess.run(['swiftc', '-O', ENC, '-o', exe], check=True, timeout=600)
    mp4, poster = os.path.join(tmp, 'flyover.mp4'), os.path.join(tmp, 'poster.jpg')
    r = subprocess.run([exe, frames, mp4, '--fps', str(FPS), '--size', '%dx%d' % (W, H), '--kbps', str(kbps), '--keyint', str(FPS * 5),
                        '--loop', str(FPS * BLEND), '--poster', poster, '--poster-quality', str(POSTER_Q)], capture_output=True, text=True, timeout=1800)
    if r.returncode != 0:
        sys.exit('bake_landing: frames_to_mp4 failed: ' + r.stderr[-2000:])
    print('encoded: ' + r.stdout.strip(), flush=True)
    return mp4, poster


def name(mp4, poster):
    """The new pair written beside the old, landing.html rewritten to name it (whole, through a temporary file), and only
    then the old pair pruned: a rewrite that fails leaves the page naming files that are still there."""
    with open(mp4, 'rb') as f:
        v = art_files.write_bytes(f.read(), 'landing', 'flyover', 'mp4')
    with open(poster, 'rb') as f:
        p = art_files.write_bytes(f.read(), 'landing', 'poster', 'jpg')
    with open(LANDING) as f:
        html = f.read()
    html, nv = re.subn(r'art/landing/flyover\.[0-9a-f]{10}\.mp4', v, html)
    html, np = re.subn(r'art/landing/poster\.[0-9a-f]{10}\.jpg', p, html)
    if not nv or not np:
        sys.exit('bake_landing: landing.html names no flyover or no poster to replace (%d, %d); nothing pruned' % (nv, np))
    with open(LANDING + '.tmp', 'w') as f:
        f.write(html)
    os.replace(LANDING + '.tmp', LANDING)
    gone = art_files.prune('landing')
    sizes = {'landing.html': os.path.getsize(LANDING), v: art_files.size(v), p: art_files.size(p)}
    total, cap = sum(sizes.values()), landing_max()
    for k, n in sizes.items():
        print('  %-44s %10s bytes' % (k, format(n, ',')))
    print('  %-44s %10s bytes%s' % ('total', format(total, ','), '' if cap is None else ' of LANDING_MAX %s%s' % (format(cap, ','), ', OVER' if total > cap else '')))
    print('pruned %d old file(s) from art/landing/' % gone)
    return total, cap


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--frames', help='encode the frames in this folder instead of flying the city again')
    ap.add_argument('--keep', help='keep the flown frames in this folder')
    ap.add_argument('--kbps', type=int, default=KBPS, help='the video\'s average bit rate (default %d)' % KBPS)
    ap.add_argument('--page', default=os.path.join(HERE, 'society-hill-towers.html'), help='the built page to fly (default: this checkout\'s)')
    args = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix='p3d-landing-')
    try:
        if args.frames:
            frames = args.frames
        else:
            frames = args.keep or os.path.join(tmp, 'frames')
            os.makedirs(frames, exist_ok=True)
            for f in os.listdir(frames):
                if FRAME_NAME.fullmatch(f):
                    os.remove(os.path.join(frames, f))
            fly(tmp, frames, args.page)
        mp4, poster = encode(tmp, frames, args.kbps)
        total, cap = name(mp4, poster)
        if cap is not None and total > cap:
            sys.exit('bake_landing: over the budget: take a lower --kbps (build.py will refuse this landing page)')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
