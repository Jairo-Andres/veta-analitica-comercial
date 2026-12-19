"""TRM diaria desde datos.gov.co. Carga incremental: solo pide los días nuevos."""
from datetime import timedelta

import pendulum
from airflow.sdk import dag, task

from activos import TRM


@dag(schedule="30 8 * * 1-5",  # días hábiles, 8:30 a. m., después de que se publica la TRM
     start_date=pendulum.datetime(2026, 1, 1, tz="America/Bogota"), catchup=False,
     default_args={"retries": 3, "retry_delay": timedelta(minutes=10)},
     tags=["litos", "fuente", "diaria"])
def fuente_trm():
    @task(outlets=[TRM])
    def cargar():
        from etl import ingesta
        return ingesta.cargar_trm()

    cargar()


fuente_trm()
