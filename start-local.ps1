param(
    [switch]$Preview
)

$ErrorActionPreference = 'Stop'

$appDir = Join-Path $PSScriptRoot 'app'
if (-not (Test-Path $appDir)) {
    Write-Error "App directory not found: $appDir"
    exit 1
}

Push-Location $appDir
try {
    if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
        Write-Error 'npm was not found on PATH. Please install Node.js (which includes npm) and try again.'
        exit 1
    }

    if (-not (Test-Path (Join-Path $appDir 'node_modules'))) {
        Write-Host 'Installing dependencies...' -ForegroundColor Cyan
        npm install
        if ($LASTEXITCODE -ne 0) {
            exit $LASTEXITCODE
        }
    }

    if ($Preview) {
        Write-Host 'Building production bundle...' -ForegroundColor Cyan
        npm run build
        if ($LASTEXITCODE -ne 0) {
            exit $LASTEXITCODE
        }

        Write-Host 'Starting local preview server...' -ForegroundColor Green
        npm run preview -- --open
    }
    else {
        Write-Host 'Starting local dev server...' -ForegroundColor Green
        npm run dev -- --open
    }
}
finally {
    Pop-Location
}
