#!/usr/bin/env python3
"""Is a tiled Save a Picture one picture? (Round 277; reads what shot.mjs wrote.)

  python3 shot_seam.py <outdir> [pose ...]        every pose with a <pose>-tiled.png, or the ones named

For each pose it compares the tiled picture T with the real frame of twice the size G (<pose>-truth.png, the same moment)
and prints one row:
  T!=G>24   pixels whose summed RGB differs by over 24 levels, and their share of the picture (the stamp left out)
  cross16   those within 8 px of the centre column or row, where a seam would be
  col, row  the mean step ACROSS the centre column pair and row pair over the mean step of the six pairs either side:
            for T, then for G. A seam lifts T's over G's; the two agree to about 0.02 when there is none.
  lit       T's pixels over 200 levels of grey against four times the single frame's (<pose>-single.png): 0.25 would be
            lights left at their pixel size in a picture of twice the size, 1 or a little over is the single frame's
            lights, scaled (a finer picture resolves a lamp's core).
Without a truth picture (shot.mjs --no-truth) the row carries T's own steps and the lit share alone.
It writes <pose>-cross.png (T's centre 400 px, doubled: look at it) and <pose>-diff.png (|T - G| times 8).

What Round 277 found is never a seam: the screen-door fades (the house fronts' ring, the cars, the walkers) key their
pattern on the buffer's pixel, so a tile's pattern differs from the frame's wherever one is fading (speckle in a patch);
an odd buffer width (1195, 1529) sets the right-hand tiles' 2 by 2 quads a pixel off the frame's, and lit window edges
there pick another mip (scattered pixels over the right half only)."""
import glob
import os
import sys

import numpy as np
from PIL import Image


def load(d, pose, kind):
    f = os.path.join(d, '%s-%s.png' % (pose, kind))
    return np.asarray(Image.open(f).convert('RGB')).astype(np.int32) if os.path.exists(f) else None


def stamp_mask(h, w):
    """the stamp's box, lower left (shotPicture: 56 s tall over a 16 s pad, s the picture's height over 900)"""
    s = max(1.0, h / 900.0)
    m = np.zeros((h, w), bool)
    m[int(h - 72 * s) - 2:, :int(420 * s)] = True
    return m


def step_ratio(img, axis, at, k=6):
    """the mean step across the pair (at - 1, at) over the mean of the k pairs either side"""
    def step(a):
        v = np.abs(img[:, a] - img[:, a - 1]) if axis == 1 else np.abs(img[a, :] - img[a - 1, :])
        return float(v.sum(1).mean())
    beside = [step(at + o) for o in range(-k, k + 1) if o]
    return step(at) / max(1e-6, float(np.mean(beside)))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    d = sys.argv[1]
    poses = sys.argv[2:] or sorted(os.path.basename(f)[:-len('-tiled.png')] for f in glob.glob(os.path.join(d, '*-tiled.png')))
    print('%-24s %9s %8s %8s | %7s %7s %7s %7s | %6s' % ('pose', 'T!=G>24', 'pct', 'cross16', 'colT', 'colG', 'rowT', 'rowG', 'lit'))
    for pose in poses:
        t, g, s = load(d, pose, 'tiled'), load(d, pose, 'truth'), load(d, pose, 'single')
        if t is None:
            print('%-24s no tiled picture' % pose)
            continue
        h2, w2 = t.shape[:2]
        h, w = h2 // 2, w2 // 2
        keep = ~stamp_mask(h2, w2)
        lit = ''
        if s is not None and s.shape[0] * 2 == h2:
            ks = ~stamp_mask(s.shape[0], s.shape[1])
            a, b = int(((t.sum(2) > 600) & keep).sum()), int(((s.sum(2) > 600) & ks).sum())
            lit = '%.2f' % (a / (4.0 * b)) if b else '-'
        Image.fromarray(t.astype('uint8')).crop((w - 200, h - 200, w + 200, h + 200)).resize((800, 800), Image.NEAREST).save(os.path.join(d, pose + '-cross.png'))
        ct, rt = step_ratio(t, 1, w), step_ratio(t, 0, h)
        if g is None or g.shape != t.shape:
            print('%-24s %9s %8s %8s | %7.3f %7s %7.3f %7s | %6s' % (pose, '-', '-', '-', ct, '-', rt, '-', lit))
            continue
        df = np.abs(t - g).sum(2)
        over = (df > 24) & keep
        band = np.zeros((h2, w2), bool)
        band[h - 8:h + 8, :] = True
        band[:, w - 8:w + 8] = True
        Image.fromarray(np.clip(np.abs(t - g) * 8, 0, 255).astype('uint8')).save(os.path.join(d, pose + '-diff.png'))
        print('%-24s %9d %8.4f %8d | %7.3f %7.3f %7.3f %7.3f | %6s' % (pose, over.sum(), 100.0 * over.sum() / keep.sum(), (over & band).sum(), ct, step_ratio(g, 1, w), rt, step_ratio(g, 0, h), lit))


if __name__ == '__main__':
    main()
