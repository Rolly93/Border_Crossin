<#
Construye XBorder Desktop: un solo XBorder.exe (servidor + aplicacion + ventana) y latest.json.
    powershell -ExecutionPolicy Bypass -File deploy\build-desktop.ps1 -Version 1.0.0
Salida (deploy\dist): XBorder-<version>.exe y latest.json (version, url, sha256).
Sube los dos al release v<version> de GitHub y publicalo: los equipos instalados lo ven en 6 h.
    -Repo      dueno/repositorio de GitHub (por defecto el de 'git remote origin')
    -Python    python.exe para crear desktop\.venv si no existe (por defecto el lanzador 'py -3')
#>
param(
    [Parameter(Mandatory)][ValidatePattern('^\d+\.\d+\.\d+$')][string]$Version,
    [string]$Repo,
    [string]$EndpointAws,
    [string]$Output,
    [string]$Python
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$desktop = Join-Path $root 'desktop'
$build = Join-Path $desktop 'build'
if (-not $Output) { $Output = Join-Path $PSScriptRoot 'dist' }

function Invoke-Step([string]$Name, [scriptblock]$Block) {
    Write-Host "== $Name" -ForegroundColor Cyan
    & $Block
    if ($LASTEXITCODE -ne 0) { throw "Fallo: $Name (codigo $LASTEXITCODE)" }
}

try {
    if (-not $Repo) {
        $remote = (& git -C $root remote get-url origin) 2>$null
        if ($remote -match 'github\.com[:/](.+?)(\.git)?$') { $Repo = $Matches[1] }
    }
    if (-not $Repo) { throw 'No se pudo saber el repositorio de GitHub: usa -Repo dueno/repositorio' }
    if (-not $EndpointAws) {
        $defaults = Join-Path $PSScriptRoot 'defaults.env'
        if (Test-Path -LiteralPath $defaults) {
            $line = Get-Content -LiteralPath $defaults | Where-Object { $_ -match '^ENDPOINT_AWS=' } | Select-Object -First 1
            if ($line) { $EndpointAws = ($line -split '=', 2)[1].Trim() }
        }
    }

    $venvPython = Join-Path $desktop '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $venvPython)) {
        $venv = Join-Path $desktop '.venv'
        if ($Python) { Invoke-Step 'Entorno de Python (desktop\.venv)' { & $Python -m venv $venv } }
        else { Invoke-Step 'Entorno de Python (desktop\.venv)' { & py -3 -m venv $venv } }
    }
    Invoke-Step 'Dependencias' {
        & $venvPython -m pip install -q -r (Join-Path $desktop 'requirements.txt') -c (Join-Path $root 'backend\constraints.txt')
    }

    New-Item -ItemType Directory -Force -Path $build | Out-Null
    $download = "https://github.com/$Repo/releases/download/"
    $info = @(
        '# Generado por deploy/build-desktop.ps1. No editar.',
        "VERSION = '$Version'",
        "UPDATE_URL = 'https://github.com/$Repo/releases/latest/download/latest.json'",
        "DOWNLOAD_PREFIX = '$download'",
        "ENDPOINT_AWS = '$EndpointAws'"
    )
    [IO.File]::WriteAllText((Join-Path $build '_build_info.py'), ($info -join "`n") + "`n")
    Invoke-Step 'Icono' { & $venvPython (Join-Path $desktop 'icon.py') (Join-Path $build 'xborder.ico') }

    Push-Location (Join-Path $root 'Frontend')
    try {
        if (-not (Test-Path -LiteralPath 'node_modules')) { Invoke-Step 'npm ci' { & npm ci } }
        # Modo desktop: la API en la misma direccion que la pagina (ver Frontend\.env.desktop).
        Invoke-Step 'Frontend' { & npm run build -- --mode desktop }
    } finally { Pop-Location }

    Invoke-Step 'PyInstaller' {
        & $venvPython -m PyInstaller --noconfirm --clean (Join-Path $desktop 'xborder.spec') `
            --distpath (Join-Path $build 'out') --workpath (Join-Path $build 'work')
    }

    New-Item -ItemType Directory -Force -Path $Output | Out-Null
    $name = "XBorder-$Version.exe"
    $exe = Join-Path $Output $name
    Copy-Item -LiteralPath (Join-Path $build 'out\XBorder.exe') -Destination $exe -Force
    $sha = (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLower()
    $latest = @{ version = $Version; url = "$download" + "v$Version/$name"; sha256 = $sha } | ConvertTo-Json -Compress
    [IO.File]::WriteAllText((Join-Path $Output 'latest.json'), $latest)

    $size = [math]::Round((Get-Item -LiteralPath $exe).Length / 1MB, 1)
    Write-Host "Listo: $exe ($size MB)" -ForegroundColor Green
    Write-Host "      $(Join-Path $Output 'latest.json')" -ForegroundColor Green
    Write-Host "Sube los dos al release v$Version de github.com/$Repo y PUBLICALO (no borrador)." -ForegroundColor Yellow
    exit 0
} catch {
    Write-Host "ERROR: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
