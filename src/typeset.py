"""Text to outlines, so a README image never depends on installed fonts. Onest, SIL OFL (fonts/LICENSE)."""
import os, functools
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
@functools.lru_cache(None)
def face(w, script='latin'):
    f = instancer.instantiateVariableFont(TTFont(os.path.join(D, f'onest-{script}-wght-normal.woff2')), {'wght': w})
    return f, f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm
def pick(ch, w):
    for s in ('latin', 'cyrillic'):
        f, gs, cm, u = face(w, s)
        if ord(ch) in cm: return gs, cm[ord(ch)], u
    raise KeyError(ch)
n = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.') if '.' in f'{v:.1f}' else f'{v:.1f}'
@functools.lru_cache(None)
def bounds(ch, w):
    gs, g, u = pick(ch, w); b = BoundsPen(gs); gs[g].draw(b); return tuple(v/u for v in (b.bounds or (0, 0, 0, 0))), gs[g].width/u
def glyph(ch, w, size, x=0, y=0, sx=1.):
    """outline of one letter, baseline at y"""
    gs, g, u = pick(ch, w); p = SVGPathPen(gs, ntos=n); k = size/u; gs[g].draw(TransformPen(p, (k*sx, 0, 0, -k, x, y))); return p.getCommands()
def layout(s, w, size, track=0.):
    """[(ch, x)], total width; ink edges flush left and right"""
    x = 0; o = []; s0 = bounds(s[0], w)[0][0]*size
    for ch in s: o.append((ch, x-s0)); x += bounds(ch, w)[1]*size+track*size
    b, a = bounds(s[-1], w); return o, x-s0-track*size-(a-b[2])*size
def text(s, w, size, x=0, y=0, track=0., anchor=0.):
    o, W = layout(s, w, size, track); return ''.join(glyph(c, w, size, x+q-anchor*W, y) for c, q in o if c != ' ')
def fit(s, w, width, track=0.): return width/layout(s, w, 1., track)[1]
CAP = bounds('H', 900)[0][3]
def save(path, w, h, body, defs='', style=''):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(w)} {n(h)}">'+(f'<style>{style}</style>' if style else '')+(f'<defs>{defs}</defs>' if defs else '')+body+'</svg>'
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w', encoding='utf-8', newline='\n').write(s); print(f'{os.path.basename(path):24}{len(s)/1024:7.1f} KB')
