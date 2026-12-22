"""One line of liquid metal through the whole profile. All coordinates are page pixels, 846 wide.
python page.py [--draft] [--sweep] [slices...]   -> Blender renders into %TEMP%/puny-metal; compose.py adds words"""
import os, sys, json, math, subprocess, tempfile
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); from kit import *
TMP = os.path.join(tempfile.gettempdir(), 'puny-metal'); os.makedirs(TMP, exist_ok=True)
BLENDER = os.environ.get('BLENDER', r'C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe')
ROWS = dict(name=(0, 500), team=(500, 738), oquvia=(738, 1375), hackfound=(1375, 1828), matstat=(1828, 2085), together=(2085, 2372), write=(2372, 2652)); H = 2652
X = lambda x: round((x-W/2)/100, 4)
Y = lambda y: round(-y/100, 4)
def word(t, size, x, y, w=900, cut=None):
    o = []
    for ch, q in T.layout(t, w, size)[0]:
        P = polys(ch, w, size, x+q, y, 10)
        if cut and ch == cut: P = [np.array([(a, b-40 if b > y-4 else b) for a, b in c]) for c in P]   # the foot hides inside the stream
        o.append([[[X(a), Y(b)] for a, b in c] for c in P])
    return dict(s=size/100, y=Y(y), g=o)
def cat(P, n=12):
    """smooth curve through points; every coordinate (x, y, radius, height) is interpolated"""
    P = [np.array((list(p)+[0])[:4], float) for p in P]; Q = [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]
        for k in range(n): t = k/n; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3))
    return o+[P[-1]]
def tube(P): return [[X(x), Y(y), round(max(r, 2)*.0092+z, 4), round(max(r, 2)/100, 4)] for x, y, r, z in cat(P)]
s = T.fit('PUNY', 900, W-150); base = 100+cap(s); hx = 75
yq = [q for ch, q in T.layout('PUNY', 900, s)[0]][-1]; foot = np.vstack(polys('Y', 900, s, hx+yq, base, 10)); foot = foot[foot[:, 1] > base-4]; fx, fr = foot[:, 0].mean(), np.ptp(foot[:, 0])/2
cx, cy = 176, 1596; ring = lambda r, a: (cx+r*math.cos(math.radians(a)), cy-r*math.sin(math.radians(a)))
coil = [(*ring(62, a), 15, .36 if a < 80 else .12 if a < 120 else 0) for a in range(35, 360, 36)]+[(*ring(62+44*min(1, i/3), 385+i*36), 15, 0) for i in range(6)]
wave = lambda x0, x1, y, a, ph, n=7, r=15: [(x0+(x1-x0)*i/(n-1), y+a*math.sin(ph+(x0+(x1-x0)*i/(n-1))/846*6.6), r) for i in range(n)]
LINE = dict(team=(700, 80, 628, 17, .4), oquvia=(96, 740, 868, 19, 2.2), hackfound=(300, 740, 1716, 13, 1.2), matstat=(728, 86, 1965, 18, .9), together=(96, 740, 2215, 18, 3.4))
WV = {k: wave(*v) for k, v in LINE.items()}
start = [(fx, base-60, fr), (fx, base-10, fr), (fx+2, base+60, fr*.62), (fx+16, base+130, 19), (762, 440, 15), (800, 520, 15), (782, 600, 15)]
neck = [(790, 920, 15), (770, 990, 15), (640, 1025, 16), (500, 1042, 18), (423, 1080, 21)]
main = start+WV['team']+[(36, 662, 15), (24, 748, 15), (44, 838, 15)]+WV['oquvia']+neck
left = [(423, 1080, 20), (330, 1122, 17), (190, 1140, 15), (92, 1182, 14), (74, 1245, 14), (118, 1302, 15), (280, 1336, 17), (423, 1385, 20)]; right = [(W-x, y, r) for x, y, r in left]   # the river of OQUVIA splits in two arms
after = [(423, 1370, 20), (416, 1432, 18), (350, 1510, 15, .2), (270, 1548, 15, .36)]+coil+[(222, 1706, 15)]+WV['hackfound']+[(796, 1738, 15), (820, 1826, 15), (798, 1924, 15)]+WV['matstat']+[(38, 2002, 15), (24, 2086, 15), (44, 2178, 15)]+WV['together']+[(794, 2236, 15), (816, 2290, 15), (806, 2350, 16), (798, 2394, 21), (797, 2412, 17)]
drip = lambda x, l, r: (lambda y: [(x, y, 13), (x+1, y+16, 8), (x+1, y+22+l*.5, 3.4), (x, y+24+l, r), (x, y+24+l+r*.9, r*.8)])(2215+18*math.sin(3.4+x/846*6.6))
twigs = [drip(*v) for v in ((160, 10, 6), (236, 30, 9), (300, 8, 6), (500, 14, 6), (590, 34, 10), (650, 8, 5))]
beads = lambda P, k, sd: (lambda R, C: [(C[i][0]+R.uniform(-1, 1)*46, C[i][1]+R.choice([-1, 1])*R.uniform(26, 44), R.uniform(2.6, 6)) for i in R.choice(len(C)-1, k, replace=False)])(np.random.default_rng(sd), cat(P))
drops = [(84, 352, 22), (132, 372, 9), (300, 52, 19), (208, 66, 8), (560, 352, 15), (806, 60, 11), (812, 392, 8), (797, 2450, 11), (176, 1596, 15), (628, 1482, 24), (676, 1514, 11), (590, 1522, 7), (700, 1454, 7), (540, 1440, 9)]+beads(neck, 5, 3)+beads(left[1:-1], 5, 5)+beads(right[1:-1], 5, 8)
drops = [d for d in drops if d[2]]
ch = T.fit('@pvnyz', 900, 690); hb = 2416+.60*ch
LOGO_R = [[(9,0),(35,0),(35,4),(40,4),(40,12),(44,12),(44,28),(38,28),(38,32),(33,32),(33,36),(11,36),(11,32),(6,32),(6,28),(0,28),(0,12),(4,12),(4,4),(9,4)], [(11,8),(11,12),(8,12),(8,24),(12,24),(12,28),(32,28),(32,24),(36,24),(36,12),(33,12),(33,8)], [(15,13),(19,13),(19,22),(15,22)], [(25,13),(29,13),(29,22),(25,22)]]
faces = [(520, 60, .62), (54, 1492, .62), (752, 2588, .62)]   # small team faces to find
TEAM = (86, 628-36*2.35, 2.35)   # the real Caliginous sign, only extruded; it stands on the stream
S = dict(hero=word('PUNY', s, hx, base, cut='Y'), loft=[[X(x), Y(y), round(r/100, 4)] for x, y, r, _ in cat(start) if y < base+165], span=[Y(base-15), Y(base+145)], flow=[tube(p) for p in (main[2:], left, right, after, *twigs)],
    drops=[[X(x), Y(y), r/100*.8+.02, r/100] for x, y, r in drops], titles=[word('@pvnyz', ch, 54, hb)], faces=[[[[X(x+a*k), Y(y+b*k)] for a, b in c] for c in LOGO_R] for x, y, k in faces if k], sign=[[[X(TEAM[0]+a*TEAM[2]), Y(TEAM[1]+b*TEAM[2])] for a, b in c] for c in LOGO_R],
    lights=[(200, '#2F5BFF', '#FF3A24', 1.05), (640, '#3A4CFF', '#FF3A24', .7), (920, '#7A3BFF', '#3A6BFF', .6), (1230, '#FF4A2C', '#2F6BFF', 1.), (1620, '#C04BFF', '#3A6BFF', .7), (1950, '#1E6BFF', '#27D3FF', .8), (2220, '#17C9A0', '#2F8BFF', .7), (2530, '#2F5BFF', '#FF3A24', 1.05)])
def shape(c, w=900): return [np.array(p)/1000 for p in polys(c, w, 1000, 0, 0, 12)], T.bounds(c, w)[1]+.012
def along(t, size, path, x0, x1, lift, align=.5, w=900):
    """set a word on the line of the stream between x0 and x1, `lift` px above its centre; shrinks to fit"""
    C = np.array([p[:2] for p in path]); C = C[np.argsort(C[:, 0])]; C = C[(C[:, 0] >= x0) & (C[:, 0] <= x1)]; C = np.column_stack([C[:, 0], np.convolve(np.pad(C[:, 1], 12, mode='edge'), np.ones(25)/25, 'valid')])
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; wt, w = w, sum(shape(c, w)[1] for c in t); size = min(size, L[-1]/w); u = (L[-1]-w*size)*align; o = []
    for c in t:
        g, a = shape(c, wt); m = u+a*size/2; q = [float(np.interp(m, L, C[:, k])) for k in (0, 1)]; d = [float(np.interp(min(m+20, L[-1]), L, C[:, k])-np.interp(max(m-20, 0), L, C[:, k])) for k in (0, 1)]; n = math.hypot(*d); tx, ty = d[0]/n, d[1]/n; P = []
        for p in g: a_ = (p[:, 0]-a/2)*size; b_ = -p[:, 1]*size+lift; P.append(np.column_stack([q[0]+a_*tx+b_*ty, q[1]+a_*ty-b_*tx]))
        if P: o.append(dict(c=[[[X(x), Y(y)] for x, y in p] for p in P], o=[X(q[0]+lift*ty), Y(q[1]-lift*tx)], a=-math.atan2(ty, tx), s=size/100))
        u += a*size
    return o, size
level = lambda x0, x1, y: [(x, y) for x in np.linspace(x0, x1, 60)]
NAMES = dict(team='Caliginous', oquvia='OQUVIA', hackfound='HackFound', matstat='MatStat Lab', together='Together')
WORDS = dict(en=dict(name='Dameker Aktanov', team='our hackathon team', oquvia=('a lesson starts', 'with a satellite photo'), hackfound='find a hackathon and a team', matstat='statistics you can touch', together='call cameras, set free', write='telegram'),
             ru=dict(name='Дамекер Актанов', team='команда для хакатонов', oquvia=('урок начинается', 'со снимка из космоса'), hackfound='найти хакатон и команду', matstat='статистику можно трогать', together='камеры звонка на свободе', write='телеграм'))
def words(l):
    """a project's name stands on its bend, what it is for lies under it"""
    t = WORDS[l]; up, dn, sm = 17, -66, 46; on = lambda k, x0, x1: along(NAMES[k], 104, cat(WV[k]), x0, x1, up); under = lambda k, x0=70, x1=776: along(t[k], sm, cat(WV[k]), x0, x1, dn, w=780)
    return dict(name=along(t['name'], 66, level(56, 640, 446), 56, 640, 0, 0), team=on('team', 206, 724), team_=under('team'), oquvia=on('oquvia', 84, 756), o1=along(t['oquvia'][0], 50, level(120, 726, 1206), 120, 726, 0, w=780), o2=along(t['oquvia'][1], 50, level(120, 726, 1270), 120, 726, 0, w=780),
        hackfound=on('hackfound', 300, 770), hackfound_=along(t['hackfound'], sm, cat([(60, 1722, 15)]+WV['hackfound']), 64, 764, dn, w=780), matstat=on('matstat', 84, 740), matstat_=under('matstat'), together=on('together', 84, 756), together_=along(t['together'], sm, level(76, 746, 2348), 76, 746, 0, w=780), write=along(t['write'], 62, level(56, 700, 2626), 56, 700, 0, 0))
if __name__ == '__main__':
    a = sys.argv[1:]; dr = '--draft' in a; n = [x for x in a if x in ROWS] or list(ROWS); sw = '--sweep' in a; f = os.path.join(TMP, f'job-{os.getpid()}.json')
    l = 'ru' if 'ru' in a else 'en'; Z = words(l); print(l, {k: round(v[1]) for k, v in Z.items()})
    json.dump(dict(S, words=[g for v in Z.values() for g in v[0]], W=W/100, H=H/100, px=1280, pct=60 if dr else 100, spp=48 if dr else 320, shots=[dict(y0=ROWS[x][0]/100, y1=ROWS[x][1]/100, out=os.path.join(TMP, f'{x}-{l}.png')) for x in n] if not sw else [dict(y0=0, y1=ROWS['name'][1]/100, sweep=i/8, out=os.path.join(TMP, f'sweep{i}.png')) for i in range(8)]), open(f, 'w'))
    r = subprocess.run([BLENDER, '--background', '--factory-startup', '--python', os.path.join(D, 'metal.py'), '--', f], capture_output=True, text=True, encoding='utf-8', errors='replace'); print('\n'.join(l for l in (r.stdout+r.stderr).splitlines() if l.startswith(('OK', 'FAIL', '  File', 'Traceback')) or 'Error' in l and 'HIP' not in l))
