# Regresa la base de datos a un respaldo. Reemplaza los datos actuales (antes los respalda).
param([Parameter(Mandatory)][string]$File, [string]$InstallDir, [switch]$Yes)
# Aqui y no en param(): PowerShell 5.1 puede dejar $PSScriptRoot vacio en los valores por defecto.
if (-not $InstallDir) { $InstallDir = $PSScriptRoot }
. (Join-Path $PSScriptRoot 'lib.ps1')
try {
    Use-Install $InstallDir
    if (-not (Test-Path -LiteralPath $script:EnvFile)) { Fail "No hay una instalacion en $InstallDir" }
    if (-not (Test-Path -LiteralPath $File)) { Fail "No existe $File" }
    $File = (Resolve-Path -LiteralPath $File).ProviderPath
    Test-Docker
    if (-not $Yes) {
        Say "Los datos actuales se reemplazaran con: $File" Yellow
        if ((Read-Host 'Escribe RESTAURAR para continuar') -cne 'RESTAURAR') { Say 'Cancelado. No se cambio nada.'; exit 0 }
    }
    Compose-OrFail @('up', '-d', 'mysql') 'No se pudo iniciar la base de datos.'
    if (-not (Wait-Healthy 'mysql')) { Fail 'La base de datos no responde.' }
    Compose-OrFail @('stop', 'frontend', 'backend') 'No se pudo detener el sistema.'
    try {
        $safety = New-Backup 'antes-de-restaurar'
        Restore-Backup $File
        Say "Datos restaurados. Los anteriores quedaron en: $safety" Green
    } finally { Invoke-Compose @('up', '-d') | Out-Host }
    if (-not (Wait-Healthy 'backend')) { Fail 'El sistema no arranco despues de restaurar.' }
    Remove-OldBackups 'antes-de-restaurar' 10
    exit 0
} catch {
    Say "ERROR: $($_.Exception.Message)" Red
    exit 1
}
