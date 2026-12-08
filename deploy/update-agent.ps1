<#
Agente de actualizaciones. Lo ejecuta una tarea programada cada 5 minutos (la registra install.ps1).
    1. Cada 6 horas busca la version publicada mas nueva y la anuncia a la aplicacion.
    2. Si un administrador confirmo la actualizacion en la aplicacion y ya es la hora, la instala
       con update.ps1 (respaldo, verificacion y regreso automatico si falla).
Se comunica con el backend por archivos en .\updates (ver backend/service/update_service.py).
Solo instala la version que el mismo encontro publicada; nunca ejecuta lo que diga un archivo.
#>
param(
    [string]$InstallDir,
    # Para probar: buscar version nueva sin esperar las 6 horas.
    [switch]$CheckNow
)
# Aqui y no en param(): PowerShell 5.1 puede dejar $PSScriptRoot vacio en los valores por defecto.
if (-not $InstallDir) { $InstallDir = $PSScriptRoot }
. (Join-Path $PSScriptRoot 'lib.ps1')

$CheckEvery = New-TimeSpan -Hours 6
$StuckAfter = New-TimeSpan -Hours 2

function Read-Json([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) { return $null }
    try { return ([IO.File]::ReadAllText($Path) | ConvertFrom-Json) } catch { return $null }
}

function Write-Json([string]$Path, $Data) {
    $temp = "$Path.tmp"
    [IO.File]::WriteAllText($temp, ($Data | ConvertTo-Json -Compress), (New-Object Text.UTF8Encoding $false))
    if (Test-Path -LiteralPath $Path) { [IO.File]::Replace($temp, $Path, [NullString]::Value) } else { [IO.File]::Move($temp, $Path) }
}

function Get-Stamp { return (Get-Date).ToString('yyyy-MM-ddTHH:mm:sszzz') }

function Write-AgentLog([string]$Text) {
    Add-Content -LiteralPath (Join-Path $script:Updates 'agent.log') -Value "$(Get-Stamp) $Text"
}

try {
    Use-Install $InstallDir
    if (-not (Test-Path -LiteralPath $script:EnvFile)) { exit 0 }
    $script:Updates = Join-Path $script:Dir 'updates'
    New-Item -ItemType Directory -Force -Path $script:Updates | Out-Null
    $settings = Read-EnvFile $script:EnvFile
    $current = $settings['APP_VERSION']
    $statusFile = Join-Path $script:Updates 'status.json'
    $availableFile = Join-Path $script:Updates 'available.json'
    $requestFile = Join-Path $script:Updates 'request.json'
    $stateFile = Join-Path $script:Updates 'agent.json'

    # Una actualizacion "en curso" cuyo proceso ya no existe (apagon, sesion cerrada, error del
    # agente) se da por fallida y se vuelve a levantar la version instalada.
    $status = Read-Json $statusFile
    if ($status -and $status.state -eq 'running') {
        $alive = $status.pid -and (Get-Process -Id ([int]$status.pid) -ErrorAction SilentlyContinue)
        $tooLong = $status.started_at -and ((Get-Date) - [DateTimeOffset]::Parse($status.started_at).LocalDateTime -gt $StuckAfter)
        if ($alive -and -not $tooLong) { exit 0 }
        if ($alive) { Stop-Process -Id ([int]$status.pid) -Force -ErrorAction SilentlyContinue }
        Test-Docker
        Invoke-Compose @('up', '-d') -Quiet | Out-Null
        $installed = (Read-EnvFile $script:EnvFile)['APP_VERSION']
        Write-AgentLog "Actualizacion a $($status.version) interrumpida; se levanto la version $installed"
        Write-Json $statusFile @{ state = 'failed'; version = $status.version; from = $status.from; started_at = $status.started_at; finished_at = (Get-Stamp); message = "Se interrumpio; el sistema sigue en la version $installed. Revisa C:\XBorder\updates\last-update.log" }
        exit 0
    }

    Test-Docker

    # --- 1. Buscar version nueva -------------------------------------------------------
    $state = Read-Json $stateFile
    $due = $CheckNow -or -not $state -or -not $state.last_check -or ((Get-Date) - [DateTimeOffset]::Parse($state.last_check).LocalDateTime -gt $CheckEvery)
    if ($due) {
        $newest = Get-NewestVersion $settings['IMAGE_PREFIX']
        Write-Json $stateFile @{ last_check = (Get-Stamp); newest = "$newest" }
        if ($newest -and $current -and ([version]$newest -gt [version]$current)) {
            $known = Read-Json $availableFile
            if (-not $known -or $known.version -ne $newest) { Write-AgentLog "Version nueva publicada: $newest (instalada $current)" }
            Write-Json $availableFile @{ version = $newest; current = $current; checked_at = (Get-Stamp) }
        } elseif ($newest) {
            Remove-Item -LiteralPath $availableFile -ErrorAction SilentlyContinue
        }
    }

    # --- 2. Instalar si un administrador lo pidio y ya es la hora ---------------------
    $request = Read-Json $requestFile
    if (-not $request) { exit 0 }
    $available = Read-Json $availableFile
    $valid = $available -and $request.version -and ($request.version -eq $available.version) -and ([version]$request.version -gt [version]$current)
    if (-not $valid) {
        Write-AgentLog "Solicitud descartada: la version pedida no es la disponible ($($request.version))"
        Remove-Item -LiteralPath $requestFile -ErrorAction SilentlyContinue
        exit 0
    }
    if ([DateTimeOffset]::Parse($request.at) -gt [DateTimeOffset]::Now) { exit 0 }

    $version = [string]$request.version
    Remove-Item -LiteralPath $requestFile
    Write-AgentLog "Instalando $version (pedido por $($request.requested_by))"
    $started = Get-Stamp
    $log = Join-Path $script:Updates 'last-update.log'
    $errLog = Join-Path $script:Updates 'last-update.err.log'
    # Proceso aparte con su salida a archivos: los avisos de Docker (stderr) no detienen al agente.
    $arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$(Join-Path $script:Dir 'update.ps1')`" -InstallDir `"$($script:Dir)`" -Version $version -Yes"
    $process = Start-Process -FilePath 'powershell.exe' -ArgumentList $arguments -WindowStyle Hidden -PassThru -RedirectStandardOutput $log -RedirectStandardError $errLog
    $null = $process.Handle  # sin esto PowerShell 5.1 pierde ExitCode
    Write-Json $statusFile @{ state = 'running'; version = $version; from = $current; started_at = $started; pid = $process.Id }
    $process.WaitForExit()
    $code = $process.ExitCode
    $installed = (Read-EnvFile $script:EnvFile)['APP_VERSION']
    $ok = ($code -eq 0) -and ($installed -eq $version)
    $lines = @(Get-Content -LiteralPath $log -ErrorAction SilentlyContinue | Where-Object { $_.Trim() }) | Select-Object -Last 3
    Write-Json $statusFile @{
        state = $(if ($ok) { 'ok' } else { 'failed' }); version = $version; from = $current
        started_at = $started; finished_at = (Get-Stamp); message = ($lines -join ' ')
    }
    if ($ok) { Remove-Item -LiteralPath $availableFile -ErrorAction SilentlyContinue }
    Write-AgentLog "Resultado: $(if ($ok) { 'ok' } else { "fallo (codigo $code)" }), version instalada $installed"
    exit 0
} catch {
    if ($script:Updates) { Write-AgentLog "ERROR: $($_.Exception.Message)" }
    exit 1
}
