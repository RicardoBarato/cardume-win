# Projetos open source relevantes para um robô WIN (B3) no MetaTrader 5 com order flow e IA/ML

Notas de pesquisa, 2026-12-09. Estrelas, licença e datas de "pushed_at" vêm da API do GitHub, consultada nesta data (`gh api repos/<owner>/<repo>`). "pushed" é o último push no repositório. Pode ser um push de branch e nem sempre corresponde ao último commit na branch principal. Onde verifiquei o último commit, isso está indicado.

---

## 1. MQL5 nativo: EAs, frameworks, gestores de risco, robôs B3 e indicadores de order flow

### Takeaway
Há poucos frameworks MQL5 open source maduros. O único com tração real é o EA31337 (GPL-3.0, cerca de 1,4 mil estrelas, ativo em 2026), mas ele mira Forex/MT4-MT5 genérico, não B3. Robôs open source específicos para o WIN são quase todos projetos pessoais com 0 a 30 estrelas e, em geral, sem LICENSE. No order flow em MQL5 o cenário é parecido: repositórios recentes e pequenos (CVD, VPIN, footprint) servem de referência de código, mas nenhum é uma base madura. A base mais sólida para um EA continua sendo a Standard Library da própria MetaQuotes (CTrade, classes Expert).

### Cited Findings
**Frameworks e bibliotecas MQL5**
- **EA31337/EA31337-classes**: "framework (MQL library for writing trading Expert Advisors, indicators and scripts)". GPL-3.0, 285 estrelas, último push em 2026-04-22. — [GitHub](https://github.com/EA31337/EA31337-classes)
- **EA31337/EA31337**: EA multiestratégia construído sobre esse framework. GPL-3.0, 1.399 estrelas, último push em 2026-04-07. — [GitHub](https://github.com/EA31337/EA31337)
- **dingmaotu/mql-zmq**: binding ZeroMQ para MQL (MT4 32 bits e MT5 64 bits). Apache-2.0, 703 estrelas, último push em 2023-12-19, praticamente parado. — [GitHub](https://github.com/dingmaotu/mql-zmq)
- **MQL5Unit**, frameworks de teste unitário para EAs: nschlimm/MQL5Unit (MIT, 7 estrelas, 2022) e RichieLoco/MQL5Unit (MIT, inspirado no JUnit 5, push em 2025-12-21). — [GitHub nschlimm](https://github.com/nschlimm/MQL5Unit); [GitHub RichieLoco](https://github.com/RichieLoco/MQL5Unit)
- **kestrelquant/mt5-ea-framework**: "Risk-managed MT5 Expert Advisor framework with three swappable entry strategies over one r[isk layer]". MIT, 0 estrelas, 2026-09-09. Pequeno, mas tem exatamente o padrão "estratégias plugáveis sobre uma camada de risco única". — [GitHub](https://github.com/kestrelquant/mt5-ea-framework)
- **MQL5 Algo Forge** (forge.mql5.io): hospedagem Git da MetaQuotes integrada ao MetaEditor. Substituiu o antigo MQL5 Storage, usa login MQL5 e permite fork de projetos públicos. — [MQL5 article 18518](https://www.mql5.com/en/articles/18518); [Forge help](https://forge.mql5.io/help?lang=en); [MetaEditor Git menu](https://www.metatrader5.com/en/metaeditor/help/main_menu/main_menu_git)
- **foeed/FvgGold-EA**: "Free open-source XAUUSD Expert Advisor for MetaTrader 5". MIT, 73 estrelas, 2026-09-17. É um exemplo de EA single-strategy com licença MIT e alguma tração. — [GitHub](https://github.com/foeed/FvgGold-EA)

**Robôs B3/WIN no GitHub (todos pequenos)**
- **ReneMilare/Setup-Allegro-Stormer**: "Robô investidor escrito em .mql5 com o setup do Stormer chamado Allegro". 29 estrelas, sem licença, parado desde 2019-12-09. — [GitHub](https://github.com/ReneMilare/Setup-Allegro-Stormer)
- **wesleyzilva/RepoRobos**: "Robôs de day trade quantitativo para WIN (B3) e internacionais via MT5 — estratégias NTSL e MQL5 com backtesting em Pyth[on]". 4 estrelas, sem licença, 2026-04-04. — [GitHub](https://github.com/wesleyzilva/RepoRobos)
- **ailtonandrade/win-rl**: "Megazord: time de agentes de reinforcement learning para scalp no mini indice (WIN) via MT5". 0 estrelas, sem licença, push em 2026-12-09. — [GitHub](https://github.com/ailtonandrade/win-rl)
- **johnnysb160/TradeGuard-Showcase**: "Real B3 futures execution and risk platform for MT5 with WDO/WIN strategies". Apesar do nome, é só um showcase. 1 estrela, 2026-10-20. — [GitHub](https://github.com/johnnysb160/TradeGuard-Showcase)
- **geansm2/quant-research** (pesquisa intradiária em WIN/WDO, 2 estrelas) e **geansm2/Vivi-IBOV-Pivot-Correlation-Strategy** (indicador para WINFUT, 2 estrelas). Nenhum dos dois tem licença. — [GitHub](https://github.com/geansm2/quant-research); [GitHub](https://github.com/geansm2/Vivi-IBOV-Pivot-Correlation-Strategy)
- **Bielhpp/MarketPrediction_WinfutBr-***: previsão do mini índice com dados extraídos do ProfitPro (Nelogica), não do MT5. 1 a 3 estrelas, 2024. — [GitHub](https://github.com/Bielhpp/MarketPrediction_WinfutBr-CandlestickChart)

**Order flow e microestrutura em MQL5**
- **gregorian-09/mqt-microstructure**: "Market microstructure analysis library for MQL5 (MT5). Tick/quote/book collectors, liquidity, order flow (CVD, VPIN)…". MIT, 3 estrelas, push em 2026-12-03. É o mais próximo do nosso escopo em MQL5 puro. — [GitHub](https://github.com/gregorian-09/mqt-microstructure)
- **dhruuvsharma/Trading-Strategies**: pesquisa multiplataforma (MT5/MQL5 e cTrader) com order flow e footprint. MIT, 10 estrelas, 2026-05-16. — [GitHub](https://github.com/dhruuvsharma/Trading-Strategies)
- **almousa18/trading-indicators** ("Professional MQL5 Indicators: Footprint, Order Flow…"): 0 estrelas, sem licença. — [GitHub](https://github.com/almousa18/trading-indicators)
- **mahmoud20138/OrderFlow-Analysis-Pro** (Python, feeds Bybit e MT5: footprint, delta, volume profile; MIT, 90 estrelas, 2026-04-15) e **OrderFlow-Scalper** ("3-thread order flow scalper for MT5 — footprint charts, delta analysis…"; sem licença, 20 estrelas). — [GitHub](https://github.com/mahmoud20138/OrderFlow-Analysis-Pro); [GitHub](https://github.com/mahmoud20138/OrderFlow-Scalper)

### Inferences
- Não existe um "freqtrade para B3/MT5". A lacuna é real e é uma oportunidade: um framework MQL5 bem documentado, com plugin de estratégias, gestor de risco e kill switch, voltado ao WIN.
- O EA31337 é GPL-3.0. Copiar código dele obriga a distribuir o projeto sob GPL. Se quisermos MIT ou Apache, só podemos nos inspirar na arquitetura (classes Strategy, Trade, Risk), sem copiar código.
- Repositórios sem arquivo LICENSE (Allegro-Stormer, RepoRobos, win-rl, OrderFlow-Scalper) são "todos os direitos reservados" por padrão. Não devemos copiar nada deles.
- Muitos repositórios de "EA com IA" de 2026 (XAUUSD, "prop firm", "ICT + IA neural") são showcases ou marketing com 0 a 1 estrela. Não servem como referência de engenharia.

### Gaps
- Não consultei diretamente o CodeBase do mql5.com (indicadores de delta, footprint e volume profile publicados lá). A licença padrão do CodeBase e a qualidade desses indicadores ficaram sem verificação.
- Não busquei a documentação das classes Expert da Standard Library (CExpert, CExpertSignal, CExpertMoney, CExpertTrailing, em https://www.mql5.com/en/docs/standardlibrary/expertclasses). Sei de memória que existem e que alimentam o "MQL5 Wizard", mas não verifiquei a página nesta sessão.

---

## 2. Python + MT5: pacote oficial, pontes e bibliotecas para B3

### Takeaway
O pacote oficial `MetaTrader5` (PyPI, versão 5.0.6231 de 2026-09-27, classificador MIT, Python até 3.14) dá acesso a ticks históricos, book, ordens e histórico. Ele só funciona com o terminal Windows aberto (comunicação IPC) e não tem Strategy Tester. Nos repositórios, Linux/macOS só funcionam via Wine e RPyC (mt5linux) ou via pontes por socket/ZeroMQ. As bibliotecas brasileiras (mt5b3, mt5se) estão abandonadas desde 2021-22.

### Cited Findings
- **API oficial**: 32 funções, entre elas `initialize/login/shutdown`, `symbol_info_tick`, `market_book_add/get/release` (assinatura de eventos de Market Depth e leitura do book), `copy_ticks_from/copy_ticks_range` (ticks com flag `COPY_TICKS_ALL`), `copy_rates_*`, `order_check`, `order_send`, `order_calc_margin/profit`, `positions_get` e `history_deals_get`. O pacote funciona por "interprocessor communication directly from the MetaTrader 5 terminal", então o terminal precisa estar rodando. — [MQL5 docs: Python integration](https://www.mql5.com/en/docs/python_metatrader5)
- **PyPI MetaTrader5**: versão 5.0.6231 (upload em 2026-09-27); as anteriores foram 5.0.6180 (2026-09-05) e 5.0.6162 (2026-09-03). Classificadores: "License :: OSI Approved :: MIT License", Python 3.6–3.14, requires_python `<4,>=3.6`. — [PyPI JSON](https://pypi.org/pypi/MetaTrader5/json)
- **Só Windows**: usuários de macOS e Linux recebem erro no pip porque o pacote só é distribuído para Windows (relatos em fórum, incluindo Mac M1). — [MQL5 forum 425741](https://www.mql5.com/en/forum/425741); [MQL5 forum 354796](https://www.mql5.com/en/forum/354796)
- **Sem Strategy Tester**: um artigo e discussão no MQL5 observam que o módulo Python não tem a capacidade de Strategy Tester do aplicativo MT5. Por isso existe o projeto comunitário `strategytester5`, que simula a API MetaTrader5 sobre dados históricos do terminal e ainda depende do terminal para informações de símbolo e conta. — [MQL5 forum 492926](https://www.mql5.com/en/forum/492926); [PyPI strategytester5](https://pypi.org/project/strategytester5/); [GitHub MegaJoctan/StrategyTester5](https://github.com/MegaJoctan/StrategyTester5)
- **lucas-campagna/mt5linux**: "MetaTrader5 for linux users" (via Wine, RPyC e mt5server.exe). MIT, 245 estrelas, push em 2026-12-05, PyPI 1.1.1. — [GitHub](https://github.com/lucas-campagna/mt5linux); [PyPI](https://pypi.org/project/mt5linux/)
- **Joaopeuko/Mql5-Python-Integration**: biblioteca para agilizar o desenvolvimento de EAs em Python sobre MT5. Aparece na busca "b3 metatrader5" porque o autor é brasileiro. MIT, 219 estrelas, push em 2025-12-15. — [GitHub](https://github.com/Joaopeuko/Mql5-Python-Integration)
- **darwinex/dwx-zeromq-connector**: ponte ZeroMQ Python↔MT4/MT5. BSD-3-Clause, 372 estrelas, último push em 2022-05-25 (abandonado). — [GitHub](https://github.com/darwinex/dwx-zeromq-connector)
- **jiowcl/MQL-CopyTrade** (MIT, 204 estrelas, 2026-01-28) e **MQL-Quotes** (MIT, 13 estrelas): aplicações MT4/MT5 baseadas em ZMQ. — [GitHub](https://github.com/jiowcl/MQL-CopyTrade)
- **ejtraderLabs/ejtraderMT**: "Metatrader 5 API - Trading and history OHLC Dataframe in Nano Seconds". GPL-3.0, 120 estrelas, 2024-02-06. — [GitHub](https://github.com/ejtraderLabs/ejtraderMT)
- **im-mahdi-74/Dockerized-MetaTrader5-with-Python-DataBridge**: MT5 dockerizado com REST e WebSocket. MIT, 30 estrelas, 2026-07-27. **callmeartan/mt5-mac-data-bridge**: EA MQL5 com IPC por JSON local. MIT, 11 estrelas. — [GitHub](https://github.com/im-mahdi-74/Dockerized-MetaTrader5-with-Python-DataBridge); [GitHub](https://github.com/callmeartan/mt5-mac-data-bridge)
- **mt5b3** (Paulo André Castro): "Python framework for bulding automated traders for B3 exchange through Metatrader". PyPI 0.0.12, MIT no PyPI mas sem LICENSE no GitHub, 9 estrelas, último push em 2021-01-11. — [GitHub](https://github.com/paulo-al-castro/mt5b3); [PyPI](https://pypi.org/project/mt5b3/)
- **mt5se** (sucessor do mt5b3, mesmo autor): "access to Stock Exchanges… NYSE, Nasdaq, B3". PyPI 0.2.42, MIT, 14 estrelas, último push no GitHub em 2022-06-28. — [GitHub](https://github.com/paulo-al-castro/mt5se); [PyPI](https://pypi.org/project/mt5se/)
- **meta-trader-mcp**: servidor MCP que, em hosts não Windows, conversa com uma ponte Python Windows rodando dentro do prefixo Wine do MT5. Isso confirma que o binding oficial não roda nativamente fora do Windows. — [PyPI](https://pypi.org/project/meta-trader-mcp/)

### Inferences
- Python fora do Strategy Tester significa que um backtest em Python não reproduz o motor de execução do MT5 (preenchimento, slippage, regras da corretora). A lógica de execução e risco validada no tester precisa ficar em MQL5.
- Para o WIN (B3 é mercado de bolsa com book real), `market_book_add/get` em Python permite coletar o book ao vivo para montar dataset (OBI, OFI). O histórico de book não vem do terminal. É preciso gravá-lo nós mesmos, seja via Python, seja via `OnBookEvent` no MQL5.
- As pontes ZeroMQ abandonadas (DWX, mql-zmq) indicam que manter um transporte próprio é custoso. Se precisarmos de Python ao vivo, o pacote oficial ou um socket simples é mais sustentável.

### Gaps
- Não confirmei na documentação oficial da MetaQuotes a frase "Windows-only". A evidência vem de fóruns e do comportamento do pip.
- Não verifiquei se o Strategy Tester do MT5 reproduz o histórico de Market Depth (book) para símbolos B3. Pelo que sei, ele não tem histórico de book, só ticks reais (bid/ask/last/volume), mas não encontrei fonte para citar.
- Não testei limites práticos do `copy_ticks_range` (tamanho máximo, profundidade histórica disponível por corretora para o WIN$).

---

## 3. Frameworks gerais de backtest e trading

### Takeaway
Os projetos saudáveis em 2026 são nautilus_trader (LGPL-3.0, cerca de 32 mil estrelas, commits diários), Lean (Apache-2.0, cerca de 23 mil), freqtrade (GPL-3.0, cerca de 58 mil), zipline-reloaded (Apache-2.0) e hftbacktest (MIT, o único com simulação de fila e latência no book L2/L3). backtrader (GPL-3.0) está parado desde 2023. O vectorbt open source tem licença Apache-2.0 + Commons Clause, que não é OSI e proíbe "vender". Nenhum desses frameworks tem adaptador nativo para MT5 ou B3.

### Cited Findings
- **nautechsystems/nautilus_trader**: LGPL-3.0, 32.176 estrelas, push em 2026-12-09 (dia da consulta). — [GitHub](https://github.com/nautechsystems/nautilus_trader)
- **QuantConnect/Lean**: Apache-2.0, 22.958 estrelas, push em 2026-12-09. — [GitHub](https://github.com/QuantConnect/Lean)
- **freqtrade/freqtrade**: GPL-3.0, 57.719 estrelas, push em 2026-12-08. — [GitHub](https://github.com/freqtrade/freqtrade)
- **mementum/backtrader**: GPL-3.0, 23.893 estrelas, último commit na branch principal em 2023-04-19 (último push em 2024-08-19). Na prática, sem manutenção. — [GitHub](https://github.com/mementum/backtrader)
- **polakowo/vectorbt**: o LICENSE diz literalmente "License: Apache 2.0 with Commons Clause"; a cláusula diz que a licença não concede "the right to Sell the Software" (inclui hospedagem e consultoria pagas). 10.087 estrelas, push em 2026-11-28. — [GitHub LICENSE](https://github.com/polakowo/vectorbt/blob/master/LICENSE)
- **stefan-jansen/zipline-reloaded**: Apache-2.0, 2.037 estrelas, push em 2026-12-02. — [GitHub](https://github.com/stefan-jansen/zipline-reloaded)
- **nkaz001/hftbacktest**: MIT, 5.209 estrelas, último commit em 2025-12-23 (cerca de 1 ano sem commits). Funcionalidades: "Full order book reconstruction based on Level-2 Market-By-Price and Level-3 Market-By-Order feeds", latência de feed e de ordem, "Order fill simulation that takes into account the order queue position", tutoriais de "Market Making with Alpha - Order Book Imbalance", e trading ao vivo só para Binance Futures e Bybit, em Rust. — [GitHub README](https://github.com/nkaz001/hftbacktest)
- **kernc/backtesting.py**: AGPL-3.0, 9.379 estrelas, 2026-08-05. — [GitHub](https://github.com/kernc/backtesting.py)
- **jesse-ai/jesse** (MIT, 8.891 estrelas, 2026-12-03) e **hummingbot/hummingbot** (Apache-2.0, 21.595 estrelas, 2026-12-09) são frameworks cripto ativos. — [GitHub jesse](https://github.com/jesse-ai/jesse); [GitHub hummingbot](https://github.com/hummingbot/hummingbot)

### Inferences
- O hftbacktest é o melhor modelo conceitual para backtestar order flow e scalping no WIN com book (fila, latência). Exigiria converter ticks e book gravados do MT5 para o formato dele. A licença MIT permite reuso.
- O nautilus_trader tem a arquitetura mais limpa (event-driven, o mesmo código em backtest e live, adapters por venue). Um adapter MT5 seria possível, mas o MT5 não expõe um protocolo de rede de execução padrão; tudo passa pelo terminal. Esse custo é alto para o MVP.
- Usar vectorbt (Commons Clause) ou backtesting.py (AGPL) como dependência em ferramenta de pesquisa é aceitável para uso próprio. Embutir em algo distribuído impõe restrições: no vectorbt não se pode vender; na AGPL, o copyleft alcança até uso via rede.

### Gaps
- Não verifiquei a página oficial do vectorbt PRO (produto pago e fechado, pelo que sei) nem seus preços em 2026.
- Não confirmei se o Lean e o nautilus têm algum adaptador comunitário para MT5 ou B3. As buscas não encontraram nenhum.

---

## 4. Order flow e microestrutura open source (footprint, volume profile, OBI/OFI, VPIN)

### Takeaway
Existem implementações pequenas e reaproveitáveis, a maioria MIT ou Apache: footprint em Python (OrderflowChart, Apache-2.0, 272 estrelas), volume/TPO profile (srl-python-indicators, Apache-2.0), barras alternativas de imbalance (quantick, MIT), OFI (orderflow-metrics, MIT, em TypeScript) e VPIN (flowrisk, MIT, parado; yt-feng/VPIN, AGPL-3.0). Em MQL5 há o mqt-microstructure (MIT, CVD e VPIN). Nenhuma delas é madura. Vale tratá-las como referência e reimplementar em MQL5 com testes.

### Cited Findings
- **murtazayusuf/OrderflowChart**: "Plot orderflow footprint charts using plotly in python". Apache-2.0, 272 estrelas, 2026-11-01. — [GitHub](https://github.com/murtazayusuf/OrderflowChart)
- **srlcarlg/srl-python-indicators**: "Order Flow Ticks, Volume/TPO Profile, Weis & Wyckoff System… for Python with mplfinance/plotly". Apache-2.0, 69 estrelas, 2026-01-01. — [GitHub](https://github.com/srlcarlg/srl-python-indicators)
- **milocaetano/quantick**: "Real-time alternative bar charts for order flow trading: tick, volume, dollar and imbalance bars from live market data". MIT, 57 estrelas, push em 2026-12-09. — [GitHub](https://github.com/milocaetano/quantick)
- **twowaymind/orderflow-metrics**: "Order Flow Imbalance (OFI), depth and trade imbalance. Dependency-free TypeScript". MIT, 15 estrelas, 2026-09-23. — [GitHub](https://github.com/twowaymind/orderflow-metrics)
- **hanxixuana/flowrisk**: "A Python Implementation of Measures for Order Flow Risk, e.g. VPIN". MIT, 100 estrelas, parado desde 2021-01-01. — [GitHub](https://github.com/hanxixuana/flowrisk)
- **yt-feng/VPIN**: "Order flow toxicity; Volume-Synchronized Probability of Informed Trading". AGPL-3.0, 105 estrelas, 2026-04-30. — [GitHub](https://github.com/yt-feng/VPIN)
- **jheusser/vpin** (117 estrelas, 2013) e **theopenstreet/VPIN_HFT** (132 estrelas, 2017) são antigos e não têm licença. — [GitHub](https://github.com/jheusser/vpin); [GitHub](https://github.com/theopenstreet/VPIN_HFT)
- **gregorian-09/mqt-microstructure** (MQL5: coletores de tick, quote e book, CVD, VPIN; MIT). — [GitHub](https://github.com/gregorian-09/mqt-microstructure)
- **endegenaassefa/footprint_analyzer**: "A robust Python engine for creating footprint charts from tick data. Supports time, tick, [volume…]". Sem licença, 8 estrelas. — [GitHub](https://github.com/endegenaassefa/footprint_analyzer)
- O hftbacktest traz um tutorial de alpha por Order Book Imbalance (OBI) sobre book L2. — [GitHub README](https://github.com/nkaz001/hftbacktest)

### Inferences
- Cuidado com a licença ao portar fórmulas: a implementação AGPL de VPIN (yt-feng) não deve ter código copiado para um projeto MIT. Fórmulas publicadas em artigos (Easley, López de Prado e O'Hara para VPIN; Cont, Kukanov e Stoikov para OFI) podem ser reimplementadas livremente.
- No WIN, o "agressor" (buy/sell) vem das flags de tick do MT5 (`TICK_FLAG_BUY/SELL`) em corretoras B3. É o insumo do delta/CVD e do footprint. Isso é conhecimento de domínio, não verificado em fonte nesta sessão.

### Gaps
- Não avaliei a qualidade numérica nem os testes de nenhuma dessas bibliotecas.
- Não encontrei implementação open source específica de footprint, delta ou VPIN validada com dados B3 (WIN/WDO).

---

## 5. ML para trading open source (FinRL, qlib, mlfinlab, triple barrier e meta-labeling)

### Takeaway
qlib (Microsoft, MIT, cerca de 51 mil estrelas) e FinRL (MIT, cerca de 17 mil) estão ativos, mas são voltados a ações e diário/minuto. Não têm suporte nativo a MT5 nem a order flow. O mlfinlab é confirmadamente proprietário: o repositório público serve só para issues, com um "Licensing Agreement" desde novembro de 2021. Alternativas abertas para triple barrier e meta-labeling são pequenas (quantowl, MIT; meta-labeling-alpha-filter, BSD-3) ou didáticas (machine-learning-for-trading, MIT; Adv_Fin_ML_Exercises, MIT).

### Cited Findings
- **microsoft/qlib**: MIT, 50.950 estrelas, push em 2026-12-09. — [GitHub](https://github.com/microsoft/qlib)
- **AI4Finance-Foundation/FinRL**: MIT, 17.281 estrelas, push em 2026-12-08. — [GitHub](https://github.com/AI4Finance-Foundation/FinRL)
- **hudson-and-thames/mlfinlab**: o LICENSE começa com "Copyright Protection Notice and Licensing Agreement — LAST UPDATED November 2021", e a licença diz que aceitar ocorre ao "ACCESSING, INSTALLING OR USING THE CODEBASE". O README diz que o repositório "exists for the sole purpose of providing users with an easy way to raise bugs, feature requests, and other issues", com link para compra. 4.986 estrelas, último push em 2023-10-02. — [GitHub LICENSE](https://github.com/hudson-and-thames/mlfinlab/blob/master/LICENSE.txt); [GitHub README](https://github.com/hudson-and-thames/mlfinlab)
- **stefan-jansen/machine-learning-for-trading**: "Code for Machine Learning for Trading, 3rd edition — from data sourcing to live execution". MIT, 22.312 estrelas, push em 2026-12-09. — [GitHub](https://github.com/stefan-jansen/machine-learning-for-trading)
- **BlackArbsCEO/Adv_Fin_ML_Exercises**: exercícios do livro AFML. MIT, 1.996 estrelas, parado desde 2022-12. — [GitHub](https://github.com/BlackArbsCEO/Adv_Fin_ML_Exercises)
- **landtml/quantowl**: "Python toolkit for financial machine learning, implementing methods from López de Prado's Advances in Financial Machine Learning". MIT, 3 estrelas, 2026-10-29. — [GitHub](https://github.com/landtml/quantowl)
- **gautierpetit/meta-labeling-alpha-filter**: "triple-barrier labeling, [meta-labeling]…". BSD-3-Clause, 3 estrelas, 2026-04-17. — [GitHub](https://github.com/gautierpetit/meta-labeling-alpha-filter)

### Inferences
- Para o WIN, o mais útil não é um framework de ML pronto, e sim um pipeline próprio pequeno: barras por volume, tick ou imbalance, features de order flow, rótulos triple barrier, meta-labeling e validação purged/embargoed. Tudo isso é implementável em poucas centenas de linhas com base no livro AFML, sem depender do mlfinlab proprietário.
- O qlib traz boa infraestrutura de pipeline e gestão de experimentos, mas seu modelo de dados (painéis de ações) não encaixa em um único contrato futuro intradiário com tick e book. É inspiração, não dependência.
- O FinRL e RL em geral (incluindo o win-rl) têm alto risco de overfitting em scalping. Faz sentido tratar RL como fase posterior.
- Para levar o modelo ao EA, a rota natural é treinar em Python, exportar para ONNX e fazer a inferência dentro do MQL5. Sei que o MQL5 tem suporte nativo a ONNX (funções `OnnxCreate`/`OnnxRun`), o que manteria o modelo funcionando no Strategy Tester, mas isso não foi verificado em fonte nesta sessão.

### Gaps
- Não verifiquei a documentação oficial do suporte a ONNX no MQL5 (build e limitações de operadores).
- Não encontrei alternativa open source madura (com mais de 500 estrelas e mantida) que substitua o mlfinlab.

---

## 6. O que torna um projeto open source de trading bem-sucedido e seguro; licenças; regulação CVM

### Takeaway
O modelo do freqtrade (GPL-3.0, cerca de 58 mil estrelas) combina: dry-run ligado por padrão no exemplo de config, carteira simulada, stoploss obrigatório, disclaimer forte ("educational purposes only… USE THE SOFTWARE AT YOUR OWN RISK"), estratégias como plugins e documentação extensa. Projetos grandes de infraestrutura preferem licenças permissivas ou LGPL (Lean e hummingbot Apache, nautilus LGPL, qlib e FinRL MIT). Bots completos para o usuário final tendem a GPL (freqtrade, EA31337) para impedir forks fechados e vendidos. No Brasil, a CVM trata como análise de valores mobiliários (Res. 20/2021, credenciamento APIMEC) a oferta de estratégias automatizadas que indicam oportunidades de compra e venda (Ofício-Circular CVM/SIN 2/2019) e o copytrade (Ofício-Circular 3/2025/CVM/SIN). Robôs que o próprio investidor parametriza com autonomia total ("white box") não exigem credenciamento, segundo análise acadêmica de 2024.

### Cited Findings
**Segurança e documentação (freqtrade como referência)**
- `config_full.example.json` do freqtrade: `"dry_run": true`, `"dry_run_wallet": 1000`, `"max_open_trades": 3`, `"stoploss": -0.10`, `"cancel_open_orders_on_exit": false`. — [GitHub freqtrade config example](https://github.com/freqtrade/freqtrade/blob/develop/config_examples/config_full.example.json)
- README do freqtrade, seção Disclaimer: "This software is for educational purposes only. Do not risk money which you are afraid to lose. USE THE SOFTWARE AT YOUR OWN RISK. THE AUTHORS…". — [GitHub freqtrade README](https://github.com/freqtrade/freqtrade)
- O hftbacktest usa o mesmo código de algoritmo em backtest e live ("using the same algorithm code"). Esse é um princípio de design que reduz divergências. — [GitHub hftbacktest](https://github.com/nkaz001/hftbacktest)
- Mecanismo de proteção em produção no caso LPK Trader: a plataforma (Nelogica) encerrou posições ao atingir o limite de perda de R$ 30 mil por conta. É um exemplo real de kill switch por perda máxima. — [Migalhas](https://www.migalhas.com.br/depeso/439010/cvm-aborda-sobre-copytrade-e-alerta-dos-riscos-aos-investidores)

**Licenças observadas (amostra)**
- GPL-3.0: freqtrade, backtrader, EA31337, ejtraderMT. LGPL-3.0: nautilus_trader. Apache-2.0: Lean, hummingbot, zipline-reloaded, mql-zmq. MIT: qlib, FinRL, hftbacktest, jesse, mt5linux, pacote MetaTrader5 (classificador PyPI). AGPL-3.0: backtesting.py, yt-feng/VPIN. Apache + Commons Clause: vectorbt. Proprietária: mlfinlab. — Fontes: páginas GitHub listadas nas seções anteriores; [PyPI MetaTrader5](https://pypi.org/pypi/MetaTrader5/json)

**Regulação CVM**
- Resolução CVM 20/2021 regula a atividade de analista de valores mobiliários. É analista quem, em caráter profissional, produz relatórios de análise destinados a auxiliar ou influenciar decisões de investimento. — [CVM Res. 20 consolidada (PDF)](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/001/resol020consolid.pdf)
- Diniz, Neves, Pazzini e Marques, "Analista de valores mobiliários, robô de ordens e a regulação brasileira", Perspectivas Contemporâneas v.19, 2024 (DOI 10.54372/pc.2024.v19.3624):
  - Desde 2019 a CVM vem admitindo que estratégias padronizadas ofertadas por sistemas automatizados ou algoritmos, com o objetivo de indicar oportunidades e momentos para negócios, "caracterizam-se como atividade privativa de analista credenciado" na APIMEC.
  - O artigo cita o Ofício-Circular CVM/SIN nº 2/2019, que alertou sobre a necessidade de credenciamento prévio para serviços com estratégias pré-definidas de compra e venda.
  - Também cita as Resoluções CVM 21/2021 (administração de carteiras) e 19/2021 (consultoria) como regras que tratam da oferta de robôs nessas atividades.
  - Conclusão: "no caso de robôs em que o investidor tem total autonomia para os parametrizar, a CVM não os admite como atividade regulada e dispensa nessa situação o credenciamento do ofertante como analista".
  - Tipologia do artigo: robô fechado (black box), aberto (white box) e semiaberto (grey box).
  - Fonte: [artigo (PDF)](https://revista2.grupointegrado.br/revista/index.php/perspectivascontemporaneas/article/download/3624/1376/18320)
- Ofício-Circular 3/2025/CVM/SIN (1º de julho de 2025, após o caso LPK Trader de 26 de junho de 2025):
  - Copytrade é análise de valores mobiliários (Res. 20/21) e exige credenciamento APIMEC.
  - As operações do analista no copytrade devem ocorrer "exclusivamente em ambiente simulado".
  - Recomenda avisos sobre risco, volatilidade e "desempenho passado não garante resultados futuros".
  - O descumprimento pode gerar sanções.
  - Fontes: [Migalhas](https://www.migalhas.com.br/depeso/439010/cvm-aborda-sobre-copytrade-e-alerta-dos-riscos-aos-investidores); [Capital Aberto](https://capitalaberto.com.br/artigos/2025/08/cvm-alerta-mercado-sobre-copytrade); [Compliasset](https://www.compliasset.com/alerta/area-tecnica-da-cvm-publica-orientacoes-sobre-prestacao-de-servicos-de-copytrade/)
- O Ofício 3/2025 é orientação da área técnica (SIN), não posição do Colegiado. — [Cescon Barrieu (via resumo de busca; a página retornou 403 ao fetch)](https://cesconbarrieu.com.br/en/cvms-new-guidelines-on-copytrade/)

### Inferences
- **Postura regulatória recomendada** (não é parecer jurídico):
  1. Publicar o código como ferramenta "white box", com todos os parâmetros configuráveis pelo próprio usuário.
  2. Não publicar sinais, recomendações ou "setups campeões" com resultados de performance como promessa.
  3. Não oferecer serviço de copytrade nem execução em nome de terceiros.
  4. Não cobrar pelo robô.
  5. Incluir disclaimer em português no README e no próprio EA (popup no `OnInit`) dizendo que o projeto é educacional, que não constitui recomendação de investimento nos termos da Res. CVM 20/2021 e que o usuário é o único responsável pela parametrização e pelo uso.
  6. Antes de qualquer monetização (venda, assinatura, sinais), consultar advogado e avaliar o credenciamento APIMEC.
- **Licença**: GPL-3.0, como o freqtrade e o EA31337, impede que terceiros fechem o código e vendam o robô como "black box" sem abrir as modificações, e protege a comunidade. MIT ou Apache-2.0 maximiza a adoção, inclusive comercial. Dado o risco de "robôs milagrosos" vendidos sobre código livre no Brasil, a GPL-3.0 parece alinhada com o objetivo de segurança. AGPL só faria diferença para serviços via rede, e o EA roda localmente.
- **Padrões de segurança a copiar do freqtrade e adaptar ao MT5**:
  - modo demo ou simulação como padrão: o EA se recusa a operar em conta real (`ACCOUNT_TRADE_MODE_REAL`) sem um input explícito "AllowRealAccount=true";
  - limite de perda diária e de drawdown (kill switch), número máximo de contratos e de trades por dia;
  - horário de operação restrito, com zeragem compulsória antes do fechamento do pregão;
  - stop obrigatório em toda ordem;
  - log estruturado e "panic button".

### Gaps
- Não obtive o texto integral do Ofício-Circular CVM/SIN 2/2019 nem do 3/2025 direto do site da CVM. As citações vêm do artigo acadêmico e de resumos jurídicos secundários.
- Não encontrei manifestação específica da CVM sobre a publicação gratuita de um robô open source sem relação comercial. A conclusão sobre robôs "white box" vem do artigo de 2024, não de um documento normativo citado literalmente.
- Não pesquisei regras da B3 (Manual de Acesso, cadastro de algoritmos ou "robôs" no Ofício de acesso direto) nem eventuais exigências das corretoras para uso de EA no MT5.

---

## Recomendação de arquitetura (síntese das evidências acima)

### Takeaway
O núcleo deve ser um EA MQL5: execução, risco, kill switch e cálculo de features de order flow a partir de ticks e book. É a única forma de backtestar fielmente no Strategy Tester (que o Python não tem) e de operar sem depender de ponte externa. O Python deve ficar fora do loop crítico: coleta e gravação de dados (ticks e book), pesquisa, rotulagem triple barrier e meta-labeling, treino e exportação do modelo, e monitoramento via pacote oficial `MetaTrader5`.

### Cited Findings
- O Python não tem Strategy Tester. — [MQL5 forum 492926](https://www.mql5.com/en/forum/492926)
- O Python exige o terminal Windows rodando, via IPC. — [MQL5 docs](https://www.mql5.com/en/docs/python_metatrader5)
- As pontes ZMQ populares estão abandonadas (DWX em 2022, mql-zmq em 2023). — [GitHub DWX](https://github.com/darwinex/dwx-zeromq-connector); [GitHub mql-zmq](https://github.com/dingmaotu/mql-zmq)
- Usar o mesmo código em backtest e live é princípio declarado no hftbacktest. — [GitHub](https://github.com/nkaz001/hftbacktest)
- Projetos B3 em Python puro (mt5b3, mt5se) não sobreviveram após 2021-22. — [GitHub mt5b3](https://github.com/paulo-al-castro/mt5b3); [GitHub mt5se](https://github.com/paulo-al-castro/mt5se)

### Inferences
- **Estrutura sugerida**:
  - `mql5/` com Include/ dividido em módulos:
    - `Core`: CTrade wrapper, estado e máquina de sessão do pregão B3;
    - `Risk`: limites diários, kill switch, guarda de conta real;
    - `OrderFlow`: delta/CVD, footprint por preço, volume profile, OBI a partir de `OnBookEvent`, VPIN;
    - `Strategies`: interface `IStrategy` com `OnTick`, `OnBook` e `Signal()`; cada estratégia é um plugin, à moda freqtrade e EA31337;
    - `Models`: inferência ONNX.
  - `python/` com:
    - `collector`: grava ticks e book via `copy_ticks_range` e `market_book_get`;
    - `research`: barras alternativas, features, rótulos, purged CV;
    - `export_onnx`;
    - `monitor`: lê posições e deals via API, alertas.
  - `docs/` no padrão freqtrade.
- **Backtest em duas camadas**:
  1. Pesquisa rápida em Python. O hftbacktest (MIT) serve de modelo se quisermos simular fila e latência no book; vectorbt só para uso interno, por causa da Commons Clause.
  2. Validação final obrigatória no Strategy Tester com "ticks reais" do WIN.
- **Evitar**:
  - Python no loop de ordens ao vivo no MVP (ponto único de falha, sem tester);
  - dependência do mlfinlab (proprietário);
  - copiar código de repositórios GPL ou AGPL se a licença escolhida for permissiva, ou de repositórios sem LICENSE;
  - prometer performance (risco regulatório e reputacional).

### Gaps
- Não validei na prática a disponibilidade de "ticks reais" do WIN$ no Strategy Tester por corretora, nem a ausência de histórico de book no tester. Esses pontos precisam de verificação empírica ou de outra fonte.
