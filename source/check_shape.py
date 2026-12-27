import look
from shapely.geometry import Polygon; from shapely.ops import unary_union; from fontTools.pens.recordingPen import DecomposingRecordingPen
gs = None
def init(F):
  global gs, SH; gs = F.getGlyphSet(); SH = {}
def flat(n):
  p = DecomposingRecordingPen(gs); gs[n].draw(p); cs = []
  for op, a in p.value:
    if op == 'moveTo': cs.append([[*a[0], 1]])
    elif op == 'lineTo': cs[-1].append([*a[0], 1])
    elif op == 'qCurveTo' and a[-1] is None: cs.append([[*q, 0] for q in a[:-1]])
    elif op == 'qCurveTo': cs[-1] += [[*q, 0] for q in a[:-1]] + [[*a[-1], 1]]
  P = [look.flat(c) for c in cs]; s = [Polygon(q).buffer(0) for q in P if len(q) > 2 and look.area(q) < 0]; h = [Polygon(q).buffer(0) for q in P if len(q) > 2 and look.area(q) > 0]; g = unary_union(s) if s else Polygon(); return g.difference(unary_union(h)) if h else g
SH = {}
def shape(n):
  if n not in SH: SH[n] = flat(n)
  return SH[n]
