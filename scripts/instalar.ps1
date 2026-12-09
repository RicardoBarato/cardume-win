<#
.SYNOPSIS
  Liga o codigo do Cardume a pasta de dados do MetaTrader 5 (via junctions).

.DESCRIPTION
  Cria:
    <PastaDados>\MQL5\Experts\Cardume  -> <repo>\mql5\MQL5\Experts\Cardume
    <PastaDados>\MQL5\Include\Cardume  -> <repo>\mql5\MQL5\Include\Cardume
  Junctions nao exigem administrador. Um "git pull" passa a atualizar o MT5.
  Sem -PastaDados, lista as pastas de dados encontradas.

  Com -DadosEm, a pasta Common\Files\Cardume (onde o Cardume grava ticks,
  book, diario e diagnosticos) vira uma junction para outro disco. Util quando
  o C: esta cheio: o MT5 sempre usa %APPDATA%\MetaQuotes\Terminal\Common,
  mesmo instalado em outro disco ou em modo portatil.

  No MT5: Arquivo -> Abrir pasta de dados, para descobrir a pasta certa.

.EXAMPLE
  .\scripts\instalar.ps1 -PastaDados "$env:APPDATA\MetaQuotes\Terminal\<ID>"
  .\scripts\instalar.ps1 -PastaDados "..." -Remover
  .\scripts\instalar.ps1 -PastaDados "D:\MT5" -DadosEm "D:\Cardume-dados"   # MT5 portatil + dados fora do C:
#>
param(
  [string]$PastaDados = "",
  [string]$DadosEm = "",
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
  @{ Link = Join-Path $mql5 "Include\Cardume"; Alvo = Join-Path $raiz "mql5\MQL5\Include\Cardume" }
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
if ($DadosEm -and -not $Remover) {
  $comum = Join-Path $env:APPDATA "MetaQuotes\Terminal\Common\Files\Cardume"
  New-Item -ItemType Directory -Force (Split-Path $comum) | Out-Null
  New-Item -ItemType Directory -Force $DadosEm | Out-Null
  $existe = Get-Item -LiteralPath $comum -ErrorAction SilentlyContinue
  if ($existe -and $existe.LinkType -ne "Junction") {
    if (Get-ChildItem -LiteralPath $comum -Force) {
      throw "'$comum' ja tem arquivos. Mova-os para '$DadosEm' e apague a pasta antes (nao vou apagar seus dados)."
    }
    Remove-Item -LiteralPath $comum
  } elseif ($existe) {
    $existe.Delete()
  }
  New-Item -ItemType Junction -Path $comum -Target $DadosEm | Out-Null
  Write-Host "Dados do Cardume: $comum -> $DadosEm"
}

if (-not $Remover) {
  Write-Host "`nPronto. Compile com .\scripts\compilar.ps1 ou pelo MetaEditor (F7)."
}
