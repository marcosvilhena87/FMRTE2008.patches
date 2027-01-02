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
    $plan = 'patches/PT-A05.2-lab.json'
    python -m tools.patches aplicar $Original $plan $lab
    if ($LASTEXITCODE) {throw 'Aplicação falhou'}
    python -m tools.patches reverter $lab $plan $rest
    if ($LASTEXITCODE) {throw 'Reversão falhou'}
    foreach ($file in @($Original,$lab,$rest)) {
        $hash = (Get-FileHash -LiteralPath $file).Hash
        $expected = 'E7BA25394EB1F69FC73814A4CBE198A45A5681670F7472A07D9BA9F2A0B3FB07'
        if ($file -eq $lab) {$expected = '39BA85B58E3DFCF9823BDD7E6302F7863EF29C5CBD12B1A7E8320297B2503D77'}
        if ($hash -ne $expected) {throw 'Hash divergente'}
        $asm = [Reflection.Assembly]::Load([IO.File]::ReadAllBytes($file))
        $method = $asm.ManifestModule.ResolveMethod(0x0600043D)
        $body = $method.GetMethodBody()
        if ($method.Name -ne 'btnClone_Click' -or $body.GetILAsByteArray().Length -ne 940 -or $body.ExceptionHandlingClauses.Count -ne 3) {throw 'RID divergente'}
        [Runtime.CompilerServices.RuntimeHelpers]::PrepareMethod($method.MethodHandle)
        if ($method.MethodHandle.GetFunctionPointer() -eq [IntPtr]::Zero) {throw 'JIT sem ponteiro'}
        Write-Output "JIT_OK RID=1085 x86 CLR=$([Environment]::Version) SHA256=$hash"
    }
    $fixture = Join-Path $dir 'replica.lab'
    python -c "from pathlib import Path;import sys;from tools.a052 import montar;Path(sys.argv[2]).write_bytes(montar(Path(sys.argv[1]).read_bytes(),True))" $Original $fixture
    if ($LASTEXITCODE) {throw 'Replica'}
    $bytes = [IO.File]::ReadAllBytes($fixture)
    if ([BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($bytes)).Replace('-','') -ne '758F41AB13B99EFE6DAB60142F6F3DC7B948D5BEE6E28B1F511C43810D3A6CDF') {throw 'Hash da replica'}
    $code = (Get-Content -Raw (Join-Path $PSScriptRoot 'a052_x86.cs')) + [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot 'a054_x86.cs'))
    $code += [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot 'a055_x86.cs'))
    $code += [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot 'a056_x86.cs'))
    $code += [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot 'a057_x86.cs'))
    $code += [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot 'a058_x86.cs'))
    $code += [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot 'a059_x86.cs'))
    $code += [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot 'a0510_x86.cs'))
    $code += [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot 'a0511_x86.cs'))
    $code += [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot 'a0512_x86.cs'))
    $code += [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot 'a05132_x86.cs'))
    $code += [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot 'a05133_x86.cs'))
    $code += [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot 'a05134_x86.cs'))
    $code += [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot 'a05135_x86.cs'))
    $code += [Environment]::NewLine + (Get-Content -Raw (Join-Path $PSScriptRoot 'a05_integrado_x86.cs'))
    Add-Type -TypeDefinition $code -ReferencedAssemblies System.Windows.Forms,System.Drawing,System
    $v17 = Join-Path $dir 'v17.lab'
    $control = Join-Path $dir 'mutante17.lab'
    python -m tools.patches aplicar $Original patches/PT-M03-A05-lab.json $v17
    if ($LASTEXITCODE) {throw 'Piloto 034'}
    python -c "from pathlib import Path;import sys;from tools.a05_integrado_lab import replica;b=Path(sys.argv[1]).read_bytes();Path(sys.argv[2]).write_bytes(replica(b));Path(sys.argv[3]).write_bytes(replica(b,True))" $Original $fixture $control
    if ($LASTEXITCODE) {throw 'Replica 034'}
    [Auditoria052]::Run034([IO.File]::ReadAllBytes($v17),[IO.File]::ReadAllBytes($fixture),[IO.File]::ReadAllBytes($control))
    [Auditoria052]::Run($bytes,$false)
    $lab7 = Join-Path $dir 'v7.lab'
    python -m tools.patches aplicar $Original patches/PT-A05.3-lab.json $lab7
    if ($LASTEXITCODE) {throw 'v7'}
    $m = [Reflection.Assembly]::Load([IO.File]::ReadAllBytes($lab7)).ManifestModule.ResolveMethod(0x0600043D)
    [Runtime.CompilerServices.RuntimeHelpers]::PrepareMethod($m.MethodHandle)
    if ($m.MethodHandle.GetFunctionPointer() -eq [IntPtr]::Zero) {throw 'JIT v7'}
    Write-Output 'JIT_OK RID=1085 x86 v7'
    python -c "from pathlib import Path;import sys;from tools.a053 import montar;Path(sys.argv[2]).write_bytes(montar(Path(sys.argv[1]).read_bytes(),True))" $Original $fixture
    if ($LASTEXITCODE) {throw 'Replica v7'}
    $bytes = [IO.File]::ReadAllBytes($fixture)
    if ([BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($bytes)).Replace('-','') -ne '80DB40EFAED1085B948333A96D20B6ED291EE8A7BF0965BE655EE3A08F7C2B1D') {throw 'Hash v7'}
    $v17 = Join-Path $dir 'v17.lab'
    $control = Join-Path $dir 'mutante17.lab'
    python -m tools.patches aplicar $Original patches/PT-M03-A05-lab.json $v17
    if ($LASTEXITCODE) {throw 'Piloto 034'}
    python -c "from pathlib import Path;import sys;from tools.a05_integrado_lab import replica;b=Path(sys.argv[1]).read_bytes();Path(sys.argv[2]).write_bytes(replica(b));Path(sys.argv[3]).write_bytes(replica(b,True))" $Original $fixture $control
    if ($LASTEXITCODE) {throw 'Replica 034'}
    [Auditoria052]::Run034([IO.File]::ReadAllBytes($v17),[IO.File]::ReadAllBytes($fixture),[IO.File]::ReadAllBytes($control))
    [Auditoria052]::Run($bytes,$true)
    $seq = Join-Path $dir 'sequencia.lab'
    $control = Join-Path $dir 'controle.lab'
    python -c "from pathlib import Path;import sys;from tools.a054 import replica,controle,sequencia;b=Path(sys.argv[1]).read_bytes();Path(sys.argv[2]).write_bytes(replica(b));Path(sys.argv[3]).write_bytes(controle(b));Path(sys.argv[4]).write_bytes(sequencia(b))" $Original $fixture $control $seq
    if ($LASTEXITCODE) {throw 'Replica 054'}
    [Auditoria052]::Run054([IO.File]::ReadAllBytes($fixture),[IO.File]::ReadAllBytes($control),[IO.File]::ReadAllBytes($seq))
    python -c "from pathlib import Path;import sys;from tools.a055 import imagem;Path(sys.argv[2]).write_bytes(imagem(Path(sys.argv[1]).read_bytes()))" $Original $fixture
    if ($LASTEXITCODE) {throw 'Replica 055'}
    [Auditoria052]::Run055([IO.File]::ReadAllBytes($fixture))
    $pilot8 = Join-Path $dir 'v8.lab'
    python -m tools.patches aplicar $Original patches/PT-A05.4-lab.json $pilot8
    if ($LASTEXITCODE) {throw 'Piloto 056'}
    python -c "from pathlib import Path;import sys;from tools.a056_lab import replica;Path(sys.argv[2]).write_bytes(replica(Path(sys.argv[1]).read_bytes()))" $Original $fixture
    if ($LASTEXITCODE) {throw 'Replica 056'}
    [Auditoria052]::Run056([IO.File]::ReadAllBytes($pilot8),[IO.File]::ReadAllBytes($fixture))
    $pilot9 = Join-Path $dir 'v9.lab'
    python -m tools.patches aplicar $Original patches/PT-A05.5-lab.json $pilot9
    if ($LASTEXITCODE) {throw 'Piloto 057'}
    python -c "from pathlib import Path;import sys;from tools.a057_lab import replica;Path(sys.argv[2]).write_bytes(replica(Path(sys.argv[1]).read_bytes()))" $Original $fixture
    if ($LASTEXITCODE) {throw 'Replica 057'}
    $values = Join-Path $dir 'values.lab'
    python -c "from pathlib import Path;import sys;from tools.a057_lab import replica;Path(sys.argv[2]).write_bytes(replica(Path(sys.argv[1]).read_bytes(),True))" $Original $values
    if ($LASTEXITCODE) {throw 'Valores 057'}
    [Auditoria052]::Run057([IO.File]::ReadAllBytes($pilot9),[IO.File]::ReadAllBytes($fixture),[IO.File]::ReadAllBytes($values))
    $lab10 = Join-Path $dir 'v10.lab'
    python -m tools.patches aplicar $Original patches/PT-A06-peso-lab.json $lab10
    if ($LASTEXITCODE) {throw 'Replica 058'}
    [Auditoria052]::Run058([IO.File]::ReadAllBytes($lab10))
    $lab11 = Join-Path $dir 'v11.lab'
    python -m tools.patches aplicar $Original patches/PT-A06-lote-lab.json $lab11
    if ($LASTEXITCODE) {throw 'Replica 059'}
    [Auditoria052]::Run059([IO.File]::ReadAllBytes($lab11))
    $lab12 = Join-Path $dir 'v12.lab'
    python -m tools.patches aplicar $Original patches/PT-A06-perfil-lab.json $lab12
    if ($LASTEXITCODE) {throw 'Replica 0510'}
    [Auditoria052]::Run0510([IO.File]::ReadAllBytes($lab12))
    $lab13 = Join-Path $dir 'v13.lab'
    python -m tools.patches aplicar $Original patches/PT-A06-click-lab.json $lab13
    if ($LASTEXITCODE) {throw 'Replica 0511'}
    [Auditoria052]::Run0511([IO.File]::ReadAllBytes($lab13))
    [Auditoria052]::Run0512([IO.File]::ReadAllBytes($lab13),[IO.File]::ReadAllBytes($values),[IO.File]::ReadAllLines((Resolve-Path 'matriz/clone-idiomas.tsv').Path),[IO.File]::ReadAllLines((Resolve-Path 'matriz/clone-100.csv').Path))
    python -c "import sys,runpy;sys.path.insert(0,'tests');runpy.run_module('test_a05134',run_name='__main__')" $dir montar
    if ($LASTEXITCODE) {throw 'Banco 05134'}
    [Auditoria052]::Run05134([IO.File]::ReadAllBytes($Original),$dir)
    [Auditoria052]::Run05135([IO.File]::ReadAllBytes($Original))
    python -c "import sys,runpy;sys.path.insert(0,'tests');runpy.run_module('test_a05134',run_name='__main__')" $dir conferir
    if ($LASTEXITCODE) {throw 'Verificacao 05134'}
} finally {
    Pop-Location
    Remove-Item -LiteralPath $dir -Recurse -Force
}
