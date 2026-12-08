<#
Activa HTTPS o renueva el certificado (p. ej. si cambio la IP del servidor). Como administrador:
    powershell -ExecutionPolicy Bypass -File enable-https.ps1
#>
param(
    [string]$InstallDir,
    [int]$Port = 443,
    # Para la tarea diaria: solo revisa y renueva si hace falta.
    [switch]$IfNeeded,
    # No cambia Windows (firewall y certificados de confianza).
    [switch]$PreviewSystemChanges
)
# Aqui y no en param(): PowerShell 5.1 puede dejar $PSScriptRoot vacio en los valores por defecto.
if (-not $InstallDir) { $InstallDir = $PSScriptRoot }
. (Join-Path $PSScriptRoot 'lib.ps1')
try {
    Use-Install $InstallDir
    if (-not (Test-Path -LiteralPath $script:EnvFile)) { Fail "No hay una instalacion en $InstallDir" }
    $settings = Read-EnvFile $script:EnvFile
    if ($settings['HTTPS_PORT'] -and -not $PSBoundParameters.ContainsKey('Port')) { $Port = [int]$settings['HTTPS_PORT'] }
    if ($IfNeeded -and -not $settings['HTTPS_PORT']) { exit 0 }
    Test-Docker
    $address = Get-LanAddress
    if (-not $address) { Fail 'No se encontro la direccion de este equipo en la red. No se cambio nada.' }

    $identity = New-Object Security.Principal.WindowsPrincipal ([Security.Principal.WindowsIdentity]::GetCurrent())
    $admin = $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    if (-not $PreviewSystemChanges -and -not $admin) { Fail 'Abre PowerShell como administrador y vuelve a intentar.' }

    $changed = Enable-Https $Port $env:COMPUTERNAME $address
    if ($PreviewSystemChanges) { Say "[vista previa] Confiar en certs\ca.crt y abrir TCP $Port en redes privadas" Cyan }
    elseif ($changed -or -not $IfNeeded) { Set-HttpsIntegration $Port }
    if ($changed) { Say 'Certificado HTTPS nuevo.' Green } else { Say 'El certificado HTTPS sigue vigente.' Green }
    if (-not $IfNeeded) { Show-HttpsHelp $Port $address ([int]$settings['APP_PORT']) }
    exit 0
} catch {
    Say "ERROR: $($_.Exception.Message)" Red
    exit 1
}
