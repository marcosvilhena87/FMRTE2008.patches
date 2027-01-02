param([Parameter(Mandatory=$true)][string]$Original)
$ErrorActionPreference = 'Stop'
if ([IntPtr]::Size -ne 4 -or [Environment]::Version.Major -ne 4) {throw 'CLR 4 x86'}
$Original = (Resolve-Path -LiteralPath $Original).Path
$tmp = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
[void][IO.Directory]::CreateDirectory($tmp)
Push-Location (Split-Path $PSScriptRoot)
try {
    $lab = Join-Path $tmp 'p02.lab'
    $rest = Join-Path $tmp 'rest.bin'
    python -m tools.patches aplicar $Original patches/PT-P02-lab.json $lab
    if ($LASTEXITCODE) {throw 'P02 apply'}
    python -m tools.patches reverter $lab patches/PT-P02-lab.json $rest
    if ($LASTEXITCODE) {throw 'P02 restore'}
    if ((Get-FileHash $Original).Hash -ne (Get-FileHash $rest).Hash) {throw 'P02 hash'}
    $code = (Get-Content -Raw (Join-Path $PSScriptRoot "h02_x86.cs")).Replace("public static class H02Test","public static partial class H02Test")
    Add-Type -TypeDefinition ($code + [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot "p02_x86.cs")))
    [H02Test]::RunP02([IO.File]::ReadAllBytes($Original),[IO.File]::ReadAllBytes($lab))
} finally {
    Pop-Location
    Remove-Item -LiteralPath $tmp -Recurse -Force
}
