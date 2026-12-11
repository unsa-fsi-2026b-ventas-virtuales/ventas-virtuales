param(
    [Parameter(Mandatory)]
    [ValidateSet('backend', 'frontend')]
    [string]$Servicio
)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath (Join-Path $raiz $Servicio)
try {
    if ($Servicio -eq 'backend') {
        $python = Join-Path (Get-Location) '.venv/Scripts/python.exe'
        if (-not (Test-Path -LiteralPath $python)) { throw 'Ejecuta scripts/setup.ps1 primero.' }
        & $python manage.py runserver 127.0.0.1:8000
    } else {
        if (-not (Test-Path -LiteralPath 'node_modules')) { throw 'Ejecuta scripts/setup.ps1 primero.' }
        npm.cmd run dev -- --host 127.0.0.1 --port 5173 --strictPort
    }
    if ($LASTEXITCODE) { throw "Falló el inicio de $Servicio." }
} finally { Pop-Location }
