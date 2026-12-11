$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $raiz 'backend'
$python = Join-Path $backend '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw 'Ejecuta scripts/setup.ps1 primero.' }
Push-Location -LiteralPath $backend
try {
    & $python manage.py makemigrations --check --dry-run
    if ($LASTEXITCODE) { throw 'Hay cambios de modelos sin migración.' }
    & $python manage.py test
    if ($LASTEXITCODE) { throw 'Fallaron las pruebas de Django.' }
} finally { Pop-Location }
Push-Location -LiteralPath (Join-Path $raiz 'frontend')
try {
    npm.cmd run build
    if ($LASTEXITCODE) { throw 'Falló la compilación del frontend.' }
} finally { Pop-Location }
