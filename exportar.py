"""Parte el GeoJSON completo en una capa por entidad y en dos shapefiles.

Uso: python exportar.py ruta/al/Plataforma_continental_de_Chile.geojson [carpeta_de_la_version]
Requiere pyshp y shapely.
"""
import json, re, shutil, sys, unicodedata
from pathlib import Path

import shapefile
from shapely.geometry import shape

AQUI = Path(__file__).parent
WGS84 = ('GEOGCS["GCS_WGS_1984",DATUM["D_WGS_1984",SPHEROID["WGS_1984",6378137.0,298.257223563]],'
         'PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]]')


def slug(texto):
    s = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:60]


origen = Path(sys.argv[1])
if len(sys.argv) > 2:  # carpeta de una versión adaptada a otra costa
    AQUI = AQUI / sys.argv[2]
fc = json.loads(origen.read_text(encoding="utf-8"))
(AQUI / "geojson" / "capas").mkdir(parents=True, exist_ok=True)
(AQUI / "shp").mkdir(exist_ok=True)
completo = AQUI / "geojson" / "Plataforma_continental_de_Chile.geojson"
if origen.resolve() != completo.resolve():
    shutil.copyfile(origen, completo)

for i, f in enumerate(fc["features"], 1):
    destino = AQUI / "geojson" / "capas" / f"{i:02d}_{slug(f['properties']['title'])}.geojson"
    destino.write_text(json.dumps({"type": "FeatureCollection", "features": [f]}, ensure_ascii=False),
                       encoding="utf-8")

# Un shapefile admite un solo tipo de geometría: uno de áreas y otro de líneas.
for nombre, tipos in (("plataforma_areas", ("Polygon", "MultiPolygon")), ("plataforma_limites", ("LineString",))):
    grupo = [f for f in fc["features"] if f["geometry"]["type"] in tipos]
    base = AQUI / "shp" / nombre
    with shapefile.Writer(str(base), encoding="utf-8") as w:
        w.field("titulo", "C", 200)
        w.field("descrip", "C", 254)  # tope del formato DBF; el texto completo está en el GeoJSON
        w.field("relleno", "C", 7)
        w.field("borde", "C", 7)
        for f in grupo:
            p = f["properties"]
            w.shape(f["geometry"])
            w.record(p["title"], (p.get("description") or "")[:254], p.get("fill") or "", p.get("stroke") or "")
    base.with_suffix(".prj").write_text(WGS84)
    base.with_suffix(".cpg").write_text("UTF-8")

    # Autocomprobación: lo leído de vuelta mide lo mismo que el original.
    leido = shapefile.Reader(str(base), encoding="utf-8")
    assert len(leido) == len(grupo), nombre
    for f, s, r in zip(grupo, leido.shapes(), leido.records()):
        a, b = shape(f["geometry"]), shape(s.__geo_interface__)
        assert abs(a.area - b.area) <= 1e-9 * max(a.area, 1) and abs(a.length - b.length) <= 1e-9 * a.length, r[0]
        assert r[0] == f["properties"]["title"], r[0]
    print(nombre, len(grupo), "entidades, comprobado")
