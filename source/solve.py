import sys, pickle, json, numpy as np, shapely, math, collections, time
import build, rooms, spacing, pen
from shapely.ops import unary_union; from shapely import affinity
ROWS = np.arange(-1060, 2300, 16); SBX = build.SB
def edges(g, r):
  """the outermost x of a shape on every row, after it has grown by r all round (two grown shapes touch exactly when the bare ones are 2r apart)"""
  g = g.buffer(r, quad_segs=6); lo = np.full(len(ROWS), 9e3); hi = np.full(len(ROWS), -9e3)
  for p in getattr(g, 'geoms', [g]):
    c = np.asarray(p.exterior.coords); a, b = c[:-1], c[1:]; y0, y1 = np.minimum(a[:, 1], b[:, 1]), np.maximum(a[:, 1], b[:, 1]); i0 = np.searchsorted(ROWS, y0); i1 = np.searchsorted(ROWS, y1, 'right')
    for k in range(len(a)):
      if i1[k] > i0[k]:
        R = ROWS[i0[k]:i1[k]]; t = (R - a[k, 1]) / (b[k, 1] - a[k, 1]) if b[k, 1] != a[k, 1] else np.zeros(len(R)); x = a[k, 0] + t * (b[k, 0] - a[k, 0]); s = slice(i0[k], i1[k]); lo[s] = np.minimum(lo[s], x); hi[s] = np.maximum(hi[s], x)
  return lo, hi
def variants(u):   # the same marks with a sounded shva and a kamatz katan in them
  b, be, ab = u; o = []
  for m in {'': {}, 's': {'sheva': 'shevana'}, 'k': {'qamats': 'qamatsqatan'}, 'b': {'sheva': 'shevana', 'qamats': 'qamatsqatan'}}.values():
    o.append(('_'.join(m.get(z, z) for z in b.split('_')) if b.startswith('finalkaf_') else b, tuple(m.get(z, z) for z in be), ab))
  return list(dict.fromkeys(o))
def solve(st):
  f = pickle.load(open(f'run/{st}.pkl', 'rb')); f.sign(); G = f.p['own'] - 4; t0 = time.time(); P = pickle.load(open('run/units.pkl', 'rb')); sh = affinity.translate
  # 1. the pairs of letters: the white the eye wants, and never nearer than it must be with every dot the two may carry
  bn = sorted(f.B); kc = {b: (f.B[b]['c'], tuple(f.B[b]['set'])) for b in bn}; letters = {c: (spacing.profile(f.L[c], SBX, f.W[c])) for c in build.H}; sig = {n: spacing.profile(f.M[n], SBX, f.sw[n] - SBX) for n in build.SIGN}
  prof = {**letters, **sig}; adv = {**{c: f.W[c] + SBX for c in build.H}, **f.sw}; eye = {}
  for a in prof:
    for b in prof: g = spacing.gap(prof[a], prof[b], f.p['target'], f.p['near']); eye[a, b] = (max(g, 100) if {a, b} & set(build.SIGN) and a != 'ל' else g) - 2 * SBX   # a stop never slips under a letter's roof
  E = {b: edges(f.B[b]['ink'], G / 2) for b in bn}; E.update({n: edges(f.S[n], G / 2) for n in build.SIGN}); ALL = bn + list(build.SIGN); who = {**{b: f.B[b]['c'] for b in bn}, **{n: n for n in build.SIGN}}
  LO = np.array([E[b][0] for b in ALL]); HI = np.array([E[b][1] for b in ALL]); AD = np.array([adv[who[b]] for b in ALL]); KN = {}
  for i, a in enumerate(ALL):   # a on the right, b on its left: b's ink may reach right to b's advance + kern + a's left edge
    need = np.max(HI - LO[i], 1) - AD; e = np.array([eye[who[a], who[b]] for b in ALL]); KN[a] = np.round(np.maximum(need, e)).astype(int)
  KN = np.array([KN[a] for a in ALL]); ix = {b: i for i, b in enumerate(ALL)}
  # 2. the marks below, then those above
  out = {}
  for zone in ('below', 'above'):
    def part(u):
      b, be, ab = u
      if b in build.SIGN: return (b, ())
      B = f.B[b]
      if zone == 'below': return ('_'.join([build.NAME[B['c']]] + [z for z in B['set'] if z in rooms.KAF]), be)
      return ('_'.join([build.NAME[B['c']]] + [z for z in B['set'] if z in ('shindot', 'sindot', 'xolam', 'xolamxfv')]), ab)
    Q = set()
    for a, b in P:
      if not (a[1] or b[1]) if zone == 'below' else not (a[2] or b[2]): continue
      for x in ([v for v in variants(a) if v[1] in f.C or not v[1]] if zone == 'below' else [a]):
        for y in ([v for v in variants(b) if v[1] in f.C or not v[1]] if zone == 'below' else [b]): Q.add((part(x), part(y)))
    units = sorted({x for q in Q for x in q}); eu = {}
    for b, m in units:
      if b in build.SIGN: eu[b, m] = E[b]; continue
      g = [f.B[b]['ink']]
      if m: g.append(sh((f.marks(f.B[b]['c'], m) if zone == 'below' else f.A[m])['ink'], f.under[f.B[b]['c'], m] if zone == 'below' else f.over[b, m], 0))
      eu[b, m] = edges(unary_union(g), G / 2)
    Q = sorted(Q); need = np.zeros(len(Q))
    for s in range(0, len(Q), 20000):
      q = Q[s:s + 20000]; need[s:s + 20000] = np.max(np.array([eu[y][1] for x, y in q]) - np.array([eu[x][0] for x, y in q]), 1) - np.array([AD[ix[y[0]]] + KN[ix[x[0]], ix[y[0]]] for x, y in q])
    if zone == 'below':   # before spreading the letters: a vowel that stands on a foot or under the dagesh of a ת gives way, back towards its letter's middle, to a taam or a wide vowel of the letter before it
      out['aside'] = {}
      for i in np.flatnonzero(need > 3):
        (a, ma), (b, mb) = Q[i]
        if b in build.SIGN or not mb or f.B[b]['c'] not in build.FOOT + 'ת': continue
        c = f.B[b]['c']; far = f.under[c, mb] - round((SBX + f.W[c]) / 2)
        if far < 10: continue
        k = sh(f.marks(c, mb)['ink'], f.under[c, mb], 0); low = f.B[b]['ink']; hb = edges(low, G / 2)[1]; hm = edges(k, G / 2)[1]; base = AD[ix[b]] + KN[ix[a], ix[b]]
        v = [max(0, np.max(np.maximum(hb, hm - d) - eu[a, ma][0]) - base) if low.distance(sh(k, -d, 0)) >= 80 else 1e9 for d in range(0, far + 1, 10)]
        best = min(v); d = next(j for j, x in enumerate(v) if x <= max(3, best + 1)) * 10
        if d and best < need[i] - 9: out['aside'][Q[i]] = d; need[i] = best
      print(st, 'vowels that give way', len(out['aside']))
    R = {q: int(math.ceil(v / 10) * 10) for q, v in zip(Q, need) if v > 3}; out[zone] = R
    print(st, zone, len(Q), 'pairs', len(R), 'need room; most', max(R.values()), 'middle', np.median(list(R.values())), round(time.time() - t0), 's', flush=True)
  # 3. with taggim: the crowns, and all that is lifted over them
  up = f.p['rise']; TS = {}
  for b in bn:
    B = f.B[b]; g = [f.B[b]['letter']]; dots = [x for x in B['parts'] if x[0] in ('shindot', 'sindot', 'xolam', 'xolamxfv')]
    for m, x, y in dots: g.append(sh(f.S[m], x, y + (up if m != 'shindot' and B['c'] != 'ל' else 0)))
    if B['c'] in f.T: g.append(f.S['tag.' + build.NAME[B['c']]])
    TS[b] = unary_union(g + [f.B[b]['ink'].intersection(shapely.box(-900, -900, 3000, 1000))])
  ET = {b: edges(TS[b], G / 2) for b in bn}; L2 = np.array([ET[b][0] for b in bn]); H2 = np.array([ET[b][1] for b in bn]); out['tag'] = {}
  for i, a in enumerate(bn):
    v = np.max(H2 - L2[i], 1) - AD[:len(bn)] - KN[i, :len(bn)]
    for j in np.flatnonzero(v > 3): out['tag'][a, bn[j]] = int(math.ceil(v[j] / 10) * 10)
  eu = {}; T = {}
  for (a, ma), (b, mb) in Q:
    if a in build.SIGN or b in build.SIGN: continue
    for x, m in ((a, ma), (b, mb)):
      if (x, m) not in eu: eu[x, m] = edges(unary_union([TS[x]] + ([sh(f.A[m]['ink'], f.overT.get((x, m), f.over[x, m]), up)] if m else [])), G / 2)
    v = np.max(eu[b, mb][1] - eu[a, ma][0]) - AD[ix[b]] - KN[ix[a], ix[b]] - out['tag'].get((a, b), 0) - out['above'].get(((a, ma), (b, mb)), 0)
    if v > 3: T[(a, ma), (b, mb)] = int(math.ceil(v / 10) * 10)
  out['aboveT'] = T; print(st, 'with taggim', len(out['tag']), 'pairs of letters and', len(T), 'with taamim need more room; most', max(out['tag'].values()), max(T.values(), default=0), sorted({(a.split('_')[0], b.split('_')[0]) for a, b in out['tag']})[:40])
  pickle.dump(dict(ALL=ALL, KN=KN, eye=eye, **out), open(f'run/{st}-rooms.pkl', 'wb'))
if __name__ == '__main__': solve(sys.argv[1])
