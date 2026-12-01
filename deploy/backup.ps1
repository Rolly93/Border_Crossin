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
    # Renueva HTTPS si esta por vencer o cambio la IP. Un problema aqui no afecta el respaldo.
    $renew = Join-Path $script:Dir 'enable-https.ps1'
    if ((Read-EnvFile $script:EnvFile)['HTTPS_PORT'] -and (Test-Path -LiteralPath $renew)) {
        & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $renew -InstallDir $script:Dir -IfNeeded | Out-Host
        if ($LASTEXITCODE -ne 0) { Add-Content -LiteralPath (Join-Path $script:Backups 'respaldos.log') -Value "$(Get-Date -Format s) AVISO no se pudo revisar el certificado HTTPS" }
    }
    exit 0
} catch {
    $message = $_.Exception.Message
    Say "ERROR: $message" Red
    if (Test-Path -LiteralPath "$script:Backups") { Add-Content -LiteralPath (Join-Path $script:Backups 'respaldos.log') -Value "$(Get-Date -Format s) ERROR $message" }
    exit 1
}
