---
name: philly3d-capture
description: Run, screenshot, and verify the Philly3D page (3d-model/society-hill-towers.html) in the Claude browser pane, including before/after comparison against the deployed build. Use this skill whenever you need to SEE the Philly3D model rather than reason about its source: any change to app.js, the shaders, the packers or the baked data; any request to screenshot, capture, compare, or check how something looks; any "did this break anything" or "show me before and after"; any check of a card, a badge, a label or a light theme; and any citywide survey through the __dbg probes. Use it even when the ask sounds like a small edit, because the page cannot be served from the checkout and the pane runs no animation frames, so the naive approach silently fails.
---

# Verifying Philly3D in the browser pane

The page is a single 26 MB HTML file with no dev server, no build watcher and no
test harness for its rendering. The only way to know a change worked is to look
at it. Two environment facts make the naive approach fail silently rather than
loudly, which is why this skill exists:

- **macOS TCC blocks serving from the checkout.** The pane's dev server calls
  `os.getcwd()` and gets a PermissionError inside Dropbox CloudStorage. Always
  serve a copy from the session scratchpad.
- **The pane runs no animation frames.** Nothing renders on its own. Every frame
  is one `__dbg.frameOnce()` call. A page that looks frozen is working correctly.

Read `references/pane-gotchas.md` before a long session. It holds the timing and
throttling facts that cost the most time to rediscover. `references/poses.md` has
the camera pose tables, the entry orbit's eight poses (the first view) among them.

## The loop

### 1. Build and stage

```bash
cd 3d-model && python3 build.py
SP="<session scratchpad>/serve" && mkdir -p "$SP"
cp 3d-model/society-hill-towers.html "$SP/after.html"
```

For a before/after, take the baseline from git rather than rebuilding it:

```bash
git show HEAD:3d-model/society-hill-towers.html > "$SP/before.html"
```

This settles "did this round break it" in two minutes, and it distinguishes a
regression you introduced from something that was already wrong. Round 85's Kelly
Drive kink turned out identical in the deployed build, which is the only reason it
did not eat the round.

### 2. Serve it

Add one entry to `.claude/launch.json` pointing at that directory, then
`preview_start` it by name. Reuse an existing entry whose path still exists rather
than adding another; the file has accumulated a dead entry per session.

```json
{ "name": "sht-serve", "runtimeExecutable": "sh",
  "runtimeArgs": ["-c", "cd <scratchpad>/serve && exec python3 -m http.server 8947"],
  "port": 8947 }
```

### 3. Load, and bump the cache-buster

```
http://localhost:8947/after.html?dev=1&dpr=1&v=1
```

`?dev=1` is what exposes `window.__dbg`; without it nothing below works. **Bump
`v` on every reload.** `navigate` to a URL the pane already shows does not
reload, so a rebuilt `after.html` keeps running the old build and you debug a
ghost.

**For a timing run add `rkcheck=0`** (`?dev=1&dpr=1&rkcheck=0`). Since Round 225,
under `?dev` every roof mask the scanline answers is also asked of the old
`roofKitMask`, which is how one load proves the two agree on its own engine
(`__dbg.PERF.roofKitMask`: `differ` must read 0, `checked` equals `masks` less
`fallbacks`). That second mask makes `rk` and the far steps dearer than a visitor's
(4,010 ms against 811 ms for the same 284,102 calls in headless Chrome), so never
compare a default `?dev` load's `rk` or build time with a beacon's, or with a run
that had the check off.

### 4. Poll for `__dbg` and a lit Enter button in its own call

`javascript_tool` times out at 45 s and a cold load takes 40 to 45 s, so a call
that both waits and captures will die mid-capture while the page keeps going.
Split it: poll in one call capped at 38 s, act in the next.

```js
const t0 = performance.now(), lit = () => window.__dbg && window.__dbg.goFly && !document.getElementById('btnEnter').disabled;
while (performance.now() - t0 < 38000) {
  if (lit()) break;
  await new Promise(r => setTimeout(r, 1000));
}
({ ready: !!lit(), secs: Math.round((performance.now() - t0) / 1000) })
```

A warm reload lands in 6 to 8 s, so most calls after the first are quick.

Wait for the button, not only for `__dbg` (Round 229). Enter lights at the end of the
first drawn frame, no longer as the build ends, and a click on a disabled button does
nothing at all: the veil stays up and the page never enters. The pane draws no frame of
its own, so the page's fallback draws that first frame from a timer about 1.5 s after
`__dbg` appears (a hidden pane's timers tick once a second, so allow 3 s) and then lights
the button; `__dbg.frameOnce()` lights it at once. `__dbg.PERF.enterBy` reads `'timer'`
when the fallback did it, and `__dbg.PERF.lit - __dbg.PERF.ready` is the wait in ms.

That first frame is drawn at the REAL hour and date, before any tool can set a clock
or a pose, and whatever a first frame seeds then shows in a capture taken at another
hour than its pose's. Round 229 measured three such things in one parity run after dark:

- the city's probe kept Center City's cube from the night frame under a day clock, and
  the glass towers drew grey-black by day, 6.34% of the entry orbit's pixels. That one
  was a bug in the page, on the build before as well once a frame was forced first, and
  a visitor could reach it; it is fixed (`cityEnvTick`, `tests/test_cityenv_request.py`);
- the skyline theme is seeded by the first frame and eases 20 s from there, so a night
  pose a few seconds of model time later wore the real night's colours half eased to the
  pose's date (3.9% at City Hall, with two runs of either build identical to the pixel);
- a build from Round 229 on has drawn one frame more than an older build at every pose,
  so the water's phase and anything else that moves by the frame's dt is one frame on
  (5.8% over the Schuylkill at 30th Street, 0.11% at the waterfront).

So `render.mjs` now carries its first pose's clock in the link (`#t=YYYYMMDD,minutes`,
which the page reads before it builds) and the first frame is drawn under it: a capture
no longer depends on the hour it is taken at. `--first-live` leaves the first frame to
the real clock, which is how to look for a first-frame latch on purpose (a visitor whose
first frame is not what they later look at, a tab loaded in the background or the time
panel, can reach whatever it finds). `--prime 1` draws one frame after Enter and before
the first pose: use it on a build from BEFORE Round 229 when it is compared with a newer
one, so both have drawn the same frames. With both, Round 229 against the build before
it was at each pose's own floor, bar the round's one data change (Camden's heights: 127
pixels across the Delaware at `orbit-n`, 97 lit points at `night-cityhall`). A difference
that is the same to the pixel on every run is never noise: find what the first frame
seeded. Two poses do have noise of their own, in some runs of one build against itself:
`r-walnut-topdown` (one grove, 1.04%) and `schuylkill-air` (0.06 to 0.27%); `x-30th-st`
sits at 0.12 to 0.14% always.

### 5. Get past the chrome

```js
for (const id of ['btnGuideClose', 'btnEnter']) {
  const el = document.getElementById(id); if (el) el.click();
}
```

The guide is a first-visit overlay keyed on `localStorage philly3d.guide`, and the
scratch origin is always a first visit. Turn off `#btnTransit` and `#btnIndego`
for a clean architectural view: the SEPTA bubbles clutter every pose.
`render.mjs` and `shot.mjs` click both off themselves after Enter, so a pose that
needs the live buses (their lamps after dark, Round 277, or a bus card) must click
`btnTransit` back on in its own `js` and wait for the feed, or park one with
`__dbg.busAt(x, z, heading, route)`.

### 6. Check markup headlessly before reaching for pixels

Most verification is not visual at all. `__dbg.cardFor(kind, id)` returns the
card's `innerHTML` as a string, so a card's text, link or badge can be asserted
without a single screenshot, and the assertion is exact rather than eyeballed.

```js
const d = window.__dbg;
d.amtrakTest();                      // seeds four fixture trains
d.cardFor('amtrak', 't655');         // -> the card's innerHTML
```

The other feeds have the same shape: `flightTest()`, `shipTest()`,
`concertTest()`, `closureTest()`. Kinds for `cardFor` are `amtrak`, `flight`,
`closure`, `market`, `marker`, `art`, and ships by default.

### 7. Capture when you actually need pixels

Screenshots of a hidden pane fail, so captures go through a page-side helper that
POSTs the canvas to a local sink.

```bash
python3 .claude/skills/philly3d-capture/scripts/capture_server.py 8934   # background
lsof -nP -i :8934      # kill a previous session's sink first, or captures land in its scratchpad
```

Inject `scripts/cap.js` as a string, then:

```js
await __cap('skyline-after.jpg', -300, 240, 900, -0.653, -0.12, 6);
```

Files land in `captures/` beside the sink script; `Read` them afterwards (a name
ending in `.png` is written as a PNG, anything else as a jpeg).

Since Round 167 `__cap` and `__frames` yield a task between frames and are async:
`await` every call and never start a second capture before the first resolves. On
WebGL 2 the pins' depth image is read back behind a fence, and a fence passes only
between tasks, so frames driven inside one task (a bare `frameOnce()` loop) judge
the pins against the image of the pose before, and after a move under 300 m the
pins in the capture belong to the old view. Even yielding, an unpaced loop can
leave a read in flight for 30 frames or more (measured headless on Metal: a read
lands 150 to 400 ms after it goes under the page's own loop, later in an unpaced
one), so when the pins must answer to the captured
pose call `__dbg.pinAsync(false)` first, which forces the synchronous read, and
`__dbg.pinAsync(true)` after. `__dbg.pinAsync()` reports how many reads were issued
and landed.

Two constraints that produce silent garbage when broken:

- **Never `await` between the last `frameOnce()` and `toBlob`.** The compositor
  can present and clear the buffer in that gap and you get a 17 KB all-black jpeg
  that looks like a rendering bug.
- **Keep one `javascript_tool` call under about six captures**, or it times out at
  45 s while the page carries on, leaving you unsure which captures are real.

The canvas never includes the HUD or any DOM card. For those, take the pane's own
screenshot instead, which means the pane has to be visible, or run `render.mjs --dom`
(Round 246), which saves the composited page from headless Chrome: the labels, the
placards and the cards over the canvas, in device pixels. The event placards come up on
demand with `__dbg.scoreTest(); __dbg.concertTest()` in a pose's `js`. In zsh pass
`--touch --w 740 --h 360` literally: an unquoted `$extra` is one argument there, and
the run silently renders a computer. For the phone's HUD as an iPhone lays it (Round
277), add `--dsf 3` (with `--w 956 --h 440` the shot is 2868 by 1320, and `dpr=1.6` in
the query is the ratio the city is drawn at): it starts Chrome at that scale, because
the emulated ratio alone lays a `0.5px` border as a whole CSS pixel and the hairlines
do not show. A pin that is not drawn for a second rises from nothing again
(`pinRise`), so a probe that taps pins draws frames without a gap that long.

### 7b. Measure pins and flicker instead of eyeballing them

Mike has reported pins that flash or vanish (Rounds 126, 127, 138, 143) and flicker
(Rounds 130, 140, 144) again and again; settle each with a number, before and after:

- **Pins**: inject `scripts/pin_sweep.js`, then `await __pinSweep([[x, y, z, yaw0, yaw1], ...])`
  on the deployed build (`before.html`) and the new one at the same eyes. Since Round 167 the
  pins' depth image is read back behind a fence on WebGL 2, and a fence passes only between
  tasks: a probe that loops `frameOnce()` in one call sees no new image until it yields (the
  sweep yields every frame; `__dbg.pinAsync(false)` forces the old synchronous read). It returns
  on-screen showings and blinks; Round 143 went from 135 of 189 to 5 of 47. Since Round 169 a pin with
  aPinVis 1 can still be collapsed by the gate in its vertex shader (`__dbg.pinGate()` names the images it
  reads), so the sweep's aPinVis alone overcounts what is shown.
- **Pins through buildings** (Round 169): inject `scripts/pin_through.js`, run a scripted turn or fly with
  `await __PM.run(...)`, then `__PM.post()`: every recorded frame against a ground-truth image at its own
  camera, the gate recomputed. Compare `through` and `placardThrough` on `before.html` and the new build;
  set `__PM.fps = 60` on a computer-sized page. Round 169 went from 981 to 8,388 pin-frames a run to 0 to
  105 on a phone (every one on a frame a phone draws no image) and 0 on a computer.
- **Pin flashes, headless** (Round 262): `node scripts/pin_flash.mjs <dir> <page> "dev=1&rkcheck=0[&pinsoft=0]" <label> -`
  drives `pin_through.js` through three scripted flights in its own headless Chrome (no 45 s limit, phone path by default,
  `--desk` for a computer at 60 fps) and prints `through`, `throughDeep`, `flashes` and `jolts` per flight; `--posts` scores
  many gate shapes from one recorded run, `--grab oldcity:240:0` writes the frames, `scripts/frames_to_mp4.swift` turns
  them into an MP4 and `scripts/video_frames.swift` pulls the frames out of a screen recording Mike sends (no ffmpeg here).
  Round 262's baseline, phone, Old City: 636 flashes on the old gate (`?pinsoft=0` since Round 263), 22 on the soft one.
  Round 282 added `pulses` (a pin's drawn size reversing by 0.2 or more: what Mike's Dec 4 recording showed, which
  `flashes` missed because a pulse never crosses its 0.2 and 0.7 lines), `toggles`, `tv` and `tdWhy` (why a deep tip was
  drawn: the image's lag, then `box` or `kept` under the whole gate), the flight `cc` (Center City, low and slow), and
  variants through a JSON file of `{ whole: {...}, cpu: {...} }` (`__dbg.pinWhole`, `__dbg.pinSoft`). `through` counts only
  pins drawn over half size, so the soft gate's pins shrunk at an edge never counted (its `partial` did). Round 282's
  three phone flights: the soft gate 44 flashes, 2,611 pulses, 74 through; the whole gate 4, 72, 210 (`throughDeep` 4 of 24,000).
  Round 284 (buildings hide a pin only within a tenth of a mile, `?pinline=0` the old rule): the recomputed gate takes the
  page's line (`__dbg.pinGate().line`), and every count is also split at 160.934 m from the frame's eye on every build, so a
  before and an after compare alike: `throughNear` (the real error under the line) against `farThrough` (drawn over a
  building past it, by design), `flashNear`, `pulsesNear`, `togglesNear`, `throughDeepNear`, `onScreenNear`,
  `placardThroughNear`; each run carries `cpuMs`, the frames' own JavaScript.
- **Taps on pins** (Round 277): `render.mjs ... --touch --w 956 --h 440 --eval scripts/pin_taps.js` taps every shown
  marker pin twice at 54 eyes in the core with real pointer events, on its badge and 8 CSS px off it, and counts the pins
  whose near miss opens another card than the badge's (`total.refused`, `total.other`). Both must read 0: the finger slop
  shows a pin exactly where a direct hit does. Its first cut asked the tap's ray as well and read 11 and 1 of 35, all on
  pins 220 to 780 m off, which a check on one pin in clear view 60 m away had passed.
- **Flicker**: three PNG captures 0.5 m apart, then
  `python3 scripts/flicker_diff.py captures/<prefix> --crop x0,y0,x1,y1` and read the crop.

### 7c. Measure memory the way an iPhone counts it (Round 158)

Never read the pane's `performance.memory` as live memory: Chrome collects lazily, and Round 158 read 800 to 1,500 MB
there against a live heap of 114 MB. On iOS the page is charged for its JS heap AND every WebGL buffer and texture, and
WebKit's ANGLE Metal backend keeps a padded copy of any vertex stream whose stride or offset is not a multiple of 4.
The tools in `scripts/memory/` (Node 18+, Google Chrome installed; they launch their own headless Chrome):

- `inject.py in.html out.html`: stages a build with `gpuhook.js` (bufferData / texImage2D / renderbuffer bytes, the
  peak, and the ANGLE audit: `__gpu.mis`, bytes of padded copies by stream format) ahead of everything.
- `measure.mjs <url> <label> <port>`: phone emulation (740x360 at 1.25, touch), a forced GC and the live heap at every
  loading-message change, then Enter, six frames and a look around; writes `meas-<label>.json` (peak live and where,
  GPU and copies at ready, after the frames, after the look, triangles, `PERF.failed`, the tier). Add `&lite=0|1|2`.
- `snap.mjs <url> <label> <port> <regex>`: a heap snapshot at the first loading message matching the regex, summarised
  by constructor and largest strings; `node --max-old-space-size=8192 retainers.mjs snap-<label>.heapsnapshot` groups
  closures, arrays, strings and numbers by their retainer chain (it found Round 158's 345,000 road-triangle closures).

Compare against a build from git that is known to work on the phone (`git show <sha>:3d-model/society-hill-towers.html`):
Round 158's reference is Sep 17's e90c765, 981 MB of GPU plus copies after the first frames, 162 MB peak live heap.

Since Round 229 the Enter button lights after the first drawn frame, and both `measure.mjs` and `beacons_headless.mjs`
take their "at ready" reading when the button lights with animation frames held: on a build from Round 229 on that
reading is taken AFTER the first frame (the page's fallback has drawn it), on an older build before it, so the two are
not the same instant. The first frame uploads what the last steps staged, so compare "after the frames" across that
line, or take a true at-Ready reading by polling `__dbg.PERF.ready` and calling `clearTimeout(__dbg.PERF.enterTimer)`
in the same evaluation, then `__dbg.frameOnce()` to draw the frame and light the button (since Round 245 the button
lights at the end of the first frame that links no program, at most the fifth: call `__dbg.frameOnce()` until it is
lit, never once and click). The page's own GPU bytes at Ready (the ready beacon's `gb` fields) are taken in build() and
did not move. Since Round 245 the fallback draws up to five frames before the button lights where no animation frame
comes (render.mjs), so a capture's first pose follows up to five frames, not one.

### 7c2. The real devices' timings, and the beacons a build would send (Round 220)

The page's own load beacons on the VPS are the only timings from Mike's Mac and iPhone: `scripts/beacons.py` reduces the
nginx `/b` log (fetch it with the ssh line in its docstring) into per-load phases (download and parse, boot, the build, the
Enter gap) with medians per device and tier, and `--all` prints every Round 220 field (the step phases, the GPU bytes, the
pass timer's means). Round 220's baseline: Mac over the net ready 26.9 s (far tiers 15.5), iPhone app 12.9 s.

To see what a NEW build's beacons carry before it ships, `scripts/memory/beacons_headless.mjs <dir> <page> <query> <label>
<port> <phone|desk> [waitPerfSeconds]` serves the page AS philly3d.com (a Chrome host rule maps the name to this machine
and a plain http server on port+600 serves the directory), so `ON_SITE` holds and the page sends its real beacons, which it
records from the network log (the /b answers are 501s the page ignores); it also reads the `PERF` probes at Ready and
compares the page's GPU-byte accounting with gpuhook's. Its JSON lands beside it as `measure-<label>.json`.

Round 277's fields (`beacons.py --all` decodes them): `tf` on the run beacons, draw calls and thousands of triangles by
family (the chunks, the pulled walls, the flats, the trees, the other instanced meshes, the pins' depth image, the rest,
then three's own count of the main pass; every family is a mean over all the sampled frames, so the pins' is what their
image costs a frame on average, a frame that drew none counting nothing, and one capture's own size is `pt`'s), `tt` and
`cv` on settled (the five largest textures by name, the canvases textures still hold), and the pins' own fenceSync, poll
and read ms after the landings in `pl`. `pl`'s numbers are sums since the load (the pins count from the first frame,
before Enter), so one beacon read alone is the whole load so far: `--all` prints `pl in its own window` under each run
beacon (its sums less those of the run beacon before it in the same load, with the window's seconds and `ms_a_fence`,
`ms_a_landing` and `ms_a_read`), which is where to read what a fence cost from the first frame to a minute after
Enter, in the two minutes after that and in the seven after those. On a dev page
`__dbg.PERF.tf(true).now` walks the render lists as the last `frameOnce()` left them (`same` says the walk agrees with
`renderer.info` for that pass: check it at a few poses after any change to how something is drawn), `__dbg.PERF.tf()`
reads the sampled means, and `__dbg.PERF.textures()` lists every texture name with its count and megabytes. A frame a
tool draws through `frameOnce()` is never sampled (the page samples one of its OWN drawn frames in 31, after Enter): to
fill `tf` under `render.mjs`, which holds rAF, call the page's held frame callback
(`window.__held[window.__held.length - 1](performance.now())`) with 36 ms between calls, moving the camera so a phone's
pace stays active.

### 7c3. A cost trial, headless (Round 277)

The A-B-A cost trial (`ABTRIAL` in app.js: `?abtrial=<switch>[,<switch>]`, or a 1.5 s press on the word Graphics in the
Layers panel) counts only frames the page's own loop draws, never a `frameOnce()`. `render.mjs` holds
`requestAnimationFrame`, so a trial there needs the held callbacks handed their frames. An `--eval` file that does it:

```js
(async () => {
  const P = __dbg.PERF, sleep = (ms) => new Promise((r) => setTimeout(r, ms)), t0 = performance.now();
  P.abtrial('null,traffic', true);                     // armed without the waits (Enter plus 20 s, a still eye)
  while (P.abtrial().st && performance.now() - t0 < 300000) { for (const cb of window.__held.splice(0)) cb(performance.now()); await sleep(4); }
  return P.abtrial();                                  // .ab is the beacon field, .last the last trial's windows
})()
```

What that proves is the machinery (the windows alternate, the switch flips, the page's own counters stand still: compare
`__dbg.PERF.rn`, `__dbg.paceState()` and `__dbg.PERF.meas.jsN` before and after), not a cost: frames pumped from a timer
are as long as their JavaScript, so only `jp` and `jr` mean anything there, and headless Chrome with its own animation
frames draws the phone path inside one refresh, where every interval reads 16.7 ms and A equals B. The frame interval is
a phone's reading. `beacons.py --all` prints the field decoded (`ab`, and the `abtrial1` beacon a queue sends as it ends).

A trial that did not finish is `name.x<letter>.<seconds>` in `ab` (`P.abtrial().why` has the page's own word): `t` a
touch, key or wheel, `h` a hidden page, `m` the eye moved, `g` a frame of 4 s, `r` a resize, `f` the Graphics choice,
`e` the switch threw, `d` the probe's `(false)`, `w` a long press's queue that found no still eye in 90 s, `b` the tool's
own fault (`PERF.failed` has `abtrial`); the number is the seconds the queue had run. A stopped queue sends its
`abtrial<n>` beacon too. `wk` rides beside `ab` (`P.abtrial().wk`): how the screen wake lock answered, 0 none in this
browser, 1 no answer, 2 granted, 3 refused. It reads 2 through `render.mjs` (localhost is a secure origin) and 0 on a
page served over plain http under another name (`beacons_headless.mjs`), where Chrome has no `navigator.wakeLock`:
neither says what the app's web view answers, which is the reason the field exists.

### 7d. Parity sets: main against a new build, pixel for pixel (Round 192)

When the acceptance test is "the page looks the same" (a depth change, a renderer change), render every pose in four
arms from one session: A (main), B (the build), a second B and a second A (the noise), as lossless PNGs, and report the
share of pixels over 24 levels from A next to the second A's. What made the noise lie in Round 192's reviews:

- **Traffic.** `trafficReconcile` runs every 1,000 ms of REAL time, not per frame, so a build whose frames are faster
  spawns its cars somewhere else even where main matches itself exactly. Click `btnTraffic` off in every pose's `js`
  (or expect cars in the diff).
- **People.** The walkers (Round 227) are on by default since Round 265 (`?people=0` builds none, tier 2 has none,
  and `?people=1` reads as on); they move by the real second, so `__dbg.people(false)` takes them out of a parity pose
  and `__dbg.peopleAt(t)` pins their second for a capture that must repeat (`__dbg.peopleAt(null)` lets it go).
- **Take the floor before believing a number.** Render main twice and compare main against main first (Round 228). On
  Nov 10 most poses came back at 0.000% but two did not: `r-walnut-topdown` differs by about 1% between two renders of
  the SAME page (one grove whose art lands late; the top block is at (256, 256)), and `x-30th-st` by about 6% some runs.
  Judge those by their masks. A number well above the floor in tree pixels far from your change means you renumbered
  the trees (left one out of `keepTree` before `n++`): hide it in its slot instead.
- **A broken `art` link looks like a regression.** A capture folder whose `art` symlink points at a removed worktree
  renders with no generated fronts or trees and one failed step ("Glazing the towers"). Check the summary's `failed`
  before comparing anything.
- **Ships.** Round 279 drew no live ships (`SHIP_FEED` empty, no ships row); since Round 280 they read our own relay's
  `ais.json` again, so click `btnShips` off in every pose (or block `ais.json`), and `__dbg.shipTest()` puts eight in a
  pose that needs them. A build before Round 279 takes ships over the aisstream WebSocket even with `ais.json` blocked:
  click `btnShips` off in its poses too.
- **Flights.** Live aircraft and their pins come and go between runs (every top difference block of Round 192's second
  general set was one): click `btnFlights` off unless the pose is about an aircraft, and then hold a test aircraft
  (`__dbg.flightTest()` before every frame).
- **Storms.** The synthetic bolts fall at random moments: `?bolts=0` (or `__dbg.bolts(false)`) stands them down, and main
  needs the same patch for the comparison.
- **Weather eases.** A preset eases in per frame (tau 1.8 s at dt 0.05), so the cloud deck's base keeps moving for a
  couple of seconds after `__dbg.wx(...)`. A pose that tests the cloud switch must hold the eye relative to the current
  drop each frame, not at a fixed height.
- **Live feeds between runs.** The air quality, the weather and the NWS alerts land when they land: a second main run that
  caught a different answer differs from the first over the whole sheet (Round 192's second fix: means of 20 to 33 levels
  at night on the phone path, main against main). Read B against A as well as the noise, and rerun the noise when it is
  that loud.
- **Night water.** Keep a night mirror in every depth parity set (`poses-nw`: the Delaware from 5 m under the Ben Franklin
  Bridge on an Eagles night and on a plain one, Boathouse Row from the water and from 30 m, the held helicopter's lights
  over the Delaware, and a 0.35 m graze at Boathouse Row). The first Round 192 set had none and missed the mirror's lamps.
- Pins and placards move between runs (the PATCO train by its timetable, a flight): crop the top blocks and look before
  calling a difference the change's.
- **River and tree poses.** A parity pose set with its noise run now includes river and tree poses, and their water and
  wind differ between two runs of the SAME build by up to about 1.3% of pixels (measured Nov 10 for Round 225:
  kelly-drive 1.26%, r-banks-low 0.87%). Read those poses against the noise run, never against zero.
- **Start the arms together, on one poses file (Round 277).** Two renders of main started in the same batch agreed
  far more closely than two started minutes apart: the waterfront poses read 0.000% over 24 levels in one batch against
  1.7 to 2.4% across batches (most likely the live feeds and everything that runs by the real second, which a batch
  shares). And a pose compares only with itself in the SAME poses file: the towers' meadow taken as one of 3 poses and
  as one of 13 differed by about 1% at a low eye among the trees, on one build. So start A, B and both noise arms in
  one batch (at most three captures at once, the rest in the next batch with its own noise arm), give every arm the
  same poses file, and isolate a difference with single-hatch runs on that same file, never against an earlier set.
- **A default-on look is read with its hatches first (Round 277).** Prove the new build equals main with every hatch
  of the round set (CLAUDE.md lists a round's parity flags), then take the default-on set apart one hatch at a time.
  `scripts/parity_cmp.py <A> <B>` prints each pose's share over 24 and over 8 levels. `--eval scripts/progs.js` proves
  "no shader text changed" in the same pass: it hashes `gl.getShaderSource` of every linked program's two shaders, and
  three's `cacheKey`, into one fingerprint a run. Its `src` must match main's, while `key` may differ where the order
  of first use moved (two ShaderMaterials swapped three's internal ids when the bus lamps' set was first drawn
  earlier; the texts were identical), and it reports a pending GL error and `PERF.failed` beside them.

### 7e. Save a Picture's own output (Round 277)

The button's picture is not the canvas: where no post pipeline composites the frame (every phone, a computer under
`?bloom=0`) it is 2 by 2 tiles of it, twice the canvas each way, with a stamp. `scripts/shot.mjs` saves that picture
for each pose three ways at one frame clock (`--touch --w 956 --h 440` with `dpr=1.6` in the query gives Mike's 3058 by
1408; `--click` presses the real button), `scripts/shot_seam.py <outdir>` measures it, and `__dbg.PERF.shot(o)` makes
one in the page and reports it: `{ w, h, n, ms, draws, grid, post, hatch, vp }`, with `{ url: true }` the PNG as a data
URL. `draws` must read 5 for a tiled picture (four tiles and the frame put back): anything more is a map or an image
drawn between tiles. `vp` is the largest viewport the context said it takes (`SHOT_VP`, asked once beside the renderer):
a picture wider or taller than it keeps the single frame, because GL would cut the tiles' viewport down with no error.

To prove tiles against one frame, take three pictures at ONE frame clock (a second call with the same `now` steps
nothing): `PERF.shot({ n: 1, now, url: true })` (the single frame), `PERF.shot({ now, url: true })` (the tiles), then
`__dbg.renderer.setPixelRatio(2 * r)`, `PERF.shot({ n: 1, now, url: true })` (one real frame of twice the size) and the
ratio back. Use a ratio that keeps the sizes whole (`dpr=1` or `1.25` at 956 by 440; 1.6 makes 1529 against 3059).
Round 277 read at most 0.03% of pixels over 24 levels apart at ratio 1 and 0.14% at 1.25, none of it a seam:

- **Pin the walkers first** (`__dbg.peopleAt(1000)`): they move by the real second, between two calls too.
- The screen-door fades (the house fronts' ring, the cars, the walkers) key their pattern on the buffer's pixel, so a
  tile's pattern differs from the frame's wherever one is fading: speckle in one patch, never a line.
- An odd buffer width (1195, 1529) sets the right-hand tiles' 2 by 2 quads one pixel off the frame's, and lit window
  edges there pick another mip: scattered pixels over the right half only.
- A seam shows as a step: compare the mean difference across the centre column and row pairs with the pairs beside
  them, in the tiles and in the real frame (the two ratios should agree to about 0.02).
- A size the GPU or a shader clamps in pixels keeps that clamp in the finer picture (the GPU's point size range, a far
  car's or aircraft's lamp at its two-pixel floor, the wet air's halo at 128, a snowflake at 13), so a few sprites come
  out a little smaller against the city: the night's lit area read 1.01 to 1.22 of four times the single frame's.
- A resize that lands in the picture's own frame: give `window.innerWidth` or `innerHeight` a getter in a pose's
  `before` (`fitView` is `frame()`'s first line and refits inside the picture's frame) and put the property back in its
  `post`. The picture must be tiles of the NEW buffer, with one pins' image drawn by it (`delta.pinImgs` 1) and the
  gate's image the picture frame's own (`gate.frame` equal to `gate.now`).
- A pinned `now` must never be earlier than the last frame's clock. After frames drawn on the real clock
  (`__dbg.frameOnce()`), ask for the next picture with `{ now: null }` (shot.mjs: an extra's `opts`), which takes the
  real clock: `frame()` does not floor its dt at 0, and a frame handed an earlier clock steps every fade backwards (a
  picture with no pins at all, which looks like a pin bug and is the tool's).

### 8. Syntax-check after every app.js edit

```bash
node --check 3d-model/app.js
```

Node is installed (`/opt/homebrew/bin/node`) and parses the file in about 0.06 s.
`scripts/jscheck.js` is the JavaScriptCore fallback via
`osascript -l JavaScript`, which is what the test suite uses so it stays portable;
reach for it only if node is missing.

## What a verified change looks like

Report what you actually observed, not that you looked. A capture at a named pose,
a probe's numbers, or an assertion on returned markup. "Verified in the pane" with
nothing behind it is the failure mode this whole loop exists to prevent, and the
devlog's value depends on the difference.

Frame timing measured in the pane is not trustworthy (see the gotchas file). When
the question is cost, count geometry instead: `renderer.info` with
`autoReset = false`, or `__dbg.perf()` in a **visible** pane.
