using Veta.Web.Models;

namespace Veta.Web.Services;

/// <summary>Filtros del tablero (Mes, Trimestre, UEN, Asesor), compartidos entre páginas como los
/// segmentadores sincronizados de Power BI.</summary>
public class FiltroService
{
    public static readonly string[] NombresMes = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"];

    public int? Trimestre { get; private set; }
    public int? Mes { get; private set; }
    public string? Uen { get; private set; }
    public string? Asesor { get; private set; }

    public bool Activo => Trimestre is not null || Mes is not null || Uen is not null || Asesor is not null;
    public event Action? Cambio;

    /// <summary>Meses (0-11) que quedan dentro del filtro de tiempo.</summary>
    public IReadOnlyList<int> Meses =>
        Mes is int m ? [m] : Trimestre is int t ? [(t - 1) * 3, (t - 1) * 3 + 1, (t - 1) * 3 + 2] : Enumerable.Range(0, 12).ToList();

    public void PonerTrimestre(int? t)
    {
        Trimestre = t;
        if (Mes is int m && t is int q && m / 3 + 1 != q) Mes = null;
        Avisar();
    }

    public void PonerMes(int? m) { Mes = m; Avisar(); }
    public void PonerUen(string? u) { Uen = u; Avisar(); }
    public void PonerAsesor(string? a) { Asesor = a; Avisar(); }
    public void Limpiar() { Trimestre = Mes = null; Uen = Asesor = null; Avisar(); }

    private void Avisar() => Cambio?.Invoke();

    /// <summary>Agregados del cubo con los filtros aplicados (replican las medidas DAX del Power BI).</summary>
    public Vista Calcular(Tablero d) => new(d, this);
}

public sealed class Vista
{
    private readonly Cubo cubo;
    private readonly List<double[]> filas;
    public IReadOnlyList<int> Meses { get; }

    public Vista(Tablero d, FiltroService f)
    {
        cubo = d.Cubo ?? new Cubo([], [], [], []);
        Meses = f.Meses;
        var meses = Meses.ToHashSet();
        var u = f.Uen is null ? -1 : cubo.Uen.IndexOf(f.Uen);
        var a = f.Asesor is null ? -1 : cubo.Asesores.IndexOf(f.Asesor);
        filas = cubo.Filas.Where(r => meses.Contains((int)r[0]) && (u < 0 || (int)r[1] == u) && (a < 0 || (int)r[2] == a)).ToList();
    }

    public double VentaNeta => filas.Sum(r => r[5]);
    public double M2 => filas.Sum(r => r[6]);
    public int Facturas => filas.Where(r => r[8] > 0).Select(r => (int)r[4]).Distinct().Count();
    public double Ticket => Facturas == 0 ? 0 : filas.Sum(r => r[7]) / Facturas;
    public int ClientesActivos => filas.Where(r => r[9] > 0).Select(r => (int)r[3]).Distinct().Count();

    /// <summary>Clientes que compran en 2 o más meses distintos, sobre los clientes activos.</summary>
    public double PctRecurrentes
    {
        get
        {
            var g = filas.Where(r => r[9] > 0).GroupBy(r => (int)r[3]).Select(x => x.Select(r => r[0]).Distinct().Count()).ToList();
            return g.Count == 0 ? 0 : g.Count(n => n >= 2) / (double)g.Count;
        }
    }

    /// <summary>Venta por mes (12 posiciones); null en los meses fuera del filtro.</summary>
    public List<double?> VentaMes()
    {
        var v = new double?[12];
        foreach (var m in Meses) v[m] = 0;
        foreach (var r in filas) v[(int)r[0]] += r[5];
        return [.. v];
    }

    public List<(string Codigo, double Venta)> VentaUen() =>
        filas.GroupBy(r => (int)r[1]).Select(g => (cubo.Uen[g.Key], g.Sum(r => r[5]))).OrderByDescending(x => x.Item2).ToList();

    public List<(string Nombre, double Venta, int Documentos)> VentaAsesor() =>
        filas.GroupBy(r => (int)r[2])
             .Select(g => (cubo.Asesores[g.Key], g.Sum(r => r[5]), g.Select(r => (int)r[4]).Distinct().Count()))
             .OrderByDescending(x => x.Item2).ToList();

    public double ConcentracionTop3
    {
        get
        {
            var total = VentaNeta;
            return total == 0 ? 0 : VentaAsesor().Take(3).Sum(x => x.Venta) / total;
        }
    }

    /// <summary>Venta y número de clientes de empresas (true) y personas (false).</summary>
    public List<(bool Empresa, double Venta, int Clientes)> Segmentos() =>
        filas.GroupBy(r => cubo.Empresa[(int)r[3]] == 1)
             .Select(g => (g.Key, g.Sum(r => r[5]), g.Select(r => (int)r[3]).Distinct().Count()))
             .OrderByDescending(x => x.Item2).ToList();

    /// <summary>Curva de Pareto: % acumulado de la venta por cliente, de mayor a menor (unos 100 puntos).</summary>
    public (int Total, int Clientes80, List<double> Curva) Pareto()
    {
        var vc = filas.GroupBy(r => (int)r[3]).Select(g => g.Sum(r => r[5])).OrderByDescending(v => v).ToList();
        var total = vc.Sum();
        if (vc.Count == 0 || total <= 0) return (vc.Count, 0, [0, 0]);
        var acum = new List<double>(vc.Count);
        double s = 0;
        foreach (var v in vc) { s += v; acum.Add(Math.Min(1, s / total)); }
        var c80 = acum.Count(x => x < 0.8) + 1;
        var paso = Math.Max(1, acum.Count / 100);
        var curva = acum.Where((_, i) => i % paso == 0).ToList();
        if (curva.Count < 2) curva.Add(acum[^1]);
        return (vc.Count, Math.Min(c80, vc.Count), curva);
    }

    /// <summary>Clientes activos y nuevos (primera compra dentro del filtro) por mes; null fuera del filtro.</summary>
    public (List<double?> Activos, List<double?> Nuevos) ClientesMes()
    {
        var act = new double?[12];
        var nue = new double?[12];
        foreach (var m in Meses) { act[m] = 0; nue[m] = 0; }
        var ok = filas.Where(r => r[9] > 0).ToList();
        foreach (var g in ok.GroupBy(r => (int)r[0])) act[g.Key] = g.Select(r => (int)r[3]).Distinct().Count();
        foreach (var g in ok.GroupBy(r => (int)r[3])) nue[(int)g.Min(r => r[0])] += 1;
        return ([.. act], [.. nue]);
    }
}
