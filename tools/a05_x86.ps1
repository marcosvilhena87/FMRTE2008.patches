param([Parameter(Mandatory=$true)][string]$Original)
$ErrorActionPreference = 'Stop'
if ([IntPtr]::Size -ne 4 -or [Environment]::Version.Major -ne 4) {throw 'Requer CLR 4 x86'}
$Original = (Resolve-Path -LiteralPath $Original).Path
$dir = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $dir | Out-Null
Push-Location (Split-Path $PSScriptRoot)
try {
    $lab = Join-Path $dir 'a05.lab'
    $rest = Join-Path $dir 'original.rest'
    $plan = 'patches/PT-A05-lab.json'
    python -m tools.patches aplicar $Original $plan $lab
    if ($LASTEXITCODE) {throw 'Aplicação falhou'}
    python -m tools.patches reverter $lab $plan $rest
    if ($LASTEXITCODE) {throw 'Reversão falhou'}
    foreach ($file in @($Original,$lab,$rest)) {
        $hash = (Get-FileHash -LiteralPath $file).Hash
        $expected = 'E7BA25394EB1F69FC73814A4CBE198A45A5681670F7472A07D9BA9F2A0B3FB07'
        if ($file -eq $lab) {$expected = '854ABA4F34F111A3AB3BC52F7501C7B5F359336CA55EEB33A49B7F3282262D7E'}
        if ($hash -ne $expected) {throw 'Hash divergente'}
        $asm = [Reflection.Assembly]::Load([IO.File]::ReadAllBytes($file))
        $method = $asm.ManifestModule.ResolveMethod(0x0600043D)
        $body = $method.GetMethodBody()
        if ($method.Name -ne 'btnClone_Click' -or $body.GetILAsByteArray().Length -ne 940 -or $body.ExceptionHandlingClauses.Count -ne 3) {throw 'RID divergente'}
        [Runtime.CompilerServices.RuntimeHelpers]::PrepareMethod($method.MethodHandle)
        if ($method.MethodHandle.GetFunctionPointer() -eq [IntPtr]::Zero) {throw 'JIT sem ponteiro'}
        Write-Output "JIT_OK RID=1085 x86 CLR=$([Environment]::Version) SHA256=$hash"
    }
} finally {
    Pop-Location
    Remove-Item -LiteralPath $dir -Recurse -Force
}
