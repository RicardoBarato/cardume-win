# Pré-registro — estudo em lote de 12 estratégias intradiárias (WIN, confirmação no WDO)

*Escrito em 2026-12-10, antes de calcular o resultado de qualquer uma das 12 regras.
Mudanças só por adendo datado, antes de olhar resultado.*

## O problema de testar muitas estratégias

Com 12 regras nos mesmos 5 anos, algumas vão parecer boas **por sorte**. Já são 8 testes
feitos nesses dados (6 de momentum e 2 de noise area), e com estes 12 o total chega a
**20**. Por isso o estudo tem duas etapas:

1. **Triagem no WIN** (2021-12 a 2026-12): critério frouxo, só para escolher quem segue.
   Passar aqui não prova nada.
2. **Confirmação no WDO** (mini dólar, mesmo período): mercado diferente, dados em que
   nenhuma regra foi olhada. Só o que passar **aqui**, com correção para múltiplos testes,
   entra no acompanhamento à frente.

Duas regras do lote (E7 e E8) partem de levantamentos exploratórios já vistos nesta
conversa: os números de gap e de rompimento da máxima anterior. Elas entram para
completar o quadro, mas um bom resultado delas no WIN é esperado e **não conta como
descoberta**; só a etapa 2 vale para elas.

## Convenções comuns

São as mesmas dos estudos anteriores; motor em `python/cardume_validacao/lote.py`.

- Barras de 1 min da série contínua sem ajuste (`WIN@N`, depois `WDO@N`). Mesmas exclusões:
  dias de vencimento e o pregão seguinte, pregão que começa depois das 09:10 e falta de
  dados. Os primeiros 20 pregões servem só de histórico.
- **A** = amplitude diária média (máxima − mínima) dos 20 pregões anteriores. Todo stop,
  alvo e filtro é medido em **A**, para funcionar igual em mercado calmo e agitado e em
  outro ativo.
- `P(h)` = fechamento da barra que começa antes de *h*. "Fim do dia" = saída no leilão de
  fechamento, pelo preço `P(T_fim)`.
- Entrada a mercado num horário *h* pelo preço `P(h)`.
  - Entrada por rompimento (ordem stop) pelo nível, ou pela abertura da barra se ela já
    abriu além do nível.
  - Entrada por toque (ordem limitada) pelo nível, ou pela abertura da barra se ela já
    abriu melhor.
- Stop e alvo checados minuto a minuto, só no pregão contínuo. Se os dois couberem na
  mesma barra, conta o stop. Na barra da entrada, só o stop.
- 1 contrato. **Custo de 2,5 ticks por ida e volta**: 12,5 pts no WIN e 1,25 pt no WDO.
- **NY** = abertura da bolsa de Nova York: 11:30 nos pregões que vão até 18:25 e 10:30
  nos que vão até 17:55.

## As 12 regras (parâmetros fixos, sem otimização)

| | Nome | Regra |
|---|---|---|
| E1 | `ORB_F30` | Faixa = máxima/mínima das 09:00 às 09:30. Das 09:30 às 12:00, compra no rompimento da máxima + 1 tick ou vende no da mínima − 1 tick (o primeiro que acontecer; 1 por dia). Stop no outro lado da faixa. Fim do dia. Não opera se a faixa > 0,5·A. |
| E2 | `ORB_V30` | Igual à E1, com a faixa das 10:00 às 10:30 (abertura do à vista) e gatilho das 10:30 às 13:00. |
| E3 | `ORB5` | Barra de 5 min das 10:00: se fechou acima da abertura, compra a `P(10:05)` com stop na mínima dela − 1 tick; se abaixo, vende com stop na máxima + 1 tick; se igual, não opera. Alvo = 10 × o risco. Fim do dia. (Zarattini & Aziz, 2023) |
| E4 | `NY_ORB` | Faixa das 10:00 até NY + 30 min. Gatilho de NY + 30 min até as 15:00, como na E1. Não opera se a faixa > 0,6·A. |
| E5 | `GAP_FADE` | Gap = abertura − fechamento anterior. Se \|gap\| ≥ 0,15·A, entra **contra** o gap a `P(09:05)`. Alvo = fechamento anterior; stop = 0,15·A. Sai às 12:00 se nada acontecer. |
| E6 | `GAP_CONT` | Mesmo filtro; entra **a favor** do gap a `P(09:05)`, stop = 0,15·A, fim do dia. |
| E7 | `GAP_FECHADO` | Gap de alta ≥ 0,15·A: se das 09:05 às 13:00 o preço tocar o fechamento anterior, compra ali, com stop = 0,2·A e fim do dia. Gap de baixa: venda simétrica. (Hipótese do trader; dados exploratórios já vistos.) |
| E8 | `ROMPE_ANT` | Só se a abertura estiver dentro da faixa do dia anterior. Das 09:30 às 16:00, compra no rompimento da máxima anterior + 1 tick ou vende no da mínima anterior − 1 tick (o primeiro; 1 por dia). Stop = 0,25·A. Fim do dia. (Exploratório já visto.) |
| E9 | `VWAP_REV` | A cada 5 min, das 11:00 às 16:00: se `P(h)` > VWAP + 0,35·A, vende; se < VWAP − 0,35·A, compra. Alvo = VWAP no momento da entrada; stop = 0,15·A. Sai às 17:00 se nada acontecer. 1 por dia. |
| E10 | `RSI2_5M` | RSI de 2 períodos (Wilder) nos fechamentos de 5 min do dia. Das 10:00 às 17:00, no fechamento da barra: RSI < 10 compra; RSI > 90 vende. Sai no fechamento da barra em que o RSI cruza 50, ou no stop = 0,10·A, ou às 17:30. Uma posição por vez; várias por dia. |
| E11 | `SETUP_91` | Larry Williams 9.1 em 5 min: média exponencial de 9 nos fechamentos do dia. Quando ela vira para cima (sobe depois de cair ou ficar igual), coloca compra na máxima daquela barra + 1 tick, válida só na barra seguinte. Stop na mínima da barra de sinal − 1 tick. Sai no fechamento da barra em que a média vira para baixo. Venda simétrica. Sinais das 09:30 às 17:00, fim do dia. Uma posição por vez. |
| E12 | `NAV_SEM_ALMOCO` | A NAV do [pré-registro](2026-12-preregistro-noise-area.md), sem entradas novas nos horários de decisão das 12:30 às 15:00. Saídas normais. (Hipótese do trader; ver [perfil por horário](notas/perfil_horario_win.md).) |

## Etapa 1 — triagem no WIN (2021-12-09 a 2026-12-08)

Uma regra segue para a etapa 2 se tiver **tudo**:

- líquido médio por operação > 0;
- t unilateral do resultado por pregão com p < 0,05, **sem** correção;
- melhor que a direção aleatória (p < 0,05);
- líquido positivo em pelo menos 4 dos 5 anos.

O relatório mostra também, só como informação, Holm entre as 12 e DSR com N = 20, além de
acerto, payoff, fator de lucro, rebaixamento, maior sequência de perdas, resultado por
ano e total em R$.

## Etapa 2 — confirmação no WDO (mesmo período)

Entram as regras que passarem na triagem, **mais a ROD_F e a NAV**, que ficaram perto no
WIN. Cada uma, sem nenhuma mudança de regra, passa se tiver:

- t unilateral com p < 0,05 **depois de Holm** entre todas as regras da etapa 2;
- líquido médio por operação > 0 com o custo do WDO;
- líquido positivo em pelo menos 3 dos 5 anos.

Os detalhes de sessão e de vencimento do WDO serão fixados num adendo **antes** de rodar
a etapa 2, olhando só os horários das barras, como foi feito no WIN: o mini dólar vence no
primeiro dia útil do mês e tem horários próprios.

## Depois

Quem passar nas duas etapas entra no acompanhamento à frente do WIN, com pré-registro de
parada próprio, ao lado da ROD_F e da NAV. Quem não passar fica publicado como resultado
negativo.

## Adendo 1 — 2026-12-10, antes de qualquer resultado

A definição de **NY** pelo horário de fim do pregão estava errada. Desde 2024 o pregão
termina no mesmo horário o ano todo, mas a bolsa de Nova York continua mudando de horário.
Passa a valer o calendário americano: NY abre às **10:30** de Brasília do segundo domingo
de março ao primeiro domingo de novembro, e às **11:30** no resto do ano. Afeta só a E4.
Descobri o erro ao olhar os horários das barras do WDO para o adendo da etapa 2, sem
nenhum resultado calculado.

## Adendo 2 — 2026-12-10, regras do WDO para a etapa 2 (antes de qualquer resultado)

Fixado olhando só os horários das barras do `WDO@N`, sem calcular nenhum resultado:

- **Fim do pregão:** a última barra é a das 18:29 (fim 18:30). Até 2023, no horário de
  verão americano, era a das 17:59 (fim 18:00). Vale a mesma convenção do WIN: "fim do dia"
  é o fechamento da última barra.
- **Vencimento:** o WDO vence no primeiro dia útil de cada mês. Ficam de fora o primeiro
  pregão de cada mês e o seguinte.
- **Contrato:** tick de 0,5 ponto, que vale R$ 5 (R$ 10 por ponto). O custo é de 2,5 ticks
  por ida e volta, ou seja, **1,25 ponto**.
- **Todos os parâmetros em A** (stops, alvos, filtros) e os horários (09:00, 09:30, 10:00,
  NY etc.) ficam iguais aos do WIN. As 09:00 do WDO são a abertura do pregão, como no WIN.
- **ROD_F e NAV** rodam com as regras dos pré-registros originais, trocando só o fim do
  pregão e o vencimento pelos do WDO.

## Adendo 3 — 2026-12-10, depois do resultado: o dólar sai do projeto

O Cardume é só WIN. Por decisão do mantenedor, o mini dólar não é operado e deixa de ser
usado também como mercado de confirmação: o código do WDO (`--mercado WDO`, `--com-rod-nav`)
foi removido. O resultado já obtido continua publicado em
[2026-12-resultado-lote.md](2026-12-resultado-lote.md). Estudos futuros confirmam no próprio
WIN, com dados que ainda não existiam quando a regra foi registrada (acompanhamento à frente).
