"""Índice de costos de la construcción de edificaciones (ICOCED, DANE), total y Cartagena."""
import pandas as pd

from .dane import mes_a_numero

PLANTILLA = "ICOCED/anex-ICOCED-{mes}{anio}.xlsx"


def leer(ruta, dominio="Cartagena"):
    a = pd.read_excel(ruta, sheet_name="Anexo 1", header=None)
    fila_dom = a.iloc[7]
    col = next(j for j, v in fila_dom.items() if isinstance(v, str) and v.startswith(dominio))
    d = a.iloc[11:, [0, 1, 2, col]].copy()
    d.columns = ["Anio", "Mes", "ICOCED_Total", "ICOCED_Cartagena"]
    d["Anio"] = pd.to_numeric(d["Anio"], errors="coerce").ffill()
    d = d.dropna(subset=["Mes", "ICOCED_Total"])
    d = d[d["Mes"].astype(str).str.lower().str[:3].isin(
        ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"])]
    d["Id_Mes"] = d["Anio"].astype(int) * 100 + d["Mes"].map(mes_a_numero)
    for c in ["ICOCED_Total", "ICOCED_Cartagena"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d[["Id_Mes", "ICOCED_Total", "ICOCED_Cartagena"]].reset_index(drop=True)
