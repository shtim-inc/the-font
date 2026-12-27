"""Every nekudah, taam and sign of the font, drawn from this file alone. One round dot, one bar and one stroke are chosen for each weight to sit
with the letters (letters.txt), and every mark is made of those: strokes run along a few points with a width at each point, straight cut at the
ends. draw('Regular' | 'Bold') -> {name: contours of [x, y, on-curve]}; marks stand round x = 0, already at their height."""
import math, cmath; import pathops, pen
W = {'Regular': dict(D=150, bar=98, wide=330, st=80, thin=56, low=-300, high=1400, dia=121, leg=92, step=266, gap=112, ring=64),
     'Bold':    dict(D=188, bar=128, wide=376, st=116, thin=88, low=-340, high=1412, dia=148, leg=126, step=310, gap=112, ring=88)}
def dot(x, y, d):   # a true circle round (x, y), eight curves
  r = d / 2; o = []; q = r / math.cos(math.pi / 8)
  for i in range(8):
    u = math.pi / 2 - i * math.pi / 4; v = u - math.pi / 8; o += [[x + r * math.cos(u), y + r * math.sin(u), 1], [x + q * math.cos(v), y + q * math.sin(v), 0]]
  return o
def oval(x, y, a, b, hole=0):
  o = [[x + (p - 0) * a, y + q * b, k] for p, q, k in dot(0, 0, 2)]; return o[::-1] if hole else o
def poly(*p): return [[x, y, 1] for x, y in p]
def bar(x, y, w, h): return poly((x - w / 2, y), (x + w / 2, y), (x + w / 2, y - h), (x - w / 2, y - h))   # hangs from y
def diamond(x, y, r, s=None): s = s or r; return poly((x, y + s), (x + r, y), (x, y - s), (x - r, y))
def stroke(P, w, d0, d1, c0=0, c1=0):
  """a stroke through the points P, as wide as w says at each, leaving in direction d0 and arriving in d1; c0, c1 lean the cut ends (degrees)"""
  P = [complex(*p) for p in P]; d = pen.solve(P, d0, d1) if len(P) > 2 else [d0, d1]; L, R = [], []
  for i, (p, a, t) in enumerate(zip(P, d, w)):
    u = cmath.rect(1, math.radians(a)); k = math.tan(math.radians(c0 if i == 0 else c1 if i == len(P) - 1 else 0)) * t / 2
    L.append(p + 1j * u * t / 2 + u * k); R.append(p - 1j * u * t / 2 - u * k)
  s = [pen.curve(L[i], L[i + 1], d[i], d[i + 1]) for i in range(len(P) - 1)] + [(L[-1], R[-1])]
  s += [pen.curve(R[i + 1], R[i], d[i + 1] + 180, d[i] + 180) for i in reversed(range(len(P) - 1))] + [(R[0], L[0])]
  return pen.points(s)
def move(cs, dx=0, dy=0, fx=1, fy=1):
  o = [[[x * fx + dx, y * fy + dy, k] for x, y, k in c] for c in cs]; return o if fx * fy > 0 else [c[::-1] for c in o]
def box(cs):
  xs = [p[0] for c in cs for p in c if p[2]]; ys = [p[1] for c in cs for p in c if p[2]]; return min(xs), min(ys), max(xs), max(ys)
def at(cs, x=None, top=None, bottom=None):   # the shape set with its middle on x and its top or bottom at a height
  a, b, c, d = box(cs); return move(cs, 0 if x is None else x - (a + c) / 2, top - d if top is not None else bottom - b if bottom is not None else 0)
def join(cs):   # overlapping parts made one outline
  p = pathops.Path(); q = p.getPen()
  for c in cs:
    k = next(i for i, z in enumerate(c) if z[2]); c = c[k:] + c[:k]; q.moveTo(tuple(c[0][:2])); off = []
    for x, y, on in c[1:] + c[:1]:
      if on: q.qCurveTo(*off, (x, y)) if off else q.lineTo((x, y)); off = []
      else: off.append((x, y))
    q.closePath()
  p.simplify(fix_winding=True, keep_starting_points=False, clockwise=True); out = []
  for verb, a in p.segments:
    if verb == 'moveTo': out.append([[*a[0], 1]])
    elif verb == 'lineTo': out[-1].append([*a[0], 1])
    elif verb == 'qCurveTo': out[-1] += [[*z, 0] for z in a[:-1]] + [[*a[-1], 1]]
  for c in out:
    if c[0] == c[-1]: c.pop()
  return out
def draw(style):
  p = W[style]; D, B, V, S, T, lo, hi, G = (p[k] for k in ('D', 'bar', 'wide', 'st', 'thin', 'low', 'high', 'step')); r = D / 2; M = {}; bold = style == 'Bold'
  below = lambda cs, x=0: at(cs, x, top=lo); above = lambda cs, x=0: at(cs, x, bottom=hi); d = lambda x, y: dot(x, y, D)
  # nekudot
  M['xiriq'] = [d(0, lo - r)]; M['tsere'] = [d(-G / 2, lo - r), d(G / 2, lo - r)]; M['sheva'] = [d(0, lo - r), d(0, lo - r - G - 4)]
  M['segol'] = M['tsere'] + [d(0, lo - r - G + 6)]; e = G * .72; M['qubuts'] = [d(-e, lo - r), d(0, lo - r - e * .9), d(e, lo - r - 1.8 * e)]
  M['patax'] = [bar(0, lo, V, B)]
  h = 398 if not bold else 440; R = r * (.99 if not bold else .96); n = 20 if not bold else 34; cy = -h + R; y0 = -B; a = math.asin((R - n) / math.hypot(0, y0 - cy)) if y0 > cy else 0   # a bar, and a stem that opens straight into a round foot
  t = complex(n, y0); c = complex(0, cy); L = abs(t - c); b = math.acos(R / L); f = cmath.phase(t - c) - b; arc = []; g0 = f; g1 = math.pi - f - 2 * math.pi; m = 8
  for i in range(m + 1):
    u = g0 + (g1 - g0) * i / m; arc.append([R * math.cos(u), cy + R * math.sin(u), 1])
    if i < m: v = u + (g1 - g0) / m / 2; q = R / math.cos((g1 - g0) / m / 2); arc.append([q * math.cos(v), cy + q * math.sin(v), 0])
  M['qamats'] = [[[x, y + lo, k] for x, y, k in poly((-V / 2, 0), (V / 2, 0), (V / 2, -B), (n, -B)) + arc + poly((-n, -B), (-V / 2, -B))]]
  l = p['leg'] / 2; q = 604 if not bold else 640; M['qamatsqatan'] = [[[x, y + lo, k] for x, y, k in poly((-V / 2, 0), (V / 2, 0), (V / 2, -B), (l, -B), (l, -q), (-l, -q), (-l, -B), (-V / 2, -B))]]
  z = p['dia']; top = lo + 36; M['shevana'] = [diamond(0, top - z, z), diamond(0, top - 3 * z - 108, z)]
  for n1, k in (('xatafsegol', 'segol'), ('xatafpatax', 'patax'), ('xatafqamats', 'qamats')):
    s = M['sheva']; w1 = box(M[k])[2] - box(M[k])[0]; tot = w1 + p['gap'] + D; M[n1] = at(M[k], w1 / 2 - tot / 2) + at(s, tot / 2 - r)
  M['xolam'] = M['shindot'] = M['sindot'] = M['xolamxfv'] = [d(0, hi + r)]; M['dagesh'] = [d(0, 0)]; M['dageshxazaq'] = [diamond(0, 0, z)]
  M['rafe'] = [bar(0, hi + B, V + 40, B)]; M['meteg'] = [bar(0, lo, S - 4, 386)]
  M['upperdot'] = [diamond(0, hi + r + 10, r, r + 10)]; M['lowerdot'] = [diamond(0, lo - r - 10, r, r + 10)]
  # taamim. The two strokes most of them share: a bow that starts broad and leaves thin, and a hook of two straight arms.
  bow = lambda k=1: [stroke([(0, 0), (-26, -205), (-150, -388)], [S + 8, S, T], -88, 212, 0, -14)]
  M['merkha'] = below(bow()); q = 224 if not bold else 262; M['merkhakefula'] = at(bow(), -q / 2, top=lo) + at(bow(), q / 2, top=lo)
  M['tipxa'] = M['dexi'] = below(move(bow(), fx=-1)); M['qadma'] = above(move(bow(), fx=-1, fy=-1)); M['pashta'] = above(move(bow(), fy=-1))
  M['gereshacc'] = M['gereshmuqdam'] = M['qadma']; M['gershayimacc'] = move(M['qadma'], -q / 2) + move(M['qadma'], q / 2)
  k = bow(); b0 = box(k); M['tevir'] = below(k + [d(b0[0] - r + 6, (b0[1] + b0[3]) / 2 + 66)])
  x, y = (236, 384) if not bold else (282, 404); M['munax'] = below([poly((x - S, y), (x, y), (x, 0), (0, 0), (0, S), (x - S, S))]); M['iluy'] = above(M['munax'])
  x, y = (252, 400) if not bold else (296, 424); v = S / 2 * 1.22; ang = [(x - v * .74, y), (x, y - v * 1.18), (S * 1.02 + v * .32, y / 2), (x, v * 1.18), (x - v * .74, 0), (0, y / 2)]
  M['mahapakh'] = M['yetiv'] = below([poly(*ang)]); M['ole'] = above([poly(*ang)])
  # the arch of an etnachta: two legs from one shoulder, on a short stem
  x, y, s = (156, 262, 40) if not bold else (180, 282, 60); A = 1.0; leg = S + 2
  arch = lambda stem: pen.points(pen.draw((f'{-s},{y - 14} - {-s},{y + 150} - {s},{y + 150} - {s},{y - 14} >-24' if stem else f'@0 0,{y}') + f' ~ @-90 {x},{.34 * y} ~ <-94 {x - 6},0 - {x - 6 - leg},0 >88 ~ @90 {x - leg},{.36 * y} ~ @180 0,{y - S} ~ @-90 {leg - x},{.36 * y} ~ <-88 {leg - x + 6},0 - {6 - x},0 >94 ~ @90 {-x},{.34 * y} ~ ' + (f'<24 {-s},{y - 14} -' if stem else '')))
  M['atnax'] = below([arch(1)]); M['atnaxhafukh'] = below(move([arch(1)], fy=-1)); M['yeraxbenyomo'] = below(move([arch(0)], fy=-1))
  # a snake: darga stands, zarka lies
  sn = [stroke([(150, 0), (18, -74), (96, -204), (176, -330), (40, -420)], [T, S, S + 6, S, T], 196, 196, 12, 12)]; M['darga'] = below(sn)
  x = 1 if not bold else 1.12; sz = [stroke([(60 * x, 20), (0, 160), (112 * x, 290), (226 * x, 160), (340 * x, 30), (452 * x, 160), (392 * x, 300)], [T, S, S, S + 6, S, S, T], 150, 150, 0, 0)]; M['zarqahlp'] = M['tsinor'] = above(sz)
  h, w, u = (91, 218, 104) if not bold else (98, 268, 146); zz = [(w, 5 * h), (u, 4 * h), (w, 3 * h), (u, 2 * h), (w, h), (u, 0), (0, 0), (w - u, h), (0, 2 * h), (w - u, 3 * h), (0, 4 * h), (w - u, 5 * h)]
  M['shalshelet'] = above([poly(*zz[::-1])[::-1]])
  M['revia'] = [diamond(0, hi + 142 + (12 if bold else 0), 106 if not bold else 130, 142 if not bold else 160)]
  M['zaqefqatan'] = [d(0, hi + r), d(0, hi + r + G)]; q = p['gap'] + D + S; M['zaqefgadol'] = move(M['zaqefqatan'], q / 2 - r) + [bar(-q / 2 + S / 2, hi + G + D - 14, S, G + D - 28)]
  M['segolta'] = [d(-G / 2, hi + r), d(G / 2, hi + r), d(0, hi + r + G - 6)]
  # rings: telisha to either side, karnei parah two of them
  a, b, w = (160, 176, p['ring']) if not bold else (186, 196, p['ring']); tail = 330 if not bold else 352
  ring = lambda x, y: [oval(x, y, a, b), oval(x, y, a - w, b - w, 1)]
  def lollipop(s): c = join([oval(0, 0, a, b), stroke([(0, 0), (s * tail * .52, -tail)], [S - 4, S - 4], math.degrees(math.atan2(-tail, s * tail * .52)), math.degrees(math.atan2(-tail, s * tail * .52)))]); return c + [oval(0, 0, a - w, b - w, 1)]
  M['telishagedola'] = above(lollipop(-1)); M['telishaqetana'] = above(lollipop(1))
  g = a + 52; h = (S - 4) / 2; y = -tail; f = math.hypot(g, tail); i, j = h * f / g, h * f / tail   # a V with a sharp foot, its arms running up into the rings
  v = [poly((-g - j, 0), (-g + j, 0), (0, y + i), (g - j, 0), (g + j, 0), (0, y - i))]
  c = join([oval(-g, 0, a, b), oval(g, 0, a, b)] + v); M['qarneypara'] = above(c + [oval(-g, 0, a - w, b - w, 1), oval(g, 0, a - w, b - w, 1)])
  x, y = (270, 410) if not bold else (326, 430); M['pazer'] = above(join([bar(S / 2, y, S, y), stroke([(x - S / 2 - 8, y), (x - S / 2, y * .66), (S * .7, y * .40)], [S, S, S - 8], -86, 186)]))
  x, y, w = (166, 196, 60) if not bold else (184, 208, 86); M['masoracircle'] = above([oval(0, 0, x, y), oval(0, 0, x - w, y - w, 1)])
  M['jsvarika'] = above([poly((0, 0), (-V / 2 - 14, 128), (-V / 2 - 14, 128 + S), (0, S * 1.16), (V / 2 + 14, 128 + S), (V / 2 + 14, 128))])
  M['dotnosp'] = [d(0, hi + r)]; M['dieresisnosp'] = [d(-G / 2, hi + r), d(G / 2, hi + r)]; x = 120 if not bold else 140; M['ringnosp'] = above([oval(0, 0, x, x), oval(0, 0, x - p['ring'], x - p['ring'], 1)])
  # signs beside the letters (they have a width of their own; their left edge is at 0)
  k = 50 if not bold else 56; w, h, y = (486, 222, 1128) if not bold else (552, 270, 1128); M['maqaf'] = [poly((k, y), (w, y), (w - k, y - h), (0, y - h))]
  z = (132, 164) if not bold else (166, 196); lean = 26; dm = lambda x, y: poly((x - lean, y + z[1]), (x + z[0], y + lean), (x + lean, y - z[1]), (x - z[0], y - lean))
  M['sofpasuq'] = [dm(z[0], 1118 - z[1]), dm(z[0], z[1])]; M['paseq'] = [poly((0, 1220), (S + 6, 1220), (S + 6, -150), (0, -150))]
  w, h, n1 = (260, 516, 38) if not bold else (316, 536, 90); ger = pen.points(pen.draw(f'0,0 - s {.02 * w},{.68 * h} ~ @0 {.6 * w},{h} ~ @-90 {w},{.80 * h} ~ s {.88 * w},{.62 * h} - {n1},0 -')); y = 1262 - h
  M['gereshpunc'] = move([ger], 0, y); M['gershayimpunc'] = move([ger], 0, y) + move([ger], w + 104, y)
  r1 = 126 if not bold else 154; pt = lambda x, y: diamond(x + r1, y, r1, r1 + 12); q = r1 + 12
  tail_ = lambda x: [[x + r1, 2 * q, 1], [x + 2 * r1, q * .96, 1], [x + r1 * .92, -236, 1], [x + r1 * .30, -236, 1], [x + r1 * .86, q * .22, 1], [x, q * .96, 1]]
  M['period'] = [pt(0, q)]; M['colon'] = [pt(0, q), pt(0, 806)]; M['comma'] = [tail_(0)]; M['semicolon'] = [tail_(0), pt(0, 806)]
  w, h, y = (420, 124, 520) if not bold else (470, 158, 540); M['hyphen'] = [poly((36, y), (w, y), (w - 36, y - h), (0, y - h))]
  c = pen.points(pen.draw(f'@90 {r1 - 126 if not bold else r1 - 154},1090 ~ @0 {r1},1262 ~ @-90 {2 * r1},1090 ~ <-97 {r1 + (22 if not bold else 40)},{420 if not bold else 440} - {r1 - (22 if not bold else 40)},{420 if not bold else 440} >97 ~')); M['exclam'] = [c, pt(0, q)]
  s = 1 if not bold else 1.06; M['question'] = [stroke([(66 * s, 1010), (300 * s, 1196), (560 * s, 940), (408 * s, 690), (330 * s, 420)], [110 if not bold else 140, 108 if not bold else 140, 172 if not bold else 216, 120 if not bold else 156, 62 if not bold else 96], 78, -88), pt(330 * s - r1, q)]
  M['quotesingle'] = move([ger], 0, y0 := 1262 - (516 if not bold else 536)); M['quotedbl'] = M['gershayimpunc']
  # the plus with no lower arm, and the ring of dots a lone mark stands on
  w, h, y = (820, 640, 220) if not bold else (860, 670, 200); s = S + 14; M['hebrewplussign'] = [poly((0, y + s), (w / 2 - s / 2, y + s), (w / 2 - s / 2, y + h), (w / 2 + s / 2, y + h), (w / 2 + s / 2, y + s), (w, y + s), (w, y), (0, y))]
  M['dottedcircle'] = [dot(430 + 430 * math.cos(math.pi * i / 6 + math.pi / 12), 564 + 430 * math.sin(math.pi * i / 6 + math.pi / 12), 104 if not bold else 128) for i in range(12)]
  return {n: [[list(z) for z in c] for c in cs] for n, cs in M.items()}
LOW = 'atnax tipxa yetiv tevir atnaxhafukh munax mahapakh merkha merkhakefula darga yeraxbenyomo dexi'.split()
HIGH = 'segolta shalshelet zaqefqatan zaqefgadol revia zarqahlp pashta gereshacc gereshmuqdam gershayimacc qarneypara telishagedola pazer qadma telishaqetana ole iluy tsinor masoracircle rafe upperdot jsvarika dotnosp dieresisnosp ringnosp'.split()
