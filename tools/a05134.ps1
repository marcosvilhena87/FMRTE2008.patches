$ErrorActionPreference = 'Stop'
$processos = @(Get-Process -Name fm -ErrorAction SilentlyContinue)
if ($processos.Count -ne 1) { throw 'Abra uma unica instancia do FM 52395 com a partida pausada.' }
$pasta = Join-Path (Split-Path $PSScriptRoot) 'json'
[void][IO.Directory]::CreateDirectory($pasta)
$destino = Join-Path $pasta ('A06-02134-' + [guid]::NewGuid().ToString('N').Substring(0,12) + '.json')
Push-Location (Split-Path $PSScriptRoot)
try {
    & py -3 -m tools.a05134 $processos[0].Id $destino
    if ($LASTEXITCODE -ne 0) { throw 'Coleta recusada. Confira a mensagem acima.' }
    Write-Output $destino
} finally {
    Pop-Location
}
