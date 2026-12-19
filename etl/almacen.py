"""Almacén analítico en DuckDB: una tabla por fuente + bitácora de cargas.

Cada carga reemplaza los periodos que trae (upsert por llave), así correr dos veces el mismo
mes no duplica nada y un backfill solo toca lo que cambia.
"""
from datetime import datetime, timezone

import duckdb
import pandas as pd

from . import config

LLAVES = {
    "licencias": ["Id_Mes"],          # el anexo trae la serie completa: se reemplaza por mes
    "cemento": ["Id_Mes", "Departamento"],
    "icoced": ["Id_Mes"],
    "ipc": ["Id_Mes"],
    "trm": ["Fecha"],
    "calendario": ["Fecha"],
}


def conectar(solo_lectura=False):
    config.ALMACEN.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(config.ALMACEN), read_only=solo_lectura)
    if not solo_lectura:
        con.execute("""CREATE TABLE IF NOT EXISTS bitacora_cargas (
            fuente VARCHAR, cargado_en TIMESTAMP, periodo_fuente VARCHAR,
            filas_nuevas INTEGER, filas_total INTEGER, origen VARCHAR)""")
    return con


def upsert(tabla, df, periodo_fuente=None, origen=None):
    con = conectar()
    try:
        con.register("nuevo", df)
        existe = con.execute("SELECT count(*) FROM information_schema.tables WHERE table_name = ?",
                             [tabla]).fetchone()[0]
        if not existe:
            con.execute(f"CREATE TABLE {tabla} AS SELECT * FROM nuevo")
            nuevas = len(df)
        else:
            llaves = LLAVES[tabla]
            antes = con.execute(f"SELECT count(*) FROM {tabla}").fetchone()[0]
            cond = " AND ".join(f"t.{k} = n.{k}" for k in llaves)
            con.execute(f"DELETE FROM {tabla} t WHERE EXISTS "
                        f"(SELECT 1 FROM (SELECT DISTINCT {', '.join(llaves)} FROM nuevo) n WHERE {cond})")
            con.execute(f"INSERT INTO {tabla} BY NAME SELECT * FROM nuevo")
            nuevas = con.execute(f"SELECT count(*) FROM {tabla}").fetchone()[0] - antes
        total = con.execute(f"SELECT count(*) FROM {tabla}").fetchone()[0]
        con.execute("INSERT INTO bitacora_cargas VALUES (?, ?, ?, ?, ?, ?)",
                    [tabla, datetime.now(timezone.utc).replace(tzinfo=None), periodo_fuente,
                     int(nuevas), int(total), origen])
        return {"tabla": tabla, "filas_nuevas": int(nuevas), "filas_total": int(total)}
    finally:
        con.close()


def leer(sql):
    con = conectar(solo_lectura=True)
    try:
        return con.execute(sql).df()
    finally:
        con.close()


def ultimo(tabla, columna):
    try:
        return leer(f"SELECT max({columna}) AS m FROM {tabla}")["m"].iloc[0]
    except duckdb.CatalogException:
        return None


def estado():
    """Última carga por fuente, para el panel de salud del pipeline."""
    return leer("""SELECT fuente, max(cargado_en) AS ultima_carga, arg_max(periodo_fuente, cargado_en)
                   AS periodo, arg_max(filas_total, cargado_en) AS filas
                   FROM bitacora_cargas GROUP BY fuente ORDER BY fuente""")
