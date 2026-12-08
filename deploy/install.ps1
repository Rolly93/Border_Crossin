<#
Instala XBorder en el servidor de la empresa. Si ya esta instalado, lo actualiza sin perder datos.
Ejecutar como administrador:   powershell -ExecutionPolicy Bypass -File install.ps1
#>
param(
    [string]$InstallDir = 'C:\XBorder',
    [string]$Project = 'xborder',
    [int]$Port = 80,
    [int]$HttpsPort = 443,
    [string]$InstallationName,
    [Security.SecureString]$AwsKey,
    [switch]$SkipAws,
    [switch]$SkipHttps,
    # Solo muestra los cambios de Windows (firewall y tarea programada) sin hacerlos.
    [switch]$PreviewSystemChanges,
    [switch]$NoBrowser,
    [switch]$Yes
)
. (Join-Path $PSScriptRoot 'lib.ps1')

function Set-WindowsIntegration {
    $rule = "XBorder ($Project)"
    $task = "XBorder respaldo ($Project)"
    if ($PreviewSystemChanges) {
        Say "[vista previa] Firewall: permitir TCP $Port en redes privadas y bloquearlo en publicas ('$rule')" Cyan
        Say "[vista previa] Tarea diaria 13:00: backup.ps1 ('$task')" Cyan
        Say "[vista previa] Tarea cada 5 min: update-agent.ps1 ('XBorder actualizaciones ($Project)')" Cyan
        New-Item -ItemType Directory -Force -Path (Join-Path $script:Dir 'updates') | Out-Null
        return
    }
    Open-Port $rule $Port
    $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$InstallDir\backup.ps1`""
    $trigger = New-ScheduledTaskTrigger -Daily -At '13:00'
    $settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Hours 1)
    # Como el usuario actual: Docker Desktop solo corre con su sesion iniciada.
    $principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Highest
    Register-ScheduledTask -TaskName $task -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
    Register-UpdateAgent $Project
}

try {
    $package = Find-Package $PSScriptRoot
    Use-Install $InstallDir
    $defaults = Read-EnvFile (Join-Path $package 'defaults.env')
    $versionFile = Join-Path $package 'VERSION'
    $version = if (Test-Path -LiteralPath $versionFile) { ([IO.File]::ReadAllText($versionFile)).Trim() } else { '' }

    # --- Ya instalado: actualizar ---
    if (Test-Path -LiteralPath $script:EnvFile) {
        Say "XBorder ya esta instalado en $InstallDir. Se actualizara conservando los datos." Cyan
        & (Join-Path $PSScriptRoot 'update.ps1') -InstallDir $InstallDir -Version $version -PackageDir $package -Yes:$Yes
        $code = $LASTEXITCODE
        # Instalaciones anteriores al agente: se registra ahora (requiere administrador).
        if ($code -eq 0 -and -not $PreviewSystemChanges) {
            try { Register-UpdateAgent ((Read-EnvFile $script:EnvFile)['XB_PROJECT']) }
            catch { Say 'AVISO: no se registro el agente de actualizaciones (ejecuta install.ps1 como administrador).' Yellow }
        }
        exit $code
    }

    Say 'Instalacion de XBorder' White
    # --- Primera pregunta: AWS (opcional) ---
    if ($SkipAws) { $aws = Resolve-AwsSettings $defaults['ENDPOINT_AWS'] '' }
    elseif ($AwsKey) {
        $aws = Resolve-AwsSettings $defaults['ENDPOINT_AWS'] (ConvertFrom-Secure $AwsKey)
        if ($aws.Status -eq 'invalid') { Fail 'La llave de AWS no es valida. Corrigela o usa -SkipAws.' }
    }
    else { $aws = Read-AwsSettings $defaults['ENDPOINT_AWS'] 'Llave de AWS de la empresa (Enter para omitir)' }
    Show-AwsResult $aws

    if (-not $PreviewSystemChanges) {
        $identity = New-Object Security.Principal.WindowsPrincipal ([Security.Principal.WindowsIdentity]::GetCurrent())
        if (-not $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Fail 'Abre PowerShell como administrador y vuelve a intentar.' }
    }
    Test-Docker
    if (-not $defaults['IMAGE_PREFIX'] -or -not $version) { Fail 'Paquete incompleto: usa el zip que genera publish.ps1' }
    if ($Project -notmatch '^[a-z0-9][a-z0-9_-]*$') { Fail 'Project solo admite minusculas, numeros, - y _' }

    # Datos sin sus llaves: generar otras los dejaria ilegibles.
    if (Test-Volume "${Project}_mysql_data") {
        Fail "Existen datos de una instalacion anterior (${Project}_mysql_data) pero falta $script:EnvFile. Recupera ese archivo de tu copia; con llaves nuevas los datos no se podrian leer. No se cambio nada."
    }

    $prefix = $defaults['IMAGE_PREFIX']
    Say "Descargando la version $version..."
    if (-not (Get-Image $prefix $version)) {
        Connect-Registry $prefix
        if (-not (Get-Image $prefix $version)) { Fail 'No se pudieron descargar las imagenes. No se cambio nada.' }
    }

    if (-not $InstallationName) {
        if ($Yes) { $InstallationName = $env:COMPUTERNAME }
        else {
            $InstallationName = Read-Host "Nombre de la empresa o patio (Enter: $env:COMPUTERNAME)"
            if (-not $InstallationName) { $InstallationName = $env:COMPUTERNAME }
        }
    }
    $InstallationName = ($InstallationName -replace '[^A-Za-z0-9 ._-]', '').Trim()

    New-Item -ItemType Directory -Force -Path $script:Dir, $script:Backups | Out-Null
    Copy-Package $package $script:Dir
    Copy-Item -LiteralPath (Join-Path $package 'defaults.env') -Destination (Join-Path $script:Dir 'defaults.env') -Force

    # Vacio y protegido antes de escribir los secretos.
    [IO.File]::WriteAllText($script:EnvFile, '')
    Protect-File $script:EnvFile
    $values = [ordered]@{
        XB_PROJECT = $Project; IMAGE_PREFIX = $prefix; APP_VERSION = $version; APP_PORT = $Port
        INSTALLATION_NAME = $InstallationName
        MYSQL_ROOT_PASSWORD = (New-Secret); MYSQL_DATABASE = 'shipments'; MYSQL_USER = 'border'; MYSQL_PASSWORD = (New-Secret)
        JWT_SECRET_KEY = (New-Secret); FERNET_KEY = (New-Secret -Padded)
    }
    foreach ($key in $aws.Values.Keys) { $values[$key] = $aws.Values[$key] }
    Set-EnvValues $script:EnvFile $values
    Add-MissingSettings

    Invoke-Docker @('volume', 'create', "${Project}_mysql_data") -Quiet | Out-Null
    Initialize-XmlFolder

    Compose-OrFail @('up', '-d', 'mysql', 'backend') 'No se pudo iniciar. Revisa Docker Desktop.'
    if (-not (Wait-Healthy 'backend')) { Fail 'El sistema no arranco. Revisa: docker logs' }
    Compose-OrFail @('up', '-d', 'frontend') "No se pudo iniciar la pagina. Revisa que el puerto $Port este libre."
    if (-not (Wait-Healthy 'frontend' 60)) { Fail 'La pagina no arranco.' }

    Set-EnvValues $script:EnvFile @{ XML_DIR = './xml' }
    Set-WindowsIntegration

    $suffix = if ($Port -eq 80) { '' } else { ":$Port" }
    $lan = Get-LanAddress
    $url = "http://localhost$suffix"
    $https = $false
    if (-not $SkipHttps) {
        # Sin HTTPS el sistema funciona igual: un problema aqui no detiene la instalacion.
        try {
            $address = if ($lan) { $lan } else { '127.0.0.1' }
            Enable-Https $HttpsPort $env:COMPUTERNAME $address | Out-Null
            if ($PreviewSystemChanges) { Say "[vista previa] Confiar en certs\ca.crt y abrir TCP $HttpsPort en redes privadas" Cyan }
            else { Set-HttpsIntegration $HttpsPort }
            $https = $true
            $url = if ($HttpsPort -eq 443) { 'https://localhost' } else { "https://localhost:$HttpsPort" }
        } catch {
            Say "AVISO: no se activo HTTPS ($($_.Exception.Message)). El sistema quedo en HTTP; corrige y ejecuta enable-https.ps1" Yellow
        }
    }
    Say "`nXBorder $version instalado." Green
    Say "  En este equipo:       $url"
    if ($https) { Show-HttpsHelp $HttpsPort $address $Port }
    elseif ($lan) { Say "  Otros equipos (Wi-Fi): http://$lan$suffix" }
    Say "`nIMPORTANTE" Yellow
    Say '  1. Crea AHORA el primer administrador en /onetime: quien lo haga primero sera el administrador.'
    Say "  2. Copia $script:EnvFile a un lugar seguro fuera de este equipo. Sin el, los respaldos no sirven completos."
    if (-not $NoBrowser) { Start-Process "$url/onetime" }
    exit 0
} catch {
    Say "`nERROR: $($_.Exception.Message)" Red
    exit 1
}
