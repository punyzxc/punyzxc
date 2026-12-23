"""The whole profile page: a dithered eye that looks at every project in turn. python src/build.py -> assets/*.svg, README.md, README.ru.md
Needs numpy, opencv, Pillow and fontTools. Fonts come from Windows (set FONTS to another folder); only outlines get into the pictures."""
import os, io, math, base64, functools, numpy as np, cv2
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(D, '..'); OUT = os.path.join(ROOT, 'assets'); FONTS = os.environ.get('FONTS', r'C:\Windows\Fonts'); os.makedirs(os.path.join(OUT, 'still'), exist_ok=True)
W, EYE, ROW, DOT = 846, 270, 72, 3   # px; a row is never lower than one line of README text on a phone, so no gaps open between rows
BLACK, CREAM, AMBER, DIM, LINE = '#0B0A0C', '#EFE3CC', '#FF9A3D', '#B3A38B', '#3A1A22'
SITE = 'https://caliginous-ochre.vercel.app'; TG = 'https://t.me/pvnyz'
WORDS = dict(en=dict(oquvia='lessons from space', hackfound='find your team', matstat='touch statistics', together='cameras set free'),
             ru=dict(oquvia='уроки из космоса', hackfound='найди свою команду', matstat='потрогай статистику', together='камеры на свободе'))
NAMES = dict(oquvia='OQUVIA', hackfound='HackFound', matstat='MatStat Lab', together='Together')
LINKS = lambda l: dict(oquvia='https://oquvia.vercel.app/', hackfound=f'{SITE}{"" if l == "ru" else "/en"}/work/hackfound/', matstat=f'{SITE}{"" if l == "ru" else "/en"}/work/matstat-lab/', together='https://github.com/punyzxc/together')
# one clock for every picture, seconds: (what the eye does, from, to)
T = 10.; GAZE = [('oquvia', 1.6, 3.2, (10, 3)), ('hackfound', 3.2, 4.8, (10, 6)), ('matstat', 4.8, 6.4, (9, 9)), ('together', 6.4, 8.0, (7, 12))]
# the lids keep two clocks of their own, out of step with the gaze and with each other, so blinks never fall into a visible pattern (the whole thing repeats after 71 minutes)
BLINKS = {13.7: [2.55, 9.3, 9.68], 31.1: [6.1, 15.2, 21.9, 28.4]}; LID = [(0, .05, .4), (.05, .10, .78), (.10, .19, 1.), (.19, .26, .7), (.26, .33, .34)]   # seconds from the start of a blink, how far shut
# ---- the eye
hx = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def bayer(n): return np.array([[0]]) if n == 1 else (lambda b: np.block([[4*b, 4*b+2], [4*b+3, 4*b+1]]))(bayer(n//2))
BY = (bayer(8)+.5)/64
def dith(L, pal):
    """grey picture -> a few flat inks with ordered dots between them"""
    h, w = L.shape; v = np.clip(L, 0, 1)*(len(pal)-1); b = np.tile(BY, (h//8+1, w//8+1))[:h, :w]; return np.array([hx(c) for c in pal], np.uint8)[np.minimum(np.floor(v)+((v % 1) > b), len(pal)-1).astype(int)]
@functools.lru_cache(None)
def noise(n, p, seed): f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]); f[0, 0] = 1; a = f**-p; a[0, 0] = 0; z = np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n)))*a).real; return (z-z.min())/np.ptp(z)
# the Caliginous sign, untouched: viewBox 0 0 44 36
SIGN = [[(9,0),(35,0),(35,4),(40,4),(40,12),(44,12),(44,28),(38,28),(38,32),(33,32),(33,36),(11,36),(11,32),(6,32),(6,28),(0,28),(0,12),(4,12),(4,4),(9,4)], [(11,8),(11,12),(8,12),(8,24),(12,24),(12,28),(32,28),(32,24),(36,24),(36,12),(33,12),(33,8)], [(15,13),(19,13),(19,22),(15,22)], [(25,13),(29,13),(29,22),(25,22)]]
z = np.zeros((144, 176), np.uint8); cv2.fillPoly(z, [np.array(p, np.int32)*4 for p in SIGN], 1); SIGN = np.kron(z[2::4, 2::4], np.ones((2, 2), np.uint8)).astype(bool)
def eye(gx=0, gy=0, shut=0.):
    """gx, gy: where it looks, in dots; shut: 0 open .. 1 closed. Gives the picture and what of it is not the open eye"""
    N, h = W//DOT, EYE//DOT; yy, xx = np.mgrid[0:h, 0:N]; u = (xx-141)/118.; k = np.clip(1-u*u, 0, 1); U, V = 52-38*k**.62-4*u, 52+30*k**.8-4*u; U = U+(V-U)*shut; op = (yy > U) & (yy < V) & (np.abs(u) < 1); ix, iy, ir = 141+gx, 46+gy, 33; d = np.hypot(xx-ix, yy-iy); a = np.arctan2(yy-iy, xx-ix); nz = noise(300, 1.5, 6)
    skin = .30+.20*np.exp(-((yy-U+9)/6.)**2)-.24*np.exp(-((yy-U+3)/3.)**2)-.16*np.exp(-((yy-V-5)/4.)**2)-np.abs(xx-141)/141*.2+(nz[:h, :N]-.5)*.25-np.clip((14-yy)/20, 0, 1)*.2; o = dith(np.clip(skin, 0, .8)*np.clip(1-(yy-74)/15., 0, 1), [BLACK, LINE, '#A33B32', '#F0B08A'])
    wh = dith(np.clip(1.05-np.abs(u)*.75-np.clip(1-(yy-U)/16, 0, 1)*.6, 0, 1), [BLACK, '#6A5A58', CREAM]); o[op] = wh[op]
    L = np.clip(.25+nz[(np.abs(a*30)).astype(int) % 300, (d*.5).astype(int) % 300]*.9-np.abs(d-26)/40+.25*np.sin(a*46), 0, 1)*np.clip((yy-U)/12, .25, 1); q = dith(L, ['#1A0A06', '#B8401A', AMBER, '#FFE0A0']); m = op & (d < ir); o[m] = q[m]; o[op & (np.abs(d-ir) < 1.2)] = hx(BLACK); o[op & (d < 18.5)] = hx(BLACK)
    im = o.repeat(DOT, 0).repeat(DOT, 1); lid = (~op).repeat(DOT, 0).repeat(DOT, 1).astype(np.uint8)*255; y, x = iy*3-36, ix*3-44; vis = op.repeat(DOT, 0).repeat(DOT, 1)[y:y+72, x:x+88]; im[y:y+72, x:x+88][SIGN & vis] = hx('#FFF1DC'); r = np.random.default_rng(2)
    for t in np.linspace(-.93, .95, 46):   # lashes
        c = (1-t*t); y0 = 52-38*c**.62-4*t; y0 += (52+30*c**.8-4*t-y0)*shut; ln = (9+7*c)*r.uniform(.8, 1.1)*(1-1.7*shut); P = np.array([((141+118*t+t*ln*.8*s*s+t*3*s)*48, (y0+1.5-ln*s+2.5*s*s)*48) for s in np.linspace(0, 1, 8)], np.int32); [cv2.polylines(m, [P], False, c, 4, cv2.LINE_AA, 4) for m, c in ((im, hx(BLACK)), (lid, 255))]
    return im, lid
def data(im, lid=None):
    b = io.BytesIO(); p = Image.fromarray(im).quantize(24, dither=Image.Dither.NONE).convert('RGB'); lid is None or p.putalpha(Image.fromarray(lid)); p.save(b, 'WEBP', lossless=True, quality=100, method=6); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
pc = lambda t: f'{100*t/T:.2f}%'.replace('.00', '')
RM = '@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
HEAD = lambda y0, w, h: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {y0} {w} {h}" width="{w}" height="{h}" preserveAspectRatio="none" style="background:{BLACK};overflow:visible">'+f'<path fill="{BLACK}" d="M-9 {y0-9}h{w+18}v{h+18}H-9z"/>'*8   # browsers soften the edge of a picture; eight coats of ground keep a light page from shining through the joints
def eye_svg(still=False):
    """still frames laid over each other; each is shown for its part of the clock"""
    show = []; a = .07; prev = (0, 0)
    for _, t0, t1, g in GAZE: show.append(((round((prev[0]+g[0])/2), round((prev[1]+g[1])/2), 0), [(t0, t0+a)])); show.append(((*g, 0), [(t0+a, t1)])); prev = g
    e = GAZE[-1][2]; show.append(((4, 6, 0), [(e, e+a)]))
    css, body = '', f'<image width="{W}" height="{EYE}" href="{data(eye()[0])}"/>'
    if still: return HEAD(0, W, EYE)+body+'</svg>'
    for i, (k, ts) in enumerate(show):
        s = ''.join(f'{pc(x)}{{opacity:1}}{pc(y)}{{opacity:0}}' for x, y in ts); css += f'@keyframes f{i}{{0%{{opacity:0}}{s}to{{opacity:0}}}}.f{i}{{animation-name:f{i}}}'; body += f'<image class="f f{i}" width="{W}" height="{EYE}" href="{data(eye(*k)[0])}"/>'
    for j, (_, _, c) in enumerate(LID):
        body += f'<defs><image id="l{j}" width="{W}" height="{EYE}" href="{data(*eye(0, 0, c))}"/></defs><use class="h b0{j}" href="#l{j}"/><use class="h b1{j}" href="#l{j}"/>'
        for n, (P, ts) in enumerate(BLINKS.items()): css += f'@keyframes b{n}{j}{{0%{{opacity:0}}'+''.join(f'{100*(t+LID[j][0])/P:.3f}%{{opacity:1}}{100*(t+LID[j][1])/P:.3f}%{{opacity:0}}' for t in ts)+f'to{{opacity:0}}}}.b{n}{j}{{animation:b{n}{j} {P}s step-end infinite}}'
    return HEAD(0, W, EYE)+f'<style>.h{{opacity:0}}.f{{opacity:0;animation:{T:g}s step-end infinite}}{css}{RM}</style>{body}</svg>'
# ---- words as outlines
@functools.lru_cache(None)
def font(file, **ax): f = TTFont(os.path.join(FONTS, file)); f = instancer.instantiateVariableFont(f, {a.axisTag: dict(ax).get(a.axisTag, a.defaultValue) for a in f['fvar'].axes}); return f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm
MONO, BOLD, SERIF = ('CascadiaMono.ttf', dict(wght=400)), ('CascadiaMono.ttf', dict(wght=600)), ('SitkaVF-Italic.ttf', dict(opsz=27.5, wght=400))
def text(t, f, size, x, y, cls='', fill=CREAM):
    gs, cm, u = font(f[0], **f[1]); k = size/u; o = ''
    for c in t: p = SVGPathPen(gs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')); g = gs[cm[ord(c)]]; g.draw(TransformPen(p, (k, 0, 0, -k, x, y))); o += p.getCommands(); x += g.width*k
    return f'<path {f"class={chr(34)}{cls}{chr(34)} " if cls else ""}fill="{fill}" d="{o}"/>'
def svg(w, y0, h, body, css=''): return HEAD(y0, w, h)+f'{f"<style>{css}{RM}</style>" if css else ""}{body}</svg>'
H2 = W//2; LEFT = text('Puny', SERIF, 204, 12, 158, fill=AMBER)+text('Dameker Aktanov', MONO, 25, 28, 232, fill=DIM)+text('@pvnyz', BOLD, 31, 28, 268)
def strip(i):
    """a quarter of the big name; at the joints it is painted a few times more, so no dark hairline cuts the letters"""
    y = i*ROW; return svg(H2, y, ROW, f'<clipPath id="c"><path d="M0 {y-9}h{H2}v9.6H0zM0 {y+ROW-.6:g}h{H2}v9.6H0z"/></clipPath><g id="p">{LEFT}</g><g clip-path="url(#c)">{"<use href=%s#p%s/>" % (chr(34), chr(34))*6}</g>')
def row(i, key, l, still=False):
    _, t0, t1, _ = GAZE[i]; a, b = pc(t0+.05), pc(t1); e = .18
    k = lambda n, off, on: f'@keyframes {n}{{0%,{a}{{{off}}}{pc(t0+.05+e)},{b}{{{on}}}{pc(t1+e)},to{{{off}}}}}'
    css = k('n', f'fill:{CREAM}', f'fill:{AMBER}')+k('t', f'fill:{DIM}', f'fill:{CREAM}')+k('m', 'transform:none', 'transform:translateX(16px)')+k('s', 'opacity:0;transform:translateX(-10px)', 'opacity:1;transform:none')+f'.n{{animation:n {T:g}s infinite}}.t{{animation:t {T:g}s infinite}}.m{{animation:m {T:g}s infinite}}.s{{opacity:0;animation:s {T:g}s infinite}}'
    dot = lambda x, y: f'M{x} {y}h4v4h-4z'; arrow = ''.join(dot(x, y) for x, y in ((9, 22), (13, 26), (17, 30), (13, 34), (9, 38)))
    return svg(H2, 0, ROW, ('' if still else f'<path class="s" fill="{AMBER}" d="{arrow}"/>')+f'<g class="m">{text(NAMES[key], BOLD, 35, 14, 40, "n")}{text(WORDS[l][key], MONO, 22, 15, 63, "t", DIM)}</g>'+(f'<path fill="{LINE}" d="M14 {ROW-1}h385v1H14z"/>' if i < 3 else ''), '' if still else css)
def readme(l):
    A = lambda u, f, w, alt: f'<a href="{u}">'+(lambda i: i if f[:4] == 'puny' else f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/still/{f}.svg">{i}</picture>')(f'<img src="assets/{f}.svg" width="{w}%" align="top" alt="{alt}">')+'</a>'; o = A(SITE+('/' if l == 'ru' else '/en/'), 'eye', 100, 'Caliginous')
    for i, (k, n) in enumerate(NAMES.items()): o += A(TG, f'puny-{i+1}', 50, 'Puny, Dameker Aktanov, @pvnyz' if i == 0 else '')+A(LINKS(l)[k], f'{k}-{l}', 50, f'{n}: {WORDS[l][k]}')
    s = '<a href="README.md">In English</a> · <a href="src/build.py">как это сделано</a>' if l == 'ru' else '<a href="README.ru.md">По-русски</a> · <a href="src/build.py">how it is made</a>'
    open(os.path.join(ROOT, 'README.ru.md' if l == 'ru' else 'README.md'), 'w', encoding='utf-8', newline='\n').write(f'<p>{o}</p>\n\n<sub>{s}</sub>\n')
if __name__ == '__main__':
    F = {'eye': eye_svg(), **{f'puny-{i+1}': strip(i) for i in range(4)}, **{f'{k}-{l}': row(i, k, l) for l in WORDS for i, k in enumerate(NAMES)}, 'still/eye': eye_svg(True), **{f'still/{k}-{l}': row(i, k, l, True) for l in WORDS for i, k in enumerate(NAMES)}}
    for n, s in F.items(): open(os.path.join(OUT, n+'.svg'), 'w', encoding='utf-8', newline='\n').write(s); print(n, len(s)//1024, 'KB', end='  ')
    [readme(l) for l in WORDS]; print()
