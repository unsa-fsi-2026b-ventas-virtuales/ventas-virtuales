$ErrorActionPreference = 'Stop'
$backend = Join-Path (Split-Path -Parent $PSScriptRoot) 'backend'
$python = Join-Path $backend '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw 'Ejecuta scripts/setup.ps1 primero.' }
Push-Location -LiteralPath $backend
try {
    & $python manage.py poblar_datos
    if ($LASTEXITCODE) { throw 'Falló la carga. Aplica migraciones y activa INTEGRACION_SIMULADA.' }
} finally { Pop-Location }
