#!/usr/bin/env python3
"""Parity compare (Round 277): two capture folders, pose by pose.

  python3 parity_cmp.py <folder A> <folder B>

For every PNG of the same name in both it prints the share of pixels whose largest channel difference is over 24 levels
and over 8. Read B against A next to A against a second A taken in the SAME batch on the SAME poses file (SKILL.md 7d):
the second number is the floor, and a difference is the change's only where it stands clear of it."""
import sys, os
from PIL import Image, ImageChops
a, b = sys.argv[1], sys.argv[2]
rows = []
for f in sorted(os.listdir(a)):
    if not f.endswith('.png') or not os.path.exists(os.path.join(b, f)): continue
    x = Image.open(os.path.join(a, f)).convert('RGB'); y = Image.open(os.path.join(b, f)).convert('RGB')
    if x.size != y.size: rows.append((f, 'size differs', x.size, y.size)); continue
    d = ImageChops.difference(x, y)
    r, g, bl = d.split()
    m = ImageChops.lighter(ImageChops.lighter(r, g), bl)
    h = m.histogram(); n = x.size[0] * x.size[1]
    rows.append((f[:-4], 100.0 * sum(h[25:]) / n, 100.0 * sum(h[9:]) / n))
for r in rows:
    print(f"  {r[0]:<22} over24 {r[1]:7.3f}%   over8 {r[2]:7.3f}%" if isinstance(r[1], float) else f"  {r}")
