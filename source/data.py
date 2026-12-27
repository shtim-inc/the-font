"""What stands beside what in 872,525 different Hebrew words: data/letters.txt (a letter with its marks, how often it is met), data/pairs.txt (a letter, then
every one found to its left) and data/threes.txt (two letters, then every one found to their left; only where the middle one is narrow and the outer two carry marks)."""
import os, collections, build
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', ''); NARROW = set('וזיןנג'); JOIN = '\u034f\u200c\u200d'
SIGNS = {chr(v) for v in build.SIGN.values()}; MARKS = {chr(v) for v in build.CP.values()} | set(JOIN)
def split(w):   # a word -> its letters, each with its marks
  o = []; cur = False
  for ch in w:
    if ch in build.NAME or ch in SIGNS: cur = ch in build.NAME; o.append(ch)
    elif ch in MARKS and cur: o[-1] += ch
  return o
def write(words):   # {word: how often}
  one = collections.Counter(); two = collections.defaultdict(set); three = collections.defaultdict(set); os.makedirs(D, exist_ok=True)
  for w, k in words.items():
    o = split(w)
    for t in o: one[t] += k
    for a, b in zip(o, o[1:]): two[a].add(b)
    for a, b, c in zip(o, o[1:], o[2:]):
      if b[0] in NARROW and len(a) > 1 and len(c) > 1: three[a + ' ' + b].add(c)
  save = lambda n, L: open(D + n, 'w', encoding='utf8').write('\n'.join(L) + '\n')
  save('letters.txt', [f'{t} {k}' for t, k in sorted(one.items())])
  for n, d in (('pairs.txt', two), ('threes.txt', three)): save(n, [a + ' ' + ' '.join(sorted(b)) for a, b in sorted(d.items())])
def rows(n): return [l.split() for l in open(D + n, encoding='utf8') if l.strip()]
def letters(): return {t: int(k) for t, k in rows('letters.txt')}
def pairs(): return [(r[0], b) for r in rows('pairs.txt') for b in r[1:]]
def threes(): return [(r[0], r[1], c) for r in rows('threes.txt') for c in r[2:]]
