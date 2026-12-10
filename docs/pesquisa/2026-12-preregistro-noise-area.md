# Pré-registro — noise area + VWAP no WIN (Fase 1, segunda candidata)

*Escrito em 2026-12-10, **antes** de calcular qualquer resultado desta estratégia.
Mudanças só por adendo datado, também antes de olhar resultado.*

Os dados são os mesmos do [estudo de momentum](2026-12-resultado-momentum.md): barras de
1 minuto da `WIN@N`. Já vi os retornos da última meia hora do dia, mas nenhum resultado
desta regra, que entra e sai ao longo do dia todo.

## Hipótese

Zarattini, Aziz & Barbon ("Beat the Market", SFI RP 24-97, 2025) relatam, no SPY de 2007
a 2024 e já com custos, que rompimentos de uma faixa de "ruído normal" a partir da
abertura seguem na mesma direção. O VWAP serve de stop móvel. Não há replicação
independente em futuros nem no WIN. Resumo em
[notas/estrategias_intraday.md](notas/estrategias_intraday.md), seção Q2.

## Dados e exclusões

- `WIN@N`, barras de 1 min de 2021-12-09 a 2026-12-08. Os horários de cada pregão seguem
  as mesmas regras do pré-registro do momentum: `T_fim` de 18:25 ou 17:55, e `P(h)` = fechamento da última barra que começa antes de *h*, até 10 min antes.
- Mesmas exclusões: vencimento e o pregão seguinte; pregão que começa depois das 09:10;
  falta de barra perto de um horário usado.
- Também saem os 14 primeiros pregões válidos, que só servem para calcular a faixa.

## Regra (fixa, sem otimização)

- `A` = abertura da primeira barra do dia; `F_ant` = `P(T_fim)` do pregão anterior.
- **Horários de decisão:** 09:30 e depois a cada 30 min, até o último que não passe de
  `T_fim − 30` (17:30 no horário até 18:25; 17:00 no horário até 17:55).
- **Faixa de ruído** em cada horário *h*: σ(h) = média, nos 14 pregões válidos anteriores,
  de |P(h)/A − 1|.
  - Teto = max(A, F_ant) × (1 + σ(h)).
  - Piso = min(A, F_ant) × (1 − σ(h)).
- **VWAP** do dia em *h*: preço típico (máxima + mínima + fechamento) / 3 de cada barra que
  começou antes de *h*, ponderado pelo volume real (pelo volume de ticks se o real for 0).
- **Entrada:** sem posição, compra se P(h) > teto e vende se P(h) < piso, pelo preço P(h).
- **Saída:** no fim do dia, pelo preço `P(T_fim)`.
- 1 contrato. Resultado em pontos. Custo de **12,5 pontos por ida e volta**, com
  sensibilidade a 5 e 20 pontos só como informação.

### Duas variantes, as duas contadas

| Variante | Saída antes do fim do dia |
|---|---|
| **NA** | nenhuma: uma entrada por dia no máximo, segura até o fim |
| **NAV** (a do artigo) | stop móvel checado nos mesmos horários: comprado sai se P(h) < max(teto, VWAP); vendido sai se P(h) > min(piso, VWAP). Depois de sair pode entrar de novo num horário seguinte, pela mesma regra |

## Testes

1. **Dinheiro:** resultado líquido por pregão (0 nos dias sem operação), teste t
   unilateral (H1: média > 0), **Holm** para as 2 variantes, nível 5%.
2. **Direção:** mesmas entradas e saídas com direção sorteada (benchmark do Cardume).
3. **Seleção:** DSR com **N = 8**, contando as 6 variantes de momentum testadas nos
   mesmos dados, com a variância de Sharpe nula 1/(T − 1), como no adendo 1 do
   momentum.
4. **Estabilidade:** líquido por ano (2022 a 2026; dez/2021 entra em 2022).
5. **Relatório por operação:** número de operações, acerto, ganho e perda médios,
   payoff, fator de lucro, maior rebaixamento, maior sequência de perdas, total em
   pontos e em R$ (R$ 0,20 por ponto).

## Critério de aprovação

Uma variante vira candidata só se cumprir **tudo**:

- teste 1 significativo depois de Holm;
- melhor que a direção aleatória (p < 0,05);
- DSR ≥ 0,95 com N = 8;
- líquido positivo em pelo menos 4 dos 5 anos.

Se as duas passarem, fica a de maior DSR. A candidata ainda precisa reproduzir o
resultado no testador do MT5 como plugin do EA e passar pela incubação em demo.

Se nenhuma passar, o resultado negativo é publicado e a Fase 1 não tem estratégia
aprovada. A decisão sobre o próximo passo fica com o dono do projeto.

## O que este estudo não consegue dizer

- Entradas e saídas pelo fechamento da barra de 1 minuto. O escorregamento de 1 tick por
  lado é suposição; num rompimento ele tende a ser maior que no fim do dia.
- Sem dimensionamento por volatilidade, ao contrário do artigo: 1 contrato fixo, para
  medir a regra e não a alavancagem.
