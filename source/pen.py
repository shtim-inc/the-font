"""Letter outlines drawn from a few points, the way METAFONT does it: straight lines, and curves by Hobby's method, which bend evenly
from point to point. A letter is one text line a contour, clockwise:  x,y  a corner;  s x,y  a point the outline runs through smoothly;
@d x,y  smooth, travelling in direction d (degrees, 0 right, 90 up);  <d x,y  arriving in direction d;  x,y >d  leaving in it;
-  a straight line to the next point;  ~  a curve;  ~.85  a curve that keeps closer to its corner. The last point joins the first.
draw(text) -> contours as segments [(p0, c1, c2, p3) or (p0, p3)]; quad(segments) -> TrueType points within 0.25 units."""
import math, cmath, re
def parse(t):
  N, J = [], []; cur = dict(s=0, i=None, o=None); 
  for k in t.replace('s ', 's').split():
    if k[0] == '~' or k == '-': J.append(k); continue
    if k[0] == '>': N[-1]['o'] = float(k[1:]); continue
    if k[0] == '<': cur['i'] = float(k[1:]); continue
    if k[0] == '@': cur['i'] = cur['o'] = float(k[1:]); cur['s'] = 1; continue
    if k[0] == 's': cur['s'] = 1; k = k[1:]
    x, y = k.split(','); cur['p'] = complex(float(x), float(y)); N.append(cur); cur = dict(s=0, i=None, o=None)
  if len(J) < len(N): J.append('-')
  return N, J
def rho(a, b):
  A, B = math.sin(a), math.sin(b); s2 = math.sqrt(2); s5 = math.sqrt(5)
  return min(4, (2 + s2 * (A - B / 16) * (B - A / 16) * (math.cos(a) - math.cos(b))) / (1 + .5 * (s5 - 1) * math.cos(a) + .5 * (3 - s5) * math.cos(b)))
def curve(p, q, d0, d1, ten=1):   # one curve, directions known at both ends
  c = q - p; a = math.radians(d0) - cmath.phase(c); b = cmath.phase(c) - math.radians(d1); w = lambda t: (t + math.pi) % (2 * math.pi) - math.pi; a, b = w(a), w(b); L = abs(c)
  return p, p + cmath.rect(rho(a, b) * L / 3 / ten, math.radians(d0)), q - cmath.rect(rho(b, a) * L / 3 / ten, math.radians(d1)), q
def solve(P, d0, d1):   # directions at the points of a run of curves: Hobby's equations (tension 1); an end with none is a plain arc
  n = len(P) - 1; D = [abs(P[i + 1] - P[i]) for i in range(n)]; T = [cmath.phase(P[i + 1] - P[i]) for i in range(n)]
  w = lambda t: (t + math.pi) % (2 * math.pi) - math.pi; psi = [0] + [w(T[i] - T[i - 1]) for i in range(1, n)] + [0]
  A = [[0.] * (n + 1) for _ in range(n + 1)]; R = [0.] * (n + 1)   # theta
  if d0 is not None: A[0][0] = 1; R[0] = w(math.radians(d0) - T[0])
  else: A[0][0] = A[0][1] = 1; R[0] = -psi[1]
  for k in range(1, n):
    a, b = 1 / D[k - 1], 1 / D[k]; A[k][k - 1] = a; A[k][k] = 2 * a + 2 * b; A[k][k + 1] = b; R[k] = -2 * psi[k] * a - (psi[k + 1] * b)
  if d1 is not None: A[n][n] = 1; R[n] = w(math.radians(d1) - T[n - 1])
  else: A[n][n - 1] = A[n][n] = 1; R[n] = 0
  for i in range(n + 1):
    m = max(range(i, n + 1), key=lambda r: abs(A[r][i])); A[i], A[m] = A[m], A[i]; R[i], R[m] = R[m], R[i]
    for r in range(n + 1):
      if r != i and A[r][i]: f = A[r][i] / A[i][i]; A[r] = [x - f * y for x, y in zip(A[r], A[i])]; R[r] -= f * R[i]
  th = [R[i] / A[i][i] for i in range(n + 1)]
  return [math.degrees(T[k] + th[k]) for k in range(n)] + [math.degrees(T[n - 1] + th[n])]
TIPS = (62, 34)   # how wide a leg's foot and a head's top corner end: a needle point is thinner than a pixel and only smears
def blunt(N, J):   # a very sharp outer corner becomes a short clean cut; the edges beside it keep their directions
  n = len(N); an = lambda i: math.degrees(cmath.phase(N[(i + 1) % n]['p'] - N[i % n]['p'])); M, K = [], []
  for i, a in enumerate(N):
    din = a['i'] if a['i'] is not None else an(i - 1); do = a['o'] if a['o'] is not None else an(i); turn = (do - din + 180) % 360 - 180; y = a['p'].imag
    if a['s'] or not -180 <= turn < -134: M.append(a); K.append(J[i]); continue
    w = TIPS[1 if y > 1000 else 0]; f, g = cmath.rect(1, math.radians(din)), cmath.rect(1, math.radians(do)); u = f - g; u /= abs(u); p = a['p'] - u * w * .2
    q = 1j * u * w / 2
    M += [dict(s=0, i=a['i'], o=None, p=p + q), dict(s=0, i=None, o=a['o'], p=p - q)]; K += ['-', J[i]]
  return M, K
def draw(text):
  N, J = blunt(*parse(text)); n = len(N); an = lambda i: math.degrees(cmath.phase(N[(i + 1) % n]['p'] - N[i]['p']))
  for i, a in enumerate(N):   # a smooth point beside a line runs along it
    if a['s']:
      if J[i] == '-': a['i'] = a['o'] = an(i)
      elif J[i - 1] == '-': a['i'] = a['o'] = an(i - 1)
      elif a['o'] is None: a['o'] = a['i']
  st = next((i for i in range(n) if J[i - 1] == '-' or not a['s'] or N[i]['o'] is not None), 0); S = []; i = st; end = st + n
  while i < end:
    a = N[i % n]
    if J[i % n] == '-': S.append((a['p'], N[(i + 1) % n]['p'])); i += 1; continue
    run = [i]; i += 1
    while J[i % n][0] == '~' and N[i % n]['s'] and N[i % n]['i'] is None and i < end: run.append(i); i += 1
    run.append(i); P = [N[k % n]['p'] for k in run]; d = solve(P, N[run[0] % n]['o'], N[i % n]['i'])
    S += [curve(P[k], P[k + 1], d[k], d[k + 1], float(J[run[k] % n][1:] or 1)) for k in range(len(P) - 1)]
  return [s for s in S if abs(s[0] - s[-1]) > 1e-6]
def at(c, t): u = 1 - t; return c[0] * u ** 3 + 3 * c[1] * u * u * t + 3 * c[2] * u * t * t + c[3] * t ** 3
def d1(c, t): u = 1 - t; return 3 * ((c[1] - c[0]) * u * u + 2 * (c[2] - c[1]) * u * t + (c[3] - c[2]) * t * t)
def cross(a, b): return (a.conjugate() * b).imag
def split(c, t0, t1):
  p, q = at(c, t0), at(c, t1); k = (t1 - t0) / 3; return p, p + d1(c, t0) * k, q - d1(c, t1) * k, q
def off(q, a, b):
  d = b - a; t = max(0, min(1, ((q - a) * d.conjugate()).real / max(abs(d) ** 2, 1e-12))); return abs(q - a - d * t)
def quads(c, tol=0.25):   # equal parts of a cubic, each one curve with the same end directions; a turning point starts a new part
  f = lambda t: cross(d1(c, t), 6 * ((c[2] - 2 * c[1] + c[0]) * (1 - t) + (c[3] - 2 * c[2] + c[1]) * t)); T = [k / 400 for k in range(401)]; cut = [0.]
  for a, b in zip(T[4:-4], T[5:-3]):
    if f(a) * f(b) < 0 or f(b) == 0: cut.append((a + b) / 2)
  cut.append(1.); out = []
  for u, v in zip(cut, cut[1:]):
    for n in range(1, 20):
      r = []; bad = 0
      for i in range(n):
        s = split(c, u + (v - u) * i / n, u + (v - u) * (i + 1) / n); a, b = s[1] - s[0], s[3] - s[2]; det = cross(a, b)
        m = s[0] + a * (cross(s[3] - s[0], b) / det) if abs(det) > 1e-4 * abs(a) * abs(b) else (s[0] + s[3]) / 2
        pl = [at(s, x / 24) for x in range(25)]
        for k in range(1, 8):
          t = k / 8; q = s[0] * (1 - t) ** 2 + 2 * m * t * (1 - t) + s[3] * t * t; bad = max(bad, min(off(q, p, e) for p, e in zip(pl, pl[1:])))
        r.append((m, s[3]))
      if bad < tol: break
    out += r
  return out
def points(S):   # segments -> TrueType points [x, y, on]
  o = []
  for s in S:
    o.append([s[0].real, s[0].imag, 1])
    if len(s) == 4:
      q = quads(s)
      for m, e in q[:-1]: o += [[m.real, m.imag, 0], [e.real, e.imag, 1]]
      o.append([q[-1][0].real, q[-1][0].imag, 0])
  return o
def snap(c):   # whole-number points that keep smooth joins smooth: a point halfway between its two handles is left out (TrueType then puts it exactly there), any other is nudged by one
  c = [[round(x), round(y), o] for x, y, o in c]; n = len(c); Z = [complex(x, y) for x, y, _ in c]; drop = set()
  ang = lambda a, p, b: abs(math.degrees(cmath.phase((b - p) / (p - a)))) if a != p != b else 180
  for i in range(n):
    if not c[i][2]: continue
    j, k = (i - 1) % n, (i + 1) % n
    if c[j][2] and c[k][2]: continue
    if not c[j][2] and not c[k][2] and abs((Z[j] + Z[k]) / 2 - Z[i]) < 1.1 and ang(Z[j], Z[i], Z[k]) < 5: drop.add(i); continue
    a = ang(Z[j], Z[i], Z[k])
    if not .15 < a < 3.5: continue
    m = i if not c[j][2] and not c[k][2] else j if c[k][2] else k   # beside a straight line it is the handle that gives
    best = min((ang(*[Z[q] + (d if q == m else 0) for q in (j, i, k)]) + .12 * abs(d), abs(d), d.real, d.imag) for d in [complex(x, y) for x in (-1, 0, 1) for y in (-1, 0, 1)]); Z[m] += complex(best[2], best[3])
  return [[int(z.real), int(z.imag), o] for i, (z, (_, _, o)) in enumerate(zip(Z, c)) if i not in drop]
