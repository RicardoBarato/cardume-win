# Pré-registro: varrida de stops no WIN

*Escrito em 2026-12-10, antes de calcular qualquer número sobre varridas. Mudanças só por
adendo datado, antes de olhar o resultado.*

## A hipótese

A hipótese vem da experiência do mantenedor:

> O preço vai até onde estão os stops, executa todos e, em poucos minutos, volta como se
> nada tivesse acontecido.

O [estudo de gestão](2026-12-resultado-gestao.md) deu um indício fraco nessa direção: o
stop curto foi um pouco pior que o placebo, sem significância. Ele não olhou para os
lugares onde os stops ficam. Este estudo olha.

## Por que é uma pergunta separada

Uma varrida é um rompimento que falha logo:

- o preço passa de um nível onde se espera que haja stops;
- em poucos minutos, ele volta para dentro.

Dois fatores podem explicar uma volta dessas:

1. **Os stops no nível:** a hipótese.
2. **A reversão geral de curto prazo** do preço, que aconteceria em qualquer lugar.

O placebo embaralhado mede as duas coisas juntas contra um preço sem memória. O **teste
prático** (Parte 2) mede o que importa para o robô: se dá para ganhar entrando a favor da
volta, depois do custo.

## Dados e convenções

São as do [lote](2026-12-preregistro-lote.md) e do [estudo de gestão](2026-12-preregistro-gestao.md):

- **Série:** `WIN@N` em barras de 1 min, de 2021-12-09 a 2026-12-08, com as mesmas
  exclusões.
- **A** = amplitude média dos 20 pregões anteriores.
- **Custo:** 12,5 pts por ida e volta.
- **Pregão contínuo:** sem a barra do leilão.
- **Limitação:** as varridas de verdade acontecem em segundos. Em barras de 1 min, elas
  aparecem como pavio. O que acontece dentro do minuto não é visto. Os ticks gravados
  desde dezembro de 2026 servirão para refazer o estudo com mais detalhe no futuro.

### Os três níveis (onde se espera que haja stops)

| Nível | Topo / fundo | Vale a partir de |
|---|---|---|
| `N1_30MIN` | máxima / mínima das 30 barras anteriores | 10:00 |
| `N2_DIA` | máxima / mínima do dia até a barra anterior | 10:00 |
| `N3_ONTEM` | máxima / mínima do pregão anterior | 09:30 |

### Definição de varrida (fixa)

Varrida de **topo** (a de fundo é simétrica):

1. **Rompimento:** uma barra entre 10:00 e 17:00 (09:30 para N3) tem máxima ≥ nível +
   **0,03·A**. Com A perto de 2.000 pts, são cerca de 60 pts, ou 12 ticks.
2. **Volta:** em até **10 barras**, contando a do rompimento, alguma barra **fecha abaixo
   do nível**.
3. **Extremo da varrida:** a maior máxima entre o rompimento e a volta.

Regras de contagem:

- Cada nível conta no máximo um rompimento de topo e um de fundo por janela.
- Depois de um rompimento, o mesmo lado daquele nível só volta a contar quando o nível
  mudar (N1 e N2) ou no dia seguinte (N3).
- No N2, um rompimento do topo do dia cria um topo novo. Isso é esperado: conta o
  primeiro rompimento de cada novo extremo, com a mesma regra de 0,03·A.

## Parte 1: o WIN varre mais que o acaso?

- **Medida:** para cada nível e cada pregão, a **taxa de volta** = varridas ÷ rompimentos.
- **Placebo:** o mesmo pregão embaralhado, como no estudo de gestão.
  - As barras são sorteadas em outra ordem, cada uma com a sua amplitude.
  - São 20 embaralhamentos por pregão, com a semente `20261212`.
  - Os níveis são recalculados no caminho embaralhado.
  - O nível N3, do pregão anterior, fica igual. O caminho embaralhado sai da mesma
    abertura.
- **Estatística:**
  - Por pregão: taxa real menos a taxa média do placebo. Entram só os pregões com pelo
    menos um rompimento real e com rompimentos no placebo.
  - Teste t bicaudal entre os pregões, com Holm entre os 3 níveis.
- **O WIN varre mais que o acaso num nível se tiver tudo:**
  - diferença > 0 com p < 0,05 depois de Holm;
  - diferença > 0 em pelo menos 4 dos 5 anos.
- **O relatório mostra também:** o número de rompimentos e varridas por dia, a taxa real
  e a do placebo, e o tamanho médio do pavio, em pts e em A.

## Parte 2: dá para ganhar entrando depois da varrida?

Uma regra por nível (`V1_30MIN`, `V2_DIA`, `V3_ONTEM`), com parâmetros fixos:

- **Entrada:** na varrida de topo, **venda** a mercado no fechamento da barra da volta,
  pelo preço `P(h)` logo depois dela. Na varrida de fundo, compra.
- **Stop:** o mais longe entre
  - o extremo da varrida + 1 tick, e
  - **0,25·A** da entrada, a regra de projeto que saiu do estudo de gestão.
- **Alvo:** 2 vezes a distância do stop.
- **Saída:** stop, alvo ou leilão de fechamento. Vale a mesma convenção de barras: se a
  barra abre além do nível, sai pela abertura; se stop e alvo cabem na mesma barra, conta
  o stop.
- **Limites:** uma posição por vez por regra e no máximo **3 operações por dia**. Sem
  entradas depois das 17:00.

### Critério para seguir ao acompanhamento à frente

É o mesmo da Parte B do estudo de gestão. É preciso ter tudo:

- líquido médio por operação > 0;
- t unilateral do resultado por pregão com p < 0,05 **depois de Holm** entre as 3 regras;
- resultado melhor que a direção aleatória (p < 0,05), com os mesmos horários e a mesma
  gestão;
- líquido positivo em pelo menos 4 dos 5 anos.

O relatório mostra acerto, payoff, fator de lucro, rebaixamento, maior sequência de
perdas, resultado por ano e total em R$. Mostra também o DSR com **N = 37**, como
informação.

## Múltiplos testes

Já houve 31 testes nesses dados. Este estudo soma 6: 3 níveis na Parte 1 e 3 regras na
Parte 2. Total: **37**.

## O que acontece com cada resultado

- **A Parte 1 passa e a Parte 2 não:** o WIN varre mais que o acaso, mas não o suficiente
  para pagar o custo com entrada a mercado. A varrida vira **filtro**: por exemplo, não
  colocar stop exatamente no nível; essa ideia exigiria estudo próprio.
- **Uma regra da Parte 2 passa:** ela entra no acompanhamento à frente, com regras de
  parada fixadas em adendo antes dos dados novos. Os 5 anos já foram muito usados, então
  só os dados novos confirmam.
- **A Parte 1 dá diferença negativa:** o WIN continua o movimento depois de romper os
  níveis mais que o acaso. Isso vai contra a hipótese e a favor dos rompimentos, como
  ROMPE_ANT e NAV.
- **Nada passa:** fica publicado como resultado negativo.

## Implementação

O código fica em `python/cardume_validacao/varrida.py`, com o comando
`cardume-validacao varrida`. Ele reaproveita o placebo e a simulação de saída do estudo
de gestão e tem testes antes de rodar. Os testes conferem:

- a detecção de rompimento e volta em pregões sintéticos;
- a regra de um rompimento por nível;
- o stop mínimo de 0,25·A;
- num passeio aleatório, uma diferença perto de zero contra o placebo.

O resultado vai citar o commit do código usado.
