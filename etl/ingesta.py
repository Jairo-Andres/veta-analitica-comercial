"""Tareas de ingesta: una función por fuente, idempotentes. Las llaman los DAGs de Airflow."""
from . import almacen, config
from .fuentes import calendario, cemento, dane, elic, icoced, ipc, trm

ANEXOS_DANE = {"licencias": elic, "cemento": cemento, "icoced": icoced, "ipc": ipc}


def periodo_disponible(fuente):
    """AAAAMM del anexo más reciente publicado por el DANE para la fuente (o None)."""
    r = dane.buscar_ultimo(ANEXOS_DANE[fuente].PLANTILLA)
    return r[1] if r else None


def periodo_cargado(fuente):
    est = almacen.estado() if config.ALMACEN.exists() else None
    if est is None or est.empty or fuente not in set(est["fuente"]):
        return None
    return int(est.set_index("fuente").loc[fuente, "periodo"])


def cargar_anexo_dane(fuente):
    modulo = ANEXOS_DANE[fuente]
    url, periodo = dane.buscar_ultimo(modulo.PLANTILLA)
    ruta = dane.descargar(url, config.DESCARGAS / fuente)
    df = modulo.leer(ruta)
    return almacen.upsert(fuente, df, periodo_fuente=str(periodo), origen=url) | {"periodo": periodo}


def cargar_trm():
    desde = almacen.ultimo("trm", "Fecha") if config.ALMACEN.exists() else None
    df = trm.leer(desde=desde)
    if df.empty:
        return {"tabla": "trm", "filas_nuevas": 0}
    return almacen.upsert("trm", df, periodo_fuente=str(df["Fecha"].max()), origen=trm.URL)


def cargar_calendario():
    return almacen.upsert("calendario", calendario.construir(), periodo_fuente="2019-2027",
                          origen="holidays (Colombia)")
