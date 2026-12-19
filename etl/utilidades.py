import html
import re
import unicodedata

import pandas as pd

MESES = {"Ene": 1, "Feb": 2, "Mar": 3, "Abr": 4, "May": 5, "Jun": 6, "Jul": 7,
         "Ago": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dic": 12}
NOMBRE_MES = {v: k for k, v in MESES.items()}


def norm(s):
    """Mayúsculas, sin tildes, sin entidades HTML y con espacios simples."""
    if pd.isna(s):
        return ""
    s = html.unescape(str(s))
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", s).strip().upper()


def leer_parquet(ruta):
    return pd.read_parquet(ruta)


def guardar_parquet(df, ruta):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(ruta, index=False)
    return ruta
