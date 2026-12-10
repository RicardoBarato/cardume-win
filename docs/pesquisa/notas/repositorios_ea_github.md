# Os 10 repositórios de EA com mais estrelas no GitHub — o que serve para o Cardume

*Leitura feita em 2026-12-10 pela API do GitHub (README, árvore e arquivos-chave), sem
clonar e sem executar código de terceiros. Estrelas e licenças da data da leitura.*

## Resumo

**Nenhum dos 10 mostra uma vantagem validada fora da amostra.** Os que mostram curvas
bonitas otimizaram e testaram nos mesmos dados, ou ganham com grid/martingale sem stop.
Dois admitem por escrito que não acharam vantagem. Um deles relata um estudo
pré-registrado com 10.240 variantes de rompimento da abertura que não bateu entradas
aleatórias, o mesmo tipo de resultado que tivemos no WIN.

Nenhum tem bateria de testes estatísticos como a nossa. O que eles têm de melhor é
**engenharia de execução e de risco**, e é isso que vale aproveitar.

**Fork: não recomendado.** Nenhum projeto serve de base para o Cardume: são de Forex/ouro,
pensados para hedging, com dezenas de parâmetros. O caminho é reimplementar ideias
pontuais com testes, citando a origem (e mantendo o aviso de copyright quando um trecho
de código for copiado de licença compatível).

## Os 10

| # | Repositório | ★ | O que é | Licença | Evidência de lucro |
|---|---|---|---|---|---|
| 1 | [EA31337/EA31337](https://github.com/EA31337/EA31337) | 1.401 | Robô multiestratégia, MT4/MT5, Forex | GPL-3.0 | Backtests 2017–2021 publicados, inclusive anos perdedores; otimizado nos mesmos dados |
| 2 | [geraked/metatrader5](https://github.com/geraked/metatrader5) | 728 | 11 EAs de indicadores | MIT | Um backtest por EA, escolhido a dedo; os READMEs admitem que só ganham com grid |
| 3 | [EarnForex/PositionSizer](https://github.com/EarnForex/PositionSizer) | 623 | Cálculo de lote pelo risco + execução | Apache-2.0 | Não se aplica (ferramenta) |
| 4 | [dingmaotu/mql4-lib](https://github.com/dingmaotu/mql4-lib) | 595 | Biblioteca base MQL4/5 | Apache-2.0 | Não se aplica; parte de trade só MQL4; parada desde 2024 |
| 5 | [AminHP/gym-mtsim](https://github.com/AminHP/gym-mtsim) | 527 | Simulador do MT + ambiente de RL em Python | MIT | Não se aplica; executa tudo no fechamento da barra |
| 6 | [yulz008/GOLD_ORB](https://github.com/yulz008/GOLD_ORB) | 356 | Rompimento da abertura no ouro (H1) | sem licença | Duas imagens de relatório, sem período nem custos |
| 7 | [francomascareloai/EA_SCALPER_XAUUSD](https://github.com/francomascareloai/EA_SCALPER_XAUUSD) | 331 | Pesquisa de scalper no ouro | PolyForm Noncommercial | Encerrado "sem edge comprovado"; achou look-ahead no próprio código |
| 8 | [EA31337/EA31337-classes](https://github.com/EA31337/EA31337-classes) | 285 | Framework do EA31337 | GPL-3.0 | Não se aplica; ~70 testes em MQL |
| 9 | [elrizwiraswara/nyao_scalper_mt5](https://github.com/elrizwiraswara/nyao_scalper_mt5) | 285 | Scalper de tendência no ouro (M5) | BSD-3 | O mais honesto: placebo de direção aleatória, 2022–2024 negativo |
| 10 | [landim32/LadinoBot](https://github.com/landim32/LadinoBot) | 208 | Robô brasileiro para mini contratos da B3 | GPL-3.0 | Um vídeo de 1 mês; arquivado desde 2020 |

## O que adotar no Cardume

**Execução e risco no EA** (a fazer quando houver estratégia aprovada):

1. **Portão antes de cada ordem, com motivo explícito** (EA31337-classes, `Trade.mqh`):
   um conjunto de estados que bloqueiam a entrada (spread alto, sem dinheiro, limite do dia
   atingido, terminal desconectado, fora do horário), registrado no log só quando muda.
2. **Máquina de horários com três marcos** (LadinoBot): início, fim de novas entradas e
   zeragem forçada; reinício diário.
3. **Travas diárias em R$** (LadinoBot) e **contagem de operações por dia** (EA31337-classes).
4. **Lote pelo risco usando o valor do tick do próprio símbolo** (PositionSizer:
   `SYMBOL_TRADE_TICK_VALUE_LOSS` em futuros) e **custo contado nas duas pontas**.
   Com uma diferença importante: o PositionSizer **arredonda para 1 contrato** quando o risco
   não comporta nem um; o Cardume deve **não operar** nesse caso.
5. **Livro-caixa de custos montado pelas transações** (LadinoBot, `OnTradeTransaction`).
6. **Escolha automática do tipo de preenchimento** (IOC/FOK/RETURN) e repetição limitada em
   requote/timeout (geraked, EA31337-classes).
7. **Estado gravado em arquivo** para sobreviver a reinício do terminal (nyao).

**Validação e pesquisa:**

8. **Placebo de direção aleatória com os mesmos horários de entrada** (nyao). Já temos um
   comparativo aleatório; vale acrescentar esta forma, que isola a direção.
9. **Paridade EA ↔ Python** (ideia do EA_SCALPER): exportar os sinais do EA no testador e
   comparar barra a barra com o Python. É o passo que falta antes dos plugins ROD_F e NAV.
10. **Testador orquestrado por `.ini`, gravando o commit no relatório** e **log do equity
    mínimo por barra** (nyao). Já usamos `.ini`; falta o commit e o equity.
11. **Testes unitários em MQL5** como scripts que falham no início (EA31337-classes) e
    **CI só de compilação** do MQL5 (EA31337).

## O que evitar (todos caem nisso)

- Grid, martingale e "ignorar stop".
- Dezenas de parâmetros (um deles tem 191) e otimização da própria escolha de estratégia.
- Otimizar e mostrar o resultado no mesmo período; publicar "o melhor SET".
- Arredondar preço para o tick com `MathMod` em double; valores fixos no código (como o
  valor do ponto); operar sem número mágico; hora pela barra em vez do relógio do servidor.
- Divulgar lucro de um mês.
- Walk-forward que só fatia uma lista fixa de trades sem reotimizar, e aprova com
  resultado negativo dentro e fora da amostra (EA_SCALPER).
- DSR calculado sobre Sharpe anualizado (infla a significância). **O nosso está certo:**
  `metricas.py` usa Sharpe não anualizado e a variância entre as variantes.

## Licenças

- **Podemos copiar código, mantendo o aviso de copyright:** EA31337 e EA31337-classes
  (GPL-3.0), LadinoBot (o arquivo LICENSE é GPL-3.0; o README fala em GPLv2), geraked e
  gym-mtsim (MIT), PositionSizer e mql4-lib (Apache-2.0), nyao (BSD-3).
- **Só ideias:** GOLD_ORB (sem licença) e EA_SCALPER_XAUUSD (PolyForm Noncommercial, que
  proíbe uso comercial e ao vivo).
