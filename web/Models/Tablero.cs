using System.Text.Json.Serialization;

namespace Veta.Web.Models;

// Espejo de web/wwwroot/data/tablero.json, que genera la tarea exportar_web del pipeline.
public record Tablero(
    Kpis Kpis,
    List<VentaMes> VentasMes,
    List<Uen> Uen,
    List<Material> Materiales,
    List<Asesor> Asesores,
    List<Segmento> Segmentos,
    Pareto Pareto,
    List<MercadoMes> MercadoMes,
    List<Estacionalidad> Estacionalidad,
    List<Zona> Zonas,
    List<Anulada> AnuladasTop,
    Calidad? Calidad,
    Cubo? Cubo,
    Mapa? Mapa);

public record Kpis(
    double VentaNeta, double VentaBruta, int Facturas, double TicketPromedio,
    double M2Vendidos, double PrecioM2, int Clientes, double PctClientesRecurrentes,
    double ConcentracionTop3, double TasaAnulacionLineas, double TasaAnulacionValor,
    double TasaDevolucion, double PctNoOperacional, int AvisosCartagena,
    double ValorAnulado, double VentaPromedioMes);

public record VentaMes(int IdMes, string Mes, double VentaNeta, double VentaReal, double? VarPct,
    double M2, int Clientes, int ClientesNuevos, double? IpcVarAnual);

public record Uen(string Codigo, string Nombre, string Tipo, double VentaNeta, double Participacion);
public record Material([property: JsonPropertyName("material")] string Nombre, double VentaNeta, double M2);
public record Asesor([property: JsonPropertyName("asesor")] string Nombre, double VentaNeta, int Documentos, double Participacion);
public record Segmento([property: JsonPropertyName("segmento")] string Nombre, double VentaNeta, int Clientes, double Participacion);
public record Pareto(int ClientesTotal, int Clientes80, List<double> Curva);
public record MercadoMes(int IdMes, int Avisos, double PctProyectoNuevo, double? PrecioM2Real);
public record Estacionalidad(string Mes, double? IndiceAvisos, double? IndiceVentas);
public record Zona([property: JsonPropertyName("zona")] string Nombre, int Avisos, double PrecioM2Real, double PctMencionaPiedra, double? PesoPiedra);
public record Anulada(string Documento, string Fecha, double Valor, int Lineas);
public record Calidad(int Total, int Errores, List<Chequeo> Resultados);
public record Chequeo([property: JsonPropertyName("chequeo")] string Nombre, bool Ok, string Nivel, string Detalle);

/// <summary>Cubo compacto para los filtros del visor. Cada fila:
/// [mes 0-11, uen, asesor, cliente, documento, venta_neta, m2, venta tipo factura, factura válida 0/1, cliente activo 0/1].</summary>
public record Cubo(List<string> Uen, List<string> Asesores, List<int> Empresa, List<double[]> Filas);

/// <summary>Avisos de Cartagena agrupados en celdas. Cada celda:
/// [lat, lon, avisos, zona (índice), % proyectos nuevos, precio m² real o null].</summary>
public record Mapa(CajaMapa Caja, double Paso, List<string> Zonas, int Avisos, int SinCoordenada, List<double?[]> Celdas);
public record CajaMapa(double[] Lat, double[] Lon);
