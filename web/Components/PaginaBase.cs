using Litos.Web.Models;
using Litos.Web.Services;
using Microsoft.AspNetCore.Components;

namespace Litos.Web.Components;

public abstract class PaginaBase : ComponentBase
{
    [Inject] protected TableroService Servicio { get; set; } = default!;
    protected Tablero? Datos { get; private set; }

    protected override async Task OnInitializedAsync() => Datos = await Servicio.ObtenerAsync();

    protected static List<string> Meses(Tablero d) => d.VentasMes.Select(m => m.Mes).ToList();
}
