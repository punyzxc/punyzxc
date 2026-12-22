"""Renders -> clickable animated pieces and both READMEs"""
import base64, io; from page import *; from PIL import Image
P = os.path.join(D, '..'); OUT = os.path.join(P, 'assets'); os.makedirs(OUT, exist_ok=True); PX = 1128; K = PX/W; Q = 58
def page(l): im = np.vstack([np.array(Image.open(os.path.join(TMP, f'{n}-{l}.png')).convert('RGB').resize((PX, round(b*K)-round(a*K)), Image.LANCZOS)) for n, (a, b) in ROWS.items()]).astype(float); return ((im-8)*1.08).clip(0, 255).round().astype(np.uint8)
def webp(a, q=Q, **k): b = io.BytesIO(); Image.fromarray(a).save(b, 'WEBP', quality=q, method=6, **k); return b.getvalue()
u64 = lambda d: 'data:image/webp;base64,'+base64.b64encode(d).decode()
def light(i):
    """a pass of light alone -> white with alpha, so it can lie over the picture without blend modes"""
    h = ROWS['name'][1]; a = np.array(Image.open(os.path.join(TMP, f'sweep{i}.png')).convert('RGB').resize((846, h), Image.LANCZOS)).astype(float); m = np.clip(a.max(2, keepdims=True)-40, 0, 255)*255/215; return webp(np.dstack([np.full_like(a, (236, 241, 255)), m]).round().astype(np.uint8), 20, alpha_quality=60)
def route(*p): C = np.vstack([np.array(cat(q))[:, :2] for q in p]); C = C[np.r_[True, np.hypot(*np.diff(C, axis=0).T) > .5]]; return C, float(np.hypot(*np.diff(C, axis=0).T).sum())
DUR, PIECES = 15., [(n, 0, W) for n in ROWS]
def piece(im, n, x0, x1):
    """one clickable cut of the page: the picture, plus a glint that runs down the stream in step with the other cuts"""
    y0, y1 = ROWS[n]; b = webp(im[round(y0*K):round(y1*K), round(x0*K):round(x1*K)]); g = css = ''
    for C, L in ([route(main, left[1:], after[1:])]+([route(main, right[1:], after[1:])] if n == 'oquvia' else [])):
        r = f'M{" ".join(f"{a:.0f} {c-2:.0f}" for a, c in C[::3])}'; ok = [i for i in range(0, len(C), 3) if y0-90 < C[i][1] < y1+90 and x0-90 < C[i][0] < x1+90]; cum = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; i0, i1 = ok[0], ok[-1]
        r = f'M{" ".join(f"{C[i][0]:.0f} {C[i][1]-3:.0f}" for i in range(i0, i1+1, 3))}'; s0, s1 = cum[i0], cum[i1]; a, z = 100*s0/L, 100*min(1, s1/L); far = s1-s0+165
        css += f'@keyframes r{{0%,{a:.2f}%{{stroke-dashoffset:155}}{z:.2f}%,to{{stroke-dashoffset:{155-far:.0f}}}}}'; g += ''.join(f'<path class="r" d="{r}" stroke-dasharray="{l} 9999" stroke-width="{w:.1f}" opacity="{o:.2f}"/>' for l, w, o in [(150-13*k, 12-k*1.25, .05+.022*k) for k in range(9)])
    css += f'.r{{fill:none;stroke:#fff;stroke-linecap:round;animation:r {DUR}s linear 2.2s infinite both}}'
    if n == 'name' and os.path.exists(os.path.join(TMP, 'sweep7.png')): st = .36; g = ''.join(f'<image class="l" style="animation-delay:{.6+i*st:.2f}s" width="{W}" height="{y1}" preserveAspectRatio="none" href="{u64(light(i))}"/>' for i in range(8))+g; css += f'.l{{opacity:0;animation:s {DUR}s linear infinite}}@keyframes s{{0%{{opacity:0}}{100*st/DUR:.2f}%{{opacity:1}}{200*st/DUR:.2f}%,to{{opacity:0}}}}'
    css += '@media(prefers-reduced-motion:reduce){.r,.l{animation:none;opacity:0}}'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:g} {y0} {x1-x0:g} {y1-y0}" width="{x1-x0:g}" height="{y1-y0}"><style>{css}</style><image x="{x0:g}" y="{y0}" width="{x1-x0:g}" height="{y1-y0}" preserveAspectRatio="none" href="{u64(b)}"/>{g}</svg>'
SITE = 'https://caliginous-ochre.vercel.app'
def readme(l):
    e = '' if l == 'ru' else '/en'; link = dict(team=SITE+(e or '')+'/', oquvia='https://oquvia.vercel.app/', hackfound=SITE+e+'/work/hackfound/', matstat=SITE+e+'/work/matstat-lab/', together='https://github.com/punyzxc/together', write='https://t.me/pvnyz'); t = WORDS[l]; o = ''
    for n, a, b in PIECES:
        d = t[n] if isinstance(t[n], str) else ' '.join(t[n]); alt = f'PUNY. {d}' if n == 'name' else f'@pvnyz, {d}' if n == 'write' else f'{NAMES[n]}: {d}'; i = f'<img src="assets/{n}-{l}.svg" width="100%" align="top" alt="{alt}">'; o += f'<a href="{link[n]}">{i}</a>' if n in link else f'<picture>{i}</picture>'
    open(os.path.join(P, 'README.ru.md' if l == 'ru' else 'README.md'), 'w', encoding='utf-8', newline='\n').write(f'<p>{o}</p>\n\n'+open(os.path.join(D, f'text.{l}.md'), encoding='utf-8').read())
if __name__ == '__main__':
    for l in ('en', 'ru'):
        im = page(l); tot = 0; Image.fromarray(im).save(os.path.join(TMP, f'page-{l}.png'))
        for n, a, b in PIECES: d = piece(im, n, a, b).encode(); open(os.path.join(OUT, f'{n}-{l}.svg'), 'wb').write(d); tot += len(d); print(n, len(d)//1024, end=' ')
        readme(l); print('|', l, tot//1024, 'KB raw')
