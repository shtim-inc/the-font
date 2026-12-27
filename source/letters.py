"""The letters, drawn from a few points each (letters.txt, read by pen.py). Bold is the same drawing with a wider pen (heavy.py).
Run by itself it writes letters.json and letters-bold.json, {letter: contours of [x, y, on-curve]} in whole units."""
import sys, os, re, json; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import pen, heavy
def leg(c, h=44, tip=-38, l=-106, r=84): return f'{c+h},858 >-117 ~ @-90 {c+8},690 ~ @-90 {c+r},375 ~ <-116 {c+tip},-84 >90 ~ @90 {c+l},530 ~ <65 {c-h},858'   # the wavy leg of a dalet, he, zayin, chet: from under the roof at c, half as wide as h there
def pe(k): return [[tuple(complex(z.real + 60 * max(0, min(1, (z.real - 540) / 60)), z.imag) for z in s) for s in q] for q in k]   # pe and final pe a little wider inside, room for the dagesh
def letters(path=D + '/letters.txt'):
  L = {}
  for t in open(path, encoding='utf8'):
    if t.startswith('#') or not t.strip(): continue
    c, d = t.split(None, 1); L.setdefault(c, []).append(pen.draw(re.sub(r'LEG\(([^)]*)\)', lambda m: leg(*map(float, m[1].split(','))), d)))
  return {c: pe(k) if c in 'פף' else k for c, k in L.items()}
def bold(c, cs):   # a shin drawn a little wider so its heads stay apart; the loose leg of a he and a kuf kept well clear of the roof; roof and base stay level with Regular's
  if c == 'ש': cs = [[tuple(complex(z.real * 1.04, z.imag) for z in s) for s in k] for k in cs]
  if c == 'מ':   # the opening between the leg and the base stays open
    g = {266 + 0j: 340 + 0j, 407 + 268j: 481 + 268j}; assert all(any(abs(z - k) < .1 for q in cs for s in q for z in s) for k in g); cs = [[tuple(next((v for k, v in g.items() if abs(z - k) < .1), z) for z in s) for s in q] for q in cs]
  r, _ = heavy.heavier(cs, 50 if c != 'ש' else 30, 40); f = lambda z: complex(z.real, z.imag - 40 * max(-1, min(1, 2 * z.imag / 1128 - 1))); r = [[tuple(f(z) for z in s) for s in k] for k in r]
  if c in 'הק':
    ys = lambda k: [z.imag for s in k for z in s]; q = min(r, key=lambda k: max(ys(k))); t, b = max(ys(q)), min(ys(q)); w = 858 - 40 - 120
    e = 45 if c == 'ק' else 0   # and from its arm
    r = [[tuple(complex(z.real - e, b + (z.imag - b) * (w - b) / (t - b)) for z in s) for s in k] if k is q else k for k in r]
  if c == 'ז':   # the stem stays in the middle of the roof: the roof's upright right end moves to suit
    Z = {z for k in r for s in k for z in (s[0], s[-1])}; X = max(z.real for z in Z); y = min(z.imag for z in Z if z.real == X); u = sorted(z.real for z in Z if abs(z.imag - y) < 2); d = u[1] + u[-2] - u[0] - X; m = lambda z: complex(z.real + d, z.imag) if abs(z.real - X) < 1 else z; r = [[tuple(m(z) for z in s) for s in k] for k in r]
  return r
if __name__ == '__main__':
  L = letters(); pts = lambda S: [[round(x), round(y), o] for x, y, o in pen.points(S)]
  for n, g in (('letters', lambda c, k: k), ('letters-bold', bold)): json.dump({c: [pts(S) for S in g(c, k)] for c, k in L.items()}, open(n + '.json', 'w'), ensure_ascii=False)
