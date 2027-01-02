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
    foreach($name in 'h01','p02','audit039') {
        $code += [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot ($name+'_x86.cs')))
    }
    Add-Type -ReferencedAssemblies System.Windows.Forms,System.Drawing,System -TypeDefinition $code
    $src=[IO.File]::ReadAllBytes($Original)
    $v=[IO.File]::ReadAllBytes($lab)
    [H02Test]::Compare039($src,$v)
    [H02Test]::Probe039($v)
    [H02Test]::RunP02($src,$v)
    $fixture=Join-Path $tmp 'replica.lab'
    python -m tools.audit039_lab $Original $lab $fixture
    if ($LASTEXITCODE) {throw 'Replica 039'}
    $f=[IO.File]::ReadAllBytes($fixture)
    [H02Test]::Effects039($f)
    [H02Test]::Click01($f)
    foreach($name in 'm02','m03'){
        Add-Type -Path (Join-Path $PSScriptRoot ($name+'_x86.cs'))
        $rows=[IO.File]::ReadAllLines((Resolve-Path ('matriz/'+$name+'.csv')).Path)
        if($name -eq 'm02'){[M02Test]::Run($src,$v,$rows)}else{[M03Test]::Run($src,$v,$rows)}
    }
    Add-Type -ReferencedAssemblies System.Windows.Forms,System.Drawing,System -Path (Join-Path $PSScriptRoot 'm05_x86.cs')
    [M05Test]::Run($src,$v)
    Add-Type -Path (Join-Path $PSScriptRoot 'm01_x86.cs')
    $flags=[Reflection.BindingFlags]'NonPublic,Static'
    $module=[Reflection.Assembly]::Load($v).ManifestModule
    [M01Test].GetField('m',$flags).SetValue($null,$module)
    $reader=[Activator]::CreateInstance($module.ResolveMethod(0x06000581).DeclaringType,$true)
    $idle=[Diagnostics.Process]::GetProcessById(0)
    try {
        $all=[IO.File]::ReadAllLines((Resolve-Path 'matriz/m01.csv').Path)
        [M01Test].GetMethod('Denied',$flags).Invoke($null,[object[]]@($all,$idle,$reader))
    } finally {$idle.Dispose()}
    Write-Output 'AUD039_OK'
} finally {
    Pop-Location
    Remove-Item -LiteralPath $tmp -Recurse -Force
}
