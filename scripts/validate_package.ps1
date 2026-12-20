# Run from the repository through DEVRESOURCES_RUN.cmd powershell -File scripts\validate_package.ps1
$ErrorActionPreference = 'Stop'
if (-not $env:DEVRESOURCES_SESSION) { throw 'Ejecute este script mediante DEVRESOURCES_RUN.cmd.' }
$repoPath = Split-Path -Parent $PSScriptRoot
$wheelDir = Join-Path $env:DEVRESOURCES_SESSION 'wheels'
python -m build --outdir $wheelDir $repoPath
if ($LASTEXITCODE -ne 0) { throw 'Fallo la compilacion del paquete.' }
$wheels = @(Get-ChildItem -LiteralPath $wheelDir -Filter '*.whl')
if ($wheels.Count -ne 1) { throw 'Se esperaba exactamente un wheel.' }
$venvPath = Join-Path $env:DEVRESOURCES_SESSION 'validation-env'
python -m venv $venvPath
if ($LASTEXITCODE -ne 0) { throw 'Fallo la creacion del entorno aislado.' }
$validationPython = Join-Path $venvPath 'Scripts\python.exe'
& $validationPython -m pip install $wheels[0].FullName
if ($LASTEXITCODE -ne 0) { throw 'Fallo la instalacion del wheel.' }
Push-Location $env:DEVRESOURCES_SESSION
try {
    & $validationPython -c 'import pymorphodem; print(pymorphodem.__file__)'
    if ($LASTEXITCODE -ne 0) { throw 'Fallo la importacion del paquete instalado.' }
    & (Join-Path $venvPath 'Scripts\morphodem.exe') --help
    if ($LASTEXITCODE -ne 0) { throw 'Fallo el comando instalado.' }
} finally {
    Pop-Location
}
