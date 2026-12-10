# Pré-registro: gestão de stop e alvo pela volatilidade (WIN)

*Escrito em 2026-12-10, antes de calcular qualquer resultado deste estudo. Mudanças só
por adendo datado, antes de olhar o resultado.*

## A hipótese

A hipótese vem da experiência do mantenedor:

> No mercado de hoje, o stop técnico de livro (abaixo do fundo, no gráfico de 5 min) é
> estopado e depois o preço anda na direção certa. Ganha quem tem o melhor modelo de
> proteção e de alvo, ajustado à volatilidade. Com um stop que respeita a volatilidade,
> a posição consegue andar, e às vezes o movimento a favor é grande.

Em termos testáveis, a hipótese tem duas partes:

1. **A gestão sozinha.** Uma regra de stop e alvo medida em **A** (amplitude diária média
   dos 20 pregões anteriores) melhora o resultado mesmo com **entradas aleatórias**.
   Stops largos e stops móveis devem se sair melhor que stops curtos.
2. **A gestão somada a uma entrada.** Trocar a saída da NAV, nossa melhor pista com
   entrada ao longo do dia, por uma dessas regras torna a NAV aprovável.

## O que a teoria diz, antes dos dados

Num preço que anda ao acaso (sem memória), **nenhuma** regra de stop e alvo muda o
resultado médio. O que muda é o formato: muitas perdas pequenas com poucos ganhos grandes,
ou o contrário. Esse é o teorema da parada opcional. Com direção aleatória, o resultado
médio esperado é **zero antes do custo** e **negativo depois do custo**, qualquer que seja
a gestão.

A gestão só pode ajudar se o preço do WIN tiver memória dentro do dia:

- **Continuidade:** o movimento que andou tende a continuar. Favorece o stop largo e o
  stop móvel.
- **Reversão:** o movimento que andou tende a voltar. Favorece o stop curto com alvo
  curto.

A Parte A é, na prática, um teste de memória do preço, medido do jeito que interessa ao
trader. **A expectativa honesta é que nenhuma regra dê líquido positivo com entrada
aleatória.** O ponto é descobrir se alguma gestão é **menos ruim** que o acaso de forma
consistente, porque essa seria a gestão certa para qualquer entrada futura.

## Dados e convenções

Valem as do [lote](2026-12-preregistro-lote.md); o motor é `python/cardume_validacao/lote.py`.

- **Série:** `WIN@N` em barras de 1 min, de 2021-12-09 a 2026-12-08. Mesmas exclusões dos
  outros estudos: vencimento e o pregão seguinte, início depois das 09:10, falta de barra.
- **A** = amplitude média (máxima − mínima) dos 20 pregões anteriores.
- **Entrada a mercado** no horário *h*, pelo preço `P(h)`: o fechamento da barra que
  começa antes de *h*.
- **Saídas:**
  - Stop e alvo são checados minuto a minuto, a partir da barra que começa em *h*.
  - Se a barra abre além do stop ou do alvo, a saída é pela abertura da barra.
  - Se stop e alvo cabem na mesma barra, conta o stop.
  - Sem saída antes, a posição sai no leilão de fechamento, a `P(T_fim)`.
- **Custo:** 12,5 pts por ida e volta, 1 contrato.

## As 6 regras de gestão (parâmetros fixos)

| Regra | Stop | Alvo | Ideia |
|---|---|---|---|
| `G0_SEM` | nenhum | nenhum; sai no fim do dia | referência |
| `G1_CURTO` | 0,10·A | 0,20·A | o stop apertado que é estopado |
| `G2_MEDIO` | 0,25·A | 0,50·A | meio-termo |
| `G3_LARGO` | 0,50·A | 1,00·A | "bala na agulha" com alvo |
| `G4_LARGO_SEM_ALVO` | 0,50·A | nenhum; sai no fim do dia | deixar andar |
| `G5_MOVEL` | 0,50·A, móvel | nenhum; sai no fim do dia | deixar andar e proteger o ganho |

Como o stop móvel da `G5_MOVEL` anda:

- Começa a 0,50·A da entrada.
- Ao fim de cada barra, **depois** de checar se o stop foi tocado nela, ele sobe para
  (maior máxima desde a entrada − 0,50·A) na compra. Na venda, desce para (menor mínima
  desde a entrada + 0,50·A).
- O stop nunca recua.

### Medida comum: o risco (R)

A comparação justa entre stops de tamanhos diferentes é por **unidade de risco**:

- **1 R** = a distância do stop. Na `G0_SEM`, que não tem stop, vale 0,50·A.
- **Resultado em R** = (pontos da operação − 12,5) / distância do stop em pontos.

Isso equivale ao que o trader faz na prática: um stop maior com um lote menor, para
arriscar o mesmo valor em R$. Ganhar 1 R é ganhar o que se arriscou.

A medida também mostra o custo com honestidade. Com A perto de 2.000 pts, os 12,5 pts de
custo pesam assim:

- **G1_CURTO:** cerca de 0,06 R por operação (stop de 200 pts);
- **G3_LARGO:** cerca de 0,0125 R (stop de 1.000 pts).

O relatório também mostra o resultado em pontos e em R$ para 1 contrato. Mostra ainda o
acerto, o payoff, o fator de lucro, o rebaixamento, a maior sequência de perdas e o
resultado por ano.

## Parte A: gestão com entradas aleatórias

- **Entradas:**
  - Em cada pregão válido, 50 entradas independentes.
  - Horário sorteado entre os minutos das 09:30 às 15:59; direção sorteada (compra ou
    venda, 50% cada).
  - Semente fixa `20261210`.
  - Cada entrada é simulada sozinha, com uma posição só.
  - **As mesmas entradas passam pelas 6 regras.**
- **Placebo sem memória:**
  - Para cada pregão, monta-se uma versão embaralhada do dia: as variações de fechamento
    a fechamento das barras de 1 min são sorteadas em outra ordem.
  - Cada barra mantém a máxima e a mínima relativas à sua abertura.
  - Isso mantém a volatilidade do dia e destrói a memória.
  - São 20 embaralhamentos por pregão (semente `20261211`), com as mesmas entradas e as
    mesmas regras.
  - O placebo também mede o viés da própria simulação (stop antes do alvo na mesma barra,
    saída pela abertura), que pesa mais nos stops curtos.
- **Estatística:**
  - Para cada regra e cada pregão: média do resultado bruto em R nas entradas reais, menos
    a mesma média no placebo. Chamamos essa diferença de **D**.
  - Teste t bicaudal da média de D entre os pregões, com correção de Holm entre as
    6 regras.
- **Uma regra tem gestão com vantagem se tiver tudo:**
  - D médio > 0 com p < 0,05 depois de Holm;
  - D médio > 0 em pelo menos 4 dos 5 anos;
  - D médio maior que o custo da regra em R. Abaixo disso, a vantagem existe, mas o custo
    a come.
- Uma regra com D significativamente **negativo** também é resultado: é a gestão a evitar.

## Parte B: gestão aplicada à NAV

- **Entradas:** as da NAV, exatamente como no
  [pré-registro da noise area](2026-12-preregistro-noise-area.md) (`noise.simular`, mesmo
  horário, direção e preço).
- **Saídas:** a saída original da NAV (VWAP e faixa) é trocada por cada regra de G1 a G5,
  num total de 5 variantes.
- **Fluxo:**
  - Na NAV original, uma nova entrada só acontece depois da saída.
  - Com uma gestão nova, a posição pode ficar aberta mais tempo. As entradas da NAV que
    surgirem com uma posição aberta são ignoradas.
  - Continua uma posição por vez.
- **Uma variante segue para o acompanhamento à frente se tiver tudo:**
  - líquido médio por operação > 0;
  - teste t unilateral do resultado por pregão com p < 0,05 **depois de Holm** entre as
    5 variantes;
  - resultado melhor que a direção aleatória (p < 0,05), com os mesmos horários de entrada
    e a mesma gestão;
  - líquido positivo em pelo menos 4 dos 5 anos.

## Múltiplos testes

Estes 5 anos já receberam 20 testes: 6 de momentum, 2 de noise area e 12 do lote. Este
estudo soma 11: 6 regras da Parte A e 5 variantes da Parte B. O relatório mostra o DSR
com **N = 31**, como informação.

## O que acontece com cada resultado

- **A Parte A achou uma gestão com vantagem:** ela vira a gestão padrão dos próximos
  estudos de entrada do Cardume. Isso não autoriza operar, porque falta uma entrada com
  vantagem.
- **A Parte A deu D negativo para os stops curtos:** a hipótese do stop de livro fica
  confirmada nos dados. A gestão curta fica vetada nos estudos futuros.
- **Uma variante da Parte B passou:** ela entra no acompanhamento à frente, a partir do
  primeiro pregão depois do resultado. As regras de parada serão calculadas como as da
  NAV, em adendo ao [pré-registro do acompanhamento](2026-12-preregistro-acompanhamento.md)
  escrito antes de olhar os dados novos. Como os 5 anos já foram muito usados, só os dados
  novos confirmam.
- **Nada passou:** fica publicado como resultado negativo. A conclusão será que, no WIN,
  stop largo e stop móvel não criam vantagem sozinhos; a vantagem, se existir, tem de vir
  da entrada.

## Implementação

O código fica em `python/cardume_validacao/gestao.py`, com o comando
`cardume-validacao gestao`, e tem testes antes de rodar. Os testes conferem:

- o stop móvel;
- a medida em R;
- o embaralhamento, que preserva a amplitude de cada barra;
- a parada opcional: num passeio aleatório sintético, o D médio de todas as regras fica
  perto de zero.

O resultado vai citar o commit do código usado.
