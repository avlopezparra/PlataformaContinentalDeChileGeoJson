# -*- coding: utf-8 -*-
"""Reajusta Plataforma_continental_de_Chile.geojson (hecho por encajar.py sobre la costa de Chile.map) a otra línea de costa.
Donde la costa nueva tiene tierra, el mar se recorta; donde la antigua tenía tierra y la nueva no, pasa a ser mar territorial
(es la franja pegada a la costa). Los bordes exteriores y los límites internacionales no cambian.
Uso: python adaptar_costa.py   (escribe adaptados/Plataforma_continental_de_Chile_<versión>.geojson)"""
import json, os
import shapefile
from shapely.geometry import shape, mapping, box, Polygon
from shapely.ops import unary_union
from shapely import set_precision, make_valid

AQUI = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(AQUI, 'costas_ne')
ZONA = box(-135, -90, -20, -15)   # todo lo que tocan los espacios marítimos chilenos
def lee(p): return json.load(open(p, encoding='utf8'))
def pols(g): return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 1e-7]
def sin_huecos(g): return unary_union([Polygon(p.exterior) for p in pols(g)])
def capa(ruta):
    if ruta.endswith('.geojson'): gs = [shape(f['geometry']) for f in lee(ruta)['features']]
    else: gs = [shape(s.__geo_interface__) for s in shapefile.Reader(ruta).iterShapes()]
    return [g.buffer(0) for g in gs if g.intersects(ZONA)]
def costa(tierra, hielo=()):
    # el cierre de 0,0003° cose las teselas en que viene partida la capa sin engordar la costa; las barreras de hielo no son tierra firme
    t = unary_union([g for r in tierra for g in capa(os.path.join(C, r))]).buffer(0.0003).buffer(-0.0003)
    return make_valid(t.difference(unary_union([g for r in hielo for g in capa(r)]))) if hielo else make_valid(t)

N5 = lambda n: os.path.join('ne5', n + '.geojson'); V6 = os.path.join(AQUI, '..', 'territorio_antartico', 'datos', 'ne6_vector')
VERSIONES = {
    'natural_earth_6': ([os.path.join(V6, 'Land.shp'), os.path.join('ne6', 'Small-Islands.shp')], [os.path.join(V6, 'Ice-Shelf-Area.shp')]),
    'natural_earth_5_10m': ([N5('ne_10m_land'), N5('ne_10m_minor_islands')], [os.path.join(C, N5('ne_10m_antarctic_ice_shelves_polys'))]),
    'natural_earth_5_50m': ([N5('ne_50m_land')], [os.path.join(C, N5('ne_50m_antarctic_ice_shelves_polys'))]),
    'natural_earth_5_110m': ([N5('ne_110m_land')], []),   # a 1:110 M no hay capa de barreras de hielo
}
MT = 'Mar territorial (12 millas)'; ZA = 'Zona Económica Exclusiva y Plataforma Continental reclamada por Chile en la Antártica'

if __name__ == '__main__':
    fc = lee(os.path.join(AQUI, 'Plataforma_continental_de_Chile.geojson')); F = fc['features']
    area = {f['properties']['title']: shape(f['geometry']) for f in F if 'Polygon' in f['geometry']['type']}
    MAR = unary_union(list(area.values()))
    VIEJA = unary_union([shape(f['geometry']).buffer(0) for n in ('subir/Chile.map.json', 'Territorio_Chileno_Antártico_(sin_límites).map.json') for f in lee(os.path.join(AQUI, n))['data']['features'] if 'Polygon' in f['geometry']['type']])
    DOMINIO = sin_huecos(unary_union([MAR, VIEJA]))
    os.makedirs(os.path.join(AQUI, 'adaptados'), exist_ok=True)
    for nombre, (tierra, hielo) in VERSIONES.items():
        T = costa(tierra, hielo)
        nueva = {t: unary_union(pols(make_valid(g.difference(T)))) for t, g in area.items()}
        ganado = pols(make_valid(DOMINIO.difference(MAR).difference(T)))   # tierra de la costa antigua que en la nueva es mar
        # fuera del sector antártico chileno (53°–90° O) no hay mar territorial chileno: ahí lo ganado es de la ZEE antártica que lo rodea
        ajeno = [g for g in ganado if g.centroid.y < -60 and not -90 <= g.centroid.x <= -53]; propio = [g for g in ganado if g not in ajeno]
        nueva[MT] = unary_union(pols(make_valid(unary_union([nueva[MT]] + propio))))
        nueva[ZA] = unary_union(pols(make_valid(unary_union([nueva[ZA]] + ajeno))))
        sal = []
        for f in F:
            if 'Polygon' in f['geometry']['type']:
                g = unary_union(pols(make_valid(set_precision(nueva[f['properties']['title']], 0.00001))))
                assert g.is_valid and not g.is_empty, f['properties']['title']
                f = dict(f, geometry=json.loads(json.dumps(mapping(g))))
            sal.append(f)
        # autocomprobación: nada sobre la tierra nueva, las áreas no se montan y no queda rendija entre el mar y la costa nueva
        P = [shape(f['geometry']) for f in sal if 'Polygon' in f['geometry']['type']]; M2 = unary_union(P)
        monta = M2.intersection(T).area; solape = sum(p.area for p in P) - M2.area
        rend = DOMINIO.difference(M2).difference(T).area
        assert monta < 0.01 and solape < 0.01 and rend < 0.01, (nombre, monta, solape, rend)
        ruta = os.path.join(AQUI, 'adaptados', 'Plataforma_continental_de_Chile_%s.geojson' % nombre)
        json.dump({'type': 'FeatureCollection', 'features': sal}, open(ruta, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
        print('%s: mar recortado %.3f grados², tierra antigua que pasa a mar %.3f (%d trozos); sobre tierra %.5f, solape %.5f, rendija %.5f; %d KB'
              % (nombre, MAR.intersection(T).area, sum(g.area for g in ganado), len(ganado), monta, solape, rend, os.path.getsize(ruta) // 1024))
