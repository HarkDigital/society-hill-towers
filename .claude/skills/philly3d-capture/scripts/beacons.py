"""Reduce philly3d.com's /b beacon log into per-load phases (Round 218, 220).

usage: ssh lionspool-vps "zcat -f /var/log/nginx/access.log /var/log/nginx/access.log.1 /var/log/nginx/access.log.[2-9].gz | grep '/b?'" > beacons.txt
       python3 beacons.py beacons.txt [--all] [--coldms=<n>]

A load is a run of lines from one ip and user agent whose t (performance.now() at the send) climbs. Each step beacon's ms is
that step's own duration; a computer beacons eight steps (BEACON_STEPS), a phone every one. Phases per load: t0 (navigation
start to app.js's first line) = ready.t - ready.ms; boot = the first step's start - t0; build = the step ms summed; gaps =
everything else before ready; enter_gap = ready to the Enter tap. Where a load ran the link probe (Round 229, pp) the probe's
own ms, which sit between the last step and Ready, are taken out of gaps and ready and printed apart (probe=), so a probed
cold load reads as an unprobed one of the same device would and the medians are not moved by the instrument. Since Round 220 the beacons also carry the navigation
timing (tx, enc, dec, net, di, fcp), a boot checkpoint, every step's ms on ready (sp), the GPU bytes (gb, gbp, gbw) and each
phased step's parts (fd fl fg ff fr fa, wd wl wf, sm sp sf sc, ld lb lt lf, ts tl tf, cw cl cf): --all prints them.

Round 229 (measurement round two) added, and --all prints each decoded (FIELDS names every number; a list's numbers are
joined by dots and its entries by underscores, which a query never escapes):
  every beacon: ws fs rs (the navigation's workerStart, fetchStart and responseStart, ms), gbs (GPU MB: buffers, textures,
    renderbuffers, and the part of the textures a framebuffer has attached).
  ready: cold (1, 0, or '' with under ten programs timed), lk (the programs timed and their ms apart, with the median
    program's), l5 (a cold load's five slowest programs, tag.ms), tu (texture calls), fll (flush renders by step), gw (each
    step's own yield wait, in sp's order), gi (the yields inside a step), gy (every yield), gf (the fences behind the
    flushes), hd hn (ms hidden before Ready and how often), bl (the ms of this load's bail beacon), cap (compressed formats
    and limits), db (the drawing buffer), gbf (geometry MB by family), on (scene objects and a matrix pass, us), an (art
    loads that ended in null), wn (measurement wraps that threw).
  enter: cold, f1p (the programs the first frame added) and, on a cold load alone, f1k f1t f15 (its timers, texture calls
    and slowest: a warm load's timers come off at Ready), lit (ms from Ready to the lit button), eb (1 when the fallback
    timer drew the first frame).
  bail: cold. A bail is the first hide before Ready, not an abandonment: each is printed with whether Ready came later.
  ctxlost: d=1 is a computer's (Round 229 beacons it; before, only a phone's was sent), ar and ae after Ready and Enter.
  perf, settled, late: stl (stalls of 250 ms or more after Enter), prg, db, gbf, pl (pin landings), pt (the pins'
    captures), eh (eye-height bands), js (the JavaScript before the draw in five parts), fgl (frame gap after a landing
    frame against the rest), trm (the traffic reconcile's worst ms), an.
  Round 277, the cost trials (ABTRIAL in app.js: ?abtrial=<switch>, or a 1.5 s press on the Graphics strip's label):
    ab, on the perf, settled and late beacons once a trial has run and on one more sent as a queue ends (st abtrial1,
    abtrial2, ...: the same run fields at that moment). Trials are joined by underscores; a trial is the switch's name
    and eight numbers in tenths of a ms: the frame interval's mean in the A windows (today's state) and in the B windows
    (the switch's other state), the null pair's second window less its first (nothing flipped: the noise), the spread
    (the standard deviation of each B window less the mean of the A windows either side of it), then the JavaScript
    before the draw in A and in B and the draw call's own CPU in A and in B. decode gives them in ms and adds
    a_minus_b_ms, what today's state costs over the other one; read it against null_ms and spread_ms (a difference
    inside them is no difference), and flat where every window read alike to a tenth: the display paced both arms (a
    browser that holds each frame for the next refresh, headless Chrome on a fast machine), so a cost under one refresh
    would not show there and only the JavaScript's parts say anything. name.v is a switch that had nothing to switch
    where the trial stood (walkers from the air, the buildings' shade at night). A trial that did not finish is
    name.x<letter>.<seconds>, decoded as state 'stopped' with why and after_s. The letter is what stopped it (AB_WHY,
    the page's own words): t touch (a touch, a key or the wheel), h hidden (the page was hidden: the phone locked, the
    app left), m moved (the eye moved), g gap (a frame of 4 s or more), r resize, f gfx (the Graphics choice changed),
    e threw (the switch's own code threw), d dbg (the probe stopped it), w waited (a long press's queue found no still
    eye in 90 s and drew nothing: the trial named is the one that was next), b failed (the tool's own fault: the page
    drew on). after_s is the whole seconds the queue had run when it stopped (for w, had stood armed): a long press's
    queue starts 3 quiet seconds after the press (and 20 s after Enter at the soonest), so a hide about 27 or 57 s in
    is an Auto-Lock of 30 s or a minute. A bare x is a reason the page gave no letter (none today). A queue that was
    stopped sends its abtrial beacon too, measured or not.
    wk, beside ab wherever it rides: how the screen wake lock answered the last queue's ask, 0 no wake lock in that
    browser, 1 asked and not answered while the queue ran, 2 granted, 3 refused. Read a hidden stop against it: refused
    or none and the phone's own Auto-Lock ended the queue; granted and a hide all the same is a lock that does not hold
    the screen there, or a hand on the side button.
  part two, the cold run on demand and the link probe:
    every beacon of a load salted by ?cold=<n>: cs (the n). Such a load is a dev's cold run, never a visitor's: it is
      printed 'salted' and reduced apart, so the cold medians are the public's own.
    ready, on a cold load that ran the probe (once a device and build; once a week in the app, which cannot tell its build):
      pp, whole numbers joined by dots: the state (1 whole,
      2 stopped early for time, 5 a GL error on the way; and alone, 3 nothing to probe with, 4 a copy did not link, 6 it
      threw), whether KHR_parallel_shader_compile is offered, the first single program's ms (issue to linked) and its first
      draw's, the three's issue, the one synchronous call behind them and the wait, their first draws, the last single's ms
      and draw, the five second draws (what the wait alone costs), the build's own ms for the program copied, its fragment
      source in thousands of characters, and the whole probe's ms (already inside Ready); ppk, the copied program's tag.
      decode adds batched_over_serial, the three's issue + call + wait over three times the singles' mean, where_it_waits
      (issue: the link call itself blocks; call: the command stream stalls behind a link; wait: neither, the status query
      waits) and first_draw_share, the first draw's part of a program linked alone and drawn. Every probe is listed again
      after the medians, and then THE MEDIAN OF batched_over_serial BY ENGINE, with its count (of whole probes only; since
      Round 244 the line also counts the probes it left out, by state, with the stopped ones' first single and draw): Stage 3 (linking ahead) is
      built for an engine only where that median, over many loads, is under 0.5. ONE pp DECIDES NOTHING (the review): a
      three-program batch cannot read under 0.33, an engine that links about 2.8 programs at once (Chrome on this Mac) has
      little room under the line, and seven cold loads here read 0.39 to 0.73 with a median of 0.51 while the scratch
      page's eight programs read 0.35 to 0.38 on the same builds. So no load is given a verdict.
  pc, the last session's crumb, reads q.. for the 20 s after Ready: q seconds since Ready, e since Enter, f frames, m the
    last frame gap and w the worst (ms), gb b x r the GPU MB (all, buffers, textures, renderbuffers), p programs, l lit.
The medians are printed for cold and warm loads apart. The page calls a load cold when its median program (lk's seventh
number) is over 60 ms (40 in the round's first cut, which a warm but busy Mac crossed: 37.6 to 45 ms in Chrome, 71 to 74 in
a WKWebView); --coldms=<n> cuts the line again from that median, whatever flag the page sent, so an old log or a doubtful
one can be reduced at another line. gf's last two numbers (the review): the ms the fence calls themselves took, and the
state, 0 laid throughout, 1 stopped at a slow call, 2 never laid (a touch device, or an engine that is not Chromium: WebKit's
fenceSync waits for the GPU process, 0.3 to 2.7 s a load when measured), 3 no fenceSync. Where the state is 2 read the waits
after a flush in gy instead.

Round 277 (Step 0 of the Dec 2 plan: read before spending) added, and --all prints each decoded:
  ready: cap's letters f (EXT_color_buffer_float: a float target can be drawn into), h (EXT_color_buffer_half_float) and l
    (OES_texture_float_linear), and a fourth number, the most anisotropy the context grants (0 with none).
  perf, settled, late: tf, draw calls and thousands of triangles by family, the mean of one drawn frame in 31 since Enter
    (the main pass's render lists walked as three left them, counted the way three draws them; no GL call): the building
    chunks, the pulled walls, the flats and their tiles, the trees, the other instanced meshes, the pins' depth image,
    the rest; then 'three', three's own calls and triangles for the main pass of the same frames (the families less the
    pins add up to it, to the rounding of six means), then frames (the frames sampled), threw (walks that threw) and
    walk_us (a walk's mean microseconds). The pins' numbers are a mean over EVERY sampled frame like the others, a frame
    that drew no image counting nothing: what the image costs a frame on average, never the size of one capture (that
    is pt's tris_k and calls, about three times as much where one frame in three draws one). It misses the shadow maps'
    passes, the mirror, the lamp, car and canopy maps, the city's probe and the post chain. (A step beacon's tf is
    another thing: the traffic step's fleet ms.)
    pl gains fences (the fences the pins' reads laid), fence_ms (the ms of those fenceSync calls with their flush),
    poll_ms (the ms of the status polls while a read was in flight) and read_ms (the ms of the reads into the pack
    buffer each fence follows): fence_ms over fences is what one fenceSync costs on that engine (WebKit's waits for the
    GPU process; the pins lay one every few frames on every device, a phone too), and read_ms says whether the wait
    fell in the read before it. All six of pl's numbers are SUMS SINCE THE LOAD, as the landings always were: the pins
    count from the first frame, the orbit before Enter included, so a beacon read alone is the whole load so far (late's
    is ten minutes of fences, not its own seven) and a beacon that never arrives loses nothing. So --all prints, under
    each run beacon, 'pl in its own window' (window()): its numbers less those of the run beacon before it in the same
    load (perf's window is the load so far, settled's the two minutes since perf, late's the seven since settled), with
    the seconds the window ran and what a call cost in it: ms_a_landing, ms_a_fence and ms_a_read (the read into the
    pack buffer, the fence, the status polls and the landing together, over the fences: everything one read behind a
    fence costs the main thread). Each sum is rounded to a whole ms as it is sent, so a window is good to a ms; where a
    run beacon is missing the window runs from the one before it and says so by its seconds; and where a sum FELL (two
    loads' lines run together, which this reader's grouping by address and agent cannot always tell apart) nothing is
    subtracted and the line says that instead.
  settled alone: tt, the five largest textures by the page's own accounting as (name, megabytes): the name is the
    texture's own where it has one, else the uniform a scene material reads it through or the userData key its mesh
    keeps it under (wallTex: a pulled wall mesh's records), one of three's own slots (map, alphaMap, envMap) after the
    mesh's name or, where the mesh has none, its program's tag (__dbg.PERF.programs() lists the tags); 'rt' for one no
    scene material reads that a framebuffer has attached, 'tex' for one neither names; its level 0's size after a
    dash. cv: the canvases textures still hold as their images (pixels and all), their megabytes at four bytes a pixel
    and the ms of the scene walk that found tt and cv. cv is a floor: a canvas held only by a closure is not seen.
    __dbg.PERF.textures() on a dev page lists every name with its count and megabytes.

Round 278 (the street pace, Batch 1 item 13 of the same plan) added, and --all prints it decoded:
  perf, settled, late: sl, the seconds the eye spent under 30 m over the ground since Enter, then its mean ground speed
    there in tenths of a m/s (decode adds speed_ms, the same in m/s). It is sent with ?streetpace=0 too, so a load with the
    hatch reads beside one without. Its seconds are a sum since the load and its speed the mean over them, so it is in
    SUMS and window() takes a beacon's own window: the seconds less the beacon before's and the mean speed of the ground
    covered in them (each beacon's seconds times its speed, the two subtracted, over the window's seconds; whole seconds
    and tenths as sent, so a window of a few seconds reads its speed roughly).
"""
import collections
import re
import statistics
import sys
import urllib.parse

# Round 229: the numbers of each dotted field, in order
FIELDS = {
    'lk': ('programs', 'compile_ms', 'link_ms', 'query_ms', 'intro_ms', 'drain_ms', 'median_ms'),
    'f1k': ('programs', 'compile_ms', 'link_ms', 'query_ms', 'intro_ms', 'drain_ms'),
    'tu': ('calls', 'ms'), 'f1t': ('calls', 'ms'),
    'gy': ('yields', 'ms', 'longest_ms', 'after_flush', 'after_flush_ms'),
    'gf': ('fences', 'late', 'lo_ms', 'hi_ms', 'longest_lo_ms', 'step', 'pending', 'call_ms', 'state'),
    'gbs': ('buffers_mb', 'textures_mb', 'renderbuffers_mb', 'attached_mb'),
    'gbf': ('chunks_mb', 'roads_mb', 'flats_mb', 'instanced_mb', 'rest_mb', 'unsized'),
    'on': ('objects', 'matrix_us'),
    'stl': ('stalls', 'ms', 'with_programs', 'with_programs_ms', 'longest_ms'),
    'pl': ('landings', 'ms', 'fences', 'fence_ms', 'poll_ms', 'read_ms'),   # Round 277: the pins' own fenceSync calls, status polls and reads into the pack buffer
    'pt': ('captures', 'tris_k', 'calls', 'cpu_tenths_ms', 'near'),
    'eh': ('under_12m', 'to_150m', 'to_755m', 'above'),
    'js': ('land_tenths', 'sim_tenths', 'live_tenths', 'steps_tenths', 'pins_tenths', 'frames'),
    'fgl': ('after_landing_tenths', 'landing_frames', 'other_tenths', 'other_frames'),
    'as': ('loaded', 'failed', 'mb'),   # Round 257: the ASTC twins
    'sl': ('seconds', 'speed_tenths'),   # Round 278: the street pace, the time under 30 m over the ground and the mean ground speed there
    'pp': ('state', 'khr_offered', 'serial_ms', 'serial_draw_ms', 'batch_issue_ms', 'batch_call_ms', 'batch_wait_ms', 'batch_draw_ms', 'serial2_ms', 'serial2_draw_ms', 'redraw_ms', 'build_ms',
           'frag_kchars', 'probe_ms'),
}
# the list fields: an entry's numbers
LISTS = {'fll': ('step', 'flushes', 'ms', 'programs'), 'gi': ('step', 'yields', 'ms')}
AB = ('switch', 'a_ms', 'b_ms', 'null_ms', 'spread_ms', 'jp_a_ms', 'jp_b_ms', 'jr_a_ms', 'jr_b_ms')   # Round 277: a cost trial of the ab field (tenths of a ms on the wire)
AB_WHY = {'t': 'touch', 'h': 'hidden', 'm': 'moved', 'g': 'gap', 'r': 'resize', 'f': 'gfx', 'e': 'threw', 'd': 'dbg', 'w': 'waited', 'b': 'failed'}   # Round 277: what stopped a trial, the letter after its x (app.js's AB_WHY, turned round)
AB_WAKE = {0: 'no-wake-lock-here', 1: 'asked-no-answer', 2: 'granted', 3: 'refused'}   # Round 277: wk, how the screen wake lock answered the last queue
FENCE_STATE = {0: 'laid', 1: 'stopped-at-a-slow-call', 2: 'never-laid-here', 3: 'no-fenceSync'}
PROBE_STATE = {1: 'whole', 2: 'stopped-early', 3: 'nothing-to-probe-with', 4: 'a-copy-did-not-link', 5: 'gl-error', 6: 'threw'}
CAPS = {'a': 'ASTC', 'b': 'BPTC', 's': 'S3TC', 'r': 'RGTC', 'e': 'ETC2', '1': 'ETC1', 'p': 'PVRTC', 'k': 'parallel-compile', 't': 'gpu-timer',
        'f': 'float-target', 'h': 'half-float-target', 'l': 'float-linear'}   # Round 277
# Round 277: tf's families in order (each calls.thousands of triangles), three's own count after them, then the tail
TF_FAMS = ('chunks', 'walls', 'flats', 'trees', 'instanced', 'pins', 'rest', 'three')
TF_TAIL = ('frames', 'threw', 'walk_us')
READY2 = ('cold', 'cs', 'lk', 'l5', 'pp', 'ppk', 'tu', 'fll', 'gw', 'gi', 'gy', 'gf', 'hd', 'hn', 'bl', 'cap', 'db', 'gbs', 'gbf', 'on', 'an', 'wn', 'ws', 'fs', 'rs', 'ix')
ENTER2 = ('cold', 'f1', 'f1p', 'f1k', 'f1t', 'f15', 'lit', 'eb', 'tap')
RUN2 = ('stl', 'prg', 'db', 'gbs', 'gbf', 'pl', 'pt', 'eh', 'js', 'fgl', 'trm', 'an', 'tf', 'tt', 'cv', 'ax', 'wp', 'as')   # Round 277: tf, tt, cv (tests/test_astc.py keeps 'as' last)
RUN2 += ('ab', 'wk')   # Round 277: the cost trials (ABTRIAL), and the wake lock's answer beside them
RUN2 += ('sl',)   # Round 278: the street pace's seconds under 30 m and the mean ground speed there
READY2 += ('vc',)   # Round 279 (F4): the website's visit bucket, on its own line (tests/test_probe4.py reads READY2's first line)
VISITS = {'1': 'first', '2': 'second', '3': '3-5', '6': '6-20', '21': '21+'}   # Round 279: vc's buckets, each its lowest count (app.js's visitBucket)


def num(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return v


def decode(key, value):
    """A Round 229 field as something a person can read: a dotted field as a dict of its named numbers, a list field as
    its entries, the slowest programs as (tag, ms) pairs; anything else as it came."""
    if value is None or value == '':
        return value
    if key in FIELDS:
        d = dict(zip(FIELDS[key], [num(x) for x in value.split('.')]))
        if key == 'gf' and 'state' in d:
            d['state'] = FENCE_STATE.get(d['state'], d['state'])
        if key == 'pp':
            return probe(d)
        if key == 'sl' and isinstance(d.get('speed_tenths'), int):   # Round 278: the speed in m/s beside the tenths sent
            d['speed_ms'] = d['speed_tenths'] / 10
        return d
    if key in LISTS:
        return [dict(zip(LISTS[key], [num(x) for x in e.split('.')])) for e in value.split('_') if e]
    if key == 'ab':   # Round 277: the cost trials, a dict a trial
        out = []
        for e in value.split('_'):
            p = e.split('.')
            if len(p) == 2 and p[1] == 'v':
                out.append({'switch': p[0], 'state': 'nothing-to-switch'})
                continue
            if len(p) > 1 and p[1][:1] == 'x':   # a stopped trial: x and its reason's letter, then the seconds the queue had run (a bare x: a reason the page gave no letter)
                d = {'switch': p[0], 'state': 'stopped'}
                if p[1][1:]:
                    d['why'] = AB_WHY.get(p[1][1:], p[1][1:])
                if len(p) > 2:
                    d['after_s'] = num(p[2])
                out.append(d)
                continue
            d = {'switch': p[0]}
            for k, v in zip(AB[1:], p[1:]):
                d[k] = num(v) / 10 if isinstance(num(v), int) else v
            if isinstance(d.get('a_ms'), float) and isinstance(d.get('b_ms'), float):
                d['a_minus_b_ms'] = round(d['a_ms'] - d['b_ms'], 1)
                if d['a_ms'] == d['b_ms'] and d.get('null_ms') == 0 and d.get('spread_ms') == 0:
                    d['flat'] = True   # every window alike to a tenth: the display paced both arms, and a cost under one refresh would not show
            out.append(d)
        return out
    if key == 'vc':   # Round 279: the visits this browser has made to the website, as a bucket (never the count)
        return VISITS.get(value, value)
    if key == 'wk':   # Round 277: the wake lock's answer
        return AB_WAKE.get(num(value), value)
    if key in ('l5', 'f15'):
        return [(e.rsplit('.', 1)[0], num(e.rsplit('.', 1)[1])) for e in value.split('_') if '.' in e]
    if key == 'gw':
        w = [num(x) for x in value.split('.')]
        top = sorted(((ms, i) for i, ms in enumerate(w) if isinstance(ms, int)), reverse=True)[:5]
        return {'steps': len(w), 'ms': sum(x for x in w if isinstance(x, int)), 'longest': [(i, ms) for ms, i in top if ms > 0]}
    if key == 'cap':
        p = value.split('.')
        d = {'formats': [CAPS.get(c, c) for c in p[0] if c != '0'], 'max_texture': num(p[1]) if len(p) > 1 else '', 'max_samples': num(p[2]) if len(p) > 2 else ''}
        if len(p) > 3:   # Round 277: the most anisotropy (a line from before it has three numbers and still reads)
            d['max_anisotropy'] = num(p[3])
        return d
    if key == 'tf':   # Round 277: a family as (calls, thousands of triangles), the mean of the sampled frames
        e = [x.split('.') for x in value.split('_') if x]
        d = {n: (num(x[0]), num(x[1]) if len(x) > 1 else '') for n, x in zip(TF_FAMS, e)}
        if len(e) > len(TF_FAMS):
            d.update(zip(TF_TAIL, [num(x) for x in e[len(TF_FAMS)]]))
        return d
    if key == 'tt':   # Round 277: the largest textures as (name, megabytes): the last number is tenths of a megabyte
        return [(e.rsplit('.', 1)[0], num(e.rsplit('.', 1)[1]) / 10 if e.rsplit('.', 1)[1].isdigit() else e.rsplit('.', 1)[1]) for e in value.split('_') if '.' in e]
    if key == 'cv':   # Round 277: the canvases textures still hold, their megabytes (sent in tenths), the walk's ms
        p = [num(x) for x in value.split('.')]
        return {'canvases': p[0], 'mb': p[1] / 10 if len(p) > 1 and isinstance(p[1], int) else '', 'walk_ms': p[2] if len(p) > 2 else ''}
    return value


def probe(d):
    """The link probe's numbers with what they answer (part two): batched over serial, where the wait lands and the first
    draw's share. A probe that did not run whole keeps its state's name and whatever numbers came."""
    d = dict(d)
    d['state'] = PROBE_STATE.get(d.get('state'), d.get('state'))
    ints = lambda *ks: all(isinstance(d.get(k), int) for k in ks)
    if ints('serial_ms', 'batch_issue_ms', 'batch_call_ms', 'batch_wait_ms'):
        singles = [d[k] for k in ('serial_ms', 'serial2_ms') if isinstance(d.get(k), int) and d[k] > 0]
        batch = d['batch_issue_ms'] + d['batch_call_ms'] + d['batch_wait_ms']
        if singles and batch > 0:
            one = sum(singles) / len(singles)
            d['batched_over_serial'] = round(batch / (3 * one), 2)   # no verdict a load: see ENGINE MEDIANS in main()
            d['where_it_waits'] = max(('issue', d['batch_issue_ms']), ('call', d['batch_call_ms']), ('wait', d['batch_wait_ms']), key=lambda e: e[1])[0]
            if ints('serial_draw_ms'):
                draws = [d[k] for k, s in (('serial_draw_ms', 'serial_ms'), ('serial2_draw_ms', 'serial2_ms')) if isinstance(d.get(k), int) and isinstance(d.get(s), int) and d[s] > 0]
                d['first_draw_share'] = round(sum(draws) / (sum(draws) + sum(singles)), 2) if draws else ''
    return d


def decoded(q, keys):
    return {k: decode(k, q.get(k)) for k in keys if q.get(k) not in (None, '')}


# Round 277 (the review): the run fields whose numbers are sums since the load (FIELDS names them). The page keeps them
# that way on purpose (a beacon lost on the way loses nothing, and pl's first two numbers always were), so a beacon's own
# window, which is what the plan asked for, is taken here: see window(). Round 278: sl's seconds are a sum since the load
# and its speed the mean over them
SUMS = ('pl', 'sl')


def window(key, value, before=None):
    """A field of sums since the load (pl) as one beacon's own window: its numbers less those of the run beacon before it
    in the same load (`before`, that beacon's value of the field), or the numbers as they came where it is the load's
    first (`before` empty: the window is the load so far). The page rounds each sum to a whole number as it sends it, so
    a difference is good to a unit. None where there is nothing to read, or where a sum FELL, which one load's never
    does: the line before is then another load's and nothing may be subtracted. A number the beacon before did not carry
    is left out. pl's window gains what a call cost in it: ms_a_landing, ms_a_fence (the fenceSync with its flush) and
    ms_a_read (the read into the pack buffer, the fence, the status polls and the landing, over the fences). Round 278:
    sl's window is its seconds less the beacon before's and the mean speed of the ground covered in them (seconds times
    speed, the two subtracted, over the window's seconds), in tenths of a m/s and in m/s; only its seconds falling marks
    another load, a ground that rounds under 0 reads 0, and a window of no seconds has no speed."""
    ints = lambda v: [num(x) for x in v.split('.')] if v else []
    now, was = ints(value), ints(before)
    if not now or not all(isinstance(x, int) for x in now + was):
        return None
    if key == 'sl':
        if len(now) < 2 or (was and len(was) < 2):
            return None
        s0, v0 = (was[0], was[1]) if was else (0, 0)
        ds, dm = now[0] - s0, now[0] * now[1] - s0 * v0   # dm: the ground covered in the window, in tenths of a metre
        if ds < 0:   # seconds that fell: another load's line
            return None
        # the review: whole seconds and tenths as sent can make dm a little under 0 within one load (125.38, then 125.37 a
        # few tenths of a second on), so a fallen dm is no load's boundary, only no ground; no seconds, no speed
        v = round(max(0, dm) / ds) if ds else 0
        return {'seconds': ds, 'speed_tenths': v, 'speed_ms': v / 10}
    d = now if not was else [a - b for a, b in zip(now, was)]
    if any(x < 0 for x in d):
        return None
    w = dict(zip(FIELDS[key], d))
    if key == 'pl':
        per = lambda ms, n: round(ms / n, 2) if n else ''
        w['ms_a_landing'] = per(w.get('ms', 0), w.get('landings', 0))
        if 'fence_ms' in w:
            w['ms_a_fence'] = per(w['fence_ms'], w['fences'])
            w['ms_a_read'] = per(w['ms'] + w['fence_ms'] + w.get('poll_ms', 0) + w.get('read_ms', 0), w['fences'])
    return w


LINE = re.compile(r'^(\S+).*\[([^\]]+)\] "(?:GET|POST) /b\?(\S+)')


def loads_of(path):
    loads = []
    with open(path) as fh:
        for line in fh:
            m = LINE.search(line)
            if not m:
                continue
            q = dict(urllib.parse.parse_qsl(m.group(3)))
            ua = line.split('"')[-2]
            t = int(q.get('t', '0') or 0)
            last = loads[-1] if loads else None
            if last and last['ip'] == m.group(1) and last['ua'] == ua and t >= last['last'] and t - last['last'] < 3600000:
                last['ev'].append((q.get('st'), t, q)); last['last'] = t
            else:
                loads.append({'ip': m.group(1), 'ua': ua, 'start': m.group(2)[:20], 'ev': [(q.get('st'), t, q)], 'last': t})
    return loads


def device(load):
    q0 = load['ev'][0][2]
    kind = 'phone' if q0.get('tch') == '1' else 'desk'
    ua = load['ua']
    name = 'iPhone' if 'iPhone' in ua else 'iPad' if 'iPad' in ua else 'Android' if 'Android' in ua else 'Mac' if 'Macintosh' in ua else 'Win' if 'Windows' in ua else 'other'
    return kind, name + (' app' if 'Philly3DApp' in ua else '')


def engine(load):
    """The engine and platform a probe's ratio belongs to, from the user agent: every browser on an iPhone or iPad is
    WebKit (and so is the app), an iPad that says Macintosh is told by its touch flag, Chrome, Edge and headless Chrome are
    Chromium (ANGLE on Direct3D on Windows, on Metal on a Mac), Firefox is Gecko."""
    ua = load['ua']
    ios = 'iPhone' in ua or 'iPad' in ua
    plat = 'iOS' if ios else 'Android' if 'Android' in ua else 'Mac' if 'Macintosh' in ua else 'Win' if 'Windows' in ua else 'Linux' if 'Linux' in ua else 'other'
    eng = 'WebKit' if ios else 'Gecko' if 'Firefox/' in ua else 'Chromium' if ('Chrome/' in ua or 'Chromium/' in ua or 'Edg/' in ua) else 'WebKit' if 'AppleWebKit' in ua else 'other'
    if eng == 'WebKit' and plat == 'Mac' and load['ev'][0][2].get('tch') == '1':
        plat = 'iOS'
    return eng + ' ' + plat


def probe_ms(q):
    """The link probe's own ms on a ready beacon (pp's last number), 0 where no probe ran or it ended with no numbers."""
    p = (q.get('pp') or '').split('.')
    return int(p[13]) if len(p) >= 14 and p[13].isdigit() else 0


def cold_of(q, line=None):
    """'cold', 'warm' or '' for a ready beacon: the page's own flag, or with --coldms the median program (lk's seventh
    number) against that line. '' when the page timed under ten programs, or sent no round-two fields."""
    if line is None:
        return {'1': 'cold', '0': 'warm'}.get(q.get('cold', ''), '')
    lk = (q.get('lk') or '').split('.')
    if q.get('cold', '') == '' or len(lk) < 7 or not lk[6].isdigit():
        return ''
    return 'cold' if int(lk[6]) > line else 'warm'


def main():
    path = sys.argv[1]
    show_all = '--all' in sys.argv
    coldms = next((float(a.split('=', 1)[1]) for a in sys.argv[2:] if a.startswith('--coldms=')), None)
    agg = collections.defaultdict(list)
    probes = []
    visits = collections.Counter()   # Round 279: the website's ready beacons by device kind and visit bucket (vc)
    for L in loads_of(path):
        ev = L['ev']; q0 = ev[0][2]
        ready = [e for e in ev if e[0] == 'ready']; steps = [e for e in ev if e[0] and e[0].startswith('step:')]
        enter = [e for e in ev if e[0] == 'enter']; perf = [e for e in ev if e[0] in ('perf', 'settled', 'late') or (e[0] or '').startswith('abtrial')]   # Round 277: and a cost trial queue's own beacon
        kind, name = device(L)
        # Round 229: a bail is the first hide before Ready, paired here with whether Ready came later in the same load; a
        # lost context is printed whatever else the load sent (a computer's is d=1)
        for st, t, q in ev:
            if st == 'bail':
                print(f"{L['start']} {kind} {name} bail at t={t} step={q.get('step', '')!r} cold={q.get('cold', '')}: " + (f"ready came later, at t={ready[0][1]} (hidden {ready[0][2].get('hd', '?')} ms in {ready[0][2].get('hn', '?')})" if ready and ready[0][1] >= t else 'no ready followed'))
            elif st == 'ctxlost':
                print(f"{L['start']} {kind} {name} ctxlost at t={t} front={q.get('f', '')} computer={q.get('d', '0')} after_ready={q.get('ar', '')} after_enter={q.get('ae', '')} gb={q.get('gb', '')} gbs={q.get('gbs', '')}")
        if not ready or not steps:
            continue
        rt = ready[0][1]; rms = int(ready[0][2]['ms']); t0 = rt - rms
        if 'Philly3DApp' not in L['ua']:   # the app sends no vc
            visits[(kind, VISITS.get(ready[0][2].get('vc', ''), 'not sent'))] += 1
        first = steps[0]; boot = first[1] - int(first[2].get('ms', 0)) - t0
        bsum = sum(int(q.get('ms', 0)) for st, t, q in steps)
        eg = (int(enter[0][2]['ms']) - rt) if enter else None
        cold = cold_of(ready[0][2], coldms)   # Round 229: cold and warm loads apart (the page's flag, or --coldms against the median)
        if ready[0][2].get('cs'):   # part two: a load salted by ?cold=<n> is a dev's cold run on demand, reduced apart from the visitors'
            cold = ('salted ' + cold).strip()
        if ready[0][2].get('pp'):
            probes.append((L['start'], kind, name, cold, ready[0][2].get('ppk', ''), decode('pp', ready[0][2]['pp']), engine(L), bool(ready[0][2].get('cs'))))
        # part two (the review): the probe runs before Ready is stamped, so its ms are inside the beacon's ms and would sit in
        # gaps: a probed cold load read 1.3 to 2.3 s longer than an unprobed one of the same device. Taken out of both here
        pms = probe_ms(ready[0][2])
        net = rms - pms
        agg[(kind, name, q0.get('tier'), cold)].append((t0, boot, bsum, net - boot - bsum, net, eg))
        print(f"{L['start']} {kind} {name} tier={q0.get('tier')} cores={q0.get('cores')} tx={q0.get('tx', '')} net={q0.get('net', '')} fcp={q0.get('fcp', '')} gb={ready[0][2].get('gb', '')} {cold}: t0={t0} boot={boot} build={bsum} gaps={net - boot - bsum} ready={net} enter_gap={eg}" + (f" probe={pms}" if ready[0][2].get('pp') else ''))
        durs = sorted(((int(q.get('ms', 0)), st[5:]) for st, t, q in steps), reverse=True)
        print('    top steps: ' + ', '.join(f'{n[:28]} {d}' for d, n in durs[:8]))
        if show_all:
            for st, t, q in steps:
                extra = {k: v for k, v in q.items() if k in ('fd', 'fl', 'fn', 'fg', 'ff', 'fr', 'fa', 'rk', 'rkn', 'wd', 'wl', 'wf', 'sm', 'sp', 'sf', 'sc', 'wj', 'ld', 'lb', 'lt', 'lf', 'ts', 'tl', 'tf', 'cw', 'cl', 'cf', 'gb')}
                if extra:
                    print('    ', st[5:][:30], extra)
            print('    ready:', {k: ready[0][2].get(k) for k in ('sp', 'prg', 'fl', 'flms', 'flp', 'pu', 'pub', 'tsk', 'sfw', 'sfb', 'gb', 'gbp', 'gbw', 'gbm')})
            print('    ready, round two:', decoded(ready[0][2], READY2))
            if q0.get('pc'):
                print('    last session\'s crumb (pc):', q0.get('pc'), 'at step', q0.get('pv', ''))
            for st, t, q in enter:
                print('    enter, round two:', decoded(q, ENTER2))
            was = {}   # Round 277 (the review): for each field of sums, the run beacon before this one that carried it
            for st, t, q in perf:
                print('    ', st, {k: q.get(k) for k in ('p50', 'p95', 'calls', 'tris', 'dpr', 'fg', 'jp', 'jr', 'dc1', 'dcn', 'poc', 'pos', 'gt', 'gtn', 'pr', 'rf', 'cm', 'sdn', 'sfd', 'gb')})
                print('    ', st + ', round two:', decoded(q, RUN2))
                # the sums since the load as this beacon's own window (window()): perf's is the load so far (the pins count
                # from the first frame, before Enter), settled's the two minutes since perf, late's the seven since settled
                for k in SUMS:
                    own = window(k, q.get(k))   # the sums as they came: None where the beacon carries none that read
                    if own is None:
                        continue
                    b = was.get(k)
                    w = window(k, q[k], b[2]) if b else own
                    if w is None:   # readable alone and not against the beacon before: a sum fell
                        print('    ', f"{st}, {k}: a sum fell since {b[0]}, which one load's never does (two loads' lines run together): nothing subtracted")
                    else:
                        span = f"the {round((t - b[1]) / 1000)} s since {b[0]}" if b else 'the load so far' + (f", {round((t - rt) / 1000)} s from Ready" if t >= rt else '')
                        print('    ', f"{st}, {k} in its own window ({span}):", w)
                    was[k] = (st, t, q[k])
    print('\nMEDIANS by (device, tier, cold or warm): t0, boot, build, gaps, ready, enter_gap (gaps and ready less the link probe\'s own ms where one ran)')
    for k, v in agg.items():
        med = lambda i: statistics.median([x[i] for x in v if x[i] is not None]) if any(x[i] is not None for x in v) else None
        print(k, 'n=', len(v), [med(i) for i in range(6)])
    if visits:   # Round 279: how many loads are a device's first, second, third to fifth, sixth to twentieth or later visit
        print('\nVISITS by device kind (vc, the website\'s ready beacon\'s bucket; a load from before Round 279 or one whose storage refused the count reads not sent)')
        for k in sorted({k for k, b in visits}):
            row = {b: n for (kk, b), n in visits.items() if kk == k}
            print(' ', k, ', '.join(f'{b} {row[b]}' for b in ('first', 'second', '3-5', '6-20', '21+', 'not sent') if b in row))
    if probes:
        print('\nLINK PROBES (part two), a load a line. No load is a verdict: read the engine medians under them')
        by = collections.defaultdict(list)
        left = collections.defaultdict(list)   # the probes no median counts: no ratio (stopped early, states 3, 4, 6) or a GL error on the way (state 5)
        for start, kind, name, cold, tag, d, eng, salted in probes:
            if isinstance(d, dict) and 'batched_over_serial' in d and d.get('state') != 'whole':
                left[eng].append(d)
            elif isinstance(d, dict) and 'batched_over_serial' in d:
                by[eng].append((d, salted))
            else:
                left[eng].append(d if isinstance(d, dict) else {'state': d})
            if isinstance(d, dict) and 'batched_over_serial' in d:
                print(f"{start} {kind} {name} {cold} [{eng}]: {tag} batched/serial={d['batched_over_serial']} serial={d['serial_ms']},{d.get('serial2_ms', '')} "
                      f"batch={d['batch_issue_ms']}+{d['batch_call_ms']}+{d['batch_wait_ms']} waits_in={d['where_it_waits']} first_draw_share={d.get('first_draw_share', '')} khr={d.get('khr_offered', '')} probe_ms={d.get('probe_ms', '')} state={d['state']}")
            else:
                print(f"{start} {kind} {name} {cold} [{eng}]: {tag} state={d.get('state') if isinstance(d, dict) else d}" + (f" serial={d.get('serial_ms')} first_draw={d.get('serial_draw_ms')} probe_ms={d.get('probe_ms')}" if isinstance(d, dict) and isinstance(d.get('serial_ms'), int) else ''))
        # the review: the page's own field sits on the decision line where the scratch page is clearly under it (Chrome on
        # this Mac: seven cold loads 0.39 to 0.73, median 0.51; eight programs through tests/prelink_gpu.html 0.35 to
        # 0.38), so a load's own ratio is close to a coin flip there. What decides is an engine's median over many loads
        print('\nENGINE MEDIANS of batched/serial (one, three, one: a three-program batch cannot read under 0.33; Stage 3, linking ahead, is built for an engine only where the median of many loads is under 0.5)')
        # Round 244 (Round 229's Known, open): the line counts whole probes only, and says what it left out. Slow machines
        # are the ones that stop after their first single, so a median of the survivors alone flatters an engine: every
        # uncounted probe is named by its state, and the stopped ones' first single and its draw are given as medians
        for eng in sorted(set(by) | set(left)):
            v = by.get(eng, [])
            if v:
                r = [d['batched_over_serial'] for d, salted in v]
                fd = [d['first_draw_share'] for d, salted in v if isinstance(d.get('first_draw_share'), float)]
                where = collections.Counter(d['where_it_waits'] for d, salted in v)
                line = (f"{eng}: median {statistics.median(r):.2f} of n={len(r)} ({sum(1 for d, salted in v if salted)} salted), {min(r):.2f} to {max(r):.2f}, first draw share {f'{statistics.median(fd):.2f}' if fd else 'unknown'}, "
                        f"waits in {', '.join(f'{k} {n}' for k, n in where.most_common())}")
            else:
                line = f"{eng}: no whole probe"
            lo = left.get(eng, [])
            if lo:
                states = collections.Counter(str(d.get('state')) for d in lo)
                one = [d['serial_ms'] for d in lo if isinstance(d.get('serial_ms'), int) and d['serial_ms'] > 0]
                drw = [d['serial_draw_ms'] for d in lo if isinstance(d.get('serial_draw_ms'), int) and isinstance(d.get('serial_ms'), int) and d['serial_ms'] > 0]
                line += (f"; not counted {len(lo)}: {', '.join(f'{k} {n}' for k, n in sorted(states.items()))}"
                         + (f", their first single median {statistics.median(one):.0f} ms and its first draw {statistics.median(drw):.0f} ms" if one and drw else ''))
            print(line)


if __name__ == '__main__':
    main()
