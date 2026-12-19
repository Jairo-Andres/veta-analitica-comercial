"""Calendario diario de Colombia: festivos, días hábiles, quincenas, primas y temporadas."""
import holidays
import pandas as pd


def construir(inicio="2019-01-01", fin="2027-12-31"):
    dias = pd.date_range(inicio, fin, freq="D")
    fest = holidays.Colombia(years=range(dias[0].year, dias[-1].year + 1), language="es")
    c = pd.DataFrame({"Fecha": dias.date})
    c["Id_Mes"] = dias.year * 100 + dias.month
    c["Dia_Semana"] = dias.dayofweek + 1
    c["Es_Festivo"] = [d in fest for d in c["Fecha"]]
    c["Nombre_Festivo"] = [fest.get(d) for d in c["Fecha"]]
    c["Es_Habil"] = (c["Dia_Semana"] <= 5) & ~c["Es_Festivo"]
    fin_mes = dias.is_month_end
    c["Es_Quincena"] = (dias.day == 15) | fin_mes
    c["Es_Prima"] = dias.month.isin([6, 12]) & (dias.day >= 15)
    # Temporada alta turística en Cartagena: fin de año, vacaciones de mitad de año y Semana Santa
    santa = {d for d, n in fest.items() if "Santo" in str(n)}
    c["Temporada_Alta"] = (dias.month.isin([1, 6, 7, 12]) |
                           c["Fecha"].map(lambda d: any(abs((d - s).days) <= 4 for s in santa)))
    return c


def resumen_mensual(c):
    return (c.groupby("Id_Mes").agg(Dias_Habiles=("Es_Habil", "sum"),
                                    Festivos=("Es_Festivo", "sum"),
                                    Dias_Temporada_Alta=("Temporada_Alta", "sum"))
            .reset_index())
