# Resultado — estudo em lote de 12 estratégias (WIN, confirmação no WDO)

*Rodado em 2026-12-10 seguindo o [pré-registro](2026-12-preregistro-lote.md) e seus
adendos 1 e 2, todos publicados antes de qualquer resultado. Dados: `WIN@N` e `WDO@N`, de
12/2021 a 08/12/2026, barras de 1 min. Tabelas completas em
[dados/lote_triagem_WIN.csv](dados/lote_triagem_WIN.csv) e
[dados/lote_confirmacao_WDO.csv](dados/lote_confirmacao_WDO.csv).*

> **Decisão de 2026-12-10:** o Cardume é só WIN. O mini dólar não é operado e deixa de
> ser usado também como teste; o código dele saiu do projeto. A etapa 2 abaixo fica só
> como registro do que foi feito. As próximas confirmações usam os dados novos do próprio
> WIN, que chegam dia a dia pelo acompanhamento.

## Resumo

**Nenhuma estratégia sobreviveu às duas etapas.** Duas passaram na triagem do WIN
(ROMPE_ANT e NAV_SEM_ALMOCO), mas nenhuma das quatro testadas no mini dólar mostrou
vantagem: o resultado **bruto** ficou praticamente zero (+0,1 a +0,8 ponto por operação)
antes de qualquer custo.

O que fica: no WIN, nesses 5 anos, a maioria das regras que seguem tendência deu dinheiro,
e todas as que apostam em volta à média perderam. Mas isso não se repetiu no dólar, então pode ser uma
característica do WIN nesse período, e não uma vantagem que se sustenta.

## Etapa 1 — triagem no WIN (1.161 pregões, custo de 12,5 pts por operação)

| Estratégia | Ops | Líquido/op (pts) | Acerto | Payoff | Fator de lucro | Total R$ | Pior rebaixamento R$ | Anos + | p | vs aleatório | Passa? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E1 ORB_F30 | 980 | +3,3 | 37,6% | 1,68 | 1,01 | +655 | 6.052 | 3/5 | 0,46 | 0,32 | não |
| E2 ORB_V30 | 1.041 | +47,0 | 40,5% | 1,67 | 1,14 | +9.790 | 3.264 | 5/5 | 0,052 | 0,019 | não, por pouco |
| E3 ORB5 | 1.143 | −10,4 | 14,7% | 5,49 | 0,95 | −2.382 | 4.250 | 2/5 | 0,71 | 0,46 | não |
| E4 NY_ORB | 757 | +18,2 | 44,8% | 1,30 | 1,06 | +2.758 | 3.606 | 3/5 | 0,28 | 0,17 | não |
| E5 GAP_FADE | 630 | −43,5 | 34,3% | 1,54 | 0,80 | −5.483 | 6.717 | 2/5 | 0,96 | 0,88 | não |
| E6 GAP_CONT | 630 | −14,2 | 18,7% | 4,11 | 0,95 | −1.792 | 4.479 | 1/5 | 0,67 | 0,52 | não |
| E7 GAP_FECHADO | 341 | −58,8 | 23,8% | 2,64 | 0,82 | −4.012 | 5.289 | 1/5 | 0,91 | 0,85 | não |
| **E8 ROMPE_ANT** | 739 | **+85,6** | 37,8% | 2,09 | 1,27 | **+12.648** | 2.980 | 5/5 | **0,007** | 0,003 | **sim** |
| E9 VWAP_REV | 748 | −25,6 | 31,1% | 1,95 | 0,88 | −3.830 | 5.324 | 2/5 | 0,92 | 0,76 | não |
| E10 RSI2_5M | 14.733 | −12,9 | 55,8% | 0,67 | 0,85 | −37.876 | 39.032 | 0/5 | 1,00 | 0,59 | não |
| E11 SETUP_91 | 15.259 | −18,0 | 25,5% | 2,39 | 0,82 | −54.956 | 57.524 | 0/5 | 1,00 | 0,99 | não |
| **E12 NAV_SEM_ALMOCO** | 1.246 | **+35,4** | 38,0% | 1,90 | 1,16 | **+8.829** | 3.534 | 5/5 | **0,0497** | 0,015 | **sim, no limite** |

Valores para 1 contrato; o rebaixamento é o maior recuo do saldo acumulado.
Com a correção de Holm entre as 12, só a ROMPE_ANT ficaria perto (0,085). O DSR com
N = 20 testes ficou abaixo de 0,95 em todas.

Para comparação, o mesmo motor reproduziu exatamente os estudos anteriores no WIN:
ROD_F com +16,0 pts/op e acerto de 52,1%, e NAV com +36,9 pts/op e +R$ 10.490.

### O que a triagem mostra

- **Seguir a tendência foi melhor no WIN do que apostar na volta.** A maioria das regras
  de rompimento ou tendência ficou positiva: E1, E2, E4, E8, E12, ROD_F e NAV. As exceções
  foram a E3 (ORB5) e a E6 (GAP_CONT). Todas as de volta à média ou fechamento de gap
  ficaram negativas: E5, E7 e E9.
- **Operar muito destrói.** O RSI2 e o 9.1 em 5 minutos fazem mais de 12 operações por dia.
  O bruto fica perto de zero, e os 12,5 pontos de custo de cada uma somam perdas de
  R$ 38 mil a R$ 55 mil em 5 anos. O acerto de 56% do RSI2 engana: o ganho médio é menor
  que a perda média.
- **A sua hipótese do gap (E7: gap de alta que fecha, depois compra) perdeu** 58,8 pts
  por operação, em 4 dos 5 anos. Isso bate com o levantamento exploratório que eu já
  tinha te mostrado.
- **A sua hipótese do almoço (E12) não melhorou a NAV:** ela caiu de +36,9 para +35,4 pts
  por operação. Ficar fora do almoço cortou operações, mas não cortou perdas.
- **ROMPE_ANT**, o rompimento da máxima ou mínima do dia anterior, foi a melhor do WIN,
  positiva em todos os anos. Mas o pré-registro já avisava: ela veio de um levantamento
  que eu tinha olhado antes, então não valia como descoberta. Só a etapa 2 podia
  confirmá-la.

## Etapa 2 — confirmação no WDO (1.098 pregões, custo de 1,25 pt = R$ 12,50 por operação)

| Estratégia | Ops | Bruto/op (pts) | Líquido/op | Acerto | Payoff | Fator de lucro | Total R$ | Anos + | p (Holm) | Passa? |
|---|---|---|---|---|---|---|---|---|---|---|
| ROMPE_ANT | 681 | +0,5 | −0,7 | 34,7% | 1,75 | 0,93 | −4.995 | 2/5 | 1,00 | não |
| NAV_SEM_ALMOCO | 1.241 | +0,5 | −0,7 | 33,3% | 1,80 | 0,90 | −8.878 | 2/5 | 1,00 | não |
| ROD_F | 1.107 | +0,1 | −1,1 | 40,9% | 0,91 | 0,63 | −12.302 | 0/5 | 1,00 | não |
| NAV | 1.426 | +0,8 | −0,5 | 33,0% | 1,88 | 0,93 | −7.055 | 2/5 | 1,00 | não |

Para comparar mercados, vale medir o bruto em frações da amplitude diária média (**A**).
A ROMPE_ANT ganhou 0,05·A por operação no WIN e 0,008·A no WDO, praticamente nada.

Conferi os dados antes de aceitar o resultado. As entradas e os stops do WDO estão onde as
regras mandam, as saídas são às 18:30 (ou 18:00 até 2023) e a amplitude média é de cerca
de 60 pontos por dia. Uma simplificação, igual nos dois mercados: os stops em frações de
**A** não são arredondados para o tick.

## Conclusão e próximos passos

1. **Nada do lote entra no acompanhamento.** Pelo pré-registro, as 12 ficam publicadas como
   resultado negativo.
2. **ROD_F e NAV continuam no acompanhamento que já estava registrado**, porque as regras de
   parada delas são as do WIN. Mas agora há uma evidência a mais contra elas: a mesma regra
   não funcionou num mercado parecido. A expectativa realista para as duas ficou menor.
3. **Pergunta em aberto:** o "WIN segue tendência" é uma característica estável do índice ou
   um acaso de 2022 a 2026? Quem responde são os dados novos do próprio WIN, juntados dia a
   dia no acompanhamento.
4. **Lição de método:** com 20 testes nos mesmos dados, duas regras passarem num critério
   frouxo é o que se espera do acaso. Exigir uma confirmação fora da triagem foi o que
   evitou acompanhar à frente duas regras que provavelmente não têm vantagem.
