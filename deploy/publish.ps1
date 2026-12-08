<#
Construye y publica una version, y genera el zip del instalador (en tu equipo, no en el servidor).
    powershell -ExecutionPolicy Bypass -File deploy\publish.ps1 -Version 1.0.0
    -NoPush  construye y genera el zip sin subir nada.
    GitHub Actions (.github/workflows/release.yml) lo ejecuta igual al publicar una etiqueta v1.2.3.
#>
param(
    [Parameter(Mandatory)][ValidatePattern('^\d+\.\d+\.\d+$')][string]$Version,
    [string]$ImagePrefix,
    [string]$Output,
    [string]$EndpointAws,
    [string]$SourceUrl,
    [switch]$NoPush,
    [switch]$SkipTests,
    [switch]$AllowDirty
)
. (Join-Path $PSScriptRoot 'lib.ps1')
$root = Split-Path $PSScriptRoot -Parent
if (-not $Output) { $Output = Join-Path $PSScriptRoot 'dist' }

function Docker-OrFail([string[]]$Arguments, [string]$Message) {
    Invoke-Docker $Arguments | Out-Host
    if ($script:DockerCode -ne 0) { Fail $Message }
}

try {
    $defaults = Read-EnvFile (Join-Path $PSScriptRoot 'defaults.env')
    if (-not $ImagePrefix) { $ImagePrefix = $defaults['IMAGE_PREFIX'] }
    if (-not $ImagePrefix) { Fail 'Falta IMAGE_PREFIX en deploy\defaults.env (p. ej. ghcr.io/tu-usuario/border_crossin)' }
    $local = $ImagePrefix -like 'localhost*'
    if (($SkipTests -or $AllowDirty) -and -not $local -and -not $NoPush) { Fail '-SkipTests y -AllowDirty solo se permiten con -NoPush o un registro local.' }
    Test-Docker

    if (-not $AllowDirty -and (& git -C $root status --porcelain)) { Fail 'Hay cambios sin guardar en git: la version publicada debe corresponder a un commit.' }

    if (-not $NoPush) {
        Invoke-Docker @('manifest', 'inspect', '--insecure', "$ImagePrefix-backend:$Version") -Quiet | Out-Null
        if ($script:DockerCode -eq 0) { Fail "La version $Version ya esta publicada; usa un numero nuevo." }
    }

    if (-not $SkipTests) {
        $e2e = @('compose', '-f', (Join-Path $root 'docker-compose.e2e.yml'))
        try {
            Docker-OrFail ($e2e + @('up', '-d', '--build', '--wait')) 'No se pudo levantar el entorno de pruebas.'
            Docker-OrFail ($e2e + @('run', '--rm', 'e2e')) 'Las pruebas fallaron: no se publica.'
        } finally { Invoke-Docker ($e2e + @('down', '-v')) -Quiet | Out-Null }
    }

    foreach ($part in @{ Name = 'backend'; Path = 'backend' }, @{ Name = 'frontend'; Path = 'Frontend' }) {
        $image = "$ImagePrefix-$($part.Name)"
        $build = @('build', '--build-arg', "APP_VERSION=$Version", '-t', "${image}:$Version")
        # Liga la imagen al repositorio (GHCR la muestra ahi y hereda sus permisos).
        if ($SourceUrl) { $build += @('--label', "org.opencontainers.image.source=$SourceUrl") }
        Docker-OrFail ($build + @((Join-Path $root $part.Path))) "No se pudo construir $image"
    }
    if (-not $NoPush) {
        foreach ($name in 'backend', 'frontend') { Docker-OrFail @('push', '-q', "$ImagePrefix-${name}:$Version") 'No se pudo publicar.' }
        # 'stable' al final y primero el frontend: si algo falla no anuncia una version incompleta.
        foreach ($name in 'frontend', 'backend') {
            Docker-OrFail @('tag', "$ImagePrefix-${name}:$Version", "$ImagePrefix-${name}:stable") 'No se pudo etiquetar.'
            Docker-OrFail @('push', '-q', "$ImagePrefix-${name}:stable") 'No se pudo publicar.'
        }
    }

    $stage = Join-Path ([IO.Path]::GetTempPath()) ('xborder-' + [Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $stage | Out-Null
    try {
        Copy-Package $PSScriptRoot $stage
        Copy-Package $root $stage
        # Copy-Package tambien tomaria el README del repositorio: se deja el del instalador.
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'README.md') -Destination (Join-Path $stage 'README.md') -Force
        $endpoint = $(if ($EndpointAws) { $EndpointAws } else { $defaults['ENDPOINT_AWS'] })
        [IO.File]::WriteAllText((Join-Path $stage 'defaults.env'), "IMAGE_PREFIX=$ImagePrefix`nENDPOINT_AWS=$endpoint`n")
        [IO.File]::WriteAllText((Join-Path $stage 'VERSION'), $Version)
        New-Item -ItemType Directory -Force -Path $Output | Out-Null
        $zip = Join-Path $Output "xborder-$Version.zip"
        Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $zip -Force
    } finally { Remove-Item -LiteralPath $stage -Recurse -Force }
    Say "Listo: $zip" Green
    if ($NoPush) { Say 'No se subio nada al registro (-NoPush).' Yellow }
    if (-not $EndpointAws -and -not $defaults['ENDPOINT_AWS']) { Say 'ENDPOINT_AWS esta vacio en defaults.env: el instalador pedira la URL si la empresa tiene llave.' Yellow }
    exit 0
} catch {
    Say "ERROR: $($_.Exception.Message)" Red
    exit 1
}
