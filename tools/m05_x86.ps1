param([Parameter(Mandatory=$true)][string]$Original)
$ErrorActionPreference = 'Stop'
if ([IntPtr]::Size -ne 4 -or [Environment]::Version.Major -ne 4) {throw 'CLR 4 x86'}
$Original = (Resolve-Path -LiteralPath $Original).Path
$tmp = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
[void][IO.Directory]::CreateDirectory($tmp)
Push-Location (Split-Path $PSScriptRoot)
try {
    $lab = Join-Path $tmp 'm05.lab'
    $rest = Join-Path $tmp 'rest.bin'
    python -m tools.patches aplicar $Original patches/PT-M05-lab.json $lab
    if ($LASTEXITCODE) {throw 'M05 apply'}
    python -m tools.patches reverter $lab patches/PT-M05-lab.json $rest
    if ($LASTEXITCODE) {throw 'M05 restore'}
    if ((Get-FileHash $Original).Hash -ne (Get-FileHash $rest).Hash) {throw 'M05 hash'}
    Add-Type -ReferencedAssemblies System.Windows.Forms,System.Drawing,System -Path (Join-Path $PSScriptRoot 'm05_x86.cs')
    [M05Test]::Run([IO.File]::ReadAllBytes($Original),[IO.File]::ReadAllBytes($lab))
} finally {
    Pop-Location
    Remove-Item -LiteralPath $tmp -Recurse -Force
}
