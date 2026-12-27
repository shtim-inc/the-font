"""center.py font.ttf: from the finished file, how far each vowel's middle stands from its place under the letter (its foot, or the line of its dagesh), for every letter with every vowel,
alone and with each taam and the meteg, and for every letter with marks found in the texts (with how often it is met)."""
import sys, collections, unicodedata, uharfbuzz as hb, build, data, shapely
from fontTools.ttLib import TTFont
path = sys.argv[1]; F = TTFont(path); gl = F['glyf']; order = F.getGlyphOrder(); H = hb.Font(hb.Face(hb.Blob.from_file_path(path))); NAME = build.NAME; VC = {chr(build.CP[v]): v for v in build.V}; VS = set(build.V) | {v + '.k' for v in build.V}
gs = F.getGlyphSet(); import check_shape as cs; cs.init(F); MID = {}
# the place, measured here in the finished file and not taken from build.py: on the foot of a one-legged letter (the middle of its lowest edge); in line with the dagesh that this file draws in the letter;
# or else a share of the letter's body from its left end, the middle where nothing is said
FOOT = 'דוזר'; LINE = 'בהטךכלמסקת'; WANT = dict(ג=.55)
def place(c, names): return MID[c]
def comps(n, x=0):
  g = gl[n]
  if not g.isComposite(): return [(n, x)]
  return [q for k in g.components for q in ([(k.glyphName, x + k.x)] if k.glyphName in VS or not gl[k.glyphName].isComposite() else comps(k.glyphName, x + k.x))]
def offset(t, tg=False):   # -> [offset of each vowel], the letter's own origin at 0
  b = hb.Buffer(); b.add_str(t); b.direction = 'rtl'; b.script = 'Hebr'; hb.shape(H, b, {'ss06': tg, 'kern': False}); x = 0; o = []; base = None
  for i, p in zip(b.glyph_infos, b.glyph_positions):
    n = order[i.codepoint]
    for m, dx in comps(n, x + p.x_offset):
      if m in VS: a = cs.shape(m).bounds; o.append(((a[0] + a[2]) / 2 + dx, m))
    if p.x_advance: base = x
    x += p.x_advance
  return [(v - base - place(t[0], [m for _, m in o]), m) for v, m in o]
def dagesh(c, d):   # the middle of the dot (or chazak) this file draws in the letter
  b = hb.Buffer(); b.add_str(c + d); b.direction = 'rtl'; b.script = 'Hebr'; hb.shape(H, b, {'kern': False}); n = order[b.glyph_infos[0].codepoint]
  k = [k for k in gl[n].components if k.glyphName.startswith('dagesh')][0]; a = cs.shape(k.glyphName).bounds; return k.x + (a[0] + a[2]) / 2
for c, n in NAME.items():
  s = cs.shape(n); b = s.intersection(shapely.box(-99, -130, 3000, 1128)).bounds; q = s.intersection(shapely.box(-99, s.bounds[1] - 9, 3000, s.bounds[1] + 30)).bounds
  MID[c] = (q[0] + q[2]) / 2 if c in FOOT else dagesh(c, '\u05bc') if c in LINE else b[0] + WANT.get(c, .5) * (b[2] - b[0])
far = {c: round(dagesh(c, '\u05c9') - MID[c], 1) for c in LINE}; print(path, 'chazak and dagesh in one line:', all(abs(x) <= 1.5 for x in far.values()), far)
W=data.letters()
ACC=['']+[chr(build.CP[n]) for n in ['meteg']+build.MK.LOW]
# 1. every letter x vowel x taam
grid={}
for tg in (False,True):
  for c in NAME:
    for v in VC:
      for a in ACC:
        for d in ('',)+(('\u05bc','\u05c9') if c in LINE+FOOT and a=='' else ()): grid[c,v,d+a,tg]=offset(c+d+v+a,tg)
tot=len(grid); bad=collections.defaultdict(list); mx=0; miss=0
for (c,v,a,tg),o in grid.items():
  if len(o)!=1: miss+=1; continue
  if abs(o[0][0])>3: bad[c].append((round(o[0][0]),VC[v],' '.join(unicodedata.name(x,'%04X'%ord(x))[13:] for x in a),tg))
print(path,'grid',tot,'vowel not found',miss,'off by >3 units:',{c:len(b) for c,b in bad.items()},'max elsewhere',max(abs(o[0][0]) for (c,*_),o in grid.items() if c not in bad and len(o)==1))
S=lambda c:{VC[v]:(round(grid[c,v,'',False][0][0]),sorted({round(grid[c,v,a,False][0][0]) for a in ACC[1:]})) for v in VC}
for c in bad: print(' ',c,S(c))
# 2. what is in the texts
n=collections.Counter(); far=collections.Counter(); ex=collections.defaultdict(collections.Counter)
for t,k in W.items():
  vs=[x for x in t if x in VC]
  if not vs: continue
  o=offset(t)
  if len(vs)==1 and o: x=o[0][0]
  elif o: x=min((q[0] for q in o),key=abs) if len(vs)>2 else (o[0][0] if abs(o[0][0])<3 else (o[0][0]+o[-1][0])/2)
  else: print('none',t); continue
  n['all']+=k; 
  if abs(x)<=3: n['mid']+=k
  else: far[t[0]]+=k; ex[t[0]][VC[vs[0]],round(x),len(vs)]+=k
print('  in the texts: letters with a vowel',n['all'],'exactly in place',n['mid'],'%.3f%%'%(100*n['mid']/n['all']),dict(far))
for c in ex: print('   ',c,ex[c].most_common(9))
