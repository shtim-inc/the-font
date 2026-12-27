"""compare.py: is what build.sh made (out/) the same as the files in fonts/? Every table of every file is compared, but for the time stamps in 'head'."""
import glob, os, sys
from fontTools.ttLib import TTFont
D = os.path.dirname(os.path.abspath(__file__)); bad = 0
def tables(p):
  f = TTFont(p); r = {t: f.reader[t] for t in f.reader.keys()} if not f.flavor else {t: f.getTableData(t) for t in f.keys() if t != 'GlyphOrder'}
  r['head'] = r['head'][:8] + bytes(4) + r['head'][12:20] + bytes(16) + r['head'][36:]; return r
for p in sorted(glob.glob(D + '/../fonts/*/*')):
  n = os.path.basename(p); a, b = tables(p), tables(f'{D}/out/{n}'); d = sorted(t for t in {*a, *b} if a.get(t) != b.get(t)); bad += bool(d); print(n, 'different: ' + ', '.join(d) if d else 'the same')
sys.exit(1 if bad else 0)
