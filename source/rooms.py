"""Which neighbours need a look: the pairs of data/pairs.txt, read the way the font will put them together -> run/units.pkl. solve.py then gives room
wherever the marks of two letters side by side would come too near."""
import pickle, collections
import build, data
CP = {v: k for k, v in build.CP.items()}; IN = {'dagesh', 'dageshxazaq', 'shindot', 'sindot', 'xolam', 'xolamxfv'}; BL = set(build.BELOW); AB = set(build.ABOVE); KAF = {'sheva', 'qamats', 'shevana', 'qamatsqatan'}
SG = {chr(v): k for k, v in build.SIGN.items()}
def units(f, w, miss=None):
  """a word -> [(base glyph, marks below, marks above)] from right to left"""
  o = []; cur = None
  for ch in w:
    if ch in build.NAME: cur = [ch, []]; o.append(cur)
    elif ch in SG: cur = None; o.append([ch, None])
    elif ord(ch) in CP and cur: cur[1].append(CP[ord(ch)])
  r = []
  for c, m in o:
    if m is None: r.append((SG[c], (), ())); continue
    ins = [x for x in m if x in IN]; be = [x for x in m if x in BL]; ab = [x for x in m if x in AB]; k = ''
    if c == 'ך':
      for x in be:
        if x in KAF: k = x; be.remove(x); break
    pick = lambda S: next((x for x in ins if x in S), ''); q = pick(('shindot', 'sindot')) if c == 'ש' else ''; d = pick(('dagesh', 'dageshxazaq')); h = pick(('xolam', 'xolamxfv') if c == 'ו' else ('xolam', 'xolamxfv')); h = h if c == 'ו' else 'xolam' if h else ''
    b = '_'.join([build.NAME[c]] + [z for z in (k, q, d, h) if z]); r.append((b, key(f.C, be, miss), key(f.A, ab, miss)))
  return r
def key(C, m, miss):
  if not m: return ()
  s = tuple(sorted(m)); K = index(C).get(s)
  if K is None and miss is not None: miss[tuple(m)] += 1
  return K or key(C, m[:-1], None)
def build_key(f, ab): return key(f.A, tuple('tsinor' if n == 'zarqahlp' else n for n in ab), None)
IDX = {}
def index(C):
  if id(C) not in IDX: IDX[id(C)] = {tuple(sorted(k)): k for k in C}
  return IDX[id(C)]
if __name__ == '__main__':
  miss = collections.Counter(); f = pickle.load(open('run/Regular.pkl', 'rb')); L = {t: units(f, t, miss)[0] for t in data.letters()}; P = {(L[a], L[b]) for a, b in data.pairs()}
  P |= {(a, (b, e, build_key(f, ab))) for a, (b, e, ab) in P if 'zarqahlp' in ab}   # at a word's end U+0598 is set as a zarka
  print(len(set(L.values())), 'letters with marks', len(P), 'pairs', sum(miss.values()), 'missed', miss.most_common(40))
  pickle.dump(sorted(P), open('run/units.pkl', 'wb'))
