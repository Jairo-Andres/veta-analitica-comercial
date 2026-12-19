using System.Net.Http.Json;
using System.Text.Json;
using Litos.Web.Models;

namespace Litos.Web.Services;

/// <summary>Carga una sola vez el JSON que publica el pipeline y lo comparte entre páginas.</summary>
public class TableroService(HttpClient http)
{
    private static readonly JsonSerializerOptions Opciones = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower,
        PropertyNameCaseInsensitive = true,
    };

    private Task<Tablero?>? carga;
    private Task<Radar?>? cargaRadar;

    public Task<Tablero?> ObtenerAsync() =>
        carga ??= http.GetFromJsonAsync<Tablero>("data/tablero.json", Opciones);

    /// <summary>Radar de demanda: lo regenera el DAG radar_demanda cuando llega un dato nuevo.</summary>
    public Task<Radar?> ObtenerRadarAsync() =>
        cargaRadar ??= http.GetFromJsonAsync<Radar>("data/radar.json", Opciones);
}
