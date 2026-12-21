# One line install for Windows:
#   irm https://raw.githubusercontent.com/NuRichter/venti-cursors/main/install.ps1 | iex

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$url = 'https://github.com/NuRichter/venti-cursors/releases/latest/download/Venti-Windows.zip'
$folder = Join-Path $env:LOCALAPPDATA 'Cursors\Venti-setup'

New-Item -ItemType Directory -Force $folder | Out-Null
Write-Host '  Downloading Venti (about 60 MB)...'
Invoke-WebRequest $url -OutFile "$folder\Venti-Windows.zip" -UseBasicParsing
Expand-Archive "$folder\Venti-Windows.zip" $folder -Force
Remove-Item "$folder\Venti-Windows.zip"
powershell -NoProfile -ExecutionPolicy Bypass -File "$folder\Venti-Windows\cursors\setup.ps1"
