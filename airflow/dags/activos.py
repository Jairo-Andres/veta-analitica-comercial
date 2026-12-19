"""Activos (assets) de Airflow: cada fuente avisa cuando cambia y el radar se recalcula solo."""
from airflow.sdk import Asset

TRM = Asset("litos://almacen/trm")
LICENCIAS = Asset("litos://almacen/licencias")
CEMENTO = Asset("litos://almacen/cemento")
ICOCED = Asset("litos://almacen/icoced")
IPC = Asset("litos://almacen/ipc")
CALENDARIO = Asset("litos://almacen/calendario")
RADAR = Asset("litos://web/radar.json")
