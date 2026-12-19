"""Radar de demanda de acabados para Cartagena: une las fuentes del almacén en una tabla
mensual y calcula un índice adelantado.

Lógica del índice: una empresa de piedra vende cuando las obras llegan a la etapa de
acabados. Eso pasa meses después de aprobar la licencia y en paralelo a los despachos de
cemento. Los costos (TRM para la piedra importada, ICOCED) restan.
"""
import json

import numpy as np
import pandas as pd

from . import almacen, config

CARTAGENA = "13001"
DESTINOS_ACABADO_ALTO = ("Comercio", "Alojamiento", "Oficina")
PESOS = {  # componente: (peso, signo)
    "m2_vivienda_estrato_4_6": (0.35, 1),
    "m2_no_habitacional": (0.15, 1),
    "cemento_bolivar_t": (0.30, 1),
    "trm_promedio": (0.10, -1),
    "icoced_real": (0.10, -1),
}


def tabla_mensual(desde=201901):
    lic = almacen.leer(f"""
        SELECT Id_Mes,
               sum(Area_m2) FILTER (WHERE Destino = 'Vivienda')                     AS m2_vivienda,
               sum(Area_m2) FILTER (WHERE Destino = 'Vivienda' AND Estrato >= 4)    AS m2_vivienda_estrato_4_6,
               sum(Area_m2) FILTER (WHERE Destino = 'Vivienda' AND Segmento_VIS = 'No VIS') AS m2_vivienda_no_vis,
               sum(Area_m2) FILTER (WHERE Destino IN {DESTINOS_ACABADO_ALTO})       AS m2_no_habitacional,
               sum(Area_m2) FILTER (WHERE Destino = 'Alojamiento')                  AS m2_alojamiento,
               sum(Unidades)                                                       AS unidades_vivienda,
               sum(Licencias)                                                      AS licencias
        FROM licencias WHERE Id_Municipio = '{CARTAGENA}' AND Id_Mes >= {desde}
        GROUP BY Id_Mes""")
    cem = almacen.leer(f"SELECT Id_Mes, Total_t AS cemento_bolivar_t FROM cemento WHERE Id_Mes >= {desde}")
    trm = almacen.leer(f"""SELECT year(Fecha) * 100 + month(Fecha) AS Id_Mes, avg(TRM) AS trm_promedio
                           FROM trm WHERE Fecha >= DATE '{str(desde)[:4]}-{str(desde)[4:]}-01'
                           GROUP BY 1""")
    ipc = almacen.leer(f"SELECT Id_Mes, IPC_Total_Indice, IPC_Var_Anual_pct FROM ipc WHERE Id_Mes >= {desde}")
    ico = almacen.leer(f"SELECT Id_Mes, ICOCED_Cartagena FROM icoced WHERE Id_Mes >= {desde}")
    cal = almacen.leer(f"""SELECT Id_Mes, sum(CAST(Es_Habil AS INT)) AS dias_habiles,
                                  sum(CAST(Es_Festivo AS INT)) AS festivos
                           FROM calendario WHERE Id_Mes >= {desde} GROUP BY 1""")
    t = lic
    for o in (cem, trm, ipc, ico, cal):
        t = t.merge(o, on="Id_Mes", how="outer")
    t = t.sort_values("Id_Mes").reset_index(drop=True)
    t = t[t["Id_Mes"] <= max(lic["Id_Mes"].max(), cem["Id_Mes"].max())]
    t["Id_Mes"] = t["Id_Mes"].astype(int)
    # ICOCED en términos reales (costo de construir frente a la inflación general)
    t["icoced_real"] = t["ICOCED_Cartagena"] / t["IPC_Total_Indice"] * 100
    return t


def indice_adelantado(t, ventana=3):
    z = pd.DataFrame(index=t.index)
    for col, (peso, signo) in PESOS.items():
        s = t[col].rolling(ventana, min_periods=1).mean()
        z[col] = signo * (s - s.mean()) / s.std()
    pesos = pd.Series({c: p for c, (p, _) in PESOS.items()})
    disponibles = z.notna()
    # Si a un mes le falta un componente (p. ej. el ICOCED empieza en 2022), se reparte su peso
    ponderado = (z.fillna(0) * pesos).sum(axis=1) / (disponibles * pesos).sum(axis=1)
    t = t.copy()
    t["indice_demanda"] = (100 + 10 * ponderado).round(1)
    for c in PESOS:
        t[f"z_{c}"] = z[c].round(3)
    return t


def rezago_licencias_cemento(t, max_rezago=18):
    """Correlación entre m² licenciados (hace k meses) y despachos de cemento hoy."""
    a = t["m2_vivienda"].rolling(3, min_periods=1).mean()
    b = t["cemento_bolivar_t"].rolling(3, min_periods=1).mean()
    filas = [{"rezago_meses": k, "correlacion": round(float(a.shift(k).corr(b)), 3)}
             for k in range(0, max_rezago + 1)]
    return pd.DataFrame(filas)


def mezcla_estrato(desde=201901):
    return almacen.leer(f"""
        SELECT Id_Mes // 100 AS Anio, Estrato, sum(Area_m2) AS m2
        FROM licencias WHERE Id_Municipio = '{CARTAGENA}' AND Destino = 'Vivienda'
             AND Id_Mes >= {desde} AND Estrato > 0
        GROUP BY 1, 2 ORDER BY 1, 2""")


def construir():
    t = indice_adelantado(tabla_mensual())
    rez = rezago_licencias_cemento(t)
    config.MODELO.mkdir(parents=True, exist_ok=True)
    t.to_csv(config.MODELO / "fact_radar_mes.csv", index=False, encoding="utf-8-sig")
    mejor = rez.loc[rez["correlacion"].idxmax()]
    return t, rez, {"meses": len(t), "desde": int(t["Id_Mes"].min()), "hasta": int(t["Id_Mes"].max()),
                    "rezago_licencias_cemento": int(mejor["rezago_meses"]),
                    "correlacion": float(mejor["correlacion"])}


def _limpio(v):
    if isinstance(v, (np.floating, float)):
        return None if np.isnan(v) else round(float(v), 4)
    if isinstance(v, (np.integer,)):
        return int(v)
    return v


def exportar_web(t, rez, resumen):
    config.WEB.mkdir(parents=True, exist_ok=True)
    est = almacen.estado()
    datos = {
        "resumen": resumen,
        "meses": [{k: _limpio(v) for k, v in fila.items()} for fila in t.to_dict(orient="records")],
        "rezago": rez.to_dict(orient="records"),
        "estrato": mezcla_estrato().to_dict(orient="records"),
        "pesos": {k: {"peso": p, "signo": s} for k, (p, s) in PESOS.items()},
        "estado_fuentes": [{"fuente": r.fuente, "ultima_carga": str(r.ultima_carga)[:16],
                            "periodo": r.periodo, "filas": int(r.filas)} for r in est.itertuples()],
    }
    (config.WEB / "radar.json").write_text(json.dumps(datos, ensure_ascii=False, default=str))
    return {"archivo": str(config.WEB / "radar.json")}


def validar(t):
    """Chequeos del radar. Errores detienen la publicación; avisos solo se registran."""
    hoy = pd.Timestamp.today()
    ultimo = pd.Timestamp(year=int(t["Id_Mes"].max()) // 100, month=int(t["Id_Mes"].max()) % 100, day=1)
    meses = pd.period_range(str(t["Id_Mes"].min()), periods=len(t), freq="M").strftime("%Y%m").astype(int)
    r = [
        ("Meses consecutivos sin huecos", list(meses) == list(t["Id_Mes"]), "error"),
        ("Áreas licenciadas no negativas", (t[[c for c in t.columns if c.startswith("m2_")]].fillna(0) >= 0).all().all(), "error"),
        ("Índice calculado en los últimos 12 meses", t["indice_demanda"].tail(12).notna().all(), "error"),
        ("TRM en rango plausible (1.500-7.000)", t["trm_promedio"].dropna().between(1500, 7000).all(), "error"),
        ("Datos del DANE con menos de 5 meses de atraso", (hoy - ultimo).days < 150, "aviso"),
    ]
    res = [{"chequeo": n, "ok": bool(ok), "nivel": nivel} for n, ok, nivel in r]
    errores = [x["chequeo"] for x in res if not x["ok"] and x["nivel"] == "error"]
    if errores:
        raise RuntimeError(f"Radar con errores de calidad: {errores}")
    return res
