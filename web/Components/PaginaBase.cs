using Veta.Web.Models;
using Veta.Web.Services;
using Microsoft.AspNetCore.Components;

namespace Veta.Web.Components;

public abstract class PaginaBase : ComponentBase, IDisposable
{
    [Inject] protected TableroService Servicio { get; set; } = default!;
    [Inject] protected FiltroService Filtros { get; set; } = default!;
    protected Tablero? Datos { get; private set; }

    /// <summary>Agregados con los filtros actuales; se recalcula cuando cambian.</summary>
    protected Vista? V { get; private set; }

    protected override async Task OnInitializedAsync()
    {
        Filtros.Cambio += AlCambiarFiltros;
        Datos = await Servicio.ObtenerAsync();
        if (Datos is not null) V = Filtros.Calcular(Datos);
    }

    private void AlCambiarFiltros()
    {
        if (Datos is not null) V = Filtros.Calcular(Datos);
        StateHasChanged();
    }

    public void Dispose() => Filtros.Cambio -= AlCambiarFiltros;

    protected static List<string> Meses(Tablero d) => d.VentasMes.Select(m => m.Mes).ToList();
}
