# Install sci-paper-authoring into the DeepSeek Harness skills directory.
param(
    [string]$Dest = "$env:USERPROFILE\.dsh\skills\sci-paper-authoring"
)

$ErrorActionPreference = "Stop"
$Src = $PSScriptRoot

New-Item -ItemType Directory -Force -Path $Dest | Out-Null

Get-ChildItem -Path $Src -Force |
    Where-Object { $_.Name -notin @(".git", "__pycache__", "reports") } |
    ForEach-Object {
        Copy-Item -Path $_.FullName -Destination $Dest -Recurse -Force
    }

Write-Host "installed -> $Dest"
Write-Host "verify  : Test-Path `"$Dest\SKILL.md`""
Write-Host "test    : python `"$Dest\tests\run_tests.py`""
