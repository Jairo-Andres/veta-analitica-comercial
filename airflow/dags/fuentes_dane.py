"""Anexos mensuales del DANE: licencias de construcción, cemento gris, ICOCED e IPC.

El DANE publica cada operación en una fecha distinta del mes y sin API. El DAG revisa a
diario si apareció un periodo nuevo; si no, la rama se salta (short-circuit) y no descarga
nada. Cuando sí hay periodo nuevo, carga y emite el activo, que despierta al radar.
"""
from datetime import timedelta

import pendulum
from airflow.sdk import dag, task, task_group

from activos import CEMENTO, ICOCED, IPC, LICENCIAS

FUENTES = {"licencias": LICENCIAS, "cemento": CEMENTO, "icoced": ICOCED, "ipc": IPC}


@dag(schedule="0 9 * * *", start_date=pendulum.datetime(2026, 1, 1, tz="America/Bogota"),
     catchup=False, max_active_runs=1,
     default_args={"retries": 3, "retry_delay": timedelta(minutes=15)},
     tags=["litos", "fuente", "dane", "mensual"], doc_md=__doc__)
def fuentes_dane():
    for nombre, activo in FUENTES.items():
        @task_group(group_id=nombre)
        def grupo(nombre=nombre, activo=activo):
            @task.short_circuit(task_id="hay_periodo_nuevo")
            def hay_periodo_nuevo():
                from etl import ingesta
                disponible = ingesta.periodo_disponible(nombre)
                cargado = ingesta.periodo_cargado(nombre)
                print(f"{nombre}: publicado {disponible}, cargado {cargado}")
                return disponible is not None and (cargado is None or disponible > cargado)

            @task(task_id="cargar", outlets=[activo])
            def cargar():
                from etl import ingesta
                return ingesta.cargar_anexo_dane(nombre)

            hay_periodo_nuevo() >> cargar()

        grupo()


fuentes_dane()
