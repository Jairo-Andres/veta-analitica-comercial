"""Pruebas del radar de demanda con datos sintéticos (no necesitan internet)."""
import numpy as np
import pandas as pd

from etl import radar
from etl.fuentes import calendario


def _tabla(n=48, rezago=6, semilla=1):
    rng = np.random.default_rng(semilla)
    meses = pd.period_range("2019-01", periods=n, freq="M").strftime("%Y%m").astype(int)
    m2 = 20000 + 8000 * np.sin(np.arange(n) / 4) + rng.normal(0, 500, n)
    cemento = np.roll(m2, rezago) * 2.5
    return pd.DataFrame({
        "Id_Mes": meses,
        "m2_vivienda": m2,
        "m2_vivienda_estrato_4_6": m2 * 0.6,
        "m2_no_habitacional": 3000 + rng.normal(0, 300, n),
        "cemento_bolivar_t": cemento,
        "trm_promedio": 3800 + rng.normal(0, 100, n),
        "icoced_real": [np.nan] * 36 + list(100 + rng.normal(0, 2, n - 36)),
    })


def test_indice_reparte_peso_si_falta_un_componente():
    t = radar.indice_adelantado(_tabla())
    assert t["indice_demanda"].notna().all()
    assert t["z_icoced_real"].head(36).isna().all()


def test_indice_sube_con_la_demanda():
    t = _tabla()
    base = radar.indice_adelantado(t)["indice_demanda"].iloc[-1]
    t.loc[t.index[-3:], ["m2_vivienda_estrato_4_6", "cemento_bolivar_t"]] *= 3
    assert radar.indice_adelantado(t)["indice_demanda"].iloc[-1] > base


def test_trm_alta_resta():
    t = _tabla()
    base = radar.indice_adelantado(t)["indice_demanda"].iloc[-1]
    t.loc[t.index[-3:], "trm_promedio"] *= 1.5
    assert radar.indice_adelantado(t)["indice_demanda"].iloc[-1] < base


def test_rezago_detecta_el_retraso_sembrado():
    rez = radar.rezago_licencias_cemento(_tabla(n=72, rezago=6))
    assert int(rez.loc[rez["correlacion"].idxmax(), "rezago_meses"]) == 6


def test_validar_ignora_puntajes_z_negativos():
    t = radar.indice_adelantado(_tabla())
    t["Id_Mes"] = pd.period_range(end=pd.Timestamp.today(), periods=len(t), freq="M").strftime("%Y%m").astype(int)
    assert (t.filter(like="z_") < 0).any().any()
    radar.validar(t)  # no debe lanzar error


def test_calendario_festivos_colombia():
    c = calendario.construir("2024-01-01", "2024-12-31")
    fest = set(c.loc[c["Es_Festivo"], "Fecha"].astype(str))
    assert {"2024-01-01", "2024-07-20", "2024-12-25"} <= fest
    assert not c.loc[c["Es_Festivo"], "Es_Habil"].any()
    assert c["Es_Quincena"].sum() == 24
