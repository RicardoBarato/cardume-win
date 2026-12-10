# Pré-registro — momentum de fim de dia no WIN (Fase 1)

*Escrito em 2026-12-10, **antes** de calcular qualquer retorno. Nada aqui muda depois
de ver resultado; mudanças só por adendo datado, também antes de olhar resultado.*

Até aqui, olhei só a **estrutura** das barras: quantas existem e o horário da primeira e
da última barra de cada pregão. Nenhum preço, retorno ou resultado foi calculado.

## Hipótese

Em mais de 60 futuros, de 1974 a 2020, o retorno do dia até cerca de 30 minutos antes do
fechamento prevê o retorno da última meia hora, no mesmo sentido (Baltussen, Da, Lammers
& Martens, 2021; Gao, Han, Li & Zhou, 2018). O Ibovespa não entrou nesses estudos. A
pergunta é se o efeito existe no WIN e se paga o custo. Resumo da literatura em
[notas/estrategias_intraday.md](notas/estrategias_intraday.md), seção Q1.

## Dados

- `WIN@N` (troca de contrato no vencimento, **sem ajuste**), barras de 1 minuto da
  corretora, de **2021-12-09 a 2026-12-08**: 1.247 pregões.
- As regras não têm parâmetro ajustável, então a amostra inteira é teste. A escolha da
  regra veio da literatura, não destes dados.

### Horário de cada pregão (só pela estrutura das barras)

- Fim da sessão regular `T_fim`: **18:25** se o dia tem barra começando entre 18:00 e
  18:24; senão **17:55** se tem barra entre 17:30 e 17:54; senão o dia é excluído. Barras
  a partir de 18:25 (negociação estendida) são ignoradas.
- `P(h)` = fechamento da última barra de 1 min que **começa antes** de *h*.
- `P_fim` = `P(T_fim)`; `P_fim_ant` = o mesmo no pregão anterior.

### Exclusões

- Dia de vencimento do WIN e o pregão seguinte: a série troca de contrato sem ajuste e o
  retorno desde o fechamento anterior fica falso. Mesma regra de vencimento da Fase 2.
- Pregão que não começa até 09:10 (ex.: Quarta-Feira de Cinzas, que abre às 13:00).
- Dia sem barra nos 10 minutos anteriores a algum dos horários usados.

## Sinais e janelas (6 variantes, todas contadas)

Retornos em log. Duas janelas de operação:

| Janela | Sinal medido até | Operação |
|---|---|---|
| **F** (fim do futuro) | `T_fim − 30 min` | de `T_fim − 30` até `T_fim` |
| **V** (fim do à vista) | `T_fim − 55 min` | de `T_fim − 55` até `T_fim − 25` (última meia hora do Ibovespa à vista, antes do call de fechamento) |

Três sinais, cada um nas duas janelas:

| Sinal | Definição | Origem |
|---|---|---|
| **ROD** | ln(P(início da janela) / `P_fim_ant`) | Baltussen et al., o mais forte |
| **PMH** | ln(P(09:30) / `P_fim_ant`): primeira meia hora com o overnight | Gao et al. |
| **CONC** | opera só quando ROD e PMH têm o mesmo sinal | Baltussen et al., Tabela 6 |

Regra de operação: 1 contrato no sentido do sinal (sinal = 0 não opera) na abertura da
janela, pelo preço `P(início)`, e saída no fim da janela, pelo preço `P(fim)`. Sem stop.
Resultado em pontos por operação.

**Custo: 12,5 pontos por ida e volta**, o mesmo da Fase 2: taxas B3 mais 1 tick de
escorregamento por lado (`cardume-validacao custos`). A sensibilidade a 5 e a 20 pontos
será mostrada, mas não decide nada.

## Testes

1. **Previsibilidade** (só ROD e PMH, 4 regressões): r_janela = a + b·sinal, erro padrão
   robusto (HC1). Informativo.
2. **Dinheiro** (as 6 variantes): resultado líquido médio por operação, teste t
   unilateral (H1: líquido > 0) sobre a série diária, **Holm** para as 6, nível 5%.
3. **Referências:** "sempre comprado" na mesma janela e direção aleatória (benchmark do
   Cardume). Mostradas ao lado.
4. **Estabilidade:** resultado líquido por ano (2022 a 2026; dez/2021 entra em 2022).
5. **Seleção:** DSR da melhor variante, contando as 6 (matriz dia × variante, com 0 nos
   dias sem operação), e PBO por CSCV com 16 blocos.

## Critério de aprovação

Uma variante vira **candidata da Fase 1** só se cumprir **tudo**:

- teste 2 significativo depois de Holm;
- DSR ≥ 0,95 contando as 6 variantes;
- líquido positivo em pelo menos 4 dos 5 anos;
- bruto médio acima do "sempre comprado" na mesma janela.

Se passar mais de uma, fica a de maior DSR. A candidata ainda precisa:

1. ser implementada como plugin no EA e reproduzir o resultado no testador do MT5
   (`WIN@N`, OHLC de 1 min), com diferença por operação explicada;
2. passar pela incubação em demo antes de qualquer conta real.

Se nenhuma passar, o resultado negativo é publicado e a Fase 1 vai para a segunda
candidata (noise area + VWAP), com novo pré-registro.

## O que este estudo não consegue dizer

- Sai pelo preço da barra de 1 min, não pela fila real: o escorregamento de 1 tick por
  lado é uma suposição. No WIN líquido do fim do dia ela é razoável, mas não medida.
- O ganho por operação esperado pela literatura é de poucos pontos-base, da ordem do
  custo. "Não passou" pode querer dizer "existe, mas não paga".
- Cerca de 1.200 pregões dão poder para detectar um Sharpe anual de cerca de 1 ou mais (t ≈ Sharpe × √anos);
  efeitos menores podem passar despercebidos.

---

## Adendo 1 — 2026-12-10, antes de qualquer resultado com dados reais

**O que mudou:** a variância dos Sharpe usada no DSR.

**Por quê:** no teste com dados sintéticos (`test_momentum_acha_efeito_plantado_e_nao_inventa`),
um efeito plantado forte (líquido de +30 pontos por operação, t = 8,8) teve DSR de
apenas 0,80. O DSR usa a variância dos Sharpe entre as variantes testadas como medida
de "quanto a sorte espalha os resultados". Com 6 variantes fixadas de antemão, e não
garimpadas, essa dispersão mede diferenças **reais** entre elas: janela F contra V,
operar todo dia contra só na concordância, o custo pesando diferente. Isso infla o
"Sharpe de sorte" até barrar qualquer efeito.

**Nova regra:** variância sob a hipótese nula, 1/(T − 1), com T = número de pregões
(Bailey & López de Prado, 2014, eq. do PSR com Sharpe verdadeiro zero), e N = 6. A
versão com a dispersão observada continua na tabela (`dsr_var_observada`), só como
informação.

**O teste com dados reais ainda não foi rodado.** Nada mais mudou.
