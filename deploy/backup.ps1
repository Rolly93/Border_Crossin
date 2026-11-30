# Respaldo comprobado de la base de datos (tarea diaria). Conserva los ultimos -Keep.
param([string]$InstallDir, [int]$Keep = 30)
# Aqui y no en param(): PowerShell 5.1 puede dejar $PSScriptRoot vacio en los valores por defecto.
if (-not $InstallDir) { $InstallDir = $PSScriptRoot }
. (Join-Path $PSScriptRoot 'lib.ps1')
try {
    Use-Install $InstallDir
    if (-not (Test-Path -LiteralPath $script:EnvFile)) { Fail "No hay una instalacion en $InstallDir" }
    Test-Docker
    $file = New-Backup 'diario'
    Remove-OldBackups 'diario' $Keep
    Add-Content -LiteralPath (Join-Path $script:Backups 'respaldos.log') -Value "$(Get-Date -Format s) OK $file"
    exit 0
} catch {
    $message = $_.Exception.Message
    Say "ERROR: $message" Red
    if (Test-Path -LiteralPath "$script:Backups") { Add-Content -LiteralPath (Join-Path $script:Backups 'respaldos.log') -Value "$(Get-Date -Format s) ERROR $message" }
    exit 1
}
