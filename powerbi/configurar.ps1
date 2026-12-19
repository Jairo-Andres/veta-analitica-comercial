# Apunta el parámetro CarpetaDatos del modelo a la carpeta data\modelo de este clon.
# Uso:  powershell -ExecutionPolicy Bypass -File powerbi\configurar.ps1
# Después abre powerbi\Veta.pbip en Power BI Desktop y pulsa "Actualizar".
# Para no subir tu ruta local:  git update-index --skip-worktree powerbi/Veta.SemanticModel/definition/expressions.tmdl

$ErrorActionPreference = 'Stop'
$datos = (Resolve-Path (Join-Path $PSScriptRoot '..\data\modelo')).Path.TrimEnd('\') + '\'
$archivo = Join-Path $PSScriptRoot 'Veta.SemanticModel\definition\expressions.tmdl'
$texto = [IO.File]::ReadAllText($archivo)
$nuevo = [regex]::Replace($texto, 'expression CarpetaDatos = "[^"]*"', { param($m) "expression CarpetaDatos = `"$datos`"" })
[IO.File]::WriteAllText($archivo, $nuevo, (New-Object Text.UTF8Encoding $false))
Write-Host "CarpetaDatos -> $datos"
