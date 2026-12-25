# Adornos de calle de Kaboom City hechos en Blender. Uso:
#   blender --background --python calle.py -- <carpeta de salida> [nombre,nombre] [foto.jpg]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kb import *
A = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['.']
H = PI/2; NEG, CROMO, GRIS, HIERRO = '#141517', '#b9bdc2', '#6d7278', '#3c4046'

def moto():
    m = Modelo('moto'); R = '#b3121b'
    def rueda(z, w):
        m.torno([(.215, -w*.8), (.262, -w), (.292, -w*.62), (.302, 0), (.292, w*.62), (.262, w), (.215, w*.8)], (0, .302, z), '#17181a', (0, 0, H), 20, 50)
        m.torno([(.218, -w*.8), (.2, -w*.55), (.2, w*.55), (.218, w*.8)], (0, .302, z), '#2a2b2e', (0, 0, H), 20, 30)
        for k in range(5):
            a = k/5*2*PI; m.tubo([(0, .302+.04*math.cos(a), z+.04*math.sin(a)), (0, .302+.205*math.cos(a+.12), z+.205*math.sin(a+.12))], [.024, .015], '#8d9197', 4)
        m.cil(.05, .05, .13, (0, .302, z), '#5c6066', (0, 0, H), 10, .01); m.cil(.105, .105, .008, (w+.012, .302, z), CROMO, (0, 0, H), 16)
    rueda(.62, .048); rueda(-.62, .058)
    # horquilla, guardabarros, faro, manubrio, espejos
    for s in (-1, 1):
        m.tubo([(s*.088, .302, .62), (s*.088, .6, .505)], .024, '#2b2c30', 8); m.tubo([(s*.088, .58, .512), (s*.088, .96, .366)], .017, CROMO, 8)
        m.tubo([(s*.02, 1.0, .36), (s*.12, 1.03, .36), (s*.24, 1.06, .31), (s*.36, 1.04, .24)], .012, '#26272a', 6, 2); m.tubo([(s*.27, 1.058, .29), (s*.385, 1.035, .225)], .019, NEG, 8)
        m.tubo([(s*.25, 1.06, .31), (s*.3, 1.18, .33), (s*.33, 1.23, .32)], .006, NEG, 4); m.bola(.055, (s*.34, 1.255, .315), '#1c1d20', (1.1, .7, .28), 1); m.box((.085, .05, .004), (s*.34, 1.255, .298), '#9fb4c4', (.1, 0, 0))
        m.tubo([(s*.09, .86, .47), (s*.17, .87, .49)], .008, NEG, 4); m.bola(.028, (s*.185, .87, .495), '#e88a1a', (1, .8, 1), 1)
        m.tubo([(s*.28, 1.045, .33), (s*.37, 1.02, .3)], .006, CROMO, 4)
    def guarda(z, r, a0, a1, w, col, n=7):
        an = []
        for i in range(n+1):
            a = a0+(a1-a0)*i/n; c, q = math.cos(a), math.sin(a); W = w*(1-.35*abs(2*i/n-1)**3)
            an.append([(x*W, .302+q*(r+d), z+c*(r+d)) for x, d in ((-1, -.02), (-.6, .018), (0, .03), (.6, .018), (1, -.02), (.6, .008), (0, .018), (-.6, .008))])
        m.piel(an, col, 50)
    guarda(.62, .325, .25, 2.75, .066, R); guarda(-.62, .33, 1.2, 3.35, .072, NEG)
    m.bola(.1, (0, .87, .5), '#2a2b2f', (1, .95, .8), 2); m.cil(.088, .088, .02, (0, .87, .572), CROMO, (H, 0, 0), 16); m.bola(.08, (0, .87, .572), '#f4efd9', (1, 1, .3), 2)
    m.box((.2, .07, .08), (0, .985, .43), '#1b1c1f', (-.5, 0, 0), .02); m.cil(.036, .036, .012, (-.045, 1.022, .415), '#e9e6da', (-.5, 0, 0), 10); m.cil(.036, .036, .012, (.045, 1.022, .415), '#e9e6da', (-.5, 0, 0), 10)
    # tanque, asiento, colín y tapas: secciones elípticas a lo largo de z
    def cuerpo(sec, col, n=12, e=.8):
        def pt(z, y, w, h, k): a = 2*PI*k/n; c, q = math.cos(a), math.sin(a); return (w*math.copysign(abs(c)**e, c), y+h*math.copysign(abs(q)**e, q), z)
        m.piel([[pt(z, y, w, h, k) for k in range(n)] for z, y, w, h in sec], col, 60)
    cuerpo([(.36, .84, .045, .05), (.33, .85, .1, .085), (.22, .855, .138, .108), (.08, .84, .142, .1), (-.03, .815, .115, .075), (-.1, .795, .075, .045)], lambda p, n: hx('#f1f1ef') if abs(p.x) > .1 and .8 < p.y < .85 else hx(R))
    m.cil(.032, .032, .015, (0, .965, .2), CROMO, (0, 0, 0), 10)
    cuerpo([(-.05, .815, .07, .03), (-.12, .815, .115, .042), (-.3, .8, .13, .045), (-.42, .825, .125, .05), (-.6, .845, .115, .045), (-.74, .855, .07, .025)], '#1a1a1c', e=.6)
    cuerpo([(-.1, .735, .07, .05), (-.3, .73, .118, .06), (-.55, .76, .115, .055), (-.76, .81, .075, .035), (-.84, .83, .04, .018)], R)
    for s in (-1, 1): m.box((.02, .15, .2), (s*.105, .61, -.2), '#232427', (0, 0, 0), .012); m.tubo([(s*.1, .84, -.62), (s*.13, .885, -.7), (s*.08, .89, -.8), (0, .885, -.82)], .009, '#2d2e31', 5, 2)
    m.box((.13, .05, .03), (0, .77, -.845), '#c0141c', (.2, 0, 0), .01); m.box((.16, .11, .008), (0, .6, -.93), '#efe9d2', (.35, 0, 0)); m.box((.09, .2, .015), (0, .66, -.885), NEG, (.35, 0, 0)); m.letra('AB7K', .045, (0, .6, -.9345), '#1c2a55', (.35, PI, 0), ancho=.12)
    for s in (-1, 1): m.tubo([(0, .72, -.86), (s*.12, .72, -.87)], .007, NEG, 4); m.bola(.026, (s*.13, .72, -.872), '#e88a1a', (1, .8, 1), 1)
    # motor: cárter, cilindro con aletas, culata, tapas, escape
    m.box((.2, .2, .36), (0, .36, -.02), '#55585d', (0, 0, 0), .04, 2); m.cil(.085, .085, .035, (.115, .36, -.06), '#7b7f85', (0, 0, H), 14, .01); m.cil(.075, .075, .035, (-.115, .37, -.02), '#7b7f85', (0, 0, H), 14, .01)
    for k in range(6): m.box((.17, .011, .16), (0, .475+k*.026, .115+k*.008), '#8a8e94' if k % 2 else '#6f7378', (.3, 0, 0))
    m.box((.12, .15, .115), (0, .54, .135), '#4b4e53', (.3, 0, 0)); m.box((.13, .06, .13), (0, .645, .165), '#666a70', (.3, 0, 0), .015); m.box((.09, .09, .1), (0, .6, -.02), '#26272a', (0, 0, 0), .015)
    m.tubo([(.03, .62, .24), (.06, .55, .32), (.09, .38, .32), (.11, .26, .22), (.13, .22, .02), (.15, .25, -.2)], .019, '#a89c86', 7, 2)
    m.tubo([(.15, .25, -.18), (.165, .28, -.3), (.18, .33, -.5), (.195, .38, -.76)], [.022, .043, .048, .042], '#3a3c40', 10); m.tubo([(.195, .38, -.75), (.198, .386, -.79)], .024, CROMO, 8); m.box((.012, .06, .26), (.226, .335, -.5), CROMO, (-.19, 0, 0), .005)
    # chasis, basculante, amortiguadores, estribos y pata
    m.tubo([(0, .93, .38), (0, .6, .32), (0, .3, .22), (0, .22, .05), (0, .23, -.2)], .017, '#1d1e21', 6, 2); m.tubo([(0, .9, .34), (0, .73, -.1), (0, .7, -.5)], .02, '#1d1e21', 6)
    for s in (-1, 1):
        m.tubo([(s*.075, .34, -.16), (s*.08, .302, -.62)], .017, '#2b2c2f', 6); m.tubo([(s*.1, .33, -.54), (s*.105, .7, -.42)], .011, CROMO, 6)
        m.torno([(.023, i*.019) if i % 2 else (.018, i*.019) for i in range(13)], (s*.1015, .41, -.514), '#b51b19', (.32, 0, 0), 7, 20)
        m.tubo([(s*.09, .27, -.05), (s*.22, .27, -.05)], .013, NEG, 6); m.tubo([(s*.1, .4, .3), (s*.22, .46, .28), (s*.24, .34, .27), (s*.1, .26, .2)], .011, CROMO, 5, 2)
    m.box((.02, .05, .42), (-.085, .345, -.4), '#232427', (.08, 0, 0), .008); m.tubo([(-.09, .25, -.02), (-.17, .02, .04)], .01, '#2b2c2f', 5)
    return m

def parada():
    m = Modelo('parada'); AZ, BL = '#1d4f91', '#e8eaec'
    for x in (-1.55, 1.55):
        for z in (-.62, .5): m.box((.075, 2.42, .075), (x, 1.21, z), '#5a6068', bev=.012); m.box((.17, .02, .17), (x, .01, z), '#4a4f56', bev=.005)
        m.box((.05, .06, 1.2), (x, 2.38, -.06), '#5a6068'); m.box((.05, .05, 1.1), (x, .28, -.06), '#5a6068')
    def techo(y, g):
        an = []
        for x in (-1.78, 1.78): an.append([(x, y+.16*math.cos((z+.06)/.9*1.25), z) for z in [-.86+k*1.6/8 for k in range(9)]]+[(x, y-g+.16*math.cos((z+.06)/.9*1.25), z) for z in [-.86+k*1.6/8 for k in range(8, -1, -1)]])
        return an
    m.piel(techo(2.44, .05), BL, 35)
    for x in (-1.79, 1.79): m.piel([[(x+d, p[1]*1, p[2]) for p in techo(2.45, .075)[0]] for d in (-.02, .02)], AZ, 35)
    m.box((3.6, .1, .04), (0, 2.47, .75), AZ, bev=.01); m.letra('PARADA', .066, (0, 2.47, .771), '#f4f4f2')
    # vidrio de atrás en tres paños con marco, y panel de aviso a un lado
    for x in (-1.02, 0, 1.02): m.box((.98, 1.62, .012), (x, 1.34, -.62), lambda p, n: mix('#9fc0cc', '#d3e4ea', (p.y-.5)/1.7)); m.box((.98, .035, .05), (x, 2.17, -.62), '#4a4f56'); m.box((.98, .035, .05), (x, .51, -.62), '#4a4f56')
    for x in (-.51, .51): m.box((.04, 1.7, .05), (x, 1.34, -.62), '#4a4f56')
    m.box((.1, 1.75, 1.02), (-1.55, 1.3, -.06), '#2b2e33', bev=.015)
    for s in (-1, 1):
        X = -1.55+s*.052; m.box((.004, 1.6, .9), (X, 1.3, -.06), lambda p, n: mix('#e85d1f', '#f7c62f', (p.y-.5)/1.6)); q = s*H
        m.bola(.2, (X, 1.52, -.06), '#fff3cf', (.02, 1, 1), 2); m.letra('ALTO', .17, (X+s*.004, .98, -.06), '#7a1410', (0, q, 0)); m.letra('BARINAS', .12, (X+s*.004, .78, -.06), '#7a1410', (0, q, 0))
    # banco de listones con patas
    for k in range(4): m.box((2.2, .03, .085), (.12, .47, -.5+k*.105), '#9a6a3e', bev=.01)
    for k in range(2): m.box((2.2, .085, .03), (.12, .68+k*.13, -.56-k*.015), '#9a6a3e', (-.12, 0, 0), .01)
    for x in (-.85, .12, 1.09): m.tubo([(x, 0, -.2), (x, .43, -.18), (x, .45, -.5), (x, .88, -.6)], .02, HIERRO, 5); m.tubo([(x, 0, -.5), (x, .45, -.5)], .02, HIERRO, 5)
    # señal con el dibujo del autobús
    m.cil(.04, .035, 2.95, (2.05, 1.47, .55), '#9aa0a6', n=8); m.cil(.09, .06, .06, (2.05, .03, .55), '#6d7278', n=8); m.box((.6, .78, .03), (2.05, 2.62, .57), AZ, bev=.012)
    for s in (-1, 1):
        q = 0 if s > 0 else PI; Z = .57+s*.0165
        m.box((.4, .36, .004), (2.05, 2.72, Z), '#f5f5f3', bev=.0018); m.box((.34, .13, .006), (2.05, 2.77, Z), '#27384f'); m.box((.34, .03, .006), (2.05, 2.66, Z), '#f7c62f')
        for x in (-.12, .12): m.cil(.042, .042, .008, (2.05+x, 2.545, Z), '#1b1c1f', (H, 0, 0), 10)
        m.letra('BUS', .12, (2.05, 2.36, Z+s*.002), '#f5f5f3', (0, q, 0))
    return m

def buhonero():
    m = Modelo('buhonero'); r = random.Random(5); MAD = '#8a5a32'
    # carrito: tablero, faldón a rayas, patas, ruedas
    m.box((1.5, .05, .86), (0, .84, 0), MAD, bev=.012); m.box((1.42, .04, .78), (0, .3, 0), '#6d4526')
    for x in (-.68, .68):
        for z in (-.36, .36): m.box((.055, .84, .055), (x, .42, z), '#6d4526', bev=.008)
    n = 14
    for k in range(n): m.box((1.48/n, .36, .012), (-.74+1.48*(k+.5)/n, .64, .432), '#c8261d' if k % 2 else '#f2ece0', (.03 if k % 2 else -.03, 0, 0))
    for s in (-1, 1):
        for k in range(8): m.box((.012, .36, .84/8), (s*.752, .64, -.42+.84*(k+.5)/8), '#c8261d' if k % 2 else '#f2ece0')
        m.torno([(.19, -.02), (.215, -.02), (.215, .02), (.19, .02), (.19, -.02)], (s*.8, .215, -.2), NEG, (0, 0, H), 16, 30); m.cil(.03, .03, .08, (s*.8, .215, -.2), GRIS, (0, 0, H), 8)
        for k in range(4): a = k*PI/4; m.tubo([(s*.8, .215+.2*math.cos(a), -.2+.2*math.sin(a)), (s*.8, .215-.2*math.cos(a), -.2-.2*math.sin(a))], .007, CROMO, 4)
        m.tubo([(s*.6, .86, -.42), (s*.6, .92, -.6), (s*.55, .93, -.66)], .016, GRIS, 5)
    # cajas de madera inclinadas con fruta
    def caja(x, z, w, d, fr, cols, rad, sc=(1, 1, 1)):
        q = m.base; m.base = mat((x, .93, z), (.28, 0, 0))
        for zz in (-d/2, d/2): m.box((w, .1, .016), (0, .02, zz), '#b58a55')
        for xx in (-w/2, w/2): m.box((.016, .1, d), (xx, .02, 0), '#a87b48')
        m.box((w, .014, d), (0, -.03, 0), '#7d5a32')
        nx, nz = int(w/(rad*1.9)), int(d/(rad*1.9))
        for i in range(nx):
            for j in range(nz): m.bola(rad, ((i+.5)*w/nx-w/2+(r.random()-.5)*.012, rad*.75+r.random()*.02, (j+.5)*d/nz-d/2), r.choice(cols), sc, 1, rot=(r.random()*3, r.random()*3, 0))
        m.base = q
    caja(-.5, .16, .42, .44, 0, ['#e8a317', '#e2741c', '#d9b52a'], .052, (1, 1.2, 1)); caja(-.03, .16, .42, .44, 0, ['#f08a1d', '#ee7d12'], .046); caja(.44, .16, .4, .44, 0, ['#c42a1c', '#d23a22'], .046, (1, .88, 1))
    # cambures y patilla
    for k in range(6): a = -.5+k*.2; m.tubo([(-.42+.02*k, 1.09, -.24), (-.42+.1*math.sin(a), 1.02, -.17), (-.42+.17*math.sin(a), .92, -.17)], [.008, .02, .007], '#ecc92c', 5, 2)
    m.bola(.13, (.5, .98, -.25), lambda p, n: hx('#2f6b2b') if math.sin(math.atan2(p.y-.98, p.z+.25)*8) > 0 else hx('#7fb04a'), (1.35, 1, 1), 2)
    # bolsitas colgadas de una cuerda y termo de café
    m.tubo([(-.62, 1.62, -.42), (0, 1.55, -.42), (.62, 1.62, -.42)], .005, '#d8d8d8', 4)
    for k in range(7): m.box((.12, .19, .035), (-.52+k*.173, 1.46-.02*math.cos(k), -.42), r.choice(['#e23b2e', '#f2b51f', '#2f7dc4', '#3aa04a', '#e8622a']), (0, 0, (r.random()-.5)*.2), .014)
    for x in (-.62, .62): m.tubo([(x, .85, -.42), (x, 1.64, -.42)], .014, CROMO, 6)
    m.cil(.06, .055, .24, (.1, .98, -.26), '#1f6f8f', n=12, bev=.015); m.cil(.045, .05, .06, (.1, 1.12, -.26), '#e8e6df', n=12, bev=.01)
    # sombrilla de gajos con caída y faldón
    m.cil(.022, .022, 2.42, (0, 1.21, -.42), '#d9dbdd', n=8); g = 16; V, F = [], []
    prof = [(0, 2.72), (.45, 2.62), (.9, 2.45), (1.32, 2.2), (1.33, 2.08)]
    for i, (rr, y) in enumerate(prof):
        for k in range(g+1): a = k/g*2*PI; q = 1-(.035 if k % 2 else 0)*(i > 1); V.append((rr*q*math.sin(a), y-(.03 if k % 2 and i > 1 else 0), -.42+rr*q*math.cos(a)))
    for k in range(g):
        c = ('#d6322b', '#f3eee2')[(k//2) % 2]; W = []
        for i in range(len(prof)-1):
            a = i*(g+1)+k; b = a+g+1; W.append([V[a], V[b], V[b+1], V[a+1]] if i else [V[a], V[b], V[b+1]])
        vs = [p for f in W for p in f]; fs, o = [], 0
        for f in W: fs.append(tuple(range(o, o+len(f)))); o += len(f)
        dn = [(p[0], p[1]-.006, p[2]) for p in vs]; m.add(vs+dn, fs+[tuple(reversed([i+len(vs) for i in f])) for f in fs], c, 30)
    for k in range(8): a = k/8*2*PI; m.tubo([(0, 2.12, -.42), (.8*math.sin(a), 2.42, -.42+.8*math.cos(a))], .006, '#c9ccd0', 3)
    m.bola(.03, (0, 2.74, -.42), CROMO, sub=1)
    # cava, taburete y cartel
    m.box((.56, .34, .38), (-1.02, .2, .22), '#2560ad', bev=.03, seg=2); m.box((.59, .08, .41), (-1.02, .41, .22), '#eef0f1', bev=.025, seg=2); m.box((.3, .1, .006), (-1.02, .22, .413), '#f2f2f0'); m.letra('HIELO', .06, (-1.02, .22, .418), '#2560ad')
    m.cil(.15, .13, .03, (1.05, .44, -.1), '#d33b2c', n=14, bev=.01)
    for k in range(4): a = k*H+.78; m.tubo([(1.05+.1*math.sin(a), .43, -.1+.1*math.cos(a)), (1.05+.17*math.sin(a), 0, -.1+.17*math.cos(a))], .013, '#d33b2c', 5)
    m.box((.62, .22, .012), (0, .62, .448), '#f7d64a', (0, 0, .03), .004); m.letra('JUGOS', .12, (0, .62, .456), '#8c1712', (0, 0, .03))
    return m

def banco():
    m = Modelo('banco'); MA = '#9a6335'
    for k in range(5): m.box((1.8, .032, .078), (0, .455-.004*abs(k-2), -.2+k*.098), MA if k % 2 else '#8f5a2f', bev=.009)
    for k in range(4): m.box((1.8, .078, .028), (0, .6+k*.1, -.25-k*.032), MA if k % 2 else '#8f5a2f', (-.3, 0, 0), .009)
    for x in (-.78, 0, .78):
        m.tubo([(x, .02, .24), (x, .2, .17), (x, .41, .2), (x, .43, .02), (x, .42, -.2), (x, .56, -.27), (x, .98, -.4)], .021, '#25272a', 6, 2); m.tubo([(x, .02, -.33), (x, .22, -.22), (x, .42, -.18)], .021, '#25272a', 6, 2)
        for z in (.24, -.33): m.box((.07, .025, .1), (x, .0125, z), '#25272a', bev=.006)
        if x: m.tubo([(x, .43, .19), (x, .64, .22), (x, .69, .1), (x, .67, -.12), (x, .7, -.31)], .018, '#25272a', 6, 2)
    return m

def papelera():
    m = Modelo('papelera'); V = '#2e6b45'
    m.cil(.19, .215, .66, (0, .5, 0), '#1c2a22', n=16)
    for k in range(18): a = k/18*2*PI; m.box((.045, .7, .012), (.236*math.sin(a), .5, .236*math.cos(a)), V, (0, a, 0), .004)
    for y in (.17, .5, .84): m.torno([(.225, -.018), (.252, -.018), (.252, .018), (.225, .018), (.225, -.018)], (0, y, 0), '#25573a', n=18, ang=30)
    m.torno([(.2, 0), (.262, 0), (.262, .03), (.23, .055), (.17, .055), (.165, .0)], (0, .855, 0), '#26282b', n=18, ang=30)
    m.cil(.05, .05, .15, (0, .075, 0), '#26282b', n=8); m.cil(.17, .16, .02, (0, .01, 0), '#26282b', n=14)
    m.bola(.075, (.06, .88, .02), '#e9e5da', (1, .7, 1), 1, .5, 2, sem=3); m.box((.07, .13, .07), (-.06, .9, -.03), '#c0392b', (.4, .3, .5), .01); m.box((.13, .11, .01), (0, .55, .246), '#f2f2f0'); m.bola(.03, (0, .55, .252), V, (1, 1, .1), 1)
    return m

def hidrante():
    m = Modelo('hidrante'); R, Y = '#c8201e', '#e3b82a'
    m.torno([(0, 0), (.21, 0), (.21, .045), (.17, .05), (.165, .08), (.13, .1), (.125, .44), (.15, .47), (.155, .5), (.17, .505), (.17, .545), (.145, .55), (.135, .62), (.1, .7), (.05, .74), (0, .745)], (0, 0, 0), R, n=16, ang=35)
    for k in range(8): a = k/8*2*PI; m.cil(.014, .014, .02, (.187*math.sin(a), .055, .187*math.cos(a)), '#8f9399', n=6); m.cil(.012, .012, .02, (.158*math.sin(a), .553, .158*math.cos(a)), '#8f9399', n=6)
    m.cil(.035, .03, .05, (0, .765, 0), Y, n=5)
    for s in (-1, 1): m.cil(.06, .055, .1, (s*.16, .42, 0), R, (0, 0, -s*H), 12, .01); m.cil(.066, .066, .05, (s*.215, .42, 0), Y, (0, 0, H), 8, .01); m.cil(.022, .022, .04, (s*.25, .42, 0), Y, (0, 0, H), 5)
    m.cil(.08, .075, .1, (0, .4, .16), R, (H, 0, 0), 14, .01); m.cil(.088, .088, .055, (0, .4, .22), Y, (H, 0, 0), 8, .012); m.cil(.026, .026, .05, (0, .4, .262), Y, (H, 0, 0), 5)
    m.tubo([(.1, .33, .2), (.13, .28, .2), (.2, .33, .08), (.21, .38, .02)], .007, '#8f9399', 4, 2); m.cil(.27, .29, .03, (0, .015, 0), '#9b9890', n=14)
    return m

def matero():
    m = Modelo('matero'); r = random.Random(11); C = '#aaa498'
    q = .55; an = []
    for y, w in ((0, .46), (.03, .47), (.42, .535), (.46, .56), (.56, .56), (.56, .47), (.5, .465)): an.append([(x*w, y, z*w) for x, z in ((-.86, -1), (.86, -1), (1, -.86), (1, .86), (.86, 1), (-.86, 1), (-1, .86), (-1, -.86))])
    m.piel(an, lambda p, n: mix(C, '#8d877b', .5*noise.noise(Vector(p)*6)+.35), 30, tapas=False); m.box((.9, .02, .9), (0, .5, 0), '#4a3522')
    VE = ['#4a8a36', '#5da544', '#3f7a2e', '#74b552']
    for k in range(135):
        a, e = r.random()*2*PI, r.random(); q = .4*r.random()**.5; b = (q*math.sin(a), .5+.36*r.random()*(1-q), q*math.cos(a)); m.hoja(b, (math.sin(a)*(1-e*.6), .35+e, math.cos(a)*(1-e*.6)), .2+.14*r.random(), .09+.05*r.random(), r.choice(VE), .3+.2*r.random())
    for k in range(9): a = k/9*2*PI+r.random()*.4; m.hoja((.08*math.sin(a), .72, .08*math.cos(a)), (math.sin(a)*.7, 1, math.cos(a)*.7), .55+.15*r.random(), .1, '#4f8f38', .35)
    for k in range(16):
        a = r.random()*2*PI; R = .1+.36*r.random(); y = .8+.32*r.random()*(1-R); c = r.choice(['#d23d6a', '#e0567f', '#f2c12e', '#e8622a']); p = (R*math.sin(a), y, R*math.cos(a))
        for j in range(5): b = j/5*2*PI; m.hoja(p, (math.sin(b), .5, math.cos(b)), .07, .05, c, .1)
        m.bola(.014, (p[0], p[1]+.012, p[2]), '#f6e27a', sub=1)
    return m

def basura():
    m = Modelo('basura')
    def bolsa(x, z, R, c, sem, inc=0):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=1)
        for v in b.verts:
            p = v.co.copy(); a = math.atan2(p.x, p.z); y = p.y; q = 1+.09*noise.noise(p*2.2+Vector((sem, 0, 0)))+.045*math.sin(a*9+sem)*max(0, y+.15)
            cu = max(0, y-.62)/.38; f = q*(1-cu*.62); v.co = Vector((p.x*R*f, max(-.0, (y+.78)*R*.86*(1+.05*q)) + cu*R*.12, p.z*R*f))
        m.bm(b, c, 70, mat((x, 0, z), (inc, sem, 0))); M = mat((x, 0, z), (inc, sem, 0)); t = M @ Vector((0, 1.62*R, 0))
        for k in range(5): a = k/5*2*PI; m.hoja(t-Vector((0, .05, 0)), (math.sin(a), 1.1, math.cos(a)), .15*R/.3, .08, c, .25)
        m.cil(.03, .03, .025, tuple(t-Vector((0, .035, 0))), '#d9b52a', n=7)
    bolsa(0, 0, .34, '#1c1c1f', 1); bolsa(.5, .12, .3, '#232327', 2.3, .12); bolsa(.16, .5, .27, '#2a3f6b', 4.1, -.1)
    def carton(x, z, y, w, h, d, ry, c):
        q = m.base; m.base = mat((x, y, z), (0, ry, 0)); t = .008
        for s in (-1, 1): m.box((w, h, t), (0, h/2, s*d/2), c); m.box((t, h, d), (s*w/2, h/2, 0), mix(c, '#5a4020', .15))
        m.box((w, t, d), (0, .01, 0), mix(c, '#5a4020', .3)); 
        def solapa(ancho, largo, eje, lado, a, c2):
            u = math.sin(a)*largo/2; v = math.cos(a)*largo/2
            if eje == 'z': m.box((ancho, t, largo), (0, h+u, lado*(d/2+v)), c2, (-lado*a, 0, 0))
            else: m.box((largo, t, ancho), (lado*(w/2+v), h+u, 0), c2, (0, 0, lado*a))
        solapa(w, d*.46, 'z', 1, -.45, c); solapa(w, d*.46, 'z', -1, .75, c); solapa(d, w*.4, 'x', 1, -.7, mix(c, '#5a4020', .1)); solapa(d, w*.4, 'x', -1, .25, mix(c, '#5a4020', .1))
        m.box((w+.002, .05, d+.004), (0, h*.5, 0), '#c9ab78'); m.base = q
    carton(-.46, .22, 0, .5, .34, .4, .3, '#a8804e'); carton(-.4, -.32, 0, .36, .26, .3, -.4, '#b38b56')
    for x, z, a in ((.62, -.26, .4), (.74, -.1, 1.9)): m.cil(.032, .032, .19, (x, .033, z), '#3c7a4d', (H, a, 0), 9, .006); m.cil(.012, .011, .07, (x+.12*math.sin(a), .033, z+.12*math.cos(a)), '#3c7a4d', (H, a, 0), 7)
    m.box((.3, .006, .2), (.42, .005, -.42), '#dcd6c8', (0, .5, 0)); m.box((.21, .006, .28), (-.02, .005, .86), '#e6e1d4', (0, -.3, 0))
    return m

def senal():
    m = Modelo('senal'); m.box((.055, 2.5, .055), (0, 1.25, 0), '#a4a7a8', bev=.008); m.cil(.12, .13, .03, (0, .015, 0), '#9b9890', n=10)
    for r, z, c in ((.405, .036, '#f4f4f2'), (.372, .0405, '#c81d25')): m.cil(r, r, .012, (0, 2.36, z), c, (H, 0, 0), 8, a0=PI/8)
    m.cil(.405, .405, .004, (0, 2.36, .0285), '#8b8f92', (H, 0, 0), 8, a0=PI/8); m.letra('PARE', .23, (0, 2.36, .0475), '#f6f6f4', res=2, ancho=.62)
    for y in (2.16, 2.56): m.cil(.014, .014, .01, (0, y, .05), '#8b8f92', (H, 0, 0), 6)
    m.box((.34, .14, .01), (0, 1.86, .036), '#f4f4f2', bev=.003); m.letra('4 VÍAS', .06, (0, 1.86, .042), '#1c1d20')
    return m

def semaforo():
    m = Modelo('semaforo'); N = '#1b1d20'
    m.torno([(.2, 0), (.2, .05), (.13, .07), (.125, .5), (.1, .56), (.085, 5.6), (.08, 6.05), (0, 6.08)], (0, 0, 0), '#4a4f55', n=10, ang=42)
    for k in range(4): a = k*H+.78; m.cil(.018, .018, .05, (.17*math.sin(a), .07, .17*math.cos(a)), '#8b8f92', n=6)
    m.tubo([(0, 5.5, 0), (0, 5.88, -.35), (0, 5.98, -1.2), (0, 6.02, -2.6), (0, 6.03, -4.45)], [.07, .068, .06, .052, .045], '#4a4f55', 8, 2); m.tubo([(0, 4.9, -.04), (0, 5.9, -1.1)], .022, '#4a4f55', 6)
    # caja de tres luces del brazo: las luces (del código) salen en x=±.19, y=5.75/5.40/5.05
    m.box((.3, 1.12, .36), (0, 5.4, -4.3), N, bev=.03, seg=2); m.box((.05, .1, .05), (0, 5.99, -4.3), HIERRO)
    for s in (-1, 1):
        m.box((.012, 1.26, .52), (s*.145, 5.4, -4.3), '#16181a', bev=.004); m.box((.013, 1.28, .025), (s*.146, 5.4, -4.05), '#e6c021'); m.box((.013, 1.28, .025), (s*.146, 5.4, -4.55), '#e6c021')
        for y in (5.75, 5.4, 5.05):
            pt = [(s*.15, y+.165*math.cos(a), -4.3+.165*math.sin(a)) for a in [-1.9+k*3.8/8 for k in range(9)]]; V, F = [], []
            for p in pt: V += [p, (s*.36, p[1]-.02, p[2])]
            for k in range(8): F.append((2*k, 2*k+1, 2*k+3, 2*k+2))
            n = len(V); V += [(x, 5.4+(yy-5.4)*1 + .006*(1 if yy > y else 0), z) for x, yy, z in V]; F += [tuple(reversed([i+n for i in f])) for f in F]; m.add(V, F, N, 50)
    # semáforo de peatón y pulsador
    m.box((.3, .58, .2), (0, 2.62, .2), N, bev=.02); m.box((.22, .2, .01), (0, 2.75, .303), '#7a1b16'); m.box((.22, .2, .01), (0, 2.48, .303), '#1c5a34'); m.box((.11, .17, .07), (0, 1.15, .13), '#e6c021', bev=.01); m.cil(.028, .028, .02, (0, 1.17, .17), '#c81d25', (H, 0, 0), 10); m.box((.34, .5, .2), (.0, .95, -.19), '#7d8389', bev=.015)
    return m

def farola():
    m = Modelo('farola'); G = '#646b73'
    m.torno([(.24, 0), (.24, .05), (.17, .08), (.165, .55), (.13, .62), (.12, 1.5), (.085, 8.9), (.06, 9.1), (0, 9.15)], (0, 0, 0), G, n=10, ang=42); m.box((.13, .3, .02), (0, .32, .165), '#50565d', bev=.005); m.torno([(.36, 0), (.36, .12), (.3, .16), (.0, .16)], (0, 0, 0), '#9b9890', n=10, ang=30)
    for s in (-1, 1):
        m.tubo([(0, 8.45, 0), (0, 8.86, s*.35), (0, 9.0, s*1.1), (0, 9.02, s*1.75)], [.06, .055, .048, .042], G, 8, 2)
        def sec(z, w, h, y): return [(x*w, y+q*h, s*z) for x, q in ((-1, 0), (-.8, .75), (0, 1), (.8, .75), (1, 0), (.8, -.35), (0, -.42), (-.8, -.35))]
        m.piel([sec(1.62, .06, .05, 9.0), sec(1.78, .13, .07, 8.99), sec(2.1, .17, .08, 8.98), sec(2.36, .13, .05, 8.98), sec(2.44, .05, .02, 8.98)], '#50565d', 60); m.box((.2, .02, .44), (0, 8.945, s*2.08), '#f3efdc', luz=1)
    return m

def poste():
    m = Modelo('poste'); C = lambda p, n: mix('#a19d95', '#86827a', .5+.5*noise.noise(Vector(p)*Vector((3, .8, 3)) if False else Vector((p.x*3, p.y*.9, p.z*3))))
    m.torno([(.175, 0), (.168, 1.2), (.15, 3), (.13, 5.4), (.112, 8.46), (0, 8.48)], (0, 0, 0), C, n=9, ang=50)
    for y in (1.55, 1.62): m.torno([(.17, 0), (.17, .03)], (0, y, 0), '#d8b32a', n=9)
    # cruceta de hierro con aisladores donde el código engancha los cables (y 8.1 en x ±.8; y 8.6 al centro)
    m.box((1.86, .09, .07), (0, 7.98, .13), '#6e6a63', bev=.008)
    for s in (-1, 1): m.tubo([(s*.62, 7.96, .13), (0, 7.5, .12)], .016, '#6e6a63', 4)
    def aisl(x, y, z): m.torno([(.012, -.1), (.012, 0), (.05, .0), (.045, .025), (.026, .03), (.05, .045), (.044, .07), (.022, .078), (.036, .09), (.02, .12), (0, .125)], (x, y, z), '#8a4a2c', n=9, ang=35)
    aisl(-.8, 8.03, .13); aisl(.8, 8.03, .13); aisl(0, 8.49, 0)
    # transformador
    m.torno([(0, 0), (.25, 0), (.27, .03), (.27, .72), (.285, .74), (.285, .78), (.2, .86), (0, .88)], (.36, 6.7, 0), '#8b9298', n=14, ang=35)
    for k in range(7): a = -.9+k*.3+H; m.box((.012, .56, .09), (.36+.31*math.sin(a), 7.08, .31*math.cos(a)), '#7b8288', (0, a, 0))
    for x in (.28, .46): m.torno([(.028, 0), (.045, .02), (.028, .04), (.043, .06), (.026, .08), (.04, .1), (.015, .14), (.01, .2)], (x, 7.55, 0), '#7a3d24', n=8, ang=35)
    for y in (6.85, 7.35): m.box((.3, .05, .1), (.14, y, 0), '#5d6267')
    m.tubo([(.28, 7.74, 0), (.2, 7.9, .06), (.0, 7.96, .16)], .008, NEG, 4, 2); m.tubo([(.46, 7.74, 0), (.6, 7.95, .1), (.8, 8.1, .13)], .008, NEG, 4, 2)
    # rollo de cable y caja de teléfono, muy de aquí
    m.torno([(.17+.022*math.cos(a), .022*math.sin(a)) for a in [k/6*2*PI for k in range(7)]], (-.13, 5.85, .16), '#1a1b1d', (H, 0, .2), 14, 60); m.torno([(.13+.018*math.cos(a), .018*math.sin(a)) for a in [k/6*2*PI for k in range(7)]], (-.13, 5.85, .19), '#232427', (H, 0, .2), 12, 60)
    m.box((.3, .4, .16), (0, 4.6, .2), '#7f868c', bev=.012); m.tubo([(.12, 4.4, .16), (.13, 2.5, .13), (.14, .0, .13)], .02, '#77736b', 5)
    return m

TODOS = dict(poste=poste, farola=farola, semaforo=semaforo, banco=banco, papelera=papelera, hidrante=hidrante, parada=parada, matero=matero, basura=basura, senal=senal, moto=moto, buhonero=buhonero)
if __name__ == '__main__':
    q = A[1].split(',') if len(A) > 1 and A[1] != 'todos' else list(TODOS)
    M = [TODOS[n]().cerrar(dist=.35 if n in ('moto', 'papelera', 'hidrante', 'matero') else .6) for n in q]
    exportar(M, os.path.join(A[0], 'calle.bin' if len(q) == len(TODOS) else 'parcial.bin'))
    if len(A) > 2: vista(M, os.path.join(os.path.abspath(A[0]), A[2]), cols=min(len(M), 4), paso=(2.6, 2.9), cel=2.2, res=(1600, 950 if len(M) > 4 else 800), enc=1.0)
