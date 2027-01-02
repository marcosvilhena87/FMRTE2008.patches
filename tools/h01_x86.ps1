param([Parameter(Mandatory=$true)][string]$Original)
$ErrorActionPreference = 'Stop'
if ([IntPtr]::Size -ne 4 -or [Environment]::Version.Major -ne 4) {throw 'CLR 4 x86'}
$Original = (Resolve-Path -LiteralPath $Original).Path
$tmp = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
[void][IO.Directory]::CreateDirectory($tmp)
Push-Location (Split-Path $PSScriptRoot)
try {
    $lab = Join-Path $tmp 'h01.lab'
    $rest = Join-Path $tmp 'rest.bin'
    python -m tools.patches aplicar $Original patches/PT-H01-lab.json $lab
    if ($LASTEXITCODE) {throw 'H01 apply'}
    python -m tools.patches reverter $lab patches/PT-H01-lab.json $rest
    if ($LASTEXITCODE) {throw 'H01 restore'}
    if ((Get-FileHash $Original).Hash -ne (Get-FileHash $rest).Hash) {throw 'H01 hash'}
    $code = (Get-Content -Raw (Join-Path $PSScriptRoot "h02_x86.cs")).Replace("public static class H02Test","public static partial class H02Test")
    Add-Type -TypeDefinition ($code + [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot "h01_x86.cs")))
    [H02Test]::Run01([IO.File]::ReadAllBytes($Original),[IO.File]::ReadAllBytes($lab))
} finally {
    Pop-Location
    Remove-Item -LiteralPath $tmp -Recurse -Force
}
