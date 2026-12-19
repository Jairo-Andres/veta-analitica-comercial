"""Dataset 1: detalle de ventas 2022 de la sala (anonimizado)."""
import re

import pandas as pd

from .utilidades import norm

TIPO_DOC = {"C": "Factura", "N": "Nota crédito", "O": "Otro ajuste",
            "R": "Recibo / reposición", "H": "Ajuste contable"}
UEN_NO_OPERACIONAL = ("NOPE", "VAR")
PATRON_EMPRESA = (r"S\.?\s?A\.?\s?S|\bS\.?\s?A\b|LTDA|E\.?\s?U\b|CONSTRUC|INVERSION|"
                  r"SOCIEDAD|CORPORACION|FUNDACION|CONSORCIO|UNION TEMPORAL|INGENIER|"
                  r"ARQUITECT|CONJUNTO|EDIFICIO|PARROQUIA|HOTEL|COLEGIO|UNIVERSIDAD")
SIN_COMISION = "NO USAR - PIERDE COMISION"


def extraer(ruta):
    v = pd.read_csv(ruta, dtype={"NumeroDocumento": "string", "Producto": "string"},
                    parse_dates=["Fecha_Dcto"], encoding="utf-8-sig")
    return v


def limpiar(v):
    v = v.copy()
    # Quitar espacios de relleno y la fila de total general (si viene del Excel)
    for c in v.select_dtypes(include=["object", "string"]).columns:
        v[c] = v[c].astype("string").str.strip()
    v = v.dropna(subset=["Fecha_Dcto", "NumeroDocumento"]).copy()

    # Periodo 'MM_Mes_AAAA' -> llave de mes; debe coincidir con la fecha del documento
    periodo = pd.to_datetime(v["Periodo"].str[-4:] + "-" + v["Periodo"].str[:2] + "-01")
    if not (periodo.dt.month == v["Fecha_Dcto"].dt.month).all():
        raise ValueError("Hay documentos cuyo Periodo no coincide con la fecha")
    v["Id_Mes"] = periodo.dt.strftime("%Y%m").astype(int)
    v["Fecha_Dcto"] = v["Fecha_Dcto"].dt.date

    v["Tipo_Documento"] = v["NumeroDocumento"].str[0].map(TIPO_DOC).fillna("Otro")
    v["Und_Venta"] = v["Und_Venta"].replace({"0": "SIN UNIDAD", "M": "ML"})
    v["Codigo_UEN"] = v["Codigo_UEN"].replace({"0": "VAR"})
    return v


def marcar_anuladas(v):
    """Factura con error reversada por una nota crédito idéntica
    (mismo cliente, producto, cantidad absoluta y precio)."""
    v = v.copy()
    v["Linea_Anulada"] = False
    v["_abs_q"] = v["Cantidad"].abs().round(4)
    neg = v[(v["Tipo_Documento"] == "Nota crédito") & (v["Cantidad"] < 0)]
    pos = v[(v["Tipo_Documento"] == "Factura") & (v["Cantidad"] > 0)]
    usados = set()
    for idx, r in neg.iterrows():
        cand = pos[(pos["Nombre_Cliente"] == r["Nombre_Cliente"]) &
                   (pos["Producto"] == r["Producto"]) &
                   (pos["Vlr_Venta"] == r["Vlr_Venta"]) &
                   (pos["_abs_q"] == r["_abs_q"]) &
                   (pos["Fecha_Dcto"] <= r["Fecha_Dcto"]) &
                   (~pos.index.isin(usados))]
        if len(cand):
            elegido = cand.sort_values("Fecha_Dcto").index[-1]
            usados.add(elegido)
            v.loc[[idx, elegido], "Linea_Anulada"] = True
    return v.drop(columns="_abs_q")


def enriquecer(v):
    v = v.copy()
    v["Es_Devolucion"] = (v["Total_Prod"] < 0) & ~v["Linea_Anulada"]
    v["Es_No_Operacional"] = v["Codigo_UEN"].isin(UEN_NO_OPERACIONAL)
    v["Venta_Bruta"] = v["Total_Prod"].where((v["Total_Prod"] > 0) & ~v["Linea_Anulada"], 0)
    v["Venta_Neta"] = v["Total_Prod"].where(~v["Linea_Anulada"], 0)
    v["M2_Vendidos"] = v["Cantidad"].where((v["Und_Venta"] == "M2") & ~v["Linea_Anulada"], 0)
    es_emp = v["Nombre_Cliente"].str.upper().str.contains(PATRON_EMPRESA, regex=True)
    v["Segmento_Cliente"] = es_emp.map({True: "Empresa / Persona jurídica",
                                         False: "Persona natural"})
    # Llaves sustitutas ordenadas por venta neta (Seller_01 = asesor con más venta)
    vend = (v.groupby("Nombre_Vendedor")["Venta_Neta"].sum()
            .sort_values(ascending=False).index)
    map_v = {n: f"Seller_{i:02d}" for i, n in enumerate(vend, 1)}
    map_v[SIN_COMISION] = "Seller_SIN_COMISION"
    cli = (v.groupby("Nombre_Cliente")["Venta_Neta"].sum()
           .sort_values(ascending=False).index)
    map_c = {n: f"Client_{i:03d}" for i, n in enumerate(cli, 1)}
    v["Id_Vendedor"] = v["Nombre_Vendedor"].map(map_v)
    v["Id_Cliente"] = v["Nombre_Cliente"].map(map_c)
    v["Id_Municipio"] = "13001"
    return v


def transformar(v):
    return enriquecer(marcar_anuladas(limpiar(v)))


def dimensiones(v):
    dim_vendedor = (v.groupby("Id_Vendedor")
                    .agg(Lineas=("Producto", "size"), Primer_Mes=("Id_Mes", "min"),
                         Ultimo_Mes=("Id_Mes", "max")).reset_index())
    dim_vendedor["Activo_Comisiona"] = dim_vendedor["Id_Vendedor"] != "Seller_SIN_COMISION"

    dim_cliente = (v.groupby(["Id_Cliente", "Segmento_Cliente"])
                   .agg(Primera_Compra=("Fecha_Dcto", "min"),
                        Ultima_Compra=("Fecha_Dcto", "max"),
                        Documentos=("NumeroDocumento", "nunique")).reset_index())

    dim_uen = (v[["Codigo_UEN", "Nombre_UEN"]].drop_duplicates("Codigo_UEN")
               .sort_values("Codigo_UEN").reset_index(drop=True))
    dim_uen["Tipo_UEN"] = dim_uen["Codigo_UEN"].map(
        lambda c: "No operacional" if c in UEN_NO_OPERACIONAL else "Operacional")

    prod = v[["Producto", "Nombre_Producto_Mvto", "Und_Venta"]].copy()
    prod["Nombre_Producto_Mvto"] = prod["Nombre_Producto_Mvto"].map(norm)
    dim_producto = (prod.groupby("Producto")
                    .agg(Nombre_Producto=("Nombre_Producto_Mvto", "first"),
                         Und_Venta=("Und_Venta", "first")).reset_index())
    partes = dim_producto["Nombre_Producto"].str.split("-", n=1, expand=True)
    dim_producto["Material_Linea"] = partes[0].str.strip()
    dim_producto["Formato"] = (partes[1].str.split("-").str[0].str.strip()
                               if 1 in partes else "")
    dim_producto["Es_Servicio"] = dim_producto["Nombre_Producto"].str.contains(
        r"SERVICIO|CORTE|INSTALACION|TRANSPORTE", regex=True)
    return {"dim_vendedor": dim_vendedor, "dim_cliente": dim_cliente,
            "dim_uen": dim_uen, "dim_producto": dim_producto}


def tabla_hechos(v):
    f = v[["NumeroDocumento", "Tipo_Documento", "Fecha_Dcto", "Id_Mes", "Id_Vendedor",
           "Id_Cliente", "Codigo_UEN", "Producto", "Id_Municipio", "Und_Venta", "Cantidad",
           "Vlr_Venta", "Total_Prod", "Venta_Bruta", "Venta_Neta", "M2_Vendidos",
           "Linea_Anulada", "Es_Devolucion", "Es_No_Operacional"]].copy()
    f.insert(0, "Id_Linea", range(1, len(f) + 1))
    return f
