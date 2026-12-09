# Diagnóstico das flags de agressão

## A pergunta

Toda a Fase 2 (delta, CVD, footprint) depende de duas coisas que **ninguém documenta
oficialmente**:

1. O feed da sua corretora entrega o lado agressor (`TICK_FLAG_BUY`/`TICK_FLAG_SELL`)?
2. O Strategy Tester, em "ticks reais", **preserva** essas flags?

Se (2) falhar, delta/CVD só podem ser testados com o acervo gravado pelo coletor.

## Como rodar

**Ao vivo:** arraste o `CardumeDiagFlags` para um gráfico do WIN. Ele analisa os últimos
N dias úteis (parâmetro) e encerra a análise. Pode remover depois.

**No tester:** selecione `CardumeDiagFlags`, o **mesmo símbolo** e os **mesmos dias**,
modelagem **"Cada tick baseado em ticks reais"**, e rode.

## Resultado

`Common\Files\Cardume\diag_flags_<SIMBOLO>.csv`, uma linha por dia e modo (`live`/`tester`):

| Coluna | Significado |
|---|---|
| `compra`, `venda` | negócios com agressor identificado |
| `indefinido` | BUY e SELL juntos (flag 96) |
| `sem_lado` | negócio sem lado (flag 0 com volume, ou LAST sem BUY/SELL) — hipótese: negócios diretos |
| `pct_com_lado` | % dos negócios com agressor |
| `delta` | volume comprador − volume vendedor |
| `histograma_flags` | contagem de cada valor bruto de flags |

## Como interpretar

- `pct_com_lado` alto (> 95%) ao vivo → o feed entrega o agressor.
- Mesmos dias, `live` ≈ `tester` em compra/venda/delta → **delta/CVD backtestáveis**.
- `tester` com compra = venda = 0 → o tester perde as flags; use o acervo do coletor.

**Compartilhe o resultado** numa *issue* com o rótulo `diagnostico` (só as contagens —
sem conta, sem servidor). Com dados de várias corretoras, a comunidade descobre qual
feed é confiável.
