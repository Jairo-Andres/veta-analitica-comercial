"""Licencias de construcción (ELIC, DANE): m² aprobados por municipio, destino y estrato.

Es el indicador adelantado más directo para una empresa de acabados: una licencia aprobada
hoy se convierte en pisos, baños y mesones entre 6 y 18 meses después.
"""
import pandas as pd

PLANTILLA = "ELIC/anex-ELIC-SerieTipoBaseMun-{mes}{anio}.xlsx"
DESTINO = {1: "Vivienda", 2: "Industria", 3: "Oficina", 4: "Bodega", 5: "Comercio",
           6: "Alojamiento", 7: "Educación", 8: "Salud", 9: "Administración pública",
           10: "Religioso", 11: "Social-recreacional", 12: "Otros"}
VIS = {0: "No aplica", 1: "VIS", 2: "No VIS", 3: "VIP"}


def leer(ruta, cod_depto="13"):
    """Filas del departamento (Bolívar = 13) desde 2005, una por combinación de atributos."""
    e = pd.read_excel(ruta, sheet_name="elic", dtype=str)
    e = e[e["cod_depto"] == cod_depto].copy()
    for c in ["obj_tra", "destino", "tipo_vivi", "VIS_NVIS", "estrato", "area", "unidades",
              "licencias"]:
        e[c] = pd.to_numeric(e[c], errors="coerce").fillna(0)
    e["Id_Mes"] = (e["año"].astype(int) * 100 + e["mes"].astype(int))
    e["Id_Municipio"] = e["cod_depto"] + e["cod_muni"]
    e["Destino"] = e["destino"].astype(int).map(DESTINO)
    e["Tipo_Vivienda"] = e["tipo_vivi"].map({0: "No aplica", 1: "Casa", 2: "Apartamento"})
    e["Segmento_VIS"] = e["VIS_NVIS"].astype(int).map(VIS)
    e["Estrato"] = e["estrato"].astype(int)
    e["Es_Obra_Nueva"] = e["obj_tra"] == 1
    return (e.rename(columns={"area": "Area_m2", "unidades": "Unidades", "licencias": "Licencias"})
            [["Id_Mes", "Id_Municipio", "Destino", "Tipo_Vivienda", "Segmento_VIS", "Estrato",
              "Es_Obra_Nueva", "Area_m2", "Unidades", "Licencias"]].reset_index(drop=True))
