param(
    [ValidateSet('backend','frontend','todos')][string]$Servicio = 'todos',
    [ValidateRange(1024,65535)][int]$PuertoApi = 8000,
    [ValidateRange(1024,65535)][int]$PuertoWeb = 5173
)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
$api = "http://127.0.0.1:$PuertoApi"
$web = "http://127.0.0.1:$PuertoWeb"
$previo = $env:ERP_VITE_BACKEND
$csrf = $env:DJANGO_CSRF_TRUSTED_ORIGINS
$iniciados = @()
try {
    $env:ERP_VITE_BACKEND = $api
    if ($PuertoWeb -ne 5173) { $env:DJANGO_CSRF_TRUSTED_ORIGINS = $web }
    foreach ($nombre in 'backend','frontend') {
        if ($Servicio -ne 'todos' -and $Servicio -ne $nombre) { continue }
        $ruta = Join-Path $raiz $nombre
        $registro = Join-Path $PSScriptRoot "$nombre.local"
        if (Test-Path -LiteralPath $registro) { throw "Ejecuta stop.ps1 -Servicio $nombre antes de reiniciar." }
        if ($nombre -eq 'backend') {
            $programa = Join-Path $ruta '.venv\Scripts\python.exe'
            $argumentos = "manage.py runserver 127.0.0.1:$PuertoApi --noreload"
            $url = "$api/api/vitrina/"
            $puerto = $PuertoApi
        } else {
            $programa = (Get-Command node.exe).Source
            $argumentos = "node_modules/vite/bin/vite.js --host 127.0.0.1 --port $PuertoWeb --strictPort"
            $url = $web
            $puerto = $PuertoWeb
        }
        if ([Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners().Port -contains $puerto) {
            throw "El puerto $puerto esta ocupado."
        }
        $proceso = Start-Process -FilePath $programa -ArgumentList $argumentos -WorkingDirectory $ruta -PassThru -WindowStyle Hidden -RedirectStandardError "$registro.err.local" -RedirectStandardOutput "$registro.out.local"
        @{pid=$proceso.Id; inicio=$proceso.StartTime.ToUniversalTime().Ticks} | ConvertTo-Json | Set-Content -LiteralPath $registro
        $iniciados += $nombre
        $listo = $false
        for ($i=0; $i -lt 40; $i++) {
            if ($proceso.HasExited) { break }
            try {
                $null = Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 2
                $listo = $true
                break
            } catch { Start-Sleep -Milliseconds 250 }
        }
        if (!$listo) { throw "Revisa $registro.err.local" }
        Write-Output "$nombre disponible en $url"
    }
} catch {
    foreach ($nombre in $iniciados) { & "$PSScriptRoot\stop.ps1" -Servicio $nombre }
    throw
} finally {
    $env:ERP_VITE_BACKEND = $previo
    $env:DJANGO_CSRF_TRUSTED_ORIGINS = $csrf
}
