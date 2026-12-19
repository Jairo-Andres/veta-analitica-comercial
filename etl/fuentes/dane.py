"""Utilidades comunes para los anexos en Excel que publica el DANE cada mes.

El DANE no tiene API para estos anexos: publica un archivo nuevo por mes con el periodo en
el nombre (anex-ECG-oct2026.xlsx). Para encontrar el último se prueba hacia atrás desde hoy.
"""
from datetime import date
from pathlib import Path

import requests

BASE = "https://www.dane.gov.co/files/operaciones/"
ABREV = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
MES_TEXTO = {**{a: i for i, a in enumerate(ABREV, 1)},
             **{m: i for i, m in enumerate(
                 ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
                  "septiembre", "octubre", "noviembre", "diciembre"], 1)}}
SESION = requests.Session()
SESION.headers["User-Agent"] = "litos-pipeline/1.0 (datos abiertos)"


def periodos_hacia_atras(hoy=None, n=6):
    hoy = hoy or date.today()
    y, m = hoy.year, hoy.month
    for _ in range(n):
        yield y, m
        y, m = (y, m - 1) if m > 1 else (y - 1, 12)


def url_anexo(plantilla, y, m):
    return BASE + plantilla.format(mes=ABREV[m - 1], anio=y)


def buscar_ultimo(plantilla, hoy=None, n=6):
    """Devuelve (url, AAAAMM) del anexo más reciente publicado, o None."""
    for y, m in periodos_hacia_atras(hoy, n):
        url = url_anexo(plantilla, y, m)
        r = SESION.head(url, timeout=30, allow_redirects=True)
        if r.status_code == 200 and "html" not in r.headers.get("Content-Type", ""):
            return url, y * 100 + m
    return None


def descargar(url, carpeta: Path):
    """Descarga una sola vez (los anexos de un periodo no cambian) y devuelve la ruta local."""
    carpeta.mkdir(parents=True, exist_ok=True)
    destino = carpeta / url.rsplit("/", 1)[-1]
    if not destino.exists():
        r = SESION.get(url, timeout=120)
        r.raise_for_status()
        destino.write_bytes(r.content)
    return destino


def mes_a_numero(texto):
    return MES_TEXTO[str(texto).strip().lower()[:3] if len(str(texto).strip()) <= 4
                     else str(texto).strip().lower()]
