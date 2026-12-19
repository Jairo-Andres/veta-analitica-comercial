"""Radar de demanda: se recalcula solo cuando cambia alguna fuente (programación por activos)."""
import pendulum
from airflow.sdk import dag, task

from activos import CALENDARIO, CEMENTO, ICOCED, IPC, LICENCIAS, RADAR, TRM


@dag(schedule=(LICENCIAS | CEMENTO | ICOCED | IPC | TRM | CALENDARIO),
     start_date=pendulum.datetime(2026, 1, 1, tz="America/Bogota"), catchup=False,
     tags=["litos", "radar"], doc_md=__doc__)
def radar_demanda():
    @task
    def construir():
        from etl import radar
        t, rez, resumen = radar.construir()
        return resumen

    @task
    def validar():
        import pandas as pd
        from etl import config, radar
        return radar.validar(pd.read_csv(config.MODELO / "fact_radar_mes.csv"))

    @task(outlets=[RADAR])
    def publicar():
        import pandas as pd
        from etl import config, radar
        t = pd.read_csv(config.MODELO / "fact_radar_mes.csv")
        rez = radar.rezago_licencias_cemento(t)
        mejor = rez.loc[rez["correlacion"].idxmax()]
        resumen = {"meses": len(t), "desde": int(t["Id_Mes"].min()), "hasta": int(t["Id_Mes"].max()),
                   "rezago_licencias_cemento": int(mejor["rezago_meses"]),
                   "correlacion": float(mejor["correlacion"])}
        return radar.exportar_web(t, rez, resumen)

    construir() >> validar() >> publicar()


radar_demanda()
