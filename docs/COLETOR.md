# Coletor de ticks e book

O MT5 **não guarda histórico do book** e o Strategy Tester não o reproduz. Sem gravar
desde já, nunca teremos dados para testar OBI, OFI e microprice no WIN. O
`CardumeColetor` resolve isso: deixe-o ligado todo dia (conta demo serve).

## Uso

1. Abra um gráfico do contrato vigente (ex.: `WINZ26`) — **separado** do gráfico do robô.
2. Arraste `CardumeColetor`. Parâmetros:

| Parâmetro | Padrão | Observação |
|---|---|---|
| Símbolo | vazio | vazio = símbolo do gráfico |
| Gravar ticks | sim | via `CopyTicksRange`, todas as flags |
| Gravar book | sim | via `OnBookEvent` |
| Níveis do book | 10 | por lado |
| Intervalo (ms) | 250 | leitura de ticks |

3. Ele retoma de onde parou se o terminal reiniciar no mesmo dia (sem buracos nem duplicatas).

## Arquivos

`<pasta de dados do terminal>\MQL5\Files\Cardume\dados\<SIMBOLO>\` (no MT5: *Arquivo → Abrir pasta de dados*)

### `ticks_AAAAMMDD.csv`

```
time_msc;bid;ask;last;volume;flags
```

- `time_msc`: milissegundos desde 1970 (horário do servidor)
- `flags`: bits do MT5 — 2 BID, 4 ASK, 8 LAST, 16 VOLUME, **32 BUY**, **64 SELL**
  (negócio comprador típico = 56, vendedor = 88)

### `book_AAAAMMDD.csv`

```
local_msc;tick_msc;bid1;vbid1;...;bidN;vbidN;ask1;vask1;...;askN;vaskN
```

- `local_msc`: relógio local no momento do evento (ms)
- `tick_msc`: horário do último tick do servidor (referência para alinhar com os ticks)
- Nível 1 = melhor preço. Só grava quando algum dos N níveis muda.

## Volume de dados

Um dia de WIN pode ter centenas de milhares de ticks e muitos snapshots de book:
espere **dezenas a centenas de MB por dia**. Planeje disco e, se quiser, compacte os
dias antigos. **Não envie esses dados para o repositório.**

## Ler no Python

```python
from cardume_validacao import io_mt5
t = io_mt5.ler_ticks(r"...\ticks_20261209.csv")
t.groupby("agressor")["volume"].sum()
```
