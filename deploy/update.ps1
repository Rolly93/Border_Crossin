<#
Actualiza XBorder sin perder datos. Sin -Version busca la mas nueva publicada.
    powershell -ExecutionPolicy Bypass -File update.ps1
#>
param(
    [string]$InstallDir,
    [string]$Version,
    # Carpeta de un paquete nuevo (la usa install.ps1) con los archivos de esa version.
    [string]$PackageDir,
    [int]$HealthSeconds = 180,
    [switch]$Yes
)
# Aqui y no en param(): PowerShell 5.1 puede dejar $PSScriptRoot vacio en los valores por defecto.
if (-not $InstallDir) { $InstallDir = $PSScriptRoot }
. (Join-Path $PSScriptRoot 'lib.ps1')

$stopped = $false
$done = $false
try {
    Use-Install $InstallDir
    if (-not (Test-Path -LiteralPath $script:EnvFile)) { Fail "No hay una instalacion en $InstallDir" }
    Test-Docker
    $settings = Read-EnvFile $script:EnvFile
    $current = $settings['APP_VERSION']
    $prefix = $settings['IMAGE_PREFIX']

    if (-not $Version) {
        $Version = Get-NewestVersion $prefix
        if (-not $Version) { Fail 'No se pudo consultar la version mas nueva (internet o acceso al registro). No se cambio nada.' }
    }
    if ($Version -eq $current) {
        # Tambien la levanta, por si una actualizacion se interrumpio (p. ej. un apagon).
        Compose-OrFail @('up', '-d') 'No se pudo iniciar el sistema.'
        Say "Ya tienes la version $current. No hay nada que actualizar." Green
        exit 0
    }
    if ([version]$Version -lt [version]$current) { Fail "La version $Version es anterior a la instalada ($current). No se cambio nada." }

    Say "Version instalada: $current   ->   nueva: $Version" White
    if (-not $Yes) {
        Say 'El sistema se detendra unos minutos. Los datos se conservan y se respaldan antes.'
        if ((Read-Host 'Actualizar ahora? (s/n)') -notmatch '^[sS]') { Say 'Cancelado. No se cambio nada.'; exit 0 }
    }

    $drive = Get-PSDrive -Name ($script:Dir.Substring(0, 1))
    if ($drive.Free -lt 3GB) { Fail 'Se necesitan al menos 3 GB libres en el disco. No se cambio nada.' }

    # Con el sistema en uso: si la descarga falla no se cambia nada.
    Say 'Descargando...'
    if (-not (Get-Image $prefix $Version)) { Fail 'La descarga fallo. El sistema sigue en la version actual.' }

    $stopped = $true
    Compose-OrFail @('stop', 'frontend', 'backend') 'No se pudo detener el sistema.'
    Compose-OrFail @('up', '-d', 'mysql') 'No se pudo iniciar la base de datos.'
    if (-not (Wait-Healthy 'mysql')) { Fail 'La base de datos no responde.' }
    $backup = New-Backup 'actualizacion'

    # Copia de los archivos y de la configuracion actuales, para poder regresar.
    $previous = Join-Path $script:Dir 'previous'
    New-Item -ItemType Directory -Force -Path $previous | Out-Null
    Copy-Package $script:Dir $previous
    $newPackage = $PackageDir -and ([IO.Path]::GetFullPath($PackageDir).TrimEnd('\') -ne $script:Dir.TrimEnd('\'))

    $failure = $null
    try {
        if ($newPackage) { Copy-Package $PackageDir $script:Dir }
        New-Item -ItemType Directory -Force -Path (Join-Path $script:Dir 'updates') | Out-Null
        Add-MissingSettings
        if ([IO.File]::ReadAllText((Join-Path $script:Dir 'docker-compose.prod.yml')) -match 'XML_DIR') { Initialize-XmlFolder }
        Set-EnvValues $script:EnvFile @{ APP_VERSION = $Version }
        Compose-OrFail @('up', '-d', 'mysql', 'backend') 'La version nueva no inicio.'
        if (-not (Wait-Healthy 'backend' $HealthSeconds)) { Fail 'La version nueva no responde.' }
        Compose-OrFail @('up', '-d', 'frontend') 'La pagina nueva no inicio.'
        if (-not (Wait-Healthy 'frontend' 60)) { Fail 'La pagina nueva no responde.' }
        $done = $true
        if (Test-Path -LiteralPath (Join-Path $script:Dir 'xml')) { Set-EnvValues $script:EnvFile @{ XML_DIR = './xml' } }
    } catch { $failure = $_.Exception.Message }

    if ($failure) {
        Say "`n$failure Regresando a la version $current..." Yellow
        # Desde aqui no se levanta nada hasta saber que los datos corresponden a la version.
        $stopped = $false
        Invoke-Compose @('stop', 'frontend', 'backend') -Quiet | Out-Null
        if ($newPackage) { Copy-Package $previous $script:Dir }
        Set-EnvValues $script:EnvFile @{ APP_VERSION = $current }
        Compose-OrFail @('up', '-d', 'mysql') 'No se pudo iniciar la base de datos.'
        if (-not (Wait-Healthy 'mysql')) { Fail "La base de datos no responde. Respaldo: $backup" }
        # Siempre: la version fallida pudo cambiar tablas o datos. Nadie capturo nada en
        # medio porque la pagina estaba detenida.
        Say 'Restaurando los datos tal como estaban antes de actualizar...' Yellow
        Restore-Backup $backup
        Compose-OrFail @('up', '-d', 'backend') "No se pudo iniciar la version $current. Respaldo: $backup"
        if (-not (Wait-Healthy 'backend')) { Fail "No arranco ninguna version. Tus datos estan en: $backup" }
        Compose-OrFail @('up', '-d', 'frontend') 'No se pudo iniciar la pagina.'
        Fail "La actualizacion a $Version fallo. El sistema quedo en la version $current con todos sus datos."
    }

    Remove-OldBackups 'actualizacion' 10
    Say "`nXBorder actualizado a la version $Version. Datos conservados." Green
    if (-not (Read-EnvFile $script:EnvFile)['HTTPS_PORT']) { Say 'Sigue en HTTP: ejecuta enable-https.ps1 como administrador para activar HTTPS.' Yellow }
    exit 0
} catch {
    $message = $_.Exception.Message
    # Fallo antes de tocar la version (p. ej. el respaldo): vuelve a iniciar la actual.
    if ($stopped -and -not $done -and (Read-EnvFile $script:EnvFile)['APP_VERSION'] -eq $current) {
        Say 'Iniciando de nuevo la version actual...' Yellow
        Invoke-Compose @('up', '-d') | Out-Host
    }
    Say "`nERROR: $message" Red
    exit 1
}
