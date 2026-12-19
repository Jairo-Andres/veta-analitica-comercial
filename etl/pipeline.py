"""Pasos del pipeline. Cada paso lee y escribe archivos, así Airflow puede correrlos
como tareas separadas y reintentarlos por su cuenta.

Uso local:  python -m etl.pipeline            (todos los pasos)
            python -m etl.pipeline validar    (un paso)
"""
import json
import sys

import pandas as pd

from . import calidad, config, inmuebles, modelo, ventas, web
from .utilidades import guardar_parquet, leer_parquet

S = config.STAGING


def extraer():
    """Lee las tres fuentes crudas y las deja en staging (parquet)."""
    config.asegurar_carpetas()
    v = ventas.extraer(config.ARCHIVO_VENTAS)
    p = inmuebles.extraer(config.ARCHIVO_INMUEBLES)
    ipc = pd.read_csv(config.ARCHIVO_IPC)
    guardar_parquet(v, S / "ventas_crudo.parquet")
    guardar_parquet(p.astype({"title": "string", "description": "string"}),
                    S / "inmuebles_crudo.parquet")
    guardar_parquet(ipc, S / "ipc.parquet")
    return {"ventas": len(v), "inmuebles": len(p), "ipc": len(ipc)}


def transformar_ventas():
    v = ventas.transformar(leer_parquet(S / "ventas_crudo.parquet"))
    guardar_parquet(v, S / "ventas.parquet")
    return {"lineas": len(v), "anuladas": int(v["Linea_Anulada"].sum())}


def transformar_inmuebles():
    p = leer_parquet(S / "inmuebles_crudo.parquet")
    ipc = leer_parquet(S / "ipc.parquet")
    f, origen = inmuebles.transformar(p)
    f = inmuebles.precio_real(f, ipc, config.MES_CIERRE)
    guardar_parquet(f, S / "inmuebles.parquet")
    return {"origen": origen, "modelo": len(f)}


def construir_modelo():
    v = leer_parquet(S / "ventas.parquet")
    fi = leer_parquet(S / "inmuebles.parquet")
    ipc = leer_parquet(S / "ipc.parquet")
    fv = ventas.tabla_hechos(v)
    tablas = {"fact_ventas": fv, "fact_oferta_inmuebles": fi, "fact_ipc": ipc,
              "dim_calendario": modelo.dim_calendario(),
              "dim_geografia": modelo.dim_geografia(config.ID_MUNICIPIO_SALA),
              "dim_zona_barrio": modelo.dim_zona_barrio(fi), **ventas.dimensiones(v)}
    bitacora = {
        "ventas_lineas": len(fv),
        "ventas_lineas_anuladas": int(fv["Linea_Anulada"].sum()),
        "ventas_devoluciones": int(fv["Es_Devolucion"].sum()),
        "ventas_neta_total": round(float(fv["Venta_Neta"].sum()), 2),
        "ventas_bruta_total": round(float(fv["Venta_Bruta"].sum()), 2),
        "inmuebles_avisos": len(fi),
        "inmuebles_barrio_identificado": round(float((fi["Barrio"] != "Sin identificar").mean()), 4),
    }
    modelo.exportar(tablas, config.MODELO, bitacora)
    return bitacora


def cargar_modelo():
    tablas = {}
    for ruta in sorted(config.MODELO.glob("*.csv")):
        tablas[ruta.stem] = pd.read_csv(ruta, encoding="utf-8-sig",
                                        dtype={"Id_Municipio": str, "Producto": str})
    return tablas


def validar():
    res = calidad.resumen(calidad.validar(cargar_modelo()))
    (config.MODELO / "_calidad.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    if res["errores"]:
        malos = [x["chequeo"] for x in res["resultados"] if not x["ok"]]
        raise RuntimeError(f"Chequeos de calidad fallidos: {malos}")
    return {"chequeos": res["total"], "errores": 0}


def exportar_web():
    return web.exportar(cargar_modelo(), config.WEB)


PASOS = {"extraer": extraer, "transformar_ventas": transformar_ventas,
         "transformar_inmuebles": transformar_inmuebles,
         "construir_modelo": construir_modelo, "validar": validar,
         "exportar_web": exportar_web}


def main(argv):
    pasos = argv or list(PASOS)
    for nombre in pasos:
        print(f"[{nombre}]", PASOS[nombre]())


if __name__ == "__main__":
    main(sys.argv[1:])
