# Junta lo simulado y animado en Blender en modelos/fisica.bin (enteros de 16 bits). Uso: python empacar.py <carpeta con los .json> <salida.bin>
import json, sys, struct, os, glob
D = {}
for f in sorted(glob.glob(sys.argv[1]+'/*.json')):
    j = json.load(open(f)); n = os.path.basename(f)
    if isinstance(j, list): D['anim'] = j
    else:
        for k, v in j.items(): D[k] = D.get(k, [])+v if isinstance(v, list) else v
dat = bytearray(); cab = {}
def pon(K):
    """Lista de canales -> (posición, escala por canal)"""
    o = len(dat); E = []
    for c in K:
        m = max(1e-4, max(abs(x) for x in c)); E.append(float("%.6g" % (m/32767))); dat.extend(struct.pack('<%dh' % len(c), *(max(-32767, min(32767, round(x/E[-1]))) for x in c)))
    return [o, E]
cab['muneco'] = [{'n': q['n'], 'm': q['m'], 'd': pon(q['k'])} for q in D['muneco']]
cab['anim'] = [{'n': q['n'], 'm': q['m'], 'av': q['av'], 'c': q['c'], 'd': pon(q['k'])} for q in D['anim']]
cab['carro'] = [{'m': q['m'], 'k': {k: pon(L) for k, L in q['k'].items()}} for q in D['carro']]
# a los escombros que salen muy lejos (> 9 m) se les quita: no aportan
cab['piedras'] = {'formas': D['piedras']['formas'], 'v': []}
for v in D['piedras']['v']:
    ok = [i for i, L in enumerate(v['k']) if (L[0][-1]**2+L[2][-1]**2)**.5 < 9][:40]; cab['piedras']['v'].append({'m': v['m'], 't': [v['t'][i] for i in ok], 'f': [i % 4 for i in ok], 'k': [pon(v['k'][i]) for i in ok]})
cab['caida'] = {k: [len(L), pon([L])] for k, L in D['caida'].items()}
h = json.dumps(cab, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); open(sys.argv[2], 'wb').write(b'KBF1'+struct.pack('<I', len(h))+h+bytes(dat))
print('fisica.bin', os.path.getsize(sys.argv[2]), 'bytes; encabezado', len(h), 'muñecos', len(cab['muneco']), 'clips', [q['n'] for q in cab['anim']], 'piedras', [len(v['k']) for v in cab['piedras']['v']])
