"""specimen.py [folder of the fonts]: draws ../specimen.png from the finished files, the words set by HarfBuzz."""
import sys, os, uharfbuzz as hb
from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen; from PIL import Image, ImageDraw
import look
D = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else D + '/out'; W, H, K = 1600, 1290, 3; INK = '#14213d'; SOFT = '#8a8f9c'
im = Image.new('RGB', (W * K, H * K), '#fbfaf6'); d = ImageDraw.Draw(im); C = {}
def face(n):
  if n not in C: f = TTFont(f'{F}/{n}.ttf'); C[n] = (f.getGlyphSet(), f.getGlyphOrder(), hb.Font(hb.Face(hb.Blob.from_file_path(f'{F}/{n}.ttf'))), {})
  return C[n]
def flat(n, g):
  gs, _, _, S = face(n)
  if g not in S:
    p = DecomposingRecordingPen(gs); gs[g].draw(p); cs = []
    for op, a in p.value:
      if op == 'moveTo': cs.append([[*a[0], 1]])
      elif op == 'lineTo': cs[-1].append([*a[0], 1])
      elif op == 'qCurveTo' and a[-1] is None: cs.append([[*q, 0] for q in a[:-1]])
      elif op == 'qCurveTo': cs[-1] += [[*q, 0] for q in a[:-1]] + [[*a[-1], 1]]
    S[g] = [look.flat(c) for c in cs]
  return S[g]
def line(text, y, size, bold=False, tags=False, color=INK, x=None):   # y: the base line; in the middle, or from x on
  n = 'TheFontByShtim' + ('-Bold' if bold else ''); _, order, h, _ = face(n); b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(h, b, {'ss06': tags}); s = size / 2048
  w = sum(p.x_advance for p in b.glyph_positions) * s; X = (W - w) / 2 if x is None else x
  for hole in (0, 1):
    u = X
    for i, p in zip(b.glyph_infos, b.glyph_positions):
      for c in flat(n, order[i.codepoint]):
        if len(c) > 2 and (look.area(c) > 0) == bool(hole): d.polygon([((u + (p.x_offset + q[0]) * s) * K, (y - (p.y_offset + q[1]) * s) * K) for q in c], fill='#fbfaf6' if hole else color)
      u += p.x_advance * s
line('אבגדהוזחטיכלמנסעפצקרשת', 150, 104); line('ךםןףץ', 280, 104)
line('שעטנז גץ בדק חיה', 420, 84, tags=True)
line('תּוֹרָ֥ה צִוָּה־לָ֖נוּ מֹשֶׁ֑ה', 590, 118); line('מוֹרָשָׁ֖ה קְהִלַּ֥ת יַעֲקֹֽב׃', 770, 118)
line('תּוֹרָ֥ה צִוָּה־לָ֖נוּ מֹשֶׁ֑ה מוֹרָשָׁ֖ה קְהִלַּ֥ת יַעֲקֹֽב׃', 930, 80, bold=True)
line('הִנֵּה מַה טּוֹב וּמַה נָּעִים שֶׁבֶת אַחִים גַּם יָחַד', 1080, 84)
line('The Font by Shtim, 0123456789', 1210, 56, color=SOFT)
im.resize((W, H), Image.LANCZOS).quantize(64).save(D + '/../specimen.png', optimize=True)
