"""IPC total (DANE, serie de empalme, base dic-2018 = 100)."""
import pandas as pd

PLANTILLA = "IPC/{mes}{anio}/anex-IPC-Indices-{mes}{anio}.xlsx"


def leer(ruta):
    raw = pd.read_excel(ruta, sheet_name="IndicesIPC", header=None)
    fila = raw.index[raw[0].astype(str).str.strip() == "Mes"][0]
    tabla = raw.iloc[fila + 1: fila + 13].copy()
    tabla.columns = ["Mes"] + [int(float(c)) for c in raw.iloc[fila, 1:]]
    largo = tabla.melt(id_vars="Mes", var_name="Anio", value_name="IPC_Total_Indice")
    largo["Mes_Num"] = largo.groupby("Anio").cumcount() + 1
    largo = largo.dropna(subset=["IPC_Total_Indice"]).sort_values(["Anio", "Mes_Num"])
    largo["IPC_Total_Indice"] = largo["IPC_Total_Indice"].astype(float)
    largo["IPC_Var_Mensual_pct"] = (largo["IPC_Total_Indice"].pct_change() * 100).round(2)
    largo["IPC_Var_Anual_pct"] = (largo["IPC_Total_Indice"].pct_change(12) * 100).round(2)
    largo["Id_Mes"] = largo["Anio"] * 100 + largo["Mes_Num"]
    return largo[["Id_Mes", "IPC_Total_Indice", "IPC_Var_Mensual_pct",
                  "IPC_Var_Anual_pct"]].reset_index(drop=True)
