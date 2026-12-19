"""Actualiza el radar de punta a punta sin Airflow: lo usa el flujo programado de GitHub Actions.

Hace lo mismo que los DAGs fuentes_dane, fuente_trm, calendario_colombia y radar_demanda,
en secuencia. Uso:  python -m etl.actualizar_radar
"""
import json

from . import ingesta, radar


def main():
    cargas = [ingesta.cargar_calendario(), ingesta.cargar_trm()]
    cargas += [ingesta.cargar_anexo_dane(f) for f in ingesta.ANEXOS_DANE]
    t, rez, resumen = radar.construir()
    chequeos = radar.validar(t)          # lanza un error y no publica si algo falla
    radar.exportar_web(t, rez, resumen)
    print(json.dumps({"cargas": cargas, "resumen": resumen, "chequeos": chequeos}, ensure_ascii=False, default=str, indent=2))


if __name__ == "__main__":
    main()
