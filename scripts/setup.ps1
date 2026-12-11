$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $raiz 'backend'
$python = Join-Path $backend '.venv/Scripts/python.exe'

if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) {
    throw 'Instala Node.js 20 o superior y agrega npm al PATH.'
}
if (-not (Test-Path -LiteralPath $python)) {
    if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
        throw 'Instala Python 3.13 con el lanzador py.'
    }
    py -3.13 -m venv (Join-Path $backend '.venv')
    if ($LASTEXITCODE) { throw 'No se pudo crear el entorno virtual de Python 3.13.' }
}
Push-Location -LiteralPath $backend
try {
    & $python -m pip install -r requirements.txt
    if ($LASTEXITCODE) { throw 'No se pudieron instalar las dependencias de Django.' }
    if (-not (Test-Path -LiteralPath '.env')) {
        Copy-Item -LiteralPath '.env.example' -Destination '.env'
    }
    & $python manage.py migrate
    if ($LASTEXITCODE) { throw 'Falló la migración. Revisa la conexión configurada en backend/.env.' }
} finally { Pop-Location }

Push-Location -LiteralPath (Join-Path $raiz 'frontend')
try {
    npm.cmd ci
    if ($LASTEXITCODE) { throw 'No se pudieron instalar las dependencias de Vite.' }
} finally { Pop-Location }

Write-Output 'ERP instalado. Crea un operador staff con manage.py createsuperuser.'
