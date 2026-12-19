"""Chequeos de calidad e integridad del modelo. Un chequeo 'error' detiene el pipeline."""
import re

import pandas as pd

TELEFONO = re.compile(r"\b3\d{2}[\s.-]?\d{3}[\s.-]?\d{4}\b")
CORREO = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def _chk(nombre, ok, detalle, nivel="error"):
    return {"chequeo": nombre, "ok": bool(ok), "nivel": nivel, "detalle": detalle}


def _fk(hecho, col, dim, col_dim=None):
    col_dim = col_dim or col
    faltan = set(hecho[col].dropna().astype(str)) - set(dim[col_dim].astype(str))
    return _chk(f"Llave {col} existe en su dimensión", not faltan,
                f"{len(faltan)} valores sin dimensión" if faltan else "100 % cubierto")


def validar(t):
    fv, fi, ipc = t["fact_ventas"], t["fact_oferta_inmuebles"], t["fact_ipc"]
    r = [
        _chk("Id_Linea es única", fv["Id_Linea"].is_unique, f"{len(fv)} líneas"),
        _chk("Id_Aviso es único", fi["Id_Aviso"].is_unique, f"{len(fi)} avisos"),
        _fk(fv, "Id_Mes", t["dim_calendario"]),
        _fk(fv, "Id_Vendedor", t["dim_vendedor"]),
        _fk(fv, "Id_Cliente", t["dim_cliente"]),
        _fk(fv, "Producto", t["dim_producto"]),
        _fk(fv, "Codigo_UEN", t["dim_uen"]),
        _fk(fv, "Id_Municipio", t["dim_geografia"]),
        _fk(fi, "Id_Mes", t["dim_calendario"]),
        _fk(fi, "Id_Municipio", t["dim_geografia"]),
        _fk(fi, "Id_Zona_Barrio", t["dim_zona_barrio"]),
        _fk(ipc, "Id_Mes", t["dim_calendario"]),
        _chk("IPC completo (36 meses)",
             len(ipc) == 36 and ipc["IPC_Total_Indice"].notna().all(), f"{len(ipc)} meses"),
        _chk("Líneas anuladas vienen en pares (factura + nota crédito)",
             fv["Linea_Anulada"].sum() % 2 == 0, f"{int(fv['Linea_Anulada'].sum())} líneas"),
        _chk("Venta neta = suma de Total_Prod sin anuladas",
             abs(fv["Venta_Neta"].sum() - fv.loc[~fv["Linea_Anulada"], "Total_Prod"].sum()) < 1,
             f"{fv['Venta_Neta'].sum():,.0f}".replace(",", ".")),
        _chk("Precio por m² solo con precio válido",
             fi.loc[~fi["Precio_Valido"], "Precio_m2"].isna().all(), "ok"),
    ]
    # Privacidad: el modelo no debe llevar nombres ni contactos
    columnas = [c for tabla in t.values() for c in tabla.columns]
    r.append(_chk("Sin columnas de nombres reales",
                  not any(c in ("Nombre_Cliente", "Nombre_Vendedor") for c in columnas),
                  "el modelo usa solo llaves sustitutas"))
    textos = pd.concat([tabla[c].astype(str) for tabla in t.values()
                        for c in tabla.select_dtypes(include=["object", "string"]).columns])
    fugas = textos.str.contains(TELEFONO).sum() + textos.str.contains(CORREO).sum()
    r.append(_chk("Sin teléfonos ni correos en el modelo", fugas == 0, f"{fugas} coincidencias"))
    # Avisos: calidad informativa (no detiene)
    r.append(_chk("Avisos con barrio identificado (Cartagena)",
                  True, f"{(fi['Barrio'] != 'Sin identificar').mean():.1%}", nivel="info"))
    return r


def resumen(resultados):
    errores = [x for x in resultados if not x["ok"] and x["nivel"] == "error"]
    return {"total": len(resultados), "errores": len(errores), "resultados": resultados}
