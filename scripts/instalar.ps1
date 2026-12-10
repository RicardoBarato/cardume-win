<#
.SYNOPSIS
  Liga o codigo do Cardume a pasta de dados do MetaTrader 5 (via junctions).

.DESCRIPTION
  Cria:
    <PastaDados>\MQL5\Experts\Cardume  -> <repo>\mql5\MQL5\Experts\Cardume
    <PastaDados>\MQL5\Include\Cardume  -> <repo>\mql5\MQL5\Include\Cardume
    <PastaDados>\MQL5\Scripts\Cardume  -> <repo>\mql5\MQL5\Scripts\Cardume
  Junctions nao exigem administrador. Um "git pull" passa a atualizar o MT5.
  Sem -PastaDados, lista as pastas de dados encontradas.

  No MT5: Arquivo -> Abrir pasta de dados, para descobrir a pasta certa.

.EXAMPLE
  .\scripts\instalar.ps1 -PastaDados "$env:APPDATA\MetaQuotes\Terminal\<ID>"
  .\scripts\instalar.ps1 -PastaDados "..." -Remover
  .\scripts\instalar.ps1 -PastaDados "D:\MT5"     # MT5 portatil: a pasta de dados e a de instalacao
#>
param(
  [string]$PastaDados = "",
  [switch]$Remover
)
$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent $PSScriptRoot

if (-not $PastaDados) {
  Write-Host "Pastas de dados do MT5 encontradas:`n"
  Get-ChildItem "$env:APPDATA\MetaQuotes\Terminal" -Directory -ErrorAction SilentlyContinue |
    Where-Object { Test-Path (Join-Path $_.FullName "MQL5") } | ForEach-Object {
      $orig = Join-Path $_.FullName "origin.txt"
      $de = if (Test-Path $orig) { Get-Content $orig -Encoding Unicode } else { "?" }
      Write-Host ("  {0}`n     instalacao: {1}" -f $_.FullName, $de)
    }
  Write-Host "`nRode de novo com -PastaDados `"<pasta>`"."
  exit 0
}

$mql5 = Join-Path $PastaDados "MQL5"
if (-not (Test-Path $mql5)) { throw "Nao achei a pasta MQL5 em '$PastaDados'. Use Arquivo -> Abrir pasta de dados no MT5." }

$links = @(
  @{ Link = Join-Path $mql5 "Experts\Cardume"; Alvo = Join-Path $raiz "mql5\MQL5\Experts\Cardume" },
  @{ Link = Join-Path $mql5 "Include\Cardume"; Alvo = Join-Path $raiz "mql5\MQL5\Include\Cardume" },
  @{ Link = Join-Path $mql5 "Scripts\Cardume"; Alvo = Join-Path $raiz "mql5\MQL5\Scripts\Cardume" }
)

foreach ($l in $links) {
  $existe = Get-Item -LiteralPath $l.Link -ErrorAction SilentlyContinue
  if ($existe) {
    if ($existe.LinkType -eq "Junction") {
      (Get-Item -LiteralPath $l.Link).Delete()   # remove so o link, nunca o conteudo
      Write-Host "Removido link antigo: $($l.Link)"
    } else {
      throw "Ja existe uma pasta real em '$($l.Link)'. Renomeie/mova antes (nao vou apagar seus arquivos)."
    }
  }
  if (-not $Remover) {
    New-Item -ItemType Junction -Path $l.Link -Target $l.Alvo | Out-Null
    Write-Host "Ligado: $($l.Link) -> $($l.Alvo)"
  }
}
if (-not $Remover) {
  Write-Host "`nPronto. Compile com .\scripts\compilar.ps1 ou pelo MetaEditor (F7)."
}
