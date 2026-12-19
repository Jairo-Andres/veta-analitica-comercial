"""Activos (assets) de Airflow: cada fuente avisa cuando cambia y el radar se recalcula solo."""
from airflow.sdk import Asset

TRM = Asset("veta://almacen/trm")
LICENCIAS = Asset("veta://almacen/licencias")
CEMENTO = Asset("veta://almacen/cemento")
ICOCED = Asset("veta://almacen/icoced")
IPC = Asset("veta://almacen/ipc")
CALENDARIO = Asset("veta://almacen/calendario")
RADAR = Asset("veta://web/radar.json")
