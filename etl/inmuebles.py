"""Dataset 2: avisos de Properati (Bolívar, jul-2020 a ago-2021). Datos públicos."""
import re

import pandas as pd

from .utilidades import norm

DIVIPOLA = {"Cartagena": "13001", "Turbaco": "13836", "Arjona": "13052",
            "Santa Catalina": "13673", "Turbaná": "13838", "Santa Rosa": "13683",
            "Clemencia": "13222", "Villanueva": "13873",
            "San Juan Nepomuceno": "13657", "María la Baja": "13442"}

BARRIOS = {
    "Bocagrande - Castillogrande": ["BOCAGRANDE", "BOCA GRANDE", "CASTILLOGRANDE",
                                    "CASTILLO GRANDE", "EL LAGUITO", "LAGUITO"],
    "Centro Histórico": ["CENTRO HISTORICO", "CIUDAD AMURALLADA", "GETSEMANI",
                         "SAN DIEGO", "LA MATUNA", "CENTRO"],
    "Zona Norte": ["ZONA NORTE", "CRESPO", "MARBELLA", "EL CABRERO", "CABRERO",
                   "CIELO MAR", "CIELOMAR", "LA BOQUILLA", "MANZANILLO DEL MAR",
                   "MANZANILLLO", "SERENA DEL MAR", "LOS MORROS", "MORROS",
                   "KARIBANA", "BARCELONA DE INDIAS", "LAGUNA CLUB", "POZON",
                   "PONTEZUELA", "VIA AL MAR", "ANILLO VIAL", "CANAPOTE"],
    "Manga - Pie de la Popa": ["MANGA", "PIE DE LA POPA", "PIE DEL CERRO",
                               "TORICES", "DANIEL LEMAITRE", "ESPINAL",
                               "LO AMADOR", "LA POPA"],
    "Suroccidente residencial": ["ALTO BOSQUE", "EL BOSQUE", "BOSQUE", "LOS ALPES",
                                 "SANTA LUCIA", "TERNERA", "SAN FERNANDO",
                                 "EL RECREO", "SANTA MONICA", "VILLA BARRAZA",
                                 "LA PLAZUELA", "LAS GAVIOTAS", "BLAS DE LEZO",
                                 "LA CONCEPCION", "ZARAGOCILLA", "ESCALLON VILLA",
                                 "LOS EJECUTIVOS", "PLAN 400", "EL CAMPESTRE",
                                 "LA CAROLINA", "PARAGUAY", "AMBERES", "ALAMEDA",
                                 "BARRIO CHINO", "SAN PEDRO", "EL PRADO",
                                 "MARIA AUXILIADORA", "TURBACO ROAD"],
    "Industrial - Mamonal": ["MAMONAL", "ALBORNOZ", "EL BOSQUE INDUSTRIAL"],
    "Insular y rural": ["BARU", "TIERRA BOMBA", "BOCACHICA", "ISLAS DEL ROSARIO",
                        "PUNTA ARENA", "PASACABALLOS", "ISLA "],
}
PARES = sorted([(b.strip(), z) for z, bs in BARRIOS.items() for b in bs],
               key=lambda x: -len(x[0]))
PATRONES = [(re.compile(r"\b" + re.escape(b) + r"\b"), b, z) for b, z in PARES]
LIMITES_PRECIO = {"Venta": (2e7, 5e10), "Arriendo": (3e5, 2e8)}


def extraer(ruta):
    return pd.read_csv(ruta, compression="infer")


def _barrio(titulo, desc):
    for t in (titulo, desc):
        for pat, b, z in PATRONES:
            if pat.search(t):
                return b.title(), z
    return "Sin identificar", "Sin identificar"


def transformar(p):
    filas_origen = len(p)
    p = p[(p["l1"] == "Colombia") & (p["l2"] == "Bolívar")].copy()

    # Coordenadas dentro del departamento (caja aproximada)
    ok = p["lat"].between(7.0, 11.2) & p["lon"].between(-76.3, -73.6)
    p["Coordenada_Valida"] = ok
    p.loc[~ok, ["lat", "lon"]] = pd.NA

    p["titulo_n"] = p["title"].map(norm)
    p["desc_n"] = p["description"].map(norm)
    texto = p["titulo_n"] + " " + p["desc_n"]

    otras = r"\b(?:BOGOTA|MEDELLIN|MANIZALES|CALI|BARRANQUILLA|SANTA MARTA|BUCARAMANGA|PEREIRA)\b"
    p["Geo_Inconsistente"] = (p["titulo_n"].str.contains(otras, regex=True) &
                              ~p["titulo_n"].str.contains("CARTAGENA"))

    p["start_date"] = pd.to_datetime(p["start_date"])
    p["end_date"] = pd.to_datetime(p["end_date"].replace("9999-12-31", pd.NA))
    p["Aviso_Abierto"] = p["end_date"].isna()
    p["Dias_Publicado"] = (p["end_date"] - p["start_date"]).dt.days
    p["Id_Mes"] = p["start_date"].dt.strftime("%Y%m").astype(int)

    p = p[p["currency"] == "COP"].copy()
    texto = texto.loc[p.index]
    p["Operacion"] = p["operation_type"].replace({"Arriendo temporal": "Arriendo"})
    p["Precio_Valido"] = [
        LIMITES_PRECIO[o][0] <= pr <= LIMITES_PRECIO[o][1] if pd.notna(pr) else False
        for o, pr in zip(p["Operacion"], p["price"])]

    area_txt = texto.str.extract(
        r"(\d{2,4}(?:[.,]\d{1,2})?)\s?(?:M2|MTS2|MT2|METROS CUADRADOS)")[0]
    area_txt = pd.to_numeric(area_txt.str.replace(",", "."), errors="coerce")
    p["Area_m2"] = p["surface_covered"].fillna(p["surface_total"]).fillna(area_txt)
    p.loc[~p["Area_m2"].between(15, 5000), "Area_m2"] = pd.NA
    p["Area_Fuente"] = pd.Series("Sin dato", index=p.index).mask(
        p["Area_m2"].notna(), "Texto").mask(
        p["surface_covered"].fillna(p["surface_total"]).between(15, 5000), "Campo")
    p["Precio_m2"] = (p["price"] / p["Area_m2"]).where(p["Precio_Valido"])

    bz = [_barrio(t, d) for t, d in zip(p["titulo_n"], p["desc_n"].str[:600])]
    p["Barrio"] = [x[0] for x in bz]
    p["Zona"] = [x[1] for x in bz]
    fuera = p["l3"].fillna("") != "Cartagena"
    p.loc[fuera, "Zona"] = "Otro municipio de Bolívar"
    p.loc[fuera, "Barrio"] = "No aplica"

    p["Area_Urbana_Rural"] = "Urbana"
    rural = (p["property_type"].isin(["Finca"]) |
             texto.str.contains(r"\b(?:CAMPESTRE|FINCA|PARCELA|HACIENDA|RURAL)\b", regex=True) |
             p["Zona"].eq("Insular y rural"))
    p.loc[rural, "Area_Urbana_Rural"] = "Rural"

    # Señales de demanda de acabados
    p["Es_Proyecto_Nuevo"] = texto.str.contains(
        r"PARA ESTRENAR|SOBRE PLANOS|EN PLANOS|PROYECTO NUEVO|ESTRENAR|PREVENTA|"
        r"LANZAMIENTO|EN CONSTRUCCION|OBRA GRIS|ENTREGA EN", regex=True)
    p["Menciona_Marmol_Granito"] = texto.str.contains(
        r"MARMOL|GRANITO|CUARZO|PORCELANATO|MESON|MESONES|ENCHAPE", regex=True)

    p["Municipio"] = p["l3"].fillna("Sin municipio")
    p["Id_Municipio"] = p["Municipio"].map(DIVIPOLA).fillna("13000")

    f = p[["id", "start_date", "end_date", "Id_Mes", "Id_Municipio", "Zona", "Barrio",
           "Area_Urbana_Rural", "property_type", "Operacion", "rooms", "bedrooms",
           "bathrooms", "Area_m2", "Area_Fuente", "price", "Precio_m2", "Precio_Valido",
           "Aviso_Abierto", "Dias_Publicado", "Es_Proyecto_Nuevo",
           "Menciona_Marmol_Granito", "Coordenada_Valida", "Geo_Inconsistente",
           "lat", "lon"]].rename(columns={
        "id": "Id_Aviso", "start_date": "Fecha_Publicacion", "end_date": "Fecha_Cierre",
        "property_type": "Tipo_Inmueble", "rooms": "Ambientes", "bedrooms": "Habitaciones",
        "bathrooms": "Banos", "price": "Precio", "lat": "Latitud", "lon": "Longitud"})
    f["Fecha_Publicacion"] = f["Fecha_Publicacion"].dt.date
    f["Fecha_Cierre"] = f["Fecha_Cierre"].dt.date
    f.insert(5, "Id_Zona_Barrio", f["Zona"] + " | " + f["Barrio"])
    return f.reset_index(drop=True), filas_origen


def precio_real(f, ipc, mes_cierre=202212):
    """Precio por m² llevado a pesos del mes de cierre con el IPC del DANE."""
    idx = ipc.set_index("Id_Mes")["IPC_Total_Indice"]
    factor = idx.loc[mes_cierre] / f["Id_Mes"].map(idx)
    f = f.copy()
    pos = f.columns.get_loc("Precio_m2") + 1
    f.insert(pos, "Precio_m2_2022", (f["Precio_m2"] * factor).round(0))
    return f
