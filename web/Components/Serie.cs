namespace Litos.Web.Components;

/// <summary>Una serie de un gráfico de líneas. Color = variable CSS (var(--serie-1)).</summary>
public record Serie(string Nombre, string Color, IReadOnlyList<double?> Valores, bool Punteada = false);

public record Barra(string Etiqueta, double Valor, string? Detalle = null, bool Destacada = false);
