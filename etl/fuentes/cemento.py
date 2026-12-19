"""Despachos de cemento gris por departamento (ECG, DANE): termómetro de la obra en curso."""
import unicodedata

import pandas as pd

from .dane import mes_a_numero

PLANTILLA = "ECG/anex-ECG-{mes}{anio}.xlsx"


def _sin_tildes(s):
    return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().strip()


def leer(ruta, departamento="BOLIVAR"):
    a = pd.read_excel(ruta, sheet_name="Anexo 6", header=None, skiprows=8)
    a = a.iloc[:, :6]
    a.columns = ["Anio", "Mes", "Departamento", "Granel_t", "Empacado_t", "Total_t"]
    a["Anio"] = a["Anio"].ffill()
    a = a.dropna(subset=["Mes", "Departamento"])
    a = a[a["Departamento"].map(_sin_tildes) == departamento].copy()
    a["Id_Mes"] = a["Anio"].astype(int) * 100 + a["Mes"].map(mes_a_numero)
    for c in ["Granel_t", "Empacado_t", "Total_t"]:
        a[c] = pd.to_numeric(a[c], errors="coerce")
    a["Departamento"] = "Bolívar"
    return a[["Id_Mes", "Departamento", "Granel_t", "Empacado_t", "Total_t"]].reset_index(drop=True)
