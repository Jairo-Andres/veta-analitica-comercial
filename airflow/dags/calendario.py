"""Calendario de Colombia (festivos, días hábiles, quincenas, temporadas). Una vez al año."""
import pendulum
from airflow.sdk import dag, task

from activos import CALENDARIO


@dag(schedule="@yearly", start_date=pendulum.datetime(2026, 1, 1, tz="America/Bogota"),
     catchup=False, tags=["litos", "fuente"])
def calendario_colombia():
    @task(outlets=[CALENDARIO])
    def cargar():
        from etl import ingesta
        return ingesta.cargar_calendario()

    cargar()


calendario_colombia()
