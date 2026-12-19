"""DAG del caso LITOS: orquesta el ETL que alimenta el modelo de Power BI y el visor web.

extraer -> [transformar_ventas, transformar_inmuebles] -> construir_modelo -> validar -> exportar_web

Cada tarea llama una función de etl.pipeline que lee y escribe archivos en data/,
así una tarea fallida se puede reintentar sola sin repetir las anteriores.
"""
from datetime import timedelta

import pendulum
from airflow.sdk import dag, task

ARGS = {"owner": "datos", "retries": 2, "retry_delay": timedelta(minutes=1)}


@dag(
    dag_id="litos_pipeline",
    description="Ventas + mercado inmobiliario + IPC -> modelo estrella para Power BI y web",
    schedule="0 6 1 * *",  # el día 1 de cada mes, 6 a. m., cuando llega el corte de ventas
    start_date=pendulum.datetime(2026, 1, 1, tz="America/Bogota"),
    catchup=False,
    default_args=ARGS,
    tags=["litos", "etl", "power-bi"],
    doc_md=__doc__,
)
def litos_pipeline():
    @task
    def extraer():
        from etl import pipeline
        return pipeline.extraer()

    @task
    def transformar_ventas():
        from etl import pipeline
        return pipeline.transformar_ventas()

    @task
    def transformar_inmuebles():
        from etl import pipeline
        return pipeline.transformar_inmuebles()

    @task
    def construir_modelo():
        from etl import pipeline
        return pipeline.construir_modelo()

    @task
    def validar():
        """Si un chequeo de calidad falla, la tarea falla y no se publica nada."""
        from etl import pipeline
        return pipeline.validar()

    @task
    def exportar_web():
        from etl import pipeline
        return pipeline.exportar_web()

    e = extraer()
    tv, ti = transformar_ventas(), transformar_inmuebles()
    e >> [tv, ti]
    m = construir_modelo()
    [tv, ti] >> m
    m >> validar() >> exportar_web()


litos_pipeline()
