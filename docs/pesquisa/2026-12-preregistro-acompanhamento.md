# Pré-registro — acompanhamento à frente de ROD_F e NAV

*Escrito em 2026-12-10, antes do primeiro pregão acompanhado (2026-12-11). Mudanças só
por adendo datado.*

## Por quê

As duas melhores pistas da Fase 1 não passaram no critério com os 5 anos de `WIN@N`, que
já foram usados por 8 testes:

- **ROD_F**, o momentum de fim de dia ([resultado](2026-12-resultado-momentum.md));
- **NAV**, a noise area com stop no VWAP ([resultado](2026-12-resultado-noise-area.md)).

Só dados novos podem dizer algo a mais. Este documento fixa **antes** como eles serão
lidos.

## Regras congeladas

- **ROD_F** e **NAV** exatamente como nos pré-registros, com o código do commit `cf2edb0`
  (`momentum.py` e `noise.py`). Nenhuma outra variante entra.
- 1 contrato. Mesmas exclusões. Mesmo custo de referência: 12,5 pontos por ida e volta.
- **Período:** pregões a partir de **2026-12-11**. As faixas da NAV usam os 14 pregões
  anteriores, inclusive os de antes de 11/12; isso não usa resultado de nenhum dia.
- Ferramenta: `cardume-validacao acompanhamento`. Ela reconta tudo desde 11/12 a cada
  execução, então não importa quando é rodada.

## O que se espera do acompanhamento, honestamente

Ele **não confirma** a vantagem em prazo curto. Num sistema sem vantagem nenhuma, o
resultado de 120 pregões ainda fica acima do percentil 10 do backtest em mais de 60%
das vezes. Separar
com segurança uma vantagem do tamanho medida de zero exige cerca de 4 anos de dados novos.

O acompanhamento serve para três coisas:

1. **Medir a execução de verdade.** Para cada entrada e saída, compara o preço da barra
   usado na simulação com o preço que uma ordem a mercado pagaria naquele instante: o
   *ask* para comprar e o *bid* para vender, tirados dos ticks gravados pelo coletor.
2. **Matar cedo o que não funciona.** São as regras de parada abaixo.
3. **Acumular amostra** para a decisão final, com dados que ninguém viu.

## Regras de parada (fixadas agora)

Nos marcos de **60, 120 e 250 pregões acompanhados**, a estratégia é **descartada** se o
líquido médio por pregão (0 nos dias sem operação, custo de 12,5) ficar abaixo do
percentil 5 da mesma média nas janelas móveis do backtest de mesmo tamanho:

| Marco | ROD_F: descartar abaixo de | NAV: descartar abaixo de | Chance de pegar um sistema sem vantagem (ROD_F / NAV) |
|---|---|---|---|
| 60 pregões | −62,9 pts/dia | −105,6 pts/dia | 14% / 18% |
| 120 pregões | −43,8 pts/dia | −43,2 pts/dia | 14% / 34% |
| 250 pregões | −15,5 pts/dia | −2,1 pts/dia | 60% / 64% |

Se a estratégia funciona como no backtest, a chance de descartá-la por engano em cada
marco é de cerca de 5%.

**Execução:** se o custo extra medido passar, na média, de **10 pontos por ida e volta**
(o escorregamento embutido nos 12,5), o backtest é refeito com o custo medido. Se o
líquido do backtest ficar ≤ 0 com esse custo, a estratégia é descartada.

## Depois dos 250 pregões

Se sobreviver, a estratégia pode ir para:

1. plugin no EA, que precisa reproduzir no testador do MT5 as operações do Python;
2. incubação com 1 contrato, em demo ou real, por decisão do dono do projeto, com a conta
   em modo netting.

Isso não é prova estatística de vantagem: é sobreviver a um ano de dados novos sem sinal
de que o backtest mentiu. O acompanhamento continua até completar cerca de 4 anos.

---

## Adendo 1 — 2026-12-10, antes do primeiro pregão acompanhado

**Achado:** na `WIN@N` da corretora, a última barra de 1 min do dia (18:24, ou 17:54 no
outro horário) inclui o **leilão de fechamento**. É um único negócio de 20 a 25 mil
contratos por volta das 18:31, com volume de 3 a 4 vezes o da barra anterior em dois
terços dos dias. O preço do leilão fica, em média, 74 pontos (em módulo) longe do último
preço do pregão contínuo.

**Consequência:** `P(T_fim)`, usado na saída de fim de dia da ROD_F e da NAV, é o preço do
leilão. Como as regras estão congeladas, a execução correspondente é **sair participando
do leilão de fechamento**, e não zerar antes das 18:25.

- A ferramenta mede o custo extra só nas pernas do pregão contínuo, pelo bid/ask. A
  saída no leilão conta 0, porque quem participa recebe o preço do leilão.
- O plugin do EA vai precisar mandar a ordem de saída durante o leilão.

**Informativo (já com dados vistos, não muda nada):** dos +28,4 pontos brutos por
operação da ROD_F, +24,8 vêm do pregão contínuo (17:55 a 18:23) e +3,6 do último minuto
somado ao leilão. Em 2025–2026, a parte do leilão foi negativa (−2,2 e −0,9) e a do
contínuo continuou em +16 a +17 pontos brutos.

---

## Adendo 2 — 2026-12-10, antes do primeiro pregão acompanhado: stop de catástrofe

**Por quê:** o núcleo do robô exige stop em toda ordem, e o dono do projeto quer saber
sempre quanto pode perder por operação. As regras puras não têm stop fixo: a ROD_F não
tem nenhum, e a NAV só checa a saída a cada 30 min.

**Regra (fixada antes de medir o efeito):**

- Distância do stop = **k × amplitude diária média dos 20 pregões anteriores** (máxima −
  mínima, sem dias de rolagem), arredondada ao tick, com mínimo de 1 tick.
- **k = 0,20 na ROD_F e k = 0,50 na NAV**, cerca de 1,4 vez a excursão contra que 90% das
  operações sofreram no backtest (14% e 37% da amplitude). A escolha veio de um
  levantamento exploratório em dados já vistos.
- Checado minuto a minuto, só no pregão contínuo; a barra do leilão de fechamento não
  dispara stop. Saída pelo preço do stop, ou pela abertura do minuto se ela já passar
  do stop.
- Na NAV, depois de um stop, a regra continua normal e pode entrar de novo a partir do
  horário de decisão seguinte.
- **Teto por operação em R$:** decisão do dono do projeto, ainda não definida. Quando for,
  a operação cujo stop × R$ 0,20 passar do teto não é feita. Até lá, nenhuma é pulada.

**Efeito no backtest (5 anos, medido depois de fixar k):**

| | Stopadas | Stop médio | Líquido por operação | Pior operação | Acerto | Payoff |
|---|---|---|---|---|---|---|
| ROD_F pura → com stop | 2,7% | 432 pts (R$ 86) | +16,0 → +15,4 | −2.412 → −798 pts | 52,1% → 51,9% | 1,11 → 1,11 |
| NAV pura → com stop | 3,2% | 1.057 pts (R$ 211) | +36,9 → +37,5 | −2.968 → −1.922 pts | 35,8% → 35,8% | 2,10 → 2,11 |

**Acompanhamento:** as duas versões, pura e com stop, são acompanhadas. A versão com stop
é a que o robô operaria, e tem limites de parada próprios, calculados do mesmo jeito
(percentil 5 das janelas do backtest com stop):

| Marco | ROD_F com stop | NAV com stop |
|---|---|---|
| 60 pregões | −57,7 pts/dia | −97,2 pts/dia |
| 120 pregões | −35,5 pts/dia | −38,4 pts/dia |
| 250 pregões | −11,7 pts/dia | +3,1 pts/dia |

A estratégia é descartada se **qualquer** das duas versões ficar abaixo do seu limite
num marco.

**Teto em R$ (efeito no backtest, versão com stop, 1 contrato):**

| Teto por operação | ROD_F: operações / líquido 5 anos | NAV: operações / líquido 5 anos | NAV: rebaixamento de 1 ano (p95) |
|---|---|---|---|
| sem teto | 100% / +R$ 3.625 | 100% / +R$ 10.674 | R$ 4.059 |
| R$ 400 | 98% / +R$ 3.417 | 98% / +R$ 10.361 | R$ 4.095 |
| R$ 300 | 98% / +R$ 3.417 | 88% / +R$ 10.449 | R$ 3.027 |
| R$ 200 | 98% / +R$ 3.417 | 60% / +R$ 6.160 | R$ 2.454 |
| R$ 150 | 95% / +R$ 3.628 | 11% / +R$ 478 | R$ 1.034 |

O teto não entra nas regras de parada. A ferramenta mostra o resultado acompanhado com
cada teto da tabela, e o dono escolhe o teto **antes** de operar com dinheiro.
