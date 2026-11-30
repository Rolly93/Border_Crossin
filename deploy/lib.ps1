# Funciones comunes de instalacion, actualizacion y respaldo (Windows PowerShell 5.1).
# Texto sin acentos a proposito: 5.1 lee mal los .ps1 UTF-8 sin BOM.
$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

$script:PackageFiles = 'docker-compose.prod.yml', 'docker-compose.base.yml', 'db.sh', 'lib.ps1', 'install.ps1',
    'update.ps1', 'backup.ps1', 'restore.ps1', 'configure-aws.ps1', 'README.md'

function Say([string]$Text, [string]$Color = 'Gray') { Write-Host $Text -ForegroundColor $Color }
function Fail([string]$Text) { throw $Text }

function Use-Install([string]$Dir) {
    $script:Dir = [IO.Path]::GetFullPath($Dir)
    $script:EnvFile = Join-Path $script:Dir '.env.production'
    $script:Backups = Join-Path $script:Dir 'backups'
}

# --- Docker -----------------------------------------------------------------
# 5.1 convierte stderr de programas en errores: se baja la preferencia solo aqui.
function Invoke-Docker([string[]]$Arguments, [switch]$Quiet) {
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        if ($Quiet) { $output = & docker @Arguments 2>$null } else { $output = & docker @Arguments }
        $script:DockerCode = $LASTEXITCODE
    } finally { $ErrorActionPreference = $previous }
    return $output
}

function Test-Docker {
    if (-not (Get-Command docker -ErrorAction SilentlyContinue)) { Fail 'Docker Desktop no esta instalado.' }
    Invoke-Docker @('version', '--format', '{{.Server.Version}}') -Quiet | Out-Null
    if ($script:DockerCode -ne 0) { Fail 'Docker Desktop no esta iniciado. Abrelo, espera a que arranque y vuelve a intentar.' }
}

function Invoke-Compose([string[]]$Arguments, [switch]$Quiet) {
    $project = (Read-EnvFile $script:EnvFile)['XB_PROJECT']
    if (-not $project) { Fail "Falta XB_PROJECT en $script:EnvFile" }
    $all = @('compose', '-p', $project, '--env-file', $script:EnvFile, '-f', (Join-Path $script:Dir 'docker-compose.prod.yml')) + $Arguments
    return Invoke-Docker $all -Quiet:$Quiet
}

function Compose-OrFail([string[]]$Arguments, [string]$Message) {
    Invoke-Compose $Arguments | Out-Host
    if ($script:DockerCode -ne 0) { Fail $Message }
}

function Wait-Healthy([string]$Service, [int]$Seconds = 180) {
    $limit = (Get-Date).AddSeconds($Seconds)
    while ((Get-Date) -lt $limit) {
        $id = Invoke-Compose @('ps', '-a', '-q', $Service) -Quiet | Select-Object -First 1
        if ($id) {
            $state = Invoke-Docker @('inspect', '-f', '{{.State.Health.Status}} {{.RestartCount}}', $id) -Quiet
            if ("$state" -like 'healthy*') { return $true }
            # Se reinicia una y otra vez: no va a arrancar.
            if ([int](("$state" -split ' ')[-1]) -ge 4) { return $false }
        }
        Start-Sleep -Seconds 2
    }
    return $false
}

function Test-Volume([string]$Name) {
    Invoke-Docker @('volume', 'inspect', $Name) -Quiet | Out-Null
    return $script:DockerCode -eq 0
}

function Get-Image([string]$Prefix, [string]$Version) {
    foreach ($part in 'backend', 'frontend') {
        Invoke-Docker @('pull', '-q', "$Prefix-${part}:$Version") | Out-Host
        if ($script:DockerCode -ne 0) { return $false }
    }
    return $true
}

# La etiqueta 'stable' solo sirve para saber cual es la mas nueva; se instala la version exacta.
function Get-NewestVersion([string]$Prefix) {
    Invoke-Docker @('pull', '-q', "$Prefix-backend:stable") -Quiet | Out-Null
    if ($script:DockerCode -ne 0) { return $null }
    $info = (Invoke-Docker @('image', 'inspect', "$Prefix-backend:stable") -Quiet) -join "`n" | ConvertFrom-Json
    return @($info)[0].Config.Labels.'org.opencontainers.image.version'
}

function Connect-Registry([string]$Prefix) {
    $registry = ($Prefix -split '/')[0]
    $user = Read-Host "Usuario del registro ($registry)"
    $token = ConvertFrom-Secure (Read-Host 'Token de solo lectura' -AsSecureString)
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try { $token | & docker login $registry -u $user --password-stdin | Out-Host; $code = $LASTEXITCODE }
    finally { $ErrorActionPreference = $previous; $token = $null }
    if ($code -ne 0) { Fail 'No se pudo entrar al registro de imagenes.' }
}

# --- .env.production ---------------------------------------------------------
function Read-EnvFile([string]$Path) {
    $values = [ordered]@{}
    if (Test-Path -LiteralPath $Path) {
        foreach ($line in [IO.File]::ReadAllLines($Path)) {
            if ($line -match '^\s*([A-Za-z_][A-Za-z0-9_]*)=(.*)$') { $values[$Matches[1]] = $Matches[2].Trim() }
        }
    }
    return $values
}

# Cambia solo esas claves; el resto del archivo queda igual. Reemplazo atomico.
function Set-EnvValues([string]$Path, [Collections.IDictionary]$Values) {
    $lines = New-Object Collections.Generic.List[string]
    if (Test-Path -LiteralPath $Path) { $lines.AddRange([string[]][IO.File]::ReadAllLines($Path)) }
    foreach ($key in $Values.Keys) {
        $entry = "$key=$($Values[$key])"
        $index = -1
        for ($i = 0; $i -lt $lines.Count; $i++) { if ($lines[$i] -match "^\s*$key=") { $index = $i } }
        if ($index -ge 0) { $lines[$index] = $entry } else { $lines.Add($entry) }
    }
    $temp = "$Path.tmp"
    [IO.File]::WriteAllText($temp, (($lines -join "`n") + "`n"), (New-Object Text.UTF8Encoding $false))
    if (Test-Path -LiteralPath $Path) {
        # Replace conserva los permisos del archivo original.
        [IO.File]::Replace($temp, $Path, [NullString]::Value)
    } else { [IO.File]::Move($temp, $Path) }
}

# Agrega las opciones nuevas de una version; nunca cambia las que ya existen.
function Add-MissingSettings {
    $current = Read-EnvFile $script:EnvFile
    $missing = [ordered]@{}
    $known = [ordered]@{ LOGIN_RATE_LIMIT = '30/minute'; ENDPOINT_AWS = ''; APIKEY_AWS = ''; ALERT_WHATSAPP_ENABLED = 'false'; ALERT_EMAILS = '' }
    foreach ($key in $known.Keys) { if (-not $current.Contains($key)) { $missing[$key] = $known[$key] } }
    if ($missing.Count) { Set-EnvValues $script:EnvFile $missing }
}

function Protect-File([string]$Path) {
    $me = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
    # SIDs: Administradores y SYSTEM (los nombres cambian segun el idioma de Windows).
    & icacls $Path /inheritance:r /grant:r '*S-1-5-32-544:F' '*S-1-5-18:F' "*${me}:F" | Out-Null
    if ($LASTEXITCODE -ne 0) { Fail "No se pudieron limitar los permisos de $Path" }
}

function New-Secret([switch]$Padded) {
    $bytes = New-Object byte[] 32
    $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    $text = [Convert]::ToBase64String($bytes).Replace('+', '-').Replace('/', '_')
    if ($Padded) { return $text }  # formato de Fernet
    return $text.TrimEnd('=')
}

function ConvertFrom-Secure([Security.SecureString]$Secure) {
    if ($null -eq $Secure) { return '' }
    $pointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Secure)
    try { return [Runtime.InteropServices.Marshal]::PtrToStringBSTR($pointer).Trim() }
    finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pointer) }
}

# --- AWS ----------------------------------------------------------------------
# Pregunta a la Lambda que servicios tiene la llave. No envia correos ni mensajes.
function Get-AwsServices([string]$Url, [string]$Key) {
    try {
        $reply = Invoke-RestMethod -Uri $Url -Method Post -TimeoutSec 15 -Headers @{ 'x-api-key' = $Key } -ContentType 'application/json' -Body '{"action":"services"}'
        if ($null -eq $reply.services) { return @{ Status = 'unknown'; Services = @() } }
        return @{ Status = 'ok'; Services = @($reply.services) }
    } catch {
        $code = 0
        if ($_.Exception.Response) { $code = [int]$_.Exception.Response.StatusCode }
        if ($code -eq 401 -or $code -eq 403) { return @{ Status = 'invalid'; Services = @() } }
        return @{ Status = 'unknown'; Services = @() }
    }
}

# Devuelve los valores para .env.production. Llave vacia = servicio no contratado.
function Resolve-AwsSettings([string]$Url, [string]$Key) {
    $off = [ordered]@{ ENDPOINT_AWS = ''; APIKEY_AWS = ''; ALERT_WHATSAPP_ENABLED = 'false' }
    if (-not $Key) { return @{ Status = 'skipped'; Values = $off } }
    if ($Key -notmatch '^[A-Za-z0-9_\-]{8,200}$') { return @{ Status = 'invalid'; Values = $off } }
    $result = Get-AwsServices $Url $Key
    if ($result.Status -eq 'invalid') { return @{ Status = 'invalid'; Values = $off } }
    $whatsapp = if ($result.Services -contains 'whatsapp') { 'true' } else { 'false' }
    return @{
        Status = $result.Status; Services = $result.Services
        Values = [ordered]@{ ENDPOINT_AWS = $Url; APIKEY_AWS = $Key; ALERT_WHATSAPP_ENABLED = $whatsapp }
    }
}

# Pregunta la llave (oculta). Enter = omitir. Una llave no valida se puede reintentar u omitir.
function Read-AwsSettings([string]$Url, [string]$Prompt) {
    while ($true) {
        $key = ConvertFrom-Secure (Read-Host $Prompt -AsSecureString)
        if ($key -and -not $Url) {
            $Url = (Read-Host 'URL https de la Lambda (Enter para omitir AWS)').Trim()
            if (-not $Url) { $key = '' }
        }
        if ($key -and $Url -notmatch '^https://[^\s/]+') { Say 'La URL debe empezar con https://' Yellow; $Url = ''; continue }
        $settings = Resolve-AwsSettings $Url $key
        $key = $null
        if ($settings.Status -ne 'invalid') { return $settings }
        Say 'La llave no es valida. Intenta otra vez, o presiona Enter para omitir.' Yellow
    }
}

function Show-AwsResult($Settings) {
    switch ($Settings.Status) {
        'skipped' { Say 'AWS omitido: el sistema funciona sin correos ni WhatsApp. Se puede agregar despues con configure-aws.ps1' Cyan }
        'ok' { Say "Llave valida. Servicios contratados: $($Settings.Services -join ', ')" Green }
        'unknown' { Say 'No se pudo comprobar la llave (sin conexion con la Lambda). Se guardo; WhatsApp queda apagado hasta ejecutar configure-aws.ps1' Yellow }
    }
}

# --- Base de datos --------------------------------------------------------------
function Invoke-Db([string]$Action) {
    # Finales de linea Unix aunque Windows los haya cambiado.
    $temp = Join-Path $env:TEMP ("xb-db-" + [Guid]::NewGuid().ToString('N') + '.sh')
    $text = [IO.File]::ReadAllText((Join-Path $script:Dir 'db.sh')).Replace("`r`n", "`n")
    [IO.File]::WriteAllText($temp, $text, (New-Object Text.UTF8Encoding $false))
    try {
        Invoke-Compose @('cp', $temp, 'mysql:/tmp/xb-db.sh') -Quiet | Out-Null
        if ($script:DockerCode -ne 0) { return $null }
        return Invoke-Compose @('exec', '-T', 'mysql', 'bash', '/tmp/xb-db.sh', $Action)
    } finally { Remove-Item -LiteralPath $temp -Force -ErrorAction SilentlyContinue }
}

# Devuelve la ruta de un respaldo comprobado, o lanza un error.
function New-Backup([string]$Label) {
    New-Item -ItemType Directory -Force -Path $script:Backups | Out-Null
    $tables = Invoke-Db 'backup'
    if ($script:DockerCode -ne 0) { Fail 'El respaldo fallo o esta incompleto.' }
    $file = Join-Path $script:Backups ("$Label-" + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.sql.gz')
    Invoke-Compose @('cp', 'mysql:/tmp/xb-backup.sql.gz', $file) -Quiet | Out-Null
    if ($script:DockerCode -ne 0 -or -not (Test-Path -LiteralPath $file) -or (Get-Item -LiteralPath $file).Length -lt 100) { Fail 'No se pudo copiar el respaldo.' }
    Protect-File $file
    Say "Respaldo comprobado ($tables tablas): $file" Green
    return $file
}

function Restore-Backup([string]$File) {
    Invoke-Compose @('cp', $File, 'mysql:/tmp/xb-restore.sql.gz') -Quiet | Out-Null
    if ($script:DockerCode -ne 0) { Fail 'No se pudo copiar el respaldo al contenedor.' }
    Invoke-Db 'restore' | Out-Host
    if ($script:DockerCode -ne 0) { Fail 'No se pudo restaurar el respaldo.' }
}

# Conserva los mas nuevos de cada tipo.
function Remove-OldBackups([string]$Label, [int]$Keep) {
    Get-ChildItem -LiteralPath $script:Backups -Filter "$Label-*.sql.gz" | Sort-Object Name -Descending | Select-Object -Skip $Keep | Remove-Item -Force
}

# --- Archivos del paquete -------------------------------------------------------
function Copy-Package([string]$From, [string]$To) {
    foreach ($name in $script:PackageFiles) {
        $source = Join-Path $From $name
        if (Test-Path -LiteralPath $source) { Copy-Item -LiteralPath $source -Destination (Join-Path $To $name) -Force }
    }
}

# En el repositorio los compose estan un nivel arriba; en el paquete, junto a los scripts.
function Find-Package([string]$ScriptRoot) {
    if (Test-Path -LiteralPath (Join-Path $ScriptRoot 'docker-compose.prod.yml')) { return $ScriptRoot }
    Fail 'Paquete incompleto: usa el zip que genera publish.ps1'
}

function Get-LanAddress {
    Get-NetIPConfiguration -ErrorAction SilentlyContinue |
        Where-Object { $_.IPv4DefaultGateway -and $_.NetAdapter.Status -eq 'Up' } |
        ForEach-Object { $_.IPv4Address.IPAddress } | Select-Object -First 1
}
