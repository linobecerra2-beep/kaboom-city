# Herramientas para modelar en Blender piezas de Kaboom City y exportarlas a un binario chico.
# Todo se escribe en coordenadas del juego (three.js: x derecha, y arriba, z hacia la cámara), en metros.
import bpy, bmesh, math, random, json, struct
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree
PI = math.pi

def hx(h):
    if not isinstance(h, str): return h
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
def lin(c): return c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4
def srgb(c): c = max(0, min(1, c)); return c*12.92 if c <= .0031308 else 1.055*c**(1/2.4)-.055
def mix(a, b, t): return tuple(x+(y-x)*t for x, y in zip(hx(a), hx(b)))
def mat(pos=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1)):
    return Matrix.Translation(Vector(pos)) @ Euler(rot, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((*sc, 1))

class Modelo:
    """Junta piezas: cada una es (vértices, caras, color o función(pos,normal)->color, ángulo de suavizado, extra)."""
    def __init__(s, nombre): s.nombre, s.p, s.base = nombre, [], Matrix.Identity(4)
    def add(s, V, F, col, ang=40, m=None, **ex):
        m = s.base @ (m if m is not None else Matrix.Identity(4))
        flip = m.to_3x3().determinant() < 0
        s.p.append(([m @ Vector(v) for v in V], [tuple(reversed(f)) if flip else tuple(f) for f in F], col, ang, ex)); return s
    def bm(s, b, col, ang=40, m=None, **ex):
        b.verts.index_update(); V = [v.co.copy() for v in b.verts]; F = [[v.index for v in f.verts] for f in b.faces]; b.free(); return s.add(V, F, col, ang, m, **ex)
    # caja con bordes redondeados
    def box(s, size, pos, col, rot=(0, 0, 0), bev=0, seg=1, **ex):
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=size, verts=b.verts)
        if bev: bmesh.ops.bevel(b, geom=b.edges[:], offset=min(bev, min(size)*.49), segments=seg, profile=.5, affect='EDGES')
        return s.bm(b, col, 40 if seg < 2 else 60, mat(pos, rot), **ex)
    # perfil girado alrededor del eje Y: [(radio, altura)...]
    def torno(s, prof, pos, col, rot=(0, 0, 0), n=14, ang=40, a0=0, sc=(1, 1, 1), **ex):
        V, F, R = [], [], []
        for r, y in prof:
            if r < 1e-5: R.append([len(V)]); V.append((0, y, 0))
            else: R.append([len(V)+k for k in range(n)]); V += [(r*math.sin(a0+k*2*PI/n), y, r*math.cos(a0+k*2*PI/n)) for k in range(n)]
        for A, B in zip(R, R[1:]):
            for k in range(n):
                j = (k+1) % n
                if len(A) == 1 and len(B) == 1: continue
                if len(A) == 1: F.append((A[0], B[j], B[k]))
                elif len(B) == 1: F.append((A[k], A[j], B[0]))
                else: F.append((A[k], A[j], B[j], B[k]))
        return s.add(V, F, col, ang, mat(pos, rot, sc), **ex)
    def cil(s, r0, r1, h, pos, col, rot=(0, 0, 0), n=12, bev=0, **ex):
        b = min(bev, h*.45); p = [(0, -h/2)]+([(r0-b, -h/2), (r0, -h/2+b), (r1, h/2-b), (r1-b, h/2)] if b else [(r0, -h/2), (r1, h/2)])+[(0, h/2)]
        return s.torno(p, pos, col, rot, n, 50 if b else 40, **ex)
    # tubo a lo largo de puntos (curva suave si sub>1)
    def tubo(s, pts, r, col, n=6, sub=1, tapa=True, plano=1, **ex):
        P = [Vector(p) for p in pts]; R = r if isinstance(r, (list, tuple)) else [r]*len(P)
        if sub > 1:
            Q, S = [], []
            for i in range(len(P)-1):
                a, b, c, d = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]
                for k in range(sub):
                    t = k/sub; Q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)); S.append(R[i]+(R[i+1]-R[i])*t)
            P, R = Q+[P[-1]], S+[R[-1]]
        T = [(P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized() for i in range(len(P))]
        up = Vector((0, 1, 0)) if abs(T[0].y) < .9 else Vector((1, 0, 0)); u = T[0].cross(up).normalized(); V, F = [], []
        for i, (p, t) in enumerate(zip(P, T)):
            u = (u-t*u.dot(t)).normalized(); w = t.cross(u)
            V += [p+(u*math.cos(a)+w*math.sin(a)*plano)*R[i] for a in [k*2*PI/n+PI/n for k in range(n)]]
            if i: a, b = (i-1)*n, i*n; F += [(a+k, a+(k+1) % n, b+(k+1) % n, b+k) for k in range(n)]
        if tapa: F += [tuple(range(n-1, -1, -1)), tuple(range(len(V)-n, len(V)))]
        return s.add(V, F, col, 50 if n > 4 else 30, **ex)
    # superficie por secciones: lista de anillos con la misma cantidad de puntos
    def piel(s, anillos, col, ang=45, tapas=True, m=None, **ex):
        n = len(anillos[0]); V = [p for a in anillos for p in a]; F = []
        for i in range(len(anillos)-1): F += [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for k in range(n)]
        if tapas: F += [tuple(range(n-1, -1, -1)), tuple(range(len(V)-n, len(V)))]
        c = sum((Vector(v) for v in V), Vector())/len(V); q = 0
        for f in F: a, b, d = (Vector(V[f[k]]) for k in (0, 1, 2)); q += (b-a).cross(d-a).dot((a+b+d)/3-c)
        return s.add(V, F if q > 0 else [tuple(reversed(f)) for f in F], col, ang, m, **ex)
    def bola(s, r, pos, col, sc=(1, 1, 1), sub=2, ruido=0, fr=2, rot=(0, 0, 0), sem=0, ang=80, **ex):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=r)
        if ruido:
            for v in b.verts: v.co *= 1+ruido*noise.noise(v.co/r*fr+Vector((sem, sem*.7, 3.1)))
        return s.bm(b, col, ang, mat(pos, rot, sc), **ex)
    def letra(s, txt, alto, pos, col, rot=(0, 0, 0), prof=.004, res=2, ancho=0, **ex):
        c = bpy.data.curves.new('t', 'FONT'); c.body = txt; c.size = 1; c.font = bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf', check_existing=True); c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = res; c.extrude = 0
        o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh()
        V = [v.co.copy() for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o)
        x0, x1 = min(v.x for v in V), max(v.x for v in V); y0, y1 = min(v.y for v in V), max(v.y for v in V); k = alto/(y1-y0); kx = min(k, ancho/(x1-x0)) if ancho else k
        V = [((v.x-(x0+x1)/2)*kx, (v.y-(y0+y1)/2)*k, prof) for v in V]
        if F and (Vector(V[F[0][1]])-Vector(V[F[0][0]])).cross(Vector(V[F[0][2]])-Vector(V[F[0][0]])).z < 0: F = [tuple(reversed(f)) for f in F]
        return s.add(V, F, col, 10, mat(pos, rot), **ex)
    # hojas: rombos doblados, por las dos caras
    def hoja(s, base, dirv, largo, ancho, col, caida=.35, **ex):
        d = Vector(dirv).normalized(); sd = d.cross(Vector((0, 1, 0))); sd = sd.normalized() if sd.length > 1e-3 else Vector((1, 0, 0)); b = Vector(base)
        m = b+d*largo*.5; e = b+d*largo-Vector((0, caida*largo, 0)); up = Vector((0, ancho*.25, 0))
        V = [b, m+sd*ancho/2+up, m, m-sd*ancho/2+up, e]; F = [(0, 1, 2), (0, 2, 3), (2, 1, 4), (3, 2, 4)]
        return s.add(V+V, F+[tuple(reversed([i+5 for i in f])) for f in F], col, 60, **ex)

    def cerrar(s, ao=.72, dist=.55, rayos=40, suelo=True, minimo=.28):
        """Normales suaves por ángulo, sombra de contacto horneada en el color y vértices sin repetir."""
        dirs = []
        for i in range(rayos):
            u, a = (i+.5)/rayos, i*2.399963; r = math.sqrt(u); dirs.append((r*math.cos(a), r*math.sin(a), math.sqrt(1-u)))
        AV, AF = [], []
        for V, F, *_ in s.p: o = len(AV); AV += V; AF += [tuple(i+o for i in f) for f in F]
        tree = BVHTree.FromPolygons(AV, AF, epsilon=1e-6); key, pos, nor, col, ext, idx, cache = {}, [], [], [], [], [], {}
        def sombra(p, n):
            k = (round(p.x, 3), round(p.y, 3), round(p.z, 3), round(n.x, 1), round(n.y, 1), round(n.z, 1))
            if k in cache: return cache[k]
            t = n.orthogonal().normalized(); b = n.cross(t); o = p+n*.006; oc = 0
            for x, y, z in dirs:
                d = t*x+b*y+n*z; h = tree.ray_cast(o, d, dist); q = h[3] if h[0] is not None else None
                if suelo and d.y < -1e-3: g = -o.y/d.y; q = g if 0 <= g < dist and (q is None or g < q) else q
                if q is not None: oc += 1-(q/dist)**.7
            cache[k] = max(minimo, 1-ao*oc/rayos); return cache[k]
        for V, F, c, ang, ex in s.p:
            cs = math.cos(math.radians(ang)); FN = []; adj = [[] for _ in V]
            for i, f in enumerate(F):
                n = Vector()
                for k in range(len(f)): a, b = V[f[k]], V[f[(k+1) % len(f)]]; n += Vector(((a.y-b.y)*(a.z+b.z), (a.z-b.z)*(a.x+b.x), (a.x-b.x)*(a.y+b.y)))
                FN.append((n.normalized() if n.length > 1e-12 else Vector((0, 1, 0)), n.length))
                for v in f: adj[v].append(i)
            for i, f in enumerate(F):
                if FN[i][1] < 1e-10: continue
                q = []
                for v in f:
                    n = Vector()
                    for j in adj[v]:
                        if FN[j][0].dot(FN[i][0]) >= cs: n += FN[j][0]*FN[j][1]
                    n = n.normalized() if n.length > 1e-12 else FN[i][0]; p = V[v]; h = c(p, n) if callable(c) else hx(c); a = 1 if ex.get('luz') else sombra(p, n)
                    rgb = tuple(round(srgb(lin(x)*a)*255) for x in hx(h)); e = (ex.get('pk', 0), ex.get('ru', .6), ex.get('mt', 0), *ex.get('wh', (0, 0, 0)))
                    k = (round(p.x, 4), round(p.y, 4), round(p.z, 4), round(n.x*60), round(n.y*60), round(n.z*60), rgb, e)
                    if k not in key: key[k] = len(pos); pos.append(tuple(p)); nor.append(tuple(n)); col.append(rgb); ext.append(e)
                    q.append(key[k])
                if len(q) == 4 and (Vector(pos[q[0]])-Vector(pos[q[2]])).length > (Vector(pos[q[1]])-Vector(pos[q[3]])).length: idx += [q[0], q[1], q[3], q[1], q[2], q[3]]
                elif len(q) <= 4:
                    for k in range(1, len(q)-1): idx += [q[0], q[k], q[k+1]]
                else:
                    from mathutils.geometry import tessellate_polygon
                    for t in tessellate_polygon([[pos[i] for i in q]]):
                        a, b, d = (Vector(pos[q[i]]) for i in t); idx += [q[i] for i in (t if (b-a).cross(d-a).dot(FN[i][0]) > 0 else reversed(t))]
        s.pos, s.nor, s.col, s.ext, s.idx = pos, nor, col, ext, idx; return s

def exportar(modelos, ruta, extra=False):
    """Binario: 'KBM1' + largo del encabezado (uint32) + JSON + datos. Por modelo: pos int16, normal int8, color uint8, (extra), índice uint16."""
    cab, dat = [], bytearray()
    def al(n):
        while len(dat) % n: dat.append(0)
    for m in modelos:
        mx = max(abs(c) for p in m.pos for c in p); k = mx/32767; e = {'n': m.nombre, 'v': len(m.pos), 'i': len(m.idx), 'k': k}; assert len(m.pos) < 65536
        al(4); e['p'] = len(dat); dat += b''.join(struct.pack('<3h', *(round(c/k) for c in p)) for p in m.pos)
        e['nr'] = len(dat); dat += b''.join(struct.pack('<3b', *(round(c*127) for c in n)) for n in m.nor)
        e['c'] = len(dat); dat += b''.join(struct.pack('<3B', *c) for c in m.col)
        if extra:  # brillo, aspereza y metal en 3 bytes; y si tiene ruedas, su centro (x, z, radio)
            e['x'] = len(dat); dat += b''.join(struct.pack('<3B', round(x[0]*50), round(x[1]*255), round(x[2]*255)) for x in m.ext)
            if any(x[5] for x in m.ext): al(4); e['w'] = len(dat); dat += b''.join(struct.pack('<3f', *x[3:]) for x in m.ext)
        al(2); e['ix'] = len(dat); dat += struct.pack('<%dH' % len(m.idx), *m.idx); cab.append(e)
    h = json.dumps(cab, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4)
    open(ruta, 'wb').write(b'KBM1'+struct.pack('<I', len(h))+h+bytes(dat))
    print('EXPORTADO', ruta, 8+len(h)+len(dat), 'bytes'); [print('  %-9s %5d triángulos %5d vértices' % (m.nombre, len(m.idx)//3, len(m.pos))) for m in modelos]

def vista(modelos, ruta, cols=4, paso=(4, 4), cam=(.55, .42, 1), res=(1600, 900), muestras=20, enc=1, cel=None, alt=1):
    """Foto de control con Cycles: los modelos en cuadrícula."""
    sc = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    mt = bpy.data.materials.new('v'); mt.use_nodes = True; nt = mt.node_tree; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'c'; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .55; nt.links.new(at.outputs[0], bs.inputs[0])
    R = Matrix.Rotation(PI/2, 4, 'X'); fil = math.ceil(len(modelos)/cols)
    for i, m in enumerate(modelos):
        me = bpy.data.meshes.new(m.nombre); me.from_pydata(m.pos, [], [m.idx[k:k+3] for k in range(0, len(m.idx), 3)]); at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT')
        for k, c in enumerate(m.col): at.data[k].color = (*[lin(x/255) for x in c], 1)
        me.materials.append(mt); me.validate(); me.shade_smooth(); len(me.vertices) == len(m.nor) and not m.nombre.startswith(('gran', 'mini', 'fran', 'lanz')) and me.normals_split_custom_set_from_vertices(m.nor); o = bpy.data.objects.new(m.nombre, me); bpy.context.collection.objects.link(o)
        s = 1
        if cel: mx = max(max(abs(p[0]), abs(p[2]))*2 for p in m.pos); my = max(p[1] for p in m.pos); s = cel/max(mx, my)
        o.matrix_world = Matrix.Translation(((i % cols-(cols-1)/2)*paso[0], -(i//cols-(fil-1)/2)*paso[1], -min(0, min(p[1] for p in m.pos))*s if cel else 0)) @ R @ Matrix.Scale(s, 4)
    b = bpy.data.meshes.new('s'); b.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.materials.new('g'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.32, .31, .3, 1); b.materials.append(g); bpy.context.collection.objects.link(bpy.data.objects.new('s', b))
    l = bpy.data.lights.new('sol', 'SUN'); l.energy = 3.4; l.angle = .03; lo = bpy.data.objects.new('sol', l); lo.rotation_euler = (.75, .25, .6); bpy.context.collection.objects.link(lo)
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .68, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75; sc.world = w
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = max(cols*paso[0], fil*paso[1]*res[0]/res[1]*.8)*enc; co = bpy.data.objects.new('c', cd); d = Vector((cam[0], -cam[2], cam[1])).normalized(); co.location = d*60+Vector((0, 0, alt)); co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); bpy.context.collection.objects.link(co)
    sc.camera = co; sc.render.engine = 'CYCLES'; sc.cycles.samples = muestras; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = ruta; bpy.ops.render.render(write_still=True)
