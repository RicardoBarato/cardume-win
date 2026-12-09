# Instalação

## Requisitos

- Windows 10/11
- MetaTrader 5 de uma corretora brasileira com acesso à B3 (BM&F), **conta demo**
- Git (para clonar) — opcional: Python ≥ 3.10 para a validação

## 1. Clonar

```powershell
git clone <url-do-repositorio> cardume-win
cd cardume-win
```

## 2. Ligar o código ao MT5

No MT5: **Arquivo → Abrir pasta de dados**. Copie o caminho dessa pasta e rode:

```powershell
.\scripts\instalar.ps1 -PastaDados "<caminho da pasta de dados>"
```

O script cria *junctions* (atalhos de pasta) em `MQL5\Experts\Cardume` e
`MQL5\Include\Cardume` apontando para o repositório. Assim um `git pull` já atualiza o
código no MT5. Sem `-PastaDados`, o script lista as pastas de dados encontradas.

## 3. Compilar

```powershell
.\scripts\compilar.ps1
```

Ou abra os `.mq5` de `Experts\Cardume` no MetaEditor e pressione F7. Esperado:
**0 erros, 0 avisos**.

## 4. Primeiro uso (demo)

1. Abra um gráfico do **contrato vigente** do WIN (ex.: `WINZ26`; não use `WIN$` para operar).
2. Arraste o `Cardume` para o gráfico. Com a estratégia padrão `Nenhuma`, ele só mostra o painel.
3. Confira na aba *Experts* as linhas `[Cardume][INFO]` com símbolo, sessão e risco.
4. Arraste o `CardumeColetor` para **outro** gráfico do mesmo símbolo e deixe ligado.
5. Rode o `CardumeDiagFlags` (veja [DIAGNOSTICO.md](DIAGNOSTICO.md)).

## MT5 em outro disco (C: cheio)

Fora do modo portátil, o MT5 grava a pasta de dados em `%APPDATA%` (no C:), mesmo
instalado em outro disco. Para manter tudo fora do C:, instale com `/path` e use o
**modo portátil** (`terminal64.exe /portable`; ponha `/portable` também nos atalhos).
A pasta de dados passa a ser a própria pasta de instalação, e o Cardume grava em
`MQL5\Files\Cardume` dentro dela (no tester, em `Tester\Agent-*\MQL5\Files\Cardume`).

```powershell
.\scripts\instalar.ps1 -PastaDados "D:\MT5"
.\scripts\compilar.ps1 -MetaEditor "D:\MT5\MetaEditor64.exe" -PastaMQL5 "D:\MT5\MQL5" -Portatil
```

Cuidados:

- Abra o MT5 **sempre** pelo atalho com `/portable`. Aberto sem ele, o mesmo
  executável cria uma segunda pasta de dados no `%APPDATA%`, com histórico próprio.
- O MT5 ainda guarda alguns MB de cache no `%APPDATA%`; isso não dá para evitar.
- Junction em `Common\Files` não funciona: o MT5 troca o link por uma pasta real.

## Rolagem de contrato

O WIN vence nos meses pares (quarta-feira mais próxima do dia 15). O EA avisa quando
faltam 3 dias ou menos e zera mais cedo no dia do vencimento (`Zeragem (dia de
vencimento)`). Para rolar: no dia anterior, troque o gráfico para o próximo contrato.

## Parada de emergência

No MT5, **F3 → Adicionar**: nome `CARDUME_PARAR`, valor `1`. O robô zera a posição e
para de abrir novas. Para voltar, mude o valor para `0`. Ou simplesmente remova o EA do
gráfico (a posição aberta continua com stop no servidor).
