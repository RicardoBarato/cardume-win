# Resultado — estudo de fluxo do tape (Fase 2)

*Rodado em 2026-12-09/10, exatamente como o [pré-registro](2026-12-preregistro-fluxo.md)
e o adendo 1. Tabela completa: [dados/fluxo_resultado_WINaN_2026.csv](dados/fluxo_resultado_WINaN_2026.csv).*

## Resumo

**Nenhuma medida passou.** Com o lado agressor inferido pela regra do tick, o fluxo da
WIN@N em 2026 não mostrou informação sobre os próximos 5, 15 ou 30 minutos **além do que o
próprio preço já mostra**. Pela regra do pré-registro, nada vai para o holdout e nenhum
filtro de fluxo entra na Fase 1.

## Dados

- Série WIN@N, ticks exportados da corretora pelo `CardumeExportarTicks`: 231 pregões
  (2026-01-02 a 2026-12-08), 447 milhões de negócios.
- Lado agressor inferido pela regra do tick (a série não traz o agressor).
- 217 pregões no estudo (2026-01-09 a 2026-12-08). Excluídos: 9 dias de vencimento ou
  rolagem e os 5 primeiros dias, que só servem de base para o percentil de lote grande.
- Comando:
  `cardume-validacao fluxo --pasta <historico>/WIN@N --inicio 20260102 --fim 20261208 --regra-do-tick --excluir-rolagem --placebo 1000`

## Resultado por critério

| Medida | Alvo | ρ médio | Holm | *b* além do preço (p) | Fora do placebo | Mesmo sinal nas metades | Líquido 2ª metade (pts) | Passa |
|---|---|---|---|---|---|---|---|---|
| F1 delta da barra | 5 min | −0,006 | não | −13 (0,47) | não | sim | −8,4 | não |
| F1 | 15 min | −0,020 | sim | +86 (0,03), sinal oposto | sim | sim | −8,7 | não |
| F1 | 30 min | −0,025 | sim | +97 (0,12) | sim | sim | −6,1 | não |
| F2 delta de 15 min | 5 min | −0,017 | sim | −31 (0,46) | sim | sim | −10,8 | não |
| F2 | 15 min | −0,031 | sim | +35 (0,62) | sim | sim | −7,7 | não |
| F2 | 30 min | −0,049 | sim | −25 (0,82) | sim | sim | −6,2 | não |
| F3 CVD do dia | 5 min | −0,124 | sim | −313 (0,45) | sim | sim | −6,7 | não |
| F3 | 15 min | −0,200 | sim | −770 (0,51) | sim | sim | +3,0 | não |
| F3 | 30 min | −0,260 | sim | −710 (0,67) | sim | sim | +18,9 | não |
| F4 agressão grande | 5 min | −0,010 | não | +1 (0,82) | não | sim | −9,4 | não |
| F4 | 15 min | −0,022 | sim | +44 (0,03), sinal oposto | sim | sim | −10,1 | não |
| F4 | 30 min | −0,033 | sim | +55 (0,08) | sim | sim | −2,1 | não |

O critério que derrubou tudo foi o **teste 2**: em nenhum caso o *b* teve o mesmo sinal da
correlação com p < 0,05. As duas regressões com p < 0,05 (F1 e F4 em 15 min) têm o sinal
**contrário** ao da correlação, e com 12 testes nem elas resistiriam a uma correção. O
teste 4 também falha em quase tudo depois do custo de 12,5 pontos.

## Leitura

1. **Correlações negativas pequenas (F1, F2, F4).** Barra com saldo comprador tende a ser
   seguida de leve queda: é a reversão de curto prazo do próprio preço. Como a regra do
   tick é calculada a partir do preço, o "fluxo" aqui é quase um espelho do retorno da
   barra. Controlando pelo retorno, não sobra nada.

2. **F3 (CVD do dia) é um artefato do desenho, e o pré-registro não previa isso.** A
   correlação forte (−0,12 a −0,26) parece um achado, mas é esperada mesmo sem
   informação nenhuma. Dentro de um pregão, qualquer medida que acompanha o **nível** do
   preço desde a abertura correlaciona negativamente com os retornos futuros, por puro
   efeito de amostra finita. Simulação (exploratória, fora do pré-registro): num passeio
   aleatório puro de 113 barras de 5 min, a correlação média entre o nível e o retorno
   futuro é −0,155 (5 min), −0,250 (15 min) e −0,338 (30 min), **maior** em módulo do que
   a observada. O placebo não pega esse viés, porque embaralhar o lado também desfaz a
   ligação com o preço; o teste 2 pegou.
   O resultado positivo do F3 na 2ª metade (+18,9 pts em 30 min) vem com −9,0 pts na
   1ª metade, onde os limiares foram fixados. É instável e não conta.

3. **Limite do estudo.** A regra do tick acerta 79% dos negócios. Um efeito que dependa do
   agressor **verdadeiro** pode ter sido apagado pela inferência. Este estudo diz que o
   fluxo **inferido do preço** não serve como filtro, não que o fluxo real não sirva.

## Consequências

- Nenhum filtro de fluxo entra na Fase 1 agora. A Fase 1 segue com preço (momentum de
  fim de dia na WIN@N).
- O coletor continua gravando o agressor real (desde 2026-12-03 no WINZ26). Um novo
  estudo com agressor real só pode começar com **novo pré-registro**, escrito antes de
  olhar esses dados. Ele vai incorporar duas lições deste:
  - medidas de nível (como o CVD do dia) precisam de uma comparação de referência com o
    próprio preço no mesmo desenho, porque o viés acima vale para elas;
  - o placebo deve manter a ligação com o preço (por exemplo, trocar o fluxo de um dia
    pelo de outro dia), e não só embaralhar o lado.
- Resultado negativo publicado como prometido no pré-registro.
