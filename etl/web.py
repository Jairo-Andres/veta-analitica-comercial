"""Agregados en JSON para el visor web (Blazor). Replica las medidas DAX principales,
así el tablero web y el de Power BI muestran las mismas cifras."""
import json

import pandas as pd

from . import config

MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


def _r(x, n=2):
    return None if pd.isna(x) else round(float(x), n)


def exportar(t, carpeta):
    carpeta.mkdir(parents=True, exist_ok=True)
    fv, fi, ipc = t["fact_ventas"], t["fact_oferta_inmuebles"], t["fact_ipc"]
    uen, vend, cli = t["dim_uen"], t["dim_vendedor"], t["dim_cliente"]
    prod = t["dim_producto"]
    ok = fv[~fv["Linea_Anulada"]]
    fact = fv[fv["Tipo_Documento"] == "Factura"]
    venta_neta = fv["Venta_Neta"].sum()

    # --- KPI generales
    n_fact = fact.loc[~fact["Linea_Anulada"], "NumeroDocumento"].nunique()
    m2 = fv["M2_Vendidos"].sum()
    top3 = fv.groupby("Id_Vendedor")["Venta_Neta"].sum().nlargest(3).sum() / venta_neta
    clientes_mes = ok.groupby("Id_Cliente")["Id_Mes"].nunique()
    kpis = {
        "venta_neta": _r(venta_neta, 0), "venta_bruta": _r(fv["Venta_Bruta"].sum(), 0),
        "facturas": int(n_fact),
        "ticket_promedio": _r(fact["Venta_Neta"].sum() / n_fact, 0),
        "m2_vendidos": _r(m2, 0),
        "precio_m2": _r(fv.loc[fv["Und_Venta"] == "M2", "Venta_Neta"].sum() / m2, 0),
        "clientes": int(ok["Id_Cliente"].nunique()),
        "pct_clientes_recurrentes": _r((clientes_mes >= 2).mean(), 4),
        "concentracion_top3": _r(top3, 4),
        "tasa_anulacion_lineas": _r(fact["Linea_Anulada"].mean(), 4),
        "tasa_anulacion_valor": _r(fact.loc[fact["Linea_Anulada"], "Total_Prod"].sum() /
                                   fact.loc[fact["Total_Prod"] > 0, "Total_Prod"].sum(), 4),
        "tasa_devolucion": _r(-fv.loc[fv["Es_Devolucion"], "Venta_Neta"].sum() /
                              fv["Venta_Bruta"].sum(), 4),
        "pct_no_operacional": _r(fv.loc[fv["Es_No_Operacional"], "Venta_Neta"].sum() /
                                 venta_neta, 4),
        "avisos_cartagena": int((fi["Id_Municipio"].astype(str) == "13001").sum()),
        "valor_anulado": _r(fact.loc[fact["Linea_Anulada"] & (fact["Total_Prod"] > 0),
                                     "Total_Prod"].sum(), 0),
        "venta_promedio_mes": _r(fv.groupby("Id_Mes")["Venta_Neta"].sum().mean(), 0),
    }

    # --- OV1 y OV6: serie mensual con venta real (pesos de dic-2022)
    idx = ipc.set_index("Id_Mes")["IPC_Total_Indice"]
    primera = cli.set_index("Id_Cliente")["Primera_Compra"].astype(str).str[:7]
    mes = (fv.groupby("Id_Mes").agg(venta_neta=("Venta_Neta", "sum"),
                                    m2=("M2_Vendidos", "sum")).reset_index())
    act = ok.groupby("Id_Mes")["Id_Cliente"].nunique()
    nuevos = ok.assign(pm=ok["Id_Cliente"].map(primera),
                       m=ok["Id_Mes"].astype(str).str[:4] + "-" + ok["Id_Mes"].astype(str).str[4:])
    nuevos = nuevos[nuevos["pm"] == nuevos["m"]].groupby("Id_Mes")["Id_Cliente"].nunique()
    mes["clientes"] = mes["Id_Mes"].map(act).fillna(0).astype(int)
    mes["clientes_nuevos"] = mes["Id_Mes"].map(nuevos).fillna(0).astype(int)
    mes["var_pct"] = mes["venta_neta"].pct_change()
    mes["venta_real"] = mes["venta_neta"] * idx.loc[202212] / mes["Id_Mes"].map(idx)
    mes["ipc_var_anual"] = mes["Id_Mes"].map(ipc.set_index("Id_Mes")["IPC_Var_Anual_pct"])
    mes["mes"] = [MESES[int(str(m)[4:]) - 1] for m in mes["Id_Mes"]]
    serie = [{"id_mes": int(r.Id_Mes), "mes": r.mes, "venta_neta": _r(r.venta_neta, 0),
              "venta_real": _r(r.venta_real, 0), "var_pct": _r(r.var_pct, 4),
              "m2": _r(r.m2, 1), "clientes": int(r.clientes),
              "clientes_nuevos": int(r.clientes_nuevos), "ipc_var_anual": _r(r.ipc_var_anual)}
             for r in mes.itertuples()]

    # --- OV2: portafolio
    por_uen = (fv.groupby("Codigo_UEN")["Venta_Neta"].sum().reset_index()
               .merge(uen, on="Codigo_UEN"))
    por_uen["participacion"] = por_uen["Venta_Neta"] / venta_neta
    por_uen = por_uen.sort_values("Venta_Neta", ascending=False)
    uen_json = [{"codigo": r.Codigo_UEN, "nombre": r.Nombre_UEN.title(), "tipo": r.Tipo_UEN,
                 "venta_neta": _r(r.Venta_Neta, 0), "participacion": _r(r.participacion, 4)}
                for r in por_uen.itertuples()]
    mat = (fv.merge(prod[["Producto", "Material_Linea"]], on="Producto")
           .groupby("Material_Linea").agg(venta=("Venta_Neta", "sum"), m2=("M2_Vendidos", "sum"))
           .nlargest(10, "venta").reset_index())
    materiales = [{"material": r.Material_Linea.title(), "venta_neta": _r(r.venta, 0),
                   "m2": _r(r.m2, 1)} for r in mat.itertuples()]

    # --- OV3: asesores
    ase = (fv.groupby("Id_Vendedor").agg(venta=("Venta_Neta", "sum"),
                                         facturas=("NumeroDocumento", "nunique"))
           .reset_index().sort_values("venta", ascending=False))
    ase["participacion"] = ase["venta"] / venta_neta
    asesores = [{"asesor": r.Id_Vendedor.replace("Seller_", "Asesor "),
                 "venta_neta": _r(r.venta, 0), "documentos": int(r.facturas),
                 "participacion": _r(r.participacion, 4)} for r in ase.itertuples()]

    # --- OV4: clientes (segmentos y Pareto)
    seg = (fv.merge(cli[["Id_Cliente", "Segmento_Cliente"]], on="Id_Cliente")
           .groupby("Segmento_Cliente").agg(venta=("Venta_Neta", "sum"),
                                            clientes=("Id_Cliente", "nunique")).reset_index())
    segmentos = [{"segmento": r.Segmento_Cliente, "venta_neta": _r(r.venta, 0),
                  "clientes": int(r.clientes), "participacion": _r(r.venta / venta_neta, 4)}
                 for r in seg.itertuples()]
    vc = fv.groupby("Id_Cliente")["Venta_Neta"].sum().sort_values(ascending=False)
    acum = (vc.cumsum() / vc.sum()).clip(upper=1)
    pareto = {"clientes_total": int(len(vc)), "clientes80": int((acum < 0.8).sum() + 1),
              "curva": [_r(x, 4) for x in acum.iloc[::max(1, len(acum) // 100)]]}

    # --- OV5: mercado (Cartagena)
    ctg = fi[fi["Id_Municipio"].astype(str) == "13001"]
    am = ctg.groupby("Id_Mes").agg(avisos=("Id_Aviso", "size"),
                                   nuevos=("Es_Proyecto_Nuevo", "mean")).reset_index()
    venta_ctg = ctg[ctg["Operacion"] == "Venta"]
    pm = venta_ctg.groupby("Id_Mes")["Precio_m2_2022"].median()
    mercado_mes = [{"id_mes": int(r.Id_Mes), "avisos": int(r.avisos),
                    "pct_proyecto_nuevo": _r(r.nuevos, 4),
                    "precio_m2_real": _r(pm.get(r.Id_Mes), 0)} for r in am.itertuples()]
    # Estacionalidad (índice base 100 por mes del año)
    am["m"] = am["Id_Mes"] % 100
    ia = am.groupby("m")["avisos"].mean()
    iv = mes.assign(m=mes["Id_Mes"] % 100).set_index("m")["venta_neta"]
    estacionalidad = [{"mes": MESES[m - 1], "indice_avisos": _r(ia.get(m) / ia.mean() * 100, 1),
                       "indice_ventas": _r(iv.get(m) / iv.mean() * 100, 1)} for m in range(1, 13)]
    precio_piedra = kpis["precio_m2"]
    zonas = (venta_ctg[venta_ctg["Zona"] != "Sin identificar"].groupby("Zona")
             .agg(avisos=("Id_Aviso", "size"), precio=("Precio_m2_2022", "median"),
                  marmol=("Menciona_Marmol_Granito", "mean")).reset_index()
             .sort_values("precio", ascending=False))
    zona_json = [{"zona": r.Zona, "avisos": int(r.avisos), "precio_m2_real": _r(r.precio, 0),
                  "pct_menciona_piedra": _r(r.marmol, 4),
                  "peso_piedra": _r(precio_piedra / r.precio, 4) if r.precio else None}
                 for r in zonas.itertuples()]
    tipos = (ctg.groupby(["Tipo_Inmueble", "Operacion"]).size().rename("avisos")
             .reset_index().sort_values("avisos", ascending=False))
    tipos_json = tipos.to_dict(orient="records")

    # Mapa de puntos: avisos de Cartagena agrupados en celdas de ~165 m (0,0015°), sin servicio
    # de mapas externo. Cada celda: [lat, lon, avisos, zona dominante, % proyectos nuevos, precio m² real].
    caja = {"lat": [10.35, 10.495], "lon": [-75.565, -75.45]}
    paso = 0.0015
    geo = ctg[ctg["Latitud"].between(*caja["lat"]) & ctg["Longitud"].between(*caja["lon"])].copy()
    geo["ci"] = (geo["Latitud"] / paso).round().astype(int)
    geo["cj"] = (geo["Longitud"] / paso).round().astype(int)
    cat_zona = sorted(z for z in geo["Zona"].unique() if z != "Sin identificar") + ["Sin identificar"]
    celdas = []
    for (ci, cj), c in geo.groupby(["ci", "cj"]):
        zv = c.loc[c["Zona"] != "Sin identificar", "Zona"]
        zona = (zv if len(zv) else c["Zona"]).mode().iloc[0]
        pv = c.loc[c["Operacion"] == "Venta", "Precio_m2_2022"].median()
        celdas.append([round(ci * paso, 4), round(cj * paso, 4), int(len(c)), cat_zona.index(zona),
                       _r(c["Es_Proyecto_Nuevo"].mean(), 2), _r(pv, -3)])
    mapa = {"caja": caja, "paso": paso, "zonas": cat_zona, "avisos": int(len(geo)),
            "sin_coordenada": int(ctg["Latitud"].isna().sum()), "celdas": celdas}

    # --- OV7: calidad del registro
    anul = (fact[fact["Linea_Anulada"]].groupby(["NumeroDocumento", "Fecha_Dcto"])
            .agg(valor=("Total_Prod", "sum"), lineas=("Id_Linea", "size"))
            .reset_index().nlargest(5, "valor"))
    anuladas = [{"documento": r.NumeroDocumento, "fecha": str(r.Fecha_Dcto)[:10],
                 "valor": _r(r.valor, 0), "lineas": int(r.lineas)} for r in anul.itertuples()]
    tipos_doc = fv.groupby("Tipo_Documento").size().rename("lineas").reset_index()

    # --- Cubo para los filtros del visor (Mes, Trimestre, UEN, Asesor).
    # Grano documento × UEN × asesor × cliente; compacto en listas con índices a catálogos.
    # Cada fila: [mes 0-11, uen, asesor, cliente, documento, venta_neta, m2,
    #             venta de líneas tipo factura, factura válida 0/1, cliente activo 0/1]
    fv2 = fv.assign(vf=fv["Venta_Neta"].where(fv["Tipo_Documento"] == "Factura", 0.0),
                    fok=(fv["Tipo_Documento"] == "Factura") & ~fv["Linea_Anulada"],
                    cok=~fv["Linea_Anulada"])
    g = (fv2.groupby(["Id_Mes", "Codigo_UEN", "Id_Vendedor", "Id_Cliente", "NumeroDocumento"])
         .agg(v=("Venta_Neta", "sum"), m2=("M2_Vendidos", "sum"), vf=("vf", "sum"),
              f=("fok", "max"), c=("cok", "max")).reset_index())
    cat_uen = [u["codigo"] for u in uen_json]
    cat_ase = [a["asesor"] for a in asesores]
    cat_cli = sorted(g["Id_Cliente"].unique())
    cat_doc = {d: i for i, d in enumerate(sorted(g["NumeroDocumento"].unique()))}
    seg_cli = cli.set_index("Id_Cliente")["Segmento_Cliente"].str.startswith("Empresa")
    cubo = {
        "uen": cat_uen, "asesores": cat_ase,
        "empresa": [int(bool(seg_cli.get(c, False))) for c in cat_cli],
        "filas": [[int(r.Id_Mes) % 100 - 1, cat_uen.index(r.Codigo_UEN),
                   cat_ase.index(r.Id_Vendedor.replace("Seller_", "Asesor ")),
                   cat_cli.index(r.Id_Cliente), cat_doc[r.NumeroDocumento],
                   _r(r.v, 0), _r(r.m2, 2), _r(r.vf, 0), int(r.f), int(r.c)]
                  for r in g.itertuples()],
    }

    datos = {"kpis": kpis, "cubo": cubo, "ventas_mes": serie, "uen": uen_json, "materiales": materiales,
             "asesores": asesores, "segmentos": segmentos, "pareto": pareto,
             "mercado_mes": mercado_mes, "estacionalidad": estacionalidad, "zonas": zona_json,
             "tipos_inmueble": tipos_json, "mapa": mapa, "anuladas_top": anuladas,
             "tipos_documento": tipos_doc.to_dict(orient="records")}
    calidad = config.MODELO / "_calidad.json"
    if calidad.exists():
        datos["calidad"] = json.loads(calidad.read_text(encoding="utf-8"))
    (carpeta / "tablero.json").write_text(
        json.dumps(datos, ensure_ascii=False, separators=(",", ":"), default=str),
        encoding="utf-8")
    return {"archivo": str(carpeta / "tablero.json"), "secciones": len(datos)}
