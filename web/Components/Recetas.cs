using P = Veta.Web.Components.Receta.Paso;
using B = Veta.Web.Components.Receta.Barra;

namespace Veta.Web.Components;

/// <summary>Camino del dato de cada página, para el componente Receta. Los números salen del pipeline (etl/).</summary>
public static class Recetas
{
    private static readonly P ExcelVentas = new("excel", "Excel de ventas",
        "Exportación del sistema de facturación: <b>11.192 líneas de 2022</b>, una por producto facturado, con cliente, asesor, UEN (unidad de negocio) y cantidad.",
        ["Excel", "Datos anonimizados"]);

    private static readonly P Limpieza = new("escoba", "Limpieza",
        "Quita espacios de relleno, valida que el periodo de cada documento coincida con su fecha y <b>marca las facturas anuladas</b> por una nota crédito idéntica.",
        ["Python", "pandas", "Airflow (día 1 de cada mes)"]);

    public static readonly List<P> Ventas =
    [
        ExcelVentas, Limpieza,
        new("calculo", "Medidas",
            "<b>Venta neta</b> = facturas + notas crédito, sin las líneas anuladas. <b>Cumplimiento</b> = venta neta ÷ meta del periodo, con la meta mensual como parámetro ajustable.",
            ["DAX (Power BI)", "C# (este visor)"]),
        new("grafico", "Gráfico",
            "Columnas <b>verdes o rojas</b> según la meta, medidor de cumplimiento y filtros por trimestre, mes, UEN y asesor.",
            ["Blazor WebAssembly", "SVG propio"]),
    ];

    public static readonly List<P> Portafolio =
    [
        ExcelVentas,
        new("estrella", "Modelo estrella",
            "pandas separa las <b>dimensiones</b> de producto y UEN y deja una <b>tabla de hechos</b> con llaves. Los m² solo suman en líneas vendidas por m² y que no estén anuladas.",
            ["pandas", "CSV del modelo"]),
        new("calculo", "Participación",
            "<b>Participación de la UEN</b> = su venta ÷ la venta de todas las UEN (DAX con REMOVEFILTERS). <b>Precio por m²</b> = venta ÷ m² vendidos.",
            ["DAX (Power BI)", "C# (este visor)"]),
        new("grafico", "Ranking",
            "Barras por UEN y los <b>10 materiales</b> con más venta; responden a los filtros de la barra superior.",
            ["Blazor WebAssembly", "SVG propio"]),
    ];

    public static readonly List<P> Asesores =
    [
        ExcelVentas,
        new("candado", "Anonimización",
            "Los nombres de los asesores se reemplazan por <b>códigos ordenados por venta neta</b> (Asesor 01 = el que más vende). <b>Los nombres reales no se publican.</b>",
            ["Python", "pandas"]),
        new("calculo", "Concentración",
            "<b>Venta de los 3 asesores con más venta ÷ venta total.</b> La meta 2023 es que no pase del <b>85 %</b>.",
            ["DAX (Power BI)", "C# (este visor)"]),
        new("grafico", "Gráfico",
            "Barras por asesor y venta por asesor y mes, con los mismos filtros del tablero.",
            ["Blazor WebAssembly", "SVG propio"]),
    ];

    public static readonly List<P> Clientes =
    [
        ExcelVentas,
        new("lupa", "Segmento",
            "Una <b>expresión regular</b> busca en el nombre del cliente palabras como S.A.S., LTDA, CONSTRUC o EDIFICIO para separar <b>empresas</b> de <b>personas naturales</b>.",
            ["Python", "pandas", "Expresiones regulares"]),
        new("calculo", "Pareto y recurrencia",
            "Ordena los clientes por venta y acumula hasta el <b>80 %</b> (curva de Pareto). <b>Recurrente</b> = cliente con compra en <b>2 o más meses</b> distintos.",
            ["DAX (Power BI)", "C# (este visor)"]),
        new("grafico", "Gráfico",
            "Curva de Pareto, clientes activos por mes y peso de empresas frente a personas.",
            ["Blazor WebAssembly", "SVG propio"]),
    ];

    public static readonly List<P> Mercado =
    [
        new("nube", "Avisos Properati",
            "Datos públicos de Properati (portal de avisos inmobiliarios) publicados en Kaggle: avisos de Bolívar entre julio de 2020 y agosto de 2021.",
            ["Kaggle", "CSV"]),
        new("escoba", "Limpieza y zonas",
            "Deja solo avisos en pesos con coordenadas dentro de Bolívar. <b>Deduce zona y barrio</b> del título y la descripción, y marca <b>proyectos nuevos</b> (\"sobre planos\", \"preventa\", \"obra gris\").",
            ["Python", "pandas", "Expresiones regulares"]),
        new("calculo", "Estacionalidad",
            "<b>Índice base 100</b> por mes del año: promedio de cada mes ÷ promedio de todos los meses × 100, para avisos y para ventas. Así se comparan aunque sean de años distintos.",
            ["DAX (Power BI)", "C# (este visor)"]),
        new("mapa", "Mapa y gráficos",
            "En Power BI, mapa de <b>Azure Maps</b> con un punto por aviso. Aquí, un <b>mapa de puntos</b> sobre OpenStreetMap, barras por zona y la línea de estacionalidad.",
            ["Azure Maps (Power BI)", "Blazor + SVG"]),
    ];

    public static readonly List<P> Precios =
    [
        new("termometro", "IPC del DANE",
            "IPC (Índice de Precios al Consumidor) mensual del DANE, serie de empalme con base diciembre 2018 = 100. Se descarga del anexo en Excel que el DANE publica cada mes.",
            ["Python", "requests", "Excel del DANE"]),
        new("calculo", "Deflactar",
            "<b>Venta real</b> = venta de cada mes × IPC de diciembre 2022 ÷ IPC de ese mes. Así toda la venta queda en pesos de diciembre 2022.",
            ["DAX (Power BI)", "C# (este visor)"]),
        new("pesos", "Peso de la piedra",
            "Precio del m² de vivienda (Properati) llevado a pesos de 2022. <b>Peso de la piedra</b> = precio del m² de piedra ÷ precio del m² de vivienda.",
            ["pandas", "DAX"]),
        new("grafico", "Gráfico",
            "Venta nominal frente a real por mes, inflación anual y precio del m² por zona.",
            ["Blazor WebAssembly", "SVG propio"]),
    ];

    public static readonly List<P> Calidad =
    [
        ExcelVentas,
        new("lupa", "Emparejar anulaciones",
            "Cada nota crédito negativa busca una factura del mismo cliente, producto, cantidad y precio. Si la encuentra, <b>las dos se marcan como anuladas</b>.",
            ["Python", "pandas"]),
        new("escudo", "Chequeos",
            "<b>19 chequeos</b> del modelo (llaves, duplicados, totales que cuadran). Un chequeo con error <b>detiene el pipeline</b> antes de publicar.",
            ["Python", "Airflow"]),
        new("grafico", "Gráfico",
            "Tasa de anulación por mes, venta no operacional por UEN y las facturas anuladas de mayor valor.",
            ["Blazor WebAssembly", "SVG propio"]),
    ];

    public static readonly List<P> Radar =
    [
        new("nube", "Fuentes públicas",
            "Licencias de construcción (ELIC) y despachos de cemento (ECG) del DANE en anexos de Excel; ICOCED e IPC del DANE; TRM (dólar) por la API de datos.gov.co; festivos de Colombia.",
            ["Python", "requests", "API datos.gov.co"]),
        new("base", "Almacén",
            "DuckDB (base de datos analítica en un archivo) guarda una tabla por fuente. Cada carga <b>reemplaza solo los meses que trae</b>, así repetirla no duplica nada.",
            ["DuckDB", "SQL"]),
        new("flujo", "Orquestación",
            "Un DAG (flujo de tareas) por fuente revisa si hay un mes nuevo. Al cargar emite un <b>Asset</b> (aviso de \"este dato cambió\") y eso <b>dispara el cálculo del radar</b>.",
            ["Apache Airflow 3", "Assets"]),
        new("calculo", "Índice",
            "Promedio móvil de 3 meses, cada serie se estandariza (puntaje z) y se suma con estos pesos. <b>Índice = 100 + 10 × suma ponderada.</b> Las que <b>restan</b> son costos.",
            ["pandas", "NumPy"],
            [
                new B("Licencias de vivienda estrato 4 a 6", 35),
                new B("Cemento despachado en Bolívar", 30),
                new B("Licencias no habitacionales", 15),
                new B("Dólar (TRM)", 10, Resta: true),
                new B("Costo de construir real (ICOCED)", 10, Resta: true),
            ]),
        new("web", "Publicación",
            "El índice se exporta a un JSON que este visor lee al abrir la página; el simulador estima en el navegador cómo cambiaría con otro escenario.",
            ["JSON", "Blazor WebAssembly", "Vercel"]),
    ];

    public static readonly List<P> Pipeline =
    [
        new("reloj", "Horarios",
            "TRM: días hábiles a las 8:30 a. m. Anexos del DANE: revisión diaria a las 9:00 a. m. Festivos: una vez al año. Ventas: el día 1 de cada mes.",
            ["Apache Airflow 3", "cron"]),
        new("base", "Bitácora",
            "Cada carga deja un registro en DuckDB (fuente, periodo y filas). Este panel lee el último registro de cada fuente.",
            ["DuckDB", "SQL"]),
        new("escudo", "Validación",
            "Antes de publicar, chequeos del radar: un <b>error detiene la publicación</b> y un aviso solo se registra.",
            ["Python", "Airflow"]),
        new("web", "Panel",
            "Estado y antigüedad de cada fuente, en este visor.",
            ["Blazor WebAssembly"]),
    ];
}
