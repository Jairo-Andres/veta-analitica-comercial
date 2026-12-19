"""Pruebas de reglas de negocio y de privacidad sobre el pipeline completo."""
import json
import re

import pandas as pd
import pytest

from etl import config, pipeline, ventas


@pytest.fixture(scope="session")
def modelo(tmp_path_factory, monkeypatch_session):
    destino = tmp_path_factory.mktemp("datos")
    monkeypatch_session.setattr(config, "STAGING", destino / "staging")
    monkeypatch_session.setattr(config, "MODELO", destino / "modelo")
    monkeypatch_session.setattr(config, "WEB", destino / "web")
    monkeypatch_session.setattr(pipeline, "S", destino / "staging")
    pipeline.main([])
    return pipeline.cargar_modelo(), destino


@pytest.fixture(scope="session")
def monkeypatch_session():
    mp = pytest.MonkeyPatch()
    yield mp
    mp.undo()


def test_calidad_sin_errores(modelo):
    _, destino = modelo
    res = json.loads((destino / "modelo" / "_calidad.json").read_text())
    assert res["errores"] == 0


def test_anuladas_no_suman_en_venta_neta(modelo):
    t, _ = modelo
    fv = t["fact_ventas"]
    assert (fv.loc[fv["Linea_Anulada"], "Venta_Neta"] == 0).all()
    assert fv["Linea_Anulada"].sum() == 622


def test_devoluciones_son_negativas(modelo):
    fv = modelo[0]["fact_ventas"]
    assert (fv.loc[fv["Es_Devolucion"], "Total_Prod"] < 0).all()


def test_m2_solo_unidad_m2(modelo):
    fv = modelo[0]["fact_ventas"]
    assert (fv.loc[fv["Und_Venta"] != "M2", "M2_Vendidos"] == 0).all()


def test_precio_real_mayor_o_igual_al_nominal(modelo):
    fi = modelo[0]["fact_oferta_inmuebles"].dropna(subset=["Precio_m2"])
    # la inflación 2020-2022 fue positiva: llevar a pesos de dic-2022 nunca baja el precio
    assert (fi["Precio_m2_2022"] >= fi["Precio_m2"].round(0) - 1).all()


def test_sin_datos_personales(modelo):
    t, destino = modelo
    texto = " ".join(tabla.astype(str).to_csv() for tabla in t.values())
    assert not re.search(r"[\w.+-]+@[\w-]+\.\w+", texto)
    assert "Nombre_Cliente" not in texto


def test_segmento_por_nombre():
    df = pd.DataFrame({"Nombre_Cliente": ["EMPRESA 0001 S.A.S.", "CLIENTE 0002"],
                       "Nombre_Vendedor": ["ASESOR 01"] * 2, "Venta_Neta": [1, 1],
                       "Linea_Anulada": [False] * 2, "Total_Prod": [1, 1],
                       "Codigo_UEN": ["PNAT"] * 2, "Und_Venta": ["M2"] * 2, "Cantidad": [1, 1]})
    out = ventas.enriquecer(df)
    assert list(out["Segmento_Cliente"]) == ["Empresa / Persona jurídica", "Persona natural"]
