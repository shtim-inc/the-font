"""check.py font.ttf [taggim]: every pair of neighbouring letters found in 872,000 different words, with all their marks, is set by HarfBuzz from
the finished file; reports what comes nearer than it should. Also each letter with its own marks, and the outer two of any three with a narrow middle."""
import sys, collections, numpy as np, uharfbuzz as hb, shapely, time
import look, data; from shapely.geometry import Polygon; from shapely.ops import unary_union; from shapely import affinity
from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen
path = sys.argv[1]; TG = 'taggim' in sys.argv; ROWS = np.arange(-1300, 2500, 16)
one, two, three = sorted(data.letters()), data.pairs(), data.threes(); F = TTFont(path); gs = F.getGlyphSet(); order = F.getGlyphOrder(); H = hb.Font(hb.Face(hb.Blob.from_file_path(path))); gl = F['glyf']; t0 = time.time()
def flat(n):
  p = DecomposingRecordingPen(gs); gs[n].draw(p); cs = []
  for op, a in p.value:
    if op == 'moveTo': cs.append([[*a[0], 1]])
    elif op == 'lineTo': cs[-1].append([*a[0], 1])
    elif op == 'qCurveTo' and a[-1] is None: cs.append([[*q, 0] for q in a[:-1]])
    elif op == 'qCurveTo': cs[-1] += [[*q, 0] for q in a[:-1]] + [[*a[-1], 1]]
  P = [look.flat(c) for c in cs]; s = [Polygon(q).buffer(0) for q in P if len(q) > 2 and look.area(q) < 0]; h = [Polygon(q).buffer(0) for q in P if len(q) > 2 and look.area(q) > 0]; g = unary_union(s) if s else Polygon(); return g.difference(unary_union(h)) if h else g
SH = {}; PT = {}; ED = {}
def shape(n):
  if n not in SH: SH[n] = flat(n)
  return SH[n]
def parts(n):   # the separate pieces of a glyph: a letter with its tags is one piece, each mark another
  if n not in PT:
    g = gl[n]
    if g.isComposite():
      o = []; tag = []
      for c in g.components: (tag if c.glyphName.startswith('tag.') else o).append(affinity.translate(shape(c.glyphName) if not gl[c.glyphName].isComposite() else unary_union(parts(c.glyphName)), c.x, c.y))
      if tag: o[0] = unary_union([o[0]] + tag)
      PT[n] = o
    else: PT[n] = [shape(n)] if g.numberOfContours else []
  return PT[n]
def edges(n, r):
  if (n, r) not in ED:
    lo = np.full(len(ROWS), 9e3); hi = -lo
    for g in parts(n):
      g = g.buffer(r, quad_segs=6)
      for p in getattr(g, 'geoms', [g]):
        c = np.asarray(p.exterior.coords); a, b = c[:-1], c[1:]; y0, y1 = np.minimum(a[:, 1], b[:, 1]), np.maximum(a[:, 1], b[:, 1]); i0 = np.searchsorted(ROWS, y0); i1 = np.searchsorted(ROWS, y1, 'right')
        for k in range(len(a)):
          if i1[k] > i0[k]: s = slice(i0[k], i1[k]); d = b[k, 1] - a[k, 1]; x = a[k, 0] + (ROWS[s] - a[k, 1]) / d * (b[k, 0] - a[k, 0]) if d else np.array([a[k, 0], ] * (i1[k] - i0[k])); lo[s] = np.minimum(lo[s], x); hi[s] = np.maximum(hi[s], x)
    ED[n, r] = (lo, hi)
  return ED[n, r]
def setw(cl):   # -> for each letter group: [(glyph, x, y)]
  b = hb.Buffer(); b.add_codepoints([ord(x) for c in cl for x in c]); b.direction = 'rtl'; b.script = 'Hebr'; b.cluster_level = hb.BufferClusterLevel.MONOTONE_CHARACTERS; hb.shape(H, b, {'ss06': TG}); x = 0; o = [[] for _ in cl]; ends = np.cumsum([len(c) for c in cl])
  for i, p in zip(b.glyph_infos, b.glyph_positions):
    o[int(np.searchsorted(ends, i.cluster, 'right'))].append((order[i.codepoint], x + p.x_offset, p.y_offset)); x += p.x_advance
  return o
low = [(n, gl[n].yMin) for n in order if n.startswith('tag.') and gl[n].yMin < 1000]; print('tags that run down into their letter:', low or 'none')
need = 88; bad = []; near = collections.Counter(); nd = 0
for c, after in [(c, []) for c in one] + [(c, ['ה']) for c in one if '\u0598' in c]:   # a letter and its own marks: true distances
  o = setw([c] + after)[0]; P = [affinity.translate(s, x, y) for n, x, y in o for s in parts(n)]; nd += any(n == '.notdef' for n, _, _ in o)
  if len(P) > 1:
    m = min(P[i].distance(P[j]) for i in range(len(P)) for j in range(i)); near[int(m // 10 * 10)] += 1; m < 55 and bad.append((round(m), c, [n for n, _, _ in o]))
print(path, 'taggim' if TG else '', len(one), 'letters with marks; nearest', sorted(near.items())[:8], 'missing glyphs', nd, round(time.time() - t0), 's')
bad.sort(key=lambda t: t[0]); print('  too near:', len(bad), [(m, c) for m, c, _ in bad[:40]])
def gap(A, B, r):   # do two groups come nearer than 2r? the right one's left edge against the left one's right edge, on every row where they share it
  lo = np.full(len(ROWS), 9e3); hi = -lo
  for n, x, y in A: l, _ = edges(n, r); k = int(round(y / 16)); l = np.roll(l, k) if k else l; lo = np.minimum(lo, l + x)
  for n, x, y in B: _, h = edges(n, r); k = int(round(y / 16)); h = np.roll(h, k) if k else h; hi = np.maximum(hi, h + x)
  return float((lo - hi).min())
S = int(sys.argv[sys.argv.index('part') + 1]) if 'part' in sys.argv else None
many = 0
for name, seq in (('pairs', two), ('threes', three)):
  if S is not None: seq = seq[S::4]
  B = []
  for q in seq + ([(*q, 'ה') for q in seq if '\u0598' in q[1]] if name == 'pairs' else []):   # U+0598 has another place inside a word than at its end
    o = setw(q); g = gap(o[0], o[-1 if name == 'threes' else 1], need / 2)
    if g < -4: B.append((round(g), ''.join(q)))
  many += len(B); B.sort(); print(' ', name, len(seq), 'nearer than', need, ':', len(B), B[:14], round(time.time() - t0), 's', flush=True)
if nd or len(bad) > 16 or many > 3: sys.exit('something touches that did not in 4.130')   # what is left there are slips in the texts, and a shin dot on a letter that has none
