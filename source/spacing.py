"""Even spacing by eye: for each pair of letters, the gap at which the white between them looks the same for every pair. The white is measured
row by row; what the eye sees first is the place where two letters come nearest, so near rows count far more than open ones (a power mean)."""
import numpy as np
from PIL import Image, ImageDraw; import look
STEP = 8; Y0, Y1 = -900, 2200; rows = np.arange(Y1, Y0, -STEP); wide = (rows > -90) & (rows <= 1300); POW, SOFT, CAP = 5, 60, 500; K = 4
def profile(cs, x0, x1):
  """for each row, how far the ink stands in from the left edge x0 and from the right edge x1"""
  P = [look.flat(c) for c in cs]; a = min(p[0] for q in P for p in q); b = max(p[0] for q in P for p in q); im = Image.new('L', (int((b - a) / K) + 3, (Y1 - Y0) // K)); d = ImageDraw.Draw(im)
  for hole in (0, 1):
    for p in P:
      if (look.area(p) > 0) == bool(hole): d.polygon([((x - a) / K, (Y1 - y) / K) for x, y in p], fill=0 if hole else 255)
  m = np.asarray(im) > 0; L = np.full(len(rows), 9e3); R = L.copy()
  for i in range(len(rows)):
    k = m[i * 2:i * 2 + 2].any(0)
    if k.any(): q = np.flatnonzero(k); L[i] = a + q[0] * K - x0; R[i] = x1 - (a + (q[-1] + 1) * K)
  soft = lambda v: np.min([np.roll(v, s) + abs(s) * STEP for s in range(-12, 13)], 0); return soft(L), soft(R)
def optical(R, L, g): return float((np.clip(R[0] + L[1] + g, 1, CAP)[wide] + SOFT).__pow__(-float(POW)).mean() ** (-1 / POW) - SOFT)   # R: the letter on the right, L: the one on its left
def nearest(R, L): return float((R[0] + L[1]).min())
def gap(R, L, target, near):
  lo, hi = -300, 900
  for _ in range(24):
    m = (lo + hi) / 2
    if optical(R, L, m) < target: lo = m
    else: hi = m
  return max(lo, near - nearest(R, L))
