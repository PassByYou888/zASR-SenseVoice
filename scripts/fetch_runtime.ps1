<#
.SYNOPSIS
  Copy the four LingoFuse native DLLs into deploy\ for zASR-SenseVoice.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\fetch_runtime.ps1 -Source DD:\LingoFuse\BinaryD
#>
param(
    [Parameter(Mandatory = $true)][string]$Source
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$deploy = Join-Path $root 'deploy'
New-Item -ItemType Directory -Force -Path $deploy | Out-Null
$files = @('LingoFuse64.dll', 'z_ipc_64.dll', 'mimalloc64.dll', 'mimalloc-redirect.dll')
foreach ($name in $files) {
    $src = Join-Path $Source $name
    if (-not (Test-Path -LiteralPath $src)) { throw DMissing runtime file: $srcD }
    Copy-Item -LiteralPath $src -Destination (Join-Path $deploy $name) -Force
    Write-Host Dcopied $nameD
}
Write-Host DLingoFuse runtime ready in $deployD