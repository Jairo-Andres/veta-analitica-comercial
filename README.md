# Veta · Analítica de ventas y demanda de acabados en piedra

[![CI](https://github.com/Jairo-Andres/veta-analitica-comercial/actions/workflows/ci.yml/badge.svg)](https://github.com/Jairo-Andres/veta-analitica-comercial/actions/workflows/ci.yml)
[![Radar en vivo](https://github.com/Jairo-Andres/veta-analitica-comercial/actions/workflows/radar.yml/badge.svg)](https://github.com/Jairo-Andres/veta-analitica-comercial/actions/workflows/radar.yml)
[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-1A7F37)](LICENSE)

Proyecto de analítica de punta a punta sobre un caso real: la sala de ventas de una empresa de piedra natural y sintética en Cartagena (Colombia). Cruza las ventas de 2022 con la oferta de vivienda de la ciudad y la inflación para responder qué vende, quién lo vende, a quién, cuándo y con qué calidad de registro.

**Veta** es el nombre del proyecto: la veta es la línea natural del mármol. La empresa real no se nombra. Los datos de ventas son reales, pero están anonimizados ([cómo](#anonimización-con-lógica)).

**[Ver la demo en vivo](https://veta-analitica.vercel.app)** · **[Ver el tablero de Power BI](https://veta-analitica.vercel.app/powerbi)** · [English](#english)

![Recorrido de 30 segundos por la demo: portada con la historia del proyecto, hallazgos, asesores con filtro, mapa de avisos de Cartagena, página del Power BI, tema oscuro y radar de demanda](docs/img/demo.gif)

| | |
|---|---|
| **Demo web** | Visor en Blazor WebAssembly: 11 páginas, gráficos SVG propios, modo oscuro y celular · `web/` |
| **Tablero** | Power BI de 9 páginas sobre el mismo modelo estrella, en formato `.pbip` · `powerbi/` |
| **Pipeline** | Python + pandas orquestado con Apache Airflow 3 · `etl/`, `airflow/` |
| **Radar en vivo** | 6 fuentes públicas (DANE, datos.gov.co, festivos) en DuckDB, DAGs por fuente conectados con *Assets* · `etl/fuentes/`, `etl/radar.py` |
| **Calidad** | 19 chequeos del modelo + 5 del radar, 13 pruebas con pytest, CI en GitHub Actions |

### El tablero en Power BI

Nueve páginas, una por objetivo de negocio, con segmentadores sincronizados, meta mensual ajustable y navegación por botones. Las 9 páginas también se ven en la web, en [/powerbi](https://veta-analitica.vercel.app/powerbi).

![Recorrido de 30 segundos por el Power BI: portada, cuadro de control, filtro cruzado al hacer clic en una barra y páginas de mercado, precios y calidad](docs/img/powerbi_recorrido.gif)

<details><summary>Ver tres páginas del tablero</summary>

![Resumen del negocio](docs/img/powerbi_resumen.jpg)

| Mercado inmobiliario | Precios reales |
|---|---|
| ![Mercado](docs/img/powerbi_mercado.jpg) | ![Precios reales](docs/img/powerbi_precios.jpg) |

</details>

![Portada del visor web: qué se hizo, por qué y el año 2022 en cifras](docs/img/web_home.png)

## Tecnologías

| Parte | Con qué |
|---|---|
| Pipeline | Python 3.11+ · pandas · PyArrow · Apache Airflow 3 (DAGs y *Assets*) |
| Almacenamiento | DuckDB con *upsert* · modelo estrella en CSV |
| Tablero | Power BI (`.pbip`) · DAX |
| Visor web | Blazor WebAssembly en .NET 10 · C# · SVG propio, sin librerías de gráficos |
| Calidad | pytest · 24 chequeos de datos en cada ejecución |
| Infraestructura | Docker · GitHub Actions · Vercel |

## El problema

El director comercial tenía un Excel con 11.192 líneas de facturación y ninguna forma de ver tendencias, concentración de clientes o errores de registro. Se definieron seis objetivos de negocio (OB1 a OB6) y, para cada uno, un indicador, una línea base 2022 y una página del tablero:

| Objetivo | Pregunta | Página |
|---|---|---|
| OB1 Venta real | ¿Crece la venta por encima de la inflación y de la meta? | Resumen, Precios reales |
| OB2 Clientes | ¿Cuántos clientes vuelven a comprar? | Clientes |
| OB3 Fuerza de ventas | ¿Qué tanto depende la sala de pocos asesores? | Asesores |
| OB4 Portafolio | ¿Qué materiales y obras sostienen la venta, a qué precio por m²? | Portafolio |
| OB5 Mercado | ¿La oferta de vivienda anticipa la demanda de acabados? | Mercado |
| OB6 Calidad del dato | ¿Cuántos errores de facturación hay y cuánto pesan? | Calidad del dato |

## Hallazgos

- **H1.** El año se mueve a saltos: marzo crece 40,5 % y diciembre 35,5 % frente al mes anterior.
- **H2.** Cinco de los diez primeros renglones de venta son proyectos de obra, no productos de catálogo.
- **H3.** Tres asesores concentran el 93,4 % de la venta.
- **H4.** 32 de 811 clientes explican el 80 % de la venta; las empresas aportan el 79,7 %.
- **H5.** Los avisos de vivienda suben en enero y febrero; la venta de la sala repunta en marzo.
- **H6.** Con 13,1 % de inflación, el crecimiento real del segundo semestre es 20,9 % y no 27,4 %.
- **H7.** Una sola factura mal digitada explica el 97,2 % del valor anulado del año.

Los porcentajes son los reales: la anonimización no los altera.

## Qué hacer con esto

Cada hallazgo termina en una decisión y en un indicador que el tablero ya mide, para saber si funcionó.

| Hallazgo | Recomendación | Impacto esperado | Indicador para seguirlo |
|---|---|---|---|
| H3, H4 | Asignar cada uno de los 32 clientes que hacen el 80 % de la venta a dos asesores, uno titular y uno de respaldo. | Si un asesor se va, la venta no se va con él. La sala deja de depender de tres personas (93,4 %). | Participación de los 3 primeros asesores, con meta por debajo de 80 % |
| H5, radar | Preparar inventario y campaña comercial en febrero, cuando suben los avisos de vivienda y antes del repunte de marzo. Para 2027, buscar obra de remodelación y no residencial, porque las licencias de vivienda de estratos 4-6 cayeron 91 % en 2026. | Llegar al pico de demanda con material y cotizaciones listas, y no quedarse esperando obra nueva que el radar muestra en caída. | Variación mensual de la venta en marzo y el índice del radar |
| H7 | Exigir una segunda revisión a toda factura cuyo precio unitario salga del rango normal de su producto, antes de emitirla. | Una sola factura mal digitada explicó el 97,2 % del valor anulado del año: ese tipo de error se detiene antes de distorsionar las cifras. | Tasa de anulación y valor anulado por mes |

El radar es una señal, no un pronóstico validado: ver [limitaciones](#limitaciones-y-validación).

## Radar de demanda (datos públicos, en vivo)

El tablero de 2022 explica el pasado. El radar mira hacia adelante: una sala de piedra vende cuando las obras llegan a acabados, y eso se anuncia meses antes en datos públicos. Airflow los descarga solo cuando hay un mes nuevo y recalcula un **índice adelantado de demanda** para Cartagena (promedio 2019-hoy = 100).

| Fuente | Qué aporta | DAG | Peso en el índice |
|---|---|---|---|
| DANE ELIC, licencias de construcción | m² de vivienda estrato 4-6 y de comercio, hoteles y oficinas | `fuentes_dane` | 35 % y 15 % |
| DANE ECG, despachos de cemento gris | obras en ejecución en Bolívar | `fuentes_dane` | 30 % |
| TRM (datos.gov.co) | costo de la piedra importada | `fuente_trm` | 10 %, resta |
| DANE ICOCED deflactado con el IPC | costo real de construir en Cartagena | `fuentes_dane` | 10 %, resta |
| Festivos de Colombia (`holidays`) | días hábiles, quincenas, temporadas | `calendario_colombia` | contexto |

Cada componente se suaviza con un promedio de 3 meses y se lleva a puntaje z; si un componente falta en un mes, su peso se reparte entre los demás.

**Hallazgos del radar** (datos a octubre de 2026):
- **R1.** Los m² licenciados se parecen más a los despachos de cemento de 16 meses después que a los del mismo mes (correlación 0,34, moderada): la licencia anticipa la obra con más de un año.
- **R2.** El índice está en 102,5, sostenido por el cemento y un dólar más barato, pero entre enero y octubre de 2026 se licenciaron 77 % menos m² de vivienda que en el mismo periodo de 2025 (−91 % en estratos 4-6). Es la señal de menos obras para acabados hacia 2027-2028.

En la página **Radar de demanda** del visor, el panel de escenarios deja mover cada componente (por ejemplo, el dólar +10 %) y ver cómo cambia el índice.

![Radar de demanda](docs/img/web_radar.png)

<details><summary>Más capturas (modo oscuro, mercado, asesores, clientes, calidad, pipeline, Power BI)</summary>

![Radar en modo oscuro](docs/img/web_radar_oscuro.png)
![Mercado: mapa de avisos de vivienda sobre OpenStreetMap](docs/img/web_mercado.png)
![Fuerza de ventas](docs/img/web_asesores.png)
![Clientes](docs/img/web_clientes.png)
![Calidad del dato](docs/img/web_calidad.png)
![Salud del pipeline](docs/img/web_pipeline.png)
![Página del tablero en Power BI dentro del visor](docs/img/web_powerbi.png)

</details>

```mermaid
flowchart LR
    subgraph fuentes_dane [DAG fuentes_dane · diario]
        H[hay_periodo_nuevo<br/>HEAD al DANE] -->|sí| C[cargar<br/>upsert DuckDB]
    end
    T[DAG fuente_trm<br/>lunes a viernes] --> AT((Asset trm))
    C --> AL((Assets licencias,<br/>cemento, icoced, ipc))
    AT & AL --> R[DAG radar_demanda<br/>construir → validar → publicar]
    R --> RJ[(radar.json)] --> BZ2[Blazor: Radar y Salud del pipeline]
```

### Airflow funcionando

Los cinco DAGs corriendo en Airflow 3.4. `radar_demanda` no tiene horario: lo disparan los *Assets* que emiten las cargas. En la tercera captura se ve una ejecución en rojo: la validación detuvo la publicación del radar hasta que se corrigió la causa, que es justo para lo que está.

| DAGs | Cargas del DANE | Radar disparado por datos |
|---|---|---|
| ![DAGs](docs/img/airflow_dags.png) | ![fuentes_dane](docs/img/airflow_fuentes_dane.png) | ![radar_demanda](docs/img/airflow_radar_demanda.png) |

Fuera de Airflow, el flujo [`Radar en vivo`](.github/workflows/radar.yml) de GitHub Actions corre cada lunes `python -m etl.actualizar_radar`, que hace la misma secuencia. Si el DANE publicó algo nuevo, guarda el `radar.json` en el repositorio y el demo se actualiza solo.

### Limitaciones y validación

- **Los pesos del índice son un supuesto de negocio**, no un modelo entrenado: 35 % vivienda estrato 4-6, 30 % cemento, 15 % no residencial y 10 % para la TRM y el costo de construcción, que restan. El visor deja moverlos en escenarios.
- **No se pudo validar contra ventas.** Solo hay 12 meses de ventas (2022). La mayor correlación entre el índice y la venta real fue 0,50 con 6 meses de rezago, que con 12 datos no es significativa. Lo honesto es presentarlo como señal de contexto, no como pronóstico.
- **Las ventas son de 2022 y el mercado de Properati de 2020-2021**, así que se comparan por mes del año y no por fecha.
- **Los montos están anonimizados.** Sirven para proporciones y tendencias, no para cifras absolutas de la empresa.

## Arquitectura

```mermaid
flowchart LR
    A[Ventas 2022<br/>Excel interno] -->|anonimizar_fuente.py<br/>privado| B[ventas_2022_anonimizado.csv]
    P[Properati Colombia<br/>1 M avisos] -->|preparar_properati.py| Q[properati_bolivar.csv.gz]
    I[IPC DANE] --> J[ipc_dane_mensual.csv]
    subgraph Airflow [DAG veta_pipeline]
        E[extraer] --> TV[transformar_ventas]
        E --> TI[transformar_inmuebles]
        TV --> M[construir_modelo]
        TI --> M
        M --> V[validar<br/>19 chequeos]
        V --> W[exportar_web]
    end
    B & Q & J --> E
    M --> CSV[(data/modelo<br/>3 hechos + 7 dimensiones)]
    CSV --> PBI[Power BI .pbip]
    W --> JSON[(tablero.json)] --> BZ[Visor Blazor WASM]
```

**Modelo de datos.** Constelación de hechos con tres tablas de hechos (`fact_ventas`, `fact_oferta_inmuebles`, `fact_ipc`) y siete dimensiones. Las fuentes se unen por dos llaves conformadas: `Id_Mes` (AAAAMM) e `Id_Municipio` (código DIVIPOLA). El calendario es mensual porque ventas (2022) y avisos (2020-2021) no comparten meses: se comparan por mes del año, no por fecha.

**Reglas de negocio que implementa el ETL**
- Una factura reversada por una nota crédito idéntica (mismo cliente, producto, cantidad y precio) se marca como anulada y sale de la venta neta.
- Segmento empresa / persona a partir de la razón social.
- Precio por m² de los avisos llevado a pesos de diciembre de 2022 con el IPC.
- Barrio y zona de Cartagena extraídos del texto libre de cada aviso (82 % identificados).
- Señales de demanda de acabados: proyecto nuevo, menciona mármol o granito.

## Anonimización con lógica

El objetivo era publicar el proyecto sin exponer a la empresa, a sus clientes ni a sus empleados, y sin romper el análisis.

| Dato | Tratamiento | Qué se conserva |
|---|---|---|
| Nombre de la empresa | No se nombra; el proyecto se llama Veta | Sector, ciudad y unidades de negocio |
| Asesores | `ASESOR 01`…, luego `Seller_01` ordenado por venta | Ranking y concentración |
| Clientes | `EMPRESA 0001 S.A.S.` o `CLIENTE 0001` | Segmento, recurrencia, Pareto |
| Montos en pesos | Multiplicados por un factor único y secreto | Proporciones, variaciones, rankings, precios relativos |
| Facturas | Renumeradas conservando la letra de tipo (C, N, O, R, H) | Pareo factura / nota crédito |
| Productos | Códigos nuevos; sin marcas, direcciones, contratos ni nombres de personas | Material, formato, espesor, acabado, tipo de obra |
| Avisos de Properati (públicos) | Teléfonos, correos y enlaces enmascarados | Todo lo demás |
| Fechas, cantidades, m², IPC | Sin cambios | — |

El factor monetario, la semilla aleatoria y el archivo original **no están en este repositorio**. El pipeline público arranca desde los datos ya anonimizados, y el chequeo `Sin teléfonos ni correos en el modelo` corre en cada ejecución.

## Cómo correrlo

**Pipeline en local (Python 3.11+)**
```bash
pip install -r requirements-dev.txt
python -m etl.pipeline        # los 6 pasos
pytest -q
```

**Radar sin Airflow** (descarga los anexos del DANE la primera vez, unos 40 MB)
```bash
python -c "from etl import ingesta; [ingesta.cargar_anexo_dane(f) for f in ('licencias','cemento','icoced','ipc')]; ingesta.cargar_trm(); ingesta.cargar_calendario()"
python -c "from etl import radar; t, rez, res = radar.construir(); radar.validar(t); radar.exportar_web(t, rez, res)"
```

**Con Airflow (Docker)**
```bash
cd airflow
docker compose up --build     # http://localhost:8080
```
Activar `veta_pipeline` (tablero 2022), `calendario_colombia`, `fuente_trm` y `fuentes_dane`. `radar_demanda` no tiene horario: corre solo cuando alguna fuente carga un dato nuevo.

**Visor web (.NET 10)**
```bash
cd web
dotnet run                    # o: dotnet publish -c Release y servir wwwroot
```

**Power BI.** Ejecutar `powershell -ExecutionPolicy Bypass -File powerbi\configurar.ps1` (apunta el parámetro `CarpetaDatos` a `data/modelo` de tu clon), abrir `powerbi/Veta.pbip` con Power BI Desktop y pulsar *Actualizar*.

## Estructura

```
data/raw/        fuentes ya anonimizadas (ventas, Properati Bolívar, IPC)
data/modelo/     tablas del modelo que lee Power BI + bitácora y chequeos
etl/             paquete del pipeline: ventas, inmuebles, modelo, calidad, web
etl/fuentes/     lectores de DANE (ELIC, ECG, ICOCED, IPC), TRM y calendario
etl/almacen.py   DuckDB con upsert y bitácora de cargas; etl/radar.py índice adelantado
airflow/         5 DAGs, Assets, Dockerfile y docker-compose
web/             visor Blazor WebAssembly (gráficos SVG propios, sin librerías)
powerbi/         informe y modelo semántico en formato PBIP
tests/           pruebas de reglas de negocio y privacidad
docs/img/        capturas
```

## Créditos y licencia

Parte del proyecto final de Visualización de Datos (Pontificia Universidad Javeriana, 2026-2), hecho en equipo de tres personas: el tablero original en Power BI, sus objetivos y la validación con usuarios. La extensión para este repositorio es de Jairo Andrés Sierra: anonimización, pipeline en Python con Airflow, radar de demanda con datos públicos, visor en Blazor y rediseño del Power BI.

Fuentes públicas: DANE ([ELIC](https://www.dane.gov.co/index.php/estadisticas-por-tema/construccion/licencias-de-construccion), [cemento gris](https://www.dane.gov.co/index.php/estadisticas-por-tema/construccion/estadisticas-de-cemento-gris), [ICOCED](https://www.dane.gov.co/index.php/estadisticas-por-tema/precios-y-costos/indice-de-costos-de-la-construccion-de-edificaciones-icoced)), [TRM en datos.gov.co](https://www.datos.gov.co/d/32sa-8pi3), Properati Colombia (avisos 2020-2021, [dataset *Colombian properties* en Kaggle](https://www.kaggle.com/datasets/lauramartinezortiz/colombian-properties)) e [IPC del DANE](https://www.dane.gov.co/index.php/estadisticas-por-tema/precios-y-inflacion/indice-de-precios-al-consumidor-ipc).

Código bajo licencia [MIT](LICENSE); los datos tienen la nota de uso que está al final de ese archivo.

---

## English

**End-to-end analytics on a real case:** the showroom of a natural and engineered stone company in Cartagena, Colombia. It combines 2022 sales with the city's housing supply and inflation to answer what sells, who sells it, to whom, when, and how reliable the records are. The company is never named and the sales data is anonymized; percentages and trends are the real ones.

- **Dashboard:** 9 Power BI pages on a star schema, also [viewable on the web](https://veta-analitica.vercel.app/powerbi).
- **Web viewer:** Blazor WebAssembly with hand-made SVG charts, dark mode and mobile support.
- **Pipeline:** Python and pandas orchestrated with Apache Airflow 3, with 24 data-quality checks.
- **Demand radar:** six public sources stored in DuckDB feed a leading index of construction demand. It is a context signal, not a validated forecast: only 12 months of sales were available.
- **Findings:** three advisors account for 93.4% of sales, and 32 of 811 customers explain 80% of them.

Run the pipeline with `pip install -r requirements-dev.txt && python -m etl.pipeline`. The original Power BI dashboard was a university project by a team of three; the anonymization, pipeline, radar, web viewer and redesign are by Jairo Andrés Sierra.

---

Hecho por [Jairo Sierra](https://www.linkedin.com/in/jairo-andres31-analyst) · parte de su [portafolio](https://portafolio-jairo-sierra.vercel.app)
