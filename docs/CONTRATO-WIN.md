# O contrato WIN (mini Ibovespa)

Dados levantados em 12/2026. **Confira sempre a fonte oficial da B3** — grade horária e
tarifas mudam. Itens marcados ⚠️ não foram confirmados em fonte primária.

| Item | Valor | Fonte |
|---|---|---|
| Objeto | Ibovespa × R$ 0,20 por ponto | B3, página do produto |
| Tick mínimo | 5 pontos = R$ 1,00 por contrato | B3 |
| Lote | 1 contrato | B3 |
| Vencimentos | Meses pares (G, J, M, Q, V, Z) | B3 (letras: convenção de futuros ⚠️) |
| Dia do vencimento | Quarta-feira mais próxima do dia 15; se não houver pregão, o seguinte | B3 |
| Liquidação | Financeira | B3 |
| Pregão regular | 09:00–18:25, pré-abertura 08:55 (desde 03/11/2026) | B3 + imprensa ⚠️ circular não localizada |
| Vencimento | Contrato que vence para às 18:00 | B3 |
| Margem mínima day trade (B3) | R$ 155 por contrato (desde 02/02/2026) | imprensa ⚠️ |
| Circuit breaker | 10% (30 min), 15% (1 h), 20% | B3 |

Próxima mudança de grade esperada: com o início do horário de verão dos EUA
(14/03/2027) ⚠️ ainda não confirmada pela B3.

## Custos (pessoa física, faixa de menor volume)

Tabela de tarifas B3 v4.1 (em vigor desde 20/10/2025):

| Operação | Custo B3 por contrato |
|---|---|
| Day trade, por lado | ≈ R$ 0,25 |
| Day trade, ida e volta | ≈ R$ 0,50 (= 2,5 pontos) |
| Posição (não day trade), por lado | ≈ R$ 0,39 |

- Corretagem: muitas corretoras zeram no mini ⚠️ confirme na sua.
- **Slippage:** o Strategy Tester do MT5 não simula. Modele à parte: 1 tick por lado em
  dia normal, 2–3 em notícia (`python/cardume_validacao/custos.py`).
- IR day trade: 20% sobre lucro líquido mensal, IRRF 1% ⚠️ consulte um contador.

## Parâmetros do EA que dependem disso

| Parâmetro | Padrão | Ajuste quando… |
|---|---|---|
| `Primeira entrada` | 09:15 | evita o leilão e os primeiros minutos |
| `Ultima entrada` | 17:30 | |
| `Zeragem (dia normal)` | 18:10 | a B3 mudar o fechamento |
| `Zeragem (dia de vencimento)` | 17:45 | o contrato que vence para às 18:00 |
| `Dias sem operar` | vazio | feriados, Copom, payroll… |
