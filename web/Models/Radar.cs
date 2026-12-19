using System.Text.Json.Serialization;

namespace Litos.Web.Models;

// Espejo de web/wwwroot/data/radar.json, que publica el DAG radar_demanda.
public record Radar(
    [property: JsonPropertyName("resumen")] RadarResumen Resumen,
    [property: JsonPropertyName("meses")] List<RadarMes> Meses,
    [property: JsonPropertyName("rezago")] List<Rezago> Rezago,
    [property: JsonPropertyName("estrato")] List<EstratoAnio> Estrato,
    [property: JsonPropertyName("pesos")] Dictionary<string, Peso> Pesos,
    [property: JsonPropertyName("estado_fuentes")] List<EstadoFuente> EstadoFuentes);

public record RadarResumen(
    [property: JsonPropertyName("meses")] int Meses,
    [property: JsonPropertyName("desde")] int Desde,
    [property: JsonPropertyName("hasta")] int Hasta,
    [property: JsonPropertyName("rezago_licencias_cemento")] int RezagoLicenciasCemento,
    [property: JsonPropertyName("correlacion")] double Correlacion);

public record RadarMes(
    [property: JsonPropertyName("Id_Mes")] int IdMes,
    [property: JsonPropertyName("m2_vivienda")] double? M2Vivienda,
    [property: JsonPropertyName("m2_vivienda_estrato_4_6")] double? M2Estrato46,
    [property: JsonPropertyName("m2_vivienda_no_vis")] double? M2NoVis,
    [property: JsonPropertyName("m2_no_habitacional")] double? M2NoHabitacional,
    [property: JsonPropertyName("unidades_vivienda")] double? Unidades,
    [property: JsonPropertyName("licencias")] double? Licencias,
    [property: JsonPropertyName("cemento_bolivar_t")] double? Cemento,
    [property: JsonPropertyName("trm_promedio")] double? Trm,
    [property: JsonPropertyName("IPC_Var_Anual_pct")] double? IpcVarAnual,
    [property: JsonPropertyName("ICOCED_Cartagena")] double? Icoced,
    [property: JsonPropertyName("icoced_real")] double? IcocedReal,
    [property: JsonPropertyName("dias_habiles")] double? DiasHabiles,
    [property: JsonPropertyName("indice_demanda")] double? Indice,
    [property: JsonPropertyName("z_m2_vivienda_estrato_4_6")] double? ZEstrato46,
    [property: JsonPropertyName("z_m2_no_habitacional")] double? ZNoHabitacional,
    [property: JsonPropertyName("z_cemento_bolivar_t")] double? ZCemento,
    [property: JsonPropertyName("z_trm_promedio")] double? ZTrm,
    [property: JsonPropertyName("z_icoced_real")] double? ZIcocedReal);

public record Rezago(
    [property: JsonPropertyName("rezago_meses")] int Meses,
    [property: JsonPropertyName("correlacion")] double Correlacion);

public record EstratoAnio(
    [property: JsonPropertyName("Anio")] int Anio,
    [property: JsonPropertyName("Estrato")] int Estrato,
    [property: JsonPropertyName("m2")] double M2);

public record Peso(
    [property: JsonPropertyName("peso")] double Valor,
    [property: JsonPropertyName("signo")] int Signo);

public record EstadoFuente(
    [property: JsonPropertyName("fuente")] string Fuente,
    [property: JsonPropertyName("ultima_carga")] string UltimaCarga,
    [property: JsonPropertyName("periodo")] string Periodo,
    [property: JsonPropertyName("filas")] int Filas);
