param([Parameter(Mandatory=$true)][string]$Original)
$ErrorActionPreference = 'Stop'
if ([IntPtr]::Size -ne 4 -or [Environment]::Version.Major -ne 4) {throw 'CLR 4 x86'}
$Original = (Resolve-Path -LiteralPath $Original).Path
$tmp = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
[void][IO.Directory]::CreateDirectory($tmp)
Push-Location (Split-Path $PSScriptRoot)
try {
    $lab = Join-Path $tmp 'h02.lab'
    $rest = Join-Path $tmp 'rest.bin'
    python -m tools.patches aplicar $Original patches/PT-H02-lab.json $lab
    if ($LASTEXITCODE) {throw 'H02 apply'}
    python -m tools.patches reverter $lab patches/PT-H02-lab.json $rest
    if ($LASTEXITCODE) {throw 'H02 restore'}
    if ((Get-FileHash $Original).Hash -ne (Get-FileHash $rest).Hash) {throw 'H02 hash'}
    Add-Type -Path (Join-Path $PSScriptRoot 'h02_x86.cs')
    [H02Test]::Run([IO.File]::ReadAllBytes($Original),[IO.File]::ReadAllBytes($lab))
} finally {
    Pop-Location
    Remove-Item -LiteralPath $tmp -Recurse -Force
}
