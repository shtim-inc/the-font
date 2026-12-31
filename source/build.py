"""The Font by Shtim built from its own drawings: letters.txt (letters), marks.py (nekudot, taamim, signs), tags() here (taggim), and places
worked out from those outlines alone. Latin letters, digits and the like come from latin.py.
How a word is put together:
  1. a letter with what belongs to it (dagesh or chazak, shin or sin dot, cholam; a final kaf with its shva or kamatz) becomes one glyph;
  2. the marks under a letter become one glyph, their order from right to left fixed, the white between them always the same;
  3. so do the marks above it;
  4. each of the two hangs on its letter by one anchor, found by trying places from the letter's middle outwards until it stands clear;
  5. where two neighbours' marks would still meet, that pair of letters gets a little more room (solve.py, for every pair of letters found side by side in the texts).
cache.py works all this out once and keeps it; solve.py and make.py go on from there."""
import sys, os, json, math, itertools, unicodedata
from shapely.geometry import Polygon, MultiPolygon; from shapely.ops import unary_union; from shapely import affinity, prepare, distance
import numpy as np, shapely
import letters as LET, pen, marks as MK, look, spacing
H = 'אבגדהוזחטיךכלםמןנסעףפץצקרשת'; NAME = dict(zip(H, 'alef bet gimel dalet he vav zayin xet tet yod finalkaf kaf lamed finalmem mem finalnun nun samekh ayin finalpe pe finaltsadi tsadi qof resh shin tav'.split()))
SB = 80                                   # white kept in a letter's own width on each side; the pairs carry the rest
SET = {'Regular': dict(near=160, target=246, clear=112, own=108, inside=112, rise=204, space=660, tag=(32, 70, 134, 147, 1483)),
       'Bold':    dict(near=160, target=254, clear=112, own=104, inside=92, rise=248, space=660, tag=(40, 80, 142, 153, 1539))}
V = 'sheva xatafsegol xatafpatax xatafqamats xiriq tsere segol patax qamats qubuts qamatsqatan shevana'.split()
CP = dict(sheva=0x5B0, xatafsegol=0x5B1, xatafpatax=0x5B2, xatafqamats=0x5B3, xiriq=0x5B4, tsere=0x5B5, segol=0x5B6, patax=0x5B7, qamats=0x5B8, xolam=0x5B9, xolamxfv=0x5BA, qubuts=0x5BB, dagesh=0x5BC, meteg=0x5BD,
  rafe=0x5BF, shindot=0x5C1, sindot=0x5C2, upperdot=0x5C4, lowerdot=0x5C5, qamatsqatan=0x5C7, shevana=0x5C8, dageshxazaq=0x5C9, atnax=0x591, segolta=0x592, shalshelet=0x593, zaqefqatan=0x594, zaqefgadol=0x595, tipxa=0x596,
  revia=0x597, zarqahlp=0x598, pashta=0x599, yetiv=0x59A, tevir=0x59B, gereshacc=0x59C, gereshmuqdam=0x59D, gershayimacc=0x59E, qarneypara=0x59F, telishagedola=0x5A0, pazer=0x5A1, atnaxhafukh=0x5A2, munax=0x5A3, mahapakh=0x5A4,
  merkha=0x5A5, merkhakefula=0x5A6, darga=0x5A7, qadma=0x5A8, telishaqetana=0x5A9, yeraxbenyomo=0x5AA, ole=0x5AB, iluy=0x5AC, dexi=0x5AD, tsinor=0x5AE, masoracircle=0x5AF, jsvarika=0xFB1E, dotnosp=0x307, dieresisnosp=0x308, ringnosp=0x30A)
SIGN = dict(maqaf=0x5BE, paseq=0x5C0, sofpasuq=0x5C3, gereshpunc=0x5F3, gershayimpunc=0x5F4, hebrewplussign=0xFB29, period=0x2E, colon=0x3A, comma=0x2C, semicolon=0x3B, hyphen=0x2D, exclam=0x21, question=0x3F, quotesingle=0x27, quotedbl=0x22)
INSIDE = ['dagesh', 'dageshxazaq', 'shindot', 'sindot', 'xolam', 'xolamxfv']; BELOW = V + ['meteg', 'lowerdot'] + MK.LOW; ABOVE = MK.HIGH
FOOT = 'דוזר'      # letters that stand on one leg: the vowels are centred on its foot, where the leg meets the bottom
LINE = dict(ב=.5, ה=.5, ט=.5, ך=.44, כ=.5, ל=.43, מ=.5, ם=.5, ס=.5, ק=.55)   # dagesh and vowel in one line, at this share of the letter's body from its left end; in ת the line is where its dagesh stands
AT = {**LINE, 'ג': .55}   # the vowels' place under the letters whose weight isn't in their middle; under every other letter the middle
FIRST = ['yetiv', 'dexi']                 # these stand to the right of the vowel, every other taam and the meteg to its left
LEFT = {'pashta', 'segolta', 'tsinor', 'telishaqetana'}; RIGHT = {'telishagedola', 'gereshmuqdam'}   # taamim said by their place: at the end of the word, or at its beginning (U+0598, zarqahlp, stands over the middle of its letter; on a word's last letter it is a zarka typed with the other code, and make.py turns it into tsinor)
PAIR = [('patax', 'xiriq'), ('qamats', 'xiriq'), ('patax', 'sheva'), ('qamats', 'sheva'), ('sheva', 'xiriq')]
ODD = [tuple(x.split()) for x in '''qamats qamats qamats qamats/qamats qamats qamats/qamats qamats qamats qamats qamats qamats/sheva sheva sheva/patax qamats meteg/dexi segol munax/segol segol sheva tipxa atnax
qamats qamats qamats qamats qamats/patax qamats atnax/dexi munax/segol segol meteg/xiriq xiriq tsere/qamats qamats sheva/patax patax patax/xatafpatax xatafpatax xatafpatax/patax patax xiriq/patax qamats xatafpatax merkhakefula
tsere sheva qubuts/patax xatafpatax xatafsegol meteg mahapakh/segol segol xatafsegol/munax darga tevir/patax qamats merkhakefula/patax patax qamats qamats merkha merkhakefula/segol xatafsegol meteg atnax
xatafsegol xatafsegol sheva sheva meteg atnax/tsere sheva tipxa/tsere sheva xiriq xiriq xiriq mahapakh yeraxbenyomo/qamats sheva sheva meteg/qamats sheva sheva sheva meteg/patax sheva sheva meteg meteg munax/qamats xiriq sheva/patax patax qamats'''.replace('\n', '/').split('/')]   # slips found in the texts (too many signs on one letter): drawn side by side all the same
def shp(cs):   # outline -> shape
  P = [look.flat(c) for c in cs if len(c) > 2]; s = [Polygon(p).buffer(0) for p in P if look.area(p) < 0]; h = [Polygon(p).buffer(0) for p in P if look.area(p) > 0]
  g = unary_union(s); return g.difference(unary_union(h)) if h else g
sh = affinity.translate
GX = np.arange(-2400, 3600, 6)
def many(g, xs, ys):   # one shape at many places
  c = shapely.get_coordinates(g); n = len(c); T = np.empty(len(xs), object)
  xy = np.concatenate([np.repeat(xs, n)[:, None] + np.tile(c[:, 0], len(xs))[:, None], np.repeat(ys, n)[:, None] + np.tile(c[:, 1], len(xs))[:, None]], 1)
  return shapely.set_coordinates(np.array([g] * len(xs)), xy)
class Font:
  def __init__(self, style):
    self.style = style; self.p = SET[style]; self.M = MK.draw(style); self.w = MK.W[style]; self.S = {n: shp(c) for n, c in self.M.items()}
    L = LET.letters(); pts = lambda S: pen.points(S); self.L = {}
    for c, k in L.items():
      cs = [pts(S) for S in (LET.bold(c, k) if style == 'Bold' else k)]; x = min(p[0] for q in cs for p in look.flat(q)); self.L[c] = [pen.snap([[p[0] - x + SB, p[1], p[2]] for p in q]) for q in cs]
    self.SL = {c: shp(k) for c, k in self.L.items()}; self.W = {c: round(s.bounds[2]) for c, s in self.SL.items()}   # W: the letter's right-hand ink edge (its left one is SB)
    self.adv = {c: w + SB for c, w in self.W.items()}
    self.mid = {}                         # where the vowels under each letter are centred: on its foot, or at a share (AT) of its body, from its outermost ink to its outermost ink between foot and roof (a lamed without its mast's flag)
    for c, s in self.SL.items():
      b = s.intersection(shapely.box(-99, -130, 3000, 1128)).bounds; q = s.intersection(shapely.box(-99, s.bounds[1] - 9, 3000, s.bounds[1] + 30)).bounds
      self.mid[c] = round((q[0] + q[2]) / 2 if c in FOOT else b[0] + AT.get(c, .5) * (b[2] - b[0]))
    self.inside(); self.mid['ת'] = self.dag['ת'][0]; self.bases(); self.below(); self.above(); self.tags()
  # --- what belongs to a letter -------------------------------------------------------------------------------------------------
  def inside(self):
    """the place of the dagesh: near the middle of the letter's white, as far from its strokes as it can be without wandering"""
    self.dag = {}; D = self.S['dagesh']; r = self.w['D'] / 2; dia = self.w['dia']
    for c in H:
      s = self.SL[c]; W = self.W[c]; prepare(s); pref = {'ל': (SB + 640, 480), 'ש': (SB + 930, 470), 'ם': None}.get(c)
      open_left = c in 'וזיגנדרךןצץט' ; x0 = SB + (r if c in 'וזיגנ' else r); best = None
      if self.style == 'Bold' and c == 'ש': pref = (SB + 1050, 470)
      px, py = pref or ((SB + W) / 2, 548 if c not in 'ךףץןק' else 520)
      if c in 'וזיגנ': px, py = SB + r - 10, 470 if c in 'גנ' else 480 if c == 'ו' else 440
      X, Y = [q.ravel() for q in np.meshgrid(np.arange(int(SB - (150 if c in 'זי' else 40) + r), int(W - r), 10), np.arange(380 if c in 'זי' else 580 if c == 'ש' else 460 if c == 'ף' else 200, 800, 10))]; good = self.p['inside']
      G = np.minimum(shapely.distance(s, shapely.points(X, Y)) - r, 128 if self.style == 'Regular' else 108); K = G - (abs(X - px) + abs(Y - py)) * np.where(G >= good, .22, .026) + np.where(G >= good, 60, 0)
      i = int(K.argmax()); best = (0, int(X[i]), int(Y[i]), float(G[i]))
      if c in LINE:
        x = self.mid[c]; Y = np.arange(200, 800, 5); G = shapely.distance(s, shapely.points(np.full(len(Y), x), Y)) - r; i = int((np.minimum(G, 128 if self.style == 'Regular' else 108) - abs(Y - py) * .026).argmax()); best = (0, x, int(Y[i]), float(G[i]))
      _, x, y, g = best; self.dag[c] = (x, y, round(g))
    self.fit = {}; free = lambda c, n, k, x, y: distance(self.SL[c], sh(affinity.scale(self.S[n], k, k, origin=(0, 0)), x, y))
    if self.style == 'Regular': small = {'ז': (.9, .8), 'י': (.9, .8)}
    else: small = {'ז': (.88, .78), 'י': (.88, .78)}
    for c, (kd, kc) in small.items():   # a thin letter's dagesh stands close beside its stem, a little smaller, so that it stays under the roof as far as it can
      y = self.dag[c][1]; x = next(x for x in range(400, -100, -1) if free(c, 'dagesh', kd, x, y) >= 84 and free(c, 'dageshxazaq', kc, x, y) >= 60); self.dag[c] = (x, y, round(free(c, 'dagesh', kd, x, y)))
    for c, (x, y, g) in self.dag.items():   # a chazak keeps to the same middle; in a narrow place both are drawn a little smaller, the chazak never lighter than the dot
      for n in ('dagesh', 'dageshxazaq'):
        if c in small: self.fit[c, n] = small[c][n != 'dagesh']; continue
        k = 1.0; lim = 74 if self.style == 'Regular' or c == 'ף' else 60
        while k > .72 and distance(self.SL[c], sh(affinity.scale(self.S[n], k, k, origin=(0, 0)), x, y)) < lim: k -= .02
        self.fit[c, n] = round(k, 2)
      kd, kc = self.fit[c, 'dagesh'], self.fit[c, 'dageshxazaq']; need = math.sqrt(1.25 * self.S['dagesh'].area / self.S['dageshxazaq'].area) * kd
      if kc < need: self.fit[c, 'dageshxazaq'] = round(need, 2)
  def scaled(self, n, k): return [[[x * k, y * k, o] for x, y, o in c] for c in self.M[n]]
  def bases(self):
    """{glyph name: dict(letter, parts [(glyph, dx, dy)], shape)}: every letter with every set of its own marks"""
    p = self.p; dot = self.S['xolam']; hi = self.w['high']; r = self.w['D'] / 2; self.B = {}; self.small = {}
    # shin and sin dots over the outer heads, cholam over the left-hand end
    s = self.SL['ש']; self.sx = {'shindot': self.W['ש'] - (184 if self.style == 'Regular' else 200), 'sindot': SB + 190 if self.style == 'Regular' else SB + 210}
    for c in H:
      ds = ['', 'dagesh', 'dageshxazaq']; ss = ['', 'shindot', 'sindot'] if c == 'ש' else ['']; hs = ['', 'xolam'] + (['xolamxfv'] if c == 'ו' else []); ks = ['', 'sheva', 'qamats', 'shevana', 'qamatsqatan'] if c == 'ך' else ['']
      for d, q, h, k in itertools.product(ds, ss, hs, ks):
        parts = [(NAME[c], 0, 0)]; S = [self.SL[c]]; hot = []
        if d:
          x, y, _ = self.dag[c]; f = self.fit[c, d]; n = d if f == 1 else f'{d}.{int(f * 100)}'
          if f != 1: self.small[n] = (d, f)
          if k: x, y = max(((q, z) for q in [x] for z in range(480, 800, 6)), key=lambda t: min(distance(self.SL[c], sh(affinity.scale(self.S[d], f, f, origin=(0, 0)), *t)), 84) + t[1] * .02 + t[0] * .002)   # a final kaf with a dagesh and a vowel: the dot moves up, the vowel stands under it
          parts.append((n, x, y)); S.append(sh(affinity.scale(self.S[d], f, f, origin=(0, 0)), x, y))
        if k:
          t = self.S[k]; b = t.bounds; best = None; have = unary_union(S)
          X, Y = [q.ravel() for q in np.meshgrid(np.arange(round(self.mid[c] - (b[0] + b[2]) / 2) - 200, int(self.W[c]), 10), np.arange(-60, 760, 14))]; prepare(have); G = shapely.distance(have, many(t, X, Y))
          Z = np.maximum(0, 84 - G) * 6 + abs(X + (b[0] + b[2]) / 2 - self.mid[c]) * 6 + abs(Y + (b[1] + b[3]) / 2 - (180 if d else 440)) * .5 + np.where(G < 60, 1e4, 0); i = int(Z.argmin()); best = (0, int(X[i]), int(Y[i]))
          _, x, y = best; parts.append((k, x, y)); S.append(sh(t, x, y))
        if q: parts.append((q, self.sx[q], 0)); S.append(sh(dot, self.sx[q], 0)); hot.append(S[-1])
        if h:
          if c == 'ו' and h == 'xolam': x = SB + (self.W[c] - SB) * .5 - 8
          elif c == 'ל': x = next(x for x in range(SB + 300, -400, -2) if distance(self.SL[c], sh(dot, x, 0)) >= 90)   # to the left of the mast, close beside it
          else:
            x = SB + 44
            if q == 'sindot': x = self.sx[q] - 2 * r - p['own']
          parts.append((h, round(x), 0)); S.append(sh(dot, round(x), 0)); hot.append(S[-1])
        name = '_'.join([NAME[c]] + [z for z in (k, q, d, h) if z]); self.B[name] = dict(c=c, parts=parts, set=[z for z in (k, q, d, h) if z], ink=unary_union(S), hot=unary_union(hot) if hot else None, letter=self.SL[c])
  # --- marks of one letter as one glyph -------------------------------------------------------------------------------------------
  def row(self, names, S, G):   # from right to left, the same white between any two: parts and shape, the middle at 0
    out = [(names[0], 0)]; have = S[names[0]]
    for n in names[1:]:
      x = -900
      lo, hi = -2200, 0
      for _ in range(16):
        m = (lo + hi) / 2
        if distance(have, sh(S[n], m, 0)) >= G and sh(S[n], m, 0).bounds[2] < have.bounds[2]: lo = m
        else: hi = m
      x = math.floor(lo); out.append((n, x)); have = unary_union([have, sh(S[n], x, 0)])
    return out, have
  def below(self):
    P = [n for n in MK.LOW]; vs = V; C = set((n,) for n in BELOW); acc = ['meteg'] + P
    for v in vs + PAIR:
      v = (v,) if isinstance(v, str) else v; C.add(v)
      for a in acc:
        C.add((a,) + v if a in FIRST else v + (a,))
        if a != 'meteg': C.add((a,) + v + ('meteg',) if a in FIRST else v + ('meteg', a))
    for a in P: C.add((a, 'meteg') if a in FIRST else ('meteg', a))
    for a, b in itertools.combinations(P, 2):   # two taamim on one letter: a rare word with a double cantillation
      if a not in FIRST and b not in FIRST and {a, b} & {'munax', 'merkha', 'tipxa', 'atnax', 'mahapakh'}: [C.add(v + (a, b)) for v in ((), ('patax',), ('qamats',), ('segol',), ('tsere',), ('xiriq',), ('sheva',))]
    for v in vs: C.add((v, 'lowerdot'))
    for a, b in itertools.combinations_with_replacement(vs, 2):
      if (b, a) not in C: C.add((a, b))   # two vowels under one letter: a word with two readings, or a slip in a text
    C |= set(ODD); self.C = {}
    for names in sorted(C, key=lambda t: (len(t), t)):
      row, S = self.row(names, self.S, self.p['own'] + (26 if len(names) < 3 else -4)); b = S.bounds; vv = [sh(self.S[n], x, 0).bounds for n, x in row if n in V]
      if not vv and names[0] in FIRST and len(names) > 1: vv = [sh(self.S[n], x, 0).bounds for n, x in row[1:]]; b = unary_union([shapely.box(*q) for q in vv]).bounds   # a dechi or yetiv beside a meteg: the meteg stands in the middle
      elif vv: b = vv[0] if tuple(n for n in names if n in V) in PAIR else unary_union([shapely.box(*q) for q in vv]).bounds   # the vowel stands in the middle and a taam beside it; of a pair the first (the second is the vowel of a missing letter)
      m = round((b[0] + b[2]) / 2); self.C[names] = dict(parts=[(n, x - m, 0) for n, x in row], ink=sh(S, -m, 0))
    # places: from under the middle of the letter outwards
    self.under = {}; T = {n: many(self.S[n], GX, GX * 0) for n in BELOW}
    for c in H:
      s = self.SL[c]; cx = self.mid[c]
      prepare(s); zone = s.intersection(Polygon([(-99, -900), (3000, -900), (3000, 300), (-99, 300)]))
      far = {n: shapely.distance(zone, T[n]) for n in BELOW}; need = 60 if c == 'ק' and self.style == 'Bold' else 84 if c in 'ךןףץק' else 88
      for names, k in self.C.items():
        t = k['ink'].bounds; go = max(cx + self.beside(names[0]), self.W[c] - t[2]) if len(names) == 1 and names[0] in FIRST else cx   # with no vowel to stand beside, a dechi or yetiv still stands to the right, at the letter's edge; in the middle it would read as a tarcha or a mahpakh
        X = np.arange(cx - 900, cx + 901, 4); D = np.min([np.interp(X + dx, GX, far[n]) for n, dx, _ in k['parts']], 0)
        Z = (X - go) ** 2 + np.where(D < need, 1e9 + (need - D) * 1e8, 0); self.under[c, names] = int(X[Z.argmin()])
    # a kuf's leg reaches down among the marks: where vowel and taam don't both fit beside it, the vowel stays in the middle and what follows it goes to the leg's other side
    self.Q = {}; c = 'ק'; s = self.SL[c]; need = 84; cx = self.mid[c]; prepare(s); D = {n: shapely.distance(s, T[n]) for n in BELOW}
    for names, k in self.C.items():
      i = next((i for i, n in enumerate(names) if n in V), None); vv = tuple(n for n in names if n in V)
      if i is None or not (len(vv) == 1) or i == len(names) - 1 or abs(self.under[c, names] - cx) <= 12: continue
      head = names[:i + 1]; hu = self.under[c, head]; tail = names[i + 1:]; row, S = self.row(tail, self.S, self.p['own'] + 26); b = S.bounds
      if hu > cx + 60 and abs(self.under[c, names] - hu) < 60: continue
      x = next(x for x in range(200, -900, -2) if all(np.interp(x + dx, GX, D[n]) >= need for n, dx in row) and x + b[0] < 140)
      self.Q[names] = dict(parts=[(n, dx, 0) for n, dx, _ in self.C[head]['parts']] + [(n, dx + x - hu, 0) for n, dx in row], ink=unary_union([self.C[head]['ink'], sh(S, x - hu, 0)])); self.under[c, names] = hu
  def beside(self, n): return round(sum(affinity.translate(self.S[n], self.C[n, 'xiriq']['parts'][0][1], 0).bounds[::2]) / 2)   # how far from the vowel's middle this taam stands when the vowel is a single dot
  def marks(self, c, names): return self.Q[names] if c == 'ק' and names in self.Q else self.C[names]
  def above(self):
    C = set((n,) for n in ABOVE); order = {n: i for i, n in enumerate(['telishagedola', 'gereshmuqdam', 'pazer', 'qarneypara', 'gereshacc', 'gershayimacc', 'revia', 'zaqefqatan', 'zaqefgadol', 'shalshelet', 'iluy', 'ole', 'qadma', 'rafe', 'jsvarika', 'upperdot', 'masoracircle', 'dotnosp', 'dieresisnosp', 'ringnosp', 'zarqahlp', 'tsinor', 'segolta', 'pashta', 'telishaqetana'])}
    for a, b in itertools.combinations([n for n in ABOVE if n not in ('dotnosp', 'dieresisnosp', 'ringnosp')], 2): C.add(tuple(sorted((a, b), key=order.get)))
    C.add(('gereshmuqdam', 'revia', 'rafe')); C.add(('upperdot', 'upperdot')); C.add(('rafe', 'rafe')); C.add(('pazer', 'revia', 'zarqahlp')); C.add(('pazer', 'revia', 'tsinor')); self.A = {}
    for names in sorted(C, key=lambda t: (len(t), t)):
      row, S = self.row(names, self.S, self.p['own']); b = S.bounds; m = round((b[0] + b[2]) / 2); self.A[names] = dict(parts=[(n, x - m, 0) for n, x in row], ink=sh(S, -m, 0))
    p = self.p; r = self.w['D'] / 2; self.over = {}; done = {}; T = {n: many(self.S[n], GX, GX * 0) for n in ABOVE}
    self.overT = {}
    for bn, b, T_ in [(n, b, 0) for n, b in self.B.items()] + [(n, b, 1) for n, b in self.B.items() if b['c'] == 'ל']:   # with taggim the taamim stand higher, so beside the lamed's mast their place is another
      over = self.overT if T_ else self.over
      c = b['c']; s = (sh(b['ink'], 0, -p['rise']) if T_ else b['ink'] if b['hot'] is not None else self.SL[c]); top = s.intersection(Polygon([(-900, 1000), (3000, 1000), (3000, 2400), (-900, 2400)])); prepare(top); lo, hi = SB, self.W[c]
      cx = (lo + hi) / 2 if c != 'ל' else (SB + 500 + hi) / 2
      hot = tuple(z for z in b['set'] if z in ('shindot', 'sindot', 'xolam', 'xolamxfv')); far = None
      if (c, hot, T_) in done: [over.__setitem__((bn, names), over[done[c, hot, T_], names]) for names in self.A]; continue
      done[c, hot, T_] = bn; far = {n: shapely.distance(top, T[n]) for n in ABOVE}; need = self.p['own']
      for names, k in self.A.items():
        tb = k['ink'].bounds; left = names[-1] in LEFT; right = names[0] in RIGHT and not left; pref = lo + 122 - tb[2] if left else hi - 80 - tb[0] - 116 if right else cx
        if left and c == 'ל': pref = cx
        if left and 'xolam' in hot and c not in 'ול': pref = next(x for m, x, y in b['parts'] if m == 'xolam') + r + p['own'] + 2 - tb[0]   # a cholam keeps the letter's end, the taam stands to its right
        X = np.arange(int(pref) - 1500, int(pref) + 1501, 4); D = np.min([np.interp(X + dx, GX, far[n]) for n, dx, _ in k['parts']], 0); ov = 0 if left or right else np.maximum(0, SB - 60 - tb[0] - X) ** 2 + np.maximum(0, tb[2] + X - self.W[c] - 60) ** 2
        Z = (X - pref) ** 2 + 2.0 * ov + np.where(D < need, 1e9 + (need - D) * 1e8, 0); over[bn, names] = int(X[Z.argmin()])
  def sign(self):   # maqaf, geresh and the like, and the common stops: their ink moved to the same side white as a letter's
    self.sw = {}
    for n in SIGN:
      x = self.S[n].bounds[0]; self.M[n] = [pen.snap([[a - x + SB, b, o] for a, b, o in c]) for c in self.M[n]]; self.S[n] = shp(self.M[n]); self.sw[n] = round(self.S[n].bounds[2]) + SB
  # --- taggim ----------------------------------------------------------------------------------------------------------------------
  def tags(self):
    """three on שעטנז ג״ץ and the final nun, one on בדק חיה: thin stems with a small ball, all on the leftmost head, the first growing out of its pointed corner"""
    w, ball, fp, bp, T = self.p['tag']; r = ball / 2; self.T = {}
    def tag(x, y, X, Y):
      l = math.hypot(X - x, Y - y); ux, uy = (X - x) / l, (Y - y) / l; nx, ny = uy, -ux; h = w / 2; d = math.asin(h / r); a0 = math.atan2(-uy, -ux); n = 8; o = [[x - nx * h, y - ny * h, 1], [x + nx * h, y + ny * h, 1]]; st = (2 * math.pi - 2 * d) / n
      for i in range(n + 1):
        a = a0 + d + i * st; o.append([X + r * math.cos(a), Y + r * math.sin(a), 1])
        if i < n: a += st / 2; q = r / math.cos(st / 2); o.append([X + q * math.cos(a), Y + q * math.sin(a), 0])
      return o
    for c in 'שעטצץגזנןבדקחיה':
      P = [look.flat(q) for q in self.L[c]]; top = lambda x: max([p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for k in P for p, q in zip(k, k[1:] + k[:1]) if (p[0] > x) != (q[0] > x)] or [-999])
      x = SB + .5
      while top(x) < 1080: x += 2
      a = x
      while top(x) > 1165 or x < a + 40: x += 2
      m = max((top(a + i), a + i) for i in range(int(x - a)))[1] + 4; g = lambda x: min(top(x - w / 2), top(x + w / 2), top(x)) - 55
      def on(x):   # a foot that would step off the head's edge is drawn back onto it, or its stem would run down through the letter
        while top(x + w / 2 + 4) < 1000: x -= 1
        return x
      F = [(on(m + i * fp), m + fp + (i - 1) * bp, 0 if i == 1 else .12 * (T - 1268)) for i in range(3)] if c in 'שעטצץגזנן' else [(m, m, 0)]
      cs = [tag(x, g(x), X, T - r - d) for x, X, d in F]; assert all(1000 < g(x) for x, X, d in F), c; cs = [pen.snap(k if look.area(look.flat(k)) < 0 else k[::-1]) for k in cs]; self.T[c] = cs; self.S['tag.' + NAME[c]] = shp(cs)
  def raised(self, bn):   # a base as the taggim want it: its dots above lifted (but for the shin dot, far from the tags, and a lamed's cholam, close under its mast's flag), the tags on it
    b = self.B[bn]; up = self.p['rise']; q = [(n, x, y + (up if n in ('sindot', 'xolam', 'xolamxfv') and b['c'] != 'ל' else 0)) for n, x, y in b['parts']]
    if b['c'] in self.T: q.append(('tag.' + NAME[b['c']], 0, 0))
    return q
