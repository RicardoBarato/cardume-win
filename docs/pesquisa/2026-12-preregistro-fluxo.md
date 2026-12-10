# Pré-registro: o fluxo do tape prevê o preço do WIN?

*Escrito em 2026-12-09, **antes** de olhar qualquer resultado. Nada aqui muda depois
que os números aparecerem; o que for acrescentado depois vai numa seção datada e conta
como teste novo.*

## Pergunta

A agressão (quem cruzou o spread: comprador ou vendedor), medida nos negócios do WIN,
traz informação sobre o preço dos próximos minutos **além do que o próprio preço já
mostra**, e essa informação sobra **depois dos custos**?

Este é um estudo, não uma estratégia. Se o fluxo não prever nada, a Fase 2 vira só
filtro descartado e o resultado negativo é publicado do mesmo jeito.

## Dados

- **Amostra de estudo:** ticks do `WINZ26` de **2026-10-15 a 2026-12-08** (período em que
  ele é o contrato principal), exportados com `CardumeExportarTicks`.
- Excluídos: dias sem ticks reais ou com menos de 50% dos negócios com lado único;
  dia de vencimento; pregão fora de 09:00–18:25.
- **Holdout (não tocado até o fim):** tudo o que o `CardumeColetor` gravar a partir de
  **2026-12-10**, contrato vigente, até completar **40 pregões**.
- Fonte: feed da corretora no MT5. O WIN é negociado só na B3, num livro central:
  todas as corretoras recebem os mesmos negócios (diferente de forex/CFD).

## Classificação do agressor

Igual ao `TickClassifier.mqh`: compra = flag BUY sem SELL; venda = SELL sem BUY;
os dois ou nenhum = indefinido (fica de fora do delta, entra no volume total).

## Barras e medidas (fixadas aqui)

Barras de 5 minutos do pregão regular. Volume em contratos. Para cada barra *t*:

| # | Medida | Definição |
|---|---|---|
| F1 | Delta da barra | (compra − venda) / (compra + venda) |
| F2 | Delta de 15 min | o mesmo, somando as barras *t−2..t* |
| F3 | CVD do dia | delta acumulado desde a abertura / volume acumulado do dia |
| F4 | Agressão grande | mesmo cálculo de F1 só com negócios ≥ percentil 99 do tamanho, percentil medido nos **5 pregões anteriores** (sem olhar o futuro) |
| C1 | Controle: retorno da barra | fechamento *t* − fechamento *t−1*, em pontos |

Alvos: variação do preço do fechamento de *t* até o fechamento de *t+1*, *t+3* e *t+6*
(5, 15 e 30 min), em pontos. Barras cujo alvo atravessa o fim do pregão ficam de fora.

São **4 medidas × 3 horizontes = 12 testes**.

## Testes

1. **Correlação** de cada medida com cada alvo (Spearman), com erro padrão por bloco de
   pregão (correlação calculada por dia; t de Student sobre a média diária). Correção de
   Holm para os 12 testes, nível 5%.
2. **Além do preço:** regressão alvo = a + b·F + c·C1, erro padrão agrupado por dia.
   Conta o *b*.
3. **Placebo:** embaralhar o lado agressor dentro de cada pregão (1.000 vezes) e refazer
   o teste 1. A medida real tem que ficar fora do 95º percentil do placebo.
4. **Dinheiro:** regra simples fixada aqui: entrar a favor do sinal quando a medida
   está nos 20% extremos (limiares tirados da **primeira metade** da amostra), sair
   depois do horizonte. Resultado médio por operação em pontos, bruto e líquido. Custo:
   **12,5 pontos** por ida e volta (taxas B3 de R$ 0,25 por lado + 1 tick de
   escorregamento por lado, `cardume-validacao custos`).

## Critério de aprovação

Uma medida passa para o holdout só se cumprir **tudo**:

- teste 1 significativo depois de Holm;
- o *b* do teste 2 com o mesmo sinal e p < 0,05;
- fora do 95º percentil do placebo;
- mesmo sinal na primeira e na segunda metade da amostra;
- resultado líquido médio positivo no teste 4, na segunda metade.

No holdout ela precisa repetir o sinal da correlação com p < 0,05 (unilateral) e o
resultado líquido positivo. Só então vira filtro candidato para a Fase 1, onde ainda
precisa melhorar o DSR fora da amostra.

## O que este estudo **não** consegue dizer

- Com cerca de 35 pregões, só efeitos fortes aparecem. "Não passou" pode ser falta de dados.
- Um único contrato e um único regime de mercado (out–dez/2026).
- O tester com ticks reais tem ~3% menos negócios que o ao vivo
  ([DIAGNOSTICO.md](../DIAGNOSTICO.md)); aqui usamos o histórico da corretora, não o tester.

---

## Adendo 1 — 2026-12-09, ainda antes de qualquer resultado do estudo

**O que mudou nos dados.** A amostra planejada não existe: a corretora só entrega ticks
do `WINZ26` a partir de **2026-12-03**. Para out–nov ela devolve zero ticks (pelo
terminal, pelo Python e pelo testador, que nesses meses gerou ticks a partir das
barras sem avisar). Os contratos anteriores (WINV26, WINQ26…) não estão disponíveis.

**Nova amostra de estudo.** Ticks da série contínua **`WIN@N`** (troca no vencimento, sem
ajuste) de **2026-01-02 a 2026-12-08**, exportados com `CardumeExportarTicks`. Excluídos
também o dia de vencimento de cada contrato e o pregão seguinte (rolagem), pela regra
"quarta-feira mais próxima do dia 15 dos meses pares".

**Lado agressor inferido.** A série contínua não traz o agressor (todo negócio vem como
compra) nem bid/ask. O lado passa a ser **inferido pela regra do tick**: compra se o
preço subiu desde o último preço diferente, venda se caiu. Medido nos três pregões com
agressor real (WINZ26, 04, 07 e 08/12/2026), antes de qualquer teste do estudo:

| | 04/12 | 07/12 | 08/12 |
|---|---|---|---|
| Acerto por negócio | 79,3% | 78,9% | 78,3% |
| Acerto por volume | 83,1% | 82,8% | 82,2% |
| Correlação do delta de 5 min, real × inferido | 0,95 | 0,95 | 0,95 |

**Consequência para a leitura.** A regra do tick é feita do próprio movimento do preço.
Por isso o teste 2 (efeito **além** do retorno da barra) e o teste 3 (placebo) pesam mais:
uma medida que só passe no teste 1 diz apenas que o preço tem momentum ou reversão, não
que o fluxo informa algo. O critério de aprovação continua o mesmo.

**Holdout inalterado:** agressor **real** gravado pelo `CardumeColetor` a partir de
2026-12-10, 40 pregões. Ali a medida aprovada precisa se repetir com o lado verdadeiro.

**Nada mais mudou:** medidas, alvos, testes, custos e critério são os do texto acima.
