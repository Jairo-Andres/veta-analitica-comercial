"""Mapa base de Cartagena para el visor (modo claro y oscuro), dibujado con datos de OpenStreetMap.

Descarga de la API Overpass la línea de costa, los cuerpos de agua y las vías del casco urbano, y los
dibuja con la misma proyección que usa el componente MapaAvisos (lon/lat lineales dentro de la caja),
así los puntos de los avisos quedan encima en su sitio. No usa teselas de terceros.

Datos © colaboradores de OpenStreetMap, licencia ODbL. Requiere shapely y matplotlib.

    python scripts/mapa_base.py [--cache osm.json]
"""
import argparse
import json
import math
import urllib.parse
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath
from PIL import Image
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import linemerge, polygonize, unary_union

# Misma caja que etl/web.py (mapa de avisos) y mismo ancho lógico que MapaAvisos.razor
LAT, LON = (10.35, 10.495), (-75.565, -75.45)
ANCHO_PX = 1520
SALIDA = Path(__file__).resolve().parents[1] / "web" / "wwwroot" / "img" / "mapa"

CONSULTA = f"""[out:json][timeout:120];
(
  way["natural"="coastline"](10.25,-75.70,10.60,-75.35);
  way["natural"="water"]({LAT[0]},{LON[0]},{LAT[1]},{LON[1]});
  relation["natural"="water"]({LAT[0]},{LON[0]},{LAT[1]},{LON[1]});
  way["highway"~"^(motorway|trunk|primary|secondary|tertiary|residential|unclassified)$"]({LAT[0]},{LON[0]},{LAT[1]},{LON[1]});
  way["aeroway"="runway"]({LAT[0]},{LON[0]},{LAT[1]},{LON[1]});
);
out geom;"""

ESTILOS = {
    "claro": {"mar": "#c9def0", "tierra": "#f2efe9", "via": "#dcd7cc", "via_mayor": "#f3c48a", "pista": "#d9d4ca"},
    "oscuro": {"mar": "#0d2133", "tierra": "#1b1e23", "via": "#2e333b", "via_mayor": "#5a4a33", "pista": "#30343b"},
}
ANCHO_VIA = {"motorway": 2.6, "trunk": 2.6, "primary": 2.0, "secondary": 1.6, "tertiary": 1.2,
             "residential": .55, "unclassified": .55}


def descargar():
    datos = urllib.parse.urlencode({"data": CONSULTA}).encode()
    req = urllib.request.Request("https://overpass-api.de/api/interpreter", data=datos,
                                 headers={"User-Agent": "veta-mapa-base/1.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)


def coords(geom):
    return [(p["lon"], p["lat"]) for p in geom]


def tierra_y_mar(elementos, caja):
    """Parte la caja con la línea de costa y decide qué pedazo es tierra: en OSM la costa
    se dibuja con la tierra a la izquierda."""
    costas = [LineString(coords(e["geometry"])) for e in elementos
              if e["type"] == "way" and e["tags"].get("natural") == "coastline"]
    cortes = linemerge(unary_union(costas)).intersection(caja)
    piezas = list(polygonize(unary_union([caja.boundary, cortes])))
    votos = [0] * len(piezas)
    eps = 1e-5
    for linea in costas:
        pts = list(linea.coords)
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            dx, dy = x2 - x1, y2 - y1
            n = math.hypot(dx, dy)
            if n == 0:
                continue
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            izq = Point(mx - dy / n * eps, my + dx / n * eps)
            der = Point(mx + dy / n * eps, my - dx / n * eps)
            for i, p in enumerate(piezas):
                if p.contains(izq):
                    votos[i] += 1
                elif p.contains(der):
                    votos[i] -= 1
    return [p for p, v in zip(piezas, votos) if v > 0]


def agua(elementos):
    poligonos = []
    for e in elementos:
        if e["tags"].get("natural") != "water":
            continue
        if e["type"] == "way" and len(e["geometry"]) >= 4:
            poligonos.append(Polygon(coords(e["geometry"])))
        elif e["type"] == "relation":
            exteriores = [LineString(coords(m["geometry"])) for m in e["members"]
                          if m.get("role") == "outer" and m.get("geometry")]
            poligonos += list(polygonize(unary_union(exteriores)))
    return [p.buffer(0) for p in poligonos if p.is_valid or p.buffer(0).area > 0]


def a_path(poligono):
    verts, codigos = [], []
    for anillo in [poligono.exterior, *poligono.interiors]:
        pts = list(anillo.coords)
        verts += pts
        codigos += [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 2) + [MPath.CLOSEPOLY]
    return MPath(verts, codigos)


def dibujar(elementos, tierra, aguas, estilo, destino):
    kx = math.cos(math.radians(sum(LAT) / 2))
    alto_px = round(ANCHO_PX * (LAT[1] - LAT[0]) / ((LON[1] - LON[0]) * kx))
    fig = plt.figure(figsize=(ANCHO_PX / 100, alto_px / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(*LON)
    ax.set_ylim(*LAT)
    ax.set_axis_off()
    ax.set_facecolor(estilo["mar"])
    fig.patch.set_facecolor(estilo["mar"])
    for p in tierra:
        for g in getattr(p, "geoms", [p]):
            ax.add_patch(PathPatch(a_path(g), facecolor=estilo["tierra"], edgecolor="none"))
    for p in aguas:
        for g in getattr(p, "geoms", [p]):
            ax.add_patch(PathPatch(a_path(g), facecolor=estilo["mar"], edgecolor="none"))
    for clase in ["residential", "unclassified", "tertiary", "secondary", "primary", "trunk", "motorway"]:
        lineas = [coords(e["geometry"]) for e in elementos if e["tags"].get("highway") == clase]
        mayor = clase in ("motorway", "trunk", "primary", "secondary")
        ax.add_collection(LineCollection(lineas, colors=estilo["via_mayor" if mayor else "via"],
                                         linewidths=ANCHO_VIA[clase], capstyle="round"))
    pistas = [coords(e["geometry"]) for e in elementos if e["tags"].get("aeroway") == "runway"]
    ax.add_collection(LineCollection(pistas, colors=estilo["pista"], linewidths=5))
    png = destino.with_suffix(".png")
    fig.savefig(png, dpi=100)
    plt.close(fig)
    Image.open(png).convert("RGB").save(destino, "WEBP", quality=80, method=6)
    png.unlink()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, help="JSON de Overpass ya descargado")
    args = ap.parse_args()
    datos = json.loads(args.cache.read_text(encoding="utf-8")) if args.cache else descargar()
    elementos = datos["elements"]
    caja = box(LON[0] - .01, LAT[0] - .01, LON[1] + .01, LAT[1] + .01)
    tierra = tierra_y_mar(elementos, caja)
    aguas = agua(elementos)
    SALIDA.mkdir(parents=True, exist_ok=True)
    for nombre, estilo in ESTILOS.items():
        dibujar(elementos, tierra, aguas, estilo, SALIDA / f"cartagena-{nombre}.webp")
    print(f"{len(tierra)} polígonos de tierra, {len(aguas)} de agua -> {SALIDA}")


if __name__ == "__main__":
    main()
