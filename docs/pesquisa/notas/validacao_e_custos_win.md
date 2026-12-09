# Validação robusta de backtests intraday + especificações e custos reais do mini índice (WIN) na B3

Data da pesquisa: 2026-12-09. Convenção: cada fato tem uma URL. Itens marcados **[conhecimento prévio, não re-buscado]** vêm de literatura conhecida cuja URL eu não abri nesta sessão. O redator deve tratá-los como "provável, mas verificar". Itens marcados **[cálculo próprio]** são derivados de números citados.

---

## 1. Protocolo de validação: walk-forward, holdout fora da amostra, Monte Carlo de trades, estabilidade de parâmetros

### Takeaway
Um protocolo defensável para um robô de WIN em camadas: (1) congelar um holdout final que nunca é tocado; (2) otimizar com walk-forward (ou CPCV) no restante; (3) medir o overfitting da busca inteira com PBO/CSCV e deflacionar o Sharpe pelo número de tentativas (DSR); (4) aplicar estresse de Monte Carlo sobre a lista de trades e exigir um platô de parâmetros, não um pico. O forward test nativo do MT5 só faz um único split IS/OOS e não substitui esse protocolo.

### Cited Findings
- O forward test nativo do MT5 divide o período em 1/2, 1/3, 1/4 ou numa data customizada, e sempre usa a parte final como teste: "Always the second (latest) part of the total period is taken for the forward testing." A primeira parte serve para otimizar e a segunda para verificar os parâmetros escolhidos. — [MetaTrader 5 Help: Strategy Testing](https://www.metatrader5.com/en/terminal/help/algotrading/testing)
- O MT5 oferece dois algoritmos de otimização, "Slow complete algorithm" (força bruta) e "Fast genetic based algorithm". O critério customizado vem de `OnTester()`, que pode devolver o valor negado para minimizar. Os frames ficam disponíveis via `OnTesterInit/OnTesterPass/OnTesterDeinit`, o que permite exportar todas as passadas para análise externa. — [MQL5 Docs: Testing Trading Strategies](https://www.mql5.com/en/docs/runtime/testing)
- Walk-forward anchored vs. rolling **[conhecimento prévio, não re-buscado]**:
  - Anchored: o início do in-sample (IS) fica fixo e a janela cresce. Dá mais dados e estabilidade, mas reage devagar a mudança de regime.
  - Rolling: janela IS de tamanho fixo que desliza. Adapta mais rápido, mas é mais ruidosa.
  - Prática comum: razão IS:OOS entre 3:1 e 5:1, com OOS concatenado formando a curva "real".
  - Métrica usual: Walk-Forward Efficiency = retorno anualizado OOS / retorno anualizado IS. Valores ≥ 0,5–0,6 são tidos como aceitáveis (heurística de Pardo, *The Evaluation and Optimization of Trading Strategies*, 2008).
- Monte Carlo de trades **[conhecimento prévio, não re-buscado]**:
  - (a) Reshuffle (permutação da ordem dos trades): o lucro final não muda, mas a distribuição de drawdown máximo e de sequência de perdas muda. Serve para dimensionar o risco.
  - (b) Bootstrap com reposição: gera a distribuição de lucro, Sharpe e DD. Usar block bootstrap por dia para preservar autocorrelação intradiária.
  - (c) Skip trades: remover aleatoriamente 5–20% dos trades simula ordens não executadas e latência.
  - (d) Perturbação de custos e slippage: somar ±1–2 ticks por lado.
  - Critério típico: usar o percentil 95 do DD simulado para dimensionar o capital e exigir lucro > 0 no percentil 5.

### Inferences
- Protocolo recomendado (implementável):
  1. Dados: ticks reais (MT5 "Every tick based on real ticks") de pelo menos 3–5 anos, por contrato individual com rolagem explícita (ver seção 3).
  2. Holdout final: os últimos 6–12 meses, nunca usados em otimização. Usar uma vez só e registrar.
  3. No restante, rodar walk-forward rolling com IS de 12 meses e OOS de 3 meses (ou anchored), reotimizando a cada passo com espaço de parâmetros pequeno, de 2 a 4 parâmetros.
  4. Exportar todas as passadas da otimização (matriz trials × retornos diários) e calcular PBO via CSCV e DSR com N = número efetivo de configurações testadas.
  5. Superfície de sensibilidade: escolher o centro de um platô. Regra prática: vizinhos ±1 passo devem manter ≥ 70–80% do lucro do ótimo, e o critério deve ser algo como Sharpe ou lucro/DD, não lucro bruto.
  6. Monte Carlo sobre os trades OOS concatenados.
  7. Incubação: demo ou conta real com 1 contrato por 1–3 meses, comparando slippage real com o modelado.
- Para estratégias intraday que zeram no fim do dia, o "label" de cada trade não atravessa dias. Purging por dia mais um embargo de 1 dia basta, o que simplifica a CPCV.

### Gaps
- Não busquei fontes primárias para a razão IS/OOS ideal nem para os limiares de WFE; são heurísticas da literatura prática (Pardo), não resultados formais.

---

## 2. Deflated Sharpe Ratio, PBO/CSCV, CPCV com purging/embargo, comprimento mínimo de backtest, testes múltiplos

### Takeaway
DSR e PBO são as duas ferramentas centrais e são simples de implementar em numpy/scipy:
- DSR corrige o Sharpe pelo número de tentativas e pela não-normalidade.
- PBO estima a probabilidade de que a melhor configuração in-sample fique abaixo da mediana fora da amostra.
- CPCV gera muitos caminhos OOS em vez de um só.
- Harvey & Liu sugerem que a barreira de t-stat seja cerca de 3, e não 2, quando há muitos testes.

### Cited Findings
- **PBO / CSCV**: Bailey, Borwein, López de Prado & Zhu, "The Probability of Backtest Overfitting", propõem estimar PBO "through a numerical method that we call combinatorially symmetric cross-validation (CSCV)". Publicado no *Journal of Computational Finance* 20(4), DOI 10.21314/jcf.2016.322, SSRN 2326253. — [SSRN 2326253](https://papers.ssrn.com/abstract=2326253); [Risk.net](https://www.risk.net/2471206)
- **Algoritmo CSCV** **[conhecimento prévio, não re-buscado]**:
  1. Montar a matriz M (T observações × N configurações).
  2. Dividir em S blocos contíguos, com S par (ex.: S = 16 → C(16,8) = 12.870 combinações).
  3. Para cada combinação, metade dos blocos vira IS e a outra metade OOS. Achar o melhor n* no IS e calcular seu rank relativo ω no OOS.
  4. Calcular o logit λ = ln(ω/(1−ω)).
  5. PBO = fração das combinações com λ ≤ 0.
  - O paper também propõe diagnósticos: degradação de performance (regressão OOS vs. IS), probabilidade de perda e dominância estocástica.
- **Deflated Sharpe Ratio**: Bailey & López de Prado, "The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality", *Journal of Portfolio Management* 40(5), pp. 94–107 (2014). Corrige "Selection bias under multiple testing and non-Normally distributed returns". — [SSRN 2460551](https://papers.ssrn.com/abstract=2460551)
- **Fórmulas** **[conhecimento prévio, não re-buscado; conferir no paper]**:
  - PSR(SR*) = Φ( (SR̂ − SR*)·√(T−1) / √(1 − γ₃·SR̂ + ((γ₄−1)/4)·SR̂²) ), onde γ₃ é a assimetria, γ₄ a curtose (não-excesso) e T o número de observações. O SR é não anualizado, na frequência das observações.
  - DSR = PSR(SR₀), com SR₀ = √V[{SR̂ₙ}] · ( (1−γ)·Φ⁻¹(1−1/N) + γ·Φ⁻¹(1−1/(N·e)) ), γ ≈ 0,5772 (Euler–Mascheroni), N = número de tentativas independentes e V a variância dos Sharpes entre as tentativas.
  - Regra usual: aceitar se DSR > 0,95.
- **Comprimento mínimo de backtest (MinBTL)** **[conhecimento prévio, não re-buscado]**: em Bailey, Borwein, López de Prado & Zhu, "Pseudo-Mathematics and Financial Charlatanism", *Notices of the AMS* 61(5), 2014 ([SSRN 2308659](https://papers.ssrn.com/abstract=2308659)), MinBTL ≈ 2·ln(N) / E[max SR]² (em anos). Exemplo do paper: com 5 anos de dados diários, não se deveriam testar mais que cerca de 45 configurações independentes. Acima disso, espera-se achar um SR IS de 1 com SR OOS esperado de 0.
- **CPCV com purging e embargo** **[conhecimento prévio, não re-buscado]**: López de Prado, *Advances in Financial Machine Learning* (Wiley, 2018), cap. 7 (purged K-fold + embargo) e cap. 12 (CPCV).
  - Dividir em N grupos e testar k grupos por split: são C(N,k) splits e φ = (k/N)·C(N,k) caminhos completos de backtest. Ex.: N = 6, k = 2 → 15 splits e 5 caminhos.
  - Purging remove do treino as observações cujo horizonte de label se sobrepõe ao teste.
  - Embargo remove cerca de h ≈ 0,01·T observações logo após cada bloco de teste.
- **Testes múltiplos** **[conhecimento prévio, não re-buscado]**: Harvey & Liu, "Backtesting", *JPM* 2015 ([SSRN 2345489](https://papers.ssrn.com/abstract=2345489)), propõem "haircut" do Sharpe via Bonferroni, Holm e BHY. Harvey, Liu & Zhu, "…and the Cross-Section of Expected Returns", *RFS* 2016, argumentam por uma barreira de t-stat ≈ 3,0.

### Inferences
- Para um robô de WIN, o N do DSR deve contar todas as variantes testadas: combinações da otimização genética, filtros adicionados e removidos, versões descartadas. Na prática, N chega facilmente a centenas ou milhares, e um SR anual de 1,5–2 IS pode cair para DSR < 0,95.
- A otimização genética do MT5 não reporta quantas configurações são "independentes". Um proxy é clusterizar as passadas pela correlação dos retornos diários e usar o número de clusters como N efetivo (abordagem que López de Prado discute em trabalhos posteriores **[conhecimento prévio]**).
- CSCV exige a série de P&L diária de cada passada. Gravar via `OnTester`/frames (`FrameAdd`) ou rodar as passadas em lote e exportar.

### Gaps
- Não reabri os PDFs para conferir literalmente as fórmulas de PSR/DSR/MinBTL nem o exemplo de "45 configurações". Verificar antes de publicar.
- O status de 2026 das implementações open-source de PBO/DSR está na seção 4.

---

## 3. MT5 Strategy Tester para B3: capacidades e limites

### Takeaway
O "Every tick based on real ticks" do MT5 usa os ticks históricos da corretora, o que é bom para WIN. Mas o tester tem limites importantes: não modela slippage (só atraso), não simula o livro de ofertas nem a fila, preenche ordens limite sem fila, usa o spread histórico e, por padrão, testa contratos de séries contínuas que exigem cuidado com a rolagem. Custos (emolumentos) precisam ser configurados ou subtraídos depois.

### Cited Findings
- Modos de ticks:
  - "Every tick": "the most accurate but the slowest mode".
  - "Every tick based on real ticks": "provides conditions close to real ones", usando ticks reais acumulados pela corretora, sem simulação.
  - Também existem "1 minute OHLC", "Open prices only" e "Math calculations".
  - — [MT5 Help: Testing](https://www.metatrader5.com/en/terminal/help/algotrading/testing)
- Validação dos ticks reais: os ticks da corretora são conferidos contra as barras de 1 minuto. Se divergem de máxima/mínima, primeiro ou último preço ou volume, os ticks da barra são descartados e o tester **gera** ticks sintéticos para aquela barra. O cache por símbolo é de 128.000 ticks, e `CopyTicks` além do cache não é corrigido. — [MQL5 Docs: Testing](https://www.mql5.com/en/docs/runtime/testing)
- Spread: "the spread is not modeled but is taken from historical data". Se o spread histórico for zero ou negativo, usa o último conhecido, e o spread é sempre tratado como flutuante. A documentação **não descreve modelagem de slippage**. — [MQL5 Docs: Testing](https://www.mql5.com/en/docs/runtime/testing)
- Atrasos de execução:
  - "No Delay" ("all orders are executed at requested prices without requotes").
  - "Random Delay" de 0–9 s, mais 0–9 s com 10% de chance.
  - "Fixed Delay", com opção de usar o ping medido ao servidor.
  - Para ordens pendentes, o atraso vale para a colocação, não para a execução.
  - — [MT5 Help: Testing](https://www.metatrader5.com/en/terminal/help/algotrading/testing)
- Margem e modelo de conta: há a opção "OTC and Exchange, netting or hedging". Em modelo Exchange, o gráfico mostra só equity, sem balance ou carga de depósito. É possível sobrescrever propriedades do símbolo de teste (volumes, modo de execução, margem) "no need to create a separate custom symbol". — [MT5 Help: Testing](https://www.metatrader5.com/en/terminal/help/algotrading/testing)
- Agentes e nuvem:
  - Agentes locais são, por padrão, um por núcleo, e agentes remotos podem ser adicionados sem limite.
  - A MQL5 Cloud Network tem limite de 4 GB de disco e de RAM por tarefa, e agentes remotos não usam DLL.
  - Ticks são gerados no próprio agente.
  - `Alert/SendMail/WebRequest` não executam no tester, e `Print` não executa durante a otimização (exceto em `OnInit`).
  - — [MQL5 Docs: Testing](https://www.mql5.com/en/docs/runtime/testing); [MT5 Help](https://www.metatrader5.com/en/terminal/help/algotrading/testing)

### Inferences (armadilhas práticas para WIN)
- **Série contínua vs. contrato individual**: corretoras brasileiras fornecem séries contínuas (ex.: "WIN$", "WIN$N", "WIN$D", conforme a corretora) **[conhecimento prévio, nomes variam por corretora]**.
  - Essas séries emendam contratos e criam saltos de preço na rolagem, com diferença de base entre vencimentos que pode passar de mil pontos.
  - Uma estratégia intraday que zera no dia sofre pouco, exceto em indicadores calculados sobre várias sessões (médias, VWAP multi-dia, ATR) e em gaps artificiais no dia da troca.
  - Recomendação: testar contrato a contrato (WINZ25, WING26…) e trocar alguns dias antes do vencimento, ou usar a série contínua só para sinais e checar os dias de rolagem.
- **Ticks reais disponíveis**: depende do histórico que o servidor da corretora guarda (muitas vezes poucos anos). Barras sem ticks válidos viram ticks sintéticos silenciosamente. Logar a porcentagem de barras sintéticas, que aparece no relatório/jornal do tester.
- **Sem livro de ofertas e sem fila**: funções `MarketBook*` não têm histórico de profundidade no tester **[inferência; a doc não afirma explicitamente]**.
  - Ordens limite são preenchidas quando o preço "toca" o nível, sem fila. Isso superestima o fill rate de scalpers que usam limite.
  - Exigir que o preço atravesse o nível em pelo menos 1 tick (5 pts) é um ajuste conservador.
- **Slippage não modelado**: ordens a mercado e stops executam no bid/ask do tick. Adicionar slippage manualmente (ex.: n ticks por lado no código do EA em modo tester, ou subtrair no pós-processamento).
- **Custos**: configurar a comissão no símbolo ou conta do tester (se a corretora/servidor permitir) ou subtrair R$/contrato/lado no pós-processamento (ver seção 6).
- **Fuso e horário**: o servidor MT5 das corretoras B3 normalmente usa horário de Brasília. Mudanças de horário de pregão (seção 5) alteram a janela de operação ao longo do histórico, então filtros "fechar às 17:50" precisam ser adaptados por período.
- **Netting**: contas B3 são netting, e o EA deve ser escrito para posição líquida única por símbolo. Testar com o mesmo modelo.

### Gaps
- Não encontrei documentação oficial afirmando explicitamente que o tester não tem histórico de profundidade de mercado nem descrição do algoritmo de preenchimento de ordens limite. Os itens acima são inferências da prática comum.
- Não verifiquei a disponibilidade e profundidade de ticks reais de WIN em servidores específicos (Clear, XP, Genial, etc.).

---

## 4. Ferramentas Python para analisar relatórios do MT5 e implementar PBO/DSR

### Takeaway
O pacote `MetaTrader5` lê histórico (ticks, barras, deals) do terminal, mas não roda o Strategy Tester. Os resultados do tester saem por relatório XML/HTML ou por arquivos gravados pelo próprio EA (`OnTester`/frames). Para PBO/DSR/CPCV, o mlfinlab agora é proprietário. Use implementação própria (poucas dezenas de linhas) ou alternativas open-source.

### Cited Findings
- mlfinlab (Hudson & Thames): o repositório atual é proprietário, "NOT open-source", com uso comercial proibido sem licença. Mirrors antigos ainda mostram BSD-3, mas estão desatualizados. Forks como `famlafl` continuam sob "all rights reserved". — [awesome.ecosyste.ms: hudson-and-thames/mlfinlab](https://awesome.ecosyste.ms/projects/github.com%2Fhudson-and-thames%2Fmlfinlab); [PyPI famlafl](https://pypi.org/project/famlafl/)
- `mlfinpy`: reimplementação clean-room open-source criada porque o mlfinlab ficou fechado. — [GitHub baobach/mlfinpy](https://github.com/baobach/mlfinpy)
- Pacote `MetaTrader5` para Python **[conhecimento prévio, não re-buscado]**: `initialize()`, `copy_ticks_range()`, `copy_rates_range()`, `history_deals_get()`, `history_orders_get()`, `symbol_info()`. Documentação em [mql5.com/en/docs/python_metatrader5](https://www.mql5.com/en/docs/python_metatrader5). Não há API para disparar ou ler o Strategy Tester.
- Alternativas open-source **[conhecimento prévio, não re-buscado; verificar status]**:
  - `pypbo` (GitHub esvhd/pypbo): PBO/CSCV, PSR, DSR, MinBTL.
  - `skfolio`: `CombinatorialPurgedCV`.
  - `timeseriescv` e `sklearn.model_selection.TimeSeriesSplit` (com parâmetro `gap`) para walk-forward simples.

### Inferences
- Pipeline sugerido:
  1. No EA, em modo tester, gravar cada trade (entrada, saída, preço, slippage assumido, contratos) e o P&L diário em CSV no `Common\Files` via `FileOpen(..., FILE_COMMON)`. Na otimização, usar `FrameAdd` para enviar o vetor de P&L diário de cada passada ao terminal.
  2. Em Python, usar pandas para montar a matriz dias × passadas e calcular métricas, PBO (CSCV, S = 16), DSR e Monte Carlo (numpy).
  3. Para relatórios manuais: no tester, exportar o relatório em XML (planilha) ou HTML e ler com `pandas.read_html` / `read_xml` **[conhecimento prévio]**.
- Escrever PBO e DSR do zero (numpy + scipy.stats.norm) evita dependência de licença e é auditável no projeto open-source.

### Gaps
- Não verifiquei em 2026 o estado de manutenção de pypbo, skfolio e mlfinpy, nem a licença exata do mlfinpy.

---

## 5. Especificações do contrato WIN (B3) e horários

### Takeaway
- WIN = Ibovespa × R$ 0,20 por ponto, tick de 5 pontos (R$ 1,00 por contrato), lote de 1.
- Vence em meses pares, na quarta-feira mais próxima do dia 15, com liquidação financeira.
- Desde 03/11/2026 (horário padrão dos EUA), o horário é: pré-abertura às 08:55, negociação de 09:00 a 18:25, ajuste apurado de 18:00 a 18:15, e o vincendo encerra às 18:00 no dia do vencimento.

### Cited Findings
- Objeto: Ibovespa. Código: WIN. Tamanho: pontos × R$ 0,20. Cotação em pontos de índice. Variação mínima: 5 pontos. Lote padrão: 1 contrato. Vencimentos: meses pares. Último dia de negociação: "quarta-feira mais próxima do dia 15 do mês de vencimento"; se não houver sessão nesse dia, a data passa para a sessão seguinte. Liquidação financeira. — [B3: Futuro Mini de Ibovespa](https://b3.com.br/pt_br/produtos-e-servicos/negociacao/renda-variavel/futuro-mini-de-ibovespa.htm); [B3 EN: Mini Ibovespa Futures](https://www.b3.com.br/en_us/products-and-services/trading/equities/mini-ibovespa-futures.htm)
- Tick = 5 pts × R$ 0,20 = R$ 1,00 por contrato. — [B3 Bora Investir: o que é mini índice WIN](https://borainvestir.b3.com.br/tipos-de-investimentos/renda-variavel/derivativos/o-que-e-mini-indice-win-e-por-que-ele-atrai-quem-esta-comecando-no-day-trade/)
- Código: WIN + letra do mês + 2 dígitos do ano (ex.: WINQ25 = agosto/2025). — [InvestNews: Mini-índice WIN](https://investnews.com.br/guias/mini-indice-win/); [Empiricus](https://www.empiricus.com.br/artigos/investimentos/mini-indice-winfut-tudo-que-voce-precisa-saber/)
- Letras **[convenção padrão de futuros, só Q confirmado acima]**: G = fev, J = abr, M = jun, Q = ago, V = out, Z = dez.
- Horário oficial na página PUMA da B3 (índices, sem data de vigência na página):

  | Fase | WIN / IND |
  |---|---|
  | Pré-abertura | 08:55 ("5 minutos antes do início da fase de negociação") |
  | Negociação | 09:00–18:25 |
  | Negociação estendida | a partir de 18:25 |
  | Vincendo no dia do vencimento | encerra às 18:00 |
  | Preço de ajuste | apurado de 18:00 a 18:15 (o ajuste do WIN é o do IND) |
  | Correções de operações | até 19:00 |

  — [B3: Horário de negociação – Derivativos – Índices](https://www.b3.com.br/pt_br/solucoes/plataformas/puma-trading-system/para-participantes-e-traders/horario-de-negociacao/derivativos/indices/)
- Mudança de 03/11/2026 (fim do horário de verão nos EUA em 01/11 e na Europa em 25/10): futuros de Ibovespa (IND/WIN) "passarão a negociar das 9h às 18h25 a partir de 3 de novembro". O mercado à vista não tem after-market, exceto em vencimento de opções. — [InfoMoney, out/2026](https://www.infomoney.com.br/mercados/b3-amplia-horario-de-funcionamento-3-novembro-2026-entenda/); [ADVFN, out/2026](https://br.advfn.com/jornal/2026/10/b3-muda-horarios-de-negociacao-e-amplia-sessao-de-contratos-futuros-em-novembro); [Suno](https://www.suno.com.br/noticias/b3-2026-fim-horario-verao/)
- A próxima mudança é esperada com o início do horário de verão dos EUA (14/03/2027), ainda a confirmar pela B3. — síntese de busca sobre [Suno](https://www.suno.com.br/noticias/b3-2026-fim-horario-verao/) / [melhorinvestimento.net](https://melhorinvestimento.net/noticias/horario-da-b3-novembro-2026) (não confirmado em fonte oficial)
- Circuit breaker do Ibovespa: queda de 10% suspende por 30 min; de 15% suspende por 1 h; de 20% suspende por prazo definido pela B3. Houve relatos de acionamento e de regras especiais em 26/10/2026 (primeiro desde 2020), com alteração temporária dos limites de oscilação dos futuros de Ibovespa e minicontratos. As fontes divergem: -10% → -15% vs. -15% → -20%. — [B3: Circuit breaker (EN)](https://www.b3.com.br/en_us/news/circuit-breaker.htm); [IstoÉ Dinheiro](https://istoedinheiro.com.br/circuit-breaker-bolsa-ultimo-acionamento-marco-2020); [Investalk/BB](https://investalk.bb.com.br/noticias/mercado/b3-aciona-circuit-break-pela-1-vez-desde-pandemia-e-suspende-negociacoes-a-vista-por-30-minutos); [Investidor10](https://investidor10.com.br/noticias/b3-altera-limites-em-meio-a-risco-de-circuit-breaker-123504/)
- Tabelas de leilões e túneis: a B3 publica versões periódicas (ex.: jun/2026). — [B3 Tabela de Leilões jun/2026 (PDF)](https://www.b3.com.br/data/files/FA/E0/7F/A6/B6E8E91064BF82E9AC094EA8/202606%20Tabela%20de%20Leiloes%20-%20Prazos%20-%20PORT.pdf)

### Inferences
- Datas de vencimento **[cálculo próprio pela regra; confirmar no calendário B3 por causa de feriados]**:

  | Contrato | Vencimento |
  |---|---|
  | WINZ26 | 16/12/2026 |
  | WING27 | 17/02/2027 (15/02 é segunda; Carnaval 2027 em 08–09/02, Cinzas 10/02) |
  | WINJ27 | 14/04/2027 |
  | WINM27 | 16/06/2027 |
  | WINQ27 | 18/08/2027 |
  | WINV27 | 13/10/2027 |
  | WINZ27 | 15/12/2027 |

- Prática de rolagem: a liquidez migra para o próximo vencimento alguns dias antes do vencimento, tipicamente na semana anterior ou na segunda/terça da semana do vencimento **[conhecimento prévio]**. Um robô deve trocar de contrato por regra fixa (ex.: N pregões antes) ou pelo volume relativo. A B3 também lista o instrumento de rolagem WI1 (ver tarifação).
- O robô não deve operar nos minutos 08:55–09:00 (pré-abertura, sem execução contínua) e deve encerrar posições antes das 18:00 no dia do vencimento, e idealmente antes de cerca de 18:20 nos outros dias.

### Gaps
- Não obtive o ofício circular oficial da B3 com a grade completa vigente desde 03/11/2026: horário de término da sessão estendida, call de fechamento, horário em vigor durante o horário de verão dos EUA (mar–nov/2026) e o que exatamente foi "ampliado".
- Não confirmei os limites de oscilação diária vigentes para WIN nem os parâmetros do túnel de leilão de 2026.
- Não confirmei a data em que a B3 mudará o horário em março/2027.

---

## 6. Custos: emolumentos B3, corretagem, impostos, margem, slippage

### Takeaway
Para pessoa física de baixo volume (≤ 25 WIN negociados por dia), o custo B3 do WIN em day trade é cerca de R$ 0,25 por contrato por lado (≈ R$ 0,50 ida e volta, ou 2,5 pontos, meio tick). Em operação não-day-trade é cerca de R$ 0,39 por lado, mais R$ 0,30 de liquidação se levado ao vencimento. Na Clear a corretagem em minicontratos é reportada como zero. O IR é de 20% sobre o lucro líquido mensal de day trade, com 1% de IRRF retido como antecipação. A margem mínima de day trade da B3 para WIN é R$ 155 por contrato desde 02/02/2026. O slippage não tem fonte confiável; modelar 0–1 tick por lado em condições normais.

### Cited Findings
- **Documento oficial de tarifação B3**: "Tarifação: Regras de Cálculo e Tabelas de Preços", versão 4.1, vigente desde 20/10/2025 (Ofício Circular 107/2025-PRE). É a última versão encontrada; o arquivo é de 14/10/2025. — [B3 Tarifacao_V4.1_PT.pdf](https://www.b3.com.br/data/files/8A/13/28/73/0D4E9910F5D34899AC094EA8/Tarifacao_V4.1_PT.pdf)
- Família Ibovespa e IBrX-50 (seção 1.4.3.1 do mesmo PDF):

  | Contrato | Código | Peso ADV | Fator contrato | Tarifa de liquidação |
  |---|---|---|---|---|
  | Futuro de Ibovespa | IND | 1 | 1 | R$ 1,52 |
  | Futuro Míni de Ibovespa | WIN | 0,2 | 0,2 | R$ 0,30 |
  | Rolagem de Ibovespa | IR1 | 2 | 2 | — |
  | Rolagem de Futuro Míni | WI1 | 0,4 | 0,4 | — |

  — [B3 Tarifação V4.1](https://www.b3.com.br/data/files/8A/13/28/73/0D4E9910F5D34899AC094EA8/Tarifacao_V4.1_PT.pdf)
- Tabela de tarifa única por ADV (em contratos IND-equivalentes; valores em R$, por contrato cheio):

  | ADV de | ADV até | Tarifa única (R$) | Valor adicional |
  |---|---|---|---|
  | 1 | 50 | 1,97 | 0,00 |
  | 51 | 150 | 1,82 | 7,50 |
  | 151 | 500 | 1,72 | 22,50 |
  | 501 | 1.500 | 1,57 | 97,50 |
  | 1.501 | 3.500 | 1,42 | 322,50 |
  | 3.501 | 7.500 | 1,27 | 847,50 |
  | 7.501 | 15.000 | 1,17 | 1.597,50 |
  | > 15.000 | — | 1,07 | 3.097,50 |

  — [B3 Tarifação V4.1](https://www.b3.com.br/data/files/8A/13/28/73/0D4E9910F5D34899AC094EA8/Tarifacao_V4.1_PT.pdf)
- Redução para day trade (pelo ADV de day trade):

  | ADV DT | Redução | Valor adicional |
  |---|---|---|
  | 1–5 | 35% | 0,00 |
  | 6–50 | 40% | −0,25 |
  | 51–150 | 55% | −7,75 |
  | 151–1.500 | 70% | −30,25 |
  | > 1.500 | 75% | −105,25 |

  — [B3 Tarifação V4.1](https://www.b3.com.br/data/files/8A/13/28/73/0D4E9910F5D34899AC094EA8/Tarifacao_V4.1_PT.pdf)
- Fórmulas da tarifação (seções 1.2 e 1.3):
  - ADVf = max(Σ(Qᵢ·pᵢ) / nº de pregões, 1), apurado por CPF/CNPJ somando todas as corretoras, com o volume do mês anterior (compras e vendas, day trade ou não).
  - No primeiro mês, o investidor fica na 1ª faixa.
  - Tarifa única = valor da faixa + valor adicional/ADV (cálculo progressivo; o "valor adicional" não é cobrança extra).
  - Tarifa única contrato = tarifa única × fator contrato (arredondado a 2 casas).
  - Tarifa DT = tarifa contrato × (1 − redução DT).
  - Emolumentos = tarifa × %Rateio, com %Rateio = 35%. Tarifa de registro = o restante.
  - Os preços valem por um mês.
  - — [B3 Tarifação V4.1](https://www.b3.com.br/data/files/8A/13/28/73/0D4E9910F5D34899AC094EA8/Tarifacao_V4.1_PT.pdf)
- Programa RLP/HFT: o WIN é elegível, com fator contrato 0,15 e tarifa de R$ 0,21 para ADV > 1.500. Contas RLP de corretoras que pratiquem "rebates" ou crédito ao cliente são tarifadas pela 1ª faixa não-HFT. Não é relevante para o varejo típico. — [B3 Tarifação V4.1, seção 2.5](https://www.b3.com.br/data/files/8A/13/28/73/0D4E9910F5D34899AC094EA8/Tarifacao_V4.1_PT.pdf)
- Estimativa de terceiros: cerca de R$ 0,24–0,26 por WIN por ponta em DT para PF de baixo volume (≈ R$ 0,50 ida e volta), consistente com o cálculo abaixo. — [Atom Educacional](https://atomeducacional.com.br/atom-noticias/taxa-b3-mini-indice-mini-dolar-emolumentos-quanto-custa-por-contrato-tabela-mes/)
- **Conflito**: o material da XP/Clear afirma que minicontratos são "isentos das taxas de registro de emolumentos". Isso contradiz a tabela oficial da B3; provavelmente é material antigo ou promocional. — [XP: Minicontratos](https://conteudos.xpi.com.br/aprenda-a-investir/relatorios/minicontratos/)
- **Corretagem na Clear**: reportada como zero em minicontratos e demais produtos listados (fontes secundárias; não encontrei página oficial de 2026). — [Guia do Investidor](https://guiadoinvestidor.com.br/?p=111522); [InfoMoney (antigo)](https://www.infomoney.com.br/?p=1934757); [Rankia](https://rankia.com.br/clear-corretora/). Os emolumentos B3 são cobrados mesmo com corretagem zero. — [Genial: corretagem zero](https://www.genialinvestimentos.com.br/artigos/home-broker-corretagem-zero-custos/)
- **Margem**:
  - Desde 02/02/2026, a B3 atualizou a margem mínima de day trade e fixou a do WIN em R$ 155,00, vindo de R$ 10,00 segundo a InfoMoney. — [Toro](https://blog.toroinvestimentos.com.br/trading/mini-indice-bovespa-win); [InfoMoney](https://www.infomoney.com.br/?p=3190452); página oficial: [B3: Margem mínima requerida e guia para minicontratos](https://b3.com.br/pt_br/solucoes/plataformas/puma-trading-system/para-participantes-e-traders/regras-e-parametros-de-negociacao/margem-minima-requerida-e-guia-educacional-para-minicontratos/)
  - O e-book da Clear cita R$ 100 de margem DT por WIN e R$ 2.000 para posição, com a ressalva "Valores de margem sujeitos à alteração". Provavelmente está desatualizado, pois R$ 100 fica abaixo do mínimo B3 de 2026. — [Clear e-book minicontratos](https://web.xpi.com.br/clear/documentos/e-book-minicontratos)
  - Para day trade, a margem é definida pela corretora; para posição overnight, pela B3. — [B3 Bora Investir](https://borainvestir.b3.com.br/tipos-de-investimentos/renda-variavel/day-trade/day-trade-com-mini-indice-e-minidolar-entenda-os-minicontratos/)
- **Imposto de renda** (fontes secundárias; não acessei a Receita Federal diretamente):
  - Day trade em WIN: 20% sobre o lucro líquido mensal, via DARF código 6015, sem isenção de R$ 20 mil.
  - IRRF de 1% sobre o resultado positivo de day trade, retido pela corretora e deduzido do DARF.
  - Prejuízos de DT compensam lucros futuros de DT, inclusive entre WIN e WDO.
  - — [Awake Trader 2026](https://www.awaketrader.com/pt/educacao/impostos-mini-indice-mini-dolar-b3-2026); [XP: day trade no IR](https://conteudos.xpi.com.br/guia-de-investimentos/relatorios/day-trade-no-imposto-de-renda/); [InvestNews: dedo-duro 2026](https://investnews.com.br/financas/imposto-dedo-duro-malha-fina-ir-2026/)

### Inferences / cálculos
- **[cálculo próprio]** Custo B3 por WIN, PF na 1ª faixa (ADV ≤ 50 IND-eq. = até 250 WIN negociados/dia, contando compras e vendas; para DT, ADV DT ≤ 5 = até 25 WIN/dia):
  - Tarifa contrato = 1,97 × 0,2 = 0,394 → **R$ 0,39 por lado** (não-DT).
  - Day trade: 0,39 × (1 − 0,35) = 0,2535 → **R$ 0,25 por lado**. Rateio: emolumentos ≈ R$ 0,09 e registro ≈ R$ 0,16.
  - Ida e volta DT ≈ **R$ 0,50 por contrato = 2,5 pontos**, ou seja, metade de um tick.
  - Com ADV DT de 6–50 (26–250 WIN/dia): redução = 40% − 0,25/ADV. Ex.: ADV 20 → 38,75% → 0,39 × 0,6125 ≈ R$ 0,24.
  - Ex.: ADV 100 IND-eq. → tarifa = 1,82 + 7,5/100 = 1,895 → 0,38 por WIN. Redução DT em ADV DT 100 = 55% − 7,75/100 = 47,25% → ≈ R$ 0,20 por lado.
  - Liquidação: R$ 0,30 por WIN levado ao vencimento.
- **Custo de backtest recomendado**: R$ 0,25 por lado por contrato (B3) + R$ 0 de corretagem (Clear) + slippage, deduzindo 20% de IR sobre o lucro mensal líquido no relatório "após impostos".
- **ISS**: incide sobre o serviço de corretagem. Com corretagem zero, não deve haver ISS **[inferência, não verificado]**.
- **Slippage** (sem fonte confiável encontrada) **[inferência]**:
  - O WIN é um dos contratos mais líquidos do mundo em número de contratos, e o spread costuma ser de 1 tick (5 pts = R$ 1,00).
  - Ordens a mercado de 1–10 contratos normalmente executam no melhor preço do lado oposto. O custo efetivo é o meio-spread (≈ 0,5 tick) em relação ao "mid", ou 0 em relação ao last/bid-ask, se o backtest já usa bid/ask.
  - Ordens stop e ordens em momentos de notícia (abertura às 09:00, dados dos EUA às 10:30 BRT no horário padrão americano, decisões do Copom/Fed) podem escorregar 2–10+ ticks.
  - Modelagem conservadora: 1 tick por lado em ordens a mercado/stop em horário normal e 2–3 ticks em janelas de notícia. Calibrar comparando execuções reais na incubação.

### Gaps
- Não confirmei se existe versão da tarifação B3 posterior à V4.1 (20/10/2025) em vigor em dez/2026, nem se a tabela da família Ibovespa mudou em 2026. Abrir a página "Tarifas de Ibovespa" da B3 e o último ofício circular.
- Não encontrei página oficial da Clear (2026) confirmando corretagem zero para WIN, a margem DT praticada, nem taxas de plataforma (ex.: Profit/MT5) e de custódia.
- Não confirmei na Receita Federal (fonte primária) as regras de IR. A MP 1303/2025, que propunha unificar alíquotas de aplicações financeiras em 17,5%, caducou em out/2025 segundo meu conhecimento prévio; não verifiquei se nova legislação de 2026 alterou a tributação de day trade.
- Não encontrei dados quantitativos públicos e confiáveis de slippage ou profundidade do livro do WIN para ordens de 1–10 contratos.
- Não confirmei os limites de oscilação vigentes do WIN fora de eventos extraordinários.
