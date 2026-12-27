"""The Latin letters, digits and common signs: from Frank Ruhl Libre (SIL Open Font License 1.1, in frank-ruhl-libre/), its weight set to go with ours and its size to our capitals."""
import io, itertools
from fontTools.ttLib import TTFont; from fontTools.varLib import instancer; from fontTools.pens.recordingPen import DecomposingRecordingPen
import uharfbuzz as hb
CHARS = [c for c in range(0x21, 0x7f)] + [0x2018, 0x2019, 0x201A, 0x201C, 0x201D, 0x201E, 0x20AA, 0x20AC, 0x2013, 0x2014, 0x2026]; K = 1232 / 660
def latin(path, style, skip):   # digits stand among Hebrew letters, so in Regular they are a little heavier than the Latin
  if style == 'Bold': return cut(path, 700, skip)
  a, ka = cut(path, 430, skip); b, kb = cut(path, 560, skip); D = set(map(ord, '0123456789')); return {c: (b if c in D else a)[c] for c in a}, {k: v for k, v in ka.items() if not D & set(k)} | {k: v for k, v in kb.items() if set(k) <= D}
def cut(path, weight, skip):
  f = instancer.instantiateVariableFont(TTFont(path), {'wght': weight}); cm = f.getBestCmap(); gs = f.getGlyphSet(); b = io.BytesIO(); f.save(b); h = hb.Font(hb.Face(b.getvalue())); order = f.getGlyphOrder(); out = {}; kern = {}
  chars = [c for c in CHARS if c not in skip and c in cm]
  for c in chars:
    p = DecomposingRecordingPen(gs); gs[cm[c]].draw(p); cs = []
    for op, a in p.value:
      if op == 'moveTo': cur = [[*a[0], 1]]
      elif op == 'lineTo': cur.append([*a[0], 1])
      elif op == 'qCurveTo':
        pts = list(a); on = pts.pop()
        cur += [[*q, 0] for q in pts]; on is not None and cur.append([*on, 1])
        if on is None: cur = [[*q, 0] for q in pts]
      elif op == 'closePath':
        if len(cur) > 1 and cur[0] == cur[-1]: cur.pop()
        cs.append([[round(x * K), round(y * K), o] for x, y, o in cur])
      else: raise ValueError(op)
    out[c] = (cs, round(gs[cm[c]].width * K))
  def adv(s):
    u = hb.Buffer(); u.add_str(s); u.guess_segment_properties(); hb.shape(h, u, {'liga': False}); return [p.x_advance for p in u.glyph_positions]
  one = {c: adv(chr(c))[0] for c in chars}
  for a, b2 in itertools.product(chars, chars):
    v = adv(chr(a) + chr(b2))
    if len(v) == 2 and round((v[0] - one[a]) * K): kern[a, b2] = round((v[0] - one[a]) * K)
  return out, kern
