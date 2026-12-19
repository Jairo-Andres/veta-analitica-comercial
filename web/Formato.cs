using System.Globalization;

namespace Litos.Web;

public static class Formato
{
    public static readonly CultureInfo Co = CultureInfo.GetCultureInfo("es-CO");

    /// <summary>Pesos en millones: 1.234 M</summary>
    public static string Millones(double v) => $"$ {(v / 1e6).ToString("N0", Co)} M";
    /// <summary>Millones con un decimal, para precios por m² (9,5 M).</summary>
    public static string MillonesDec(double v) => $"$ {(v / 1e6).ToString("N1", Co)} M";
    public static string MilesMillones(double v) => $"$ {(v / 1e9).ToString("N1", Co)} mil M";
    public static string Pesos(double v) => "$ " + v.ToString("N0", Co);
    public static string Pct(double? v, int dec = 1) =>
        v is null ? "–" : (v.Value * 100).ToString("N" + dec, Co) + " %";
    public static string Num(double v, int dec = 0) => v.ToString("N" + dec, Co);
    public static string Mes(int idMes)
    {
        string[] n = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"];
        return $"{n[idMes % 100 - 1]} {idMes / 100 % 100:00}";
    }
}
