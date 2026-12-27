"""a contact sheet of {name: contours}"""
import sys; from PIL import Image, ImageDraw, ImageFont
def flat(c, n=10):
  k = next(i for i, z in enumerate(c) if z[2]) if any(z[2] for z in c) else None
  if k is None: c = [[(c[0][0] + c[-1][0]) / 2, (c[0][1] + c[-1][1]) / 2, 1]] + c; k = 0
  c = c[k:] + c[:k + 1]; o = [tuple(c[0][:2])]; q = None; p = c[0]
  for x, y, on in c[1:]:
    e = (x, y) if on else None
    if q is not None:
      e = e or ((q[0] + x) / 2, (q[1] + y) / 2); o += [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * q[0] + t * t * e[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * q[1] + t * t * e[1]) for t in (i / n for i in range(1, n + 1))]; p = e; q = None if on else (x, y)
    elif on: o.append(e); p = e
    else: q = (x, y)
  return o
def area(p): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2
def sheet(M, out, names=None, k=.2, cols=11, cell=(170, 150)):
  names = names or list(M); im = Image.new('RGB', (cols * cell[0], -(-len(names) // cols) * cell[1]), 'white'); d = ImageDraw.Draw(im); f = ImageFont.load_default(11)
  for i, n in enumerate(names):
    P = [flat(c) for c in M[n]]; xs = [p[0] for q in P for p in q]; ys = [p[1] for q in P for p in q]; w, h = (max(xs) - min(xs)) * k, (max(ys) - min(ys)) * k; X, Y = i % cols * cell[0], i // cols * cell[1]
    m = Image.new('L', (cell[0] * 4, cell[1] * 4)); e = ImageDraw.Draw(m); T = lambda p: ((cell[0] / 2 + (p[0] - (max(xs) + min(xs)) / 2) * k) * 4, (cell[1] / 2 + 8 - (p[1] - (max(ys) + min(ys)) / 2) * k) * 4)
    for q in P:
      if area(q) < 0: e.polygon([T(p) for p in q], fill=255)
    for q in P:
      if area(q) > 0: e.polygon([T(p) for p in q], fill=0)
    m = m.resize(cell, Image.LANCZOS); im.paste((0, 0, 0), (X, Y), m); d.text((X + 3, Y + 2), n, fill='red', font=f)
  im.save(out)
if __name__ == '__main__':
  import marks
  for s in ('Regular', 'Bold'): sheet(marks.draw(s), f'marks-{s}.png')
