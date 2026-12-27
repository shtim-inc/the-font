"""compare.py: is what build.sh made (out/) the same as the files in fonts/? Every table of every file is compared, but for the time stamps in 'head'.
Where letters differ, it says which and by how much. 2048 units are the size of the type; a difference of 1 is rounding, which can change from one computer to another."""
import glob, os, sys
from fontTools.ttLib import TTFont
D = os.path.dirname(os.path.abspath(__file__)); bad = 0
def tables(p):
  f = TTFont(p); r = {t: f.reader[t] for t in f.reader.keys()} if not f.flavor else {t: f.getTableData(t) for t in f.keys() if t != 'GlyphOrder'}
  r['head'] = r['head'][:8] + bytes(4) + r['head'][12:20] + bytes(16) + r['head'][36:]; return r
def letters(p, q):
  """(letters moved by 1 at most, letters changed by more: name and how far, or 'redrawn' when the points themselves are others)"""
  f, g = TTFont(p), TTFont(q); a, b = f['glyf'], g['glyf']; small, more = [], []
  for n in sorted({*a.keys(), *b.keys()}):
    if n not in a.keys() or n not in b.keys(): more.append(f'{n} (new)' if n in b.keys() else f'{n} (gone)'); continue
    if a[n] == b[n]: continue
    x, y = a[n].getCoordinates(a)[0], b[n].getCoordinates(b)[0]
    if len(x) != len(y): more.append(f'{n} (redrawn)'); continue
    m = max((max(abs(s[0] - t[0]), abs(s[1] - t[1])) for s, t in zip(x, y)), default=0); (small if m <= 1 else more).append(n if m <= 1 else f'{n} ({m})')
  return small, more
for p in sorted(glob.glob(D + '/../fonts/*/*')):
  n = os.path.basename(p); q = f'{D}/out/{n}'; a, b = tables(p), tables(q); d = sorted(t for t in {*a, *b} if a.get(t) != b.get(t))
  if not d: print(n, 'the same'); continue
  small, more = letters(p, q); other = [t for t in d if t not in ('glyf', 'loca')]
  if not more and not other: print(n, f'the same but for rounding: {len(small)} glyphs moved by 1 unit'); continue
  bad += 1; print(n, 'different:', '; '.join(filter(None, [', '.join(other), more and f'{len(more)} glyphs: ' + ', '.join(more[:40]) + (' ...' if len(more) > 40 else ''), small and f'{len(small)} glyphs moved by 1 unit'])))
sys.exit(1 if bad else 0)
