"""TRM diaria (Superfinanciera / Banco de la República) desde la API abierta de datos.gov.co.

Carga incremental: solo pide los días posteriores al último que ya está en el almacén.
"""
import pandas as pd
import requests

URL = "https://www.datos.gov.co/resource/32sa-8pi3.json"


def leer(desde=None, limite=50000):
    params = {"$select": "valor,vigenciadesde,vigenciahasta", "$order": "vigenciadesde",
              "$limit": limite}
    if desde:
        params["$where"] = f"vigenciadesde > '{pd.Timestamp(desde):%Y-%m-%dT00:00:00}'"
    r = requests.get(URL, params=params, timeout=60)
    r.raise_for_status()
    d = pd.DataFrame(r.json())
    if d.empty:
        return pd.DataFrame(columns=["Fecha", "TRM"])
    d["Desde"] = pd.to_datetime(d["vigenciadesde"]).dt.date
    d["Hasta"] = pd.to_datetime(d["vigenciahasta"]).dt.date
    d["TRM"] = d["valor"].astype(float)
    # Una TRM rige de viernes a lunes: se expande a un valor por día calendario
    filas = [(dia.date(), r.TRM) for r in d.itertuples()
             for dia in pd.date_range(r.Desde, r.Hasta)]
    return pd.DataFrame(filas, columns=["Fecha", "TRM"]).drop_duplicates("Fecha", keep="last")
