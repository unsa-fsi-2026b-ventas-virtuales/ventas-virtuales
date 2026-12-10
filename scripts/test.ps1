param([switch]$Navegador, [switch]$Postgres)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $raiz 'backend'
$python = Join-Path $backend '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw 'Ejecuta scripts/setup.ps1 primero.' }
Push-Location -LiteralPath $backend
try {
    if ($Postgres) {
        & $python manage.py shell -c "from django.db import connection; assert connection.vendor == 'postgresql', 'Configura POSTGRES_DB en backend/.env'"
        if ($LASTEXITCODE) { throw 'Se requiere PostgreSQL.' }
    }
    & $python manage.py makemigrations --check --dry-run
    if ($LASTEXITCODE) { throw 'Hay cambios de modelos sin migraciÃ³n.' }
    & $python manage.py test
    if ($LASTEXITCODE) { throw 'Fallaron las pruebas de Django.' }
} finally { Pop-Location }
Push-Location -LiteralPath (Join-Path $raiz 'frontend')
try {
    npm.cmd run build
    if ($LASTEXITCODE) { throw 'FallÃ³ la compilaciÃ³n del frontend.' }
} finally { Pop-Location }

if ($Navegador) {
    $opciones = @()
    if ($Postgres) { $opciones += '--postgres' }
    & $python (Join-Path $PSScriptRoot 'verificar-navegador.py') @opciones
    if ($LASTEXITCODE) { throw 'Fallo el recorrido en Edge.' }
}
