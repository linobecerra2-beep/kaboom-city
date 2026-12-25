# Movimientos de la gente de Kaboom City: esqueleto de Blender con cinemática inversa en las piernas (los pies apoyan de verdad).
# Uso: blender --background --factory-startup --python animar.py -- <salida.json>
import bpy, sys, os, math, json
from mathutils import Vector, Matrix, Quaternion, Euler
SAL = sys.argv[sys.argv.index('--')+1]; PI = math.pi
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30
G2B = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
def g(v): return G2B.transposed() @ Vector(v)
def gm(m): return G2B.transposed() @ m.to_3x3() @ G2B
ar = bpy.data.objects.new('gente', bpy.data.armatures.new('gente')); bpy.context.collection.objects.link(ar); bpy.context.view_layer.objects.active = ar; bpy.ops.object.mode_set(mode='EDIT')
def hueso(n, a, c, padre=None, junto=False):
    e = ar.data.edit_bones.new(n); e.head, e.tail = a, c; e.roll = 0
    if padre: e.parent = ar.data.edit_bones[padre]; e.use_connect = junto
hueso('pelvis', (0, 0, .9), (0, 0, 1.0)); hueso('torso', (0, 0, 1.0), (0, 0, 1.45), 'pelvis'); hueso('cabeza', (0, 0, 1.47), (0, 0, 1.7), 'torso')
for s, n in ((-1, 'L'), (1, 'R')):
    hueso('brazo'+n, (s*.215, 0, 1.42), (s*.215, 0, 1.09), 'torso'); hueso('ante'+n, (s*.215, 0, 1.09), (s*.215, 0, .76), 'brazo'+n, True)
    hueso('muslo'+n, (s*.1, 0, .9), (s*.1, .012, .45), 'pelvis'); hueso('pierna'+n, (s*.1, .012, .45), (s*.1, 0, 0), 'muslo'+n, True)
bpy.ops.object.mode_set(mode='POSE'); PB = ar.pose.bones; PIE = {}
for b in PB: b.rotation_mode = 'YXZ' if b.name in ('pelvis', 'torso', 'cabeza') else 'QUATERNION'
for s, n in ((-1, 'L'), (1, 'R')):
    e = bpy.data.objects.new('pie'+n, None); bpy.context.collection.objects.link(e); PIE[n] = e; p = bpy.data.objects.new('polo'+n, None); bpy.context.collection.objects.link(p); p.location = (s*.12, 3, .5)
    k = PB['pierna'+n].constraints.new('IK'); k.target = e; k.pole_target = p; k.pole_angle = PI/2; k.chain_count = 2; k.iterations = 200
REST = {b.name: b.bone.matrix_local.copy() for b in PB}

def borrar():
    for o in [ar, *PIE.values()]: o.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
def cuerpo(f, alto=.88, lado=0, py=0, pr=0, ty=0, tl=0, tr=0, cy=0, cx=0):
    """alto/lado de la cadera; giro y caída de la pelvis; giro, inclinación adelante y de lado del torso; cabeza."""
    p = PB['pelvis']; p.location = REST['pelvis'].inverted().to_3x3() @ Vector((lado, 0, alto-.9)); p.rotation_euler = (0, py, pr); p.keyframe_insert('location', frame=f); p.keyframe_insert('rotation_euler', frame=f)
    t = PB['torso']; t.rotation_euler = (-tl, ty-py, tr-pr); t.keyframe_insert('rotation_euler', frame=f); c = PB['cabeza']; c.rotation_euler = (tl*.8-cx, cy-ty, -tr*.7); c.keyframe_insert('rotation_euler', frame=f)
def pie(n, f, y, z, x=None, lin=False):
    e = PIE[n]; s = -1 if n == 'L' else 1; e.location = (s*(.085 if x is None else x), y, z); e.keyframe_insert('location', frame=f)
def rot(p, a):   # brazo: abrir (z del juego) y luego levantar (x del juego), en ejes del juego
    return Matrix.Rotation(p, 3, 'X') @ Matrix.Rotation(a, 3, 'Z')
def brazo(n, f, p, a, ex, ez=0):
    """p adelante, a abre (positivo = hacia la derecha), ex dobla el codo, ez codo hacia un lado. Relativo al torso."""
    A = rot(p, a); B = A @ Matrix.Rotation(ez, 3, 'Z') @ Matrix.Rotation(ex, 3, 'X')
    for nom, M, padre in (('brazo', A, None), ('ante', B, A)):
        b = PB[nom+n]; r = REST[nom+n].to_3x3(); W = G2B @ M @ G2B.transposed(); V = G2B @ padre @ G2B.transposed() if padre else Matrix.Identity(3)
        q = (r.inverted() @ V.inverted() @ W @ r).to_quaternion(); o = b.rotation_quaternion; q = -q if q.dot(o) < 0 else q; b.rotation_quaternion = q; b.keyframe_insert('rotation_quaternion', frame=f)
def curvas(ciclo):
    """Curvas suaves y, en los ciclos, que se repiten sin salto."""
    for o in [ar, *PIE.values()]:
        ac = o.animation_data and o.animation_data.action
        if not ac: continue
        for lay in ac.layers:
            for st in lay.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED' if o is ar else 'AUTO'
                        if ciclo: fc.modifiers.new('CYCLES')
                        fc.update()
def lados(M):    # (giro, apertura) de un vector hueso en un marco del juego
    pass
def ang(T, a, b):
    d = T.transposed() @ a.normalized(); f = T.transposed() @ b.normalized(); s = math.asin(max(-1, min(1, d.x))); p = math.atan2(-d.z, -d.y)
    c, q = math.cos(-p), math.sin(-p); f = Vector((f.x, f.y*c-f.z*q, f.y*q+f.z*c)); c, q = math.cos(-s), math.sin(-s); f = Vector((f.x*c-f.y*q, f.x*q+f.y*c, f.z))
    sg = -1 if f.y > 0 and abs(f.x) < abs(f.z) else 1; h = sg*math.hypot(f.x, f.y); return p, s, math.atan2(-f.z, h), math.atan2(f.x*sg, -f.y*sg)
def tomar(nom, n, m, avance=0, ciclo=True):
    """m muestras del clip de n cuadros. Canales: J0-15, alto, lado, giro cadera, giro torso, inclinación, ladeo, giro cabeza."""
    curvas(ciclo); K = [[] for _ in range(23)]; err = erb = 0
    for i in range(m):
        f = n*i/(m if ciclo else m-1)+(n*2 if ciclo else 0); sc.frame_set(int(f), subframe=f-int(f)); dg = bpy.context.evaluated_depsgraph_get(); E = ar.evaluated_get(dg).pose.bones
        R = {k: gm(E[k].matrix @ REST[k].inverted()) for k in ('pelvis', 'torso', 'cabeza')}; V = {k: g(E[k].tail-E[k].head) for k in REST}
        pq = R['pelvis'].to_euler('ZXY'); PY = Matrix.Rotation(pq.y, 3, 'Y'); te = R['torso'].to_euler('ZXY'); T = R['torso']; he = R['cabeza'].to_euler('ZXY')
        # el juego rearma el torso como giro(y)·inclinación(x)·ladeo(z): tiene que dar lo mismo
        Q = Matrix.Rotation(te.y, 3, 'Y') @ Matrix.Rotation(te.x, 3, 'X') @ Matrix.Rotation(te.z, 3, 'Z'); erb = max(erb, max(abs(Q[r][c]-T[r][c]) for r in range(3) for c in range(3)))
        aL, aR, lL, lR = ang(T, V['brazoL'], V['anteL']), ang(T, V['brazoR'], V['anteR']), ang(PY, V['musloL'], V['piernaL']), ang(PY, V['musloR'], V['piernaR'])
        h = g(E['pelvis'].head); J = [aL[0], aR[0], lL[0], lR[0], aL[2], aR[2], lL[2], lR[2], aL[1], aR[1], lL[1], lR[1], aL[3], aR[3], lL[3], lR[3]]
        for c, x in enumerate(J+[h.y-.9, h.x, pq.y, te.y, te.x, te.z, he.y-te.y]): K[c].append(x)
        for q in 'LR': err = max(err, (E['pierna'+q].tail-PIE[q].evaluated_get(dg).matrix_world.translation).length)
    print('CLIP %-9s muestras %2d  cadera %.3f..%.3f  rodilla %.2f..%.2f  muslo %.2f..%.2f  codo %.2f..%.2f  error de pie %.3f torso %.4f' % (nom, m, min(K[16])+.9, max(K[16])+.9, min(K[6]+K[7]), max(K[6]+K[7]), min(K[2]+K[3]), max(K[2]+K[3]), min(K[4]+K[5]), max(K[4]+K[5]), err, erb))
    OUT.append({'n': nom, 'm': m, 'av': avance, 'c': int(ciclo), 'k': [[round(x, 4) for x in c] for c in K]}); borrar()
OUT = []

# ---- caminar: 32 cuadros, dos pasos. Contacto derecho en 0, izquierdo en 16 ----
def caminar(nom, paso, girop, girot, vaiven, abre, codo, ancho, brz, incl, alza=.12):
    a = paso/3.47; N = 32      # el pie retrocede lo mismo que avanza el cuerpo: no patina
    for n, d in (('R', 0), ('L', 16)):
        for f, y, z in ((0, a*1.0, 0), (5, a*.46, 0), (10, -a*.08, 0), (15, -a*.62, .002), (19, -a*1.06, .035), (22, -a*.95, .11), (25, -a*.2, alza), (28, a*.72, alza*.6), (30, a*1.02, .035)): pie(n, (f+d) % N, y, z, ancho)
        pie(n, (0+d) % N+N, a, 0, ancho) if (0+d) % N == 0 else None
    for f in range(0, N+1, 4):
        t = 2*PI*f/N; c, s = math.cos(t), math.sin(t); c2 = math.cos(2*t-.55)
        cuerpo(f, .862-.019*c2, vaiven*s, girop*c, -vaiven*1.4*s, -girot*c, incl, vaiven*.5*s, -girot*.15*c)
        l = math.cos(t-.35); brazo('R', f, -brz*c-.02, abre, codo+codo*.75*max(0, -l)); brazo('L', f, brz*c-.02, -abre, codo+codo*.75*max(0, l))
    tomar(nom, N, 32, paso)
caminar('camina', 1.12, .085, .11, .017, .08, .24, .085, .42, .03); caminar('caminaF', 1.04, .15, .12, .03, .13, .34, .045, .36, .015, .1); caminar('cansado', .9, .06, .06, .026, .06, .16, .1, .2, .13, .07)

# ---- correr: 24 cuadros, con fase de vuelo ----
def correr(nom, paso, incl, brz, codo, alto=0, agita=0):
    N = 24
    for n, d in (('R', 0), ('L', 12)):
        for f, y, z in ((0, .3, .01), (3.5, -.06, 0), (7, -.42, .06), (9, -.5, .2), (12, -.3, .46), (16, .12, .44), (19.5, .4, .27), (22, .42, .1)): pie(n, (f+d) % N, y, z, .06)
        if d == 0: pie(n, N, .3, .01, .06)
    for f in range(0, N+1, 2):
        t = 2*PI*f/N; c, s = math.cos(t), math.sin(t); c2 = math.cos(2*t-1.83)
        cuerpo(f, .862-.036*c2, .012*s, .16*c, -.03*s, -.24*c, incl, .02*s, -.03*c, .06)
        if agita: w = math.sin(t*2)*.22; brazo('R', f, 2.5+.35*c, .32+w*.5, .75+w); brazo('L', f, 2.45-.35*c, -.32+w*.5, .75-w)
        else: brazo('R', f, -brz*c-.15, .1+.1*max(0, -c), codo-.25*c); brazo('L', f, brz*c-.15, -.1-.1*max(0, c), codo+.25*c)
    tomar(nom, N, 24, paso)
correr('corre', 2.5, .2, .85, 1.5); correr('panico', 2.35, .1, 0, 0, 0, 1)

# ---- quietos: los pies clavados, el peso pasa de una pierna a la otra y respira ----
def quieto(nom, gesto):
    N = 180
    for n in 'LR': pie(n, 0, .03 if n == 'R' else -.03, 0, .11); pie(n, N, .03 if n == 'R' else -.03, 0, .11)
    for f in range(0, N+1, 10):
        t = 2*PI*f/N; w = math.sin(t); w = math.copysign(abs(w)**.45, w); r = math.sin(t*3)
        cuerpo(f, .893-.012*abs(w), .036*w, .05*w, -.045*w, .03*w, -.01+.012*r, .02*w, .3*math.sin(t+.6)+.15*math.sin(2*t), .03*r)
        if gesto == 0: brazo('R', f, .04+.02*r, .09+.02*w, .22+.03*r); brazo('L', f, .02-.02*r, -.09+.02*w, .2-.03*r)
        elif gesto == 1:   # conversa moviendo las manos
            m, q = math.sin(t*5), math.sin(t*4+1); brazo('R', f, .42+.2*m, .12+.1*q, 1.35+.3*q, -.35+.25*m); brazo('L', f, .25+.12*q, -.1-.05*m, 1.0+.35*m, .3+.2*q)
        else: brazo('R', f, -.42+.02*r, .72, 1.5, -1.25); brazo('L', f, .03, -.1+.02*w, .22+.03*r)     # mano en la cintura
    tomar(nom, N, 45, 0)
quieto('quieto', 0); quieto('conversa', 1); quieto('espera', 2)

# ---- poses de manejo y subirse (de pie -> sentado en la moto) ----
def moto(f): cuerpo(f, .80, 0, 0, 0, 0, .3, 0, 0, .1); pie('L', f, .1, .27, .2); pie('R', f, .1, .27, .2); brazo('R', f, .98, .2, .42, .1); brazo('L', f, .98, -.2, .42, -.1)
moto(0); moto(1); tomar('moto', 1, 2, 0, False)
cuerpo(0, .62, 0, 0, 0, 0, -.12, 0, 0); pie('L', 0, .62, .1, .12); pie('R', 0, .66, .12, .12); brazo('R', 0, .98, -.08, .55); brazo('L', 0, .98, .08, .55); cuerpo(1, .62, 0, 0, 0, 0, -.12, 0, 0); tomar('maneja', 1, 2, 0, False)
cuerpo(0, .885); pie('L', 0, 0, 0, .1); pie('R', 0, 0, 0, .1); brazo('R', 0, .05, .1, .25); brazo('L', 0, .05, -.1, .25)
cuerpo(7, .84, -.05, .1, .1, .1, .32, .05); pie('L', 7, 0, 0, .12); pie('R', 7, -.12, .22, .2); brazo('R', 7, .95, .12, .5); brazo('L', 7, 1.0, -.15, .45)
cuerpo(14, .87, -.06, .1, .22, .1, .42, .12); pie('L', 14, 0, 0, .12); pie('R', 14, -.38, .66, .42); brazo('R', 14, 1.05, .2, .4); brazo('L', 14, 1.05, -.18, .4)
cuerpo(20, .85, -.02, 0, .05, 0, .36, .04); pie('L', 20, .02, .03, .16); pie('R', 20, .02, .42, .34); brazo('R', 20, 1.0, .2, .42); brazo('L', 20, 1.0, -.2, .42)
moto(27); tomar('sube', 27, 24, 0, False)
json.dump(OUT, open(SAL, 'w'), separators=(',', ':')); print('GUARDADO', os.path.getsize(SAL))
