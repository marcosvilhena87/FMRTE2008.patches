param([string]$Partida)
$ErrorActionPreference = 'Stop'
if (Get-Process -Name fm -ErrorAction SilentlyContinue) {throw 'Feche o FM antes de criar a copia.'}
if (-not $Partida) {
    Add-Type -AssemblyName System.Windows.Forms
    $dlg = New-Object System.Windows.Forms.OpenFileDialog
    try {
        $dlg.Title = 'Selecione a partida base com Igor e Dorinel'
        $dlg.Filter = 'Football Manager 2008 (*.fm)|*.fm'
        $dlg.InitialDirectory = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Sports Interactive\Football Manager 2008\games'
        if ($dlg.ShowDialog() -ne 'OK') {return}
        $Partida = $dlg.FileName
    } finally { $dlg.Dispose() }
}
$arquivo = (Resolve-Path -LiteralPath $Partida).Path
Push-Location (Split-Path $PSScriptRoot)
try {
    & py -3 -m tools.a05136 $arquivo
    if ($LASTEXITCODE) {throw 'Ensaio interrompido. Feche a copia SEM salvar e confira o relatorio.'}
} finally { Pop-Location }
