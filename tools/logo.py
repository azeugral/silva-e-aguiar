# -*- coding: utf-8 -*-
"""Marca do cartão em vetor (Real-ESRGAN x4 + potrace).
- escrita: extrusão bronze (lum>40) + face (lum>125) -> img/escrita.svg (com degradê) e js/marca.js (paths para o hero)
- SA: contorno vetorial (lum>40) recortando o dourado original ampliado (img/sa-ouro.webp) -> img/sa.svg
- versões chapadas (currentColor) para nav, rodapé, favicon."""
import os, json
import numpy as np, potrace
from PIL import Image, ImageFilter
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(os.path.dirname(RAIZ), '_ref', 'logo')

def path_de(m, ox, oy, k=1.0, turd=40):
    pl = potrace.Bitmap(~m).trace(turdsize=turd, turnpolicy=potrace.POTRACE_TURNPOLICY_MINORITY, alphamax=1.0, opticurve=True, opttolerance=0.2)
    f = lambda p: f'{(p.x - ox)*k:.1f} {(p.y - oy)*k:.1f}'
    d = []
    for c in pl:
        s = [f'M{f(c.start_point)}']
        for seg in c.segments:
            s.append(f'L{f(seg.c)}L{f(seg.end_point)}' if seg.is_corner else f'C{f(seg.c1)} {f(seg.c2)} {f(seg.end_point)}')
        d.append(''.join(s) + 'Z')
    return ''.join(d)

def lum_de(src, blur=1.2):
    return np.asarray(Image.open(src).convert('L').filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)

M = {}
# ---- escrita
lum = lum_de(os.path.join(REF, 'up1.png'))
base = lum > 40
ys, xs = np.nonzero(base); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
W, H = int(x1 - x0 + 1), int(y1 - y0 + 1)
face = lum > 125
face[302:322] = False  # pingos de reflexo abaixo da linha de base de 'Silva e' (a 1ª linha não tem descendentes)
pb, pf = path_de(base, x0, y0), path_de(face, x0, y0)
M['escrita'] = dict(w=W, h=H, base=pb, face=pf)
GR = '<linearGradient id="g{s}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3dfae"/><stop offset=".42" stop-color="#d9b877"/><stop offset=".5" stop-color="#c79f5c"/><stop offset="1" stop-color="#e7cc92"/></linearGradient>'
ext = ''.join(f'<use href="#f" fill="{c}" transform="translate({k*0.3:.1f} {k:.0f})"/>' for k, c in [(9, '#2c1d07'), (8, '#4a3210'), (7, '#5a3d15'), (6, '#634419'), (5, '#6c4b1c'), (4, '#77531f'), (3, '#835c23'), (2, '#916828'), (1, '#a1762f')])
open(os.path.join(RAIZ, 'img', 'escrita.svg'), 'w').write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H+12}"><defs>{GR.format(s="e")}<path id="f" fill-rule="evenodd" d="{pf}"/></defs>'
    + ext + '<use href="#f" fill="url(#ge)"/></svg>')
open(os.path.join(RAIZ, 'img', 'escrita-chapada.svg'), 'w').write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><path fill="#d6b674" fill-rule="evenodd" d="{pf}"/></svg>')
print('escrita', W, H)

# ---- SA (contorno do x4 do cartão, k = escala para o x16)
lum = lum_de(os.path.join(REF, 'up0.png'))
m = lum > 40
ys, xs = np.nonzero(m); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
W, H = int(x1 - x0 + 1), int(y1 - y0 + 1)
ps = path_de(m, x0, y0)
M['sa'] = dict(w=W, h=H, d=ps)
big = Image.open(os.path.join(REF, 'up0x4.png')).convert('RGB').crop((x0*4, y0*4, (x1+1)*4, (y1+1)*4))
big = big.resize((W*3, H*3), Image.LANCZOS)
big.save(os.path.join(RAIZ, 'img', 'sa-ouro.webp'), quality=90)
open(os.path.join(RAIZ, 'img', 'sa.svg'), 'w').write(
    f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}"><defs><clipPath id="c"><path d="{ps}"/></clipPath></defs>'
    f'<image href="sa-ouro.webp" width="{W}" height="{H}" clip-path="url(#c)"/></svg>')
open(os.path.join(RAIZ, 'img', 'sa-chapado.svg'), 'w').write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><path fill="#d6b674" fill-rule="evenodd" d="{ps}"/></svg>')
open(os.path.join(RAIZ, 'js', 'marca.js'), 'w').write('window.MARCA=' + json.dumps(M) + ';\n')
print('sa', W, H)
