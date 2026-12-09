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

Ao vivo: `MQL5\Files\Cardume\diag_flags_<SIMBOLO>.csv` na pasta de dados do terminal.
No tester: o mesmo arquivo dentro da pasta do agente (`Tester\Agent-*\MQL5\Files\Cardume\`).
Uma linha por dia e modo (`live`/`tester`):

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

## Resultados medidos

### Clear, WINZ26, 4, 7 e 8 de dezembro de 2026 (MT5 build 5.0.0.6380)

| Dia | Modo | Negócios com lado | Compra | Venda | Ambos (120) | Delta (contratos) |
|---|---|---|---|---|---|---|
| 04/12 | live | 98,31% | 828.925 | 830.213 | 28.515 | −31.634 |
| 04/12 | tester | 98,30% | 800.880 | 802.729 | 27.794 | −19.789 |
| 07/12 | live | 98,43% | 1.003.959 | 1.017.997 | 32.269 | −228.270 |
| 07/12 | tester | 98,44% | 971.909 | 986.906 | 30.996 | −245.804 |
| 08/12 | live | 98,54% | 952.164 | 946.343 | 28.221 | +56.485 |
| 08/12 | tester | 98,53% | 927.065 | 920.724 | 27.583 | +58.661 |

O que isso responde:

1. **O feed entrega o agressor.** Cerca de 98,4% dos negócios vêm com `TICK_FLAG_BUY`
   (flags = 56) ou `TICK_FLAG_SELL` (flags = 88). Nenhum negócio veio sem lado. O
   restante (~1,6%) vem com as duas flags (120 = LAST|VOLUME|BUY|SELL); a hipótese é
   negócio direto ou leilão, a confirmar.
2. **O tester preserva as flags**, com a mesma proporção (diferença de 0,01 ponto).
3. **Mas o tester tem cerca de 3% menos negócios e volume** (razão tester/live de
   0,966 a 0,974, estável entre os dias), e cerca de 131 mil ticks só de bid/ask
   (flags = 6) por dia que não aparecem ao vivo. O delta diário tem o mesmo sinal e a
   mesma ordem de grandeza, mas não bate exatamente.
4. Duas rodadas do tester produziram números idênticos: o resultado é reprodutível.

Consequência para a Fase 2: delta e CVD **podem ser backtestados** no MT5, com a
ressalva de que valores absolutos diferem alguns por cento do ao vivo. Antes de
calibrar limiares absolutos (ex.: "delta > N contratos"), descobrir de onde vêm os
3% (hipóteses: negócios agrupados no mesmo milissegundo, ticks corrigidos/cancelados
pela bolsa, ou fora do pregão regular). Preferir medidas relativas (delta / volume).
