<#
.SYNOPSIS
  Compila os EAs do Cardume com o MetaEditor e mostra erros/avisos.

.DESCRIPTION
  Procura o MetaEditor64.exe em "C:\Program Files" (ou use -MetaEditor) e a
  biblioteca padrao do MQL5 (Include\Trade\Trade.mqh) na pasta de dados do
  terminal (ou use -PastaMQL5). Sai com codigo 1 se houver erro de compilacao.

.EXAMPLE
  .\scripts\compilar.ps1
  .\scripts\compilar.ps1 -MetaEditor "C:\Program Files\MetaTrader 5\MetaEditor64.exe" -PastaMQL5 "$env:APPDATA\MetaQuotes\Terminal\<ID>\MQL5"
#>
param(
  [string]$MetaEditor = "",
  [string]$PastaMQL5 = "",
  [switch]$Portatil
)
$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent $PSScriptRoot
$fontes = Get-ChildItem (Join-Path $raiz "mql5\MQL5\Experts\Cardume"), (Join-Path $raiz "mql5\MQL5\Scripts\Cardume") -Filter *.mq5

if (-not $MetaEditor) {
  $MetaEditor = Get-ChildItem "C:\Program Files", "C:\Program Files (x86)" -Recurse -Filter MetaEditor64.exe -ErrorAction SilentlyContinue -Depth 2 |
    Select-Object -First 1 -ExpandProperty FullName
}
if (-not $MetaEditor -or -not (Test-Path $MetaEditor)) { throw "MetaEditor64.exe nao encontrado. Instale o MT5 ou use -MetaEditor." }

if (-not $PastaMQL5) {
  $PastaMQL5 = Get-ChildItem "$env:APPDATA\MetaQuotes\Terminal" -Directory -ErrorAction SilentlyContinue |
    ForEach-Object { Join-Path $_.FullName "MQL5" } |
    Where-Object { Test-Path (Join-Path $_ "Include\Trade\Trade.mqh") } | Select-Object -First 1
}
if (-not $PastaMQL5) { throw "Pasta MQL5 com a biblioteca padrao nao encontrada. Abra o MT5 uma vez ou use -PastaMQL5." }

Write-Host "MetaEditor : $MetaEditor"
Write-Host "Biblioteca : $PastaMQL5"
$erros = 0
foreach ($f in $fontes) {
  $log = Join-Path $env:TEMP ("cardume_" + $f.BaseName + ".log")
  if (Test-Path $log) { Remove-Item $log }
  $argsME = @("/compile:`"$($f.FullName)`"", "/include:`"$PastaMQL5`"", "/log:`"$log`"")
  if ($Portatil) { $argsME = @("/portable") + $argsME }
  Start-Process -FilePath $MetaEditor -ArgumentList $argsME -Wait -NoNewWindow
  $texto = Get-Content $log -Encoding Unicode -ErrorAction SilentlyContinue
  $res = $texto | Select-String -Pattern "Result:|result" | Select-Object -Last 1
  Write-Host ""
  Write-Host "== $($f.Name): $res"
  $texto | Select-String -Pattern " : (error|warning) " | ForEach-Object { Write-Host "   $_" }
  if ($res -notmatch " 0 errors") { $erros++ }
}
Write-Host ""
if ($erros -gt 0) { Write-Host "FALHOU: $erros arquivo(s) com erro." -ForegroundColor Red; exit 1 }
Write-Host "OK: todos os EAs compilaram sem erros." -ForegroundColor Green
