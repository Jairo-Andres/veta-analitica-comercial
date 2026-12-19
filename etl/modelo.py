"""Dimensiones compartidas y exportación del modelo (constelación de hechos)."""
import json

import pandas as pd

from .inmuebles import DIVIPOLA
from .utilidades import NOMBRE_MES


def dim_calendario(inicio="2020-01-01", fin="2022-12-01"):
    meses = pd.date_range(inicio, fin, freq="MS")
    cal = pd.DataFrame({
        "Id_Mes": meses.strftime("%Y%m").astype(int),
        "Fecha_Mes": meses.date,
        "Anio": meses.year, "Mes_Num": meses.month,
        "Mes": [NOMBRE_MES[m] for m in meses.month],
        "Trimestre": "T" + meses.quarter.astype(str),
        "Semestre": ["S1" if m <= 6 else "S2" for m in meses.month],
    })
    # Consecutivo 1..36: comparar con el mes anterior sin tabla de fechas diaria
    cal.insert(1, "Indice_Mes", range(1, len(cal) + 1))
    return cal


def dim_geografia(id_sala="13001"):
    g = pd.DataFrame(
        [(cod, mun, "Bolívar", "13") for mun, cod in DIVIPOLA.items()] +
        [("13000", "Sin municipio", "Bolívar", "13")],
        columns=["Id_Municipio", "Municipio", "Departamento", "Cod_Departamento"])
    g["Tiene_Sala_Propia"] = g["Id_Municipio"] == id_sala
    return g


def dim_zona_barrio(fact_inmuebles):
    return (fact_inmuebles.groupby(["Id_Zona_Barrio", "Zona", "Barrio"]).size()
            .rename("Avisos").reset_index())


def exportar(tablas, carpeta, bitacora=None):
    carpeta.mkdir(parents=True, exist_ok=True)
    for nombre, t in tablas.items():
        t.to_csv(carpeta / f"{nombre}.csv", index=False, encoding="utf-8-sig")
    if bitacora is not None:
        (carpeta / "_bitacora_etl.json").write_text(
            json.dumps(bitacora, indent=2, ensure_ascii=False, default=float))
    return sorted(str(carpeta / f"{n}.csv") for n in tablas)
