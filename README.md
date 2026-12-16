# Plataforma continental de Chile

Espacios marítimos de Chile en GeoJSON y shapefile: mar territorial, zona contigua, zona económica exclusiva, plataforma continental de 200 millas y plataforma continental extendida, en Chile continental, insular y el Territorio Chileno Antártico. Todo en WGS 84 (EPSG:4326), coordenadas en orden longitud, latitud.

## Archivos

| Ruta | Contenido |
| --- | --- |
| `geojson/Plataforma_continental_de_Chile.geojson` | Las 16 entidades en un solo archivo, con todo el detalle. |
| `geojson/capas/` | Una entidad por archivo, numeradas en el mismo orden. |
| `shp/plataforma_areas.*` | Shapefile con las 11 áreas. |
| `shp/plataforma_limites.*` | Shapefile con las 5 líneas de límite. |
| `commons/Plataforma_continental_de_Chile.map.json` | Versión simplificada para [Data:Plataforma continental de Chile.map](https://commons.wikimedia.org/wiki/Data:Plataforma_continental_de_Chile.map) de Wikimedia Commons, que admite hasta 2048 KB. Sus áreas están partidas en polígonos sueltos y su borde se aparta hasta 0,22° del detallado. |

## Versiones según la línea de costa

Los archivos de la raíz calzan con la costa de `Data:Chile.map`. Cada carpeta siguiente trae las mismas 16 entidades, con su propio `geojson/` (completo y por capas) y `shp/`, recortadas a otra costa:

| Carpeta | Costa |
| --- | --- |
| `natural_earth_6/` | Natural Earth 6.0 preliminar (capas `Land` y `Small-Islands`, que vienen en una sola escala). |
| `natural_earth_5_10m/` | Natural Earth 5 a 1:10.000.000 (`ne_10m_land` y `ne_10m_minor_islands` del repositorio [nvkelso/natural-earth-vector](https://github.com/nvkelso/natural-earth-vector)). |
| `natural_earth_5_50m/` | Natural Earth 5 a 1:50.000.000 (`ne_50m_land`). |
| `natural_earth_5_110m/` | Natural Earth 5 a 1:110.000.000 (`ne_110m_land`). |

En todas cambia solo el borde hacia tierra; los límites exteriores y los internacionales son los mismos. Donde la costa nueva tiene tierra, el mar se recorta; donde no la tiene y la de `Data:Chile.map` sí, esa franja se suma al mar territorial. Por eso el ancho del mar territorial y de la zona contigua no se volvió a medir desde cada costa: en las escalas 1:50 M y 1:110 M, que omiten islas y canales, el mar territorial ocupa también ese espacio.

En la Antártica las barreras de hielo no se cuentan como tierra, salvo a 1:110 M, donde Natural Earth no las separa.

Campos de los shapefiles: `titulo`, `descrip`, `relleno` y `borde` (colores sugeridos, en hexadecimal). En los GeoJSON las mismas propiedades siguen la convención simplestyle (`title`, `description`, `fill`, `stroke`).

## Entidades

Áreas:

1. Zona Económica Exclusiva y Plataforma Continental de Chile Continental e Insular (200 millas)
2. Desventuradas
3. Rapa Nui y Salas y Gómez
4. Zona Económica Exclusiva y Plataforma Continental reclamada por Chile en la Antártica
5. Plataforma Continental de Chile Continental, proyección desde las Islas Diego Ramírez (200 millas)
6. Plataforma Continental Extendida en Isla de Pascua y Salas y Gómez
7. Plataforma Continental Extendida Juan Fernández
8. Límite Exterior de la Plataforma Continental reclamado por Chile en la Antártica (Plataforma Continental Extendida)
9. Límite Exterior de la Plataforma Continental de Chile (Plataforma Continental Extendida)
10. Mar territorial (12 millas)
11. Zona contigua (24 millas)

Líneas (van al final para que se dibujen encima de las áreas):

12. Límite marítimo entre Chile y Perú (2014)
13. Límite de 1984 en el mar abierto
14. Meridiano 67°16′ O al sur del límite de 1984
15. Límite oriental del Estrecho de Magallanes
16. Territorio Chileno Antártico (límite)

La zona económica exclusiva (entidades 1 a 4) empieza a las 24 millas: el mar territorial y la zona contigua son áreas aparte y no se superponen con ella.

## Fuentes y método

- Los límites exteriores provienen de las capas publicadas en el visor StoryMap oficial de Chile sobre su plataforma continental (borde exterior de la ZEE, plataforma de 200 millas, puntos fijos y rectas del límite exterior de la plataforma extendida, límite internacional).
- La plataforma extendida de Juan Fernández usa los puntos fijos de la presentación parcial de Chile ante la Comisión de Límites de la Plataforma Continental (2025).
- El borde hacia tierra se ajustó a la costa de [Data:Chile.map](https://commons.wikimedia.org/wiki/Data:Chile.map) y a la de Natural Earth 1:10.000.000, para que las áreas encajen con ese mapa sin dejar huecos en los canales.

Las geometrías son una representación cartográfica y no tienen valor oficial.

## Regenerar

`exportar.py` parte el GeoJSON completo en las capas sueltas y en los shapefiles, y comprueba que lo escrito mida lo mismo que el original. Requiere `pyshp` y `shapely`.

```
python exportar.py geojson/Plataforma_continental_de_Chile.geojson
```

`adaptar_costa.py` produce las versiones por línea de costa a partir del GeoJSON completo y de las capas de tierra de Natural Earth, y comprueba que no quede mar sobre la tierra nueva, solapes ni rendijas. Se incluye como referencia del método: sus rutas apuntan a la carpeta de trabajo original. Cada resultado se exporta con `python exportar.py <geojson> <carpeta>`.
