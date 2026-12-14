# Convierte osm.json + edificios_ms.json en ciudad.json (metros del juego). Uso: python hacer_ciudad.py
import json, math
# 2632 × 1576 m: Alto Barinas (Parque La Federación) + Alto Barinas Sur (Av. Raúl Blonval López, Táchira, Luzern) al suroeste.
# El juego tiene 2640 × 1584 m (4 m de borde a cada lado); el motor admite hasta 16384 columnas de 16 × 16 m.
LAT0, LON1, KZ = 8.6212, -70.2284, 110574
LAT1 = LAT0 - 1576/KZ
KX = 111320*math.cos(math.radians((LAT0+LAT1)/2)); LON0 = LON1 - 2632/KX
W, H = (LON1-LON0)*KX, (LAT0-LAT1)*KZ
P = lambda lat, lon: (round((lon-LON0)*KX, 1), round((LAT0-lat)*KZ, 1))
dentro = lambda pts, m=30: any(-m <= x <= W+m and -m <= z <= H+m for x, z in pts)
ANCHO = {'secondary':14,'secondary_link':8,'tertiary':10,'tertiary_link':7,'residential':7,'unclassified':7,'service':5,
         'footway':2.5,'path':2,'steps':2.5,'pedestrian':4,'living_street':6,'primary':16,'trunk':18}
AREA = {('leisure','park'):'parque',('leisure','pitch'):'cancha',('leisure','swimming_pool'):'piscina',('natural','water'):'agua',
        ('amenity','parking'):'estac',('amenity','university'):'univ',('amenity','college'):'univ',('amenity','school'):'escuela',
        ('landuse','meadow'):'grama',('natural','grassland'):'grama',('leisure','sports_centre'):'cancha'}
d = json.load(open('osm2.json', encoding='utf-8'))
calles, areas, rios, edif = [], [], [], []
for e in d['elements']:
    if e['type'] != 'way' or 'geometry' not in e: continue
    t = e.get('tags', {}); pts = [P(g['lat'], g['lon']) for g in e['geometry']]
    if not dentro(pts): continue
    flat = [v for p in pts for v in p]
    if 'highway' in t and t['highway'] in ANCHO:
        calles.append({'t': t['highway'], 'w': ANCHO[t['highway']], 'n': t.get('name', ''), 'p': flat})
    elif 'waterway' in t: rios.append({'w': 6, 'p': flat})
    elif 'building' in t: edif.append({'p': flat[:-2], 'f': 'osm', 'n': t.get('name', ''), 'l': int(float(t.get('building:levels', '0') or 0))})
    else:
        for k, v in AREA:
            if t.get(k) == v: areas.append({'t': AREA[(k, v)], 'n': t.get('name', ''), 'p': flat[:-2]}); break
for f in json.load(open('edificios_ov.json', encoding='utf-8')):
    g = f['geometry']['coordinates'][0]; pts = [P(la, lo) for lo, la in g]
    if dentro(pts, 0): edif.append({'p': [v for p in pts[:-1] for v in p], 'f': 'ms'})
# semáforos reales (nodos de OSM); el juego los junta por cruce y los pone en la esquina
sem = [list(P(e['lat'], e['lon'])) for e in d['elements'] if e['type'] == 'node' and e.get('tags', {}).get('highway') == 'traffic_signals']
json.dump({'w': round(W, 1), 'h': round(H, 1), 'calles': calles, 'areas': areas, 'rios': rios, 'edificios': edif, 'semaforos': sem},
          open('ciudad.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('mundo %.0f x %.0f m; calles %d, areas %d, rios %d, edificios %d' % (W, H, len(calles), len(areas), len(rios), len(edif)))
