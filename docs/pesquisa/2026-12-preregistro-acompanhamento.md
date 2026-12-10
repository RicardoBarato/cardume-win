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
