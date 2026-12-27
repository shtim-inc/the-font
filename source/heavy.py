"""The bold: every edge of a drawn letter moved out by dx sideways and dy up or down (the outline of the letter drawn with a small oval
nib), so a smooth edge stays smooth and a corner a corner. heavier(segments of all contours, dx, dy, tip) -> the same kind of segments."""
import math, cmath; from pen import at, d1, cross, curve
def shift(t, dx, dy): n = 1j * t / abs(t); return complex(dx * dx * n.real, dy * dy * n.imag) / math.hypot(dx * n.real, dy * n.imag)
# the outline runs clockwise with the ink on its right, so the paper is on the left: n = i * direction
def fit(P, t0, t1):   # one cubic through the ends with the given directions, nearest to the points between
  p, q = P[0], P[-1]; L = sum(abs(b - a) for a, b in zip(P, P[1:])); t0 /= abs(t0); t1 /= abs(t1); u = [0]
  for a, b in zip(P, P[1:]): u.append(u[-1] + abs(b - a) / L)
  best = None
  for _ in range(12):
    A = B = C = X = Y = 0
    for t, z in zip(u, P):
      v = 1 - t; b1, b2 = 3 * v * v * t, 3 * v * t * t; r = z - p * (v ** 3 + b1) - q * (b2 + t ** 3); a1, a2 = t0 * b1, -t1 * b2; dot = lambda m, n: (m * n.conjugate()).real
      A += dot(a1, a1); B += dot(a1, a2); C += dot(a2, a2); X += dot(a1, r); Y += dot(a2, r)
    D = A * C - B * B
    if abs(D) < 1e-9: h = k = L / 3
    else: h, k = (X * C - Y * B) / D, (A * Y - B * X) / D
    if h < .05 * L or k < .05 * L or h > 1.5 * L or k > 1.5 * L: h = min(max(h, .05 * L), 1.5 * L); k = min(max(k, .05 * L), 1.5 * L)
    c = (p, p + t0 * h, q - t1 * k, q); e = max(abs(at(c, t) - z) for t, z in zip(u, P))
    if best is None or e < best[0]: best = (e, c)
    n = []
    for t, z in zip(u, P):
      f = at(c, t) - z; g = d1(c, t); s = 6 * ((c[2] - 2 * c[1] + c[0]) * (1 - t) + (c[3] - 2 * c[2] + c[1]) * t); den = abs(g) ** 2 + (f * s.conjugate()).real; n.append(min(1, max(0, t - (f * g.conjugate()).real / den)) if abs(den) > 1e-9 else t)
    n[0], n[-1] = 0, 1; u = n
  return best
def heavier(cons, dx, dy, tip=1.5):
  out = []; worst = 0
  for S in cons:
    R = []
    for s in S:   # each piece moved, as many close points with their directions
      if len(s) == 2: t = s[1] - s[0]; o = shift(t, dx, dy); R.append([[s[0] + o, s[1] + o], [t, t], 1, s]); continue
      T = [k / 60 for k in range(61)]; V = [d1(s, t) for t in T]; R.append([[at(s, t) + shift(v, dx, dy) for t, v in zip(T, V)], V, 0, s])
    n = len(R); ext, pre = {}, {}   # the straight ends that carry a curve on to its corner
    for i in range(n):   # the joint after piece i
      a, b = R[i], R[(i + 1) % n]; ta, tb = a[1][-1], b[1][0]; turn = math.degrees(cmath.phase(tb / ta))
      if abs(turn) < 1.5: m = (a[0][-1] + b[0][0]) / 2; a[0][-1] = b[0][0] = m; continue
      if turn < 0:   # an outer corner: the edges carried on to where they meet; a very sharp one stops a little sooner
        p, q = a[0][-1], b[0][0]; k = cross(q - p, tb) / cross(ta, tb); z = p + ta * k; o = a[3][-1]; far = abs(z - o); lim = tip * math.hypot(dx, dy)
        if far > lim:
          if a[2] or b[2]:   # on the straight edge of the two, so that edge keeps its slope
            g, t = (p, z - p) if a[2] else (q, z - q); z = next((g + t * k / 400 for k in range(400, -1, -1) if abs(g + t * k / 400 - o) <= lim), g)
          else: z = o + (z - o) * lim / far
          for e, w0 in ((a, 0), (b, 1)):   # the whole edge leans over to the new point, more and more towards it, so it stays smooth
            if e[2]: e[0][0 if w0 else -1] = z; continue
            Q = e[0][::-1] if w0 else e[0]; L = [0]
            for g, h in zip(Q, Q[1:]): L.append(L[-1] + abs(h - g))
            m = z - Q[-1]; Q = [g + m * (l / L[-1]) ** 2 for g, l in zip(Q, L)]; e[0] = Q[::-1] if w0 else Q
            e[1] = [e[0][1] - e[0][0]] + [h - g for g, h in zip(e[0], e[0][2:])] + [e[0][-1] - e[0][-2]] if len(Q) > 2 else [e[0][1] - e[0][0]] * 2
        else:
          if a[2]: a[0][-1] = z
          elif abs(z - p) > 4: ext[i] = (p, z)
          else: a[0][-1] = z
          if b[2]: b[0][0] = z
          elif abs(z - q) > 4: pre[(i + 1) % n] = (z, q)
          else: b[0][0] = z
      else:   # an inner corner: both edges cut where they cross
        hit = None
        for x in range(len(a[0]) - 1, 0, -1):
          for y in range(len(b[0]) - 1):
            p, q, r, w = a[0][x - 1], a[0][x], b[0][y], b[0][y + 1]; den = cross(q - p, w - r)
            if abs(den) < 1e-9: continue
            k, l = cross(r - p, w - r) / den, cross(r - p, q - p) / den
            if -1e-9 <= k <= 1 + 1e-9 and -1e-9 <= l <= 1 + 1e-9: hit = (x, y, p + (q - p) * k); break
          if hit: break
        if not hit:   # a small notch closed by the offset: the two edges meet halfway
          p, q = a[0][-1], b[0][0]; den = cross(ta, tb); z = p + ta * (cross(q - p, tb) / den); lim = math.hypot(dx, dy)
          if abs(z - p) > lim or abs(z - q) > lim: z = (p + q) / 2
          hit = (len(a[0]) - 1, 0, z)
        x, y, z = hit; a[0][x:] = [z]; a[1][x:] = [a[1][min(x, len(a[1]) - 1)]]; b[0][:y + 1] = [z]; b[1][:y + 1] = [b[1][y]]
    for i in range(n):   # a curve that meets a straight edge smoothly leaves along it
      a, b = R[i], R[(i + 1) % n]
      if abs(math.degrees(cmath.phase(b[1][0] / a[1][-1]))) < 8 and a[2] != b[2] and i not in ext and (i + 1) % n not in pre:
        if a[2]: b[1][0] = a[0][-1] - a[0][0]
        else: a[1][-1] = b[0][-1] - b[0][0]
    con = []
    for i, (P, V, line, s) in enumerate(R):
      if i in pre: con.append(pre[i])
      if line: con.append((P[0], P[-1])); continue
      tail = [ext[i]] if i in ext else []
      P2 = [P[0]] + [p for p, q in zip(P[1:-1], P[2:]) if abs(p - P[0]) > .5 and abs(p - P[-1]) > .5] + [P[-1]]; e, c = fit(P2, V[0], V[-1])
      if e > 1.2:   # a long bent piece: two curves, joined smoothly
        m = len(P2) // 2; tm = P2[m + 1] - P2[m - 1]; e1, c1 = fit(P2[:m + 1], V[0], tm); e2, c2 = fit(P2[m:], tm, V[-1]); con += [c1, c2]; e = max(e1, e2)
      else: con.append(c)
      con += tail; worst = max(worst, e)
    out.append(con)
  return out, worst
