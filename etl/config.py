"""Rutas del proyecto. Se pueden cambiar con la variable de entorno LITOS_DATA."""
import os
from pathlib import Path

RAIZ = Path(os.environ.get("LITOS_DATA", Path(__file__).resolve().parents[1] / "data"))
RAW = RAIZ / "raw"
STAGING = RAIZ / "staging"
MODELO = RAIZ / "modelo"
DESCARGAS = RAIZ / "descargas"           # anexos del DANE tal como se publican (no se versionan)
ALMACEN = RAIZ / "almacen" / "litos.duckdb"
WEB = Path(os.environ.get("LITOS_WEB", Path(__file__).resolve().parents[1] / "web" / "wwwroot" / "data"))

ARCHIVO_VENTAS = RAW / "ventas_2022_anonimizado.csv"
ARCHIVO_INMUEBLES = RAW / "properati_bolivar_2020_2021.csv.gz"
ARCHIVO_IPC = RAW / "ipc_dane_mensual.csv"

MES_CIERRE = 202212          # mes al que se llevan los precios reales (pesos de dic-2022)
ID_MUNICIPIO_SALA = "13001"  # DIVIPOLA de Cartagena de Indias


def asegurar_carpetas():
    for p in (STAGING, MODELO):
        p.mkdir(parents=True, exist_ok=True)
