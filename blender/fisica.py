# Física de Kaboom City simulada con el motor de cuerpos rígidos de Blender (Bullet) y guardada como trayectorias.
# Uso: blender --background --factory-startup --python fisica.py -- <salida.json> [muneco|carro|piedras|caida]
# Coordenadas del juego (x derecha, y arriba, -z adelante) <-> Blender (x, -z, y).
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix, Quaternion, Euler
A = sys.argv[sys.argv.index('--')+1:]; SAL = A[0]; CUAL = [a for a in A[1:] if ':' not in a] or ['muneco', 'carro', 'piedras', 'caida']
PI = math.pi; FPS = 60; sc = bpy.context.scene
G2B = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))            # juego -> Blender
def b(v): return G2B @ Vector(v)
def gq(m): return (G2B.transposed() @ m.to_3x3() @ G2B).to_quaternion()
def g(v): return G2B.transposed() @ Vector(v)

def limpiar(n, sub=12, it=60):
    global sc; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene   # escena nueva: no quedan restos de la simulación anterior
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = n; sc.frame_set(1); sc.gravity = (0, 0, -9.81)
    bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.substeps_per_frame = sub; w.solver_iterations = it; w.point_cache.frame_start = 1; w.point_cache.frame_end = n
def activar(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def cuerpo(nom, V, F, pos, masa, tipo='ACTIVE', forma='CONVEX_HULL', fr=.8, reb=.05, dl=.04, da=.12, capa=None):
    """V en coordenadas del juego, relativas al centro pos."""
    me = bpy.data.meshes.new(nom); me.from_pydata([b(v) for v in V], [], F); me.update(); o = bpy.data.objects.new(nom, me); bpy.context.collection.objects.link(o)
    o.location = b(pos); o.rotation_mode = 'QUATERNION'; bpy.context.view_layer.update(); activar(o); bpy.ops.rigidbody.object_add(type=tipo); r = o.rigid_body
    r.collision_shape = forma; r.mass = masa; r.friction = fr; r.restitution = reb; r.linear_damping = dl; r.angular_damping = da; r.use_margin = True; r.collision_margin = .004; r.use_deactivation = False
    if capa is not None: r.collision_collections = [i in capa for i in range(20)]
    return o
def caja(w, h, d, c=(0, 0, 0)):
    x, y, z = w/2, h/2, d/2; a, q, e = c
    return [(a+i*x, q+j*y, e+k*z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def cilindro(r, w, n=14, eje='x'):
    V = []
    for s in (-1, 1):
        for k in range(n):
            c, q = r*math.cos(2*PI*k/n), r*math.sin(2*PI*k/n); V.append((s*w/2, c, q) if eje == 'x' else (c, s*w/2, q))
    return V, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)]
def suelo(fr=.9, reb=.1):
    V, F = caja(80, 1, 80); return cuerpo('suelo', V, F, (0, -.5, 0), 1, 'PASSIVE', 'BOX', fr, reb, capa=(0, 1))
def lanzar(o, v, w=(0, 0, 0), piv=None, f0=1, f1=6):
    """Los primeros cuadros se mueve con velocidad v (m/s) y giro w (rad/s) alrededor de piv; luego lo suelta la física."""
    M = o.matrix_world.copy(); v, w = b(v), b(w); piv = b(piv) if piv is not None else M.translation.copy(); r = o.rigid_body; r.kinematic = True; r.keyframe_insert('kinematic', frame=f0)
    for f in range(f0, f1+1):
        t = (f-f0)/FPS; R = Matrix.Rotation(w.length*t, 4, w.normalized()) if w.length > 1e-6 else Matrix.Identity(4)
        N = Matrix.Translation(piv+v*t) @ R @ Matrix.Translation(-piv) @ M; o.location = N.translation; o.rotation_quaternion = N.to_quaternion(); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    r.kinematic = False; r.keyframe_insert('kinematic', frame=f1); o.matrix_world = M
def correr(n, obs, cada=2):
    """Avanza cuadro a cuadro y devuelve por objeto la lista de matrices del mundo."""
    R = {o.name: [] for o in obs}
    for f in range(1, n+1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        if (f-1) % cada == 0:
            for o in obs: R[o.name].append(o.evaluated_get(dg).matrix_world.copy())
    return R

# ---------- MUÑECO ARTICULADO ----------
def muneco():
    P = {}
    V, F = caja(.32, .56, .19); P['T'] = cuerpo('T', V, F, (0, 1.17, 0), 34, fr=.75)
    V, F = caja(.17, .25, .2); P['H'] = cuerpo('H', V, F, (0, 1.6, 0), 5, fr=.7, reb=.15)
    for s, n in ((-1, 'L'), (1, 'R')):
        V, F = caja(.085, .31, .085); P['A'+n] = cuerpo('A'+n, V, F, (s*.23, 1.255, 0), 2.4, fr=.6)
        V, F = caja(.07, .34, .07); P['B'+n] = cuerpo('B'+n, V, F, (s*.23, .92, 0), 1.7, fr=.6)
        V, F = caja(.14, .42, .15); P['C'+n] = cuerpo('C'+n, V, F, (s*.1, .675, 0), 8, fr=.7)
        V, F = caja(.1, .4, .11); V2, _ = caja(.09, .06, .25, (0, -.2, -.05)); P['D'+n] = cuerpo('D'+n, V+V2, F, (s*.1, .24, 0), 4, fr=.9)
    def une(a, c, pos, lx, ly, lz, k=(6, 6, 6), am=1.2):
        """Límites y resortes (tono muscular) alrededor de los ejes del juego: x = doblar adelante/atrás, y = torcer, z = abrir."""
        e = bpy.data.objects.new('j'+c, None); bpy.context.collection.objects.link(e); e.location = b(pos); bpy.context.view_layer.update(); activar(e); bpy.ops.rigidbody.constraint_add(type='GENERIC_SPRING'); r = e.rigid_body_constraint
        r.object1 = P[a]; r.object2 = P[c]; r.disable_collisions = True; r.use_override_solver_iterations = True; r.solver_iterations = 80
        for q in 'xyz': setattr(r, 'use_limit_lin_'+q, True); setattr(r, 'limit_lin_%s_lower' % q, 0); setattr(r, 'limit_lin_%s_upper' % q, 0)
        # eje y del juego = z de Blender; eje z del juego = -y de Blender. Bullet mide estos ángulos con el signo contrario
        for q, (lo, hi), kk in (('x', (-lx[1], -lx[0]), k[0]), ('z', (-ly[1], -ly[0]), k[1]), ('y', lz, k[2])):
            setattr(r, 'use_limit_ang_'+q, True); setattr(r, 'limit_ang_%s_lower' % q, lo); setattr(r, 'limit_ang_%s_upper' % q, hi)
            setattr(r, 'use_spring_ang_'+q, True); setattr(r, 'spring_stiffness_ang_'+q, kk); setattr(r, 'spring_damping_ang_'+q, am)
    une('T', 'H', (0, 1.47, 0), (-.7, .6), (-.9, .9), (-.5, .5), (14, 10, 14), 1.6)
    for s, n in ((-1, 'L'), (1, 'R')):
        une('T', 'A'+n, (s*.215, 1.42, 0), (-.9, 2.6), (-.4, .4), (-1.7, .25) if s < 0 else (-.25, 1.7), (3, 6, 3)); une('A'+n, 'B'+n, (s*.23, 1.09, 0), (0, 2.4), (-.1, .1), (-.05, .05), (2.5, 8, 8))
        une('T', 'C'+n, (s*.1, .9, 0), (-.5, 1.9), (-.3, .3), (-.8, .2) if s < 0 else (-.2, .8), (10, 14, 14), 2); une('C'+n, 'D'+n, (s*.1, .45, 0), (-2.3, 0), (-.05, .05), (-.05, .05), (9, 10, 10), 1.6)
    return P
def angulos(T, A_, B_):
    """Brazo o pierna: (giro adelante, apertura, doblez, doblez de lado) como los pide el sombreador nBend del juego."""
    Tq, Aq, Bq = gq(T), gq(A_), gq(B_); d = Tq.inverted() @ (Aq @ Vector((0, -1, 0))); f = Tq.inverted() @ (Bq @ Vector((0, -1, 0)))
    a = math.asin(max(-1, min(1, d.x))); p = math.atan2(-d.z, -d.y) if abs(d.x) < .985 else 0
    c, s = math.cos(-p), math.sin(-p); f = Vector((f.x, f.y*c-f.z*s, f.y*s+f.z*c)); c, s = math.cos(-a), math.sin(-a); f = Vector((f.x*c-f.y*s, f.x*s+f.y*c, f.z))
    sg = -1 if f.y > 0 and abs(f.x) < -f.z*.7+.01 else 1; h = sg*math.hypot(f.x, f.y); ex = math.atan2(-f.z, h); ez = math.atan2(f.x*sg, -f.y*sg); return p, a, ex, ez
def seguido(L):
    for i in range(1, len(L)):
        while L[i]-L[i-1] > PI: L[i] -= 2*PI
        while L[i]-L[i-1] < -PI: L[i] += 2*PI
    return L
# nombre: (velocidad del cuerpo, giro, golpe extra por pieza {pieza: (v)}, segundos)   adelante = -z
CL = {
    'atras1': ((0, 0, .5), (0, 0, 0), {'T': (0, .2, 2.2), 'H': (0, 0, 1.4), 'AL': (0, 0, 2.8)}, 2.2), 'atras2': ((0, 0, .3), (0, .8, 0), {'T': (.4, .2, 1.9), 'AR': (.6, .3, 3.2), 'H': (.3, 0, 1.2)}, 2.2),
    'frente1': ((0, 0, -.7), (0, 0, 0), {'T': (0, .1, -2.1), 'H': (0, 0, -1.4)}, 2.2), 'frente2': ((0, 0, -.5), (0, -.7, 0), {'T': (.4, .1, -1.8), 'AL': (0, .4, -2.6)}, 2.2),
    'izq': ((-.6, 0, 0), (0, 0, 0), {'T': (-2.2, .2, .2), 'H': (-1.4, 0, 0)}, 2.2), 'der': ((.6, 0, 0), (0, 0, 0), {'T': (2.2, .2, -.2), 'H': (1.4, 0, 0)}, 2.2),
    'desploma': ((0, -.1, -.15), (0, .3, 0), {'H': (0, 0, -.7), 'DL': (.2, 0, .3)}, 2.0), 'tropieza': ((0, .4, -4.2), (-1.8, .3, 0), {'DL': (0, .8, .8), 'DR': (0, .4, -.6), 'AL': (0, 1.5, -6), 'AR': (0, 1.8, -6)}, 2.6),
    'atropella1': ((0, 1.6, 4.5), (3.2, .8, .4), {'DL': (0, 1, 9), 'DR': (0, 1.2, 9)}, 3.0), 'atropella2': ((.8, 2.8, 6.2), (4.4, 1.5, 1), {'DL': (0, 2, 11), 'DR': (0, 1.6, 10)}, 4.0),
    'explota1': ((0, 3.2, 4.2), (1.7, .7, .3), {'AL': (-1, 5, 3), 'AR': (1, 4, 4)}, 3.0), 'explota2': ((.4, 5, 7), (-2.8, 1.2, .9), {'AL': (-2, 7, 7), 'DR': (1, 7, 8)}, 3.4), 'explota3': ((-.5, 6.6, 7.6), (3.8, -1.8, 1.6), {'AR': (2, 9, 7), 'DL': (-1, 9, 9)}, 4.0),
    'explota4': ((0, 4.2, 5.4), (.6, 3.6, -2.2), {'AL': (-3, 5, 5), 'AR': (3, 6, 5)}, 3.2)}
def r4(x): return round(x, 4)
def hacer_munecos():
    out = []; q = [a[2:] for a in A if a.startswith('n:')]; CC = {k: v for k, v in CL.items() if not q or k in q[0].split(',')}
    for nom, (v, w, ex, seg) in CC.items():
        n = int(seg*FPS)+1; limpiar(n); suelo(1.0, .05); P = muneco(); piv = (0, .9, 0)
        for k, o in P.items():
            e = ex.get(k); lanzar(o, e if e else v, w, None if e else piv)
        R = correr(n, list(P.values())); m = len(R['T']); K = [[] for _ in range(27)]; q0 = Quaternion((1, 0, 0, 0)); h0 = q0.copy()
        for i in range(m):
            T = R['T'][i]; p = g(T.translation); q = gq(T); q = -q if q.dot(q0) < 0 else q; q0 = q; h = q.inverted() @ gq(R['H'][i]); h = -h if h.dot(h0) < 0 else h; h0 = h
            aL, aR, lL, lR = (angulos(T, R[c+s][i], R[d+s][i]) for c, d, s in (('A', 'B', 'L'), ('A', 'B', 'R'), ('C', 'D', 'L'), ('C', 'D', 'R')))
            # orden J del juego: 0-3 giro (brazo izq, der, pierna izq, der), 4-7 doblez, 8-11 apertura, 12-15 doblez de lado
            J = [aL[0], aR[0], lL[0], lR[0], aL[2], aR[2], lL[2], lR[2], aL[1], aR[1], lL[1], lR[1], aL[3], aR[3], lL[3], lR[3]]
            for c, x in enumerate([p.x, p.y, p.z, q.x, q.y, q.z, q.w, h.x, h.y, h.z, h.w]+J): K[c].append(x)
        for c in range(11, 27): seguido(K[c])
        lo = min(min(g(R[k][-1] @ Vector(c)).y for c in P[k].bound_box) for k in P)
        print('MUNECO %-11s cuadros %d  final: centro (%.2f %.2f %.2f) punto más bajo %.3f  rodillas %.2f..%.2f codos %.2f..%.2f' % (nom, m, K[0][-1], K[1][-1], K[2][-1], lo, min(K[17]+K[18]), max(K[17]+K[18]), min(K[15]+K[16]), max(K[15]+K[16])))
        out.append({'n': nom, 'm': m, 'k': [[r4(x) for x in c] for c in K]})
    return out

# ---------- CARRO QUE ESTALLA: carrocería, capó, maleta, 2 puertas, 4 ruedas, parachoques ----------
def hacer_carros():
    out = []; TAM = {'capo': (1.45, .07, 1.05), 'maleta': (1.35, .07, .75), 'puertaI': (.08, .95, 1.05), 'puertaD': (.08, .95, 1.05), 'parach': (1.7, .22, .16)}
    POS = {'capo': (0, 1.0, -1.5), 'maleta': (0, 1.05, 1.75), 'puertaI': (-.93, .82, -.1), 'puertaD': (.93, .82, -.1), 'parach': (0, .5, -2.28)}
    VAR = [((.2, 5.2, .1), (.5, .5, .7), 1), ((-.8, 6.6, .3), (.6, .6, 2.55), 2), ((.1, 6.4, 1.2), (2.3, -.6, .5), 3), ((.5, 4.6, -.3), (-.6, -1.0, -1.5), 4)]
    for v, w, sem in VAR:
        rn = random.Random(sem*7); n = int(3.2*FPS)+1; limpiar(n, 14, 50); suelo(.85, .18); O = {}
        V, F = caja(1.7, .62, 4.3, (0, -.12, 0)); V2, _ = caja(1.45, .5, 1.9, (0, .42, .2)); O['caja'] = cuerpo('caja', V+V2, F, (0, .78, 0), 900, fr=.75, reb=.12, da=.25, capa=(0,))
        for k, t in TAM.items(): V, F = caja(*t); O[k] = cuerpo(k, V, F, POS[k], 18, fr=.6, reb=.25, da=.1, capa=(1,))
        for i, (x, z) in enumerate(((-.86, -1.38), (.86, -1.38), (-.86, 1.32), (.86, 1.32))): V, F = cilindro(.33, .2); O['rueda%d' % i] = cuerpo('rueda%d' % i, V, F, (x*1.13, .34, z), 16, fr=.9, reb=.5, dl=.05, da=.08, capa=(1,))
        u = lambda a: rn.uniform(-a, a); lanzar(O['caja'], v, w, None, 1, 6)
        lanzar(O['capo'], (u(1.5), 10.5+u(1.5), -2.2+u(1)), (6+u(2), u(2), u(3)), None, 1, 6); lanzar(O['maleta'], (u(1.5), 8+u(1.5), 3.5+u(1)), (-5+u(2), u(2), u(3)), None, 1, 6)
        lanzar(O['puertaI'], (-6.5+u(1.5), 5+u(1.5), u(2)), (u(2), u(2), 5+u(2)), None, 1, 6); lanzar(O['puertaD'], (6.5+u(1.5), 4.5+u(1.5), u(2)), (u(2), u(2), -5+u(2)), None, 1, 6); lanzar(O['parach'], (u(2), 4+u(1), -7+u(1)), (5, u(3), u(3)), None, 1, 6)
        for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))): lanzar(O['rueda%d' % i], (sx*(3.6+u(1.4)), 3.8+u(1.6), sz*(3.4+u(1.6))), (sz*(8+u(3)), u(1.5), u(2)), None, 1, 6)
        R = correr(n, list(O.values())); K = {}
        for k in O:
            L = [[] for _ in range(7)]; q0 = Quaternion((1, 0, 0, 0))
            for M in R[k]:
                p = g(M.translation); q = gq(M); q = -q if q.dot(q0) < 0 else q; q0 = q
                for c, x in enumerate((p.x, p.y, p.z, q.x, q.y, q.z, q.w)): L[c].append(r4(x))
            K[k] = L
        up = gq(R['caja'][-1]) @ Vector((0, 1, 0)); print('CARRO', sem, 'altura máx %.2f' % max(K['caja'][1]), 'final y %.2f' % K['caja'][1][-1], 'techo hacia', [round(x, 2) for x in up], 'ruedas a', [round(math.hypot(K['rueda%d' % i][0][-1], K['rueda%d' % i][2][-1]), 1) for i in range(4)], 'mov final %.4f' % (R['caja'][-1].translation-R['caja'][-6].translation).length)
        out.append({'m': len(R['caja']), 'k': K})
    return out

# ---------- ESCOMBROS QUE CHOCAN ENTRE SÍ Y SE AMONTONAN ----------
def hacer_piedras():
    out = []; N = 44
    for sem, (sube, abre) in ((1, (4.6, 1.3)), (2, (6.2, 1.9)), (3, (3.0, 2.3))):
        rn = random.Random(sem*31); n = int(2.8*FPS)+1; limpiar(n, 8, 24); suelo(.95, .12); O = []; T = []
        for i in range(N):
            t = .16+.34*rn.random()**2.2; a, r = rn.uniform(0, 2*PI), .25+1.25*math.sqrt(rn.random()); y = .3+rn.random()*1.3; f = i % 4; rr = random.Random(100+f)
            V = [Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized()*rr.uniform(.75, 1) for _ in range(12)]; V = [(q.x*t, q.y*t*.75, q.z*t*.9) for q in V]
            me = bpy.data.meshes.new('p'); o = cuerpo('p%d' % i, V, [], (r*math.cos(a), y, r*math.sin(a)), 60*t**3*20, fr=.9, reb=.12, da=.15); k = .5+rn.random()*.8
            lanzar(o, (math.cos(a)*abre*k*(.4+r*.6), sube*(1.15-r*.45)*(.6+rn.random()*.7), math.sin(a)*abre*k*(.4+r*.6)), tuple(rn.uniform(-9, 9) for _ in range(3)), None, 1, 6); O.append(o); T.append(round(t, 3))
        R = correr(n, O); K = []
        for o in O:
            L = [[] for _ in range(7)]; q0 = Quaternion((1, 0, 0, 0))
            for M in R[o.name]:
                p = g(M.translation); q = gq(M); q = -q if q.dot(q0) < 0 else q; q0 = q
                for c, x in enumerate((p.x, p.y, p.z, q.x, q.y, q.z, q.w)): L[c].append(r4(x))
            K.append(L)
        fin = [math.hypot(L[0][-1], L[2][-1]) for L in K]; print('PIEDRAS', sem, 'radio final medio %.2f máx %.2f' % (sum(fin)/N, max(fin)), 'encimadas', sum(L[1][-1] > t*1.05 for L, t in zip(K, T))); out.append({'m': len(R['p0']), 't': T, 'k': K})
    formas = []
    for f in range(4):
        rr = random.Random(100+f); V = [Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized()*rr.uniform(.75, 1) for _ in range(12)]; formas.append([[r4(q.x), r4(q.y*.75), r4(q.z*.9)] for q in V])
    return {'formas': formas, 'v': out}

# ---------- PALMA, ÁRBOL Y POSTE QUE CAEN ENTEROS (bisagra en la base) ----------
def hacer_caidas():
    out = {}
    for nom, h, r, copa, m, w0, reb in (('palma', 8.6, .2, .55, 420, .32, .28), ('mango', 4.6, .28, .75, 520, .4, .2), ('poste', 8.6, .13, 0, 300, .3, .3)):
        n = int(5.5*FPS)+1; limpiar(n, 16, 50); suelo(.9, reb); q = caja(.1, .1, .1); anc = cuerpo('ancla', q[0], q[1], (0, -.6, 3), 1, 'PASSIVE', 'BOX'); V, F = cilindro(r, h, 10, 'y'); C = [(copa*math.cos(a)*math.cos(e), h/2+copa*.45*math.sin(e), copa*math.sin(a)*math.cos(e)) for a in [k*PI/3 for k in range(6)] for e in (-.6, 0, .7)] if copa else []
        o = cuerpo(nom, V+C, F, (0, h/2+r+.03, 0), m, fr=.8, reb=reb, dl=.03, da=.05)
        e = bpy.data.objects.new('bis', None); bpy.context.collection.objects.link(e); e.location = b((0, r+.03, 0)); e.rotation_euler = (0, PI/2, 0); bpy.context.view_layer.update(); activar(e); bpy.ops.rigidbody.constraint_add(type='HINGE'); c = e.rigid_body_constraint; c.object1 = anc; c.object2 = o
        lanzar(o, (0, 0, 0), (-w0, 0, 0), (0, r+.03, 0), 1, 6); R = correr(n, [o]); L = []
        for M in R[nom]: u = gq(M) @ Vector((0, 1, 0)); L.append(r4(math.atan2(-u.z, u.y)))
        q = next((i for i in range(1, len(L)) if L[i] > 1.2 and L[i] < L[i-1]), -1); print('CAIDA', nom, 'toca a los %.2f s' % (q/30), 'ángulo máx %.2f final %.2f' % (max(L), L[-1])); out[nom] = L
    return out

D = {}
if os.path.exists(SAL): D = json.load(open(SAL))
for c, f in (('muneco', hacer_munecos), ('carro', hacer_carros), ('piedras', hacer_piedras), ('caida', hacer_caidas)):
    if c in CUAL: D[c] = f()
json.dump(D, open(SAL, 'w'), separators=(',', ':')); print('GUARDADO', SAL, os.path.getsize(SAL))
