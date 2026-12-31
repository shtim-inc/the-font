"""make.py Regular|Bold out.ttf [--hebrew-only] [--taggim]: puts the drawings, places and spaces together as a font file"""
import sys, pickle, itertools, collections, math, time, unicodedata
import numpy as np
from fontTools.fontBuilder import FontBuilder; from fontTools.ttLib import newTable, TTFont; from fontTools.pens.ttGlyphPen import TTGlyphPointPen; from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
import build, latin, marks as MK, look, pen
st, out = sys.argv[1:3]; HEB = '--hebrew-only' in sys.argv; TAG = '--taggim' in sys.argv; VER = '4.140'; DATE = 3881520000   # of this version, in seconds since 1904: 31 Dec 2026, so that the same drawings always give the same file
f = pickle.load(open(f'run/{st}.pkl', 'rb')); f.sign(); R = pickle.load(open(f'run/{st}-rooms.pkl', 'rb')); SB = build.SB; UP = f.p['rise']; N = build.NAME
G = collections.OrderedDict(); A = {}; cmap = {}
def put(n, cs, w): 
  p = TTGlyphPointPen(None)
  for c in cs:
    p.beginPath(); [p.addPoint((x, y), 'qcurve' if o and any(not q[2] for q in (c[i - 1],)) else 'line' if o else None) for i, (x, y, o) in enumerate(c)]; p.endPath()
  G[n] = p.glyph(); A[n] = w
def comp(n, parts, w):   # a glyph made of others
  p = TTGlyphPointPen(G)
  for m, x, y in parts: p.addComponent(m, (1, 0, 0, 1, round(x), round(y)))
  G[n] = p.glyph(); A[n] = w
box = [[[100, 0, 1], [100, 1200, 1], [700, 1200, 1], [700, 0, 1]], [[180, 80, 1], [620, 80, 1], [620, 1120, 1], [180, 1120, 1]]]
put('.notdef', box, 800)
for n, c, w in (('space', (0x20, 0xA0), f.p['space']), ('thinspace', (0x2009,), 256), ('hairspace', (0x200A,), 128), ('zwnj', (0x200C,), 0), ('zwj', (0x200D,), 0), ('lrm', (0x200E,), 0), ('rlm', (0x200F,), 0), ('cgj', (0x34F,), 0)): put(n, [], w); cmap.update({x: n for x in c})
for c in build.H: put(N[c], f.L[c], f.adv[c]); cmap[ord(c)] = N[c]
MARKS = [n for n in f.M if n not in build.SIGN and n in build.CP]
for n in MARKS: put(n, f.M[n], 0); cmap[build.CP[n]] = n
for n, (m, k) in f.small.items(): put(n, [pen.snap(c) for c in f.scaled(m, k)], 0)
for n in build.SIGN: put(n, f.M[n], f.sw[n]); cmap[build.SIGN[n]] = n
for c, cs in f.T.items(): put('tag.' + N[c], cs, 0)
for bn, b in f.B.items():
  if b['set']: comp(bn, b['parts'], f.adv[b['c']])
  comp(bn + '.tg', f.raised(bn), f.adv[b['c']])
C = {k: ('_'.join(k) if len(k) > 1 else k[0]) for k in f.C}; Ab = {k: ('_'.join(k) if len(k) > 1 else k[0]) for k in f.A}
for K, D in ((C, f.C), (Ab, f.A)):
  for k, n in K.items():
    if len(k) > 1: comp(n, D[k]['parts'], 0)
for k, d in f.Q.items(): comp(C[k] + '.q', d['parts'], 0)
off = lambda D, k: -D[k]['parts'][0][1] if len(k) == 1 else 0   # where a mark's middle lies in its own glyph
# the turned nun, the dotted ring that stands in for a missing letter, the wide letters and the joined ones
nw = f.adv['נ']; put('nunhafukha', [pen.snap([[nw - x, y, o] for x, y, o in c])[::-1] for c in f.L['נ']], nw); cmap[0x5C6] = 'nunhafukha'
ring = [pen.snap([[x + 90, y, o] for x, y, o in c]) for c in f.M['dottedcircle']]
put('dottedring', ring, 1040); cmap[0x25CC] = 'dottedring'
CUT = {'ד': 420, 'ה': 420, 'כ': 420, 'ל': None, 'ם': 420, 'ר': 420, 'ת': 640}
for i, c in enumerate('אדהכלםרת'):
  x = CUT.get(c); ok = x
  if x:
    for q in f.L[c]:   # a cut is good where only level strokes cross it
      for p, s in zip(q, q[1:] + q[:1]):
        if min(p[0], s[0]) < SB + x < max(p[0], s[0]) and (abs(p[1] - s[1]) > 3 or not (p[2] and s[2])): ok = None
  if ok: put(N[c] + '.wide', [[[a + (620 if a > SB + x else 0), b, o] for a, b, o in q] for q in f.L[c]], f.adv[c] + 620); cmap[0xFB21 + i] = N[c] + '.wide'
  else: cmap[0xFB21 + i] = N[c]; print(st, 'no wide form drawn for', N[c])
cmap[0xFB20] = 'ayin'; KN = R['KN']; ix = {b: i for i, b in enumerate(R['ALL'])}
def join(n, a, b, code):   # two letters in one, spaced as they would be side by side
  w = f.adv[b[1]] + int(KN[ix[a[0]], ix[b[0]]]); comp(n, [(b[0], 0, 0), (a[0], w, 0)], w + f.adv[a[1]]); cmap[code] = n
join('vavvav', ('vav', 'ו'), ('vav', 'ו'), 0x5F0); join('vavyod', ('vav', 'ו'), ('yod', 'י'), 0x5F1); join('yodyod', ('yod', 'י'), ('yod', 'י'), 0x5F2); join('aleflamed', ('alef', 'א'), ('lamed', 'ל'), 0xFB4F)
low = lambda b, c, k: (C[k], f.under[c, k] - off(f.C, k), 0)
comp('yod.xiriq', [('yod', 0, 0), low('yod', 'י', ('xiriq',))], f.adv['י']); cmap[0xFB1D] = 'yod.xiriq'
comp('yodyod.patax', [('yodyod', 0, 0), ('patax', A['yodyod'] // 2 - off(f.C, ('patax',)), 0)], A['yodyod']); cmap[0xFB1F] = 'yodyod.patax'
for code, c, m in ((0xFB2E, 'א', 'patax'), (0xFB2F, 'א', 'qamats')): comp(f'{N[c]}.{m}', [(N[c], 0, 0), low(0, c, (m,))], f.adv[c]); cmap[code] = f'{N[c]}.{m}'
for code, c in ((0xFB4C, 'ב'), (0xFB4D, 'כ'), (0xFB4E, 'פ')): comp(f'{N[c]}.rafe', [(N[c], 0, 0), ('rafe', f.over[N[c], ('rafe',)] - off(f.A, ('rafe',)), 0)], f.adv[c]); cmap[code] = f'{N[c]}.rafe'
split = {'vavvav': 'vav vav', 'vavyod': 'vav yod', 'yodyod': 'yod yod', 'aleflamed': 'alef lamed', 'yod.xiriq': 'yod xiriq', 'yodyod.patax': 'yod yod patax', 'alef.patax': 'alef patax', 'alef.qamats': 'alef qamats', 'bet.rafe': 'bet rafe', 'kaf.rafe': 'kaf rafe', 'pe.rafe': 'pe rafe'}
cmap.update({0xFB2A: 'shin_shindot', 0xFB2B: 'shin_sindot', 0xFB2C: 'shin_shindot_dagesh', 0xFB2D: 'shin_sindot_dagesh', 0xFB30: 'alef_dagesh', 0xFB4B: 'vav_xolam'})
for code, c in zip((0xFB31, 0xFB32, 0xFB33, 0xFB34, 0xFB35, 0xFB36, 0xFB38, 0xFB39, 0xFB3A, 0xFB3B, 0xFB3C, 0xFB3E, 0xFB40, 0xFB41, 0xFB43, 0xFB44, 0xFB46, 0xFB47, 0xFB48, 0xFB49, 0xFB4A), 'בגדהוזטיךכלמנסףפצקרשת'): cmap[code] = N[c] + '_dagesh'
lk = {}
if not HEB:
  la, lk = latin.latin('frank-ruhl-libre/FrankRuhlLibre.ttf', st, set(cmap))
  for c, (cs, w) in la.items(): n = 'u%04X' % c; put(n, cs, w); cmap[c] = n
# ---- the rules -----------------------------------------------------------------------------------------------------------------------
F = ['languagesystem DFLT dflt; languagesystem latn dflt; languagesystem hebr dflt;']
IN = ['dagesh', 'dageshxazaq', 'shindot', 'sindot', 'xolam', 'xolamxfv', 'sheva.k', 'qamats.k', 'shevana.k', 'qamatsqatan.k']
for k in ('sheva', 'qamats', 'shevana', 'qamatsqatan'): comp(k + '.k', [(k, 0, 0)], 0)
cls = lambda n, g: F.append(f'@{n} = [{" ".join(g)}];')
cls('IN', IN); cls('BELOW', list(C.values()) + [C[k] + '.q' for k in f.Q]); cls('ABOVE', Ab.values())
F.append('lookup SPLIT { ' + ' '.join(f'sub {a} by {b};' for a, b in split.items()) + ' } SPLIT;')
F.append('lookup TOK { ' + ' '.join(f'sub {k} by {k}.k;' for k in ('sheva', 'qamats', 'shevana', 'qamatsqatan')) + ' } TOK;')
F.append("lookup KAF { sub finalkaf [sheva qamats shevana qamatsqatan]' lookup TOK; sub finalkaf [dagesh dageshxazaq] [sheva qamats shevana qamatsqatan]' lookup TOK; } KAF;")
def ligs(name, D, K, flag):
  r = []
  for k in sorted(D, key=lambda t: -len(t)):
    if len(k) < 2: continue
    P = set(itertools.permutations(k)) if len(k) < 5 else {k, tuple(sorted(k, key=lambda n: (unicodedata.combining(chr(build.CP[n])), k.index(n))))}
    r += [f'sub {" ".join(p)} by {K[k]};' for p in sorted(P)]
  F.append(f'lookup {name} {{ lookupflag MarkAttachmentType @{flag};\n' + '\n'.join(r) + f'\n}} {name};')
ligs('JOINBELOW', f.C, C, 'BELOW'); F.append('lookup KUF { lookupflag MarkAttachmentType @BELOW; sub [' + ' '.join(n for n, b in f.B.items() if b['c'] == 'ק') + '] [' + ' '.join(C[k] for k in f.Q) + "]' by [" + ' '.join(C[k] + '.q' for k in f.Q) + ']; } KUF;'); ligs('JOINABOVE', f.A, Ab, 'ABOVE')
r = []; have = {(b['c'], tuple(sorted(b['set']))): n for n, b in f.B.items()}; kk = lambda z, c: z + '.k' if c == 'ך' and z in ('sheva', 'qamats', 'shevana', 'qamatsqatan') else z
for (c, s), n in sorted(have.items(), key=lambda t: -len(t[0][1])):
  for m in range(len(s)):
    for s0 in itertools.combinations(s, m):
      if (c, s0) in have:
        for p in itertools.permutations([x for x in s if x not in s0]): r.append((len(p), f'sub {have[c, s0]} {" ".join(kk(x, c) for x in p)} by {n};'))
r += [(k, x.replace(' xolam ', ' xolamxfv ')) for k, x in list(r) if ' xolam ' in x and 'vav' not in x and k > 1]
r += [(1, f'sub {n} xolamxfv by {have[b["c"], tuple(sorted(b["set"] + ["xolam"]))]};') for n, b in f.B.items() if b['c'] != 'ו' and not {'xolam', 'xolamxfv'} & set(b['set'])]
F.append('lookup INSIDE { lookupflag MarkAttachmentType @IN;\n' + '\n'.join(x for _, x in sorted(r, key=lambda t: (-t[0], t[1]))) + '\n} INSIDE;')
twice = ' '.join(f'sub {n} {z} by {n};' for n, b in f.B.items() for z in ('dagesh', 'xolam', 'shindot', 'sindot') if z in b['set'] or z == 'dagesh' and 'dageshxazaq' in b['set']) + ' ' + ' '.join(f'sub {n} dageshxazaq by {n.replace("dagesh", "dageshxazaq")};' for n, b in f.B.items() if 'dagesh' in b['set'])   # the same dot written twice counts once, and a chazak after a dagesh is a chazak
for i in '123': F.append(f'lookup TWICE{i} {{ lookupflag MarkAttachmentType @IN; {twice} }} TWICE{i};')
ends = ' '.join(list(f.B) + [n for n in G if n.endswith('.wide')]); F.append(f"lookup ZARKA {{ lookupflag MarkAttachmentType @ABOVE; ignore sub zarqahlp' [{ends}], zarqahlp' @ABOVE [{ends}]; sub zarqahlp' by tsinor; }} ZARKA;")   # U+0598 with no letter after it in the word: some texts type the zarka at a word's end this way
F.append('feature ccmp { lookup SPLIT; lookup KAF; lookup ZARKA; lookup JOINBELOW; lookup JOINABOVE; lookup KUF; lookup INSIDE; lookup TWICE1; lookup TWICE2; lookup TWICE3; } ccmp;')
F.append('lookup TAGGIM { ' + ' '.join(f'sub {b} by {b}.tg;' for b in f.B) + ' } TAGGIM;'); F.append('feature ss06 { featureNames { name "Taggim"; name 1 "Taggim"; }; lookup TAGGIM; } ss06;')
if TAG: F.append('feature ccmp { lookup TAGGIM; } ccmp;')
# spacing
forms = lambda b: [b, b + '.tg'] if b in f.B else [b]
rowk = collections.defaultdict(list); colk = collections.defaultdict(list)
for b, i in ix.items(): rowk[KN[i].tobytes()].append(b); colk[KN[:, i].tobytes()].append(b)
rows = list(rowk.values()); cols = list(colk.values()); lat = [f'u{c:04X}' for c in cmap if c < 0x250 and cmap[c].startswith('u0')]; K1 = []; heb = lambda g: any(b in f.B for b in g)
for i, g in enumerate(rows): cls(f'R{i}', sum(map(forms, g), []))
for i, g in enumerate(cols): cls(f'L{i}', sum(map(forms, g), []))
for i, a in enumerate(rows):
  for j, b in enumerate(cols):
    v = int(KN[ix[a[0]], ix[b[0]]])
    if v and (heb(a) or heb(b)): K1.append(f'pos @R{i} <{v} 0 {v} 0> @L{j};')
F.append('lookup SPACE { lookupflag IgnoreMarks;\n' + '\n'.join(K1) + '\n} SPACE;')
if lk: F.append('lookup LATIN { ' + '\n'.join(f'pos {cmap[a]} {cmap[b]} {v};' for (a, b), v in lk.items() if cmap[a].startswith('u') and cmap[b].startswith('u')) + ' } LATIN;')
def room(name, D, K, flag, only=''):
  amt = sorted(set(D.values())); alls = collections.defaultdict(list); keep = ('shindot', 'sindot', 'xolam', 'xolamxfv') if flag == 'ABOVE' else build.V
  for n, b in f.B.items(): alls['_'.join([N[b['c']]] + [z for z in b['set'] if z in (keep if flag == 'ABOVE' else ('sheva', 'qamats', 'shevana', 'qamatsqatan'))])] += [x for x in forms(n) if x.endswith(only)]
  for n in build.SIGN: alls[n] = [n]
  every = ' '.join(sum(map(forms, f.B), []) + list(build.SIGN))
  for v in amt: F.append(f'lookup {name}{v} {{ pos [{every}] <{v} 0 {v} 0>; }} {name}{v};')
  r = []; kq = lambda b, m: (K[m] + ('.q' if flag == 'BELOW' and b.split('_')[0] == 'qof' and m in f.Q else '')) if m else ''
  for ((a, ma), (b, mb)), v in sorted(D.items(), key=lambda t: (-len(t[0][0][1] and 'x') - len(t[0][1][1] and 'x'), -t[1])):
    r.append(f"pos [{' '.join(alls[a])}]' lookup {name}{v} {kq(a, ma)} [{' '.join(alls[b])}] {kq(b, mb)};")
  F.append(f'lookup {name} {{ lookupflag MarkAttachmentType @{flag};\n' + '\n'.join(r) + f'\n}} {name};')
cap = collections.defaultdict(list)
for (a, b), v in R['tag'].items(): cap[v].append((a, b))
for v, q in sorted(cap.items()):
  by = collections.defaultdict(list); [by[a].append(b) for a, b in q]; g = collections.defaultdict(list); [g[tuple(sorted(b))].append(a) for a, b in by.items()]
  F.append(f'lookup TAGROOM{v} {{ lookupflag IgnoreMarks; ' + ' '.join(f"pos [{' '.join(x + '.tg' for x in a)}] <{v} 0 {v} 0> [{' '.join(x + '.tg' for x in b)}];" for b, a in g.items()) + f' }} TAGROOM{v};')
room('ROOMB', R['below'], C, 'BELOW'); room('ROOMA', R['above'], Ab, 'ABOVE'); room('ROOMT', R['aboveT'], Ab, 'ABOVE', '.tg')
SP = 'lookup SPACE; ' + ' '.join(f'lookup TAGROOM{v};' for v in sorted(cap)) + ' lookup ROOMB; lookup ROOMA; lookup ROOMT;'
F.append('feature kern { script hebr; ' + SP + ' script DFLT; ' + SP + '' + (' script latn; lookup LATIN; script DFLT; language dflt; lookup LATIN;' if lk else '') + ' } kern;')
# marks on letters
def clusters(keys, vec, tol):
  g = []
  for k in keys:
    v = vec(k)
    for h in g:
      if np.abs(h[0] - v).max() <= tol: h[1].append(k); break
    else: g.append((v, [k]))
  return g
def attach(name, D, K, bases, where, up, more=lambda k: []):
  g = clusters(list(D), lambda k: np.array([where(b, k) for b in bases] + more(k)), 6); t = []
  for i, (v, ks) in enumerate(g):
    o = collections.defaultdict(list); [o[off(D, k)].append(K[k]) for k in ks]; t += [f'markClass [{" ".join(n)}] <anchor {x} 0> @{name}{i};' for x, n in o.items()]
  F.append('\n'.join(t)); L = [f'lookup {name} {{']; 
  for j, b in enumerate(bases):
    for fm, y in ((forms(b)[0], 0), (forms(b)[-1], up if b in f.B else 0)) if len(forms(b)) > 1 else ((b, 0),):
      q = lambda v, ks: int(np.mean([f.overT[b, k] for k in ks])) if y and (b, ks[0]) in f.overT else int(v[j])
      L.append(f'pos base {fm} ' + ' '.join(f'<anchor {q(v, ks)} {y}> mark @{name}{i}' for i, (v, ks) in enumerate(g)) + ';')
  F.append('\n'.join(L) + f'\n}} {name};'); print(st, name, len(g), 'kinds of place for', len(D), 'marks')
other = {'dottedring': 520, 'nunhafukha': nw // 2, **{N[c] + '.wide': (f.mid[c] + 620 if c in build.FOOT else A.get(N[c] + '.wide', 0) // 2) for c in build.H if N[c] + '.wide' in G}}
MBD = {**f.C, **{k + ('.q',): d for k, d in f.Q.items()}}; MBK = {**C, **{k + ('.q',): C[k] + '.q' for k in f.Q}}
attach('MB', MBD, MBK, list(f.B) + list(other), lambda b, k: other[b] if b in other else f.under[f.B[b]['c'], k[:-1] if k[-1] == '.q' else k], 0)
attach('MA', f.A, Ab, list(f.B) + list(other), lambda b, k: other[b] if b in other else f.over[b, k], UP, lambda k: [f.overT[b, k] for b in f.B if (b, k) in f.overT])
# a vowel under a leg that gives way to what stands under the letter before it
AS = collections.defaultdict(lambda: collections.defaultdict(set)); allb = collections.defaultdict(list); lows = ('sheva', 'qamats', 'shevana', 'qamatsqatan')
for n, b in f.B.items(): allb['_'.join([N[b['c']]] + [z for z in b['set'] if z in lows])] += forms(n)
for n in build.SIGN: allb[n] = [n]
for d in sorted(set(R['aside'].values())): F.append(f'lookup ASIDE{d} {{ pos [{" ".join(sorted({C[mb] for (_, (b, mb)), v in R["aside"].items() if v == d}))}] <-{d} 0 0 0>; }} ASIDE{d};')
r = []
for ((a, ma), (b, mb)), d in sorted(R['aside'].items(), key=lambda t: -len(t[0][0][1])): r.append(f"pos [{' '.join(allb[a])}] {(C[ma] + ('.q' if a == 'qof' and ma in f.Q else '')) if ma else ''} [{' '.join(allb[b])}] {C[mb]}' lookup ASIDE{d};")
F.append('lookup ASIDE { lookupflag MarkAttachmentType @BELOW;\n' + '\n'.join(r) + '\n} ASIDE;')
F.append('feature mark { lookup MB; lookup MA; lookup ASIDE; } mark;')
bases = [n for n in G if n not in MARKS and A[n] and n != '.notdef']; mk = list(dict.fromkeys(list(C.values()) + [C[k] + '.q' for k in f.Q] + list(Ab.values()) + IN + ['cgj', 'zwj', 'zwnj']))
F.append(f'table GDEF {{ GlyphClassDef [{" ".join(bases)}], , [{" ".join(mk)}], ; }} GDEF;')
# ---- the file ------------------------------------------------------------------------------------------------------------------------
fb = FontBuilder(2048, isTTF=True); fb.setupGlyphOrder(list(G)); 
vs = [(0x5BC, 0xFE00, 'dageshxazaq'), (0x5B0, 0xFE00, 'shevana')]; fb.setupCharacterMap(cmap, uvs=vs); fb.setupGlyf(dict(G)); glyf = fb.font['glyf']
for n in G:
  if n.endswith('.tg') and glyf[n].isComposite(): glyf[n].components[0].flags |= 0x400
fb.setupHorizontalMetrics({n: (A[n], glyf[n].xMin if hasattr(glyf[n], 'xMin') else 0) for n in G}); B = st == 'Bold'
fam = 'The Font by Shtim' + (' Taggim' if TAG else '') + (' Hebrew' if HEB else ''); ps = fam.replace(' ', '') if TAG or HEB else 'TheFontbyShtim'
C1 = 'Copyright 2026 Shtim, Inc.'; C2 = '' if HEB else ' Latin letters and digits: Copyright 2015 The Frank Ruhl Libre Project Authors (https://github.com/fontef/frankruhllibre).'
nm = dict(copyright=C1 + C2, familyName=fam, styleName=st, uniqueFontIdentifier=f'{ps}-{st} {VER}', fullName=fam + (' Bold' if B else ''), version='Version ' + VER, psName=f'{ps}-{st}', manufacturer='Shtim, Inc.', description='A Hebrew text font with nekudot, taamim and taggim, drawn for Shtim, Inc.',
  licenseDescription='This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org', licenseInfoURL='https://openfontlicense.org')
fb.setupNameTable(nm); fb.setupHorizontalHeader(ascent=1638, descent=-900, lineGap=184)
high = max(glyf[n].yMax + (UP if n in Ab.values() else 0) for n in G if hasattr(glyf[n], 'yMax')); low = -min(glyf[n].yMin for n in G if hasattr(glyf[n], 'yMin'))   # the line is the same on every system (typo = hhea, and the font says to use it); win holds the highest and lowest ink, a taam lifted over the taggim included
fb.setupOS2(version=4, usWeightClass=700 if B else 400, fsSelection=(0x20 if B else 0x40) | 0x80, sTypoAscender=1638, sTypoDescender=-900, sTypoLineGap=184, usWinAscent=high, usWinDescent=low, sxHeight=795, sCapHeight=1232, achVendID='SHTM', fsType=0, ulCodePageRange1=(1 << 5) | (0 if HEB else 1), xAvgCharWidth=round(np.mean([a for a in A.values() if a])), usDefaultChar=0, usBreakChar=32)
fb.font['OS/2'].recalcUnicodeRanges(fb.font); fb.setupPost(underlinePosition=-135, underlineThickness=70, keepGlyphNames=True); fb.font['head'].macStyle = 1 if B else 0; fb.font['head'].fontRevision = float(VER); fb.font['head'].flags = 0b1011
g = fb.font['gasp'] = newTable('gasp'); g.version = 1; g.gaspRange = {0xFFFF: 15}; pr = fb.font['prep'] = newTable('prep')
from fontTools.ttLib.tables.ttProgram import Program
pr.program = Program(); pr.program.fromBytecode([0xb8, 0x01, 0xff, 0x85, 0xb0, 0x04, 0x8d])
open(out + '.fea', 'w').write('\n'.join(F)); t = time.time(); addOpenTypeFeaturesFromString(fb.font, '\n'.join(F)); print('rules', round(time.time() - t), 's')
fb.font['head'].created = fb.font['head'].modified = DATE
fb.save(out); w = TTFont(out, recalcTimestamp=False); w.flavor = 'woff2'; w.save(out.replace('.ttf', '.woff2'))
import os; print(out, os.path.getsize(out), os.path.getsize(out.replace('.ttf', '.woff2')), len(G), 'glyphs')
