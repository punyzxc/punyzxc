"""Shared bench: set lines to a width, rasterise them, write a README. Every concept brings only its own material."""
import os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import typeset as T, numpy as np, cv2
from fontTools.pens.recordingPen import DecomposingRecordingPen
W = 846; ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
RM = '@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
LOGO = 'M9 0h26v4h5v8h4v16h-6v4h-5v4H11v-4H6v-4H0V12h4V4h5ZM11 8v4H8v12h4v4h20v-4h4V12h-3V8ZM15 13h4v9h-4zm10 0h4v9h-4z'
PROJ = [('oquvia', 'OQUVIA', 'Lessons from satellite images', 'https://oquvia.vercel.app/'), ('hackfound', 'HackFound', 'IT events in Kazakhstan', 'https://caliginous-ochre.vercel.app/en/work/hackfound/'),
        ('matstat', 'MatStat Lab', 'Predict, run, compare', 'https://caliginous-ochre.vercel.app/en/work/matstat-lab/'), ('together', 'Together', 'Call cameras as floating cards', 'https://github.com/punyzxc/together')]
TEAM = 'https://caliginous-ochre.vercel.app/en/'; TG = 'https://t.me/pvnyz'
SAY = ["I'm Dameker Aktanov.", "I'm learning to teach", 'informatics,', 'and I build digital products', 'with AI agents.']
SAID = "I'm Dameker Aktanov. I'm learning to teach informatics, and I build digital products with AI agents."
def p(d, fill, extra=''): return f'<path fill="{fill}" {extra} d="{d}"/>'
def rect(x, y, w, h, fill, extra=''): return f'<rect x="{T.n(x)}" y="{T.n(y)}" width="{T.n(w)}" height="{T.n(h)}" fill="{fill}" {extra}/>'
def width(s, w, size, track=0.): return T.layout(s, w, size, track)[1]
def cap(size): return T.CAP*size
def fitlines(ls, w, y, gap, x=24, x1=W-24, track=0.):
    """each line fills the column -> [(line, size, x, baseline)], next y"""
    o = []
    for l in ls:
        s = T.fit(l, w, x1-x, track); up = .74 if re.search(r"[A-Zbdfhklti0-9@']", l) else .54; y += up*s; o.append((l, s, x, y)); y += (.21*s if re.search('[gpqyj,@]', l) else .01*s)+gap
    return o, y-gap
def paths(placed, w, track=0.): return ''.join(T.text(l, w, s, x, y, track) for l, s, x, y in placed)
def polys(ch, w, size, x, y, n=8):
    gs, g, u = T.pick(ch, w); pen = DecomposingRecordingPen(gs); gs[g].draw(pen); k = size/u; out = []; cur = []
    for op, a in pen.value:
        a = [(x+q[0]*k, y-q[1]*k) for q in a if q]
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'qCurveTo':
            ctl = a[:-1]; p0 = cur[-1]
            for i, q in enumerate(ctl):
                e = a[-1] if i == len(ctl)-1 else ((q[0]+ctl[i+1][0])/2, (q[1]+ctl[i+1][1])/2)
                cur += [tuple((1-t)**2*p0[j]+2*t*(1-t)*q[j]+t*t*e[j] for j in (0, 1)) for t in np.linspace(1/n, 1, n)]; p0 = e
        elif op == 'curveTo':
            p0 = cur[-1]; b, c, e = a; cur += [tuple((1-t)**3*p0[j]+3*t*(1-t)**2*b[j]+3*t*t*(1-t)*c[j]+t**3*e[j] for j in (0, 1)) for t in np.linspace(1/n, 1, n)]
        else: out.append(np.array(cur))
    return out
def mask(placed, w, H, ss=2, track=0.):
    m = np.zeros((int(H*ss), W*ss), np.uint8)
    for l, s, x, y in placed:
        for ch, q in T.layout(l, w, s, track)[0]:
            if ch == ' ': continue
            g = np.zeros_like(m); cv2.fillPoly(g, [np.round(c*ss*16).astype(np.int32) for c in polys(ch, w, s, x+q, y)], 255, cv2.LINE_AA, 4); m |= g
    return m
class Concept:
    def __init__(s, slug): s.dir = os.path.join(ROOT, slug); s.a = os.path.join(s.dir, 'assets'); s.items = []; os.makedirs(s.a, exist_ok=True)
    def svg(s, name, h, body, alt, link=None, defs='', css=''): T.save(os.path.join(s.a, name+'.svg'), W, h, body, defs, css+(RM if css else '')); s.items.append((name+'.svg', alt, link))
    def add(s, file, alt, link=None): s.items.append((file, alt, link))
    def team(s, bg, ink, inset=0):
        """the team's own mark, shape and proportions untouched"""
        T.save(os.path.join(s.a, 'caliginous.svg'), W, 168, rect(inset, 6 if inset else 0, W-2*inset, 156 if inset else 168, bg, 'rx="44"' if inset else '')+f'<path transform="translate({30+inset} 38) scale(2.55)" fill="{ink}" fill-rule="evenodd" d="{LOGO}"/>'+p(T.text('Caliginous', 900, 84, 172+inset, 92)+T.text('A team I co-created', 600, 38, 174+inset, 142), ink), '', '')
        s.items.insert(len(s.items)-1, ('caliginous.svg', 'Caliginous, a team I co-created.', TEAM))
    def readme(s):
        o = '<p>\n'
        for f, a, l in s.items: i = f'<img src="assets/{f}" width="100%" align="top" alt="{html.escape(a)}">'; o += (f'<a href="{l}">{i}</a>' if l else i)+'\n'
        d = open(os.path.join(ROOT, 'd-verbs', 'README.md'), encoding='utf-8').read(); open(os.path.join(s.dir, 'README.md'), 'w', encoding='utf-8', newline='\n').write(o+'</p>\n\n'+d[d.index('<details>'):])
