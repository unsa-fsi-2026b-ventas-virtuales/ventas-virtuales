param([ValidateSet('backend','frontend','todos')][string]$Servicio = 'todos')
$ErrorActionPreference = 'Stop'
foreach ($nombre in 'frontend','backend') {
    if ($Servicio -ne 'todos' -and $Servicio -ne $nombre) { continue }
    $registro = Join-Path $PSScriptRoot "$nombre.local"
    if (!(Test-Path -LiteralPath $registro)) { continue }
    $datos = Get-Content -Raw -LiteralPath $registro | ConvertFrom-Json
    $proceso = Get-Process -Id $datos.pid -ErrorAction SilentlyContinue
    if ($proceso -and $proceso.StartTime.ToUniversalTime().Ticks -eq $datos.inicio) {
        $esperado = if ($nombre -eq 'frontend') { 'node' } else { 'python' }
        if ($proceso.ProcessName -ne $esperado) { throw "Proceso inesperado para $nombre" }
        taskkill.exe /PID $proceso.Id /T /F
        if ($LASTEXITCODE) { throw "No se pudo detener $nombre" }
        $null = $proceso.WaitForExit(5000)
    }
    Remove-Item -LiteralPath $registro
}
