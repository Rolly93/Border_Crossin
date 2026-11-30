# Agrega, cambia o quita (-Remove) la llave de AWS. Solo reinicia el backend.
param([string]$InstallDir, [Security.SecureString]$AwsKey, [switch]$Remove)
# Aqui y no en param(): PowerShell 5.1 puede dejar $PSScriptRoot vacio en los valores por defecto.
if (-not $InstallDir) { $InstallDir = $PSScriptRoot }
. (Join-Path $PSScriptRoot 'lib.ps1')
try {
    Use-Install $InstallDir
    if (-not (Test-Path -LiteralPath $script:EnvFile)) { Fail "No hay una instalacion en $InstallDir" }
    Test-Docker
    $url = (Read-EnvFile (Join-Path $script:Dir 'defaults.env'))['ENDPOINT_AWS']
    if (-not $url) { $url = (Read-EnvFile $script:EnvFile)['ENDPOINT_AWS'] }

    if ($Remove) { $aws = Resolve-AwsSettings $url '' }
    elseif ($AwsKey) {
        $aws = Resolve-AwsSettings $url (ConvertFrom-Secure $AwsKey)
        if ($aws.Status -eq 'invalid') { Fail 'La llave de AWS no es valida. No se cambio nada.' }
    }
    else {
        $aws = Read-AwsSettings $url 'Llave de AWS (Enter para cancelar)'
        if ($aws.Status -eq 'skipped') { Say 'Cancelado. No se cambio nada.'; exit 0 }
    }
    Set-EnvValues $script:EnvFile $aws.Values
    Show-AwsResult $aws
    Compose-OrFail @('up', '-d', '--no-deps', 'backend') 'No se pudo reiniciar el backend.'
    if (-not (Wait-Healthy 'backend')) { Fail 'El backend no arranco.' }
    exit 0
} catch {
    Say "ERROR: $($_.Exception.Message)" Red
    exit 1
}
