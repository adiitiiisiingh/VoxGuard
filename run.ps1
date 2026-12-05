
$ErrorActionPreference = "Stop"

$ProjectRoot = $PSScriptRoot
$env:PYTHONPATH = Join-Path $ProjectRoot "src"

Write-Host ""
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "       VOXGUARD AUDIT RUNNER"
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/2] Running sample call audits..." -ForegroundColor Yellow

python -m voxguard.run `
    --input (Join-Path $ProjectRoot "data/sample_calls.json") `
    --db-path (Join-Path $ProjectRoot "voxguard.db")

if ($LASTEXITCODE -ne 0) {
    throw "VoxGuard audit execution failed."
}

Write-Host ""
Write-Host "[2/2] Audit completed successfully." -ForegroundColor Green
Write-Host "Dashboard command: python -m streamlit run dashboard/app.py"
Write-Host ""
